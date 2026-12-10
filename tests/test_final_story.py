"""D90: the home page as the brief's seven-beat story. Beats in order with stable anchors, at most three charts in the
evidence beat, each with an action title and alt text, the Usefulness Test in beat 1, the forecast at a glance in beat 4
(number, range, record), the ask with its threshold in beat 7. Relations only (AGENTS.md rule 10): dates and ledger ids
are read from the data files, never typed here."""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

from src import site_build

ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "site" / "index.html").read_text(encoding="utf-8")


def _text(fragment: str) -> str:
    plain = re.sub(r'<span class="gloss-tip"[^>]*>.*?</span>', "", fragment, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", plain))).strip()


def _step(n: int) -> str:
    rest = HOME.split(f'<section id="step-{n}">', 1)[1]
    end = f'<section id="step-{n + 1}">' if n < 7 else '<section id="read-further">'
    return rest.split(end, 1)[0]


def _ledger_ids() -> set[str]:
    with (ROOT / "ledger" / "evidence_ledger.csv").open(encoding="utf-8", newline="") as handle:
        return {row["id"] for row in csv.DictReader(handle)}


def _outside_detail(fragment: str) -> str:
    """The fragment with every story-hidden .detail block removed (nested divs counted)."""
    out, i = [], 0
    while True:
        start = fragment.find('<div class="detail"', i)
        if start < 0:
            out.append(fragment[i:])
            return "".join(out)
        out.append(fragment[i:start])
        depth, j = 0, start
        for tag in re.finditer(r"<(/?)div\b", fragment[start:]):
            depth += -1 if tag.group(1) else 1
            if depth == 0:
                j = start + tag.end()
                break
        i = fragment.find(">", j) + 1


def test_seven_beats_in_order_with_stable_anchors():
    positions = [HOME.find(f'<section id="step-{n}">') for n in range(1, len(site_build.STEP_TITLES) + 1)]
    assert len(positions) == 7 and all(p >= 0 for p in positions)
    assert positions == sorted(positions)
    for n in range(1, 8):
        assert HOME.count(f'<section id="step-{n}">') == 1
        assert f'href="#step-{n}"' in HOME, n


def test_evidence_beat_has_at_most_three_charts_each_with_action_title_and_alt_text():
    step = _step(3)
    charts = re.findall(r"<figure\b.*?</figure>", step, re.S)
    svgs = re.findall(r"<svg\b[^>]*>", step)
    assert 1 <= len(svgs) <= 3 and len(charts) == len(svgs)
    for figure in charts:
        svg = re.search(r"<svg\b[^>]*>", figure).group(0)
        assert 'role="img"' in svg
        label = re.search(r'aria-label="([^"]+)"', svg)
        assert label and len(label.group(1).split()) >= 5, svg
        caption = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", figure, re.S)
        assert caption, figure[:120]
        title = _text(caption.group(1))
        # An action title is a sentence that says what the chart shows: a verb phrase, not a bare label.
        assert len(title.split()) >= 6 and title[:1].isupper(), title


def test_usefulness_test_answers_the_five_questions_in_beat_one():
    step = _step(1)
    block = re.search(r'<div class="usefulness" id="usefulness-test">(.*?)</div>', step, re.S)
    assert block, "Usefulness Test missing from beat 1"
    labels = [_text(x) for x in re.findall(r"<li><strong>(.*?)</strong>", block.group(1))]
    assert labels == ["Decision:", "Without this note:", "Change:", "Cost of error:", "Who benefits:"]
    for item in re.findall(r"<li>(.*?)</li>", block.group(1), re.S):
        assert len(_text(item).split()) >= 4, item
    assert 'data-ledger="decision:binary_threshold_p_cut"' in block.group(1)
    assert "usefulness-test" in _outside_detail(step)


def test_forecast_glance_shows_number_range_and_record_from_the_data():
    step = _step(4)
    visible = _outside_detail(step)
    glance = re.search(r'<ul class="glance" id="forecast-glance">(.*?)</ul>', visible, re.S)
    assert glance, "forecast glance must be visible in the story view"
    body = glance.group(1)
    ids = set(re.findall(r'data-ledger="([^"]+)"', body))
    assert ids <= _ledger_ids()
    for c in ("Decrease", "Hold", "Increase"):
        assert f"dashboard:probabilities/{c}" in ids
        assert {f"dashboard:intervals/{c}/0", f"dashboard:intervals/{c}/1"} <= ids
    scored = json.loads((ROOT / "data" / "processed" / "forecast_scores.json").read_text(encoding="utf-8")).get("scored")
    if not scored:
        assert "no logged forecast has been scored yet" in _text(body)
        return
    last = scored[-1]
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    row = next(i for i, r in enumerate(rows) if r["target_decision_date"] == last["target_decision_date"]
               and r["logged_at_utc"] == last["logged_at_utc"])
    text = _text(body)
    assert site_build.plain_date(last["target_decision_date"]) in text
    assert site_build.plain_date(last["logged_at_utc"][:10]) in text
    assert f"forecast_log:{row}:p_{last['actual'].lower()}" in ids
    assert site_build.CLASS_PAST[last["actual"]] in text
    record = re.search(r"<li data-historical>(.*?)</li>", body, re.S)
    assert record, "the decided target's date may appear only in a data-historical element"
    anchor = re.search(r'href="forecasts\.html#([\w-]+)"', record.group(1)).group(1)
    assert f'id="{anchor}"' in (ROOT / "site" / "forecasts.html").read_text(encoding="utf-8")


def test_beat_seven_states_the_ask_with_its_threshold():
    step = _step(7)
    ids = set(re.findall(r'data-ledger="([^"]+)"', step))
    assert {"decision:binary_threshold_p_cut", "decision:switch_ratio_miss_to_false"} <= ids
    assert "duration" in _text(step)


def test_no_decision_date_is_typed_into_the_story_code():
    """Every date on the story comes from the schedule or the logs; the builder holds no ISO date literal."""
    source = (ROOT / "src" / "site_build.py").read_text(encoding="utf-8")
    start = source.index("def scored_record")
    end = source.index("def forecast_timeline")
    assert not re.search(r"20\d\d-\d\d-\d\d", source[start:end])


def test_risk_beat_names_the_scored_forecast_and_how_a_failure_is_noticed():
    record = site_build.scored_record()
    miss = re.search(r'<p class="box info" id="past-miss" data-historical>(.*?)</p>', _outside_detail(_step(6)), re.S)
    assert bool(miss) == bool(record)
    if not record:
        return
    text = _text(miss.group(1))
    assert site_build.plain_date(record["target"]) in text and "notice early" in text
    assert text.startswith("Where we were wrong:") == (record["rps_model"] > record["rps_always_hold"])
    ids = set(re.findall(r'data-ledger="([^"]+)"', miss.group(1)))
    assert ids and ids <= _ledger_ids() and all(i.startswith(f"forecast_log:{record['row']}:p_") for i in ids)


def test_reality_check_summary_agrees_with_the_frozen_forecast_and_the_scores():
    scores = json.loads((ROOT / "data" / "processed" / "forecast_scores.json").read_text(encoding="utf-8"))
    score = scores.get("reality_check_score")
    page = (ROOT / "site" / "forecasts.html").read_text(encoding="utf-8")
    section = re.search(r'<section id="reality-check" data-historical>(.*?)</section>', page, re.S)
    assert bool(section) == bool(score)
    if not score:
        return
    block = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))["reality_check"]
    body, text = section.group(1), _text(section.group(1))
    ids = set(re.findall(r'data-ledger="([^"]+)"', body))
    assert ids <= _ledger_ids()
    assert {f"reality_check:probabilities/{c}" for c in block["probabilities"]} <= ids
    assert {"reality_check:expected_rate", "reality_check:interval_80/0", "reality_check:interval_80/1",
            "reality_check:benchmark_always_hold", "reality_check:linked_forecast_log_row/expected_score"} <= ids
    assert site_build.plain_date(block["linked_forecast_log_row"]["target_decision_date"]) in text
    assert ("lies inside the 80% range" in text) == score["inside_80"]
    assert ("Where we were wrong" in text) == (
        score["rps_model"] > score["rps_always_hold"]
        or any(v > score["pinball_always_hold"][q] for q, v in score["pinball"].items()))
    assert "One outcome neither confirms nor refutes the model." in text
    # The preregistration leaves the error analysis to a person: an AI draft must say what it is.
    assert "drafted by an AI assistant" in text and "does not replace it" in text
    assert "FILL IN" not in page
