/* UI Gallery: the Gantt chart renderer for the Inspector. A line-for-line port of render() and compose() in
   styles/_gantt_model.py; tools/check.py runs both over every state, content case, edge case and Inspector
   combination and fails the build if a single character differs. Data (base model, icons, parts) comes from the
   page, so the two can't drift apart. Dates are worked out in whole day numbers, never with Date, so a bar sits
   on the same column in Python and in every time zone. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(tpl, key, value) { return tpl.split("{" + key + "}").join(value); }
  function fill(tpl, kw) {
    Object.keys(kw).forEach(function (k) { tpl = sub(tpl, k, kw[k]); });
    return tpl;
  }
  function div(a, b) { return Math.floor(a / b); }
  function pad(n, w) { var s = String(n); while (s.length < w) s = "0" + s; return s; }
  /* days since 1 January 1970 for an ISO date, in whole numbers only */
  function dayno(iso) {
    var y = parseInt(iso.slice(0, 4), 10), mo = parseInt(iso.slice(5, 7), 10), d = parseInt(iso.slice(8, 10), 10);
    if (mo <= 2) y -= 1;
    var era = div(y, 400);
    var yoe = y - era * 400;
    var doy = div(153 * (mo + (mo > 2 ? -3 : 9)) + 2, 5) + d - 1;
    var doe = yoe * 365 + div(yoe, 4) - div(yoe, 100) + doy;
    return era * 146097 + doe - 719468;
  }
  /* the year, month and day of a day number: dayno() backwards */
  function civil(z) {
    z += 719468;
    var era = div(z, 146097);
    var doe = z - era * 146097;
    var yoe = div(doe - div(doe, 1460) + div(doe, 36524) - div(doe, 146096), 365);
    var doy = doe - (365 * yoe + div(yoe, 4) - div(yoe, 100));
    var mp = div(5 * doy + 2, 153);
    var d = doy - div(153 * mp + 2, 5) + 1;
    var mo = mp < 10 ? mp + 3 : mp - 9;
    return [yoe + era * 400 + (mo <= 2 ? 1 : 0), mo, d];
  }
  function iso(z) {
    var c = civil(z);
    return pad(c[0], 4) + "-" + pad(c[1], 2) + "-" + pad(c[2], 2);
  }
  /* a day in the plan's own words: 18 Mar, or 11 Apr 2027 where the year is wanted */
  function fmt(z, m, year) {
    var c = civil(z);
    var s = fill(m.date_fmt, { d: String(c[2]), mon: m.months[c[1] - 1], mo: String(c[1]) });
    return year ? fill(m.year_fmt, { date: s, y: String(c[0]) }) : s;
  }
  function when(z, m, year) {
    return '<time datetime="' + iso(z) + '">' + esc(fmt(z, m, year)) + "</time>";
  }

  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "gantt-" + look.id;
      uid = uid || "gantt";
      var attrs = "";
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var mods = "";
      if (m.weekend_on) mods += " " + c + "--weekend";
      if (m.pinned) mods += " " + c + "--pinned";
      if (m.loading) {
        var bones = D.bones.map(function (b) { return '<span class="' + c + '__bone" style="--_s: ' + b[0] + "; --_e: " + b[1] + '"></span>'; }).join("");
        return [
          '<div class="' + c + " " + c + '--loading"' + attrs + ">",
          '  <div class="' + c + '__scroll" aria-busy="true">',
          '    <div class="' + c + '__bones" aria-hidden="true">' + bones + "</div>",
          "  </div>",
          /* beside the busy frame, never inside it: a busy region silences the live regions it holds */
          '  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>",
          "</div>"].join("\n");
      }
      var groups = m.groups;
      if (m.empty || !groups.some(function (g0) { return g0.tasks.length; })) {
        return [
          '<div class="' + c + " " + c + '--empty"' + attrs + ">",
          '  <div class="' + c + '__scroll">',
          '    <div class="' + c + '__empty"><p class="' + c + '__empty-title">' + esc(m.empty_title) + '</p><p class="' + c + '__empty-text">' + esc(m.empty_text) + "</p></div>",
          "  </div>",
          "</div>"].join("\n");
      }
      /* the scale: whole weeks from a Monday, n days in all; a tick every g days */
      var day = m.unit === "day";
      var z0 = dayno(m.start);
      z0 -= (z0 + 3) % 7;
      var n = m.weeks * 7;
      var g = day ? 1 : 7;
      var zt = dayno(m.today);
      var ti = zt - z0;
      var now = !!m.today_on && 0 <= ti && ti < n;

      /* a span of days as columns of the scale: first column, last column + 1, whether it is off the scale, and
         whether its start or end is cut off */
      function place(zs, ze) {
        var s = zs - z0, e = ze - z0 + 1;
        var s2 = Math.max(0, s), e2 = Math.min(n, e);
        if (e2 <= s2) return [0, 0, true, false, false];
        return [s2, e2, false, s < 0, e > n];
      }
      function label(zs, ze, p) {
        var d = zs === ze ? when(zs, m) : sub(sub(esc(m.range_fmt), "a", when(zs, m)), "b", when(ze, m));
        var mod = p[2] ? " " + c + "__when--out" : p[0] + p[1] > n ? " " + c + "__when--end" : "";
        return '<span class="' + c + "__when" + mod + '">' + d + "</span>";
      }

      /* the caption names the plan, says which dates are shown and, for screen readers, which day is today */
      var said = "";
      if (m.today_on) {
        if (now) said = ' <span class="' + c + '__sr">' + sub(esc(m.today_fmt), "date", when(zt, m)) + "</span>";
        else said = ' <span class="' + c + '__off">' + sub(esc(ti >= n ? m.today_after : m.today_before), "date", when(zt, m)) + "</span>";
      }
      var cap = c + "__caption" + (m.caption_on ? "" : " " + c + "__sr");
      var shown = sub(sub(esc(m.range_fmt), "a", when(z0, m)), "b", when(z0 + n - 1, m, true));
      var out = ['<div class="' + c + mods + '"' + attrs + ">",
        '  <div class="' + c + '__scroll" role="region" aria-label="' + esc(m.title) + '" tabindex="0">',
        '    <table class="' + c + "__table" + (now ? " " + c + "__table--now" : "") + '" style="--_n: ' + n + "; --_g: " + g + (now ? "; --_t: " + ti : "") + '">',
        '      <caption class="' + cap + '"><span class="' + c + '__cap"><span class="' + c + '__title">' + esc(m.title) + '</span> <span class="' + c + '__range">' + shown + "</span>" + said + "</span></caption>"];
      /* the header row: the last column's header is the scale, written as text */
      var cols = m.cols;
      var flag = "";
      if (now) flag = '<span class="' + c + "__now" + (ti * 2 >= n ? " " + c + "__now--end" : "") + '">' + sub(esc(m.today_fmt), "date", esc(fmt(zt, m))) + "</span>";
      var ticks = "";
      var prev = 0;
      for (var i = 0; i < n; i += g) {
        var mo = civil(z0 + i)[1];
        var t = day || mo === prev ? fill(m.tick_fmt, { d: String(civil(z0 + i)[2]) }) : fmt(z0 + i, m);
        prev = mo;
        ticks += '<span class="' + c + '__tick">' + esc(t) + "</span>";
      }
      var whoH = m.who_on ? '<th class="' + c + "__col " + c + '__col--who" scope="col"><span class="' + c + '__owner">' + esc(cols[1]) + "</span></th>" : "";
      out.push('      <thead class="' + c + '__head"><tr><th class="' + c + "__col " + c + '__col--task" scope="col">' + esc(cols[0]) + "</th>" + whoH + '<th class="' + c + "__col " + c + '__col--status" scope="col">' + esc(cols[2]) + "</th>" +
        '<th class="' + c + "__col " + c + '__col--time" scope="col"><span class="' + c + '__sr">' + esc(cols[3]) + '</span><span class="' + c + '__scale" aria-hidden="true">' + flag +
        '<span class="' + c + "__ticks" + (day ? " " + c + "__ticks--day" : "") + '">' + ticks + "</span></span></th></tr></thead>");
      /* the rows: one <tbody> per group (or one for the whole plan), a heading row, then a row per task */
      var sections;
      if (m.groups_on) sections = groups;
      else {
        var all = [];
        groups.forEach(function (g2) { g2.tasks.forEach(function (x) { all.push(x); }); });
        sections = [{ name: "", tasks: all }];
      }
      sections.forEach(function (gr) {
        if (!gr.tasks.length) return;
        var rows = [];
        var done = 0;
        var lo = 0, hi = 0;
        gr.tasks.forEach(function (t, k) {
          var alt = t.alt[m.phase] || {};
          var st = m.phase === "done" ? "done" : alt.status !== undefined ? alt.status : t.status;
          if (D.statuses.indexOf(st) < 0) st = "planned";
          var mile = !!t.mile;
          var zs = dayno(t.start);
          var ze = mile ? zs : dayno(t.end);
          if (st === "done") done += 1;
          if (k === 0 || zs < lo) lo = zs;
          if (k === 0 || ze > hi) hi = ze;
          var pct = st === "done" ? 100 : st === "progress" || st === "late" ? (alt.pct !== undefined ? alt.pct : t.pct) : 0;
          var p = place(zs, ze);
          var late = zt - ze;
          /* what the row says after the status word: milestone, how late, how far, due today */
          var notes = [];
          if (mile) notes.push(m.mile);
          if (st === "late" && late > 0) notes.push(late === 1 ? m.late_one : fill(m.late_many, { n: String(late) }));
          if ((st === "progress" || st === "late") && !mile) notes.push(fill(m.pct_fmt, { p: String(pct) }));
          if (ze === zt && st !== "done") notes.push(m.due_note);
          var bars = "";
          if (!p[2]) {
            bars = '<span class="' + c + "__bar " + c + "__bar--" + st + (mile ? " " + c + "__bar--mile" : "") + (p[3] && !mile ? " " + c + "__bar--cs" : "") +
              (p[4] && !mile ? " " + c + "__bar--ce" : "") + '"></span>';
          }
          if (st === "late" && late > 0 && !mile) {
            var o = place(ze + 1, zt);
            if (!o[2]) bars += '<span class="' + c + "__bar " + c + '__bar--over" style="--_s: ' + o[0] + "; --_e: " + o[1] + '; --_p: 0"></span>';
          }
          var dep = t.after ? '<span class="' + c + '__dep">' + esc(fill(m.after_fmt, { name: t.after })) + "</span>" : "";
          var fold = [m.status_labels[st]].concat(notes, t.who ? [t.who.name] : []).join(D.sep);
          var who = "";
          if (m.who_on) {
            if (t.who) who = '<td class="' + c + '__who"><span class="' + c + '__avatar" aria-hidden="true">' + esc(t.who.ini) + '</span><span class="' + c + '__owner">' + esc(t.who.name) + "</span></td>";
            else who = '<td class="' + c + '__who"><span class="' + c + '__owner">' + esc(m.nobody) + "</span></td>";
          }
          var detail = notes.length ? '<span class="' + c + '__detail">' + esc(notes.join(D.sep)) + "</span>" : "";
          rows.push('        <tr class="' + c + "__row " + c + "__row--" + st + '"><th class="' + c + '__task" scope="row"><span class="' + c + '__name">' + esc(t.name) + "</span>" + dep + '<span class="' + c + '__fold">' + esc(fold) + "</span></th>" + who +
            '<td class="' + c + '__status"><span class="' + c + '__state">' + sub(sub(D.svg, "c", c), "p", D.icons[st]) + esc(m.status_labels[st]) + "</span>" + detail + "</td>" +
            '<td class="' + c + '__track" style="--_s: ' + p[0] + "; --_e: " + p[1] + "; --_p: " + pct + '"><span class="' + c + '__lane">' + bars + "</span>" + label(zs, ze, p) + "</td></tr>");
        });
        out.push('      <tbody class="' + c + '__group">');
        if (m.groups_on && gr.name) {
          var p = place(lo, hi);
          var bar = p[2] ? "" : '<span class="' + c + "__bar " + c + '__bar--sum"></span>';
          out.push('        <tr class="' + c + '__grow"><th class="' + c + '__gname" scope="rowgroup">' + esc(gr.name) + '</th><td class="' + c + '__gmeta"' + (m.who_on ? ' colspan="2"' : "") + ">" +
            esc(fill(m.group_fmt, { done: String(done), n: String(gr.tasks.length) })) + "</td>" +
            '<td class="' + c + '__track" style="--_s: ' + p[0] + "; --_e: " + p[1] + '"><span class="' + c + '__lane">' + bar + "</span>" + label(lo, hi, p) + "</td></tr>");
        }
        rows.forEach(function (r) { out.push(r); });
        out.push("      </tbody>");
      });
      out.push("    </table>", "  </div>", "</div>");
      return out.join("\n");
    }

    /* content, then the panel control, then state, then the parts switched on: compose() in the model */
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
  else (root.UGRender = root.UGRender || {}).gantt = make;
})(this);
