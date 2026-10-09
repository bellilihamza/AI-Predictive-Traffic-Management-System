"""Recurrent forecasters (spec: LSTM / GRU): the last minutes of raw history plus the tabular features.

Same interface as the other models (``fit(features_df, targets_df)``, ``predict(features_df)``). The
sequence is read from the ``seq_*`` columns that :func:`src.prediction.features.build_features` adds
(arrivals, vehicle count, queue and green time over the last ``history_minutes`` minutes), so training
and live inference use the same rows and the same code. The recurrent state at the last minute is
joined with the standardised tabular features and mapped to every target at once.

PyTorch is optional (``requirements-rl.txt``): this module imports it only when a model is built, and a
saved model stores its weights as arrays, so it loads wherever torch is installed.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd

from src.prediction.features import FEATURE_COLUMNS, SEQUENCE_CHANNELS, sequence_columns
from src.prediction.models.baseline import ForecastModel


def torch_available() -> bool:
    try:
        import torch  # noqa: F401
    except ImportError:
        return False
    return True


def _make_net(cell: str, n_channels: int, n_static: int, hidden: int, n_targets: int) -> Any:
    import torch
    from torch import nn

    class Net(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.rnn = (nn.LSTM if cell == "lstm" else nn.GRU)(n_channels, hidden, batch_first=True)
            self.head = nn.Sequential(nn.Linear(hidden + n_static, 64), nn.ReLU(), nn.Linear(64, n_targets))

        def forward(self, seq, static):
            out, _ = self.rnn(seq)
            return self.head(torch.cat([out[:, -1, :], static], dim=1))

    return Net()


def _std(a: np.ndarray, axis: int | tuple[int, ...]) -> np.ndarray:
    s = a.std(axis=axis)
    return np.where(s > 1e-9, s, 1.0)


class RecurrentForecastModel(ForecastModel):
    """LSTM or GRU over the minute-by-minute history, with the tabular features as a second input."""

    def __init__(self, cell: str = "gru", features: Sequence[str] = FEATURE_COLUMNS, seq_len: int = 15,
                 hidden: int = 32, epochs: int = 10, batch_size: int = 512, learning_rate: float = 1e-3,
                 random_state: int = 42) -> None:
        if cell not in ("lstm", "gru"):
            raise ValueError(f"cell must be 'lstm' or 'gru', not {cell!r}")
        super().__init__()
        self.name = cell
        self.cell = cell
        self.features = list(features)
        self.seq_len, self.hidden, self.epochs = seq_len, hidden, epochs
        self.batch_size, self.learning_rate, self.random_state = batch_size, learning_rate, random_state
        self.inference_threads: int | None = None   # set to 1 for online use inside parallel runs
        self.loss_per_epoch: list[float] = []
        self._net: Any = None
        self._scale: dict[str, np.ndarray] = {}

    def input_columns(self, features: Sequence[str]) -> list[str]:
        return list(features) + sequence_columns(self.seq_len)

    # -- data ---------------------------------------------------------------------------------------
    def _inputs(self, X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        n = len(X)
        seq = X[sequence_columns(self.seq_len)].to_numpy(dtype=np.float32)
        seq = seq.reshape(n, len(SEQUENCE_CHANNELS), self.seq_len)[:, :, ::-1]   # k = L-1 (oldest) .. 0 (newest)
        seq = np.ascontiguousarray(seq.transpose(0, 2, 1))                       # (rows, time, channels)
        return seq, X[self.features].to_numpy(dtype=np.float32)

    def _normalised(self, seq: np.ndarray, static: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        s = self._scale
        return ((seq - s["seq_mean"]) / s["seq_std"]).astype(np.float32), \
            ((static - s["static_mean"]) / s["static_std"]).astype(np.float32)

    # -- training / prediction ----------------------------------------------------------------------
    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "RecurrentForecastModel":
        import torch

        self.targets = list(y.columns)
        seq, static = self._inputs(X)
        target = y.to_numpy(dtype=np.float32)
        self._scale = {"seq_mean": seq.mean(axis=(0, 1)), "seq_std": _std(seq, (0, 1)),
                       "static_mean": static.mean(axis=0), "static_std": _std(static, 0),
                       "y_mean": target.mean(axis=0), "y_std": _std(target, 0)}
        seq_n, static_n = self._normalised(seq, static)
        target_n = ((target - self._scale["y_mean"]) / self._scale["y_std"]).astype(np.float32)

        torch.manual_seed(self.random_state)
        rng = np.random.default_rng(self.random_state)
        self._net = _make_net(self.cell, seq.shape[2], static.shape[1], self.hidden, len(self.targets))
        optimiser = torch.optim.Adam(self._net.parameters(), lr=self.learning_rate)
        loss_fn = torch.nn.MSELoss()
        seq_t, static_t, target_t = torch.from_numpy(seq_n), torch.from_numpy(static_n), torch.from_numpy(target_n)
        self.loss_per_epoch = []
        self._net.train()
        for _ in range(self.epochs):
            order = torch.from_numpy(rng.permutation(len(X)))
            total = 0.0
            for start in range(0, len(X), self.batch_size):
                idx = order[start:start + self.batch_size]
                optimiser.zero_grad()
                loss = loss_fn(self._net(seq_t[idx], static_t[idx]), target_t[idx])
                loss.backward()
                optimiser.step()
                total += loss.item() * len(idx)
            self.loss_per_epoch.append(total / len(X))
        self._net.eval()
        return self

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        import torch

        if self._net is None:
            raise RuntimeError("model is not fitted")
        if self.inference_threads:
            torch.set_num_threads(self.inference_threads)
        seq_n, static_n = self._normalised(*self._inputs(X))
        parts = []
        with torch.no_grad():
            for start in range(0, len(X), 8192):
                parts.append(self._net(torch.from_numpy(seq_n[start:start + 8192]),
                                       torch.from_numpy(static_n[start:start + 8192])).numpy())
        values = np.concatenate(parts) if parts else np.zeros((0, len(self.targets)), dtype=np.float32)
        values = np.maximum(values * self._scale["y_std"] + self._scale["y_mean"], 0.0)   # counts are >= 0
        return pd.DataFrame(values, columns=self.targets, index=X.index)

    def params(self) -> dict[str, Any]:
        return {"cell": self.cell, "seq_len": self.seq_len, "sequence_channels": list(SEQUENCE_CHANNELS),
                "hidden": self.hidden, "epochs": self.epochs, "batch_size": self.batch_size,
                "learning_rate": self.learning_rate, "features": self.features,
                "final_training_loss": self.loss_per_epoch[-1] if self.loss_per_epoch else None}

    # -- persistence: weights as arrays, the network is rebuilt on load ------------------------------
    def __getstate__(self) -> dict[str, Any]:
        state = self.__dict__.copy()
        net = state.pop("_net")
        state["_weights"] = None if net is None else {k: v.detach().cpu().numpy() for k, v in net.state_dict().items()}
        return state

    def __setstate__(self, state: dict[str, Any]) -> None:
        weights = state.pop("_weights", None)
        self.__dict__.update(state)
        self._net = None
        if weights is not None:
            import torch

            self._net = _make_net(self.cell, len(SEQUENCE_CHANNELS), len(self.features), self.hidden, len(self.targets))
            self._net.load_state_dict({k: torch.from_numpy(v) for k, v in weights.items()})
            self._net.eval()
