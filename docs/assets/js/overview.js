/* UI Gallery · overview: group filter (kept in the URL hash) and fitting each tile's specimen into its frame. No dependencies. */
(function () {
  "use strict";
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var tiles = $$(".ov"), chips = $$(".chip[data-group]"), shown = document.querySelector("[data-ov-shown]");

  /* fit: shrink a specimen until it fits its frame; past a floor it is cropped from the top instead */
  var MIN = 0.42;
  function fit(t) {
    var cv = t.querySelector(".ov__canvas"), sp = t.querySelector(".ov__spec");
    if (!cv || !sp || t.hidden) return;
    sp.style.setProperty("--fit", "1"); sp.classList.remove("is-cropped");
    var cs = getComputedStyle(cv), w = cv.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight),
        h = cv.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom),
        r = sp.getBoundingClientRect(), z = Math.min(1, w / r.width, h / r.height);
    if (z < MIN) { z = Math.min(1, Math.max(MIN, w / r.width)); sp.classList.toggle("is-cropped", r.height * z > h); }
    sp.style.setProperty("--fit", String(Math.floor(z * 100) / 100));
  }
  function fitAll() { tiles.forEach(fit); }

  function apply(group) {
    var n = 0;
    tiles.forEach(function (t) { var ok = !group || t.dataset.group === group; t.hidden = !ok; if (ok) n++; });
    chips.forEach(function (c) { c.setAttribute("aria-pressed", String((c.dataset.group || "") === group)); });
    $$(".rail [data-rail]").forEach(function (a) { if (a.dataset.rail === group) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    if (shown) shown.textContent = n;
    var on = chips.filter(function (c) { return (c.dataset.group || "") === group; })[0];
    if (on && on.scrollIntoView) on.scrollIntoView({ block: "nearest", inline: "nearest" });  /* the chip row scrolls on narrow screens */
    fitAll();
  }
  function fromHash() {
    var g = decodeURIComponent(location.hash.slice(1)).toLowerCase();
    return chips.some(function (c) { return c.dataset.group === g; }) ? g : "";
  }
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var g = c.dataset.group || "";
      history.replaceState(null, "", g ? "#" + g : location.pathname + location.search);
      apply(g);
    });
  });
  window.addEventListener("hashchange", function () { apply(fromHash()); });

  var g0 = fromHash();
  if (g0) apply(g0);
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(fitAll);
  var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(fitAll, 120); });
  fitAll();
})();
