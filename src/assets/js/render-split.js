/* UI Gallery · render-split.js · the split button, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_split_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, tone, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }

    function item(c, uid, it, m, why) {
      var off = m.disabled && it.strict;
      var desc = m.descs ? it.desc : "";
      var cls = c + "__item" + (it.danger ? " " + c + "__item--danger" : "");
      var a = ['class="' + cls + '"', 'role="menuitem"', 'type="button"', 'tabindex="-1"'];
      var refs = [];
      if (desc) refs.push(uid + "-" + it.id + "-desc");
      if (off) {
        a.push('aria-disabled="true"');
        if (why) refs.push(uid + "-why");
      }
      if (refs.length) a.push('aria-describedby="' + refs.join(" ") + '"');
      var text = '<span class="' + c + '__label">' + esc(it.label) + "</span>";
      if (desc) text += '<span class="' + c + '__desc" id="' + uid + "-" + it.id + '-desc">' + esc(desc) + "</span>";
      return "      <button " + a.join(" ") + '><span class="' + c + '__text">' + text + "</span></button>";
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "save";
      var c = "split-" + look.id, mods = "";
      if (m.tone) mods += " " + c + "--" + m.tone;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.block) mods += " " + c + "--block";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      /* the remembered last choice becomes the main action; the usual one moves to the top of the menu */
      var main = { id: "main", label: m.main, desc: m.main_desc, strict: true };
      var items = m.items;
      var last = m.remember ? items.filter(function (it) { return it.id === m.last; }) : [];
      if (last.length) {
        items = [main].concat(items.filter(function (it) { return it.id !== m.last; }));
        main = last[0];
      }
      var loading = m.loading;
      var locked = m.options_off || loading;
      var shown = m.open && !locked;
      var why = m.disabled ? m.reason : (m.options_off ? m.offline : "");
      var told = last.length ? m.last_note : "";
      var refs = (why ? [uid + "-why"] : []).concat(told ? [uid + "-last"] : []);
      var ma = ['class="' + c + "__main" + (loading ? " " + c + "__main--loading" : "") + '"', 'type="button"'];
      if (loading || (m.disabled && main.strict)) ma.push('aria-disabled="true"');
      if (refs.length) ma.push('aria-describedby="' + refs.join(" ") + '"');
      var inner = m.icon ? icon(m.glyph, 16, c + "__icon") : "";
      inner += '<span class="' + c + '__label">' + esc(main.label) + "</span>";
      if (loading) inner += '<span class="' + c + '__spin" aria-hidden="true"></span>';
      var ta = ['class="' + c + '__toggle"', 'type="button"', 'id="' + uid + '-toggle"', 'aria-haspopup="menu"', 'aria-expanded="' + (shown ? "true" : "false") + '"',
        'aria-controls="' + uid + '-menu"', 'aria-label="' + esc(m.more) + '"'];
      if (loading) ta.push('aria-disabled="true"'); else if (locked) ta.push("disabled");
      var out = ["<div " + attrs.join(" ") + ">",
        '  <div class="' + c + '__bar">',
        '    <div class="' + c + '__group">',
        "      <button " + ma.join(" ") + ">" + inner + "</button>",
        "      <button " + ta.join(" ") + ">" + icon("caret", 16, c + "__caret") + "</button>",
        "    </div>",
        '    <div class="' + c + '__menu" role="menu" id="' + uid + '-menu" aria-labelledby="' + uid + '-toggle" data-ug="menu"' + (shown ? "" : " hidden") + ">"];
      items.forEach(function (it) { out.push(item(c, uid, it, m, why)); });
      if (m.danger_zone) {
        out.push('      <div class="' + c + '__sep" role="separator"></div>');
        out.push(item(c, uid, m.danger, m, why));
      }
      out.push("    </div>", "  </div>");
      if (why) out.push('  <p class="' + c + '__note" id="' + uid + '-why">' + esc(why) + "</p>");
      if (told) out.push('  <p class="' + c + "__note " + c + '__note--last" id="' + uid + '-last">' + esc(told) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).split = make;
})(this);
