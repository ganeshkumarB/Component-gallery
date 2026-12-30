/* Sunny on Kalai Kit: the portfolio's mascot in the corner of every gallery page.
   The engine (sunny.js, puppy.js, sunny.css, sunny-ai.js, knowledge.js) is the portfolio's own, copied unchanged by
   tools/sync_sunny.py. This file is the gallery's part: what Sunny says here, the Mascot setting in the theme panel,
   small reactions to the gallery (a copy, the sound setting), and loading it all once the page is idle.

   Setting: localStorage "pref:sunny" (on | off) and "pref:companion" (sunny | puppy | together), the keys the
   portfolio uses. Default here is Sunny alone: the corner of a work tool stays small. */
(function () {
  "use strict";
  var me = document.currentScript, base = me.src.replace(/sunny-site\.js.*$/, ""), q = (me.src.match(/\?.*$/) || [""])[0];
  var root = document.documentElement;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode: this visit only */ } }
  var MODES = ["sunny", "puppy", "together"];
  if (MODES.indexOf(get("pref:companion")) < 0) set("pref:companion", "sunny");
  function on() { return get("pref:sunny") !== "off"; }
  function mode() { return on() ? get("pref:companion") : "off"; }

  window.SUNNY_SITE = {
    page: "gallery",
    factsUrl: null, /* the build wrote this release's facts into knowledge.js */
    hello: "I'm Sunny. Ask me anything about the gallery.",
    endLine: "That's the lot. Copy something nice.",
    askHello: "Hi, I'm Sunny, from Ganesh's portfolio. Ask me about Kalai Kit: what's in it, what's new, or how to take a style into your code or Figma.",
    placeholder: "Ask about Kalai Kit…",
    quips: [
      "Pssst. Try clicking me.", "Fun fact: I'm real 3D, running in your browser.", "My favourite colour? #FFC93C. Obviously.",
      "Every style here works in light and dark. I checked. Twice.", "Copy, paste, done. No framework required.",
      "Press A if you have a question. I know this place.", "Spacing is 80% of good UI. Small gap means together.",
      "Try the theme panel. Everything changes, even the shadows.", "Hold on, stretching.", "I could do this all day. I literally do."
    ]
  };

  /* the Mascot setting: a fieldset in the theme panel (build.py theme_panel) */
  function syncPicks() {
    var m = mode();
    Array.prototype.forEach.call(document.querySelectorAll('input[name="tp-mascot"]'), function (r) { r.checked = r.value === m; });
  }
  document.addEventListener("change", function (e) {
    var t = e.target;
    if (t.name === "tp-sound" && window.Sunny && Sunny.setSound) Sunny.setSound(t.value === "on");
    if (t.name !== "tp-mascot") return;
    if (t.value === "off") {
      set("pref:sunny", "off");
      root.classList.add("no-sunny");
      if (window.SunnyAsk && SunnyAsk.close) SunnyAsk.close();
      return;
    }
    set("pref:sunny", "on");
    root.classList.remove("no-sunny");
    if (window.Sunny && Sunny.el) Sunny.setMode(t.value); else { set("pref:companion", t.value); load(); }
  });
  syncPicks();

  /* pages without the frame (embeds, templates) never load this file */
  if (!on()) { root.classList.add("no-sunny"); return; }

  var loading = false;
  function css(href) { var l = document.createElement("link"); l.rel = "stylesheet"; l.href = href; document.head.appendChild(l); }
  function js(src, next) { var s = document.createElement("script"); s.src = src; s.async = false; if (next) s.onload = next; document.body.appendChild(s); }
  function load() {
    if (loading) return;
    loading = true;
    css(base + "sunny.css" + q); css(base + "sunny-gallery.css" + q);
    js(base + "sunny.js" + q); js(base + "knowledge.js" + q); js(base + "sunny-ai.js" + q, wire);
  }
  /* small reactions to the gallery itself */
  function wire() {
    var tries = 0, t = setInterval(function () {
      if (!(window.Sunny && Sunny.el) && ++tries < 80) return;
      clearInterval(t);
      if (!window.Sunny || !Sunny.el) return;
      try { var ug = JSON.parse(get("ug-custom") || "{}"); if (ug.sound === "on" && !Sunny.soundOn()) Sunny.setSound(true); } catch (e) { /* ignore */ }
      var toast = document.querySelector(".toast"), last = 0;
      if (toast && window.MutationObserver) new MutationObserver(function () {
        if (!toast.classList.contains("is-on") || Date.now() - last < 4000 || !/copied/i.test(toast.textContent)) return;
        last = Date.now(); Sunny.emote(Math.random() < 0.5 ? "happy" : "proud", 1400);
      }).observe(toast, { attributes: true, attributeFilter: ["class"] });
    }, 100);
  }
  /* while the footer is on screen, the dock rides on top of it, so neither Sunny nor its bubble covers the footer's
     links. The lift follows the scroll frame by frame through margin-bottom, which nothing animates, so it moves
     without animation whatever the motion setting. */
  var foot = document.querySelector(".foot"), liftRaf = 0;
  function lift() {
    liftRaf = 0;
    var r = foot.getBoundingClientRect(), v = Math.max(0, Math.min(r.height, innerHeight - r.top));
    root.style.setProperty("--foot-lift", Math.round(v) + "px");
  }
  function askLift() { if (!liftRaf) liftRaf = requestAnimationFrame(lift); }
  if (foot) { addEventListener("scroll", askLift, { passive: true }); addEventListener("resize", askLift); lift(); }
  function idle(fn) { if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 2500 }); else setTimeout(fn, 800); }
  if (document.readyState === "complete") idle(load); else addEventListener("load", function () { idle(load); });
})();
