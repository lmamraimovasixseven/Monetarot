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


# ----------------------------------------------------------------------------- D73: motion

def _hero_css() -> str:
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    return css[css.index("/* D71:"):]


def test_hero_motion_is_slow_pausable_and_off_under_reduced_motion():
    css = _hero_css()
    turning = re.findall(r"(html\.motion-on (\.hr-[\w-]+)) \{ animation: mo-turn (\d+)s linear infinite; \}", css)
    assert {name for _, name, _ in turning} == {".hr-ticks", ".hr-orbit", ".hr-sweep"}
    assert all(60 <= int(seconds) <= 100 for *_, seconds in turning)
    paused = " ".join(sel for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if "animation-play-state: paused" in body)
    assert all(f"html.motion-on.motion-paused {name}" in paused for _, name, _ in turning)
    # The entrance runs once (about 800 ms) only when the reader has not asked for reduced motion, and a paused scene drops it.
    entrance = css.split("@media (prefers-reduced-motion: no-preference) {", 1)[1].split("\n}", 1)[0]
    assert "hero-rise 0.8s" in entrance and "infinite" not in entrance
    assert "html.motion-paused :is(.hero-head, .hero-dial, .hero-side, .hero-text, .hr-prob) { animation: none; }" in css
    assert re.search(r"@media \(prefers-reduced-motion: reduce\) \{ html:not\(\.motion-user\) \.hero-glow \{ display: none; \} \}", css)
    app = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8")
    block = app.split("/* D73.", 1)[1].split("/* D64.", 1)[0]
    assert '"(hover: hover) and (pointer: fine)"' in block and 'classList.contains("motion-paused")' in block
    assert not re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|localStorage|innerHTML|textContent", block)


def test_browser_hero_motion_pause_reduced_motion_and_pointer_glow():
    """Playwright with a local Chrome (skipped where none is installed)."""
    import functools
    import http.server
    import threading

    import pytest

    sync_api = pytest.importorskip("playwright.sync_api")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/index.html"
    style = "([s, p]) => getComputedStyle(document.querySelector(s))[p]"
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(1400)
            assert page.evaluate(style, [".hr-ticks", "animationName"]) == "mo-turn"
            assert page.evaluate(style, [".hr-ticks", "animationPlayState"]) == "running"
            assert page.evaluate(style, [".hero-head", "opacity"]) == "1"  # the entrance has ended visible
            # The headline, the subtitle and the first action are on the first screen at 1280 x 800.
            for selector in (".hero-title", ".hero-sub", ".hero-btn-main", ".hero-ring"):
                box = page.locator(selector).bounding_box()
                assert box and box["y"] + box["height"] <= 800, selector
            page.mouse.move(400, 500)
            page.mouse.move(420, 520)
            page.wait_for_timeout(600)
            assert page.evaluate(style, [".hero-glow", "opacity"]) == "1"
            page.locator(".motion-toggle").click()
            assert page.evaluate(style, [".hr-ticks", "animationPlayState"]) == "paused"
            page.mouse.move(420, 520)
            page.wait_for_timeout(600)  # the glow fades out (0.4 s) and stays out while paused
            assert page.evaluate(style, [".hero-glow", "opacity"]) == "0"
            for _ in range(60):  # keyboard focus, as a reader moves with Tab
                page.keyboard.press("Tab")
                if page.evaluate("() => document.activeElement.classList.contains('hero-btn-main')"):
                    break
            assert page.evaluate(style, [".hero-btn-main", "outlineStyle"]) == "solid"
            assert not errors, errors
            page.close()
            page = browser.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
            page.goto(url, wait_until="load")
            page.wait_for_timeout(300)
            assert page.evaluate(style, [".hr-ticks", "animationName"]) == "none"
            assert page.evaluate(style, [".hero-head", "animationName"]) == "none"
            assert page.evaluate(style, [".hero-head", "opacity"]) == "1"
            assert page.evaluate(style, [".hero-glow", "display"]) == "none"
            page.close()
            browser.close()
    finally:
        server.shutdown()
