"""D64: Scenario lab on the home page. The browser function is the probability formula of src/model.py, the starting point
reproduces the stored probabilities, and the lab writes, stores and sends nothing.
Relations only (AGENTS.md rule 10): every expected value comes from the model panel, the ledger, the artifact or the log."""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import subprocess
import threading
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from statsmodels.miscmodels.ordinal_model import OrderedModel

from src import model as model_module
from src import site_build, site_lab

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
APP = ROOT / "src" / "site_assets" / "app.js"
HOME = (SITE / "index.html").read_text(encoding="utf-8")
ARTIFACT = json.loads((ROOT / "model" / "artifact.json").read_text(encoding="utf-8"))
LEDGER = site_build.Ledger()
CLASSES = ["Decrease", "Hold", "Increase"]  # column order of src/model.py::_predict_probabilities
SEED = 64  # fixed seed of the test points (AGENTS.md rule 5)


def _model_json() -> dict:
    return json.loads(re.search(r'<script type="application/json" id="model-json">(.*?)</script>', HOME, re.S).group(1))


def _lab() -> str:
    return re.search(r'<section id="scenario-lab".*?</section>', HOME, re.S).group(0)


def _python_probabilities(m: dict, points: np.ndarray) -> np.ndarray:
    """src/model.py::_predict_probabilities on an OrderedModel of the model panel, at the stored slopes and cutpoints."""
    panel = pd.read_csv(ROOT / "data" / "processed" / "model_panel.csv").dropna(subset=m["features"])
    endog = pd.Categorical(panel.y.astype(int), categories=[-1, 0, 1], ordered=True)
    ordered = OrderedModel(endog, panel[m["features"]].astype(float), distr="logit")
    c0, c1 = m["cutpoints"]
    params = np.r_[m["slopes"], c0, np.log(c1 - c0)]  # statsmodels keeps the first cutpoint and the log of the gap
    assert np.allclose(np.asarray(ordered.transform_threshold_params(params))[1:-1], m["cutpoints"], rtol=0, atol=1e-12)
    frame = pd.DataFrame(points, columns=m["features"])
    return model_module._predict_probabilities(ordered, params, frame, feature_names=m["features"])


def _js_engine() -> list[str] | None:
    if shutil.which("node"):
        return ["node"]
    if shutil.which("cscript"):
        return ["cscript", "//nologo", "//E:JScript"]
    return None


def _js_probabilities(m: dict, points: np.ndarray, tmp_path: Path) -> np.ndarray:
    engine = _js_engine()
    if engine is None:
        pytest.skip("no JavaScript engine (node or cscript) on this machine")
    pure = APP.read_text(encoding="utf-8").split("(function () {", 1)[0]  # the pure functions before the page code
    m_literal = json.dumps({"slopes": m["slopes"], "cutpoints": m["cutpoints"], "features": m["features"]})
    calls = "\n".join(f"p = orderedProbabilities(m, [{', '.join(repr(float(v)) for v in row)}]);"
                      " out(p.Decrease.toPrecision(17) + '|' + p.Hold.toPrecision(17) + '|' + p.Increase.toPrecision(17));"
                      for row in points)
    script = tmp_path / "lab_parity.js"
    script.write_text(pure + f"\nvar m = {m_literal}, p; var out = (typeof console !== 'undefined') ? "
                      "function (s) { console.log(s); } : function (s) { WScript.Echo(s); };\n" + calls + "\n", encoding="utf-8")
    lines = [line for line in subprocess.run([*engine, str(script)], capture_output=True, text=True, check=True).stdout.splitlines()
             if line.strip()]
    return np.array([[float(v) for v in line.split("|")] for line in lines])


def _ten_points(m: dict) -> np.ndarray:
    """Ten fixed points inside the slider bounds; the first is the latest decision's input, the starting point of the lab."""
    rng = np.random.default_rng(SEED)
    low = np.array([s["min"] for s in m["slider"]])
    high = np.array([s["max"] for s in m["slider"]])
    return np.vstack([np.array(m["latest"]), rng.uniform(low, high, size=(9, len(low)))])


def test_browser_function_reproduces_src_model_at_ten_fixed_points_to_1e9(tmp_path):
    m = _model_json()
    points = _ten_points(m)
    python = _python_probabilities(m, points)
    browser = _js_probabilities(m, points, tmp_path)
    assert browser.shape == python.shape == (10, 3)
    assert np.max(np.abs(browser - python)) <= 1e-9


def test_starting_point_reproduces_the_stored_probabilities(tmp_path):
    m = _model_json()
    stored = np.array([float(LEDGER.raw(f"dashboard:probabilities/{c}")) for c in CLASSES])
    start = np.array([m["latest"]])
    assert np.max(np.abs(_python_probabilities(m, start)[0] - stored)) <= 1e-12
    assert np.max(np.abs(_js_probabilities(m, start, tmp_path)[0] - stored)) <= 1e-12
    # The sliders start at the stored latest inputs and run between the stored bounds of each factor.
    for i, feature in enumerate(m["features"]):
        slider = re.search(rf'<input id="lab-{feature}"[^>]*>', _lab()).group(0)
        assert float(re.search(r'value="([^"]+)"', slider).group(1)) == float(LEDGER.raw(f"dashboard:model/latest/{i}"))
        assert float(re.search(r'min="([^"]+)"', slider).group(1)) == float(LEDGER.raw(f"dashboard:slider/{i}/min"))
        assert float(re.search(r'max="([^"]+)"', slider).group(1)) == float(LEDGER.raw(f"dashboard:slider/{i}/max"))
    # When the logged forecast is based on the latest decision, its rounded probabilities are the starting point.
    target = ARTIFACT["dashboard"]["rounds"]["default"][0]
    entry = site_build.latest_log_entry(target)
    if entry and entry[1]["based_on_decision"] == ARTIFACT["dashboard"]["latest_decision"]:
        logged = np.array([float(entry[1][f"p_{c.lower()}"]) for c in CLASSES])
        decimals = len(entry[1]["p_hold"].split(".")[1])
        assert np.array_equal(np.round(stored, decimals), logged)


def test_lab_is_labelled_hidden_without_javascript_and_shows_stored_values():
    lab = _lab()
    assert site_lab.LABEL == "What-if on stated assumptions, not a forecast. The model is frozen."
    assert lab.startswith('<section id="scenario-lab" class="lab" aria-labelledby="lab-title" hidden>')
    assert f"<strong>{site_lab.LABEL}</strong>" in lab and 'id="lab-reset"' in lab
    assert lab.count('type="range"') == len(_model_json()["features"])
    for c in CLASSES:
        assert re.search(rf'<td id="lab-p-{c}"><span class="num" data-ledger="dashboard:probabilities/{c}">', lab)
    assert re.search(r'<td id="lab-score"><span class="num" data-ledger="dashboard:score">', lab)
    index = site_build.latest_log_entry(ARTIFACT["dashboard"]["rounds"]["default"][0])[0]
    assert all(f'data-ledger="forecast_log:{index}:p_{c.lower()}"' in lab for c in CLASSES)
    # The what-if marks on the dials start hidden.
    assert re.search(r'<g class="g-whatif" visibility="hidden"', HOME) and re.search(r'<g class="ring-whatif" visibility="hidden"', HOME)
    assert '<p class="m-cap lab-note" id="gauge-whatif" hidden></p>' in HOME and 'id="ring-whatif" hidden' in HOME


def test_lab_code_writes_stores_and_sends_nothing():
    app = APP.read_text(encoding="utf-8")
    block = app.split("/* D64.", 1)[1].split("/* D65.", 1)[0]
    assert not re.search(r"localStorage|sessionStorage|cookie|fetch\(|XMLHttpRequest|sendBeacon|location|history\.|indexedDB", block)
    assert "orderedProbabilities(lm, x)" in block  # the same pure function the parity test runs


def _serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_browser_lab_moves_resets_and_stores_nothing(tmp_path):
    """Playwright with a local Chrome (skipped where none is installed)."""
    sync_api = pytest.importorskip("playwright.sync_api")
    m = _model_json()
    point = _ten_points(m)[1]
    expected = _python_probabilities(m, np.array([point]))[0]
    server = _serve()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            for width in (1280, 360):
                page = browser.new_page(viewport={"width": width, "height": 900})
                messages, requests = [], []
                page.on("console", lambda msg: messages.append(f"{msg.type}: {msg.text}") if msg.type in ("error", "warning") else None)
                page.on("pageerror", lambda e: messages.append(f"pageerror: {e}"))
                page.goto(f"{base}/index.html", wait_until="load")
                page.evaluate("() => document.documentElement.classList.remove('story')")  # the lab is in the full view too
                stored_keys = page.evaluate("() => Object.keys(localStorage).sort()")
                page.on("request", lambda r: requests.append(r.url))
                lab = page.locator("#scenario-lab")
                lab.scroll_into_view_if_needed()
                assert lab.is_visible()
                assert page.locator("#lab-p-Hold .num").count() == 1  # the starting point keeps the ledger link
                for k, value in enumerate(point):
                    page.evaluate("([k, v]) => { var n = document.querySelector('input[data-lab=\"' + k + '\"]');"
                                  " n.value = String(v); n.dispatchEvent(new Event('input')); }", [k, float(value)])
                for c, p in zip(CLASSES, expected):
                    assert page.locator(f"#lab-p-{c}").inner_text() == f"{p * 100:.1f}%"
                score = page.locator("#lab-score").inner_text()
                assert abs(float(score) - (expected[2] - expected[0])) <= 5e-4
                assert page.locator("#gauge-whatif").is_visible() and score in page.locator("#gauge-whatif").inner_text()
                assert page.locator("#ring .ring-whatif").get_attribute("visibility") == "visible"
                assert "Moved from the latest decision" in page.locator("#lab-state").inner_text()
                page.locator("#lab-reset").click()
                assert page.locator("#lab-p-Hold .num").count() == 1 and not page.locator("#gauge-whatif").is_visible()
                assert page.locator("#lab-state").inner_text() == "Starting point: the inputs of the latest decision."
                assert page.evaluate("() => Object.keys(localStorage).sort()") == stored_keys
                assert requests == [] and messages == [], (requests, messages)
                page.close()
            no_js = browser.new_page(java_script_enabled=False)
            no_js.goto(f"{base}/index.html", wait_until="load")
            assert not no_js.locator("#scenario-lab").is_visible() and no_js.locator("#scenario").is_visible()
            no_js.close()
            browser.close()
    finally:
        server.shutdown()
