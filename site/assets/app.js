/* Sliders and rounds of the site. The formulas are those of src/app.py (ordered_probabilities, score_gradient,
   score_and_delta_band) and src/decision_rule.py::binary_threshold. ES3, so that the pure functions before the first
   immediately invoked block can be checked against Python in cscript (tests/test_site.py). */
function threshold(ratio) { return 1 / (1 + ratio); }
function logistic(v) { if (v >= 0) { return 1 / (1 + Math.exp(-v)); } var e = Math.exp(v); return e / (1 + e); }
function density(v) { var c = Math.max(-700, Math.min(700, v)); var p = 1 / (1 + Math.exp(-c)); return p * (1 - p); }
function linearIndex(m, x) { var eta = 0, i; for (i = 0; i < m.slopes.length; i++) { eta += m.slopes[i] * x[i]; } return eta; }
function orderedProbabilities(m, x) {
  var eta = linearIndex(m, x), pDecrease = logistic(m.cutpoints[0] - eta), pAtMostHold = logistic(m.cutpoints[1] - eta);
  return {Decrease: pDecrease, Hold: pAtMostHold - pDecrease, Increase: 1 - pAtMostHold};
}
function scoreBand(m, x) {
  var p = orderedProbabilities(m, x), eta = linearIndex(m, x), i, j, name, g = [], v = 0;
  var f0 = density(m.cutpoints[0] - eta), f1 = density(m.cutpoints[1] - eta);
  for (i = 0; i < m.names.length; i++) {
    name = m.names[i]; g[i] = 0;
    if (name === "cutpoint[Decrease|Hold]") { g[i] = -f0; }
    else if (name === "cutpoint[Hold|Increase]") { g[i] = -f1; }
    else { for (j = 0; j < m.features.length; j++) { if (m.features[j] === name) { g[i] = (f0 + f1) * x[j]; } } }
  }
  for (i = 0; i < g.length; i++) { for (j = 0; j < g.length; j++) { v += g[i] * m.covariance[i][j] * g[j]; } }
  var score = p.Increase - p.Decrease, se = Math.sqrt(Math.max(v, 0));
  return [score, score - m.z * se, score + m.z * se];
}
/* Round first, then sign: a value that rounds to zero is "0.000", never "-0.000" or "+0.000" (D42). */
function fixed(v, digits) { var s = v.toFixed(digits); return parseFloat(s) === 0 ? (0).toFixed(digits) : s; }
function signed(v, digits) { var s = fixed(v, digits); return (parseFloat(s) > 0 ? "+" : "") + s; }
function pct1(v) { return (v * 100).toFixed(1) + "%"; }
var WEEKDAYS = ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY"];
var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
function pad2(n) { return (n < 10 ? "0" : "") + n; }
function parseIso(s) { var p = s.split("-"); return new Date(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10)); }
function longDate(s) {
  if (!s) { return "DATE NOT CONFIRMED"; }
  var d = parseIso(s);
  return WEEKDAYS[d.getDay()] + ", " + d.getDate() + " " + MONTHS[d.getMonth()].toUpperCase() + " " + d.getFullYear();
}
function shortDate(s) { if (!s) { return "date not confirmed"; } var d = parseIso(s); return d.getDate() + " " + MONTHS[d.getMonth()] + " " + d.getFullYear(); }
/* As app.load_next_decisions: up to two confirmed dates strictly after today. */
function nextRounds(dates, today, verified) {
  var out = [], i;
  if (verified) { for (i = 0; i < dates.length; i++) { if (dates[i] > today && out.length < 2) { out.push(dates[i]); } } }
  while (out.length < 2) { out.push(null); }
  return out;
}
/* As app.passed_rounds_missing_from_data: meetings after the latest decision in the data that have already taken place. */
function missedRounds(dates, latest, today) {
  var out = [], i;
  for (i = 0; i < dates.length; i++) { if (dates[i] > latest && dates[i] < today) { out.push(dates[i]); } }
  return out;
}
/* Date slider under the track-record chart (D54): reads stored numbers only, computes nothing new. */
function trackReadout(t, i) {
  var a = t.actual[i];
  return {date: t.dates[i], score: signed(t.score[i], 3), decision: a > 0 ? "hike" : (a < 0 ? "cut" : "hold"),
    sample: t.dates[i] >= t.holdout_start ? "holdout (out of sample)" : "in-sample fit",
    stored: !!(t.stored && t.stored.date === t.dates[i])};
}
function trackValueText(t, i) {
  var r = trackReadout(t, i);
  return shortDate(r.date) + ": score " + r.score + ", NBK decision " + r.decision + ", " + r.sample;
}
/* One row of a per-page source index (site_build.write_source_index): field name -> text. */
function sourceRow(index, id) {
  var refs = index.ids[id], row = {}, i;
  if (!refs) { return null; }
  for (i = 0; i < index.fields.length; i++) { row[index.fields[i]] = index.strings[refs[i]]; }
  return row;
}

(function () {
  var byId = function (id) { return document.getElementById(id); };
  var ratio = byId("ratio");
  if (ratio) {
    var pcut = parseFloat(ratio.getAttribute("data-pcut"));
    var update = function () {
      var r = parseFloat(ratio.value), p = threshold(r);
      byId("ratio-out").textContent = r.toFixed(2);
      byId("ratio-text").textContent = "Threshold p* = " + p.toFixed(3) + "; P(cut) = " + pcut.toFixed(3) +
        " → " + (pcut > p ? "extend duration" : "do not extend duration") + ".";
    };
    ratio.addEventListener("input", update); update();
  }

  var cards = byId("round-cards");
  if (cards) {
    var d = new Date(), today = d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate());
    var dates = JSON.parse(cards.getAttribute("data-rounds")), latest = cards.getAttribute("data-latest");
    var verified = cards.getAttribute("data-verified") === "true";
    var rounds = nextRounds(dates, today, verified), heads = cards.querySelectorAll(".forecast-date"), k;
    for (k = 0; k < heads.length; k++) { heads[k].textContent = longDate(rounds[k]); }
    if (byId("next-decision")) { byId("next-decision").textContent = shortDate(rounds[0]); }
    byId("rounds-message").textContent = !verified ? "Decision dates are not marked as verified in the calendar." :
      (rounds[1] ? "" : "Fewer than two confirmed future decision dates are available.");
    var missed = missedRounds(dates, latest, today), box = byId("freshness");
    if (box && missed.length) {
      box.textContent = "Data are out of date: the NBK meeting(s) of " + missed.join(", ") + " already took place, but the data end at " +
        "the decision of " + latest + ". The forecast cards are therefore not for the next meeting after the latest outcome. Add the new " +
        "decision and factor months to data/raw/ and run `python run.py all`.";
      box.hidden = false;
    }
  }

  var modelNode = byId("model-json");
  if (modelNode) {
    var m = JSON.parse(modelNode.textContent), factor = byId("sc-factor"), slider = byId("sc-value");
    var base = orderedProbabilities(m, m.latest), baseScore = base.Increase - base.Decrease, classes = ["Increase", "Hold", "Decrease"];
    var redraw = function () {
      var i = parseInt(factor.value, 10), x = m.latest.slice(0), value = parseFloat(slider.value);
      x[i] = value;
      var p = orderedProbabilities(m, x), band = scoreBand(m, x), c;
      byId("sc-out").textContent = fixed(value, 2);
      byId("sc-score").textContent = signed(band[0], 3);
      byId("sc-delta").textContent = signed(band[0] - baseScore, 3) + " vs latest";
      byId("sc-band").textContent = "95% delta-method band: [" + signed(Math.max(-1, band[1]), 3) + ", " + signed(Math.min(1, band[2]), 3) + "]";
      for (c = 0; c < classes.length; c++) {
        byId("sc-p-" + classes[c]).textContent = pct1(p[classes[c]]);
        byId("sc-d-" + classes[c]).textContent = signed((p[classes[c]] - base[classes[c]]) * 100, 1) + " pp";
      }
    };
    var choose = function () {
      var s = m.slider[parseInt(factor.value, 10)];
      slider.min = s.min; slider.max = s.max; slider.value = s.baseline;  // as in Render: a newly chosen factor starts at its latest value
      byId("sc-name").textContent = m.labels[parseInt(factor.value, 10)];
      byId("sc-min").textContent = fixed(s.min, 2); byId("sc-max").textContent = fixed(s.max, 2);
      redraw();
    };
    factor.addEventListener("change", choose); slider.addEventListener("input", redraw); choose();
  }

  var tabs = document.querySelectorAll(".design-tab");
  if (tabs.length) {
    var panels = document.querySelectorAll(".design-panel");
    var pick = function (key) {
      var j;
      for (j = 0; j < tabs.length; j++) { tabs[j].setAttribute("aria-pressed", tabs[j].getAttribute("data-design") === key ? "true" : "false"); }
      for (j = 0; j < panels.length; j++) { panels[j].hidden = panels[j].getAttribute("data-design") !== key; }
    };
    for (var t = 0; t < tabs.length; t++) { tabs[t].addEventListener("click", function () { pick(this.getAttribute("data-design")); }); }
    pick(tabs[0].getAttribute("data-design"));
  }

  var form = byId("corridor");
  if (form && typeof corridor === "function") {
    var ids = ["rate", "ru", "cn", "prem", "cap"].concat(byId("c-infl") ? ["infl"] : []), partnerData = form.getAttribute("data-partner-data") === "true";
    var missingPartners = form.getAttribute("data-missing") || "";
    var redrawCorridor = function () {
      var v = {}, i;
      for (i = 0; i < ids.length; i++) { v[ids[i]] = parseFloat(byId("c-" + ids[i]).value);
        byId("o-" + ids[i]).textContent = fixed(v[ids[i]], 2); }
      var credit = JSON.parse(form.getAttribute("data-credit"));
      var res = corridor(v.rate, v.infl === undefined ? parseFloat(form.getAttribute("data-inflation")) : v.infl, {"Russia": v.ru, "China": v.cn}, v.prem, v.cap, credit);
      /* D59: how far the rate is from the bound it crosses (or from the lower bound when inside). */
      /* D82: every fragment goes through T(), and the sentence is written again when the language changes. */
      var gap = res.code === 1 ? T("; {0} pp below the lower bound", [fixed(res.lower - v.rate, 2)]) : res.code === 2 ?
        T("; {0} pp above the upper bound", [fixed(v.rate - res.upper, 2)]) : res.code === 3 ? T("; {0} pp above the lower bound", [fixed(v.rate - res.lower, 2)]) : "";
      var bounds = T("Corridor: {0}–{1}%", [fixed(res.lower, 2), fixed(res.upper, 2)]);
      /* Without partner data the verdict would rest on assumed partner rates: only the bounds are shown (D42). */
      byId("corridor-out").textContent = !partnerData ? bounds + T(". Illustration with your assumptions; no partner data") +
        (missingPartners ? T(" for {0}", [missingPartners]) : "") + "." :
        bounds + T("; real differential to Russia {0} pp, to China {1} pp; ", [fixed(res.differentials["Russia"], 2),
        fixed(res.differentials["China"], 2)]) + T(res.label) + gap + ".";
    };
    if (document.addEventListener) { document.addEventListener("monetarot:lang", function () { redrawCorridor(); }); }
    for (var n = 0; n < ids.length; n++) {
      var input = byId("c-" + ids[n]);
      input.value = input.defaultValue;  /* start from the values in the page (current NBK rate), not a value the browser restored */
      input.addEventListener("input", redrawCorridor);
    }
    redrawCorridor();
  }

  var select = byId("asof-t");
  if (select) {
    var show = function () {
      var blocks = document.querySelectorAll(".asof");
      for (var j = 0; j < blocks.length; j++) { blocks[j].hidden = blocks[j].getAttribute("data-t") !== select.value; }
    };
    select.addEventListener("change", show); select.value = select.options[select.options.length - 1].value; show();
  }

  /* Clickable numbers (D54): each data-ledger number opens its evidence-ledger row. The per-page index
     (data/sources-<page>.json) is fetched on the first click only; opened from a file, the window shows the id, the
     value on the page and the link to the CSV. */
  if (typeof document.addEventListener !== "function" || typeof document.querySelector !== "function") { return; }
  var el = function (tag, text, cls) {
    var node = document.createElement(tag);
    if (text) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  };
  var current = document.querySelector('nav a[aria-current="page"]');
  var indexUrl = "data/sources-" + (current ? current.getAttribute("href") : "index.html").replace(/\.html$/, "") + ".json";
  var csvUrl = "data/evidence_ledger.csv", sourceIndex = null, loading = null, pop = null, opener = null;
  var clickable = function (root) {
    var nums = (root || document).querySelectorAll("[data-ledger]"), i;
    for (i = 0; i < nums.length; i++) {
      /* chart marks (SVG) open the window by click; keyboard users reach the same numbers in the tables and readouts */
      if (!nums[i].ownerSVGElement && (" " + nums[i].className + " ").indexOf(" src-link ") < 0) {
        nums[i].className += " src-link";
        nums[i].setAttribute("tabindex", "0");
        nums[i].setAttribute("role", "button");
        nums[i].setAttribute("aria-haspopup", "dialog");
        nums[i].setAttribute("title", "Show source");
      }
    }
  };
  var loadIndex = function (done) {
    if (sourceIndex) { done(sourceIndex); return; }
    if (!window.fetch || location.protocol === "file:") {
      done(null, "Source details need the page to be opened over http(s); from a file only the id and the value are shown.");
      return;
    }
    if (!loading) {
      loading = fetch(indexUrl).then(function (r) { if (!r.ok) { throw new Error("HTTP " + r.status); } return r.json(); });
    }
    loading.then(function (data) { sourceIndex = data; done(data); },
      function (e) { loading = null; done(null, "Source details could not be loaded (" + e.message + "). The CSV below has every row."); });
  };
  var closePop = function () {
    if (pop && !pop.hidden) { pop.hidden = true; if (opener) { opener.focus(); } opener = null; }
  };
  var place = function (target) {
    var r = target.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight;
    var left = Math.max(8, Math.min(r.left, vw - pop.offsetWidth - 8)), top = r.bottom + 6;
    if (top + pop.offsetHeight > vh - 8) { top = Math.max(8, r.top - pop.offsetHeight - 6); }
    pop.style.left = left + "px";
    pop.style.top = top + "px";
  };
  var openPop = function (target) {
    var id = target.getAttribute("data-ledger");
    if (!pop) {
      pop = el("div", "", "src-pop");
      pop.id = "src-pop";
      pop.setAttribute("role", "dialog");
      pop.setAttribute("aria-labelledby", "src-pop-title");
      pop.hidden = true;
      document.body.appendChild(pop);
      document.addEventListener("keydown", function (e) { if (e.key === "Escape" || e.keyCode === 27) { closePop(); } });
      document.addEventListener("mousedown", function (e) {
        var onNumber = e.target.closest && e.target.closest("[data-ledger]");
        if (!pop.hidden && !pop.contains(e.target) && !onNumber) { closePop(); }
      });
    }
    opener = target;
    pop.innerHTML = "";
    var head = el("div", "", "src-head"), title = el("p", "Source of this number", "src-title"), close = el("button", "Close", "src-close");
    title.id = "src-pop-title";
    close.type = "button";
    close.setAttribute("aria-label", "Close the source window");
    close.addEventListener("click", closePop);
    head.appendChild(title);
    head.appendChild(close);
    var list = el("dl"), note = el("p", "Loading the source details ...", "caption");
    var add = function (label, value) { list.appendChild(el("dt", label)); list.appendChild(el("dd", value)); };
    add("Ledger id", id);
    add("Shown on the page", target.getAttribute("data-shown") || target.textContent);
    var link = el("a", "Download the full evidence ledger (CSV)");
    link.href = csvUrl;
    link.setAttribute("download", "");
    pop.appendChild(head);
    pop.appendChild(list);
    pop.appendChild(note);
    pop.appendChild(link);
    pop.hidden = false;
    place(target);
    close.focus();
    loadIndex(function (data, problem) {
      if (opener !== target) { return; }
      var row = data ? sourceRow(data, id) : null, labels, k;
      if (!row) {
        note.textContent = problem || "This id is not in the source index of this page; the CSV below has every row.";
      } else {
        note.parentNode.removeChild(note);
        labels = {value: "Value", source: "Source", retrieved: "Retrieved", transformation: "Transformation", script: "Script", used_in: "Used in"};
        for (k = 0; k < data.fields.length; k++) { add(labels[data.fields[k]] || data.fields[k], row[data.fields[k]]); }
        add("Trace it", "python run.py trace " + id);
      }
      place(target);
    });
  };
  clickable();
  document.addEventListener("click", function (e) {
    var target = e.target.closest ? e.target.closest("[data-ledger]") : null;
    if (!target) { return; }
    e.preventDefault();
    if (pop && !pop.hidden && opener === target) { closePop(); } else { openPop(target); }
  });
  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (t && t.getAttribute && t.getAttribute("data-ledger") && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); openPop(t); }
  });

  var reduced = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var press = function (buttons, chosen) { for (var j = 0; j < buttons.length; j++) { buttons[j].setAttribute("aria-pressed", buttons[j] === chosen ? "true" : "false"); } };
  var all = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  /* D92: the caption states the conclusion of a chart; it describes the chart for a screen reader in every language. */
  all("figure > figcaption").forEach(function (c, i) {
    c.id = c.id || "cap-" + i;
    all("svg[role]", c.parentNode).forEach(function (s) { s.setAttribute("aria-describedby", c.id); });
  });
  var unhide = function (sel, root) { all(sel, root).forEach(function (n) { n.hidden = false; }); };

  /* Shared tooltip for chart bars and probability rows (D56): text from the element's data-tip, i.e. values already shown. */
  var tip = el("div", "", "chart-tip");
  tip.setAttribute("aria-hidden", "true");
  tip.hidden = true;
  document.body.appendChild(tip);
  var showTip = function (text, x, y) {
    tip.textContent = text;
    tip.hidden = false;
    var vw = document.documentElement.clientWidth;
    tip.style.left = Math.max(8, Math.min(x + 12, vw - tip.offsetWidth - 8)) + "px";
    tip.style.top = Math.max(8, y - tip.offsetHeight - 10) + "px";
  };
  var hideTip = function () { tip.hidden = true; };
  var tipFor = function (e) {
    var t = e.target.closest ? e.target.closest("[data-tip]") : null;
    if (!t) { return; }
    var r = t.getBoundingClientRect();
    showTip(t.getAttribute("data-tip"), e.clientX || r.left, e.clientY || r.top);
  };
  document.addEventListener("mouseover", tipFor);
  document.addEventListener("focusin", tipFor);
  document.addEventListener("mouseout", function (e) { if (e.target.closest && e.target.closest("[data-tip]")) { hideTip(); } });
  document.addEventListener("focusout", hideTip);

  /* A. Track record of the score (D54 slider, D56 chart): the chart is redrawn from the stored series in the page. */
  var trackBox = byId("track-slider");
  if (trackBox) {
    var pos = byId("tr-pos"), outBox = byId("tr-out"), tdata = null, fig = byId("track-record"), svg = fig ? fig.querySelector("svg") : null;
    try { tdata = JSON.parse(byId("track-json").textContent); } catch (err) { tdata = null; }
    trackBox.hidden = false;
    if (!tdata || !svg) {
      pos.disabled = true;
      outBox.textContent = "The date slider could not read its data; the chart above shows every decision.";
    } else {
      var NS = "http://www.w3.org/2000/svg", C = tdata.colors, W = 640, H = 300, LEFT = 44, RIGHT = 10, TOP = 14, BOTTOM = 34;
      var NAMES = {"-1": "Decrease", "0": "Hold", "1": "Increase"}, range = "all", firstDraw = true, xOf = null, shown = [];
      var dayOf = function (s) { var q = s.split("-"); return Date.UTC(+q[0], +q[1] - 1, +q[2]) / 864e5; };
      var days = tdata.dates.map(dayOf);
      var yOf = function (v) { return TOP + (H - TOP - BOTTOM) * (1.05 - v) / 2.1; };
      var mk = function (tag, attrs, text) {
        var node = document.createElementNS(NS, tag), k;
        for (k in attrs) { if (attrs.hasOwnProperty(k)) { node.setAttribute(k, attrs[k]); } }
        if (text) { node.textContent = text; }
        return node;
      };
      var num = function (id, text) { var s = el("span", text, "num"); s.setAttribute("data-ledger", id); return s; };
      var line = function (label, parts) {
        var p = el("p"), j;
        p.appendChild(el("strong", label + ": "));
        for (j = 0; j < parts.length; j++) { p.appendChild(typeof parts[j] === "string" ? document.createTextNode(parts[j]) : parts[j]); }
        outBox.appendChild(p);
      };
      var showTrack = function () {
        var i = parseInt(pos.value, 10), r = trackReadout(tdata, i), s = tdata.stored, cursor = byId("tr-cursor");
        var dot = svg.querySelector('.tr-dot[data-i="' + i + '"]');
        if (cursor) {
          cursor.setAttribute("visibility", dot ? "visible" : "hidden");
          if (dot) { cursor.setAttribute("x1", dot.getAttribute("cx")); cursor.setAttribute("x2", dot.getAttribute("cx")); }
        }
        pos.setAttribute("aria-valuetext", trackValueText(tdata, i));
        outBox.innerHTML = "";
        line("Decision", [shortDate(r.date)]);
        line("Score", [num("dashboard:track_record/score/" + i, r.score)]);
        line("The NBK decided", [r.decision]);
        line("Sample", [r.sample]);
        if (r.stored) {
          line("Model probabilities", ["cut ", num("dashboard:probabilities/Decrease", pct1(s.p.Decrease)), ", hold ",
            num("dashboard:probabilities/Hold", pct1(s.p.Hold)), ", hike ", num("dashboard:probabilities/Increase", pct1(s.p.Increase))]);
          line("95% band of the score", [num("dashboard:band/0", signed(s.band[0], 3)), " to ", num("dashboard:band/1", signed(s.band[1], 3))]);
        } else {
          line("Model probabilities and 95% band", ["not stored for this date"]);
        }
        clickable(outBox);
      };
      var drawTrack = function () {
        var last = tdata.dates[tdata.dates.length - 1].split("-"), back = range === "3y" ? 3 : (range === "12m" ? 1 : null);
        var from = back === null ? -Infinity : Date.UTC(+last[0] - back, +last[1] - 1, +last[2]) / 864e5, i, k, v;
        shown = [];
        for (i = 0; i < days.length; i++) { if (days[i] >= from) { shown.push(i); } }
        var x0 = days[shown[0]], x1 = Math.max(days[shown[shown.length - 1]], x0 + 1);
        xOf = function (d) { return LEFT + (W - LEFT - RIGHT) * (d - x0) / (x1 - x0); };
        all("svg > :not(title)", fig).forEach(function (n) { n.parentNode.removeChild(n); });
        var g = mk("g", {"class": "tr-plot"}), hs = Math.max(dayOf(tdata.holdout_start), x0);
        if (hs <= x1) { g.appendChild(mk("rect", {x: xOf(hs), y: TOP, width: xOf(x1) - xOf(hs), height: H - TOP - BOTTOM, fill: C.shade})); }
        g.appendChild(mk("line", {x1: LEFT, y1: yOf(0), x2: W - RIGHT, y2: yOf(0), stroke: C.axis, "stroke-dasharray": "4 4"}));
        g.appendChild(mk("line", {x1: LEFT, y1: TOP, x2: LEFT, y2: H - BOTTOM, stroke: C.axis}));
        for (v = -1; v <= 1; v += 0.5) { g.appendChild(mk("text", {x: LEFT - 4, y: yOf(v) + 4, "text-anchor": "end", "font-size": 11, fill: C.label}, signed(v, 1))); }
        var y0 = new Date(x0 * 864e5).getUTCFullYear(), y1 = new Date(x1 * 864e5).getUTCFullYear(), years = [];
        for (k = y0 + 1; k <= y1; k++) { years.push(k); }
        if (years.length >= 2) {
          var step = years.length > 5 ? 2 : 1;
          for (k = step - 1; k < years.length; k += step) {
            g.appendChild(mk("text", {x: xOf(Date.UTC(years[k], 0, 1) / 864e5), y: H - 12, "text-anchor": "middle", "font-size": 11, fill: C.label}, String(years[k])));
          }
        } else {
          for (k = 0; k < 2; k++) {
            var d = tdata.dates[shown[k === 0 ? 0 : shown.length - 1]];
            g.appendChild(mk("text", {x: xOf(dayOf(d)), y: H - 12, "text-anchor": k === 0 ? "start" : "end", "font-size": 11, fill: C.label}, shortDate(d)));
          }
        }
        var path = shown.map(function (j, n) { return (n ? "L" : "M") + xOf(days[j]).toFixed(1) + "," + yOf(tdata.score[j]).toFixed(1); }).join(" ");
        var curve = mk("path", {d: path, fill: "none", stroke: C.line, "stroke-width": 2, "class": "tr-line"});
        g.appendChild(curve);
        shown.forEach(function (j) {
          var a = tdata.actual[j], cx = xOf(days[j]), cy = yOf(a), name = NAMES[String(a)];
          var shape = a === 1 ? mk("path", {d: "M" + cx + "," + (cy - 5) + " L" + (cx + 4.5) + "," + (cy + 3) + " L" + (cx - 4.5) + "," + (cy + 3) + " Z"}) :
            (a === -1 ? mk("path", {d: "M" + cx + "," + (cy + 5) + " L" + (cx + 4.5) + "," + (cy - 3) + " L" + (cx - 4.5) + "," + (cy - 3) + " Z"}) :
              mk("rect", {x: cx - 3, y: cy - 3, width: 6, height: 6}));
          shape.setAttribute("fill", C[name]);
          shape.setAttribute("class", "m-" + name);
          g.appendChild(shape);
        });
        shown.forEach(function (j) {
          g.appendChild(mk("circle", {cx: xOf(days[j]).toFixed(1), cy: yOf(tdata.score[j]).toFixed(1), r: 3.5, fill: C.line, "class": "tr-dot",
            "data-i": j, "data-ledger": "dashboard:track_record/score/" + j, "data-shown": signed(tdata.score[j], 3)}));
        });
        g.appendChild(mk("line", {id: "tr-hover", y1: TOP, y2: H - BOTTOM, stroke: C.axis, "stroke-width": 1, visibility: "hidden", "pointer-events": "none"}));
        g.appendChild(mk("line", {id: "tr-cursor", x1: 0, y1: TOP, x2: 0, y2: H - BOTTOM, stroke: C.ink, "stroke-width": 1.5, "stroke-dasharray": "3 3", visibility: "hidden", "pointer-events": "none"}));
        svg.appendChild(g);
        // D57: no draw-in of the line on first view; a redraw after a range change fades in over 120 ms (CSS .tr-plot).
        if (!reduced && !firstDraw) {
          g.style.opacity = "0";
          window.requestAnimationFrame(function () { g.style.opacity = "1"; });
        }
        firstDraw = false;
        showTrack();
      };
      all("[data-range]", trackBox).forEach(function (b, n, list) {
        b.addEventListener("click", function () { range = b.getAttribute("data-range"); press(list, b); drawTrack(); });
      });
      all("[data-class]", trackBox).forEach(function (b) {
        b.addEventListener("click", function () {
          var on = b.getAttribute("aria-pressed") !== "true";
          b.setAttribute("aria-pressed", on ? "true" : "false");
          svg.classList.toggle("hide-" + b.getAttribute("data-class"), !on);
        });
      });
      fig.style.position = "relative";
      svg.style.touchAction = "pan-y";
      var hover = function (e) {
        if (!xOf || !svg.getScreenCTM()) { return; }
        var pt = svg.createSVGPoint(), best = null, gap = Infinity;
        pt.x = e.clientX; pt.y = e.clientY;
        var sx = pt.matrixTransform(svg.getScreenCTM().inverse()).x;
        shown.forEach(function (j) { var dd = Math.abs(xOf(days[j]) - sx); if (dd < gap) { gap = dd; best = j; } });
        if (best === null) { return; }
        var hl = byId("tr-hover"), r = trackReadout(tdata, best);
        hl.setAttribute("x1", xOf(days[best])); hl.setAttribute("x2", xOf(days[best])); hl.setAttribute("visibility", "visible");
        showTip(shortDate(r.date) + ": score " + r.score + "; the NBK decided: " + r.decision, e.clientX, e.clientY);
      };
      svg.addEventListener("pointermove", hover);
      svg.addEventListener("pointerdown", hover);
      svg.addEventListener("pointerleave", function () { var hl = byId("tr-hover"); if (hl) { hl.setAttribute("visibility", "hidden"); } hideTip(); });
      pos.addEventListener("input", showTrack);
      drawTrack();
    }
  }

  /* B. Probability bars of the next decisions (D56): overlay of round 2 on round 1 (D57: the bars no longer grow into view). */
  var roundBox = byId("round-cards");
  if (roundBox) {
    var fills = all(".probability-fill", roundBox);
    fills.forEach(function (f) { f.setAttribute("data-w", f.style.width); });
    all(".probability-row", roundBox).forEach(function (row) {
      var label = row.querySelector(".probability-label"), value = row.querySelector(".probability-value"), ci = row.querySelector(".probability-interval");
      row.setAttribute("data-tip", (label ? label.textContent.replace(/^\W+/, "") : "") + ": " + (value ? value.textContent : "") + (ci ? " (" + ci.textContent + ")" : ""));
    });
    var layout = byId("round-layout");
    if (layout && byId("round-2")) {
      layout.hidden = false;
      var layoutButtons = all("button", layout), note = el("p", "Overlay: filled bars are round 1, outlined bars are round 2.", "caption");
      note.hidden = true;
      layout.appendChild(note);
      layoutButtons.forEach(function (b) {
        b.addEventListener("click", function () {
          var overlay = b.getAttribute("data-layout") === "overlay";
          press(layoutButtons, b);
          if (overlay && !roundBox.querySelector(".probability-ghost")) {
            var second = all("#round-2 .probability-fill", roundBox);
            all("#round-1 .probability-track", roundBox).forEach(function (track, k) {
              var ghost = el("span", "", "probability-ghost");
              ghost.style.width = second[k] ? second[k].getAttribute("data-w") : "0%";
              track.appendChild(ghost);
            });
          }
          roundBox.classList.toggle("overlay", overlay);
          note.hidden = !overlay;
        });
      });
    }
  }

  /* C1. Factor effects: sort by model order, size or name (D56). */
  var fx = byId("fx-chart");
  if (fx) {
    unhide(".chart-tools", fx);
    var fxRows = all(".fx-row", fx), slots = fxRows.map(function (r) { return parseFloat(r.style.transform.split(",")[1]); }).sort(function (a, b) { return a - b; });
    var sortButtons = all("[data-sort]", fx);
    sortButtons.forEach(function (b) {
      b.addEventListener("click", function () {
        var key = b.getAttribute("data-sort"), order = fxRows.slice(0);
        order.sort(function (a, c) {
          if (key === "size") { return parseFloat(c.getAttribute("data-size")) - parseFloat(a.getAttribute("data-size")); }
          if (key === "name") { return a.getAttribute("data-name") < c.getAttribute("data-name") ? -1 : 1; }
          return parseInt(a.getAttribute("data-slot"), 10) - parseInt(c.getAttribute("data-slot"), 10);
        });
        order.forEach(function (r, k) { r.style.transform = "translate(0px," + slots[k] + "px)"; });
        press(sortButtons, b);
      });
    });
  }

  /* C2. Frozen model against one extended model (D56). */
  var ovb = byId("ovb-toggle");
  if (ovb) {
    unhide(".chart-tools", ovb);
    var specButtons = all("[data-spec]", ovb.querySelector(".chart-tools"));
    var pickSpec = function (spec) {
      all(".ovb-row, .ovb-readout", ovb).forEach(function (n) {
        var keep = n.getAttribute("data-spec") === "frozen" || n.getAttribute("data-spec") === spec;
        n.style.display = keep ? "" : "none";
      });
      press(specButtons, specButtons.filter(function (b) { return b.getAttribute("data-spec") === spec; })[0]);
    };
    specButtons.forEach(function (b) { b.addEventListener("click", function () { pickSpec(b.getAttribute("data-spec")); }); });
    if (specButtons.length) { pickSpec(specButtons[0].getAttribute("data-spec")); }
  }

  /* C3. Click panel with the RMSE ratio and the Diebold-Mariano test (D56). */
  var hpButton = byId("holdout-toggle"), hpPanel = byId("holdout-panel");
  if (hpButton && hpPanel) {
    hpButton.hidden = false;
    hpPanel.hidden = true;
    hpButton.setAttribute("aria-expanded", "false");
    hpButton.addEventListener("click", function () {
      var open = hpPanel.hidden;
      hpPanel.hidden = !open;
      hpButton.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* D. Corridor band over time: follows the premium and cap sliders; what-if arithmetic on stored series (D56). */
  var cbData = byId("cb-json"), band = byId("cb-band");
  if (cbData && band && byId("c-prem") && byId("c-cap")) {
    var cb = JSON.parse(cbData.textContent), gm = cb.geom, nb = cb.months.length;
    var bx = function (i) { return gm[2] + (gm[0] - gm[2] - gm[3]) * i / (nb - 1); };
    var by = function (v) { return gm[4] + (gm[1] - gm[4] - gm[5]) * (cb.hi - v) / (cb.hi - cb.lo); };
    var redrawBand = function () {
      var prem = parseFloat(byId("c-prem").value), cap = parseFloat(byId("c-cap").value), up = [], lowPts = [], below = 0, above = 0, i;
      for (i = 0; i < nb; i++) {
        up.push(bx(i).toFixed(1) + "," + by(cb.base[i] + cap).toFixed(1));
        lowPts.unshift(bx(i).toFixed(1) + "," + by(cb.base[i] + prem).toFixed(1));
        if (cb.rate[i] < cb.base[i] + prem) { below += 1; } else if (cb.rate[i] > cb.base[i] + cap) { above += 1; }
      }
      band.setAttribute("d", "M" + up.join(" L") + " L" + lowPts.join(" L") + " Z");
      var lastRate = cb.rate[nb - 1], side = lastRate < cb.base[nb - 1] + prem ? "below the band" : (lastRate > cb.base[nb - 1] + cap ? "above the band" : "inside the band");
      byId("cb-out").textContent = "What-if on stated assumptions, not a model estimate: with a premium of " + fixed(prem, 2) + " pp and a cap of " +
        fixed(cap, 2) + " pp (your assumptions), the NBK rate is below the band in " + below + " of " + nb + " months, inside in " +
        (nb - below - above) + " and above in " + above + "; in " + cb.months[nb - 1] + " it is " + side + ".";
    };
    byId("c-prem").addEventListener("input", redrawBand);
    byId("c-cap").addEventListener("input", redrawBand);
    redrawBand();
  }

  /* E. Sortable, filterable tables and the countdown to a pending decision (D56). */
  all("table.sortable").forEach(function (table) {
    var body = table.tBodies[0];
    all("thead th", table).forEach(function (th, col) {
      var b = el("button", th.textContent, "th-sort");
      b.type = "button";
      th.textContent = "";
      th.appendChild(b);
      th.setAttribute("aria-sort", "none");
      b.addEventListener("click", function () {
        var dir = th.getAttribute("aria-sort") === "ascending" ? -1 : 1, rows = all("tr", body);
        var key = function (r) { var s = r.cells[col] ? r.cells[col].textContent.trim() : ""; var nf = langCur && langCur.ui.num; var f = parseFloat(nf ? s.split(nf[1]).join("").replace(nf[0], ".") : s); return isNaN(f) || !/^[-+]?\d/.test(s) ? s.toLowerCase() : f; };
        rows.sort(function (a, c) { var x = key(a), y = key(c); return (x < y ? -1 : x > y ? 1 : 0) * dir; });
        rows.forEach(function (r) { body.appendChild(r); });
        all("thead th", table).forEach(function (h) { h.setAttribute("aria-sort", "none"); });
        th.setAttribute("aria-sort", dir === 1 ? "ascending" : "descending");
      });
    });
  });
  all("input[data-filter]").forEach(function (input) {
    input.parentNode.hidden = false;
    var table = byId(input.getAttribute("data-filter"));
    input.addEventListener("input", function () {
      var q = input.value.toLowerCase();
      all("tbody tr", table).forEach(function (r) { r.hidden = q !== "" && r.textContent.toLowerCase().indexOf(q) < 0; });
    });
  });
  all(".countdown[data-target]").forEach(function (span) {
    var now = new Date(), today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5;
    var q = span.getAttribute("data-target").split("-"), left = Date.UTC(+q[0], +q[1] - 1, +q[2]) / 864e5 - today;
    span.textContent += left > 0 ? "; " + left + (left === 1 ? " day" : " days") + " to go (counted in your browser)" :
      "; the date has passed and the outcome is not in the data yet";
  });

  /* F1, F4. Read-more cards: the first sentence stays, the rest opens on request (D56). */
  all("p.read-card").forEach(function (p, k) {
    var rest = p.querySelector(".card-rest");
    if (!rest) { return; }
    rest.id = rest.id || "card-rest-" + k;
    var b = el("button", "Read more", "read-more");
    b.type = "button";
    b.setAttribute("aria-expanded", "false");
    b.setAttribute("aria-controls", rest.id);
    rest.hidden = true;
    p.appendChild(b);
    b.addEventListener("click", function () {
      var open = rest.hidden;
      rest.hidden = !open;
      b.setAttribute("aria-expanded", open ? "true" : "false");
      b.textContent = open ? "Show less" : "Read more";
    });
  });

  /* F2. Pipeline: one stage open at a time (D56). */
  var nodes = all(".pipe-node");
  if (nodes.length) {
    var openStage = function (node) {
      nodes.forEach(function (b) {
        var on = b === node && b.getAttribute("aria-expanded") !== "true";
        b.setAttribute("aria-expanded", on ? "true" : "false");
        byId(b.getAttribute("aria-controls")).hidden = !on;
      });
    };
    nodes.forEach(function (b) { b.setAttribute("aria-expanded", "false"); byId(b.getAttribute("aria-controls")).hidden = true; });
    nodes.forEach(function (b) { b.addEventListener("click", function () { openStage(b); }); });
  }

  /* F6. Glossary tips stay on screen; Esc closes the one in focus (D56). */
  all(".gloss").forEach(function (g) {
    var place = function () {
      var t = g.querySelector(".gloss-tip"), vw = document.documentElement.clientWidth;
      g.classList.remove("gloss-closed");
      t.style.left = "0px";
      var r = t.getBoundingClientRect();
      if (r.right > vw - 8) { t.style.left = (vw - 8 - r.right) + "px"; }
    };
    g.addEventListener("mouseenter", place);
    g.addEventListener("focus", place);
    g.addEventListener("keydown", function (e) { if (e.key === "Escape") { g.classList.add("gloss-closed"); } });
  });

  /* D61. Story view and Full view (home page). The inline script sets the class "story" on html before the page paints;
     Story view hides the blocks marked .detail on screen. The choice is kept in localStorage when storage works. */
  var views = all(".view-switch button"), root = document.documentElement, VIEW_KEY = "monetarot-view";
  if (views.length) {
    var toggles = all("button.details-toggle");
    var parts = function (b) {
      var out = [];
      b.getAttribute("aria-controls").split(" ").forEach(function (id) {
        var box = byId(id);
        if (box) { out = out.concat(id === "overview" ? [box] : all(".detail", box)); }
      });
      return out;
    };
    var setOpen = function (b, open) {
      parts(b).forEach(function (x) { x.classList.toggle("open", open); });
      b.setAttribute("aria-expanded", open ? "true" : "false");
      b.textContent = b.getAttribute("data-labels").split("|")[open ? 1 : 0];
    };
    var setView = function (v, keep) {
      root.classList.toggle("story", v === "story");
      views.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-view") === v ? "true" : "false"); });
      if (keep) { try { localStorage.setItem(VIEW_KEY, v); } catch (e) { /* storage blocked: the choice lasts for this page */ } }
    };
    views[0].parentNode.hidden = false;
    views.forEach(function (b) { b.addEventListener("click", function () { setView(b.getAttribute("data-view"), true); }); });
    toggles.forEach(function (b) {
      b.hidden = false;
      b.addEventListener("click", function () { setOpen(b, b.getAttribute("aria-expanded") !== "true"); });
    });
    setView(root.classList.contains("story") ? "story" : "full", false);
    /* A link to a block that Story view hides opens the details of its step. */
    var reveal = function () {
      var t = location.hash.length > 1 ? byId(location.hash.slice(1)) : null;
      if (!t || !root.classList.contains("story")) { return; }
      toggles.forEach(function (b) {
        if (parts(b).some(function (x) { return x.contains(t); })) { setOpen(b, true); t.scrollIntoView(); }
      });
    };
    reveal();
    window.addEventListener("hashchange", reveal);
  }

  /* F7. "On this page": highlight the section in view (D56). */
  var onLinks = all("nav.onpage:not([data-side]) a");  /* D79: the side lists of the other pages follow the scroll below */
  if (onLinks.length && window.IntersectionObserver) {
    /* D60: on the home page the list is the story rail: "Step n of 7" follows the scroll (created here, so absent without JS). */
    var steps = all('section[id^="step-"]').length, railPos = steps ? el("p", "", "rail-pos") : null;
    if (railPos) { railPos.setAttribute("aria-live", "polite"); document.querySelector("nav.onpage").appendChild(railPos); }
    var spy = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) { return; }
        var m = /^step-(\d+)$/.exec(e.target.id);
        if (railPos) { railPos.textContent = m ? "Step " + m[1] + " of " + steps : ""; }
        onLinks.forEach(function (a) { if (a.getAttribute("href") === "#" + e.target.id) { a.setAttribute("aria-current", "true"); } else { a.removeAttribute("aria-current"); } });
      });
    }, {rootMargin: "0px 0px -70% 0px"});
    onLinks.forEach(function (a) { var t = byId(a.getAttribute("href").slice(1)); if (t) { spy.observe(t); } });
  }
  /* D79. The way back. The Top button shows after about one screen of scrolling and returns to the top: smooth, but at once
     under reduced motion or while motion is paused; focus moves to the main content. The side "On this page" list is open
     on wide screens and folded on narrow ones, and folds again after a link is chosen there. */
  var toTop = document.querySelector(".to-top");
  if (toTop) {
    var showTop = function () { toTop.hidden = (window.pageYOffset || document.documentElement.scrollTop) < window.innerHeight; };
    window.addEventListener("scroll", showTop, {passive: true});
    showTop();
    toTop.addEventListener("click", function () {
      var calm = reduced || document.documentElement.classList.contains("motion-paused");
      window.scrollTo({top: 0, behavior: calm ? "auto" : "smooth"});
      var mainBox = byId("main");
      if (mainBox) { mainBox.setAttribute("tabindex", "-1"); mainBox.focus({preventScroll: true}); }
    });
  }
  var sideBox = document.querySelector(".onpage-box");
  if (sideBox && window.matchMedia) {
    var wideView = window.matchMedia("(min-width: 72rem)");
    var foldSide = function () { sideBox.open = wideView.matches; };
    foldSide();
    if (wideView.addEventListener) { wideView.addEventListener("change", foldSide); }
    all("a", sideBox).forEach(function (a) { a.addEventListener("click", function () { if (!wideView.matches) { sideBox.open = false; } }); });
    /* The section in view: the last listed heading above 30% of the window, so a long jump also marks the right one. */
    var sideLinks = all("a", sideBox), sideTicking = false;
    var markSide = function () {
      sideTicking = false;
      var line = window.innerHeight * 0.3, on = null;
      sideLinks.forEach(function (a) { var t = byId(a.getAttribute("href").slice(1)); if (t && t.getBoundingClientRect().top <= line) { on = a; } });
      sideLinks.forEach(function (a) { if (a === on) { a.setAttribute("aria-current", "true"); } else { a.removeAttribute("aria-current"); } });
    };
    window.addEventListener("scroll", function () { if (!sideTicking) { sideTicking = true; window.requestAnimationFrame(markSide); } }, {passive: true});
    markSide();
  }
  /* D63. Motion with meaning. One header button pauses or plays every animation; motion starts off under
     prefers-reduced-motion and the choice is kept in localStorage inside try/catch. The needle swings once and the ring
     draws in once when they come into view; the orbits and the ring tick turn in CSS; the pipeline highlight steps here.
     Nothing in this block reads or changes a number: the SVGs already hold their final, stored state. */
  var movers = all("[data-motion]"), motionBtn = document.querySelector(".motion-toggle"), docEl = document.documentElement;
  /* D82: on a page without motion the button stays hidden, but its label still follows the language. */
  if (motionBtn && !movers.length) { document.addEventListener("monetarot:lang", function () { motionBtn.textContent = T("Pause motion"); }); }
  if (movers.length && motionBtn) {
    var MOTION_KEY = "monetarot-motion", savedMotion = null;
    try { savedMotion = localStorage.getItem(MOTION_KEY); } catch (e) { savedMotion = null; }
    var playing = savedMotion ? savedMotion === "on" : !reduced;
    var setMotion = function (on, keep) {
      playing = on;
      if (on) { docEl.classList.add("motion-on"); if (reduced) { docEl.classList.add("motion-user"); } }
      docEl.classList.toggle("motion-paused", !on);
      motionBtn.textContent = T(on ? "Pause motion" : "Play motion");  /* T(): the D65 language switch */
      if (keep) { try { localStorage.setItem(MOTION_KEY, on ? "on" : "off"); } catch (e) { /* storage blocked: this page only */ } }
    };
    motionBtn.hidden = false;
    motionBtn.addEventListener("click", function () { setMotion(!playing, true); });
    document.addEventListener("monetarot:lang", function () { motionBtn.textContent = T(playing ? "Pause motion" : "Play motion"); });
    setMotion(playing, false);
    /* The gauge and the ring: prepared (needle at -1, ring empty) only while motion plays, then released once in view. */
    var dialBoxes = all(".dial[data-motion]");
    if (playing && window.IntersectionObserver) {
      dialBoxes.forEach(function (d) { d.classList.add("mo-prep"); });
      var seen = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (!e.isIntersecting) { return; }
          if (!playing) { e.target.classList.remove("mo-prep"); }
          e.target.classList.add("in-view");
          seen.unobserve(e.target);
        });
      }, {threshold: 0.35});
      dialBoxes.forEach(function (d) { seen.observe(d); });
    }
    /* Pipeline ring: the highlight moves one stage every 2.5 s while motion plays and the ring is not hovered or focused;
       a click opens that stage's panel (F2) and the link jumps to it. */
    var pring = byId("pipe-ring");
    if (pring) {
      var pnodes = all(".pring-node", pring), stage = -1, held = false;
      var light = function (k) { stage = k; pnodes.forEach(function (n, j) { n.classList.toggle("is-on", j === k); }); };
      ["mouseenter", "focusin"].forEach(function (t) { pring.addEventListener(t, function () { held = true; }); });
      ["mouseleave", "focusout"].forEach(function (t) { pring.addEventListener(t, function () { held = false; }); });
      window.setInterval(function () { if (playing && !held && !document.hidden) { light((stage + 1) % pnodes.length); } }, 2500);
      pnodes.forEach(function (n, k) {
        n.addEventListener("click", function () {
          var b = document.querySelector('.pipe-node[aria-controls="' + n.getAttribute("data-target") + '"]');
          if (b && b.getAttribute("aria-expanded") !== "true") { b.click(); }
          light(k);
        });
      });
    }
    /* Partner orbit: a circle also picks its partner in the event picker (D59) before the link jumps to the table. */
    all(".orbit-planet").forEach(function (a) {
      a.addEventListener("click", function () {
        var pick = document.querySelector('#ev-picker [data-partner="' + a.getAttribute("data-partner") + '"]');
        if (pick) { pick.click(); }
      });
    });
  }

  /* D73. Opening screen: a soft glow follows the pointer over the hero, on desktop only (a fine pointer that can hover) and
     only while motion plays (html.motion-on without html.motion-paused). It moves one decorative element with a transform;
     it reads and writes no number, stores and sends nothing. */
  var heroBox = byId("hero"), heroGlow = heroBox ? heroBox.querySelector(".hero-glow") : null;
  if (heroGlow && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var glowFrame = 0, glowX = 0, glowY = 0;
    var glowLive = function () { return docEl.classList.contains("motion-on") && !docEl.classList.contains("motion-paused"); };
    heroBox.addEventListener("pointermove", function (e) {
      if (!glowLive()) { heroGlow.style.opacity = ""; return; }
      var box = heroBox.getBoundingClientRect();
      glowX = e.clientX - box.left; glowY = e.clientY - box.top;
      if (!glowFrame) {
        glowFrame = window.requestAnimationFrame(function () {
          glowFrame = 0;
          heroGlow.style.transform = "translate(" + glowX.toFixed(0) + "px, " + glowY.toFixed(0) + "px)";
          heroGlow.style.opacity = "1";
        });
      }
    });
    heroBox.addEventListener("pointerleave", function () { heroGlow.style.opacity = ""; });
  }

  /* D64. Scenario lab (home page, step 5): six sliders; the probabilities come from orderedProbabilities above, the formula
     of src/model.py, with the stored slopes and cutpoints of model-json. A what-if on stated assumptions, not a forecast:
     this block writes no number anywhere but its own readout, the dashed needle and the inner ring, and it stores and sends
     nothing. */
  var labBox = byId("scenario-lab"), labJson = byId("model-json");
  if (labBox && labJson) {
    var lm = JSON.parse(labJson.textContent), labInputs = all("input[data-lab]", labBox), labStart = labInputs.map(function (n) { return parseFloat(n.defaultValue); });
    var gaugeWi = document.querySelector("#gauge .g-whatif"), ringWi = document.querySelector("#ring .ring-whatif");
    var gaugeNote = byId("gauge-whatif"), ringNote = byId("ring-whatif"), labState = byId("lab-state");
    var LAB_CLASSES = ["Decrease", "Hold", "Increase"];
    var labStored = {}, labPut = function (id, text, live) {
      var node = byId(id);
      if (!(id in labStored)) { labStored[id] = node.innerHTML; }
      /* D86: T() writes the number in the chosen language's format (53,2 %); in English it returns it unchanged. */
      if (live) { node.textContent = T(text); } else {
        node.innerHTML = labStored[id];
        all(".num", node).forEach(function (s) { s.textContent = T(s.textContent); });
      }
    };
    var labRun = function () {
      /* A range input keeps about 15 significant digits, so an untouched slider uses its stored start value exactly. */
      var x = labInputs.map(function (n, k) { return labTouched[k] ? parseFloat(n.value) : labStart[k]; });
      var p = orderedProbabilities(lm, x), s = p.Increase - p.Decrease, start = 0;
      var moved = labInputs.filter(function (n, k) { return labTouched[k] && x[k] !== labStart[k]; });
      /* At the starting point the cells keep their stored, ledger-linked values; after a move they show the what-if. */
      labInputs.forEach(function (n, k) { labPut("lab-o-" + k, fixed(x[k], 2), moved.length); });
      LAB_CLASSES.forEach(function (c) { labPut("lab-p-" + c, pct1(p[c]), moved.length); });
      labPut("lab-score", signed(s, 3), moved.length);
      if (gaugeWi) {
        gaugeWi.setAttribute("transform", "rotate(" + (90 * Math.max(-1, Math.min(1, s))).toFixed(3) + " " + gaugeWi.getAttribute("data-c") + ")");
        gaugeWi.setAttribute("visibility", moved.length ? "visible" : "hidden");
      }
      if (ringWi) {
        LAB_CLASSES.forEach(function (c) {
          var seg = ringWi.querySelector(".ring-wi-" + c.toLowerCase());
          seg.setAttribute("stroke-dasharray", (100 * p[c]).toFixed(4) + " 100");
          seg.setAttribute("stroke-dashoffset", start ? (-100 * start).toFixed(4) : "0");
          start += p[c];
        });
        ringWi.setAttribute("visibility", moved.length ? "visible" : "hidden");
      }
      if (gaugeNote) { gaugeNote.hidden = !moved.length; gaugeNote.textContent = T("Dashed needle: what-if score {0}, not a forecast.", [signed(s, 3)]); }
      if (ringNote) {
        ringNote.hidden = !moved.length;
        ringNote.textContent = T("Inner ring: what-if {0}, not a forecast.", [LAB_CLASSES.map(function (c) { return T(c) + " " + pct1(p[c]); }).join(T(", "))]);
      }
      labState.textContent = moved.length ? T("Moved from the latest decision: {0}.", [moved.map(function (n) { return T(n.getAttribute("data-label")); }).join(T(", "))]) :
        T("Starting point: the inputs of the latest decision.");
    };
    var labTouched = labInputs.map(function () { return false; });
    labInputs.forEach(function (n, k) { n.value = n.defaultValue; n.addEventListener("input", function () { labTouched[k] = true; labRun(); }); });
    byId("lab-reset").addEventListener("click", function () {
      labInputs.forEach(function (n, k) { n.value = n.defaultValue; labTouched[k] = false; });
      labRun();
    });
    document.addEventListener("monetarot:lang", labRun);
    labBox.hidden = false;
    labRun();
  }
  /* D65. Language switch: English (default, and the only language without JavaScript), Russian and Kazakh (D84: no
     Chinese; a stored choice without a dictionary falls back to English). src/site_lang.py marks the elements in scope (data-i18n, data-i18n-at) and writes one JSON dictionary per
     language; app.js finds the elements in scope and sets their data-i18n key from their English pattern (the static
     HTML holds no key, so its tags are those of the English build); a key stands for an English pattern in which {s0}...
     are the element's children (kept as they are: ledger
     numbers, links, terms), {n0}... its numbers and {d0}... its dates, read back from the English text here, so every
     digit on screen is the same in every language. English is restored from the original nodes. The choice is kept
     in localStorage inside try/catch. Translations: AI-generated (Claude), not reviewed by a native speaker; the English
     text is authoritative (the footer says so in the chosen language). The two expressions below equal DATE_RX and
     NUM_RX in src/site_lang.py. */
  var langCur = null, langNum = null;
  function T(en, vars) {
    var s = langCur && langCur.t[en] !== undefined ? langCur.t[en] : en, i;
    for (i = 0; vars && i < vars.length; i++) { s = s.split("{" + i + "}").join(vars[i]); }
    return langCur && langNum ? langNum(s, langCur) : s;
  }
  var langBox = document.querySelector(".lang-switch");
  if (langBox && byId("i18n-en")) {
    var I18N_DATE = new RegExp("(^|[^A-Za-z0-9])(\\d{1,2}) (" + MONTHS.join("|") + ") (\\d{4})(?![A-Za-z0-9])", "g");
    var I18N_NUM = /(^|[^A-Za-z0-9])(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[+-]\d{2}:\d{2}|Z)?|\d{4}-\d{2}(?:-\d{2})?|\d+(?:[.,]\d+)*)(?![A-Za-z0-9])/g;
    var LANG_KEY = "monetarot-lang", langDicts = {}, langLive = [], langTerms = {}, langApplying = false, langNums = [];
    /* D81: the number format of the language (UI "num": decimal mark, thousands separator, per-cent sign), applied to the
       English digits: Russian and Kazakh 53,2 % (D86). Only a number with a decimal point, thousands
       commas or a per-cent sign changes; years, ISO dates, versions (1.2.3) and codes (HC0) stay as they are. */
    langNum = function (s, lang) {
      var f = lang && lang.ui && lang.ui.num;
      if (!f || f.join("") === ".,%") { return s; }
      return s.replace(/(^|[^A-Za-z0-9.,])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![A-Za-z0-9]|[.,]\d)(%?)/g, function (m, pre, num, pct) {
        if (num.indexOf(".") < 0 && num.indexOf(",") < 0 && !pct) { return m; }
        var parts = num.split(".");
        return pre + parts[0].split(",").join(f[1]) + (parts.length > 1 ? f[0] + parts[1] : "") + (pct ? f[2] : "");
      });
    };
    /* An element in scope whose own text is only numbers (a ledger figure, a table cell): its text nodes keep their
       English value and show the formatted one; back in English, or when the page code writes a new value, the English
       value is used again. */
    var langNumNode = function (x, lang) {
      Array.prototype.forEach.call(x.childNodes, function (c) {
        if (c.nodeType !== 3) { return; }
        if (c.__en === undefined || c.nodeValue !== c.__fmt) { c.__en = c.nodeValue; }
        c.__fmt = lang ? langNum(c.__en, lang) : c.__en;
        if (c.nodeValue !== c.__fmt) { c.nodeValue = c.__fmt; }
      });
    };
    var langNumOnly = function (x) {
      var own = Array.prototype.filter.call(x.childNodes, function (c) { return c.nodeType === 3; }).map(function (c) { return c.__en !== undefined && c.nodeValue === c.__fmt ? c.__en : c.nodeValue; }).join("");
      return /\d/.test(own) && !/[A-Za-z]{2}|[\u0400-\u04FF]/.test(own);  /* D82: p = 0.013 is a number with its symbol */
    };
    /* D85: English is inline (#i18n-en); another language is the script lang/<page>.<code>.js, added when the reader
       picks it, which stores its dictionary in window.MONETAROT_I18N. */
    var langDict = function (code) {
      if (code !== "en") { var g = window.MONETAROT_I18N; return (g && g[code]) || null; }
      var node = byId("i18n-" + code);
      if (!langDicts[code] && node) { try { langDicts[code] = JSON.parse(node.textContent); } catch (e) { langDicts[code] = null; } }
      return langDicts[code] || null;
    };
    var langOwn = function (nodes) {
      var s = "", k = 0;
      nodes.forEach(function (c) {
        if (c.nodeType === 1 && c.tagName.toLowerCase() !== "script") { s += "{s" + (k++) + "}"; } else if (c.nodeType === 3) { s += c.nodeValue; }
      });
      return s;
    };
    var langNorm = function (text) {
      var n = [], d = [], s = text.replace(/\s+/g, " ").replace(/^ | $/g, "");
      s = s.replace(I18N_DATE, function (m, pre, day, mon, year) { d.push([year, MONTHS.indexOf(mon), day]); return pre + "{d" + (d.length - 1) + "}"; });
      s = s.replace(I18N_NUM, function (m, pre, num) { n.push(num); return pre + "{n" + (n.length - 1) + "}"; });
      return {p: s, n: n, d: d};
    };
    /* Template -> nodes; null when a number, date or child is missing, and the element then stays English. */
    var langFill = function (tpl, info, slots, lang) {
      var out = [], re = /\{([snd])(\d+)\}|\[\[([^\]]+)\]\]/g, last = 0, txt = "", m, v;
      while ((m = re.exec(tpl))) {
        txt += tpl.slice(last, m.index);
        last = re.lastIndex;
        if (m[3]) { if (!langTerms[m[3]]) { langTerms[m[3]] = true; txt += lang.ui.term.split("{0}").join(m[3]); } continue; }
        v = m[1] === "n" ? info.n[+m[2]] : m[1] === "d" ? info.d[+m[2]] : slots[+m[2]];
        if (v === undefined) { return null; }
        if (m[1] === "n") { txt += v; } else if (m[1] === "d") {
          txt += lang.ui.date.split("{d}").join(v[2]).split("{m}").join(lang.ui.months[v[1]]).split("{y}").join(v[0]);
        } else { if (txt) { out.push(document.createTextNode(langNum(txt, lang))); txt = ""; } out.push(v); }
      }
      txt += tpl.slice(last);
      if (txt) { out.push(document.createTextNode(langNum(txt, lang))); }
      return out;
    };
    /* The key of an English pattern: 32-bit FNV-1a over its UTF-16 code units and its length in base 36, as key_of in
       src/site_lang.py. The dictionaries hold no copy of the English text; a pattern has a translation when its key is
       in them (both hold the same keys). The key is always taken from the text as it is now, so an element whose
       English the page code has changed is looked up again. */
    var langHash = function (s) {
      var h = 0x811c9dc5, i;
      for (i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0; }
      return "k" + ("0000000" + h.toString(16)).slice(-8) + s.length.toString(36);
    };
    var langKeys = null;  /* D85: the keys of the language being applied (every language file holds the same keys) */
    var langKey = function (pattern) {
      var k = langHash(pattern);
      return langKeys && langKeys.keys[k] !== undefined ? k : undefined;
    };
    var langPut = function (node, nodes) {
      while (node.firstChild) { node.removeChild(node.firstChild); }
      nodes.forEach(function (c) { node.appendChild(c); });
    };
    var langText = function (node, key, lang) {
      if (!node.__i18n) { node.__i18n = Array.prototype.slice.call(node.childNodes); }
      var orig = node.__i18n, info = langNorm(langOwn(orig)), found = langKey(info.p), tpl = lang && found ? lang.keys[found] : undefined, nodes;
      if (tpl === undefined) { langPut(node, orig); return; }
      nodes = langFill(tpl, info, orig.filter(function (c) { return c.nodeType === 1 && c.tagName.toLowerCase() !== "script"; }), lang);
      langPut(node, nodes || orig);
    };
    var langAttrs = function (node, lang) {
      node.__i18nAt = node.__i18nAt || {};
      node.getAttribute("data-i18n-at").split(";").forEach(function (pair) {
        var name = pair.split("=")[0], orig = node.__i18nAt[name], info, found, nodes = null;
        if (orig === undefined) { orig = node.__i18nAt[name] = node.getAttribute(name) || ""; }
        info = langNorm(orig);
        found = lang ? langKey(info.p) : undefined;
        if (found && lang.keys[found] !== undefined) { nodes = langFill(lang.keys[found], info, [], lang); }
        node.setAttribute(name, nodes ? nodes.map(function (c) { return c.nodeValue; }).join("") : orig);
      });
    };
    /* Find the elements in scope (the selectors of src/site_lang.py, sent in the English dictionary) while the page is
       English, and give each the key of its English pattern: data-i18n for its own text, data-i18n-at for attributes.
       An element whose pattern is not in the dictionary gets no key and stays English. */
    var langScan = function () {
      var en = langDict("en"), stamp = {}, list = [];
      langNums = [];
      all(en.scope).forEach(function (r) {
        [r].concat(all("*", r)).forEach(function (x) { if (x.__i18nScan !== stamp) { x.__i18nScan = stamp; list.push(x); } });
      });
      list.forEach(function (x) {
        if (x.closest(en.skip)) { return; }
        var key = x.hasAttribute("data-labels") ? null : langKey(langNorm(langOwn(Array.prototype.slice.call(x.childNodes))).p), at = [];
        if (key) { x.setAttribute("data-i18n", key); } else if (langNumOnly(x)) { langNums.push(x); }
        en.attrs.forEach(function (name) {
          var v = x.getAttribute(name), k = v ? langKey(langNorm(v).p) : null;
          if (k) { at.push(name + "=" + k); }
        });
        if (at.length) { x.setAttribute("data-i18n-at", at.join(";")); }
      });
    };
    var langCode = "en", langTitle = null, langWant = "en", langLoading = {};
    /* D85: add the language file once; when it has run, apply the language if it is still the one asked for (a later
       click wins). If the file cannot be loaded the page stays English and a short notice in that language says so. */
    var langFailed = function (code) {
      var en = langDict("en"), main = byId("main") || document.body, note = byId("lang-fail");
      if (!note) { note = el("p", "", "lang-note lang-fail"); note.id = "lang-fail"; note.setAttribute("role", "status"); main.insertBefore(note, main.firstChild); }
      note.textContent = (en.failed && en.failed[code]) || (en.failed && en.failed.en) || "";
      note.setAttribute("lang", code);
      note.hidden = false;
    };
    var langLoad = function (code, keep) {
      var en = langDict("en"), file = en.files && en.files[code], s;
      if (!file) { return; }
      if (langLoading[code]) { return; }
      langBox.setAttribute("aria-busy", "true");
      s = document.createElement("script");
      s.src = file;
      langLoading[code] = s;
      s.onload = function () {
        langLoading[code] = null;
        langBox.removeAttribute("aria-busy");
        if (!langDict(code)) { if (langWant === code) { langFailed(code); } return; }
        if (langWant === code) { setLang(code, keep); }
      };
      s.onerror = function () {
        langLoading[code] = null;
        langBox.removeAttribute("aria-busy");
        if (s.parentNode) { s.parentNode.removeChild(s); }
        if (langWant === code) { langFailed(code); }
      };
      document.head.appendChild(s);
    };
    /* D82: the document title, a key of the page dictionary like any other pattern. */
    var langTitleSet = function (lang) {
      if (langTitle === null) { langTitle = document.title; }
      var info = langNorm(langTitle), found = lang ? langKey(info.p) : undefined, nodes = null;
      if (found && lang.keys[found] !== undefined) { nodes = langFill(lang.keys[found], info, [], lang); }
      document.title = nodes ? nodes.map(function (c) { return c.nodeValue; }).join("") : langTitle;
    };
    var setLang = function (code, keep) {
      var lang = code === "en" ? null : langDict(code), en = langDict("en"), meta = lang || en;
      langWant = code;
      if (code !== "en" && !lang) { langLoad(code, keep); return; }  /* D85: English stays until the file is in */
      if (lang) { langKeys = lang; }
      var fail = byId("lang-fail");
      if (fail) { fail.hidden = true; }
      langApplying = true;
      if (langCode === "en" && lang) { langScan(); }
      langCur = lang;
      langCode = code;
      langTerms = {};
      all("[data-i18n], [data-i18n-at]").concat(langLive).forEach(function (node) {
        var key = node.getAttribute("data-i18n") || node.__i18nKey;
        if (key) { langText(node, key, lang); }
        if (node.hasAttribute("data-i18n-at")) { langAttrs(node, lang); }
        /* Back in English the page holds its original nodes again; forget them, so that a later change by the page
           code (in English) is what the next translation starts from. */
        if (!lang) { node.__i18n = null; node.__i18nAt = null; }
      });
      if (!lang) { langLive = []; }
      langNums.forEach(function (x) { langNumNode(x, lang); });
      all("[data-labels]").forEach(function (b) { b.textContent = b.getAttribute("data-labels").split("|")[b.getAttribute("aria-expanded") === "true" ? 1 : 0]; });
      document.documentElement.setAttribute("lang", meta.html);
      langBox.setAttribute("aria-label", meta.ui.language);
      langTitleSet(lang);
      all("button", langBox).forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-lang") === code ? "true" : "false"); });
      var banner = byId("lang-banner"), note = byId("lang-note"), main = byId("main");
      if (en.ui.banner && main) {
        if (!banner) { banner = el("p", "", "box info lang-banner"); banner.id = "lang-banner"; banner.setAttribute("role", "note"); main.insertBefore(banner, main.firstChild); }
        banner.textContent = meta.ui.banner;
        banner.hidden = !lang;
      }
      var foot = document.querySelector("footer");
      if (foot) {
        if (!note) { note = el("p", "", "lang-note"); note.id = "lang-note"; foot.appendChild(note); }
        note.textContent = meta.ui.disclosure;
      }
      if (keep) { try { localStorage.setItem(LANG_KEY, code); } catch (e) { /* storage blocked: this page only */ } }
      document.dispatchEvent(new CustomEvent("monetarot:lang"));
      /* The text written here is already in the new language; only the attributes of nodes added here need their keys. */
      /* D86: a number the page code writes again here (a slider readout) gets the language's number format. */
      if (langObs) { langObs.takeRecords().forEach(function (r) {
        var t = r.target.nodeType === 1 ? r.target : r.target.parentNode, en = langDict("en");
        if (langCur && t && t.nodeType === 1 && !t.hasAttribute("data-i18n") && t.closest(en.scope) && !t.closest(en.skip) && langNumOnly(t)) {
          if (langNums.indexOf(t) < 0) { langNums.push(t); }
          langNumNode(t, langCur);
        }
        Array.prototype.forEach.call(r.addedNodes, function (a) {
          if (a.nodeType === 1) { [a].concat(all("*", a)).forEach(langAttrNew); } }); }); }
      langApplying = false;
    };
    /* Text that the older page code writes after load ("Read more", "Step 3 of 7", "0.012 vs latest") is translated
       when it appears, if its English pattern is in the dictionary. */
    /* D82: the text attributes of a node the page code adds later (the source window's close button, the "Show source"
       tooltip of a number the Scenario lab writes again when the language changes). */
    var langAttrNew = function (node) {
      var en = langDict("en"), at = [];
      if (node.nodeType !== 1 || node.hasAttribute("data-i18n-at") || !node.closest(en.scope) || node.closest(en.skip)) { return; }
      en.attrs.forEach(function (name) { var v = node.getAttribute(name), k = v ? langKey(langNorm(v).p) : null; if (k) { at.push(name + "=" + k); } });
      if (at.length) { node.setAttribute("data-i18n-at", at.join(";")); langAttrs(node, langCur); }
    };
    var langWatch = function (node) {
      var en = langDict("en");
      if (!node || node.nodeType !== 1 || !node.closest || !node.closest(en.scope) || node.closest(en.skip + ", [data-labels]")) { return; }
      var nodes = Array.prototype.slice.call(node.childNodes), marked = node.hasAttribute("data-i18n") || node.__i18nKey, key;
      key = langKey(langNorm(langOwn(nodes)).p);
      if (marked) { node.__i18n = nodes; }  /* the page code wrote new English into a translated element */
      langAttrNew(node);
      if (!key) {
        if (!marked && langNumOnly(node)) { if (langNums.indexOf(node) < 0) { langNums.push(node); } langNumNode(node, langCur); }
        return;
      }
      node.__i18n = nodes;
      if (!node.hasAttribute("data-i18n") && langLive.indexOf(node) < 0) { node.__i18nKey = key; langLive.push(node); }
      langText(node, key, langCur);
    };
    var langObs = null;
    if (window.MutationObserver) {
      langObs = new MutationObserver(function (records) {
        if (langApplying || !langCur) { return; }
        var todo = [];
        records.forEach(function (r) {
          var t = r.target.nodeType === 1 ? r.target : r.target.parentNode;
          if (todo.indexOf(t) < 0) { todo.push(t); }
          Array.prototype.forEach.call(r.addedNodes, function (a) {
            if (a.nodeType === 1) { [a].concat(all("*", a)).forEach(function (x) { if (todo.indexOf(x) < 0) { todo.push(x); } }); }
          });
        });
        langApplying = true;
        todo.forEach(langWatch);
        langApplying = false;
        langObs.takeRecords();
      });
      langObs.observe(document.body, {childList: true, characterData: true, subtree: true});
    }
    all("button", langBox).forEach(function (b) { b.addEventListener("click", function () { setLang(b.getAttribute("data-lang"), true); }); });
    langBox.hidden = false;
    var savedLang = null;
    try { savedLang = localStorage.getItem(LANG_KEY); } catch (e) { savedLang = null; }
    /* app.js runs before the footer is parsed: the first switch waits for the whole page. */
    /* D85: a stored language without a file on this site (Chinese before D84) opens the page in English. */
    var langStart = function () { var f = langDict("en").files || {}; setLang(savedLang && f[savedLang] ? savedLang : "en", false); };
    if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", langStart); } else { langStart(); }
  }
})();
