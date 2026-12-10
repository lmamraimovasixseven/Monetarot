"""Static site site/ (block G): `python run.py site`.

Reads only model/artifact.json, the files it points to (evidence ledger, forecast logs, outputs/ tables) and the
project documents. Every number on a page comes from ledger/evidence_ledger.csv by id and carries the attribute
data-ledger="id" (`python run.py trace <id>`). Charts are inline SVG in the Okabe–Ito palette (colour-blind safe), each
with a conclusion title and an aria-label. No external fonts, scripts or CDN. The site is English: Russian text from the
artifact and the generated documents goes through src/site_i18n.py (D41), and every written file is checked for
Cyrillic.
"""

from __future__ import annotations

import csv
import html
import json
import re
import shutil
import time
from pathlib import Path
from typing import Any

from src import site_dashboard as sd
from src import site_hero
from src import site_interactive as si
from src import site_lab
from src import site_lang as sl
from src import site_motion as sm
from src import site_partners as sp
from src.site_i18n import assert_no_cyrillic, tr

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ASSETS_SRC = ROOT / "src" / "site_assets"
LEDGER = ROOT / "ledger" / "evidence_ledger.csv"
ARTIFACT = ROOT / "model" / "artifact.json"
ROUNDS = ROOT / "config" / "forecast_rounds.json"
CALENDAR = ROOT / "config" / "nbk_decision_dates.csv"
PALETTE = sd.PALETTE  # D57: defined once in src/site_dashboard.py
# D59: Home, Forecast log, the partner-rates page, Evidence, Methods, then the rest in their earlier order.
PAGES = [("index.html", "Home"), ("forecasts.html", "Forecast log"), ("corridor.html", "Russia, China, ECB"),
         ("evidence.html", "Evidence"), ("methods.html", "Methods and limits"), ("run.html", "Run it yourself"),
         ("sources.html", "Sources"), ("team.html", "Team"), ("data.html", "Data"), ("patterns.html", "Patterns"),
         ("redteam.html", "Self-review and red-team status"), ("asof.html", "As-of view")]
EXTRA_CSS = {"corridor.html": "assets/partners.css"}  # D59: loaded only where it is used, outside the home-page budget
# D88: the authors' line on every page, the same in every language (Latin names, never translated): selectable text in
# the footer, and a decorative copy (aria-hidden) fixed in the bottom-left corner. The same text is in the @page rule
# of style.css, for the foot of every printed page.
AUTHORS = "Linara Mamraimova · Darina Baikazakova"
DESCRIPTIONS = {
    "index.html": "Should a bond manager extend duration before the next National Bank of Kazakhstan rate decision? Forecast, evidence and risks.",
    "evidence.html": "Holdout comparison, falsification, diagnostics, robustness, stress tests and history of the NBK decision model.",
    "methods.html": "Methods, limits, open statuses and the decision memo of the NBK decision model.",
    "run.html": "How to rebuild the data, model, forecasts and this site offline with one command.",
    "sources.html": "Data sources, publication and retrieval dates, and the data audit by series.",
    "team.html": "Who did what in the project.",
    "data.html": "Downloadable data files and data provenance.",
    "patterns.html": "Seasonality tests, STL window choice and flagged outliers.",
    "corridor.html": "Russia, China and ECB rates next to the NBK base rate, the carry-trade corridor, and what adding them to the model showed.",
    "forecasts.html": "Append-only log of forecasts made before NBK decisions.",
    "redteam.html": "Our own self-review and the status of the external red-team review.",
    "asof.html": "What the data looked like at past decision dates.",
}
FROZEN = "The model is frozen; the forecast is refreshed when new data arrive."  # D68: home page and forecast log
EN_CLASS = {"Increase": "a rate hike", "Hold": "a hold", "Decrease": "a rate cut"}
EN_ACTION = {"lengthen": "extend duration", "keep": "keep duration", "shorten": "shorten duration"}
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]


def plain_date(iso: str | None) -> str:
    """2026-12-04 → 4 December 2026."""
    if not iso:
        return ""
    year, month, day = (int(part) for part in iso.split("-"))
    return f"{day} {MONTH_NAMES[month - 1]} {year}"
DOWNLOADS = ["data/processed/nbk_decisions_clean.csv", "data/processed/model_panel.csv", "ledger/evidence_ledger.csv",
             "ledger/forecast_ledger.csv", "docs/forecast_log.csv", *[f"data/raw/{p.name}" for p in sorted((ROOT / "data" / "raw").glob("*.csv"))]]


class Ledger:
    """Source of every number on the site: the value by id from the evidence ledger; the ids used are recorded."""

    def __init__(self, path: Path = LEDGER) -> None:
        with Path(path).open(encoding="utf-8", newline="") as handle:
            self.rows = {row["id"]: row for row in csv.DictReader(handle)}
        self.values = {key: row["value"] for key, row in self.rows.items()}
        self.used: set[str] = set()
        self.page = ""  # page being built: the ids it uses go into its source index (D54)
        self.page_used: dict[str, set[str]] = {}

    def raw(self, key: str) -> str:
        if key not in self.values:
            raise KeyError(f"number {key!r} is not in ledger/evidence_ledger.csv")
        self.used.add(key)
        self.page_used.setdefault(self.page, set()).add(key)
        return self.values[key]

    def num(self, key: str, digits: int | None = None, pct: bool = False, signed: bool = False) -> str:
        value = self.raw(key)
        if digits is not None:
            number = float(value) * (100 if pct else 1)
            value = sd.signed(number, digits) if signed else sd.plain(number, digits)
            value += "%" if pct else ""
        return f'<span class="num" data-ledger="{html.escape(key)}">{html.escape(value)}</span>'


def esc(text: Any) -> str:
    return html.escape(str(text))


def way_back(title: str, current: str) -> str:
    """D79: on every page but the home page, a sticky bar under the header: the way back to the card hub of the home page
    as a breadcrumb (Overview, then this page) and a Top button that the script shows after about one screen of scrolling."""
    if current == "index.html":
        return ""
    return ('<div class="page-bar"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a class="back-link" href="index.html#hub">Overview</a></li>'
            f'<li><span aria-current="page">{esc(title)}</span></li></ol></nav>'
            '<button type="button" class="to-top" hidden>Top</button></div>\n')


# D97: where the numbers without a ledger row come from. The ledger cannot grow without a change of the artifact, which
# stores its row count and hash, so each page names the files instead.
PAGE_SOURCES = {
    "index.html": ["model/artifact.json", "docs/forecast_log.csv", "data/processed/forecast_scores.json",
                   "data/processed/nbk_decisions_clean.csv", "config/forecast_rounds.json"],
    "evidence.html": ["model/artifact.json", "model/extensions/ovb_check.json", "model/extensions/class_metrics.json"],
    "corridor.html": ["data/raw/external/", "data/raw/base_rate_history.csv", "model/artifact.json",
                      "model/extensions/partner_context.json", "model/extensions/ovb_check.json", "config/external_sources.json"],
    "forecasts.html": ["docs/forecast_log.csv", "data/processed/forecast_scores.json", "ledger/forecast_ledger.csv"],
    "methods.html": ["model/artifact.json", "outputs/numbers_for_note.json", "model/version_comparison.json",
                     "outputs/legacy/mvp_backtest_results.json", "config/nbk_statement_drivers.json", "docs/decision_memo.md",
                     "docs/facts_to_fill.csv"],
    "redteam.html": ["model/artifact.json", "outputs/numbers_for_note.json", "model/version_comparison.json",
                     "outputs/legacy/mvp_backtest_results.json"],
    "patterns.html": ["model/artifact.json", "docs/DECISIONS.md"],
    "sources.html": ["docs/facts_to_fill.csv", "config/external_sources.json", "docs/DATA.md"],
    "data.html": ["docs/facts_to_fill.csv", "model/artifact.json"],
    "team.html": ["docs/contributions.md"],
}


def sources_note(current: str) -> str:
    files = PAGE_SOURCES.get(current)
    return (f'<p id="page-sources">Numbers without an underline on this page come from <code>{esc(", ".join(files))}</code>.</p>'
            if files else "")


def page(title: str, body: str, current: str) -> str:
    nav = " ".join(f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{esc(label)}</a>'
                   for href, label in PAGES)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Monetarot</title><meta name="description" content="{esc(DESCRIPTIONS[current])}">
<link rel="icon" href="data:,"><link rel="stylesheet" href="assets/style.css">{f'<link rel="stylesheet" href="{EXTRA_CSS[current]}">' if current in EXTRA_CSS else ""}</head>
<body><header><a class="skip-link" href="#main">Skip to content</a><p class="brand"><span class="brand-name">Monetarot</span> <span class="brand-desc">NBK rate decisions</span> <span class="hdr-tools">{sm.MOTION_TOGGLE}</span></p><nav aria-label="Site sections">{nav}</nav></header>
{way_back(title, current)}<main id="main">{body}</main>
<footer><p>Generated by <code>python run.py site</code> from <code>model/artifact.json</code>. An underlined number opens its row in the
<a href="data/evidence_ledger.csv">evidence ledger</a>.</p>{sources_note(current)}<p class="credit" translate="no">© {esc(AUTHORS)}</p></footer>
<div class="wm" aria-hidden="true" translate="no">{esc(AUTHORS)}</div></body></html>
"""


# ----------------------------------------------------------------------------- charts

def svg_line(title: str, alt: str, series: list[tuple[str, list[float], str]], labels: list[str],
             y_label: str, width: int = 640, height: int = 260, points: list[tuple[int, float, str]] | None = None) -> str:
    values = [v for _, ys, _ in series for v in ys] + [p[1] for p in points or []]
    lo, hi = min(values), max(values)
    pad = (hi - lo) * 0.1 or 1.0
    lo, hi = lo - pad, hi + pad
    left, right, top, bottom = 48, 12, 16, 36
    n = max(len(labels) - 1, 1)
    x = lambda i: left + (width - left - right) * i / n  # noqa: E731
    y = lambda v: top + (height - top - bottom) * (hi - v) / (hi - lo)  # noqa: E731
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(alt)}" preserveAspectRatio="xMidYMid meet">',
             f"<title>{esc(alt)}</title>",
             f'<line x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}" stroke="{PALETTE["grey"]}"/>',
             f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" stroke="{PALETTE["grey"]}"/>']
    for tick in (lo + pad, (lo + hi) / 2, hi - pad):
        parts.append(f'<text x="{left - 4}" y="{y(tick) + 4:.1f}" text-anchor="end" font-size="11" fill="{PALETTE["black"]}">{sd.plain(tick, 2)}</text>')
    for i in (0, len(labels) // 2, len(labels) - 1):
        parts.append(f'<text x="{x(i):.1f}" y="{height - 12}" text-anchor="middle" font-size="11" fill="{PALETTE["black"]}">{esc(labels[i])}</text>')
    for name, ys, color in series:
        path = " ".join(f"{'M' if i == 0 else 'L'}{x(i):.1f},{y(v):.1f}" for i, v in enumerate(ys))
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2"><title>{esc(name)}</title></path>')
    for i, v, color in points or []:
        parts.append(f'<rect x="{x(i) - 3:.1f}" y="{y(v) - 3:.1f}" width="6" height="6" fill="{color}"/>')
    legend = "".join(f'<span class="key" style="border-color:{sd.key_colour(c)}">{esc(n)}</span>' for n, _, c in series)
    return f'<figure><figcaption><strong>{esc(title)}</strong></figcaption>{"".join(parts)}</svg><p class="legend">{legend}<span class="axis">{esc(y_label)}</span></p></figure>'


def svg_bars(title: str, alt: str, bars: list[tuple[str, float, str]], width: int = 640, height: int = 200) -> str:
    top_value = max(v for _, v, _ in bars) * 1.15
    left, bottom, gap = 150, 24, 12
    bar_h = (height - bottom - gap * (len(bars) + 1)) / len(bars)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(alt)}"><title>{esc(alt)}</title>']
    for i, (name, value, color) in enumerate(bars):
        top = gap + i * (bar_h + gap)
        length = (width - left - 60) * value / top_value
        parts.append(f'<text x="{left - 6}" y="{top + bar_h / 2 + 4:.1f}" text-anchor="end" font-size="12" fill="{PALETTE["black"]}">{esc(name)}</text>')
        parts.append(f'<rect x="{left}" y="{top:.1f}" width="{length:.1f}" height="{bar_h:.1f}" fill="{color}"/>')
        parts.append(f'<text x="{left + length + 6:.1f}" y="{top + bar_h / 2 + 4:.1f}" font-size="12" fill="{PALETTE["black"]}">{sd.plain(value, 3)}</text>')
    return f'<figure><figcaption><strong>{esc(title)}</strong></figcaption>{"".join(parts)}</svg></figure>'


# ----------------------------------------------------------------------------- markdown → html (tables, paragraphs, lists)

def inline(text: str) -> str:
    """Escaped text with **bold** and `code` from the markdown documents."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(text))
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def md_to_html(text: str) -> str:
    """Headings, paragraphs, bullet lists and tables of a project document; each line goes through src/site_i18n.py."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    out, table, items = [], [], []

    def flush() -> None:
        if table:
            rows = [r for r in table if not re.fullmatch(r"\|[\s\-|:]+\|", r)]
            cells = [[inline(tr(c.strip())) for c in r.strip().strip("|").split("|")] for r in rows]
            head = "".join(f"<th>{c}</th>" for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.splitlines():
        if line.startswith("|"):
            table.append(line)
            continue
        if line.startswith("- "):
            items.append(tr(line)[2:])
            continue
        flush()
        if line.startswith("#"):
            english = tr(line)
            level = min(len(english) - len(english.lstrip("#")) + 1, 4)
            out.append(f"<h{level}>{inline(english.lstrip('#').strip())}</h{level}>")
        elif line.strip():
            out.append(f"<p>{inline(tr(line.strip()))}</p>")
    flush()
    return "\n".join(out)


# ----------------------------------------------------------------------------- pages

def site_links() -> dict[str, str]:
    """Addresses of the site and of the Render app (config/site_links.json); an unknown address is UNKNOWN and is not shown on the home page."""
    path = ROOT / "config" / "site_links.json"
    links = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return {"render_url": str(links.get("render_url") or "UNKNOWN"), "pages_url": str(links.get("pages_url") or "UNKNOWN")}


def raw_units() -> dict[str, str]:
    """Unit of the raw series behind each model factor, from docs/facts_to_fill.csv (column unit); '' if not documented."""
    from src.ingest import FEATURE_RULES

    with (ROOT / "docs" / "facts_to_fill.csv").open(encoding="utf-8", newline="") as handle:
        file_units = {r["series_file"]: (r["unit"] or "").strip() for r in csv.DictReader(handle)}
    units = {key: file_units.get(filename, "") for key, (filename, _) in FEATURE_RULES.items()}
    return {key: unit if unit and "UNKNOWN" not in unit else "" for key, unit in units.items()}


SOURCE_UNITS_UNKNOWN = "underlying source units UNKNOWN"


def unit_text(model: dict, label: str, text: str) -> str:
    """The artifact's model-input unit with 'underlying source units UNKNOWN' replaced by the unit documented in
    docs/facts_to_fill.csv, so Data, Methods and As-of state the same fact (D43). The artifact itself is unchanged."""
    feature = dict(zip(model["labels"], model["features"])).get(label)
    unit = raw_units().get(feature, "") if feature else ""
    return text.replace(SOURCE_UNITS_UNKNOWN, f"underlying source units: {unit} (docs/facts_to_fill.csv)") if unit else text


def aligned_latest(dashboard: dict) -> dict:
    """Copy of the 'Factor / Latest value / Model input unit' table with units aligned by unit_text."""
    table = dashboard["provenance"]["latest"]
    rows = [[row[0], row[1], unit_text(dashboard["model"], row[0], row[2])] for row in table["rows"]]
    return {**table, "rows": rows}


def look_ahead_box(L: Ledger, model: dict, sentence: str | None) -> str:
    """One sentence for step 6 (D43, D44): 'Look-ahead cannot be excluded: real publication lags are not documented
    (exports: N of M decisions; …)'. Each count is the ledger row lookahead:<factor> (from data/processed/provenance.json,
    src/ledger.py::look_ahead_rows) and the total is n:n_usable; factors with no affected decision are left out."""
    link = 'Details: <a href="evidence.html#ev-limitations">Evidence → Limitations</a>.'
    counts = [(feature, label) for feature, label in zip(model["features"], model["labels"])
              if f"lookahead:{feature}" in L.values and float(L.values[f"lookahead:{feature}"]) > 0]
    if not counts:
        return f"{esc(sentence or 'Look-ahead status: see Evidence → Limitations.')} {link}"
    counts.sort(key=lambda item: -float(L.values[f"lookahead:{item[0]}"]))
    parts = "; ".join(f"{esc(label.lower())}: {L.num(f'lookahead:{feature}')} of {L.num('n:n_usable')}"
                      + (" decisions" if i == 0 else "") for i, (feature, label) in enumerate(counts))
    extra = re.search(r"No upper bound is available for [^.]+\.[^.]*\.", sentence or "")
    return (f"Look-ahead cannot be excluded: real publication lags are not documented ({parts})."
            + (f" {esc(extra.group(0))}" if extra else "") + f" {link}")


def _pos(value: float, low: float, high: float) -> str:
    """Position of a value on a horizontal scale from low to high, in percent of the width (clamped to 0-100)."""
    return f"{max(0.0, min(100.0, (value - low) / (high - low) * 100)):.1f}"


def answer_desk(L: Ledger, d: dict, decision: dict, action: str) -> str:
    """Top of the home page (D57): the most likely outcome with a probability scale and 95% intervals, the pressure score
    with its band, and the binary rule's answer. Every number is a ledger row; the sentences are the ones used in steps 2,
    4 and 7. Built in HTML and CSS, not SVG (the home page keeps at most three charts)."""
    most = d["most_likely"]
    rows = []
    for label in sd.DISPLAY:
        p = float(L.raw(f"dashboard:probabilities/{label}"))
        lo, hi = (float(L.raw(f"dashboard:intervals/{label}/{k}")) for k in (0, 1))
        rows.append(
            f'<div class="ps-row{" is-top" if label == most else ""}"><span class="ps-label"><span aria-hidden="true" class="mark '
            f'{sd.CLASS_TONE[label]}">{sd.CLASS_MARK[label]}</span> {label}</span>'
            f'<span class="ps-track" aria-hidden="true"><span class="ps-ci" style="left:{_pos(lo, 0, 1)}%;width:{_pos(hi - lo, 0, 1)}%"></span>'
            f'<span class="ps-bar {sd.CLASS_TONE[label]}" style="width:{_pos(p, 0, 1)}%"></span></span>'
            f'<span class="ps-value">{L.num(f"dashboard:probabilities/{label}", 1, pct=True)}</span>'
            f'<span class="ps-ci-text">95% CI {L.num(f"dashboard:intervals/{label}/0", 1, pct=True)}–{L.num(f"dashboard:intervals/{label}/1", 1, pct=True)}</span></div>')
    score = float(L.raw("dashboard:score"))
    band_lo, band_hi = float(L.raw("dashboard:band/0")), float(L.raw("dashboard:band/1"))
    no_signal = ('<p class="desk-note">The 95% band of the pressure score includes zero, so the model cannot tell pressure towards a cut '
                 'from pressure towards a hike.</p>' if band_lo <= 0 <= band_hi else "")
    first = sd._date(d["rounds"]["default"][0])
    return f"""<div class="desk" id="desk">
<div class="desk-panel desk-outcome"><p class="panel-label">Most likely next outcome</p>
<p class="desk-figure"><span aria-hidden="true" class="mark {sd.CLASS_TONE[most]}">{sd.CLASS_MARK[most]}</span> <span class="desk-class">{esc(most)}</span>
<span class="desk-value">{L.num(f'dashboard:probabilities/{most}', 1, pct=True)}</span></p>
<div class="pscale" role="group" aria-label="Model probabilities of the three outcomes at the next decision, with 95% intervals">{"".join(rows)}
<p class="ps-axis" aria-hidden="true"><span>0%</span><span>50%</span><span>100%</span></p></div>
<p class="m-cap">Conditional model estimate, calibration unverified.</p>
<p class="m-cap">Next scheduled decision: <span class="date">{esc(sd.short_date(first))}</span></p></div>
<div class="desk-panel desk-score"><p class="panel-label">Policy pressure score</p>
<p class="desk-figure"><span class="desk-value">{L.num('dashboard:score', 3, signed=True)}</span></p>
<div class="sscale" aria-hidden="true"><span class="ss-zero"></span><span class="ss-band" style="left:{_pos(band_lo, -1, 1)}%;width:{_pos(band_hi - band_lo, 0, 2)}%"></span><span class="ss-point" style="left:{_pos(score, -1, 1)}%"></span></div>
<p class="ss-ends" aria-hidden="true"><span>−1 cut</span><span>0</span><span>+1 hike</span></p>
<p class="m-cap">95% band: {L.num('dashboard:band/0', 3, signed=True)} to {L.num('dashboard:band/1', 3, signed=True)}</p>
<p class="m-cap">{esc(d['direction_flag'])}</p>{no_signal}</div>
<div class="desk-panel desk-action"><p class="panel-label">Portfolio implication</p>
<p class="desk-answer">{action}.</p>
<p class="m-cap">Action threshold p* = {L.num('decision:binary_threshold_p_cut', 3)} with equal losses; probability of a cut {L.num('decision:p_cut', 1, pct=True)}.</p>
<p class="m-cap">Under the three-outcome losses the action is: {EN_ACTION[decision['best_action']]}.</p>
<p class="m-cap"><a href="#step-7">Step 7: the answer and when it changes</a></p></div>
</div>"""


STEP_TITLES = ["The decision", "The tension", "The evidence", "The forecast", "The mechanism", "The risk", "The ask"]
CLASS_WORD = {"Increase": "hike", "Hold": "hold", "Decrease": "cut"}
CLASS_VERB = {"Increase": "hikes", "Hold": "holds", "Decrease": "cuts"}
CONNECTORS = ["So what does the model expect?", "But why is the model not more certain?", "So can we trust it?",
              "So what is behind the score, and what would change it?", "And what could make it wrong?",
              "So what should the holder do, and how will we know?"]


def step_head(n: int, sentence: str) -> str:
    """D60: the pinned step title as plain heading text, then the action headline (one sentence, numbers from the ledger)."""
    return f'<h2><span class="step-tag">{n}. {STEP_TITLES[n - 1]}.</span> {sentence}</h2>'


def connector(n: int) -> str:
    """D60: one short line from step n into step n + 1; it carries no number and no new fact."""
    return f'<p class="story-link">{esc(CONNECTORS[n - 1])}</p>'


# D61: Story view and Full view. Story view (default with JavaScript, choice kept in localStorage) hides the blocks marked
# "detail" with CSS on screen only; without JavaScript, and in print, the page is the full view. Nothing moves or is removed.
VIEW_KEY = "monetarot-view"
VIEW_SCRIPT = ('var c=document.documentElement.classList;try{if(localStorage.getItem("' + VIEW_KEY + '")!=="full")c.add("story")}'
               'catch(e){c.add("story")}')
VIEW_SWITCH = ('<div class="view-switch" role="group" aria-label="Page view" hidden>'
               '<button type="button" class="pill" data-view="story" aria-pressed="true">Story view</button>'
               '<button type="button" class="pill" data-view="full" aria-pressed="false">Full view</button></div>')
STORY_SCENE = ("You hold tenge government bonds. Before the NBK decision named in the question, you must choose whether to extend "
               "duration. This page walks through what the model says, how sure it is, and what would change the answer.")
DETAILS_LABELS = ("Show all details for this {0}", "Hide the details of this {0}")


def step_plain(n: int, sentence: str) -> str:
    """D61: the plain-language sentence under the headline of step n (numbers are ledger spans, no other digit)."""
    return f'<p class="story-plain" id="plain-{n}">{sentence}</p>'


def details_toggle(controls: str, what: str = "step") -> str:
    """D61: the per-step button of Story view; hidden until app.js shows it, so it does nothing without JavaScript."""
    return (f'<button type="button" class="pill details-toggle" aria-expanded="false" aria-controls="{controls}" '
            f'data-labels="{esc(DETAILS_LABELS[0].format(what))}|{esc(DETAILS_LABELS[1].format(what))}" hidden>'
            f'{esc(DETAILS_LABELS[0].format(what))}</button>')


def latest_log_entry(target: str | None) -> tuple[int, dict] | None:
    """Index and row of the latest forecast-log entry for the target decision (docs/forecast_log.csv, read only)."""
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    found = [(i, r) for i, r in enumerate(rows) if r["target_decision_date"] == target]
    return found[-1] if found else None


RESEARCH_LINKS = [("evidence", "Evidence and trends", "evidence.html", DESCRIPTIONS["evidence.html"]),
                  ("methods", "Model methodology", "methods.html", DESCRIPTIONS["methods.html"]),
                  ("scenario", "Scenario analysis", "#step-5", "5. The mechanism"),
                  ("data", "Data and sources", "data.html", DESCRIPTIONS["data.html"]),
                  ("risk", "Risk and limitations", "methods.html#limits", "All model limits"),
                  ("history", "Forecast history", "forecasts.html", DESCRIPTIONS["forecasts.html"]),
                  ("partners", "Russia, China, ECB", "corridor.html", DESCRIPTIONS["corridor.html"])]  # D59


def research_links() -> str:
    """Research sections (six in D57, seven from D59 with the partner-rates page). Descriptions are the pages' own meta descriptions, the step-5 heading for the what-if,
    and the existing step-6 link text for the limits; icons are CSS masks in style.css (no extra SVG on the page)."""
    items = "".join(f'<li><a class="r-link" href="{href}"><span class="r-icon r-icon-{key}" aria-hidden="true"></span>'
                    f'<span class="r-title">{esc(title)}</span><span class="r-desc">{esc(desc)}</span></a></li>'
                    for key, title, href, desc in RESEARCH_LINKS)
    return f'<div class="research" role="group" aria-label="Research sections"><ul>{items}</ul></div>'


CLASS_PAST = {"Increase": "raised the rate", "Hold": "held the rate", "Decrease": "cut the rate"}
SCORES_PATH = ROOT / "data" / "processed" / "forecast_scores.json"
LOG_PATH = ROOT / "docs" / "forecast_log.csv"


def scored_record() -> dict | None:
    """D90: the latest scored forecast (data/processed/forecast_scores.json) and its row in docs/forecast_log.csv, whose
    numbers are ledger rows (forecast_log:<row>:<column>); None while no logged forecast has been scored."""
    if not SCORES_PATH.is_file() or not LOG_PATH.is_file():
        return None
    scored = json.loads(SCORES_PATH.read_text(encoding="utf-8")).get("scored") or []
    if not scored:
        return None
    last = scored[-1]
    with LOG_PATH.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    index = next(i for i, row in enumerate(rows) if row["target_decision_date"] == last["target_decision_date"]
                 and row["logged_at_utc"] == last["logged_at_utc"])
    return {"row": index, "target": last["target_decision_date"], "logged": last["logged_at_utc"][:10],
            "actual": last["actual"], "predicted": last["predicted_class"], "hit": bool(last["hit"]),
            "rps_model": float(last["rps_model"]), "rps_always_hold": float(last["rps_always_hold"])}


def forecast_glance(L: Ledger) -> str:
    """D90: beat 4 at a glance, visible in the story view: the forecast with its 95% intervals (fixed order cut, hold,
    hike) and the record of the latest scored forecast. The benchmark is the verdict box that follows. Ledger numbers
    only; the dates come from the data files."""
    def share(c: str) -> str:
        return L.num(f"dashboard:probabilities/{c}", 1, pct=True)

    def interval(c: str) -> str:
        return f"{L.num(f'dashboard:intervals/{c}/0', 1, pct=True)}–{L.num(f'dashboard:intervals/{c}/1', 1, pct=True)}"

    forecast = (f"<li><strong>Forecast:</strong> cut {share('Decrease')} (95% interval {interval('Decrease')}), "
                f"hold {share('Hold')} ({interval('Hold')}), hike {share('Increase')} ({interval('Increase')}).</li>")
    record = scored_record()
    if record is None:
        past = "<li><strong>Record:</strong> no logged forecast has been scored yet.</li>"
    else:
        actual, row = record["actual"], record["row"]
        past = (f"<li data-historical><strong>Record:</strong> the forecast logged on {esc(plain_date(record['logged']))} for the NBK decision of "
                f"{esc(plain_date(record['target']))} gave {EN_CLASS[actual]} a probability of "
                f"{L.num(f'forecast_log:{row}:p_{actual.lower()}', 1, pct=True)}; "
                f"the NBK {CLASS_PAST[actual]}. <a href=\"forecasts.html#reality-check\">Reality Check</a></li>")
    return f'<ul class="glance" id="forecast-glance">{forecast}{past}</ul>'


def past_miss(L: Ledger) -> str:
    """D91: beat 6 names the latest scored forecast where Always Hold scored lower than the model, or the latest scored
    forecast otherwise, and how a failure would be noticed early. A data-historical element: the decided target's date
    may appear only there. Ledger numbers only; the comparison is in words (D89)."""
    record = scored_record()
    if record is None:
        return ""
    with LOG_PATH.open(encoding="utf-8", newline="") as handle:
        entry = list(csv.DictReader(handle))[record["row"]]
    probs = {c: float(entry[f"p_{c.lower()}"]) for c in FORECAST_CLASSES}
    actual = record["actual"]
    other = max((c for c in probs if c != actual), key=lambda c: probs[c])
    share = L.num(f"forecast_log:{record['row']}:p_{other.lower()}", 1, pct=True)
    if record["rps_model"] > record["rps_always_hold"]:
        head, verdict = "Where we were wrong:", "on that round Always Hold had a lower ranked probability score than the model (lower is better)"
    else:
        head, verdict = "Last scored forecast:", "on that round the ranked probability score of the model was no higher than that of Always Hold (lower is better)"
    return (f'<p class="box info" id="past-miss" data-historical><strong>{head}</strong> the forecast for the NBK decision '
            f"of {esc(plain_date(record['target']))} put {share} on {EN_CLASS[other]}; the NBK {CLASS_PAST[actual]}, and "
            f"{verdict}. How we would notice early: each forecast is logged before the decision and scored once the "
            'outcome is in the data. <a href="forecasts.html#reality-check">Reality Check</a></p>')


def index_page(L: Ledger, artifact: dict) -> str:
    decision, rc, d = artifact["decision"], artifact["reality_check"], artifact["dashboard"]
    links = site_links()
    p_cut = float(L.raw("decision:p_cut"))
    threshold = float(L.raw("decision:binary_threshold_p_cut"))
    action = "Extend duration" if p_cut > threshold else "Do not extend duration"
    # Step 7 caveat: the binary answer flips when P(cut) crosses p*, in the direction that applies now.
    crossing = "falls below" if p_cut > threshold else "rises above"
    most = d["most_likely"]
    band_lo, band_hi = float(L.raw("dashboard:band/0")), float(L.raw("dashboard:band/1"))
    next_round = d["rounds"]["default"][0]
    question = (f"Should a bond manager extend duration before the NBK decision on {plain_date(next_round)}?" if next_round else
                "Should a bond manager extend duration before the next NBK decision?")
    # Step 2: the obvious view and one fact from the artifact that complicates it.
    obvious = (f"The obvious view: the most likely outcome is {EN_CLASS[most]} "
               f"({L.num(f'dashboard:probabilities/{most}', 1, pct=True)}).")
    if band_lo <= 0 <= band_hi:
        complication = (f"The complication: the probability of a cut ({L.num('dashboard:probabilities/Decrease', 1, pct=True)}) has a 95% interval of "
                        f"{L.num('dashboard:intervals/Decrease/0', 1, pct=True)}–{L.num('dashboard:intervals/Decrease/1', 1, pct=True)}, "
                        f"and the 95% band of the pressure score ({L.num('dashboard:band/0', 3, signed=True)} to {L.num('dashboard:band/1', 3, signed=True)}) "
                        "includes zero, so the model cannot tell pressure towards a cut from pressure towards a hike.")
    else:
        side = "above" if band_lo > 0 else "below"
        complication = (f"The complication: the 95% band of the pressure score ({L.num('dashboard:band/0', 3, signed=True)} to "
                        f"{L.num('dashboard:band/1', 3, signed=True)}) lies entirely {side} zero, although the most likely outcome is {EN_CLASS[most]}.")
    loss_slider = "" if d["losses_confirmed"] else (
        '<p>The loss ratio is an assumption. Move it to see how the threshold changes.</p>'
        '<label for="ratio">Loss ratio r = L<sub>miss</sub>/L<sub>false</sub>: <output id="ratio-out">1.00</output></label>'
        f'<input id="ratio" type="range" min="0.25" max="4" step="0.05" value="1" data-pcut="{p_cut!r}" aria-label="Loss ratio of a missed cut to a false extension">'
        '<p id="ratio-text" aria-live="polite"></p>')
    render_link = (f'<a id="render-link" href="{esc(links["render_url"])}">interactive version (Render)</a>'
                   if links["render_url"].startswith("https://") else
                   '<a id="render-link" href="methods.html#render-app">interactive version (Streamlit app)</a>')
    rps_model, rps_freq = float(L.raw("n:rps_model")), float(L.raw("n:rps_class_frequency"))
    rps = [("model", rps_model, PALETTE["blue"]), ("class frequencies", rps_freq, PALETTE["sky"]),
           ("Always Hold", float(L.raw("n:rps_hold")), PALETTE["grey"])]
    # Title wording from the numbers: within 5% of the class-frequency RPS reads as "barely differs".
    relation = ("barely differs from" if abs(rps_model - rps_freq) < 0.05 * rps_freq else
                "is lower than" if rps_model < rps_freq else "is higher than")
    chart_rps = svg_bars(f"On RPS the model {relation} simple class frequencies (lower is better)",
                         "Bars: ranked probability score on the holdout for the model, class frequencies and Always Hold.", rps)
    # Step 6 limits: the holdout comparison (first limit) is the verdict box of step 4 and the RPS comparison (second) is the
    # chart of step 3; the publication-lag limit is the look-ahead box of step 6 (D42: no repetition).
    limits = __import__("src.model_card", fromlist=["limits"]).limits()[2:4]
    risk = "".join(f"<li><strong>{esc(tr(i['title']))}.</strong> {esc(tr(i['text']))}</li>" for i in limits)
    anomaly = (f'<div class="box warn" id="anomaly-warning">{esc(d["anomaly_warning"])} '
               f'<a href="evidence.html#ev-anomalies">Raw-data anomaly screen</a></div>' if d["anomaly_warning"] else
               '<div class="box info" id="anomaly-warning">No flagged raw-data jump enters the latest score.</div>')
    target = re.search(r"\d{4}-\d{2}-\d{2}", rc["target"])
    loss_a = float(L.raw("decision:binary_losses/lengthen_but_no_cut"))
    loss_b = float(L.raw("decision:binary_losses/not_lengthen_but_cut"))
    unit = lambda v: "unit" if v == 1 else "units"  # noqa: E731
    # Step 1 (D60): the losses are our stated assumption (config/decision_losses.json, not confirmed), never a fact.
    loss_text = (f"under our stated loss assumption of {L.num('decision:binary_losses/lengthen_but_no_cut', 1)} {unit(loss_a)} for a wrong call either way"
                 if loss_a == loss_b else
                 f"under our stated loss assumption of {L.num('decision:binary_losses/lengthen_but_no_cut', 1)} {unit(loss_a)} for extending when no cut "
                 f"follows and {L.num('decision:binary_losses/not_lengthen_but_cut', 1)} {unit(loss_b)} for not extending before a cut")
    when = f"Before {plain_date(next_round)}" if next_round else "Before the next NBK decision"
    head1 = f"{when} a bond holder must decide whether to extend duration, {loss_text}."
    # Lead and step 2 (D60): the answer first, then the next most likely outcome and its 95% interval.
    order = sorted(sd.DISPLAY, key=lambda c: -float(L.raw(f"dashboard:probabilities/{c}")))
    answer = (f"Most likely the NBK {CLASS_VERB[most]}: "
              + ", ".join(f"{CLASS_WORD[c]} {L.num(f'dashboard:probabilities/{c}', 1, pct=True)}" for c in order) + ".")
    second = order[1]
    head2 = (f"{most} is most likely, but a {CLASS_WORD[second]} is not ruled out: its 95% interval runs from "
             f"{L.num(f'dashboard:intervals/{second}/0', 1, pct=True)} to {L.num(f'dashboard:intervals/{second}/1', 1, pct=True)}.")
    # Step 3: the score and whether its band includes zero.
    band = f"its 95% band from {L.num('dashboard:band/0', 3, signed=True)} to {L.num('dashboard:band/1', 3, signed=True)}"
    if band_lo <= 0 <= band_hi:
        head3 = f"The pressure score is {L.num('dashboard:score', 3, signed=True)}, and {band} includes zero."
    else:
        head3 = f"The pressure score is {L.num('dashboard:score', 3, signed=True)}, and {band} lies entirely {'above' if band_lo > 0 else 'below'} zero."
    # Step 4: never stronger than the stored verdict wording (sd.holdout_sentence, rule 14).
    low, high = float(L.raw("n:rmse_ratio_ci_low")), float(L.raw("n:rmse_ratio_ci_high"))
    separates = (not (low <= 1 <= high), float(L.raw("n:dm_squared_error_p")) < 0.05)
    if not any(separates):
        head4 = "On past decisions the model cannot be distinguished from simply predicting a hold."
    elif not all(separates):
        head4 = ("On past decisions the bootstrap interval and the Diebold–Mariano test disagree on whether the model differs "
                 "from simply predicting a hold.")
    else:
        head4 = "On past decisions the bootstrap interval and the Diebold–Mariano test both separate the model from simply predicting a hold."
    # Step 5: the existing generated title of the contributions chart.
    contrib_rows = d["contributions"]["rows"]
    contrib = sd.contributions_title([r[0] for r in contrib_rows],
                                     [float(L.raw(f"dashboard:contributions/rows/{i}/1")) for i in range(len(contrib_rows))])
    head5 = f"{contrib.replace('; ', ', ', 1)}; move one to see how far the score shifts."
    # Step 6: the existing look-ahead sentence when it applies.
    lagged = any(float(L.values.get(f"lookahead:{f}", 0)) > 0 for f in d["model"]["features"])
    head6 = ("Look-ahead cannot be excluded: real publication lags are not documented." if lagged else
             "These are the limits that apply to the forecast above.")
    # Step 7 (D60): one outcome scores the forecast; it neither confirms nor refutes it.
    entry = latest_log_entry(next_round)
    # D63: the gauge of the stored score and the ring of the logged forecast for the next decision (step 5).
    dial_row = sm.dials(sm.gauge(L), sm.ring(L, entry[0], next_round, plain_date(next_round)) if entry else "")
    lab = site_lab.lab(L, d, entry[0] if entry else None, plain_date(next_round))
    head7 = (f"{action}; the forecast was logged on {plain_date(entry[1]['logged_at_utc'][:10])}, and the NBK decision on "
             f"{plain_date(next_round)} is the next outcome it will be scored against." if entry else
             f"{action}; no forecast is logged yet for the next decision.")
    # D61: one plain sentence per step (no digit except ledger numbers), generated from the same stored values.
    extend = p_cut > threshold
    side3 = "a hike" if float(L.raw("dashboard:score")) > 0 else "a cut"
    plain4 = ("On past decisions, you could not tell its errors apart from those of always assuming no change." if not any(separates) else
              "On past decisions, the two checks disagree on whether its errors differ from those of always assuming no change."
              if not all(separates) else
              "On past decisions, both checks tell its errors apart from those of always assuming no change.")
    plain = [f"Under this assumption, you extend duration only if the probability of a cut is above {L.num('decision:binary_threshold_p_cut', 1, pct=True)}.",
             f"A cut has a probability of {L.num('decision:p_cut', 1, pct=True)}, {'above' if extend else 'below'} that threshold, so for now "
             f"the rule says: {'extend' if extend else 'do not extend'} duration.",
             ("In plain words: the score sits at zero, so the direction is not clear." if float(L.raw("dashboard:score")) == 0 else
              f"In plain words: the score points towards {side3}, "
              + ("but its band reaches past zero, so the direction is not clear." if band_lo <= 0 <= band_hi else
                 "and its band stays on that side of zero.")),
             plain4,
             "Moving a slider shows how far the score would shift if one input changed; it does not show what will happen.",
             "Read every number on this page with the limits in mind.",
             f"For you, this means {'extending' if extend else 'not extending'} duration now"
             + ("; the logged forecast will be compared with the next NBK decision." if entry else ".")]
    say = [step_plain(n, s) for n, s in enumerate(plain, start=1)]
    boxes = sd.boxes(L, d)
    cut = boxes.index("</div>", boxes.index('id="verdict-box"')) + len("</div>")
    verdict_box, after_verdict = boxes[:cut], boxes[cut:]
    # D71: the opening screen; the next decision from the calendars, its logged forecast and the stored model's factors.
    opening = site_hero.hero(L, target=next_round, target_text=plain_date(next_round), index=entry[0] if entry else None,
                             features=d["model"]["features"], forecast_href="#step-4", how_href="#hub",
                             text=site_hero.hero_text(), cue=site_hero.scroll_cue())
    # D78: the card hub; each card links to the detailed step or page (it replaced the D75 story sections).
    storyline = site_hero.hub(L, index=entry[0] if entry else None, features=d["model"]["features"], separates=separates)
    return si.cardify(f"""
<script>{VIEW_SCRIPT}</script>
{opening}
{storyline}
<section class="lead" id="top">
<h1>{esc(question)}</h1>
{VIEW_SWITCH}
<p class="kicker">{esc(d['title'])}</p>
<p class="story-answer" id="story-answer">{answer}</p>
{answer_desk(L, d, decision, action).replace('<div class="desk-panel desk-score">', '<div class="desk-panel desk-score detail">', 1)}{details_toggle("top overview", "section")}</section>
<p class="story-scene" id="story-scene">{esc(STORY_SCENE)}</p>
<!-- onpage -->
<section class="lead-notes" id="overview"><p class="summary">{esc(d['intro'])} The forecast is turned into a duration decision with an explicit loss function, and the holdout comparison with Always Hold is shown as prominently as the forecast.</p>
<p class="links">This page is static and fast; there is also an {render_link}. Detailed tables are on the <a href="evidence.html">Evidence</a> page.</p>
{sd.context_strip(d)}</section>
<section id="step-1">{step_head(1, head1)}{say[0]}
<div class="usefulness" id="usefulness-test"><h3>Usefulness Test</h3>
<ul id="usefulness">
<li><strong>Decision:</strong> {esc(tr(decision['decision']))}</li>
<li><strong>Without this note:</strong> the holder looks at the current rate and the NBK's statements and by default assumes that the rate will not change (Always Hold), which is our benchmark. This is our assumption.</li>
<li><strong>Change:</strong> the model gives the probabilities of a cut, a hold and a hike and turns them into a duration action through an explicit loss function; you extend duration only if the probability of a cut is above {L.num('decision:binary_threshold_p_cut', 1, pct=True)}.</li>
<li><strong>Cost of error:</strong> lengthening duration when no cut follows costs {L.num('decision:binary_losses/lengthen_but_no_cut', 1)} unit; not lengthening before a cut costs {L.num('decision:binary_losses/not_lengthen_but_cut', 1)} unit (relative units, not tenge; <code>config/decision_losses.json</code>). Equal losses is an assumption: the values are not confirmed by a person yet.</li>
<li><strong>Who benefits:</strong> holders of tenge government bonds (bank treasuries, portfolio managers), who see the probability and the threshold at which to act. Who can lose: a holder who lengthens duration and no cut follows, or who does not lengthen before a cut.</li>
</ul></div>{connector(1)}</section>
<section id="step-2">{step_head(2, head2)}{say[1]}<div class="detail"><p>{obvious}</p><p>{complication}</p>
<p>Action threshold p* = {L.num('decision:binary_threshold_p_cut', 3)} <strong>with equal losses</strong>; probability of a cut {L.num('decision:p_cut', 1, pct=True)}.</p></div>{loss_slider}{details_toggle("step-2")}{connector(2)}</section>
<section id="step-3">{step_head(3, head3)}{say[2]}{sd.svg_track_record(L, d, PALETTE)}<div class="detail">{sd.drivers(L, d, PALETTE)}{chart_rps}
<p><a href="evidence.html">Holdout, falsification, diagnostics, robustness, stress tests, history</a></p></div>{details_toggle("step-3")}{connector(3)}</section>
<section id="step-4">{step_head(4, head4)}{say[3]}{forecast_glance(L)}<div class="detail">{sd.headline(L, d)}<div class="chart-tools" id="round-layout" role="group" aria-label="Layout of the two rounds" hidden><button type="button" class="pill" data-layout="side" aria-pressed="true">Side by side</button><button type="button" class="pill" data-layout="overlay" aria-pressed="false">Overlay</button></div>{sd.round_cards(L, d)}</div>{verdict_box}<div class="detail">{after_verdict}
<p>Expected rate after the decision of {esc(target.group(0) if target else 'the next meeting')}: {L.num('reality_check:expected_rate', 2)}%, 80% range
{L.num('reality_check:interval_80/0', 2)}–{L.num('reality_check:interval_80/1', 2)}%; Always Hold benchmark: {L.num('reality_check:benchmark_always_hold', 2)}%.</p>
<h3>Timeline</h3>{si.timeline(forecast_timeline())}</div>{details_toggle("step-4")}{connector(4)}</section>
<section id="step-5">{step_head(5, head5)}{say[4]}<p>How the pressure changes if you move one factor and keep the others at their latest values.</p>{sd.scenario(L, d)}{dial_row}{lab}{connector(5)}</section>
<section id="step-6">{step_head(6, head6)}{say[5]}{past_miss(L)}
<div class="box warn" id="freshness" hidden></div>{anomaly}
<div class="detail"><div class="box info" id="staleness">Data as of the NBK decision of {esc(d['latest_decision'])} (factor data month {esc(d['data_month'])}). The probabilities are not recomputed for later meetings. {FROZEN}</div></div>
<div class="box warn" id="look-ahead">{look_ahead_box(L, d["model"], d["look_ahead_sentence"])}</div>
<div class="detail"><h3>Falsification</h3>{sd.render_table(L, 'dashboard:evidence/falsification', d['evidence']['falsification'], element_id='falsification')}
<ul id="limits">{risk}</ul>{ovb_home_sentence(L)}<p><a href="methods.html">All model limits</a></p></div>{details_toggle("step-6")}{connector(6)}</section>
<section id="step-7">{step_head(7, head7)}{say[6]}<div class="action"><p class="answer" id="answer"><strong>{action}.</strong></p>
<p class="caption">Caveat: this is the binary rule with equal losses from step 2. Under the three-outcome losses the action is: {EN_ACTION[decision['best_action']]}.
The answer changes if the probability of a cut {crossing} {L.num('decision:binary_threshold_p_cut', 3)}, or if a missed cut becomes more than {L.num('decision:switch_ratio_miss_to_false', 2)} times as costly as a false extension.</p></div></section>
<section id="read-further"><h2>Read further</h2>{research_links()}</section>
<script src="assets/app.js"></script>
""")


def forecast_timeline() -> list[tuple[str, str, str, str]]:
    """F3 (D56): dates read from the repository only: the forecast log entry, the preregistration freeze, the target meeting."""
    events = []
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if rows:
        logged = rows[-1]["logged_at_utc"][:10]
        events.append((logged, plain_date(logged), "Forecast logged before the decision", "docs/forecast_log.csv"))
    freeze = json.loads((ROOT / "prereg" / "freeze.json").read_text(encoding="utf-8")).get("frozen_on")
    if freeze:
        events.append((freeze, plain_date(freeze), "Preregistration frozen", "prereg/freeze.json"))
    if rows:
        target = rows[-1]["target_decision_date"]
        events.append((target, plain_date(target), "NBK decision announced; the forecast is scored after it", "config/forecast_rounds.json"))
    return events


OVB_PATH =ROOT / "model" / "extensions" / "ovb_check.json"
OVB_SPECS = [("frozen", "Frozen model"), ("plus_ru_key_rate", "+ Russia key rate"), ("plus_cn_policy_rate", "+ China policy rate"),
             ("plus_ecb_deposit_rate", "+ ECB deposit rate"), ("plus_all_three", "+ all three")]
OVB_FACTORS = [("inflation", "Inflation"), ("exports", "Exports"), ("imports", "Imports"),
               ("corporate_lending", "Corporate lending"), ("household_lending", "Household lending"), ("consumption", "Consumption")]
OVB_CONTROLS = {"ru_key_rate": "Russia key rate", "cn_policy_rate": "China policy rate", "ecb_deposit_rate": "ECB deposit rate"}


def _ovb_p(L: Ledger, key: str) -> str:
    """A p-value from the ledger; below 0.001 it is shown as <0.001 (the ledger keeps the full value)."""
    value = float(L.raw(key))
    shown = "&lt;0.001" if value < 0.001 else sd.plain(value, 3)
    return f'<span class="num" data-ledger="{html.escape(key)}">{shown}</span>'


def _ovb_facts(L: Ledger) -> dict[str, Any]:
    s = lambda name: int(float(L.raw(f"ovb:summary/{name}")))  # noqa: E731
    frozen_meets = float(L.raw("ovb:specifications/frozen/holdout/rmse_ratio_to_always_hold")) < 1
    return {"flips": s("sign_flips"), "sig": s("significance_changes"), "controls": s("controls_significant_after_holm"),
            "specs": s("extended_specifications"), "comparisons": s("factor_comparisons"),
            "holdout_changes": s("holdout_conclusion_changes"), "frozen_meets": frozen_meets}


def ovb_headline(L: Ledger) -> str:
    """Section heading computed from the results: it says "changes" or "does not change" from the counts in the ledger."""
    f = _ovb_facts(L)
    n = lambda name: L.num(f"ovb:summary/{name}")  # noqa: E731
    if f["flips"] == 0 and f["sig"] == 0:
        coefficients = "Adding foreign policy rates changes neither the sign nor the 5% significance of any of the six factors"
    else:
        coefficients = (f"Adding foreign policy rates changes the sign in {n('sign_flips')} and the 5% significance in "
                        f"{n('significance_changes')} of {n('factor_comparisons')} factor coefficients "
                        f"(six factors in {n('extended_specifications')} extended specifications); "
                        f"{n('sign_flips_of_frozen_significant')} of the sign changes concern the "
                        f"{n('frozen_significant_factors')} factor(s) significant at 5% in the frozen model")
    controls = (f"the added rates are significant after Holm in {n('controls_significant_after_holm')} of "
                f"{n('extended_specifications')} specifications")
    if f["holdout_changes"] == 0:
        holdout = "the holdout conclusion against Always Hold is the same in every extended specification"
    else:
        state = ("no longer meets the pre-specified criterion (RMSE ratio below 1), which the frozen model meets" if f["frozen_meets"]
                 else "meets the pre-specified criterion (RMSE ratio below 1), which the frozen model does not meet")
        holdout = (f"on the holdout, in {n('holdout_conclusion_changes')} of {n('extended_specifications')} specifications "
                   f"the extended model {state}")
    return f"{coefficients}; {controls}; {holdout}."


def ovb_home_sentence(L: Ledger) -> str:
    if not OVB_PATH.is_file():
        return ""
    return (f'<p id="ovb-risk">Omitted-variable check (exploratory, after the holdout was seen): {ovb_headline(L)} '
            '<a href="evidence.html#ev-ovb">Details</a></p>')


def ovb_section(L: Ledger) -> str:
    if not OVB_PATH.is_file():
        return '<h2 id="ev-ovb">Omitted-variable check</h2><p>Not run: model/extensions/ovb_check.json is missing (python run.py ovb).</p>'
    base = "ovb:specifications"
    label = json.loads(OVB_PATH.read_text(encoding="utf-8"))["label"]
    head = "".join(f"<th>{esc(name)}</th>" for _, name in OVB_SPECS)
    coef_rows = "".join(
        f"<tr><td>{esc(name)}</td>" + "".join(
            f"<td>{L.num(f'{base}/{spec}/coefficients/{key}/estimate', 3, signed=True)} "
            f"(p {_ovb_p(L, f'{base}/{spec}/coefficients/{key}/p_value')})</td>" for spec, _ in OVB_SPECS) + "</tr>"
        for key, name in OVB_FACTORS)
    control_rows = "".join(
        f"<tr><td>{esc(name)}</td><td>" + "; ".join(
            f"{esc(OVB_CONTROLS[c])} {L.num(f'{base}/{spec}/coefficients/{c}/estimate', 3, signed=True)}"
            for c in OVB_CONTROLS if f"{base}/{spec}/coefficients/{c}/estimate" in L.values) + "</td>"
        f"<td>{L.num(f'{base}/{spec}/wald_hc0/statistic', 2)} ({L.num(f'{base}/{spec}/wald_hc0/df')})</td>"
        f"<td>{_ovb_p(L, f'{base}/{spec}/wald_hc0/p_value_holm')}</td><td>{L.num(f'{base}/{spec}/lr/statistic', 2)}</td>"
        f"<td>{_ovb_p(L, f'{base}/{spec}/lr/p_value')}</td></tr>"
        for spec, name in OVB_SPECS[1:])
    vif_rows = "".join(f"<tr><td>{esc(name)}</td><td>{L.num(f'{base}/plus_all_three/vif/{key}', 2)}</td></tr>"
                       for key, name in [*OVB_FACTORS, *OVB_CONTROLS.items()])

    def dm(spec: str, name: str) -> str:
        key = f"{base}/{spec}/holdout/{name}"
        if f"{key}/statistic" not in L.values:
            return "—"
        return f"{L.num(f'{key}/statistic', 2, signed=True)} (p {_ovb_p(L, f'{key}/p_value')})"
    holdout_rows = "".join(
        f"<tr><td>{esc(name)}</td><td>{L.num(f'{base}/{spec}/holdout/rmse_ratio_to_always_hold', 3)}</td>"
        f"<td>{L.num(f'{base}/{spec}/holdout/rps', 3)}</td><td>{dm(spec, 'dm_squared_error_vs_frozen')}</td>"
        f"<td>{dm(spec, 'dm_rps_vs_frozen')}</td></tr>" for spec, name in OVB_SPECS)
    ols = "ovb:ols_cross_check"
    ols_rows = "".join(
        f"<tr><td>{esc(name)}</td>"
        f"<td>{L.num(f'{ols}/six_factors/coefficients/{key}/estimate', 3, signed=True)} (p {_ovb_p(L, f'{ols}/six_factors/coefficients/{key}/p_value')})</td>"
        f"<td>{'yes' if L.raw(f'{ols}/six_factors/same_sign_as_ordered_logit/{key}') == '1' else 'no'}</td>"
        f"<td>{L.num(f'{ols}/six_factors_plus_all_three/coefficients/{key}/estimate', 3, signed=True)} (p {_ovb_p(L, f'{ols}/six_factors_plus_all_three/coefficients/{key}/p_value')})</td>"
        f"<td>{'yes' if L.raw(f'{ols}/six_factors_plus_all_three/same_sign_as_ordered_logit/{key}') == '1' else 'no'}</td></tr>"
        for key, name in OVB_FACTORS)
    ratios = [(name, float(L.raw(f"{base}/{spec}/holdout/rmse_ratio_to_always_hold")),
               PALETTE["blue"] if spec == "frozen" else PALETTE["orange"]) for spec, name in OVB_SPECS]
    frozen_ratio = ratios[0][1]
    above = sum(r >= 1 for _, r, _ in ratios[1:])
    lower = sum(r < frozen_ratio for _, r, _ in ratios[1:])
    chart_title = (f"Holdout RMSE ratio to Always Hold: {above} of {len(ratios) - 1} extended models are at 1 or above, "
                   f"{lower} of {len(ratios) - 1} are below the frozen model (lower is better)")
    chart = svg_bars(chart_title, "Bars: holdout RMSE ratio to Always Hold for the frozen model and each extended model.", ratios, height=230)
    return f"""<h2 id="ev-ovb">Omitted-variable check</h2><div class="box warn">{esc(label)}</div>
<p class="box info" id="ovb-headline">{ovb_headline(L)}</p>
<p>Controls: the Bank of Russia key rate, the China policy rate (BIS; LPR 1Y / benchmark lending rate) and the ECB deposit facility
rate, each as the calendar-day mean of the month in percent, aligned like the six factors to decision month minus
{L.num('ovb:sample/release_lag_months')}. Same {L.num('ovb:sample/estimation_n')} estimation and {L.num('ovb:sample/holdout_n')}
holdout decisions as the frozen model; the frozen fit reproduces the artifact coefficients (largest difference
{L.num('ovb:frozen_reproduction/max_abs_coefficient_difference')}).</p>
<h3>Six coefficients with each control (estimate, HC0 p-value)</h3>
<div class="scroll"><table id="ovb-coefficients"><thead><tr><th>Factor</th>{head}</tr></thead><tbody>{coef_rows}</tbody></table></div>
<h3>Are the added rates significant?</h3>
<div class="scroll"><table id="ovb-controls"><thead><tr><th>Specification</th><th>Control estimates</th><th>HC0 Wald (df)</th><th>Holm p</th><th>LR</th><th>LR p</th></tr></thead><tbody>{control_rows}</tbody></table></div>
<p class="caption">Holm adjustment over the four Wald tests. The LR test is classical (not robust).</p>
<h3>VIF with all three controls</h3>
<div class="scroll"><table id="ovb-vif"><thead><tr><th>Regressor</th><th>VIF</th></tr></thead><tbody>{vif_rows}</tbody></table></div>
<h3>Holdout</h3>{chart}
<div class="scroll"><table id="ovb-holdout"><thead><tr><th>Specification</th><th>RMSE ratio to Always Hold</th><th>RPS</th><th>DM squared error vs frozen</th><th>DM RPS vs frozen</th></tr></thead><tbody>{holdout_rows}</tbody></table></div>
<p class="caption">DM = Harvey–Leybourne–Newbold-corrected Diebold–Mariano test of the extended model against the frozen model; a positive statistic means a higher loss for the extended model.</p>
<h3>Cross-check: change of the base rate in percentage points (OLS, HC1)</h3>
<div class="scroll"><table id="ovb-ols"><thead><tr><th>Factor</th><th>OLS, six factors</th><th>Same sign as ordered logit</th><th>OLS with all three controls</th><th>Same sign as ordered logit</th></tr></thead><tbody>{ols_rows}</tbody></table></div>
<p class="caption">Same {L.num('ovb:ols_cross_check/six_factors/n')} estimation decisions. Signs agree with the ordered logit for {L.num('ovb:summary/ols_same_signs_six_factors')} of {len(OVB_FACTORS)} factors
without controls and {L.num('ovb:summary/ols_same_signs_with_controls')} of {len(OVB_FACTORS)} with them. None of the robustness checks RB01–RB09 uses this dependent variable.</p>"""


DRIVERS_PATH = ROOT / "config" / "nbk_statement_drivers.json"
CLASS_METRICS_PATH = ROOT / "model" / "extensions" / "class_metrics.json"
CLASS_FORECASTERS = [("frozen_model", "Frozen model"), ("class_frequencies", "Class frequencies"), ("always_hold", "Always Hold")]
STATUS_TEXT = {"in_model": "in model", "not_modelled": "not modelled — a limit"}


def related_work_section() -> str:
    path = ROOT / "docs" / "related_work.md"
    if not path.is_file():
        return ""
    body = md_to_html(path.read_text(encoding="utf-8").split("\n", 1)[1])  # the file's own title becomes the h2 below
    return f'<h2 id="related-work">Related work</h2>{body}'


def drivers_section(L: Ledger) -> str:
    """D53: factors named in the NBK statement of September 2026 against the frozen model; control results from the OVB ledger."""
    if not DRIVERS_PATH.is_file():
        return ""
    config = json.loads(DRIVERS_PATH.read_text(encoding="utf-8"))
    base = "ovb:specifications"
    rows = []
    for row in config["rows"]:
        said = esc(row["statement"]) + (f" “{esc(row['quote'])}”" if row["quote"] else "")
        if row["status"] == "control" and f"{base}/plus_{row['control']}/wald_hc0/p_value_holm" in L.values:
            spec = f"{base}/plus_{row['control']}"
            status = (f"tested as control: added alone, Holm p {_ovb_p(L, f'{spec}/wald_hc0/p_value_holm')}; holdout RMSE ratio "
                      f"{L.num(f'{spec}/holdout/rmse_ratio_to_always_hold', 3)} (frozen model {L.num(f'{base}/frozen/holdout/rmse_ratio_to_always_hold', 3)})")
        elif row["status"] == "control":
            status = "tested as control: results file missing (python run.py ovb)"
        else:
            status = STATUS_TEXT[row["status"]]
        rows.append(f"<tr><td>{esc(row['factor'])}</td><td>{said}</td><td>{esc(row['in_model'])}</td>"
                    f"<td>{'yes' if row['control'] else 'no'}</td><td>{status}</td></tr>")
    source = config["source"]
    return (f'<h2 id="nbk-drivers">NBK-stated drivers vs our model</h2><p>Factors named in the NBK statement on the base rate of '
            f'September 2026 (<a href="{esc(source["url"])}">statement on the BIS website</a>, read on {esc(source["retrieved"])}), which '
            f'concludes that “{esc(config["overall_quote"])}”, compared with the frozen model. China is not mentioned in the statement; it '
            "is listed because it was tested as a control. The table compares lists of factors; it makes no causal claim.</p>"
            '<div class="scroll"><table id="drivers-table"><thead><tr><th>Factor</th><th>What the NBK statement says</th><th>In our model</th>'
            f'<th>Tested as control (D50)</th><th>Status</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            '<p class="caption">Control results come from the exploratory omitted-variable check (Evidence page): Holm-adjusted HC0 Wald '
            "test of the added rate and the holdout RMSE ratio to Always Hold with that rate added.</p>")


def class_metrics_headline(L: Ledger) -> str:
    """Computed from the ledger: two branches (the frozen model picks no cut or hike by argmax, or some)."""
    k = "classm:summary"
    correct = int(float(L.raw(f"{k}/frozen_correct_non_hold")))
    cp = f"Merton measure {L.num('classm:forecasters/frozen_model/merton_cp', 3, signed=True)} against {L.num('classm:forecasters/always_hold/merton_cp', 3)} for Always Hold"
    if correct == 0:
        return (f"By argmax the frozen model, like Always Hold, picks none of the {L.num(f'{k}/non_hold_decisions')} cuts and hikes "
                f"in the holdout ({cp}).")
    return (f"By argmax the frozen model picks {L.num(f'{k}/frozen_correct_non_hold')} of the {L.num(f'{k}/non_hold_decisions')} cuts and "
            f"hikes in the holdout correctly; Always Hold picks none ({cp}).")


def class_metrics_section(L: Ledger) -> str:
    if not CLASS_METRICS_PATH.is_file():
        return '<h2 id="ev-classes">Per-class holdout metrics</h2><p>Not run: model/extensions/class_metrics.json is missing (python run.py class-metrics).</p>'
    result = json.loads(CLASS_METRICS_PATH.read_text(encoding="utf-8"))
    classes = result["class_order"]
    head = "".join(f"<th>{esc(c)}: n / mean P(realised) / recall</th>" for c in classes)
    rows = []
    for key, name in CLASS_FORECASTERS:
        base = f"classm:forecasters/{key}"
        cells = []
        for c in classes:
            n = L.num(f"{base}/classes/{c}/n")
            cells.append(f"<td>{n} / {L.num(f'{base}/classes/{c}/mean_probability_of_realised_class', 3)} / {L.num(f'{base}/classes/{c}/recall', 3)}</td>"
                         if f"{base}/classes/{c}/recall" in L.values else f"<td>{n} / — / —</td>")
        rows.append(f"<tr><td>{esc(name)}</td>{''.join(cells)}<td>{L.num(f'{base}/mean_class_recall', 3)}</td>"
                    f"<td>{L.num(f'{base}/merton_cp', 3, signed=True)}</td></tr>")
    return (f'<h2 id="ev-classes">Per-class holdout metrics</h2><div class="box warn">{esc(result["label"])}</div>'
            f'<p class="box info" id="classes-headline">{class_metrics_headline(L)}</p>'
            + si.recall_chart(L, CLASS_FORECASTERS, classes) +
            f'<div class="scroll"><table id="classes-table"><thead><tr><th>Forecaster</th>{head}<th>Mean class recall</th><th>Merton CP</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="caption">Same {L.num("classm:holdout/n")} holdout decisions as the frozen model. Recall: share of the decisions of a '
            "class whose highest-probability forecast is that class. Mean class recall: average recall over the classes that occur in "
            "the holdout. Merton CP = (sum of those recalls − 1) / (number of those classes − 1), as in Kim, Mizen and Thanaset (2006): "
            "0 for a forecast that always names one class, 1 for a perfect one. Definitions: Methods and limits.</p>")


def evidence_page(L: Ledger, artifact: dict) -> str:
    d = artifact["dashboard"]
    ev, full, stress = d["evidence"], d["full_results"], d["stress"]

    def T(path: str, tbl: dict) -> str:
        return sd.render_table(L, f"dashboard:{path}", tbl)

    robustness_caption = (
        "Ratios in different rows use different holdouts and are not comparable with each other. The differenced non-stationary-factor "
        "check first-differences household and corporate 12-month log growth and inflation; other factors retain their main-model "
        f"transformations. Total specifications run: {ev['robustness_total']}. Checks marked not comparable are left out of the count "
        f"of checks with an RMSE ratio below 1 ({ev['noncomparable_reason']}).")
    full_parts = "".join(
        f"<h4>{esc(title)}</h4>" + T(f"full_results/{key}", full[key])
        for title, key in (("Robustness coefficients by specification", "coefficient_detail"), ("Main-model coefficients", "coefficients"),
                           ("Robust (HC0) covariance", "covariance"), ("Expanding-window coefficients", "expanding"),
                           ("All unit-root checks", "unit_roots"), ("Structural-break checks", "structural_breaks"),
                           ("Economic size from artifact", "economic_size")))
    designs = stress["designs"]
    buttons = "".join(f'<button type="button" class="design-tab" data-design="{esc(x["key"])}" aria-pressed="{"true" if i == 0 else "false"}">{esc(x["label"])}</button>'
                      for i, x in enumerate(designs))
    panels = "".join(f'<div class="design-panel" data-design="{esc(x["key"])}"><h4>{esc(x["label"])}</h4><p class="caption">{esc(x["caption"])}</p>'
                     + T(f"stress/designs/{i}/table", x["table"]) + "</div>" for i, x in enumerate(designs))
    power = (T("evidence/power", ev["power"]) + f'<p class="caption">At this sample size (N = {esc(ev["power_n"])}), failure to reject a zero slope is not evidence that the factor has no effect.</p>'
             if ev["power"] else "<p>Power table: not available.</p>")
    ratio = float(L.raw("dashboard:evidence/ratio"))
    low, high = float(L.raw("n:rmse_ratio_ci_low")), float(L.raw("n:rmse_ratio_ci_high"))
    criterion = "Meets the pre-specified criterion" if ratio < 1 else "Does not meet the pre-specified criterion"
    distinct = ("separated from Always Hold by both the bootstrap interval and the Diebold–Mariano test"
                if not (low <= 1 <= high) and float(L.raw("n:dm_squared_error_p")) < 0.05 else "not distinguishable from Always Hold")
    return f"""<h1>Evidence</h1><p>Holdout comparison, falsification, diagnostics, robustness, stress tests and history of the model. The numbers
come from the <code>dashboard</code> block of the artifact; the model is not re-estimated here.</p>
<div class="box info" id="ev-summary">{esc(ev['summary'])}</div><p>{esc(ev['inference'])}</p><p>{esc(ev['version_change'])}</p>
<h2 id="ev-holdout">Holdout comparison</h2>{T('evidence/holdout', ev['holdout'])}{si.holdout_panel(L)}
<p class="caption">RPS = ranked probability score (lower is better), exploratory and supplementary; the pre-specified verdict is the RMSE ratio.</p>
<p class="caption">Always Hold assigns probability zero to Increase and Decrease, so the log score cannot be computed on a holdout that contains them.</p>
<p class="caption" id="ev-criterion">{criterion} (RMSE ratio {L.num('dashboard:evidence/ratio', 3)}); {distinct}.</p>
<p class="caption">{esc(ev['verdict_rule'])}</p><p>{esc(ev['rps_sentence'])}</p>
<h2 id="ev-effects">Factor effects</h2>{si.factor_effects(L, d)}{si.ovb_toggle(L, OVB_SPECS)}
<h2 id="ev-falsification">Falsification</h2>{T('evidence/falsification', ev['falsification'])}
<h2 id="ev-diagnostics">Diagnostics</h2>{T('evidence/diagnostics', ev['diagnostics'])}
<p class="caption" id="ev-na">Tests that do not apply to the ordinal model</p>{T('evidence/diagnostics_na', ev['diagnostics_na'])}
<h2 id="ev-robustness">Robustness specifications</h2>{T('evidence/robustness', ev['robustness'])}<p class="caption">{esc(robustness_caption)}</p>
<details id="ev-full"><summary>Full results stored in artifact</summary>{full_parts}</details>
{ovb_section(L)}
{class_metrics_section(L)}
<h2 id="ev-power">Power: minimum detectable effects</h2>{power}
<h2 id="ev-limitations">Limitations</h2>{''.join(f'<p>{esc(s)}</p>' for s in ev['limitations'])}
<p class="caption">Generated from config/release_lag.json, docs/facts_to_fill.csv and the raw files by <code>python run.py facts</code>.</p>
<h2 id="ev-stress">Stress tests (exploratory)</h2><div class="box warn">{esc(stress['label'])}</div>
<ul>{''.join(f'<li>{esc(s)}</li>' for s in stress['sentences'])}</ul>
<div id="ev-designs"><p class="m-label">Evaluation design</p><div class="design-tabs" role="group" aria-label="Evaluation design">{buttons}</div>{panels}
<p class="caption">RPS = ranked probability score of the three-class forecast (0 perfect, 0.5 = Always Hold on a cut or hike). RPS skill = 1 − RPS / RPS(Always Hold). DM = Harvey–Leybourne–Newbold-corrected Diebold–Mariano test against Always Hold. Ridge penalties are chosen at each forecast origin from earlier decisions only.</p></div>
<h3 id="ev-forecasts">Next-meeting probabilities under each specification</h3>{T('stress/forecasts', stress['forecasts'])}
<p class="caption">Disagreement between rows is model uncertainty that the single headline band does not show. The policy-rule rows use the NBK's own previous decision and the ex-post real rate.</p>
<details id="ev-anomalies"><summary>Raw-data anomaly screen ({len(stress['anomalies']['rows'])} flagged months)</summary>{T('stress/anomalies', stress['anomalies'])}
<p class="caption">Modified z-score of monthly changes (log change for levels, first difference for rates); flag at |z| ≥ {esc(stress['z_threshold'])}. A flag means: re-check this value against the publisher. Nothing is changed.</p></details>
{sd.svg_history(L, d, PALETTE)}
<script src="assets/app.js"></script>"""


def methods_page(L: Ledger, artifact: dict) -> str:
    from src import model_card

    decision, d = artifact["decision"], artifact["dashboard"]
    links = site_links()
    # F4 (D56): the limits as grouped cards (caution / note) with an icon and a word, plus the look-ahead warning of the home page.
    limits = si.limit_cards([(tr(i["title"]), esc(tr(i["text"]))) for i in model_card.limits()]
                            + [("Look-ahead in the factor dates", look_ahead_box(L, d["model"], d["look_ahead_sentence"]))])
    target = re.search(r"\d{4}-\d{2}-\d{2}", artifact["reality_check"]["target"])
    stages = [  # F2 (D56): the existing sentences of the site for each stage, each with a number from the ledger
        ("data", "Data", "Files to download (CSV, as in the repository) are on the <a href=\"data.html\">Data</a> page. Source fields come "
         f"from docs/facts_to_fill.csv via <code>python run.py facts</code>; usable decisions: {L.num('n:n_usable')}."),
        ("model", "Model", f"Ordered logit on {len(d['model']['features'])} factors, frozen specification; holdout = the last "
         f"{L.num('n:n_holdout')} of {L.num('n:n_usable')} usable decisions."),
        ("ledger", "Evidence ledger", "An underlined number opens its row in the <a href=\"data/evidence_ledger.csv\">evidence ledger</a>, for example the "
         f"holdout RMSE ratio {L.num('n:rmse_ratio', 3)}."),
        ("log", "Forecast log", "Entries are only ever appended; the GitHub commit is the external timestamp. Logged P(cut) for the next "
         f"decision: {L.num(f'forecast_log:{next_log_index()}:p_decrease')} (<a href=\"forecasts.html\">Forecast log</a>)."),
        ("reality", "Reality Check", f"Expected rate after the decision of {esc(target.group(0) if target else 'the next meeting')}: "
         f"{L.num('reality_check:expected_rate', 2)}%, 80% range {L.num('reality_check:interval_80/0', 2)}–"
         f"{L.num('reality_check:interval_80/1', 2)}%; Always Hold benchmark: {L.num('reality_check:benchmark_always_hold', 2)}%."),
    ]
    render = (f'<p>Address of the Render app: <a href="{esc(links["render_url"])}">{esc(links["render_url"])}</a>.</p>'
              if links["render_url"].startswith("https://") else
              f'<p>The address of the Render app is not recorded in the repository ({esc(links["render_url"])}; see TODO_HUMAN.md). The app '
              "runs locally: <code>python run.py app</code> (address http://localhost:8503).</p>")
    static = ("<ul><li><strong>Tabs.</strong> The four Render tabs (Overview, Drivers and scenario, Evidence, Data and provenance) are spread over the seven steps on the home page and over the Evidence and Data pages.</li>"
              "<li><strong>NBK calendar check.</strong> Each time it opens, Render queries the calendar source and shows "
              "“CACHED DATA” if the source does not answer within 2 s. The static page contacts no external address; the round dates "
              "come from config/forecast_rounds.json and are chosen in the browser from today's date.</li>"
              "<li><strong>Render time.</strong> The line “Cached dashboard render time” belongs to the Streamlit server; a static "
              "page has none.</li><li><strong>Table sorting.</strong> Streamlit tables sort when you click a column header; here "
              "the forecast-log tables can be sorted and filtered (D56); the other tables are static, in the same row order.</li><li><strong>Scenario slider.</strong> It is recomputed in the browser with the same "
              "formulas (ordered logit and the delta method) as src/app.py; a test checks the match to 1e-6.</li></ul>")
    units = "".join(f"<li>{esc(row[0])}: {esc(row[2])}</li>" for row in aligned_latest(d)["rows"])
    return (f"<h1>Methods and limits</h1><p>Model: ordered logit on {len(d['model']['features'])} factors, frozen specification; holdout = the last "
            f"{L.num('n:n_holdout')} of {L.num('n:n_usable')} usable decisions. {esc(L.raw('n:verdict_inference_sentence'))}</p>"
            f"<p>{esc(L.raw('n:rps_supplementary_sentence'))}</p>"
            + si.pipeline(stages, sm.pipeline_ring(L, stages)) +
            f'<h2 id="statuses">Statuses awaiting a person</h2><ul><li>Decision: {esc(tr(decision["decision_status"]))}.</li>'
            f'<li>Losses: {esc(tr(decision["loss_status"]))}. Until they are confirmed, the home page labels p* “with equal losses” '
            "and shows a loss-ratio slider next to it.</li>"
            f'<li>Round dates: the calendar is {"marked as verified" if d["rounds"]["verified"] else "not marked as verified"} '
            f'(source: {esc(d["rounds"]["source"])}). If fewer than two future dates are known, the second round card shows '
            "“DATE NOT CONFIRMED” with the same probabilities.</li></ul><h3>Units of the model factors</h3><ul>" + units + "</ul>"
            f'<h2 id="render-app">Interactive version (Render)</h2>{render}'
            f'<h2 id="static-limits">What the static page does differently</h2>{static}'
            + related_work_section() + drivers_section(L)
            + "<h2 id=\"class-metric-definitions\">Per-class holdout metrics: definitions</h2><p>Exploratory and supplementary "
              "(Evidence page). For each class k: n<sub>k</sub> realised decisions; the mean probability assigned to the realised "
              "class; recall, the share of the decisions of class k whose highest-probability forecast is k. Mean class recall "
              "averages the recalls over the classes with n<sub>k</sub> &gt; 0; Merton CP = (sum of those recalls − 1) / (J − 1) "
              "for the J classes that occur (Kim, Mizen and Thanaset 2006). Always Hold has recall 0 for cuts and hikes and CP 0 by "
              "construction. The pre-specified verdict (RMSE ratio) does not change.</p>"
            + f'<h2 id="limits">Limits</h2>{limits}'
            + md_to_html((ROOT / "docs" / "decision_memo.md").read_text(encoding="utf-8")))


def run_page() -> str:
    return """<h1>Run it yourself</h1><p>Everything runs offline from the committed data on Windows and Linux (Python 3.13).</p>
<pre><code>git clone https://github.com/lmamraimovasixseven/monetarot.git
cd monetarot
python -m pip install -r requirements-dev.txt
python run.py update      # data → checks → model → forecasts → ledger → site/
python run.py acceptance  # acceptance checks
python run.py trace n:rmse_ratio</code></pre>
<p>The same as one make command: <code>make update</code> (needs make; on Windows run the python commands above).</p>"""


def sources_page() -> str:
    with (ROOT / "docs" / "facts_to_fill.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    body = "".join(f"<tr><td>{esc(r['series_file'])}</td><td>{esc(tr(r['publisher']))}</td><td>{esc(r['url_or_api_query'])}</td>"
                   f"<td>{esc(r['publication_date'])}</td><td>{esc(r['retrieval_date'])}</td></tr>" for r in rows)
    config = json.loads((ROOT / "config" / "external_sources.json").read_text(encoding="utf-8"))
    external = [*config["series"].values(), *config.get("context", {}).values()]  # D59: plus the partner trade shares
    ext = "".join(f"<tr><td>{esc(v['file'])}</td><td>{esc(tr(v['publisher']))}</td><td>{esc(tr(v['url']))}</td><td>{esc(v['release'])}</td>"
                  f"<td>{esc(v['retrieved'])}</td></tr>" for v in external)
    head = "<thead><tr><th>File</th><th>Publisher</th><th>URL</th><th>Published</th><th>Retrieved</th></tr></thead>"
    return (f"<h1>Sources</h1><div class=\"scroll\"><table>{head}<tbody>{body}</tbody></table></div><h2>Corridor sources</h2>"
            f"<div class=\"scroll\"><table>{head}<tbody>{ext}</tbody></table></div>" + md_to_html((ROOT / "docs" / "DATA.md").read_text(encoding="utf-8")))


def team_page() -> str:
    return "<h1>Team</h1>" + md_to_html((ROOT / "docs" / "contributions.md").read_text(encoding="utf-8"))


def download_note(path: str) -> str:
    """D92: what a downloadable file holds, next to its link."""
    return {"data/processed/nbk_decisions_clean.csv": "cleaned NBK decisions used by the model and the app",
            "data/processed/model_panel.csv": "cleaned factor panel used by the model and the app",
            "ledger/evidence_ledger.csv": "values on the site with their source, script and artifact field",
            "ledger/forecast_ledger.csv": "forecasts of the series with cutoff, month, method and range",
            "docs/forecast_log.csv": "append-only log of forecasts made before NBK decisions"}.get(
                path, "source series as supplied, never edited")


def data_page(L: Ledger, artifact: dict) -> str:
    dashboard = artifact["dashboard"]
    d = dashboard["provenance"]
    links = "".join(f'<li><a href="data/{Path(p).name}" download>{esc(p)}</a>: {esc(download_note(p))}</li>' for p in DOWNLOADS if (ROOT / p).is_file())
    return (f"<h1>Data</h1><p>Files to download (CSV, as in the repository):</p><ul>{links}</ul>"
            '<h2 id="data-provenance">Data and provenance</h2>'
            + sd.render_table(L, "dashboard:provenance/series", d["series"])
            + '<p class="caption">Source fields come from docs/facts_to_fill.csv via <code>python run.py facts</code>. Release lag = days '
            "from the end of the reference month to publication. Source titles, navigation paths and column headers are published in "
            "Russian and are shown here in English translation; the original wording is in docs/facts_to_fill.csv.</p>"
            + sd.render_table(L, "dashboard:provenance/values", d["values"], element_id="data-values")
            + sd.render_table(L, "dashboard:provenance/latest", aligned_latest(dashboard), element_id="data-latest")
            + '<p class="caption">Where the stored model-input unit gives the underlying source units as unknown but '
            "docs/facts_to_fill.csv records the unit of the raw series, the recorded unit is shown (D43).</p>")


def patterns_page(L: Ledger, artifact: dict) -> str:
    block = artifact["patterns"]
    rows = "".join(f"<tr><td>{esc(k)}</td><td>{L.num(f'patterns:seasonality/{k}/F', 2)}</td><td>{L.num(f'patterns:seasonality/{k}/p_permutation', 3)}</td>"
                   f"<td>{L.num(f'patterns:seasonality/{k}/p_first_half', 3)}</td><td>{L.num(f'patterns:seasonality/{k}/p_second_half', 3)}</td>"
                   f"<td>{esc(tr(v['verdict']))}</td></tr>" for k, v in block["seasonality"].items())
    episodes = "".join(f"<tr><td>{esc(e['series_file'])}</td><td>{esc(e['start'])}–{esc(e['end'])}</td><td>{esc(e['type'])}</td>"
                       f"<td>{esc(e['calendar_type'] or '—')}</td><td>{esc(tr(e['reason']))}</td><td class=\"nowrap\">{esc(e['known_at'])}</td></tr>"
                       for e in block["episodes"])
    return (f"<h1>Patterns</h1><p>Transformation: {esc(tr(block['transform']))}. The answer “no” is possible and does occur.</p>"
            f"<div class=\"scroll\"><table><thead><tr><th>Series</th><th>F</th><th>p (permutations)</th><th>p (first half)</th><th>p (second half)</th><th>Seasonality</th></tr></thead><tbody>{rows}</tbody></table></div>"
            + md_to_html((ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
            + f"<h2>Outliers (flagged, not removed)</h2><div class=\"scroll\"><table><thead><tr><th>Series</th><th>Period</th><th>Type (automatic)</th><th>Type (calendar)</th><th>Reason</th><th class=\"nowrap\">Known from</th></tr></thead><tbody>{episodes}</tbody></table></div>")


def corridor_page(L: Ledger, artifact: dict) -> str:
    block = artifact["carry_corridor"]
    rates = block["partner_real_rates"]
    labels = {key: tr(label) for key, label in block.get("partner_labels", {}).items()}
    differentials = block.get("real_differentials", {})
    partners = "; ".join(
        f"{esc(labels.get(k, k))}: {L.num(f'carry_corridor:partner_real_rates/{k}', 2)}% ({esc(tr(block['partner_notes'][k]))}"
        + (f"; real differential KZ − {esc(labels.get(k, k))} {L.num(f'carry_corridor:real_differentials/{k}', 2, signed=True)} pp"
           if differentials.get(k) is not None else "") + ")"
        if v is not None else f"{esc(labels.get(k, k))}: {esc(tr(block['partner_notes'][k]))}" for k, v in rates.items())
    credit = block["credit_constraint"]
    kz_real = float(block["kz_real_rate"])
    china_series = json.loads((ROOT / "config" / "external_sources.json").read_text(encoding="utf-8"))["series"]["cn_policy_rate"]
    china_caveat = (f'<p class="caption" id="china-rate">China\'s rate: {esc(tr(china_series["title"]))}. It is a lending benchmark, '
                    "not the return on a short-term deposit, so the real rate and the corridor for China rest on a lending rate (D47).</p>"
                    if rates.get("china") is not None else "")

    def partner(key: str) -> tuple[float, str]:
        value = rates.get(key)
        return (kz_real, " (illustrative value; no data)") if value is None else (float(value), f" (data: {tr(block['partner_notes'][key])})")

    (ru, ru_note), (cn, cn_note) = partner("russia"), partner("china")
    # Without a real rate for every partner the position verdict would rest on invented numbers: the page shows only the
    # corridor bounds of the user's assumptions (D42), and the bounds in the artifact stay UNKNOWN (D46).
    partner_data = "true" if all(v is not None for v in rates.values()) else "false"
    missing = ", ".join(labels.get(k, k) for k, v in rates.items() if v is None)
    fx = block["fx_regression"]
    if fx.get("status") == "ok":
        p = "carry_corridor:fx_regression"
        months = fx.get("differential_months", {})
        regression = (f"<p>Regression of the monthly change of 100·log USD/KZT (monthly mean of the official NBK rate) on the real "
                      f"differential {esc(tr(fx['differential']))}, months {esc(months.get('first', ''))}–{esc(months.get('last', ''))}: "
                      f"differential at t−1: coefficient {L.num(f'{p}/specifications/lag1/coef', 3, signed=True)} (HC1 s.e. "
                      f"{L.num(f'{p}/specifications/lag1/se', 3)}, p = {L.num(f'{p}/specifications/lag1/p', 3)}, R² = "
                      f"{L.num(f'{p}/specifications/lag1/r2', 3)}, n = {L.num(f'{p}/specifications/lag1/n')}); with t−1 and t−2: "
                      f"coefficient on t−1 {L.num(f'{p}/specifications/lag1_lag2/coef', 3, signed=True)} (p = "
                      f"{L.num(f'{p}/specifications/lag1_lag2/p', 3)}), VIF {L.num(f'{p}/vif/diff', 2)}. Verdict: {esc(tr(fx['verdict']))}. "
                      + ("The sign is positive: a higher differential is followed by a rise in USD/KZT (a weaker tenge), the "
                         "opposite of what carry-trade inflows would imply. "
                         if float(L.raw(f"{p}/specifications/lag1/coef")) > 0 else
                         "The sign is negative: a higher differential is followed by a fall in USD/KZT (a stronger tenge), as "
                         "carry-trade inflows would imply. ")
                      + "This is an in-sample association, not a causal estimate and not a forecast; omitted variables such as the "
                      "oil price, global risk appetite and the rouble can bias it.</p>"
                      f"<p>Benchmark: {esc(tr(block['benchmark']))}; mean absolute monthly change of 100·log USD/KZT "
                      f"{L.num(f'{p}/random_walk_mae_of_change', 3)}. {esc(tr(block['panel_note']))}</p>")
        # D47: the same regression on the differential to each partner separately.
        parts = []
        for key, item in fx.get("by_partner", {}).items():
            name = esc(labels.get(key, key))
            if item.get("status") == "ok":
                q = f"{p}/by_partner/{key}/specifications/lag1"
                parts.append(f"<li>KZ − {name}: coefficient on the differential at t−1 {L.num(f'{q}/coef', 3, signed=True)} "
                             f"(HC1 s.e. {L.num(f'{q}/se', 3)}, p = {L.num(f'{q}/p', 3)}, R² = {L.num(f'{q}/r2', 3)}, "
                             f"n = {L.num(f'{q}/n')}); {esc(tr(item['verdict']))}.</li>")
            else:
                parts.append(f"<li>KZ − {name}: {esc(tr(item['status']))}.</li>")
        if parts:
            regression += f'<p id="fx-by-partner">The same regression on the differential to each partner separately:</p><ul>{"".join(parts)}</ul>'
    else:
        regression = (f"<p>Regression of the USD/KZT change on the real differential: {esc(tr(fx['status']))}. "
                      f"Benchmark: {esc(tr(block['benchmark']))}. {esc(tr(block['panel_note']))}</p>")
    intro = (f"""<p>A scenario tool, not an exchange-rate forecast. Real rate = nominal rate − year-on-year inflation; a partner's monthly rate is the
average over the calendar days of the month. Now ({esc(block['month'])}): NBK rate {L.num('carry_corridor:nbk_rate', 2)}%,
inflation {L.num('carry_corridor:kz_inflation', 2)}%, real rate {L.num('carry_corridor:kz_real_rate', 2)}%. Partner real rates: {partners}.</p>{china_caveat}
<p id="corridor-bounds">Corridor bounds: {esc(tr(block['current']['status'])) if block['current']['status'] != 'ok' else
f"{L.num('carry_corridor:current/lower', 2)}–{L.num('carry_corridor:current/upper', 2)}% with the default risk premium and cap "
f"(upper bound set by {'the credit constraint' if block['current'].get('binding_upper') == 'credit' else 'the cap on the real differential'}); "
f"the NBK rate of {L.num('carry_corridor:nbk_rate', 2)}% is {esc(tr(block['current']['position']))}"}.</p>
<p>Credit constraint: slope of credit growth 6 months ahead on the real rate {L.num('carry_corridor:credit_constraint/slope', 3)} ({esc(tr(credit['note']))}).</p>""")
    partner_page = sp.available()
    extra_sliders = ecb_out = ""
    if partner_page:
        ctx = sp.context()["latest"]
        extra_sliders = (f'<label>Kazakhstan inflation, % (stored {L.num("carry_corridor:kz_inflation", 2)}% in {esc(block["month"])}): '
                         f'<output id="o-infl"></output><input id="c-infl" type="range" min="0" max="25" step="0.1" value="{float(block["kz_inflation"])!r}"></label>'
                         f'<label>ECB deposit rate, % (stored {L.num("partners:latest/ecb_deposit_rate/nominal", 2)}% on {esc(ctx["ecb_deposit_rate"]["date"])}; '
                         f'not part of the corridor definition): <output id="o-ecb"></output>'
                         f'<input id="c-ecb" type="range" min="-1" max="8" step="0.05" value="{float(ctx["ecb_deposit_rate"]["nominal"])!r}"></label>')
        ecb_out = (f'<p id="ecb-out" class="caption" aria-live="polite">NBK base rate minus ECB deposit rate, nominal, not part of the corridor '
                   f'definition: stored {L.num("partners:spreads/ecb_deposit_rate/nominal", 2, signed=True)} pp in '
                   f'{esc(sp.context()["spreads"]["ecb_deposit_rate"]["nominal_month"])}. With JavaScript this line follows the NBK rate and ECB sliders.</p>')
    identified = bool(credit["identified"])
    tool = f"""<h2 id="corridor-tool">Scenario tool</h2>
<p class="caption">What-if on stated assumptions, not a model estimate. {"The credit constraint is identified and can set the upper bound." if identified else "The credit constraint is not identified, so the upper bound is the cap only."}</p>
<form id="corridor" autocomplete="off" data-inflation="{float(block['kz_inflation'])!r}" data-credit="{json.dumps(credit['credit_zero_real_rate'])}" data-partner-data="{partner_data}" data-missing="{esc(missing)}">
<label>NBK rate, %: <output id="o-rate"></output><input id="c-rate" type="range" min="5" max="25" step="0.25" value="{float(block['nbk_rate'])!r}"></label>
<label>Russia real rate, %{esc(ru_note)}: <output id="o-ru"></output><input id="c-ru" type="range" min="-5" max="15" step="0.05" value="{ru!r}"></label>
<label>China real rate, %{esc(cn_note)}: <output id="o-cn"></output><input id="c-cn" type="range" min="-5" max="10" step="0.05" value="{cn!r}"></label>
{extra_sliders}<label>Risk premium, pp (your assumption): <output id="o-prem"></output><input id="c-prem" type="range" min="0" max="6" step="0.25" value="{block['defaults']['premium']!r}"></label>
<label>Cap on the real differential, pp (your assumption): <output id="o-cap"></output><input id="c-cap" type="range" min="1" max="12" step="0.25" value="{block['defaults']['cap']!r}"></label>
</form><p id="corridor-out" aria-live="polite"></p>{ecb_out}
<p class="caption">Default risk premium and cap: {esc(tr(block['defaults_status']))}.</p>"""
    history = f'<h2 id="corridor-history">The corridor over time</h2>{si.corridor_band(L, block, corridor_history())}'
    if not partner_page:  # partner files missing: the corridor page as before D59
        return (f"<h1>Policy-rate corridor and carry trade</h1>{intro}{regression}{history}{tool}"
                '<script src="assets/corridor.js"></script><script src="assets/app.js"></script>')
    from src import partner_context
    sources = json.loads((ROOT / "config" / "external_sources.json").read_text(encoding="utf-8"))
    hist = partner_context.history()
    ovb_label = json.loads(OVB_PATH.read_text(encoding="utf-8"))["label"]
    # D59: the page leads with the model check, then trade shares, rates, spreads, mechanism, corridor, model, events, limits.
    return ("<h1>Russia, China, ECB: partner rates and the corridor</h1>" + sp.finding(L, ovb_headline(L)) + "<!-- onpage -->"
            + sp.trade(L, sources) + sp.rates(L, hist, sources) + sp.spreads(L, hist)
            + sp.mechanism(L, block, intro, regression) + history + tool
            + sp.model(L, si.ovb_toggle(L, OVB_SPECS)) + sp.events(L)
            + sp.limits(L, block, tr(china_series["title"]), ovb_label, sources)
            + '<script src="assets/corridor.js"></script><script src="assets/app.js"></script><script src="assets/partners.js"></script>')


def table_filter(table_id: str, label: str) -> str:
    """E (D56): a text filter for a sortable table; hidden without JavaScript (the full table is shown)."""
    return (f'<div class="table-filter" hidden><label for="{table_id}-filter">{esc(label)}</label>'
            f'<input id="{table_id}-filter" type="search" data-filter="{table_id}" autocomplete="off"></div>')


def corridor_history() -> dict:
    from src import carry_corridor
    return carry_corridor.history()


FORECAST_CLASSES = ["Decrease", "Hold", "Increase"]  # order of p_decrease, p_hold, p_increase (src/forecast_log.py)


def forecast_outcomes() -> dict[tuple[str, str], str]:
    """E (D56): outcomes only from data/processed/forecast_scores.json (python run.py forecast-score); nothing else."""
    path = ROOT / "data" / "processed" / "forecast_scores.json"
    scored = json.loads(path.read_text(encoding="utf-8")).get("scored", []) if path.is_file() else []
    return {(s["target_decision_date"], s["logged_at_utc"]): s["actual"] for s in scored}


def next_log_index() -> int:
    """D68: the forecast-log row of the next decision (the latest row for the first pending round), else the latest row."""
    entry = latest_log_entry(pending_rounds()[0])
    if entry:
        return entry[0]
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        return len(list(csv.DictReader(handle))) - 1


def track_record(L: Ledger) -> str:
    """D68: every logged forecast with its outcome and RPS. Probabilities: docs/forecast_log.csv (ledger rows forecast_log:i);
    outcome and RPS: data/processed/forecast_scores.json (python run.py forecast-score). A decided row is historical."""
    path = ROOT / "data" / "processed" / "forecast_scores.json"
    scored = {(s["target_decision_date"], s["logged_at_utc"]): s
              for s in (json.loads(path.read_text(encoding="utf-8")).get("scored", []) if path.is_file() else [])}
    rows = []
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        for i, r in enumerate(csv.DictReader(handle)):
            s = scored.get((r["target_decision_date"], r["logged_at_utc"]))
            cells = (f"<td>{esc(s['actual'])}</td><td>{s['rps_model']:.3f}</td><td>{s['rps_always_hold']:.3f}</td>" if s else
                     "<td>pending</td><td>not scored yet</td><td>not scored yet</td>")
            rows.append(f"<tr{' data-historical' if s else ''}><td>{esc(plain_date(r['target_decision_date']))}</td>"
                        f"<td>{esc(r['logged_at_utc'])}</td>"
                        + "".join(f"<td>{L.num(f'forecast_log:{i}:p_{c.lower()}', 1, pct=True)}</td>" for c in FORECAST_CLASSES)
                        + cells + "</tr>")
    return ('<h2 id="track-record-log">Track record</h2><p>Every forecast logged before an NBK decision, with its outcome once '
            "the decision is in the data. RPS is the ranked probability score; lower is better. One outcome neither confirms "
            "nor refutes the model.</p>"
            '<div class="scroll"><table id="track-table"><thead><tr><th>Decision</th><th>Logged (UTC)</th><th>P(cut)</th>'
            "<th>P(hold)</th><th>P(hike)</th><th>Outcome</th><th>RPS</th><th>RPS of Always Hold</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table></div>"
            '<p class="caption">Outcomes and scores: data/processed/forecast_scores.json.</p>')


ANALYSIS_PATH = ROOT / "docs" / "reality_check_analysis.md"
ANALYSIS_TOKEN = r"\d{1,2} (?:" + "|".join(MONTH_NAMES) + r") \d{4}|\d+(?:\.\d+)?%?"


def authors_analysis(L: Ledger, artifact: dict) -> str:
    """D96: the authors' analysis of docs/reality_check_analysis.md, word for word. Its numbers and dates, in their order,
    must be the ones of the data files; otherwise the build stops. A number with a ledger row is linked to it; the others
    (the outcome, its distance from the expected rate, the two scores) are named with their file under the text (D89)."""
    text = re.sub(r"<!--.*?-->|^# [\w' ]+$", "", ANALYSIS_PATH.read_text(encoding="utf-8"), flags=re.S | re.M).strip()
    score = json.loads(SCORES_PATH.read_text(encoding="utf-8"))["reality_check_score"]
    rc = artifact["reality_check"]
    with LOG_PATH.open(encoding="utf-8", newline="") as handle:
        targets = [row["target_decision_date"] for row in csv.DictReader(handle)]
    target = rc["linked_forecast_log_row"]["target_decision_date"]
    following = min(t for t in targets if t > target)  # the next decision with a logged forecast

    def p(c: str) -> tuple[str, str]:
        return f"{100 * rc['probabilities'][c]:.1f}%", L.num(f"reality_check:probabilities/{c}", 1, pct=True)

    def rate(key: str, value: float) -> tuple[str, str]:
        return f"{value:.2f}%", L.num(f"reality_check:{key}", 2) + "%"

    def plain(value: str) -> tuple[str, str]:
        return value, value

    expected = [plain(plain_date(target)), plain(f"{score['actual_rate']:.2f}%"), p("Hold"), p("Decrease"), p("Increase"),
                plain("80%"), rate("interval_80/0", rc["interval_80"][0]), rate("interval_80/1", rc["interval_80"][1]),
                rate("expected_rate", rc["expected_rate"]), plain(f"{score['actual_rate'] - rc['expected_rate']:.2f}"),
                plain(f"{score['rps_always_hold']:.3f}"), plain(f"{score['rps_model']:.3f}"), p("Decrease"),
                plain(plain_date(following))]
    found = re.findall(ANALYSIS_TOKEN, text)
    if found != [shown for shown, _ in expected]:
        raise ValueError(f"{ANALYSIS_PATH.name}: numbers {found} differ from the data {[shown for shown, _ in expected]}")
    markup = iter(expected)
    body = re.sub(ANALYSIS_TOKEN, lambda m: next(markup)[1], esc(text))
    return ("<h3 id=\"authors-analysis\">Authors' analysis</h3>"
            f'<p id="authors-text">{body}</p><p class="caption">Numbers without an underline: '
            "data/processed/forecast_scores.json and docs/forecast_log.csv.</p>")


def reality_check_review(L: Ledger, artifact: dict) -> str:
    """D91: the post-mortem of the pre-registered Reality Check forecast (prereg/, artifact block reality_check), written
    from the frozen numbers (ledger rows reality_check:*) and the scores in data/processed/forecast_scores.json. The
    score comparison is in words only: the round scores have no ledger row (D89), the table above shows them as
    computed. Every sentence is chosen by a comparison of the data, none is typed for one outcome. Drafted by an AI
    assistant; prereg/prereg.md assigns the error analysis to a person, which the page says (TODO_HUMAN.md)."""
    rc = artifact["reality_check"]
    if not SCORES_PATH.is_file():
        return ""
    scores = json.loads(SCORES_PATH.read_text(encoding="utf-8"))
    score = scores.get("reality_check_score")
    row = rc["linked_forecast_log_row"]
    entry = next((s for s in scores.get("scored", []) if s["target_decision_date"] == row["target_decision_date"]
                  and s["logged_at_utc"] == row["logged_at_utc"]), None)
    if not score or entry is None:
        return ""
    actual, probs = score["actual_class"], rc["probabilities"]
    other = max((c for c in probs if c != actual), key=lambda c: probs[c])
    low, high = rc["interval_80"]

    def p(c: str) -> str:
        return L.num(f"reality_check:probabilities/{c}", 1, pct=True)

    def rate(key: str) -> str:
        return L.num(f"reality_check:{key}", 2) + "%"

    frozen = (f"<p><strong>Frozen forecast.</strong> Logged on {esc(plain_date(row['logged_at_utc'][:10]))}, before the "
              f"decision: cut {p('Decrease')}, hold {p('Hold')}, hike {p('Increase')}; expected score "
              f"{L.num('reality_check:linked_forecast_log_row/expected_score', 3)}. Expected rate after the decision "
              f"{rate('expected_rate')}, 80% range {L.num('reality_check:interval_80/0', 2)}–{rate('interval_80/1')}; Always Hold benchmark "
              f"{rate('benchmark_always_hold')}.</p>")
    if actual == "Hold":
        outcome = (f"<p><strong>Outcome.</strong> The NBK held the rate, so the rate after the decision equals the Always "
                   f"Hold benchmark, {rate('benchmark_always_hold')}.</p>")
    else:
        outcome = (f"<p><strong>Outcome.</strong> The NBK {CLASS_PAST[actual]}; the rate after the decision is in "
                   "data/processed/forecast_scores.json.</p>")
    reading = []
    predicted = max(probs, key=lambda c: probs[c])
    if predicted == actual:
        reading.append(f"The most probable class, {EN_CLASS[actual]}, happened.")
    else:
        reading.append(f"The most probable class was {EN_CLASS[predicted]}; {EN_CLASS[actual]} happened.")
    if score["inside_80"]:
        edge = (" at its upper end" if score["actual_rate"] == high else " at its lower end" if score["actual_rate"] == low
                else "")
        reading.append(f"The rate after the decision lies inside the 80% range{edge}.")
    else:
        reading.append("The rate after the decision lies outside the 80% range.")
    if score["actual_rate"] != rc["expected_rate"]:
        side = "below" if rc["expected_rate"] < score["actual_rate"] else "above"
        reading.append(f"The expected rate was {side} the rate after the decision.")
    worse = [name for name, model, bench in (
        ("the ranked probability score", score["rps_model"], score["rps_always_hold"]),
        ("the squared error of the expected score", entry["squared_error_model"], entry["squared_error_always_hold"]),
        *((f"the pinball loss at the {int(round(float(q) * 100))}% quantile", v, score["pinball_always_hold"][q])
          for q, v in score["pinball"].items())) if model > bench]
    if worse:
        listed = ", ".join(worse[:-1]) + (" and " if len(worse) > 1 else "") + worse[-1]
        reading.append(f"Where we were wrong: the forecast still put {p(other)} on {EN_CLASS[other]}. On this round Always "
                       f"Hold, which puts all its weight on a hold, scored lower than the model on {listed} (lower is "
                       "better); all scores are in data/processed/forecast_scores.json.")
    else:
        reading.append("On this round the model scored no worse than Always Hold on any of the scores in "
                       "data/processed/forecast_scores.json.")
    reading.append(f"The forecast used the data as of the NBK decision of {esc(plain_date(row['based_on_decision']))}; the "
                   "probabilities are not recomputed for later meetings.")
    reading.append("One outcome neither confirms nor refutes the model.")
    early = ("<p><strong>How we would notice early.</strong> Each forecast is logged before the decision and scored once "
             "the outcome is in the data; if Always Hold keeps scoring lower than the model round after round, the track "
             "record above shows it.</p>")
    note = ('<p class="caption">This factual summary was drafted by an AI assistant (Claude) from the frozen forecast '
            "and the scores. The preregistration leaves the error analysis to a person; this summary does not replace it.</p>")
    items = "".join(f"<li>{s}</li>" for s in reading)
    return (f'<section id="reality-check" data-historical><h2>Reality Check: the forecast for the NBK decision of '
            f"{esc(plain_date(row['target_decision_date']))}</h2>{frozen}{outcome}"
            f"<p><strong>Honest reading.</strong></p><ul>{items}</ul>{early}{note}{authors_analysis(L, artifact)}</section>")


def forecasts_page(L: Ledger, artifact: dict) -> str:
    rows = []
    outcomes = forecast_outcomes()
    with (ROOT / "docs" / "forecast_log.csv").open(encoding="utf-8", newline="") as handle:
        for i, r in enumerate(csv.DictReader(handle)):
            probs = [float(r[f"p_{c.lower()}"]) for c in FORECAST_CLASSES]
            predicted = FORECAST_CLASSES[probs.index(max(probs))]  # the rule of forecast_log.score: the most probable class
            outcome = outcomes.get((r["target_decision_date"], r["logged_at_utc"]))
            outcome_cell = (esc(outcome) if outcome else
                            f'<span class="countdown" data-target="{esc(r["target_decision_date"])}">pending (decision on '
                            f'{esc(plain_date(r["target_decision_date"]))})</span>')
            rows.append(f"<tr><td>{esc(r['logged_at_utc'])}</td><td>{esc(r['target_decision_date'])}</td><td>{predicted}</td><td>{outcome_cell}</td>"
                        f"<td>{L.num(f'forecast_log:{i}:p_decrease')}</td>"
                        f"<td>{L.num(f'forecast_log:{i}:p_hold')}</td><td>{L.num(f'forecast_log:{i}:p_increase')}</td><td>{L.num(f'forecast_log:{i}:expected_score')}</td>"
                        f"<td><code>{esc(r['artifact_sha256'][:12])}</code></td></tr>")
    desk = []
    with (ROOT / "ledger" / "forecast_ledger.csv").open(encoding="utf-8", newline="") as handle:
        for i, r in enumerate(csv.DictReader(handle)):
            desk.append(f"<tr><td>{esc(r['series'])}</td><td>{esc(r['cutoff'])}</td><td>{esc(r['target_month'])}</td><td>{esc(tr(r['method']))}</td>"
                        f"<td>{L.num(f'forecast_ledger:{i}:point', None)}</td><td>{L.num(f'forecast_ledger:{i}:lower_80')}</td><td>{L.num(f'forecast_ledger:{i}:upper_80')}</td></tr>")
    return (f"<h1>Forecast log</h1><p>Entries are only ever appended; the GitHub commit is the external timestamp. {FROZEN}</p>"
            + track_record(L) + reality_check_review(L, artifact) +
            f"<h2 id=\"log-nbk\">NBK decision (docs/forecast_log.csv)</h2>{table_filter('log-table', 'Filter by meeting, class or outcome')}<div class=\"scroll\"><table id=\"log-table\" class=\"sortable\"><thead><tr><th>Logged (UTC)</th><th>Meeting</th><th>Predicted class</th><th>Outcome</th><th>P(cut)</th><th>P(hold)</th><th>P(hike)</th><th>Expected score</th><th>Artifact hash</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
            f"<h2 id=\"log-series\">Series (ledger/forecast_ledger.csv)</h2>{table_filter('series-table', 'Filter by series, month or method')}<div class=\"scroll\"><table id=\"series-table\" class=\"sortable\"><thead><tr><th>Series</th><th>Cutoff</th><th>Month</th><th>Method</th><th>Point</th><th>80% lower</th><th>80% upper</th></tr></thead><tbody>{''.join(desk)}</tbody></table></div>")


def redteam_page() -> str:
    """D95: the status text of docs/redteam_response.md (no external memo was provided), then the project's own limits
    (src/model_card.py) as the self-review, labelled as such. Until then the page said that a review was to come (D42)."""
    from src import model_card

    text = md_to_html((ROOT / "docs" / "redteam_response.md").read_text(encoding="utf-8"))
    text = text.replace("h2>", "h1>").replace("h3>", "h2>")  # md_to_html starts at h2; this document is the whole page
    cards = si.limit_cards([(tr(i["title"]), esc(tr(i["text"]))) for i in model_card.limits()])
    return f'{text}<div id="self-review">{cards}</div><p><a href="methods.html">Methods and limits</a></p>'


def asof_page(L: Ledger, artifact: dict) -> str:
    views = artifact["patterns"]["as_of_views"]
    # A value without a documented unit is not shown (D42).
    units = raw_units()
    documented = bool
    options = "".join(f'<option value="{esc(t)}">{esc(t)}</option>' for t in views)
    blocks = []
    for t, view in views.items():
        series = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v['last_month'])}</td>"
                         + (f"<td>{L.num(f'patterns:as_of_views/{t}/series/{k}/last_value', 2)}</td><td>{esc(tr(units.get(k, '')))}</td></tr>"
                            if documented(units.get(k, "")) else "<td>units not documented</td><td>units not documented</td></tr>")
                         for k, v in view["series"].items())
        episodes = "".join(f"<li>{esc(e['series_file'])} {esc(e['start'])}: {esc(e['type'])} (known from {esc(e['known_at'])})</li>" for e in view["episodes"][-5:])
        blocks.append(f'<div class="asof" data-t="{esc(t)}" hidden><div class="scroll"><table><thead><tr><th>Series</th><th>Last known month</th><th>Value</th><th>Unit</th></tr></thead><tbody>{series}</tbody></table></div>'
                      f"<p>Latest episodes known by this date:</p><ul>{episodes}</ul></div>")
    label = next(iter(views.values()))["label"]
    intro = ("What the model could have known on a past decision date. Revised-data backtest: current values, availability "
             "follows the publication-lag assumption, not real vintages." if label.startswith("revised-data backtest") else
             f"What the model could have known on a past decision date. {tr(label)}.")
    return (f"<h1>As-of view</h1><p>{esc(intro)}</p><label for=\"asof-t\">Decision date:</label> "
            f"<select id=\"asof-t\">{options}</select>{''.join(blocks)}<script src=\"assets/app.js\"></script>")


SOURCE_FIELDS = ["value", "source", "retrieved", "transformation", "script", "used_in"]


def source_index_name(page_name: str) -> str:
    return f"data/sources-{page_name.removesuffix('.html')}.json"


def write_source_index(site: Path, page_name: str, L: Ledger, ids: set[str]) -> None:
    """Compact per-page index of the ledger rows a page uses (D54), loaded by app.js on the first click on a number.

    Repeated strings (source, script, ...) are stored once in "strings"; each id maps to indexes into it, in SOURCE_FIELDS order.
    """
    strings: list[str] = []
    position: dict[str, int] = {}

    def ref(text: str) -> int:
        if text not in position:
            position[text] = len(strings)
            strings.append(text)
        return position[text]

    rows = {key: [ref(L.rows[key][field]) for field in SOURCE_FIELDS] for key in sorted(ids)}
    payload = {"csv": "data/evidence_ledger.csv", "fields": SOURCE_FIELDS, "strings": strings, "ids": rows}
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert_no_cyrillic(source_index_name(page_name), text)
    (site / source_index_name(page_name)).write_text(text, encoding="utf-8", newline="\n")


def pending_rounds(count: int = 2, rounds_path: Path = ROUNDS, calendar_path: Path = CALENDAR) -> list[str | None]:
    """D68: the next NBK decisions, read from the files and never typed: the verified round (announcement) dates after the
    latest decision in config/nbk_decision_dates.csv that no decision there matches (effective date on the round date or
    within src/forecast_log.py::MATCH_WINDOW_DAYS after it). The same files give the same dates in every build."""
    from datetime import date, timedelta

    from src.forecast_log import MATCH_WINDOW_DAYS

    schedule = json.loads(Path(rounds_path).read_text(encoding="utf-8"))
    if schedule.get("verified") is not True:
        return [None] * count
    with Path(calendar_path).open(encoding="utf-8", newline="") as handle:
        decided = [date.fromisoformat(r["decision_date"]) for r in csv.DictReader(handle)]
    latest = max(decided)
    found = sorted({date.fromisoformat(str(r["date"])) for r in schedule.get("rounds", []) if r.get("date")})
    window = timedelta(days=MATCH_WINDOW_DAYS)
    pending = [d.isoformat() for d in found if d > latest and not any(d <= c <= d + window for c in decided)]
    return (pending + [None] * count)[:count]


def latest_calendar_decision(calendar_path: Path = CALENDAR) -> str:
    with Path(calendar_path).open(encoding="utf-8", newline="") as handle:
        return max(r["decision_date"] for r in csv.DictReader(handle))


NEXT_BASIS = re.compile(r" They are not recomputed for the meeting of (\d{4}-\d{2}-\d{2}) itself, which under the same rule would "
                        r"need factor month (\d{4}-\d{2})\.")


def for_pending_decision(artifact: dict) -> dict:
    """D68: the dashboard block with its round dates set to the pending decisions (in memory; model/artifact.json is not
    written). The dashboard counts rounds from the latest decision with factors, which stays behind the calendar until the
    factor months arrive; the site names the next decision that has not taken place. The D21 sentence names it too."""
    from src.ingest import ASSUMED_LAG_MONTHS

    d = artifact["dashboard"]
    pending = pending_rounds()
    d["rounds"] = {**d["rounds"], "default": pending,
                   "default_message": "" if pending[1] else "Fewer than two confirmed future decision dates are available."}
    d["latest_calendar_decision"] = latest_calendar_decision()
    if pending[0]:
        year, month = int(pending[0][:4]), int(pending[0][5:7]) - ASSUMED_LAG_MONTHS
        year, month = year + (month - 1) // 12, (month - 1) % 12 + 1
        sentence = (f" They are not recomputed for the meeting of {pending[0]} itself, which under the same rule would "
                    f"need factor month {year:04d}-{month:02d}.")
        d["evidence"]["limitations"] = [NEXT_BASIS.sub(sentence, s) for s in d["evidence"]["limitations"]]
    return artifact


def build(site: Path = SITE, translate: bool = True) -> dict[str, Any]:
    started = time.perf_counter()
    artifact = for_pending_decision(json.loads(ARTIFACT.read_text(encoding="utf-8")))
    L = Ledger()
    # Empty site/ but keep the folder itself: a local preview server whose working folder is site/ would block its
    # removal on Windows (D56). The result is the same: only the files written below remain.
    site.mkdir(parents=True, exist_ok=True)
    for child in site.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    (site / "assets").mkdir()
    (site / "data").mkdir()
    for name in ("style.css", "app.js", "corridor.js", "partners.css", "partners.js"):
        shutil.copy(ASSETS_SRC / name, site / "assets" / name)
    # D58: self-hosted Bricolage Grotesque and Source Serif 4 with their licences, next to assets/ (text files only).
    (site / "fonts").mkdir()
    for font in sorted((ASSETS_SRC / "fonts").iterdir()):
        shutil.copy(font, site / "fonts" / font.name)
    for relative in DOWNLOADS:
        if (ROOT / relative).is_file():
            shutil.copy(ROOT / relative, site / "data" / Path(relative).name)
    builders = {"index.html": lambda: index_page(L, artifact), "evidence.html": lambda: evidence_page(L, artifact),
                "methods.html": lambda: methods_page(L, artifact), "run.html": run_page, "sources.html": sources_page,
                "team.html": team_page, "data.html": lambda: data_page(L, artifact), "patterns.html": lambda: patterns_page(L, artifact),
                "corridor.html": lambda: corridor_page(L, artifact), "forecasts.html": lambda: forecasts_page(L, artifact),
                "redteam.html": redteam_page, "asof.html": lambda: asof_page(L, artifact)}
    contents = {}
    for name, builder in builders.items():
        L.page = name
        contents[name] = si.onpage_nav(si.glossarize(builder()), side=name != "index.html",
                                     english=name in sl.BANNER_PAGES)  # F6, F7 (D56); D79: side list
        if "data-ledger=" in contents[name] and "assets/app.js" not in contents[name]:
            contents[name] += '\n<script src="assets/app.js"></script>'  # clickable numbers on every page that has them (D54)
    L.page = ""
    for name, ids in sorted(L.page_used.items()):
        if name:
            write_source_index(site, name, L, ids)
    titles = dict(PAGES)
    untranslated: list = []
    lang_files: dict[str, str] = {}  # D85: lang/<page>.<code>.js, served path -> text
    for name, body in contents.items():
        text = page(titles[name], body, name)
        assert_no_cyrillic(name, text)
        if translate:  # D65, D85: keys, the English dictionary and the language files; the English text is not changed
            text = sl.localize(name, text, untranslated, lang_files)
            sl.assert_english_outside_dictionaries(name, text)
        (site / name).write_text(text, encoding="utf-8", newline="\n")
    for asset in sorted((site / "assets").iterdir()):
        assert_no_cyrillic(f"assets/{asset.name}", asset.read_text(encoding="utf-8"))
    if lang_files:
        (site / sl.LANG_DIR).mkdir()
    for served, text in sorted(lang_files.items()):
        (site / served).write_text(text, encoding="utf-8", newline="\n")
    (site / ".nojekyll").write_text("", encoding="utf-8")
    report = {"pages": sorted(contents), "ledger_ids_used": sorted(L.used),
              "untranslated": [list(row) for row in untranslated],
              "index_bytes_with_assets": sum((site / p).stat().st_size for p in ("index.html", "assets/style.css", "assets/app.js"))}
    # D85: what a visitor downloads for the home page in each other language: the English view plus that language's file.
    report["index_bytes_by_language"] = {code: report["index_bytes_with_assets"] + (site / sl.lang_file("index.html", code)).stat().st_size
                                         for code in sl.OTHER if translate}
    (site / "build_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    report["seconds"] = round(time.perf_counter() - started, 2)
    return report


def main() -> int:
    report = build()
    print(f"Wrote site/: {len(report['pages'])} pages, {len(report['ledger_ids_used'])} ledger numbers, "
          f"index + assets {report['index_bytes_with_assets']} bytes, {report['seconds']} s")
    # D70: wording in scope without a translation is listed as WARN; the build still writes the English text for it.
    for page_name, tag, pattern in report["untranslated"]:
        print(f"WARN untranslated ({page_name}, <{tag}>): {pattern}")
    if report["untranslated"]:
        print(f"WARN {len(report['untranslated'])} wording(s) without a translation; add them to src/site_lang_text.py "
              "(docs/RUNBOOK_data_update.md, step 4). Tests fail on them only with STRICT_I18N=1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
