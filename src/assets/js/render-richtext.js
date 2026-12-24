/* UI Gallery: Rich text toolbars renderer. A line-for-line port of render() and compose() in
   styles/_richtext_model.py; tools/check.py runs both and compares the HTML byte for byte.
   make(D) takes the model's render_data(): base, svg, icons, tools, groups, formats, parts, looks. */
(function (root) {
  "use strict";

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function has(list, x) { return (list || []).indexOf(x) > -1; }

  function make(D) {
    function icon(name, size, cls) {
      return D.svg.split("{c}").join(cls ? ' class="' + cls + '"' : "").split("{s}").join(String(size)).split("{p}").join(D.icons[name]);
    }

    // [unavailable, has a reason]
    function off(tid, m) {
      if (m.readonly) return [true, true];
      if (tid === "undo") return [!m.undo, false];
      if (tid === "redo") return [!m.redo, false];
      if (m.in_code && has(D.formats, tid)) return [true, true];
      return [false, false];
    }

    function pressed(tid, m) {
      return has(m.mixed, tid) ? "mixed" : (has(m.on, tid) ? "true" : "false");
    }

    function tool(c, t, m, keys, uid, first, sync, noted, linkOpen) {
      var tid = t.id, o = off(tid, m);
      var label = tid === "link" && m.linked ? m.link_edit : m.names[tid];
      var a = ['class="' + c + '__btn"', 'type="button"', 'data-cmd="' + tid + '"'];
      if (t.t === "toggle") a.push('aria-pressed="' + pressed(tid, m) + '"');
      a.push('aria-label="' + esc(label) + '"');
      if (t.t === "link") {
        a.push('aria-haspopup="dialog"');
        if (!o[0]) a.push('popovertarget="' + uid + '-link"');
        if (linkOpen) a.push('aria-expanded="true"');
      }
      if (m.shortcuts) a.push('aria-keyshortcuts="' + (m.mac ? t.mks : t.ks) + '"');
      if (o[0]) a.push('aria-disabled="true"');
      if (o[1] && noted) a.push('aria-describedby="' + uid + '-why"');
      if (sync) a.push('data-sync="' + tid + '"');
      a.push(first ? 'tabindex="0"' : 'tabindex="-1"');
      var tip = '<span class="' + c + "__tip" + (m.tip === tid ? " " + c + "__tip--show" : "") + '" aria-hidden="true">' + esc(label);
      if (m.shortcuts) tip += '<kbd class="' + c + '__kbd">' + esc(keys[tid]) + "</kbd>";
      tip += "</span>";
      return '<span class="' + c + '__item"><button ' + a.join(" ") + ">" + icon(t.icon, 18, t.flip ? c + "__flip" : "") + "</button>" + tip + "</span>";
    }

    function select(c, m, uid, first, noted) {
      var cur = m.in_code ? "code" : m.style;
      var a = ['class="' + c + '__select"'];
      if (m.readonly) {
        a.push('aria-disabled="true"');
        if (noted) a.push('aria-describedby="' + uid + '-why"');
      }
      a.push(first ? 'tabindex="0"' : 'tabindex="-1"');
      var opts = cur === "mixed" ? '<option value="" selected disabled hidden>' + esc(m.mixed_style) + "</option>" : "";
      m.styles.forEach(function (s) {
        opts += '<option value="' + s[0] + '"' + (s[0] === cur ? " selected" : "") + ">" + esc(s[1]) + "</option>";
      });
      return '<label class="' + c + '__style"><span class="' + c + '__sr">' + esc(m.style_label) + "</span>" +
        "<select " + a.join(" ") + ">" + opts + "</select>" + icon("chev", 14, c + "__caret") + "</label>";
    }

    // The More menu's copy of a tool: same state, same shortcut, same reason
    function twin(c, t, m, keys, uid, noted) {
      var tid = t.id, o = off(tid, m);
      var a = ['class="' + c + '__mi"', 'type="button"', 'role="menuitemcheckbox"', 'tabindex="-1"', 'aria-checked="' + pressed(tid, m) + '"'];
      if (m.shortcuts) a.push('aria-keyshortcuts="' + (m.mac ? t.mks : t.ks) + '"');
      if (o[0]) a.push('aria-disabled="true"');
      if (o[1] && noted) a.push('aria-describedby="' + uid + '-why"');
      a.push('data-sync="' + tid + '"');
      var inner = '<span class="' + c + '__tick" aria-hidden="true"></span><span class="' + c + '__mlabel">' + esc(m.names[tid]) + "</span>";
      if (m.shortcuts) inner += '<span class="' + c + '__mkbd" aria-hidden="true">' + esc(keys[tid]) + "</span>";
      return "<button " + a.join(" ") + ">" + inner + "</button>";
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "rte";
      var c = "rte-" + look.id;
      var tools = {};
      D.tools.forEach(function (t) { tools[t.id] = t; });
      var keys = m.mac ? m.mac_keys : m.keys;
      var ro = !!m.readonly, inCode = !!m.in_code;
      var note = ro ? m.why_ro : (inCode ? m.why_code : "");
      var noted = !!note;
      var linkOff = ro || inCode;
      var linkOpen = !!m.link_open && !linkOff;
      var mods = "";
      if (m.size) mods += " " + c + "--" + m.size;
      if (linkOpen) mods += " " + c + "--link";
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__frame" data-ug="toolbar">',
        '    <div class="' + c + '__bar" role="toolbar" aria-label="' + esc(m.label) + '">'];
      var shown = D.groups.filter(function (g) { return !g.part || m[g.part]; });
      var first = true;
      shown.forEach(function (g, i) {
        var p2 = !!(m.overflow && g.p2);
        if (i) out.push('      <span class="' + c + "__sep" + (p2 ? " " + c + "__sep--p2" : "") + '" role="separator" aria-orientation="vertical"></span>');
        if (g.select) {
          out.push("      " + select(c, m, uid, first, noted));
          first = false;
          return;
        }
        out.push('      <div class="' + c + "__group" + (p2 ? " " + c + "__group--p2" : "") + '" role="group" aria-label="' + esc(m.groups[g.id]) + '">');
        g.items.forEach(function (tid) {
          out.push("        " + tool(c, tools[tid], m, keys, uid, first, p2, noted, linkOpen));
          first = false;
        });
        out.push("      </div>");
      });
      var late = shown.filter(function (g) { return g.p2; });
      if (m.overflow && late.length) {
        var rows = [];
        late.forEach(function (g) {
          if (rows.length) rows.push('<div class="' + c + '__msep" role="separator"></div>');
          g.items.forEach(function (tid) { rows.push(twin(c, tools[tid], m, keys, uid, noted)); });
        });
        out.push('      <span class="' + c + "__item " + c + '__item--more"><button class="' + c + "__btn " + c + '__more" type="button" aria-haspopup="menu" aria-expanded="false" ' +
          'aria-controls="' + uid + '-more" aria-label="' + esc(m.more) + '" tabindex="-1">' + icon("more", 18, "") + "</button>" +
          '<span class="' + c + '__tip" aria-hidden="true">' + esc(m.more) + "</span>" +
          '<div class="' + c + '__menu" role="menu" id="' + uid + '-more" aria-label="' + esc(m.more) + '" data-ug="menu" hidden>' + rows.join("") + "</div></span>");
      }
      out.push("    </div>");
      out.push("  </div>");
      if (noted) out.push('  <p class="' + c + '__note" id="' + uid + '-why">' + icon(ro ? "lock" : "info", 14, "") + "<span>" + esc(note) + "</span></p>");
      if (!linkOff) {
        var linked = !!m.linked;
        var value = linked ? ' value="' + esc(m.link_value) + '"' : "";
        out.push('  <div class="' + c + '__link" id="' + uid + '-link" popover role="dialog" aria-label="' + esc(m.link_title) + '">');
        out.push('    <label class="' + c + '__field"><span class="' + c + '__flabel">' + esc(m.link_label) + "</span>" +
          '<input class="' + c + '__url" type="url" inputmode="url" autocomplete="off" spellcheck="false"' + value + " autofocus></label>");
        var acts = "";
        if (linked) acts += '<button class="' + c + '__act" type="button" data-cmd="unlink" popovertarget="' + uid + '-link" popovertargetaction="hide">' + esc(m.unlink) + "</button>";
        acts += '<button class="' + c + "__act " + c + '__act--go" type="button" data-cmd="link-apply" popovertarget="' + uid + '-link" popovertargetaction="hide">' + esc(m.apply) + "</button>";
        out.push('    <div class="' + c + '__acts">' + acts + "</div>");
        out.push("  </div>");
      }
      out.push("</div>");
      return out.join("\n");
    }

    // content, then the size and keys controls, then state, then the parts switched on
    function compose(content, state, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, state || {});
      parts = parts || [];
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }

    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).richtext = make;
})(this);
