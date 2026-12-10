# Automatic next-decision forecast (D69)

`python run.py auto` keeps the forecast log and the site in step with the NBK calendar. It is the same work as the
manual steps of `docs/RUNBOOK_data_update.md` step 0, done on time. It never estimates anything, never rewrites a row and
never fills a value. By default it uses no network.

## What it does, in order

1. **Reads the calendars.** It reads three files:
   - the verified round dates in `config/forecast_rounds.json` (announcement dates);
   - the decisions that took effect, in `config/nbk_decision_dates.csv`;
   - the logged forecasts, in `docs/forecast_log.csv`.
2. **Logs the next forecast.** The next decision is the first verified round after today that no decision in the
   calendar matches. If it is at most 14 days away and the log has no row for it, the command runs `python run.py
   forecast-log` for it.
   - **Once per target:** any row for the target counts, whatever artifact it came from.
   - **The log's own checks still apply.** It refuses a date on or before today and a decision already in the calendar.
3. **Reports outcomes it needs.** It reports "outcome needed" for every round on or before today that no decision in
   the calendar matches. That decision was announced, but its effective date, rate and factor months are not in the data.
4. **Reports missing factor months.** It lists the factor months the next decision needs and does not have, with
   `python run.py needs`.
5. **Rebuilds.** It runs `forecast-score`, `dashboard`, `model-card`, `ledger` and `site`, as `python run.py update`
   does after the model. These read the stored model and the log; none of them fits anything.

`--report PATH` writes the report as markdown and `--status PATH` writes it as JSON. The workflow uses both. `--today
YYYY-MM-DD` sets the day, for tests and for checking a date by hand. `--no-build` skips step 5.

## The optional fetcher (`--fetch`)

`--fetch` reads one source that has been checked to be readable programmatically: the NBK schedule page
https://nationalbank.kz/ru/news/grafik-prinyatiya-resheniy-po-bazovoy-stavke. On 2026-12-06 the page answered HTTP 200
with the current year's table as plain HTML (columns «Дата установления базовой ставки», «Размер базовой ставки, %»,
«Коридор базовой ставки, %»).

**What it appends.** For each schedule row after the last date in `config/nbk_decision_dates.csv`:
- the effective date, to `config/nbk_decision_dates.csv`;
- the rate of the effective month, to `data/raw/base_rate_history.csv`;
- one line per appended row, with the source URL and the retrieval date, to `docs/auto_fetch_log.csv`.

**Every check must pass, or it writes nothing.** On any doubt it writes nothing and reports why:
- the date has the form DD.MM.YYYY, and the rate and corridor are decimal numbers;
- the corridor contains the rate;
- the effective date falls within the matching window of a verified round;
- the dates increase;
- the row for the latest decision already in the calendar agrees with `data/raw/base_rate_history.csv`;
- the effective month is the month after the last base-rate month. A gap would need a value for a month without a
  decision, which the fetcher never fills.

**The workflow does not use `--fetch`.** A new decision in the data requires the model step of the runbook
(`python run.py model`), which the automation must not run. The owner runs `--fetch` locally and then follows the runbook
from step 2.

**Sources that are only listed, with no fetcher:**
- the stat.gov.kz Excel files: inflation (element 1549), exports (446905), imports (446906) and the retail volume index
  (4084);
- the NBK loans file 135680.

These need a person to open the file, pick the national total row and check the unit (`docs/RUNBOOK_data_update.md`,
step 3).

## The workflow (`.github/workflows/next-forecast.yml`)

**When it runs:** only when a person starts it (GitHub, Actions, next-forecast, "Run workflow"). Until D98 it also ran
daily at 03:00 UTC (08:00 in Astana); the schedule is switched off so that the repository does not change by itself after
submission.

**To re-enable the daily run:** in `.github/workflows/next-forecast.yml` remove the "# " in front of `schedule:` and the
`- cron:` line, and merge the change to `main`. GitHub reads schedules from the default branch only, so switching it off
also takes effect only once the change is on `main`.

**While it is off:** before each NBK decision a person runs `python run.py forecast-log` (or starts the workflow) and
commits and pushes the log the same day (`AGENTS.md` rule 13).

**Permissions:** `contents: write` and `issues: write` only. It runs in a concurrency group and uses no secrets.

**Steps:**
1. Checkout, Python and install.
2. Tests.
3. `python run.py auto`.
4. Tests again.
5. **Commit and push.** Only if every step passed and the log or the scores changed: one commit "auto: forecast log and site
   update", pushed to `main`. It stops if any file outside the list of files the command writes has changed.
6. **Report problems in one issue.** A failure or an "outcome needed" opens or updates one issue, titled "auto: forecast
   update needs attention". The issue lists what is needed.

**If `main` is protected** (not checked from this machine, where no GitHub CLI was available):
- the push fails, and the workflow pushes the commit to a branch `auto/next-forecast-YYYYMMDD` instead;
- it names that branch in the issue.

Opening a pull request needs the permission `pull-requests: write`, which the owner's instruction leaves out, so a person
opens it.

**Pages.** A push made with the workflow's token does not start other workflows. So `pages.yml` also runs when this
workflow completes successfully on `main` (`workflow_run`); otherwise the site would wait for the next push by a person.

## What the automation cannot do

- **No outcomes.** It cannot record a decision's outcome. The effective date, the rate and the month rows of a new
  decision are appended by a person from the official NBK pages (or with `--fetch` run by a person), followed by the
  runbook.
- **No factor data.** It cannot download or append factor months. The stat.gov.kz and NBK Excel files need a person.
- **No re-estimation.** It cannot re-estimate the model or change the specification, the split, the cut-points or any
  parameter. When a new decision gets its factor months, the model step is a person's step under the runbook.
- **No new forecast content.** It cannot make the forecast use newer data than the stored model. Until new factor months
  are appended, every logged forecast repeats the probabilities of the latest decision with factors (D21).
- **No timely external timestamp without a push.** A row logged by the workflow is committed and pushed by it. A row
  logged locally still needs the owner's commit and push the same day (`AGENTS.md` rule 13).
- **No dates beyond the calendar.** It cannot know a round date that is not in `config/forecast_rounds.json`. When the
  calendar runs out, it reports that and logs nothing.
- **No forecast-round flags.** It cannot tell which decisions follow a forecast round when the NBK does not say. The flags
  stay UNKNOWN.
- **No review.** It cannot review translations, write the error analysis of a scored forecast or approve wording.
- **No GitHub settings.** It cannot change repository settings or branch protection, and it cannot run when GitHub
  Actions is disabled.
