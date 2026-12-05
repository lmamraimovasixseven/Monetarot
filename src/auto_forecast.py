"""Automatic next-decision forecast (D69; docs/auto_forecast.md).

`python run.py auto` reads the round calendar, the decision calendar and the forecast log. It logs the forecast for the
next decision once, at most AUTO_LOG_DAYS days ahead, reports decisions whose outcome is still missing and the factor
months the next decision lacks, and rebuilds the scores and the site from the stored model. It never estimates anything,
never rewrites a row and never fills a value; without `--fetch` it uses no network.

`--fetch` reads the NBK schedule page (the only source checked to be readable programmatically) and appends a new
decision's effective date and rate only when every check passes; on any doubt it writes nothing.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import subprocess
import sys
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src import forecast_log
from src.forecast_log import MATCH_WINDOW_DAYS

ROOT = Path(__file__).resolve().parents[1]
AUTO_LOG_DAYS = 14  # log the next forecast once it is this many days away or closer (owner instruction, 2026-12-06)
SCHEDULE_URL = "https://nationalbank.kz/ru/news/grafik-prinyatiya-resheniy-po-bazovoy-stavke"
BUILD_TASKS = ["forecast-score", "dashboard", "model-card", "ledger", "site"]  # the update order after the model step
LISTED_SOURCES = [  # need a person: open the file, pick the national total row, check the unit (RUNBOOK step 3)
    ("inflation_history.csv", "stat.gov.kz element 1549 (Excel)"),
    ("export_history.csv", "stat.gov.kz element 446905 (Excel)"),
    ("import_history.csv", "stat.gov.kz element 446906 (Excel)"),
    ("consumption_history_updated.csv", "stat.gov.kz element 4084 (Excel)"),
    ("loans_legal_entities_history.csv", "nationalbank.kz file 135680 (Excel)"),
    ("loans_individuals_history.csv", "nationalbank.kz file 135680 (Excel)"),
]
FETCH_LOG_COLUMNS = ["retrieval_date", "file", "row", "source", "check"]


@dataclass(frozen=True)
class Paths:
    root: Path = ROOT

    @property
    def rounds(self) -> Path:
        return self.root / "config" / "forecast_rounds.json"

    @property
    def calendar(self) -> Path:
        return self.root / "config" / "nbk_decision_dates.csv"

    @property
    def log(self) -> Path:
        return self.root / "docs" / "forecast_log.csv"

    @property
    def artifact(self) -> Path:
        return self.root / "model" / "artifact.json"

    @property
    def raw(self) -> Path:
        return self.root / "data" / "raw"

    @property
    def base_rate(self) -> Path:
        return self.raw / "base_rate_history.csv"

    @property
    def fetch_log(self) -> Path:
        return self.root / "docs" / "auto_fetch_log.csv"


# ----------------------------------------------------------------------------- calendars


def verified_rounds(paths: Paths) -> list[date]:
    schedule = json.loads(paths.rounds.read_text(encoding="utf-8"))
    if schedule.get("verified") is not True:
        return []
    return sorted({date.fromisoformat(str(r["date"])) for r in schedule.get("rounds", []) if r.get("date")})


def decided_dates(paths: Paths) -> list[date]:
    with paths.calendar.open(encoding="utf-8", newline="") as handle:
        return [date.fromisoformat(r["decision_date"]) for r in csv.DictReader(handle)]


def matched(round_day: date, decided: list[date]) -> bool:
    """The rule of src/forecast_log.py: a decision whose effective date is on the round date or within the window."""
    return any(round_day <= day <= round_day + timedelta(days=MATCH_WINDOW_DAYS) for day in decided)


def status(today: date, paths: Paths = Paths()) -> dict[str, Any]:
    """What is due on `today`; reads files only."""
    rounds, decided = verified_rounds(paths), decided_dates(paths)
    logged = {row["target_decision_date"] for row in forecast_log.read_log(paths.log)}
    upcoming = [d for d in rounds if d > today and not matched(d, decided)]
    outcome_needed = [d.isoformat() for d in rounds if d <= today and d > min(decided, default=d) and not matched(d, decided)]
    target = upcoming[0] if upcoming else None
    days = (target - today).days if target else None
    if target is None:
        action = "no verified round after today in config/forecast_rounds.json: nothing to log"
    elif target.isoformat() in logged:
        action = f"already logged for {target.isoformat()}"
    elif days <= AUTO_LOG_DAYS:
        action = f"log the forecast for {target.isoformat()}"
    else:
        action = f"not yet: {target.isoformat()} is {days} days away (logged from {AUTO_LOG_DAYS} days before)"
    return {"today": today.isoformat(), "next_target": target.isoformat() if target else None, "days_to_target": days,
            "already_logged": bool(target and target.isoformat() in logged), "action": action,
            "outcome_needed": outcome_needed, "factor_months_missing": factor_needs(target, paths) if target else []}


def factor_needs(target: date, paths: Paths) -> list[str]:
    from src import data_needs

    table = data_needs.needs_table([target], raw_dir=paths.raw)
    missing = table[~table["present"] & (table["series_file"] != data_needs.RATE_FILE[0])]
    return [f"{r.series_file} {r.month_needed}" for r in missing.itertuples()]


# ----------------------------------------------------------------------------- the run


def run(now: datetime, paths: Paths = Paths(), build: bool = True, fetch_html: str | None = None,
        retrieval: date | None = None, log: bool = True) -> dict[str, Any]:
    """`now` is the real UTC time: a logged row carries it, so a forecast is never dated before it was made."""
    today = now.astimezone(timezone.utc).date()
    report: dict[str, Any] = {"fetch": None}
    if fetch_html is not None:
        try:
            parsed: list[dict[str, Any]] | Exception = parse_schedule(fetch_html)
        except ScheduleError as error:
            parsed = error
        report["fetch"] = apply_schedule(parsed, paths, retrieval or today)
    state = status(today, paths)
    report.update(state)
    report["logged"] = None
    if state["action"].startswith("log the forecast") and not log:
        report["action"] += " (report only: not logged)"
    elif state["action"].startswith("log the forecast"):
        try:
            entry = forecast_log.append_forecast(now=now, log_path=paths.log, artifact_path=paths.artifact,
                                                 rounds_path=paths.rounds, calendar_path=paths.calendar,
                                                 raw_dir=paths.raw, root=paths.root,
                                                 target=date.fromisoformat(state["next_target"]))
            report["logged"] = entry
        except forecast_log.ForecastLogError as error:  # the log's own checks have the last word
            report["action"] = f"NOT LOGGED: {error}"
    report["built"] = []
    if build:
        for task in BUILD_TASKS:
            done = subprocess.run([sys.executable, str(paths.root / "run.py"), task], cwd=paths.root)
            report["built"].append([task, done.returncode])
            if done.returncode:
                report["build_failed"] = task
                break
    report["needs"] = needs(report)
    return report


def needs(report: dict[str, Any]) -> list[str]:
    items = [f"Outcome needed: the NBK decision announced on {d} is not in config/nbk_decision_dates.csv. Append its "
             "effective date, the base-rate month rows and the announcement row from the official NBK pages and follow "
             "docs/RUNBOOK_data_update.md." for d in report["outcome_needed"]]
    if report["next_target"] is None:
        items.append("No verified round after today in config/forecast_rounds.json: add the next NBK dates from an "
                     "official NBK source.")
    if report["action"].startswith("NOT LOGGED"):
        items.append(report["action"])
    if report.get("build_failed"):
        items.append(f"Rebuild failed at `python run.py {report['build_failed']}`.")
    fetch = report.get("fetch")
    if fetch and fetch.get("refused"):
        items.append(f"Fetcher wrote nothing: {fetch['refused']}")
    return items


def render(report: dict[str, Any]) -> str:
    lines = [f"# Automatic forecast step, {report['today']}", "",
             f"- Next decision: {report['next_target'] or 'none in the calendar'}"
             + (f" ({report['days_to_target']} days away)" if report["days_to_target"] is not None else ""),
             f"- Action: {report['action']}"]
    if report.get("logged"):
        e = report["logged"]
        lines.append(f"- Logged at {e['logged_at_utc']}: P(Decrease) {e['p_decrease']}, P(Hold) {e['p_hold']}, "
                     f"P(Increase) {e['p_increase']} (based on the decision of {e['based_on_decision']}, factor month "
                     f"{e['factor_month']})")
    fetch = report.get("fetch")
    if fetch is not None:
        lines.append(f"- Fetcher: {fetch.get('refused') or ('appended ' + ', '.join(fetch['appended']) if fetch['appended'] else 'nothing new')}")
    if report["factor_months_missing"]:
        lines.append("- Factor months the next decision needs and does not have: " + "; ".join(report["factor_months_missing"]))
        lines.append("  Sources (need a person): " + "; ".join(f"{f}: {s}" for f, s in LISTED_SOURCES))
    if report["built"]:
        lines.append("- Rebuilt: " + ", ".join(f"{t} ({'ok' if c == 0 else 'failed'})" for t, c in report["built"]))
    lines += ["", "## Needed", ""] + ([f"- {item}" for item in report["needs"]] or ["- Nothing."])
    lines += ["", "Generated by `python run.py auto` (src/auto_forecast.py). It never estimates, never rewrites a row and "
              "never fills a value.", ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- the optional fetcher


class ScheduleError(ValueError):
    """The schedule page did not pass a check; nothing is written."""


ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S | re.I)
CELL = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.S | re.I)
DATE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})\*?")
NUMBER = re.compile(r"\d{1,2},\d{2}")
CORRIDOR = re.compile(r"(\d{1,2},\d{2})\s*-\s*(\d{1,2},\d{2})")


def _text(cell: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", cell))).strip()


def parse_schedule(page: str) -> list[dict[str, Any]]:
    """Rows (effective date, rate, corridor) of the schedule table; raises ScheduleError on anything unexpected."""
    rows = []
    for row in ROW.findall(page):
        cells = [_text(c) for c in CELL.findall(row)]
        if not cells or not re.search(r"\d", cells[0]):
            continue  # a header row; any row whose first cell has a digit must be a well-formed schedule row
        if len(cells) < 3 or not DATE.fullmatch(cells[0]) or not NUMBER.fullmatch(cells[1]) or not CORRIDOR.fullmatch(cells[2]):
            raise ScheduleError(f"row {cells[:3]} does not have the form DD.MM.YYYY | rate | low - high")
        day, month, year = DATE.fullmatch(cells[0]).groups()
        rate = float(cells[1].replace(",", "."))
        low, high = (float(v.replace(",", ".")) for v in CORRIDOR.fullmatch(cells[2]).groups())
        if not low < rate < high:
            raise ScheduleError(f"rate {rate} is outside its corridor {low}-{high} on {cells[0]}")
        rows.append({"date": date(int(year), int(month), int(day)), "rate": rate, "low": low, "high": high})
    if not rows:
        raise ScheduleError("no schedule row found")
    dates = [r["date"] for r in rows]
    if dates != sorted(dates) or len(set(dates)) != len(dates):
        raise ScheduleError("schedule dates do not strictly increase")
    return rows


def fetch_schedule(url: str = SCHEDULE_URL, timeout: float = 30.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "monetarot-auto/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URL)
        if response.status != 200:
            raise ScheduleError(f"HTTP {response.status}")
        return response.read().decode("utf-8")


def _base_rate_rows(paths: Paths) -> list[tuple[str, float]]:
    with paths.base_rate.open(encoding="utf-8", newline="") as handle:
        return [(r["year_month"], float(r["rate"])) for r in csv.DictReader(handle)]


def _next_month(year_month: str) -> str:
    year, month = int(year_month[:4]), int(year_month[5:7])
    return f"{year + month // 12:04d}-{month % 12 + 1:02d}"


def apply_schedule(rows: list[dict[str, Any]] | Exception, paths: Paths, retrieval: date) -> dict[str, Any]:
    """Append new decisions from parsed schedule rows, only when every check passes; otherwise write nothing."""
    result: dict[str, Any] = {"appended": [], "refused": None}
    try:
        if isinstance(rows, Exception):
            raise rows
        decided, rates, rounds = decided_dates(paths), _base_rate_rows(paths), verified_rounds(paths)
        latest = max(decided)
        known = {r["date"]: r for r in rows}
        if latest not in known:
            raise ScheduleError(f"the latest decision in the calendar ({latest}) is not on the page")
        rate_of = dict(rates)
        if rate_of.get(latest.strftime("%Y-%m")) != known[latest]["rate"]:
            raise ScheduleError(f"the page's rate for {latest} differs from data/raw/base_rate_history.csv")
        new = [r for r in rows if r["date"] > latest]
        last_month = rates[-1][0]
        plan = []
        for r in new:
            if not any(d <= r["date"] <= d + timedelta(days=MATCH_WINDOW_DAYS) for d in rounds):
                raise ScheduleError(f"{r['date']} matches no verified round in config/forecast_rounds.json")
            month = r["date"].strftime("%Y-%m")
            if month != _next_month(last_month):
                raise ScheduleError(f"{r['date']} would leave a gap after base-rate month {last_month}; a person "
                                    "decides the months in between")
            plan.append((r, month))
            last_month = month
    except (ScheduleError, OSError, ValueError, KeyError) as error:
        result["refused"] = str(error)
        return result
    write_header = not paths.fetch_log.is_file()
    for r, month in plan:  # every check passed: append at the end, never rewrite
        rate = f"{r['rate']:.2f}".rstrip("0").rstrip(".")
        with paths.calendar.open("a", encoding="utf-8", newline="") as handle:
            handle.write(f"{r['date'].isoformat()}\n")
        with paths.base_rate.open("a", encoding="utf-8", newline="") as handle:
            handle.write(f"{month},{rate}\n")
        with paths.fetch_log.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            if write_header:
                writer.writerow(FETCH_LOG_COLUMNS)
                write_header = False
            check = f"rate inside corridor {r['low']}-{r['high']}; matches a verified round; no month gap"
            writer.writerow([retrieval.isoformat(), "config/nbk_decision_dates.csv", r["date"].isoformat(), SCHEDULE_URL, check])
            writer.writerow([retrieval.isoformat(), "data/raw/base_rate_history.csv", f"{month},{rate}", SCHEDULE_URL, check])
        result["appended"].append(r["date"].isoformat())
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--today", help="YYYY-MM-DD, report only: shows what would be due that day; logs and builds nothing")
    parser.add_argument("--fetch", action="store_true", help="read the NBK schedule page (network) and append checked rows")
    parser.add_argument("--no-build", action="store_true", help="skip forecast-score, dashboard, model-card, ledger, site")
    parser.add_argument("--report", help="write the report as markdown to this path")
    parser.add_argument("--status", help="write the report as JSON to this path")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    if args.today:  # report only: a logged row always carries the real time (no backdating)
        report = run(datetime.combine(date.fromisoformat(args.today), now.timetz()), build=False, log=False)
        print(render(report))
        return 0
    page = None
    if args.fetch:
        try:
            page = fetch_schedule()
        except (OSError, ScheduleError, UnicodeDecodeError) as error:
            page = f"<!-- fetch failed: {error} -->"
    report = run(now, build=not args.no_build, fetch_html=page)
    text = render(report)
    print(text)
    if args.report:
        Path(args.report).write_text(text, encoding="utf-8", newline="\n")
    if args.status:
        Path(args.status).write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8", newline="\n")
    return 1 if report.get("build_failed") or report["action"].startswith("NOT LOGGED") else 0


if __name__ == "__main__":
    raise SystemExit(main())
