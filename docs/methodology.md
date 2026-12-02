# Methodology: NBK base-rate decision model

## 0. Scope and snapshot

> **Snapshot of the artifact dated 2026-11-13; after `update` the numbers become stale.**
> Every number in this document is copied from `model/artifact.json` (`estimation_timestamp_utc` = 2026-11-13T09:16:03+00:00),
> `model/robust_eval.json`, `outputs/` or `config/`. Nothing here is computed by hand or typed from memory.
> Function names are given as `file:function`. Where something could not be confirmed in the repository it is
> marked **UNKNOWN** and listed in section 7.

This document explains, for each block of the project, (a) the theoretical basis and (b) the exact calculation as
implemented in the code. It is a reading guide to the code. It does not change the model, the holdout or the verdict
rule. Wording of results follows `AGENTS.md` rule 14: a holdout RMSE ratio below 1 "meets the pre-specified
criterion"; the model is never called "better" unless the bootstrap interval and the Diebold–Mariano test separate
it from the benchmark (they do not; see 3.12–3.13).

Academic references are taken only from `docs/references.md` and `docs/related_work.md`. For standard statistical
methods without a reference in the repository, the text says "Source: UNKNOWN, needed from the team" (see also
`README.md`, Declared borrowing: "bibliographic references are UNKNOWN").

---

## 1. Overview

| Site tab / block | Method | Academic basis | Code (file:function) |
|---|---|---|---|
| index.html, "Most likely next outcome" | Ordered logit: P(Decrease / Hold / Increase) and pressure score = P(Increase) − P(Decrease) | van den Hauwe, Paap & van Dijk (2013); Kim, Mizen & Thanaset (2006) (ordered probit models of central-bank decisions). Factor choice: Taylor (1993), Kwizera (2024), Turkay (2017) | `src/model.py:_fit_ordered`, `_predict_probabilities`; `src/app.py:ordered_probabilities`, `policy_pressure_score` |
| index.html, 95% intervals and score band | Delta method on the HC0 covariance | Source: UNKNOWN, needed from the team | `src/app.py:score_gradient`, `score_and_delta_band`, `probability_delta_intervals` |
| index.html, "Extend duration?" answer | Loss-function threshold p* = L_false / (L_false + L_miss); action with minimum expected loss | Source: UNKNOWN, needed from the team | `src/decision_rule.py:binary_threshold`, `expected_losses`, `best_action`, `sensitivity` |
| index.html, expected rate for 2026-12-04 and 80% interval | Mixture: class probabilities × empirical step sizes | Source: UNKNOWN, needed from the team | `src/prereg.py:step_distribution`, `rate_distribution`, `quantile`, `reality_check` |
| evidence.html, Holdout comparison | Expected-score RMSE vs Always Hold; log score; class-frequency comparator | Source: UNKNOWN, needed from the team | `src/model.py:run_pipeline` (holdout block), `_score_metrics`, `_log_score` |
| evidence.html, Holdout comparison (supplementary) | RPS, Brier, HLN-corrected Diebold–Mariano, moving-block bootstrap | Source: UNKNOWN, needed from the team | `src/robust_eval.py:ordinal_rps`, `brier`, `dm_test`, `block_bootstrap_ratio`, `_metrics` |
| evidence.html, Per-class holdout metrics | Per-class recall, Merton's measure CP | Kim, Mizen & Thanaset (2006) | `src/class_metrics.py:class_table` |
| evidence.html, Factor effects | HC0 Wald z, Holm across six slopes, +1 SD probability effects with delta-method intervals | Source: UNKNOWN, needed from the team | `src/model.py:_named_parameter_covariance`, `_assign_p_value_families`, `_economic_size` |
| evidence.html, Falsification | Joint LR (10%), sign rule (5%), RMSE ratio ≥ 1 | Source: UNKNOWN, needed from the team | `src/model.py:run_pipeline`, `_falsification_verdicts` |
| evidence.html, Diagnostics | Brant-type Wald; slope-stability LR; Ljung–Box; VIF; ADF/KPSS; trend-break LR; expanding window | Source: UNKNOWN, needed from the team | `src/model.py:_brant_type_wald`, `run_pipeline` (stability, Ljung–Box), `_vif_table`, `_run_unit_root_tests`, `_trend_break_lr`, `_run_break_tests`, `_expanding_coefficient_rows` |
| evidence.html, Robustness specifications | RB01–RB09 on a chronological 80/20 split | Source: UNKNOWN, needed from the team | `src/model.py:_robustness_panel`, `_robustness_definitions`, `_run_robustness_checks` |
| evidence.html, Power | MDE = 2.8 × HC0 SE | Source: UNKNOWN, needed from the team | `src/report.py:collect_power`, `power_note` |
| evidence.html, Stress tests (exploratory) | Rolling origin, recursive holdout, ridge with time-series CV, policy-rule P0/P1 | Source: UNKNOWN, needed from the team | `src/robust_eval.py:run`, `_evaluate`, `fit_ordered_logit`, `choose_penalty` |
| evidence.html, Omitted-variable check | Adding Russia/China/ECB rates; HC0 Wald; Holm | Source: UNKNOWN, needed from the team | `src/ovb_check.py:fit_specification`, `_wald`, `run` |
| patterns.html | Seasonality (permutation F test), STL window choice, outliers | Source: UNKNOWN, needed from the team | `src/patterns.py:seasonality_test`, `choose_stl_window`, `outlier_episodes` |
| asof.html | Data "as of date t" by the month M + lag rule | — | `src/vintages.py:known_at`, `as_of` |
| forecasts.html | Append-only forecast log | — | `src/forecast_log.py` |
| Not found on the site (results only in `outputs/desk/forecast_desk.md`) | naive, seasonal naive, mean12, AR(1), SES, Holt damped, Holt–Winters, ARIMA(0,1,1)/(1,1,0)/(1,1,1)/(2,0,0); empirical intervals; pinball; DM vs benchmark | Source: UNKNOWN, needed from the team | `src/forecast_desk.py:METHODS`, `forecast`, `backtest`, `add_empirical_intervals`, `evaluate_series` |

Notes on the map:

- **There is no `src/forecasting/` package.** Series forecasting is done by `src/forecast_desk.py`. The file
  `src/forecasting.py` holds small helpers for conditional forecasts at upcoming decision rounds
  (`chronological_training_rows`, `latest_observation_scenarios`, `load_future_round_schedule`); it contains no
  naive/SES/ARIMA code.
- **The series-forecast module is not found on the site.** A search of `src/site_build.py` finds no section built
  from `forecast_desk`; its results are in `outputs/desk/forecast_desk.md` and in the `forecast_desk` block of
  `model/artifact.json`.

---

## 2. Data architecture and integrity rules

### 2.1 Sources and configuration

| What | File | Used by |
|---|---|---|
| Monthly factor series | `data/raw/inflation_history.csv`, `export_history.csv`, `import_history.csv`, `loans_legal_entities_history.csv`, `loans_individuals_history.csv`, `consumption_history_updated.csv` | `src/ingest.py:FEATURE_RULES` |
| Base rate | `data/raw/base_rate_history.csv` | `src/ingest.py:build_base_rate_targets` |
| Partner rates and FX (not in the main model) | `data/raw/external/*.csv` | `src/ovb_check.py`, `src/carry_corridor.py`, `src/forecast_desk.py` (`usd_kzt`) |
| Decision calendar | `config/nbk_decision_dates.csv` | `src/ingest.py:build_panel` |
| Assumed release lag | `config/release_lag.json` (`assumed_release_lag_months` = 2) | `src/ingest.py:assumed_release_lag_months` |
| Loss matrix | `config/decision_losses.json` | `src/decision_rule.py:load_losses` |
| Source titles, URLs, dates | `data/raw/SOURCES.md`, `docs/facts_to_fill.csv` | documentation; units and lags compared in `docs/data_audit.md`, `outputs/release_lag_check.md` |

The six factors and their source columns are fixed in `src/ingest.py:FEATURE_RULES`:
inflation, exports, imports, corporate_lending, household_lending, consumption.

### 2.2 Append-only rule

`data/raw`, `config/nbk_decision_dates.csv`, `docs/nbk_announcement_dates.csv` and `docs/forecast_log.csv` are
append-only (`AGENTS.md` rules 2 and 12): new lines go at the end only. `tests/test_data_contract.py` compares
them with git HEAD and fails if a committed row changed or disappeared. All cleaning happens in code. Flagged
outliers (`outputs/data_anomalies.md`) are never altered; they are only flagged by the modified z-score screen
(`src/data_screen.py:anomaly_screen`, called from `src/robust_eval.py:run`).
Source: UNKNOWN. In the code docstring Iglewicz and Hoaglin (1993) is mentioned (`src/robust_eval.py`,
`anomaly_screen`), it is not in references.md, needs confirmation.

### 2.3 Building the panels (exact steps)

Code verification: `src/ingest.py`.

1. `build_panel`: reads `config/nbk_decision_dates.csv`; checks dates are unique and chronological.
2. `build_base_rate_targets`: `base_rate_after` = rate in the decision calendar month; `base_rate_before` = the
   previous decision's mapped rate (for the first decision, the rate in the preceding calendar month).
   Label = Increase if after > before, Decrease if after < before, Hold if equal.
3. `build_model_panel`: maps labels to the target `y` with `score_map = {Decrease: -1, Hold: 0, Increase: +1}`.
4. Transformations: inflation and consumption enter as levels (they are already year-on-year rates);
   exports, imports, corporate_lending and household_lending enter as 12-month log growth
   `log_growth_12m(x) = 100 · (log x_t − log x_{t−12})` (`LOG_GROWTH_FEATURES`).
5. Timing: `apply_release_lag` → `align_to_decision_months` takes the value for
   **reference month = decision month − 2** (`dates.dt.to_period("M") - lag_months`). Missing months stay NaN;
   nothing is imputed.
   Example: the latest decision 2026-10-27 uses factor month 2026-08.
6. The output is `data/processed/model_panel.csv`.

The lag of 2 months is an **assumption**, not a measured publication lag (`config/release_lag.json`, field
`meaning`). Real lags are compared in `outputs/release_lag_check.md`; the estimation is not changed.
`src/vintages.py` applies the same rule to "as of" views: month M is known from the first day of month M + lag
(`known_at`); values are current (revised) vintages, so backtests are labelled "revised-data backtest".

### 2.4 Sample and holdout freeze

Code verification: `src/model.py:run_pipeline`.

1. `usable = full_panel.dropna(subset=FEATURES + ["y"])`. Snapshot: 89 usable decisions (2016-03-15 to
   2026-10-27), 2 dropped for missing factors (listed in `artifact.sample.dropped_decisions`). At least 40 usable
   rows are required, else `SpecificationError`.
2. `holdout_n = ceil(HOLDOUT_SHARE · usable_n)` with `HOLDOUT_SHARE = 0.20`: ceil(0.2 · 89) = ceil(17.8) = **18**.
3. `estimation_n = usable_n − holdout_n` = **71**. Estimation: 2016-03-15 to 2024-07-15; holdout: 2024-09-02 to
   2026-10-27 (the last 18 decisions chronologically).
4. A guard checks `train.decision_date.max() < holdout.decision_date.min()`.
5. The rule is recorded in the artifact: `specification.holdout_rule` = "ceil(20 percent of usable n), last
   observations chronologically"; `not_preregistered: true`, `prior_exploration_disclosed: true`.

The split rule is frozen (`docs/development_plan.md` (a)), but the windows move when a decision is appended.
Nothing is tuned on the holdout (`AGENTS.md` rule 6).

### 2.5 Always Hold benchmark

Always Hold predicts probabilities (0, 1, 0) for (Decrease, Hold, Increase), so its expected score is 0 at every
decision. In `run_pipeline`: `hold_metrics = _score_metrics(np.zeros(len(actual)), actual)`; in
`src/robust_eval.py` it is specification `B0` (`_always_hold`). It is the pre-specified benchmark of the verdict
rule. Secondary comparators, added after the specification freeze: class frequencies of the estimation sample
(`B1`, `_class_frequency`) and persistence (`B2`, `_persistence`).

### 2.6 Pre-registration freeze of the forecast desk

`src/prereg.py:freeze` writes the SHA-256 of `prereg/prereg.md` and `prereg/candidates.json` to
`prereg/freeze.json`; `check` reports any file that changed. Snapshot: `frozen_on` = 2026-11-13, `unchanged: true`
(`artifact.prereg`). The candidates, series, horizons and backtest design of `src/forecast_desk.py` are read from
`prereg/candidates.json`, not set in code.

---

## 3. Model blocks

### 3.1 Ordered logit

**(a) Theoretical basis.** The NBK decision is an ordered outcome (cut < hold < hike). An ordered-response model
treats it as a latent "policy pressure" y* = x'β + ε that crosses two thresholds. Ordered probit models of this kind
have been used to forecast Fed decisions (van den Hauwe, Paap & van Dijk, 2013) and Bank of England decisions
(Kim, Mizen & Thanaset, 2006). The project uses the logistic link. The factors follow the reaction-function idea
that the policy rate responds to inflation and activity (Taylor, 1993), with external conditions relevant for
emerging markets (Kwizera, 2024) and a country-specific model because reaction functions differ across emerging
markets (Turkay, 2017). Expected signs: all six slopes "+" (`diagnostics.expected_sign_check.expected_signs`).

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py`).**

1. `_fit_ordered(frame)`: `endog = pd.Categorical(y, categories=[-1, 0, 1], ordered=True)`;
   `OrderedModel(endog, frame[FEATURES], distr="logit")` (statsmodels). No constant: the cutpoints play its role.
2. Fit: `method="bfgs", maxiter=2000, gtol=1e-8`, `np.random.seed(42)` (`SEED`). For robustness and
   expanding-window fits only (`newton_fallback=True`, D33), a non-converged BFGS fit is continued with Newton.
3. Probabilities (`_predict_probabilities`), with η = x'β and cutpoints c₁ < c₂:
   - P(Decrease) = Λ(c₁ − η)
   - P(Hold) = Λ(c₂ − η) − Λ(c₁ − η)
   - P(Increase) = 1 − Λ(c₂ − η), with Λ(z) = 1/(1 + e^(−z)).
   The code checks that the three probabilities are finite and sum to 1.
4. Expected (pressure) score: E[y] = P(Increase) − P(Decrease) (`expected_score` in `run_pipeline`;
   `src/app.py:policy_pressure_score`).
5. statsmodels stores the second threshold as a log-gap; `_named_parameter_covariance` converts it to named
   cutpoints `cutpoint[Decrease|Hold]` and `cutpoint[Hold|Increase]` (`model.transform_threshold_params`).

Snapshot (estimation n = 71): coefficients inflation 0.0385, exports 0.0131, imports −0.0044, corporate_lending
−0.0522, household_lending 0.0696, consumption −0.0051; cutpoints 0.4830 and 3.3711; log-likelihood −63.4927;
McFadden pseudo-R² = 1 − llf/llf₀ = 0.1015.
Latest prediction (decision 2026-10-27): P(Decrease) 0.387, P(Hold) 0.532, P(Increase) 0.081; expected score
−0.306.

The dashboard (`src/app.py`) never fits anything (`AGENTS.md` rule 3): `ordered_probabilities` recomputes the same
formulas from the stored parameters.

### 3.2 HC0 sandwich covariance

**(a) Theoretical basis.** The usual ML covariance (inverse information) assumes the model is correctly specified.
The score-based sandwich ("HC0") stays valid for the pseudo-true parameter under misspecification. OLS
heteroskedasticity and residual-normality tests do not apply to an ordinal outcome, so the code reports them as
"not applicable" and uses HC0 instead (`diagnostics.not_applicable_tests`).
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:_fit_ordered`).**

1. Per-observation scores: `S = model.score_obs(params)` (n × k).
2. Hessian: `H = model.hessian(params)`; information `I = −(H + Hᵀ)/2` (symmetrized).
3. Bread: `B = pinv(I)` (Moore–Penrose, hermitian).
4. Meat: `SᵀS`.
5. `V = B (SᵀS) B`, then symmetrized `(V + Vᵀ)/2`.
6. Standard errors: `sqrt(diag(V_named))` after the cutpoint transformation (3.3, step 1); Wald
   z = estimate / SE; p = 2·(1 − Φ(|z|)) (`norm.sf`), logged as "HC0 robust Wald z".

The named covariance is stored as `model.covariance_hc0` with order `model.covariance_names`
(`diagnostics.covariance_type` = "HC0 score-based sandwich").
Snapshot example: household_lending 0.0696, HC0 SE 0.0262, z ≈ 2.66, raw p = 0.0079.

### 3.3 Delta method intervals

**(a) Theoretical basis.** For a smooth function g(θ) of estimated parameters, Var(g(θ̂)) ≈ ∇g' V ∇g. This gives
standard errors for cutpoints, probabilities and probability changes from the HC0 covariance.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation.** The method is used in three places.

1. **Cutpoints** (`src/model.py:_named_parameter_covariance`): numerical Jacobian J of
   θ ↦ (β, c₁, c₂), central differences with step `1e-6 · max(1, |θⱼ|)`; `V_named = J V Jᵀ`, symmetrized.
2. **+1 SD probability effects** (`src/model.py:_economic_size`): baseline = estimation-sample means of all
   factors; shifted = the same with one factor + 1 SD (ddof = 1). For class k ∈ {Increase, Decrease}:
   Δ = P_k(shifted) − P_k(baseline). Gradient of Δ by central differences (step `1e-5 · max(1, |θⱼ|)`);
   `SE = sqrt(∇Δ' V ∇Δ)`; 95% CI = Δ ± 1.96·SE.
   Snapshot example: inflation +1 SD changes P(Increase) by 0.022, 95% CI [−0.062, 0.106].
3. **Dashboard bands** (`src/app.py`), analytic gradients with f(z) = Λ(z)(1 − Λ(z)):
   - `score_gradient`: ∂E[y]/∂βⱼ = (f(c₁−η) + f(c₂−η))·xⱼ; ∂E[y]/∂c₁ = −f(c₁−η); ∂E[y]/∂c₂ = −f(c₂−η).
   - `score_and_delta_band`: score ± z₀.₉₇₅·sqrt(g' V g), with `NormalDist().inv_cdf(0.975)`.
   - `probability_delta_intervals`: the same for each class probability, with the derivatives listed in the
     function (`derivatives` dict).
   `src/site_build.py:methods_page` states that the static site's scenario slider "is recomputed in the browser
   with the same formulas (ordered logit and the delta method) as src/app.py; a test checks the match to 1e-6".

### 3.4 Holm correction

**(a) Theoretical basis.** Six slope tests at 5% inflate the chance of at least one false rejection. Holm's
step-down procedure controls the family-wise error rate.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:_assign_p_value_families`).**

1. Family 1, **six slopes only**: `multipletests(p_slopes, method="holm")`. Holm: sort p ascending; adjusted
   p₍ᵢ₎ = max over j ≤ i of min(1, (m − j + 1)·p₍ⱼ₎), with m = 6.
2. Family 2, **each robustness specification separately**: Holm within its own coefficient p-values.
3. No adjustment: the joint LR test (single primary test), the cutpoint tests, and all diagnostics (raw p,
   flagged at 5%).

Snapshot example: household_lending has the smallest raw p (0.0079), so its Holm p = 6 × 0.0079 = **0.047**,
the only slope below 5% after Holm. All other slopes have Holm p = 1.0.

### 3.5 Joint likelihood-ratio test and falsification rules

**(a) Theoretical basis.** The joint LR test compares the fitted model with an intercept-only ordered logit and asks
whether the six slopes are jointly zero. It is the single pre-specified primary test.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:run_pipeline`, `_falsification_verdicts`).**

1. Null log-likelihood (cutpoints only reproduce the class shares):
   llf₀ = Σₖ nₖ · log(nₖ / n) over the estimation class counts.
2. LR = max(0, 2·(llf − llf₀)); p = χ²₆ survival (`chi2.sf(LR, 6)`).
3. Snapshot: **LR = 14.35, df 6, p = 0.026**; criterion "reject at 10% on raw p" → PASS.
4. `_falsification_verdicts` evaluates three rules from `docs/model_spec.md`:
   - rule 1: joint LR raw p ≥ 0.10 → falsified. Snapshot: not falsified.
   - rule 2: any slope negative **and** raw p < 0.05 → falsified. Snapshot: not falsified (no such slope).
   - rule 3: holdout RMSE ratio ≥ 1 → falsified. Snapshot: 0.995, not falsified.
   Adjusted p-values are shown next to the raw ones for transparency only.
   The output is `outputs/falsification_verdicts.md`.

### 3.6 Brant-type Wald test of proportional odds

**(a) Theoretical basis.** The ordered logit assumes the same slopes in both cumulative splits
(P(Y > −1) and P(Y > 0)). A Brant-type test fits the two binary logits separately and tests equal slopes.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:_brant_type_wald`).**

1. Design X = [1, six factors]. Two binary outcomes: 1[y > −1] and 1[y > 0].
2. Each is fitted by `sm.Logit`; for each: scores `X·(b − p̂)`, information `Xᵀ diag(p̂(1−p̂)) X`, bread = pinv.
3. Joint sandwich over both equations: block-diagonal bread B; stacked scores S = [S₁, S₂]; V = B SᵀS B.
4. Contrast R picks β⁽¹⁾ − β⁽²⁾ for the six slopes (intercepts excluded).
5. W = (Rθ̂)' (R V Rᵀ)⁺ (Rθ̂) ~ χ²₆.
6. Snapshot: **W = 10.73, df 6, p = 0.097** → PASS (proportional odds not rejected at 5%).

### 3.7 Parameter stability: slope-equality LR (2015–19 vs 2020+) and expanding window

**(a) Theoretical basis.** If the reaction function changed (for example after 2020), one set of slopes is
misleading. An LR test compares the model with and without post-2020 interactions.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:run_pipeline`, stability block; no separate function).**

1. `post = 1[year ≥ 2020]` on estimation rows only.
2. Expanded design: six factors plus six interactions `factor:post2020`.
3. Fit from start values (main β, zeros, main cutpoints) with BFGS; if not converged, L-BFGS then Newton
   (fallback chain recorded in the log message, D34).
4. LR = max(0, 2·(llf_unrestricted − llf_main)); p = χ²₆ survival.
5. Snapshot: **LR = 16.11, df 6, p = 0.013** → FAIL; groups 2015–2019: 31, 2020+: 40 decisions.

> **Important distinction.** The structural-break result p = 0.013 is this slope-equality LR test inside
> `run_pipeline`. It is **not** `_trend_break_lr` (3.8), which tests breaks in the factor series themselves at
> 2015, 2020 and 2022.

Expanding window (`_expanding_coefficient_rows`): sample sizes `max(20, floor(n·s))` for s ∈ {0.60, 0.80, 1.0}
(with n = 71: 42, 56, 71); each prefix is refitted with `_fit_ordered(newton_fallback=True)`; coefficients and HC0
SEs are tabulated in `outputs/annex_diagnostics.md`.

### 3.8 Unit roots (ADF/KPSS) and trend-break LR

**(a) Theoretical basis.** Regressors with a unit root can give spurious significance. ADF tests the null of a unit
root; KPSS tests the null of stationarity; using both shows whether they agree. A break test checks whether the
mean/trend of a factor shifted at known dates.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:_run_unit_root_tests`, `_trend_break_lr`, `_run_break_tests`).**

Unit roots:
1. Estimation rows only; two forms per factor: `transformed_model_input` and `raw_level`
   (`_build_raw_level_panel`, same month − 2 alignment).
2. ADF: `adfuller(x, maxlag=12, autolag="AIC", regression="c")`; PASS if p < 0.05 (unit root rejected).
3. KPSS: `kpss(x, regression="c", nlags="auto")`; PASS if p ≥ 0.05 (stationarity not rejected).
4. Fewer than 25 observations or a constant series → "NOT APPLICABLE".
5. Snapshot, transformed inputs (ADF p / KPSS p): inflation 0.165 / 0.100; exports 0.033 / 0.100;
   imports 0.001 / 0.100; corporate_lending 0.681 / 0.061; household_lending 0.133 / 0.010;
   consumption 0.000 / 0.100. KPSS p-values are bounded by the statsmodels lookup table (0.01–0.10).
   Output: `outputs/annex_unit_roots.csv`.

Trend-break LR (`_trend_break_lr(values, dates, year)`):
1. t = years since the first date (days / 365.25); after = 1[date ≥ 1 January of `year`].
2. Restricted OLS: [1, t]; unrestricted: [1, t, after, t·after].
3. Gaussian log-likelihood: llf = −n/2 · (log 2π + 1 + log(RSS/n)).
4. LR = max(0, 2·(llf₁ − llf₀)) ~ χ²₂; at least 8 observations on each side, else NOT APPLICABLE.
5. `_run_break_tests` runs it for years 2015, 2020, 2022 × six factors × two forms. Snapshot: most 2020 and 2022
   checks reject (for example inflation, both forms, 2020 and 2022: p < 0.001); full table in
   `outputs/annex_diagnostics.md`.

### 3.9 Ljung–Box and VIF

**(a) Theoretical basis.** Ljung–Box checks remaining serial correlation in residuals; with discrete outcomes the
code uses standardized Pearson residuals of the score. VIF measures collinearity of the regressors.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:run_pipeline`, `_vif_table`).**

Ljung–Box:
1. On estimation rows: E[y] = p · (−1, 0, 1); Var[y] = p · (1, 0, 1) − E[y]².
2. rₜ = (yₜ − E[yₜ]) / sqrt(max(Var, 1e-12)).
3. Lag = min(10, max(1, n // 5)) = min(10, 14) = **10**.
4. `acorr_ljungbox(r, lags=[10])`. Snapshot: **Q = 18.20, df 10, p = 0.052** → PASS at 5% (borderline).

VIF:
1. Design = constant + six factors (estimation rows); `variance_inflation_factor` for each factor column.
2. PASS if VIF < 5. Descriptive, no p-value.
3. Snapshot: inflation 2.29, exports 1.56, imports 1.96, corporate_lending 2.54, household_lending 1.43,
   consumption 1.18 — **all below 5, max 2.54**.

### 3.10 Robustness checks RB01–RB09

**(a) Theoretical basis.** A result that depends on one sample window or one transformation is fragile. Nine
pre-specified variants are re-estimated; selection among them is prohibited
(`robustness_checks.selection_prohibited: true`).
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/model.py:_robustness_definitions`, `_robustness_panel`, `_run_robustness_checks`).**

1. Variants (`_robustness_definitions`):
   - RB01: drop decision years 2020–2022; RB02: last 60 calendar months;
   - RB03: binary logit, Increase vs not Increase (`sm.Logit`, `cov_type="HC0"`; score = P(Increase));
   - RB04 / RB05: inflation as a 3- / 6-month trailing average;
   - RB06 / RB07: release lag 1 / 3 months;
   - RB08: 3-month log growth for exports and lending;
   - RB09: first differences of household_lending, corporate_lending (of their 12-month log growth) and inflation.
2. Each variant: drop NaN rows, own chronological split `ceil(0.2·n)`, fit (ordered via `_fit_ordered` with
   Newton fallback), HC0 z and p, Holm within the specification (3.4).
3. Holdout RMSE ratio vs Always Hold; conclusion "Model beats Hold" if ratio < 1.
4. `survives = Yes` only if **all signs equal the primary model's** and the **benchmark conclusion is the same**.

Snapshot (estimation n / holdout n / RMSE ratio / survives):

| ID | Variant | n est. / hold. | RMSE ratio | Survives |
|---|---|---|---|---|
| RB01 | Drop 2020–2022 | 49 / 13 | 0.899 | No |
| RB02 | Last 60 months | 32 / 9 | 1.372 | No |
| RB03 | Binary logit | 71 / 18 | 0.990 | No |
| RB04 | 3-month inflation average | 71 / 18 | 0.969 | **Yes** |
| RB05 | 6-month inflation average | 71 / 18 | 0.914 | No |
| RB06 | Lag 1 month | 70 / 18 | 1.224 | No |
| RB07 | Lag 3 months | 70 / 18 | 0.990 | No |
| RB08 | 3-month growth | 71 / 18 | 0.817 | No |
| RB09 | Differenced non-stationary factors | 70 / 18 | 0.980 | No |

Only RB04 passes both checks. In RB09, household_lending has estimate 0.365, raw p 0.201, Holm p **0.452**
(not significant). RB02 is platform-sensitive (D33; `src/check.py` reports WARN for its lines).
Output: `outputs/robustness_table.md`, `outputs/robustness_table_short.md`.

### 3.11 Holdout evaluation: RMSE ratio, log score, RPS, Merton CP, MDE

**(a) Theoretical basis.** The pre-specified verdict compares the expected-score RMSE of the model with that of
Always Hold. Probability forecasts are also scored with proper scoring rules: the log score (infinite for Always
Hold whenever a cut or hike happens) and the ranked probability score (RPS), which respects the class order and is
finite for Always Hold. Because "Hold" dominates, the hit rate can mislead; Merton's measure CP gives 0 to a
"stopped-clock" forecast (Kim, Mizen & Thanaset, 2006). Power: the smallest slope a 5% test detects with 80%
probability (MDE).
Sources: RMSE, log score, RPS, Brier, MDE — UNKNOWN, needed from the team; Merton CP — Kim, Mizen & Thanaset (2006).

**(b) Exact Step-by-Step Calculation.**

1. **RMSE ratio** (`src/model.py:run_pipeline`, `_score_metrics`): error = E[y] − y; RMSE = sqrt(mean(error²));
   ratio = RMSE_model / RMSE_AlwaysHold. Snapshot (18 holdout decisions: 4 cuts, 11 holds, 3 hikes):
   0.6204 / 0.6236 = **0.995** → "meets the pre-specified criterion" (`winner` = "Ordered Logit"), but not
   distinguishable from Always Hold (3.12, 3.13).
2. **Log score** (`_log_score`): −mean(log P(true class)); "+Infinity" if any true-class probability is 0.
   Snapshot: model 0.931; Always Hold +Infinity; class frequencies (secondary, post-freeze) 0.949.
3. **RPS** (`src/robust_eval.py:ordinal_rps`): RPS = 1/(K−1) · Σₖ₌₁^{K−1} (F(k) − O(k))², K = 3, with F and O the
   cumulative forecast and observed distributions. Brier (`brier`) = Σₖ (pₖ − oₖ)².
   Snapshot (fixed-origin holdout, `model/robust_eval.json`): RPS M0 0.154, Always Hold 0.194, class frequencies
   0.159. RPS was added after the holdout had been seen; it is supplementary and does not change the verdict.
4. **Merton CP** (`src/class_metrics.py:class_table`): recallₖ = share of class-k decisions whose argmax forecast
   is k; CP = (Σ recallₖ − 1)/(J − 1) over the J classes present. Snapshot: model recalls Decrease 0.250, Hold 1.000,
   Increase 0.000 → CP = (1.25 − 1)/2 = **0.125**; Always Hold **0** and class frequencies 0. Exploratory, added
   on 2026-11-17 after the holdout had been seen (`outputs/class_metrics.md`).
5. **MDE** (`src/report.py:collect_power`; table by `power_note`): MDE = (z₀.₉₇₅ + z₀.₈₀) × SE ≈ 2.8 × HC0 SE
   (`POWER_MULTIPLIER`). Snapshot (`outputs/power_note.md`): household_lending 2.8 × 0.0262 = 0.0734
   (estimate 0.0696); inflation MDE 0.1976 against an estimate of 0.0385. At N = 71 not rejecting a zero slope
   is not evidence of no effect.
6. Per-decision holdout predictions: `outputs/annex_predictions.csv`.

### 3.12 Diebold–Mariano test with HLN correction

**(a) Theoretical basis.** The DM test asks whether two forecasts have equal expected loss, using the loss
differential series. For small samples the Harvey–Leybourne–Newbold correction rescales the statistic and uses a
t distribution.
Source: UNKNOWN. In the code docstring Harvey, Leybourne and Newbold (1997) is mentioned (`dm_test`), it is not in
references.md, needs confirmation.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/robust_eval.py:dm_test`).**

1. dₜ = loss_model,t − loss_benchmark,t; d̄ = mean(d) (negative favours the model).
2. Long-run variance: γ₀ = Σ(dₜ − d̄)²/n, plus 2·γₗ for lags 1 … h−1 (rectangular kernel; for h = 1 only γ₀).
3. DM = d̄ / sqrt(var / n).
4. HLN: DM* = DM · sqrt((n + 1 − 2h + h(h−1)/n) / n).
5. p = 2·P(t_{n−1} > |DM*|). Not computed if n < 3 or the variance is 0.
6. In `_metrics` it is applied to squared expected-score errors (`dm_squared_error_vs_hold`) and to RPS
   (`dm_rps_vs_hold`). Snapshot, fixed-origin holdout, M0 vs Always Hold: squared error **p = 0.961**;
   RPS p = 0.296.

### 3.13 Moving-block bootstrap of the RMSE ratio

**(a) Theoretical basis.** With 18 serially dependent forecast errors, an interval for the RMSE ratio is obtained by
resampling blocks of consecutive paired errors.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/robust_eval.py:block_bootstrap_ratio`).**

1. Paired errors e_model, e_bench; block length L = 3 (`BLOCK_LENGTH`), 10,000 draws (`BOOTSTRAP_DRAWS`),
   `default_rng(42)`.
2. Each draw: ceil(n/L) block starts uniform on [0, n − L]; concatenate blocks; truncate to n.
3. Ratioᵦ = sqrt(mean(e_model²)/mean(e_bench²)) on the resampled indices (draws with zero benchmark MSE dropped).
4. 95% interval = 2.5% and 97.5% quantiles; `share_below_one` = share of draws with ratio < 1.
5. Snapshot, fixed-origin holdout, M0: point 0.995, **95% CI 0.780 to 1.335** (contains 1), share below 1 = 0.389.

> A second block bootstrap exists in `src/advanced_diagnostics.py` (`_circular_block_resample`, used for an
> exploratory sup-F break test). That module is **not imported** by `run.py`, `run_all.py` or any `src/` module, so
> it is not part of the pipeline (it is only tested in `tests/test_advanced_diagnostics.py`).

### 3.14 Rolling-origin and recursive holdout evaluation (exploratory)

**(a) Theoretical basis.** Comparing specifications on the already-seen holdout would be selection on the test set.
Rolling-origin, one-step-ahead forecasts inside the estimation sample use only data before each target and are the
fair basis for comparing specifications. Everything in `src/robust_eval.py` was added on 2026-11-06 after the
holdout had been seen and is labelled non-confirmatory (`LABEL_NOTE`).
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/robust_eval.py:run`, `_evaluate`, `fit_ordered_logit`, `choose_penalty`).**

1. Panel: `build_robust_panel` adds `previous_decision` (y shifted by one), `real_rate` = base rate before the
   decision − inflation, `inflation_change_3m` (month − 2 aligned).
2. Specifications: B0, B1, B2 (benchmarks); M0 (main six factors, unpenalized); M1 (M0 with ridge);
   P0 (inflation, its 3-month change, real rate, previous decision); P1 (P0 + the other five factors, ridge).
3. `fit_ordered_logit`: standardized features, objective −loglik + ½λ‖β‖² (+ a tiny safeguard penalty 1e-4 on
   the cutpoints), analytic gradient, L-BFGS-B; slopes returned in original units.
4. `choose_penalty`: λ from {1e-4, 0.3, 1, 3, 10, 30} by mean one-step RPS over the last 12 decisions of the
   history only; ties go to the larger λ.
5. Designs (`_evaluate` forbids any history row dated on or after the target):
   - `rolling_origin_estimation_sample`: positions 40 … 70, refit each time; snapshot 31 forecasts,
     2020-12-15 to 2024-07-15;
   - `holdout_fixed_origin`: fit once on 71, forecast 18 (mirrors the main protocol);
   - `holdout_recursive`: refit before every holdout decision.
6. Reproduction check: M0 fixed-origin RMSE 0.620431 vs main 0.620431, |diff| = 3.6e-7 → passes (< 1e-3).
7. Snapshot RPS (rolling / fixed holdout / recursive holdout): M0 0.213 / 0.154 / 0.148; P0 0.165 / 0.220 / 0.156;
   P1 0.173 / 0.254 / 0.144. The ranking depends on the design, so neither replaces the frozen model.

### 3.15 Series-forecast module (forecast desk)

**(a) Theoretical basis.** Simple univariate benchmarks (random walk, seasonal naive) are hard to beat for monthly
macro series; candidates are compared with them on an expanding-window backtest using only data before each origin.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/forecast_desk.py`).**

1. Series (`load_series`): `inflation_yoy`, `real_rate` (base rate − inflation), `imports_log` (100·log imports),
   `usd_kzt` (100·log of the monthly average; status UNKNOWN until data exist).
2. Candidates from `prereg/candidates.json` (11): naive, seasonal_naive, mean12, ses, holt_damped, holt_winters,
   ar1, arima_011, arima_110, arima_111, arima_200. Benchmark: naive for non-seasonal series, seasonal_naive for
   seasonal ones.
3. Methods (`METHODS`), point and SD of the h-step error:
   - `m_naive`: ŷ = y_T; SD = σ_Δ·sqrt(h);
   - `m_seasonal_naive`: ŷ = value 12 months earlier; SD = σ₁₂·sqrt(⌊(h−1)/12⌋ + 1);
   - `m_mean12`: mean of the last 12; SD = s·sqrt(1 + 1/12);
   - `m_ar1`: OLS yₜ = c + φyₜ₋₁; variance σ²·Σᵢ₌₀^{h−1} φ^{2i};
   - `_ets` (statsmodels `ExponentialSmoothing`): SES, Holt damped, Holt–Winters (additive, period 12); SES SD
     σ·sqrt(1 + (h−1)α²); fallback to naive on failure;
   - `_arima` / `fit_arima` (statsmodels `ARIMA`): statespace → statespace with maxiter 1000 → innovations MLE;
     fallback to naive.
4. `forecast(series, cutoff, h, method)`: uses observations up to `cutoff` only; 80% interval
   = point ± z₀.₉₀·SD (Z = 1.2816).
5. `backtest`: expanding window from `first_origin_observations` (60) and refitting at every origin;
   `add_empirical_intervals`: an alternative interval from the 10%/90% quantiles of past out-of-sample errors (same
   method and horizon, at least 20 known errors).
6. `metrics`: MAE, RMSE, pinball loss at q = 0.1 and 0.9, coverage of both intervals.
7. `evaluate_series`: lowest-MAE method per horizon; DM (3.12) on absolute errors vs the benchmark; a win is claimed
   only if DM p < 0.05.
8. Snapshot (`artifact.forecast_desk`, "revised-data backtest"):
   - inflation_yoy (141 months, 81 origins): h = 1 and 2 — arima_110 beats naive, DM p < 0.001; h = 3 — holt_damped,
     p = 0.033. For arima_110 at h = 1, coverage of the nominal 80% interval: formula 0.975, past-error
     quantiles 0.754;
   - real_rate (133 months, 73 origins): no win over naive (best arima_111; DM p = 0.100 / 0.136 / 0.350);
   - imports_log (140 months, 80 origins): holt_winters beats seasonal_naive at h = 1 (p < 0.001) and h = 2
     (p = 0.003), not at h = 3 (p = 0.110);
   - usd_kzt: UNKNOWN, no data (template).

Results: `outputs/desk/forecast_desk.md`, `outputs/desk/backtest_*.csv`. The module is not shown on the site (see
section 1).

### 3.16 Decision rule and loss function

**(a) Theoretical basis.** The probabilities are turned into an action by minimizing expected loss. The decision is
a treasurer's choice of bond duration before the NBK meeting. The losses are a **user assumption, not a model
estimate**: `config/decision_losses.json` `status` = "ДОПУЩЕНИЕ ПОЛЬЗОВАТЕЛЯ: значения потерь не подтверждены
человеком".
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/decision_rule.py`).**

1. `load_losses`: one row per action (lengthen, keep, shorten), one column per outcome (Decrease, Hold, Increase),
   non-negative. Matrix: lengthen [0, 1, 2]; keep [1, 0, 1]; shorten [2, 1, 0] (relative units, not tenge).
2. Binary rule (`binary_threshold`): lengthen if P(cut)·L_miss > (1 − P(cut))·L_false, i.e.
   p* = L_false / (L_false + L_miss). With both losses 1: p* = 0.5. Snapshot P(cut) = 0.387 < 0.5 → do not lengthen.
3. Three-action rule (`expected_losses`, `best_action`): E[L(a)] = Σₖ pₖ·L[a, k].
   Snapshot: lengthen 0·0.387 + 1·0.532 + 2·0.081 = 0.694; keep 0.468; shorten 1.306 → **keep**.
4. Sensitivity (`sensitivity`): p* = 1/(1 + r), r = L_miss/L_false: r = 0.25, 0.5, 1, 2, 4 → p* = 0.8, 0.667,
   0.5, 0.333, 0.2. The switching ratio for the current P(cut) is r* = (1 − p)/p = 1.585.
5. Holdout loss evaluation (`realized_losses`, `holdout_loss_evaluation`): pick the best action at each holdout
   decision, average realized loss. Snapshot: model **0.389**, Always Hold **0.389**, class frequencies **0.389**.
6. Acceptance check A06 changes L_miss from 1 to 3 and expects p* = 0.25 = 1/(1 + 3).

Outputs: `outputs/decision_rule.json`, `docs/decision_memo.md`.

### 3.17 Reality check (next decision)

**(a) Theoretical basis.** The class probabilities are translated into a distribution of the rate after the
2026-12-04 decision, so the forecast can be scored against the actual rate.
Source: UNKNOWN, needed from the team.

**(b) Exact Step-by-Step Calculation (Code Verification: `src/prereg.py`).**

1. `step_distribution`: empirical shares of step sizes (base_rate_after − base_rate_before) within past cuts and
   hikes; Hold = step 0.
2. `rate_distribution`: mass at (current rate + step) = P(class) × share(step | class).
3. Expected rate = Σ rate·mass; `quantile` gives the median and the 10%/90% quantiles (80% interval).
4. Snapshot (`artifact.reality_check`): current rate 15.75 (2026-10); expected rate 15.597; median 15.75;
   80% interval [15.25, 15.75]; Always Hold benchmark 15.75. Linked forecast-log row logged at
   2026-11-12T17:36:12+00:00.
5. After the decision, `score_reality_check` computes RPS of the class forecast, RPS of Always Hold, pinball losses
   at q = 0.1, 0.5, 0.9, and whether the rate is inside the 80% interval. The error analysis is written by a person
   (`[FILL IN]`).

---

## 4. Verification

### 4.1 What was reproduced for this document

`python run.py regression` (`src/regression.py:main`) re-fits the main ordered logit in memory with
`src/model.py:_fit_ordered` on the estimation rows of the artifact and compares, line by line, each estimate, HC0 SE
and p-value of the 8 parameters, the log-likelihood and the estimation rows. Tolerance: 1e-6 for estimates and the
log-likelihood (`replication_tolerance.coefficients_absolute`); SEs and p-values also pass within the
cross-platform tolerance of `src/check.py` (D32). It writes nothing.

Result when run for this document: **Summary: 26 PASS, 0 FAIL — RESULT: PASS**
(8 parameters × 3 values + log-likelihood + estimation rows = 26).

Other internal reproduction: M0 in `src/robust_eval.py` reproduces the main holdout RMSE to 3.6e-7 (3.14, step 6).

### 4.2 Tests (not run for this document)

**The tests and the acceptance checks were not run for this document.** `python run.py acceptance` calls
`python run.py update` (check A01), and `update` was excluded for this task. The test suite is
`python -m pytest -q` (`pytest.ini`); its files are:

`test_acceptance.py`, `test_acceptance_list.py`, `test_advanced_diagnostics.py`, `test_backtest_ui.py`,
`test_carry_corridor.py`, `test_class_metrics.py`, `test_dashboard_view.py`, `test_data_contract.py`,
`test_decision_rule.py`, `test_defence.py`, `test_docs.py`, `test_drill.py`, `test_external_data.py`,
`test_facts.py`, `test_forecast_desk.py`, `test_forecast_log.py`, `test_forecast_rounds.py`, `test_hashing.py`,
`test_ingest.py`, `test_layout.py`, `test_ledger.py`, `test_model.py`, `test_model_card.py`,
`test_mvp_pipeline.py`, `test_ovb_check.py`, `test_partner_context.py`, `test_patterns.py`,
`test_period_probabilities.py`, `test_prereg.py`, `test_regression.py`, `test_report.py`, `test_robust_eval.py`,
`test_site.py`, `test_site_interactivity.py`, `test_story.py` (35 files; helpers `conftest.py`, `_tolerance.py`).

### 4.3 Acceptance checks (`tests/acceptance.md`, implementation `src/acceptance.py`)

| ID | Check | How |
|---|---|---|
| A01 | Clean machine, offline, one command | `python run.py update` on a copy exits with code 0; no network |
| A02 | A value after the cutoff does not move the output | naive, AR(1), ARIMA forecasts with altered post-cutoff data are identical |
| A03 | Same code on USD/KZT without edits | `usd_kzt` goes through `load_series → backtest → forecast`; PENDING DATA while the file is a template |
| A04 | Seasonal series compared with seasonal naive | benchmark of seasonal series in `forecast_desk` = `seasonal_naive` |
| A05 | Forecast log committed before the release | first commit of each `docs/forecast_log.csv` row is earlier than the decision date (`git log -S`) |
| A06 | Live change of one setting with explanation | loss ratio 1 → 3 changes the threshold 0.5 → 0.25 = 1/(1+3) |
| A07 | Tracing a site number through ledger, code and model | `python run.py trace n:rmse_ratio` is consistent |
| A08 | prereg unchanged after the freeze | `python run.py prereg-check` |
| A09 | Site at 360 px and within the speed budget | `tests/test_site.py`: viewport and widths, load < 3 s, alt, no CDN, no placeholders |
| A10 | Clean clone passes all tests | `python -m pytest -q -k "not check_01"` on a copy |
| A11 | Reserved: instructor announcement on Update Drill day | — |
| A12 | Reserved: instructor announcement on Update Drill day | — |

Statuses of A01–A12 were not produced for this document.

---

## 5. Limitations

Sources: `README.md` (Limitations), `docs/model_card.md` (Пределы), `outputs/`, `model/artifact.json`.

1. **No distinguishable result against Always Hold.** The model meets the pre-specified criterion (RMSE ratio
   0.995, below 1), but the 95% block-bootstrap interval (0.780 to 1.335) contains 1 and the HLN-corrected DM test
   gives p = 0.961. On 18 holdout decisions the model cannot be told apart from Always Hold in either direction.
2. **Same realized loss as the benchmarks.** Under the assumed loss matrix the decision rule's average holdout loss
   is 0.389 for the model, for Always Hold and for the class frequencies.
3. **Weak per-class skill.** Merton CP of the model is 0.125 (Always Hold 0): it catches 1 of 4 cuts and 0 of 3 hikes
   (exploratory, post-holdout).
4. **Small sample.** 71 estimation and 18 holdout decisions; the holdout has 3 hikes and 4 cuts. MDEs are large
   relative to the estimates (`outputs/power_note.md`).
5. **Signs against expectations.** All six slopes were expected to be positive; three are negative — imports,
   corporate_lending and consumption — and none of them is significant (the sign rule therefore does not fire).
6. **One significant factor, and it is fragile.** household_lending is the only slope significant after Holm
   (p = 0.047). Its transformed series fails both ADF (p 0.133) and KPSS (p 0.010). In RB09 (differenced
   non-stationary factors) it loses significance (Holm p = 0.452).
7. **Robustness.** Only RB04 (3-month inflation average) passes both robustness criteria (same signs and same
   benchmark conclusion); the other eight do not.
8. **Parameter instability.** The LR test of equal slopes for 2015–2019 vs 2020+ rejects stability (LR 16.11,
   p = 0.013; 31 and 40 decisions).
9. **The holdout is not untouched.** It overlaps an earlier exploratory backtest; 1 of its 18 decisions
   (2026-10-27) took place after the specification was dated (2026-10-16), the other 17 had been seen in earlier
   runs. The split rule moves the windows when data are appended.
10. **Release-lag assumption.** Factors use decision month − 2; real publication lags are unknown, so look-ahead is
    not excluded (README: for 89 of 89 decisions for exports and imports, 15 of 89 for consumption;
    `outputs/release_lag_check.md`). RB06 (lag 1) gives ratio 1.224, RB07 (lag 3) 0.990; neither survives.
11. **Omitted factors.** The NBK statement of September 2026 names inflation expectations, GDP, the tenge exchange
    rate, US monetary policy and the oil price; none is a factor of the frozen model or a tested control
    (`docs/model_card.md`, "Factors the NBK names but the model does not contain").
12. **Irregular sampling and no vintages.** Observations are NBK meeting dates, not equally spaced; serial-correlation
    and unit-root tests assume regular spacing. Factors are current-vintage values; revisions are not tracked. Trade
    is in USD and lending in KZT, so growth rates also carry exchange-rate and price effects.
13. **Diagnostics that pass.** For balance: joint LR 14.35, p = 0.026 (slopes jointly non-zero at 10% and 5%);
    Ljung–Box at lag 10, Q = 18.20, p = 0.052 (borderline); all VIF below 5 (max 2.54); Brant-type test p = 0.097.

---

## 6. Future extensions (only what is already written in the repository)

- **Text analysis of NBK press releases** (`docs/related_work.md`, with reference to Zholdas & Sharif, 2023).
- **Nonlinear models only if they beat the benchmark** (`docs/related_work.md`).
- **Candidate improvements under the out-of-sample protocol** (`docs/development_plan.md` (d)): policy inertia
  (previous decision, ex-post real rate, inflation change), a ridge penalty, and extra factors such as the KZT
  exchange rate and the oil price (not yet in the data; sources to be recorded in `docs/facts_to_fill.csv`).
  Exploration only by rolling-origin evaluation inside the estimation sample, never on the holdout.
- **Promotion rule** (`docs/development_plan.md` (e), a PROPOSAL awaiting the owner's approval; approval status
  UNKNOWN): after at least K = 8 prospective decisions, a candidate is promoted only if its mean RPS is lower than
  that of the frozen model, Always Hold and class frequencies, its RMSE ratio vs Always Hold is below 1, and the 95%
  bootstrap interval of its RPS difference vs the frozen model lies entirely below 0. Every promotion is recorded as
  a deviation in `docs/deviations.md` (f).
- **USD/KZT series in the forecast desk** once the data file is filled (acceptance A03, PENDING DATA).

---

## 7. What could not be confirmed

1. **Academic sources for standard methods.** There is no reference in `docs/references.md` or
   `docs/related_work.md` for: HC0 sandwich covariance, delta method, Holm procedure, likelihood-ratio tests,
   Brant-type test, ADF, KPSS, Ljung–Box, VIF, Diebold–Mariano and the HLN correction, RPS, Brier score, log score,
   moving-block bootstrap, ridge penalty with time-series CV, exponential smoothing and ARIMA, pinball loss, MDE /
   power formula, expected-loss decision rule. Source: UNKNOWN, needed from the team.
2. **Harvey, Leybourne and Newbold (1997).** Mentioned in the docstring of `src/robust_eval.py:dm_test`; not in
   references.md; needs confirmation.
3. **Iglewicz and Hoaglin (1993).** Mentioned in the docstring of `src/robust_eval.py` (anomaly screen); not in
   references.md; needs confirmation.
4. **"Overlapping growth rates".** The team has not formulated this limitation anywhere in the repository. The
   closest text is `docs/model_spec.md:95-96` (persistence of 12-month growth rates and the I(0) design assumption,
   which the unit-root tests do not fully support). Not included in section 5.
5. **Series-forecast module on the site.** No section of `src/site_build.py` built from `forecast_desk` was found;
   results only in `outputs/desk/forecast_desk.md`.
6. **Test and acceptance statuses.** Not run for this document (`acceptance` calls `update`, excluded for this
   task). Only `python run.py regression` was run (26 PASS, 0 FAIL).
7. **Git tag `prereg-freeze-2026-11`.** Could not be checked: the working copy used for this document is not a git
   repository. The freeze is confirmed only by `prereg/freeze.json` / `artifact.prereg` (frozen_on 2026-11-13,
   unchanged: true).
8. **`tests/test_vintages.py`.** The docstring of `src/vintages.py` refers to it, but no such file exists in
   `tests/`.
9. **Historical decision dates.** Source UNKNOWN (`README.md`, Declared borrowing; `TODO_HUMAN.md`).
10. **Loss values.** `config/decision_losses.json` marks them as an unconfirmed user assumption; the decision
    itself is "ждёт подтверждения человека".
11. **Units and release lags of the raw series.** UNKNOWN for every file (`README.md` Limitations;
    `artifact.units`).
