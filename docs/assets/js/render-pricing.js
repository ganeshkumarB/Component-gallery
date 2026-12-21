/* UI Gallery · render-pricing.js · the pricing cards, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_pricing_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(name, size) {
      return D.svg.split("{c}").join("").split("{s}").join(String(size || 16)).split("{p}").join(D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "pricing";
      var c = "price-" + look.id;
      var sw = !!m.billing_on, year = m.cycle === "year", locked = !!m.locked;
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (sw) {
        out.push('  <fieldset class="' + c + '__billing">',
                 '    <legend class="' + c + '__legend">' + esc(m.legend) + "</legend>",
                 '    <label class="' + c + '__cycle"><input class="' + c + '__bill" type="radio" name="' + uid + '-billing" value="month"' + (year ? "" : " checked") + "><span>" + esc(m.month_label) + "</span></label>",
                 '    <label class="' + c + '__cycle"><input class="' + c + '__bill" type="radio" name="' + uid + '-billing" value="year"' + (year ? " checked" : "") + "><span>" + esc(m.year_label) + '</span> <span class="' + c + '__save">' + esc(m.save) + "</span></label>",
                 "  </fieldset>",
                 '  <p class="' + c + '__said" role="status"><span class="' + c + '__monthly">' + esc(m.said_month) + '</span><span class="' + c + '__yearly">' + esc(m.said_year) + "</span></p>");
      }
      if (locked && m.locked_why) out.push('  <p class="' + c + '__locked" id="' + uid + '-locked">' + svg("lock") + "<span>" + esc(m.locked_why) + "</span></p>");
      out.push('  <ul class="' + c + '__plans">');
      m.plans.forEach(function (p) {
        if (m.show.indexOf(p.id) < 0) return;
        var rec = p.id === m.rec, cur = p.id === m.current;
        var cls = c + "__plan" + (rec ? " " + c + "__plan--rec" : "") + (cur ? " " + c + "__plan--current" : "");
        out.push('    <li class="' + cls + '">');
        out.push('      <div class="' + c + '__head"><h3 class="' + c + '__name">' + esc(p.name) + "</h3>"
                 + (rec ? '<p class="' + c + '__badge">' + esc(m.rec_label) + "</p>" : "") + "</div>");
        if (m.for_on) out.push('      <p class="' + c + '__for">' + esc(p.who) + "</p>");
        out.push('      <div class="' + c + '__price">');
        var split = sw && (p.month !== p.year || p.bill_m !== p.bill_y);
        var cycles = split ? [["monthly", p.month, p.bill_m], ["yearly", p.year, p.bill_y]]
                           : [year ? ["", p.year, p.bill_y] : ["", p.month, p.bill_m]];
        cycles.forEach(function (x) {
          var kc = x[0] ? " " + c + "__" + x[0] : "";
          var per = p.per ? ' <span class="' + c + '__per">' + esc(p.per) + "</span>" : "";
          out.push('        <p class="' + c + "__amount" + kc + '"><span class="' + c + '__num">' + esc(x[1]) + "</span>" + per + "</p>");
          out.push('        <p class="' + c + "__note" + kc + '">' + esc(x[2]) + "</p>");
        });
        out.push("      </div>");
        out.push('      <div class="' + c + '__action">');
        var prim = rec ? " " + c + "__cta--primary" : "", d;
        if (cur) {
          d = m.current_why ? ' aria-describedby="' + uid + '-why"' : "";
          out.push('        <button class="' + c + '__cta" type="button" disabled' + d + ">" + esc(m.current_label) + "</button>");
          if (m.current_why) out.push('        <p class="' + c + '__why" id="' + uid + '-why">' + esc(m.current_why) + "</p>");
        } else if (locked) {
          d = m.locked_why ? ' aria-describedby="' + uid + '-locked"' : "";
          out.push('        <button class="' + c + "__cta" + prim + '" type="button" disabled' + d + ">" + esc(p.cta) + "</button>");
        } else {
          out.push('        <a class="' + c + "__cta" + prim + '" href="#' + p.id + '">' + esc(p.cta) + "</a>");
        }
        out.push("      </div>");
        out.push('      <ul class="' + c + '__feats">');
        p.feats.slice(0, D.maxFeats).forEach(function (f) {
          out.push('        <li class="' + c + '__feat">' + svg("yes") + '<span class="' + c + '__sr">' + esc(m.inc) + "</span>" + esc(f) + "</li>");
        });
        if (m.missing_on) p.miss.forEach(function (f) {
          out.push('        <li class="' + c + "__feat " + c + '__feat--no">' + svg("no") + '<span class="' + c + '__sr">' + esc(m.exc) + "</span>" + esc(f) + "</li>");
        });
        out.push("      </ul>");
        if (p.feats.length > D.maxFeats) {
          out.push('      <a class="' + c + '__all" href="#compare">' + esc(m.all_text.split("{n}").join(String(p.feats.length)))
                   + '<span class="' + c + '__sr">' + esc(m.all_of.split("{plan}").join(p.name)) + "</span></a>");
        }
        out.push("    </li>");
      });
      out.push("  </ul>");
      if (m.tax_on) out.push('  <p class="' + c + '__tax">' + esc(m.tax_text) + "</p>");
      out.push("</div>");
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
  else (root.UGRender = root.UGRender || {}).pricing = make;
})(this);
