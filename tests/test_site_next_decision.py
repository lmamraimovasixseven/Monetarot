"""D68: the site names the next NBK decision from the round calendar and the decision calendar, never a typed date, and
shows every logged forecast in a track record. Relations only (AGENTS.md rule 10): every expected date and value is read
from config/, docs/forecast_log.csv and data/processed/forecast_scores.json."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from src import site_build
from src.forecast_log import MATCH_WINDOW_DAYS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = [name for name, _ in site_build.PAGES]
HISTORICAL = re.compile(r"<(\w+)\b[^>]*\bdata-historical\b[^>]*>.*?</\1>", re.S)
DICTIONARIES = re.compile(r'<script type="application/json" id="i18n-[a-z]+">.*?</script>', re.S)


def _log() -> list[dict[str, str]]:
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _scored() -> dict[tuple[str, str], dict]:
    scores = json.loads((ROOT / "data" / "processed" / "forecast_scores.json").read_text(encoding="utf-8"))
    return {(s["target_decision_date"], s["logged_at_utc"]): s for s in scores["scored"]}


def _write(tmp_path: Path, rounds: list[str], decided: list[str], verified: bool = True) -> tuple[Path, Path]:
    rounds_path, calendar_path = tmp_path / "rounds.json", tmp_path / "calendar.csv"
    rounds_path.write_text(json.dumps({"verified": verified, "rounds": [{"date": d} for d in rounds]}), encoding="utf-8")
    calendar_path.write_text("decision_date\n" + "".join(f"{d}\n" for d in decided), encoding="utf-8")
    return rounds_path, calendar_path


def test_pending_rounds_skip_decided_rounds_and_follow_the_calendar(tmp_path):
    from datetime import date, timedelta

    first, second, third = date(2031, 1, 10), date(2031, 3, 7), date(2031, 4, 25)
    effective = first + timedelta(days=MATCH_WINDOW_DAYS)  # the last day the matching window accepts
    rounds, calendar = _write(tmp_path, [d.isoformat() for d in (third, first, second)], ["2030-12-01", effective.isoformat()])
    assert site_build.pending_rounds(2, rounds, calendar) == [second.isoformat(), third.isoformat()]
    assert site_build.pending_rounds(3, rounds, calendar) == [second.isoformat(), third.isoformat(), None]
    # Before the decision is appended the round is still pending, whatever today is.
    rounds, calendar = _write(tmp_path, [first.isoformat(), second.isoformat()], ["2030-12-01"])
    assert site_build.pending_rounds(2, rounds, calendar) == [first.isoformat(), second.isoformat()]
    # An effective date one day past the window matches no round; a round before the latest decision is not pending
    # either, because decisions come in calendar order.
    late = (first + timedelta(days=MATCH_WINDOW_DAYS + 1)).isoformat()
    rounds, calendar = _write(tmp_path, [first.isoformat(), second.isoformat()], ["2030-12-01", late])
    assert site_build.pending_rounds(2, rounds, calendar) == [second.isoformat(), None]
    rounds, calendar = _write(tmp_path, [first.isoformat()], ["2030-12-01"], verified=False)
    assert site_build.pending_rounds(2, rounds, calendar) == [None, None]


def test_the_site_names_the_pending_decision_and_its_logged_forecast():
    target = site_build.pending_rounds()[0]
    home = (SITE / "index.html").read_text(encoding="utf-8")
    shown = site_build.plain_date(target)
    assert f"before the NBK decision on {shown}?" in home and f"Before {shown} a bond holder" in home
    entry = site_build.latest_log_entry(target)
    if entry:
        index = entry[0]
        assert f"Logged forecast for the NBK decision on {shown}" in home and f"Frozen forecast for {shown}" in home
        assert f'data-ledger="forecast_log:{index}:p_decrease"' in (SITE / "methods.html").read_text(encoding="utf-8")
    # The calendar's latest decision, not the latest decision with factors, decides whether a meeting was missed.
    latest = site_build.latest_calendar_decision()
    assert f'data-latest="{latest}"' in home


def test_no_page_names_a_decided_target_outside_its_historical_rows():
    """Each decided target's plain date (for example the date of the pre-registered forecast) may appear only in a
    data-historical element; the ISO form stays in data attributes, logs and the preregistration record."""
    decided = {key[0] for key in _scored()}
    assert decided, "no scored forecast yet: nothing to check"
    for name in PAGES:
        text = HISTORICAL.sub("", DICTIONARIES.sub("", (SITE / name).read_text(encoding="utf-8")))
        for target in decided:
            assert site_build.plain_date(target) not in text, (name, target)


def test_track_record_lists_every_logged_forecast_with_its_outcome_and_rps():
    page = (SITE / "forecasts.html").read_text(encoding="utf-8")
    table = re.search(r'<table id="track-table">.*?</table>', page, re.S).group(0)
    rows = re.findall(r"<tr( data-historical)?><td>(.*?)</td><td>(.*?)</td>(.*?)</tr>", table, re.S)
    log, scored = _log(), _scored()
    assert len(rows) == len(log)
    for i, ((historical, shown, logged, rest), entry) in enumerate(zip(rows, log)):
        assert shown == site_build.plain_date(entry["target_decision_date"]) and logged == entry["logged_at_utc"]
        for cls in ("decrease", "hold", "increase"):
            value = 100 * float(entry[f"p_{cls}"])
            assert f'data-ledger="forecast_log:{i}:p_{cls}">{site_build.sd.plain(value, 1)}%<' in rest
        score = scored.get((entry["target_decision_date"], entry["logged_at_utc"]))
        if score:
            assert historical and rest.endswith(f"<td>{score['actual']}</td><td>{score['rps_model']:.3f}</td>"
                                                f"<td>{score['rps_always_hold']:.3f}</td>")
        else:
            assert not historical and "<td>pending</td>" in rest


def test_the_site_still_says_the_model_is_frozen_and_refreshed_with_new_data():
    for name in ("index.html", "forecasts.html"):
        assert site_build.FROZEN in (SITE / name).read_text(encoding="utf-8"), name
