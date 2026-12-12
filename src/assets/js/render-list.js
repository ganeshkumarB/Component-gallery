/* UI Gallery · render-list.js · list rows, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_list_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, control, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "inbox";
      var e = esc, c = "list-" + look.id;
      var busy = !!m.loading, empty = !!m.empty, err = !!m.error;
      var link = m.interaction === "link";
      var selOn = !!m.select;
      var picked = m.selected || [], unread = m.unread || [], off = m.disabled || [];
      var mods = "";
      if (m.size === "compact" || m.size === "comfortable") mods += " " + c + "--" + m.size;
      if (m.sep === "spacing") mods += " " + c + "--spacing";
      var attrs = ['class="' + c + mods + '"', 'data-ug="list"'];
      if (busy) attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.header) {
        out.push('  <div class="' + c + '__head"><h3 class="' + c + '__title" id="' + uid + '-title">' + e(m.title) + '</h3><p class="' + c + '__total">' + e(m.total) + "</p></div>");
      }
      if (busy) {
        out.push('  <p class="' + c + '__sr" role="status">' + e(m.loading_text) + "</p>");
        out.push('  <ul class="' + c + '__list" aria-hidden="true">');
        var box = selOn ? '<span class="' + c + "__skel " + c + '__skel--box"></span>' : "";
        var lead = m.lead !== "none" ? '<span class="' + c + "__skel " + c + '__skel--lead"></span>' : "";
        var sec = m.secondary ? '<span class="' + c + "__skel " + c + '__skel--b"></span>' : "";
        var meta = m.meta ? '<span class="' + c + "__skel " + c + '__skel--meta"></span>' : "";
        for (var k = 0; k < 4; k++) {
          out.push('    <li class="' + c + '__row">' + box + lead + '<div class="' + c + '__main"><span class="' + c + "__skel " + c + '__skel--a"></span>' + sec + "</div>" + meta + "</li>");
        }
        out.push("  </ul>", "</div>");
        return out.join("\n");
      }
      if (empty || err) {
        var body;
        if (err) {
          body = icon("alert", 20) + '<p class="' + c + '__empty-title">' + e(m.error_title) + '</p><p class="' + c + '__empty-text">' + e(m.error_text) + "</p>" +
            '<button class="' + c + '__btn" type="button">' + e(m.retry) + "</button>";
        } else {
          body = '<p class="' + c + '__empty-title">' + e(m.empty_title) + '</p><p class="' + c + '__empty-text">' + e(m.empty_text) + "</p>" +
            '<button class="' + c + "__btn " + c + '__btn--primary" type="button">' + e(m.empty_action) + "</button>";
        }
        out.push('  <div class="' + c + "__empty" + (err ? " " + c + "__empty--error" : "") + '">' + body + "</div>");
        out.push("</div>");
        return out.join("\n");
      }
      var name = m.header ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + e(m.title) + '"';
      out.push('  <ul class="' + c + '__list" role="list" ' + name + ">");
      m.rows.forEach(function (r, i) {
        var dis = off.indexOf(i) > -1, isNew = unread.indexOf(i) > -1 && !dis;
        var rid = uid + "-" + i;
        var pick = selOn && !link && !dis;
        var hasText = !!(m.secondary && r.text);
        var descId = (dis || hasText) ? rid + "-text" : "";
        var cls = c + "__row" + (isNew ? " " + c + "__row--unread" : "") + (dis ? " " + c + "__row--off" : "");
        var bits = [];
        if (selOn) {
          var lab = pick ? ' id="' + rid + '-check"' : ' aria-label="' + e(fill(m.select_label, { t: r.name })) + '"';
          var desc = (descId && (dis || pick)) ? ' aria-describedby="' + descId + '"' : "";
          bits.push('<label class="' + c + '__box"><input class="' + c + '__check" type="checkbox"' + lab + desc +
            (picked.indexOf(i) > -1 ? " checked" : "") + (dis ? " disabled" : "") + "></label>");
        }
        if (m.lead === "avatar") bits.push('<span class="' + c + '__lead" aria-hidden="true">' + e(r.initials) + "</span>");
        else if (m.lead === "icon") bits.push('<span class="' + c + "__lead " + c + '__lead--icon">' + icon(r.icon, 16) + "</span>");
        var dot = isNew ? '<span class="' + c + '__dot" aria-hidden="true"></span>' : "";
        var sr = isNew ? '<span class="' + c + '__sr">' + e(m.unread_label) + "</span>" : "";
        var prim;
        if (link && !dis) {
          var d = descId ? ' aria-describedby="' + descId + '"' : "";
          prim = '<a class="' + c + '__link" href="' + e(r.href) + '"' + d + ">" + sr + e(r.name) + "</a>";
        } else if (pick) {
          prim = '<label class="' + c + '__pick" for="' + rid + '-check">' + sr + e(r.name) + "</label>";
        } else {
          prim = sr + e(r.name);
        }
        var main = '<p class="' + c + '__primary">' + dot + prim + "</p>";
        if (dis) main += '<p class="' + c + '__reason" id="' + rid + '-text">' + icon("lock", 14) + e(m.reason) + "</p>";
        else if (hasText) main += '<p class="' + c + '__secondary" id="' + rid + '-text">' + e(r.text) + "</p>";
        bits.push('<div class="' + c + '__main">' + main + "</div>");
        if (m.meta) {
          var mt = "";
          if (r.time) mt += '<time class="' + c + '__time" datetime="' + e(r.dt) + '">' + e(r.time) + "</time>";
          var fl = "";
          if (r.status) {
            fl += '<span class="' + c + "__status " + c + "__status--" + r.status + '"><span class="' + c + '__sd" aria-hidden="true"></span>' +
              e(m.status_labels[r.status]) + "</span>";
          }
          if (r.count) fl += '<span class="' + c + '__count">' + e(r.count) + '<span class="' + c + '__sr">' + e(m.count_label) + "</span></span>";
          if (fl) mt += '<span class="' + c + '__flags">' + fl + "</span>";
          if (mt) bits.push('<div class="' + c + '__meta">' + mt + "</div>");
        }
        if (m.menu) bits.push('<button class="' + c + '__menu" type="button" aria-label="' + e(fill(m.menu_label, { t: r.name })) + '">' + icon("dots", 16) + "</button>");
        out.push('    <li class="' + cls + '">' + bits.join("") + "</li>");
      });
      out.push("  </ul>");
      if (m.more) {
        if (m.more_error) {
          out.push('  <div class="' + c + '__foot"><p class="' + c + "__shown " + c + '__shown--error" id="' + uid + '-shown" role="status">' + icon("alert", 14) + e(m.more_error_text) + "</p>" +
            '<button class="' + c + '__btn" type="button" aria-describedby="' + uid + '-shown">' + e(m.retry) + "</button></div>");
        } else {
          out.push('  <div class="' + c + '__foot"><p class="' + c + '__shown" id="' + uid + '-shown" role="status">' + e(m.shown) + "</p>" +
            '<button class="' + c + '__btn" type="button" aria-describedby="' + uid + '-shown">' + e(m.more_label) + "</button></div>");
        }
      }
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
  else (root.UGRender = root.UGRender || {}).list = make;
})(this);
