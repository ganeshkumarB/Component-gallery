/* UI Gallery · render-modal.js · the dialog, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_modal_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, tone, size, button layout,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "archive";
      var c = "modal-" + look.id;
      var d = m.tone === "danger";
      var pick = function (k) { return m[d ? "d_" + k : k]; };
      var busy = !!m.loading, err = !!m.error, field = !!m.field;
      var mods = "";
      if (d) mods += " " + c + "--danger";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.stack) mods += " " + c + "--stack";
      if (busy) mods += " " + c + "--busy";
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-title"', 'aria-describedby="' + uid + '-text"'];
      if (busy) attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<dialog " + attrs.join(" ") + ">", '  <form class="' + c + '__form" method="dialog">'];
      var head = "";
      if (m.icon) head += '<span class="' + c + '__icon">' + icon(d ? "warn" : "info", 20) + "</span>";
      head += '<h2 class="' + c + '__title" id="' + uid + '-title">' + esc(pick("title")) + "</h2>";
      if (m.close) {
        head += '<button class="' + c + '__close" type="submit" value="cancel" formnovalidate aria-label="' + esc(m.close_label) + '"' +
          (busy ? " disabled" : "") + ">" + icon("x", 18) + "</button>";
      }
      out.push('    <div class="' + c + '__header">' + head + "</div>");
      out.push('    <div class="' + c + '__body">');
      out.push('      <p class="' + c + '__text" id="' + uid + '-text">' + esc(pick("text")) + "</p>");
      if (err && !field) out.push('      <p class="' + c + '__alert" role="alert">' + icon("alert", 16) + esc(pick("error_text")) + "</p>");
      if (field) {
        var bad = err;
        var val = bad ? m.field_bad : m.field_value;
        var inv = bad ? ' aria-invalid="true" aria-describedby="' + uid + '-error"' : "";
        out.push('      <div class="' + c + '__field"><label class="' + c + '__label" for="' + uid + '-field">' + esc(m.field_label) + "</label>" +
          '<input class="' + c + '__input" id="' + uid + '-field" type="text" value="' + esc(val) + '" required autocomplete="off"' + inv + (busy ? " disabled" : "") + (!busy ? " autofocus" : "") + ">" +
          (bad ? '<p class="' + c + '__error" id="' + uid + '-error">' + icon("alert", 14) + esc(m.field_error) + "</p>" : "") + "</div>");
      }
      out.push("    </div>");
      var foot = "";
      if (m.option) foot += '<label class="' + c + '__option"><input type="checkbox" name="remember"' + (busy ? " disabled" : "") + ">" + esc(m.option_label) + "</label>";
      var dis = busy ? " disabled" : "";
      var auto = (d && !field && !busy) ? " autofocus" : "";
      foot += '<button class="' + c + '__btn" type="submit" value="cancel" formnovalidate' + dis + auto + ">" + esc(m.cancel) + "</button>";
      if (busy) {
        foot += '<button class="' + c + "__btn " + c + '__btn--primary" type="submit" value="confirm" disabled><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(pick("busy")) + "</button>";
      } else {
        foot += '<button class="' + c + "__btn " + c + '__btn--primary" type="submit" value="confirm"' + ((d || field) ? "" : " autofocus") + ">" + esc(pick("primary")) + "</button>";
      }
      out.push('    <div class="' + c + '__footer">' + foot + "</div>");
      if (busy) out.push('    <p class="' + c + '__sr" role="status">' + esc(pick("busy")) + "</p>");
      out.push("  </form>", "</dialog>");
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
  else (root.UGRender = root.UGRender || {}).modal = make;
})(this);
