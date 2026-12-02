# Monetarot: Literature Review

## 1. Introduction and scope

Monetarot models each National Bank of Kazakhstan (NBK) base-rate decision as one of three ordered classes (Decrease, Hold, Increase) using an ordered logit on six domestic factors, and scores it against an Always Hold benchmark. This review covers the eight sources the project uses: five in the technical note (Taylor, 1993; van den Hauwe, Paap, & van Dijk, 2013; Turkay, 2017; Kwizera, 2024; Yoon & Fan, 2024) and three added later (Kim, Mizen, & Thanaset, 2006; Zholdas & Sharif, 2023; the NBK statement of September 2026).

What was checked, stated plainly: Kim et al. (2006) and the NBK statement were read in full. For the five technical-note sources the claim-level check covers the RePEc abstract only (an AI-assisted lookup, not yet confirmed by the team), and Zholdas and Sharif (2023) was read in its repository abstract; the full texts of these six were not read. Where the literature used by the project says nothing on a point, this review says so instead of filling the gap.

## 2. Policy rules and central-bank reaction functions

Taylor (1993) is the standard benchmark: a policy rate that responds systematically to inflation and to real economic activity. Monetarot borrows only this idea, that a decision should be explained by a small set of economic conditions. It does not estimate a Taylor rule: the frozen model has inflation but no output-gap variable.

Two emerging-market studies widen the list of drivers. Kwizera (2024) studies 18 emerging economies (quarterly, 2000Q1 to 2017Q4) with GMM, pooled OLS and fixed effects, and finds that inflation and the output gap matter alongside external financial conditions and commodity prices. Turkay (2017) studies 15 inflation-targeting emerging economies with dynamic common correlated effects and country-specific coefficients, using the inflation deviation, the output gap, the real exchange rate, external financial conditions and financial stability. Two consequences follow for Monetarot. First, reaction functions differ across countries (Turkay, 2017), which is the reason the project estimates an NBK-specific model instead of borrowing coefficients. Second, neither study's list of drivers is fully in the frozen model: the output gap, the real exchange rate, external financial conditions and commodity prices are not among its six factors. This is the omitted-variable exposure discussed in Section 5.

## 3. Ordered models for forecasting rate decisions

Van den Hauwe, Paap, and van Dijk (2013) forecast Federal Reserve target-rate decisions with a dynamic ordered probit: 157 FOMC decisions from 1990-01 to 2008-06, 33 predictors, and 82% of decisions classified correctly out of sample in 2001 to 2008 (abstract-level check). Kim, Mizen, and Thanaset (2006) apply a dynamic ordered probit with three outcomes (increase, decrease, no change) to Bank of England decisions. Because "no change" dominates, the share of correct forecasts can mislead, so they use Merton's measure (CP), on which a stopped-clock strategy scores zero. Their out-of-sample forecasts use an expanding window (read in full).

Monetarot follows this line in three places: the three ordered outcomes, an ordered link rather than unrelated classes, and a benchmark that always predicts the dominant class (Always Hold), scored with Merton's CP and not only with accuracy. It differs in one: the frozen model is a static ordered logit on six factors, with no lagged-decision term. The project's own earlier failure shows why the benchmark matters. A logistic regression and a random forest on factor levels predicted Decrease for all 16 test decisions, with accuracy 0.188 against 0.625 for Always Hold.

Yoon and Fan (2024) forecast the direction of Fed decisions with an ordinal forest, a random-forest method for ordered outcomes, with 45 predictors from 1994-01 to 2022-06 (abstract-level check). The project does not use it. Nonlinear models would be considered only if they beat the benchmark (docs/related\_work.md).

## 4. Kazakhstan: the NBK and its own communication

Zholdas and Sharif (2023) work on NBK press releases, treating the residuals of a Romer-Romer-style regression as monetary policy shocks. English-language releases show no significant effect on market expectations, Russian-language ones do (repository abstract only; the full text is gated). Monetarot does not use text, which is listed as future work.

The NBK statement of September 2026 (read in full) is the project's only primary source on what the NBK says it looks at. The model carries two of the factors it names, inflation and, through retail trade, consumption. Five are not in the frozen model: inflation expectations, GDP as a separate factor, the tenge exchange rate, US monetary policy and the oil price (config/nbk\_statement\_drivers.json; docs/model\_card.md). The statement's overall tone is that "the scope for further rate cuts is limited".

## 5. Omitted variables: what the literature says and what was tested

The literature above supports the worry that a six-factor model leaves out drivers: external financial conditions, commodity prices, the real exchange rate and the output gap are all in the sources (Kwizera, 2024; Turkay, 2017). The project has no test that proves the size or sign of any omitted-variable bias. What it has is an exploratory check (outputs/ovb\_check.md, added on 2026-11-16 after the holdout had been seen) that adds three external rates to the six factors, one at a time and all together: the Bank of Russia key rate, the China policy rate (BIS), and the ECB deposit facility rate.

| Added control | Control estimate (p) | Household lending slope (p) | Holdout RMSE ratio to Always Hold |
| --- | --- | --- | --- |
| none (frozen model) | not applicable | 0.070 (0.008) | 0.995 |
| Russia key rate | -0.366 (0.000) | 0.080 (0.005) | 1.674 |
| China policy rate | 2.665 (0.109) | 0.127 (0.003) | 1.360 |
| ECB deposit rate | -1.146 (0.000) | 0.141 (0.000) | 1.295 |
| all three | see ovb\_check.md | 0.121 (0.019) | 1.507 |

Three readings, all descriptive. The Russia and ECB rates are significant in the estimation sample and the China rate is not. Household lending stays significant in every specification. Adding any control makes the holdout result worse than the frozen model, so the controls do not improve out-of-sample performance. The frozen model, its holdout verdict and the pre-registration did not change. Why these three, from the project's own data: in 2025 Kazakhstan's exports went to Italy (19.8%), China (19.2%), Russia (10.3%) and the Netherlands (7.6%), so Russia and China together take 29.5% and the two named euro-area partners 27.4% (data/raw/external/kz\_export\_shares\_2025.csv); the ECB deposit rate stands for the euro area. Russia and China are also the two partners of the carry-trade corridor (src/carry\_corridor.py). Why Russia appears in the estimates and China does not: in the sample there are 55 changes of the Russian key rate (19 rises, 36 cuts) but only 15 changes of the Chinese policy rate, all cuts (model/extensions/partner\_context.json), so the Chinese series has little variation to estimate from, and its coefficient is not significant (p = 0.109) while the Russian and ECB ones are (p = 0.000 at three decimals). This is a statement about the data, not proof that China matters less to the NBK. The Russian coefficient is also negative, which a simple follow-the-neighbour story would not predict, and the project gives no mechanism for that sign.

## 6. Evaluation of forecasts

Of the project's sources, only Kim et al. (2006) speaks to evaluation: accuracy is misleading when one class dominates, and Merton's CP is the corrective. The other measures the project reports (ordinal ranked probability score, multiclass log score, the Diebold-Mariano test with the Harvey-Leybourne-Newbold correction, block bootstrap) have no source in the project's reference list. They are listed with their standard references in the methodology document and need the team's confirmation.

## 7. What the literature does not cover

- Kazakhstan-specific ordered-choice forecasting of NBK decisions: none of the eight sources does it.
- Publication lags and revisions of Kazakh macro data: not covered by any source; the project assumes decision month minus 2 and flags the real lags as UNKNOWN.
- Why the Russian key-rate coefficient is negative: no source in the project explains it, and the check is exploratory.

## 8. Summary: connecting the literature to Monetarot

| Research area | Core papers | Role in Monetarot |
| --- | --- | --- |
| Policy rules | Taylor (1993) | Idea that decisions respond systematically to inflation and activity; no Taylor rule is estimated |
| Emerging-market reaction functions | Kwizera (2024); Turkay (2017) | Reason for an NBK-specific model; source of drivers not in the six factors (output gap, real exchange rate, external financial conditions, commodity prices) |
| Ordered models of rate decisions | van den Hauwe, Paap, & van Dijk (2013); Kim, Mizen, & Thanaset (2006) | Ordered outcomes and a dominant-class benchmark; Merton's CP instead of accuracy alone |
| Machine-learning forecasts of decisions | Yoon & Fan (2024) | Not used; nonlinear models only if they beat the benchmark |
| Kazakhstan and NBK communication | Zholdas & Sharif (2023); NBK statement, September 2026 | Primary source on what the NBK names; text analysis left as future work |
| Omitted variables | Kwizera (2024); Turkay (2017); project check in outputs/ovb\_check.md | Motivates the exploratory check with Russia, China and ECB rates; the project's own test, not a literature result |

## 9. References

Kim, T.-H., Mizen, P., & Thanaset, A. (2006). *Forecasting changes in UK interest rates* (Granger Centre Discussion Paper No. 06/06). University of Nottingham. https://www.nottingham.ac.uk/research/groups/grangercentre/documents/06-06.pdf

Kwizera, P. A. (2024). Monetary policy reaction function in emerging economies: An empirical analysis. *Cogent Economics & Finance, 12*(1), Article 2411768. https://doi.org/10.1080/23322039.2024.2411768

National Bank of Kazakhstan. (2026, September 4). *Statement: Base rate* (statement by the Governor, Astana; posted by the Bank for International Settlements 22 September 2026). https://www.bis.org/speeches/20260922-statement-base-rate-national-bank-kazakhstan

Taylor, J. B. (1993). Discretion versus policy rules in practice. *Carnegie-Rochester Conference Series on Public Policy, 39*, 195-214. https://doi.org/10.1016/0167-2231(93)90009-L

Turkay, M. (2017). Heterogeneity across emerging market central bank reaction functions. *Central Bank Review, 17*(3), 111-116. https://doi.org/10.1016/j.cbrev.2017.06.002

van den Hauwe, S., Paap, R., & van Dijk, D. (2013). Bayesian forecasting of federal funds target rate decisions. *Journal of Macroeconomics, 37*, 19-40. https://doi.org/10.1016/j.jmacro.2013.05.001

Yoon, J., & Fan, J. (2024). Forecasting the direction of the Fed's monetary policy decisions using random forest. *Journal of Forecasting, 43*(7), 2848-2859. https://doi.org/10.1002/for.3144

Zholdas, S., & Sharif, A. (2023). *Central bank text shocks, monetary surprises, and inflation expectations in Kazakhstan* \[Master's thesis, Nazarbayev University Graduate School of Business\]. https://nur.nu.edu.kz/handle/123456789/8174

**Open checks before submission:** (1) the DOI of Taylor (1993), 10.1016/0167-2231(93)90009-L, was confirmed on 2026-12-01 against a Scilit record; the DOI of Turkay (2017) was not shown on its RePEc page and must be checked by the team; (2) for Kwizera, Taylor, Turkay, van den Hauwe et al. and Yoon and Fan only abstract-level records were checked (RePEc, 2026-12-01: sample, method and period match the text of Sections 2 and 3), so each claim in Sections 2 to 3 must be matched with the full text; (3) Zholdas and Sharif is abstract-only because the full text is gated.
