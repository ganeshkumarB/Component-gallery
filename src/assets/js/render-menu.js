/* UI Gallery · render-menu.js · the menu, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_menu_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, alignment, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sp(n) { return new Array(n + 1).join(" "); }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }

    function item(c, uid, it, m, sub, depth) {
      var off = m.disabled && it.id === "archive";
      var desc = off ? m.reason : (m.descs ? it.desc : "");
      var cls = c + "__item" + (it.danger ? " " + c + "__item--danger" : "");
      var a = ['class="' + cls + '"', 'role="menuitem"', 'type="button"', 'tabindex="-1"'];
      if (sub) a.push('id="' + uid + '-move"', 'aria-haspopup="menu"', 'aria-expanded="' + (m.sub_open ? "true" : "false") + '"', 'aria-controls="' + uid + '-sub"');
      if (off) a.push('aria-disabled="true"');
      if (desc) a.push('aria-labelledby="' + uid + "-" + it.id + '-label"', 'aria-describedby="' + uid + "-" + it.id + '-desc"');
      if (m.kbd && it.kbd && !sub) a.push('aria-keyshortcuts="' + it.keys + '"');
      var inner = m.icons ? icon(it.icon, 16, c + "__icon") : "";
      var labelId = desc ? ' id="' + uid + "-" + it.id + '-label"' : "";
      var text = '<span class="' + c + '__label"' + labelId + ">" + esc(sub ? m.sub_label : it.label) + "</span>";
      if (desc) text += '<span class="' + c + '__desc" id="' + uid + "-" + it.id + '-desc">' + esc(desc) + "</span>";
      inner += '<span class="' + c + '__text">' + text + "</span>";
      if (m.kbd && it.kbd && !sub) inner += '<kbd class="' + c + '__kbd" aria-hidden="true">' + esc(it.kbd) + "</kbd>";
      if (sub) inner += icon("chev", 16, c + "__chev");
      var pad = sp(depth);
      if (!sub) return [pad + "<button " + a.join(" ") + ">" + inner + "</button>"];
      var out = [pad + '<div class="' + c + '__has-sub" role="none">',
        pad + "  <button " + a.join(" ") + ">" + inner + "</button>",
        pad + '  <div class="' + c + "__menu " + c + '__menu--sub" role="menu" id="' + uid + '-sub" aria-labelledby="' + uid + '-move"' + (m.sub_open ? "" : " hidden") + ">"];
      m.subs.forEach(function (s) {
        out.push(pad + '    <button class="' + c + '__item" role="menuitem" type="button" tabindex="-1"><span class="' + c + '__text"><span class="' + c + '__label">' + esc(s) + "</span></span></button>");
      });
      out.push(pad + "  </div>", pad + "</div>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "actions";
      var c = "menu-" + look.id, mods = "";
      if (m.align === "end") mods += " " + c + "--end";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var shut = m.closed;
      var out = ["<div " + attrs.join(" ") + ">",
        '  <button class="' + c + '__trigger" type="button" id="' + uid + '-trigger" aria-haspopup="menu" aria-expanded="' + (shut ? "false" : "true") + '" aria-controls="' + uid + '-menu">' +
        esc(m.trigger) + icon("caret", 16, c + "__caret") + "</button>",
        '  <div class="' + c + '__menu" role="menu" id="' + uid + '-menu" aria-labelledby="' + uid + '-trigger" data-ug="menu"' + (shut ? " hidden" : "") + ">"];
      var items = m.items;
      function add(it, depth) { out.push.apply(out, item(c, uid, it, m, !!(m.sub && it.id === "move"), depth)); }
      if (m.groups) {
        [items.slice(0, 2), items.slice(2)].forEach(function (part, g) {
          if (g) out.push('    <div class="' + c + '__sep" role="separator"></div>');
          out.push('    <div class="' + c + '__group" role="group" aria-labelledby="' + uid + "-g" + (g + 1) + '">');
          out.push('      <div class="' + c + '__heading" id="' + uid + "-g" + (g + 1) + '" role="presentation">' + esc(m.group_names[g]) + "</div>");
          part.forEach(function (it) { add(it, 6); });
          out.push("    </div>");
        });
      } else {
        items.forEach(function (it) { add(it, 4); });
      }
      if (m.danger_zone) {
        out.push('    <div class="' + c + '__sep" role="separator"></div>');
        add(m.danger, 4);
      }
      out.push("  </div>", "</div>");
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
  else (root.UGRender = root.UGRender || {}).menu = make;
})(this);
