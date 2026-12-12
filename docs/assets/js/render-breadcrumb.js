/* UI Gallery · render-breadcrumb.js · the breadcrumb trail, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_breadcrumb_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, separator, size, layout, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(c, cls, name, s) {
      return D.svg.replace("{cls}", c + cls).replace(/\{s\}/g, String(s || 16)).replace("{p}", D.icons[name]);
    }
    function link(c, lv, m, first) {
      var inner = first && m.home
        ? svg(c, "__icon", "home") + '<span class="' + c + '__sr">' + esc(lv.text) + "</span>"
        : '<span class="' + c + '__text">' + esc(lv.text) + "</span>";
      return '<a class="' + c + '__link" href="' + esc(lv.href) + '">' + inner + "</a>";
    }
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "crumb-" + look.id;
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.aria) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var levels = m.collapse || m.long_path ? m.deep : m.levels;
      if (m.back) {
        var up = levels[levels.length - 2];
        return "<nav " + attrs.join(" ") + '>\n  <a class="' + c + '__back" href="' + esc(up.href) + '">' + svg(c, "__arrow", "back") +
          '<span class="' + c + '__sr">' + esc(m.back_sr) + '</span><span class="' + c + '__text">' + esc(up.text) + "</span></a>\n</nav>";
      }
      var trail = m.current_on ? levels.slice() : levels.slice(0, -1);
      var sep = svg(c, "__sep", m.sep);
      var out = ["<nav " + attrs.join(" ") + ">", '  <ol class="' + c + '__list" role="list">'];
      var hidden = [];
      if (m.collapse && trail.length > 4) {
        hidden = trail.slice(1, -2);
        trail = [trail[0], null].concat(trail.slice(-2));
      }
      var last = trail.length - 1;
      trail.forEach(function (lv, i) {
        var s = i ? sep : "";
        if (lv === null) {
          var items = hidden.map(function (x) {
            return '<li class="' + c + '__mitem"><a class="' + c + '__mlink" href="' + esc(x.href) + '">' + esc(x.text) + "</a></li>";
          }).join("");
          var label = m.more.replace("{n}", String(hidden.length));
          out.push('    <li class="' + c + '__item">' + s + '<details class="' + c + '__fold"><summary class="' + c + '__more" aria-label="' + esc(label) + '">…</summary>' +
            '<ul class="' + c + '__menu" role="list">' + items + "</ul></details></li>");
        } else if (i === last && m.current_on) {
          out.push('    <li class="' + c + '__item">' + s + '<span class="' + c + '__current" aria-current="page">' + esc(lv.text) + "</span></li>");
        } else {
          out.push('    <li class="' + c + '__item">' + s + link(c, lv, m, i === 0) + "</li>");
        }
      });
      out.push("  </ol>", "</nav>");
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
  else (root.UGRender = root.UGRender || {}).breadcrumb = make;
})(this);
