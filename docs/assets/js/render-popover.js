/* UI Gallery · render-popover.js · the popover, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_popover_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, name, size) {
      return D.svg.split("{c}").join(cls ? ' class="' + cls + '"' : "").split("{s}").join(String(size || 16)).split("{p}").join(D.icons[name]);
    }
    function lookM(look) {
      if (look.m) return look.m;
      for (var i = 0; i < D.looks.length; i++) if (D.looks[i].id === look.id) return D.looks[i].m || {};
      return {};
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, lookM(look), m0); uid = uid || "popover";
      var c = "pop-" + look.id;
      var place = m.place || "bottom";
      var off = !!m.disabled, op = !!m.open && !off, busy = !!m.loading, body = m.body || "text";
      var pid = uid + "-panel", mods = "";
      if (place !== "bottom") mods += " " + c + "--" + place;
      if (m.sheet) mods += " " + c + "--sheet";
      if (m.scroll) mods += " " + c + "--scroll";
      if (op) mods += " " + c + "--open";
      var attrs = ['class="' + c + mods + '"'];
      if (m.scroll) attrs.push('tabindex="0"', 'role="region"', 'aria-label="' + esc(m.scroll_label) + '"');
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.scroll) m.ctx.forEach(function (x) { out.push('  <p class="' + c + '__ctx">' + esc(x) + "</p>"); });
      var why = off && !!m.reason;
      var t = ['class="' + c + '__trigger"', 'type="button"', 'popovertarget="' + pid + '"', 'aria-controls="' + pid + '"'];
      if (op) t.push('aria-expanded="true"');
      if (off) t.push("disabled");
      if (why) t.push('aria-describedby="' + uid + '-why"');
      out.push("  <button " + t.join(" ") + '><span class="' + c + '__label">' + esc(m.trigger) + "</span>" + svg(c + "__chev", "chev", 16) + "</button>");
      if (why) out.push('  <p class="' + c + '__why" id="' + uid + '-why">' + svg("", "lock", 14) + "<span>" + esc(m.reason) + "</span></p>");
      var p = ['class="' + c + '__panel"', 'id="' + pid + '"', "popover", 'role="dialog"'];
      p.push(m.header ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + esc(m.title) + '"');
      out.push("  <div " + p.join(" ") + ">");
      if (m.arrow) out.push('    <span class="' + c + '__arrow" aria-hidden="true"></span>');
      if (m.header) {
        out.push('    <div class="' + c + '__header">',
                 '      <p class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</p>",
                 '      <button class="' + c + '__close" type="button" popovertarget="' + pid + '" popovertargetaction="hide" aria-label="' + esc(m.close_label) + '">' + svg("", "x", 16) + "</button>",
                 "    </div>");
      }
      out.push('    <div class="' + c + '__body">');
      if (busy) {
        out.push('      <p class="' + c + '__status" role="status"><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.loading_text) + "</p>");
        var bar = '<span class="' + c + '__bar"></span>';
        out.push('      <span class="' + c + '__skel" aria-hidden="true">' + bar + bar + bar + "</span>");
      } else if (body === "form") {
        out.push('      <div class="' + c + '__form">',
                 '        <label class="' + c + '__field"><span class="' + c + '__flabel">' + esc(m.field_label) + '</span><input class="' + c + '__input" type="text" name="note" placeholder="' + esc(m.field_placeholder) + '"></label>',
                 '        <label class="' + c + '__check"><input class="' + c + '__tick" type="checkbox" name="remind" checked><span>' + esc(m.check_label) + "</span></label>",
                 "      </div>");
      } else if (body === "actions") {
        out.push('      <ul class="' + c + '__list">');
        m.actions.forEach(function (a, i) {
          out.push('        <li><button class="' + c + '__action" type="button">' + svg("", D.actionIcons[i % 3], 16) + "<span>" + esc(a) + "</span></button></li>");
        });
        if (m.nested) {
          var sid = uid + "-sub";
          var s = ['class="' + c + '__action"', 'type="button"', 'popovertarget="' + sid + '"', 'aria-controls="' + sid + '"'];
          if (op) s.push('aria-expanded="true"');
          out.push("        <li><button " + s.join(" ") + ">" + svg("", "folder", 16) + "<span>" + esc(m.sub_label) + "</span>" + svg(c + "__next", "next", 16) + "</button>");
          out.push('          <div class="' + c + "__panel " + c + '__panel--sub" id="' + sid + '" popover role="dialog" aria-label="' + esc(m.sub_label) + '"><ul class="' + c + '__list">'
                   + m.folders.map(function (f) { return '<li><button class="' + c + '__action" type="button"><span>' + esc(f) + "</span></button></li>"; }).join("")
                   + "</ul></div></li>");
        }
        out.push("      </ul>");
      } else {
        out.push('      <p class="' + c + '__text">' + esc(m.text) + "</p>");
      }
      out.push("    </div>");
      if (m.footer && body !== "actions" && !busy) {
        var sec = body === "form" ? m.form_secondary : m.secondary, pri = body === "form" ? m.form_primary : m.primary;
        var hide = body === "form" ? ' popovertarget="' + pid + '" popovertargetaction="hide"' : "";
        out.push('    <div class="' + c + '__footer">',
                 '      <button class="' + c + '__btn" type="button"' + hide + ">" + esc(sec) + "</button>",
                 '      <button class="' + c + "__btn " + c + '__btn--primary" type="button">' + esc(pri) + "</button>",
                 "    </div>");
      }
      out.push("  </div>");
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
  else (root.UGRender = root.UGRender || {}).popover = make;
})(this);
