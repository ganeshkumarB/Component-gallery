/* UI Gallery · render-cart.js · shopping carts, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_cart_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }

  // An amount in the smallest unit as text, the way Intl.NumberFormat writes it for the same currency and language
  function money(f, minor) {
    var n = Math.abs(minor);
    var whole = String(Math.floor(n / 100)), cents = n % 100, groups = [];
    while (whole.length > 3) {
      groups.unshift(whole.slice(-3));
      whole = whole.slice(0, -3);
    }
    groups.unshift(whole);
    return (minor < 0 ? f.neg : f.pre) + groups.join(f.group) + f.dec + (cents < 10 ? "0" : "") + cents + f.post;
  }
  // An amount for a data attribute: 48.00
  function plain(minor) {
    return Math.floor(minor / 100) + "." + (minor % 100 < 10 ? "0" : "") + (minor % 100);
  }
  // The plural category of n, as Intl.PluralRules names it
  function plural(n, lang) {
    if ((lang || "").slice(0, 2) === "ar") {
      if (n === 0) return "zero";
      if (n === 1) return "one";
      if (n === 2) return "two";
      if (n % 100 >= 3 && n % 100 <= 10) return "few";
      if (n % 100 >= 11 && n % 100 <= 99) return "many";
      return "other";
    }
    return n === 1 ? "one" : "other";
  }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 18), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "cart";
      var m = Object.assign({}, D.base, m0);
      var c = "cart-" + look.id;
      var f = m.money;
      var state = m.state || "";
      function name(k, it) { return esc(sub(m[k], "{name}", it.name)); }
      var subtotal = 0, n = 0;
      m.items.forEach(function (it) {
        if (it.out || m.removed.indexOf(it.sku) > -1) return;
        subtotal += it.price * it.qty;
        n += it.qty;
      });
      var discount = m.discount ? Math.floor((subtotal * m.discount + 50) / 100) : 0;
      var tax = m.tax ? Math.floor(((subtotal - discount) * m.tax + 50) / 100) : 0;
      var total = subtotal - discount + tax + (m.delivery || 0);
      var attrs = ['class="' + c + (m.scroll ? " " + c + "--scroll" : "") + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="cart"');
      attrs.push('data-currency="' + esc(m.currency) + '"');
      if (state === "empty" || state === "loading") attrs.push('data-state="' + state + '"');
      attrs.push('aria-labelledby="' + uid + '-title"');
      var out = ["<section " + attrs.join(" ") + ">"];
      out.push('  <div class="' + c + '__head">');
      out.push('    <h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3>");
      if (m.count_on && state !== "empty" && state !== "loading") {
        var form = plural(n, m.lang), said = "";
        for (var i = 0; i < m.count.length; i++) {
          var k = m.count[i][0];
          if (k === form || k === "other") {
            said = m.count[i][1];
            if (k === form) break;
          }
        }
        var forms = m.count.map(function (p) { return " data-" + p[0] + '="' + esc(p[1]) + '"'; }).join("");
        out.push('    <p class="' + c + '__count"' + forms + ">" + esc(sub(said, "{n}", n)) + "</p>");
      }
      out.push("  </div>");
      out.push('  <div class="' + c + '__fail"' + (state === "error" ? "" : " hidden") + ">" + icon("alert", c + "__warn") + '<p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
               '<button class="' + c + "__button " + c + '__retry" type="button" aria-describedby="' + uid + '-error">' + esc(m.retry) + "</button></div>");
      if (state === "loading") {
        out.push('  <ul class="' + c + '__lines" aria-busy="true">');
        var thumb = m.thumbs_on ? '<span class="' + c + '__thumb"></span>' : "";
        for (var j = 0; j < 2; j++) {
          out.push('    <li class="' + c + '__line" aria-hidden="true">' + thumb + '<span class="' + c + '__info"><span class="' + c + '__bone"></span><span class="' + c + "__bone " + c + '__bone--short"></span></span>' +
                   '<span class="' + c + '__total"><span class="' + c + "__bone " + c + '__bone--sum"></span></span></li>');
        }
        out.push("  </ul>");
      } else if (state !== "empty") {
        out.push('  <ul class="' + c + '__lines" data-gone="' + esc(m.gone) + '" data-undo="' + esc(m.undo) + '" data-undo-name="' + esc(m.undo_name) + '">');
        m.items.forEach(function (it) {
          var sku = it.sku, qty = it.qty, top = it.max;
          var gone = m.removed.indexOf(sku) > -1, sold = !!it.out;
          var la = ['class="' + c + "__line" + (sold ? " " + c + "__line--out" : "") + '"', 'data-price="' + plain(it.price) + '"'];
          if (m.busy === sku) la.push('data-state="updating"', 'aria-busy="true"');
          if (gone) la.push("hidden");
          out.push("    <li " + la.join(" ") + ">");
          if (m.thumbs_on) out.push('      <span class="' + c + '__thumb" aria-hidden="true">' + icon(it.icon || "box", "", 20) + "</span>");
          out.push('      <div class="' + c + '__info">');
          out.push('        <p class="' + c + '__name">' + esc(it.name) + "</p>");
          if (it.variant) out.push('        <p class="' + c + '__variant">' + esc(it.variant) + "</p>");
          if (it.code) out.push('        <p class="' + c + '__sku">' + esc(it.code) + "</p>");
          if (sold) out.push('        <p class="' + c + '__stock">' + icon("off", c + "__flag", 14) + esc(m.stock) + "</p>");
          out.push("      </div>");
          out.push('      <p class="' + c + '__unit"><span class="' + c + '__price">' + money(f, it.price) + '</span> <span class="' + c + '__each">' + esc(m.each) + "</span></p>");
          var hint = uid + "-" + sku + "-hint";
          if (!sold) {
            var desc = top ? ' aria-describedby="' + hint + '"' : "";
            out.push('      <div class="' + c + '__qty">');
            out.push('        <button class="' + c + '__step" type="button" data-step="-1" aria-label="' + name("dec", it) + '"' + (qty <= 1 ? " disabled" : "") + " hidden>" + icon("minus", "", 16) + "</button>");
            out.push('        <label class="' + c + '__field"><span class="' + c + '__sr">' + name("qty_label", it) + '</span><input class="' + c + '__input" type="number" name="qty[' + esc(sku) + ']" form="' + uid + '-form" ' +
                     'min="1"' + (top ? ' max="' + top + '"' : "") + ' value="' + qty + '" inputmode="numeric"' + desc + (gone ? " disabled" : "") + "></label>");
            out.push('        <button class="' + c + '__step" type="button" data-step="1" aria-label="' + name("inc", it) + '"' + desc + (top && qty >= top ? " disabled" : "") + " hidden>" + icon("plus", "", 16) + "</button>");
            out.push("      </div>");
            out.push('      <p class="' + c + '__total"><span class="' + c + '__sr">' + esc(m.line_total) + ' </span><span class="' + c + '__sum">' + money(f, it.price * qty) + "</span></p>");
          }
          out.push('      <form class="' + c + '__drop" action="' + esc(m.remove_action) + '" method="post"><button class="' + c + '__remove" type="submit" name="remove" value="' + esc(sku) + '" aria-label="' + name("remove_name", it) + '">' +
                   icon("x", c + "__x", 16) + '<span class="' + c + '__rm">' + esc(m.remove) + "</span></button></form>");
          if (top && !sold) out.push('      <p class="' + c + '__hint" id="' + hint + '"' + (qty >= top ? "" : " hidden") + ">" + esc(sub(m.limit, "{max}", top)) + "</p>");
          out.push("    </li>");
          if (gone && m.undo_on) {
            out.push('    <li class="' + c + '__undo"><p class="' + c + '__gone">' + name("gone", it) + '</p><button class="' + c + "__button " + c + '__restore" type="button" aria-label="' + name("undo_name", it) + '">' + esc(m.undo) + "</button>" +
                     '<input type="hidden" form="' + uid + '-form" name="remove" value="' + esc(sku) + '"></li>');
          }
        });
        out.push("  </ul>");
      }
      if (state !== "empty" && state !== "loading") {
        out.push('  <div class="' + c + '__side">');
        if (m.promo_on) {
          var msg = m.promo_error || m.promo_ok;
          out.push('    <details class="' + c + '__promo"' + (m.promo || msg ? " open" : "") + ">");
          out.push('      <summary class="' + c + '__toggle">' + esc(m.promo_toggle) + icon("chev", c + "__chev", 16) + "</summary>");
          out.push('      <form class="' + c + '__entry" action="' + esc(m.promo_action) + '" method="post">');
          out.push('        <label class="' + c + '__sr" for="' + uid + '-promo">' + esc(m.promo_label) + "</label>");
          out.push('        <input class="' + c + '__code" id="' + uid + '-promo" type="text" name="code" autocomplete="off" autocapitalize="characters" spellcheck="false"' +
                   (m.promo ? ' value="' + esc(m.promo) + '"' : "") + (m.promo_error ? ' aria-invalid="true"' : "") + ' aria-describedby="' + uid + '-promo-msg">');
          out.push('        <button class="' + c + "__button " + c + '__apply" type="submit">' + esc(m.apply) + "</button>");
          out.push('        <p class="' + c + '__msg" id="' + uid + '-promo-msg" data-empty="' + esc(m.promo_empty) + '"' + (msg ? "" : " hidden") + ">" + esc(msg) + "</p>");
          out.push("      </form>");
          out.push("    </details>");
        }
        out.push('    <form class="' + c + '__summary" id="' + uid + '-form" action="' + esc(m.action) + '" method="post">');
        out.push('      <dl class="' + c + '__sums">');
        var row = function (term, part, value, extra, last) {
          return '        <div class="' + c + "__row" + (last ? " " + c + "__row--total" : "") + '"><dt class="' + c + '__term">' + term + "</dt>" +
                 '<dd class="' + c + "__amount " + c + "__" + part + '"' + (extra || "") + ">" + value + "</dd></div>";
        };
        out.push(row(esc(m.subtotal), "subtotal", money(f, subtotal)));
        if (m.discount) {
          var tag = m.promo ? ' <span class="' + c + '__tag">' + esc(m.promo) + "</span>" : "";
          out.push(row(esc(m.discount_label) + tag, "discount", money(f, -discount), ' data-percent="' + m.discount + '"'));
        }
        if (m.delivery_row) {
          if (m.delivery) out.push(row(esc(m.delivery_label), "delivery", money(f, m.delivery), ' data-amount="' + plain(m.delivery) + '"'));
          else out.push(row(esc(m.delivery_label), "delivery", esc(m.delivery_text)));
        }
        if (m.tax) out.push(row(esc(m.tax_label), "tax", money(f, tax), ' data-percent="' + m.tax + '"'));
        if (m.total_row) out.push(row(esc(m.delivery ? m.total : m.total_before), "grand", money(f, total), "", true));
        out.push("      </dl>");
        if (m.fine) out.push('      <p class="' + c + '__fine">' + esc(m.fine) + "</p>");
        out.push('      <div class="' + c + '__acts">');
        out.push('        <button class="' + c + "__button " + c + '__update" type="submit">' + esc(m.update) + "</button>");
        if (m.view) out.push('        <a class="' + c + "__button " + c + '__view" href="' + esc(m.view_href) + '">' + esc(m.view) + "</a>");
        out.push('        <button class="' + c + '__checkout" type="submit" name="checkout" value="1">' + esc(m.checkout) + "</button>");
        out.push("      </div>");
        out.push("    </form>");
        out.push("  </div>");
      }
      out.push('  <div class="' + c + '__empty"' + (state === "empty" ? "" : " hidden") + '><p class="' + c + '__none">' + esc(m.empty_title) + "</p>" +
               '<a class="' + c + "__button " + c + '__browse" href="' + esc(m.shop_href) + '">' + esc(m.empty_link) + "</a></div>");
      out.push('  <p class="' + c + '__status" role="status" data-subtotal="' + esc(m.s_subtotal) + '" data-removed="' + esc(m.s_removed) + '" data-restored="' + esc(m.s_restored) + '">' +
               (state === "loading" ? esc(m.s_loading) : "") + "</p>");
      out.push("</section>");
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
  else (root.UGRender = root.UGRender || {}).cart = make;
})(this);
