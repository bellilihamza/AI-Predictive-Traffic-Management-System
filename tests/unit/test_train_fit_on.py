"""--fit-on train: the final model and its fallback never see the validation week (src/prediction/train.py)."""

import pytest

from src.config import load_config
from src.prediction import train as train_module
from src.prediction.features import FEATURE_COLUMNS, build_features, complete_rows, target_columns
from src.prediction.models.baseline import HistoricalAverageModel, PersistenceModel
from tests.unit.test_prediction import synthetic_obs

FITS: list[int] = []


class SpyAverage(HistoricalAverageModel):
    """The historical average, recording how many rows each fit received."""

    def fit(self, X, y):
        FITS.append(len(X))
        return super().fit(X, y)


@pytest.fixture
def data():
    cfg = load_config()
    obs = synthetic_obs(days=35, minutes=40)                     # 3 + 1 + 1 weeks, as the split needs
    targets = target_columns(cfg.prediction.horizons)
    frame = build_features(obs, horizons=cfg.prediction.horizons, history_minutes=cfg.prediction.history_minutes)
    return cfg, complete_rows(frame, FEATURE_COLUMNS + targets)


@pytest.mark.parametrize("fit_on", ["train+val", "train"])
def test_final_model_and_fallback_use_only_the_chosen_weeks(data, monkeypatch, fit_on):
    cfg, frame = data
    monkeypatch.setattr(train_module, "make_models", lambda *a, **k: [PersistenceModel(), SpyAverage()])
    FITS.clear()
    outcome = train_module.train_and_select(frame, cfg, FEATURE_COLUMNS, select="historical_average", fit_on=fit_on)
    rows = outcome["rows"]
    expected = rows["train"] + (rows["val"] if fit_on == "train+val" else 0)
    # fits: the candidate on train, then the final model, then the fallback
    assert FITS == [rows["train"], expected, expected]
    assert outcome["fitted_on"] == ("train + validation" if fit_on == "train+val" else "train")
    assert outcome["window"]["val"] and rows["val"] > 0


def test_unknown_fit_on_is_refused(data):
    cfg, frame = data
    with pytest.raises(ValueError, match="fit_on"):
        train_module.train_and_select(frame, cfg, FEATURE_COLUMNS, fit_on="everything")


def test_cli_offers_fit_on():
    import subprocess
    import sys

    from src.config import PROJECT_ROOT
    out = subprocess.run([sys.executable, "-m", "src.prediction.train", "--help"], capture_output=True, text=True,
                         cwd=PROJECT_ROOT)
    assert "--fit-on" in out.stdout and "train+val" in out.stdout
