/* Kalai Kit · render-chart.js · charts, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_chart_model.py; the data (base, parts) comes from that file
   through the page. tools/check.py runs both over every look, kind, height, state, content case, edge case and part
   combination and fails the build if one character differs. Whole-number arithmetic throughout, so they can agree. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  var div = function (a, b) { return Math.floor(a / b); };
  function num(n, m) {
    var s = String(Math.abs(n)), out = "";
    while (s.length > 3) { out = m.sep + s.slice(-3) + out; s = s.slice(0, -3); }
    return (n < 0 ? "−" : "") + m.pre + s + out + m.post;
  }
  function short(n, m) {
    var sizes = [[1000000, "M"], [1000, "K"]];
    for (var i = 0; i < 2; i++) {
      if (n >= 10000 && n >= sizes[i][0]) { var t = div(n * 10, sizes[i][0]); return m.pre + div(t, 10) + (t % 10 ? "." + t % 10 : "") + sizes[i][1] + m.post; }
    }
    return num(n, m);
  }
  function pct(v, top) {
    var h = top ? div(20000 * v + top, 2 * top) : 0, r = h % 100;
    return String(div(h, 100)) + (r === 0 ? "" : "." + (r < 10 ? "0" + r : String(r)).replace(/0+$/, ""));
  }
  function ceiling(top) {
    var S = [10, 15, 20, 25, 30, 40, 50];
    for (var p = 1; ; p *= 10) for (var i = 0; i < S.length; i++) { var t = p * S[i]; if (t % 10 === 0 && t / 10 * 4 >= top) return t / 10 * 4; }
  }
  function path(vals, top, close) {
    var n = vals.length, out = "", run = [];
    vals.concat([null]).forEach(function (v, i) {
      if (v !== null) { run.push([div((2 * i + 1) * 1000, 2 * n), 1000 - div(2000 * v + top, 2 * top)]); return; }
      if (!run.length) return;
      var d = "M" + run[0][0] + " " + run[0][1];
      for (var k = 1; k < run.length; k++) { var a = run[k - 1], b = run[k], mid = div(a[0] + b[0], 2); d += "C" + mid + " " + a[1] + " " + mid + " " + b[1] + " " + b[0] + " " + b[1]; }
      out += d + (close ? "L" + run[run.length - 1][0] + " 1000L" + run[0][0] + " 1000Z" : "");
      run = [];
    });
    return out;
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "chart";
      var c = "chart-" + look.id, kind = m.kind, ring = kind === "donut", rows = kind === "bars" || ring;
      var blank = m.loading_on || m.empty_on || m.error_on, series = m.series, labels = m.labels, parts = m.parts;
      if (m.one) series = series.slice(0, 1);
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.values_on) mods += " " + c + "--values";
      var attrs = ['class="' + c + mods + '"', 'data-ug="chart"', 'data-kind="' + kind + '"', 'aria-labelledby="' + uid + '-title"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.loading_on) attrs.push('data-busy="true"');
      var out = ["<figure " + attrs.join(" ") + ">", '  <figcaption class="' + c + '__head">',
        '    <span class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</span>", '    <span class="' + c + '__sub">' + esc(rows ? m.parts_sub : m.sub) + "</span>"];
      var add = function (a, b) { return a + (b || 0); };
      var everything = rows ? parts.map(function (p) { return p[1]; }).reduce(add, 0) : series.map(function (s) { return s[1].reduce(add, 0); }).reduce(add, 0);
      if (m.total_on && !blank && !ring) {
        var down = m.down ? " " + c + "__change--down" : "";
        var change = m.change ? ' <span class="' + c + "__change" + down + '" role="img" aria-label="' + esc(m.change_label) + '">' + esc(m.change) + "</span>" : "";
        out.push('    <span class="' + c + '__total">' + num(everything, m) + change + "</span>");
      }
      out.push("  </figcaption>");
      var swatch = '<span class="' + c + '__swatch" aria-hidden="true"></span>';
      if (m.legend_on && !blank && !rows && series.length > 1) {
        out.push('  <ul class="' + c + '__legend">');
        series.forEach(function (s, i) { out.push('    <li class="' + c + '__key" style="--_c: var(--_' + (i + 1) + ')">' + swatch + esc(s[0]) + "</li>"); });
        out.push("  </ul>");
      }
      out.push('  <div class="' + c + '__plot">');
      var top, tail;
      if (blank) {
        series = m.loading_on ? [["", [55, 70, 40, 85, 60, 75]]] : [];
        labels = ["", "", "", "", "", ""]; rows = false; ring = false; top = 100;
      } else if (!rows) {
        if (kind === "stacked") top = ceiling(Math.max.apply(null, labels.map(function (_, i) { return series.map(function (s) { return s[1][i] || 0; }).reduce(add, 0); })));
        else top = ceiling(Math.max.apply(null, [].concat.apply([], series.map(function (s) { return s[1].filter(function (v) { return v !== null; }); }))));
      }
      if (!rows) {
        if (!blank) out.push('    <div class="' + c + '__axis" aria-hidden="true">' + [4, 3, 2, 1, 0].map(function (k) { return "<span>" + short(div(top * k, 4), m) + "</span>"; }).join("") + "</div>");
        out.push('    <div class="' + c + '__area" aria-hidden="true">');
        if (kind === "line" && !blank) {
          var cut = m.partial;
          out.push('      <svg class="' + c + '__svg" viewBox="0 0 1000 1000" preserveAspectRatio="none">');
          series.forEach(function (s, i) {
            var body = cut ? path(s[1].slice(0, -1).concat([null]), top, false) : path(s[1], top, false);
            var fill = series.length === 1 ? '<path class="' + c + '__fill" d="' + path(s[1], top, true) + '"/>' : "";
            tail = cut ? '<path class="' + c + "__line " + c + '__line--part" d="' + path(labels.slice(2).map(function () { return null; }).concat(s[1].slice(-2)), top, false) + '"/>' : "";
            out.push('        <g style="--_c: var(--_' + (i + 1) + ')">' + fill + '<path class="' + c + '__line" d="' + body + '"/>' + tail + "</g>");
          });
          out.push("      </svg>");
        }
        var every = div(labels.length + 7, 8);
        labels.forEach(function (lab, i) {
          var last = i === labels.length - 1, on = m.active === i && !blank ? " " + c + "__band--on" : "", marks = "";
          series.forEach(function (s, j) {
            var v = s[1][i];
            if (v === null) return;
            var st = "--_v: " + pct(v, top) + "; --_c: var(--_" + (j + 1) + ")";
            var cap = '<span class="' + c + '__cap" style="' + st + '">' + num(v, m) + "</span>";
            if (kind === "line" && !blank) {
              var alone = (i === 0 || s[1][i - 1] === null) && (last || s[1][i + 1] === null);
              marks += '<span class="' + c + "__dot" + (alone ? " " + c + "__dot--alone" : "") + '" style="' + st + '"></span>' + (series.length === 1 ? cap : "");
              return;
            }
            var bar = '<span class="' + c + "__bar" + (m.partial && last ? " " + c + "__bar--part" : "") + '" style="' + st + '"></span>';
            marks += kind === "stacked" ? bar : '<span class="' + c + '__col">' + bar + (!blank ? cap : "") + "</span>";
          });
          if (kind === "stacked" && !blank) marks = '<span class="' + c + '__col">' + marks + "</span>";
          var text = !blank && i % every === 0 ? '<span class="' + c + "__label" + (every > 1 ? " " + c + "__label--wide" : "") + '">' + esc(lab) + "</span>" : "";
          out.push('      <div class="' + c + "__band" + on + '">' + marks + text + "</div>");
        });
        out.push("    </div>");
      } else if (ring) {
        out.push('    <div class="' + c + '__area" aria-hidden="true">', '      <svg class="' + c + "__svg " + c + '__svg--ring" viewBox="0 0 42 42">');
        var at = 0;
        parts.forEach(function (p, i) {
          var w = i < parts.length - 1 ? div(20000 * p[1] + everything, 2 * everything) : 10000 - at, gap = w > 240 ? 120 : 0;
          out.push('        <circle class="' + c + '__slice" style="--_c: var(--_' + (i + 1) + ')" cx="21" cy="21" r="17" pathLength="10000" stroke-dasharray="' + (w - gap) + " " + (10000 - w + gap) + '" stroke-dashoffset="' + (at ? -at : 0) + '" transform="rotate(-90 21 21)"/>');
          at += w;
        });
        out.push("      </svg>", '      <div class="' + c + '__mid"><b>' + short(everything, m) + "</b><small>" + esc(m.unit) + "</small></div>", "    </div>", '    <ul class="' + c + '__legend">');
        parts.forEach(function (p, i) { out.push('      <li class="' + c + '__key" style="--_c: var(--_' + (i + 1) + ')">' + swatch + esc(p[0]) + ' <span class="' + c + '__share">' + div(200 * p[1] + everything, 2 * everything) + "%</span></li>"); });
        out.push("    </ul>");
      } else {
        out.push('    <div class="' + c + '__area" aria-hidden="true">');
        top = Math.max.apply(null, parts.map(function (p) { return p[1]; }));
        parts.forEach(function (p, i) {
          var on = m.active === i ? " " + c + "__band--on" : "";
          out.push('      <div class="' + c + "__row" + on + '"><span class="' + c + '__name">' + esc(p[0]) + '</span><span class="' + c + '__track"><span class="' + c + '__bar" style="--_v: ' + pct(p[1], top) + '; --_c: var(--_1)"></span></span><span class="' + c + '__num">' + num(p[1], m) + "</span></div>");
        });
        out.push("    </div>");
      }
      if (m.active !== undefined && !blank && !rows) {
        var i = m.active, n = labels.length;
        var lines = series.map(function (s, j) { return s[1][i] === null ? "" : '<span style="--_c: var(--_' + (j + 1) + ')">' + swatch + esc(s[0]) + "<em>" + num(s[1][i], m) + "</em></span>"; }).join("");
        var side = 2 * i >= n ? "inset-inline: auto " + pct(n - i, n) + "%" : "inset-inline: " + pct(i + 1, n) + "% auto";
        out.push('    <div class="' + c + '__tip" aria-hidden="true" style="' + side + '; inset-block: 0 auto"><b>' + esc(m.full[i]) + "</b>" + lines + "</div>");
      }
      if (m.loading_on) out.push('    <p class="' + c + '__state" role="status"><span style="opacity: 0">' + esc(m.loading) + "</span></p>");
      if (m.empty_on) out.push('    <p class="' + c + '__state"><b>' + esc(m.empty_title) + "</b>" + esc(m.empty_text) + "</p>");
      if (m.error_on) out.push('    <div class="' + c + '__state" role="alert"><b>' + esc(m.error_title) + "</b><span>" + esc(m.error_text) + '</span><button class="' + c + '__retry" type="button">' + esc(m.retry) + "</button></div>");
      out.push("  </div>");
      if (m.table_on && !blank) {
        out.push('  <details class="' + c + '__more"' + (m.open ? " open" : "") + '>', '    <summary class="' + c + '__sum">' + esc(m.more) + "</summary>", '    <div class="' + c + '__scroll" role="region" aria-labelledby="' + uid + '-title" tabindex="0"><table class="' + c + '__table">');
        var th = function (t) { return '<th scope="col">' + esc(t) + "</th>"; };
        if (rows) {
          out.push("      <thead><tr>" + th(m.part) + th(m.unit) + th(m.share) + "</tr></thead>");
          out.push("      <tbody>" + parts.map(function (p) { return '<tr><th scope="row">' + esc(p[0]) + '</th><td data-v="' + p[1] + '">' + num(p[1], m) + "</td><td>" + div(200 * p[1] + everything, 2 * everything) + "%</td></tr>"; }).join("") + "</tbody>");
        } else {
          out.push("      <thead><tr>" + th(m.when) + series.map(function (s) { return th(s[0]); }).join("") + "</tr></thead>");
          out.push("      <tbody>" + m.full.map(function (full, i) {
            var note = m.partial && i === labels.length - 1 ? " (" + esc(m.so_far) + ")" : "";
            return '<tr><th scope="row">' + esc(full) + note + "</th>" + series.map(function (s) { return s[1][i] === null ? '<td data-v="">–</td>' : '<td data-v="' + s[1][i] + '">' + num(s[1][i], m) + "</td>"; }).join("") + "</tr>";
          }).join("") + "</tbody>");
        }
        out.push("    </table></div>", "  </details>");
      }
      out.push("</figure>");
      return out.join("\n");
    }

    function compose(content, state, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, state || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).chart = make;
})(this);
