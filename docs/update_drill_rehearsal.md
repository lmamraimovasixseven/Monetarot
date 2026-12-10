# Update Drill rehearsal (45 minutes)

**Rehearsal aid, not evidence.** This checklist is for practice before the Update Drill. It holds no result and no answer. On
the day, follow `docs/RUNBOOK_data_update.md`; the card types come from `docs/UPDATE_DRILL.md`. Drafted by an AI assistant from
these two documents; the team has not yet rehearsed with it.

## Before the day

- [ ] Time `python run.py update`, `python run.py check` and `python -m pytest -q -k "not check_01"` on the laptop you will use.
      If they do not fit in the time below, agree beforehand which checks finish after the note, and say so in the note.
- [ ] Rehearse each card once: `python run.py drill --card <card>` works on a temporary copy and prints a draft note; `--light`
      runs only the needed steps. The values in the drill are simulated; never copy them into the repository.
- [ ] Decide who types, who checks and who writes the note.

## The clock, for every card

| Minutes | Step | Command |
|---|---|---|
| 0–5 | Read the card; name the file and the number it touches; start from a clean tree; tag it | `git status`, then `git tag before-drill-YYYY-MM-DD` |
| 5–15 | Make the change of the card (below) | as listed for the card |
| 15–30 | Rebuild, then check | `python run.py update`, `python run.py check`, `python -m pytest -q -k "not check_01"` |
| 30–38 | Compare before and after | `python run.py compare`, `git diff --stat` |
| 38–45 | Write the change note, record the D-entry, commit | template below |

`python run.py compare` compares with the tag in `COMPARE_TAG` (`src/compare.py`); runbook step 1 says when to change it.

## Card `revision`: a published value was revised

- [ ] Rehearse: `python run.py drill --card revision`
- [ ] Do not edit the old row: `data/raw/` is append-only and `tests/test_data_contract.py` fails if a committed row changes.
- [ ] Save the new edition unchanged in `data/incoming/` (runbook step 3).
- [ ] List the revision (file, month, old value, new value, source) in `docs/manual_steps_found.md`; add a D-entry to
      `docs/deviations.md` (runbook step 6).
- [ ] Ask the instructor how the revised value should be treated, and write the answer down.

## Card `release`: a new month or a new decision

- [ ] Rehearse: `python run.py drill --card release`
- [ ] `python run.py needs YYYY-MM-DD` shows which months are MISSING (runbook step 2).
- [ ] Append one line per month at the end of the file, in the unit of the existing rows (runbook step 3); update the dates in
      `docs/facts_to_fill.csv`.
- [ ] A new decision also needs its row in `config/nbk_decision_dates.csv` and `docs/nbk_announcement_dates.csv`; then
      `python run.py forecast-score` scores the logged forecast.
- [ ] If the next decision is still ahead and has no logged forecast: `python run.py forecast-log`, commit, and push the same day.

## Card `shock`: a structural shock

- [ ] Rehearse: `python run.py drill --card shock`
- [ ] Append the value as published. Never smooth, cap or delete it.
- [ ] `python run.py data`, then read `outputs/data_anomalies.md`: is the month flagged, and does it enter the latest score?
- [ ] Check the value against the publisher; record the check in `TODO_HUMAN.md` (runbook step 5).
- [ ] Say in the note that the specification is frozen and was not changed because of the shock.

## Card `broken_source`: a source is missing or damaged

- [ ] Rehearse: `python run.py drill --card broken_source`
- [ ] Read the error: it names the file and the row. Do not skip the series and do not fill the gap from memory.
- [ ] Keep the last committed data: the site builds offline from the repository.
- [ ] Write UNKNOWN for what cannot be confirmed and list it in `TODO_HUMAN.md`.
- [ ] Say in the note which numbers are now older than they should be.

## Card `question`: a new question from the decision-maker

- [ ] Rehearse: `python run.py drill --card question`
- [ ] Decide whether the question changes the losses, the threshold or only the reading. It never changes the model.
- [ ] If it changes the losses: edit `config/decision_losses.json`, then `python run.py decision`; compare the threshold and the
      action before and after. The loss slider in step 2 of the home page shows the same rule.
- [ ] If the site cannot answer the question, say so.

## Change note, at most 100 words

Replace every `<…>`; copy the numbers from the output of the commands, not from memory.

<!-- change-note:start -->
On <date> we received <card: what happened>. We changed <file and rows>; nothing else was edited. After `python run.py update`
the probability of a cut moved from <before> to <after>, against a threshold of <threshold>, so the action <stays / changes to
…>. The holdout RMSE ratio to Always Hold moved from <before> to <after>; the verdict <stays / changes>. The model specification
was not changed. We are least sure about <our own assessment>. We would change our mind if <our own condition>. Checks: <passed
/ failed / not finished>. Recorded as <D-number>.
<!-- change-note:end -->
