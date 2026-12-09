# Site interactivity: clickable numbers and the date slider (D54)

Two features of the static site in `site/`. Both use plain JavaScript and SVG, load nothing from outside the site, and add no numbers: they only show values that are already in `ledger/evidence_ledger.csv` and `model/artifact.json`. Without JavaScript every page reads as before.

## Where the code is

| Part | File | What it does |
|---|---|---|
| Browser code | `src/site_assets/app.js` | The pure functions `trackReadout`, `trackValueText` and `sourceRow` sit before the first `(function () {` block, so that the tests can run them in `cscript` or Node. The source window and the slider are at the end of the immediately invoked block. |
| Styles | `src/site_assets/style.css` | The section "Clickable numbers and the source window (D54)" and "Date slider under the track-record chart (D54)". The colours are the existing palette variables. |
| Source index | `src/site_build.py`: `Ledger.page_used`, `write_source_index`, `source_index_name`, `build` | For each page, the ledger ids that the page uses are written to `site/data/sources-<page>.json`. Each file has `fields`, a table of `strings` (each repeated text stored once) and `ids` (id → indexes into `strings`, in the order of `fields`). `build` also adds `assets/app.js` to every page that has a `data-ledger` number. |
| Slider markup | `src/site_dashboard.py`: `svg_track_record`, `track_slider` | `svg_track_record` adds a hidden cursor line to the chart. `track_slider` writes the hidden slider block and a JSON block (`id="track-json"`) with the dates, scores, actual decisions, the holdout start, and the probabilities and 95% band stored for the latest decision. |
| Budget | `config/site_budget.json` | The home-page size before D54 and the allowed growth (15 KB), for the English view; `language_view_limit_bytes` for each language view, the page plus its language file (D85). |
| Tests | `tests/test_site_interactivity.py` | Index coverage, values equal to the ledger, no external resources, no Cyrillic, size budget, slider logic (JS), and a browser test (Playwright, skipped without a local Chrome). |

## How it works

- **Clickable numbers.** On load, `app.js` turns every element with `data-ledger` into a focusable button, with a dotted underline and the hint "Show source". A click, Enter or Space opens the source window, which first shows the id and the value on the page. On the first click the page's index is fetched once. Then the window adds the value, source, retrieval date, transformation, script, where the number is used, and the command `python run.py trace <id>`. Esc, the Close button or a click outside closes it, and focus returns to the number. Opened from a file (`file://`), or when the fetch fails, the window says so and keeps the id, the value and the link to `data/evidence_ledger.csv`.
- **Date slider.** It sits under the track-record chart on the home page, step 3. The slider moves the cursor line to the dot of the chosen decision; the dots' `cx` values come from the chart itself. The readout shows the date, the score, the NBK decision (cut, hold, hike) and "in-sample fit" or "holdout (out of sample)". The model probabilities and the 95% band are shown only for the date for which they are stored; for every other date it says "not stored for this date". The slider sets `aria-valuetext`, and the readout is an `aria-live="polite"` region.

## How to change things

- **Texts.** The window labels are in `openPop` and `labels` in `app.js`. The slider's lines are in `showTrack` and `trackReadout`. Its label and hint are in `track_slider` in `src/site_dashboard.py`. The site is English: `python run.py site` fails if a page, asset or index file contains Cyrillic.
- **Styles.** Edit the two D54 sections of `style.css`. Keep the palette variables, so that the colours stay colour-blind safe, and keep a visible `:focus-visible` outline.
- **Rebuild.** `python run.py site`. Commit `site/` together with the source change: `test_committed_site_equals_a_fresh_build` compares them.
- **Run the checks.** `python -m pytest -q tests/test_site_interactivity.py tests/test_site.py`, then the full suite with `python -m pytest -q -k "not check_01"`, `python run.py check` and `python run.py acceptance`.

## How to add another clickable number

1. Make sure the number has a row in `ledger/evidence_ledger.csv`, written by `src/ledger.py`.
2. In the page function in `src/site_build.py`, write it with `L.num("<ledger id>", digits)`. This writes `<span class="num" data-ledger="<id>">`, records the id for the page, and the page's source index picks it up on the next `python run.py site`.
3. If the number is written by the browser, as the slider does, create a `span` with `data-ledger` and call `clickable(container)`. Also make sure the page function reads that id with `L.raw` during the build, so that the id is in the page's index. `test_slider_ids_written_by_the_script_are_in_the_home_index` shows the pattern.
4. Keep the home page within `config/site_budget.json`; anything large belongs in a file that is fetched on demand.

# Visual interactivity (D56)

Everything below is built by `python run.py site` from `src/`; never edit `site/` by hand. The Python side writes a complete static page: the chart, the list or the table. The browser side, in the D56 part of `src/site_assets/app.js`, only adds behaviour on top. Every control starts with `hidden` in the HTML and is shown by the script, so a page without JavaScript reads as before. All animations stop under `prefers-reduced-motion: reduce`. The styles are in the "D56" section of `src/site_assets/style.css`.

| Feature | Python (markup, data) | Browser (`app.js` block) | How to change |
|---|---|---|---|
| A. Score chart: crosshair tooltip, range buttons, line draw-in, class toggles, click a point for its source | `site_dashboard.svg_track_record` draws the static chart. `track_slider` writes the range and class buttons and the `track-json` block: dates, scores, actual decisions, holdout start, stored probabilities and band, and colours. | "A. Track record of the score" redraws the chart from `track-json` (`drawTrack`); its layout constants are the same as in `svg_track_record`. | Ranges: the `data-range` buttons in `track_slider` and the year arithmetic in `drawTrack`. Colours: `colors` in `track_slider`. Texts: `showTrack` and the tooltip line in `hover`. |
| B. Probability bars: grow into view, tooltip with value and CI, round 1 / round 2 side by side or overlay | `site_dashboard.round_card` (unchanged numbers); the `round-layout` buttons in `site_build.index_page` | "B. Probability bars" | Animation speed: `.probability-fill` transition in `style.css`. Overlay note: the `note` text in the B block. |
| C1. Factor effects with whiskers, sort by size or name | `site_interactive.factor_effects`: stored coefficients and HC0 standard errors from `dashboard.full_results` | "C1. Factor effects" | Whisker width: `Z95`. Labels and the title: `factor_effects`. |
| C2. Frozen against an extended model (household lending) | `site_interactive.ovb_toggle`: ids `ovb:specifications/*` from `model/extensions/ovb_check.json` | "C2. Frozen model against one extended model" | The specifications listed: `OVB_SPECS` in `site_build.py`. |
| C3. Holdout RPS bars with a click panel | `site_interactive.holdout_panel`: `n:rps_*`, `n:rmse_ratio*`, `n:dm_squared_error_p` | "C3. Click panel" | The panel text: `holdout_panel`. |
| C4. Recall per class | `site_interactive.recall_chart`: ids `classm:forecasters/*` | none; bars open the source window by click | Forecasters and classes: `CLASS_FORECASTERS` and `class_order`. |
| D. Corridor band over time with premium and cap sliders | `carry_corridor.history()` joins the monthly series that `build()` already uses; nothing is estimated. `site_interactive.corridor_band` draws the default band and writes `cb-json`. | "D. Corridor band over time" listens to `c-prem` and `c-cap`. | Slider ranges: the form in `site_build.corridor_page`. The y-axis covers caps up to 12 (`corridor_band`). |
| E. Forecast log: sort, filter, countdown | `site_build.forecasts_page`: the predicted class follows `forecast_log.score` (the most probable class); the outcome is read only from `data/processed/forecast_scores.json`, otherwise "pending". `table_filter` writes the filter box. | "E. Sortable, filterable tables" | Add `class="sortable"` and a `table_filter(...)` to any table to get the same behaviour. |
| F1/F4. Read-more cards and grouped limitation cards | `site_interactive.cardify` / `read_card`: the head is the paragraph's first sentence, or the lead-in before a colon. `limit_cards` groups the model-card limits into "Caution" and "Note" by the words in `CAUTION_WORDS`. | "F1, F4. Read-more cards" | Minimum length: `min_chars`. Grouping: `CAUTION_WORDS`. |
| F2. Pipeline diagram | `site_interactive.pipeline`; the stage texts and ledger ids are in `site_build.methods_page` (`stages`) | "F2. Pipeline" | Edit `stages`; use existing sentences and `L.num(...)` for numbers. |
| F3. Timeline | `site_build.forecast_timeline()` reads the dates from `docs/forecast_log.csv` and `prereg/freeze.json` | none | Add an event there; dates must come from files in the repository. |
| F5. Red-team cards | not built: no external red-team memo was provided to the team; since D95 the page shows the project's own limits as a labelled self-review | none | If a memo is received, render one `read_card` per point in `redteam_page`. |
| F6. Glossary tooltips | `site_interactive.GLOSSARY` (one sentence per term) and `glossarize`: the first use on each page, outside headings, links, code, tables and charts | "F6. Glossary tips" keeps a tip on screen; Esc closes it | Add or edit a term in `GLOSSARY`. |
| F7. "On this page" | `site_interactive.onpage_nav`: pages with at least three h2 headings | "F7. On this page" highlights the section in view | Headings come from the page; give a new h2 an `id`, or put it in a `<section id>`. |

Checks: `python -m pytest -q tests/test_site_interactivity.py` covers the hooks, the data against the artifact, the fallbacks, LF line endings, local links, the double build and a browser smoke run, which is skipped without a local Chrome. `python scripts/site_smoke.py [shots]` repeats the browser run and, with `shots`, saves the screenshots `docs/site_parity/d56_*.jpg`.

# Russia, China, ECB page (D59)

`corridor.html` leads with the result of the omitted-variable check and adds anchored sections on the partner rates. Every number written on the page is a ledger row; the browser draws stored series and picks stored rows, and estimates nothing.

| Feature | Data (stored file) | Built by | Script hook |
|---|---|---|---|
| Lead sentence | the ledger counts of `model/extensions/ovb_check.json` (`ovb:summary/*`) and its `label` | `site_build.ovb_headline`, `site_partners.finding` | none |
| Export shares (HTML bars) | `data/raw/external/kz_export_shares_2025.csv` via `model/extensions/partner_context.json` (`partners:trade/*`) | `site_partners.trade` | none (numbers open the source window) |
| Partner rates explorer | `data/raw/external/ru_key_rate_daily.csv`, `cn_policy_rate_daily.csv`, `ecb_deposit_rate_daily.csv`, `ru_cpi_yoy.csv`, `cn_cpi_yoy.csv`, `data/raw/base_rate_history.csv`, `inflation_history.csv`, read by `partner_context.history()` at build time | `site_partners.rates` → `line_figure("px", ...)`; JSON in `script.pdata` | `figure.pchart`: `[data-series]`, `[data-mode]`, `[data-range]`, `.pplot` (mouse, touch, arrow keys, Home, End, PageUp, PageDown) |
| Spread chart | the same series; NBK minus partner computed at build time | `site_partners.spreads` → `line_figure("sx", ...)` | as above, with the zero line `.pzero` |
| Mechanism | existing wording of the corridor page and the band caption | `site_partners.mechanism` (`ol.mech-steps`, read-more cards) | read-more cards (D56) |
| Scenario tool | `model/artifact.json#/carry_corridor`, `partners:latest/ecb_deposit_rate/nominal` | `site_build.corridor_page` | `app.js` "corridor": `c-infl` joins the corridor inputs; `partners.js` "D": `c-ecb` and `c-rate` drive `#ecb-out` only |
| What the model says | `ovb:specifications/*` and `ovb:partner_what_if/*` | `si.ovb_toggle`, `site_partners._holdout_chart`, `site_partners.what_if` | `#ovb-toggle` (D56); `#wi-picker`: `button[data-partner]`, `[data-variant]`, `[data-move]` show one `.wi-readout` |
| Event counts | `partners:events/*` (definitions in `partner_context.DEFINITIONS`) | `site_partners.events` | `#ev-picker` shows one `.ev-partner` table |
| Limitations | existing sentences plus the three D59 statements | `site_partners.limits` | none |

Without JavaScript: the chart buttons, the what-if picker and the event picker are `hidden`. The static charts show all months in nominal terms, every event table is visible, and each chart has a monthly data table in `details.ptable` (newest month first). The what-if table `#wi-table` lists all twelve stored rows.

## How to change things

- **Window or small-sample threshold of the event counts:** `WINDOW_DAYS` and `SMALL_N` in `src/partner_context.py`, then `python run.py partners`, `python run.py ledger` and `python run.py site`. The page text and the tests read both from the JSON.
- **The what-if move:** `WHAT_IF_MOVES` in `src/ovb_check.py`, then `python run.py ovb`, `ledger` and `site`. The stored D50 values must reproduce within the D51 tolerance (`tests/test_ovb_check.py`).
- **Series colours or dashes:** `.ps-*` and `.ks-*` rules in `src/site_assets/partners.css` (chart tokens only; see `docs/site_design.md`).
- **A new trade-share edition:** append the lines to `data/raw/external/kz_export_shares_2025.csv` only if they come from the same table; a new year is a new file with its own entry under `context` in `config/external_sources.json`.

# Story view and Full view (D61)

The home page has two views of the same HTML. Nothing is removed or moved; Story view hides blocks with CSS only.

| Part | Where | What it does |
|---|---|---|
| Inline view script | `VIEW_SCRIPT` in `src/site_build.py`, first element of the home page | Before the page paints, sets `class="story"` on `html` unless `localStorage["monetarot-view"]` is `"full"`. If storage throws, it also sets Story view. |
| Switch | `VIEW_SWITCH` (markup, `hidden`); "D61" block in `app.js` | Unhides itself and sets `aria-pressed`. A click sets the view and stores it inside try/catch (`VIEW_KEY`). |
| Hidden blocks | `div.detail` wrappers in `index_page`; the pressure-score panel; `#overview` | `@media screen { html.story .detail:not(.open), html.story #overview:not(.open) { display: none } }`: out of view, focus and the accessibility tree. |
| Per-step button | `details_toggle(controls)` (markup, `hidden`); "D61" block in `app.js` | Shown only in Story view. It toggles `.open` on the `.detail` blocks inside the sections named in `aria-controls`, sets `aria-expanded` and swaps its label. |
| Links into hidden blocks | "D61" block in `app.js` (`reveal`) | On load and on `hashchange`, opens the step that holds the target and scrolls to it. |
| Print | `@media print` in `style.css` | The Story view rule applies to screens only; the switch and the buttons are not printed. |

**Without JavaScript** nothing sets the class, so the page is the full view and the controls stay hidden.

**Checks.** `tests/test_story.py` covers the D61 part: the default with and without JavaScript, storage inside try, the no-JavaScript fallback, that the full view keeps every sentence, the digits in new sentences, the blocks per view and one button per step.

**Browser checks.** The D61 browser check (every page in both views at 1280 px, 360 px and 360 px with reduced motion; persistence, blocked storage, no JavaScript, print, links into hidden blocks) is recorded in `docs/deviations.md`, D61.

# Motion with meaning (D63)

Four pictures move, and each one shows stored values only. Every value drawn is a ledger row read through `site_build.Ledger`, the same rows the page already shows; the geometry is computed at build time in `src/site_motion.py`, so the SVG in the HTML is already the final picture. `app.js` (block "D63") only animates it.

| Element | Page | Stored values | Motion | Without JavaScript |
|---|---|---|---|---|
| Pressure gauge `#gauge` | `index.html`, step 5 | `dashboard:score` (needle: score × 90 degrees from straight up), `dashboard:band/0`, `dashboard:band/1` (dark arc) | the needle swings once from −1 to the score when the gauge comes into view | needle at the stored score; the value and the band as text |
| Probability ring `#ring` | `index.html`, step 5 | `forecast_log:<i>:p_decrease`, `p_hold`, `p_increase` of the latest log row for the next decision (`site_build.latest_log_entry`) | the ring draws in once; a tick turns in 60 s | full ring; the three values as text with their marks |
| Partner orbit `#partner-orbit` | `corridor.html`, before the event tables | `partners:latest/nbk/rate` at the centre; circle area from `partners:events/<partner>/partner_changes_in_period`, tooltip and table with the rises and cuts | arms turn in 60, 80 and 100 s; hover or focus stops them | still orbit; the counts in the table under it |
| Pipeline ring `#pipe-ring` | `methods.html`, after the ordered list | the stage names of `stages` in `site_build.methods_page` | the highlight moves one stage every 2.5 s | still ring; the ordered list and every panel stay visible |

The zone words of the gauge (Cut, Hold, Hike) sit at −1, 0 and +1, the three points the site already names ("−1 cut, 0 hold, +1 hike"). No boundary between zones is drawn, because the project defines none.

**Header button.**
- `site_motion.MOTION_TOGGLE` is in every page header with `hidden`. `app.js` shows it only on a page that has an element with `data-motion`.
- Under `prefers-reduced-motion` motion starts off; the button then reads "Play motion", and pressing it sets `html.motion-user` for that page.
- The choice is stored under `monetarot-motion` inside try/catch; with storage blocked the button still works on the page.

**Keyboard.**
- The orbit circles and the pipeline nodes are SVG links (`role="group"` on those two SVGs, so the links stay in the accessibility tree). Tab reaches them, Enter follows them, and the focus ring is the site's.
- A circle also picks its partner in the event picker; a pipeline node also opens its panel.

**How to change things.**
- Geometry and labels: `GAUGE`, `RING`, `ORBIT` and `PRING` in `src/site_motion.py`.
- Speeds: the `--period` values come from `ORBIT["periods"]`; the ring tick speed and the 1.2 s swing are in the D63 block of `style.css`, and the 2.5 s step is in the D63 block of `app.js`.
- Styles: the D63 block of `style.css` and the D63 block of `partners.css`.

**Checks.** `tests/test_site_motion.py` checks:
- the needle angle, the band arc, the ring segments and the circle areas against the ledger;
- that the controls start hidden and the pictures are complete without JavaScript;
- that every infinite animation needs `html.motion-on` and stops under `html.motion-paused` and under reduced motion;
- a browser run at 1280 px and 360 px (pause, the kept choice, focus stopping the orbit, the tooltip, reduced motion, blocked storage, no JavaScript and no console message).

# Scenario lab (D64)

**What it is.**
- A section in step 5 of the home page (`src/site_lab.py`), labelled "What-if on stated assumptions, not a forecast. The model is frozen."
- Six sliders, one per factor. Each runs between the stored bounds of the step-5 scenario (`dashboard:slider/<i>/min` and `max`) and starts at the latest decision's input.
- A table shows the live P(Decrease), P(Hold), P(Increase) and expected score next to the frozen forecast for the next decision.
- A dashed needle on the gauge and an inner ring on the probability ring follow the lab, each with a text note.
- A Reset button returns to the latest decision.

**Rules.**
- The probabilities come from `orderedProbabilities` in `app.js` with the stored slopes and cutpoints of `model-json`: the formula of `src/model.py`.
- An untouched slider uses its stored start value exactly. At the starting point the cells show the stored, ledger-linked numbers.
- The lab starts hidden and `app.js` shows it. It writes, stores and sends nothing.

**Checks.** `tests/test_site_lab.py` checks:
- the browser function against `src/model.py::_predict_probabilities` at ten fixed points, to 1e-9;
- that the starting point equals the stored probabilities, to 1e-12, and the rounded forecast-log row when that row is based on the latest decision;
- the label, the hidden start, the ledger links and that no storage or network call appears in the lab code;
- a browser run at 1280 px and 360 px: moving, the readout, the what-if marks, Reset, no storage change, no request and no console message; and no lab without JavaScript.
