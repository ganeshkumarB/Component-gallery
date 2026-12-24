/* Invoices: the browser's copy of render() and compose() in styles/_invoice_model.py. The Inspector uses it to redraw
   the specimen and the code as controls change. It must return the same string as the Python: tools/check.py runs both
   over every state and fails the build when they differ. Change one, change the other. */
(function (root) {
  "use strict";

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function fill(tpl, kw) {
    Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); });
    return tpl;
  }

  /* An amount in whole minor units, written in the invoice's format: 638675 -> $6,386.75. */
  function money(n, f) {
    var neg = n < 0;
    n = Math.abs(n);
    var p = Math.pow(10, f.digits);
    var s = String(Math.floor(n / p)), frac = String(n % p);
    var groups = [];
    while (s.length > 3) {
      groups.unshift(s.slice(-3));
      s = s.slice(0, -3);
    }
    groups.unshift(s);
    var out = groups.join(f.group);
    if (f.digits) {
      while (frac.length < f.digits) frac = "0" + frac;
      out += f.point + frac;
    }
    return (neg ? f.minus : "") + f.before + out + f.after;
  }

  /* bp hundredths of a percent of n, rounded half up, in whole numbers only. */
  function share(n, bp) {
    return Math.floor((n * bp + 5000) / 10000);
  }

  function when(d) {
    return '<time datetime="' + d.iso + '">' + esc(d.text) + "</time>";
  }

  function make(D) {
    function svg(name, size) {
      return D.svg.split("{s}").join(String(size || 16)).split("{p}").join(D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0 || {});
      var c = "inv-" + look.id;
      uid = uid || "invoice";
      var st = D.statuses.indexOf(m.status) > -1 ? m.status : "unpaid";
      var f = m.money;
      var attrs = "";
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      if (m.loading) {
        var bones = [" " + c + "__bone--head", " " + c + "__bone--fig", "", "", " " + c + "__bone--short"].map(function (mod) {
          return '<span class="' + c + "__bone" + mod + '"></span>';
        }).join("");
        return [
          '<article class="' + c + " " + c + '--loading"' + attrs + ">",
          '  <div class="' + c + '__sheet" aria-busy="true">',
          '    <div class="' + c + '__bones" aria-hidden="true">' + bones + "</div>",
          "  </div>",
          '  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>",
          "</article>"].join("\n");
      }
      /* the sums, in whole minor units */
      var sub = 0;
      m.lines.forEach(function (x) { sub += x.qty * x.unit; });
      var disc = m.discount_on ? share(sub, m.discount.bp) : 0;
      var tax = m.tax_on ? share(sub - disc, m.tax.bp) : 0;
      var total = sub - disc + tax;
      var pays;
      if (st === "paid") pays = [Object.assign({}, m.paid_on, { amount: total })];
      else if (st === "part") pays = m.payments;
      else pays = [];
      var got = 0;
      pays.forEach(function (p) { got += p.amount; });
      var due = total - got;
      var out = ['<article class="' + c + " " + c + "--" + st + '" aria-labelledby="' + uid + '-title"' + attrs + ">", '  <div class="' + c + '__sheet">'];
      /* head: the seller, the title with the number, the status in words */
      var mark = m.mark_on && m.mark ? '<span class="' + c + '__mark" aria-hidden="true">' + esc(m.mark) + "</span>" : "";
      out.push('    <header class="' + c + '__head">');
      out.push('      <p class="' + c + '__brand">' + mark + '<span class="' + c + '__seller">' + esc(m.seller.name) + "</span></p>");
      out.push('      <div class="' + c + '__id">');
      out.push('        <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + ' <span class="' + c + '__no">' + esc(m.number) + "</span></h2>");
      var note = m.status_notes[st];
      if (note) {
        note = esc(fill(note, { days: String(m.days_late), paid: money(got, f) })).split("{date}").join(pays.length ? when(pays[pays.length - 1]) : "");
        note = ' <span class="' + c + '__when">' + note + "</span>";
      }
      out.push('        <p class="' + c + '__status">' + svg(st, 14) + '<span class="' + c + '__state">' + esc(m.status_labels[st]) + "</span>" + note + "</p>");
      out.push("      </div>", "    </header>");
      /* summary: the amount, when it is due, and the buttons */
      if (m.summary_on || m.actions_on) {
        out.push('    <div class="' + c + '__summary">');
        if (m.summary_on) {
          var by = esc(m.sum_notes[st]).split("{due}").join(when(m.due));
          out.push('      <p class="' + c + '__due"><span class="' + c + '__due-label">' + esc(m.sum_labels[st]) + "</span> " +
            '<span class="' + c + '__figure">' + esc(money(st === "paid" ? total : due, f)) + ' <span class="' + c + '__cur">' + esc(f.code) + "</span></span> " +
            '<span class="' + c + '__by">' + by + "</span></p>");
        }
        if (m.actions_on) {
          var first = st === "paid" ? "receipt" : st === "draft" ? "send" : "pay";
          var lead = st === "paid" ? '<button class="' + c + '__btn" type="button">' + svg("down") : '<button class="' + c + "__btn " + c + '__btn--primary" type="button">';
          out.push('      <div class="' + c + '__actions">' + lead + esc(m.acts[first]) + "</button>" +
            '<button class="' + c + '__btn" type="button">' + svg("down") + esc(m.acts.pdf) + "</button></div>");
        }
        out.push("    </div>");
      }
      if (m.parties_on) {
        out.push('    <div class="' + c + '__parties">');
        ["seller", "buyer"].forEach(function (key) {
          var p = m[key];
          var lns = p.lines.map(function (x) { return '<span class="' + c + '__ln">' + esc(x) + "</span>"; }).join("");
          out.push('      <div class="' + c + '__party"><p class="' + c + '__label">' + esc(p.label) + '</p><p class="' + c + '__addr"><span class="' + c + '__org">' + esc(p.name) + "</span>" + lns + "</p></div>");
        });
        out.push("    </div>");
      }
      if (m.facts_on) {
        var facts = [[m.issued_label, when(m.issued)], [m.due_date_label, when(m.due)]];
        if (m.ref_on && m.ref) facts.push([m.ref_label, esc(m.ref)]);
        out.push('    <dl class="' + c + '__facts">' + facts.map(function (x) {
          return '<div class="' + c + '__fact"><dt class="' + c + '__label">' + esc(x[0]) + '</dt><dd class="' + c + '__value">' + x[1] + "</dd></div>";
        }).join("") + "</dl>");
      }
      if (m.items_on) {
        var cols = m.cols;
        var cap = c + "__caption" + (m.caption_on ? "" : " " + c + "__sr");
        out.push('    <table class="' + c + '__table">');
        out.push('      <caption class="' + cap + '">' + esc(m.caption) + "</caption>");
        out.push('      <thead class="' + c + '__thead"><tr><th class="' + c + '__col" scope="col">' + esc(cols[0]) + '</th><th class="' + c + "__col " + c + '__col--qty" scope="col">' + esc(cols[1]) + "</th>" +
          '<th class="' + c + "__col " + c + '__col--unit" scope="col">' + esc(cols[2]) + '</th><th class="' + c + "__col " + c + '__col--amt" scope="col">' + esc(cols[3]) + "</th></tr></thead>");
        out.push('      <tbody class="' + c + '__body">');
        m.lines.forEach(function (x) {
          var unit = esc(money(x.unit, f));
          var desc = m.desc_on && x.desc ? '<span class="' + c + '__desc">' + esc(x.desc) + "</span>" : "";
          var calc = '<span class="' + c + '__calc"><span>' + esc(cols[1]) + " " + x.qty + "</span><span>" + esc(cols[2]) + " " + unit + "</span></span>";
          out.push('        <tr class="' + c + '__line"><th class="' + c + '__item" scope="row"><span class="' + c + '__name">' + esc(x.name) + "</span>" + desc + calc + "</th>" +
            '<td class="' + c + '__qty">' + x.qty + '</td><td class="' + c + '__unit">' + unit + '</td><td class="' + c + '__amt">' + esc(money(x.qty * x.unit, f)) + "</td></tr>");
        });
        out.push("      </tbody>", "    </table>");
        /* totals: only the rows this invoice has, then the amount due with the currency code */
        var rows = [];
        if (m.discount_on || m.tax_on) rows.push(["", esc(m.subtotal_label), sub]);
        if (m.discount_on) rows.push(["", esc(m.discount.label) + ' <span class="' + c + '__rate">' + esc(m.discount.rate) + "</span>", -disc]);
        if (m.tax_on) rows.push(["", esc(m.tax.label) + ' <span class="' + c + '__rate">' + esc(m.tax.rate) + "</span>", tax]);
        if (pays.length) rows.push(["", esc(m.total_label), total]);
        pays.forEach(function (p) {
          var how = p.method ? ' <span class="' + c + '__rate">' + esc(p.method) + "</span>" : "";
          rows.push(["", esc(m.paid_label).split("{date}").join(when(p)) + how, -p.amount]);
        });
        rows.push([" " + c + "__sum--due", esc(m.due_label) + ' <span class="' + c + '__cur">' + esc(f.code) + "</span>", due]);
        out.push('    <dl class="' + c + '__totals">');
        rows.forEach(function (r) {
          out.push('      <div class="' + c + "__sum" + r[0] + '"><dt>' + r[1] + "</dt><dd>" + esc(money(r[2], f)) + "</dd></div>");
        });
        out.push("    </dl>");
      }
      if (m.terms_on && m.terms) out.push('    <p class="' + c + '__terms">' + esc(m.terms) + "</p>");
      out.push("  </div>", "</article>");
      return out.join("\n");
    }

    /* The model the Inspector shows: content, then the panel control, then state, then the parts switched on. */
    function compose(content, state, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, state || {});
      parts = parts || [];
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }

    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).invoice = make;
})(this);
