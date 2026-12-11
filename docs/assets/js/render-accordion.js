/* UI Gallery · render-accordion.js · the accordion, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_accordion_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, marker, side, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 18)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "settings";
      var c = "acc-" + look.id, mods = "";
      if (m.marker === "plus") mods += " " + c + "--plus";
      if (m.side === "start") mods += " " + c + "--start";
      if (m.icons) mods += " " + c + "--icons";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var d = m.dir ? ' dir="' + m.dir + '"' : "";
      var out = ['<div class="' + c + mods + '"' + d + ">"];
      m.items.forEach(function (it, i) {
        var title = '<span class="' + c + '__label">' + esc(it.label) + "</span>";
        var lead = m.icons ? icon(it.icon, 18, c + "__icon") : "";
        var count = m.counts ? '<span class="' + c + '__count">' + esc(it.count) + '<span class="' + c + '__sr"> ' + esc(m.count_sr) + "</span></span>" : "";
        if (m.disabled && i === 2) {
          title += '<span class="' + c + '__reason">' + esc(m.reason) + "</span>";
          out.push('  <div class="' + c + "__item " + c + '__item--locked">',
            '    <div class="' + c + "__head " + c + '__head--locked">' + lead + '<span class="' + c + '__title">' + title + "</span>" + count + icon("lock", 16, c + "__lock") + "</div>",
            "  </div>");
          return;
        }
        if (m.descs) title += '<span class="' + c + '__desc">' + esc(it.desc) + "</span>";
        var isOpen = m.all_open || (i === 0 && !m.closed);
        var attrs = 'class="' + c + '__item"' + (isOpen ? " open" : "") + (m.exclusive ? ' name="' + uid + '"' : "");
        var body = m.loading && i === 0
          ? '<div class="' + c + '__body" aria-busy="true"><span class="' + c + '__loading" role="status"><span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(m.loading_text) + "</span></div>"
          : '<div class="' + c + '__body"><p class="' + c + '__text">' + esc(it.body) + "</p></div>";
        out.push("  <details " + attrs + ">",
          '    <summary class="' + c + '__head">' + lead + '<span class="' + c + '__title">' + title + "</span>" + count + '<span class="' + c + '__marker" aria-hidden="true"></span></summary>',
          "    " + body,
          "  </details>");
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
  else (root.UGRender = root.UGRender || {}).accordion = make;
})(this);
