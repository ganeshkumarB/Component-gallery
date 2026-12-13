/* UI Gallery · render-appbar.js · the top app bar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_appbar_model.py; the data (base, icons, parts)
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
    function bell(c, m) {
      var n = m.loading ? 0 : m.n;
      var open = '<button class="' + c + "__tool " + c + '__tool--bell" type="button" aria-label="';
      if (n > 99) return open + esc(m.notif_more) + '">' + icon(c, "bell") + '<span class="' + c + '__count" aria-hidden="true">99+</span></button>';
      if (n > 0) return open + esc(m.notif_n.split("{n}").join(String(n))) + '">' + icon(c, "bell") + '<span class="' + c + '__count" aria-hidden="true">' + n + "</span></button>";
      return open + esc(m.notif) + '">' + icon(c, "bell") + "</button>";
    }
    function account(c, m) {
      if (m.loading) {
        return '<button class="' + c + "__tool " + c + '__tool--account" type="button" aria-label="' + esc(m.account_loading) + '" aria-disabled="true">' +
          '<span class="' + c + "__avatar " + c + '__avatar--loading" aria-hidden="true"></span></button>';
      }
      return '<button class="' + c + "__tool " + c + '__tool--account" type="button" aria-label="' + esc(m.account.split("{name}").join(m.person)) + '">' +
        '<span class="' + c + '__avatar" aria-hidden="true">' + esc(m.initials) + "</span></button>";
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "appbar";
      var c = "bar-" + look.id;
      var out_ = m.signed_out;
      var mods = "";
      if (m.sticky) mods += " " + c + "--sticky";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"', 'data-ug="appbar"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<header " + attrs.join(" ") + ">"];
      var skip = m.skip_on ? c + "__skip " + c + "__skip--show" : c + "__skip";
      out.push('  <a class="' + skip + '" href="' + esc(m.target) + '">' + esc(m.skip) + "</a>");
      if (m.env_on) {
        out.push('  <p class="' + c + '__env"><span class="' + c + '__envname">' + icon(c, "env") + esc(m.env) + "</span><span>" + esc(m.env_note) + "</span></p>");
      }
      out.push('  <div class="' + c + '__row">');
      var mark = '<span class="' + c + '__mark" aria-hidden="true">' + esc(m.mark) + "</span>";
      var name = '<span class="' + c + '__wsname">' + esc(m.ws) + "</span>";
      if (out_) {
        out.push('    <span class="' + c + "__ws " + c + '__ws--static" title="' + esc(m.ws) + '">' + mark + name + "</span>");
      } else {
        out.push('    <button class="' + c + '__ws" type="button" title="' + esc(m.ws) + '">' + mark + name +
          '<span class="' + c + '__sr">' + esc(m.ws_hint) + "</span>" + icon(c, "chev", "__chev") + "</button>");
      }
      if (m.links_on && !out_) {
        var nid = uid + "-nav";
        out.push('    <button class="' + c + '__toggle" type="button" aria-expanded="' + (m.open ? "true" : "false") + '" aria-controls="' + nid + '">' +
          icon(c, "menu") + '<span class="' + c + '__sr">' + esc(m.menu) + "</span></button>");
        out.push('    <nav class="' + c + '__nav" id="' + nid + '" aria-label="' + esc(m.aria) + '">');
        out.push('      <ul class="' + c + '__links" role="list">');
        m.links.forEach(function (it) {
          var a = it.href === m.current ? ' aria-current="page"' : "";
          out.push('        <li class="' + c + '__item"><a class="' + c + '__link" href="' + esc(it.href) + '"' + a + '><span class="' + c + '__text">' + esc(it.text) + "</span></a></li>");
        });
        out.push("      </ul>");
        out.push("    </nav>");
      }
      out.push('    <div class="' + c + '__tools">');
      if (m.search_on && !out_) {
        var keys = m.kbd_on ? ' aria-keyshortcuts="' + esc(m.keys) + '"' : "";
        var kbd = m.kbd_on ? '<kbd class="' + c + '__kbd" aria-hidden="true">' + esc(m.kbd) + "</kbd>" : "";
        out.push('      <button class="' + c + "__tool " + c + '__tool--search" type="button"' + keys + ">" + icon(c, "search") + '<span class="' + c + '__label">' + esc(m.search) + "</span>" + kbd + "</button>");
      }
      if (m.notif_on && !out_) out.push("      " + bell(c, m));
      if (m.help_on) out.push('      <button class="' + c + "__tool " + c + '__tool--help" type="button" aria-label="' + esc(m.help) + '">' + icon(c, "help") + "</button>");
      if (out_) out.push('      <a class="' + c + '__signin" href="/sign-in">' + esc(m.signin) + "</a>");
      else out.push("      " + account(c, m));
      out.push("    </div>");
      out.push("  </div>");
      out.push("</header>");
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
  else (root.UGRender = root.UGRender || {}).appbar = make;
})(this);
