/* UI Gallery · coachmark.js · coachmarks and short product tours. MIT, no dependencies. Optional: without it a tip is
   a non-modal <dialog open> whose Skip tour, Done and Got it are submit buttons of a method="dialog" form, so they
   close it. Works by event delegation on any [data-ug="coachmark"] root, so tours added later need no setup.
   No page-wide keys: Esc acts only while focus is inside a tip.
   - Each <section data-coach-target="selector"> in the tip is a step; its target is looked up inside the root (wrap the
     region the tour covers, so the ring's CSS reaches it too). A step whose target is missing is skipped, and the
     counters ("{n} of {total}" from data-coach-count) and dots count only the steps left.
   - Next and Back (data-coach="next" / "back") move a step: data-coach-on moves to the new target (CSS draws the ring),
     the target scrolls into view if it isn't (instantly under reduced motion), the arrow follows, and focus goes to the
     step's heading, which names the dialog, so each step is read once.
   - A button with data-coach="open" (a beacon, Start tour) opens the tip at the first step, or closes it if it's open,
     and gets focus back when the tip closes (Done, Skip tour, Got it, Esc).
   - data-coach-float on the root floats the tip beside its target: CSS anchor positioning where supported, measured
     here elsewhere.
   - "Don't show tips again": only when that box is ticked as the tip closes, and the root has data-coach-id, is the id
     kept in localStorage; that tour then stays closed on later visits. */
(function () {
  var KEY = "coachmark-off:", anchors = !!(window.CSS && CSS.supports && CSS.supports("position-area: block-end"));
  function rootOf(el) { return el && el.closest ? el.closest('[data-ug="coachmark"]') : null; }
  function tipOf(r) { return r && r.querySelector("dialog"); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function find(r, sel) { try { return r.querySelector(sel); } catch (e) { return null; } }   // inside the root, as the ring's CSS is
  function steps(r) { var t = tipOf(r); return t ? Array.prototype.slice.call(t.querySelectorAll("[data-coach-target]")) : []; }
  function live(r) { return steps(r).filter(function (s) { return find(r, s.getAttribute("data-coach-target")); }); }
  function now(r) { var L = live(r); return L.indexOf(L.filter(function (s) { return !s.hidden; })[0]); }
  function calm() { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); }
  function store(fn) { try { return fn(window.localStorage); } catch (e) { return null; } }
  function off(r) { each(r.querySelectorAll("[data-coach-on]"), function (x) { x.removeAttribute("data-coach-on"); }); }

  function place(r, tip, t) {   // only where CSS can't: the floating tip without anchor positioning, and the arrow's fallback
    if (!t || !tip.open) return;
    var a = t.getBoundingClientRect(), rtl = getComputedStyle(r).direction === "rtl", arrow = tip.querySelector('[class*="__arrow"]');
    if (r.hasAttribute("data-coach-float") && !anchors) {
      var o = (tip.offsetParent || r).getBoundingClientRect();
      tip.style.setProperty("--_ty", Math.round(a.bottom - o.top) + "px");
      tip.style.setProperty("--_tx", Math.max(0, Math.round(rtl ? o.right - a.right : a.left - o.left)) + "px");
    }
    if (arrow && arrow.offsetParent) {
      var b = arrow.offsetParent.getBoundingClientRect();
      tip.style.setProperty("--_ax", Math.round(rtl ? b.right - (a.left + a.width / 2) : a.left + a.width / 2 - b.left) + "px");
    }
  }

  function go(r, i, quiet) {
    var tip = tipOf(r), L = live(r), n = L.length, fmt = r.getAttribute("data-coach-count") || "{n} of {total}";
    if (!tip) return;
    if (!n) { if (tip.open) tip.close("missing"); return; }
    i = Math.max(0, Math.min(i, n - 1));
    var s = L[i], t = find(r, s.getAttribute("data-coach-target")), h = s.querySelector("h1, h2, h3, h4, h5, h6"), last = i === n - 1;
    each(steps(r), function (x) { x.hidden = x !== s; });
    L.forEach(function (x, k) { var c = x.querySelector('[class*="__count"]'); if (c) c.textContent = fmt.split("{n}").join(k + 1).split("{total}").join(n); });
    off(r); t.setAttribute("data-coach-on", "");
    if (h && h.id) tip.setAttribute("aria-labelledby", h.id);
    each(tip.querySelectorAll('[data-coach="back"]'), function (b) { b.hidden = i === 0; });
    each(tip.querySelectorAll('[data-coach="next"]'), function (b) { b.hidden = last; });
    each(tip.querySelectorAll('button[type="submit"][value="done"]'), function (b) { b.hidden = !last; });
    each(tip.querySelectorAll('button[type="submit"][value="skip"]'), function (b) { b.hidden = last; });
    each(tip.querySelectorAll('[class*="__dots"] > *'), function (d, k) { d.hidden = k >= n; d.toggleAttribute("data-on", k === i); });
    if (quiet) { place(r, tip, t); return; }
    t.scrollIntoView({ block: "nearest", inline: "nearest", behavior: calm() ? "instant" : "smooth" });
    place(r, tip, t);
    if (!calm()) setTimeout(function () { place(r, tip, t); }, 400);   // once a smooth scroll has settled
    if (h) h.focus({ preventScroll: true });
  }

  function open(r, b) {
    var tip = tipOf(r);
    if (!tip) return;
    r.ugOpener = b;
    each(r.querySelectorAll('[data-coach="open"]'), function (x) { x.setAttribute("aria-expanded", "true"); });
    tip.hidden = false;
    if (!tip.open) { try { tip.show(); } catch (e) { tip.setAttribute("open", ""); } }
    go(r, 0);
  }

  function closed(r) {   // the tip has closed: by its form (Skip tour, Done, Got it), by Esc or by a beacon
    var tip = tipOf(r), box = tip.querySelector('input[type="checkbox"]'), id = r.getAttribute("data-coach-id");
    var t = r.querySelector("[data-coach-on]"), back = r.ugOpener || (t && t.tabIndex >= 0 ? t : null), was = tip.contains(document.activeElement);
    tip.hidden = true; off(r); r.ugOpener = null;
    each(r.querySelectorAll('[data-coach="open"]'), function (x) { x.setAttribute("aria-expanded", "false"); });
    if (box && box.checked && id) {
      store(function (s) { s.setItem(KEY + id, "1"); });
      each(r.querySelectorAll('[data-coach="open"]'), function (x) { x.hidden = true; });
    }
    if (back && document.contains(back) && !back.hidden && (was || document.activeElement === document.body)) back.focus();
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-coach]") : null, r = rootOf(b), tip = tipOf(r);
    if (!b || !tip) return;
    var a = b.getAttribute("data-coach");
    if (a === "open") { if (tip.open && !tip.hidden) tip.close("toggle"); else open(r, b); }
    else if (a === "next") go(r, now(r) + 1);
    else if (a === "back") go(r, now(r) - 1);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || e.defaultPrevented) return;
    var tip = tipOf(rootOf(e.target));
    if (!tip || !tip.open || !tip.contains(e.target)) return;
    e.preventDefault();
    tip.close("esc");
  });
  document.addEventListener("close", function (e) {   // close doesn't bubble: listen while it's captured
    var r = rootOf(e.target);
    if (r && tipOf(r) === e.target) closed(r);
  }, true);

  function init() {
    each(document.querySelectorAll('[data-ug="coachmark"]'), function (r) {
      var tip = tipOf(r), id = r.getAttribute("data-coach-id");
      if (!tip) return;
      if (id && store(function (s) { return s.getItem(KEY + id); }) === "1") {
        tip.hidden = true; tip.removeAttribute("open"); off(r);
        each(r.querySelectorAll('[data-coach="open"]'), function (x) { x.hidden = true; });
      } else if (tip.open && !tip.hidden) go(r, Math.max(0, now(r)), true);
    });
  }
  window.UGCoachmark = { init: init, open: function (root) { open(root, document.activeElement); } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
