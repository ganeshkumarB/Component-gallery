/* UI Gallery · the image cropper renderer, in the browser. A line-for-line port of render() and compose() in
   styles/_cropper_model.py: the Inspector calls it on every change. tools/check.py renders every state both ways and
   fails the build if they differ. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(v); }
  function words(s) { return String(s).trim().split(/\s+/); }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", String(size || 18)), "{p}", D.icons[name]);
    }

    /* the crop in the picture's own pixels, as the picture is turned: left, top, width, height */
    function pixels(m) {
      var n = words(m.natural), nw = parseInt(n[0], 10), nh = parseInt(n[1], 10), t;
      if (String(m.turn) === "90" || String(m.turn) === "270") { t = nw; nw = nh; nh = t; }
      var b = words(m.box).map(parseFloat), p = words(m.pan).map(parseFloat), z = parseFloat(m.zoom);
      return [Math.floor((50 + (b[0] - 50 - p[0]) / z) / 100 * nw + 0.5), Math.floor((50 + (b[1] - 50 - p[1]) / z) / 100 * nh + 0.5),
              Math.floor(b[2] / 100 * nw / z + 0.5), Math.floor(b[3] / 100 * nh / z + 0.5)];
    }

    function render(look, m0, uid) {
      uid = uid || "crop";
      var m = Object.assign({}, D.base, look.m || {}, m0);
      var c = "crop-" + look.id;
      var state = String(m.state || ""), ratio = String(m.ratio);
      var nat = words(m.natural), box = words(m.box), pan = words(m.pan);
      var px = pixels(m), x = px[0], y = px[1], w = px[2], h = px[3];
      var rname = ratio;
      m.ratios.forEach(function (r) { if (r[0] === ratio) rname = r[1]; });
      var fill = function (k) { return esc(sub(sub(sub(sub(sub(m[k], "{w}", String(w)), "{h}", String(h)), "{x}", String(x)), "{y}", String(y)), "{ratio}", rname)); };
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('role="group"');
      attrs.push(m.title_on ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + esc(m.title) + '"');
      if (state === "disabled") attrs.push('aria-disabled="true"');
      if (!m.nojs) attrs.push('data-ug="cropper"');
      attrs.push('data-natural="' + nat[0] + " " + nat[1] + '" data-box="' + box.join(" ") + '" data-zoom="' + m.zoom + '" data-pan="' + pan.join(" ") + '" data-turn="' + m.turn + '" data-ratio="' + esc(ratio) + '"');
      if (m.round) attrs.push('data-mask="round"');
      if (state === "dragging" || state === "loading" || state === "error") attrs.push('data-state="' + state + '"');
      attrs.push('style="--_nw: ' + nat[0] + "; --_nh: " + nat[1] + "; --_x: " + box[0] + "; --_y: " + box[1] + "; --_w: " + box[2] + "; --_h: " + box[3] + "; --_z: " + m.zoom + "; --_px: " + pan[0] + "; --_py: " + pan[1] + "; --_t: " + m.turn + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.title_on) out.push('  <p class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</p>");
      var gone = state === "loading" || state === "error";
      out.push('  <div class="' + c + '__stage"' + (state === "loading" ? ' aria-busy="true"' : "") + ">");
      out.push('    <div class="' + c + '__canvas"' + (gone ? " hidden" : "") + ">");
      out.push("      " + sub(sub(sub(D.pic, "{c}", c), "{alt}", esc(m.alt)), "{p}", D.scenes[m.scene]));
      out.push('      <div class="' + c + '__box" role="slider" aria-label="' + esc(m.box_label) + '" aria-roledescription="' + esc(m.box_role) + '" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + box[2] + '" ' +
               'aria-valuetext="' + fill("box_text") + '" data-text="' + esc(m.box_text) + '" aria-describedby="' + uid + '-hint"' + (state === "disabled" ? ' aria-disabled="true"' : "") + " hidden>");
      if (m.grid_on) out.push('        <span class="' + c + '__grid" aria-hidden="true"></span>');
      if (look.tag) out.push('        <span class="' + c + '__tag" aria-hidden="true">' + w + " × " + h + "</span>");
      out.push("        " + D.handles.concat(look.sides ? D.sides : []).map(function (d) { return '<span class="' + c + '__handle" data-handle="' + d + '" aria-hidden="true"></span>'; }).join(""));
      out.push("      </div>");
      out.push("    </div>");
      out.push('    <p class="' + c + '__wait"' + (state === "loading" ? "" : " hidden") + ">" + esc(m.wait) + "</p>");
      out.push('    <div class="' + c + '__fail"' + (state === "error" ? "" : " hidden") + ">" + icon("alert", c + "__warn") + '<p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
               '<button class="' + c + '__retry" type="button" aria-describedby="' + uid + '-error">' + esc(m.retry) + "</button></div>");
      out.push("  </div>");
      out.push('  <p class="' + c + '__hint" id="' + uid + '-hint" data-ready="' + esc(m.hint) + '">' + esc(m.hint_off) + "</p>");
      out.push('  <fieldset class="' + c + '__controls" aria-label="' + esc(m.group) + '" disabled>');
      if (m.ratios_on && m.ratio_ui === "select") {
        var opts = m.ratios.map(function (r) { return '<option value="' + esc(r[0]) + '"' + (r[0] === ratio ? " selected" : "") + ">" + esc(r[1]) + "</option>"; }).join("");
        out.push('    <label class="' + c + '__shape"><span class="' + c + '__shape-name">' + esc(m.ratio_label) + '</span><select class="' + c + '__select">' + opts + "</select></label>");
      } else if (m.ratios_on) {
        out.push('    <fieldset class="' + c + '__ratios"><legend class="' + c + '__legend">' + esc(m.ratio_label) + "</legend>");
        m.ratios.forEach(function (r) {
          var glyph = "";
          if (look.glyph) glyph = '<span class="' + c + '__glyph" aria-hidden="true" style="--_ga: ' + (r[0].indexOf(":") > -1 ? sub(r[0], ":", " / ") : "4 / 3") + '"></span>';
          out.push('      <label class="' + c + '__ratio"><input class="' + c + '__pick" type="radio" name="' + uid + '-ratio" value="' + esc(r[0]) + '"' + (r[0] === ratio ? " checked" : "") + ">" +
                   glyph + '<span class="' + c + '__ratio-name">' + esc(r[1]) + "</span></label>");
        });
        out.push("    </fieldset>");
      }
      if (m.zoom_on) {
        var z = parseFloat(m.zoom);
        var pct = sub(m.zoom_text, "{n}", String(Math.floor(z * 100 + 0.5)));
        out.push('    <label class="' + c + '__zoom"><span class="' + c + '__zoom-name">' + esc(m.zoom_label) + '</span><input class="' + c + '__range" type="range" min="1" max="3" step="0.1" value="' + m.zoom + '" ' +
                 'aria-valuetext="' + esc(pct) + '" data-text="' + esc(m.zoom_text) + '" style="--_p: ' + Math.floor((z - 1) / 2 * 100 + 0.5) + '%"></label>');
      }
      if (m.turn_on) {
        out.push('    <span class="' + c + '__turns"><button class="' + c + '__turn" type="button" data-rotate="-90" aria-label="' + esc(m.left) + '">' + icon("left") + "</button>" +
                 '<button class="' + c + '__turn" type="button" data-rotate="90" aria-label="' + esc(m.right) + '">' + icon("right") + "</button></span>");
      }
      if (m.fields_on) {
        out.push('    <fieldset class="' + c + '__fields"><legend class="' + c + '__legend">' + esc(m.fields_label) + "</legend>");
        m.fields.forEach(function (f, i) {
          out.push('      <label class="' + c + '__field"><span class="' + c + '__field-name">' + esc(f[1]) + '</span><input class="' + c + '__num" type="number" min="0" max="100" step="1" value="' + box[i] + '" data-field="' + f[0] + '"></label>');
        });
        out.push("    </fieldset>");
      }
      if (m.size_on) out.push('    <span class="' + c + '__size" data-text="' + esc(m.size_text) + '">' + fill("size_text") + "</span>");
      out.push('    <span class="' + c + '__acts"><button class="' + c + '__reset" type="button">' + esc(m.reset) + "</button>" +
               '<button class="' + c + '__apply" type="button" data-done="' + esc(m.applied) + '">' + esc(m.apply) + "</button></span>");
      out.push("  </fieldset>");
      out.push('  <p class="' + c + '__status" role="status" data-text="' + esc(m.say) + '" data-free="' + esc(m.ratios[0][1]) + '" data-reset="' + esc(m.say_reset) + '" data-applied="' + esc(m.say_applied) + '"></p>');
      out.push("</div>");
      return out.join("\n");
    }

    function compose(content, state, parts, controls) {
      var m = {};
      [content || {}, controls || {}, state || {}].forEach(function (x) { Object.assign(m, x); });
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }

    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).cropper = make;
})(this);
