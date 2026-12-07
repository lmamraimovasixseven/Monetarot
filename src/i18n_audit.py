"""D82/D83: translation audit of the built site (python run.py i18n-audit -> outputs/i18n_audit.md).

Every page of site/ is opened in a local Chrome through Playwright, once per language, with every <details> opened. The
audit reads every text node, the text attributes (aria-label, title, alt, placeholder, data-tip, aria-description,
aria-roledescription) and the document title. In Russian and Kazakh (D84: no Chinese) a node is a finding when it still holds
Latin words outside the one allowlist of the site, site_lang.latin_residue. English is the source language and is not
audited. A finding on the home page outside its translated blocks is listed with its reason: translating the whole home
page does not fit config/site_budget.json (D85: a language view of the home page); the overflow is measured by building the site once more, to a temporary
folder, with the whole home page in scope. Counts, dates and sizes in the report are computed, never typed."""

from __future__ import annotations

import collections
import functools
import http.server
import json
import re
import tempfile
import threading
from pathlib import Path
from typing import Any

from src import site_lang

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
OUT = ROOT / "outputs" / "i18n_audit.md"
AUDITED = tuple(site_lang.OTHER)  # every language of site_lang.LANGS but English (D84: Chinese removed)
WIDTH = 1280
HOME = "index.html"

COLLECT = r"""() => {
  document.querySelectorAll('details').forEach(d => { d.open = true; });
  const en = JSON.parse((document.getElementById('i18n-en') || {}).textContent || '{"scope": "body"}');
  const out = [], skipTag = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'CODE', 'PRE', 'KBD', 'SAMP']);
  const where = el => {
    let n = el, sec = '';
    while (n && n !== document.body) {
      if (!sec && n.id) { sec = n.tagName.toLowerCase() + '#' + n.id; }
      n = n.parentElement;
    }
    const cls = (el.getAttribute('class') || '').split(/\s+/)[0];
    return (sec || 'body') + ' > ' + el.tagName.toLowerCase() + (cls ? '.' + cls : '');
  };
  const skipped = el => { for (let n = el; n; n = n.parentElement) {
    if (skipTag.has(n.tagName) || (n.classList && n.classList.contains('lang-switch'))) { return true; }
    if (n.getAttribute && n.getAttribute('translate') === 'no') { return true; } } return false; };
  const hidden = el => !(el.checkVisibility ? el.checkVisibility({visibilityProperty: true}) : el.offsetParent !== null);
  const inScope = el => !!el.closest(en.scope);
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let t;
  while ((t = tw.nextNode())) {
    const s = t.nodeValue.replace(/\s+/g, ' ').trim(), el = t.parentElement;
    if (!s || !el || skipped(el)) { continue; }
    out.push({kind: el.closest('svg') ? 'svg text' : (el.closest('td, th') ? 'table cell' : 'text'), text: s,
              hidden: hidden(el), section: where(el), scope: inScope(el)});
  }
  for (const el of document.querySelectorAll('body *')) {
    if (skipped(el)) { continue; }
    for (const a of ['aria-label', 'title', 'alt', 'placeholder', 'data-tip', 'aria-description', 'aria-roledescription']) {
      const v = el.getAttribute(a);
      if (v && v.trim()) { out.push({kind: '@' + a, text: v.replace(/\s+/g, ' ').trim(), hidden: hidden(el),
                                     section: where(el), scope: inScope(el)}); }
    }
  }
  out.push({kind: 'document title', text: document.title, hidden: false, section: 'head > title', scope: true});
  return out;
}"""


def serve(site: Path = SITE) -> http.server.ThreadingHTTPServer:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:  # no request log on the console
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def collect(browser: Any, base: str, pages: list[str], langs: tuple[str, ...] = AUDITED, width: int = WIDTH) -> list[dict]:
    """Rows {page, lang, kind, text, hidden, section, scope} for every page in every language of `langs`."""
    rows: list[dict] = []
    for name in pages:
        for lang in langs:
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto(base + name, wait_until="load")
            page.evaluate("() => localStorage.removeItem('monetarot-lang')")
            page.goto(base + name, wait_until="load")
            if lang != "en":
                page.click(f'.lang-switch [data-lang="{lang}"]')
                tag = {code: html for code, *_, html in site_lang.LANGS}[lang]
                page.wait_for_function("(tag) => document.documentElement.lang === tag", arg=tag)
                page.wait_for_timeout(300)  # the MutationObserver translates text written right after the switch
            for row in page.evaluate(COLLECT):
                row.update(page=name, lang=lang)
                rows.append(row)
            page.close()
    return rows


def findings(rows: list[dict]) -> list[dict]:
    """Rows of a translated language that hold Latin words outside the allowlist, with the words found."""
    out = []
    for row in rows:
        words = site_lang.latin_residue(row["text"]) if row["lang"] in AUDITED else []
        if words:
            out.append(dict(row, words=words))
    return out


def excused(row: dict) -> bool:
    """The only accepted finding: home-page text outside the blocks that fit the home page's size budget."""
    return row["page"] == HOME and not row["scope"]


def budget() -> int:
    """D85: the limit that translating the home page uses up: a language view of the home page (config/site_budget.json)."""
    data = json.loads((ROOT / "config" / "site_budget.json").read_text(encoding="utf-8"))
    return int(data["language_view_limit_bytes"])


def home_size_with_whole_page_in_scope() -> int:
    """Bytes of the largest language view of the home page (index.html + style.css + app.js + that language's file)
    when the whole home page is translated (built to a temporary folder)."""
    from src import site_build

    saved = dict(site_lang.SCOPE_BY_PAGE)
    site_lang.SCOPE_BY_PAGE.pop(HOME, None)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            return max(site_build.build(Path(tmp))["index_bytes_by_language"].values())
    finally:
        site_lang.SCOPE_BY_PAGE.clear()
        site_lang.SCOPE_BY_PAGE.update(saved)


# ---------------------------------------------------------------- where a text is produced
def _corpus() -> dict[str, str]:
    corpus = {}
    for pattern in ("src/site*.py", "src/site_assets/*.js", "src/*.py", "docs/*.md", "docs/*.csv", "config/*.json",
                    "config/*.csv", "model/artifact.json", "model/extensions/*.json", "data/processed/*.json"):
        for path in sorted(ROOT.glob(pattern)):
            key = path.relative_to(ROOT).as_posix()
            if key not in corpus:
                try:
                    corpus[key] = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    pass
    return corpus


def producer(row: dict, corpus: dict[str, str]) -> str:
    chunks = sorted(re.findall(r"[A-Za-z][A-Za-z ,;:'()-]{6,}[A-Za-z)]", row["text"]), key=len, reverse=True)
    for chunk in chunks[:3]:
        probe = chunk.strip()[:60]
        hits = sorted((p for p, body in corpus.items() if probe in body),
                      key=lambda p: (0 if p.startswith("src/site") else 1 if p.startswith("src/") else 2))
        if hits:
            body = corpus[hits[0]]
            at = body.index(probe)
            defs = re.findall(r"^def (\w+)", body[:at], re.M) if hits[0].endswith(".py") else []
            return f"{hits[0]}{'::' + defs[-1] if defs else ''}:{body[:at].count(chr(10)) + 1}"
    if row["kind"] == "document title":
        return "src/site_build.py::page (title)"
    return "src/site_build.py (" + row["section"] + ")"


def report(rows: list[dict], home_full: int | None) -> str:
    found = findings(rows)
    pages = sorted({r["page"] for r in rows})
    counts = collections.Counter((r["page"], r["lang"]) for r in found)
    open_ = [r for r in found if not excused(r)]
    corpus = _corpus()
    langs = sorted({r["lang"] for r in rows if r["lang"] in AUDITED}, key=AUDITED.index)
    lines = [
        "# Translation audit (" + ", ".join(l.upper() for l in AUDITED) + ")", "",
        "Generated by `python run.py i18n-audit` (src/i18n_audit.py) from site/ as built. Every text node, text attribute",
        "(aria-label, title, alt, placeholder, data-tip, aria-description, aria-roledescription) and the document title of",
        f"every page, read with Playwright (local Chrome) at {WIDTH} px after switching the language, with every `<details>`",
        "opened. A finding is a node that still holds Latin words outside the allowlist `site_lang.latin_residue`: the",
        "product name, the English term in brackets after its translation, model and test names, software and",
        "command names, ISO currency codes, the team's names, cited authors, symbols, web addresses, paths, file, site",
        "and code names, series codes and hashes, quoted source titles and citations (src/site_lang.py, KEEP_PHRASES,",
        "KEEP_WORDS and _KEEP_RX). English is the source language and is not audited.", "",
        "## Counts", "", "| Page | " + " | ".join(l.upper() for l in langs) + " |", "|---|" + "---:|" * len(langs)]
    for p in pages:
        lines.append(f"| {p} | " + " | ".join(str(counts[(p, l)]) for l in langs) + " |")
    lines.append("| **all pages** | " + " | ".join(str(sum(v for (p, l), v in counts.items() if l == lang)) for lang in langs) + " |")
    lines += ["", f"Findings without an accepted reason: **{len(open_)}**.", ""]
    excused_rows = [r for r in found if excused(r)]
    if excused_rows:
        limit = budget()
        lines += ["## Accepted findings and their reason", "",
                  f"The home page keeps its earlier translated blocks (site_lang.SCOPE_HOME); its other text stays English "
                  f"because translating the whole home page does not fit its size budget (config/site_budget.json: "
                  f"{limit} bytes for a language view, index.html + style.css + app.js + the language file)."]
        if home_full is not None:
            lines.append(f"Built with the whole home page in scope, the largest language view takes {home_full} bytes, "
                         f"{home_full - limit} bytes over the budget. The limit was not raised (D82).")
        lines.append("")
    for p in pages:
        for lang in langs:
            items = collections.OrderedDict()
            for r in found:
                if r["page"] == p and r["lang"] == lang:
                    key = (r["text"], r["kind"], excused(r))
                    items.setdefault(key, dict(r, n=0))["n"] += 1
            if not items:
                continue
            lines += [f"## {p}, {lang.upper()} ({counts[(p, lang)]} nodes, {len(items)} distinct)", "",
                      "| Page | Language | Text | Kind | n | Hidden | Where it is produced | Reason |",
                      "|---|---|---|---|---:|---|---|---|"]
            for v in items.values():
                text = v["text"].replace("|", "\\|")
                text = text if len(text) <= 200 else text[:197] + "..."
                reason = "home page size budget" if excused(v) else "none: to translate"
                lines.append(f"| {p} | {lang.upper()} | {text} | {v['kind']} | {v['n']} | {'yes' if v['hidden'] else ''} "
                             f"| {producer(v, corpus)} | {reason} |")
            lines.append("")
    return "\n".join(lines) + "\n"


def main() -> int:
    from playwright.sync_api import sync_playwright

    pages = sorted(p.name for p in SITE.glob("*.html"))
    server = serve()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome")
            rows = collect(browser, f"http://127.0.0.1:{server.server_port}/", pages)
            browser.close()
    finally:
        server.shutdown()
    home_full = home_size_with_whole_page_in_scope() if any(excused(r) for r in findings(rows)) else None
    OUT.write_text(report(rows, home_full), encoding="utf-8", newline="\n")
    found = findings(rows)
    print(f"{OUT.relative_to(ROOT).as_posix()}: {len(found)} findings, {sum(not excused(r) for r in found)} without a reason")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
