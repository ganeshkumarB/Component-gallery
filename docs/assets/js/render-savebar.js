/* Kalai Kit · render-savebar.js · the save bar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_savebar_model.py; the data (base, parts) comes from that
   file through the page. tools/check.py runs both over every look, placement, size, state, content case, edge case
   and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0), c = "savebar-" + look.id, mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.end) mods += " " + c + "--end";
      var attrs = ['class="' + c + mods + '"', 'role="region"', 'aria-label="' + esc(m.label) + '"', 'data-ug="savebar"', 'data-state="' + m.state + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var busy = m.state === "saving" ? ' aria-disabled="true"' : "";
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__bar">', '    <span class="' + c + '__mark" aria-hidden="true"></span>', '    <div class="' + c + '__text">',
        '      <p class="' + c + '__status" role="status">' + esc(m.msg) + "</p>"];
      if (m.detail_on && m.detail) out.push('      <p class="' + c + '__detail">' + esc(m.detail) + "</p>");
      out.push("    </div>");
      if (m.state !== "saved") {
        out.push('    <div class="' + c + '__actions">');
        if (m.discard_on) out.push('      <button class="' + c + "__btn " + c + '__discard" type="reset"' + busy + ">" + esc(m.discard) + "</button>");
        out.push('      <button class="' + c + "__btn " + c + '__save" type="submit"' + busy + ">" + esc(m.save) + "</button>");
        out.push("    </div>");
      }
      out.push("  </div>", "</div>");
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
  else (root.UGRender = root.UGRender || {}).savebar = make;
})(this);
