/* UI Gallery · render-rating.js · the rating, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_rating_model.py; the data (base, shapes, parts)
   comes from that file through the page. tools/check.py runs both over every look, kind, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function shapeOf(look) {
      for (var i = 0; i < D.looks.length; i++) if (D.looks[i].id === look.id) return look.shape || D.looks[i].shape;
      return look.shape;
    }
    function rep(s, n) { var o = ""; for (var i = 0; i < n; i++) o += s; return o; }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "rating";
      var c = "rate-" + look.id;
      var star = '<svg class="' + c + '__star" aria-hidden="true" width="24" height="24" viewBox="0 0 24 24">' + D.shapes[shapeOf(look)] + "</svg>";
      var mods = "";
      if (m.display) mods += " " + c + "--display";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out;
      if (m.display) {
        var v = String(m.value);
        out = ["<div " + attrs.join(" ") + ">",
               '  <span class="' + c + '__meter" role="img" aria-label="' + esc(m.rated.replace("{v}", v)) + '">',
               '    <span class="' + c + '__track">' + rep(star, 5) + "</span>",
               '    <span class="' + c + '__fill" style="--_v: ' + v + '">' + rep(star, 5) + "</span>",
               "  </span>"];
        if (m.value_on) out.push('  <span class="' + c + '__value" aria-hidden="true">' + esc(v) + "</span>");
        if (m.count_on) out.push('  <span class="' + c + '__count">' + esc(m.count_text) + "</span>");
        out.push("</div>");
        return out.join("\n");
      }
      var hint = m.error || m.hint_on;
      if (m.disabled) attrs.push("disabled");
      if (hint) attrs.push('aria-describedby="' + uid + '-hint"');
      var checked = String(m.checked || "");
      out = ["<fieldset " + attrs.join(" ") + ">", '  <legend class="' + c + '__legend">' + esc(m.legend) + "</legend>",
             '  <div class="' + c + '__row">', '    <div class="' + c + '__stars">'];
      for (var n = 1; n <= 5; n++) {
        var a = ['class="' + c + '__input"', 'type="radio"', 'name="' + uid + '"', 'value="' + n + '"'];
        if (String(n) === checked) a.push("checked");
        if (m.error) a.push("required");
        out.push('      <label class="' + c + '__option"><input ' + a.join(" ") + ">" + star + '<span class="' + c + '__text">' + esc(m.of.split("{n}").join(String(n))) + "</span></label>");
      }
      out.push("    </div>");
      if (m.words_on) out.push('    <span class="' + c + '__words" aria-hidden="true">' + m.words.map(function (w) { return '<span class="' + c + '__word">' + esc(w) + "</span>"; }).join("") + "</span>");
      if (m.none_on) {
        var b = ['class="' + c + '__input"', 'type="radio"', 'name="' + uid + '"', 'value="0"'];
        if (checked === "0") b.push("checked");
        out.push('    <label class="' + c + '__none"><input ' + b.join(" ") + '><span class="' + c + '__nonetext">' + esc(m.none_label) + "</span></label>");
      }
      out.push("  </div>");
      if (hint) out.push('  <p class="' + c + "__hint" + (m.error ? " " + c + "__hint--error" : "") + '" id="' + uid + '-hint">' + esc(m.error ? m.error_text : m.hint_text) + "</p>");
      out.push("</fieldset>");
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
  else (root.UGRender = root.UGRender || {}).rating = make;
})(this);
