/* UI Gallery · playground for Creative (and pattern) cards: change the words, the accent and the preview size,
   see it light or dark, replay the motion, and copy HTML and CSS that carry the words and the accent.
   One native modal dialog, built on first use: focus stays inside, Esc closes it, focus returns to the card. */
(function () {
  "use strict";
  var UG = window.UG; if (!UG || !UG.styles) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ACCENTS = [["Blue", "#2f62e8"], ["Violet", "#6e56cf"], ["Teal", "#0b7a75"], ["Green", "#18794e"], ["Orange", "#c2410c"], ["Pink", "#c2185b"], ["Graphite", "#30333b"]];
  var SIZES = [["Small", "0.85"], ["Default", "1"], ["Large", "1.25"]];
  var MAX = 8, dlg, cur = null, opener = null, edits = {}, accent = "", size = "1", mode = "", lang = "html", bounce = "", live = null;
  /* the springs the Creative styles share: cubic-bezier(.34, y, .64, 1), where y is how far they overshoot */
  var SPRING = /cubic-bezier\(\s*\.34,\s*([\d.]+),\s*\.64,\s*1\s*\)/g, BOUNCES = [["None", "1"], ["Soft", "1.3"], ["As designed", ""], ["Lively", "2.3"]];
  function springy(c) { return bounce ? c.replace(SPRING, "cubic-bezier(.34, " + bounce + ", .64, 1)") : c; }
  function hasSpring(c) { SPRING.lastIndex = 0; var r = SPRING.test(c); SPRING.lastIndex = 0; return r; }

  function norm(s) { return s.replace(/\s+/g, " ").trim(); }
  function frag(html) { var t = document.createElement("template"); t.innerHTML = html; return t; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  /* colour maths, as the theme panel: text on the accent is white or ink, whichever reads better */
  function rgb(h) { h = h.replace("#", ""); return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  function lum(h) { return rgb(h).map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce(function (s, v, i) { return s + v * [0.2126, 0.7152, 0.0722][i]; }, 0); }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function onColour(a) { return ratio(a, "#ffffff") >= ratio(a, "#0a0d14") ? "#ffffff" : "#0a0d14"; }

  function words(root) {
    var out = [], seen = {};
    function add(k) { if (!k || seen[k] || /^[\d\s.,:%$€£+\-–·/×]*$/.test(k)) return; seen[k] = 1; out.push(k); }
    (function walk(node) {
      for (var c = node.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) { add(norm(c.nodeValue)); continue; }
        if (c.nodeType !== 1 || /^(svg|script|style|template|option)$/i.test(c.localName)) continue;
        if (/^(input|textarea)$/i.test(c.localName)) { add(norm(c.getAttribute("placeholder") || "")); continue; }
        if (c.getAttribute("aria-label")) add(norm(c.getAttribute("aria-label")));
        walk(c);
      }
    })(root);
    return out.slice(0, MAX);
  }
  /* the style's markup with the edited words: text, placeholders and the labels a screen reader reads */
  function html() {
    var t = frag(cur.s.html), w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT);
    for (var n = w.nextNode(); n; n = w.nextNode()) {
      var k = norm(n.nodeValue); if (!(k in edits) || edits[k] === k) continue;
      var m = n.nodeValue.match(/^(\s*)[\s\S]*?(\s*)$/); n.nodeValue = m[1] + edits[k] + m[2];
    }
    $$("[placeholder], [aria-label]", t.content).forEach(function (el) {
      ["placeholder", "aria-label"].forEach(function (a) { var v = el.getAttribute(a); if (v != null && norm(v) in edits && edits[norm(v)] !== norm(v)) el.setAttribute(a, edits[norm(v)]); });
    });
    return t.innerHTML;
  }
  function css() {
    if (!accent) return springy(cur.s.css);
    return "/* Your accent for this style; or set --accent once in tokens.css for every style */\n." + cur.base + " { --accent: " + accent + "; --on-accent: " + onColour(accent) + "; }\n\n" + springy(cur.s.css);
  }

  function build() {
    dlg = document.createElement("dialog");
    dlg.className = "pg"; dlg.setAttribute("aria-labelledby", "pg-title");
    var sw = ACCENTS.map(function (a) { return '<label class="tp__sw" title="' + a[0] + '"><input type="radio" name="pg-accent" value="' + a[1] + '" aria-label="' + a[0] + '"><span style="--sw: ' + a[1] + '"></span></label>'; }).join("");
    var pick = function (name, list, on) { return list.map(function (x) { return '<label class="pick"><input type="radio" name="' + name + '" value="' + x[1] + '"' + (x[1] === on ? " checked" : "") + "><span>" + x[0] + "</span></label>"; }).join(""); };
    dlg.innerHTML =
      '<div class="pg__head"><h2 class="pg__title" id="pg-title" tabindex="-1"></h2><span class="card__fam" data-pg-fam></span>' +
      '<button class="act" type="button" data-pg-replay><svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10a6 6 0 1 0 1.8-4.3"/><path d="M4 3v3.5h3.5"/></svg><span>Replay</span></button>' +
      '<button class="side__btn" type="button" data-pg-close aria-label="Close the playground"><svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="m5 5 10 10M15 5 5 15"/></svg></button></div>' +
      '<div class="pg__body"><div class="insp__canvas pg__canvas" data-preview="light"><div class="specimen pg__spec"></div></div>' +
      '<div class="pg__side">' +
      '<fieldset class="tp__sec"><legend>Words</legend><div class="pg__fields" data-pg-fields></div><button class="act" type="button" data-pg-reset hidden>Back to the design</button></fieldset>' +
      '<fieldset class="tp__sec"><legend>Accent</legend><div class="tp__sws">' + sw + '<label class="tp__sw tp__sw--custom" title="Custom colour"><input type="color" value="#2f62e8" data-pg-custom aria-label="Custom accent colour"><span aria-hidden="true">+</span></label></div><p class="tp__read" data-pg-read aria-live="polite"></p></fieldset>' +
      '<fieldset class="tp__sec" data-pg-bounce><legend>Spring bounce</legend><div class="insp__picks">' + pick("pg-bounce", BOUNCES, "") + '</div><p class="tp__hint">How far its springs overshoot. Keyframe wobbles keep their shape.</p></fieldset>' +
      '<fieldset class="tp__sec"><legend>Preview size</legend><div class="insp__picks">' + pick("pg-size", SIZES, "1") + "</div></fieldset>" +
      '<fieldset class="tp__sec"><legend>Background</legend><div class="insp__picks">' + pick("pg-mode", [["Light", "light"], ["Dark", "dark"]], "light") + "</div></fieldset>" +
      "</div></div>" +
      '<div class="pg__code"><div class="code__tabs" role="tablist" aria-label="Language"><button class="code__tab" type="button" role="tab" aria-selected="true" data-pg-lang="html">HTML</button><button class="code__tab" type="button" role="tab" aria-selected="false" data-pg-lang="css">CSS</button></div>' +
      '<button class="act act--code" type="button" data-pg-copy><svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M8 8h9v9H8z"/><path d="M5 12H4V4h8v1"/></svg><span>Copy</span></button>' +
      '<pre class="pg__pre" tabindex="0"><code data-pg-out></code></pre></div>';
    document.body.appendChild(dlg);

    dlg.addEventListener("close", function () { $(".pg__spec", dlg).innerHTML = ""; bounce = ""; springStyle(); if (opener) opener.focus(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });  /* a click on the backdrop */
    $("[data-pg-close]", dlg).addEventListener("click", function () { dlg.close(); });
    $("[data-pg-replay]", dlg).addEventListener("click", function () { var sp = $(".pg__spec", dlg); sp.classList.add("ug-replay"); void sp.offsetWidth; sp.classList.remove("ug-replay"); });
    $("[data-pg-fields]", dlg).addEventListener("input", function (e) { var f = e.target.closest("input[data-k]"); if (!f) return; edits[f.dataset.k] = f.value; draw(); });
    $("[data-pg-reset]", dlg).addEventListener("click", function () { edits = {}; fields(); draw(); var f = $("[data-pg-fields] input", dlg); if (f) f.focus(); });
    dlg.addEventListener("change", function (e) {
      var t = e.target;
      if (t.name === "pg-accent") { accent = t.value; $("[data-pg-custom]", dlg).value = t.value; }
      else if (t.matches("[data-pg-custom]")) { accent = t.value; $$('input[name="pg-accent"]', dlg).forEach(function (r) { r.checked = false; }); }
      else if (t.name === "pg-bounce") { bounce = t.value; springStyle(); out(); return; }
      else if (t.name === "pg-size") size = t.value;
      else if (t.name === "pg-mode") mode = t.value;
      else return;
      look();
      if (t.name === "pg-accent" || t.matches("[data-pg-custom]")) out();
    });
    $("[data-pg-custom]", dlg).addEventListener("input", function (e) { accent = e.target.value; look(); out(); });
    $$("[data-pg-lang]", dlg).forEach(function (b) { b.addEventListener("click", function () { lang = b.dataset.pgLang; $$("[data-pg-lang]", dlg).forEach(function (x) { x.setAttribute("aria-selected", String(x === b)); }); out(); }); });
    $("[data-pg-copy]", dlg).addEventListener("click", function () {
      var text = lang === "css" ? css() : html(), b = this;
      if (window.UGCopy) UGCopy.copy(text, function () { UGCopy.flash(b); UGCopy.say((lang === "css" ? "CSS" : "HTML") + " copied · " + cur.s.name); });
    });
  }
  function fields() {
    var box = $("[data-pg-fields]", dlg); box.textContent = "";
    var list = words(frag(cur.s.html).content);
    list.forEach(function (k, i) {
      var lab = document.createElement("label"), sp = document.createElement("span"), inp = document.createElement("input");
      lab.className = "insp__fld"; sp.textContent = "Text " + (i + 1);
      inp.type = "text"; inp.className = "insp__select"; inp.value = k in edits ? edits[k] : k; inp.dataset.k = k; inp.spellcheck = false;
      lab.appendChild(sp); lab.appendChild(inp); box.appendChild(lab);
    });
    if (!list.length) box.innerHTML = '<p class="tp__hint">No words to change in this one.</p>';
  }
  /* the preview: edited markup, its own radio group names, the accent and the size on the canvas */
  function draw() {
    var sp = $(".pg__spec", dlg);
    sp.innerHTML = html().replace(/\bname="([^"]+)"/g, 'name="$1-pg"').replace(/<dialog\b/g, "<dialog open").replace(/ autofocus(?=[\s>])/g, "").replace(/<h([1-6])\b/g, '<h$1 role="presentation"');
    ["UGTabs", "UGMenu", "UGTooltip", "UGSelect", "UGPalette", "UGTree"].forEach(function (k) { if (window[k] && window[k].init) try { window[k].init(); } catch (e) {} });
    $("[data-pg-reset]", dlg).hidden = !Object.keys(edits).some(function (k) { return edits[k] !== k; });
    look(); out();
  }
  function look() {
    var cv = $(".pg__canvas", dlg), sp = $(".pg__spec", dlg);
    cv.dataset.preview = mode || (document.documentElement.dataset.theme === "dark" ? "dark" : "light");
    sp.style.zoom = size;
    if (accent) { sp.style.setProperty("--accent", accent); sp.style.setProperty("--on-accent", onColour(accent)); }
    else { sp.style.removeProperty("--accent"); sp.style.removeProperty("--on-accent"); }
    var read = $("[data-pg-read]", dlg);
    if (!accent) { read.textContent = "The theme's accent"; read.classList.remove("is-warn"); return; }
    var r = ratio(accent, onColour(accent)), p = ratio(accent, "#ffffff");
    read.textContent = accent + " · text on it " + r.toFixed(1) + ":1 · on a white page " + p.toFixed(1) + ":1" + (r < 4.5 || p < 3 ? ", too low for text" : "");
    read.classList.toggle("is-warn", r < 4.5 || p < 3);
  }
  /* the preview plays the new bounce: the style's rules again, later in the page, with the curve changed */
  function springStyle() {
    if (!live) { live = document.createElement("style"); live.setAttribute("data-pg-live", ""); document.head.appendChild(live); }
    live.textContent = bounce && cur ? springy(cur.s.css) : "";
  }
  function out() { $("[data-pg-out]", dlg).textContent = lang === "css" ? css() : html(); }

  function open(card, btn) {
    var s = UG.styles[card.dataset.id]; if (!s) return;
    if (!dlg) build();
    var root = frag(s.html).content.firstElementChild;
    cur = { s: s, base: root ? (root.getAttribute("class") || "").split(/\s+/)[0] : "" };
    opener = btn; edits = {}; accent = ""; size = "1"; mode = ""; lang = "html"; bounce = ""; springStyle();
    $("[data-pg-bounce]", dlg).hidden = !hasSpring(s.css);
    $$('input[name="pg-bounce"]', dlg).forEach(function (r) { r.checked = r.value === ""; });
    $("#pg-title", dlg).textContent = s.name;
    $("[data-pg-fam]", dlg).textContent = card.dataset.family || "";
    $$('input[name="pg-accent"]', dlg).forEach(function (r) { r.checked = false; });
    $$('input[name="pg-size"]', dlg).forEach(function (r) { r.checked = r.value === "1"; });
    var dark = document.documentElement.dataset.theme === "dark";
    $$('input[name="pg-mode"]', dlg).forEach(function (r) { r.checked = r.value === (dark ? "dark" : "light"); });
    $$("[data-pg-lang]", dlg).forEach(function (x) { x.setAttribute("aria-selected", String(x.dataset.pgLang === "html")); });
    fields(); draw();
    dlg.showModal();
    $("#pg-title", dlg).focus();
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-play]"), card = b && b.closest(".card");
    if (card) open(card, b);
  });
})();
