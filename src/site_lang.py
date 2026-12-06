"""Four-language switch on the static site (D65): English, Russian, Kazakh and Simplified Chinese.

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

from src.site_lang_text import DYNAMIC, DYNAMIC_BY_PAGE, JS_TEXT, TEXT, UI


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
LANGS = (("en", "EN", "English", "en"), ("ru", "RU", "Русский", "ru"), ("kk", "KK", "Қазақша", "kk"),
         ("zh", "ZH", "中文", "zh-Hans"))
CODES = [code for code, *_ in LANGS]
OTHER = CODES[1:]
# Pages that stay English apart from the header; they show a banner in the chosen language.
BANNER_PAGES = {"sources.html", "redteam.html", "run.html", "team.html"}
SCOPE_ALL = ("header", "nav")
SCOPE = SCOPE_ALL + ("h1", "h2", "h3", "h4", "summary", "figcaption", ".caption", ".panel-label", ".m-label", ".m-cap",
                     ".legend", ".legend-group", "svg", "button", "label", "option", ".gloss-tip", ".kicker", ".story-answer",
                     ".story-scene", "#desk", "#dials", "#partner-orbit", "#pipe-ring", "#scenario-lab", ".step-tag",
                     "#look-ahead", "#staleness", "#anomaly-warning", "#limits", "#hero", "#hub")  # D74: the opening screen; D78: the card hub
# Written by app.js through its T() function (D63, D64), or labelled from data-labels (D61): not marked.
SKIP_IDS = {"lab-state", "gauge-whatif", "ring-whatif"}
# .th-sort: the sort buttons app.js makes from the column headers of data tables, which are not in scope.
SKIP_CLASSES = {"lang-switch", "motion-toggle", "brand-name", "th-sort", "hero-title",  # D74: the name in the opening screen
                "onpage-en"}  # D79: the contents list of a page that stays English (BANNER_PAGES)
SKIP_TAGS = {"script", "style", "code", "pre"}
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
    """Something to translate: a letter outside the placeholders or a written-out date, and not a bare web address."""
    words = re.search(r"[A-Za-z]", PLACEHOLDER.sub("", pattern)) or re.search(r"\{d\d+\}", pattern)
    return bool(words) and not re.fullmatch(r"https?://\S+", pattern)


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
    selectors = SCOPE_ALL if page in BANNER_PAGES else SCOPE
    found = False
    for node in element.lineage():
        if node.tag in SKIP_TAGS or node.attr("id") in SKIP_IDS or SKIP_CLASSES & set(node.classes()):
            return False
        for selector in selectors:
            # A .caption counts as a figure caption only inside a figure.
            if node.matches(selector) and (selector != ".caption" or any(a.tag == "figure" for a in node.lineage())):
                found = True
    return found


def candidates(text: str, page: str):
    """(element, kind, pattern): kind is "" for the element's own text or the attribute name."""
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


def dictionaries(keys: dict[str, str], page: str) -> str:
    """One JSON dictionary per language: the page's keys and the patterns app.js may write later (DYNAMIC, DYNAMIC_BY_PAGE), the strings of
    T() (JS_TEXT) and the page furniture (UI; the English-only banner on BANNER_PAGES only)."""
    keys = {**{key_of(p): p for p in [*DYNAMIC, *DYNAMIC_BY_PAGE.get(page, {})]}, **keys}
    furniture = [f for f in UI["en"] if f != "banner" or page in BANNER_PAGES]
    out = []
    for index, (code, _label, name, tag) in enumerate(LANGS):
        def pick(english, row):
            return english if index == 0 else row[index - 1]
        entry = {"code": code, "html": tag, "name": name, **({"scope": css_scope(page)[0], "skip": css_scope(page)[1],
                                                              "attrs": list(ATTRS)} if index == 0 else {}),
                 "keys": {} if index == 0 else {k: TEXT[p][index - 1] for k, p in sorted(keys.items())},
                 "t": {en: pick(en, row) for en, row in JS_TEXT.items()},
                 "ui": {f: pick(UI["en"][f], UI[f]) for f in furniture}}
        payload = json.dumps(entry, ensure_ascii=False, sort_keys=True).replace("</", "<" + "\\" + "/")
        out.append(f'<script type="application/json" id="i18n-{code}">{payload}</script>')
    return "".join(out)


def css_scope(page: str) -> tuple[str, str]:
    """The scope as CSS selectors for app.js (the same rules as `in_scope`): (scope, skip)."""
    selectors = SCOPE_ALL if page in BANNER_PAGES else SCOPE
    scope = ", ".join("figure .caption" if s == ".caption" else s for s in selectors)
    skip = ", ".join([*sorted(SKIP_TAGS), *(f"#{i}" for i in sorted(SKIP_IDS)), *(f".{c}" for c in sorted(SKIP_CLASSES))])
    return scope, skip


def localize(page: str, text: str, missing: list | None = None) -> str:
    """Add the switch and the four dictionaries; every existing tag and all English text stay exactly as they are.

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
    # The dictionaries open the body, so they exist when app.js runs wherever its tag is.
    text = text.replace("<body>", "<body>" + dictionaries(keys, page), 1)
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


# Cyrillic (Russian and Kazakh) and Chinese characters. Outside the dictionaries and the language names of the switch, a
# page must hold none of them: the D41 rule that the site's own text is English still holds for every written byte.
FOREIGN = re.compile("[\u0400-\u04ff\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff00-\uffef]")


def assert_english_outside_dictionaries(name: str, text: str) -> None:
    from src.site_i18n import UntranslatedError

    match = FOREIGN.search(strip(text))
    if match:
        start = max(match.start() - 60, 0)
        raise UntranslatedError(f"{name}: non-English text outside the D65 dictionaries: {text[start:match.start() + 60]!r}")
