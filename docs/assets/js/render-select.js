/* UI Gallery · render-select.js · the select and combobox, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_select_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, mode, size, state, content
   case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(cls, size, name) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(size)).replace("{p}", D.icons[name]);
    }
    function has(list, x) { return list.indexOf(x) > -1; }

    function option(c, uid, i, o, sel, active, showMeta, pad) {
      var a = ['class="' + c + "__option" + (i === active ? " " + c + "__option--active" : "") + '"', 'role="option"', 'id="' + uid + "-o" + i + '"',
        'aria-selected="' + (has(sel, i) ? "true" : "false") + '"'];
      if (o.disabled) a.push('aria-disabled="true"');
      var s = pad + "<div " + a.join(" ") + ">" + icon(c + "__check", 16, "check") + '<span class="' + c + '__text">' + esc(o.text) + "</span>";
      if (showMeta && o.meta) s += '<span class="' + c + '__meta">' + esc(o.meta) + "</span>";
      return s + "</div>";
    }

    function render(look, m0, uid) {
      uid = uid || "assignee";
      var m = Object.assign({}, D.base, m0);
      var c = "select-" + look.id;
      var mode = m.mode || "single";
      var multi = mode === "multi";
      var typing = mode !== "single";
      var opts = m.options;
      var sel = (m.value || []).slice();
      if (!multi) sel = sel.slice(0, 1);
      var off = !!m.disabled;
      var shut = !m.open || off;
      var busy = !!m.loading;
      var q = m.query || "";
      var label = multi ? m.label_multi : m.label;
      var ph = multi ? m.placeholder_multi : m.placeholder;
      var msg = m.error || m.hint || "";
      var shown = [], i;
      if (!busy) {
        for (i = 0; i < opts.length; i++) if (!q || opts[i].text.toLowerCase().indexOf(q.toLowerCase()) > -1) shown.push(i);
      }
      var active = -1;
      if (!shut) {
        for (i = 0; i < shown.length; i++) if (has(sel, shown[i])) { active = shown[i]; break; }
        if (active < 0) for (i = 0; i < shown.length; i++) if (!opts[shown[i]].disabled) { active = shown[i]; break; }
      }
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (multi) mods += " " + c + "--multi";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="select"');
      attrs.push('data-placeholder="' + esc(ph) + '"');
      if (multi) attrs.push('data-remove="' + esc(m.remove) + '" data-more="' + esc(m.more) + '"');
      var optHtml = m.optional ? ' <span class="' + c + '__opt">' + esc(m.optional_text) + "</span>" : "";
      var out = ["<div " + attrs.join(" ") + ">",
        '  <label class="' + c + '__label" id="' + uid + '-label" for="' + uid + '">' + esc(label) + optHtml + "</label>",
        '  <div class="' + c + '__anchor">',
        '    <div class="' + c + '__control">',
        '      <div class="' + c + '__entry">'];
      if (multi) {
        sel.slice(0, m.chips).forEach(function (j) {
          var name = opts[j].text;
          out.push('        <span class="' + c + '__chip"><span class="' + c + '__chip-text">' + esc(name) + "</span>" +
            '<button class="' + c + '__chip-x" type="button" data-option="' + uid + "-o" + j + '" aria-label="' + esc(m.remove.replace("{name}", function () { return name; })) + '"' +
            (off ? " disabled" : "") + ">" + icon(c + "__x", 12, "x") + "</button></span>");
        });
        if (sel.length > m.chips) out.push('        <span class="' + c + '__more">' + esc(m.more.replace("{n}", String(sel.length - m.chips))) + "</span>");
      }
      var fa = ['class="' + c + '__field"'];
      if (typing) fa.push('type="text"', 'role="combobox"', 'id="' + uid + '"', 'aria-autocomplete="list"');
      else fa.push('type="button"', 'role="combobox"', 'id="' + uid + '"', 'aria-haspopup="listbox"');
      fa.push('aria-expanded="' + (shut ? "false" : "true") + '"', 'aria-controls="' + uid + '-list"');
      if (active > -1) fa.push('aria-activedescendant="' + uid + "-o" + active + '"');
      if (msg) fa.push('aria-describedby="' + uid + '-msg"');
      if (m.error || m.invalid) fa.push('aria-invalid="true"');
      if (m.required) fa.push(typing ? "required" : 'aria-required="true"');
      if (off) fa.push("disabled");
      if (typing) {
        var val = q || (sel.length && !multi ? opts[sel[0]].text : "");
        if (val) fa.push('value="' + esc(val) + '"');
        if (!(multi && sel.length)) fa.push('placeholder="' + esc(ph) + '"');
        fa.push('autocomplete="off"');
        out.push("        <input " + fa.join(" ") + ">");
      } else if (sel.length) {
        out.push("        <button " + fa.join(" ") + '><span class="' + c + '__value">' + esc(opts[sel[0]].text) + "</span></button>");
      } else {
        out.push("        <button " + fa.join(" ") + '><span class="' + c + "__value " + c + '__value--empty">' + esc(ph) + "</span></button>");
      }
      out.push("      </div>");
      if (m.clear && sel.length && !off) out.push('      <button class="' + c + '__clear" type="button" aria-label="' + esc(m.clear_label) + '">' + icon(c + "__x", 14, "x") + "</button>");
      out.push("      " + icon(c + "__caret", 16, "caret"));
      out.push("    </div>");
      out.push('    <div class="' + c + '__pop"' + (shut ? " hidden" : "") + ">");
      var la = ['class="' + c + '__list"', 'role="listbox"', 'id="' + uid + '-list"', 'aria-labelledby="' + uid + '-label"'];
      if (multi) la.push('aria-multiselectable="true"');
      if (busy) la.push('aria-busy="true"');
      la.push('data-none="' + esc(m.none) + '"');
      out.push("      <div " + la.join(" ") + ">");
      if (m.grouped) {
        m.groups.forEach(function (grp, g) {
          var items = grp.items.filter(function (j) { return has(shown, j); });
          if (!items.length) return;
          out.push('        <div class="' + c + '__group" role="group" aria-labelledby="' + uid + "-g" + g + '">');
          out.push('          <div class="' + c + '__heading" id="' + uid + "-g" + g + '" role="presentation">' + esc(grp.name) + "</div>");
          items.forEach(function (j) { out.push(option(c, uid, j, opts[j], sel, active, m.show_meta, "          ")); });
          out.push("        </div>");
        });
      } else {
        shown.forEach(function (j) { out.push(option(c, uid, j, opts[j], sel, active, m.show_meta, "        ")); });
      }
      out.push("      </div>");
      if (busy) out.push('      <p class="' + c + '__note" role="status"><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.loading_text) + "</p>");
      else if (q && !shown.length) out.push('      <p class="' + c + '__note" role="status">' + esc(m.none) + " “" + esc(q) + "”.</p>");
      out.push("    </div>");
      out.push("  </div>");
      if (msg) out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + (m.error ? icon(c + "__alert", 14, "alert") : "") + esc(msg) + "</p>");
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
  else (root.UGRender = root.UGRender || {}).select = make;
})(this);
