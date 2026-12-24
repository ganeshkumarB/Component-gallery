/* UI Gallery · render-weather.js · the weather widgets, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_weather_model.py; the data (base, icons, ico, line, bones,
   parts, looks) comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(s, key, value) { return s.split(key).join(value); }
  function fahrenheit(c) { return Math.floor((9 * c + 2) / 5) + 32; }
  function num(n) { return (n < 0 ? "−" : "") + Math.abs(n) + "°"; }
  function given(n) { return n !== null && n !== undefined; }

  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "weather";
      var c = "wx-" + look.id;
      var fail = m.error || m.nowhere;

      function ico(name) { return name ? fill(fill(D.ico, "{c}", c), "{p}", D.icons[name]) : ""; }
      function deg(n, full) {
        if (!given(n)) return '<span aria-hidden="true">–</span><span class="' + c + '__sr">' + esc(m.no_data) + "</span>";
        var f = fahrenheit(n);
        if (m.units_on) return '<span class="' + c + '__c">' + num(n) + '</span><span class="' + c + '__f">' + num(f) + "</span>";
        return '<span class="' + c + '__v">' + num(m.unit === "f" ? f : n) + (full ? m.unit.toUpperCase() : "") + "</span>";
      }
      function put(text, inner) { return fill(esc(text), "{t}", inner); }

      var attrs = 'class="' + c + (m.stale && !fail && !m.loading ? " " + c + "--stale" : "") + '"';
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var place = m.nowhere ? m.nowhere_title : m.place;
      var out = ["<article " + attrs + ' aria-labelledby="' + uid + '-place">', '  <header class="' + c + '__head">', '    <h3 class="' + c + '__place" id="' + uid + '-place">' + esc(place) + "</h3>"];
      if (m.zone_on && m.zone && !fail && !m.loading) out.push('    <p class="' + c + '__zone">' + esc(m.zone) + "</p>");
      out.push("  </header>");

      if (m.loading) {
        out.push('  <div class="' + c + '__bones" aria-busy="true">');
        D.bones.forEach(function (b) {
          out.push('    <span class="' + c + "__bone" + (b ? " " + c + "__bone--" + b : "") + '" aria-hidden="true"></span>');
        });
        out.push("  </div>", '  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>", "</article>");
        return out.join("\n");
      }
      if (fail) {
        out.push('  <div class="' + c + '__fail">',
                 '    <p class="' + c + '__error" id="' + uid + '-error" role="status">' + ico(m.nowhere ? "pin" : "alert") + "<span>" + esc(m.nowhere ? m.nowhere_text : m.error_text) + "</span></p>",
                 '    <button class="' + c + '__btn" type="button" aria-describedby="' + uid + '-error">' + esc(m.nowhere ? m.choose : m.retry) + "</button>",
                 "  </div>", "</article>");
        return out.join("\n");
      }

      if (m.warn) out.push('  <p class="' + c + '__alert">' + ico("alert") + '<span><strong class="' + c + '__strong">' + esc(m.warn_title) + "</strong> " + esc(m.warn_text) + "</span></p>");
      out.push('  <div class="' + c + '__now">', '    <p class="' + c + '__temp">' + deg(m.temp, true) + "</p>");
      var hl = "";
      if (m.hl_on) hl = ' <span class="' + c + '__range"><span>' + put(m.high_text, deg(m.high)) + "</span> <span>" + put(m.low_text, deg(m.low)) + "</span></span>";
      out.push('    <p class="' + c + '__words"><span class="' + c + '__cond">' + ico(m.icon) + esc(m.cond) + "</span>" + hl + "</p>", "  </div>");

      if (m.facts_on || look.facts) {
        out.push('  <dl class="' + c + '__facts">');
        m.facts.forEach(function (f) {
          var v = typeof f[1] === "string" ? esc(f[1]) : deg(f[1]);
          out.push('    <div class="' + c + '__fact"><dt class="' + c + '__term">' + esc(f[0]) + '</dt><dd class="' + c + '__value">' + v + "</dd></div>");
        });
        out.push("  </dl>");
      }

      var view = m.view || look.view;
      if (view === "strip" || view === "curve" || view === "rows") {
        var hours = m.hours, n = hours.length, label = esc(fill(m.hours_label, "{place}", m.place));
        var known = hours.map(function (h) { return h[3]; }).filter(given);
        var top = known.length ? Math.max.apply(null, known) : 0, span = known.length ? top - Math.min.apply(null, known) : 0;
        var ys = hours.map(function (h) { return !given(h[3]) || !span ? 50 : Math.floor((top - h[3]) * 100 / span); });
        var pad = view === "rows" ? "  " : "      ";
        if (view === "rows") {
          out.push('  <ol class="' + c + "__hours " + c + '__hours--rows" role="list" aria-label="' + label + '">');
        } else {
          out.push('  <div class="' + c + '__scroll" role="region" aria-label="' + label + '" tabindex="0">', '    <div class="' + c + '__track" style="--_n: ' + n + '">');
          if (view === "curve") {
            var d = "", pen = "M";
            hours.forEach(function (h, i) {
              if (!given(h[3])) { pen = "M"; return; }   // a gap in the data is a gap in the line
              d += pen + (i * 100 + 50) + " " + ys[i];
              pen = "L";
            });
            out.push("      " + fill(fill(fill(D.line, "{c}", c), "{w}", String(n * 100)), "{p}", d));
          }
          out.push('      <ol class="' + c + "__hours" + (view === "curve" ? " " + c + "__hours--curve" : "") + '" role="list">');
        }
        hours.forEach(function (h, i) {
          var none = given(h[3]) ? "" : " " + c + "__hour--none";
          var y = view === "curve" ? ' style="--_y: ' + ys[i] + '"' : "";
          var t = given(h[3]) ? deg(h[3]) : '<span aria-hidden="true">–</span>';
          var r = given(h[4]) ? '<span class="' + c + '__rain">' + esc(fill(m.rain_text, "{n}", String(h[4]))) + "</span>" : "";
          out.push(pad + '  <li class="' + c + "__hour" + none + '"' + y + '><time class="' + c + '__at" datetime="' + esc(h[0]) + '">' + esc(h[0]) + '</time> <span class="' + c + '__deg">' + t + "</span> "
                   + '<span class="' + c + '__word">' + ico(h[1]) + "<span>" + esc(h[2]) + "</span></span> " + r + "</li>");
        });
        out.push(pad + "</ol>");
        if (view !== "rows") out.push("    </div>", "  </div>");
      } else if (view === "days") {
        var days = m.days, cols = m.cols;
        var lows = days.map(function (x) { return x[5]; }).filter(given), highs = days.map(function (x) { return x[6]; }).filter(given);
        var both = lows.length && highs.length, lo = both ? Math.min.apply(null, lows) : 0, hi = both ? Math.max.apply(null, highs) : 0;
        out.push('  <table class="' + c + '__days">', '    <caption class="' + c + '__sr">' + esc(fill(m.days_label, "{place}", m.place)) + "</caption>",
                 '    <thead><tr><th class="' + c + '__col" scope="col">' + esc(cols[0]) + '</th><th class="' + c + '__col" scope="col">' + esc(cols[1]) + "</th>"
                 + '<th class="' + c + "__col " + c + '__col--num" scope="col">' + esc(cols[2]) + '</th><th class="' + c + "__col " + c + '__col--num" scope="col">' + esc(cols[3]) + "</th>"
                 + '<th class="' + c + "__col " + c + "__col--num " + c + '__col--high" scope="col">' + esc(cols[4]) + "</th></tr></thead>", "    <tbody>");
        days.forEach(function (x) {
          var r = given(x[4]) ? esc(fill(m.percent, "{n}", String(x[4]))) : '<span aria-hidden="true">–</span><span class="' + c + '__sr">' + esc(m.no_data) + "</span>";
          var bar = "";
          if (given(x[5]) && given(x[6]) && hi > lo) {
            bar = '<span class="' + c + '__bar" aria-hidden="true" style="--_s: ' + Math.floor((x[5] - lo) * 100 / (hi - lo)) + "; --_e: " + Math.floor((hi - x[6]) * 100 / (hi - lo)) + '"></span>';
          }
          out.push('      <tr><th class="' + c + '__day" scope="row"><time datetime="' + esc(x[1]) + '">' + esc(x[0]) + '</time></th><td class="' + c + '__cell"><span class="' + c + '__word">' + ico(x[2]) + "<span>" + esc(x[3]) + "</span></span></td>"
                   + '<td class="' + c + "__cell " + c + '__cell--num">' + r + '</td><td class="' + c + "__cell " + c + "__cell--num " + c + '__cell--low">' + deg(x[5]) + "</td>"
                   + '<td class="' + c + "__cell " + c + "__cell--num " + c + '__cell--high"><span class="' + c + '__reach">' + bar + '<span class="' + c + '__top">' + deg(x[6]) + "</span></span></td></tr>");
        });
        out.push("    </tbody>", "  </table>");
      }

      var s = m.stale ? "stale" : "updated";
      var time = '<time datetime="' + esc(m[s + "_iso"]) + '">' + esc(m[s + "_at"]) + "</time>";
      out.push('  <footer class="' + c + '__foot">',
               '    <p class="' + c + '__upd">' + (m.stale ? ico("clock") : "") + "<span>" + put(m.stale ? m.stale_text : m.updated, time) + "</span></p>");
      if (m.stale) out.push('    <button class="' + c + '__btn" type="button">' + esc(m.refresh) + '<span class="' + c + '__sr">: ' + esc(m.place) + "</span></button>");
      if (m.units_on) {
        out.push('    <fieldset class="' + c + '__units"><legend class="' + c + '__sr">' + esc(m.unit_label) + "</legend>");
        ["c", "f"].forEach(function (u) {
          out.push('      <label class="' + c + '__opt"><input class="' + c + "__radio " + c + "__radio--" + u + '" type="radio" name="' + uid + '-unit" value="' + u + '"' + (m.unit === u ? " checked" : "") + '><span class="' + c + '__unit">°' + u.toUpperCase() + "</span></label>");
        });
        out.push("    </fieldset>");
      }
      out.push("  </footer>", "</article>");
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
  else (root.UGRender = root.UGRender || {}).weather = make;
})(this);
