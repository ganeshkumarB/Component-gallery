/* UI Gallery · slider.js · keeps a slider's fill, its visible value, aria-valuetext and its number fields in step.
   MIT, no dependencies. Works by event delegation on [data-ug="slider"], so sliders added later need no setup.
   - data-format ("€{v}") and data-sep (",") say how a value is written; the visible value and aria-valuetext use it.
   - --_a and --_b on the slider (0 to 100) draw the fill; a range's two thumbs never cross, and the one moved
     last stays on top so it can be grabbed again.
   - A number field sets its thumb when it changes, clamped to the slider's min and max. */
(function () {
  function fmt(root, v) {
    var s = String(v), sep = root.getAttribute("data-sep") || "", f = root.getAttribute("data-format") || "{v}";
    if (sep) {   /* group the whole digits only: the sign and any decimals stay outside (-123, 1,234.5) */
      var m = /^(-?)(\d+)(.*)$/.exec(s);
      if (m && m[2].length > 3) {
        var w = m[2], out = "";
        while (w.length > 3) { out = sep + w.slice(-3) + out; w = w.slice(0, -3); }
        s = m[1] + w + out + m[3];
      }
    }
    return f.split("{v}").join(s);
  }
  function pct(i) { return Math.floor((+i.value - +i.min) * 100 / (+i.max - +i.min)); }
  function sync(root, src) {
    var ins = root.querySelectorAll('input[type="range"]'), nums = root.querySelectorAll('input[type="number"]');
    if (!ins.length) return;
    var rng = ins.length === 2;
    if (rng && +ins[0].value > +ins[1].value) {
      if (src === ins[0] || src === nums[0]) ins[0].value = ins[1].value; else ins[1].value = ins[0].value;
    }
    Array.prototype.forEach.call(ins, function (i, k) {
      i.setAttribute("aria-valuetext", fmt(root, i.value));
      if (nums[k] && nums[k] !== document.activeElement) nums[k].value = i.value;
      if (rng && src && src.type === "range") i.style.zIndex = i === src ? "1" : "";
    });
    root.style.setProperty("--_a", rng ? pct(ins[0]) : 0);
    root.style.setProperty("--_b", pct(ins[ins.length - 1]));
    var out = root.querySelector('[class$="__value"]');
    if (out) out.textContent = rng ? fmt(root, ins[0].value) + " – " + fmt(root, ins[1].value) : fmt(root, ins[0].value);
  }
  function host(t) { return t && t.closest ? t.closest('[data-ug="slider"]') : null; }
  document.addEventListener("input", function (e) {
    var root = host(e.target);
    if (root && e.target.type === "range") sync(root, e.target);
  });
  document.addEventListener("change", function (e) {
    var t = e.target, root = host(t);
    if (!root || t.type !== "number") return;
    var k = Array.prototype.indexOf.call(root.querySelectorAll('input[type="number"]'), t);
    var r = root.querySelectorAll('input[type="range"]')[k];
    if (!r) return;
    var v = parseFloat(t.value);
    if (!isNaN(v)) r.value = Math.min(Math.max(v, +r.min), +r.max);
    sync(root, t);
    t.value = r.value;
  });
})();
