/* UI Gallery · render-chips.js · the chip row, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_chips_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, kind, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "status";
      var c = "chip-" + look.id, kind = m.kind || "filter", mods = "";
      if (m.scroll) mods += " " + c + "--scroll";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.disabled) attrs.push("disabled");
      var hint = m.disabled_opt && kind !== "input";
      if (hint) attrs.push('aria-describedby="' + uid + '-hint"');
      var legend = kind === "input" ? m.input_legend : kind === "action" ? m.action_legend : m.legend;
      var hidden = m.show_legend ? "" : " " + c + "__legend--hidden";
      var out = ["<fieldset " + attrs.join(" ") + ">", '  <legend class="' + c + "__legend" + hidden + '">' + esc(legend) + "</legend>", '  <div class="' + c + '__list">'];
      var checked = m.checked || [];
      if (kind === "input") {
        m.values.forEach(function (v) {
          out.push('    <span class="' + c + "__chip " + c + '__chip--input"><span class="' + c + '__label"><span class="' + c + '__text">' + esc(v) + "</span></span>" +
            '<button class="' + c + '__remove" type="button" data-ug="remove" aria-label="' + esc(m.remove_label + " " + v) + '">' + icon("x", 14, "", 2.5) + "</button></span>");
        });
      } else if (kind === "action") {
        m.actions.forEach(function (o) {
          var off = m.disabled_opt && o.value === "translate" ? " disabled" : "";
          var art = m.icons ? icon(o.icon, 16, c + "__icon") : "";
          out.push('    <button class="' + c + "__chip " + c + '__chip--action" type="button"' + off + '><span class="' + c + '__label">' + art + '<span class="' + c + '__text">' + esc(o.label) + "</span></span></button>");
        });
      } else {
        var radio = kind === "choice", first = checked.length ? checked[0] : "";
        m.options.forEach(function (o) {
          var a = ['class="' + c + '__input"', 'type="' + (radio ? "radio" : "checkbox") + '"', 'name="' + uid + '"', 'value="' + o.value + '"'];
          if (radio ? o.value === first : checked.indexOf(o.value) > -1) a.push("checked");
          if (m.disabled_opt && o.value === "blocked") a.push("disabled");
          var art = m.icons ? icon(o.icon, 16, c + "__icon") : "";
          var count = m.counts ? '<span class="' + c + '__count">' + esc(o.count) + "</span>" : "";
          out.push('    <label class="' + c + '__chip"><input ' + a.join(" ") + '><span class="' + c + '__label">' + icon("check", 16, c + "__check", 2.5) + art +
            '<span class="' + c + '__text">' + esc(o.label) + "</span>" + count + "</span></label>");
        });
      }
      out.push("  </div>");
      if (m.clear && kind === "filter") out.push('  <button class="' + c + '__clear" type="button" data-ug="clear">' + esc(m.clear_label) + "</button>");
      if (hint) out.push('  <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.reason) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).chips = make;
})(this);
