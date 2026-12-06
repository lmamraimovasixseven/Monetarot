"""The opening screen of the home page (D71): a dark "monitor" scene with the logged forecast for the next NBK decision.

Design only. Every value comes from the files the build already reads, never typed here:
- the next decision: `site_build.pending_rounds()` (config/forecast_rounds.json and config/nbk_decision_dates.csv);
- the three probabilities: the forecast-log row for that decision, as ledger rows `forecast_log:<i>:p_<class>`
  (docs/forecast_log.csv through ledger/evidence_ledger.csv), so each figure stays clickable to its source;
- the last decision and the rate after it: the latest row of data/processed/nbk_decisions_clean.csv;
- the number of logged forecasts: the rows of docs/forecast_log.csv;
- the orbiting dots: one per factor of the stored model (model/artifact.json, dashboard.model.features).

The ring is HTML and CSS only (a conic gradient whose stops are the logged probabilities); it is not an SVG chart, and
the values are also written as text. Without JavaScript the scene is complete and still; app.js only animates it.
"""

from __future__ import annotations

import csv
import html
from pathlib import Path
from typing import Any

from src import site_dashboard as sd

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = ROOT / "data" / "processed" / "nbk_decisions_clean.csv"
FORECAST_LOG = ROOT / "docs" / "forecast_log.csv"
CLASSES = ["Decrease", "Hold", "Increase"]  # order of p_decrease, p_hold, p_increase in docs/forecast_log.csv
TONE = {"Increase": "tone-increase", "Hold": "tone-hold", "Decrease": "tone-decrease"}  # the hues of the ring (--class-*)
SUBTITLE = "A pressure monitor for the National Bank of Kazakhstan base rate"


def esc(text: Any) -> str:
    return html.escape(str(text))


def last_decision(path: Path = DECISIONS) -> dict[str, str]:
    """The latest decision in the cleaned decision table: its class and the base rate after it, as stored."""
    with Path(path).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    latest = max(rows, key=lambda r: r["decision_date"])
    return {"date": latest["decision_date"], "decision": latest["decision"], "rate": latest["base_rate_after"]}


def logged_count(path: Path = FORECAST_LOG) -> int:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def ring(L, index: int | None, features: list[str]) -> str:
    """The monitor: decorative layers (tick scale, concentric rings, one orbiting dot per model factor, a slow sweep) around
    the probability ring of forecast-log row `index`. Decorative layers are aria-hidden; the ring is one labelled image."""
    dots = "".join(f'<i class="hr-dot" style="--k:{k};--n:{len(features)}"></i>' for k in range(len(features)))
    layers = (f'<span class="hr-layer hr-ticks" aria-hidden="true"></span><span class="hr-layer hr-rings" aria-hidden="true"></span>'
              f'<span class="hr-layer hr-orbit" aria-hidden="true">{dots}</span>'
              f'<span class="hr-layer hr-sweep" aria-hidden="true"></span>')
    if index is None:
        return (f'<div class="hero-ring hero-ring-empty">{layers}<span class="hr-layer hr-prob" aria-hidden="true"></span>'
                '<span class="hr-center"><span class="hr-note">No forecast is logged yet for the next decision.</span></span></div>')
    keys = {cls: f"forecast_log:{index}:p_{cls.lower()}" for cls in CLASSES}
    probabilities = {cls: float(L.raw(keys[cls])) for cls in CLASSES}
    top = max(CLASSES, key=lambda cls: probabilities[cls])
    stops = ";".join(f"--p-{cls.lower()}:{100 * probabilities[cls]:.4f}%" for cls in CLASSES)
    alt = ("Ring of the logged forecast for the next decision: the share of each colour is the probability of a cut, a hold "
           "and a hike; the values are written next to it.")
    return (f'<div class="hero-ring" role="img" aria-label="{esc(alt)}" style="{stops}">{layers}'
            '<span class="hr-layer hr-prob" aria-hidden="true"></span>'
            f'<span class="hr-center" aria-hidden="true"><span class="hr-class">{esc(top)}</span>'
            f'<span class="hr-value">{esc(sd.plain(100 * probabilities[top], 1))}%</span><span class="hr-note">most likely</span></span></div>'
            '<ul class="hero-legend">' + "".join(
                f'<li><span aria-hidden="true" class="mark {TONE[cls]}">{sd.CLASS_MARK[cls]}</span> {cls} {L.num(keys[cls], 1, pct=True)}</li>'
                for cls in CLASSES) + "</ul>")


def hero(L, *, target: str | None, target_text: str, index: int | None, features: list[str],
         forecast_href: str, how_href: str, text: str = "", cue: str = "") -> str:
    """The first section of the home page. `target` and `target_text` come from the calendars (site_build.pending_rounds),
    `index` is the forecast-log row for that decision (None when none is logged)."""
    last = last_decision()
    count = logged_count()
    rate = f"{float(last['rate']):.2f}"
    next_text = f"Next decision: {target_text}" if target else "Next decision: not yet in the calendar"
    chips = ("<li>Frozen model</li>"
             f'<li>Last decision: <span class="hero-class">{esc(last["decision"])}</span> at {rate}%</li>'
             f"<li>Track record: {count} forecast{'' if count == 1 else 's'} logged</li>")
    data_target = f' data-target="{esc(target)}"' if target else ""
    text_block = f'<div class="hero-text">{text}</div>' if text else ""
    return (f'<section class="hero" id="hero" aria-labelledby="hero-title" data-motion{data_target}>'
            '<span class="hero-glow" aria-hidden="true"></span>'
            '<div class="hero-head"><p class="hero-title" id="hero-title">Monetarot</p>'
            f'<p class="hero-sub">{esc(SUBTITLE)}</p></div>'
            f'<div class="hero-grid">{text_block}'
            f'<figure class="hero-dial" id="hero-dial"><figcaption class="hero-next">{esc(next_text)}</figcaption>'
            f'{ring(L, index, features)}</figure>'
            f'<div class="hero-side"><ul class="hero-chips">{chips}</ul>'
            f'<p class="hero-actions"><a class="hero-btn hero-btn-main" href="{esc(forecast_href)}">See the forecast</a>'
            f'<a class="hero-btn" href="{esc(how_href)}">How it works</a></p></div></div>{cue}</section>')


# ----------------------------------------------------------------------------- D75: the short guided story

# The three sentences of the opening screen, as the owner wrote them (docs/deviations.md, D75).
HERO_SENTENCES = ("Every few weeks the National Bank of Kazakhstan decides whether to cut, hold or raise its base rate.",
                  "Monetarot reads public economic data and shows, before each decision, how likely each outcome is.",
                  "The model is frozen and every forecast is logged before the decision, so anyone can check it afterwards.")
SCROLL_CUE = "Scroll to see how it works"
# (id, headline, "Learn more" target). Each target is an existing anchor of the home page or an existing page.
STORY = [("story-question", "The question", "#step-1"), ("story-data", "The data", "sources.html"),
         ("story-model", "The model", "methods.html"), ("story-forecast", "The forecast", "#step-4"),
         ("story-test", "The test", "forecasts.html#track-record-log"), ("story-limits", "The limits", "methods.html#limits"),
         ("story-explore", "Explore", "#read-further")]
EXPLORE = [("Scenario lab", "#scenario-lab"), ("Evidence", "evidence.html"), ("Sources", "sources.html"),
           ("Run it yourself", "run.html")]
WORD = {"Decrease": "cut", "Hold": "hold", "Increase": "hike"}


def hero_text() -> str:
    return "".join(f'<p class="hero-line">{esc(s)}</p>' for s in HERO_SENTENCES)


def scroll_cue() -> str:
    return (f'<p class="hero-cue-row"><a class="hero-cue" href="#storyline">{esc(SCROLL_CUE)}'
            '<span class="hero-cue-mark" aria-hidden="true"></span></a></p>')


def _section(key: str, title: str, more: str, text: str, visual: str) -> str:
    return (f'<section class="story-sec" id="{key}" aria-labelledby="{key}-h"><div class="story-copy">'
            f'<h2 class="story-h" id="{key}-h">{esc(title)}</h2>{text}'
            f'<p class="story-more"><a href="{esc(more)}" aria-describedby="{key}-h">Learn more</a></p></div>'
            f'<div class="story-visual">{visual}</div></section>')


def _p(*sentences: str) -> str:
    return f'<p class="story-text">{" ".join(sentences)}</p>'


def _scores() -> dict[tuple[str, str], dict]:
    path = ROOT / "data" / "processed" / "forecast_scores.json"
    import json

    scored = json.loads(path.read_text(encoding="utf-8")).get("scored", []) if path.is_file() else []
    return {(s["target_decision_date"], s["logged_at_utc"]): s for s in scored}


def story(L, *, target: str | None, plain_date, index: int | None, features: list[str], lag: int,
          separates: tuple[bool, bool], frozen: str) -> str:
    """Seven short sections between the opening screen and the detailed steps, each with a headline, two or three sentences
    drawn from the site and docs/methodology.md, one visual and a link to the detailed section. Numbers: ledger rows, the
    forecast log, data/processed/forecast_scores.json, the cleaned decision table, the stored model's factors and the
    assumed release lag (`src.ingest.ASSUMED_LAG_MONTHS`); dates: the calendars and the log. Nothing is typed here."""
    last = last_decision()
    names = [f.replace("_", " ").capitalize() for f in features]
    tone = {cls: TONE[cls] for cls in CLASSES}
    mark = sd.CLASS_MARK
    parts = []
    # 1. The question
    tiles = "".join(f'<li class="st-out"><span aria-hidden="true" class="mark {tone[c]}">{mark[c]}</span> {w.capitalize()}</li>'
                    for c, w in (("Decrease", "cut"), ("Hold", "hold"), ("Increase", "hike")))
    visual = (f'<ul class="st-outcomes">{tiles}</ul><p class="st-figure">{float(last["rate"]):.2f}%</p>'
              '<p class="st-cap">Base rate after the latest decision</p>')
    parts.append(_section(*STORY[0], _p(
        "The base rate is the policy rate of the National Bank of Kazakhstan; a new rate applies from the effective date the NBK sets.",
        "Each decision is one of three ordered outcomes: a cut, a hold or a hike.",
        "Holders of tenge government bonds must decide before it whether to extend duration."), visual))
    # 2. The data
    chips = "".join(f"<li>{esc(n)}</li>" for n in names)
    months = "".join('<span class="st-month"></span>' for _ in range(lag - 1))
    visual = (f'<ul class="st-factors">{chips}</ul><div class="st-lag" aria-hidden="true"><span class="st-month st-month-on">Factor month</span>'
              f'{months}<span class="st-month st-month-on">Decision month</span></div>')
    parts.append(_section(*STORY[1], _p(
        f"The model reads {len(features)} monthly factors: {', '.join(n.lower() for n in names[:-1])} and {names[-1].lower()}.",
        "They come from public files of the Bureau of National Statistics and the National Bank of Kazakhstan.",
        f"For each decision it uses the factor month {lag} months before the decision month; real publication lags are not documented."), visual))
    # 3. The model
    visual = ('<div class="st-axis"><span class="st-zone">Cut</span><span class="st-cutpoint" aria-hidden="true"></span>'
              '<span class="st-zone">Hold</span><span class="st-cutpoint" aria-hidden="true"></span><span class="st-zone">Hike</span></div>'
              '<p class="st-cap">Hidden policy pressure, from low to high, with two thresholds</p>')
    parts.append(_section(*STORY[2], _p(
        "An ordered logit treats each decision as a hidden policy pressure that crosses two thresholds: below the first is a cut, above the second a hike, in between a hold.",
        "It gives three probabilities that add up to one, and the pressure score is the probability of a hike minus the probability of a cut."), visual))
    # 4. The forecast
    if index is not None and target:
        keys = {c: f"forecast_log:{index}:p_{c.lower()}" for c in CLASSES}
        with FORECAST_LOG.open(encoding="utf-8", newline="") as handle:
            logged = list(csv.DictReader(handle))[index]["logged_at_utc"][:10]
        bars = "".join(f'<li class="st-bar"><span class="st-bar-label"><span aria-hidden="true" class="mark {tone[c]}">{mark[c]}</span> {c}</span>'
                       f'<span class="st-bar-track" aria-hidden="true"><span class="st-bar-fill {tone[c]}" style="--w:{100 * float(L.raw(keys[c])):.4f}%"></span></span>'
                       f'<span class="st-bar-value">{L.num(keys[c], 1, pct=True)}</span></li>' for c in CLASSES)
        visual = f'<p class="st-cap">For the NBK decision on {esc(plain_date(target))}</p><ul class="st-bars">{bars}</ul>'
        first = (f"For the NBK decision on {esc(plain_date(target))}, the forecast logged on {esc(plain_date(logged))} gives a cut "
                 f"{L.num(keys['Decrease'], 1, pct=True)}, a hold {L.num(keys['Hold'], 1, pct=True)} and a hike {L.num(keys['Increase'], 1, pct=True)}.")
    else:
        visual, first = "", "No forecast is logged yet for the next decision."
    parts.append(_section(*STORY[3], _p(first, "The probabilities are not recomputed for later meetings.", esc(frozen)), visual))
    # 5. The test
    # The latest scored forecast and the forecast for the next decision: the home page does not grow with the log; the
    # full track record is on forecasts.html ("Learn more").
    scores = _scores()
    with FORECAST_LOG.open(encoding="utf-8", newline="") as handle:
        log = list(enumerate(csv.DictReader(handle)))
    scored = [(i, r) for i, r in log if (r["target_decision_date"], r["logged_at_utc"]) in scores]
    shown = scored[-1:] + [(i, r) for i, r in log if i == index and (i, r) not in scored]
    rows = []
    for i, r in shown:
        s = scores.get((r["target_decision_date"], r["logged_at_utc"]))
        tail = (f"<td>{esc(s['actual'])}</td><td>{s['rps_model']:.3f}</td>" if s else "<td>pending</td><td>not scored yet</td>")
        rows.append(f"<tr{' data-historical' if s else ''}><td>{esc(plain_date(r['target_decision_date']))}</td>"
                    + "".join(f"<td>{L.num(f'forecast_log:{i}:p_{c.lower()}', 1, pct=True)}</td>" for c in CLASSES) + tail + "</tr>")
    visual = ('<div class="scroll"><table class="st-track"><caption>Track record: the latest scored forecast and the next one</caption><thead><tr><th>Decision</th><th>Cut</th>'
              f"<th>Hold</th><th>Hike</th><th>Outcome</th><th>Score (RPS)</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
    parts.append(_section(*STORY[4], _p(
        "Each forecast is logged before the decision and scored once the outcome is in the data.",
        "Entries are only ever appended, and the GitHub commit is the external timestamp.",
        "One outcome neither confirms nor refutes the model; the log keeps growing."), visual))
    # 6. The limits (never stronger than the stored verdict: AGENTS.md rule 14)
    verdict = ("On that holdout it cannot be told apart from always predicting a hold." if not any(separates) else
               "On that holdout the bootstrap interval and the Diebold–Mariano test disagree on whether it differs from always predicting a hold."
               if not all(separates) else
               "On that holdout the bootstrap interval and the Diebold–Mariano test both separate it from always predicting a hold.")
    n_est, n_hold = float(L.raw("n:n_estimation")), float(L.raw("n:n_holdout"))
    visual = (f'<div class="st-split" aria-hidden="true"><span class="st-split-est" style="--w:{100 * n_est / (n_est + n_hold):.4f}%"></span>'
              '<span class="st-split-hold"></span></div>'
              f'<ul class="st-split-key"><li><span class="st-key st-key-est" aria-hidden="true"></span> Estimation {L.num("n:n_estimation")}</li>'
              f'<li><span class="st-key st-key-hold" aria-hidden="true"></span> Holdout {L.num("n:n_holdout")}</li></ul>')
    parts.append(_section(*STORY[5], _p(
        f"The model was estimated on {L.num('n:n_estimation')} decisions and checked on one holdout of {L.num('n:n_holdout')}, which was partly seen in early runs.",
        verdict, "The duration answer rests on our stated loss assumption, which a person has not confirmed yet."), visual))
    # 7. Explore
    tiles = "".join(f'<li><a class="st-tile" href="{esc(href)}">{esc(label)}</a></li>' for label, href in EXPLORE)
    parts.append(_section(*STORY[6], _p(
        "Move the factors in the Scenario lab, read the evidence and the sources, or rebuild the data, model, forecasts and this site offline with one command."),
        f'<ul class="st-tiles">{tiles}</ul>'))
    rail = "".join(f'<li><a href="#{key}"><span class="st-rail-name">{esc(title)}</span></a></li>' for key, title, _ in STORY)
    return (f'<div class="storyline" id="storyline"><nav class="story-rail" aria-label="Story" hidden><ol>{rail}</ol></nav>'
            f'{"".join(parts)}</div>')
