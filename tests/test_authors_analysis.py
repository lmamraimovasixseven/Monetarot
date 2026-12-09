"""D96: the authors' analysis of the Reality Check on forecasts.html is the text of docs/reality_check_analysis.md, and its
numbers are those of the data files. Nothing is typed here: the expected values are computed from the files."""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

import pytest

from src import site_build

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "reality_check_analysis.md"


def _json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def _analysis() -> str:
    return DOC.read_text(encoding="utf-8").split("# Authors' analysis", 1)[1].strip()


def _section() -> str:
    page = (ROOT / "site" / "forecasts.html").read_text(encoding="utf-8")
    section = re.search(r'<section id="reality-check" data-historical>(.*?)</section>', page, re.S)
    assert section, "the analysis belongs to the Reality Check section, a data-historical element"
    return section.group(1)


def _shown() -> str:
    return re.search(r'<p id="authors-text">(.*?)</p>', _section(), re.S).group(1)


def test_the_analysis_is_shown_word_for_word_below_the_factual_summary():
    body = _section()
    assert body.index("drafted by an AI assistant") < body.index('id="authors-analysis"') < body.index('id="authors-text"')
    assert html.unescape(re.sub(r"<[^>]+>", "", _shown())) == _analysis()
    assert "data/processed/forecast_scores.json" in body.split('id="authors-text"', 1)[1]


def test_the_numbers_of_the_analysis_match_the_data_files():
    score = _json("data/processed/forecast_scores.json")["reality_check_score"]
    frozen = _json("model/artifact.json")["reality_check"]
    probs, (low, high), target = frozen["probabilities"], frozen["interval_80"], frozen["linked_forecast_log_row"]["target_decision_date"]
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        following = min(r["target_decision_date"] for r in csv.DictReader(handle) if r["target_decision_date"] > target)
    text = _analysis()
    for part in (f"On {site_build.plain_date(target)} ", f"base rate at {score['actual_rate']:.2f}%",
                 f"Hold {probs['Hold']:.1%}, Decrease {probs['Decrease']:.1%} and Increase {probs['Increase']:.1%}",
                 f"({low:.2f}%-{high:.2f}%)", f"expected rate of {frozen['expected_rate']:.2f}%",
                 f"{score['actual_rate'] - frozen['expected_rate']:.2f} pp below",
                 f"({score['rps_always_hold']:.3f} against our {score['rps_model']:.3f})", f"{probs['Decrease']:.1%} on a cut",
                 f"the decision of {site_build.plain_date(following)}"):
        assert part in text, part
    # The statements in words.
    assert score["actual_class"] == "Hold" == max(probs, key=probs.get)
    assert score["actual_rate"] == pytest.approx(high)
    assert score["rps_always_hold"] < score["rps_model"]
    # With the outcome Hold the score is (Decrease² + Increase²) / 2: the cut gives most of it.
    assert probs["Decrease"] ** 2 + probs["Increase"] ** 2 == pytest.approx(2 * score["rps_model"], abs=1e-4)
    assert probs["Decrease"] ** 2 > probs["Increase"] ** 2


def test_the_build_stops_if_a_number_of_the_analysis_changes(tmp_path, monkeypatch):
    artifact = _json("model/artifact.json")
    share = f"{artifact['reality_check']['probabilities']['Hold']:.1%}"
    changed = tmp_path / DOC.name
    changed.write_text(DOC.read_text(encoding="utf-8").replace(share, "1" + share), encoding="utf-8")
    monkeypatch.setattr(site_build, "ANALYSIS_PATH", changed)
    with pytest.raises(ValueError, match="differ from the data"):
        site_build.authors_analysis(site_build.Ledger(), artifact)


def test_no_decision_date_is_typed_in_the_code_of_the_analysis():
    source = (ROOT / "src" / "site_build.py").read_text(encoding="utf-8")
    code = source.split("ANALYSIS_PATH = ", 1)[1].split("def reality_check_review", 1)[0]
    assert not re.search(r"20\d\d", code)


def test_the_ai_assistance_is_disclosed():
    log = (ROOT / "docs" / "ai_use.md").read_text(encoding="utf-8")
    assert any("reality_check_analysis.md" in line and "drafted with AI assistance and edited by the authors" in line
               for line in log.splitlines())


def test_the_translations_keep_every_number_and_percent_sign():
    from src.site_lang_text import TEXT

    pattern = next(k for k in TEXT if k.startswith("On {d0} the NBK kept the base rate"))
    slots = sorted(re.findall(r"{[snd][0-9]+}", pattern))
    for translation in TEXT[pattern]:
        assert sorted(re.findall(r"{[snd][0-9]+}", translation)) == slots and translation.count("%") == pattern.count("%")
