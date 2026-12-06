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
         forecast_href: str, how_href: str, text: str = "") -> str:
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
            f'<a class="hero-btn" href="{esc(how_href)}">How it works</a></p></div></div></section>')
