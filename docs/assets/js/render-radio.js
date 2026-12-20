/* UI Gallery · render-radio.js · the radio group, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_radio_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) {
      return D.svg.replace(/\{s\}/g, String(size || 14)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "plan";
      var c = "radio-" + look.id, mods = "";
      if (m.layout === "row" || m.layout === "grid") mods += " " + c + "--" + m.layout;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.disabled) attrs.push("disabled");
      var described = [m.show_hint ? uid + "-hint" : "", m.error ? uid + "-msg" : ""].filter(Boolean).join(" ");
      if (described) attrs.push('aria-describedby="' + described + '"');
      var checked = m.checked || "";
      var opts = m.options.slice();
      if (m.other) opts.push({ value: "other", label: m.other_label });

      var out = ["<fieldset " + attrs.join(" ") + ">", '  <legend class="' + c + '__legend">' + esc(m.legend) + "</legend>"];
      if (m.show_hint) out.push('  <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.hint) + "</p>");
      out.push('  <div class="' + c + '__list">');
      opts.forEach(function (o) {
        var off = m.disabled_opt && o.value === "enterprise";
        var a = ['class="' + c + '__input"', 'type="radio"', 'name="' + uid + '"', 'value="' + o.value + '"'];
        if (o.value === checked) a.push("checked");
        if (off) a.push("disabled");
        if (m.required) a.push("required");
        if (m.error) a.push('aria-invalid="true"');
        var desc = off ? m.reason : (m.descs ? (o.desc || "") : "");
        if (desc) a.push('aria-describedby="' + uid + "-" + o.value + '-desc"');
        var text = '<span class="' + c + '__label" id="' + uid + "-" + o.value + '-label">' + esc(o.label) + "</span>";
        if (desc) text += '<span class="' + c + '__desc" id="' + uid + "-" + o.value + '-desc">' + esc(desc) + "</span>";
        var meta = m.metas && o.meta ? '<span class="' + c + '__meta">' + esc(o.meta) + "</span>" : "";
        out.push('    <label class="' + c + '__option">', "      <input " + a.join(" ") + ">", '      <span class="' + c + '__text">' + text + "</span>" + meta, "    </label>");
        if (o.value === "other") out.push('    <div class="' + c + '__other"><input class="' + c + '__field" type="text" name="' + uid + '-other" aria-labelledby="' + uid + '-other-label" placeholder="' + esc(m.other_field) + '"></div>');
      });
      out.push("  </div>");
      if (m.error) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + icon("alert") + esc(m.error) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).radio = make;
})(this);
