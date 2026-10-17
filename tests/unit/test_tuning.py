"""The I4 selection rule (src/evaluation/tuning.py). Synthetic tables only."""

import pandas as pd
import pytest

from src.evaluation import tuning

BASE = "predictive(w=0.25,h=5)@baseline"
CAP = "predictive(w=0.5,h=5)@i2_cap_025"
GUARD = "predictive(w=0.25,h=5)@i3_guard_15"


def runs(values: dict[str, tuple[float, float]], days=("2026-03-23", "2026-03-24")) -> pd.DataFrame:
    """values: controller -> (mean wait, worst-direction wait), the same on every day."""
    return pd.DataFrame([{"day": d, "controller": c, "avg_waiting_time": w, "worst_direction_avg_wait": f}
                         for d in days for c, (w, f) in values.items()])


def test_lowest_wait_among_fair_configurations_wins():
    result = tuning.select(runs({"adaptive": (7.0, 9.0), BASE: (6.8, 9.6),     # better wait, +6.7 % worst: unfair
                                 CAP: (6.9, 9.1), GUARD: (6.95, 9.0)}))
    assert result["selected"] == CAP
    assert [r["controller"] for r in result["table"]] == [CAP, GUARD, BASE]   # eligible first, by wait
    base = next(r for r in result["table"] if r["controller"] == BASE)
    assert not base["eligible"] and base["fairness_vs_reference_pct"] == pytest.approx(100 * 0.6 / 9)


def test_margin_is_inclusive_and_none_selected_when_all_unfair():
    assert tuning.select(runs({"adaptive": (7.0, 10.0), CAP: (6.9, 10.2)}))["selected"] == CAP   # exactly +2 %
    result = tuning.select(runs({"adaptive": (7.0, 10.0), CAP: (6.9, 10.3), BASE: (6.5, 11.0)}))
    assert result["selected"] is None and all(not r["eligible"] for r in result["table"])


def test_ties_go_to_the_simpler_configuration():
    result = tuning.select(runs({"adaptive": (7.0, 9.0), CAP: (6.9, 9.0), BASE: (6.9, 9.0)}))
    assert result["selected"] == BASE                                     # baseline before variants
    result = tuning.select(runs({"adaptive": (7.0, 9.0), CAP: (6.9, 9.0), BASE: (6.9, 9.0)}), preference=[CAP, BASE])
    assert result["selected"] == CAP


def test_all_configurations_need_the_same_days_and_a_reference():
    table = runs({"adaptive": (7.0, 9.0), CAP: (6.9, 9.0)})
    with pytest.raises(ValueError, match="same days"):
        tuning.select(table[~((table.controller == CAP) & (table.day == "2026-03-24"))])
    with pytest.raises(ValueError, match="twice"):
        tuning.select(pd.concat([table, table.iloc[:1]]))
    with pytest.raises(ValueError, match="no 'adaptive'"):
        tuning.select(table[table.controller != "adaptive"])


def test_labels_are_parsed():
    assert tuning.variant_of(CAP) == "i2_cap_025" and tuning.family_of(CAP) == "i2" and tuning.weight_of(CAP) == 0.5
    assert tuning.variant_of("predictive(w=0.25,h=5)") == "baseline" and tuning.family_of(BASE) == "baseline"
    assert tuning.weight_of("adaptive") is None


def test_markdown_names_the_selection():
    result = tuning.select(runs({"adaptive": (7.0, 9.0), CAP: (6.9, 9.1)}))
    text = tuning.to_markdown(result, "Stage A")
    assert f"**{CAP}**" in text and "| yes |" in text
    assert "none (the original controller stays)" in tuning.to_markdown(
        tuning.select(runs({"adaptive": (7.0, 9.0), CAP: (6.9, 9.9)})), "Stage A")
