/* UI Gallery · theme panel. Restyles every preview through the design tokens: accent (with the text colour
   on it picked for contrast, and a dark-mode shade derived from it), light or dark, density, corners, font and
   direction. Kept per browser; exports a tokens.css with the chosen values. */
(function () {
  "use strict";
  var KEY = "ug-custom", DEF = { style: "current", accent: "#2f62e8", density: "1", rounding: "1", font: "", dir: "ltr", text: "normal", motion: "full", vision: "", speed: "1", sound: "off" };
  /* styles: a starting point for accent, density and corners, plus how surfaces sit on the page. --edge is the colour of
     a look's quiet 1px edge and --lift a shadow under it (tools/depth.py). Field edges keep their 3:1 in every style. */
  var STYLES = {
    current: {},
    crisp: { accent: "#111318", night: "#ededed", density: "0.9", rounding: "0.75",
      light: { line: "#ebedf0", edge: "#e3e6ea", lift: "0 1px 1px rgb(16 24 40 / .04)", raise: "inset 0 1px 0 rgb(255 255 255 / .14), 0 1px 2px rgb(16 24 40 / .2)" },
      dark: { line: "#1f2430", edge: "#262b36", lift: "0 0 #0000", raise: "inset 0 1px 0 #fff" } },
    soft: { accent: "#0f766e", night: "#5fd4c4", density: "1", rounding: "1",
      light: { edge: "transparent", lift: "0 0 0 1px rgb(16 24 40 / .07), 0 1px 2px rgb(16 24 40 / .06), 0 4px 12px -4px rgb(16 24 40 / .10)", raise: "inset 0 1px 0 rgb(255 255 255 / .18), 0 1px 2px rgb(16 24 40 / .16), 0 2px 6px -2px rgb(16 24 40 / .2)" },
      dark: { edge: "transparent", lift: "0 0 0 1px rgb(255 255 255 / .09), 0 6px 18px -8px rgb(0 0 0 / .7)", raise: "inset 0 1px 0 rgb(255 255 255 / .2)" } },
    /* Glass: translucent surfaces that blur what's behind them; the previews get colour behind them to blur */
    /* its text colours are a step stronger than the defaults: they must read where they sit straight on the backdrop,
       4.5:1 against each of its colours (canvas.*.ink, set on the previews with the surface) */
    glass: { accent: "#2f45bd", night: "#aebcff", density: "1", rounding: "1.5",
      light: { edge: "rgb(255 255 255 / .7)", lift: "0 10px 30px -12px rgb(30 40 90 / .3), inset 0 1px 0 rgb(255 255 255 / .75)", blur: "blur(14px) saturate(1.5)" },
      dark: { edge: "rgb(255 255 255 / .14)", lift: "0 12px 32px -12px rgb(0 0 0 / .7), inset 0 1px 0 rgb(255 255 255 / .1)", blur: "blur(14px) saturate(1.4)" },
      canvas: { light: { bg: "rgb(255 255 255 / .6)", ink: { muted: "#4f5663", danger: "#ad2217", success: "#05683e", warning: "#983c07" }, art: "radial-gradient(60% 80% at 15% 20%, #c7d2fe, transparent), radial-gradient(50% 70% at 85% 80%, #fbcfe8, transparent), radial-gradient(40% 60% at 70% 15%, #a7f3d0, transparent), #eef1f8" },
                dark: { bg: "rgb(22 26 40 / .68)", ink: { muted: "#bcbcc4", danger: "#fb9891", success: "#47cd89", warning: "#fdb022" }, art: "radial-gradient(60% 80% at 15% 20%, #312e81, transparent), radial-gradient(50% 70% at 85% 80%, #701a75, transparent), radial-gradient(40% 60% at 70% 15%, #064e3b, transparent), #0a0d14" } } },
    /* Warm: paper neutrals, a rust accent and a serif. paper is a theme's own neutrals; they are set on the previews
       only, so the gallery around them keeps its colours. Every text pair reaches 4.5:1 in both modes. */
    warm: { accent: "#a8431d", night: "#f2a279", density: "1", rounding: "1", font: "serif",
      paper: { light: { bg: "#fdfaf5", "bg-2": "#f4eee4", fg: "#211b14", "fg-hover": "#3b3127", muted: "#685e52", line: "#e6dccd", danger: "#a81f14", success: "#05683e", warning: "#9c3d06" },
               /* every name the light side sets is set here too: a light value left standing would show through in the dark */
               dark: { bg: "#15120f", "bg-2": "#201c17", fg: "#f5efe6", "fg-hover": "#ffffff", muted: "#aca294", line: "#322b23", danger: "#f97066", success: "#47cd89", warning: "#fdb022" } } },
    /* Mono: a terminal's manners. Monospace, square corners, compact, one green. */
    mono: { accent: "#0a7a36", night: "#4ade80", density: "0.9", rounding: "0", font: "mono" }
  };
  var THEME_NAMES = { current: "Default", crisp: "Crisp", soft: "Soft", glass: "Glass", warm: "Warm", mono: "Mono" };
  /* colour blindness and low vision on the previews (SVG colour matrices, approximations) */
  var VISION = { protan: "0.567 0.433 0 0 0 0.558 0.442 0 0 0 0 0.242 0.758 0 0 0 0 0 1 0", deutan: "0.625 0.375 0 0 0 0.7 0.3 0 0 0 0 0.3 0.7 0 0 0 0 0 1 0",
    tritan: "0.95 0.05 0 0 0 0 0.433 0.567 0 0 0 0.475 0.525 0 0 0 0 0 1 0", achroma: "0.299 0.587 0.114 0 0 0.299 0.587 0.114 0 0 0.299 0.587 0.114 0 0 0 0 0 1 0" };
  function visionDefs() {
    if (document.getElementById("ug-vision")) return;
    var d = document.createElement("div"); d.id = "ug-vision"; d.setAttribute("aria-hidden", "true"); d.style.cssText = "position:absolute;width:0;height:0;overflow:hidden";
    d.innerHTML = '<svg width="0" height="0"><defs>' + Object.keys(VISION).map(function (k) { return '<filter id="ug-v-' + k + '" color-interpolation-filters="linearRGB"><feColorMatrix type="matrix" values="' + VISION[k] + '"/></filter>'; }).join("") + "</defs></svg>";
    document.body.appendChild(d);
  }
  function look() { return STYLES[state.style] || STYLES.current; }
  var FONTS = { system: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif', serif: 'ui-serif, Georgia, "Times New Roman", serif',
    mono: 'ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace', rounded: 'ui-rounded, "SF Pro Rounded", "Hiragino Maru Gothic ProN", Quicksand, system-ui, sans-serif' };
  var BG = { light: "#ffffff", dark: "#0b0b0d" }, INK = "#0a0d14";
  var state = read(), panel, opener, styleEl, readOut, syncSlow = function () {};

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

  /* a ramp from the accent: lighter shades mix toward white, darker toward black (50 to 900; 500 is the accent) */
  var STEPS = [["50", "#ffffff", .92], ["100", "#ffffff", .84], ["200", "#ffffff", .68], ["300", "#ffffff", .48], ["400", "#ffffff", .24], ["500", "", 0],
               ["600", "#000000", .14], ["700", "#000000", .3], ["800", "#000000", .46], ["900", "#000000", .62]];
  function ramp(a) { var o = {}; STEPS.forEach(function (s) { o["accent-" + s[0]] = s[1] ? mix(a, s[1], s[2]) : a.toLowerCase(); }); return o; }
  function hsl(h, s, l) {
    var k = function (n) { return (n + h / 30) % 12; }, a = s * Math.min(l, 1 - l);
    var f = function (n) { return l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1))); };
    return hex([f(0) * 255, f(8) * 255, f(4) * 255]);
  }
  /* a random accent that still reads: 4.5:1 for text on it and as text on the light page */
  function randomAccent() {
    for (var i = 0; i < 200; i++) {
      var c = hsl(Math.random() * 360, .5 + Math.random() * .35, .3 + Math.random() * .22);
      if (ratio(c, "#ffffff") >= 4.6 && ratio(c, onColour(c)) >= 4.6) return c;
    }
    return DEF.accent;
  }

  /* ---- share: the choices that differ from the defaults, in ?theme= */
  function diffOf() { var d = {}; Object.keys(DEF).forEach(function (k) { if (state[k] !== DEF[k]) d[k] = state[k]; }); return d; }
  function shareUrl() {
    var u = new URL(location.href), d = diffOf();
    u.hash = ""; if (Object.keys(d).length) u.searchParams.set("theme", JSON.stringify(d)); else u.searchParams.delete("theme");
    return u.toString();
  }
  function fromLink() {
    var q; try { q = new URLSearchParams(location.search).get("theme"); } catch (e) { return false; }
    if (!q) return false;
    var d; try { d = JSON.parse(q); } catch (e) { return false; }
    var ok = {}, v = function (k, re) { if (typeof d[k] === "string" && re.test(d[k])) ok[k] = d[k]; };
    v("style", /^(current|crisp|soft|glass|warm|mono)$/); v("vision", /^(|protan|deutan|tritan|achroma|blur)$/); v("sound", /^(off|on)$/); v("speed", /^(0\.25|0\.5|0\.75|1|1\.25|1\.5|1\.75|2)$/); v("accent", /^#[0-9a-f]{6}$/i); v("density", /^(0\.9|1|1\.1)$/); v("rounding", /^(0|0\.75|1|1\.5)$/);
    v("font", /^(|system|serif|mono|rounded)$/); v("dir", /^(ltr|rtl)$/); v("text", /^(normal|long)$/); v("motion", /^(full|reduced)$/);
    state = Object.assign({}, DEF, ok); save();
    var u = new URL(location.href); u.searchParams.delete("theme"); history.replaceState(history.state, "", u.toString());
    return true;
  }

  /* ---- language preview: every demo's words as a pseudo-translation, about 40% longer, with accents. The originals
     are kept, so As written puts them back; demos drawn later (the Inspector, edge cases) follow. Copies are untouched. */
  var ACC = { a: "à", e: "é", i: "î", o: "ö", u: "ü", A: "Å", E: "É", I: "Î", O: "Ö", U: "Ü", c: "ç", n: "ñ", s: "š", y: "ý" };
  var FILL = "lörém ïpšüm dölör šît àmét çöñšéçtétür àdîpîšçîñg éłît šéd dö éîüšmöd", orig = new Map(), longOn = false, mo = null, moT;
  function pseudo(t) {
    var m = t.match(/^(\s*)([\s\S]*?)(\s*)$/), core = m[2];
    if (!core || /^[\d\s.,:;%$€£+\-–—·\/×()#@!?…]*$/.test(core)) return t;
    var pad = Math.max(2, Math.round(core.length * 0.4));
    return m[1] + core.replace(/[aeiouAEIOUcnsy]/g, function (c) { return ACC[c]; }) + " " + FILL.slice(0, pad).trim() + m[3];
  }
  function stretch(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
      var p = n.parentNode; return !p || /^(SCRIPT|STYLE|CODE|PRE|KBD)$/.test(p.nodeName) || p.closest("svg") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } });
    for (var n = w.nextNode(); n; n = w.nextNode()) if (!orig.has(n)) { var v = pseudo(n.nodeValue); if (v !== n.nodeValue) { orig.set(n, n.nodeValue); n.nodeValue = v; } }
  }
  function stretchAll() { Array.prototype.forEach.call(document.querySelectorAll(".specimen, .edge__demo, .anat__demo, .ov__spec"), stretch); }
  function longText(on) {
    if (on === longOn) { if (on) stretchAll(); return; }
    longOn = on;
    if (on) {
      stretchAll();
      mo = mo || new MutationObserver(function () { clearTimeout(moT); moT = setTimeout(function () { if (longOn) stretchAll(); }, 60); });
      mo.observe(document.body, { childList: true, subtree: true });
    } else {
      if (mo) mo.disconnect();
      orig.forEach(function (v, n) { n.nodeValue = v; }); orig.clear();
    }
    window.dispatchEvent(new Event("resize"));  /* overview tiles fit again */
  }
  /* ---- reduced motion, previewed: the stylesheets' reduce rules switched on and their no-preference rules off */
  var media = [];
  function reducedMotion(on) {
    if (on && !media.length) {
      (function walk(rules) {
        Array.prototype.forEach.call(rules, function (r) {
          if (r.media && /prefers-reduced-motion/.test(r.media.mediaText)) media.push([r, r.media.mediaText]);
          if (r.cssRules) walk(r.cssRules);
        });
      })(Array.prototype.reduce.call(document.styleSheets, function (all, sh) { try { return all.concat(Array.prototype.slice.call(sh.cssRules)); } catch (e) { return all; } }, []));
      media.forEach(function (m) { m[0].media.mediaText = /reduce/.test(m[1]) ? m[1].replace(/\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)/g, "all") : "not all"; });
      document.documentElement.classList.add("ug-calm");
    } else if (!on && media.length) {
      media.forEach(function (m) { m[0].media.mediaText = m[1]; }); media = [];
      document.documentElement.classList.remove("ug-calm");
    }
  }

  /* ---- motion speed on the previews: every animation and transition inside a demo plays at state.speed */
  var DEMO = ".specimen, .edge__demo, .anat__demo, .ov__spec, .pg__spec";
  function rate(a) { var t = a.effect && a.effect.target; if (t && t.closest && t.closest(DEMO)) a.playbackRate = +state.speed; }
  var speedT = null;
  function speedAll() {
    if (!document.getAnimations) return;
    document.getAnimations().forEach(rate);
    /* animations waiting out a delay haven't fired animationstart yet: keep catching them while the speed isn't 1× */
    if (state.speed !== "1" && !speedT) speedT = setInterval(function () { document.getAnimations().forEach(rate); }, 120);
    else if (state.speed === "1" && speedT) { clearInterval(speedT); speedT = null; }
  }
  ["animationstart", "transitionrun"].forEach(function (ev) {
    document.addEventListener(ev, function (e) { if (state.speed === "1" && !e.target.ugSped) return; if (e.target.getAnimations) { e.target.ugSped = true; e.target.getAnimations().forEach(rate); } }, true);
  });

  /* ---- sound: a short soft tone when something in a preview is pressed or toggled (Web Audio, made on the spot) */
  var ac = null;
  function tick(kind) {
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      var t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain();
      var f = kind === "on" ? [740, 1100] : kind === "off" ? [520, 360] : [620, 480];
      o.type = "sine"; o.frequency.setValueAtTime(f[0], t); o.frequency.exponentialRampToValueAtTime(f[1], t + 0.07);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.06, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.1);
      o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 0.12);
    } catch (e) {}
  }
  document.addEventListener("click", function (e) {
    if (state.sound !== "on" || !e.target.closest) return;
    var c = e.target.closest('button, summary, input[type="checkbox"], input[type="radio"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"]');
    if (!c || !c.closest(DEMO) || c.disabled || c.getAttribute("aria-disabled") === "true") return;
    var on = c.matches("input") ? c.checked : c.matches("summary") ? !c.parentNode.open : null;
    tick(on === true ? "on" : on === false ? "off" : "tap");
  }, true);

  /* ---- storage */
  function read() { try { var s = JSON.parse(localStorage.getItem(KEY) || "{}"); return Object.assign({}, DEF, s); } catch (e) { return Object.assign({}, DEF); } }
  function save() {
    var diff = {}; Object.keys(DEF).forEach(function (k) { if (state[k] !== DEF[k]) diff[k] = state[k]; });
    try { if (Object.keys(diff).length) localStorage.setItem(KEY, JSON.stringify(diff)); else localStorage.removeItem(KEY); } catch (e) {}
  }
  function custom() { return Object.keys(DEF).some(function (k) { return state[k] !== DEF[k]; }); }
  /* choosing a theme sets its starting accent, density, corners and font; each can be changed after */
  function pick(id) { var S = STYLES[id] || {}; state.style = STYLES[id] ? id : DEF.style; state.accent = S.accent || DEF.accent; state.density = S.density || DEF.density; state.rounding = S.rounding || DEF.rounding; state.font = S.font || DEF.font; }

  /* ---- apply to the page */
  function decl(o) { return Object.keys(o).map(function (k) { return "--" + k + ": " + o[k] + ";"; }).join(" "); }
  function apply() {
    var p = palette(), d = state.density, css = "";
    if (state.style !== DEF.style || state.accent.toLowerCase() !== DEF.accent || d !== DEF.density || state.rounding !== DEF.rounding) {
      var den = (d !== DEF.density ? " --density: " + d + ";" : "") + (state.rounding !== DEF.rounding ? " --rounding: " + state.rounding + ";" : "");
      css += ':root, .insp__canvas[data-preview="light"] { ' + decl(p.light) + den + " }\n";
      css += ':root[data-theme="dark"], .insp__canvas[data-preview="dark"] { ' + decl(p.dark) + den + " }\n";
    }
    if (FONTS[state.font]) css += ".canvas, .insp__canvas, .edge__demo, .pg__canvas { font-family: " + FONTS[state.font] + "; }\n";
    /* a theme's own surface behind the previews: Glass paints colour to blur, a paper theme its neutrals. :not(#_) only
       lifts these rules over the frame's own canvas colours; it matches every element. */
    var G = look().canvas, P = look().paper, PV = ".canvas, .insp__canvas, .edge__demo, .ov__canvas, .anat__demo, .pg__canvas", UP = ":root:not(#_) ";
    if (P) G = { light: { vars: decl(P.light), art: P.light.bg }, dark: { vars: decl(P.dark), art: P.dark.bg } };
    else if (G) G = { light: { vars: "--bg: " + G.light.bg + "; " + decl(G.light.ink || {}), art: G.light.art }, dark: { vars: "--bg: " + G.dark.bg + "; " + decl(G.dark.ink || {}), art: G.dark.art } };
    if (G) {
      var body = function (m) { return " { " + G[m].vars + " background: " + G[m].art + ";" + (P ? " color: " + P[m].fg + ";" : "") + " }\n"; };
      css += PV.split(", ").map(function (x) { return UP + x; }).join(", ") + body("light");
      css += PV.split(", ").map(function (x) { return UP.replace(":root", ':root[data-theme="dark"]') + x; }).join(", ") + ", " + UP + '.insp__canvas[data-preview="dark"]' + body("dark");
      css += UP.replace(":root", ':root[data-theme="dark"]') + '.insp__canvas[data-preview="light"]' + body("light");
    }
    document.documentElement.setAttribute("data-ug-look", state.style);
    Array.prototype.forEach.call(document.querySelectorAll("[data-theme-pick]"), function (el) { el.value = state.style; });
    if (state.vision) {
      visionDefs();
      css += ".specimen, .edge__demo, .anat__demo, .ov__spec { filter: " + (state.vision === "blur" ? "blur(1.6px)" : "url(#ug-v-" + state.vision + ")") + "; }\n";
    }
    if (!styleEl) { styleEl = document.createElement("style"); styleEl.id = "ug-custom"; document.head.appendChild(styleEl); }
    styleEl.textContent = css;
    /* right to left on every preview (not the gallery itself); a canvas with a dir of its own keeps it */
    Array.prototype.forEach.call(document.querySelectorAll(".canvas, .insp__canvas, .edge__demo, .anat__demo"), function (el) {
      var ours = el.hasAttribute("data-tp-dir");
      if (state.dir === "rtl" && (ours || !el.hasAttribute("dir"))) { el.setAttribute("dir", "rtl"); el.setAttribute("data-tp-dir", ""); }
      else if (state.dir !== "rtl" && ours) { el.removeAttribute("dir"); el.removeAttribute("data-tp-dir"); }
    });
    keepPage();
    longText(state.text === "long"); reducedMotion(state.motion === "reduced"); speedAll();
    var b = document.querySelector("[data-tp-open]"); if (b) b.classList.toggle("is-custom", custom());
    readout();
  }
  /* the same theme for a whole page (docs/templates/): kept beside the settings, so a template opened from here wears it.
     Its own surface paints the body instead of a preview. Nothing is kept for the default theme. */
  function pageCss() {
    if (state.style === DEF.style && state.accent.toLowerCase() === DEF.accent && state.density === DEF.density && state.rounding === DEF.rounding && !FONTS[state.font]) return "";
    var p = palette(), S = look(), own = " --density: " + state.density + "; --rounding: " + state.rounding + ";";
    function part(m) {
      var g = S.canvas && S.canvas[m], w = S.paper && S.paper[m];
      return { vars: decl(p[m]) + own + (g ? " --bg: " + g.bg + "; " + decl(g.ink || {}) : w ? " " + decl(w) : ""), art: g ? g.art : "" };
    }
    var L = part("light"), D = part("dark"), DARK = "@media (prefers-color-scheme: dark)", AUTO = ':root:not([data-theme="light"])', SET = ':root[data-theme="dark"]';
    var css = ":root { " + L.vars + " }\n" + DARK + " { " + AUTO + " { " + D.vars + " } }\n" + SET + " { " + D.vars + " }\n";
    /* a painted surface stays put while the page scrolls over it */
    if (L.art) css += "html body { background: " + L.art + "; background-attachment: fixed; }\n" + DARK + " { " + AUTO + " body { background: " + D.art + "; background-attachment: fixed; } }\n" + SET + " body { background: " + D.art + "; background-attachment: fixed; }\n";
    if (FONTS[state.font]) css += "html body { font-family: " + FONTS[state.font] + "; }\n";
    return css;
  }
  function keepPage() { try { var c = pageCss(); if (c) localStorage.setItem("ug-page", c); else localStorage.removeItem("ug-page"); } catch (e) {} }
  function readout() {
    if (!readOut) return;
    var p = palette(), mode = document.documentElement.dataset.theme === "dark" ? "dark" : "light", c = p[mode];
    var onR = ratio(c.accent, c["on-accent"]), bgR = ratio(c.accent, BG[mode]);
    var ok = function (r) { return r >= 4.5 ? r.toFixed(1) + ":1" : r.toFixed(1) + ":1, below 4.5"; };
    readOut.textContent = (mode === "dark" ? "Dark " : "") + c.accent + " · text on it " + ok(onR) + " · as text on the page " + ok(bgR) + (mode === "light" && state.accent.toLowerCase() !== DEF.accent ? " · dark mode uses " + p.dark.accent : "");
    readOut.classList.toggle("is-warn", onR < 4.5 || bgR < 4.5);
    var box = panel && panel.querySelector("[data-tp-ramp]"); if (!box) return;
    var r = ramp(c.accent), key = Object.keys(r).join() + Object.keys(r).map(function (k) { return r[k]; }).join();
    if (box.getAttribute("data-k") === key) return; box.setAttribute("data-k", key);
    box.innerHTML = "";
    Object.keys(r).forEach(function (k) {
      var b = document.createElement("button"); b.type = "button"; b.className = "tp__shade"; b.style.setProperty("--sw", r[k]);
      b.setAttribute("data-hex", r[k]); b.setAttribute("aria-label", "Copy " + k.replace("accent-", "accent ") + ", " + r[k]); b.title = k.replace("accent-", "") + " · " + r[k];
      box.appendChild(b);
    });
  }

  /* ---- export */
  function tokensCss(t) {
    var p = palette(), out = ["/* UI Gallery tokens with your theme. Light by default; dark follows the system, or set data-theme on <html>. */"];
    function block(mode) { var v = Object.assign({}, t[mode], p[mode], ramp(p[mode].accent), { density: +state.density, rounding: +state.rounding }); return Object.keys(v).map(function (k) { return "  --" + k + ": " + v[k] + ";"; }).join("\n"); }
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
    check("tp-style", state.style); check("tp-accent", state.accent.toLowerCase()); check("tp-density", state.density); check("tp-rounding", state.rounding); check("tp-font", state.font); check("tp-dir", state.dir); check("tp-text", state.text); check("tp-vision", state.vision); check("tp-sound", state.sound); check("tp-motion", state.motion);
    var sv = ""; try { sv = localStorage.getItem("ug-theme"); } catch (e) {}
    check("tp-mode", sv === "light" || sv === "dark" ? sv : "system");
    panel.querySelector("[data-tp-speed]").value = state.speed; panel.querySelector("[data-tp-speed-out]").textContent = state.speed + "×";
    panel.querySelector("[data-tp-custom]").value = state.accent;
    panel.querySelector(".tp__sw--custom").classList.toggle("is-on", !panel.querySelector('input[name="tp-accent"]:checked'));
  }
  function open() { panel.hidden = false; opener.setAttribute("aria-expanded", "true"); sync(); readout(); panel.querySelector(".tp__title").focus(); }
  function close(refocus) { panel.hidden = true; opener.setAttribute("aria-expanded", "false"); if (refocus) opener.focus(); }

  function init() {
    panel = document.querySelector("[data-tp]"); opener = document.querySelector("[data-tp-open]");
    var linked = fromLink();
    apply();
    /* Slow-mo: a page's own switch for the speed below (a quarter, or back to 1×) */
    var slow = Array.prototype.slice.call(document.querySelectorAll("[data-slow]"));
    syncSlow = function () { slow.forEach(function (b) { b.checked = +state.speed < 1; }); };
    slow.forEach(function (b) {
      b.addEventListener("change", function () {
        state.speed = b.checked ? "0.25" : "1"; save(); apply(); if (panel && !panel.hidden) sync(); syncSlow();
        say(b.checked ? "Slow-mo on: previews play at a quarter of their speed" : "Slow-mo off");
        if (window.UGTrack) UGTrack("slowmo", b.checked ? "on" : "off");
      });
    });
    syncSlow();
    if (linked) setTimeout(function () { say("Theme from the link applied. Reset in the theme panel."); }, 300);
    /* a page's own Theme menu (beside the vibes, on the Components page): the same choice as the panel's */
    document.addEventListener("change", function (e) {
      var t = e.target; if (!t.matches || !t.matches("[data-theme-pick]")) return;
      pick(t.value); save(); apply(); if (panel && !panel.hidden) sync();
      say("Theme: " + (THEME_NAMES[state.style] || state.style)); if (window.UGTrack) UGTrack("theme", state.style);
    });
    if (!panel || !opener) return;
    readOut = panel.querySelector("[data-tp-read]");
    opener.addEventListener("click", function () { if (panel.hidden) open(); else close(false); });
    panel.querySelector("[data-tp-close]").addEventListener("click", function () { close(true); });
    /* Design tokens page: a token's row opens the control that changes it */
    document.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest("[data-tk-edit]"); if (!b) return;
      if (panel.hidden) open();
      var f = panel.querySelector('input[name="' + b.dataset.tkEdit + '"]:checked') || panel.querySelector('input[name="' + b.dataset.tkEdit + '"]');
      if (f) { f.focus(); var fs = f.closest("fieldset"); if (fs) fs.scrollIntoView({ block: "nearest" }); }
    });
    panel.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.preventDefault(); close(true); } });
    panel.addEventListener("change", function (e) {
      var t = e.target;
      if (t.name === "tp-style") pick(t.value);
      else if (t.name === "tp-accent") state.accent = t.value;
      else if (t.matches("[data-tp-custom]")) state.accent = t.value;
      else if (t.name === "tp-density") state.density = t.value;
      else if (t.name === "tp-rounding") state.rounding = t.value;
      else if (t.name === "tp-font") state.font = t.value;
      else if (t.name === "tp-dir") state.dir = t.value;
      else if (t.name === "tp-text") state.text = t.value;
      else if (t.name === "tp-vision") state.vision = t.value;
      else if (t.name === "tp-sound") { state.sound = t.value; if (t.value === "on") tick("on"); }
      else if (t.name === "tp-motion") state.motion = t.value;
      else if (t.name === "tp-mode") {
        if (t.value === "system") document.dispatchEvent(new CustomEvent("ug-theme-system"));
        else { var tb = document.querySelector("[data-theme-toggle]"); if (tb && (document.documentElement.dataset.theme === "dark") !== (t.value === "dark")) tb.click(); else { try { localStorage.setItem("ug-theme", t.value); } catch (e2) {} } }
      }
      save(); apply(); sync();
    });
    panel.querySelector("[data-tp-custom]").addEventListener("input", function (e) { state.accent = e.target.value; apply(); });
    panel.querySelector("[data-tp-speed]").addEventListener("input", function (e) { state.speed = String(+e.target.value); save(); apply(); sync(); syncSlow(); });
    panel.querySelector("[data-tp-random]").addEventListener("click", function () {
      var pick = function (xs) { return xs[Math.floor(Math.random() * xs.length)]; };
      state.style = pick(["current", "crisp", "soft"]); state.font = DEF.font; state.accent = randomAccent();
      state.density = pick(["0.9", "1", "1.1"]); state.rounding = pick(["0", "0.75", "1", "1.5"]);
      save(); apply(); sync(); say("Random theme: " + state.accent);
    });
    panel.querySelector("[data-tp-share]").addEventListener("click", function () {
      var url = shareUrl();
      (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(function () { say(custom() ? "Link copied: it opens with this theme" : "Link copied (default theme)"); }, function () { say("Copy failed"); });
    });
    panel.querySelector("[data-tp-ramp]").addEventListener("click", function (e) {
      var b = e.target.closest("[data-hex]"); if (!b) return;
      var h = b.getAttribute("data-hex");
      (navigator.clipboard ? navigator.clipboard.writeText(h) : Promise.reject()).then(function () { say(h + " copied"); }, function () { say("Copy failed"); });
    });
    panel.querySelector("[data-tp-reset]").addEventListener("click", function () { state = Object.assign({}, DEF); save(); apply(); sync(); syncSlow(); say("Theme reset to the defaults"); });
    panel.querySelector("[data-tp-copy]").addEventListener("click", function () {
      withTokens(function (t) { var css = tokensCss(t); (navigator.clipboard ? navigator.clipboard.writeText(css) : Promise.reject()).then(function () { say("tokens.css copied"); }, function () { say("Copy failed: use Download"); }); });
    });
    panel.querySelector("[data-tp-download]").addEventListener("click", function () {
      withTokens(function (t) { var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([tokensCss(t)], { type: "text/css" })); a.download = "tokens.css"; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 0); });
    });
    /* the collection page builds a system zip with the same tokens.css */
    window.UGTheme = { tokensCss: function (cb) { withTokens(function (t) { cb(tokensCss(t)); }); }, custom: custom, accent: function () { return palette(); },
      /* the one Sound setting (theme panel and the Mascots page share it) */
      sound: function (v) { if (v === "on" || v === "off") { state.sound = v; save(); apply(); sync(); } return state.sound; } };
    /* the sidebar's own theme button changes the mode too */
    new MutationObserver(function () { if (!panel.hidden) sync(); readout(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
