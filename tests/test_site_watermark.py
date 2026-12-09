"""D88: the authors' line on every page. Plain, selectable text in the footer; a decorative copy (aria-hidden) fixed in the
bottom-left corner that covers no text, no control, no Top button, no language switch and no card hub; the same text in
every language; a line at the foot of every printed page. Relations only: the names are the team's names read from
docs/contributions.md (site_lang.TEAM_NAMES), and the text is the one constant of src/site_build.py."""

from __future__ import annotations

import math
import re
from pathlib import Path

import pytest

from src import i18n_audit, site_lang
from src.site_build import AUTHORS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))
CSS = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
CREDIT = f'<p class="credit" translate="no">© {AUTHORS}</p>'
LAYER = f'<div class="wm" aria-hidden="true" translate="no">{AUTHORS}</div>'


def test_the_text_is_the_team_and_needs_no_translation_or_allowlist_entry():
    words = re.findall(r"[A-Za-z]+", AUTHORS)
    assert words and set(words) <= site_lang.TEAM_NAMES == set(words)
    assert site_lang.latin_residue(AUTHORS) == [] and site_lang.latin_residue(f"© {AUTHORS}") == []
    assert AUTHORS not in site_lang.TEXT and f"© {AUTHORS}" not in site_lang.TEXT


def test_every_page_has_the_footer_line_and_one_decorative_layer():
    for page in PAGES:
        text = (SITE / page).read_text(encoding="utf-8")
        footer = re.search(r"<footer>(.*?)</footer>", text, re.S).group(1)
        assert footer.count(CREDIT) == 1, page            # selectable text in the footer, not hidden
        assert text.count(LAYER) == 1, page               # the corner copy, hidden from screen readers
        assert text.count(AUTHORS) == 2, page             # the name is read once (the layer is aria-hidden)
        keys = [site_lang.key_of(AUTHORS), site_lang.key_of(f"© {AUTHORS}")]
        for code, entry in site_lang.read_dictionaries(SITE, page).items():
            assert not any(k in entry.get("keys", {}) for k in keys), (page, code)


def test_the_printed_page_carries_the_line_in_its_page_margin():
    page_rule = re.search(r"@page \{ @bottom-left \{ content: \"([^\"]*)\";", CSS)
    assert page_rule and page_rule.group(1) == AUTHORS
    assert re.search(r"@media print \{ \.wm \{ display: none; \} \}", CSS)


def _rule(selector: str) -> str:
    return re.search(rf"(?m)^{re.escape(selector)} \{{([^}}]*)\}}", CSS).group(1)


def _oklab(name: str) -> tuple[float, float, float]:
    lightness, chroma, hue = (float(v) for v in re.search(rf"--{name}: oklch\(([\d.]+)% ([\d.]+) ([\d.]+)\)", CSS).groups())
    return lightness / 100, chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))


def _srgb(lab: tuple[float, float, float]) -> list[float]:
    """Gamma-encoded sRGB channels in 0..1 (the space in which the browser blends)."""
    L, a, b = lab
    l_, m_, s_ = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
                  (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
    linear = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_, -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
              -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    return [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in (min(1.0, max(0.0, v)) for v in linear)]


def _luminance(srgb: list[float]) -> float:
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(x: list[float], y: list[float]) -> float:
    a, b = _luminance(x), _luminance(y)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def test_footer_line_and_corner_layer_meet_wcag_aa_contrast():
    """From the tokens: the footer line (muted on paper) and the corner layer (paper in difference blend at its opacity,
    on paper and on the dark opening screen) are at least 4.5:1."""
    wm = _rule(".wm")
    assert "color: var(--color-paper)" in wm and "mix-blend-mode: difference" in wm
    alpha = float(re.search(r"opacity: ([\d.]+)", wm).group(1))
    assert "color: var(--color-muted)" in _rule(".credit")
    paper, ink, muted = _srgb(_oklab("color-paper")), _srgb(_oklab("color-ink")), _srgb(_oklab("color-muted"))
    assert re.search(r"--hero-bg: var\(--color-ink\)", CSS)  # the dark opening screen is the ink token
    assert _contrast(muted, paper) >= 4.5
    for backdrop in (paper, ink):  # result = (1 - a) * backdrop + a * |backdrop - paper|
        shown = [(1 - alpha) * b + alpha * abs(b - s) for b, s in zip(backdrop, paper)]
        assert _contrast(shown, backdrop) >= 4.5, backdrop


GEOMETRY = r"""() => {
  const wm = document.querySelector('.wm'), r = wm.getBoundingClientRect(), cs = getComputedStyle(wm);
  const hit = (a) => a.width > 0 && a.height > 0 && a.left < r.right && a.right > r.left && a.top < r.bottom && a.bottom > r.top;
  const seen = (el) => el.checkVisibility ? el.checkVisibility() : el.offsetParent !== null;
  /* The part of an element that can be seen: its box cut by every ancestor that clips (overflow other than visible,
     an <svg> included), so a chart label cut at the edge of its chart counts only where it shows. */
  const shown = (el) => { const a = el.getBoundingClientRect(); let L = a.left, R = a.right, T = a.top, B = a.bottom;
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const c = getComputedStyle(p);
      if (c.overflowX !== 'visible' || c.overflowY !== 'visible') { const q = p.getBoundingClientRect();
        L = Math.max(L, q.left); R = Math.min(R, q.right); T = Math.max(T, q.top); B = Math.min(B, q.bottom); } }
    return {left: L, right: R, top: T, bottom: B, width: R - L, height: B - T}; };
  const covered = [];
  document.querySelectorAll('body *').forEach((el) => {
    if (el === wm || wm.contains(el) || !seen(el)) { return; }
    const own = Array.from(el.childNodes).some((c) => c.nodeType === 3 && c.nodeValue.trim());
    const control = el.matches('a, button, input, select, textarea, summary, label, [tabindex], .lang-switch, .to-top, #hub, .hub, figure, svg, table');
    if ((own || control) && hit(shown(el))) { covered.push(el.tagName + '.' + (el.getAttribute('class') || '') + ' ' + (el.textContent || '').trim().slice(0, 30)); }
  });
  return {left: r.left, right: r.right, top: r.top, bottom: r.bottom, vw: document.documentElement.clientWidth, vh: innerHeight,
          position: cs.position, events: cs.pointerEvents, animation: cs.animationName, transition: cs.transitionDuration,
          hidden: wm.getAttribute('aria-hidden'), text: wm.textContent, credit: document.querySelector('footer .credit').textContent,
          creditSeen: seen(document.querySelector('footer .credit')), creditSelect: getComputedStyle(document.querySelector('footer .credit')).userSelect,
          covered: covered.slice(0, 8)};
}"""


def _check(page, where):
    g = page.evaluate(GEOMETRY)
    assert g["hidden"] == "true" and g["position"] == "fixed" and g["events"] == "none", where
    assert g["animation"] == "none" and g["transition"] == "0s", where
    assert 0 <= g["left"] and g["right"] <= g["vw"] and 0 <= g["top"] and g["bottom"] <= g["vh"], (where, g)
    assert g["text"] == AUTHORS and g["credit"] == f"© {AUTHORS}", where
    assert g["creditSeen"] and g["creditSelect"] != "none", where
    assert not g["covered"], (where, g["covered"])
    return g


def test_browser_layer_covers_nothing_in_every_language_at_360_and_1280_px():
    """Playwright with a local Chrome (skipped where none is installed): every page, EN, RU and KK, at 360 and 1280 px,
    at the top, the middle and the end of the page, and with the Top button shown; then reduced motion and Pause."""
    sync_api = pytest.importorskip("playwright.sync_api")
    tags = {code: tag for code, *_, tag in site_lang.LANGS}
    server = i18n_audit.serve(SITE)
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            for width in (360, 1280):
                page = browser.new_page(viewport={"width": width, "height": 800})
                for name in PAGES:
                    page.goto(f"http://127.0.0.1:{server.server_port}/{name}", wait_until="load")
                    page.evaluate("() => localStorage.removeItem('monetarot-lang')")
                    page.goto(f"http://127.0.0.1:{server.server_port}/{name}", wait_until="load")
                    for code in site_lang.CODES:
                        page.click(f'.lang-switch [data-lang="{code}"]')
                        page.wait_for_function("(t) => document.documentElement.lang === t", arg=tags[code])
                        for at in ("0", "document.documentElement.scrollHeight / 2", "document.documentElement.scrollHeight"):
                            page.evaluate(f"() => window.scrollTo(0, {at})")
                            page.wait_for_timeout(150)  # the Top button appears after about one screen of scrolling
                            _check(page, (name, width, code, at))
                page.close()
            # Reduced motion, and the Pause button: the layer never animates and stays where it is.
            page = browser.new_page(viewport={"width": 360, "height": 800}, reduced_motion="reduce")
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
            before = _check(page, "reduced motion")
            page.close()
            page = browser.new_page(viewport={"width": 360, "height": 800})
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
            if page.locator(".motion-toggle").is_visible():
                page.click(".motion-toggle")
            after = _check(page, "paused")
            assert (before["left"], before["bottom"]) == (after["left"], after["bottom"])
            # Print: the corner layer is not printed (the page margin carries the line), the footer line is.
            page.emulate_media(media="print")
            assert page.evaluate("() => getComputedStyle(document.querySelector('.wm')).display") == "none"
            assert page.evaluate("() => getComputedStyle(document.querySelector('footer .credit')).display") != "none"
            margin = page.evaluate("""() => { if (!window.CSSMarginRule) { return null; }
              for (const s of document.styleSheets) { for (const r of s.cssRules) { if (r instanceof CSSPageRule) {
                for (const m of r.cssRules || []) { if (m.name === 'bottom-left') { return m.style.getPropertyValue('content'); } } } } }
              return ''; }""")
            if margin is not None:  # Chrome 131 and later parse page-margin boxes
                assert margin == f'"{AUTHORS}"'
            page.close()
            browser.close()
    finally:
        server.shutdown()
