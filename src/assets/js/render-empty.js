/* UI Gallery · render-empty.js · the empty state, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_empty_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, situation, alignment, size,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "empty-" + look.id;
      var kind = m.kind || "first";
      var k = m.kinds[kind];
      var mods = " " + c + "--" + kind;
      if (m.align === "start") mods += " " + c + "--start";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (kind === "search") attrs.push('role="status"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = [];
      if (m.icon_on) out.push('  <span class="' + c + '__icon" aria-hidden="true">' + D.svg.replace("{p}", D.icons[kind]) + "</span>");
      out.push('  <h3 class="' + c + '__title">' + esc(k.title) + "</h3>");
      out.push('  <p class="' + c + '__help">' + esc(k.help) + "</p>");
      var acts = "";
      if (m.action_on && k.action) {
        acts += m.working
          ? '<button class="' + c + '__action" type="button" aria-disabled="true"><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(k.working) + "</button>"
          : '<button class="' + c + '__action" type="button">' + esc(k.action) + "</button>";
      }
      if (m.link_on && k.link) acts += '<a class="' + c + '__link" href="/help">' + esc(k.link) + "</a>";
      if (acts) out.push('  <div class="' + c + '__actions">' + acts + "</div>");
      return "<div " + attrs.join(" ") + ">\n" + out.join("\n") + "\n</div>";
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
  else (root.UGRender = root.UGRender || {}).empty = make;
})(this);
