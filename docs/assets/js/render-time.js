/* UI Gallery · render-time.js · the time picker, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_time_model.py; the data (base, icons, parts) comes from
   that file through the page. tools/check.py runs both over every look, mode, clock, step, size, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function mod(t) { return ((t % 1440) + 1440) % 1440; }
  function hm(t) { t = mod(t); return pad(Math.floor(t / 60)) + ":" + pad(t % 60); }
  function make(D) {
    function icon(name, cls, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]).replace("{cls}", cls); }
    function fmt(m, t) {
      t = mod(t);
      var h = Math.floor(t / 60), mi = t % 60;
      if (m.clock === "24") return pad(h) + ":" + pad(mi);
      return m.t12.replace("{h}", String(h % 12 || 12)).replace("{mm}", pad(mi)).replace("{ap}", h >= 12 ? m.pm : m.am);
    }
    function dur(m, d) {
      var h = Math.floor(d / 60), mi = d % 60;
      var t = h && mi ? m.dur_hm : h ? m.dur_h : m.dur_m;
      return t.replace("{h}", String(h)).replace("{m}", String(mi));
    }

    function render(look, m0, uid) {
      uid = uid || "meet";
      var m = Object.assign({}, D.base, m0);
      var c = "time-" + look.id;
      var rng = !!m.range;
      var ro = !!m.readonly, off = !!m.disabled;
      var opened = !!m.open && !ro && !off;
      var filled = !m.empty;
      var typed = m.typed || "";
      var owner = rng && filled ? "end" : "start";
      var err = m.error || "";
      var msg = err || m.hint || "";
      var zone = m.zone || "";
      var h24 = m.clock === "24";
      var rows = windowRows(m, rng, owner, filled, typed);
      var active = null;
      if (m.active) active = m.active;
      else for (var i = 0; i < rows.length; i++) if (rows[i].sel) { active = rows[i].a; break; }
      var mods = rng ? " " + c + "--range" : "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="time"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (rng) {
        out.push('  <span class="' + c + '__label" id="' + uid + '-label">' + esc(m.range_label) + "</span>");
        out.push('  <div class="' + c + '__control" role="group" aria-labelledby="' + uid + '-label">');
      } else {
        out.push('  <label class="' + c + '__label" id="' + uid + '-label" for="' + uid + '">' + esc(m.label) + "</label>");
        out.push('  <div class="' + c + '__control">');
      }
      if (m.icon) out.push("    " + icon("clock", c + "__icon"));
      var desc = [zone ? uid + "-zone" : "", msg ? uid + "-msg" : ""].filter(function (x) { return x; }).join(" ");
      function field(fid, value, name, own) {
        var a = ['class="' + c + '__field"', 'id="' + fid + '"', 'type="text"', 'autocomplete="off"', 'placeholder="' + esc(h24 ? m.ph24 : m.ph12) + '"'];
        if (!ro) {
          a.push('role="combobox"', 'aria-autocomplete="list"', 'aria-expanded="' + (opened && own ? "true" : "false") + '"', 'aria-controls="' + uid + '-list"');
          if (opened && own && active !== null) a.push('aria-activedescendant="' + uid + "-o" + mod(active) + '"');
        }
        if (value) a.push('value="' + esc(value) + '"');
        if (name) a.push('aria-label="' + esc(name) + '"');
        if (err && (fid === uid || !typed)) a.push('aria-invalid="true"');
        if (desc) a.push('aria-describedby="' + desc + '"');
        if (off) a.push("disabled");
        if (ro) a.push("readonly");
        return "    <input " + a.join(" ") + ">";
      }
      if (rng) {
        out.push(field(uid, typed || (filled ? fmt(m, m.rs) : ""), m.start_label, owner === "start"));
        out.push('    <span class="' + c + '__dash" aria-hidden="true">–</span>');
        out.push(field(uid + "-end", filled ? fmt(m, m.re) : "", m.end_label, owner === "end"));
      } else {
        out.push(field(uid, typed || (filled ? fmt(m, m.at) : ""), "", true));
      }
      if (zone) out.push('    <span class="' + c + '__zone" id="' + uid + '-zone">' + esc(zone) + "</span>");
      out.push("  </div>");
      if (msg) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + (err ? icon("alert", c + "__alert", 14) : "") + esc(msg) + "</p>");
      if (!ro) out = out.concat(list(c, m, uid, rng, owner, opened, rows, active));
      out.push("</div>");
      return out.join("\n");
    }

    function windowRows(m, rng, owner, filled, typed) {
      var step = m.step, n = m.rows, out = [], i, a;
      if (owner === "end") {
        var rs = m.rs;
        var d = mod(m.re - rs) || step;
        var first = Math.max(step, d - 2 * step);
        for (i = 0; i < n; i++) {
          a = rs + first + i * step;
          out.push({ a: a, d: a - rs, sel: a === rs + d && !typed });
        }
      } else {
        var center = rng ? m.rs : m.at;
        var f = Math.max(0, Math.min(center - 2 * step, 1440 - n * step));
        f -= f % step;
        var pick = filled && !typed && !rng;
        for (i = 0; i < n; i++) {
          a = f + i * step;
          out.push({ a: a, d: null, sel: pick && a === m.at });
        }
      }
      return out;
    }

    function list(c, m, uid, rng, owner, opened, rows, active) {
      var la = ['class="' + c + '__list"', 'role="listbox"', 'id="' + uid + '-list"'];
      if (rng) la.push('aria-label="' + esc(owner === "end" ? m.end_label : m.start_label) + '"');
      else la.push('aria-labelledby="' + uid + '-label"');
      la.push('data-step="' + m.step + '"');
      la.push('data-clock="' + (m.clock === "24" ? 24 : 12) + '"');
      if (m.min) la.push('data-min="' + hm(m.min) + '"');
      if (m.max) la.push('data-max="' + hm(m.max) + '"');
      if (m.busy && m.busy.length) la.push('data-busy="' + m.busy.map(hm).join(" ") + '" data-busy-text="' + esc(m.busy_text) + '"');
      if (m.skip && m.skip.length) la.push('data-skip="' + m.skip.map(hm).join(" ") + '" data-skip-text="' + esc(m.skip_text) + '"');
      if (rng) {
        if (m.durations) la.push('data-dur="' + esc(m.dur_h) + "|" + esc(m.dur_m) + "|" + esc(m.dur_hm) + '"');
        la.push('data-next="' + esc(m.next_day) + '"');
      }
      var out = ['  <div class="' + c + '__pop"' + (opened ? "" : " hidden") + ">", "    <ul " + la.join(" ") + ">"];
      var limits = !!(m.min || m.max), busy = m.busy || [], skips = m.skip || [];
      rows.forEach(function (r) {
        var a = r.a, t = mod(a), nxt = a >= 1440;
        var skip = skips.indexOf(t) > -1;
        var dis = (m.min && t < m.min) || (m.max && t > m.max) || (nxt && limits) || skip;
        var cls = c + "__option" + (active !== null && a === active ? " " + c + "__option--active" : "");
        var o = ['class="' + cls + '"', 'role="option"', 'id="' + uid + "-o" + t + '"', 'data-time="' + hm(t) + '"', 'aria-selected="' + (r.sel ? "true" : "false") + '"'];
        if (dis) o.push('aria-disabled="true"');
        var body = icon("check", c + "__check", 14) + '<span class="' + c + '__time">' + esc(fmt(m, t)) + "</span>";
        if (r.d !== null && m.durations) body += '<span class="' + c + '__dur"> ' + esc(dur(m, r.d)) + "</span>";
        var note = skip ? m.skip_text : busy.indexOf(t) > -1 ? m.busy_text : nxt ? m.next_day : "";
        if (note) body += '<span class="' + c + '__meta"> ' + esc(note) + "</span>";
        out.push("      <li " + o.join(" ") + ">" + body + "</li>");
      });
      out.push("    </ul>", "  </div>");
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
  else (root.UGRender = root.UGRender || {}).time = make;
})(this);
