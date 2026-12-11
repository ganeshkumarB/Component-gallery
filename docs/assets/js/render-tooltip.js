/* UI Gallery · render-tooltip.js · the tooltip, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_tooltip_model.py; the data (base, the link icon,
   parts) comes from that file through the page. tools/check.py runs both over every look, trigger, placement,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "share";
      var c = "tip-" + look.id;
      var place = m.place || "top";
      var icon = m.trigger === "icon", dis = !!m.disabled;
      var mods = " " + c + "--" + place;
      if (m.arrow) mods += " " + c + "--arrow";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var tid = uid + "-tip";
      var t = ['class="' + c + "__trigger" + (icon ? " " + c + "__trigger--icon" : "") + '"', 'type="button"',
        icon ? 'aria-labelledby="' + uid + '-name"' : 'aria-describedby="' + tid + '"'];
      var kbd = !!m.kbd_on && !dis;
      if (kbd) t.push('aria-keyshortcuts="' + m.keys + '"');
      if (dis) t.push('aria-disabled="true"');
      var text = dis ? m.disabled_tip : (icon ? m.icon_tip : m.tip);
      var bubble = "";
      if (m.title_on && !icon && !dis) bubble += '<span class="' + c + '__title">' + esc(m.title) + "</span>";
      var nameId = icon ? ' id="' + uid + '-name"' : "";
      bubble += '<span class="' + c + '__text"' + nameId + ">" + esc(text) + "</span>";
      if (kbd) bubble += '<kbd class="' + c + '__kbd" aria-hidden="true">' + esc(m.kbd) + "</kbd>";
      var trig = icon ? D.link : esc(m.label);
      return "<span " + attrs.join(" ") + ">\n  <button " + t.join(" ") + ">" + trig + "</button>\n" +
        '  <span class="' + c + '__bubble" id="' + tid + '" role="tooltip" data-ug="tip">' + bubble + "</span>\n</span>";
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
  else (root.UGRender = root.UGRender || {}).tooltip = make;
})(this);
