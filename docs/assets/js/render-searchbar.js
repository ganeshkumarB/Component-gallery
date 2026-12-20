/* UI Gallery · render-searchbar.js · the search bar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_searchbar_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, width, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, name, size) {
      return D.svg.split("{c}").join(cls).split("{s}").join(String(size || 16)).split("{p}").join(D.icons[name]);
    }
    function mark(label, q) {
      if (q && label.toLowerCase().indexOf(q.toLowerCase()) === 0) return "<mark>" + esc(label.slice(0, q.length)) + "</mark>" + esc(label.slice(q.length));
      return esc(label);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "search";
      var c = "search-" + look.id, mods = "";
      if (m.fill) mods += " " + c + "--fill";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"', 'role="search"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var dis = m.disabled ? " disabled" : "";
      var hidden = m.show_label ? "" : " " + c + "__label--hidden";
      var out = ["<form " + attrs.join(" ") + ">", '  <label class="' + c + "__label" + hidden + '" for="' + uid + '-q">' + esc(m.label) + "</label>", '  <div class="' + c + '__box">'];
      if (m.scope_on) {
        var opts = m.scopes.map(function (s) { return "<option" + (s === m.scope ? " selected" : "") + ">" + esc(s) + "</option>"; }).join("");
        out.push('    <span class="' + c + '__scopebox">',
                 '      <label class="' + c + '__scopelabel" for="' + uid + '-scope">' + esc(m.scope_label) + "</label>",
                 '      <select class="' + c + '__scope" id="' + uid + '-scope"' + dis + ">" + opts + "</select>",
                 "      " + svg(c + "__caret", "chevron", 14), "    </span>");
      }
      if (m.loading) out.push('    <span class="' + c + '__spin" aria-hidden="true"></span>');
      else out.push("    " + svg(c + "__icon", "search", m.size !== "l" ? 16 : 20));
      var a = ['class="' + c + '__input"', 'id="' + uid + '-q"', 'type="search"', 'name="q"', 'placeholder="' + esc(m.placeholder) + '"', 'autocomplete="off"'];
      if (m.value) a.push('value="' + esc(m.value) + '"');
      if (m.suggest) a.push('role="combobox"', 'aria-expanded="true"', 'aria-controls="' + uid + '-list"', 'aria-autocomplete="list"', 'aria-activedescendant="' + uid + '-opt-0"');
      if (m.shortcut_on) a.push('aria-keyshortcuts="' + m.keys + '"');
      if (m.disabled) a.push("disabled");
      out.push("    <input " + a.join(" ") + ">");
      out.push('    <button class="' + c + '__clear" type="button" aria-label="' + esc(m.clear_label) + '" data-ug="search-clear"' + dis + ">" + svg("", "x", 16).replace(' class=""', "") + "</button>");
      if (m.shortcut_on) out.push('    <kbd class="' + c + '__kbd" aria-hidden="true">' + esc(m.shortcut) + "</kbd>");
      if (m.button_on) out.push('    <button class="' + c + '__submit" type="submit"' + dis + ">" + esc(m.button) + "</button>");
      out.push("  </div>");
      if (m.suggest) {
        out.push('  <ul class="' + c + '__list" id="' + uid + '-list" role="listbox" aria-label="' + esc(m.list_label) + '">');
        m.suggestions.forEach(function (s, i) {
          var meta = s.meta ? '<span class="' + c + '__meta">' + esc(s.meta) + "</span>" : "";
          out.push('    <li class="' + c + '__option" id="' + uid + "-opt-" + i + '" role="option" aria-selected="' + (i === 0 ? "true" : "false") + '"><span>' + mark(s.label, m.value || "") + "</span>" + meta + "</li>");
        });
        out.push("  </ul>");
      }
      var text = "";
      if (m.loading) text = m.searching;
      else if (m.noresults) text = m.empty_text.replace("{q}", m.value || "");
      else if (m.count_on) text = m.results.replace("{n}", String(m.count));
      if (text) out.push('  <p class="' + c + '__status" role="status">' + esc(text) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).searchbar = make;
})(this);
