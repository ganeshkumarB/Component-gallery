/* UI Gallery · render-calendar.js · the calendar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_calendar_model.py; the data (base strings, events, the
   sample month, icons, parts) comes from that file through the page. tools/check.py runs both over every look, view,
   week start, size, state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function mod(a, n) { return ((a % n) + n) % n; }
  function fill(t, kw) {
    Object.keys(kw).forEach(function (k) { t = t.split("{" + k + "}").join(String(kw[k])); });
    return t;
  }
  function mins(t) { return parseInt(t.slice(0, 2), 10) * 60 + parseInt(t.slice(3), 10); }
  function make(D) {
    var MONTH = D.month, EVENTS = D.events;
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }
    function wd(d) { return mod(MONTH.first + d - 1, 7); }
    function dateName(m, d) { return fill(m.date_fmt, { wd: m.week_long[wd(d)], d: d, month: m.month_name }); }
    function count(m, n) {
      var k = m.count;
      if (n === 0) return k.none;
      if (n === 1) return k.one;
      if (n === 2 && k.two !== undefined) return k.two;
      return fill(k.many, { n: n });
    }
    function items(d, col, last) {
      var alls = [], timed = [];
      EVENTS.forEach(function (e) {
        if (e.s) { if (e.d === d) timed.push({ ev: e, kind: "timed" }); return; }
        var n = e.n || 1;
        if (e.d <= d && d < e.d + n) {
          if (d === e.d || col === 0) alls.push({ ev: e, kind: "bar", span: Math.min(e.d + n, last + 1) - d, frm: d !== e.d, on: e.d + n - 1 > last });
          else alls.push({ ev: e, kind: "cont" });
        }
      });
      return alls.concat(timed);
    }
    function layout(evs, side) {
      var ends = [], cols = [];
      evs.forEach(function (e) {
        var s = mins(e.s), placed = false;
        for (var i = 0; i < ends.length; i++) {
          if (ends[i] <= s) { ends[i] = mins(e.e); cols.push(i); placed = true; break; }
        }
        if (!placed) { ends.push(mins(e.e)); cols.push(ends.length - 1); }
      });
      return evs.map(function (e, i) {
        var n = 1;
        evs.forEach(function (f, j) { if (mins(f.s) < mins(e.e) && mins(e.s) < mins(f.e)) n = Math.max(n, cols[j] + 1); });
        return side ? [cols[i], n] : [0, 1];
      });
    }
    function evName(m, e) {
      var t = m.titles[e.id], cat = m.cats[e.cat], date = dateName(m, e.d);
      if (e.s) return fill(m.ev_timed, { title: t, date: date, start: e.s, end: e.e, cat: cat });
      if ((e.n || 1) > 1) return fill(m.ev_span, { title: t, date: date, end: dateName(m, e.d + e.n - 1), cat: cat });
      return fill(m.ev_allday, { title: t, date: date, cat: cat });
    }
    function li(c, m, it, week, extra, lay) {
      var e = it.ev, x = extra ? " " + c + "__item--extra" : "";
      if (it.kind === "cont") return '<li class="' + c + "__item " + c + "__item--cont" + x + '"><span class="' + c + '__cont">' + esc(fill(m.cont, { title: m.titles[e.id] })) + "</span></li>";
      var cls = c + "__item", st = "";
      if (it.kind === "bar" && it.span > 1) { cls += " " + c + "__item--span"; st = ' style="--_span: ' + it.span + '"'; }
      if (lay) st = ' style="--_top: ' + (mins(e.s) - 540) + "; --_len: " + (mins(e.e) - mins(e.s)) + "; --_col: " + lay[0] + "; --_cols: " + lay[1] + '"';
      var mods = " " + c + "__event--" + e.cat;
      if (!e.s) mods += " " + c + "__event--allday";
      if (it.frm) mods += " " + c + "__event--from";
      if (it.on) mods += " " + c + "__event--on";
      var mark = m.marks ? '<span class="' + c + '__mark"></span>' : "";
      var cat = m.marks ? '<span class="' + c + '__cat">' + esc(m.cats[e.cat]) + "</span>" : "";
      var title = '<span class="' + c + '__name">' + esc(m.titles[e.id]) + "</span>", inner;
      if (e.s && week) inner = mark + title + '<span class="' + c + '__time">' + esc(fill(m.range_fmt, { start: e.s, end: e.e })) + "</span>" + cat;
      else if (e.s) inner = mark + '<span class="' + c + '__time">' + esc(e.s) + "</span>" + title + cat;
      else inner = mark + title + cat;
      return '<li class="' + cls + x + '"' + st + '><button class="' + c + "__event" + mods + '" type="button" aria-label="' + esc(evName(m, e)) + '">' + inner + "</button></li>";
    }

    function render(look, m0, uid) {
      uid = uid || "cal";
      var m = Object.assign({}, D.base, m0);
      var c = "cal-" + look.id;
      var week = m.view === "week";
      var busy = !!m.loading, err = !!m.error, ro = !!m.readonly;
      var none = !!m.empty || busy || err;
      var ws = D.ws[m.week_start || "mon"];
      var today = m.today, sel = m.selected || 0;
      var w0 = today - mod(wd(today) - ws, 7);
      var mods = week ? " " + c + "--week" : "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="calendar"');
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__head">'];
      var title = week ? fill(m.week_fmt, { a: w0, b: w0 + 6, month: m.month_name, year: m.year }) : m.month_title;
      var unit = week ? "week" : "month";
      out.push('    <h2 class="' + c + '__title" id="' + uid + '-title" aria-live="polite">' + esc(title) + "</h2>");
      out.push('    <div class="' + c + '__nav"><button class="' + c + "__btn " + c + '__btn--icon" type="button" aria-label="' + esc(m["prev_" + unit]) + '">' + icon("prev") + "</button>" +
               '<button class="' + c + '__btn" type="button">' + esc(m.today_btn) + "</button>" +
               '<button class="' + c + "__btn " + c + '__btn--icon" type="button" aria-label="' + esc(m["next_" + unit]) + '">' + icon("next") + "</button></div>");
      if (ro) out.push('    <span class="' + c + '__badge">' + esc(m.readonly_badge) + "</span>");
      if (m.views_on) {
        out.push('    <div class="' + c + '__views" role="group" aria-label="' + esc(m.views_label) + '">' +
                 '<button class="' + c + '__view" type="button" aria-pressed="' + (week ? "false" : "true") + '">' + esc(m.view_month) + "</button>" +
                 '<button class="' + c + '__view" type="button" aria-pressed="' + (week ? "true" : "false") + '">' + esc(m.view_week) + "</button></div>");
      }
      if (m.add_on && !ro) out.push('    <button class="' + c + "__btn " + c + '__btn--primary" type="button">' + icon("plus") + esc(m.add) + "</button>");
      out.push("  </div>");
      if (m.legend_on) {
        var lmark = m.marks ? '<span class="' + c + '__mark"></span>' : "";
        out.push('  <ul class="' + c + '__legend" aria-label="' + esc(m.legend_label) + '">' +
                 D.cats.map(function (k) { return '<li class="' + c + "__key " + c + "__key--" + k + '">' + lmark + esc(m.cats[k]) + "</li>"; }).join("") + "</ul>");
      }
      if (busy) out.push('  <p class="' + c + '__msg" role="status">' + esc(m.loading_text) + "</p>");
      else if (err) out.push('  <p class="' + c + "__msg " + c + '__msg--error" role="alert">' + icon("alert") + "<span>" + esc(m.error_text) + "</span>" +
                             '<button class="' + c + '__btn" type="button">' + esc(m.retry) + "</button></p>");
      else if (m.empty) {
        var t = week ? m.empty_week : m.empty_month;
        if (t) out.push('  <p class="' + c + '__msg">' + esc(t) + "</p>");
      }
      var aria = 'role="grid" aria-labelledby="' + uid + '-title"' + (busy ? ' aria-busy="true"' : "");

      function dayCls(d) {
        var cls = c + "__day";
        if (m.weekend.indexOf(wd(d)) > -1) cls += " " + c + "__day--weekend";
        if (d === today) cls += " " + c + "__day--today";
        if (d === sel) cls += " " + c + "__day--sel";
        return cls;
      }
      function dateBtn(d, n, tab) {
        var date = dateName(m, d);
        var label = (busy || err) ? date : fill(m.day_label, { date: date, count: count(m, n) });
        var cur = d === today ? ' aria-current="date"' : "";
        return '<button class="' + c + '__date" type="button" data-date="' + MONTH.iso + "-" + pad(d) + '" tabindex="' + (tab ? 0 : -1) + '" aria-label="' + esc(label) + '"' + cur + ">" +
               '<span class="' + c + '__dow">' + esc(m.week[wd(d)]) + '</span><span class="' + c + '__num">' + d + "</span></button>";
      }

      var skel = '<span class="' + c + '__skel" aria-hidden="true"></span>';
      var i, d, body, sa;
      if (!week) {
        var lead = mod(MONTH.first - ws, 7);
        var rows = Math.floor((lead + MONTH.days + 6) / 7);
        var target = sel || today;
        out.push('  <table class="' + c + '__grid" ' + aria + ">");
        var head = "";
        for (i = 0; i < 7; i++) head += '<th class="' + c + '__wd" role="columnheader" scope="col" abbr="' + esc(m.week_long[(ws + i) % 7]) + '">' + esc(m.week[(ws + i) % 7]) + "</th>";
        out.push('    <thead><tr role="row">' + head + "</tr></thead>");
        out.push("    <tbody>");
        for (var r = 0; r < rows; r++) {
          var cells = [];
          for (var k = 0; k < 7; k++) {
            d = r * 7 + k - lead + 1;
            if (d < 1 || d > MONTH.days) {
              var n = d < 1 ? MONTH.prev + d : d - MONTH.days;
              var wk = m.weekend.indexOf((ws + k) % 7) > -1 ? " " + c + "__day--weekend" : "";
              cells.push('<td class="' + c + "__day " + c + "__day--out" + wk + '" role="gridcell"><span class="' + c + "__date " + c + '__date--out" aria-hidden="true">' + n + "</span></td>");
              continue;
            }
            var found = items(d, k, Math.min(d + 6 - k, MONTH.days));
            var its = none ? [] : found;
            var over = its.length > m.fit;
            var show = over ? m.fit - 1 : its.length;
            body = dateBtn(d, its.length, d === target);
            if (busy && found.length) body += skel;
            if (its.length) {
              var lid = over ? ' id="' + uid + "-d" + d + '"' : "";
              body += '<ul class="' + c + '__events"' + lid + ">" + its.map(function (it, j) { return li(c, m, it, false, j >= show); }).join("") + "</ul>";
            }
            if (over) {
              body += '<button class="' + c + '__more" type="button" aria-expanded="false" aria-controls="' + uid + "-d" + d + '">' + esc(fill(m.more, { n: its.length - show })) +
                      '<span class="' + c + '__sr">' + esc(fill(m.more_sr, { date: dateName(m, d) })) + "</span></button>";
            }
            sa = d === sel ? ' aria-selected="true"' : "";
            cells.push('<td class="' + dayCls(d) + '" role="gridcell"' + sa + ">" + body + "</td>");
          }
          out.push('      <tr role="row">' + cells.join("") + "</tr>");
        }
        out.push("    </tbody>", "  </table>");
      } else {
        var days = [];
        for (i = 0; i < 7; i++) days.push(w0 + i);
        var per = days.map(function (dd, j) { return items(dd, j, w0 + 6); });
        var lanes = 1;
        if (!none) per.forEach(function (its) { lanes = Math.max(lanes, its.filter(function (it) { return it.kind !== "timed"; }).length); });
        var wtarget = (w0 <= sel && sel <= w0 + 6) ? sel : today;
        out.push('  <div class="' + c + '__week" ' + aria + ' style="--_lanes: ' + lanes + '">');
        out.push('    <div class="' + c + '__wrow" role="row">');
        var hours = "";
        for (var h = 9; h < 17; h++) hours += '<span class="' + c + '__hour">' + pad(h) + ":00</span>";
        out.push('      <div class="' + c + '__gutter" aria-hidden="true"><span class="' + c + '__label">' + esc(m.allday) + '</span><span class="' + c + '__hours">' + hours + "</span></div>");
        days.forEach(function (dd, j) {
          var its = none ? [] : per[j];
          var alls = its.filter(function (it) { return it.kind !== "timed"; });
          var timed = its.filter(function (it) { return it.kind === "timed"; });
          var b = dateBtn(dd, its.length, dd === wtarget);
          if (busy && per[j].length) b += skel;
          if (alls.length) b += '<ul class="' + c + '__allday">' + alls.map(function (it) { return li(c, m, it, true, false); }).join("") + "</ul>";
          if (timed.length) {
            var lay = layout(timed.map(function (it) { return it.ev; }), m.side);
            b += '<ul class="' + c + '__slots">' + timed.map(function (it, q) { return li(c, m, it, true, false, lay[q]); }).join("") + "</ul>";
          }
          var s2 = dd === sel ? ' aria-selected="true"' : "";
          out.push('      <div class="' + dayCls(dd) + '" role="gridcell"' + s2 + ">" + b + "</div>");
        });
        out.push("    </div>", "  </div>");
      }
      out.push("</div>");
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
  else (root.UGRender = root.UGRender || {}).calendar = make;
})(this);
