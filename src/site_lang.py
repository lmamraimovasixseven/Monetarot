"""Language switch on the static site (D65): English, Russian and Kazakh (D84: Simplified Chinese was removed).

One build, English by default and the only language without JavaScript. After a page is written, `localize` adds the
switch to the header and one JSON dictionary per language (`<script type="application/json" id="i18n-<code>">`) holding
the keys of the patterns in scope on that page. In the browser the D65 block of app.js finds the elements in scope (the
same selectors, sent in the English dictionary), sets their `data-i18n` key from their English pattern and swaps the text
when the reader picks a language. No existing tag changes: `strip` removes exactly what `localize` adds, and
tests/test_site_lang.py checks that the stripped page equals a build without translations.

A key stands for an English *pattern*: the element's own text with its child elements as slots ({s0}, {s1} ...), its
dates as {d0} ... and its numbers as {n0} ... . The browser keeps the child elements (ledger numbers, links, glossary
terms) and fills in the numbers and dates of the English text, so a translation never holds a number: the digits on
screen are the same in every language, and a data update changes no translation unless the wording changes.

Translations live in src/site_lang_text.py. They were produced by an AI assistant (Claude) and were not reviewed by a
native speaker; the English text is authoritative. A pattern without a translation stays English (the build lists it in
build_report.json and the tests fail on it). See docs/site_lang.md.
"""

from __future__ import annotations

import html
import json
import os
import re
import warnings

from src.site_lang_text import DYNAMIC, DYNAMIC_BY_PAGE, JS_TEXT, LOAD_FAILED, TEXT, UI


class UntranslatedWarning(UserWarning):
    """D70: wording in scope without a translation (stays English on the page until added to src/site_lang_text.py)."""


def strict_i18n() -> bool:
    """D70: STRICT_I18N=1 (set in CI for pull requests) turns the untranslated list into a failure."""
    return os.environ.get("STRICT_I18N") == "1"


def check_untranslated(untranslated: list, strict: bool) -> None:
    """Fail with the list in strict mode; otherwise warn with the same list. An empty list passes in both modes."""
    if not untranslated:
        return
    listing = "; ".join(f"{page} <{tag}> {pattern}" for page, tag, pattern in untranslated)
    message = (f"{len(untranslated)} wording(s) in scope without a translation; add them to src/site_lang_text.py "
               f"(docs/site_lang.md): {listing}")
    if strict:
        raise AssertionError(message)
    warnings.warn(message, UntranslatedWarning, stacklevel=2)

# (code, button text, own name, html lang)
LANGS = (("en", "EN", "English", "en"), ("ru", "RU", "Русский", "ru"), ("kk", "KK", "Қазақша", "kk"))  # D84: no Chinese
CODES = [code for code, *_ in LANGS]
OTHER = CODES[1:]
# Pages that stay English apart from the header; they show a banner in the chosen language. D82: none any more, every
# page is translated (the banner text stays in UI for a page that may need it again).
BANNER_PAGES: set[str] = set()
SCOPE_ALL = ("header", "nav")
# D82: on every page the whole body is in scope, so no visible text can stay English without the build listing it.
# D85: the home page too has its whole body in scope, since its translations moved to the language files and fit the
# size budget (config/site_budget.json). Its earlier named blocks stay in the list; they are inside the body.
SCOPE_BODY = ("body",)
SCOPE = SCOPE_ALL + ("h1", "h2", "h3", "h4", "summary", "figcaption", ".caption", ".panel-label", ".m-label", ".m-cap",
                     ".legend", ".legend-group", "svg", "button", "label", "option", ".gloss-tip", ".kicker", ".story-answer",
                     ".story-scene", "#desk", "#dials", "#partner-orbit", "#pipe-ring", "#scenario-lab", ".step-tag",
                     "#look-ahead", "#staleness", "#anomaly-warning", "#limits", "#hero", "#hub")  # D74: the opening screen; D78: the card hub
SCOPE_HOME = SCOPE + ("footer", ".page-bar") + SCOPE_BODY
SCOPE_BY_PAGE = {"index.html": SCOPE_HOME}


def scope_of(page: str) -> tuple[str, ...]:
    return SCOPE_ALL if page in BANNER_PAGES else SCOPE_BY_PAGE.get(page, SCOPE_BODY)


# Written by app.js through its T() function (D63, D64), or labelled from data-labels (D61): not marked.
SKIP_IDS = {"lab-state", "gauge-whatif", "ring-whatif"}
# .th-sort was skipped while data tables were out of scope; D82: the whole body is in scope, so the sort buttons that
# app.js makes from the column headers are translated like the headers they come from.
SKIP_CLASSES = {"lang-switch", "motion-toggle", "brand-name", "hero-title",  # D74: the name in the opening screen
                "onpage-en"}  # D79: the contents list of a page that stays English (BANNER_PAGES)
SKIP_TAGS = {"script", "style", "code", "pre", "kbd", "samp"}
# D82: an element marked translate="no" (HTML) is kept as written in every language: code, file names, quoted sources.
ATTRS = ("aria-label", "title", "data-tip", "data-labels")

SWITCH = ('<span class="lang-switch" role="group" aria-label="Language" hidden>' + "".join(
    f'<button type="button" class="pill" data-lang="{code}" lang="{tag}" aria-label="{name}" title="{name}" '
    f'aria-pressed="{"true" if code == "en" else "false"}">{label}</button>' for code, label, name, tag in LANGS) + "</span>")
LOADER = '<script src="assets/app.js" data-i18n-loader></script>'

TOKEN = re.compile(r"<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|<[^>]+>", re.S)
VOID = {"br", "img", "input", "meta", "link", "hr", "wbr", "source", "col", "area", "base", "embed", "track"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]
# The same two expressions are in the D65 block of app.js; tests/test_site_lang.py compares them.
DATE_RX = r"(^|[^A-Za-z0-9])(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})(?![A-Za-z0-9])"
NUM_RX = (r"(^|[^A-Za-z0-9])(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[+-]\d{2}:\d{2}|Z)?|\d{4}-\d{2}(?:-\d{2})?|"
          r"\d+(?:[.,]\d+)*)(?![A-Za-z0-9])")
DATE, NUM = re.compile(DATE_RX), re.compile(NUM_RX)
PLACEHOLDER = re.compile(r"\{[snd]\d+\}")
TERM = re.compile(r"\[\[([^\]]+)\]\]")


class Element:
    __slots__ = ("tag", "attrs", "start", "open_end", "parent", "children")

    def __init__(self, tag: str, attrs: str, start: int, open_end: int, parent: "Element | None"):
        self.tag, self.attrs, self.start, self.open_end, self.parent = tag, attrs, start, open_end, parent
        self.children: list = []  # Element or text, in order

    def attr(self, name: str) -> str | None:
        m = re.search(rf'\s{re.escape(name)}="([^"]*)"', self.attrs)
        return html.unescape(m.group(1)) if m else None

    def classes(self) -> list[str]:
        return (self.attr("class") or "").split()

    def matches(self, selector: str) -> bool:
        if selector.startswith("#"):
            return self.attr("id") == selector[1:]
        if selector.startswith("."):
            return selector[1:] in self.classes()
        return self.tag == selector

    def lineage(self):
        node = self
        while node is not None:
            yield node
            node = node.parent


def parse(text: str) -> Element:
    """A small tolerant tree of the page; positions point into `text`."""
    root = node = Element("#root", "", 0, 0, None)
    pos = 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            node.children.append(text[pos:m.start()])
        pos = m.end()
        tok = m.group(0)
        if tok.startswith("<!--"):
            continue
        if tok.startswith(("<script", "<style")):
            node.children.append(Element("script", tok, m.start(), m.end(), node))
            continue
        mm = re.match(r"<\s*(/)?\s*([a-zA-Z][a-zA-Z0-9-]*)", tok)
        if not mm:
            node.children.append(tok)
            continue
        closing, name = mm.group(1), mm.group(2).lower()
        if closing:
            probe = node
            while probe is not root and probe.tag != name:
                probe = probe.parent
            if probe is not root:
                node = probe.parent
            continue
        element = Element(name, tok, m.start(), m.end(), node)
        node.children.append(element)
        if name not in VOID and not tok.endswith("/>"):
            node = element
    if pos < len(text):
        node.children.append(text[pos:])
    return root


def walk(node: Element):
    for child in node.children:
        if isinstance(child, Element):
            yield child
            yield from walk(child)


def normalise(text: str) -> tuple[str, list[str], list[str]]:
    """English text -> (pattern, numbers, ISO dates)."""
    pattern = re.sub(r"\s+", " ", text).strip()
    numbers, dates = [], []

    def date(m: re.Match) -> str:
        dates.append(f"{m.group(4)}-{MONTHS.index(m.group(3)) + 1:02d}-{int(m.group(2)):02d}")
        return m.group(1) + "{d%d}" % (len(dates) - 1)

    def number(m: re.Match) -> str:
        numbers.append(m.group(2))
        return m.group(1) + "{n%d}" % (len(numbers) - 1)

    pattern = NUM.sub(number, DATE.sub(date, pattern))
    return pattern, numbers, dates


def own_text(element: Element) -> str:
    out, slot = [], 0
    for child in element.children:
        if isinstance(child, Element):
            if child.tag != "script":
                out.append("{s%d}" % slot)
                slot += 1
        else:
            out.append(html.unescape(child))
    return "".join(out)


def has_words(pattern: str) -> bool:
    """Something to translate: a written-out date, or Latin words outside the placeholders that are not kept as written
    (D82, `latin_residue`: names, codes, file names, web addresses, quoted titles)."""
    if re.search(r"\{d\d+\}", pattern):
        return True
    return not re.fullmatch(r"https?://\S+", pattern) and bool(latin_residue(PLACEHOLDER.sub(" ", pattern)))


def key_of(pattern: str) -> str:
    """32-bit FNV-1a over the UTF-16 code units of the English pattern, then its length in base 36; `langHash` in app.js
    computes the same. The dictionaries hold no copy of the English text: the page itself is the English text, and the
    browser finds a translation by hashing the pattern it reads. tests/test_site_lang.py checks that no two patterns
    share a key and that both functions agree."""
    units = pattern.encode("utf-16-le")
    h = 0x811C9DC5
    for i in range(0, len(units), 2):
        h = ((h ^ (units[i] | units[i + 1] << 8)) * 0x01000193) & 0xFFFFFFFF
    n, digits, length = len(units) // 2, "0123456789abcdefghijklmnopqrstuvwxyz", ""
    while True:
        n, r = divmod(n, 36)
        length = digits[r] + length
        if not n:
            break
    return f"k{h:08x}{length}"


def in_scope(element: Element, page: str) -> bool:
    selectors = scope_of(page)
    found = False
    for node in element.lineage():
        if (node.tag in SKIP_TAGS or node.attr("id") in SKIP_IDS or SKIP_CLASSES & set(node.classes())
                or node.attr("translate") == "no"):
            return False
        for selector in selectors:
            # A .caption counts as a figure caption only inside a figure.
            if node.matches(selector) and (selector != ".caption" or any(a.tag == "figure" for a in node.lineage())):
                found = True
    return found


def candidates(text: str, page: str):
    """(element, kind, pattern): kind is "" for the element's own text or the attribute name; D82: first the document
    title (kind "title"), which app.js sets in the chosen language."""
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    if title and has_words(normalise(html.unescape(title.group(1)))[0]):
        yield Element("title", "<title>", title.start(), title.start(), None), "title", normalise(html.unescape(title.group(1)))[0], 0
    body = text.index("<body")
    root = parse(text[body:])
    for element in walk(root):
        if element.tag == "script" or not in_scope(element, page):
            continue
        if element.attr("data-labels") is None:  # D61 writes the label of such a button from its data-labels
            pattern = normalise(own_text(element))[0]
            if has_words(pattern):
                yield element, "", pattern, body
        for name in ATTRS:
            value = element.attr(name)
            if value is not None and has_words(normalise(value)[0]):
                yield element, name, normalise(value)[0], body


def translation(pattern: str) -> dict[str, str] | None:
    row = TEXT.get(pattern)
    return dict(zip(OTHER, row)) if row else None


# D85: English stays inline in every page (the default and the only language without JavaScript); every other language
# is a static script per page and language, lang/<page>.<code>.js, that app.js adds when the reader picks the language.
# One file per page, not one per language for the whole site: a shared file holds the keys of every page, and the home
# page in a language would then exceed the size limit of config/site_budget.json (docs/site_lang.md, D85).
LANG_DIR = "lang"
LANG_GLOBAL = "MONETAROT_I18N"
LANG_FILE = re.compile(r'window\.MONETAROT_I18N = window\.MONETAROT_I18N \|\| \{\};\nwindow\.MONETAROT_I18N\["([a-z]+)"\] = (\{.*\});\n\Z', re.S)


def lang_file(page: str, code: str) -> str:
    """The served path of the dictionary of `page` in language `code`, relative to the page."""
    return f"{LANG_DIR}/{page.removesuffix('.html')}.{code}.js"


def lang_script(code: str, entry: dict) -> str:
    """The text of a language file: it only stores the dictionary under its code; app.js applies it."""
    payload = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    return f'window.{LANG_GLOBAL} = window.{LANG_GLOBAL} || {{}};\nwindow.{LANG_GLOBAL}["{code}"] = {payload};\n'


def read_lang_script(text: str) -> tuple[str, dict]:
    """(code, dictionary) of a language file; a file that holds anything else fails here."""
    match = LANG_FILE.match(text)
    assert match, "a language file holds only its dictionary"
    return match.group(1), json.loads(match.group(2))


def read_dictionaries(site, page: str) -> dict[str, dict]:
    """Every language's dictionary of a built page: English from the page, the others from their language files."""
    text = (site / page).read_text(encoding="utf-8")
    english = re.search(r'<script type="application/json" id="i18n-en">(.*?)</script>', text, re.S).group(1)
    out = {"en": json.loads(english.replace("<" + "\\" + "/", "</"))}
    for code in OTHER:
        found, entry = read_lang_script((site / lang_file(page, code)).read_text(encoding="utf-8"))
        assert found == code, (page, code)
        out[code] = entry
    return out


def dictionaries(keys: dict[str, str], page: str) -> tuple[str, dict[str, str]]:
    """The English dictionary inline (scope, attributes, the strings of T() and the page furniture, the paths of the
    language files and the notice shown when one cannot be loaded) and one language file per other language: the page's
    keys and the patterns app.js may write later (DYNAMIC, DYNAMIC_BY_PAGE), the strings of T() (JS_TEXT) and the page
    furniture (UI; the English-only banner on BANNER_PAGES only)."""
    keys = {**{key_of(p): p for p in [*DYNAMIC, *DYNAMIC_BY_PAGE.get(page, {})]}, **keys}
    furniture = [f for f in UI["en"] if f != "banner" or page in BANNER_PAGES]
    inline, files = "", {}
    for index, (code, _label, name, tag) in enumerate(LANGS):
        def pick(english, row):
            return english if index == 0 else row[index - 1]
        entry = {"code": code, "html": tag, "name": name,
                 **({"scope": css_scope(page)[0], "skip": css_scope(page)[1], "attrs": list(ATTRS),
                     "files": {c: lang_file(page, c) for c in OTHER}, "failed": LOAD_FAILED} if index == 0 else {}),
                 "keys": {} if index == 0 else {k: TEXT[p][index - 1] for k, p in sorted(keys.items())},
                 "t": {en: pick(en, row) for en, row in JS_TEXT.items()},
                 "ui": {f: pick(UI["en"][f], UI[f]) for f in furniture}}
        if index == 0:
            payload = json.dumps(entry, ensure_ascii=False, sort_keys=True).replace("</", "<" + "\\" + "/")
            inline = f'<script type="application/json" id="i18n-{code}">{payload}</script>'
        else:
            files[lang_file(page, code)] = lang_script(code, entry)
    return inline, files


def css_scope(page: str) -> tuple[str, str]:
    """The scope as CSS selectors for app.js (the same rules as `in_scope`): (scope, skip)."""
    selectors = scope_of(page)
    scope = ", ".join("figure .caption" if s == ".caption" else s for s in selectors)
    skip = ", ".join([*sorted(SKIP_TAGS), *(f"#{i}" for i in sorted(SKIP_IDS)), *(f".{c}" for c in sorted(SKIP_CLASSES)),
                      '[translate="no"]'])
    return scope, skip


def localize(page: str, text: str, missing: list | None = None, files: dict | None = None) -> str:
    """Add the switch and the English dictionary; every existing tag and all English text stay exactly as they are. The
    language files of the page are put in `files` (served path -> text) for the build to write (D85).

    The keys are not written into the static HTML: app.js finds the elements in scope with the same selectors, matches
    their English pattern against the dictionary and sets `data-i18n` (`data-i18n-at` for attributes) on the live page.
    A marked static page would differ from the English build in every start tag in scope."""
    keys: dict[str, str] = {}
    for element, kind, pattern, _offset in candidates(text, page):
        if translation(pattern) is None:
            if missing is not None:
                missing.append((page, kind or element.tag, pattern))
            continue
        key = key_of(pattern)
        assert keys.get(key, pattern) == pattern, f"key collision: {pattern!r}"
        keys[key] = pattern
    text = text.replace('<span class="hdr-tools">', '<span class="hdr-tools">' + SWITCH, 1)
    loader = "" if 'src="assets/app.js"' in text else LOADER
    # The English dictionary opens the body, so it exists when app.js runs wherever its tag is.
    inline, lang_files = dictionaries(keys, page)
    if files is not None:
        files.update(lang_files)
    text = text.replace("<body>", "<body>" + inline, 1)
    return text.replace("</body>", loader + "</body>", 1)


def strip(text: str) -> str:
    """Remove exactly what `localize` adds."""
    text = text.replace(SWITCH, "", 1).replace(LOADER, "")
    return re.sub(r'<script type="application/json" id="i18n-[a-z]+">.*?</script>', "", text, flags=re.S)


def number_tokens(template: str) -> list[str]:
    """Digits of a template outside its placeholders, sorted: they must be the same in every language."""
    return sorted(re.findall(r"\d+", PLACEHOLDER.sub("", TERM.sub("", template))))


def placeholders(template: str) -> list[str]:
    return sorted(PLACEHOLDER.findall(template))


# Cyrillic (Russian and Kazakh) and Chinese characters (D84: no Chinese is offered; the guard still refuses it). Outside
# the dictionaries and the language names of the switch, a page must hold none of them: the D41 rule that the site's own text is English still holds for every written byte.
FOREIGN = re.compile("[\u0400-\u04ff\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff00-\uffef]")


def assert_english_outside_dictionaries(name: str, text: str) -> None:
    from src.site_i18n import UntranslatedError

    match = FOREIGN.search(strip(text))
    if match:
        start = max(match.start() - 60, 0)
        raise UntranslatedError(f"{name}: non-English text outside the D65 dictionaries: {text[start:match.start() + 60]!r}")


# ------------------------------------------------------------------ D82: Latin text kept as written in every language
# On a Russian or Kazakh page these stay in Latin letters; every other Latin word is English that needs a
# translation (has_words above, tests/test_site_i18n_audit.py and outputs/i18n_audit.md use the same rule).
KEEP_PHRASES = ("ordered logit", "Ordered logit", "Diebold–Mariano", "Diebold-Mariano", "Claude Code", "GitHub Copilot")
KEEP_WORDS = frozenset({
    "Monetarot",                                             # the product name (D83: NBK is translated, НБК / ҚРҰБ)
    "logit", "HC0", "HC1", "Holm", "RPS", "ADF", "KPSS", "DM", "HLN", "RMSE", "OLS", "LR", "VIF", "STL", "AIC", "BIC",
    "White", "argmax",                                     # model and statistical names that stay in Latin on purpose
    "Claude", "GitHub", "JavaScript", "Python", "Windows", "Linux", "Excel", "Render", "Codex", "Copilot",  # software
    "README", "DOI", "RePEc", "Scilit",                      # a file and bibliographic databases as named
    "Streamlit", "git", "make", "python", "CSV", "URL", "API", "SHA", "UTC",  # tools and commands, formats, standards
    "CP", "MAE", "Ljung", "Box", "Brant", "Pearson", "Harvey", "Leybourne", "Newbold",  # statistical measures and tests
    "FRED", "LPR", "CFETS", "DEXCHUS",                       # a database, a rate and a series as their publishers name them
    "Kim", "Mizen", "Thanaset", "Zholdas", "Sharif", "Romer",  # cited authors, as in the citations
    "USD", "KZT", "RUB", "CNY", "EUR",                       # ISO currency codes
})
# ASCII classes on purpose: \w or \S would run on into the Cyrillic text glued to a code (as in a Kazakh case ending).
_KEEP_RX = [
    re.compile(r"[·*]log(?![A-Za-z])"),                                                       # the logarithm in a formula, as in n·log USD/KZT
    re.compile(r'"[^"]*"|“[^”]*”'),                                                          # quoted source titles
    re.compile(r"https?://[!-~]+|\bwww\.[!-~]+"),                                              # web addresses
    re.compile(r"[A-Za-z0-9_.~<>-]*[A-Za-z0-9_.~<>-]/[A-Za-z0-9_./~<>?=&%-]*"),                # paths
    re.compile(r"[A-Za-z0-9_.-]+\.(?:csv|json|md|py|js|css|txt|xlsx|xls|html|png|pdf|zip|toml|ya?ml|woff2)\b"),  # files
    re.compile(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:kz|ru|org|com|int|eu|gov|cn)\b"),        # site names
    re.compile(r"[A-Za-z0-9.]*_[A-Za-z0-9_.]*"),                                               # code identifiers
    re.compile(r"\b(?:[A-Z0-9]+\.)+[A-Z0-9]+\b|\b[A-Z]+\d+[A-Z0-9]*\b"),                        # series and ids
    re.compile(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,}\b"),                                             # hashes and commits
    re.compile(r"\b[a-z]+\([a-z]+\)"),                                                         # formulas: diff(log)
    re.compile(r"\b[A-Z][a-z]+(?: (?:and|&) [A-Z][a-z]+| et al\.)? \(\d{4}\)"),                  # citations
    re.compile(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])"),                                         # symbols: p, P(...), z, t
]


def _team_names() -> frozenset[str]:
    """The team members' names as they write them (the Name column of docs/contributions.md), read, never typed here."""
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "docs" / "contributions.md"
    names: set[str] = set()
    if path.is_file():
        rows: list[list[str]] = []
        for line in path.read_text(encoding="utf-8").splitlines():  # the first table only (D82: later tables are not names)
            if line.lstrip().startswith("|"):
                rows.append([c.strip() for c in line.strip().strip("|").split("|")])
            elif rows:
                break
        if rows and rows[0] and rows[0][0] == "Name":
            for row in rows[2:]:
                names.update(w for w in row[0].split() if re.fullmatch(r"[A-Z][a-z]+", w))
    return frozenset(names)


TEAM_NAMES = _team_names()
BRACKET_TERMS = frozenset({t for row in TEXT.values() for v in row for t in TERM.findall(v)} | {"Hold", "red team"})


def latin_residue(text: str) -> list[str]:
    """The Latin words of `text` that are not kept as written: an English term in brackets after its translation (the
    [[term]] terms, (Hold), (red team)), KEEP_PHRASES and KEEP_WORDS, the team's names, symbols, web addresses, paths,
    file and site names, code identifiers, series codes, quoted titles and citations."""
    s = text
    for term in sorted(BRACKET_TERMS, key=len, reverse=True):  # after a translation, not a one-letter symbol: P(Hold) stays
        s = re.sub(r"(?<![^A-Za-z0-9][A-Za-z])(?<!^[A-Za-z])\(" + re.escape(term) + r"\)", " ", s)
    for phrase in KEEP_PHRASES:
        s = s.replace(phrase, " ")
    for rx in _KEEP_RX:
        s = rx.sub(" ", s)
    return [w for w in re.findall(r"[A-Za-z][A-Za-z0-9'’]*", s) if w not in KEEP_WORDS and w not in TEAM_NAMES]
