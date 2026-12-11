/* UI Gallery · render-checkbox.js · the checkbox and radio group, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_checkbox_model.py; the data (base, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, type, size,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 14)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "updates";
      var c = "check-" + look.id, radio = m.type === "radio", kind = radio ? "radio" : "checkbox", single = m.single, mods = "";
      if (radio) mods += " " + c + "--radio";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.end) mods += " " + c + "--end";
      if (m.cols) mods += " " + c + "--cols";
      var tag = single ? "div" : "fieldset";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.disabled && !single) attrs.push("disabled");
      var described = [m.show_hint && !single ? uid + "-hint" : "", m.error ? uid + "-msg" : ""].filter(Boolean).join(" ");
      if (described) attrs.push('aria-describedby="' + described + '"');
      var checked = m.checked || [], opts = m.options;

      function option(o, extra, mod) {
        extra = extra || ""; mod = mod || "";
        var a = ['class="' + c + '__input"', 'type="' + kind + '"'];
        if (!extra) a.push('name="' + uid + '"', 'value="' + o.value + '"');
        extra.split(" ").forEach(function (x) { if (x) a.push(x); });
        var off = m.disabled_opt && o.value === "sms";
        if (checked.indexOf(o.value) > -1) a.push("checked");
        if (off || (single && m.disabled)) a.push("disabled");
        if (m.error) a.push('aria-invalid="true"');
        var desc = off ? m.reason : (m.descs ? (o.desc || "") : "");
        if (desc) a.push('aria-describedby="' + uid + "-" + o.value + '-desc"');
        var text = '<span class="' + c + '__label">' + esc(o.label) + "</span>";
        if (desc) text += '<span class="' + c + '__desc" id="' + uid + "-" + o.value + '-desc">' + esc(desc) + "</span>";
        return ['    <label class="' + c + "__option" + mod + '">', "      <input " + a.join(" ") + ">", '      <span class="' + c + '__text">' + text + "</span>", "    </label>"];
      }

      var out = ["<" + tag + " " + attrs.join(" ") + ">"];
      if (!single) {
        out.push('  <legend class="' + c + '__legend">' + esc(m.legend) + "</legend>");
        if (m.show_hint) out.push('  <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.hint) + "</p>");
      }
      out.push('  <div class="' + c + '__list">');
      if (m.all && !radio && !single) {
        var n = opts.filter(function (o) { return checked.indexOf(o.value) > -1; }).length;
        var state = n === opts.length ? "checked" : n ? "data-mixed" : "";
        out = out.concat(option({ value: "all", label: m.all_label }, 'data-ug="all" ' + state, " " + c + "__option--all"));
      }
      opts.forEach(function (o) { out = out.concat(option(o)); });
      out.push("  </div>");
      if (m.error) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + icon("alert") + esc(m.error) + "</p>");
      out.push("</" + tag + ">");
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
  else (root.UGRender = root.UGRender || {}).checkbox = make;
})(this);
