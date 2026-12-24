/* UI Gallery · render-seats.js · seat pickers, rendered in the browser for the Inspector.
   A line-for-line port of layout(), render() and compose() in styles/_seats_model.py; the data (base, icons, parts,
   looks) comes from that file through the page. tools/check.py runs both over every look, state, content case, edge
   case, part and control combination and fails the build if one character differs. */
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

  // The rows as [row, cells], each cell "_" (an aisle), "." (a place with no seat) or a seat; then the ids of the
  // chosen seats, their total, and whether any seat is a wheelchair space
  function layout(m) {
    var tix = {};
    m.tiers.forEach(function (t, i) { tix[t.key] = i; });
    var rows = [], chosen = [], total = 0, wheel = false;
    m.rows.forEach(function (r) {
      var n = r.start === undefined ? 1 : r.start, i = 0, cells = [];
      for (var x = 0; x < r.cells.length; x++) {
        var ch = r.cells.charAt(x);
        if (ch === "_") {
          cells.push("_");
          continue;
        }
        if (ch === ".") {
          cells.push(".");
          i += 1;
          continue;
        }
        var label = m.labels ? m.labels.charAt(i) : String(n);
        var sid = String(r.row) + label;
        var ti = tix[ch] === undefined ? 0 : tix[ch];
        var t = m.tiers[ti];
        var taken = m.taken.indexOf(sid) > -1;
        var acc = m.access.indexOf(sid) > -1;
        var on = m.picked.indexOf(sid) > -1 && !taken;
        if (on) {
          chosen.push(sid);
          total += t.price;
        }
        if (acc) wheel = true;
        cells.push({ id: sid, label: label, ti: ti, tier: t.name, price: t.price, taken: taken, acc: acc, on: on });
        n += 1;
        i += 1;
      }
      rows.push([String(r.row), cells]);
    });
    return { rows: rows, chosen: chosen, total: total, wheel: wheel };
  }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 18), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "seats";
      var m = Object.assign({}, D.base, m0);
      var c = "seat-" + look.id;
      var f = m.money;
      var state = m.state || "";
      var loading = state === "loading";
      var L = layout(m), rows = L.rows, chosen = L.chosen, total = L.total, wheel = L.wheel;
      var top = m.max || 0;
      var hint = !!(top && m.hint);
      var full = !!top && chosen.length >= top;
      function fill(s) { return sub(s, "{max}", top); }
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="seats"');
      if (top) attrs.push('data-max="' + top + '"');
      attrs.push('data-currency="' + esc(m.currency) + '"');
      if (state === "error" || state === "loading") attrs.push('data-state="' + state + '"');
      attrs.push('action="' + esc(m.action) + '" method="post"');
      var out = ["<form " + attrs.join(" ") + ">"];
      out.push('  <fieldset class="' + c + '__map" aria-describedby="' + (hint ? uid + "-hint " : "") + uid + '-error">');
      out.push('    <legend class="' + c + '__title">' + esc(m.title) + "</legend>");
      if (m.sub_on && m.sub) out.push('    <p class="' + c + '__sub">' + esc(m.sub) + "</p>");
      if (hint) out.push('    <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(fill(m.hint)) + "</p>");
      out.push('    <div class="' + c + '__fail" role="alert"' + (state === "error" ? "" : " hidden") + ">" + icon("alert", c + "__warn") +
               '<p class="' + c + '__error" id="' + uid + '-error" data-empty="' + esc(m.empty) + '">' + (state === "error" ? esc(m.error) : "") + "</p></div>");
      if (m.best && !loading) {
        out.push('    <div class="' + c + '__tools" hidden><button class="' + c + "__button " + c + '__best" type="button">' + esc(m.best) + "</button></div>");
      }
      var region = look.fit ? "" : ' role="region" aria-label="' + esc(m.map_label) + '" tabindex="0"';
      out.push('    <div class="' + c + '__scroll"' + region + '><div class="' + c + '__plan"' + (loading ? ' aria-busy="true"' : "") + ">");
      out.push('      <p class="' + c + '__front">' + esc(m.front) + "</p>");
      rows.forEach(function (pair) {
        var row = pair[0], cells = pair[1], line = [];
        cells.forEach(function (s) {
          if (s === "_") {
            line.push('<span class="' + c + '__gap"></span>');
          } else if (s === ".") {
            line.push('<span class="' + c + "__gap " + c + '__gap--seat"></span>');
          } else if (loading) {
            line.push('<span class="' + c + "__seat " + c + '__seat--bone"><span class="' + c + "__mark " + c + '__mark--bone"></span></span>');
          } else {
            var cls = c + "__seat" + (s.ti ? " " + c + "__seat--t" + (s.ti + 1) : "") + (s.acc ? " " + c + "__seat--access" : "");
            var name = sub(sub(sub(sub(m.seat_name, "{row}", row), "{n}", s.label), "{tier}", s.tier), "{price}", money(f, s.price));
            if (s.acc) name += m.join + m.access_name;
            if (s.taken) name += m.join + m.taken_name;
            var a = 'class="' + c + '__input" type="checkbox" name="' + esc(m.field) + '" value="' + esc(s.id) + '" data-price="' + s.price + '" aria-label="' + esc(name) + '"';
            if (s.on) a += " checked";
            if (s.taken) a += " disabled";
            else if (full && !s.on && !m.nojs) a += ' aria-disabled="true"';
            var inner = s.acc ? icon("access", c + "__glyph", 14) : esc(s.label);
            line.push('<label class="' + cls + '"><input ' + a + '><span class="' + c + '__mark" aria-hidden="true">' + inner + "</span></label>");
          }
        });
        if (loading) {
          out.push('      <div class="' + c + '__row" aria-hidden="true">' + line.join("") + "</div>");
        } else {
          out.push('      <div class="' + c + '__row" role="group" aria-label="' + esc(sub(m.row_name, "{row}", row)) + '"><span class="' + c + '__letter" aria-hidden="true">' + esc(row) + "</span>" +
                   line.join("") + '<span class="' + c + "__letter " + c + '__letter--end" aria-hidden="true">' + esc(row) + "</span></div>");
        }
      });
      out.push("    </div></div>");
      out.push("  </fieldset>");
      if (m.key_on) {
        var item = function (mod, text, inner) {
          return '<li class="' + c + '__keyitem"><span class="' + c + "__mark" + (mod ? " " + c + "__mark--" + mod : "") + '" aria-hidden="true">' + (inner || "") + "</span>" + text + "</li>";
        };
        var items = [];
        m.tiers.forEach(function (t, i) {
          var text = esc(m.tiers.length > 1 ? t.label : m.k_free);
          if (m.k_price && t.price) text += " " + money(f, t.price);
          items.push(item(i ? "t" + (i + 1) : "", text));
        });
        items.push(item("on", esc(m.k_picked)));
        items.push(item("taken", esc(m.k_taken)));
        if (wheel) items.push(item("access", esc(m.k_access), icon("access", c + "__glyph", 14)));
        out.push('  <ul class="' + c + '__key" aria-label="' + esc(m.key_label) + '">' + items.join("") + "</ul>");
      }
      out.push('  <div class="' + c + '__foot">');
      if (top) {
        out.push('    <p class="' + c + '__limit" role="status" data-limit="' + esc(m.limit) + '">' + (full && !loading ? esc(fill(m.limit)) : "") + "</p>");
      }
      var n = chosen.length, said = "";
      if (loading) {
        said = m.s_loading;
      } else if (n === 0) {
        said = m.s_none;
      } else {
        var form = plural(n, m.lang);
        for (var i = 0; i < m.s_count.length; i++) {
          var k = m.s_count[i][0];
          if (k === form || k === "other") {
            said = m.s_count[i][1];
            if (k === form) break;
          }
        }
        said = sub(sub(said, "{n}", n), "{total}", money(f, total));
      }
      var forms = m.s_count.map(function (p) { return " data-" + p[0] + '="' + esc(p[1]) + '"'; }).join("");
      var picked = "";
      if (m.picked_on) {
        picked = '<p class="' + c + '__picked"' + (m.sep === ", " ? "" : ' data-sep="' + esc(m.sep) + '"') + ">" + (loading ? "" : esc(chosen.join(m.sep))) + "</p>";
      }
      out.push('    <div class="' + c + '__sum"><p class="' + c + '__summary" role="status" data-none="' + esc(m.s_none) + '"' + forms + ">" + esc(said) + "</p>" + picked + "</div>");
      out.push('    <button class="' + c + '__book" type="submit"' + (loading ? " disabled" : "") + ">" + esc(m.book) + "</button>");
      out.push("  </div>");
      out.push("</form>");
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
  else (root.UGRender = root.UGRender || {}).seats = make;
})(this);
