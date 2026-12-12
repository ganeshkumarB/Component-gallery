/* UI Gallery · render-palette.js · the command palette, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_palette_model.py; the data (base, icons, keymap,
   parts) comes from that file through the page. tools/check.py runs both over every look, platform, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, s, name) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(s)).replace("{p}", D.icons[name]);
    }
    function keys(m, k) {
      var km = D.keymap[m.platform === "win" ? "win" : "mac"];
      var shown = k.map(function (x) { return km[x] ? km[x][0] : x; });
      var aria = k.map(function (x) { return km[x] ? km[x][1] : x; }).join("+");
      return [shown, aria];
    }
    function mark(c, text, q) {
      var i = q ? text.toLowerCase().indexOf(q.toLowerCase()) : -1;
      if (i < 0) return esc(text);
      return esc(text.slice(0, i)) + '<mark class="' + c + '__mark">' + esc(text.slice(i, i + q.length)) + "</mark>" + esc(text.slice(i + q.length));
    }
    function option(c, uid, k, it, m, q, active) {
      var a = ['class="' + c + '__option"', 'role="option"', 'id="' + uid + "-o" + k + '"'];
      if (k === active) a.push('aria-selected="true"');
      var keysOn = !!(it.k && it.k.length) && !m.no_keys;
      var shown = [];
      if (keysOn) {
        var r = keys(m, it.k);
        shown = r[0];
        a.push('aria-keyshortcuts="' + esc(r[1]) + '"');
      }
      var s = "";
      if (!m.no_icons) s += '<span class="' + c + '__icon">' + svg(c + "__glyph", 16, it.i) + "</span>";
      var text = '<span class="' + c + '__label">' + mark(c, it.l, m.no_mark ? "" : q) + "</span>";
      if (it.d && !m.no_desc) text += '<span class="' + c + '__desc">' + esc(it.d) + "</span>";
      s += '<span class="' + c + '__text">' + text + "</span>";
      if (keysOn) s += '<span class="' + c + '__keys" aria-hidden="true">' + shown.map(function (x) { return '<kbd class="' + c + '__kbd">' + esc(x) + "</kbd>"; }).join("") + "</span>";
      return "<div " + a.join(" ") + ">" + s + "</div>";
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "cmd";
      var c = "palette-" + look.id;
      var mode = m.mode || "";
      var q = (mode === "typed" || mode === "loading") ? m.typed_q : (mode === "empty" ? m.empty_q : "");
      var groups;
      if (mode === "typed") groups = m.typed;
      else if (mode === "scoped") groups = m.scoped;
      else if (mode === "empty" || mode === "loading") groups = [];
      else groups = m.groups;
      var n = groups.reduce(function (t, g) { return t + g.items.length; }, 0);
      var active = Math.min(parseInt(m.active || 1, 10), n);
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (mode === "loading") mods += " " + c + "--busy";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.title) + '"', 'data-ug="palette"'];
      if (mode === "loading") attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<dialog " + attrs.join(" ") + ">"];
      var row = svg(c + "__glass", 18, "search");
      var label = m.label;
      if (mode === "scoped") {
        row += '<span class="' + c + '__scope" aria-hidden="true" data-label="' + esc(m.label) + '">' + esc(m.scope_name) + svg(c + "__chev", 14, "chev") + "</span>";
        label = m.scope_label;
      }
      var ia = ['class="' + c + '__input"', 'type="text"', 'role="combobox"', 'aria-label="' + esc(label) + '"', 'aria-expanded="' + (n ? "true" : "false") + '"'];
      if (n) ia.push('aria-controls="' + uid + '-list"', 'aria-activedescendant="' + uid + "-o" + active + '"');
      ia.push('aria-autocomplete="list"', 'autocomplete="off"', 'spellcheck="false"', 'placeholder="' + esc(m.placeholder) + '"');
      if (q) ia.push('value="' + esc(q) + '"');
      ia.push("autofocus");
      row += "<input " + ia.join(" ") + ">";
      if (!m.no_esc) row += '<kbd class="' + c + '__esc" aria-hidden="true">' + esc(m.esc) + "</kbd>";
      out.push('  <div class="' + c + '__search">' + row + "</div>");
      if (n) {
        var flat = !!m.flat;
        out.push('  <div class="' + c + '__list" role="listbox" id="' + uid + '-list" aria-label="' + esc(m.list_label) + '">');
        var k = 0;
        groups.forEach(function (g, i) {
          var gi = i + 1;
          if (!flat) out.push('    <div class="' + c + '__group" role="group" aria-labelledby="' + uid + "-g" + gi + '"><div class="' + c + '__glabel" role="presentation" id="' + uid + "-g" + gi + '">' + esc(g.g) + "</div>");
          g.items.forEach(function (it) {
            k += 1;
            out.push("      " + option(c, uid, k, it, m, q, active));
          });
          if (!flat) out.push("    </div>");
        });
        out.push("  </div>");
      }
      if (mode === "empty" && !m.empty_blank) {
        out.push('  <div class="' + c + '__empty"><p class="' + c + '__etitle">' + esc(m.empty_title.replace("{q}", q)) + '</p><p class="' + c + '__ehelp">' + esc(m.empty_help) + "</p></div>");
      }
      if (mode === "loading") out.push('  <div class="' + c + '__loading"><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.loading) + "</div>");
      if (!m.no_foot) {
        var hints = m.hints.map(function (h) {
          return '<span class="' + c + '__hint">' + h.k.map(function (x) { return '<kbd class="' + c + '__kbd">' + esc(x) + "</kbd>"; }).join("") + " " + esc(h.t) + "</span>";
        }).join("");
        out.push('  <div class="' + c + '__foot">' + hints + "</div>");
      }
      var st;
      if (mode === "typed") st = n === 1 ? m.result_one : m.results.replace("{n}", String(n));
      else if (mode === "empty") st = m.empty_title.replace("{q}", q);
      else if (mode === "loading") st = m.loading;
      else st = "";
      out.push('  <p class="' + c + '__status" role="status" data-results="' + esc(m.results) + '" data-one="' + esc(m.result_one) + '" data-none="' + esc(m.empty_title) + '">' + esc(st) + "</p>");
      out.push("</dialog>");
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
  else (root.UGRender = root.UGRender || {}).palette = make;
})(this);
