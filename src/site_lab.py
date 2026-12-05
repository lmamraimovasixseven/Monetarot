"""Scenario lab on the home page (D64): six sliders, one per factor, and the live probabilities of the frozen model next to
the logged forecast. A what-if on stated assumptions, not a forecast.

The browser computes the what-if with `orderedProbabilities` in src/site_assets/app.js, the ordered-logit formula of
src/model.py (statsmodels OrderedModel with the logistic link: P(Decrease) = F(c0 - x'b), P(Hold) = F(c1 - x'b) - F(c0 - x'b),
P(Increase) = 1 - F(c1 - x'b)), from the stored slopes and cutpoints in the `model-json` block that the step-5 scenario
already writes. tests/test_site_lab.py checks the browser function against src/model.py::_predict_probabilities. Each
slider runs from the stored lowest to the stored highest value of its factor in the model panel (dashboard:slider/<i>/min
and max, the bounds of the step-5 scenario) and starts at the latest decision's input (dashboard:model/latest/<i>). The lab
writes, stores and sends nothing; it starts hidden and app.js shows it.
"""

from __future__ import annotations

import html
from typing import Any

from src import site_dashboard as sd

LABEL = "What-if on stated assumptions, not a forecast. The model is frozen."
CLASSES = ["Decrease", "Hold", "Increase"]


def esc(text: Any) -> str:
    return html.escape(str(text))


def lab(L, d: dict, index: int | None, target_text: str) -> str:
    m = d["model"]
    sliders = []
    for i, (feature, label) in enumerate(zip(m["features"], m["labels"])):
        low, high = float(L.raw(f"dashboard:slider/{i}/min")), float(L.raw(f"dashboard:slider/{i}/max"))
        start = float(L.raw(f"dashboard:model/latest/{i}"))
        sliders.append(
            f'<div class="lab-slider"><label for="lab-{feature}">{esc(label)}: <output id="lab-o-{i}" for="lab-{feature}">'
            f'{L.num(f"dashboard:model/latest/{i}", 2)}</output></label>'
            f'<input id="lab-{feature}" type="range" min="{low!r}" max="{high!r}" step="any" value="{start!r}" data-lab="{i}" '
            f'data-label="{esc(label)}" aria-describedby="lab-range-{i}">'
            f'<p class="range-ends" id="lab-range-{i}"><span>{L.num(f"dashboard:slider/{i}/min", 2)}</span>'
            f'<span>{L.num(f"dashboard:slider/{i}/max", 2)}</span></p></div>')
    head = "".join(f"<th>P({c})</th>" for c in CLASSES) + "<th>Expected score</th>"
    # Before the first move the what-if row shows the stored probabilities of the latest decision, which is where it starts.
    whatif = ("".join(f'<td id="lab-p-{c}">{L.num(f"dashboard:probabilities/{c}", 1, pct=True)}</td>' for c in CLASSES)
              + f'<td id="lab-score">{L.num("dashboard:score", 3, signed=True)}</td>')
    frozen = ("".join(f"<td>{L.num(f'forecast_log:{index}:p_{c.lower()}', 1, pct=True)}</td>" for c in CLASSES)
              + f"<td>{L.num(f'forecast_log:{index}:expected_score', 3, signed=True)}</td>") if index is not None else ""
    frozen_row = f"<tr><th>Frozen forecast for {esc(target_text)}</th>{frozen}</tr>" if frozen else ""
    return (f'<section id="scenario-lab" class="lab" aria-labelledby="lab-title" hidden><h3 id="lab-title">Scenario lab</h3>'
            f'<p class="lab-label"><strong>{esc(LABEL)}</strong></p>'
            f'<div class="lab-grid">{"".join(sliders)}</div>'
            '<button type="button" class="pill" id="lab-reset">Reset to the latest decision</button>'
            f'<div class="scroll"><table class="lab-table" id="lab-table"><thead><tr><th></th>{head}</tr></thead>'
            f'<tbody><tr class="lab-whatif"><th>What-if</th>{whatif}</tr>{frozen_row}</tbody></table></div>'
            '<p class="caption" id="lab-state" aria-live="polite">Starting point: the inputs of the latest decision.</p></section>')
