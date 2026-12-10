"""D97: every chart has a title that states a conclusion, no chart label is clipped in any language at a phone or a desktop
width, and every page names the files of its numbers without a ledger row. Relations only (AGENTS.md rule 10)."""

from __future__ import annotations

import html
import re
from pathlib import Path

import pytest

from src import i18n_audit, site_build, site_motion, site_partners

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))
# A conclusion has a finite verb; a label ("Policy pressure score", "Rates, 2015 to 2026") has none.
VERB = re.compile(r"\b(is|are|was|were|has|have|had|held|take|takes|push|pushes|stay|stayed|differs?|meets?|picks?|changed|leans?|makes?|feeds?|"
                  r"states?|ranged|gives?|falls?|rises?)\b")


def _text(markup: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", markup))).strip()


def test_every_chart_has_an_action_title():
    seen = 0
    for page in PAGES:
        body = (SITE / page).read_text(encoding="utf-8")
        figures = re.findall(r"<figure\b.*?</figure>", body, re.S)
        for figure in figures:
            caption = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", figure, re.S)
            assert caption, (page, figure[:120])
            title = _text(caption.group(1))
            if 'id="hero-dial"' in figure:  # the opening ring names the decision; its conclusion is written inside the ring
                assert "most likely" in _text(figure) or "No forecast is logged yet" in _text(figure)
                continue
            assert len(title.split()) >= 6 and title[:1].isupper() | title[:1].isdigit() and VERB.search(title), (page, title)
            seen += 1
        # Outside a figure there are only the small interval marks of the what-if rows; their values are in the label.
        for svg in re.findall(r"<svg\b[^>]*>", re.sub(r"<figure\b.*?</figure>", "", body, flags=re.S)):
            assert 'aria-hidden="true"' in svg or ('class="wi-line"' in svg and re.search(r'aria-label="[^"]*\d', svg)), (page, svg)
    assert seen


def test_the_titles_follow_the_plotted_values():
    title = site_motion.gauge_title
    assert "towards a cut, but its band includes zero" in title(-0.3, -0.7, 0.1)
    assert "towards a hike, and its band does not include zero" in title(0.3, 0.1, 0.5)
    ru, cn, ecb = site_partners.PARTNERS
    above, crossing = [1.0, None, 2.0], [1.0, -1.0, 2.0]
    assert "all three" in site_partners.rates_title({ru: above, cn: above, ecb: above})
    assert "not always above that of Russia" in site_partners.rates_title({ru: crossing, cn: above, ecb: above})
    assert "Each partner rate" in site_partners.rates_title({ru: crossing, cn: crossing, ecb: crossing})


def test_every_page_names_the_files_of_its_numbers_without_a_ledger_row():
    for page in PAGES:
        body = (SITE / page).read_text(encoding="utf-8")
        assert "Every number has a row" not in body, page
        files = site_build.PAGE_SOURCES.get(page, [])
        note = re.search(r'<p id="page-sources">(.*?)</p>', body, re.S)
        assert bool(note) == bool(files), page
        for name in files:
            assert (ROOT / name).exists() and name in note.group(1), (page, name)
    # The scores have no ledger row: the file is named next to them.
    for page, anchor in (("forecasts.html", 'id="track-table"'), ("index.html", 'id="forecast-log"')):
        after = (SITE / page).read_text(encoding="utf-8").split(anchor, 1)[1]
        assert "Outcomes and scores: data/processed/forecast_scores.json." in after.split("<h2", 1)[0], page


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


# Labels cut by the edge of their drawing, of a clipping parent or of the window. A parent that really scrolls hides nothing.
CLIPPED_JS = """() => { const out = [];
  for (const t of document.querySelectorAll('svg text')) {
    if (t.closest('[aria-hidden=true]') || !t.textContent.trim()) continue;
    const r = t.getBoundingClientRect(); if (!r.width) continue;
    const s = t.ownerSVGElement, b = s.getBoundingClientRect();
    let left = -1e9, right = 1e9, top = -1e9, bottom = 1e9;
    if (getComputedStyle(s).overflow !== 'visible') { left = b.left; right = b.right; top = b.top; bottom = b.bottom; }
    for (let p = s.parentElement; p; p = p.parentElement) {
      if (p === document.body) { left = Math.max(left, 0); right = Math.min(right, innerWidth); break; }
      const x = getComputedStyle(p).overflowX;
      if (['auto', 'scroll'].includes(x) && p.scrollWidth > p.clientWidth + 1) break;
      if (x !== 'visible') { const q = p.getBoundingClientRect(); left = Math.max(left, q.left); right = Math.min(right, q.right); }
    }
    const over = Math.max(left - r.left, r.right - right, top - r.top - 2, r.bottom - bottom - 2);
    if (over > 1) out.push([t.textContent.trim(), Math.round(over)]);
  }
  return {labels: document.querySelectorAll('svg text').length, clipped: out}; }"""


@pytest.mark.parametrize("width", [360, 1280])
@pytest.mark.parametrize("lang", ["en", "ru", "kk"])
def test_no_chart_label_is_clipped(browser, width, lang):
    instance, base = browser
    context = instance.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
    context.add_init_script(f"localStorage.setItem('monetarot-lang', '{lang}')")
    tab, labels = context.new_page(), 0
    clipped = {}
    for page in PAGES:
        tab.goto(base + page)
        tab.wait_for_function(f"document.documentElement.lang === '{lang}'")
        # Also the charts that the story view and the closed blocks fold.
        tab.evaluate("""async () => { document.documentElement.classList.remove('story');
            document.querySelectorAll('details').forEach(d => { d.open = true; }); await document.fonts.ready;
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }""")
        result = tab.evaluate(CLIPPED_JS)
        labels += result["labels"]
        if result["clipped"]:
            clipped[page] = result["clipped"]
    context.close()
    assert labels and not clipped, clipped
