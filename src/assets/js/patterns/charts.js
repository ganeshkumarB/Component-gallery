/* Kalai Kit · charts.js · charts for data-ug="chart". MIT, no dependencies.
   Parts are found by their class suffix under the figure's block class (chart-clean__plot → __plot). The chart's data is
   its own table (__table): a row for each month, a column for each series, the number in data-v (empty for none).
   - Without this script the chart is drawn in full and its table opens.
   - Columns, stacked and line: pointing at, tapping or dragging along the plot shows that month's values in __tip and
     marks its __band. The plot is one Tab stop, a role="slider" whose value is read as “March. Web 246, App 131”:
     ← → move (following dir), Home and End jump, Esc closes the tip.
   - A __legend of two or more series becomes switches (aria-pressed). Switching one off redraws the axis for the rest;
     the last one can't be switched off.
   - Bars and donut print their values, so they need no tip and take no focus. Pointing at a slice picks out its name.
   - UGCharts.draw(figure) redraws from the table: change the numbers there first. UGCharts.set(figure, { full, labels,
     series: [[name, [numbers]]] }) writes the table for you, then draws. A number may be null for “no data”.
   - __range buttons (aria-pressed) switch the period: data-full, data-labels and data-v hold it, split by “|”; data-sub, data-change and
     data-said (the change in words) are optional. A __goal line (data-v) stays in place and marks bars that reach it.
   - Each move fires a bubbling "ug:point" on the figure, detail { index, label }; index is -1 when nothing is pointed at.
   Charts added later are wired as they arrive. UGCharts.wire(figure) sets one up by hand. */
(function () {
  "use strict";
  var SEL = '[data-ug="chart"]', NS = "http://www.w3.org/2000/svg";
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var arr = function (list) { return Array.prototype.slice.call(list); };
  var text = function (el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; };
  function el(tag, cls, t) { var e = document.createElement(tag); if (cls) e.className = cls; if (t != null) e.textContent = t; return e; }

  function ceiling(top) {
    var S = [1, 1.5, 2, 2.5, 3, 4, 5];
    for (var p = 1; ; p *= 10) for (var i = 0; i < S.length; i++) if (p * S[i] % 1 === 0 && p * S[i] * 4 >= top) return p * S[i] * 4;
  }
  function path(vals, top, close) {
    var n = vals.length, out = "", run = [];
    vals.concat([null]).forEach(function (v, i) {
      if (v !== null) { run.push([Math.floor((i + .5) * 1000 / n), Math.round(1000 - v * 1000 / top)]); return; }
      if (!run.length) return;
      out += "M" + run[0].join(" ");
      for (var k = 1; k < run.length; k++) { var a = run[k - 1], b = run[k], mid = (a[0] + b[0]) / 2; out += "C" + [mid, a[1], mid, b[1], b[0], b[1]].join(" "); }
      if (close) out += "L" + run[run.length - 1][0] + " 1000L" + run[0][0] + " 1000Z";
      run = [];
    });
    return out;
  }

  function wire(fig) {
    if (fig.__ugChart) return;
    var c = fig.classList[0], q = function (s) { return fig.querySelector("." + c + "__" + s); };
    var plot = q("plot"), area = q("area"), axis = q("axis"), table = q("table"), kind = fig.getAttribute("data-kind");
    if (!plot || !area || !table) return;
    var S = fig.__ugChart = { at: -1, off: {} }, rtl = function () { return getComputedStyle(fig).direction === "rtl"; };
    var rows = kind === "bars" || kind === "donut", tip = null, marks = null;

    function read() {
      var heads = arr(table.tHead.rows[0].cells).slice(1), trs = arr(table.tBodies[0].rows);
      var D = { names: heads.map(text), full: trs.map(function (r) { return text(r.cells[0]); }), said: trs.map(function (r) { return arr(r.cells).slice(1).map(text); }) };
      D.vals = heads.map(function (_, j) { return trs.map(function (r) { var v = r.cells[j + 1] && r.cells[j + 1].getAttribute("data-v"); return v === "" || v == null ? null : +v; }); });
      var one = [].concat.apply([], D.said).filter(function (t) { return /\d/.test(t); })[0] || "", f = one.match(/^([^\d−-]*)[−-]?[\d.,'’\s\u00a0\u202f]*\d(.*)$/) || ["", "", ""];
      D.pre = f[1]; D.post = f[2];
      var big = [].concat.apply([], D.said).map(function (t) { return t.match(/\d([^\d])\d{3}(?!\d)/); }).filter(Boolean)[0];
      D.sep = S.sep || (big ? big[1] : ","); S.sep = D.sep;
      return D;
    }
    function num(n, D) { return (n < 0 ? "−" : "") + D.pre + String(Math.abs(n)).replace(/\B(?=(\d{3})+(?!\d))/g, D.sep) + D.post; }
    function short(n, D) {
      if (n < 10000) return num(n, D);
      var m = n >= 1e6, t = Math.floor(n * 10 / (m ? 1e6 : 1e3)) / 10;
      return D.pre + t + (m ? "M" : "K") + D.post;
    }

    /* the first redraw rebuilds the bands with a mark for every series, so later ones only change heights and can move */
    function build(D) {
      var labels = arr(area.querySelectorAll("." + c + "__band")).map(function (b) { return text(b.querySelector("." + c + "__label")); });
      if (S.labels) labels = S.labels; else if (labels.length !== D.full.length) labels = D.full;
      var every = S.labels || labels === D.full ? Math.floor((labels.length + 7) / 8) : 1, part = !!area.querySelector("." + c + "__bar--part, ." + c + "__line--part");
      var goal = q("goal");
      area.textContent = "";
      if (goal) area.appendChild(goal);
      marks = { labels: labels.length, series: D.names.length, m: [], p: [], part: part };
      if (kind === "line") {
        var svg = document.createElementNS(NS, "svg");
        svg.setAttribute("class", c + "__svg"); svg.setAttribute("viewBox", "0 0 1000 1000"); svg.setAttribute("preserveAspectRatio", "none");
        D.names.forEach(function (_, j) {
          var g = document.createElementNS(NS, "g"); g.style.setProperty("--_c", "var(--_" + (j + 1) + ")");
          marks.p[j] = ["fill", "line", "line--part"].map(function (k) { var p = document.createElementNS(NS, "path"); p.setAttribute("class", k === "line--part" ? c + "__line " + c + "__line--part" : c + "__" + k); g.appendChild(p); return p; });
          svg.appendChild(g);
        });
        area.appendChild(svg);
      }
      labels.forEach(function (lab, i) {
        var band = el("div", c + "__band"), box = band;
        if (kind === "stacked") { box = el("span", c + "__col"); band.appendChild(box); }
        marks.m[i] = D.names.map(function (_, j) {
          var o = {}, last = i === labels.length - 1;
          o.mark = el("span", c + (kind === "line" ? "__dot" : "__bar" + (part && last ? " " + c + "__bar--part" : "")));
          o.mark.style.setProperty("--_c", "var(--_" + (j + 1) + ")");
          o.box = o.mark;
          if (kind === "columns") { o.box = el("span", c + "__col"); o.box.appendChild(o.mark); }
          box.appendChild(o.box);
          if (kind === "columns" || (D.names.length === 1 && kind === "line")) { o.cap = el("span", c + "__cap"); (kind === "line" ? band : o.box).appendChild(o.cap); }
          return o;
        });
        if (lab && i % every === 0) band.appendChild(el("span", c + "__label" + (every > 1 ? " " + c + "__label--wide" : ""), lab));
        area.appendChild(band);
      });
    }
    function draw() {
      var D = S.data = read();
      if (rows) { list(D); return; }
      if (!marks || marks.labels !== D.full.length || marks.series !== D.names.length) build(D);
      var on = D.names.map(function (n) { return !S.off[n]; }), tops = D.full.map(function (_, i) {
        var v = D.vals.map(function (s, j) { return on[j] ? s[i] || 0 : 0; });
        return kind === "stacked" ? v.reduce(function (a, b) { return a + b; }, 0) : Math.max.apply(null, v);
      }), top = ceiling(Math.max.apply(null, tops.concat([1, q("goal") ? +q("goal").getAttribute("data-v") : 1])));
      if (axis) { axis.textContent = ""; [4, 3, 2, 1, 0].forEach(function (k) { axis.appendChild(el("span", "", short(top * k / 4, D))); }); }
      var goal = q("goal"), aim = goal ? +goal.getAttribute("data-v") : 0;
      if (goal) goal.style.setProperty("--_v", String(Math.min(100, Math.round(aim * 10000 / top) / 100)));
      D.full.forEach(function (_, i) {
        D.vals.forEach(function (s, j) {
          var o = marks.m[i][j], v = s[i], show = on[j] && v !== null, y = show ? String(Math.round(v * 10000 / top) / 100) : "0";
          o.mark.style.setProperty("--_v", y);
          if (kind === "stacked") o.mark.style.borderWidth = show ? "" : "0"; else o.box.hidden = !show;
          o.box.style.display = kind !== "stacked" && !show ? "none" : "";
          if (goal) o.mark.classList.toggle(c + "__bar--met", show && v >= aim);
          if (o.cap) { o.cap.style.setProperty("--_v", y); o.cap.textContent = show ? num(v, D) : ""; }
          if (kind === "line") o.mark.classList.toggle(c + "__dot--alone", (i === 0 || s[i - 1] === null) && (i === s.length - 1 || s[i + 1] === null));
        });
      });
      marks.p.forEach(function (p, j) {
        var s = D.vals[j], n = s.length, one = on.filter(Boolean).length === 1;
        p[0].setAttribute("d", on[j] && one ? path(s, top, true) : "");
        p[1].setAttribute("d", on[j] ? path(marks.part ? s.slice(0, -1).concat([null]) : s, top) : "");
        p[2].setAttribute("d", on[j] && marks.part ? path(s.map(function (v, i) { return i < n - 2 ? null : v; }), top) : "");
      });
      if (S.at > -1) point(Math.min(S.at, D.full.length - 1)); else tell(D.full.length - 1);
    }
    function list(D) {
      var v = D.vals[0], sum = v.reduce(function (a, b) { return a + (b || 0); }, 0) || 1, top = Math.max.apply(null, v.concat([1])), at = 0;
      if (kind === "bars") each(area.querySelectorAll("." + c + "__row"), function (r, i) {
        if (v[i] == null) return;
        r.querySelector("." + c + "__bar").style.setProperty("--_v", v[i] * 100 / top); r.querySelector("." + c + "__num").textContent = D.said[i][0];
      });
      else {
        var keys = fig.querySelectorAll("." + c + "__share"), mid = q("mid");
        each(area.querySelectorAll("." + c + "__slice"), function (s, i) {
          var w = Math.round((v[i] || 0) * 10000 / sum), gap = w > 240 ? 120 : 0;
          s.setAttribute("stroke-dasharray", (w - gap) + " " + (10000 - w + gap)); s.setAttribute("stroke-dashoffset", -at); at += w;
          if (keys[i]) keys[i].textContent = Math.round((v[i] || 0) * 100 / sum) + "%";
        });
        if (mid && mid.querySelector("b")) { mid.querySelector("b").textContent = short(sum, D); if (S.rest) S.rest[0] = short(sum, D); }
      }
    }

    function tell(i) {
      var D = S.data, said = D.names.map(function (n, j) { return S.off[n] ? "" : n + " " + (D.vals[j][i] === null ? "–" : D.said[i][j]); }).filter(Boolean).join(", ");
      plot.setAttribute("aria-valuemax", D.full.length); plot.setAttribute("aria-valuenow", i + 1); plot.setAttribute("aria-valuetext", D.full[i] + ". " + said);
    }
    function point(i) {
      var D = S.data, bands = area.querySelectorAll("." + c + "__band");
      each(bands, function (b, k) { b.classList.toggle(c + "__band--on", k === i); });
      if (i !== S.at) { S.at = i; fig.dispatchEvent(new CustomEvent("ug:point", { bubbles: true, detail: { index: i, label: i < 0 ? "" : D.full[i] } })); }
      if (i < 0) { if (tip) tip.hidden = true; return; }
      tell(i);
      if (!tip) { tip = q("tip") || plot.appendChild(el("div", c + "__tip")); tip.setAttribute("aria-hidden", "true"); }
      tip.textContent = ""; tip.appendChild(el("b", "", D.full[i]));
      D.names.forEach(function (n, j) {
        if (S.off[n]) return;
        var line = el("span"); line.style.setProperty("--_c", "var(--_" + (j + 1) + ")");
        line.appendChild(el("span", c + "__swatch")); line.appendChild(document.createTextNode(n)); line.appendChild(el("em", "", D.said[i][j])); tip.appendChild(line);
      });
      tip.hidden = false; tip.style.cssText = "left: 0; right: auto; top: 0; bottom: auto";
      /* beside the month, on the side with room; above the plot when neither side has it */
      var P = plot.getBoundingClientRect(), z = P.width / plot.offsetWidth || 1, B = bands[i].getBoundingClientRect(), w = tip.offsetWidth, a = (B.left - P.left) / z, b = (B.right - P.left) / z, W = plot.offsetWidth;
      var x = b + 8 + w <= W ? b + 8 : a - 8 - w >= 0 ? a - 8 - w : null;
      if (x === null) { x = Math.max(0, Math.min(W - w, (a + b - w) / 2)); tip.style.top = "auto"; tip.style.bottom = "calc(100% + 6px)"; }
      tip.style.left = x + "px";
    }
    S.draw = draw; S.point = point;

    var legend = q("legend");
    if (rows) {
      if (kind === "donut" && legend) {
        var slices = area.querySelectorAll("." + c + "__slice"), keys = legend.children;
        var mid = q("mid"), big = mid && mid.querySelector("b"), small = mid && mid.querySelector("small"), rest = big && small ? [big.textContent, small.textContent] : null; S.rest = rest;
        var pick = function (i) {
          var D = S.data || read();
          if (rest) { big.textContent = i < 0 ? rest[0] : D.said[i][0]; small.textContent = i < 0 ? rest[1] : D.full[i]; } each(slices, function (s, k) { s.style.opacity = i < 0 || k === i ? "" : ".25"; }); each(keys, function (s, k) { s.style.opacity = i < 0 || k === i ? "" : ".45"; }); };
        [slices, keys].forEach(function (g) { each(g, function (s, i) { s.addEventListener("pointerenter", function () { pick(i); }); s.addEventListener("pointerleave", function () { pick(-1); }); }); });
      }
      return;
    }
    S.data = read();
    var ranges = fig.querySelectorAll("." + c + "__range");
    each(ranges, function (r) {
      r.addEventListener("click", function () {
        each(ranges, function (x) { x.setAttribute("aria-pressed", String(x === r)); });
        var cut = function (n) { return (r.getAttribute("data-" + n) || "").split("|"); }, v = cut("v").map(function (x) { return x === "" ? null : +x; }), total = q("total"), change = q("change"), sub = q("sub");
        S.at = -1; if (tip) tip.hidden = true;
        set(fig, { full: cut("full"), labels: r.hasAttribute("data-labels") ? cut("labels") : null, series: [[S.data.names[0], v]] });
        if (total && total.firstChild) total.firstChild.data = num(v.reduce(function (a, b) { return a + (b || 0); }, 0), S.data) + " ";
        if (change && r.hasAttribute("data-change")) { change.textContent = r.getAttribute("data-change"); change.setAttribute("aria-label", r.getAttribute("data-said") || change.textContent); change.classList.toggle(c + "__change--down", /^[↓−-]/.test(change.textContent)); }
        if (sub && r.hasAttribute("data-sub")) sub.textContent = r.getAttribute("data-sub");
      });
    });
    if (legend && S.data.names.length > 1) each(legend.children, function (li, j) {
      var b = el("button", c + "__toggle"), n = S.data.names[j]; b.type = "button"; b.setAttribute("aria-pressed", "true");
      while (li.firstChild) b.appendChild(li.firstChild);
      li.appendChild(b);
      b.addEventListener("click", function () {
        var off = !S.off[n];
        if (off && S.data.names.filter(function (x) { return !S.off[x]; }).length < 2) return;   /* something is always shown */
        S.off[n] = off; b.setAttribute("aria-pressed", String(!off));
        if (!marks) { build(S.data); S.off[n] = !off; draw(); S.off[n] = off; void area.offsetWidth; }
        draw();
      });
    });
    var title = q("title");
    plot.tabIndex = 0; plot.setAttribute("role", "slider"); plot.setAttribute("aria-valuemin", "1"); plot.style.touchAction = "pan-y";
    if (title && title.id) plot.setAttribute("aria-labelledby", title.id); else plot.setAttribute("aria-label", text(title) || "Chart");
    tell(S.data.full.length - 1);
    var shown = q("tip"); if (shown) { tip = shown; S.at = arr(area.querySelectorAll("." + c + "__band")).findIndex(function (b) { return b.classList.contains(c + "__band--on"); }); }
    function where(e) { var r = area.getBoundingClientRect(), x = (e.clientX - r.left) / r.width; if (rtl()) x = 1 - x; return Math.max(0, Math.min(S.data.full.length - 1, Math.floor(x * S.data.full.length))); }
    function over(e) { var i = where(e); if (i !== S.at || !tip || tip.hidden) point(i); }
    plot.addEventListener("pointermove", over); plot.addEventListener("pointerdown", over);
    plot.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") { if (plot.matches(":focus-visible")) return; point(-1); } });
    plot.addEventListener("focus", function () { if (plot.matches(":focus-visible") && S.at < 0) point(S.data.full.length - 1); });
    plot.addEventListener("blur", function () { point(-1); });
    plot.addEventListener("keydown", function (e) {
      var n = S.data.full.length, i = S.at < 0 ? n - 1 : S.at, d = rtl() ? -1 : 1;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === "ArrowRight") i += d; else if (e.key === "ArrowLeft") i -= d; else if (e.key === "ArrowUp") i += 1; else if (e.key === "ArrowDown") i -= 1;
      else if (e.key === "Home") i = 0; else if (e.key === "End") i = n - 1; else if (e.key === "Escape" && S.at > -1) { point(-1); return; } else return;
      e.preventDefault(); point(Math.max(0, Math.min(n - 1, i)));
    });
  }

  function set(fig, d) {
    wire(fig);
    var S = fig.__ugChart, table = S && fig.querySelector("." + fig.classList[0] + "__table");
    if (!table) return;
    var D = S.data || (S.draw(), S.data), head = table.tHead.rows[0], body = table.tBodies[0];
    var fmt = function (n) { return n === null ? "–" : (n < 0 ? "−" : "") + D.pre + String(Math.abs(n)).replace(/\B(?=(\d{3})+(?!\d))/g, D.sep) + D.post; };
    while (head.cells.length > 1) head.deleteCell(1);
    d.series.forEach(function (s) { var th = el("th", "", s[0]); th.scope = "col"; head.appendChild(th); });
    body.textContent = "";
    d.full.forEach(function (n, i) {
      var tr = body.insertRow(), th = el("th", "", n); th.scope = "row"; tr.appendChild(th);
      d.series.forEach(function (s) { var td = tr.insertCell(); td.setAttribute("data-v", s[1][i] === null ? "" : s[1][i]); td.textContent = fmt(s[1][i]); });
    });
    S.labels = d.labels || d.full;
    S.draw();
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGCharts = { wire: wire, set: set, draw: function (fig) { wire(fig); if (fig.__ugChart) fig.__ugChart.draw(); } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
