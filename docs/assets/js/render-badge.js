/* UI Gallery · render-badge.js · the badge, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_badge_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, tone, marker, size, shape,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "badge-" + look.id;
      var tone = m.tone || "success";
      var empty = !!m.empty, busy = !!m.loading;
      if (empty) tone = "neutral";
      var mods = " " + c + "--" + tone;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.rounded) mods += " " + c + "--rounded";
      if (empty) mods += " " + c + "--empty";
      if (busy) mods += " " + c + "--loading";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (busy) return "<span " + attrs.join(" ") + '><span class="' + c + '__sr">' + esc(m.loading_label) + "</span></span>";
      var out = "";
      if (m.prefix_on) out += '<span class="' + c + '__sr">' + esc(m.prefix) + "</span>";
      var marker = m.marker || "dot";
      if (marker === "dot" || (empty && marker !== "none")) out += '<span class="' + c + '__dot" aria-hidden="true"></span>';
      else if (marker === "icon") out += D.svg.replace("{cls}", c + "__icon").replace(/\{s\}/g, "12").replace("{p}", D.icons[tone]);
      out += '<span class="' + c + '__label">' + esc(empty ? m.empty_label : m.labels[tone]) + "</span>";
      if (m.count_on && !empty) {
        out += m.overflow
          ? '<span class="' + c + '__count"><span aria-hidden="true">' + esc(m.many) + '</span><span class="' + c + '__sr">' + esc(m.many_sr) + "</span></span>"
          : '<span class="' + c + '__count">' + esc(m.count) + "</span>";
      }
      return "<span " + attrs.join(" ") + ">" + out + "</span>";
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
  else (root.UGRender = root.UGRender || {}).badge = make;
})(this);
