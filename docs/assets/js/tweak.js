/* UI Gallery · tweaks on an open style: its accent, corners, scale and a motion of your choice, live on the canvas.
   The CSS tab, the copy buttons and every other code tab carry the same tweaks, as one block after the style's CSS:
     .btn-solid { --accent: #0f766e; --on-accent: #ffffff; --rounding: 0.75; zoom: 1.1; }
   Nothing is stored: a tweak lasts until the page is left or Reset is pressed. A brand that should stay belongs in the
   Theme panel, which every style follows. */
(function () {
  "use strict";
  var box = document.querySelector("[data-tweak]"), insp = document.querySelector("[data-insp]"); if (!box || !insp) return;
  var canvas = insp.querySelector(".insp__canvas"), spec = insp.querySelector(".insp__spec");
  var DEF = { accent: "", round: "", scale: "1", motion: "" }, state = Object.assign({}, DEF);
  var SCOPE = ":is(.insp__spec, .dev-body .specimen)", INK = "#0a0d14";
  var styleEl = document.createElement("style"); styleEl.id = "ug-tweak"; document.head.appendChild(styleEl);
  function $(s) { return box.querySelector(s); }
  function $$(s) { return Array.prototype.slice.call(box.querySelectorAll(s)); }

  /* ---- colour */
  var probe = document.createElement("canvas").getContext("2d");
  function rgb(c) { probe.clearRect(0, 0, 1, 1); probe.fillStyle = "#000"; probe.fillStyle = c; probe.fillRect(0, 0, 1, 1); var p = probe.getImageData(0, 0, 1, 1).data; return [p[0], p[1], p[2]]; }
  function lum(c) { return rgb(c).map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce(function (s, v, i) { return s + v * [0.2126, 0.7152, 0.0722][i]; }, 0); }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function onColour(a) { return ratio(a, "#ffffff") >= ratio(a, INK) ? "#ffffff" : INK; }

  /* ---- what a tweak touches: the style's root elements, and for motion its buttons and links (the root when it has none) */
  function roots(html) {
    var t = document.createElement("template"); t.innerHTML = html;
    var out = []; Array.prototype.forEach.call(t.content.children, function (el) {
      var c = el.classList[0], s = c ? "." + c : ""; if (s && out.indexOf(s) < 0) out.push(s);
    });
    return { sel: out.length ? out : [":root"], dom: t.content };
  }
  var PRESS = 'button, a[href], summary, [role="button"], [role="tab"], [role="menuitem"], [role="option"]';
  function targets(R) {
    var inner = false, self = false;
    Array.prototype.forEach.call(R.dom.children, function (el) { if (el.matches(PRESS)) self = true; if (el.querySelector(PRESS)) inner = true; });
    if (R.sel[0] === ":root") return [":is(" + PRESS + ")"];
    var out = [];
    R.sel.forEach(function (r) { if (self) out.push(r + ":is(" + PRESS + ")"); if (inner) out.push(r + " :is(" + PRESS + ")"); if (!self && !inner) out.push(r); });
    return out;
  }
  /* the transition the style already gives its first target, so adding ours does not drop its colour fades */
  function ownTransition(T) {
    styleEl.disabled = true;
    var el = null; try { el = spec.querySelector(T.join(", ").replace(/:root/g, "")); } catch (e) {}
    var v = el ? getComputedStyle(el).transition : "";
    styleEl.disabled = false;
    return !v || /^all 0s ease 0s$/.test(v) || /^none/.test(v) ? "" : v + ", ";
  }
  var MOTION = {
    lift: { name: "Lift", make: function (T, own) { return rule(T, "transition: " + own + "translate .18s cubic-bezier(.2, 0, 0, 1)") + rule(T, "translate: 0 -2px", ":hover") + rule(T, "translate: 0 0", ":active"); } },
    press: { name: "Press", make: function (T, own) { return rule(T, "transition: " + own + "scale .12s cubic-bezier(.2, 0, 0, 1)") + rule(T, "scale: .96", ":active"); } },
    pop: { name: "Pop", make: function (T, own) { return rule(T, "transition: " + own + "scale .22s cubic-bezier(.34, 1.56, .64, 1)") + rule(T, "scale: 1.04", ":hover") + rule(T, "scale: .98", ":active"); } },
    glow: { name: "Glow", make: function (T, own) { return rule(T, "transition: " + own + "filter .2s ease") + rule(T, "filter: drop-shadow(0 4px 10px color-mix(in srgb, var(--accent, #2f62e8) 40%, transparent))", ":hover"); } },
    rise: { name: "Rise in", root: true, make: function (T) { return "  @keyframes ug-rise { from { opacity: 0; translate: 0 8px; } }\n" + rule(T, "animation: ug-rise .32s cubic-bezier(.2, 0, 0, 1) both"); } }
  };
  function rule(T, body, pseudo) { return "  " + T.map(function (t) { return t + (pseudo || ""); }).join(", ") + " { " + body + "; }\n"; }

  /* ---- the block, for the page (scoped to the open style's canvas) and for the copy (as written) */
  function vars() {
    var d = [];
    if (state.accent) d.push("--accent: " + state.accent, "--on-accent: " + onColour(state.accent));
    if (state.round !== "") d.push("--rounding: " + state.round);
    if (state.scale !== "1") d.push("zoom: " + state.scale);
    return d;
  }
  function motion(R, scope) {
    var M = MOTION[state.motion]; if (!M) return "";
    var T = (M.root ? R.sel : targets(R)), own = M.root ? "" : ownTransition(T);
    if (scope) T = T.map(function (t) { return t === ":root" ? SCOPE : SCOPE + " " + t; });
    return "@media (prefers-reduced-motion: no-preference) {\n" + M.make(T, own) + "}\n";
  }
  function active() { return Object.keys(DEF).some(function (k) { return state[k] !== DEF[k]; }); }
  function block(html) {
    if (!active()) return "";
    var R = roots(html), d = vars();
    return "\n\n/* Tweaks from UI Gallery */\n" + (d.length ? R.sel.join(", ") + " { " + d.join("; ") + "; }\n" : "") + motion(R, false);
  }
  function paint() {
    var d = vars(), s = window.UG && UG.styles && UG.styles[(insp.querySelector('[name="insp-look"]') || {}).value];
    styleEl.textContent = (d.length ? SCOPE + " { " + d.join("; ") + "; }\n" : "") + (s && state.motion ? motion(roots(s.html), true) : "");
    $("[data-twk-reset]").hidden = !active();
    var warn = $("[data-twk-warn]"), msg = "";
    if (state.accent) {
      var bg = getComputedStyle(canvas).getPropertyValue("--bg").trim() || "#ffffff", r = ratio(state.accent, bg);
      if (r < 3) msg = "Hard to see here: " + r.toFixed(1) + ":1 against the background. Controls need 3:1, text 4.5:1.";
      else if (r < 4.5) msg = "Fine for fills, low for text: " + r.toFixed(1) + ":1 against the background. Text needs 4.5:1.";
    }
    warn.textContent = msg; warn.hidden = !msg;
  }
  function sync() {
    $$("[data-twk-accent]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-twk-accent") === state.accent)); });
    var custom = $("[data-twk-custom]"), listed = $$("[data-twk-accent]").some(function (b) { return b.getAttribute("data-twk-accent") === state.accent; });
    custom.parentNode.classList.toggle("is-on", !!state.accent && !listed); if (state.accent) custom.value = state.accent;
    $("[data-twk-round]").value = state.round === "" ? "1" : state.round; $("[data-twk-round-out]").textContent = (state.round === "" ? "1" : state.round) + "×";
    $("[data-twk-scale]").value = state.scale; $("[data-twk-scale-out]").textContent = Math.round(state.scale * 100) + "%";
    $("[data-twk-motion]").value = state.motion;
  }
  /* the Inspector redraws, and rewrites its code, on a change event from its panel */
  function commit(el, what) { sync(); paint(); if (what && window.UGTrack) UGTrack("tweak", what); if (el) el.dispatchEvent(new Event("change", { bubbles: true })); }

  box.addEventListener("click", function (e) {
    var b = e.target.closest("[data-twk-accent]");
    if (b) { state.accent = b.getAttribute("data-twk-accent"); commit(b, "accent"); return; }
    if (e.target.closest("[data-twk-reset]")) { state = Object.assign({}, DEF); commit(box, "reset"); }
  });
  $("[data-twk-custom]").addEventListener("input", function (e) { state.accent = e.target.value.toLowerCase(); sync(); paint(); });
  $("[data-twk-custom]").addEventListener("change", function (e) { state.accent = e.target.value.toLowerCase(); sync(); paint(); if (window.UGTrack) UGTrack("tweak", "accent"); });
  $("[data-twk-round]").addEventListener("input", function (e) { state.round = e.target.value === "1" ? "" : String(+e.target.value); sync(); paint(); });
  $("[data-twk-scale]").addEventListener("input", function (e) { state.scale = String(+e.target.value); sync(); paint(); });
  $("[data-twk-motion]").addEventListener("change", function (e) { state.motion = e.target.value; sync(); paint(); if (window.UGTrack) UGTrack("tweak", "motion-" + (state.motion || "none")); });
  /* another style opened, or the canvas changed sides: the scoped rules and the warning follow */
  new MutationObserver(function () { paint(); }).observe(canvas, { attributes: true, attributeFilter: ["data-preview"] });
  window.addEventListener("hashchange", function () { setTimeout(paint, 0); });

  window.UGTweak = { css: function (css, html) { return css + block(html); }, active: active, text: function () { return styleEl.textContent; } };
  sync(); paint();
})();
