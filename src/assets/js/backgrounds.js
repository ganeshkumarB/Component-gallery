/* Kalai Kit · Backgrounds page. Copy for each look's HTML, CSS and script; one Pause for the page; a speed for all of them;
   looks out of sight are held so only what is seen is drawn; the pointer look follows the pointer.
   Without this script the page still shows every look moving (or still, under reduced motion). */
(function () {
  "use strict";
  var lists = Array.prototype.slice.call(document.querySelectorAll("[data-bg-list]")); if (!lists.length) return;
  var data = {}; try { data = JSON.parse(document.getElementById("bg-data").textContent); } catch (e) {}
  var meshes = Array.prototype.slice.call(document.querySelectorAll(".bgx .mesh"));
  var say = function (t) { if (window.UGCopy) window.UGCopy.say(t); };
  var WHAT = { both: "HTML and CSS", html: "HTML", css: "CSS", js: "Script" };   /* both: markup, then its CSS in a style element (and its script), ready for one file */

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-bg-copy]"); if (!b || !window.UGCopy) return;
    var card = b.closest("[data-bg]"), d = data[card.getAttribute("data-bg")], k = b.getAttribute("data-bg-copy");
    if (!d || !d[k]) return;
    window.UGCopy.copy(d[k], function () { window.UGCopy.flash(b); say(WHAT[k] + " copied · " + d.name); });
    if (window.UGTrack) UGTrack("copy", "background", card.getAttribute("data-bg") + ":" + k);
  });

  /* Pause: the same hook the copied CSS has (data-paused on the wrapper), set on every look at once */
  var pause = document.querySelector("[data-bg-pause]"), reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  function setPaused(on) {
    meshes.forEach(function (m) { if (on) m.setAttribute("data-paused", ""); else m.removeAttribute("data-paused"); });
    pause.setAttribute("aria-pressed", String(on));
    pause.querySelector("span").textContent = on ? "Play motion" : "Pause motion";
    pause.classList.toggle("is-paused", on);
  }
  if (pause) {
    pause.addEventListener("click", function () {
      var on = pause.getAttribute("aria-pressed") !== "true"; setPaused(on); say(on ? "Motion paused" : "Motion playing");
    });
    var sync = function () { pause.disabled = reduce.matches; pause.title = reduce.matches ? "Your system asks for reduced motion, so these are still" : ""; };
    sync(); if (reduce.addEventListener) reduce.addEventListener("change", sync);
  }

  var speeds = Array.prototype.slice.call(document.querySelectorAll("[data-bg-speed]"));
  speeds.forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-bg-speed");
      meshes.forEach(function (m) { m.style.setProperty("--mesh-speed", v); });
      speeds.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      say("Speed: " + b.textContent);
    });
  });

  /* out of sight, held: a gallery matter, so it has its own attribute and leaves data-paused to the button */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) x.target.removeAttribute("data-bg-off"); else x.target.setAttribute("data-bg-off", ""); });
    }, { rootMargin: "120px" });
    meshes.forEach(function (m) { io.observe(m); });
  }

  /* the pointer look's own script, as copied */
  Array.prototype.forEach.call(document.querySelectorAll(".mesh--pointer"), function (m) {
    m.addEventListener("pointermove", function (e) {
      var r = m.getBoundingClientRect();
      m.style.setProperty("--mesh-x", (e.clientX - r.left - r.width / 2) + "px");
      m.style.setProperty("--mesh-y", (e.clientY - r.top - r.height / 2) + "px");
    });
  });
})();
