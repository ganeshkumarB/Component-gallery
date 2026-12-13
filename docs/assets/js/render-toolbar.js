/* UI Gallery · render-toolbar.js · toolbars, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_toolbar_model.py; the data (base, kinds, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, bar, orientation, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }
    function uniq(ids) {
      var out = [];
      ids.forEach(function (i) { if (i && out.indexOf(i) < 0) out.push(i); });
      return out;
    }
    function menu(c, mid, label, rows) {
      return '<div class="' + c + '__menu" role="menu" id="' + mid + '" aria-label="' + esc(label) + '" data-ug="menu" hidden>' + rows.join("") + "</div>";
    }
    function mi(c, role, label, checked, off, desc, sync, ks, kbd) {
      var a = ['class="' + c + '__mi"', 'type="button"', 'role="' + role + '"', 'tabindex="-1"'];
      if (checked !== null && checked !== undefined) a.push('aria-checked="' + (checked ? "true" : "false") + '"');
      if (ks) a.push('aria-keyshortcuts="' + ks + '"');
      if (off) a.push('aria-disabled="true"');
      if (desc && desc.length) a.push('aria-describedby="' + desc.join(" ") + '"');
      if (sync) a.push('data-sync="' + sync + '"');
      var inner = checked !== null && checked !== undefined ? icon("check", 14, c + "__check") : "";
      inner += '<span class="' + c + '__mlabel">' + esc(label) + "</span>";
      if (kbd) inner += '<span class="' + c + '__mkbd" aria-hidden="true">' + esc(kbd) + "</span>";
      return "<button " + a.join(" ") + ">" + inner + "</button>";
    }
    function flags(it, m, p, uid) {
      var dis = !!(m.disabled && it.dis), ro = !!(m.readonly && it.edit), busy = !!(m.loading && it.busy);
      var err = !!(m.error && it.t === "field");
      var reason = dis ? m[p + "_dis"] : "";
      var kbd = m.shortcuts && it.kbd ? m[it.kbd] : "";
      var why = uniq([reason ? uid + "-why-" + it.id : "", ro || busy || err ? uid + "-status" : ""]);
      var desc = uniq([kbd ? uid + "-key-" + it.id : ""].concat(why));
      return { off: dis || ro || busy, ro: ro, err: err, reason: reason, kbd: kbd, why: why, desc: desc };
    }
    function item(c, it, m, p, uid, first, sync) {
      var t = it.t, label = m[it.key], f = flags(it, m, p, uid);
      var tab = first ? 'tabindex="0"' : 'tabindex="-1"', a;
      if (t === "select") {
        a = ['class="' + c + '__select"', 'aria-label="' + esc(label) + '"'];
        if (f.off) a.push('aria-disabled="true"');
        if (f.desc.length) a.push('aria-describedby="' + f.desc.join(" ") + '"');
        a.push(tab);
        var opts = m[it.opts].map(function (o) { return "<option" + (o === it.value ? " selected" : "") + ">" + esc(o) + "</option>"; }).join("");
        return '<span class="' + c + "__item " + c + '__item--select"><select ' + a.join(" ") + ">" + opts + "</select>" + icon("chev", 14, c + "__caret") + "</span>";
      }
      if (t === "field") {
        a = ['class="' + c + '__input"', 'type="text"', 'inputmode="decimal"', 'autocomplete="off"', 'size="5"',
          'aria-label="' + esc(label) + '"', 'value="' + esc(f.err ? m[it.bad] : m[it.val]) + '"'];
        if (f.ro) a.push("readonly");
        if (f.err) a.push('aria-invalid="true"');
        if (f.desc.length) a.push('aria-describedby="' + f.desc.join(" ") + '"');
        a.push(tab);
        return '<span class="' + c + "__item " + c + '__item--field"><input ' + a.join(" ") + "></span>";
      }
      var shown = !!it.text;
      a = ['class="' + c + "__btn" + (shown ? " " + c + "__btn--text" : "") + '"', 'type="button"'];
      if (t === "toggle") a.push('aria-pressed="' + (it.on ? "true" : "false") + '"');
      if (t === "radio") a.push('role="radio"', 'aria-checked="' + (it.on ? "true" : "false") + '"');
      if (t === "menu") a.push('aria-haspopup="menu"', 'aria-expanded="false"', 'aria-controls="' + uid + "-" + it.id + '-menu"');
      if (!shown) a.push('aria-label="' + esc(label) + '"');
      if (f.kbd) a.push('aria-keyshortcuts="' + it.ks + '"');
      if (f.off) a.push('aria-disabled="true"');
      if (f.desc.length) a.push('aria-describedby="' + f.desc.join(" ") + '"');
      if (sync) a.push('data-sync="' + it.id + '"');
      a.push(tab);
      var inner = icon(it.icon, 16, c + "__icon");
      if (shown) inner += '<span class="' + c + '__label">' + esc(label) + "</span>";
      if (t === "menu") inner += icon("chev", 14, c + "__chev");
      var tip = "";
      if (!shown || f.kbd || f.reason) {
        var tcls = c + "__tip" + (m.tip === it.id ? " " + c + "__tip--show" : "");
        tip = '<span class="' + tcls + '" aria-hidden="true">' + (shown ? "" : esc(label));
        if (f.kbd) tip += '<kbd class="' + c + '__kbd" id="' + uid + "-key-" + it.id + '">' + esc(f.kbd) + "</kbd>";
        if (f.reason) tip += '<span class="' + c + '__why" id="' + uid + "-why-" + it.id + '">' + esc(f.reason) + "</span>";
        tip += "</span>";
      }
      var mn = "";
      if (t === "menu") mn = menu(c, uid + "-" + it.id + "-menu", label, it.opts.map(function (o) { return mi(c, "menuitemcheckbox", m[o[0]], o[1]); }));
      return '<span class="' + c + '__item"><button ' + a.join(" ") + ">" + inner + "</button>" + tip + mn + "</span>";
    }
    function twin(c, it, m, p, uid) {
      var f = flags(it, m, p, uid);
      var role = { toggle: "menuitemcheckbox", radio: "menuitemradio" }[it.t] || "menuitem";
      var checked = it.t === "toggle" || it.t === "radio" ? !!it.on : null;
      return mi(c, role, m[it.key], checked, f.off, f.why, it.id, f.kbd ? it.ks : "", f.kbd);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "toolbar";
      var c = "tb-" + look.id, kind = D.kinds[m.kind], p = kind.p, v = !!m.vertical, mods = "";
      if (v) mods += " " + c + "--vertical";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.sticky) mods += " " + c + "--sticky";
      var attrs = ['class="' + c + mods + '"', 'data-ug="toolbar"'];
      if (m.sticky) attrs.push('role="region"', 'aria-label="' + esc(m.d_title) + '"', 'tabindex="0"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var bar = ['class="' + c + '__bar"', 'role="toolbar"', 'aria-label="' + esc(m[p + "_aria"]) + '"'];
      if (v) bar.push('aria-orientation="vertical"');
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__head">', "    <div " + bar.join(" ") + ">"];
      var first = true;
      kind.groups.forEach(function (g, gi) {
        var p2 = !!(m.overflow && g.p2);
        if (gi) out.push('      <div class="' + c + "__sep" + (p2 ? " " + c + "__sep--p2" : "") + '" role="separator" aria-orientation="' + (v ? "horizontal" : "vertical") + '"></div>');
        var ga = ['class="' + c + "__group" + (p2 ? " " + c + "__group--p2" : "") + '"'];
        if (g.key) ga.push('role="' + g.role + '"', 'aria-label="' + esc(m[g.key]) + '"');
        out.push("      <div " + ga.join(" ") + ">");
        g.items.forEach(function (it) {
          out.push("        " + item(c, it, m, p, uid, first, p2));
          first = false;
        });
        out.push("      </div>");
      });
      var late = kind.groups.filter(function (g) { return g.p2; });
      if (m.overflow && late.length) {
        var rows = [];
        late.forEach(function (g) {
          if (rows.length) rows.push('<div class="' + c + '__msep" role="separator"></div>');
          var twins = g.items.map(function (it) { return twin(c, it, m, p, uid); });
          if (g.role === "radiogroup") rows.push('<div class="' + c + '__mgroup" role="group" aria-label="' + esc(m[g.key]) + '">' + twins.join("") + "</div>");
          else rows = rows.concat(twins);
        });
        out.push('      <span class="' + c + "__item " + c + '__item--more"><button class="' + c + "__btn " + c + '__more" type="button" aria-haspopup="menu" aria-expanded="false" aria-controls="' + uid + '-more" aria-label="' + esc(m.more) + '" tabindex="-1">' + icon("more", 16, c + "__icon") + "</button>" +
          '<span class="' + c + '__tip" aria-hidden="true">' + esc(m.more) + "</span>" + menu(c, uid + "-more", m.more, rows) + "</span>");
      }
      out.push("    </div>");
      var st = "", body = "";
      if (m.error) { st = " " + c + "__status--error"; body = icon("alert", 14) + esc(m[p + "_err"]); }
      else if (m.loading) { st = " " + c + "__status--busy"; body = '<span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(m[p + "_busy"]); }
      else if (m.readonly) { st = " " + c + "__status--ro"; body = m[p + "_ro"] ? icon("lock", 14) + esc(m[p + "_ro"]) : ""; }
      out.push('    <p class="' + c + "__status" + st + '" id="' + uid + '-status" role="status">' + body + "</p>");
      out.push("  </div>");
      if (m.sticky) out.push('  <div class="' + c + '__doc"><p class="' + c + '__dtitle">' + esc(m.d_title) + "</p><p>" + esc(m.d_1) + "</p><p>" + esc(m.d_2) + "</p><p>" + esc(m.d_3) + "</p><p>" + esc(m.d_4) + "</p></div>");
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
  else (root.UGRender = root.UGRender || {}).toolbar = make;
})(this);
