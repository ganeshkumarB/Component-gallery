/* UI Gallery · render-tabs.js · tabs, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_tabs_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, width, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "project";
      var c = "tabs-" + look.id, mods = "";
      if (m.fill) mods += " " + c + "--fill";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.many) mods += " " + c + "--many";
      var attrs = ['class="' + c + mods + '"', 'data-ug="tabs"'];
      if (m.manual) attrs.push('data-activation="manual"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var tabs = m.many ? m.tabs.slice(0, 3).concat(m.more, m.tabs.slice(3)) : m.tabs;
      var out = ["<div " + attrs.join(" ") + ">",
        '  <div class="' + c + '__list" role="tablist" aria-label="' + esc(m.aria) + '">'];
      tabs.forEach(function (t, i) {
        var a = ['class="' + c + '__tab"', 'role="tab"', 'type="button"', 'id="' + uid + "-tab-" + t.id + '"',
          'aria-selected="' + (i === 0 ? "true" : "false") + '"', 'aria-controls="' + uid + "-panel-" + t.id + '"'];
        if (i) a.push('tabindex="-1"');
        if (m.disabled && t.id === "settings") a.push('aria-disabled="true"', 'aria-describedby="' + uid + '-why"');
        var inner = m.icons ? icon(t.icon, 16, c + "__icon") : "";
        inner += '<span class="' + c + '__label">' + esc(t.label) + "</span>";
        if (m.counts && t.count) inner += '<span class="' + c + '__count">' + esc(t.count) + "</span>";
        out.push("    <button " + a.join(" ") + ">" + inner + "</button>");
      });
      out.push("  </div>");
      if (m.disabled) out.push('  <p class="' + c + '__why" id="' + uid + '-why">' + icon("lock", 12) + esc(m.reason) + "</p>");
      tabs.forEach(function (t, i) {
        var a = ['class="' + c + '__panel"', 'role="tabpanel"', 'id="' + uid + "-panel-" + t.id + '"', 'aria-labelledby="' + uid + "-tab-" + t.id + '"', 'tabindex="0"'];
        if (i) a.push("hidden");
        var body;
        if (i === 0 && m.loading) {
          a.push('aria-busy="true"');
          body = '<p class="' + c + '__loading" role="status"><span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(m.loading_text) + "</p>";
        } else {
          body = '<p class="' + c + '__text">' + esc(t.text) + "</p>";
        }
        out.push("  <div " + a.join(" ") + ">" + body + "</div>");
      });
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
  else (root.UGRender = root.UGRender || {}).tabs = make;
})(this);
