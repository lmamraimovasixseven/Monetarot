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


# ----------------------------------------------------------------------------- D74: languages, contrast, small screens

def test_every_hero_wording_has_all_four_languages_on_the_page():
    from src import site_lang
    from src.site_lang_text import TEXT

    page = HOME
    start = page.index('<section class="hero" id="hero"')
    end = page.index("</section>", start)
    found = {pattern for element, _kind, pattern, offset in site_lang.candidates(page, "index.html")
             if start <= offset + element.start < end}
    assert {"Next decision: {d0}", "See the forecast", "How it works", site_hero.SUBTITLE} <= found
    dictionaries = {code: json.loads(re.search(rf'<script type="application/json" id="i18n-{code}">(.*?)</script>', page, re.S).group(1))
                    for code in site_lang.CODES}
    for pattern in found:
        assert pattern in TEXT and all(v.strip() for v in TEXT[pattern]), pattern  # Russian, Kazakh, Chinese
        assert all(site_lang.key_of(pattern) in dictionaries[code]["keys"] for code in site_lang.OTHER), pattern
    assert "Monetarot" not in found, "the name is not translated"
    assert "#hero" in dictionaries["en"]["scope"]


def _oklch(text: str) -> tuple[float, float, float]:
    import math

    lightness, chroma, hue = (float(v) for v in re.match(r"oklch\(([\d.]+)% ([\d.]+) ([\d.]+)\)", text).groups())
    return lightness / 100, chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))


def _luminance_oklab(lab: tuple[float, float, float]) -> float:
    L, a, b = lab
    l_, m_, s_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_, -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    r, g, bb = (min(1.0, max(0.0, v)) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * bb


def _luminance_hex(text: str) -> float:
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(int(text[i:i + 2], 16)) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(x: float, y: float) -> float:
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def test_hero_text_and_controls_meet_wcag_aa_contrast():
    """Computed from the tokens in style.css (OKLCH to sRGB): text 4.5:1, focus ring and class hues 3:1 on the dark scene."""
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    token = lambda name: re.search(rf"--{name}: (oklch\([^)]*\)|#[0-9A-Fa-f]{{6}})", css).group(1)  # noqa: E731
    paper, ink = _oklch(token("color-paper")), _oklch(token("color-ink"))
    share = float(re.search(r"--hero-muted: color-mix\(in oklab, var\(--color-paper\) (\d+)%, var\(--color-ink\)\)", css).group(1)) / 100
    muted = tuple(share * p + (1 - share) * i for p, i in zip(paper, ink))
    glow, signal = _oklch(token("hero-glow")), _oklch(token("hero-signal"))
    bg = _luminance_oklab(ink)
    for name, colour in (("ink text", paper), ("muted text", muted), ("hover text", glow)):
        assert _contrast(_luminance_oklab(colour), bg) >= 4.5, name
    assert _contrast(_luminance_oklab(paper), bg) >= 4.5  # main button: ink text on paper
    assert _contrast(_luminance_oklab(glow), bg) >= 4.5   # main button hover: ink text on the glow
    assert _contrast(_luminance_oklab(signal), bg) >= 3   # focus ring
    for cls in ("increase", "hold", "decrease"):
        assert _contrast(_luminance_hex(token(f"class-{cls}")), bg) >= 3, cls  # ring segments as graphics


def test_browser_hero_at_360px_is_one_column_without_horizontal_scroll():
    import functools
    import http.server
    import threading

    import pytest

    sync_api = pytest.importorskip("playwright.sync_api")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            for lang in ("en", "ru", "kk", "zh"):
                page = browser.new_page(viewport={"width": 360, "height": 780})
                page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
                if lang != "en":
                    page.locator(f'.lang-switch [data-lang="{lang}"]').click()
                assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"), lang
                assert page.evaluate("() => getComputedStyle(document.querySelector('#hero')).minHeight") in ("auto", "0px")
                boxes = [page.locator(s).bounding_box() for s in (".hero-head", ".hero-dial", ".hero-side")]
                assert all(b["x"] >= 0 and b["x"] + b["width"] <= 360 for b in boxes), lang
                assert boxes[0]["y"] < boxes[1]["y"] < boxes[2]["y"], "one column: name, ring, facts and actions"
                page.close()
            browser.close()
    finally:
        server.shutdown()


# ----------------------------------------------------------------------------- D75: the guided story

def _storyline() -> str:
    return re.search(r'<div class="storyline" id="storyline">.*?</div>\n<section class="lead" id="top">', HOME, re.S).group(0)


def test_hero_says_what_the_site_is_in_three_sentences_and_points_down():
    hero = _hero()
    lines = re.findall(r'<p class="hero-line">(.*?)</p>', hero)
    assert lines == list(site_hero.HERO_SENTENCES) and len(lines) <= 3
    assert re.search(r'<a class="hero-cue" href="#storyline">' + re.escape(site_hero.SCROLL_CUE), hero)


def test_story_sections_come_in_order_between_the_hero_and_the_detailed_steps():
    story = _storyline()
    found = re.findall(r'<section class="story-sec" id="([\w-]+)" aria-labelledby="[\w-]+"><div class="story-copy">'
                       r'<h2 class="story-h" id="[\w-]+">([^<]+)</h2>', story)
    assert found == [(key, title) for key, title, _ in site_hero.STORY]
    assert HOME.index('id="hero"') < HOME.index('id="storyline"') < HOME.index('<section class="lead" id="top">') < HOME.index('id="step-1"')
    # The detailed steps are not part of the story; the on-page list still names only them (D60).
    onpage = re.search(r'<nav class="onpage".*?</nav>', HOME, re.S).group(0)
    assert not any(key in onpage for key, _, _ in site_hero.STORY)
    for key, _, _ in site_hero.STORY:
        part = story.split(f'id="{key}"', 1)[1].split('<section class="story-sec"', 1)[0]
        text = re.search(r'<p class="story-text">(.*?)</p>', part, re.S).group(1)
        plain = re.sub(r'<span class="gloss-tip"[^>]*>.*?</span>', "", text, flags=re.S)
        ends = re.findall(r"[.!?](?=\s|$)", re.sub(r"<[^>]+>", "", plain).strip())
        assert 1 <= len(ends) <= 3, (key, len(ends))  # two or three sentences (Explore has one)
        visual = part.split('<div class="story-visual">', 1)[1]
        assert re.match(r"\s*<(ul|p|div)[ >]", visual), key  # one visual in every section


def test_every_learn_more_link_goes_to_an_existing_anchor_or_page():
    story = _storyline()
    links = re.findall(r'<p class="story-more"><a href="([^"]+)" aria-describedby="([\w-]+)">Learn more</a></p>', story)
    assert [href for href, _ in links] == [target for _, _, target in site_hero.STORY]
    for href, described in links:
        assert f'id="{described}"' in story
        page, _, anchor = href.partition("#")
        text = (SITE / page).read_text(encoding="utf-8") if page else HOME
        assert not anchor or f'id="{anchor}"' in text, href
    for label, href in site_hero.EXPLORE:
        page, _, anchor = href.partition("#")
        assert (SITE / page).is_file() if page else f'id="{anchor}"' in HOME, label


def test_story_types_no_date_and_reads_its_values_from_the_files():
    story = _storyline()
    target = site_build.pending_rounds()[0]
    log = _log()
    allowed = {site_build.plain_date(target)} | {site_build.plain_date(r["logged_at_utc"][:10]) for r in log}
    outside = re.sub(r"<tr data-historical>.*?</tr>", "", story, flags=re.S)
    assert set(PLAIN_DATE.findall(outside)) <= allowed
    # The table holds the latest scored forecast and the forecast for the next decision, so the page does not grow with the
    # log; the full track record is on forecasts.html.
    rows = re.findall(r"<tr( data-historical)?><td>([^<]+)</td>", story)
    scores = json.loads((ROOT / "data" / "processed" / "forecast_scores.json").read_text(encoding="utf-8"))["scored"]
    keys = {(s["target_decision_date"], s["logged_at_utc"]) for s in scores}
    scored = [r for r in log if (r["target_decision_date"], r["logged_at_utc"]) in keys]
    entry = site_build.latest_log_entry(target)
    expected = [(" data-historical", site_build.plain_date(r["target_decision_date"])) for r in scored[-1:]]
    if entry and (entry[1]["target_decision_date"], entry[1]["logged_at_utc"]) not in keys:
        expected.append(("", site_build.plain_date(target)))
    assert rows == expected
    features = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))["dashboard"]["model"]["features"]
    from src.ingest import ASSUMED_LAG_MONTHS

    assert f"The model reads {len(features)} monthly factors" in story and f"the factor month {ASSUMED_LAG_MONTHS} months before" in story
    assert story.count('class="st-month') == ASSUMED_LAG_MONTHS + 1
    ledger = site_build.Ledger()
    for key in ("n:n_estimation", "n:n_holdout"):
        assert f'data-ledger="{key}">{ledger.values[key]}<' in story
    with (ROOT / "data" / "processed" / "nbk_decisions_clean.csv").open(encoding="utf-8", newline="") as handle:
        latest = max(csv.DictReader(handle), key=lambda r: r["decision_date"])
    assert f'<p class="st-figure">{float(latest["base_rate_after"]):.2f}%</p>' in story
    assert site_build.FROZEN in story and "better" not in re.sub(r"<[^>]+>", "", story).lower()
    source = (ROOT / "src" / "site_hero.py").read_text(encoding="utf-8")
    assert not re.search(r"\d{4}-\d{2}-\d{2}", source) and not PLAIN_DATE.search(source)


def test_story_verdict_is_never_stronger_than_the_stored_one():
    ledger = site_build.Ledger()
    low, high = float(ledger.raw("n:rmse_ratio_ci_low")), float(ledger.raw("n:rmse_ratio_ci_high"))
    separates = (not (low <= 1 <= high), float(ledger.raw("n:dm_squared_error_p")) < 0.05)
    limits = _storyline().split('id="story-limits"', 1)[1].split('<section class="story-sec"', 1)[0]
    assert ("cannot be told apart from always predicting a hold" in limits) == (not any(separates))


def test_every_story_wording_has_all_four_languages_on_the_page():
    from src import site_lang
    from src.site_lang_text import TEXT

    start, end = HOME.index('<div class="storyline"'), HOME.index('<section class="lead" id="top">')
    found = {pattern for element, _kind, pattern, offset in site_lang.candidates(HOME, "index.html")
             if start <= offset + element.start < end}
    assert {title for _, title, _ in site_hero.STORY} <= found and "Learn more" in found
    ru = json.loads(re.search(r'<script type="application/json" id="i18n-ru">(.*?)</script>', HOME, re.S).group(1))["keys"]
    for pattern in found:
        assert pattern in TEXT and all(v.strip() for v in TEXT[pattern]), pattern
        assert site_lang.key_of(pattern) in ru, pattern
    for sentence in site_hero.HERO_SENTENCES:
        assert sentence in TEXT


def test_story_rail_needs_the_script_and_the_fade_follows_motion():
    story = _storyline()
    rail = re.search(r'<nav class="story-rail" aria-label="Story" hidden><ol>(.*?)</ol></nav>', story).group(1)
    assert re.findall(r'href="#([\w-]+)"', rail) == [key for key, _, _ in site_hero.STORY]
    css = _hero_css()
    assert "html.motion-on .story-sec.st-prep { opacity: 0; transform: translateY(16px); }" in css
    assert "html.motion-paused .story-sec.st-prep { opacity: 1; transform: none; }" in css
    app = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8")
    block = app.split("/* D75.", 1)[1].split("/* D64.", 1)[0]
    assert "storyRail.hidden = false;" in block and 'classList.contains("motion-paused")' in block
    assert not re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|localStorage|innerHTML|textContent", block)
