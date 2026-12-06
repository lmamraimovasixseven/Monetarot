"""D71: the opening screen (hero) of the home page. Design only: every value it shows is read from the calendars, the forecast
log, the cleaned decision table and the artifact. Relations only (AGENTS.md rule 10): no date, count or probability is
typed here; each expected value is read from the same files."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from src import site_build, site_hero

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
HOME = (SITE / "index.html").read_text(encoding="utf-8")
MONTHS = "|".join(site_build.MONTH_NAMES)
PLAIN_DATE = re.compile(rf"\b\d{{1,2}} (?:{MONTHS}) \d{{4}}\b")


def _hero(text: str = HOME) -> str:
    return re.search(r'<section class="hero" id="hero".*?</section>', text, re.S).group(0)


def _log() -> list[dict[str, str]]:
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_hero_is_the_first_section_of_the_home_page():
    main = HOME.split('<main id="main">', 1)[1]
    assert main.index('<section class="hero" id="hero"') == main.index("<section")
    assert HOME.count('id="hero"') == 1 and HOME.index('id="hero"') < HOME.index('<section class="lead" id="top">')
    # The Story-view script stays the first inline script, before the hero (D61).
    assert HOME.index("<script>" + site_build.VIEW_SCRIPT) < HOME.index('id="hero"')
    hero = _hero()
    assert ">Monetarot</p>" in hero and site_hero.SUBTITLE in hero
    assert "<svg" not in hero, "the ring is HTML and CSS; the page keeps its chart and dial counts"


def test_hero_names_the_next_decision_from_the_calendars_and_types_no_date():
    target = site_build.pending_rounds()[0]
    hero = _hero()
    if target:
        assert f'data-target="{target}"' in hero
        assert f"Next decision: {site_build.plain_date(target)}" in hero
    # Every written-out date in the hero is the date of the next decision; nothing else.
    assert set(PLAIN_DATE.findall(hero)) <= {site_build.plain_date(target)}
    source = (ROOT / "src" / "site_hero.py").read_text(encoding="utf-8")
    assert not re.search(r"\d{4}-\d{2}-\d{2}", source) and not PLAIN_DATE.search(source), "no typed date in src/site_hero.py"


def test_hero_date_follows_a_different_calendar(tmp_path):
    """The hero writes whatever date the calendars give: two made-up calendars give two different hero dates."""
    from datetime import date, timedelta

    ledger = site_build.Ledger()
    index = site_build.next_log_index()
    features = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))["dashboard"]["model"]["features"]
    latest = date.fromisoformat(site_build.latest_calendar_decision())
    for offset in (40, 75):
        rounds, calendar = tmp_path / f"rounds{offset}.json", tmp_path / f"calendar{offset}.csv"
        future = (latest + timedelta(days=offset)).isoformat()
        rounds.write_text(json.dumps({"verified": True, "rounds": [{"date": future}]}), encoding="utf-8")
        calendar.write_text(f"decision_date\n{latest.isoformat()}\n", encoding="utf-8")
        target = site_build.pending_rounds(1, rounds, calendar)[0]
        assert target == future
        html = site_hero.hero(ledger, target=target, target_text=site_build.plain_date(target), index=index,
                              features=features, forecast_href="#step-4", how_href="#step-5")
        assert f"Next decision: {site_build.plain_date(future)}" in html and f'data-target="{future}"' in html
    empty = site_hero.hero(ledger, target=None, target_text="", index=None, features=features,
                           forecast_href="#step-4", how_href="#step-5")
    assert "data-target" not in empty and not PLAIN_DATE.search(empty) and "No forecast is logged yet" in empty


def test_hero_ring_and_legend_equal_the_logged_probabilities_of_the_next_decision():
    target = site_build.pending_rounds()[0]
    entry = site_build.latest_log_entry(target)
    hero = _hero()
    if not entry:
        assert "No forecast is logged yet for the next decision." in hero
        return
    index, row = entry
    style = re.search(r'<div class="hero-ring" role="img" aria-label="[^"]{20,}" style="([^"]+)"', hero).group(1)
    stops = dict(part.split(":") for part in style.split(";"))
    probabilities = {cls: float(row[f"p_{cls.lower()}"]) for cls in site_hero.CLASSES}
    for cls, p in probabilities.items():
        assert abs(float(stops[f"--p-{cls.lower()}"].rstrip("%")) - 100 * p) < 5e-5, cls
        assert f'data-ledger="forecast_log:{index}:p_{cls.lower()}">{site_build.sd.plain(100 * p, 1)}%<' in hero
    top = max(probabilities, key=probabilities.get)
    assert f'<span class="hr-class">{top}</span><span class="hr-value">{site_build.sd.plain(100 * probabilities[top], 1)}%</span>' in hero


def test_hero_facts_come_from_the_data():
    with (ROOT / "data" / "processed" / "nbk_decisions_clean.csv").open(encoding="utf-8", newline="") as handle:
        latest = max(csv.DictReader(handle), key=lambda r: r["decision_date"])
    hero = _hero()
    assert f'Last decision: <span class="hero-class">{latest["decision"]}</span> at {float(latest["base_rate_after"]):.2f}%' in hero
    count = len(_log())
    assert f"Track record: {count} forecast{'' if count == 1 else 's'} logged" in hero
    assert "<li>Frozen model</li>" in hero
    features = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))["dashboard"]["model"]["features"]
    assert hero.count('class="hr-dot"') == len(features)


def test_hero_actions_lead_to_sections_of_the_page():
    links = re.findall(r'<a class="hero-btn[^"]*" href="#([\w-]+)">([^<]+)</a>', _hero())
    assert [label for _, label in links] == ["See the forecast", "How it works"]
    for anchor, _ in links:
        assert f'id="{anchor}"' in HOME, anchor


def test_hero_styles_use_tokens_only_and_two_accent_colours():
    """D72: past the hero token block, the hero rules name colours only through tokens; two new accent colours at most."""
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    hero_css = css[css.index("/* D71:"):]
    tokens = re.findall(r":root \{(.*?)\}", hero_css, re.S)
    assert len(tokens) == 1
    literals = re.findall(r"oklch\(|#[0-9A-Fa-f]{3,8}\b|rgba?\(|hsla?\(", tokens[0])
    assert len(literals) <= 2, literals  # the glow and the signal accents
    rules = re.sub(r":root \{.*?\}", "", hero_css, count=1, flags=re.S)
    assert not re.search(r"oklch\(|#[0-9A-Fa-f]{3,8}\b|rgba?\(|hsla?\(|font-family:(?!\s*var\()", rules)
    assert "transition: all" not in rules and not re.search(r"transition:[^;]*\b(width|height|top|left)\b", rules)
