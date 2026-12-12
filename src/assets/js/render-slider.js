/* UI Gallery · render-slider.js · the slider, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_slider_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function num(m, v) {
      var s = String(v);
      if (m.sep && s.length > 3) {
        var out = "";
        while (s.length > 3) { out = m.sep + s.slice(-3) + out; s = s.slice(0, -3); }
        s = s + out;
      }
      return m.format.split("{v}").join(s);
    }
    function pct(m, v) { return Math.floor((v - m.min) * 100 / (m.max - m.min)); }

    function render(look, m0, uid) {
      uid = uid || "price";
      var m = Object.assign({}, D.base, m0);
      var c = "slider-" + look.id;
      var rng = m.mode === "range";
      var lo = m.min, hi = m.max;
      var a = rng ? m.low : lo, b = rng ? m.high : m.value;
      var err = !!m.error_on, off = !!m.disabled;
      var mods = (rng ? " " + c + "--range" : "") + (m.ticks_on ? " " + c + "--ticks" : "");
      var attrs = ['class="' + c + mods + '"', 'data-ug="slider"', 'data-format="' + esc(m.format) + '"', 'data-sep="' + esc(m.sep || "") + '"',
        'style="--_a: ' + (rng ? pct(m, a) : 0) + "; --_b: " + pct(m, b) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (rng) attrs.push('role="group" aria-labelledby="' + uid + '-label"');
      var desc = err ? uid + "-msg" : uid + "-hint";
      var head = rng ? '<span class="' + c + '__label" id="' + uid + '-label">' + esc(m.label) + "</span>"
        : '<label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + "</label>";
      if (m.value_on) {
        var val = rng ? num(m, a) + " – " + num(m, b) : num(m, b);
        head += '<span class="' + c + '__value" aria-hidden="true">' + esc(val) + "</span>";
      }
      var flags = (err ? ' aria-invalid="true"' : "") + (off ? " disabled" : "");
      function rinput(v, name) {
        return '<input class="' + c + '__input" type="range" ' + name + ' min="' + lo + '" max="' + hi + '" step="' + m.step + '" value="' + v + '" ' +
          'aria-valuetext="' + esc(num(m, v)) + '" aria-describedby="' + desc + '"' + flags + ">";
      }
      var inputs = rng ? rinput(a, 'aria-label="' + esc(m.min_label) + '"') + rinput(b, 'aria-label="' + esc(m.max_label) + '"') : rinput(b, 'id="' + uid + '"');
      var ticks = "";
      if (m.ticks_on) ticks = '<span class="' + c + '__ticks" aria-hidden="true">' + new Array(Math.floor((hi - lo) / m.tick) + 2).join("<i></i>") + "</span>";
      var row = '<div class="' + c + '__control">' + ticks + inputs + "</div>";
      if (m.number_on) {
        var nfield = function (v, name) {
          return '<input class="' + c + '__num" type="number" inputmode="numeric" min="' + lo + '" max="' + hi + '" step="' + m.step + '" value="' + v + '" ' +
            'aria-label="' + esc(name + m.num_suffix) + '"' + flags + ">";
        };
        row += '<span class="' + c + '__nums">' + (rng ? nfield(a, m.min_label) + nfield(b, m.max_label) : nfield(b, m.label)) + "</span>";
      }
      var out = '<div class="' + c + '__head">' + head + '</div><div class="' + c + '__row">' + row + "</div>";
      if (m.scale_on) out += '<div class="' + c + '__scale"><span>' + esc(num(m, lo)) + "</span><span>" + esc(num(m, hi)) + "</span></div>";
      if (err) out += '<p class="' + c + '__msg" id="' + uid + '-msg">' + D.svg.replace("{cls}", c + "__icon").replace(/\{s\}/g, "16").replace("{p}", D.icons.alert) + "<span>" + esc(m.error) + "</span></p>";
      else out += '<p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.hint) + "</p>";
      return "<div " + attrs.join(" ") + ">" + out + "</div>";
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
  else (root.UGRender = root.UGRender || {}).slider = make;
})(this);
