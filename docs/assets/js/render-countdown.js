/* UI Gallery · render-countdown.js · countdown timers, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_countdown_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function icon(name, cls) { return sub(sub(D.icons.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{p}", D.icons[name]); }

    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "cd-" + look.id;
      var state = m.state || "";
      var ended = state === "ended", paused = state === "paused";
      var attrs = ['class="' + c + (m.short ? " " + c + "--short" : "") + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="countdown"');
      if (m.demo) attrs.push('data-cd-demo="' + esc(m.demo) + '"');
      if (m.ending) attrs.push('data-ending="' + esc(m.ending) + '"');
      if (state) attrs.push('data-state="' + state + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.show_label) out.push('  <p class="' + c + '__label">' + esc(m.label) + "</p>");
      out.push('  <div class="' + c + '__timer" role="timer" aria-live="off" aria-label="' + esc(m.name) + '" hidden>');
      m.units.forEach(function (u) {
        if (u[0] === "s" && !m.show_seconds) return;
        var f = u[2].map(function (p) { return " data-" + p[0] + '="' + esc(p[1]) + '"'; }).join("");
        var ab = m.short ? '<span class="' + c + '__abbr" aria-hidden="true">' + esc(u[3]) + "</span> " : "";
        out.push('    <span class="' + c + '__unit" data-unit="' + u[0] + '"><span class="' + c + '__num">00</span> ' + ab + '<span class="' + c + '__name"' + f + ">" + esc(u[1]) + "</span></span>");
      });
      out.push("  </div>");
      out.push('  <div class="' + c + '__meta">');
      var flag = '<span class="' + c + '__flag" data-ending="' + esc(m.flag_ending) + '" data-paused="' + esc(m.flag_paused) + '" hidden>' +
                 D.icons.clock + '<span class="' + c + '__flag-label"></span></span>';
      out.push('    <p class="' + c + '__when">' + flag + '<span class="' + c + '__ends"><span class="' + c + '__verb" data-ended="' + esc(m.verb_ended) + '">' +
               esc(ended ? m.verb_ended : m.verb) + '</span> <time class="' + c + '__date" datetime="' + esc(m.datetime) + '">' + esc(m.date) + "</time></span></p>");
      if (m.show_pause && !ended) {
        out.push('    <button class="' + c + '__pause" type="button" data-pause="' + esc(m.pause) + '" data-resume="' + esc(m.resume) + '" hidden>' +
                 icon("bars", c + "__bars") + icon("play", c + "__play") + '<span class="' + c + '__pause-label">' + esc(paused ? m.resume : m.pause) + "</span></button>");
      }
      out.push("  </div>");
      var at = m.milestones.map(function (p) { return " data-at-" + p[0] + '="' + esc(p[1]) + '"'; }).join("");
      out.push('  <p class="' + c + '__live" role="status"' + at + ' data-ended="' + esc(m.ended_text) + '"></p>');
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
  else (root.UGRender = root.UGRender || {}).countdown = make;
})(this);
