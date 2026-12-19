/* UI Gallery · render-segmented.js · the segmented control, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_segmented_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, width, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) {
      return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "view";
      var c = "seg-" + look.id, mods = "";
      if (m.fill) mods += " " + c + "--fill";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.disabled) attrs.push("disabled");
      if (m.disabled_opt) attrs.push('aria-describedby="' + uid + '-hint"');
      var only = m.icon_only;
      var hidden = m.show_legend ? "" : " " + c + "__legend--hidden";
      var out = ["<fieldset " + attrs.join(" ") + ">", '  <legend class="' + c + "__legend" + hidden + '">' + esc(m.legend) + "</legend>", '  <div class="' + c + '__track">'];
      m.options.forEach(function (o) {
        var a = ['class="' + c + '__input"', 'type="radio"', 'name="' + uid + '"', 'value="' + o.value + '"'];
        if (o.value === (m.checked || "")) a.push("checked");
        if (m.disabled_opt && o.value === "calendar") a.push("disabled");
        var art = (m.icons || only) && o.icon ? icon(o.icon) : "";
        var text = '<span class="' + c + "__text" + (only ? " " + c + "__text--hidden" : "") + '">' + esc(o.label) + "</span>";
        var mod = only ? " " + c + "__option--icon" : "";
        var tip = only ? ' title="' + esc(o.label) + '"' : "";
        out.push('    <label class="' + c + "__option" + mod + '"' + tip + ">", "      <input " + a.join(" ") + ">", '      <span class="' + c + '__label">' + art + text + "</span>", "    </label>");
      });
      out.push("  </div>");
      if (m.disabled_opt) out.push('  <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.reason) + "</p>");
      out.push("</fieldset>");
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
  else (root.UGRender = root.UGRender || {}).segmented = make;
})(this);
