/* UI Gallery · render-testimonial.js · the testimonial cards, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_testimonial_model.py; the data (base, star, mark, parts,
   looks) comes from that file through the page. tools/check.py runs both over every look, state, content case, edge
   case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(path, size, width, cls) {
      return D.svg.split("{c}").join(cls ? ' class="' + cls + '"' : "").split("{s}").join(String(size)).split("{w}").join(width).split("{p}").join(path);
    }

    function card(c, m, ind) {
      ind = ind || "";
      var mods = (m.featured ? " " + c + "--featured" : "") + (m.loading ? " " + c + "--loading" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = [ind + "<figure " + attrs.join(" ") + ">"];
      if (m.loading) {
        out.push(ind + '  <div class="' + c + '__bones" aria-busy="true">');
        ["", "", " " + c + "__bone--short", " " + c + "__bone--by"].forEach(function (mod) {
          out.push(ind + '    <span class="' + c + "__bone" + mod + '" aria-hidden="true"></span>');
        });
        out.push(ind + "  </div>", ind + '  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>", ind + "</figure>");
        return out;
      }
      var company = m.company_on ? m.company : "";
      var n = Math.max(0, Math.min(5, parseInt(m.rating || 0, 10) || 0));
      var logo = !!m.logo_on && !!company;
      if (n || logo) {
        out.push(ind + '  <div class="' + c + '__top">');
        if (n) {
          var stars = "";
          for (var i = 0; i < 5; i++) stars += svg(D.star, 16, "1.5", c + "__star" + (i < n ? " " + c + "__star--on" : ""));
          out.push(ind + '    <p class="' + c + '__rating"><span class="' + c + '__stars" aria-hidden="true">' + stars + "</span>"
                   + '<span class="' + c + '__sr">' + esc(m.rating_text.split("{n}").join(String(n))) + "</span></p>");
        }
        if (logo) out.push(ind + '    <span class="' + c + '__logo" aria-hidden="true">' + svg(D.mark, 20, "2") + '<span class="' + c + '__logo-name">' + esc(m.logo_text) + "</span></span>");
        out.push(ind + "  </div>");
      }
      var ql = m.quote_lang ? ' lang="' + m.quote_lang + '"' : "";
      out.push(ind + '  <blockquote class="' + c + '__quote"' + ql + ">");
      out.push(ind + '    <p class="' + c + '__text">' + esc(m.quote) + "</p>");
      if (m.long && m.more) {
        out.push(ind + '    <details class="' + c + '__more"' + (m.open ? " open" : "") + ">");
        out.push(ind + '      <summary class="' + c + '__toggle"><span class="' + c + '__closed">' + esc(m.more_label) + '</span><span class="' + c + '__opened">' + esc(m.less_label) + "</span>"
                 + '<span class="' + c + '__sr">' + esc(m.toggle_sr.split("{name}").join(m.name)) + "</span></summary>");
        out.push(ind + '      <p class="' + c + '__text">' + esc(m.more) + "</p>");
        out.push(ind + "    </details>");
      }
      out.push(ind + "  </blockquote>");
      out.push(ind + '  <figcaption class="' + c + '__by">');
      if (m.avatar_on && m.initials) out.push(ind + '    <span class="' + c + '__avatar" aria-hidden="true">' + esc(m.initials) + "</span>");
      var meta = [];
      if (m.role) meta.push('<span class="' + c + '__role">' + esc(m.role) + "</span>");
      if (company) meta.push('<span class="' + c + '__company">' + esc(company) + "</span>");
      meta = meta.length ? '<span class="' + c + '__meta">' + meta.join(esc(m.sep)) + "</span>" : "";
      out.push(ind + '    <span class="' + c + '__who"><span class="' + c + '__name">' + esc(m.name) + "</span>" + meta + "</span>");
      if (m.source_on) {
        out.push(ind + '    <a class="' + c + '__source" href="' + esc(m.source_href) + '">' + esc(m.source_text)
                 + '<span class="' + c + '__sr">' + esc(m.source_sr.split("{who}").join(company || m.name)) + "</span></a>");
      }
      out.push(ind + "  </figcaption>", ind + "</figure>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "tst-" + look.id;
      if (!m.cards || !m.cards.length) return card(c, m).join("\n");
      var outer = Object.assign({}, m); delete outer.cards;
      var out = ['<ul class="' + c + '__grid">'];
      m.cards.forEach(function (x) {
        out.push('  <li class="' + c + '__cell">');
        out = out.concat(card(c, Object.assign({}, outer, x), "    "));
        out.push("  </li>");
      });
      out.push("</ul>");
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
  else (root.UGRender = root.UGRender || {}).testimonial = make;
})(this);
