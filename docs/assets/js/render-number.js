/* UI Gallery · render-number.js · the Number input anatomy, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_number_model.py; the data (base, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, control, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "seats";
      var c = "num-" + look.id;
      var place = m.placement || "split", size = m.size || "m";
      var mods = (place !== "none" ? " " + c + "--" + place : "") + (size !== "m" ? " " + c + "--" + size : "");
      var rootAttrs = ['class="' + c + mods + '"', 'data-ug="number"'];
      if (m.dir) rootAttrs.push('dir="' + m.dir + '"');
      if (m.lang) rootAttrs.push('lang="' + m.lang + '"');
      var opt = m.optional ? ' <span class="' + c + '__opt">(optional)</span>' : "";
      var label = '<label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + opt + "</label>";
      var msg = m.error || m.hint;
      var now = m.now, lo = m.min, hi = m.max;
      var ok = now !== "";
      var atMin = ok && lo !== "" && parseFloat(now) <= parseFloat(lo);
      var atMax = ok && hi !== "" && parseFloat(now) >= parseFloat(hi);
      var pre = m.prefix, suf = m.suffix, val = m.value;
      var a = ['class="' + c + '__field"', 'id="' + uid + '"', 'type="text"', 'inputmode="' + m.inputmode + '"', 'role="spinbutton"'];
      if (val) a.push('value="' + esc(val) + '"');
      if (ok) a.push('aria-valuenow="' + now + '"');
      if (lo !== "") a.push('aria-valuemin="' + lo + '"');
      if (hi !== "") a.push('aria-valuemax="' + hi + '"');
      if (ok && val && (pre || suf)) a.push('aria-valuetext="' + esc(pre + val + (suf ? " " + suf : "")) + '"');
      ["required", "disabled", "readonly"].forEach(function (k) { if (m[k]) a.push(k); });
      if (m.error || m.invalid) a.push('aria-invalid="true"');
      if (msg) a.push('aria-describedby="' + uid + '-msg"');
      a.push('autocomplete="off"', 'spellcheck="false"', 'data-step="' + m.step + '"');

      function step(kind, off) {
        return '<button class="' + c + "__step " + c + "__step--" + kind + '" type="button" tabindex="-1" aria-label="' + esc(m[kind]) + '"' +
          (off ? " disabled" : "") + ">" + icon(kind === "down" ? "minus" : "plus") + "</button>";
      }
      var steps = place !== "none" && !m.readonly;
      var down = step("down", m.disabled || atMin);
      var up = step("up", m.disabled || atMax);
      var out = ["<div " + rootAttrs.join(" ") + ">", "  " + label, '  <div class="' + c + '__control">'];
      if (steps && place === "split") out.push("    " + down);
      out.push('    <div class="' + c + '__box">');
      if (pre) out.push('      <span class="' + c + '__affix">' + esc(pre) + "</span>");
      out.push("      <input " + a.join(" ") + ">");
      if (suf) out.push('      <span class="' + c + '__affix">' + esc(suf) + "</span>");
      out.push("    </div>");
      if (steps) {
        if (place === "end") out.push("    " + down, "    " + up);
        else out.push("    " + up);
      }
      out.push("  </div>");
      if (msg) {
        var hint = m.error ? ' data-hint="' + esc(m.hint || "") + '"' : "";
        out.push('  <p class="' + c + '__msg" id="' + uid + '-msg"' + hint + ">" + icon("alert") + esc(msg) + "</p>");
      }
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
  else (root.UGRender = root.UGRender || {}).number = make;
})(this);
