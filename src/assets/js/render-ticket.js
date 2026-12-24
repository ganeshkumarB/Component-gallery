/* UI Gallery · render-ticket.js · the ticket cards, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_ticket_model.py; the data (base, icons, ico, art, parts,
   looks) comes from that file through the page. tools/check.py runs both over every look, state, content case, edge
   case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(path, cls) {
      return D.ico.split("{c}").join(cls).split("{p}").join(path);
    }

    function ticket(c, m, uid, ind, n) {
      ind = ind || "";
      n = n || 0;
      var key = n ? uid + "-" + n : uid;
      var st = m.status || "";
      var mods = (st ? " " + c + "--" + st : "") + (m.loading ? " " + c + "--loading" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out;
      if (m.loading) {
        out = [ind + "<article " + attrs.join(" ") + ">", ind + '  <div class="' + c + '__main" aria-busy="true">'];
        [" " + c + "__bone--short", " " + c + "__bone--title", "", " " + c + "__bone--short"].forEach(function (mod) {
          out.push(ind + '    <span class="' + c + "__bone" + mod + '" aria-hidden="true"></span>');
        });
        out.push(ind + "  </div>", ind + '  <div class="' + c + '__stub"><span class="' + c + "__bone " + c + '__bone--art" aria-hidden="true"></span>',
                 ind + '    <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>", ind + "  </div>", ind + "</article>");
        return out;
      }
      var holder = m.holder_on ? m.holder : "";
      var by = holder ? "holder" : "seat";
      var who = holder || m.seat;
      attrs.push('aria-labelledby="' + key + "-title" + (n && who ? " " + key + "-by" : "") + '"');
      out = [ind + "<article " + attrs.join(" ") + ">", ind + '  <div class="' + c + '__main">', ind + '    <header class="' + c + '__head">'];
      if (m.kicker_on && m.kicker) out.push(ind + '      <p class="' + c + '__kicker">' + esc(m.kicker) + "</p>");
      out.push(ind + '      <h3 class="' + c + '__title" id="' + key + '-title">' + esc(m.title) + "</h3>");
      out.push(ind + "    </header>", ind + '    <div class="' + c + '__body">');
      if (st) {
        out.push(ind + '      <p class="' + c + '__status"><span class="' + c + '__flag">' + svg(D.icons[st], c + "__ico") + esc(m[st + "_text"]) + "</span>"
                 + '<span class="' + c + '__why">' + esc(m[st + "_why"]) + "</span></p>");
      }
      var zone = m.zone_on && m.zone ? '<span class="' + c + '__zone">' + esc(m.zone) + "</span>" : "";
      out.push(ind + '      <p class="' + c + '__when"><time class="' + c + '__date" datetime="' + esc(m.datetime) + '">' + esc(m.date + m.sep + m.time) + "</time>" + zone + "</p>");
      out.push(ind + '      <dl class="' + c + '__facts">');
      var facts = [[m.place_label, m.place, ""], [m.seat_label, m.seat, "seat"]].concat(m.more.map(function (x) { return [x[0], x[1], ""]; }), [[m.holder_label, holder, "holder"]]);
      facts.forEach(function (f) {
        if (!f[1]) return;
        var ident = n && f[2] === by ? ' id="' + key + '-by"' : "";
        out.push(ind + '        <div class="' + c + '__fact"><dt class="' + c + '__term">' + esc(f[0]) + '</dt><dd class="' + c + '__value"' + ident + ">" + esc(f[1]) + "</dd></div>");
      });
      out.push(ind + "      </dl>");
      if (m.actions_on && !st) {
        var sr = '<span class="' + c + '__sr">' + esc(m.btn_sr.split("{name}").join(n && who ? who : m.title)) + "</span>";
        out.push(ind + '      <div class="' + c + '__actions">');
        out.push(ind + '        <button class="' + c + '__btn" type="button">' + esc(m.wallet) + sr + "</button>");
        out.push(ind + '        <button class="' + c + "__btn " + c + '__btn--quiet" type="button">' + esc(m.download) + sr + "</button>");
        out.push(ind + "      </div>");
      }
      out.push(ind + "    </div>", ind + "  </div>", ind + '  <div class="' + c + '__stub">');
      if (Object.prototype.hasOwnProperty.call(D.art, m.code)) out.push(ind + "    " + D.art[m.code].split("{c}").join(c));
      out.push(ind + '    <p class="' + c + '__ref"><span class="' + c + '__ref-label">' + esc(m.ref_label) + '</span><bdi class="' + c + '__ref-value" translate="no">' + esc(m.ref) + "</bdi></p>");
      out.push(ind + "  </div>", ind + "</article>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "tkt-" + look.id;
      uid = uid || "ticket";
      if (!m.tickets || !m.tickets.length) return ticket(c, m, uid).join("\n");
      var outer = Object.assign({}, m); delete outer.tickets;
      var out = ['<ul class="' + c + '__group" role="list" aria-label="' + esc(m.group_label.split("{n}").join(String(m.tickets.length))) + '">'];
      m.tickets.forEach(function (x, i) {
        out.push('  <li class="' + c + '__slot">');
        out = out.concat(ticket(c, Object.assign({}, outer, x), uid, "    ", i + 1));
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
  else (root.UGRender = root.UGRender || {}).ticket = make;
})(this);
