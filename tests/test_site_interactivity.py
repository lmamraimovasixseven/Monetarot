"""D54: clickable numbers (lazy per-page source index) and the date slider of the track-record chart."""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
REPORT = json.loads((SITE / "build_report.json").read_text(encoding="utf-8"))
BUDGET = json.loads((ROOT / "config" / "site_budget.json").read_text(encoding="utf-8"))
TEXT_FILES = [*SITE.glob("*.html"), *SITE.glob("assets/*"), *SITE.glob("data/sources-*.json")]


def _index(page: str) -> dict:
    return json.loads((SITE / "data" / f"sources-{page.removesuffix('.html')}.json").read_text(encoding="utf-8"))


def test_source_indexes_cover_every_ledger_id_used_on_the_site():
    covered = set()
    for path in SITE.glob("data/sources-*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["csv"] == "data/evidence_ledger.csv" and (SITE / data["csv"]).is_file()
        for key, refs in data["ids"].items():
            assert len(refs) == len(data["fields"]) and all(0 <= r < len(data["strings"]) for r in refs), key
        covered |= set(data["ids"])
    assert set(REPORT["ledger_ids_used"]) <= covered


def test_every_number_on_a_page_is_in_that_pages_index_with_the_ledger_values():
    import csv

    with (ROOT / "ledger" / "evidence_ledger.csv").open(encoding="utf-8", newline="") as handle:
        ledger = {row["id"]: row for row in csv.DictReader(handle)}
    for page in REPORT["pages"]:
        used = set(re.findall(r'data-ledger="([^"]+)"', (SITE / page).read_text(encoding="utf-8")))
        if not used:
            continue
        assert 'src="assets/app.js"' in (SITE / page).read_text(encoding="utf-8"), page
        data = _index(page)
        assert used <= set(data["ids"]), (page, sorted(used - set(data["ids"]))[:5])
        for key in sorted(used)[:50]:
            row = dict(zip(data["fields"], (data["strings"][r] for r in data["ids"][key])))
            assert all(row[field] == ledger[key][field] for field in data["fields"]), key


def test_slider_ids_written_by_the_script_are_in_the_home_index():
    data = json.loads(re.search(r'<script type="application/json" id="track-json">(.*?)</script>',
                                (SITE / "index.html").read_text(encoding="utf-8")).group(1))
    ids = set(_index("index.html")["ids"])
    n = len(data["dates"])
    assert {f"dashboard:track_record/score/{i}" for i in range(n)} <= ids
    assert {f"dashboard:probabilities/{c}" for c in ("Decrease", "Hold", "Increase")} | {"dashboard:band/0", "dashboard:band/1"} <= ids
    artifact = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))["dashboard"]
    assert data["dates"] == artifact["track_record"]["dates"] and data["actual"] == artifact["track_record"]["actual"]
    assert all(abs(a - b) < 1e-6 for a, b in zip(data["score"], artifact["track_record"]["score"]))
    assert data["stored"]["date"] == artifact["latest_decision"] == data["dates"][-1]


def test_no_page_loads_an_external_resource():
    for path in TEXT_FILES:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r'\bsrc="(?:https?:)?//|<link[^>]+href="(?:https?:)?//|url\(\s*["\']?(?:https?:)?//|@import|fetch\(\s*["\']https?:', text), path.name


def test_no_cyrillic_in_pages_assets_or_source_indexes():
    """D65: outside the language dictionaries and the language names of the switch (both removed by site_lang.strip)
    no page, asset or source index holds Cyrillic or Chinese text."""
    from src import site_lang

    for path in TEXT_FILES:
        text = path.read_text(encoding="utf-8")
        text = site_lang.strip(text) if path.suffix == ".html" else text
        assert not re.search("[Ѐ-ӿ　-〿㐀-鿿豈-﫿＀-￯]", text), path.name


def test_home_page_initial_load_grows_by_at_most_the_budget():
    now = sum((SITE / p).stat().st_size for p in ("index.html", "assets/style.css", "assets/app.js"))
    assert now == REPORT["index_bytes_with_assets"]
    assert now - BUDGET["baseline_index_bytes_with_assets"] <= BUDGET["max_growth_bytes"]
    # D85: each other language view is the default view plus that language's file, added when the reader picks it.
    from src import site_lang

    for code in site_lang.OTHER:
        view = now + (SITE / site_lang.lang_file("index.html", code)).stat().st_size
        assert view == REPORT["index_bytes_by_language"][code], code
        assert view <= BUDGET["language_view_limit_bytes"], (code, view)
    try:
        old = subprocess.run(["git", "show", f"{BUDGET['baseline_commit']}:site/build_report.json"], cwd=ROOT,
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return  # shallow clone without the baseline commit: the recorded baseline is used
    assert json.loads(old)["index_bytes_with_assets"] == BUDGET["baseline_index_bytes_with_assets"]


def test_without_javascript_the_slider_is_hidden_and_the_chart_unchanged():
    home = (SITE / "index.html").read_text(encoding="utf-8")
    assert '<div id="track-slider" class="track-slider" hidden>' in home
    assert 'id="tr-cursor"' in home and 'visibility="hidden"' in home
    assert 'aria-describedby="tr-hint"' in home and "Drag or use the arrow keys." in home and 'aria-live="polite"' in home
    figure = home.split('<figure id="track-record">', 1)[1].split("</figure>", 1)[0]
    assert figure.count("<circle") == len(json.loads(re.search(r'id="track-json">(.*?)</script>', home).group(1))["dates"])


def _js(body: str) -> list[str]:
    engine = ["node"] if shutil.which("node") else (["cscript", "//nologo", "//E:JScript"] if shutil.which("cscript") else None)
    if engine is None:
        pytest.skip("no JavaScript engine")
    source = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8").split("(function () {")[0]
    script = ROOT / ".pytest-temp" / "site_interactivity.js"
    script.parent.mkdir(exist_ok=True)
    script.write_text(source + "var out = (typeof console !== 'undefined') ? function (s) { console.log(s); } : function (s) { WScript.Echo(s); };\n"
                      + body, encoding="utf-8")
    return subprocess.run([*engine, str(script)], capture_output=True, text=True, check=True).stdout.splitlines()


def test_slider_readout_logic():
    """trackReadout / trackValueText read stored values only; the label follows the holdout start."""
    t = ('var t = {dates: ["2020-01-10", "2024-09-02", "2026-10-27"], holdout_start: "2024-09-02", score: [0.12345, -0.0004, -0.3057],'
         ' actual: [1, 0, -1], stored: {date: "2026-10-27"}};\n')
    lines = _js(t + "var k, r; for (k = 0; k < 3; k++) { r = trackReadout(t, k); out(r.date + '|' + r.score + '|' + r.decision + '|' + r.sample + '|' + r.stored); }\n"
                "out(trackValueText(t, 1));\n")
    assert lines[0] == "2020-01-10|+0.123|hike|in-sample fit|false"
    assert lines[1] == "2024-09-02|0.000|hold|holdout (out of sample)|false"  # rounds to zero: no sign (D42)
    assert lines[2] == "2026-10-27|-0.306|cut|holdout (out of sample)|true"
    assert lines[3] == "2 September 2024: score 0.000, NBK decision hold, holdout (out of sample)"


def test_source_row_decodes_the_compact_index():
    lines = _js('var ix = {fields: ["value", "source"], strings: ["0.5", "model/artifact.json"], ids: {"a:b": [0, 1]}};\n'
                "var r = sourceRow(ix, 'a:b'); out(r.value + '|' + r.source); out('' + sourceRow(ix, 'missing'));\n")
    assert lines == ["0.5|model/artifact.json", "null"]


def test_browser_source_window_and_slider():
    """Playwright with a local Chrome; skipped where neither is installed (CI)."""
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
            page = browser.new_page(viewport={"width": 360, "height": 800})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
            number = page.locator("#step-2 [data-ledger]").first
            assert number.get_attribute("role") == "button" and number.get_attribute("tabindex") == "0"
            number.focus()
            page.keyboard.press("Enter")
            page.wait_for_selector("#src-pop dt:has-text('Script')", timeout=5000)
            text = page.locator("#src-pop").inner_text()
            assert number.get_attribute("data-ledger") in text and "python run.py trace" in text
            page.keyboard.press("Escape")
            assert page.locator("#src-pop").is_hidden()
            assert page.evaluate("() => document.activeElement.getAttribute('data-ledger')") == number.get_attribute("data-ledger")
            slider = page.locator("#tr-pos")
            assert "holdout (out of sample)" in slider.get_attribute("aria-valuetext")
            assert "Model probabilities:" in page.locator("#tr-out").inner_text()
            slider.focus()
            for _ in range(60):
                page.keyboard.press("ArrowLeft")
            assert "in-sample fit" in slider.get_attribute("aria-valuetext")
            assert "not stored for this date" in page.locator("#tr-out").inner_text()
            assert page.locator("#tr-cursor").get_attribute("visibility") == "visible"
            assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            assert not errors
            browser.close()
    finally:
        server.shutdown()


# ----------------------------------------------------------------------------- D56: visual interactivity

def _has_pending_forecast() -> bool:
    """A logged forecast whose decision is not in data/processed/forecast_scores.json yet."""
    import csv

    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        logged = {(r["target_decision_date"], r["logged_at_utc"]) for r in csv.DictReader(handle)}
    scored = json.loads((ROOT / "data" / "processed" / "forecast_scores.json").read_text(encoding="utf-8"))["scored"]
    return bool(logged - {(s["target_decision_date"], s["logged_at_utc"]) for s in scored})


def _page(name: str) -> str:
    return (SITE / name).read_text(encoding="utf-8")


def test_d56_every_feature_has_its_hook_in_the_built_html():
    home, evidence, methods = _page("index.html"), _page("evidence.html"), _page("methods.html")
    corridor, log = _page("corridor.html"), _page("forecasts.html")
    slider = home.split('id="track-slider"', 1)[1].split('id="tr-pos"', 1)[0]
    assert {"all", "3y", "12m"} <= set(re.findall(r'data-range="(\w+)"', slider))                      # A2
    assert set(re.findall(r'data-class="(\w+)"', slider)) == {"Increase", "Hold", "Decrease"}          # A3
    assert '"colors":' in home and "Hover or touch the chart" in home                                   # A1, A4
    assert 'id="round-layout"' in home and 'data-layout="overlay"' in home                               # B2
    for hook in ('id="fx-chart"', 'data-sort="size"', 'data-sort="name"', 'id="ovb-toggle"', 'id="rps-chart"',
                 'id="holdout-panel"', 'id="holdout-toggle"', 'id="recall-chart"'):                       # C1-C4
        assert hook in evidence, hook
    assert 'id="corridor-band"' in corridor and 'id="cb-json"' in corridor and corridor.count("(your assumption)") == 2  # D
    assert "credit constraint is not identified" in corridor
    assert 'class="sortable"' in log and 'data-filter="log-table"' in log                                    # E
    assert ('class="countdown"' in log) == _has_pending_forecast()  # D66: a countdown only while a forecast is pending
    assert 'class="read-card' in home and 'class="timeline"' in home                                    # F1, F3
    assert methods.count('class="pipe-node"') == 5 and 'class="limit-card limit-caution"' in methods     # F2, F4
    for page in ("index.html", "evidence.html", "methods.html"):
        assert 'class="gloss"' in _page(page) and '<nav class="onpage"' in _page(page), page            # F6, F7


def test_d56_controls_are_hidden_without_javascript_and_the_static_content_stays():
    home, evidence, log, methods = _page("index.html"), _page("evidence.html"), _page("forecasts.html"), _page("methods.html")
    assert '<div class="chart-tools" id="round-layout" role="group" aria-label="Layout of the two rounds" hidden>' in home
    assert '<div class="chart-tools" role="group" aria-label="Sort the factors" hidden>' in evidence
    assert 'id="holdout-toggle" aria-expanded="true" aria-controls="holdout-panel" hidden>' in evidence
    assert '<div id="holdout-panel" class="click-panel"><p>Holdout RMSE ratio' in evidence             # panel text visible without JS
    assert '<div class="table-filter" hidden>' in log
    assert ("pending (decision on" in log) == _has_pending_forecast()                                  # countdown fallback text
    assert not re.search(r'class="pipe-panel"[^>]*hidden', methods) and not re.search(r'class="card-rest"[^>]*hidden', home)
    assert home.count('<figure id="track-record">') == 1 and home.count('class="tr-dot"') == 0            # the static chart is the fallback


def test_d56_chart_data_match_the_artifact_and_the_ledger():
    import csv as _csv

    artifact = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))
    with (ROOT / "ledger" / "evidence_ledger.csv").open(encoding="utf-8", newline="") as handle:
        ledger = {row["id"]: row["value"] for row in _csv.DictReader(handle)}
    cb = json.loads(re.search(r'id="cb-json">(.*?)</script>', _page("corridor.html")).group(1))
    block = artifact["carry_corridor"]
    assert cb["months"][-1] == block["month"] and cb["rate"][-1] == pytest.approx(block["nbk_rate"])
    assert cb["base"][-1] + block["defaults"]["premium"] == pytest.approx(block["current"]["lower"], abs=1e-6)
    assert cb["base"][-1] + block["defaults"]["cap"] == pytest.approx(block["current"]["upper"], abs=1e-6)
    pairs = [pair for page in ("evidence.html", "index.html") for pair in re.findall(r'data-ledger="([^"]+)" data-shown="([^"]+)"', _page(page))]
    assert pairs
    for key, shown in pairs:
        decimals = len(shown.split(".")[-1]) if "." in shown else 0
        assert float(shown) == pytest.approx(float(ledger[key]), abs=0.5 * 10 ** -decimals + 1e-12), key


def test_d56_glossary_sentences_live_in_src_and_each_term_is_explained_once_per_page():
    import html

    from src import site_interactive as si

    sentences = {sentence for _, sentence in si.GLOSSARY.values()}
    for page in REPORT["pages"]:
        tips = re.findall(r'<span class="gloss-tip" role="tooltip" id="gloss-([a-z-]+)">([^<]+)</span>', _page(page))
        assert len(tips) == len({key for key, _ in tips}), page
        assert all(html.unescape(text) in sentences for _, text in tips), page


def test_d56_site_files_are_lf_and_every_local_link_resolves():
    for path in SITE.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".js", ".css", ".json"}:
            assert b"\r" not in path.read_bytes(), path
    for page in REPORT["pages"]:
        text = _page(page)
        for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
            if re.match(r"(?:https?:|mailto:|data:)", ref):
                continue
            target, _, anchor = ref.partition("#")
            file = SITE / (target or page)
            assert file.is_file(), (page, ref)
            if anchor and file.suffix == ".html":
                assert f'id="{anchor}"' in file.read_text(encoding="utf-8"), (page, ref)
        if "data-ledger=" in text:
            assert (SITE / "data" / f"sources-{page.removesuffix('.html')}.json").is_file(), page


def test_d56_two_builds_are_byte_identical(tmp_path):
    from src import site_build

    first, second = tmp_path / "a", tmp_path / "b"
    site_build.build(first)
    site_build.build(second)
    files = sorted(p.relative_to(first) for p in first.rglob("*") if p.is_file())
    assert files == sorted(p.relative_to(second) for p in second.rglob("*") if p.is_file())
    for relative in files:
        data = (first / relative).read_bytes()
        assert data == (second / relative).read_bytes(), relative
        if relative.suffix in {".html", ".json"}:
            assert b"Math.random" not in data and b"Date.now" not in data, relative


def test_d56_browser_smoke_on_every_page_at_two_widths():
    """Playwright with a local Chrome (skipped where none is installed): zero console errors and warnings, no failed
    request, no horizontal scroll; a number, a chart point, the slider and a legend item work."""
    sync_api = pytest.importorskip("playwright.sync_api")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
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
                page.on("response", lambda r: messages.append(f"{r.status} {r.url}") if r.status >= 400 else None)
                for name in REPORT["pages"]:
                    page.goto(f"{base}/{name}", wait_until="load")
                    assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"), (width, name)
                    number = page.locator("span[data-ledger]:visible").first
                    if number.count():
                        number.click()
                        page.wait_for_selector("#src-pop dt:has-text('Script')", timeout=5000)
                        page.keyboard.press("Escape")
                    assert not messages, (width, name, messages)
                page.goto(f"{base}/index.html", wait_until="load")
                page.locator("#track-record").scroll_into_view_if_needed()
                page.locator("#track-record circle.tr-dot").nth(10).click()
                page.wait_for_selector("#src-pop dt:has-text('Script')", timeout=5000)
                assert "dashboard:track_record/score/10" in page.locator("#src-pop").inner_text()
                page.keyboard.press("Escape")
                legend = page.locator('#track-slider [data-class="Hold"]')
                legend.click()
                assert legend.get_attribute("aria-pressed") == "false"
                page.locator('#track-slider [data-range="12m"]').click()
                slider = page.locator("#tr-pos")
                slider.focus()
                page.keyboard.press("ArrowLeft")
                assert "score" in slider.get_attribute("aria-valuetext")
                assert not messages, (width, messages)
                page.close()
            browser.close()
    finally:
        server.shutdown()
