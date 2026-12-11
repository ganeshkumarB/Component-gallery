/* UI Gallery · render-avatar.js · the avatar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_avatar_model.py; the data (base, the person outline,
   parts) comes from that file through the page. tools/check.py runs both over every look, size, shape, presence,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "avatar-" + look.id;
      var busy = !!m.loading, unnamed = !!m.unnamed, off = !!m.off;
      var mods = " " + c + "--c" + m.hue;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.square) mods += " " + c + "--square";
      if (busy) mods += " " + c + "--loading";
      else if (unnamed) mods += " " + c + "--unnamed";
      else if (off) mods += " " + c + "--off";
      var label;
      if (busy) {
        label = m.loading_label;
      } else {
        label = unnamed ? m.unnamed_label : m.name;
        if (off) label += ", " + m.off_label;
        else if (m.status_on) label += ", " + m.presence_words[m.presence];
        if (m.count_on && !off) label += ", " + m.count_label;
      }
      var attrs = ['class="' + c + mods + '"', 'role="img"', 'aria-label="' + esc(label) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var face = busy ? "" : (unnamed ? D.person : esc(m.initials));
      var out = '<span class="' + c + '__face" aria-hidden="true">' + face + "</span>";
      if (m.status_on && !busy && !off) out += '<span class="' + c + "__status " + c + "__status--" + m.presence + '" aria-hidden="true"></span>';
      if (m.count_on && !busy && !off) out += '<span class="' + c + '__count" aria-hidden="true">' + esc(m.count) + "</span>";
      return "<span " + attrs.join(" ") + ">" + out + "</span>";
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
  else (root.UGRender = root.UGRender || {}).avatar = make;
})(this);
