/* UI Gallery · render-megamenu.js · mega menus, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_megamenu_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case
   and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 18), "{p}", D.icons[name]);
    }

    // HTML for one look in one state. m is the base updated with the content, the state and the parts. uid names the
    // <details> group (the name attribute keeps one open at a time without the script): two navs on a page need two.
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "mega-" + look.id;
      var cur = m.current;
      uid = uid || "megamenu";
      var attrs = ['class="' + c + (m.stacked ? " " + c + "--stacked" : "") + (m.float ? " " + c + "--float" : "") + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="megamenu"');
      attrs.push('aria-label="' + esc(m.label) + '"');
      var out = ["<nav " + attrs.join(" ") + ">"];
      out.push('  <ul class="' + c + '__bar" role="list">');
      m.items.forEach(function (it) {
        var here, at;
        if (!(it.groups && it.groups.length)) {
          here = cur && it.href === cur ? ' aria-current="page"' : "";
          out.push('    <li class="' + c + '__top"><a class="' + c + '__trigger" href="' + esc(it.href) + '"' + here + ">" + esc(it.text) + "</a></li>");
          return;
        }
        var feat = m.feature_on ? (it.feature || null) : null;
        var every = it.all || null;
        var inside = [];
        it.groups.forEach(function (g) { g.links.forEach(function (x) { inside.push(x.href); }); });
        if (every) inside.push(every.href);
        here = cur && inside.indexOf(cur) > -1 ? ' aria-current="true"' : "";
        out.push('    <li class="' + c + '__top">');
        out.push('      <details class="' + c + '__drop" name="' + esc(uid) + '"' + (m.open === it.id ? " open" : "") + ">");
        out.push('        <summary class="' + c + '__trigger"' + here + ">" + esc(it.text) + icon("chev", c + "__chev", 16) + "</summary>");
        out.push('        <div class="' + c + "__panel" + (feat ? " " + c + "__panel--feature" : "") + '">');
        out.push('          <div class="' + c + '__groups">');
        it.groups.forEach(function (g) {
          out.push('            <div class="' + c + '__group">');
          if (g.title) out.push('              <h3 class="' + c + '__heading">' + esc(g.title) + "</h3>");
          out.push('              <ul class="' + c + '__links" role="list">');
          g.links.forEach(function (x) {
            var ico = m.icons_on ? icon(x.icon || "dot", c + "__ico", 18) : "";
            var desc = m.desc_on && x.desc ? '<span class="' + c + '__desc">' + esc(x.desc) + "</span>" : "";
            var on = cur && x.href === cur ? ' aria-current="page"' : "";
            out.push('                <li><a class="' + c + "__link" + (ico ? " " + c + "__link--ico" : "") + '" href="' + esc(x.href) + '"' + on + ">" + ico +
                     '<span class="' + c + '__text">' + esc(x.text) + "</span>" + desc + "</a></li>");
          });
          out.push("              </ul>");
          out.push("            </div>");
        });
        out.push("          </div>");
        if (feat) {
          out.push('          <div class="' + c + '__feature">');
          if (feat.kicker) out.push('            <p class="' + c + '__kicker">' + esc(feat.kicker) + "</p>");
          out.push('            <p class="' + c + '__ftitle">' + esc(feat.title) + "</p>");
          if (feat.text) out.push('            <p class="' + c + '__ftext">' + esc(feat.text) + "</p>");
          out.push('            <a class="' + c + '__cta" href="' + esc(feat.href) + '">' + esc(feat.cta) + icon("arrow", c + "__arrow", 16) + "</a>");
          out.push("          </div>");
        }
        if (every && m.foot_on) {
          at = cur && every.href === cur ? ' aria-current="page"' : "";
          out.push('          <p class="' + c + '__foot"><a class="' + c + '__all" href="' + esc(every.href) + '"' + at + ">" + esc(every.text) + icon("arrow", c + "__arrow", 16) + "</a></p>");
        }
        out.push("        </div>");
        out.push("      </details>");
        out.push("    </li>");
      });
      out.push("  </ul>");
      out.push("</nav>");
      return out.join("\n");
    }

    // The model the Inspector shows: content, then the panel controls, then state, then the parts switched on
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
  else (root.UGRender = root.UGRender || {}).megamenu = make;
})(this);
