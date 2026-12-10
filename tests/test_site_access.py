"""D92: accessibility and downloads of the site. Colours that a colour-blind reader confuses never share a chart; every
chart has a text alternative with its conclusion or its values in each language; every download exists, equals the file in
the repository and is described; text contrast and keyboard focus at 360 and 1280 px. Relations only (AGENTS.md rule 10)."""

from __future__ import annotations

import html
import itertools
import math
import re
from pathlib import Path

import pytest

from src import i18n_audit, site_build, site_dashboard

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))
WIDTHS = (360, 1280)

# Machado, Oliveira and Fernandes (2009), severity 1.0, on linear RGB.
DEFICIENCY = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
CONFUSABLE = 10.0  # distance (CIE76) under which two colours count as confusable here; a choice of this test


def _lab(colour: str, kind: str) -> tuple[float, float, float]:
    linear = [((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92
              for v in (int(colour[i:i + 2], 16) for i in (1, 3, 5))]
    r, g, b = (min(1.0, max(0.0, sum(m * c for m, c in zip(row, linear)))) for row in DEFICIENCY[kind])
    x, y, z = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b, \
        (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    fx, fy, fz = (t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z))
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def _closest(a: str, b: str) -> float:
    return min(math.dist(_lab(a, kind), _lab(b, kind)) for kind in DEFICIENCY)


def test_class_colours_stay_apart_for_colour_blind_readers():
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    tokens = [re.search(rf"--class-{c}: (#[0-9A-Fa-f]{{6}})", css).group(1) for c in ("increase", "hold", "decrease")]
    for colours in (tokens, list(site_dashboard.CLASS_COLOUR.values())):
        for a, b in itertools.combinations(colours, 2):
            assert _closest(a, b) > CONFUSABLE, (a, b, _closest(a, b))


def test_confusable_hues_never_share_a_chart():
    hues = {site_dashboard.PALETTE[k].upper() for k in ("orange", "vermillion", "green", "sky")}
    for page in PAGES:
        for svg in re.findall(r"<svg\b.*?</svg>", (SITE / page).read_text(encoding="utf-8"), re.S):
            used = {c.upper() for c in re.findall(r'(?:fill|stroke)="(#[0-9A-Fa-f]{6})"', svg)} & hues
            for a, b in itertools.combinations(sorted(used), 2):
                assert _closest(a, b) > CONFUSABLE, (page, a, b, _closest(a, b))


def test_every_download_exists_equals_the_repository_file_and_is_described():
    page = (SITE / "data.html").read_text(encoding="utf-8")
    items = re.findall(r'<li><a href="data/([^"]+)" download>([^<]+)</a>(.*?)</li>', page, re.S)
    assert [html.unescape(path) for _, path, _ in items] == [p for p in site_build.DOWNLOADS if (ROOT / p).is_file()]
    for name, path, description in items:
        assert (SITE / "data" / name).read_bytes() == (ROOT / html.unescape(path)).read_bytes(), path
        assert len(re.sub(r"<[^>]+>", "", description).split()) >= 4, path
    for needed in ("ledger/evidence_ledger.csv", "docs/forecast_log.csv", "data/processed/model_panel.csv"):
        assert needed in {path for _, path, _ in items}


@pytest.fixture(scope="module")
def browser():
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as p:
        try:
            instance = p.chromium.launch(channel="chrome")
        except playwright.Error as error:
            pytest.skip(f"no Chrome for the browser checks: {error}")
        server = i18n_audit.serve(SITE)
        yield instance, f"http://127.0.0.1:{server.server_address[1]}/"
        server.shutdown()
        instance.close()


CHARTS_JS = """() => [...document.querySelectorAll('svg')].filter(s => !s.closest('[aria-hidden=true]')).map(s => {
  const f = s.closest('figure'), c = f && f.querySelector('figcaption');
  return {label: s.getAttribute('aria-label') || '', caption: c ? c.textContent.trim() : '',
          values: f ? f.querySelectorAll('.num').length : 0, motion: s.classList.contains('motion-svg')}})"""


def _squeeze(text: str) -> str:
    return re.sub(r"\s+", "", text)


def test_every_chart_has_a_text_alternative_in_each_language(browser):
    """The label says what is drawn; the conclusion is the caption, which describes the chart for a screen reader (checked in
    Chrome's accessibility tree). A small
    interval without a figure has its values in the label; a dial has them as text in its figure."""
    instance, base = browser
    for page in PAGES:
        english: list[dict] = []
        for lang in ("en", "ru", "kk"):
            context = instance.new_context(viewport={"width": 1280, "height": 800})
            context.add_init_script(f"localStorage.setItem('monetarot-lang', '{lang}')")
            tab = context.new_page()
            tab.goto(base + page)
            tab.wait_for_function(f"document.documentElement.lang === '{lang}'")
            tab.evaluate("document.documentElement.classList.remove('story')")  # also the charts the story view folds
            charts = tab.evaluate(CHARTS_JS)
            nodes = context.new_cdp_session(tab).send("Accessibility.getFullAXTree")["nodes"]
            described = [n.get("description", {}).get("value", "") for n in nodes
                         if any(q["name"] == "describedby" for q in n.get("properties", []))]
            for chart in charts:
                if chart["caption"]:
                    assert any(_squeeze(chart["caption"]) == _squeeze(text) for text in described), (page, lang, chart)
            context.close()
            if lang == "en":
                english = charts
            assert len(charts) == len(english)
            for chart, source in zip(charts, english):
                assert len(chart["label"]) >= 20, (page, lang, chart)
                if chart["motion"]:
                    assert chart["values"] or not chart["caption"], (page, lang, chart)
                else:
                    assert len(chart["caption"].split()) >= 5 or re.search(r"\d", chart["label"]), (page, lang, chart)
                if lang != "en":
                    for part in ("label", "caption"):
                        assert not source[part] or (chart[part] != source[part] and re.search("[а-яёА-ЯЁ]", chart[part])), \
                            (page, lang, part, chart)


CONTRAST_JS = """() => {
  const cx = Object.assign(document.createElement('canvas'), {width: 1, height: 1}).getContext('2d', {willReadFrequently: true});
  const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
  const lum = c => { const l = [0, 1, 2].map(i => { const v = c[i] / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * l[0] + .7152 * l[1] + .0722 * l[2]; };
  const bad = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n = 0;
  while (walk.nextNode()) {
    const e = walk.currentNode.parentElement, text = walk.currentNode.data.trim();
    // The opening screen paints its dark ground in a layer of its own, and a class mark is a graphic next to its word.
    if (!text || e.closest('script, style, svg, [aria-hidden=true], :disabled, .hero, .mark') || !e.checkVisibility({opacityProperty: true, visibilityProperty: true})) continue;
    const layers = []; for (let p = e; p; p = p.parentElement) { layers.push(rgba(getComputedStyle(p).backgroundColor)); if (layers.at(-1)[3] > .999) break; }
    const ground = layers.reverse().reduce((b, c) => over(c, b), [255, 255, 255, 1]), s = getComputedStyle(e);
    const [a, b] = [lum(over(rgba(s.color), ground)), lum(ground)], size = parseFloat(s.fontSize);
    const need = size >= 24 || (size >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5; n++;
    if ((Math.max(a, b) + .05) / (Math.min(a, b) + .05) < need) bad.push(e.tagName + '.' + e.className + ': ' + text.slice(0, 40));
  }
  return {n, bad}; }"""


def test_text_contrast_skip_link_and_visible_focus(browser):
    instance, base = browser
    for width in WIDTHS:
        context = instance.new_context(viewport={"width": width, "height": 800}, reduced_motion="reduce")
        tab = context.new_page()
        for page in PAGES:
            tab.goto(base + page)
            result = tab.evaluate(CONTRAST_JS)
            assert result["n"] and not result["bad"], (width, page, result["bad"][:5])
            assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, page)
            for i in range(15):
                tab.keyboard.press("Tab")
                name, shown, skip = tab.evaluate(
                    "() => { const e = document.activeElement, s = getComputedStyle(e); return [e.tagName + '.' + e.className, "
                    "(s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none', e.matches('a.skip-link')]; }")
                assert shown, (width, page, name)
                assert skip == (i == 0), (width, page, name)
        context.close()
