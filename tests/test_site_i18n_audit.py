"""D83: the translation audit as a test. In Russian and Kazakh (D84: Chinese removed) no visible text, text attribute or document title
of a built page may keep Latin words outside one small, explicit allowlist. The allowlist is written out below, so any
change to it shows up in review; src/site_lang.py holds the same lists (latin_residue) and the build, the dictionary
test (tests/test_site_lang.py) and outputs/i18n_audit.md use them.

Allowed in Latin letters, and why:
* the product name; an English term in brackets after its translation, e.g.
  «без изменений» (Hold), the [[term]] terms of src/site_lang_text.py;
* model, test and estimator names (ordered logit, HC0, Holm, RPS, ADF, KPSS, DM/HLN, Diebold–Mariano, Ljung-Box, ...);
* software, commands, formats and standards (Claude, GitHub, Python, make, git, CSV, URL, UTC, ...); ISO currency codes;
* the team members' names (read from docs/contributions.md), cited authors as in their citations;
* symbols (p, P(...), z, n, t), web addresses, paths, file, site and code names, series codes and hashes, quoted source
  titles and verbatim quotations of sources, citations "Author (year)".

The one accepted finding is text on the home page outside the blocks that fit its size budget (config/site_budget.json);
the test also checks that this exception is still needed, i.e. that the whole home page translated would not fit.
Relations only (AGENTS.md rule 10): no count, date or size is typed here."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src import i18n_audit, site_lang
from src.site_lang_text import JS_TEXT, TEXT

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))

KEEP_PHRASES = {"ordered logit", "Ordered logit", "Diebold–Mariano", "Diebold-Mariano", "Claude Code", "GitHub Copilot"}
KEEP_WORDS = {
    "Monetarot",
    "logit", "HC0", "HC1", "Holm", "RPS", "ADF", "KPSS", "DM", "HLN", "RMSE", "OLS", "LR", "VIF", "STL", "AIC", "BIC",
    "White", "argmax", "CP", "MAE", "Ljung", "Box", "Brant", "Pearson", "Harvey", "Leybourne", "Newbold", "log",
    "Claude", "GitHub", "JavaScript", "Python", "Windows", "Linux", "Excel", "Render", "Codex", "Copilot", "Streamlit",
    "git", "make", "python", "README", "DOI", "RePEc", "Scilit", "CSV", "URL", "API", "SHA", "UTC",
    "FRED", "LPR", "CFETS", "DEXCHUS", "USD", "KZT", "RUB", "CNY", "EUR",
    "Kim", "Mizen", "Thanaset", "Zholdas", "Sharif", "Romer",
}


def test_the_allowlist_is_the_one_written_in_this_test():
    assert set(site_lang.KEEP_PHRASES) == KEEP_PHRASES
    assert set(site_lang.KEEP_WORDS) == KEEP_WORDS
    # The team's names are names only: the first table of docs/contributions.md, words that look like a name.
    assert site_lang.TEAM_NAMES and all(re.fullmatch(r"[A-Z][a-z]+", w) for w in site_lang.TEAM_NAMES)


@pytest.mark.parametrize("text", ["Data", "Model and data", "Show source", "Pause motion", "FAIL", "BIS", "ECB", "AI", "NBK",
                                  "the date has passed", "Corridor: a–b", "P(Hold)"])
def test_ordinary_english_is_never_allowed(text):
    assert site_lang.latin_residue(text)


@pytest.mark.parametrize("text", ["Holm p", "src/site_build.py", "https://example.org/a-b", "WS_CBPOL",
                                  "FM.D.U2.EUR.4F.KR.DFR.LEV", "коммит f763e16", "“moving into single digits”",
                                  "Kim, Mizen и Thanaset", "«без изменений» (Hold)", "n·log USD/KZT"])
def test_names_codes_and_quotations_stay_as_written(text):
    assert not site_lang.latin_residue(text)


def test_no_english_inside_any_translation():
    for table in (TEXT, JS_TEXT):
        for english, row in table.items():
            for code, text in zip(site_lang.OTHER, row):
                plain = re.sub(r"\{[snd]\d+\}|\{\d+\}", "0", re.sub(r"\[\[[^\]]+\]\]", " ", text))
                assert not site_lang.latin_residue(plain), (code, english, site_lang.latin_residue(plain))


def test_every_page_but_the_home_page_has_the_whole_body_in_scope_and_no_banner():
    assert not site_lang.BANNER_PAGES
    for page in PAGES:
        scope = site_lang.scope_of(page)
        assert scope == (site_lang.SCOPE_HOME if page == i18n_audit.HOME else site_lang.SCOPE_BODY), page


def test_built_pages_have_no_english_left_in_russian_kazakh_or_chinese():
    """Playwright with a local Chrome (skipped where none is installed): the audit of outputs/i18n_audit.md."""
    sync_api = pytest.importorskip("playwright.sync_api")
    server = i18n_audit.serve(SITE)
    try:
        with sync_api.sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(channel="chrome")
            except Exception as exc:  # noqa: BLE001
                pytest.skip(f"no local Chrome for Playwright: {exc}")
            rows = i18n_audit.collect(browser, f"http://127.0.0.1:{server.server_port}/", PAGES)
            browser.close()
    finally:
        server.shutdown()
    assert {r["lang"] for r in rows} == set(i18n_audit.AUDITED) and {r["page"] for r in rows} == set(PAGES)
    found = i18n_audit.findings(rows)
    open_ = sorted({(r["page"], r["lang"], r["text"]) for r in found if not i18n_audit.excused(r)})
    assert not open_, open_[:20]
    # Every page has its translated document title.
    titles = [r for r in rows if r["kind"] == "document title"]
    assert len(titles) == len(PAGES) * len(i18n_audit.AUDITED) and not any(site_lang.latin_residue(r["text"]) for r in titles)
    if any(i18n_audit.excused(r) for r in found):
        assert i18n_audit.home_size_with_whole_page_in_scope() > i18n_audit.budget(), \
            "the whole home page now fits its budget: put it in scope (site_lang.SCOPE_BY_PAGE) and drop the exception"


def test_the_reproduction_check_excuses_only_the_audit_file():
    """src/check.py rebuilds outputs/ without a browser; the audit is the one file it reports as WARN instead of comparing."""
    from src import check

    assert set(check.SITE_AUDITS) == {i18n_audit.OUT.name}
    assert (i18n_audit.OUT.parent / i18n_audit.OUT.name).exists()
