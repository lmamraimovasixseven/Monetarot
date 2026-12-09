# Final criteria check (Week 15 Final)

Audit of the repository and the built site against the Final Capstone brief (F1 to F6), repeated on 2026-12-10 on branch
`final-polish` after the hand-in changes (D95 to D97). Status: **OK** (met, with the evidence named), **PARTIAL** (present
but incomplete), **MISSING** (absent). The last column names what is still open. Counts and values are not written here:
they live in the ledger and the generated files named in the evidence column. The audit before the final polish (D89) is in
the git history of this file.

## Home page story (F1, F2)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Seven beats in order (decision, tension, evidence, forecast, mechanism, risk, ask) | `site/index.html` sections `#step-1` to `#step-7`, built by `src/site_build.py` (`index_page`); order and placement tested in `tests/test_site.py::test_home_page_follows_the_render_placement` and `tests/test_story.py` | OK | — |
| Usefulness Test answers on the front page (Decision, Without you, Change with threshold, Cost of error, Who benefits) | `#usefulness-test` in beat 1 of `site/index.html`, five labelled answers (D90); `tests/test_final_story.py` | OK | — |
| At most three charts in beat 3, each with an action title that states a conclusion | Beat 3 holds the track-record chart, the contributions chart and the RPS chart, each captioned with a sentence; `tests/test_site.py::test_show_it_home_page_has_no_placeholders_or_apologies` caps the page at three charts plus two motion dials | OK | — |
| Action titles on every chart of the site | Every figure has a title that states a conclusion, chosen by the plotted values (D97); the opening ring has its conclusion written inside the ring; `tests/test_site_charts.py::test_every_chart_has_an_action_title` | OK | — |
| Benchmark and record on past occasions on the home page | `#forecast-glance` in beat 4, visible in the story view (D90) | OK | — |
| A control the reader can change | Scenario lab and scenario control in beat 5 (`#scenario`, `#scenario-lab`), loss-ratio slider in beat 2 (`#ratio`) | OK | — |
| Risk beat: where we were wrong and how we would notice early | `#past-miss` in beat 6 (D91), next to the look-ahead box, the data-anomaly warning, the falsification table and the stability test | OK | — |
| The ask with the threshold that changes the answer | Beat 7: "Do not extend duration", and "The answer changes if the probability of a cut rises above … or if a missed cut becomes more than … times as costly as a false extension" (ledger `decision:binary_threshold_p_cut`, `decision:switch_ratio_miss_to_false`) | OK | — |
| Front page understandable in about two minutes | Hero, card hub, then the story with "Story view" (one headline and two plain sentences per step) | OK | — |

## Forecast honesty (F3)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Limits section naming a past failure | `site/methods.html` and beat 6: the holdout was partly seen in early runs and there was no preregistration before the analysis (D15); parameter instability fails | OK | — |
| Red-team responses on the site | `site/redteam.html` and `docs/redteam_response.md` state that no external memo was provided and show the limits of the model card as a self-review, labelled as such (D95) | PARTIAL | No external memo was provided; if one arrives, an answer to each point |
| Reality Check post-mortem | `forecasts.html#reality-check`: factual summary (D91) and the authors' analysis supplied by the owner (`docs/reality_check_analysis.md`, D96), checked against the data files at every build | OK | The `[FILL IN]` inside `data/processed/forecast_scores.json` and `outputs/forecast_scores.md` stays, by the owner's instruction |
| Forecasts logged before decisions | `docs/forecast_log.csv` (append-only), `python run.py forecast-log`, acceptance check A05 | OK | — |

## Product and engineering (F4)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Public URL | README "Web addresses": GitHub Pages and Render; the GitHub Pages address answered HTTP 200 on 2026-12-09 | OK | The address serves the build of `main`; this branch is local until the team pushes it |
| Readable at 360 px | No horizontal scroll at 360 px (`tests/test_site.py`, `tests/test_site_hero.py`, `tests/test_site_lang.py`); no chart label is clipped at 360 or 1280 px in English, Russian or Kazakh (`tests/test_site_charts.py::test_no_chart_label_is_clipped`, D97) | OK | Chrome only; not tried on a real phone |
| Loads under 3 seconds | `tests/test_site.py::test_home_page_loads_within_the_budget`, `config/site_budget.json`; measured on a local server with compressed files: under 3 seconds on a slow connection with a normal processor; on an emulated slow phone the page shows content within a second, but its load event can come after 3 seconds | PARTIAL | A measurement of this version on the published address, after the merge |
| Colour-blind-safe palette | Okabe–Ito class colours with ▲ ■ ▼ marks and labels; simulation of three deficiencies in `tests/test_site_access.py` (D92) | OK | — |
| Alt text on charts | Each chart is described by its title and label in three languages, checked in Chrome's accessibility tree (`tests/test_site_access.py`, D92) | OK | Not tried with a real screen reader |
| Data downloads | `site/data.html` links the raw series, the processed panels, the evidence ledger, the forecast ledger and the forecast log as CSV (`site/data/`) | OK | — |
| Methods and limits page | `site/methods.html` | OK | — |
| Run it yourself page | `site/run.html` | OK | — |
| Sources credited | `site/sources.html`, `data/raw/SOURCES.md` | OK | — |
| Team named | `site/team.html`; the authors' line in the footer of every page (D88) | OK | — |
| One command rebuilds everything | `python run.py update` (also `make update`) in README "Regenerate all outputs"; acceptance check A01 | OK | — |
| `tests/acceptance.md` | The implemented checks (`src/acceptance.py`, `python run.py acceptance --clone`) and two rows reserved for the checks announced at the Update Drill; `tests/test_acceptance_list.py` keeps the list and the code equal | OK | — |
| README: published URL, one command, team, root documents | `README.md` from `docs/README.template.md`: address, one command, team, root documents, structure (D94) | OK | — |
| `AI_USE.md`, `CONTRIBUTIONS.md`, `DECLARATION.md` | Root files generated by `python run.py root-docs` from `docs/`; the declaration is signed by both members | OK | — |
| Every figure traces to a ledger row | Every underlined number opens its row of `ledger/evidence_ledger.csv` (`tests/test_site.py::test_every_number_on_the_site_has_a_ledger_row`; `python run.py trace <id>`). Every page with other numbers names their files at its foot, and the scores of the logged forecasts name theirs next to the number (D97, `tests/test_site_charts.py`) | PARTIAL | No ledger row, because `model/artifact.json` stores the row count and the hash of the ledger and was locked: the RPS and RMSE of the scored forecast and of Always Hold, the outcome and its distance from the expected rate in the authors' analysis, the z-scores and percentages of the data-anomaly warning. Plain text although the value has a row or a file: the counts of the card hub, the "Why these probabilities?" notes, the stability p-value, the slider readouts, sentences quoted from the artifact on Evidence, Methods and limits and the self-review, the monthly tables of the corridor page |
| No hard-coded decision date | `tests/test_site_hero.py::test_hub_types_no_date_and_reads_its_numbers_from_the_files`, `tests/test_site_next_decision.py` | OK | — |

## Update Drill and defence (F5, F6)

| Criterion | Evidence in the repo | Status | What is needed |
|---|---|---|---|
| Update runbook | `docs/RUNBOOK_data_update.md`, `docs/UPDATE_DRILL.md`, rehearsal checklist `docs/update_drill_rehearsal.md` (D93), `python run.py needs`, `python run.py compare` | OK | A rehearsal by the team |
| Number trace for the defence | `docs/defence_trace.md`, generated by `python run.py defence` (D93); `python run.py trace <id>` | OK | — |
