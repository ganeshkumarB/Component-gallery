/* UI Gallery · render-button.js · the Button anatomy, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_button_model.py; the data (base, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, tone, size,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "publish";
      var c = "btn-" + look.id, mods = "";
      if (m.tone) mods += " " + c + "--" + m.tone;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.block) mods += " " + c + "--block";
      if (m.icon_only) mods += " " + c + "--icon-only";
      if (m.loading) mods += " " + c + "--loading";
      var tag = m.href ? "a" : "button";
      var attrs = ['class="' + c + mods + '"'];
      attrs.push(tag === "a" ? 'href="' + esc(m.href) + '"' : 'type="' + (m.type || "button") + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.icon_only) attrs.push('aria-label="' + esc(m.label) + '"');
      if (m.disabled && tag === "button") attrs.push("disabled");
      if (m.loading || m.unavailable) attrs.push('aria-disabled="true"');
      if (m.why) attrs.push('aria-describedby="' + uid + '-why"');
      var inner = [];
      if (m.icon_only) inner.push('<span class="' + c + '__icon">' + icon(m.icon || "more") + "</span>");
      else {
        if (m.icon) inner.push('<span class="' + c + '__icon">' + icon(m.icon) + "</span>");
        inner.push('<span class="' + c + '__label">' + esc(m.label) + "</span>");
        if (m.count) inner.push('<span class="' + c + '__count">' + m.count + "</span>");
        if (m.arrow) inner.push('<span class="' + c + '__arrow">' + icon("arrow") + "</span>");
      }
      if (m.loading) inner.push('<span class="' + c + '__spin" aria-hidden="true"></span>');
      var out = ["<" + tag + " " + attrs.join(" ") + ">"].concat(inner.map(function (x) { return "  " + x; }), ["</" + tag + ">"]);
      if (m.why) out = ['<div class="' + c + '__wrap">'].concat(out.map(function (x) { return "  " + x; }), ['  <p class="' + c + '__why" id="' + uid + '-why">' + esc(m.why) + "</p>", "</div>"]);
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
  else (root.UGRender = root.UGRender || {}).button = make;
})(this);
