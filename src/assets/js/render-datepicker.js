/* UI Gallery · render-datepicker.js · the date picker, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_datepicker_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, mode, week start, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }
    function dayName(m, mo, d) { return m.day_fmt.replace("{d}", String(d)).replace("{month}", mo.name).replace("{year}", mo.year); }

    function render(look, m0, uid) {
      uid = uid || "due";
      var m = Object.assign({}, D.base, m0);
      var c = "date-" + look.id;
      var rng = !!m.range;
      var ro = !!m.readonly, off = !!m.disabled;
      var opened = !!m.open && !ro && !off;
      var err = m.error || "";
      var msg = err || m.hint || "";
      var mods = rng ? " " + c + "--range" : "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="datepicker"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (rng) {
        out.push('  <span class="' + c + '__label" id="' + uid + '-label">' + esc(m.range_label) + "</span>");
        out.push('  <div class="' + c + '__control" role="group" aria-labelledby="' + uid + '-label">');
      } else {
        out.push('  <label class="' + c + '__label" id="' + uid + '-label" for="' + uid + '">' + esc(m.label) + "</label>");
        out.push('  <div class="' + c + '__control">');
      }
      function field(fid, value, name) {
        var a = ['class="' + c + '__field"', 'id="' + fid + '"', 'type="text"', 'inputmode="numeric"', 'autocomplete="off"', 'placeholder="' + esc(m.placeholder) + '"'];
        if (value) a.push('value="' + esc(value) + '"');
        if (name) a.push('aria-label="' + esc(name) + '"');
        if (err) a.push('aria-invalid="true"');
        if (msg) a.push('aria-describedby="' + uid + '-msg"');
        if (off) a.push("disabled");
        if (ro) a.push("readonly");
        return "    <input " + a.join(" ") + ">";
      }
      if (rng) {
        out.push(field(uid, m.value ? m.start : "", m.start_label));
        out.push('    <span class="' + c + '__dash" aria-hidden="true">–</span>');
        out.push(field(uid + "-end", m.value ? m.end : "", m.end_label));
      } else {
        out.push(field(uid, m.value || "", ""));
      }
      if (!ro) {
        var dis = off ? " disabled" : "";
        out.push('    <button class="' + c + '__toggle" type="button" aria-label="' + esc(rng ? m.choose_range : m.choose) + '" aria-haspopup="dialog" ' +
                 'aria-expanded="' + (opened ? "true" : "false") + '" aria-controls="' + uid + '-cal"' + dis + ">" + icon("cal", 18) + "</button>");
      }
      out.push("  </div>");
      if (msg) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + (err ? icon("alert", 14) : "") + esc(msg) + "</p>");
      if (!ro) out = out.concat(calendar(c, m, uid, rng, opened));
      out.push("</div>");
      return out.join("\n");
    }

    function calendar(c, m, uid, rng, opened) {
      var mo = m.months[m.month || "mar"];
      var out = ['  <div class="' + c + '__pop" role="dialog" id="' + uid + '-cal" aria-labelledby="' + uid + '-label"' + (opened ? "" : " hidden") + ">",
                 '    <div class="' + c + '__head">',
                 '      <button class="' + c + '__nav" type="button" aria-label="' + esc(m.prev) + '">' + icon("prev") + "</button>",
                 '      <div class="' + c + '__month" id="' + uid + '-month" aria-live="polite">' + esc(mo.title) + "</div>",
                 '      <button class="' + c + '__nav" type="button" aria-label="' + esc(m.next) + '">' + icon("next") + "</button>",
                 "    </div>"];
      if (m.presets_on) {
        var ps = rng ? m.presets_range : m.presets;
        out.push('    <div class="' + c + '__presets" role="group" aria-label="' + esc(m.presets_label) + '">' +
                 ps.map(function (p) { return '<button class="' + c + '__preset" type="button" data-preset="' + p[0] + '">' + esc(p[1]) + "</button>"; }).join("") + "</div>");
      }
      var ws = m.week_start === "sun" ? 6 : 0;
      var extra = "";
      if (m.min) extra += ' data-min="' + mo.iso + "-" + pad(m.min) + '"';
      if (m.blocked) extra += ' data-days="weekdays"';
      if (m.today) extra += ' data-today="' + mo.iso + "-" + pad(m.today) + '"';
      out.push('    <table class="' + c + '__grid" role="grid" aria-labelledby="' + uid + '-month" data-month="' + mo.iso + '" data-week-start="' + (ws ? 0 : 1) + '"' + extra + ">");
      var head = "";
      for (var i = 0; i < 7; i++) head += '<th class="' + c + '__wd" scope="col" abbr="' + esc(m.week_long[(ws + i) % 7]) + '">' + esc(m.week[(ws + i) % 7]) + "</th>";
      out.push("      <thead><tr>" + head + "</tr></thead>");
      out.push("      <tbody>");
      var lead = ((mo.first - ws) % 7 + 7) % 7;
      var today = m.today || 0;
      var filled = !!m.value;
      var sel = filled && !rng ? (m.sel || 0) : 0;
      var rs = filled && rng ? (m.rs || 0) : 0, re = filled && rng ? (m.re || 0) : 0;
      var target = sel || (re ? (rs || 1) : 0) || today || 1;
      for (var r = 0; r < 6; r++) {
        var cells = [];
        for (var k = 0; k < 7; k++) {
          var d = r * 7 + k - lead + 1;
          if (d < 1 || d > mo.days) {
            var n = d < 1 ? mo.prev + d : d - mo.days;
            cells.push('<td class="' + c + "__cell " + c + '__cell--out"><span class="' + c + "__day " + c + '__day--out" aria-hidden="true">' + n + "</span></td>");
            continue;
          }
          var cls = c + "__cell", chosen = false;
          if (d === today) cls += " " + c + "__cell--today";
          if (sel && d === sel) { cls += " " + c + "__cell--sel"; chosen = true; }
          if (re && (rs || 1) <= d && d <= re) {
            chosen = true;
            if (d === rs) cls += " " + c + "__cell--start";
            if (d === re) cls += " " + c + "__cell--end";
            if (d !== rs && d !== re) cls += " " + c + "__cell--in";
          }
          var wd = (mo.first + d - 1) % 7;
          var a = ['class="' + c + '__day"', 'type="button"', 'data-date="' + mo.iso + "-" + pad(d) + '"', 'tabindex="' + (d === target ? 0 : -1) + '"', 'aria-label="' + esc(dayName(m, mo, d)) + '"'];
          if (d === today) a.push('aria-current="date"');
          if ((m.min && d < m.min) || (m.blocked && wd >= 5)) a.push('aria-disabled="true"');
          var picked = chosen ? ' aria-selected="true"' : "";
          cells.push('<td class="' + cls + '"' + picked + "><button " + a.join(" ") + ">" + d + "</button></td>");
        }
        out.push("        <tr>" + cells.join("") + "</tr>");
      }
      out.push("      </tbody>", "    </table>");
      if (m.footer) {
        var btns = rng
          ? '<button class="' + c + '__btn" type="button" data-action="clear">' + esc(m.clear) + "</button>" +
            '<button class="' + c + "__btn " + c + '__btn--primary" type="button" data-action="apply">' + esc(m.apply) + "</button>"
          : '<button class="' + c + '__btn" type="button" data-action="today">' + esc(m.today_btn) + "</button>" +
            '<button class="' + c + '__btn" type="button" data-action="clear">' + esc(m.clear) + "</button>";
        out.push('    <div class="' + c + '__foot">' + btns + "</div>");
      }
      out.push("  </div>");
      return out;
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
  else (root.UGRender = root.UGRender || {}).datepicker = make;
})(this);
