"""D63: motion with meaning. The SVG geometry equals the stored values, the controls start hidden, the static pictures are
complete without JavaScript, motion needs the script and stops under prefers-reduced-motion and the header button.
Relations only (AGENTS.md rule 10): every expected value is read from the ledger, the artifact or the forecast log."""

from __future__ import annotations

import functools
import http.server
import json
import math
import re
import threading
from pathlib import Path

import pytest

from src import site_build, site_motion

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ARTIFACT = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))
LEDGER = site_build.Ledger()


def _page(name: str) -> str:
    return (SITE / name).read_text(encoding="utf-8")


def _figure(page: str, element_id: str) -> str:
    return re.search(rf'<figure[^>]*id="{element_id}"[^>]*>.*?</figure>', _page(page), re.S).group(0)


def test_gauge_needle_and_band_equal_the_stored_score_and_band():
    gauge = _figure("index.html", "gauge")
    score = float(LEDGER.values["dashboard:score"])
    lo, hi = (float(LEDGER.values[f"dashboard:band/{k}"]) for k in (0, 1))
    angle = float(re.search(r'class="g-needle" style="--a:(-?[\d.]+)deg" transform="rotate\((-?[\d.]+) ', gauge).group(1))
    attribute = float(re.search(r'class="g-needle"[^>]*transform="rotate\((-?[\d.]+) ', gauge).group(1))
    assert angle == attribute and abs(angle - 90 * max(-1, min(1, score))) < 5e-4
    band = re.search(r'class="g-band" d="M(-?[\d.]+),(-?[\d.]+) A[\d.,]+ 0 0 1 (-?[\d.]+),(-?[\d.]+)"', gauge).groups()
    for (x, y), value in (((band[0], band[1]), lo), ((band[2], band[3]), hi)):
        ex, ey = site_motion.gauge_point(max(-1.0, min(1.0, value)))
        assert abs(float(x) - ex) <= 0.05 and abs(float(y) - ey) <= 0.05
    # The value as text, clickable through to its ledger row; the zone words with their class shapes.
    assert f'data-ledger="dashboard:score">{site_build.sd.signed(score, 3)}<' in gauge
    assert 'data-ledger="dashboard:band/0"' in gauge and 'data-ledger="dashboard:band/1"' in gauge
    assert all(f">{word}</text>" in gauge for word in ("Cut", "Hold", "Hike")) and gauge.count('class="g-zone"') == 3


def test_ring_segments_equal_the_logged_probabilities_of_the_next_decision():
    target = ARTIFACT["dashboard"]["rounds"]["default"][0]
    index, row = site_build.latest_log_entry(target)
    ring = _figure("index.html", "ring")
    assert f'data-target="{target}"' in ring and site_build.plain_date(row["target_decision_date"]) in ring
    start = 0.0
    for cls in site_motion.FORECAST_CLASSES:
        p = float(LEDGER.values[f"forecast_log:{index}:p_{cls.lower()}"])
        assert p == float(row[f"p_{cls.lower()}"])
        seg = re.search(rf'class="ring-seg ring-{cls.lower()}"[^>]*stroke-dasharray="([\d.]+) 100" stroke-dashoffset="(-?[\d.]+)" style="--p:([\d.]+)"', ring)
        assert seg, cls
        length, offset, css = (float(v) for v in seg.groups())
        assert abs(length - 100 * p) < 5e-5 and length == css and abs(offset + 100 * start) < 5e-5
        assert f'data-ledger="forecast_log:{index}:p_{cls.lower()}">{site_build.sd.plain(100 * p, 1)}%<' in ring
        start += p


def test_orbit_circles_follow_the_stored_counts_and_link_to_their_tables():
    page = _page("corridor.html")
    orbit = _figure("corridor.html", "partner-orbit")
    planets = re.findall(r'<a class="orbit-planet" href="#ev-(\w+)" data-partner="\w+" data-tip="([^"]+)"[^>]*>'
                         r'<circle cx="[\d.]+" cy="[\d.]+" r="([\d.]+)"[^>]*data-count="(\d+)"', orbit)
    assert planets
    counts = {p: int(float(LEDGER.values[f"partners:events/{p}/partner_changes_in_period"])) for p, _, _, _ in planets}
    largest = max(counts.values())
    for partner, tip, radius, shown in planets:
        rises = LEDGER.values[f"partners:events/{partner}/partner_rises_in_period"]
        cuts = LEDGER.values[f"partners:events/{partner}/partner_cuts_in_period"]
        assert int(shown) == counts[partner] and tip.startswith(f"{counts[partner]} changes of the ")
        assert f"({rises} rises, {cuts} cuts)" in tip
        if counts[partner]:  # area proportional to the count
            assert abs(float(radius) / site_motion.ORBIT["max_r"] - math.sqrt(counts[partner] / largest)) < 1e-3
        assert f'id="ev-{partner}"' in page  # the link target exists
        for key in ("changes", "rises", "cuts"):  # the same counts stay in a visible table
            assert f'data-ledger="partners:events/{partner}/partner_{key}_in_period"' in orbit.split('class="orbit-table"', 1)[1]
    assert 'data-ledger="partners:latest/nbk/rate"' in orbit and " hidden" not in orbit.split('class="orbit-table"', 1)[0][-200:]


def test_pipeline_ring_lists_the_stages_of_the_static_list_in_order():
    methods = _page("methods.html")
    static = re.findall(r'<button type="button" class="pipe-node" aria-expanded="true" aria-controls="(pipe-\w+)">([^<]+)</button>', methods)
    ring = _figure("methods.html", "pipe-ring")
    nodes = re.findall(r'<a class="pring-node" href="#(pipe-\w+)" data-target="(pipe-\w+)" data-step="(\d+)" aria-label="\d+\. ([^"]+)">', ring)
    assert static and [(t, label) for _, t, _, label in nodes] == static
    assert [int(k) for _, _, k, _ in nodes] == list(range(len(static)))
    assert all(f'id="{target}"' in methods for target, _ in static)
    assert methods.index('<ol class="pipeline"') < methods.index('id="pipe-ring"') < methods.index('class="pipe-panels"')


def test_controls_start_hidden_and_every_static_picture_is_complete_without_javascript():
    for name in ("index.html", "corridor.html", "methods.html"):
        text = _page(name)
        assert re.search(r'<button type="button" class="pill motion-toggle"[^>]*hidden>', text), name
        assert "motion-on" not in text.split("</head>", 1)[0] and not re.search(r'<html[^>]*class=', text), name
    # The final state is written into the markup: no class is needed to see the needle, the ring and the orbit.
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    assert ".g-needle { transform-origin: 160px 164px; transform: rotate(var(--a)); }" in css
    assert ".ring-seg { stroke-dasharray: var(--p) 100; }" in css
    for rule in re.findall(r"([^{}]+)\{[^{}]*(?:stroke-dasharray: 0 100|rotate\(-90deg\))[^{}]*\}", css):
        assert all(part.strip().startswith("html.motion-on") for part in rule.split(",")), rule


def test_every_animation_needs_the_script_and_stops_on_pause_and_under_reduced_motion():
    css = "".join((SITE / "assets" / name).read_text(encoding="utf-8") for name in ("style.css", "partners.css"))
    infinite = [(sel.strip(), body) for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if "infinite" in body]
    assert infinite
    paused = " ".join(sel for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if "animation-play-state: paused" in body)
    for selector, _ in infinite:
        assert selector.startswith("html.motion-on "), selector
        moving = selector.split()[-1]
        assert f"html.motion-on.motion-paused {moving}" in paused, moving
    assert re.search(r"@media \(prefers-reduced-motion: reduce\) \{ html:not\(\.motion-user\) \* \{[^}]*animation: none !important", css)
    app = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8")
    block = app.split("/* D63.", 1)[1]
    assert "var playing = savedMotion ? savedMotion === \"on\" : !reduced;" in block   # off by default under reduced motion
    assert "try { savedMotion = localStorage.getItem(MOTION_KEY); }" in block and "motionBtn.hidden = false;" in block
    assert not re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|document\.cookie", block)


def test_motion_loads_nothing_from_outside_the_site():
    for path in [*SITE.glob("*.html"), *SITE.glob("assets/*")]:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r'\bsrc="(?:https?:)?//|<link[^>]+href="(?:https?:)?//|url\(\s*["\']?(?:https?:)?//|@import', text), path.name


def _serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_browser_motion_pause_reduced_motion_no_javascript_and_blocked_storage():
    """Playwright with a local Chrome (skipped where none is installed)."""
    sync_api = pytest.importorskip("playwright.sync_api")
    server = _serve()
    base = f"http://127.0.0.1:{server.server_port}"
    arm = "() => getComputedStyle(document.querySelector('.orbit-arm'))"
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            for width in (1280, 360):
                page = browser.new_page(viewport={"width": width, "height": 900})
                messages = []
                page.on("console", lambda m: messages.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
                page.on("pageerror", lambda e: messages.append(f"pageerror: {e}"))
                page.goto(f"{base}/corridor.html", wait_until="load")
                button = page.locator(".motion-toggle")
                assert button.is_visible() and button.inner_text() == "Pause motion"
                assert page.evaluate(arm + ".animationName") == "mo-turn"
                assert page.evaluate(arm + ".animationPlayState") == "running"
                button.click()
                assert button.inner_text() == "Play motion" and page.evaluate(arm + ".animationPlayState") == "paused"
                page.goto(f"{base}/corridor.html", wait_until="load")  # the choice is kept
                assert page.locator(".motion-toggle").inner_text() == "Play motion"
                page.locator(".motion-toggle").click()
                planet = page.locator(".orbit-planet").first
                planet.focus()
                assert page.evaluate(arm + ".animationPlayState") == "paused"  # focus stops the orbit
                assert page.locator(".chart-tip:not([hidden])").inner_text() == planet.get_attribute("data-tip")
                page.goto(f"{base}/index.html", wait_until="load")
                page.locator("#gauge").scroll_into_view_if_needed()
                page.wait_for_function("() => document.querySelector('#gauge').classList.contains('in-view')")
                page.wait_for_timeout(1500)
                score = float(LEDGER.values["dashboard:score"])
                needle = page.evaluate("() => { const m = new DOMMatrix(getComputedStyle(document.querySelector('.g-needle')).transform);"
                                       " return Math.atan2(m.b, m.a) * 180 / Math.PI; }")
                assert abs(needle - 90 * score) < 0.01
                page.goto(f"{base}/methods.html", wait_until="load")
                page.wait_for_timeout(2700)
                assert page.locator(".pring-node.is-on").count() == 1
                assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth")
                assert not messages, (width, messages)
                page.close()
            # Reduced motion: off by default, the button offers Play; pressing it is the reader's choice.
            page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
            page.goto(f"{base}/corridor.html", wait_until="load")
            assert "motion-on" not in page.evaluate("() => document.documentElement.className")
            assert page.evaluate(arm + ".animationName") == "none"
            assert page.locator(".motion-toggle").inner_text() == "Play motion"
            page.locator(".motion-toggle").click()
            assert page.evaluate(arm + ".animationName") == "mo-turn"
            page.close()
            # Storage that throws: the page still works and starts with motion on.
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.add_init_script("Object.defineProperty(window, 'localStorage', {get() { throw new Error('blocked'); }});")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"{base}/corridor.html", wait_until="load")
            page.locator(".motion-toggle").click()
            assert page.locator(".motion-toggle").inner_text() == "Play motion" and not errors
            page.close()
            # Without JavaScript: the button stays hidden and the needle shows the stored score.
            page = browser.new_page(viewport={"width": 1280, "height": 900}, java_script_enabled=False)
            page.goto(f"{base}/index.html", wait_until="load")
            assert not page.locator(".motion-toggle").is_visible() and page.locator("#gauge svg").is_visible()
            needle = page.evaluate("() => { const m = new DOMMatrix(getComputedStyle(document.querySelector('.g-needle')).transform);"
                                   " return Math.atan2(m.b, m.a) * 180 / Math.PI; }")
            assert abs(needle - 90 * float(LEDGER.values["dashboard:score"])) < 0.01
            page.close()
            browser.close()
    finally:
        server.shutdown()
