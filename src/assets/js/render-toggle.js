/* UI Gallery · render-toggle.js · the switch, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_toggle_model.py; the data (base, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, layout, size,
   state, content case, edge case and part combination and fails the build if one character differs. */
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
      var m = Object.assign({}, D.base, m0); uid = uid || "email-alerts";
      var c = "toggle-" + look.id, mods = "";
      if (m.layout === "row") mods += " " + c + "--row";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var locked = m.locked;
      var desc = locked ? m.reason : (m.descs ? m.desc : "");
      var msg = m.saving || m.failed;
      var a = ['class="' + c + '__input"', 'type="checkbox"', 'role="switch"'];
      if (m.checked) a.push("checked");
      if (m.disabled || locked) a.push("disabled");
      if (m.saving) a.push('aria-busy="true"', 'aria-disabled="true"');
      var described = [desc ? uid + "-desc" : "", msg ? uid + "-msg" : ""].filter(Boolean).join(" ");
      if (described) a.push('aria-describedby="' + described + '"');
      var thumb = m.icons ? icon("check", 12, c + "__on", 3) + icon("cross", 12, c + "__off", 3) : "";
      var text = '<span class="' + c + '__label">' + esc(m.label) + "</span>";
      if (m.word) text += '<span class="' + c + '__state" aria-hidden="true"><span class="' + c + '__state-on">' + esc(m.on_word) + "</span>" +
        '<span class="' + c + '__state-off">' + esc(m.off_word) + "</span></span>";
      if (desc) text += '<span class="' + c + '__desc" id="' + uid + '-desc">' + (locked ? icon("lock", 12) : "") + esc(desc) + "</span>";
      var out = ["<div " + attrs.join(" ") + ">",
        '  <label class="' + c + '__control">',
        "    <input " + a.join(" ") + ">",
        '    <span class="' + c + '__track"><span class="' + c + '__thumb">' + thumb + "</span></span>",
        '    <span class="' + c + '__text">' + text + "</span>",
        "  </label>"];
      if (m.saving) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg" role="status"><span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(m.saving_text) + "</p>");
      else if (m.failed) out.push('  <p class="' + c + "__msg " + c + '__msg--error" id="' + uid + '-msg" role="alert">' + icon("alert") + esc(m.error_text) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).toggle = make;
})(this);
