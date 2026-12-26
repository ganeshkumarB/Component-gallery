/* Flow: which screen is open, what is loading and what went wrong. Plain DOM, no library.
   Nothing leaves this page: Flow.send() stands in for your server. Put your own request there. */
var Flow = (function () {
  "use strict";
  var d = document, calm = matchMedia("(prefers-reduced-motion: reduce)"), noop = function () {};
  var F = { fail: 0, offline: false, delay: 600 }, opt = {}, mine = false, runs = 0, last = null, still = false;
  var $ = F.$ = function (s, r) { return (r || d).querySelector(s); };
  var all = F.all = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
  F.esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };

  /* a copy of <template data-part="name"> with every {{key}} filled in (escaped) */
  F.part = function (name, data) {
    var t = d.createElement("template");
    t.innerHTML = $('template[data-part="' + name + '"]').innerHTML.trim().replace(/\{\{(\w+)\}\}/g, function (m, k) { return F.esc((data || {})[k]); });
    return t.content.firstElementChild;
  };
  F.put = function (box, nodes) { box.replaceChildren.apply(box, [].concat(nodes).filter(Boolean)); return box; };

  /* change the page, softly where the browser can */
  F.swap = function (fn) {
    if (still || !d.startViewTransition || calm.matches || d.hidden || $("dialog:modal")) { fn(); return Promise.resolve(); }
    var t = d.startViewTransition(fn); t.ready.catch(noop); t.finished.catch(noop);
    return t.updateCallbackDone;
  };
  /* rows ([data-key]) glide to their new place and new ones fade in */
  F.glide = function (box, fn) {
    var was = {}, rows = function () { return all("[data-key]", box); };
    if (calm.matches || d.hidden) return fn();
    rows().forEach(function (n) { was[n.dataset.key] = n.getBoundingClientRect(); });
    fn();
    rows().forEach(function (n) {
      var a = was[n.dataset.key], b = n.getBoundingClientRect(), ease = { duration: 220, easing: "cubic-bezier(.2, 0, 0, 1)" };
      if (!a) n.animate([{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }], ease);
      else if (Math.abs(a.top - b.top) > 1 || Math.abs(a.left - b.left) > 1) n.animate([{ transform: "translate(" + (a.left - b.left) + "px," + (a.top - b.top) + "px)" }, { transform: "none" }], ease);
    });
  };

  /* one screen at a time: [data-view]; one state at a time inside a [data-states] box: [data-when] */
  F.view = function (name, quiet) {
    all("[data-view]:not([data-ug])").forEach(function (v) { v.hidden = v.dataset.view !== name; });
    if (!quiet) { var h = $('[data-view="' + name + '"] h1'); scrollTo(0, 0); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } }
  };
  F.state = function (box, name) {
    box = typeof box === "string" ? $('[data-states="' + box + '"]') : box;
    box.dataset.state = name;
    all("[data-when]", box).forEach(function (n) { if (n.closest("[data-states]") === box) n.hidden = n.dataset.when.split(" ").indexOf(name) < 0; });
  };

  F.wait = function (ms) { return new Promise(function (ok) { setTimeout(ok, ms == null ? F.delay : ms); }); };
  /* stands in for a request. Rejects while offline, or as many times as F.fail says */
  F.send = function (value, ms) {
    var run = runs;
    return F.wait(ms).then(function () {
      if (run !== runs) return new Promise(noop);   /* the person moved on */
      if (F.offline || F.fail > 0) { if (F.fail) F.fail--; throw new Error(F.offline ? "offline" : "failed"); }
      return value;
    });
  };
  /* a button that is working says so and ignores more clicks; call the result to put it back */
  function slotOf(btn) { return $('[class$="__label"], [class$="__text"]', btn) || btn; }
  F.label = function (btn, text) { slotOf(btn).textContent = text; };
  F.busy = function (btn, text) {
    var slot = slotOf(btn), was = slot.textContent;
    btn.setAttribute("aria-disabled", "true"); btn.setAttribute("aria-busy", "true"); if (text) slot.textContent = text;
    return function () { btn.removeAttribute("aria-disabled"); btn.removeAttribute("aria-busy"); slot.textContent = was; };
  };
  d.addEventListener("click", function (e) { var b = e.target.closest('[aria-busy="true"]'); if (b && b.matches("button, a")) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);

  F.say = function (text) { var n = $("[data-say]"); if (n) { n.textContent = ""; setTimeout(function () { n.textContent = text; }, 30); } };
  /* a message in the corner: { text, tone: neutral | success | danger, act: "Undo", then: fn } */
  F.toast = function (o) {
    var box = $("[data-toasts] [aria-live]"), n = F.part("toast-" + (o.tone || "neutral"), { text: o.text }), b = $('[class$="__action"]', n), left = 7000, t;
    if (o.act) b.textContent = o.act; else b.remove();
    while (box.children.length > 1) box.firstElementChild.remove();
    function shut() {
      clearTimeout(t); if (!n.isConnected) return;
      if (calm.matches) return n.remove();
      n.animate([{ opacity: 1 }, { opacity: 0, transform: "translateY(6px)" }], { duration: 160, fill: "forwards" }).onfinish = function () { n.remove(); };
    }
    function tick() { clearTimeout(t); if (o.tone !== "danger") t = setTimeout(shut, left); }
    n.addEventListener("click", function (e) { var c = e.target.closest("button"); if (!c) return; shut(); if (c === b && o.then) o.then(); });
    n.addEventListener("pointerenter", function () { clearTimeout(t); }); n.addEventListener("pointerleave", tick);
    n.addEventListener("focusin", function () { clearTimeout(t); }); n.addEventListener("focusout", tick);
    box.appendChild(n); tick();
    return shut;
  };

  /* a message on the page: Flow.note("name", "text") shows it, true shows it as written, nothing hides it */
  F.note = function (name, text) {
    var n = $('[data-note="' + name + '"]'); if (!n) return;
    if (typeof text === "string") { n.hidden = false; $('[class$="__text"]', n).textContent = text; } else n.hidden = !text;
  };
  /* fields: say what is wrong under the box, and clear it as soon as it is changed */
  F.wrong = function (input, text) {
    var id = input.id + "-wrong", p = d.getElementById(id);
    if (!text) { input.removeAttribute("aria-invalid"); if (p) { p.remove(); input.removeAttribute("aria-describedby"); } return false; }
    if (!p) { p = d.createElement("p"); p.id = id; p.className = "tpl-wrong"; (input.closest("[data-field]") || input.parentNode).appendChild(p); }
    p.textContent = text; input.setAttribute("aria-invalid", "true"); input.setAttribute("aria-describedby", id);
    return true;
  };
  d.addEventListener("input", function (e) { if (e.target.getAttribute && e.target.getAttribute("aria-invalid") === "true") F.wrong(e.target); });
  /* rules: [[input, message or ""], …]. Shows each message, moves to the first, returns true when all is well */
  F.check = function (rules) {
    var bad = rules.filter(function (r) { return F.wrong(r[0], r[1]); });
    if (bad[0]) bad[0][0].focus();
    return !bad.length;
  };
  /* asks in a dialog; resolves true only when the person confirms */
  F.ask = function (name) {
    var g = $('[data-dialog="' + name + '"] dialog');
    return new Promise(function (ok) {
      g.returnValue = ""; g.showModal();
      if (!$("input, textarea", g)) $('button[value="cancel"]', g).focus();   /* the safe answer is the one under Enter */
      g.addEventListener("close", function () { ok(g.returnValue === "confirm"); }, { once: true });
    });
  };

  /* where we are. #empty starts a scene; #invoice/INV-2043 opens a page; both work with Back and with a link */
  F.at = function (step) { if (parent !== window) parent.postMessage({ kk: "at", at: step }, "*"); };
  F.go = function (hash) { if (location.hash === "#" + hash) return run(); mine = true; location.hash = hash; };
  F.play = function (scene) { location.replace("#" + scene); mine = false; run(); };   /* used by a page that shows this one in a frame */
  function run() {
    var parts = decodeURIComponent(location.hash.slice(1)).split("/"), name = parts[0], quiet = !mine; mine = false;
    if (opt.routes && opt.routes[name]) {
      if (!runs) { runs++; if (opt.reset) opt.reset(opt.home); }   /* opened from a link */
      return opt.routes[name](parts[1], quiet);
    }
    runs++; F.fail = 0; F.offline = false;
    all("dialog[open]").forEach(function (g) { g.close(); });
    var t = $("[data-toasts] [aria-live]"); if (t) t.replaceChildren();
    var scene = opt.scenes[name] ? name : opt.home;
    still = true;   /* a scene is set up at once; only what the person does moves softly */
    if (opt.reset) opt.reset(scene);
    last = location.hash; opt.scenes[scene](quiet); F.at(scene); still = false;
  }
  /* when what had the focus is taken away (a deleted row, a closed dialog, a screen that changed), the title gets it */
  var had, wait;
  d.addEventListener("focusin", function (e) { had = e.target; });
  function keep() {
    var now = d.activeElement; if (!had || (now && now !== d.body && now.checkVisibility()) || (had.isConnected && had.checkVisibility() && !had.closest("dialog:not([open])"))) return;   /* a dialog that is still fading out is gone */
    var h = all("dialog[open] h2, h1, .tpl-title").filter(function (x) { return x.checkVisibility() && !x.matches(".tpl-sr"); }).pop() || $("main"); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); }
  }
  new MutationObserver(function () { var now = d.activeElement; if (now && now !== d.body) had = now; clearTimeout(wait); wait = setTimeout(keep, 80); }).observe(d.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ["hidden", "open", "data-open"] });
  F.start = function (o) { opt = o; addEventListener("hashchange", function () { if (location.hash !== last || mine) run(); last = null; }); if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", run); else run(); };
  return F;
})();
