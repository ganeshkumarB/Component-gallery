/* UI Gallery · render-stat.js · the stat card, rendered in the browser for the Inspector.
   A line-for-line port of render(), tile() and compose() in styles/_stat_model.py; the data (base, icons, sparklines,
   parts) comes from that file through the page. tools/check.py runs both over every look, interaction, direction,
   size, state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "mrr";
      var c = "stat-" + look.id;
      if (m.row) {
        var out = ['<ul class="' + c + '__row" aria-label="' + esc(m.row_label) + '">'];
        m.row_items.forEach(function (it, i) { out.push("  <li>", tile(c, Object.assign({}, m, it), uid + "-" + (i + 1)), "  </li>"); });
        out.push("</ul>");
        return out.join("\n");
      }
      return tile(c, m, uid);
    }

    function tile(c, m, uid) {
      var busy = !!m.loading, err = !!m.error, empty = !!m.empty, locked = !!m.locked;
      var hold = busy || err || empty || locked;
      var stale = !!m.stale && !hold;
      var link = m.interaction === "link" && !hold;
      var trend = m.trend || "up", better = m.better || "up";
      var tone = trend === "flat" ? "flat" : better === "either" ? "neutral" : trend === better ? "good" : "bad";
      var delta = !!m.delta_on;
      var mods = "";
      if (link) mods += " " + c + "--link";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      [["loading", busy], ["error", err], ["empty", empty], ["locked", locked], ["stale", stale]].forEach(function (x) {
        if (x[1]) mods += " " + c + "--" + x[0];
      });
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-label"'];
      if (busy) attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<article " + attrs.join(" ") + ">"];
      var label = esc(m.label);
      if (link) {
        var desc = uid + "-value" + (delta ? " " + uid + "-delta" : "");
        label = '<a class="' + c + '__link" href="' + esc(m.href) + '" aria-describedby="' + desc + '">' + label + "</a>";
      }
      out.push('  <h3 class="' + c + '__label" id="' + uid + '-label">' + label + "</h3>");
      if (busy) {
        out.push('  <span class="' + c + "__skel " + c + '__skel--value" aria-hidden="true"></span>',
          '  <span class="' + c + "__skel " + c + '__skel--delta" aria-hidden="true"></span>');
        if (m.foot_on) out.push('  <span class="' + c + "__skel " + c + '__skel--foot" aria-hidden="true"></span>');
        out.push('  <span class="' + c + '__sr">' + esc(m.loading_text) + "</span>", "</article>");
        return out.join("\n");
      }
      if (err) {
        out.push('  <p class="' + c + '__note">' + icon("alert", 14) + "<span>" + esc(m.error_text) + "</span></p>",
          '  <button class="' + c + '__btn" type="button">' + esc(m.retry) + '<span class="' + c + '__sr">' + esc(fill(m.retry_sr, { t: m.label })) + "</span></button>",
          "</article>");
        return out.join("\n");
      }
      if (locked || empty) {
        var mask = locked ? "••••••" : "—", said = locked ? m.locked_value : m.empty_value, note = locked ? m.locked_text : m.empty_text;
        out.push('  <p class="' + c + '__value"><span class="' + c + '__mask" aria-hidden="true">' + mask + '</span><span class="' + c + '__sr">' + esc(said) + "</span></p>");
        if (note) out.push('  <p class="' + c + '__note">' + (locked ? icon("lock", 14) : "") + "<span>" + esc(note) + "</span></p>");
        out.push("</article>");
        return out.join("\n");
      }
      var num = m.full
        ? '<span class="' + c + '__num" aria-hidden="true" title="' + esc(m.full) + '">' + esc(m.value) + '</span><span class="' + c + '__sr">' + esc(m.full) + "</span>"
        : '<span class="' + c + '__num">' + esc(m.value) + "</span>";
      var unit = m.unit ? '<span class="' + c + '__unit">' + esc(m.unit) + "</span>" : "";
      out.push('  <p class="' + c + '__value" id="' + uid + '-value">' + num + unit + "</p>");
      if (delta) {
        var word = tone === "good" ? m.better_word : tone === "bad" ? m.worse_word : "";
        var period = m.period ? ' <span class="' + c + '__period">' + esc(m.period) + "</span>" : "";
        var sr = word ? '<span class="' + c + '__sr">' + esc(word) + "</span>" : "";
        out.push('  <p class="' + c + "__delta " + c + "__delta--" + tone + '" id="' + uid + '-delta"><span class="' + c + '__change">' + icon(trend, 14) +
          esc(m["change_" + trend]) + "</span>" + period + sr + "</p>");
      }
      if (m.spark) {
        out.push('  <svg class="' + c + '__spark" role="img" aria-label="' + esc(m["spark_" + trend]) + '" viewBox="0 0 120 28" preserveAspectRatio="none">' +
          '<polyline points="' + D.sparks[trend] + '" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>');
      }
      if (stale) out.push('  <p class="' + c + "__foot " + c + '__foot--stale">' + icon("clock", 14) + "<span>" + esc(m.stale_text) + "</span></p>");
      else if (m.foot_on && m.foot) out.push('  <p class="' + c + '__foot">' + esc(m.foot) + "</p>");
      if (m.more && !link) {
        out.push('  <a class="' + c + '__more" href="' + esc(m.href) + '">' + esc(m.more_text) + '<span class="' + c + '__sr">' + esc(fill(m.more_sr, { t: m.label })) + "</span></a>");
      }
      out.push("</article>");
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
  else (root.UGRender = root.UGRender || {}).stat = make;
})(this);
