"""D69: `python run.py auto` on fixture copies of the project files, without network. Every expected date is read from
the fixture calendars or the committed files (AGENTS.md rule 10)."""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from src import auto_forecast as af
from src.forecast_log import MATCH_WINDOW_DAYS

ROOT = Path(__file__).resolve().parents[1]
APPEND_ONLY = ["config/nbk_decision_dates.csv", "docs/forecast_log.csv", "data/raw/base_rate_history.csv"]


@pytest.fixture()
def project(tmp_path):
    """A copy of the files the command reads, with a round calendar of three future rounds after the copied calendar."""
    for relative in ["model/artifact.json", "config/nbk_decision_dates.csv", "docs/forecast_log.csv"]:
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / relative, tmp_path / relative)
    shutil.copytree(ROOT / "data" / "raw", tmp_path / "data" / "raw")
    latest = max(af.decided_dates(af.Paths(tmp_path)))
    rounds = [latest + timedelta(days=days) for days in (300, 340, 380)]
    (tmp_path / "config" / "forecast_rounds.json").write_text(
        json.dumps({"verified": True, "rounds": [{"date": d.isoformat()} for d in rounds]}), encoding="utf-8")
    return af.Paths(tmp_path), rounds


def _at(day: date) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=timezone.utc).replace(hour=9)


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_calendar_logic_logs_only_within_the_window(project):
    paths, rounds = project
    early = af.status(rounds[0] - timedelta(days=af.AUTO_LOG_DAYS + 1), paths)
    assert early["next_target"] == rounds[0].isoformat() and early["action"].startswith("not yet")
    due = af.status(rounds[0] - timedelta(days=af.AUTO_LOG_DAYS), paths)
    assert due["action"] == f"log the forecast for {rounds[0].isoformat()}" and due["days_to_target"] == af.AUTO_LOG_DAYS
    assert due["outcome_needed"] == []


def test_once_per_target_even_from_another_artifact(project):
    paths, rounds = project
    before = len(_rows(paths.log))
    first = af.run(_at(rounds[0] - timedelta(days=3)), paths, build=False)
    assert first["logged"]["target_decision_date"] == rounds[0].isoformat()
    # A changed artifact (a rebuilt extension block) must not produce a second row for the same target.
    artifact = json.loads(paths.artifact.read_text(encoding="utf-8"))
    artifact["dashboard"]["note_for_test"] = "changed"
    paths.artifact.write_text(json.dumps(artifact), encoding="utf-8")
    second = af.run(_at(rounds[0] - timedelta(days=2)), paths, build=False)
    assert second["logged"] is None and second["action"] == f"already logged for {rounds[0].isoformat()}"
    assert len(_rows(paths.log)) == before + 1


def test_refusal_after_the_decision_and_outcome_needed(project):
    paths, rounds = project
    after = af.run(_at(rounds[0] + timedelta(days=1)), paths, build=False)
    # The passed round is not logged; the next round is the target, and the passed one needs its outcome.
    assert after["logged"] is None or after["logged"]["target_decision_date"] != rounds[0].isoformat()
    assert after["next_target"] == rounds[1].isoformat()
    assert after["outcome_needed"] == [rounds[0].isoformat()]
    assert any(rounds[0].isoformat() in item and item.startswith("Outcome needed") for item in after["needs"])
    # Once the effective date is in the calendar (within the matching window) the outcome is no longer needed.
    with paths.calendar.open("a", encoding="utf-8", newline="") as handle:
        handle.write(f"{(rounds[0] + timedelta(days=MATCH_WINDOW_DAYS)).isoformat()}\n")
    assert af.status(rounds[0] + timedelta(days=1), paths)["outcome_needed"] == []


def test_a_past_today_reports_only_and_the_log_time_is_never_backdated(project):
    paths, rounds = project
    before = paths.log.read_bytes()
    report = af.run(_at(rounds[0] - timedelta(days=1)), paths, build=False, log=False)
    assert report["logged"] is None and report["action"].endswith("(report only: not logged)")
    assert paths.log.read_bytes() == before


# ----------------------------------------------------------------------------- the fetcher, on fixture pages

def _page(rows: list[tuple[str, str, str]]) -> str:
    body = "".join(f"<tr><td><p>{d}</p></td><td>{r}</td><td>{c}</td><td><a href='#'>Пресс-релиз</a></td></tr>" for d, r, c in rows)
    return f"<html><body><table><tr><th>Дата</th><th>Размер</th><th>Коридор</th></tr>{body}</table></body></html>"


def _ru(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def _good_rows(paths: Path, rounds: list[date]) -> list[tuple[str, str, str]]:
    """The calendar's latest decision with its committed rate, then a new decision in the month after the last rate row."""
    latest = max(af.decided_dates(paths))
    last_month, last_rate = af._base_rate_rows(paths)[-1]
    year, month = (int(v) for v in af._next_month(last_month).split("-"))
    new_day = date(year, month, 1)
    rounds_path = paths.rounds
    rounds_path.write_text(json.dumps({"verified": True, "rounds": [{"date": new_day.isoformat()}]}), encoding="utf-8")
    rate_latest = dict(af._base_rate_rows(paths))[latest.strftime("%Y-%m")]
    return [(latest.strftime("%d.%m.%Y"), _ru(rate_latest), f"{_ru(rate_latest - 1)} - {_ru(rate_latest + 1)}"),
            (new_day.strftime("%d.%m.%Y"), _ru(last_rate), f"{_ru(last_rate - 1)}-{_ru(last_rate + 1)}")]


def test_fetcher_appends_a_checked_row_with_source_and_retrieval_date(project):
    paths, rounds = project
    rows = _good_rows(paths, rounds)
    calendar, rates = paths.calendar.read_text(encoding="utf-8"), paths.base_rate.read_text(encoding="utf-8")
    result = af.apply_schedule(af.parse_schedule(_page(rows)), paths, date(2026, 12, 6))
    new_day = datetime.strptime(rows[1][0], "%d.%m.%Y").date()
    assert result == {"appended": [new_day.isoformat()], "refused": None}
    assert paths.calendar.read_text(encoding="utf-8") == calendar + f"{new_day.isoformat()}\n"
    month = new_day.strftime("%Y-%m")
    rate = rows[1][1].replace(",", ".").rstrip("0").rstrip(".")
    assert paths.base_rate.read_text(encoding="utf-8") == rates + f"{month},{rate}\n"
    log = _rows(paths.fetch_log)
    assert [r["file"] for r in log] == ["config/nbk_decision_dates.csv", "data/raw/base_rate_history.csv"]
    assert all(r["source"] == af.SCHEDULE_URL and r["retrieval_date"] == "2026-12-06" for r in log)
    # Run again: nothing new, nothing written.
    again = af.apply_schedule(af.parse_schedule(_page(rows)), paths, date(2026, 12, 6))
    assert again == {"appended": [], "refused": None} and len(_rows(paths.fetch_log)) == 2


@pytest.mark.parametrize("damage", ["rate_outside_corridor", "bad_date", "text_rate", "disagrees_with_raw", "gap",
                                    "no_round", "no_table", "decreasing"])
def test_fetcher_writes_nothing_on_doubt(project, damage):
    paths, rounds = project
    rows = _good_rows(paths, rounds)
    latest_row, new_row = rows
    if damage == "rate_outside_corridor":
        rows = [latest_row, (new_row[0], new_row[1], "1,00 - 2,00")]
    elif damage == "bad_date":
        rows = [latest_row, ("2027-01-25", new_row[1], new_row[2])]
    elif damage == "text_rate":
        rows = [latest_row, (new_row[0], "n/a", new_row[2])]
    elif damage == "disagrees_with_raw":
        rate = float(latest_row[1].replace(",", ".")) + 0.25
        rows = [(latest_row[0], _ru(rate), f"{_ru(rate - 1)} - {_ru(rate + 1)}"), new_row]
    elif damage == "gap":  # one month later than the month after the last rate row
        day = datetime.strptime(new_row[0], "%d.%m.%Y").date()
        later = date(day.year + day.month // 12, day.month % 12 + 1, 1)
        paths.rounds.write_text(json.dumps({"verified": True, "rounds": [{"date": later.isoformat()}]}), encoding="utf-8")
        rows = [latest_row, (later.strftime("%d.%m.%Y"), new_row[1], new_row[2])]
    elif damage == "no_round":
        paths.rounds.write_text(json.dumps({"verified": True, "rounds": []}), encoding="utf-8")
    elif damage == "decreasing":
        rows = [new_row, latest_row]
    before = {p: p.read_bytes() for p in (paths.calendar, paths.base_rate)}
    page = "<html><body><p>no table</p></body></html>" if damage == "no_table" else _page(rows)
    report = af.run(_at(date.today()), paths, build=False, fetch_html=page, log=False)
    assert report["fetch"]["appended"] == [] and report["fetch"]["refused"]
    assert any(item.startswith("Fetcher wrote nothing") for item in report["needs"])
    assert {p: p.read_bytes() for p in before} == before and not paths.fetch_log.exists()


def _head(relative: str) -> str | None:
    done = subprocess.run(["git", "show", f"HEAD:{relative}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def test_auto_never_changes_an_existing_row_compared_with_git_head(project):
    paths, rounds = project
    repo_before = {r: (ROOT / r).read_bytes() for r in APPEND_ONLY}
    af.run(_at(rounds[0] - timedelta(days=1)), paths, build=False)
    af.run(_at(rounds[0] + timedelta(days=1)), paths, build=False)
    for relative in APPEND_ONLY:
        head = _head(relative)
        if head is None:
            pytest.skip("no git history in this checkout")
        assert (paths.root / relative).read_text(encoding="utf-8").replace("\r\n", "\n").startswith(head.replace("\r\n", "\n"))
    assert {r: (ROOT / r).read_bytes() for r in APPEND_ONLY} == repo_before  # the repository itself is untouched


def test_auto_task_is_registered_and_the_module_never_fits():
    from run import TASKS

    assert TASKS["auto"][0][-1] == "src.auto_forecast"
    source = (ROOT / "src" / "auto_forecast.py").read_text(encoding="utf-8")
    imports = re.findall(r"^\s*(?:from|import) .*$", source, re.M)
    assert ".fit(" not in source and not any(re.search(r"\bmodel\b|robust_eval", line) for line in imports), imports
    assert set(af.BUILD_TASKS) <= set(TASKS) and "model" not in af.BUILD_TASKS and "prereg" not in af.BUILD_TASKS


def test_workflow_has_the_required_triggers_permissions_and_no_secrets():
    text = (ROOT / ".github" / "workflows" / "next-forecast.yml").read_text(encoding="utf-8")
    assert "\t" not in text and "schedule:" in text and "- cron:" in text and "workflow_dispatch:" in text
    block = text.split("permissions:", 1)[1].split("\n\n", 1)[0]
    assert sorted(line.strip() for line in block.strip().splitlines()) == ["contents: write", "issues: write"]
    assert "concurrency:" in text and "group: next-forecast" in text and "secrets." not in text.replace("uses no secrets.", "")
    assert "${{ secrets" not in text and "GITHUB_TOKEN" not in text
    assert "python run.py auto" in text and "--fetch" not in text.split("steps:", 1)[1]
    assert text.index("Tests after the run") < text.index("git push origin HEAD:main")
    assert 'git commit -m "auto: forecast log and site update"' in text and "STRICT_I18N" not in text
    pages = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "workflows: [next-forecast]" in pages and "github.event.workflow_run.conclusion == 'success'" in pages
