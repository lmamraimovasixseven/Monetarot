"""Motion with meaning on the static site (D63): a pressure gauge and a probability ring on the home page, the partner
orbit on corridor.html and the pipeline ring on methods.html, and the header button that pauses or plays them.

Every value drawn here is a ledger row read through site_build.Ledger, the same rows the pages already show, so the
geometry of each SVG is a function of stored values only. Without JavaScript every SVG is a complete static picture with
the values also written as text. app.js only animates it (the needle swings once, the ring draws in once, the orbits and
the ring tick turn, the pipeline highlight steps) while motion is on. Motion starts off under prefers-reduced-motion, and
the header button pauses or plays every animation. Colours are PALETTE entries (fill and stroke attributes) or the class
and chart tokens of style.css; nothing here adds a colour.
"""

from __future__ import annotations

import html
import math
from typing import Any

from src import site_dashboard as sd

PALETTE = sd.PALETTE
CLASS_COLOUR = sd.CLASS_COLOUR
FORECAST_CLASSES = ["Decrease", "Hold", "Increase"]  # order of p_decrease, p_hold, p_increase in docs/forecast_log.csv
# Header control (hidden until app.js finds an animated element on the page). Its label is the interface text only.
MOTION_TOGGLE = '<button type="button" class="pill motion-toggle" aria-controls="main" hidden>Pause motion</button>'


def esc(text: Any) -> str:
    return html.escape(str(text))


def _f(value: float) -> str:
    """Coordinates with one decimal (the precision of every other chart on the site)."""
    return f"{value:.1f}"


# D97: titles that say what the chart shows, chosen by the plotted values. {class: words for the outcome}
OUTCOME = {"Decrease": "a cut", "Hold": "a hold", "Increase": "a hike"}


# ----------------------------------------------------------------------------- pressure gauge (home page)

GAUGE = {"width": 320, "height": 206, "cx": 160, "cy": 164, "r": 120}


def gauge_point(score: float, radius: float | None = None) -> tuple[float, float]:
    """Point on the gauge arc for a score in [-1, 1]: -1 at the left end, 0 at the top, +1 at the right end."""
    g = GAUGE
    r = g["r"] if radius is None else radius
    angle = math.radians(90 * max(-1.0, min(1.0, score)))
    return g["cx"] + r * math.sin(angle), g["cy"] - r * math.cos(angle)


def needle_angle(score: float) -> float:
    """Rotation of the needle from straight up, in degrees: the score times 90 (clockwise towards a hike)."""
    return 90 * max(-1.0, min(1.0, score))


def _arc(lo: float, hi: float, radius: float) -> str:
    (x0, y0), (x1, y1) = gauge_point(lo, radius), gauge_point(hi, radius)
    return f"M{_f(x0)},{_f(y0)} A{radius},{radius} 0 0 1 {_f(x1)},{_f(y1)}"


def _zone_icon(cls: str, x: float, y: float) -> str:
    """The class shape of the track-record legend (triangle up, square, triangle down) in the class colour."""
    colour = CLASS_COLOUR[cls]
    if cls == "Increase":
        return f'<path d="M{_f(x)},{_f(y - 5)} L{_f(x + 5)},{_f(y + 4)} L{_f(x - 5)},{_f(y + 4)} Z" fill="{colour}"/>'
    if cls == "Decrease":
        return f'<path d="M{_f(x)},{_f(y + 5)} L{_f(x + 5)},{_f(y - 4)} L{_f(x - 5)},{_f(y - 4)} Z" fill="{colour}"/>'
    return f'<rect x="{_f(x - 4)}" y="{_f(y - 4)}" width="8" height="8" fill="{colour}"/>'


def gauge_title(score: float, lo: float, hi: float) -> str:
    """Direction of the stored score and whether its stored band includes zero."""
    if score == 0:
        return "The policy pressure score leans neither towards a cut nor towards a hike"
    return (f"The policy pressure score leans towards {'a cut' if score < 0 else 'a hike'}, "
            + ("but its band includes zero" if lo <= 0 <= hi else "and its band does not include zero"))


def gauge(L) -> str:
    """Semicircular gauge of the stored policy pressure score (dashboard:score) with its stored 95% band; the zone words
    sit at the three points the site already names (-1 cut, 0 hold, +1 hike). No zone boundary is drawn, because the
    project defines none."""
    g = GAUGE
    score = float(L.raw("dashboard:score"))
    lo, hi = float(L.raw("dashboard:band/0")), float(L.raw("dashboard:band/1"))
    cx, cy, r = g["cx"], g["cy"], g["r"]
    angle = needle_angle(score)
    alt = ("Semicircular gauge of the policy pressure score from −1 (cut) through 0 (hold) to +1 (hike); the needle shows "
           "the stored score and the dark arc its 95% band.")
    parts = [f'<svg class="motion-svg gauge-svg" viewBox="0 0 {g["width"]} {g["height"]}" role="img" aria-label="{esc(alt)}">'
             f"<title>{esc(alt)}</title>",
             f'<path class="g-track" d="{_arc(-1, 1, r)}" fill="none" stroke="{PALETTE["grid"]}" stroke-width="18"/>',
             f'<path class="g-band" d="{_arc(max(-1.0, lo), min(1.0, hi), r)}" fill="none" stroke="{PALETTE["blue"]}" '
             f'stroke-width="6" data-lo="{lo!r}" data-hi="{hi!r}"/>']
    for tick, text in ((-1.0, "−1"), (-0.5, ""), (0.0, "0"), (0.5, ""), (1.0, "+1")):
        (x0, y0), (x1, y1) = gauge_point(tick, r - 13), gauge_point(tick, r + 13)
        parts.append(f'<line x1="{_f(x0)}" y1="{_f(y0)}" x2="{_f(x1)}" y2="{_f(y1)}" stroke="{PALETTE["black"]}" stroke-width="1.5"/>')
        if text:
            tx, ty = gauge_point(tick, r - 28)
            parts.append(f'<text x="{_f(tx)}" y="{_f(ty + 4)}" text-anchor="middle" font-size="12" fill="{PALETTE["black"]}">{text}</text>')
    # Zone words with the class shapes: meaning by a word and an icon, never by colour alone.
    parts.append(f'<g class="g-zone">{_zone_icon("Hold", cx - 16, cy - r - 26)}'
                 f'<text x="{_f(cx - 6)}" y="{_f(cy - r - 22)}" font-size="13" fill="{PALETTE["ink"]}">Hold</text></g>')
    # At the two ends the word is centred under its shape, so a longer Russian or Kazakh word stays inside the drawing (D97).
    for cls, word, x in (("Decrease", "Cut", cx - r), ("Increase", "Hike", cx + r)):
        parts.append(f'<g class="g-zone">{_zone_icon(cls, x, cy + 18)}'
                     f'<text x="{_f(x)}" y="{_f(cy + 37)}" text-anchor="middle" font-size="13" fill="{PALETTE["ink"]}">{word}</text></g>')
    parts.append(f'<g class="g-needle" style="--a:{angle:.3f}deg" transform="rotate({angle:.3f} {cx} {cy})" data-score="{score!r}">'
                 f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r + 16}" stroke="{PALETTE["ink"]}" stroke-width="3" stroke-linecap="round"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="7" fill="{PALETTE["ink"]}"/></g>')
    # Dashed what-if needle of the Scenario lab (D64); hidden until the lab moves a slider.
    parts.append(f'<g class="g-whatif" visibility="hidden" transform="rotate({angle:.3f} {cx} {cy})" data-c="{cx} {cy}" aria-hidden="true">'
                 f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r + 26}" stroke="{PALETTE["ink"]}" stroke-width="2" '
                 f'stroke-dasharray="5 4" stroke-linecap="round"/></g>')
    parts.append("</svg>")
    return (f'<figure class="dial dial-gauge" id="gauge" data-motion><figcaption class="panel-label">{gauge_title(score, lo, hi)}</figcaption>'
            f'{"".join(parts)}<p class="dial-figure">{L.num("dashboard:score", 3, signed=True)}</p>'
            f'<p class="m-cap">95% band: {L.num("dashboard:band/0", 3, signed=True)} to {L.num("dashboard:band/1", 3, signed=True)}</p>'
            '<p class="m-cap lab-note" id="gauge-whatif" hidden></p></figure>')


# ----------------------------------------------------------------------------- probability ring (home page)

RING = {"size": 200, "c": 100, "r": 70, "width": 24}


def ring_segments(probabilities: list[tuple[str, float]]) -> list[tuple[str, float, float]]:
    """(class, dash length, dash offset) on a circle of path length 100, starting at the top and running clockwise."""
    out, start = [], 0.0
    for cls, p in probabilities:
        out.append((cls, 100 * p, -100 * start if start else 0.0))  # no signed zero (D42)
        start += p
    return out


def ring(L, index: int, target: str, target_text: str) -> str:
    """Donut of the logged probabilities of forecast-log row `index` (the forecast for `target`); the values are also text."""
    rg = RING
    keys = {cls: f"forecast_log:{index}:p_{cls.lower()}" for cls in FORECAST_CLASSES}
    probabilities = [(cls, float(L.raw(keys[cls]))) for cls in FORECAST_CLASSES]
    top = max(probabilities, key=lambda item: item[1])
    c, r, w = rg["c"], rg["r"], rg["width"]
    alt = ("Ring of the logged forecast: the share of the ring of each colour is the probability of a cut, a hold and a hike; "
           "the values are written below.")
    parts = [f'<svg class="motion-svg ring-svg" viewBox="0 0 {rg["size"]} {rg["size"]}" role="img" aria-label="{esc(alt)}">'
             f"<title>{esc(alt)}</title>",
             f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{PALETTE["grid"]}" stroke-width="{w}"/>']
    for cls, length, offset in ring_segments(probabilities):
        parts.append(f'<circle class="ring-seg ring-{cls.lower()}" cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{CLASS_COLOUR[cls]}" '
                     f'stroke-width="{w}" pathLength="100" stroke-dasharray="{length:.4f} 100" stroke-dashoffset="{offset:.4f}" '
                     f'style="--p:{length:.4f}" transform="rotate(-90 {c} {c})" data-class="{cls}"/>')
    # Inner ring for the Scenario lab (D64); hidden until the lab moves.
    parts.append(f'<g class="ring-whatif" visibility="hidden">' + "".join(
        f'<circle class="ring-wi ring-wi-{cls.lower()}" cx="{c}" cy="{c}" r="{r - w / 2 - 9}" fill="none" stroke="{CLASS_COLOUR[cls]}" '
        f'stroke-width="8" pathLength="100" stroke-dasharray="0 100" stroke-dashoffset="0" transform="rotate(-90 {c} {c})"/>'
        for cls in FORECAST_CLASSES) + "</g>")
    parts.append(f'<g class="ring-tick mo-spin" aria-hidden="true"><line x1="{c}" y1="{c - r - w / 2 - 3}" x2="{c}" y2="{c - r - w / 2 - 11}" '
                 f'stroke="{PALETTE["ink"]}" stroke-width="2.5" stroke-linecap="round"/></g>')
    parts.append(f'<text x="{c}" y="{c - 4}" text-anchor="middle" font-size="15" fill="{PALETTE["ink"]}">{esc(top[0])}</text>'
                 f'<text x="{c}" y="{c + 18}" text-anchor="middle" font-size="18" fill="{PALETTE["ink"]}">{esc(sd.plain(top[1] * 100, 1))}%</text>')
    parts.append("</svg>")
    tone = {"Increase": "tone-increase", "Hold": "tone-hold-grey", "Decrease": "tone-decrease"}
    legend = "".join(f'<li><span aria-hidden="true" class="mark {tone[cls]}">{sd.CLASS_MARK[cls]}</span> {cls} '
                     f'{L.num(keys[cls], 1, pct=True)}</li>' for cls in FORECAST_CLASSES)
    return (f'<figure class="dial dial-ring" id="ring" data-motion data-target="{esc(target)}">'
            f'<figcaption class="panel-label">The logged forecast makes {OUTCOME[top[0]]} the most likely outcome</figcaption>'
            f'<p class="m-cap">Logged forecast for the NBK decision on {esc(target_text)}</p>'
            f'{"".join(parts)}<ul class="ring-legend">{legend}</ul><p class="m-cap lab-note" id="ring-whatif" hidden></p></figure>')


def dials(gauge_html: str, ring_html: str) -> str:
    """The two dials side by side (one column at 360 px)."""
    return f'<div class="dials" id="dials">{gauge_html}{ring_html}</div>'


# ----------------------------------------------------------------------------- partner orbit (corridor.html)

ORBIT = {"size": 360, "c": 180, "radii": [72, 118, 160], "periods": [60, 80, 100], "start": [0, 130, 250], "max_r": 24}


def orbit_radius(count: int, largest: int) -> float:
    """Circle radius with the area proportional to the count; a partner without a change keeps a small open circle."""
    if count <= 0 or largest <= 0:
        return 5.0
    return ORBIT["max_r"] * math.sqrt(count / largest)


def orbit(L, partners: list[str], names: dict[str, str], short: dict[str, str], colours: dict[str, str]) -> str:
    """The NBK base rate at the centre; each partner on its own orbit, circle area from its stored count of rate changes in
    the event-table period (partners:events/<partner>/partner_changes_in_period, the counts of the event-table captions)."""
    o = ORBIT
    c = o["c"]
    counts = {p: {k: int(float(L.raw(f"partners:events/{p}/partner_{k}_in_period"))) for k in ("changes", "rises", "cuts")}
              for p in partners}
    largest = max(v["changes"] for v in counts.values())
    alt = (f"Orbit diagram: the NBK base rate at the centre and the {', '.join(names[p] for p in partners)} on orbits; the area "
           "of each partner's circle is proportional to its number of rate changes in the period.")
    # role="group", not "img": the circles are links (see pipeline_ring).
    parts = [f'<svg class="motion-svg orbit-svg" viewBox="0 0 {o["size"]} {o["size"]}" role="group" aria-label="{esc(alt)}">'
             f"<title>{esc(alt)}</title>"]
    for radius in o["radii"][:len(partners)]:
        parts.append(f'<circle cx="{c}" cy="{c}" r="{radius}" fill="none" stroke="{PALETTE["grid"]}" stroke-width="1" stroke-dasharray="3 4"/>')
    parts.append(f'<circle cx="{c}" cy="{c}" r="34" fill="{PALETTE["ink"]}"/>'
                 f'<text x="{c}" y="{c - 4}" text-anchor="middle" font-size="12" fill="{PALETTE["shade"]}">NBK</text>'
                 f'<text x="{c}" y="{c + 13}" text-anchor="middle" font-size="13" fill="{PALETTE["shade"]}" '
                 f'data-ledger="partners:latest/nbk/rate" data-shown="{esc(sd.plain(float(L.raw("partners:latest/nbk/rate")), 2))}">'
                 f'{esc(sd.plain(float(L.raw("partners:latest/nbk/rate")), 2))}%</text>')
    for slot, p in enumerate(partners):
        radius, start = o["radii"][slot], o["start"][slot]
        n = counts[p]
        size = orbit_radius(n["changes"], largest)
        px = c + radius
        tip = f'{n["changes"]} changes of the {names[p]} in the period ({n["rises"]} rises, {n["cuts"]} cuts)'
        fill = PALETTE[colours[p]] if n["changes"] > 0 else "none"
        parts.append(
            f'<g class="orbit-start" transform="rotate({start} {c} {c})"><g class="orbit-arm mo-orbit mo-orbit-{slot + 1}" '
            f'style="--period:{o["periods"][slot]}s">'
            f'<a class="orbit-planet" href="#ev-{p}" data-partner="{p}" data-tip="{esc(tip)}" aria-label="{esc(tip)}">'
            f'<circle cx="{px}" cy="{c}" r="{size:.2f}" fill="{fill}" stroke="{PALETTE[colours[p]]}" stroke-width="2" data-count="{n["changes"]}"/>'
            f'<g class="orbit-label" transform="rotate({-start} {px} {c})">'
            f'<g class="mo-upright mo-orbit-{slot + 1}" style="transform-origin:{px}px {c}px;--period:{o["periods"][slot]}s">'
            f'<text x="{px}" y="{c + size + 15:.1f}" text-anchor="middle" font-size="13" fill="{PALETTE["ink"]}">{esc(short[p])}</text>'
            "</g></g></a></g></g>")
    parts.append("</svg>")
    most = [p for p in partners if counts[p]["changes"] == largest]
    title = (f"The {esc(names[most[0]])} changed more often in the period than the other partner rates" if len(most) == 1
             else "No single partner rate changed more often in the period than the others")
    rows = "".join(f'<tr><th>{esc(names[p])}</th><td>{L.num(f"partners:events/{p}/partner_changes_in_period")}</td>'
                   f'<td>{L.num(f"partners:events/{p}/partner_rises_in_period")}</td>'
                   f'<td>{L.num(f"partners:events/{p}/partner_cuts_in_period")}</td></tr>' for p in partners)
    return (f'<figure class="orbit" id="partner-orbit" data-motion>'
            f'<figcaption class="panel-label">{title}</figcaption>'
            f'<p class="m-cap">NBK base rate {L.num("partners:latest/nbk/rate", 2)}% and the partner rate changes '
            f"in the period</p>{''.join(parts)}"
            '<p class="caption">The area of each circle is proportional to the number of rate changes in the period. Hover, focus '
            "or the header button stops the motion; each circle links to its table below.</p>"
            '<div class="scroll"><table class="orbit-table"><thead><tr><th>Partner rate</th><th>Changes in the period</th>'
            f"<th>Rises</th><th>Cuts</th></tr></thead><tbody>{rows}</tbody></table></div></figure>")


# ----------------------------------------------------------------------------- pipeline ring (methods.html)

PRING = {"width": 360, "height": 320, "cx": 180, "cy": 172, "r": 110, "node": 46}


def pipeline_ring(L, stages: list[tuple[str, str, str]]) -> str:
    """The five pipeline stages on a ring, in their order; each node links to its panel (pipe-<key>)."""
    p = PRING
    cx, cy, r = p["cx"], p["cy"], p["r"]
    n = len(stages)
    alt = "Ring of the pipeline stages in their order: " + ", ".join(name for _, name, _ in stages) + "; each stage links to its text below."
    # role="group", not "img": the nodes are links, and the children of an img role are hidden from assistive technology.
    parts = [f'<svg class="motion-svg pring-svg" viewBox="0 0 {p["width"]} {p["height"]}" role="group" aria-label="{esc(alt)}">'
             f"<title>{esc(alt)}</title>",
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{PALETTE["grid"]}" stroke-width="2"/>']
    for k, (key, name, _) in enumerate(stages):
        angle = math.radians(-90 + 360 * k / n)
        x, y = cx + r * math.cos(angle), cy + r * math.sin(angle)
        words = name.split(" ")
        lines = [" ".join(words[:1]), " ".join(words[1:])] if len(words) > 1 else [name]
        text = "".join(f'<tspan x="{_f(x)}" dy="{0 if i == 0 else 14}">{esc(line)}</tspan>' for i, line in enumerate(lines))
        parts.append(f'<a class="pring-node" href="#pipe-{key}" data-target="pipe-{key}" data-step="{k}" aria-label="{k + 1}. {esc(name)}">'
                     f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{p["node"]}" fill="{PALETTE["shade"]}" stroke="{PALETTE["ink"]}" stroke-width="1.5"/>'
                     f'<text class="pring-name" x="{_f(x)}" y="{_f(y + (4 if len(lines) == 1 else -3))}" text-anchor="middle" font-size="12" fill="{PALETTE["ink"]}">{text}</text>'
                     f'<text class="pring-num" x="{_f(x)}" y="{_f(y - p["node"] - 6)}" text-anchor="middle" font-size="11" fill="{PALETTE["black"]}">{k + 1}</text></a>')
    parts.append("</svg>")
    title = (f"Data on {L.num('n:n_usable')} usable decisions feed the model; each forecast is logged before the decision and "
             "checked against the outcome")
    return f'<figure class="pring" id="pipe-ring" data-motion><figcaption class="panel-label">{title}</figcaption>{"".join(parts)}</figure>'
