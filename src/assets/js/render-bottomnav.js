/* UI Gallery · render-bottomnav.js · the bottom navigation, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_bottomnav_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, size, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(c, name, cls) {
      return D.svg.replace("{cls}", c + (cls || "__icon")).replace("{p}", D.icons[name]);
    }
    function badge(c, it, m) {
      if (!m.counts || !it.count) return "";
      var n = (m.big && it.unit === "unread") ? m.big : it.count;
      if (n > 99) return ' <span class="' + c + '__badge"><span aria-hidden="true">99+</span><span class="' + c + '__sr">' + esc(m.over) + "</span></span>";
      return ' <span class="' + c + '__badge">' + n + '<span class="' + c + '__sr">' + esc(m[it.unit]) + "</span></span>";
    }
    function text(c, s) {
      var long = s.length > D.long ? " " + c + "__text--long" : "";
      return '<span class="' + c + "__text" + long + '">' + esc(s) + "</span>";
    }
    function link(c, it, m) {
      var cur = "";
      if (it.href === m.current) cur = "page";
      else if (m.current.indexOf(it.href + "/") === 0) cur = "true";
      var a = cur ? ' aria-current="' + cur + '"' : "";
      return '<a class="' + c + '__link" href="' + esc(it.href) + '"' + a + '><span class="' + c + '__glyph">' + icon(c, it.icon) + "</span>" +
        text(c, it.text) + badge(c, it, m) + "</a>";
    }
    function action(c, m, uid) {
      var dis = "";
      if (m.offline) dis = ' aria-disabled="true"' + (m.why ? ' aria-describedby="' + uid + '-status"' : "");
      return '<button class="' + c + '__action" type="button"' + dis + '><span class="' + c + '__fab">' + icon(c, "plus") + "</span>" +
        text(c, m["new"]) + "</button>";
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "bnav";
      var c = "bnav-" + look.id;
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.autohide) mods += " " + c + "--autohide";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.aria) + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.autohide) attrs.push('data-ug="bottomnav"');
      if (m.inset) attrs.push('style="--_inset: ' + m.inset + 'px"');
      var out = ["<nav " + attrs.join(" ") + ">"];
      if (m.offline && m.action && m.why) {
        out.push('  <p class="' + c + '__status" id="' + uid + '-status" role="status">' + esc(m.status) + "</p>");
      }
      out.push('  <ul class="' + c + '__list" role="list">');
      var items = m.more_tab ? m.items.slice(0, 4).concat([m.more_item]) : m.items.slice(0, m.n);
      var mid = Math.floor((items.length + 1) / 2);
      items.forEach(function (it, i) {
        if (m.action && i === mid) out.push('    <li class="' + c + '__item">' + action(c, m, uid) + "</li>");
        out.push('    <li class="' + c + '__item">' + link(c, it, m) + "</li>");
      });
      out.push("  </ul>");
      out.push("</nav>");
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
  else (root.UGRender = root.UGRender || {}).bottomnav = make;
})(this);
