/* UI Gallery · render-colorpicker.js · colour pickers, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_colorpicker_model.py; the data (base, colour info, contrast,
   icons, parts, looks) comes from that file through the page, so this file does no colour maths. tools/check.py runs
   both over every look, state, content case, edge case, part and control combination and fails the build if one
   character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function value(I, a, fmt) {
      if (fmt === "rgb") return "rgb(" + I.rgb + (a < 100 ? " / " + a + "%" : "") + ")";
      if (fmt === "hsl") return "hsl(" + I.hsl + (a < 100 ? " / " + a + "%" : "") + ")";
      return I.hex + (a < 100 ? D.hexa[String(a)] : "");
    }
    function chips(c, m, uid, key, items, col, a) {
      var stop = 0;
      for (var j = 0; j < items.length; j++) if (items[j][0] === col && a === 100) { stop = j; break; }
      var out = ['    <div class="' + c + '__set" data-set="' + key + '" role="group" aria-labelledby="' + uid + "-" + key + '">',
                 '      <p class="' + c + '__h" id="' + uid + "-" + key + '">' + esc(m[key + "_label"]) + "</p>",
                 '      <div class="' + c + '__chips">'];
      items.forEach(function (p, i) {
        var I = D.info[p[0]];
        var on = p[0] === col && a === 100 ? "true" : "false";
        out.push('        <button class="' + c + '__chip" type="button" data-color="#' + p[0] + '" aria-label="' + esc(p[1]) + ", " + I.hex + '" aria-pressed="' + on + '" ' +
                 'tabindex="' + (i === stop ? 0 : -1) + '" style="--_c: #' + p[0] + "; --_on: " + I.on + '"></button>');
      });
      out.push("      </div>", "    </div>");
      return out;
    }
    function panel(c, m, uid, I, col, a, fmt, opened) {
      var area = sub(sub(m.area_text, "{s}", I.s), "{v}", I.v);
      var hue = sub(sub(m.hue_text, "{h}", I.h), "{name}", m.names[I.hue]);
      var out = ['  <div class="' + c + '__pop" role="dialog" id="' + uid + '-pop" aria-labelledby="' + uid + '-label"' + (opened ? "" : " hidden") + ">",
                 '    <div class="' + c + '__area" role="slider" tabindex="0" aria-label="' + esc(m.area_label) + '" aria-roledescription="' + esc(m.area_role) + '" ' +
                 'aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + I.s + '" aria-valuetext="' + esc(area) + '" data-text="' + esc(m.area_text) + '"><span class="' + c + '__thumb"></span></div>',
                 '    <label class="' + c + '__range"><span>' + esc(m.hue_label) + '</span><input class="' + c + '__hue" type="range" min="0" max="360" value="' + I.h + '" ' +
                 'aria-valuetext="' + esc(hue) + '" data-text="' + esc(m.hue_text) + '"></label>'];
      if (m.show_alpha) {
        out.push('    <label class="' + c + '__range"><span>' + esc(m.alpha_label) + '</span><input class="' + c + '__alpha" type="range" min="0" max="100" value="' + a + '" ' +
                 'aria-valuetext="' + esc(sub(m.alpha_text, "{a}", a)) + '" data-text="' + esc(m.alpha_text) + '"></label>');
      }
      var opts = m.formats.map(function (f) {
        return '<button class="' + c + '__opt" type="button" data-format="' + f[0] + '" aria-pressed="' + (f[0] === fmt ? "true" : "false") + '">' + esc(f[1]) + "</button>";
      }).join("");
      out.push('    <div class="' + c + '__row">');
      out.push('      <div class="' + c + '__formats" role="group" aria-label="' + esc(m.format_label) + '">' + opts + "</div>");
      if (m.show_dropper) out.push('      <button class="' + c + '__drop" type="button" aria-label="' + esc(m.dropper_label) + '" hidden>' + D.icons.drop + "</button>");
      out.push("    </div>");
      if (m.show_presets) out = out.concat(chips(c, m, uid, "presets", m.preset_list, col, a));
      if (m.show_recent) out = out.concat(chips(c, m, uid, "recent", m.recent_list, col, a));
      if (m.show_contrast) {
        var k = col ? D.contrast[col + "/" + a] : { w: "", wg: 3, b: "", bg: 3 };
        var line = function (key, r, g) { return col ? sub(sub(m[key], "{r}", sub(r, ".", m.dec)), "{g}", m.grades[g]) : ""; };
        out.push('    <p class="' + c + '__contrast" data-grades="' + esc(m.grades.join("|")) + '"' + (col ? "" : " hidden") + ">" +
                 '<span class="' + c + '__ratio"><span class="' + c + '__aa" aria-hidden="true">Aa</span><span data-text="' + esc(m.on_white) + '">' + esc(line("on_white", k.w, k.wg)) + "</span></span>" +
                 '<span class="' + c + "__ratio " + c + '__ratio--dark"><span class="' + c + '__aa" aria-hidden="true">Aa</span><span data-text="' + esc(m.on_black) + '">' + esc(line("on_black", k.b, k.bg)) + "</span></span></p>");
      }
      out.push("  </div>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "brand";
      var c = "color-" + look.id;
      var ro = !!m.readonly, off = !!m.disabled;
      var opened = !!m.open && !ro && !off;
      var col = m.color || "";
      var I = col ? D.info[col] : D.none;
      var a = m.show_alpha ? m.alpha : 100;
      var fmt = m.fmt || "hex";
      var text = m.text != null ? m.text : (col ? value(I, a, fmt) : "");
      var err = m.error || "";
      var msg = err || m.hint || "";
      var mods = (col ? "" : " " + c + "--empty") + (m.sheet ? " " + c + "--sheet" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="colorpicker"');
      attrs.push('data-names="' + esc(m.names.join("|")) + '"');
      var style = "--_hue: " + I.h + "; --_x: " + I.s + "%; --_y: " + (100 - I.v) + "%";
      if (col) style += "; --_o: #" + col + "; --_c: " + (a < 100 ? "rgb(" + I.css + " / " + a + "%)" : "#" + col);
      attrs.push('style="' + style + '"');
      var out = ["<div " + attrs.join(" ") + ">",
                 '  <label class="' + c + '__label" id="' + uid + '-label" for="' + uid + '">' + esc(m.label) + "</label>",
                 '  <div class="' + c + '__control">'];
      var dis = off ? " disabled" : "";
      if (ro) out.push('    <span class="' + c + '__swatch"></span>');
      else {
        var val = col ? ' value="#' + col + '"' : "";
        out.push('    <input class="' + c + '__native" type="color"' + val + ' aria-label="' + esc(m.choose) + '"' + dis + ">");
        out.push('    <button class="' + c + '__trigger" type="button" aria-label="' + esc(m.choose) + '" aria-haspopup="dialog" ' +
                 'aria-expanded="' + (opened ? "true" : "false") + '" aria-controls="' + uid + '-pop"' + dis + '><span class="' + c + '__swatch"></span></button>');
      }
      var f = ['class="' + c + '__field"', 'id="' + uid + '"', 'type="text"', 'dir="ltr"'];
      if (text) f.push('value="' + esc(text) + '"');
      f.push('placeholder="' + esc(m.placeholders[fmt]) + '"', 'spellcheck="false"', 'autocomplete="off"', 'autocapitalize="off"',
             'aria-describedby="' + uid + '-msg"', 'data-invalid="' + esc(m.invalid) + '"');
      if (err) f.push('aria-invalid="true"');
      if (off) f.push("disabled");
      if (ro) f.push("readonly");
      out.push("    <input " + f.join(" ") + ">");
      out.push("  </div>");
      out.push('  <p class="' + c + '__msg" id="' + uid + '-msg">' + (err ? D.icons.alert : "") + esc(msg) + "</p>");
      if (!ro) out = out.concat(panel(c, m, uid, I, col, a, fmt, opened));
      out.push('  <p class="' + c + '__live" role="status" data-text="' + esc(m.live_text) + '"></p>');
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
  else (root.UGRender = root.UGRender || {}).colorpicker = make;
})(this);
