"""D65: the language switch (English, Russian, Kazakh; D84: Simplified Chinese removed). Translations change only words: the keys
are the same in every language, no translation is empty, the numbers of a translation are those of the English text,
the English page is the English build plus the switch and the dictionaries, and Cyrillic or Chinese text outside the
dictionaries still fails the build and the tests. Relations only (AGENTS.md rule 10)."""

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

from src import site_build, site_lang
from src.site_lang_text import DYNAMIC, DYNAMIC_BY_PAGE, JS_TEXT, TEXT, UI

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
APP = (ROOT / "src" / "site_assets" / "app.js").read_text(encoding="utf-8")
PAGES = sorted(p.name for p in SITE.glob("*.html"))
REPORT = json.loads((SITE / "build_report.json").read_text(encoding="utf-8"))
FOREIGN = "[Ѐ-ӿ　-〿㐀-鿿豈-﫿＀-￯]"


def _dicts(page: str) -> dict[str, dict]:
    # D85: English is inline in the page, every other language in its file lang/<page>.<code>.js.
    return site_lang.read_dictionaries(SITE, page)


def test_every_key_exists_in_every_language_and_none_is_empty():
    by_key = {site_lang.key_of(p): p for p in TEXT}
    for page in PAGES:
        d = _dicts(page)
        keys = set(d["ru"]["keys"])
        assert keys and all(set(d[code]["keys"]) == keys for code in site_lang.OTHER), page
        # English: the page itself. Its dictionary carries no copy of the text, only the scope; each key is the hash of
        # an English pattern of the table, so the English of every key exists.
        assert d["en"]["keys"] == {} and d["en"]["scope"] and d["en"]["skip"] and keys <= set(by_key), page
        for code in site_lang.OTHER:
            assert all(v.strip() for v in d[code]["keys"].values()), (page, code)
        for part in ("t", "ui"):
            assert all(set(d[code][part]) == set(d["en"][part]) for code in site_lang.OTHER), (page, part)
            assert all(v for code in site_lang.CODES for v in d[code][part].values()), (page, part)
        assert [d[c]["html"] for c in site_lang.CODES] == [tag for *_, tag in site_lang.LANGS]


def test_no_page_offers_chinese():
    """D84: the site has three languages; no page holds a Chinese button, dictionary or font rule."""
    css = (ROOT / "src" / "site_assets" / "style.css").read_text(encoding="utf-8")
    assert "zh" not in site_lang.CODES and 'lang="zh' not in css
    for page in PAGES:
        text = (SITE / page).read_text(encoding="utf-8")
        assert 'id="i18n-zh"' not in text and 'data-lang="zh"' not in text, page


def test_translations_keep_every_number_and_every_placeholder():
    """Numbers, ISO dates and units are not translated: the digits of a translation are those of its English pattern,
    and the numbers, dates and child elements it shows are the English ones ({n}, {d}, {s} placeholders)."""
    for pattern, row in TEXT.items():
        assert len(row) == len(site_lang.OTHER), pattern
        for code, text in zip(site_lang.OTHER, row):
            assert text.strip(), (code, pattern)
            assert site_lang.placeholders(text) == site_lang.placeholders(pattern), (code, pattern, text)
            assert site_lang.number_tokens(text) == site_lang.number_tokens(pattern), (code, pattern, text)
    for english, row in JS_TEXT.items():
        for code, text in zip(site_lang.OTHER, row):
            assert text and sorted(re.findall(r"\{\d+\}", text)) == sorted(re.findall(r"\{\d+\}", english)), (code, english)
            assert sorted(re.findall(r"\d+", re.sub(r"\{\d+\}", "", text))) == sorted(re.findall(r"\d+", re.sub(r"\{\d+\}", "", english)))
    for field, english in UI["en"].items():
        assert len(UI[field]) == len(site_lang.OTHER), field
        if isinstance(english, list):
            assert all(len(v) == len(english) and all(v) for v in UI[field]), field
        else:
            def digits(v):
                return re.findall(r"\d", re.sub(r"\{\d\}", "", v))
            assert not digits(english) and all(v and not digits(v) for v in UI[field]), field
    # The disclosure in every language names the assistant and says that the English text is authoritative.
    assert UI["en"]["disclosure"] == ("The translations were produced by an AI assistant (Claude) and were not reviewed "
                                      "by a native speaker; the English text is authoritative.")
    assert all("Claude" in v for v in UI["disclosure"]) and UI["en"]["banner"] == "This page is available in English only."


# D81, D82: the accepted Latin text inside a Russian or Kazakh value is the one allowlist of the site,
# site_lang.latin_residue (KEEP_PHRASES, KEEP_WORDS, the team's names, symbols, web addresses, paths, file, site and code
# names, series codes, quoted source titles and citations, an English term in brackets after its translation). The same
# rule runs on the built pages in tests/test_site_i18n_audit.py. Anything else in Latin letters is English left over.
def _latin_words(text: str) -> list[str]:
    text = re.sub(r"\[\[[^\]]+\]\]", " ", text)
    return site_lang.latin_residue(re.sub(r"\{[snd]\d+\}|\{\d+\}", "0", text))


def test_no_english_left_inside_the_translations_but_accepted_names_and_terms():
    for table in (TEXT, JS_TEXT):
        for english, row in table.items():
            for code, text in zip(site_lang.OTHER, row):
                assert not _latin_words(text), (code, english, _latin_words(text))
    # The English term shown in brackets at its first use is an English pattern word, never a stray translation.
    for english, row in TEXT.items():
        for text in row:
            assert all(re.search(r"[A-Za-z]", t) for t in re.findall(r"\[\[([^\]]+)\]\]", text)), english


def test_russian_uses_the_glossary_terms():
    """D81: Hold is «без изменений» with the English word in brackets at its first use, track record «история прогнозов»,
    holdout «отложенная выборка»."""
    ru = {english: row[0] for english, row in TEXT.items()}
    assert ru["Hold"] == "Без изменений" and "[[Hold]]" in ru["{s0} Hold {s1}"] and ru["Track record"] == "История прогнозов"
    assert not any(re.search(r"\b[Сс]охранени[ея]\b(?! без изменений)|Всегда сохранять|^Итоги", v) for v in ru.values())
    assert all("отложенн" in ru[k].lower() for k in TEXT if re.search(r"\bholdout\b", k, re.I) and "{s0} Holdout" not in k)


def test_no_wording_in_scope_is_left_without_a_translation():
    """After a change of wording (or a data update that changes a generated sentence) the new pattern stays English and
    is listed here; add it to src/site_lang_text.py (docs/site_lang.md).
    D70: the list fails the test only with STRICT_I18N=1 (CI for pull requests); otherwise it is a warning with the list.
    Everything that is translated is still checked strictly."""
    untranslated = REPORT["untranslated"]
    site_lang.check_untranslated(untranslated, strict=site_lang.strict_i18n())
    for page in PAGES:
        found = {pattern for *_, pattern, _offset in site_lang.candidates((SITE / page).read_text(encoding="utf-8"), page)}
        expected = {site_lang.key_of(p) for p in found} | {site_lang.key_of(p) for p in [*DYNAMIC, *DYNAMIC_BY_PAGE.get(page, {})]}
        missing = {site_lang.key_of(pattern) for name, _tag, pattern in untranslated if name == page}
        assert set(_dicts(page)["ru"]["keys"]) == expected - missing, page


def test_strict_mode_fails_and_soft_mode_warns_with_the_same_list(monkeypatch):
    """D70: the strict check stays covered whatever the environment of the test run."""
    listed = [["index.html", "p", "A sentence that has no translation yet."]]
    with pytest.raises(AssertionError, match="A sentence that has no translation yet"):
        site_lang.check_untranslated(listed, strict=True)
    with pytest.warns(site_lang.UntranslatedWarning, match="A sentence that has no translation yet"):
        site_lang.check_untranslated(listed, strict=False)
    site_lang.check_untranslated([], strict=True)  # nothing listed: passes in strict mode too
    monkeypatch.setenv("STRICT_I18N", "1")
    assert site_lang.strict_i18n()
    monkeypatch.setenv("STRICT_I18N", "0")
    assert not site_lang.strict_i18n()


def _js_engine() -> list[str] | None:
    return ["node"] if shutil.which("node") else None


def test_keys_are_unique_and_the_browser_hash_equals_python(tmp_path):
    patterns = sorted(TEXT)
    assert len({site_lang.key_of(p) for p in patterns}) == len(patterns)
    engine = _js_engine()
    if engine is None:
        pytest.skip("no node on this machine")
    source = re.search(r"var langHash = (function \(s\) \{.*?\n    \});", APP, re.S).group(1)
    script = tmp_path / "hash.js"
    script.write_text(f"var langHash = {source};\nvar ps = {json.dumps(patterns, ensure_ascii=False)};\n"
                      "ps.forEach(function (p) { console.log(langHash(p)); });\n", encoding="utf-8")
    out = subprocess.run([*engine, str(script)], capture_output=True, text=True, encoding="utf-8", check=True).stdout.split()
    assert out == [site_lang.key_of(p) for p in patterns]


def test_number_and_date_expressions_of_the_browser_equal_python():
    assert f"var I18N_NUM = /{site_lang.NUM_RX}/g;" in APP
    js_date = '"(^|[^A-Za-z0-9])(\\\\d{1,2}) (" + MONTHS.join("|") + ") (\\\\d{4})(?![A-Za-z0-9])"'
    assert js_date in APP
    assert site_lang.DATE_RX == "(^|[^A-Za-z0-9])(\\d{1,2}) (" + "|".join(site_lang.MONTHS) + ") (\\d{4})(?![A-Za-z0-9])"
    months = json.loads(re.search(r"var MONTHS = (\[.*?\]);", APP).group(1))
    assert months == site_lang.MONTHS == UI["en"]["months"]
    # D68: the date and the timestamp of the example come from the first row of the forecast log, not from the text
    import csv

    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        first = next(csv.DictReader(handle))
    target, logged = first["target_decision_date"], first["logged_at_utc"]
    pattern, numbers, dates = site_lang.normalise(f"Logged {site_build.plain_date(target)} at {logged}: 53.2%, -0.306 and 1,234")
    assert pattern == "Logged {d0} at {n0}: {n1}%, -{n2} and {n3}" and dates == [target]
    assert numbers == [logged, "53.2", "0.306", "1,234"]


def test_english_page_is_the_build_without_translations_plus_the_switch_and_the_dictionaries(tmp_path):
    plain = tmp_path / "plain"
    site_build.build(plain, translate=False)
    for page in PAGES:
        built = (SITE / page).read_text(encoding="utf-8")
        assert built != (plain / page).read_text(encoding="utf-8"), page
        assert site_lang.strip(built) == (plain / page).read_text(encoding="utf-8"), page
    for asset in ("app.js", "style.css", "corridor.js", "partners.css", "partners.js"):
        assert (SITE / "assets" / asset).read_bytes() == (plain / "assets" / asset).read_bytes()


def test_switch_starts_hidden_names_each_language_in_itself_and_english_is_the_default():
    for page in PAGES:
        text = (SITE / page).read_text(encoding="utf-8")
        assert '<html lang="en">' in text and text.count(site_lang.SWITCH) == 1, page
        assert site_lang.SWITCH.startswith('<span class="lang-switch" role="group" aria-label="Language" hidden>')
        d = _dicts(page)
        banner = page in site_lang.BANNER_PAGES
        assert ("banner" in d["en"]["ui"]) == banner, page
        assert (d["en"]["scope"] == "header, nav") == banner, page
        assert (site_lang.LOADER in text) == ("assets/app.js" not in site_lang.strip(text)), page
    for code, label, name, tag in site_lang.LANGS:
        assert (f'data-lang="{code}" lang="{tag}" aria-label="{name}" title="{name}" '
                f'aria-pressed="{"true" if code == "en" else "false"}">{label}</button>') in site_lang.SWITCH
    assert [label for _, label, _, _ in site_lang.LANGS] == ["EN", "RU", "KK"]  # D84: Chinese removed
    assert [tag for *_, tag in site_lang.LANGS] == ["en", "ru", "kk"]
    block = APP.split("/* D65.", 1)[1]
    stored = "try { localStorage.setItem(LANG_KEY, code); }"
    assert stored in block and block.count("localStorage.setItem") == 1
    assert "try { savedLang = localStorage.getItem(LANG_KEY); }" in block
    assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|document\.cookie|innerHTML", block)


def test_cyrillic_or_chinese_outside_the_dictionaries_still_fails():
    text = (SITE / "index.html").read_text(encoding="utf-8")
    for intruder in ("<p>Привет</p>", "<p>Сәлем</p>", "<p>你好</p>"):
        bad = text.replace("<main id=\"main\">", "<main id=\"main\">" + intruder, 1)
        assert re.search(FOREIGN, site_lang.strip(bad))
        with pytest.raises(Exception, match="non-English text outside the D65 dictionaries"):
            site_lang.assert_english_outside_dictionaries("index.html", bad)
    site_lang.assert_english_outside_dictionaries("index.html", text)


def _pick(page, code: str) -> None:
    """Click a language button and wait until the language is applied (D85: its file is added after the click)."""
    page.click(f'.lang-switch [data-lang="{code}"]')
    page.wait_for_function("(t) => document.documentElement.lang === t", arg={c: t for c, *_, t in site_lang.LANGS}[code])


def _serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


DIGITS = r"""() => Array.from(document.querySelectorAll('[data-i18n], [data-i18n-at]')).map(e => [e.textContent,
  e.getAttribute('aria-label'), e.getAttribute('title'), e.getAttribute('data-tip')].map(t => {
    return (t && t.match(/\d+/g) || []).sort().join(','); }).join('|'))"""
ENGLISH_LEFT = r"""() => { var en = JSON.parse(document.getElementById('i18n-en').textContent), out = [];
  document.querySelectorAll(en.scope).forEach(function (r) { [r].concat(Array.from(r.querySelectorAll('*'))).forEach(function (x) {
    if (x.closest(en.skip) || x.hasAttribute('data-labels') || x.offsetParent === null) { return; }
    var own = Array.from(x.childNodes).filter(c => c.nodeType === 3).map(c => c.nodeValue).join('');
    if (/[A-Za-z]{3,}/.test(own.replace(/https?:\S+/g, '')) && !/[Ѐ-ӿ]/.test(x.textContent)) { out.push(own.trim()); } }); });
  return out; }"""


def test_browser_switch_language_numbers_storage_keyboard_and_no_javascript():
    """Playwright with a local Chrome (skipped where none is installed)."""
    sync_api = pytest.importorskip("playwright.sync_api")
    server = _serve()
    base = f"http://127.0.0.1:{server.server_port}"
    tags = {code: tag for code, *_, tag in site_lang.LANGS}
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
                for name in ("index.html", "corridor.html", "evidence.html", "methods.html", "sources.html"):
                    page.goto(f"{base}/{name}", wait_until="load")
                    page.evaluate("() => localStorage.removeItem('monetarot-lang')")
                    page.goto(f"{base}/{name}", wait_until="load")
                    switch = page.locator(".lang-switch")
                    assert switch.is_visible() and page.evaluate("() => document.documentElement.lang") == "en"
                    d = _dicts(name)
                    _pick(page, "ru")
                    _pick(page, "en")
                    english = page.evaluate(DIGITS)
                    assert english, name
                    for code in ("ru", "kk", "en"):
                        _pick(page, code)
                        assert page.evaluate("() => document.documentElement.lang") == tags[code]
                        assert page.locator(f'.lang-switch [data-lang="{code}"]').get_attribute("aria-pressed") == "true"
                        # Every digit unchanged (D86): each translated element shows the same digits as its English one;
                        # elements may come in another order when a translation puts its child elements in its own word
                        # order, so the per-element lists are compared as a multiset; English must come back in order.
                        now = page.evaluate(DIGITS)
                        assert (now == english) if code == "en" else (sorted(now) == sorted(english)), (name, code)
                        assert not page.evaluate(r"() => /\{[snd]\d+\}|\[\[/.test(document.body.innerText)"), (name, code)
                        assert page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0
                        assert page.locator("#lang-note").inner_text() == d[code]["ui"]["disclosure"]
                        if code != "en":
                            # D83: the scope is now the whole body, so file, column and test names reach this check;
                            # they pass only through the one documented allowlist (site_lang.latin_residue).
                            left = [t for t in page.evaluate(ENGLISH_LEFT) if site_lang.latin_residue(t)]
                            assert left == [], (name, code, left[:10])
                        banner = page.locator("#lang-banner")
                        if name in site_lang.BANNER_PAGES:
                            assert banner.is_visible() == (code != "en")
                            if code != "en":
                                assert banner.inner_text() == d[code]["ui"]["banner"]
                        else:
                            assert banner.count() == 0
                # The choice is kept, the statistical term is shown once, and the what-if text follows the language.
                page.goto(f"{base}/index.html", wait_until="load")
                _pick(page, "ru")
                page.goto(f"{base}/index.html", wait_until="load")
                assert page.evaluate("() => document.documentElement.lang") == "ru"
                body = page.evaluate("() => document.body.innerText")
                assert body.count("(holdout)") == 1 and body.count("(duration)") == 1
                assert page.locator(".motion-toggle").inner_text() in {row[0] for key, row in JS_TEXT.items() if key.endswith("motion")}
                page.evaluate("() => document.documentElement.classList.remove('story')")
                page.evaluate("() => { var n = document.querySelector('input[data-lab=\"0\"]'); n.value = n.max; n.dispatchEvent(new Event('input')); }")
                moved = JS_TEXT["Moved from the latest decision: {0}."][0].split("{0}")[0]
                assert page.locator("#lab-state").inner_text().startswith(moved)
                _pick(page, "en")
                assert page.locator("#lab-state").inner_text().startswith("Moved from the latest decision: ")
                # Keyboard: Tab from EN to RU and Enter.
                page.locator('.lang-switch [data-lang="en"]').focus()
                page.keyboard.press("Tab")
                page.keyboard.press("Enter")
                page.wait_for_function("() => document.documentElement.lang === 'ru'")  # D85: the file loads
                assert page.evaluate("() => document.documentElement.lang") == "ru"
                _pick(page, "en")
                assert messages == [], messages
                page.close()
            # D84: a choice of Chinese stored by an earlier visit opens the page in English; no Chinese button is left.
            old = browser.new_page()
            old.add_init_script("try { localStorage.setItem('monetarot-lang', 'zh'); } catch (e) {}")
            old.goto(f"{base}/index.html", wait_until="load")
            assert old.evaluate("() => document.documentElement.lang") == "en"
            assert old.locator('.lang-switch [data-lang="zh"]').count() == 0 and old.locator("#i18n-zh").count() == 0
            old.close()
            # Storage blocked: the switch still works on the page.
            blocked = browser.new_page()
            blocked.add_init_script("Object.defineProperty(window, 'localStorage', {get: function () { throw new Error('blocked'); }});")
            blocked.goto(f"{base}/index.html", wait_until="load")
            _pick(blocked, "kk")
            assert blocked.evaluate("() => document.documentElement.lang") == "kk"
            blocked.close()
            # Without JavaScript: English only, no switch.
            no_js = browser.new_page(java_script_enabled=False)
            no_js.goto(f"{base}/index.html", wait_until="load")
            assert not no_js.locator(".lang-switch").is_visible() and no_js.evaluate("() => document.documentElement.lang") == "en"
            assert not re.search(FOREIGN, no_js.evaluate("() => document.body.innerText"))
            no_js.close()
            browser.close()
    finally:
        server.shutdown()
