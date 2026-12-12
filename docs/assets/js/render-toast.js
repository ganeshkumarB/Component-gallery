/* UI Gallery · render-toast.js · the toast region, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_toast_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, tone, placement, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "toast-" + look.id;
      var tone = m.tone || "neutral";
      var busy = !!m.working;
      var mods = "";
      if (m.place === "top" || m.place === "center") mods += " " + c + "--" + m.place;
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.region) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var close = m.close_on ? '<button class="' + c + '__close" type="button" aria-label="' + esc(m.close_label) + '">' + icon("x", 16) + "</button>" : "";
      var out = ["<section " + attrs.join(" ") + ">", '  <div class="' + c + '__stack" aria-live="polite">'];
      if (m.stack) {
        m.older.forEach(function (text) {
          out.push('    <div class="' + c + "__toast " + c + '__toast--neutral"><span class="' + c + '__icon">' + icon("neutral", 18) + "</span>" +
            '<div class="' + c + '__content"><p class="' + c + '__text">' + esc(text) + "</p></div>" + close + "</div>");
        });
      }
      var body = '<span class="' + c + '__icon">' + icon(tone, 18) + '</span><div class="' + c + '__content"><p class="' + c + '__text">' + esc(m.texts[tone]) + "</p>";
      if (m.detail_on) body += '<p class="' + c + '__detail">' + esc(m.details[tone]) + "</p>";
      body += "</div>";
      if (m.action_on) {
        body += busy
          ? '<button class="' + c + '__action" type="button" aria-disabled="true"><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.busy[tone]) + "</button>"
          : '<button class="' + c + '__action" type="button">' + esc(m.actions[tone]) + "</button>";
      }
      body += close;
      if (m.timer_on && tone !== "danger" && !busy) body += '<span class="' + c + '__timer" aria-hidden="true"></span>';
      out.push('    <div class="' + c + "__toast " + c + "__toast--" + tone + '">' + body + "</div>");
      out.push("  </div>", "</section>");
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
  else (root.UGRender = root.UGRender || {}).toast = make;
})(this);
