"""D93, D94: docs/defence_trace.md is generated and agrees with the ledger; docs/update_drill_rehearsal.md names only cards and
commands that exist. Relations only (AGENTS.md rule 10)."""

from __future__ import annotations

import csv
import re
from pathlib import Path

import run
from src import defence_trace, drill, site_build, trace

ROOT = Path(__file__).resolve().parents[1]
REHEARSAL = (ROOT / "docs" / "update_drill_rehearsal.md").read_text(encoding="utf-8")


def test_the_trace_is_a_fresh_render_and_covers_every_linked_number_of_the_home_page():
    assert (ROOT / "docs" / "defence_trace.md").read_text(encoding="utf-8") == defence_trace.render()
    home = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    linked = set(re.findall(r'data-ledger="([^"]+)"', home))
    assert linked and linked <= {row["id"] for row in defence_trace.rows()}


def test_every_shown_number_is_the_ledger_value_rounded_and_the_ledger_agrees_with_the_artifact():
    with (ROOT / "ledger" / "evidence_ledger.csv").open(encoding="utf-8", newline="") as handle:
        ledger = {row["id"]: row for row in csv.DictReader(handle)}
    for row in defence_trace.rows():
        shown = row["shown"].replace("−", "-").replace("\u00a0", "")
        match = re.fullmatch(r"([+-]?\d+(?:\.(\d+))?)(%?)", shown)
        assert match, row
        value, half_unit = float(ledger[row["id"]]["value"]), 0.5 * 10 ** -len(match.group(2) or "")
        candidates = [value, 100 * value] if match.group(3) else [value]
        assert any(abs(float(match.group(1)) - v) <= half_unit * 1.000001 for v in candidates), row
        assert trace.trace(row["id"]).get("consistent", True), row["id"]
        assert (ROOT / row["script"]).is_file(), row
        for part in row["field"].split("; "):
            assert (ROOT / part.split("#")[0]).exists(), row


def test_rehearsal_covers_every_card_with_commands_that_exist():
    assert re.findall(r"^## Card `(\w+)`", REHEARSAL, re.M) == drill.CARDS
    for card in drill.CARDS:
        assert f"python run.py drill --card {card}`" in REHEARSAL
    assert set(re.findall(r"python run\.py ([\w-]+)", REHEARSAL)) <= set(run.TASKS)
    for path in re.findall(r"`((?:docs|config|src|tests|outputs)/[\w./-]+\.\w+)`", REHEARSAL):
        assert (ROOT / path).is_file(), path
    assert "Rehearsal aid, not evidence" in REHEARSAL


def test_change_note_template_fits_one_hundred_words():
    note = re.search(r"<!-- change-note:start -->(.*?)<!-- change-note:end -->", REHEARSAL, re.S).group(1)
    assert len(re.sub(r"<[^>]*>", "x", note).split()) <= 100
    assert len(note.split()) <= 130 and "<our own assessment>" in note


def test_readme_names_the_team_the_site_the_one_command_and_the_root_documents():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name in site_build.AUTHORS.split(" · "):
        assert name in readme
    for document in ("AI_USE.md", "CONTRIBUTIONS.md", "DECLARATION.md"):
        assert f"({document})" in readme and (ROOT / document).is_file()
    assert "python run.py update" in readme and site_build.site_links()["pages_url"] in readme
    assert "entirely in English" not in readme
