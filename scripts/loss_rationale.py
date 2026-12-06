"""Data behind a possible loss ratio for the duration decision: `python scripts/loss_rationale.py`.

Read-only. Reads data/processed/nbk_decisions_clean.csv and model/artifact.json, prints the tables used in
docs/loss_rationale.md and writes nothing. It does not change config/decision_losses.json.

Step = base_rate_after - base_rate_before, in percentage points.
c = mean |step| over Decrease decisions, h = mean |step| over Increase decisions, R = c / h.
Under the assumptions in docs/loss_rationale.md, L_miss / L_false = c / h = R, so with L_false = 1 and L_miss = R
the binary threshold of src/decision_rule.py is p* = 1 / (1 + R).

Sensitivity matrix (one duration step = 1; H = loss of a wrong duration call under Hold, a user assumption):
    lengthen [0, H, 2], keep [R, 0, 1], shorten [2R, H, 0]   (columns: Decrease, Hold, Increase)
The holdout loss evaluation is not printed: per-decision holdout probabilities are in outputs/annex_predictions.csv
(src/decision_rule.py: holdout_loss_evaluation), model/artifact.json holds only the holdout dates.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.decision_rule import OUTCOMES, best_action, binary_threshold, expected_losses  # noqa: E402

DECISIONS = ROOT / "data" / "processed" / "nbk_decisions_clean.csv"
ARTIFACT = ROOT / "model" / "artifact.json"
SUBSAMPLE_START = "2017-01-01"          # analysis choice: after the 2015-2016 regime change
BOOTSTRAP_SEED = 20261130
BOOTSTRAP_DRAWS = 10_000
SENSITIVITY_R = [0.5, 0.75, 1.0, 1.5, 2.0]
HOLD_LOSSES = [0.0, 1.0]                # user assumptions, shown side by side; not estimated


def steps(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["abs_step"] = (out["base_rate_after"] - out["base_rate_before"]).round(4).abs()
    return out


def ratio(frame: pd.DataFrame, how: str = "mean") -> tuple[float, float, float, int, int]:
    cut = frame.loc[frame["decision"] == "Decrease", "abs_step"]
    hike = frame.loc[frame["decision"] == "Increase", "abs_step"]
    c, h = getattr(cut, how)(), getattr(hike, how)()
    return c, h, c / h, len(cut), len(hike)


def bootstrap_ratio(frame: pd.DataFrame) -> tuple[float, float]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    cut = frame.loc[frame["decision"] == "Decrease", "abs_step"].to_numpy()
    hike = frame.loc[frame["decision"] == "Increase", "abs_step"].to_numpy()
    draws = [rng.choice(cut, len(cut)).mean() / rng.choice(hike, len(hike)).mean() for _ in range(BOOTSTRAP_DRAWS)]
    low, high = np.percentile(draws, [2.5, 97.5])
    return float(low), float(high)


def matrix(r: float, hold_loss: float) -> dict[str, list[float]]:
    return {"lengthen": [0.0, hold_loss, 2.0], "keep": [r, 0.0, 1.0], "shorten": [2.0 * r, hold_loss, 0.0]}


def main() -> int:
    data = steps(pd.read_csv(DECISIONS, parse_dates=["decision_date"]))
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    holdout_start = artifact["sample"]["holdout_start"]
    prediction = artifact["latest_prediction"]
    probabilities = {k: float(prediction["class_probabilities"][k]) for k in OUTCOMES}
    p_cut = probabilities["Decrease"]

    print(f"Decisions: {len(data)} ({data['decision_date'].min():%Y-%m-%d} to {data['decision_date'].max():%Y-%m-%d}); "
          + ", ".join(f"{k} {v}" for k, v in data["decision"].value_counts().items()))
    print()
    print("| Outcome | n | mean |step|, pp | median |step|, pp |")
    print("|---|---|---|---|")
    for outcome in ("Decrease", "Increase"):
        values = data.loc[data["decision"] == outcome, "abs_step"]
        print(f"| {outcome} | {len(values)} | {values.mean():.3f} | {values.median():.3f} |")
    print()

    c, h, r, n_cut, n_hike = ratio(data)
    _, _, r_median, _, _ = ratio(data, "median")
    sub = data[data["decision_date"] >= SUBSAMPLE_START]
    _, _, r_sub, n_cut_sub, n_hike_sub = ratio(sub)
    pre = data[data["decision_date"] < holdout_start]
    c_pre, h_pre, r_pre, n_cut_pre, n_hike_pre = ratio(pre)
    low, high = bootstrap_ratio(data)

    print("| Quantity | Value | Basis |")
    print("|---|---|---|")
    print(f"| c (mean cut) | {c:.3f} | {n_cut} Decrease decisions |")
    print(f"| h (mean hike) | {h:.3f} | {n_hike} Increase decisions |")
    print(f"| R = c / h | {r:.3f} | all decisions |")
    print(f"| R by medians | {r_median:.3f} | all decisions |")
    print(f"| R from {SUBSAMPLE_START} | {r_sub:.3f} | {n_cut_sub} cuts, {n_hike_sub} hikes |")
    print(f"| R before holdout start {holdout_start} | {r_pre:.3f} | {n_cut_pre} cuts, {n_hike_pre} hikes "
          f"(c = {c_pre:.3f}, h = {h_pre:.3f}) |")
    print(f"| Bootstrap 95% interval of R | [{low:.3f}, {high:.3f}] | seed {BOOTSTRAP_SEED}, {BOOTSTRAP_DRAWS} draws, "
          "cuts and hikes resampled separately |")
    print(f"| p* = 1 / (1 + R) | {binary_threshold(1.0, r):.3f} | L_false = 1, L_miss = R |")
    print(f"| p* before holdout | {binary_threshold(1.0, r_pre):.3f} | R before holdout |")
    print(f"| P(Decrease) now | {p_cut:.3f} | latest_prediction, decision {prediction['date']} |")
    print(f"| Switch point R* = (1 - P(Decrease)) / P(Decrease) | {(1 - p_cut) / p_cut:.3f} | "
          "binary answer becomes 'lengthen' above it |")
    print()

    print("Sensitivity (h = 1, c = R; expected losses with today's probabilities; H = Hold loss, user assumption)")
    print()
    print("| R | p* | binary today | " + " | ".join(
        f"H = {hl:g}: E[loss] lengthen / keep / shorten | H = {hl:g}: action" for hl in HOLD_LOSSES) + " |")
    print("|---|---|---|" + "---|---|" * len(HOLD_LOSSES))
    for value in sorted(set(SENSITIVITY_R + [round(r, 3)])):
        threshold = binary_threshold(1.0, value)
        cells = []
        for hold_loss in HOLD_LOSSES:
            m = matrix(value, hold_loss)
            losses = expected_losses(probabilities, m)
            cells.append(f"{losses['lengthen']:.3f} / {losses['keep']:.3f} / {losses['shorten']:.3f}")
            cells.append(best_action(probabilities, m))
        binary = "lengthen" if p_cut > threshold else "do not lengthen"
        print(f"| {value:g} | {threshold:.3f} | {binary} | " + " | ".join(cells) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
