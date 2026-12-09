<!-- Сгенерированная копия docs/ai_use.md (`python run.py update`); править docs/ai_use.md. -->
# AI use disclosure

## Summary

We used AI tools to build this project. Below we list every tool, what it did and when we used it. We chose the topic, the data and the methods, and we are responsible for the result. The AI tools wrote most of the code and drafted most of the documents in `docs/`. We checked the sources and the references, and we wrote the technical note ourselves. The literature review and methodology documents of December 2026 were drafted by Claude and are being rewritten by us in our own words.

| Tool | What it did | When | Notes |
|---|---|---|---|
| Codex | First stage: reorganised the data folders, wrote the data cleaning code, and built the first version of the model and the website from our prompts. | UNKNOWN | Version UNKNOWN |
| GitHub Copilot, agent mode | Second stage, after Codex reached its usage limit: added more robustness checks (including the differenced-factors check RB09). | 2026-10-16 to 2026-10-17 | Version UNKNOWN |
| Claude Code in VS Code | Third stage: wrote the one-command start (`run.py`), the acceptance tests, the replication check (`src/check.py`), the reports and figures, the form for source facts, the README and the documents in `docs/`. Later sessions are listed below. | 2026-10-17 to 2026-12-02 | Version UNKNOWN |
| Claude, chat interface | Wrote and reviewed the prompts we sent to the coding assistants, explained the assignment, compared the project with the grading rubric, and helped organise the provenance and the documents. It suggested the wording of the mechanisms in `docs/model_spec.md`, the "new element" sentence, the planned claims for the references and additions to the demo questions, and it looked up the abstracts of the five references on RePEc (it did not read the full texts). In the chat session it also unpacked a copy of the project in its own sandbox, installed the requirements and ran the checks and the website there to verify them; it did not change the repository. | 2026-10-16 to 2026-10-19 | Version UNKNOWN |
| Claude, chat interface (second period) | Wrote prompts for Claude Code and checked the project against the course brief; drafted the literature review (`docs/literature_review.md`), the methodology documents and a defence-preparation section; derived the data-based argument for the loss function (`docs/loss_rationale.md`). It checked the DOIs and abstracts of the five references only against RePEc and Scilit records (it did not read the full texts); the DOI of Turkay (2017) was not confirmed. It did not change the repository itself. | 2026-11-12 to 2026-12-02 | Version UNKNOWN |

Persons responsible for checking AI output: Linara Mamraimova and Darina Baikazakova

## Traffic-light zones (course rule)

The same table as in `CONTRIBUTIONS.md`.

| Zone | Parts | Who did it | AI use |
|---|---|---|---|
| Red (no AI) | Quiz 2, individual defence, live checks on Update Drill day | Each member individually (Linara Mamraimova, Darina Baikazakova) | none allowed |
| Yellow (AI with checking and disclosure) | analysis, model, report and technical note | Darina Baikazakova: model specification, diagnostics, sections 3 and 4 of the note; Linara Mamraimova: sections 1, 2, 5 and 6 | Linara: Claude (chat) for analysis checks, drafting and prompt writing; all numbers checked against the evidence ledger. Darina: used AI to help find valid sources and to write code; model specification written in her own words; the tests and regression chosen and reviewed by her (as recorded in `CONTRIBUTIONS.md`). Literature review and methodology drafts of December 2026 were written by Claude (chat) from the project's own outputs and are being rewritten by us in our own words. Details in `AI_USE.md`. |
| Green (AI allowed, disclosed) | implementation, site, demo | Linara Mamraimova: prompted and reviewed the AI-written code (implementation, site, demo) | Claude Code, Codex, GitHub Copilot (see `AI_USE.md`) |

## What we did ourselves

- We chose the topic: NBK base-rate decisions. The course instructor suggested this idea at a lecture on 2026-10-07; there is no written proof of this suggestion.
- We chose the data series and extracted the CSV files in `data/raw/` by hand from the downloaded Excel files.
- We found the sources and wrote down their titles, links, publication dates, units and download dates (`docs/facts_to_fill.csv`).
- We decided which tests and which regression to use, guided by the literature (the literature review of October 2026 was written by the team).
- We accepted option 1 (direction flag) as the decision rule after the chat assistant compared the three options.
- We read and reviewed the results.
- We supplied the five references (`docs/references.md`) and checked that they exist and that their DOIs work. The December re-check of DOIs and abstracts was done by the assistant against RePEc and Scilit records only; we still have to confirm them by opening the papers, and the DOI of Turkay (2017) is still to be confirmed.
- We wrote the technical note (Word file) ourselves.

## What the AI did

- The coding assistants wrote the code: data pipeline, model and diagnostics, the website, tests and checks. We asked for it step by step with prompts.
- The chat assistant helped us write those prompts, read the assignment, audit the project against the rubric, and draft some wording (see the table above).
- The assistants drafted most of the documents in `docs/`, and we reviewed and edited them. The facts we typed into `docs/facts_to_fill.md` and `docs/facts_to_fill.csv` are ours; the technical note is ours; the October literature review is ours. The December documents `docs/literature_review.md` and the methodology documents were drafted by Claude and are being rewritten by us. All other documents in `docs/` were drafted by the assistants.

## The main prompts

The full text of every prompt and answer is in the chat export attached to this project. In short, the main prompts were:

1. Project rules (`AGENTS.md`): never invent numbers or sources, never edit raw data, keep estimation and the website separate, record all random seeds, report failures honestly.
2. Reorganise the repository and rebuild the processed data from the raw files by code only.
3. Build the model and write all results into `model/artifact.json`; build the website so it only reads that file.
4. Add falsification verdicts and robustness checks, and report the ones that fail.
5. Automate the ten acceptance checks, add a one-command start, an offline mode and a replication check.
6. Generate every table and figure for the note by code into `outputs/`, and rewrite the README.
7. Record the sources, dates, units and references in the repository.
8. Fill the decision rule, the release-lag limitation, the mechanisms, the new-element sentence and the reference checks in the project forms, and verify every claim against the repository first.

## Suggestions we rejected or changed

- We did not like the first design of the website and asked for a clearer one: probabilities in percent, the verdict on top, no large "DECREASE" label.
- The first multiple-testing correction covered the whole run and made a joint test look failed. We asked for it to be redefined for separate groups of tests.
- The first version showed "source unreachable" without making a real request. We asked for a real attempt with a short time limit, or a clear message when no source is configured.
- The "Always Hold" log score was shown as infinity. We replaced it with "undefined" and a note.
- A wrong download link for the consumption series and a wrong claim that it was an annual series were corrected after we checked the source page.
- We kept the main model as it was and did not replace it with the differenced version, because that version looked better on the holdout. It stays as a robustness check.
- The chat assistant first gave possible explanations for the negative signs of imports, corporate lending and consumption. We removed them, because those coefficients are not significant and we do not interpret them.
- The chat assistant first called the household lending result "borderline under a stricter correction" without running any such check. We removed this and wrote that no correction beyond Holm was run.
- The chat assistant's first "new element" sentence (a decision-rule panel and automated checks) did not match the assignment's definition, and its second version credited ordered-outcome models to papers we had not yet checked. We replaced it after the abstracts were looked up.
- We rejected the dark theme of the website and replaced it with the Editorial design.
- We did not confirm the loss matrix (it stays marked as a user assumption) and we did not confirm the glossary and the site budget thresholds; they are waiting for review.

## How we checked the work

Checks by people:
- We opened the source pages and wrote down titles, publication dates, units and download dates.
- We opened the five references and checked that they exist. The assistant looked up their abstracts; we confirm them by opening the papers.
- We read the results on the website and in the tables.

Automated checks (these run code against code and data; they do not replace a human review):

| Check | What it does |
|---|---|
| `python run.py test` | Unit, integration and acceptance tests; the run fails if any test changes repository files. |
| `python -m src.check` | Re-runs the data and model steps in a temporary folder and compares every number, figure and generated file with the committed ones, within the tolerance stored in `model/artifact.json`. |
| `python scripts/clean_install_check.py` | Creates a fresh virtual environment from the README steps, installs the requirements and starts the site. |
| `python scripts/scan_secrets.py` | Scans the repository and its history for secrets and personal data. |

## Where AI-written code lives

| Location | What it contains |
|---|---|
| `src/` | Data pipeline (`ingest.py`), model (`model.py`), website (`app.py`), reports and README (`report.py`, `readme.py`), source facts (`facts.py`), replication check (`check.py`), and the older classifier modules. |
| `tests/` | The pytest suite and the acceptance checks. |
| `scripts/` | The clean-install check, the secret scan and the loss-rationale script. |
| `run.py`, `Makefile` | The single entry point and the targets that call it. |
| `docs/templates/`, `docs/README.template.md` | Templates used to generate documents. |

Which assistant wrote which file: Codex wrote the first data code, model and website files (`src/ingest.py`, `src/hashing.py`, `src/model.py`, `model/artifact.json`, `src/app.py`); Copilot added robustness checks in `src/model.py` and `outputs/robustness_table.md`; Claude Code wrote the rest. This is our reading of the chat history; the commit history (`git log`) shows the details.

## Claude Code sessions

The first three rows were written by the assistant (Claude Code in VS Code; the session reported the model Claude Opus 5.5) at the owner's request in the course brief task. The rows from 2026-11-14 onward were written by Linara Mamraimova from her own recollection; "What the assistant checked" for those rows is what she reports having checked, not an independent record.

| Date | What was asked | What the assistant produced | What the assistant checked | Kept by the team |
|---|---|---|---|---|
| 2026-11-12 | Fix failing tests, make updates safe, instructor review items, forecast log | D27 to D31: release-lag edition rule, data-contract and append-only tests, jump screen in the data step, `run.py needs`, `run.py compare`, CI workflow, runbook, development plan, verdict wording, forecast logged for the next decision | full test suite and `python run.py check` after each phase; old versus new values read from the git tag | Kept everything (D27 to D31). The forecast for the next decision was left in the log unchanged. |
| 2026-11-12 | Fix CI on Linux and Windows | D32 to D34: cross-platform tolerance for standard errors and p-values, Newton fallbacks for RB02, the stability test and expanding windows, stable report lines | simulated early-stopping optimizers; estimated numbers compared with git HEAD | Kept everything (D32 to D34). Tolerances were compared with HEAD; no differences beyond tolerance were found. |
| 2026-11-13 | Bring the project to the course brief (blocks A to J) | D35 to D37: decision memo and loss function, evidence ledger, data audit, intervention calendar, preregistration and reality check, series-forecast module and traps, carry-trade corridor, patterns, static site and Pages workflow, one-command update, acceptance checks, update drill, defence questions, Quiz 2 sheet | tests after each block; JavaScript formulas compared with Python; every number on the site traced to the ledger | Kept almost everything. The loss matrix and the wording of the decision were not confirmed and stay marked as an assumption. The glossary and the site budget thresholds wait for review. |
| 2026-11-14 | Fix CI on Windows and Linux; move the dashboard from Render to a static site | D38 to D40 | CI green; the site opens | Kept everything. |
| 2026-11-15 | Translate the site into English; record look-ahead limits in the evidence ledger | D41 to D45 | no Russian leftovers on the pages; numbers match the ledger | Kept everything. |
| 2026-11-15 to 2026-11-16 | Add external series for the carry-trade corridor: Russia and China rates and CPI, exchange rates | D46 to D47 | sources and dates checked on the Bank of Russia, BIS and FRED sites | Kept everything, but the name of the Chinese rate was corrected: it is the LPR, not the 7-day repo. The BIS file was downloaded by Linara. |
| 2026-11-16 | Fill in the team page and the traffic-light zones from our answers | D48 to D49 | wording is ours and nothing was added | Kept everything. |
| 2026-11-16 to 2026-11-17 | Omitted-variable check with foreign rates, related work, class metrics | D50 to D53 | the main model and the frozen files were not changed | Kept as an exploratory check; the main model was not changed. |
| 2026-11-17 to 2026-11-20 | Make the site interactive, change the design, add the Russia/China/ECB page and the story format | D54 to D61 | every number on the site is clickable and leads to the ledger | The dark theme was rejected and replaced with Editorial. The glossary is not yet confirmed. |
| 2026-12-02 | Derive a data-based argument for the loss function; fill in documents | `docs/loss_rationale.md`, `scripts/loss_rationale.py`; edits to `docs/decision_rule.md` and the brief-coverage notes; documents of this disclosure | pytest 422 passed; prereg check PASS; frozen files unchanged | The loss matrix stays marked as a user assumption; the matrix was not changed. |
| 2026-12-05 | Make the static site feel alive by design only: motion with meaning, a what-if tool, a four-language switch | D63: pressure gauge, probability ring, partner orbit, pipeline ring and a header Pause/Play button (`src/site_motion.py`); D64: Scenario lab with six sliders on the stored model formula (`src/site_lab.py`), checked against `src/model.py`; D65: four-language switch (`src/site_lang.py`). **The Russian, Kazakh and Chinese translations in `src/site_lang_text.py` are AI-generated (Claude) and were not reviewed by a native speaker; the English text is authoritative.** | pytest and the prereg check after the phase; double build; browser run at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-06 | Record the outcome of the decision announced on 4 December 2026, score the logged forecast, log the next forecast, take the fixed decision date off the site, automate the next forecasts | D66: the outcome appended from the official NBK pages (`config/nbk_decision_dates.csv`, `docs/nbk_announcement_dates.csv`, two base-rate months), the logged forecast scored (`outputs/forecast_scores.md`); the frozen blocks of the preregistration and the desk restored from git HEAD after the model step; D67: the NBK dates of 2027 added to `config/forecast_rounds.json` from the official release and the forecast for the decision announced on 22 January 2027 logged by `python run.py forecast-log`; D68: the site names the next decision from the calendars and lists every logged forecast in a track record (`src/site_build.py`); **its new Russian, Kazakh and Chinese wording is AI-generated (Claude) and was not reviewed by a native speaker**; D69: `python run.py auto` (`src/auto_forecast.py`), the daily workflow `.github/workflows/next-forecast.yml` (written, not run) and `docs/auto_forecast.md`; D70: the untranslated-wording check made a warning outside `STRICT_I18N=1` | the official pages read and quoted; the four commands (root-docs, site, pytest, prereg-check) after the phase; estimated parameters, cut-points and the sample compared with git HEAD; the earlier rows of every append-only file unchanged | Not yet reviewed by the team. |
| 2026-12-06 | Design a memorable opening screen and a short guided story for the home page, design only, every value read from existing data | D71: the opening screen (`src/site_hero.py`, the D71 block of `src/site_assets/style.css`, `tests/test_site_hero.py`); D72: its visual design (the D72 block of `src/site_assets/style.css`); D73: its motion (the D73 blocks of `src/site_assets/style.css` and `src/site_assets/app.js`); D74: small screens, contrast and the four languages; **its Russian, Kazakh and Chinese wording is AI-generated (Claude) and was not reviewed by a native speaker**; D75: the short guided story of seven sections (`src/site_hero.py::story`), whose Russian, Kazakh and Chinese wording is also AI-generated and unreviewed | the four commands (root-docs, site, pytest, prereg-check) after each phase; screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-06 | Make the colour of each decision class the same across the whole site, design only | D76: Hold drawn in the grey of the charts and of the step-5 ring wherever it was blue (the opening-screen ring and legend, the probability bars, the story bars; `src/site_assets/style.css`); Decrease and Increase were already the same everywhere | the four commands (root-docs, site, pytest, prereg-check); the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-06 | Rebalance the opening screen and fit the top links on one row, design only | D77: the three opening sentences left-aligned at body size with a line of about 45 to 60 characters, the name and subtitle above them on the left, the ring in the middle and the facts with both buttons beside it (`src/site_hero.py`, `src/site_assets/style.css`); the top links on one row on wide screens and in an even grid of six columns where they do not fit | the four commands (root-docs, site, pytest, prereg-check); screenshots at 1920, 1440, 1280, 1024 and 360 px in the four languages; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: replace the long story of the home page by a hub of cards, design and wording only | D78: eight cards after the opening screen (`src/site_hero.py::hub`, the D78 block of `src/site_assets/style.css`), each a link to an existing step or page with one number read from the files; the story sections and their rail removed (`src/site_build.py`, `src/site_assets/app.js`); `tests/test_site_hero.py` checks the order, the links, the numbers, the verdict, the keyboard and the four languages; **the new Russian, Kazakh and Chinese wording is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: an easy way back on every page, design only | D79: a skip link on every page; on every page but the home page a sticky bar under the header with the breadcrumb back to the card hub and a Top button (`src/site_build.py::way_back`); the "On this page" list as a sidebar on wide screens and a folded menu on narrow ones, with h3 headings and made ids where a page has fewer than three h2 headings (`src/site_interactive.py::onpage_nav`), the D79 blocks of `src/site_assets/style.css` and `src/site_assets/app.js`; `tests/test_site_wayback.py`; **the new Russian, Kazakh and Chinese wording is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: Russian and Kazakh header, opening-screen chips and fonts, design only | D80: the Russian top links in the two-row grid that Kazakh uses, the opening-screen chips on one line where there is room, one system sans for Russian headings, menu and buttons (the D65 and D80 rules of `src/site_assets/style.css`); browser checks at 1280 and 360 px in `tests/test_site_hero.py` | the four commands (root-docs, site, pytest, prereg-check); screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: translation pass over Russian, Kazakh and Chinese, wording only | D81: glossary at the top of `src/site_lang_text.py` and the values brought in line with it (Russian «без изменений», «история прогнозов»; Chinese 降息, 维持, 加息; Chinese dates with month numerals); number format per language in the language switch of `src/site_assets/app.js`; tests in `tests/test_site_lang.py`; the phrases to check listed in TODO_HUMAN.md; **the Russian, Kazakh and Chinese text is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); STRICT_I18N=1 build; screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: the whole site in Russian, Kazakh and Chinese, wording only | D82: the body of every page but the home page translated, the English-only banners removed, the document title and the text attributes translated (`src/site_lang.py`, `src/site_lang_text.py`, the new `src/site_lang_text_pages.py`, `src/site_assets/app.js`); the home page keeps its earlier blocks because the whole page does not fit its size budget; tests in `tests/test_site_lang.py`; the phrases to check listed in TODO_HUMAN.md; **the Russian, Kazakh and Chinese text is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); STRICT_I18N=1 build; screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: translation audit as a script and a test | D83: `python run.py i18n-audit` (`src/i18n_audit.py`) writes `outputs/i18n_audit.md`; `tests/test_site_i18n_audit.py` repeats the audit in a local Chrome with the allowlist written out; `src/check.py` reports the audit file as WARN, the one file it cannot rebuild | the four commands (root-docs, site, pytest, prereg-check); the audit file read; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: Chinese removed from the site, languages only | D84: the switch offers English, Russian and Kazakh; the Chinese values, button, font rule and formats removed (`src/site_lang.py`, `src/site_lang_text.py`, `src/site_lang_text_pages.py`, `src/site_assets/app.js`, `src/site_assets/style.css`, `src/i18n_audit.py`); the Russian and Kazakh values unchanged; tests in `tests/test_site_lang.py` and `tests/test_site_hero.py` moved from four languages to three; **the Russian and Kazakh text is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); STRICT_I18N=1 build; the audit; screenshots at 1280 and 360 px; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: Russian and Kazakh in per-page language files, wording and delivery only | D85: the Russian and Kazakh dictionaries moved from each page to `site/lang/<page>.<code>.js`, loaded by a script tag when the language is picked, with a notice in the chosen language if loading fails (`src/site_lang.py`, `src/site_lang_text.py`, `src/site_build.py`, `src/site_assets/app.js`, `src/i18n_audit.py`, `config/site_budget.json`); the whole home page translated, including the text app.js writes after load; tests adapted to the asynchronous load and a new `tests/test_site_lang_files.py`; **the Russian and Kazakh text is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); STRICT_I18N=1 build; the audit; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: Russian and Kazakh wording pass, wording only | D86: natural Kazakh word order restored, one Russian wording for duration and per-cent intervals, "53,2 %" in both languages including the numbers the page code writes again (`src/site_lang_text.py`, `src/site_lang_text_pages.py`, `src/site_assets/app.js`); the browser digit check compares digits per element as a multiset (`tests/test_site_lang.py`); review list in TODO_HUMAN.md; **the Russian and Kazakh text is AI-generated (Claude) and was not reviewed by a native speaker** | the four commands (root-docs, site, pytest, prereg-check); STRICT_I18N=1 build; the audit; a browser scan of every page for number formats; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-07 | Claude Code: translation audit and visual check, checks only | D87: `python run.py i18n-audit` at 0 findings on every page; overflow scan of every page in EN, RU and KK at 1280 and 360 px and screenshots of the home, Evidence, corridor and Methods pages; the named audit exception of `src/check.py` kept; no code changed | the four commands (root-docs, site, pytest, prereg-check); the audit; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-09 | Claude Code: authors' line on every page, design only | D88: the footer line "© Linara Mamraimova · Darina Baikazakova" and a decorative aria-hidden corner copy on every page, a page-margin line in print (`src/site_build.py`, `src/site_assets/style.css`); new `tests/test_site_watermark.py`; today's date added to `AI_USE_ALLOWED_DATES` | the four commands (root-docs, site, pytest, prereg-check); browser geometry at 360 and 1280 px in EN, RU and KK; screenshots; the protected files unchanged | Not yet reviewed by the team. |
| 2026-12-09 | Claude Code: final polish, gap audit, documents only | D89: `docs/final_criteria_check.md`, the audit of the repository and the site against the Final Capstone brief (status and gaps per criterion); no site change | the four commands (root-docs, site, pytest, prereg-check); the evidence named in each row checked in the files and the built site; the published address answered HTTP 200 | Not yet reviewed by the team. |
| 2026-12-09 | Claude Code: final polish, home page story | D90: the Usefulness Test block in beat 1 and the forecast glance in beat 4 (`src/site_build.py`), RU and KK wording composed from existing translations (`src/site_lang_text.py`), CSS (`src/site_assets/style.css`), new `tests/test_final_story.py` | the four commands (root-docs, site with STRICT_I18N=1, pytest, prereg-check); i18n audit; page sizes | Not yet reviewed by the team; RU and KK wording not reviewed by a native speaker. |
| 2026-12-09 | Claude Code: final polish, Reality Check summary | D91: drafted the factual summary of the Reality Check forecast on the Forecast log page and the risk sentence on the home page, in English, Russian and Kazakh (`src/site_build.py`, `src/site_lang_text.py`), and two tests. The authors did not write this text; the preregistration assigns the error analysis to a person, and that analysis is still open | the four commands (root-docs, site with STRICT_I18N=1, pytest, prereg-check); i18n audit; the forecast row and the interval compared with commits made before the decision | Not yet reviewed by the team; RU and KK wording not reviewed by a native speaker. |

Note added on 2026-12-06: the sessions of 2026-12-05 and 2026-12-06 took place after the submission of 2026-12-02. The session that continued on 2026-12-07 also took place after it. The statement below was signed on 2026-12-02 and was not signed again; no signature line and no signed date was changed.

## Responsibility for numbers and references

- Every number in the technical note comes from `outputs/numbers_for_note.json`, where each number records its source in `model/artifact.json`.
- We are responsible for checking every number and every reference in the note. The automated checks do not replace that.

## Statement

We confirm that the topic, the choice of data, the methods and the interpretation of the results are our own decisions, that the AI tools listed above wrote most of the code, drafted most of the documents and helped with prompts, that all use of AI is listed in this file, and that we are responsible for everything in this repository.

Linara Mamraimova, 2026-12-02
Darina Baikazakova, 2026-12-02