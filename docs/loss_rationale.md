# Loss rationale for the duration decision (analysis note, not applied)

This note asks whether the losses of the duration decision in `docs/decision_memo.md` could be set from project data instead of the current equal values. Every number below is printed by

```text
python scripts/loss_rationale.py
```

which reads only `data/processed/nbk_decisions_clean.csv` and `model/artifact.json` and writes nothing.

> **The loss matrix in config/decision_losses.json is NOT changed by this note; it remains a user assumption; changing it after the holdout was seen would need an open D-entry and updates to tests.**

## (a) What `config/decision_losses.json` holds now

- Created in commit `cb5f0fa` (2026-11-13) together with `src/decision_rule.py`, `docs/decision_memo.md`, `outputs/decision_rule.json` and `tests/test_decision_rule.py`; unchanged since.
- `"status": "ДОПУЩЕНИЕ ПОЛЬЗОВАТЕЛЯ: значения потерь не подтверждены человеком (см. TODO_HUMAN.md)"` (user assumption, not confirmed by a person). Units: relative loss units, not tenge.
- Columns are the outcomes in the order `["Decrease", "Hold", "Increase"]` (`OUTCOMES` in `src/decision_rule.py`); rows are the actions.

| Action | Decrease | Hold | Increase |
|---|---|---|---|
| lengthen | 0 | 1 | 2 |
| keep | 1 | 0 | 1 |
| shorten | 2 | 1 | 0 |

- Binary losses: `lengthen_but_no_cut` = 1.0 (L_false), `not_lengthen_but_cut` = 1.0 (L_miss), so `binary_threshold` gives p* = L_false / (L_false + L_miss) = 0.500.
- No document in the repository gives a reason for these values beyond "user assumption".

## (b) Why the loss ratio reduces to c / h

Assumptions:

1. The bond price moves in proportion to the yield change: ΔP / P ≈ −D · Δy (first order, no convexity).
2. A change of the base rate passes into government bond yields one for one (parallel shift).
3. The step is not priced in before the announcement.
4. The loss of an action is the return forgone relative to the best action in the realised state.

Let D_L > D_K be the durations after "lengthen" and "keep". If the NBK cuts by c, yields fall by c, the best action is "lengthen", and not lengthening forgoes (D_L − D_K) · c: this is L_miss. If the NBK hikes by h, "lengthen" loses (D_L − D_K) · h more than "keep": this is L_false. The duration difference is the same for both errors, so it cancels:

L_miss / L_false = c / h = R, and with L_false = 1, L_miss = R: p* = 1 / (1 + R).

Under Hold (step 0) these assumptions give a loss of 0 for every action; any non-zero Hold loss is a separate user assumption (section e). The binary form above treats "no cut" as a hike; if Hold outcomes are counted with a Hold loss of 0, L_false shrinks and p* moves the other way, so the binary threshold also depends on the Hold loss.

## (c) Data

Step = `base_rate_after` − `base_rate_before` in `data/processed/nbk_decisions_clean.csv`, in percentage points. 91 decisions from 2015-10-02 to 2026-10-27: Hold 49, Decrease 25, Increase 17.

| Outcome | n | mean \|step\|, pp | median \|step\|, pp |
|---|---|---|---|
| Decrease | 25 | 0.640 (c) | 0.500 |
| Increase | 17 | 1.162 (h) | 0.750 |

| Quantity | Value | Basis |
|---|---|---|
| R = c / h | 0.551 | all decisions |
| R by medians | 0.667 | all decisions |
| R from 2017-01-01 | 0.533 | 21 cuts, 15 hikes |
| R before the holdout start (2024-09-02, `sample.holdout_start` in `model/artifact.json`) | 0.573 | 21 cuts, 14 hikes (c = 0.655, h = 1.143) |
| Bootstrap 95% interval of R | [0.313, 1.026] | seed 20261130, 10000 draws, cuts and hikes resampled separately |
| p* = 1 / (1 + R) | 0.645 | L_false = 1, L_miss = R (0.636 with R before the holdout) |
| P(Decrease) now | 0.387 | `latest_prediction`, decision 2026-10-27 |
| Switch point R* = (1 − P(Decrease)) / P(Decrease) | 1.585 | the binary answer becomes "lengthen" only above it |

Reading: on the point estimate, an average cut is about half the size of an average hike, so a false extension would cost more than a missed cut (R < 1). The bootstrap interval reaches just above 1, so equal losses are not ruled out by these 42 steps. The sample contains large regime and shock steps (2015-10-02 +4.00, 2020-03-10 +2.75, 2022-02-24 +3.25); the subsample from 2017 gives a similar ratio.

The R before the holdout start uses no holdout decision. The full-sample R includes the holdout decisions.

## (d) Sensitivity

Matrix used for the sensitivity (one duration step = 1, h = 1, c = R; H = Hold loss, a user assumption):

| Action | Decrease | Hold | Increase |
|---|---|---|---|
| lengthen | 0 | H | 2 |
| keep | R | 0 | 1 |
| shorten | 2R | H | 0 |

R = 1 and H = 1 reproduce the current matrix. Expected losses use today's probabilities.

| R | p* | binary today | H = 0: E[loss] lengthen / keep / shorten | H = 0: action | H = 1: E[loss] lengthen / keep / shorten | H = 1: action |
|---|---|---|---|---|---|---|
| 0.5 | 0.667 | do not lengthen | 0.162 / 0.275 / 0.387 | lengthen | 0.694 / 0.275 / 0.919 | keep |
| 0.551 | 0.645 | do not lengthen | 0.162 / 0.294 / 0.426 | lengthen | 0.694 / 0.294 / 0.958 | keep |
| 0.75 | 0.571 | do not lengthen | 0.162 / 0.371 / 0.580 | lengthen | 0.694 / 0.371 / 1.112 | keep |
| 1 | 0.500 | do not lengthen | 0.162 / 0.468 / 0.774 | lengthen | 0.694 / 0.468 / 1.306 | keep |
| 1.5 | 0.400 | do not lengthen | 0.162 / 0.661 / 1.160 | lengthen | 0.694 / 0.661 / 1.693 | keep |
| 2 | 0.333 | lengthen | 0.162 / 0.855 / 1.547 | lengthen | 0.694 / 0.855 / 2.079 | lengthen |

- The binary answer "do not lengthen" holds for every R up to the switch point 1.585.
- The three-outcome action is driven by the Hold loss H, not by R, over most of this range.
- The realised losses on the holdout are not in the script. They need the per-decision probabilities in `outputs/annex_predictions.csv` (`holdout_loss_evaluation` in `src/decision_rule.py`); `model/artifact.json` holds only the holdout dates. H or R must not be chosen by their holdout losses: that would be tuning on the holdout (`AGENTS.md`, rule 6).

## (e) Confirmed by data and still a user assumption

| Confirmed by project data (recompute with `python scripts/loss_rationale.py`) | Still a user assumption |
|---|---|
| Mean cut c = 0.640 pp and mean hike h = 1.162 pp | One-for-one pass-through of the base rate into bond yields |
| R = 0.551; by medians 0.667; from 2017 0.533; before the holdout 0.573 | The step is not priced in before the announcement (only the surprise would matter) |
| Bootstrap 95% interval of R [0.313, 1.026] | The Hold loss H (zero under assumptions 1–4; non-zero only from carry, term premium or costs) |
| P(Decrease) = 0.387 and the switch point 1.585 | The duration difference: equal steps from "shorten" to "keep" and from "keep" to "lengthen", and their size in years |
| | That future steps resemble the steps of 2015–2026 |

## (f) Status

The loss matrix in config/decision_losses.json is NOT changed by this note; it remains a user assumption; changing it after the holdout was seen would need an open D-entry and updates to tests.

Files that a change would touch include `config/decision_losses.json`, the generated `docs/decision_memo.md`, `outputs/decision_rule.json`, the `decision` block of `model/artifact.json`, the `decision:*` rows of `ledger/evidence_ledger.csv`, the site text that says "with equal losses" (`src/site_build.py`), and the tests that assume the current matrix (`tests/test_decision_rule.py`, `tests/test_story.py`). `prereg/` and `docs/forecast_log.csv` do not contain the losses.

## (g) Questions for a bond specialist

1. How do tenge government bond yields, by maturity, respond to a base-rate step: one for one or less, and equally for cuts and hikes? If not, the ratio becomes (pass-through of cuts × c) / (pass-through of hikes × h).
2. How much of a step is priced in before the announcement? If most of it is, the loss depends on the surprise, not on the step size, and c / h from the decision history is the wrong ratio.
3. What does a treasurer lose under Hold after lengthening or shortening: carry and roll-down, term premium, transaction costs, market liquidity? This is the Hold loss H.
4. Are the duration steps symmetric (shorten to keep versus keep to lengthen), and what are typical values in years?
5. Mark-to-market or held to maturity: for a banking book, is a price loss a real loss for the decision maker?
6. Does convexity matter for steps of 2 to 4 pp?
7. Do limits on interest-rate risk or regulatory rules make the treasurer's loss asymmetric regardless of price arithmetic?
