"""D85: English inline, every other language in a static file per page (lang/<page>.<code>.js) that app.js adds when the
reader picks the language. The files hold only their dictionary; they load from file:// and from a web server alike; a
file that cannot be loaded leaves the page in English with a short notice in the chosen language. Relations only."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src import i18n_audit, site_lang
from src.site_lang_text import LOAD_FAILED

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))


def test_every_page_has_one_file_per_language_holding_only_its_dictionary():
    expected = {site_lang.lang_file(page, code) for page in PAGES for code in site_lang.OTHER}
    found = {p.relative_to(SITE).as_posix() for p in (SITE / site_lang.LANG_DIR).iterdir()}
    assert found == expected
    for page in PAGES:
        text = (SITE / page).read_text(encoding="utf-8")
        # Only English is inline; the page names its language files and the notice for a failed load.
        assert re.findall(r'<script type="application/json" id="i18n-([a-z]+)">', text) == ["en"], page
        d = site_lang.read_dictionaries(SITE, page)
        assert d["en"]["files"] == {code: site_lang.lang_file(page, code) for code in site_lang.OTHER}, page
        assert d["en"]["failed"] == LOAD_FAILED
        for code in site_lang.OTHER:
            assert d[code]["code"] == code and d[code]["keys"], (page, code)


def test_the_failed_load_notice_exists_in_every_language():
    assert set(LOAD_FAILED) == set(site_lang.CODES) and all(v.strip() for v in LOAD_FAILED.values())


def test_a_language_file_with_anything_else_is_refused():
    good = (SITE / site_lang.lang_file("index.html", site_lang.OTHER[0])).read_text(encoding="utf-8")
    code, entry = site_lang.read_lang_script(good)
    assert code == site_lang.OTHER[0] and entry["keys"]
    with pytest.raises(AssertionError):
        site_lang.read_lang_script(good + "alert(1);\n")


def test_browser_file_url_failed_load_and_stale_choice():
    """Playwright with a local Chrome (skipped where none is installed)."""
    sync_api = pytest.importorskip("playwright.sync_api")
    tags = {code: tag for code, *_, tag in site_lang.LANGS}
    server = i18n_audit.serve(SITE)
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            for base in (SITE.as_uri() + "/", f"http://127.0.0.1:{server.server_port}/"):
                for code in site_lang.OTHER:
                    page = browser.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.goto(base + "index.html", wait_until="load")
                    page.evaluate("() => localStorage.removeItem('monetarot-lang')")
                    page.goto(base + "index.html", wait_until="load")
                    assert page.evaluate("() => document.documentElement.lang") == "en"
                    page.click(f'.lang-switch [data-lang="{code}"]')
                    page.wait_for_function("(t) => document.documentElement.lang === t", arg=tags[code])
                    assert page.locator("#lang-fail").count() == 0 and not errors, (base, code, errors)
                    page.close()
            # The file cannot be loaded: English stays, the notice is in the chosen language, nothing overflows.
            for code in site_lang.OTHER:
                page = browser.new_page(viewport={"width": 360, "height": 800})
                page.route("**/" + site_lang.LANG_DIR + "/*", lambda route: route.abort())
                page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
                page.evaluate("() => localStorage.removeItem('monetarot-lang')")
                page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
                page.click(f'.lang-switch [data-lang="{code}"]')
                page.wait_for_selector("#lang-fail:not([hidden])")
                assert page.evaluate("() => document.documentElement.lang") == "en"
                assert page.locator("#lang-fail").inner_text() == LOAD_FAILED[code]
                assert page.locator('.lang-switch [data-lang="en"]').get_attribute("aria-pressed") == "true"
                assert page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth")
                page.close()
            # A stored language this site does not offer opens the page in English.
            page = browser.new_page()
            page.add_init_script("try { localStorage.setItem('monetarot-lang', 'xx'); } catch (e) {}")
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="load")
            assert page.evaluate("() => document.documentElement.lang") == "en"
            page.close()
            browser.close()
    finally:
        server.shutdown()
