/* UI Gallery · render-sidenav.js · the side navigation, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_sidenav_model.py; the data (base, icons, parts)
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
    function count(c, it, m) {
      if (!m.counts || !it.count) return "";
      var n = m.big ? m.big : it.count;
      if (n > 99) return '<span class="' + c + '__count"><span aria-hidden="true">99+</span><span class="' + c + '__sr">' + esc(m.more) + "</span></span>";
      return '<span class="' + c + '__count">' + n + '<span class="' + c + '__sr">' + esc(m.unread) + "</span></span>";
    }
    function link(c, it, m, cur) {
      cur = cur || "";
      if (!cur && it.href === m.current) cur = "page";
      var a = cur ? ' aria-current="' + cur + '"' : "";
      return '<a class="' + c + '__link" href="' + esc(it.href) + '"' + a + ">" + icon(c, it.icon) +
        '<span class="' + c + '__text">' + esc(it.text) + "</span>" + count(c, it, m) + "</a>";
    }
    function item(c, it, m) {
      var kids = it.kids;
      if (!kids || !kids.length) return '<li class="' + c + '__item">' + link(c, it, m) + "</li>";
      var holds = kids.some(function (k) { return k.href === m.current; });
      if (m.rail || !m.sections) return '<li class="' + c + '__item">' + link(c, it, m, holds ? "true" : "") + "</li>";
      var opened = (m.open || holds) && !m.closed;
      var flag = holds && !opened;
      var sr = flag ? '<span class="' + c + '__sr">' + esc(m.holds) + "</span>" : "";
      var head = '<summary class="' + c + "__link" + (flag ? " " + c + "__link--holds" : "") + '">' + icon(c, it.icon) +
        '<span class="' + c + '__text">' + esc(it.text) + "</span>" + sr + icon(c, "chev", "__chev") + "</summary>";
      var subs = "";
      kids.forEach(function (k) {
        var a = k.href === m.current ? ' aria-current="page"' : "";
        subs += '<li class="' + c + '__item"><a class="' + c + "__link " + c + '__link--sub" href="' + esc(k.href) + '"' + a + '><span class="' + c + '__text">' + esc(k.text) + "</span></a></li>";
      });
      return '<li class="' + c + '__item"><details class="' + c + '__section"' + (opened ? " open" : "") + ">" + head +
        '<ul class="' + c + "__list " + c + '__list--sub" role="list">' + subs + "</ul></details></li>";
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "nav";
      var c = "sidenav-" + look.id;
      var mods = "";
      if (m.rail) mods += " " + c + "--rail";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.aria) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.max) attrs.push('style="--_max: ' + m.max + 'px"');
      var out = ["<nav " + attrs.join(" ") + ">"];
      if (m.head) {
        out.push('  <div class="' + c + '__head"><span class="' + c + '__mark" aria-hidden="true">' + esc(m.mark) + "</span>" +
          '<span class="' + c + '__ws"><span class="' + c + '__text">' + esc(m.ws) + '</span><span class="' + c + '__sub">' + esc(m.ws_sub) + "</span></span></div>");
      }
      out.push('  <div class="' + c + '__body">');
      m.groups.forEach(function (g, gi) {
        var lab = "";
        if (g.label && m.labels) {
          var lid = uid + "-g" + gi;
          out.push('    <p class="' + c + '__label" id="' + lid + '">' + esc(g.label) + "</p>");
          lab = ' aria-labelledby="' + lid + '"';
        } else if (gi) {
          out.push('    <hr class="' + c + '__sep">');
        }
        out.push('    <ul class="' + c + '__list" role="list"' + lab + ">");
        g.items.forEach(function (it) { out.push("      " + item(c, it, m)); });
        out.push("    </ul>");
      });
      out.push("  </div>");
      if (m.foot_on) {
        out.push('  <ul class="' + c + "__list " + c + '__list--foot" role="list">');
        m.foot.forEach(function (it) { out.push('    <li class="' + c + '__item">' + link(c, it, m) + "</li>"); });
        out.push("  </ul>");
      }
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
  else (root.UGRender = root.UGRender || {}).sidenav = make;
})(this);
