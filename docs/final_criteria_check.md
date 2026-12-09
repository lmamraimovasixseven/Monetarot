# Final criteria check (Week 15 Final)

Gap audit of the repository and the built site against the Final Capstone brief (F1 to F6), made on 2026-12-09 on branch
`final-polish` before any change of the final polish (D89). Status: **OK** (met, with the evidence named), **PARTIAL**
(present but incomplete), **MISSING** (absent). "What is needed" names the gap, not a fix; the later phases of the final
polish (D90 to D94) record what was changed. Counts and values are not written here: they live in the ledger and the
generated files named in the evidence column.

## Home page story (F1, F2)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Seven beats in order (decision, tension, evidence, forecast, mechanism, risk, ask) | `site/index.html` sections `#step-1` to `#step-7`, built by `src/site_build.py` (`index_page`); order and placement tested in `tests/test_site.py::test_home_page_follows_the_render_placement` and `tests/test_story.py` | OK | — |
| Usefulness Test answers on the front page (Decision, Without you, Change with threshold, Cost of error, Who benefits) | Beat 1 of `site/index.html` has the decision sentence, the threshold sentence ("you extend duration only if the probability of a cut is above …") and a labelled list `#usefulness` with three of the five answers (Cost of error, Without this note, Who benefits); the full Usefulness Test, with "Change", is on `site/methods.html` (from `docs/decision_memo.md`, `src/decision_rule.py`) | PARTIAL | One compact block on the front page with all five answers labelled, "Change" with its threshold |
| At most three charts in beat 3, each with an action title that states a conclusion | Beat 3 holds the track-record chart, the contributions chart and the RPS chart, each captioned with a sentence; `tests/test_site.py::test_show_it_home_page_has_no_placeholders_or_apologies` caps the page at three charts plus two motion dials | OK | — |
| Action titles on every chart of the site | Sentences on every chart of `evidence.html` and on five of the six charts of `corridor.html` | PARTIAL | The two home dials (gauge and ring) carry labels ("Policy pressure score", "Logged forecast for …"); the first chart of `corridor.html` is a label ("Partner rates next to the NBK base rate, …"); the diagram of `methods.html` has no caption |
| Benchmark and record on past occasions on the home page | Beat 4 headline (cannot be distinguished from always predicting a hold), the holdout comparison and the logged-and-scored forecast in the "Why these probabilities?" details of beat 4 | PARTIAL | The record of the scored forecast sits inside a collapsed details block; it is not visible in the story without opening it |
| A control the reader can change | Scenario lab and scenario control in beat 5 (`#scenario`, `#scenario-lab`), loss-ratio slider in beat 2 (`#ratio`) | OK | — |
| Risk beat: where we were wrong and how we would notice early | Beat 6: look-ahead box, data-anomaly warning, falsification table, parameter instability (FAIL), holdout not untouched (D15), omitted-variable check | PARTIAL | Beat 6 names past failures of method, but not the one scored forecast, where Always Hold scored lower than the model; no line on how a failure would be noticed early (the forecast log and its scoring) |
| The ask with the threshold that changes the answer | Beat 7: "Do not extend duration", and "The answer changes if the probability of a cut rises above … or if a missed cut becomes more than … times as costly as a false extension" (ledger `decision:binary_threshold_p_cut`, `decision:switch_ratio_miss_to_false`) | OK | — |
| Front page understandable in about two minutes | Hero, card hub, then the story with "Story view" (one headline and two plain sentences per step) | OK | — |

## Forecast honesty (F3)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Limits section naming a past failure | `site/methods.html` and beat 6: the holdout was partly seen in early runs and there was no preregistration before the analysis (D15); parameter instability fails | OK | — |
| Red-team responses on the site | `site/redteam.html` and `docs/redteam_response.md` state that no external memo was provided and show the limits of the model card as a self-review, labelled as such (D95) | PARTIAL | No external memo was provided; self-review shown and labelled as such |
| Reality Check post-mortem | Scores of the forecast for the decision of 2026-12-04 in `data/processed/forecast_scores.json` and `outputs/forecast_scores.md`; frozen forecast in `model/artifact.json#/reality_check`; the written analysis is the placeholder `"[FILL IN: …]"` (`error_analysis`) | MISSING | A factual post-mortem from the stored numbers (Phase 3); the authors must read and edit it |
| Forecasts logged before decisions | `docs/forecast_log.csv` (append-only), `python run.py forecast-log`, acceptance check A05 | OK | — |

## Product and engineering (F4)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Public URL | README "Web addresses": GitHub Pages and Render; the GitHub Pages address answered HTTP 200 on 2026-12-09 | OK | The address serves the build of `main`; this branch is local until the team pushes it |
| Readable at 360 px | `tests/test_site.py`, `tests/test_site_hero.py`, `tests/test_site_lang.py` (no horizontal scroll at 360 px) | OK | — |
| Loads under 3 seconds | `tests/test_site.py::test_home_page_loads_within_the_budget` (transfer size and a local load), `config/site_budget.json` | PARTIAL | Only a local load and a size-based estimate; no throttled measurement on record |
| Colour-blind-safe palette | Okabe–Ito class colours (`--class-increase`, `--class-hold`, `--class-decrease` in `src/site_assets/style.css`), ▲ ■ ▼ marks and labels next to every class | PARTIAL | No simulation of protanopia, deuteranopia and tritanopia on record |
| Alt text on charts | Every `<svg>` on every page has an `aria-label` or is `aria-hidden`; the labels are translated (`python run.py i18n-audit`) | PARTIAL | No test that the text states the conclusion or the values in all three languages |
| Data downloads | `site/data.html` links the raw series, the processed panels, the evidence ledger, the forecast ledger and the forecast log as CSV (`site/data/`) | OK | — |
| Methods and limits page | `site/methods.html` | OK | — |
| Run it yourself page | `site/run.html` | OK | — |
| Sources credited | `site/sources.html`, `data/raw/SOURCES.md` | OK | — |
| Team named | `site/team.html`; the authors' line in the footer of every page (D88) | OK | — |
| One command rebuilds everything | `python run.py update` (also `make update`) in README "Regenerate all outputs"; acceptance check A01 | OK | — |
| `tests/acceptance.md` | Exists: the implemented checks A01 to A10 (`src/acceptance.py`, `python run.py acceptance --clone`) and two rows reserved for the checks announced at the Update Drill; `tests/test_acceptance_list.py` keeps the list and the code equal | OK | Run it on a clean clone (Phase 4) |
| README: published URL, one command, team, root documents | README has the URLs, the one command and the project structure | PARTIAL | The team is not named; `AI_USE.md`, `CONTRIBUTIONS.md` and `DECLARATION.md` are not linked; the sentence "The static site is entirely in English" is out of date since D65 |
| `AI_USE.md`, `CONTRIBUTIONS.md`, `DECLARATION.md` | Root files generated by `python run.py root-docs` from `docs/`; the declaration is signed by both members | OK | — |
| Every figure traces to a ledger row | Every `data-ledger` id on every page is a row of `ledger/evidence_ledger.csv` (`tests/test_site.py::test_every_number_on_the_site_has_a_ledger_row`); `python run.py trace <id>` | PARTIAL | Some numbers on the home page are plain text without a ledger link: the counts of the card hub, the "Why these probabilities?" notes (the hold share, the band width, the LR p-value, the scores of the scored forecast), the data-anomaly z-scores, the stability p-value and the slider readouts. The RPS and RMSE of the scored forecast have no ledger row at all |
| No hard-coded decision date | `tests/test_site_hero.py::test_hub_types_no_date_and_reads_its_numbers_from_the_files`, `tests/test_site_next_decision.py` | OK | — |

## Update Drill and defence (F5, F6)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Update runbook | `docs/RUNBOOK_data_update.md`, `docs/UPDATE_DRILL.md`, `python run.py needs`, `python run.py compare` | OK | A rehearsal checklist for the five card types (Phase 5) |
| Number trace for the defence | `python run.py trace <id>`, acceptance check A07 | PARTIAL | One table from each home-page number to its ledger row, script and artifact key (Phase 5) |

## After the final polish (D90 to D94)

The tables above are the audit before the changes. This table gives the status of every row that was PARTIAL or MISSING; the
rows that were OK stay OK.

| Criterion | Status now | What changed, and what is still open |
|---|---|---|
| Usefulness Test answers on the front page | OK | `#usefulness-test` in beat 1, five labelled answers (D90) |
| Action titles on every chart of the site | PARTIAL | Open: the two dials of the home page, the first chart of `corridor.html` and the diagram of `methods.html` carry labels |
| Benchmark and record on past occasions on the home page | OK | `#forecast-glance` in beat 4, visible in the story view (D90) |
| Risk beat: where we were wrong and how we would notice early | OK | `#past-miss` in beat 6 (D91) |
| Red-team responses on the site | PARTIAL | No external memo was provided; self-review shown and labelled as such (`docs/redteam_response.md`, D95). If a memo arrives, each point will be answered on the page |
| Reality Check post-mortem | OK | Factual summary (D91) and, under it, the authors' analysis supplied by the owner (`docs/reality_check_analysis.md`, D96) on `forecasts.html#reality-check`; its numbers are checked against the data files at every build |
| Loads under 3 seconds | PARTIAL | Measured on a local server with compressed files: under 3 seconds on a slow connection with a normal processor; on an emulated slow phone the home page shows content within a second, but its load event can come after 3 seconds. Open: no measurement on the published address |
| Colour-blind-safe palette | OK | Simulation in `tests/test_site_access.py` (D92) |
| Alt text on charts | OK | Charts are described by their captions in three languages, checked in Chrome's accessibility tree (D92). Not tried with a real screen reader |
| README: published URL, one command, team, root documents | OK | `docs/README.template.md` (D94) |
| Every figure traces to a ledger row | PARTIAL | As above, and the scores in the track-record table of `forecasts.html`. A new ledger row would change `model/artifact.json`, which was locked |
| Number trace for the defence | OK | `docs/defence_trace.md`, generated (D93) |
