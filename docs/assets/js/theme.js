/* UI Gallery · theme panel. Restyles every preview through the design tokens: accent (with the text colour
   on it picked for contrast, and a dark-mode shade derived from it), light or dark, density, corners, font and
   direction. Kept per browser; exports a tokens.css with the chosen values. */
(function () {
  "use strict";
  var KEY = "ug-custom", DEF = { style: "current", accent: "#2f62e8", density: "1", rounding: "1", font: "", dir: "ltr" };
  /* styles: a starting point for accent, density and corners, plus how surfaces sit on the page. --edge is the colour of
     a look's quiet 1px edge and --lift a shadow under it (tools/depth.py). Field edges keep their 3:1 in every style. */
  var STYLES = {
    current: {},
    crisp: { accent: "#111318", night: "#ededed", density: "0.9", rounding: "0.75",
      light: { line: "#ebedf0", edge: "#e3e6ea", lift: "0 1px 1px rgb(16 24 40 / .04)", raise: "inset 0 1px 0 rgb(255 255 255 / .14), 0 1px 2px rgb(16 24 40 / .2)" },
      dark: { line: "#1f2430", edge: "#262b36", lift: "0 0 #0000", raise: "inset 0 1px 0 #fff" } },
    soft: { accent: "#5b5bd6", night: "#8b8bf5", density: "1", rounding: "1",
      light: { edge: "transparent", lift: "0 0 0 1px rgb(16 24 40 / .07), 0 1px 2px rgb(16 24 40 / .06), 0 4px 12px -4px rgb(16 24 40 / .10)", raise: "inset 0 1px 0 rgb(255 255 255 / .18), 0 1px 2px rgb(16 24 40 / .16), 0 2px 6px -2px rgb(16 24 40 / .2)" },
      dark: { edge: "transparent", lift: "0 0 0 1px rgb(255 255 255 / .09), 0 6px 18px -8px rgb(0 0 0 / .7)", raise: "inset 0 1px 0 rgb(255 255 255 / .2)" } }
  };
  function look() { return STYLES[state.style] || STYLES.current; }
  var FONTS = { system: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif', serif: 'ui-serif, Georgia, "Times New Roman", serif' };
  var BG = { light: "#ffffff", dark: "#0a0d14" }, INK = "#0a0d14";
  var state = read(), panel, opener, styleEl, readOut;

  /* ---- colour */
  function rgb(h) { h = h.replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  function hex(c) { return "#" + c.map(function (v) { return ("0" + Math.round(Math.max(0, Math.min(255, v))).toString(16)).slice(-2); }).join(""); }
  function lum(h) { return rgb(h).map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce(function (s, v, i) { return s + v * [0.2126, 0.7152, 0.0722][i]; }, 0); }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function mix(a, b, t) { var p = rgb(a), q = rgb(b); return hex(p.map(function (v, i) { return v + (q[i] - v) * t; })); }
  function onColour(a) { return ratio(a, "#ffffff") >= ratio(a, INK) ? "#ffffff" : INK; }
  /* the dark-mode accent: the same hue, lightened until it reads on the dark background */
  function darkAccent(a) { for (var t = 0; t <= 1.0001; t += 0.05) { var c = mix(a, "#ffffff", t); if (ratio(c, BG.dark) >= 4.6) return c;  /* a little over 4.5, so rounding never lands below it */ } return "#ffffff"; }
  function palette() {
    var L = state.accent.toLowerCase(), S = look(), D = L === DEF.accent ? "#6d8cff" : S.accent && L === S.accent ? S.night : darkAccent(L);
    return { light: Object.assign({ accent: L, "on-accent": onColour(L) }, S.light), dark: Object.assign({ accent: D, "on-accent": onColour(D) }, S.dark) };
  }

  /* ---- storage */
  function read() { try { var s = JSON.parse(localStorage.getItem(KEY) || "{}"); return Object.assign({}, DEF, s); } catch (e) { return Object.assign({}, DEF); } }
  function save() {
    var diff = {}; Object.keys(DEF).forEach(function (k) { if (state[k] !== DEF[k]) diff[k] = state[k]; });
    try { if (Object.keys(diff).length) localStorage.setItem(KEY, JSON.stringify(diff)); else localStorage.removeItem(KEY); } catch (e) {}
  }
  function custom() { return Object.keys(DEF).some(function (k) { return state[k] !== DEF[k]; }); }

  /* ---- apply to the page */
  function decl(o) { return Object.keys(o).map(function (k) { return "--" + k + ": " + o[k] + ";"; }).join(" "); }
  function apply() {
    var p = palette(), d = state.density, css = "";
    if (state.style !== DEF.style || state.accent.toLowerCase() !== DEF.accent || d !== DEF.density || state.rounding !== DEF.rounding) {
      var den = (d !== DEF.density ? " --density: " + d + ";" : "") + (state.rounding !== DEF.rounding ? " --rounding: " + state.rounding + ";" : "");
      css += ':root, .insp__canvas[data-preview="light"] { ' + decl(p.light) + den + " }\n";
      css += ':root[data-theme="dark"], .insp__canvas[data-preview="dark"] { ' + decl(p.dark) + den + " }\n";
    }
    if (FONTS[state.font]) css += ".canvas, .insp__canvas, .edge__demo { font-family: " + FONTS[state.font] + "; }\n";
    if (!styleEl) { styleEl = document.createElement("style"); styleEl.id = "ug-custom"; document.head.appendChild(styleEl); }
    styleEl.textContent = css;
    /* right to left on every preview (not the gallery itself); a canvas with a dir of its own keeps it */
    Array.prototype.forEach.call(document.querySelectorAll(".canvas, .insp__canvas, .edge__demo, .anat__demo"), function (el) {
      var ours = el.hasAttribute("data-tp-dir");
      if (state.dir === "rtl" && (ours || !el.hasAttribute("dir"))) { el.setAttribute("dir", "rtl"); el.setAttribute("data-tp-dir", ""); }
      else if (state.dir !== "rtl" && ours) { el.removeAttribute("dir"); el.removeAttribute("data-tp-dir"); }
    });
    var b = document.querySelector("[data-tp-open]"); if (b) b.classList.toggle("is-custom", custom());
    readout();
  }
  function readout() {
    if (!readOut) return;
    var p = palette(), mode = document.documentElement.dataset.theme === "dark" ? "dark" : "light", c = p[mode];
    var onR = ratio(c.accent, c["on-accent"]), bgR = ratio(c.accent, BG[mode]);
    var ok = function (r) { return r >= 4.5 ? r.toFixed(1) + ":1" : r.toFixed(1) + ":1, below 4.5"; };
    readOut.textContent = (mode === "dark" ? "Dark " : "") + c.accent + " · text on it " + ok(onR) + " · as text on the page " + ok(bgR) + (mode === "light" && state.accent.toLowerCase() !== DEF.accent ? " · dark mode uses " + p.dark.accent : "");
    readOut.classList.toggle("is-warn", onR < 4.5 || bgR < 4.5);
  }

  /* ---- export */
  function tokensCss(t) {
    var p = palette(), out = ["/* UI Gallery tokens with your theme. Light by default; dark follows the system, or set data-theme on <html>. */"];
    function block(mode) { var v = Object.assign({}, t[mode], p[mode], { density: +state.density, rounding: +state.rounding }); return Object.keys(v).map(function (k) { return "  --" + k + ": " + v[k] + ";"; }).join("\n"); }
    out.push(":root {\n" + block("light") + "\n  color-scheme: light;\n}");
    out.push('@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {\n' + block("dark").replace(/^/gm, "  ") + "\n    color-scheme: dark;\n  }\n}");
    out.push(':root[data-theme="dark"] {\n' + block("dark") + "\n  color-scheme: dark;\n}");
    if (FONTS[state.font]) out.push("/* The looks inherit your page font. */\nbody { font-family: " + FONTS[state.font] + "; }");
    return out.join("\n") + "\n";
  }
  var tokens = null;
  function withTokens(fn) {
    if (tokens) return fn(tokens);
    fetch(panel.getAttribute("data-tp-tokens")).then(function (r) { return r.json(); }).then(function (t) { tokens = t; fn(t); }, function () { say("Couldn't load the tokens. Try again."); });
  }
  var toastT;
  function say(t) { var el = document.querySelector(".toast"); if (!el) return; el.textContent = t; el.classList.add("is-on"); clearTimeout(toastT); toastT = setTimeout(function () { el.classList.remove("is-on"); }, 1600); }

  /* ---- panel */
  function sync() {
    function check(name, v) { var r = panel.querySelector('input[name="' + name + '"][value="' + v + '"]'); Array.prototype.forEach.call(panel.querySelectorAll('input[name="' + name + '"]'), function (x) { x.checked = x === r; }); }
    check("tp-style", state.style); check("tp-accent", state.accent.toLowerCase()); check("tp-density", state.density); check("tp-rounding", state.rounding); check("tp-font", state.font); check("tp-dir", state.dir);
    check("tp-mode", document.documentElement.dataset.theme === "dark" ? "dark" : "light");
    panel.querySelector("[data-tp-custom]").value = state.accent;
    panel.querySelector(".tp__sw--custom").classList.toggle("is-on", !panel.querySelector('input[name="tp-accent"]:checked'));
  }
  function open() { panel.hidden = false; opener.setAttribute("aria-expanded", "true"); sync(); readout(); panel.querySelector(".tp__title").focus(); }
  function close(refocus) { panel.hidden = true; opener.setAttribute("aria-expanded", "false"); if (refocus) opener.focus(); }

  function init() {
    panel = document.querySelector("[data-tp]"); opener = document.querySelector("[data-tp-open]");
    apply();
    if (!panel || !opener) return;
    readOut = panel.querySelector("[data-tp-read]");
    opener.addEventListener("click", function () { if (panel.hidden) open(); else close(false); });
    panel.querySelector("[data-tp-close]").addEventListener("click", function () { close(true); });
    panel.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.preventDefault(); close(true); } });
    panel.addEventListener("change", function (e) {
      var t = e.target;
      if (t.name === "tp-style") { var S = STYLES[t.value] || {}; state.style = t.value; state.accent = S.accent || DEF.accent; state.density = S.density || DEF.density; state.rounding = S.rounding || DEF.rounding; }
      else if (t.name === "tp-accent") state.accent = t.value;
      else if (t.matches("[data-tp-custom]")) state.accent = t.value;
      else if (t.name === "tp-density") state.density = t.value;
      else if (t.name === "tp-rounding") state.rounding = t.value;
      else if (t.name === "tp-font") state.font = t.value;
      else if (t.name === "tp-dir") state.dir = t.value;
      else if (t.name === "tp-mode") { var tb = document.querySelector("[data-theme-toggle]"); if (tb && (document.documentElement.dataset.theme === "dark") !== (t.value === "dark")) tb.click(); }
      save(); apply(); sync();
    });
    panel.querySelector("[data-tp-custom]").addEventListener("input", function (e) { state.accent = e.target.value; apply(); });
    panel.querySelector("[data-tp-reset]").addEventListener("click", function () { state = Object.assign({}, DEF); save(); apply(); sync(); say("Theme reset to the defaults"); });
    panel.querySelector("[data-tp-copy]").addEventListener("click", function () {
      withTokens(function (t) { var css = tokensCss(t); (navigator.clipboard ? navigator.clipboard.writeText(css) : Promise.reject()).then(function () { say("tokens.css copied"); }, function () { say("Copy failed: use Download"); }); });
    });
    panel.querySelector("[data-tp-download]").addEventListener("click", function () {
      withTokens(function (t) { var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([tokensCss(t)], { type: "text/css" })); a.download = "tokens.css"; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 0); });
    });
    /* the collection page builds a system zip with the same tokens.css */
    window.UGTheme = { tokensCss: function (cb) { withTokens(function (t) { cb(tokensCss(t)); }); }, custom: custom, accent: function () { return palette(); } };
    /* the sidebar's own theme button changes the mode too */
    new MutationObserver(function () { if (!panel.hidden) sync(); readout(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
