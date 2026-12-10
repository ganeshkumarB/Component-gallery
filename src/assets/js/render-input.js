/* UI Gallery · render-input.js · the Text input anatomy, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_input_model.py; the data (base, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "workspace";
      var c = "input-" + look.id, fl = look.float;
      var mods = ["success", "loading"].filter(function (k) { return m[k]; }).map(function (k) { return " " + c + "--" + k; }).join("");
      var dir = m.dir ? ' dir="' + m.dir + '"' : "";
      var ug = m.count ? ' data-ug="field"' : "";
      var opt = m.optional ? ' <span class="' + c + '__opt">(optional)</span>' : "";
      var label = m.aria_only ? "" : '<label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + opt + "</label>";
      var msg = m.error || m.success_msg || m.hint;
      var msgIcon = m.error ? icon("alert") : m.success_msg ? icon("check") : m.count ? icon("alert") : "";
      var described = [msg ? uid + "-msg" : "", m.count ? uid + "-count" : "", m.describe || ""].filter(Boolean).join(" ");
      var tag = m.multiline ? "textarea" : "input";
      var attrs = ['class="' + c + '__field"', 'id="' + uid + '"'];
      if (tag === "input") {
        attrs.push('type="' + (m.type || "text") + '"');
        if (m.value) attrs.push('value="' + esc(m.value) + '"');
      } else attrs.push('rows="3"');
      if (m.inputmode) attrs.push('inputmode="' + m.inputmode + '"');
      var ph = fl ? " " : (m.placeholder || "");
      if (ph) attrs.push('placeholder="' + esc(ph) + '"');
      ["required", "disabled", "readonly"].forEach(function (k) { if (m[k]) attrs.push(k); });
      if (m.aria_only) attrs.push('aria-label="' + esc(m.placeholder || "") + '"');
      if (m.error || m.invalid) attrs.push('aria-invalid="true"');
      if (described) attrs.push('aria-describedby="' + described + '"');
      if (m.autocomplete) attrs.push('autocomplete="' + m.autocomplete + '"');
      if (m.spellcheck === false) attrs.push('spellcheck="false"');
      if (m.count) attrs.push('data-max="' + m.count[1] + '"');
      var field = "<" + tag + " " + attrs.join(" ") + ">" + (tag === "textarea" ? esc(m.value || "") + "</textarea>" : "");
      var parts = [];
      if (m.icon) parts.push('<span class="' + c + '__icon">' + icon(m.icon) + "</span>");
      if (fl && label) parts.push(label);
      if (m.prefix) parts.push('<span class="' + c + '__affix">' + esc(m.prefix) + "</span>");
      parts.push(field);
      if (m.suffix) parts.push('<span class="' + c + '__affix">' + esc(m.suffix) + "</span>");
      if (m.loading) parts.push('<span class="' + c + '__status"><span class="' + c + '__spin" aria-hidden="true"></span></span>');
      else if (m.error) parts.push('<span class="' + c + '__status">' + icon("alert") + "</span>");
      else if (m.success) parts.push('<span class="' + c + '__status">' + icon("check") + "</span>");
      if (m.action === "clear") parts.push('<button class="' + c + '__action" type="button" data-ug="clear" aria-label="Clear ' + esc(m.label.toLowerCase()) + '">' + icon("x", 14) + "</button>");
      if (m.action === "reveal") parts.push('<button class="' + c + '__action" type="button" data-ug="reveal" aria-label="Show password" aria-pressed="false">' + icon("eye") + "</button>");
      var out = ['<div class="' + c + mods + '"' + dir + ug + ">"];
      if (!fl && label) out.push("  " + label);
      out.push('  <div class="' + c + '__control">');
      parts.forEach(function (p) { out.push("    " + p); });
      out.push("  </div>");
      if (msg || m.count) {
        var foot = ['<div class="' + c + '__foot">'];
        if (msg) {
          var live = m.loading || m.success_msg ? ' aria-live="polite"' : "";
          var hint = m.count ? ' data-hint="' + esc(m.hint || "") + '"' : "";
          foot.push('<p class="' + c + '__msg" id="' + uid + '-msg"' + live + hint + ">" + msgIcon + esc(msg) + "</p>");
        }
        if (m.count) foot.push('<span class="' + c + '__count" id="' + uid + '-count">' + Array.from(m.value || "").length + " / " + m.count[1] + "</span>");
        foot.push("</div>");
        out.push("  " + foot.join(""));
      }
      out.push("</div>");
      return out.join("\n");
    }

    function compose(content, state, parts) {
      var m = Object.assign({}, content || {}, state || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).input = make;
})(this);
