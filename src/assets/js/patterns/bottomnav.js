/* UI Gallery · bottomnav.js · hides a bottom navigation bar while scrolling down. MIT, no dependencies.
   Optional: the bar works without it. Mark the <nav> with data-ug="bottomnav" and its --autohide class; this adds
   and removes its --hidden class (the first class of the nav + "--hidden"), which slides it below the screen.
   - Scrolling down hides it; any scroll up, reaching the top, or focus entering the bar brings it back.
   - Only a bar that is docked to the bottom of the viewport hides, so a bar shown inside a page (like this gallery)
     stays put.
   - Scrolls of the page or of a large region (an app shell's main) count; small scrolling lists and tables don't.
   - With prefers-reduced-motion it never hides.
   Works by event delegation, so bars drawn later need no setup. */
(function () {
  var reduce = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  var lastY = new WeakMap(), travel = new WeakMap(), queued = null;
  function bars() { return Array.prototype.slice.call(document.querySelectorAll('[data-ug="bottomnav"]')); }
  function cls(nav) { return nav.classList[0] + "--hidden"; }
  function show(nav) { nav.classList.remove(cls(nav)); }
  function docked(nav) {
    var r = nav.getBoundingClientRect();
    return Math.abs(r.bottom - window.innerHeight) < 2;
  }
  function hide(nav) {
    if (nav.classList.contains(cls(nav))) return;
    if (reduce.matches || nav.contains(document.activeElement) || !docked(nav)) return;
    nav.classList.add(cls(nav));
  }
  function update(target) {
    var page = target === document || target === document.documentElement || target === document.body;
    var el = page ? (document.scrollingElement || document.documentElement) : target;
    if (!page && el.clientHeight < window.innerHeight / 2) return;  /* a small scrolling list, not the page */
    var y = el.scrollTop, prev = lastY.has(el) ? lastY.get(el) : y, dy = y - prev;
    lastY.set(el, y);
    /* count travel in one direction, so a jittery thumb doesn't flicker the bar */
    var t = travel.get(el) || 0;
    t = (dy > 0) === (t > 0) ? t + dy : dy;
    travel.set(el, t);
    bars().forEach(function (nav) {
      if (y < 56 || t < -24) show(nav);
      else if (t > 24) hide(nav);
    });
  }
  document.addEventListener("scroll", function (e) {
    var target = e.target;
    if (queued) return;
    queued = window.requestAnimationFrame(function () { queued = null; update(target); });
  }, { capture: true, passive: true });
  document.addEventListener("focusin", function (e) {
    var nav = e.target.closest && e.target.closest('[data-ug="bottomnav"]');
    if (nav) show(nav);
  });
  var showAll = function () { if (reduce.matches) bars().forEach(show); };
  if (reduce.addEventListener) reduce.addEventListener("change", showAll);
})();
