"""D79: the way back on every page. Relations only (AGENTS.md rule 10): the pages, their titles and their headings are read
from the build (site_build.PAGES) and the generated files, never typed here."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src import site_build, site_lang

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = dict(site_build.PAGES)


def _text(name: str) -> str:
    return (SITE / name).read_text(encoding="utf-8")


def _main(text: str) -> str:
    return text.split('<main id="main">', 1)[1].split("</main>", 1)[0]


def test_every_page_has_a_skip_link_first_in_the_header_and_a_main_target():
    for name in PAGES:
        text = _text(name)
        assert '<header><a class="skip-link" href="#main">Skip to content</a><p class="brand">' in text, name
        assert text.count('<main id="main">') == 1, name


def test_every_page_but_the_home_page_has_the_breadcrumb_back_to_the_card_hub():
    home = _text("index.html")
    assert 'id="hub"' in home
    for name, title in PAGES.items():
        text = _text(name)
        bar = re.search(r'<div class="page-bar">(.*?)</div>\n<main id="main">', text, re.S)
        if name == "index.html":
            assert bar is None and 'class="back-link"' not in text and 'class="crumbs"' not in text
            continue
        assert bar, name
        crumbs = re.search(r'<nav class="crumbs" aria-label="Breadcrumb"><ol>(.*?)</ol></nav>', bar.group(1)).group(1)
        assert re.findall(r"<li>(.*?)</li>", crumbs) == [
            '<a class="back-link" href="index.html#hub">Overview</a>',
            f'<span aria-current="page">{site_build.esc(title)}</span>'], name
        assert bar.group(1).count('<button type="button" class="to-top" hidden>Top</button>') == 1, name
        assert text.index('<div class="page-bar">') < text.index('<main id="main">'), "the bar sits under the header"


def test_every_page_has_one_top_button_hidden_until_the_script_shows_it():
    for name in PAGES:
        assert _text(name).count('<button type="button" class="to-top" hidden>Top</button>') == 1, name


def test_contents_list_on_every_page_with_three_or_more_headings_and_its_links_resolve():
    for name in PAGES:
        main = _main(_text(name))
        ids = re.findall(r' id="([^"]+)"', main)
        assert len(ids) == len(set(ids)), f"duplicate ids on {name}"
        nav = re.search(r'<nav class="onpage"( data-side)? aria-label="On this page">(.*?)</nav>', main, re.S)
        headings = re.findall(r"<(h2|h3)\b", re.sub(r'<nav class="onpage".*?</nav>', "", main, flags=re.S))
        h2 = headings.count("h2")
        listed = h2 if h2 >= 3 else len(headings)  # D79: h3 headings join the list when fewer than three h2 can be listed
        assert (nav is not None) == (listed >= 3), name
        if not nav:
            continue
        assert (nav.group(1) is not None) == (name != "index.html"), "the side list on every page but the home page"
        hrefs = re.findall(r'href="#([^"]+)"', nav.group(2))
        assert hrefs and all(h in ids for h in hrefs), name
        if name != "index.html":
            assert '<details class="onpage-box" open><summary class="onpage-title">On this page</summary>' in nav.group(2)
            english = name in site_lang.BANNER_PAGES
            assert ('<ul class="onpage-en">' in nav.group(2)) == english, name
            assert main.index('<div class="page-cols">') < main.index('<nav class="onpage" data-side')


def test_way_back_wording_has_all_four_languages():
    from src.site_lang_text import TEXT

    for wording in ("Skip to content", "Breadcrumb", "Top", "Overview", "On this page", *PAGES.values()):
        assert wording in TEXT and all(v.strip() for v in TEXT[wording]), wording
    assert "onpage-en" in site_lang.SKIP_CLASSES


def test_way_back_styles_and_script_follow_the_motion_settings():
    css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
    block = css[css.index("/* D79:"):]
    assert ".page-bar { position: sticky; top: 0;" in block and ".to-top[hidden] { display: none; }" in block
    assert re.search(r"\.skip-link:focus-visible \{ transform: none; outline: 3px solid", block)
    assert re.search(r"\.back-link:focus-visible, \.to-top:focus-visible, \.onpage-box summary:focus-visible \{ outline: 3px solid", block)
    assert "@media (min-width: 72rem)" in block and "position: fixed" not in block, "the Top button sits in the bar, over no content"
    app = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8")
    script = app.split("/* D79.", 1)[1].split("/* D63.", 1)[0]
    assert 'behavior: calm ? "auto" : "smooth"' in script and 'classList.contains("motion-paused")' in script and "reduced ||" in script
    assert 'window.matchMedia("(min-width: 72rem)")' in script
    assert not re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|localStorage|innerHTML", script)


@pytest.mark.parametrize("width", [360, 1280])
def test_browser_way_back_at_360_and_1280_px(width):
    import functools
    import http.server
    import threading

    sync_api = pytest.importorskip("playwright.sync_api")

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args, **kwargs):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    long_page = max((n for n in PAGES if n != "index.html" and 'data-side' in _text(n)), key=lambda n: len(_text(n)))
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            page = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion="reduce")
            page.goto(base + long_page, wait_until="load")
            page.keyboard.press("Tab")
            assert page.evaluate("() => document.activeElement.className") == "skip-link"
            assert page.evaluate("() => getComputedStyle(document.activeElement).transform") in ("none", "matrix(1, 0, 0, 1, 0, 0)")
            assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            assert page.evaluate("() => document.querySelector('.onpage-box').open") == (width >= 72 * 16), "open wide, folded narrow"
            assert page.evaluate("() => document.querySelector('.to-top').hidden")
            page.evaluate("() => window.scrollTo(0, 3 * window.innerHeight)")
            page.wait_for_function("() => !document.querySelector('.to-top').hidden", timeout=3000)
            bar = page.locator(".page-bar").bounding_box()
            assert bar and abs(bar["y"]) < 1, "the bar with the way back stays on screen"
            page.wait_for_function("() => document.querySelector('nav.onpage a[aria-current=\"true\"]') !== null", timeout=3000)
            page.locator(".to-top").click()
            page.wait_for_function("() => window.pageYOffset === 0", timeout=3000)  # at once under reduced motion
            assert page.evaluate("() => document.activeElement.id") == "main"
            with page.expect_navigation():
                page.locator(".back-link").click()
            assert page.url.endswith("index.html#hub")
            assert page.locator(".back-link").count() == 0
            page.close()
            browser.close()
    finally:
        server.shutdown()
