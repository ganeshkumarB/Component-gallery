/* Kalai Kit · frame behaviour: theme, filter, copy, code dialog. No dependencies. */
(function () {
  "use strict";
  var root = document.documentElement, $ = function (s, c) { return (c || document).querySelector(s); }, $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* theme: follows the system until the visitor picks one; the choice is kept */
  var tbtn = $("[data-theme-toggle]");
  function label() { if (tbtn) tbtn.setAttribute("aria-label", root.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme"); }
  if (tbtn) tbtn.addEventListener("click", function () {
    var t = root.dataset.theme === "dark" ? "light" : "dark";
    function flipTheme() { root.dataset.theme = t; label(); }
    if (document.startViewTransition && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      root.classList.add("ug-fade"); var vt = document.startViewTransition(flipTheme);
      vt.ready.catch(function () {}); vt.finished.then(function () { root.classList.remove("ug-fade"); }, function () { root.classList.remove("ug-fade"); });
    } else flipTheme();
    try { localStorage.setItem("ug-theme", t); } catch (e) {}
  });
  label();
  /* System: no stored choice means the page follows the device, live. The Theme panel's "System" clears the choice. */
  var mq = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  function stored() { try { var t = localStorage.getItem("ug-theme"); return t === "light" || t === "dark" ? t : ""; } catch (e) { return ""; } }
  function followSystem() { if (!stored() && mq) { root.dataset.theme = mq.matches ? "dark" : "light"; label(); } }
  if (mq) { if (mq.addEventListener) mq.addEventListener("change", followSystem); else if (mq.addListener) mq.addListener(followSystem); }
  document.addEventListener("ug-theme-system", function () { try { localStorage.removeItem("ug-theme"); } catch (e) {} followSystem(); });

  /* Explore menu: closes on a click outside, on Escape (focus back on its button) and after a choice */
  var exp = $("[data-explore]");
  if (exp) {
    document.addEventListener("click", function (e) { if (exp.open && !exp.contains(e.target)) exp.open = false; });
    exp.addEventListener("keydown", function (e) { if (e.key === "Escape" && exp.open) { exp.open = false; exp.querySelector("summary").focus(); } });
    var tj = $("[data-tp-jump]", exp);
    if (tj) tj.addEventListener("click", function () { exp.open = false; var o = $("[data-tp-open]"); if (o) { if (o.getAttribute("aria-expanded") !== "true") o.click(); setTimeout(function () { var v = $('input[name="tp-vision"]'); if (v) { v.scrollIntoView({ block: "center" }); v.focus(); } }, 60); } });
  }

  /* toast */
  var toast = $(".toast"), toastT;
  function say(t) { if (!toast) return; toast.textContent = t; toast.classList.add("is-on"); clearTimeout(toastT); toastT = setTimeout(function () { toast.classList.remove("is-on"); }, 1600); }

  /* clipboard */
  function copy(text, done) {
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function () { legacy(text); done(); }); } else { legacy(text); done(); }
  }
  function legacy(text) {
    var ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.cssText = "position:fixed;top:-1000px;opacity:0"; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) {} ta.remove();
  }
  function flash(btn) { btn.classList.add("is-done"); setTimeout(function () { btn.classList.remove("is-done"); }, 1200); }
  window.UGCopy = { copy: copy, say: say, flash: flash };  /* shared with complete.js */

  /* front page: the toggle in the headline is the theme switch, and the big button copies a real style */
  var hero = $("[data-hero]");
  if (hero) {
    var hsw = $("[data-hero-theme]", hero), hcp = $("[data-hero-copy]", hero), hcode = $("[data-hero-code]", hero), one = null;
    var hsync = function () { hsw.setAttribute("aria-checked", String(root.dataset.theme !== "dark")); };
    hsync(); new MutationObserver(hsync).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
    hsw.addEventListener("click", function () { if (tbtn) tbtn.click(); });
    var hsun = $("[data-hero-sunny]", hero);
    hsun.addEventListener("click", function () { if (window.SunnyAsk && SunnyAsk.open) SunnyAsk.open(); });
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { root.classList.toggle("hm-in", es[0].isIntersecting && !root.classList.contains("no-sunny")); }).observe(hsun);
    try { one = JSON.parse(hcode.textContent); } catch (e) {}
    hcp.addEventListener("click", function () { if (one) copy(one.code, function () { flash(hcp); say(one.name + " copied. Paste it into a page"); }); });
  }

  /* the collection: "slug:id" keys in this browser, shown as pressed stars and a count in the sidebar */
  var SAVE_KEY = "ug-saved";
  function savedList() { try { var v = JSON.parse(localStorage.getItem(SAVE_KEY) || "[]"); return Array.isArray(v) ? v.filter(function (k) { return typeof k === "string"; }) : []; } catch (e) { return []; } }
  function setSaved(list) { try { localStorage.setItem(SAVE_KEY, JSON.stringify(list)); } catch (e) {} syncSaved(); document.dispatchEvent(new CustomEvent("ug:store")); /* account.js follows the list */ }
  function syncSaved() {
    var list = savedList();
    $$("[data-save]").forEach(function (b) {
      var on = list.indexOf(b.dataset.save) > -1, nm = b.dataset.name || "this style";
      b.setAttribute("aria-pressed", String(on));
      b.setAttribute("aria-label", (on ? "Remove " + nm + " from" : "Save " + nm + " to") + " your collection");
      b.title = on ? "Saved · press to remove" : "Save to your collection";
    });
    $$("[data-saved-count]").forEach(function (c) { c.textContent = list.length || ""; c.hidden = !list.length; });
    $$("[data-saved-link]").forEach(function (a) { a.setAttribute("aria-label", "Collection" + (list.length ? " " + list.length + " saved" : "")); });
  }
  window.UGSaved = { list: savedList, set: setSaved, sync: syncSaved };
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-save]"); if (!b) return;
    var list = savedList(), k = b.dataset.save, i = list.indexOf(k), nm = b.dataset.name || "Style";
    if (i > -1) list.splice(i, 1); else list.push(k);
    setSaved(list);
    say(i > -1 ? "Removed " + nm + " from your collection" : "Saved " + nm + " · " + list.length + " in your collection");
    document.dispatchEvent(new CustomEvent("ug:saved", { detail: { key: k, saved: i < 0 } }));
  });
  window.addEventListener("storage", function (e) { if (e.key === SAVE_KEY) syncSaved(); });
  syncSaved();

  /* New: the latest additions on a page wear a badge, for NEW_DAYS days. The date comes from the build (the release a
     component or style first appears in) and the age from the reader's clock, so a badge retires without a rebuild.
     Only the newest date on the page is badged: a page that grew three times in a week marks the last batch. */
  var NEW_DAYS = 7, now = Date.now(), fresh = $$("[data-added]").filter(function (el) {
    var age = now - Date.parse(el.dataset.added + "T00:00:00Z"); return age <= NEW_DAYS * 864e5 && age > -864e5;
  }), latest = fresh.reduce(function (m, el) { return el.dataset.added > m ? el.dataset.added : m; }, "");
  fresh.forEach(function (el) {
    var at = $(".card__name, .ov__name", el); if (!at || el.dataset.added !== latest) return;
    var b = document.createElement("span"); b.className = "new"; b.textContent = "New";
    at.insertAdjacentElement(at.classList.contains("ov__name") ? "afterend" : "beforeend", b);
    el.classList.add("is-new");
  });

  var UG = window.UG; if (!UG) return; /* home page stops here */
  var styles = UG.styles;

  /* filter: a vibe (kept in this browser, so it follows you from page to page), a family on the classic pages, and
     a text filter on name, family and tags */
  var cards = $$(".card[data-id]"), chips = $$(".chip[data-family]"), vchips = $$(".chip[data-vibe]"), search = $(".search input"), shown = $("[data-shown]"), empty = $(".empty"), family = "", vibe = "", q = "";
  function apply() {
    var n = 0;
    cards.forEach(function (c) {
      var ok = (!family || c.dataset.family === family) && (!vibe || c.dataset.vibe === vibe) && (!q || c.dataset.search.indexOf(q) > -1);
      c.hidden = !ok; if (ok) n++;
    });
    if (shown) shown.textContent = n;
    if (empty) empty.hidden = n > 0;
  }
  chips.forEach(function (ch) {
    ch.addEventListener("click", function () {
      family = ch.dataset.family || "";
      chips.forEach(function (o) { o.setAttribute("aria-pressed", String(o === ch)); });
      apply();
    });
  });
  function setVibe(v, keep) {
    /* a vibe this component has no style in shows everything here, and stays chosen for the next page */
    vibe = vchips.some(function (c) { return c.dataset.vibe === v && !c.disabled; }) ? v : "";
    vchips.forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.vibe === vibe)); });
    if (keep) { try { if (v) localStorage.setItem("ug-vibe", v); else localStorage.removeItem("ug-vibe"); } catch (e) {} }
    apply();
  }
  if (vchips.length) {
    vchips.forEach(function (c) { c.addEventListener("click", function () { setVibe(c.dataset.vibe, true); if (window.UGTrack) UGTrack("vibe", c.dataset.vibe || "all"); }); });
    var v0 = ""; try { v0 = localStorage.getItem("ug-vibe") || ""; } catch (e) {}
    if (v0) setVibe(v0, false);
    window.addEventListener("storage", function (e) { if (e.key === "ug-vibe") setVibe(e.newValue || "", false); });
  }
  if (search) {
    var st; search.addEventListener("input", function () { clearTimeout(st); st = setTimeout(function () { q = search.value.trim().toLowerCase(); apply(); }, 80); });
    search.addEventListener("keydown", function (e) { if (e.key === "Escape" && search.value) { search.value = ""; q = ""; apply(); } });
  }

  /* copy buttons on cards */
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copy][data-for]"); if (!b) return;
    var s = styles[b.dataset.for]; if (!s) return;
    var kind = b.dataset.copy, both = kind === "both";  /* both: the markup, then its CSS in a style element, ready to paste into one file */
    copy(both ? s.html + "\n\n<style>\n" + s.css + "\n</style>" : s[kind], function () { flash(b); say((both ? "HTML and CSS" : kind === "html" ? "HTML" : "CSS") + " copied · " + s.name); });
  });

  /* Figma: draw the rendered specimen as SVG; Figma turns pasted SVG code into layers */
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-figma]"); if (!b || !window.UGFigma) return;
    var s = styles[b.dataset.figma], card = b.closest(".card, .insp"), spec = card && card.querySelector(".specimen"); if (!s || !spec) return;
    var svg = "", set = !card.classList.contains("card") ? null : card.dataset.family === "Creative" ? (creativeStates(spec, s) || arrivalStates(spec, s) || pointerStates(spec, s)) : pointerStates(spec, s);
    try { svg = set ? window.UGFigma.toClipboardSet(spec, set) : window.UGFigma.toClipboard(spec, s.name); } catch (err) { try { svg = window.UGFigma.toSVG(spec, s.name); } catch (e2) { svg = ""; } }
    if (!svg) { say("Could not draw " + s.name + " for Figma"); return; }
    copy(svg, function () { flash(b); say("Copied " + s.name + (set && set.motion === "spring" ? (set.variants[0].props.State === "Start" ? " from its first frame to rest, on a spring" : " at rest and chosen, joined by a spring") : set ? " with hover, press and focus" : "") + " · paste on the Figma canvas, or into the Kalai Kit plugin for " + (set ? "an interactive component" : "auto layout")); });
  });

  /* a Creative card at rest and chosen (its first checkbox, radio or fold changed), so the Kalai Kit plugin joins them
     with a click and a spring Smart Animate. The keyframe parts (drops, sparks) can't travel to Figma; the spring
     between the two end states carries the feel. The demo is left as it was, without replaying its motion. */
  function creativeStates(spec, s) {
    if (!window.UGFigma.toClipboardSet) return null;
    var box = spec.parentElement, cb = spec.querySelector('input[type="checkbox"]:not(:disabled)'),
        rd = spec.querySelector('input[type="radio"]:not(:checked):not(:disabled)'), fold = spec.querySelector("details"),
        was = spec.querySelector('input[type="radio"]:checked'), undo = null, variants = [];
    if (cb) { var c0 = cb.checked; undo = function () { cb.checked = c0; }; }
    else if (rd) undo = function () { if (was) was.checked = true; else rd.checked = false; };
    else if (fold) { var o0 = fold.open; undo = function () { fold.open = o0; }; }
    else return null;
    box.classList.add("ug-still");
    try {
      var rest = window.UGFigma.toTree(spec, "State=Rest"); if (!rest) return null;
      if (cb) cb.checked = !cb.checked; else if (rd) rd.checked = true; else fold.open = !fold.open;
      var label = fold && !cb && !rd ? "Open" : "Selected", on = window.UGFigma.toTree(spec, "State=" + label);
      variants = [{ props: { State: "Rest" }, tree: rest }];
      if (on && JSON.stringify(on).replace(/"n":"State=[^"]*"/, "") !== JSON.stringify(rest).replace(/"n":"State=[^"]*"/, "")) variants.push({ props: { State: label }, tree: on });
    } catch (e) { variants = []; }
    finally { undo(); void getComputedStyle(spec).color; box.classList.remove("ug-still"); }
    if (variants.length < 2) return null;
    var dark = ((spec.closest("[data-preview]") || {}).dataset || {}).preview === "dark" || document.documentElement.dataset.theme === "dark";
    return { name: ((s.componentName || window.UG && UG.componentName) ? (s.componentName || UG.componentName) + "/" : "") + s.name, mode: dark ? "dark" : "light",
      description: s.note || "", url: location.origin + location.pathname + "#creative", motion: "spring", variants: variants };
  }

  /* a Creative card whose motion plays as it arrives (fills, counts, drops): its first frame and its end, so the plugin
     plays one into the other on a spring after a moment, and a click plays it again. The motion restarts, each moving
     part is held at its first frame with inline styles while it's drawn, then the card is left as it was. */
  var FRAME = ["opacity", "transform", "translate", "scale", "rotate", "width", "height", "background-color", "color", "border-color", "box-shadow", "inset-inline-start", "inset-block-start"];
  function arrivalStates(spec, s) {
    if (!window.UGFigma.toClipboardSet || !spec.getAnimations) return null;
    var variants = [], held = [];
    try {
      var end = window.UGFigma.toTree(spec, "State=End"); if (!end) return null;
      spec.classList.add("ug-replay"); void spec.offsetWidth; spec.classList.remove("ug-replay");
      var anims = spec.getAnimations({ subtree: true }).filter(function (a) { return a.effect && a.effect.target && !a.effect.pseudoElement && a.animationName; });
      if (!anims.length) return null;
      anims.forEach(function (a) { a.pause(); a.currentTime = (a.effect.getTiming().delay || 0); });
      var els = []; anims.forEach(function (a) { if (els.indexOf(a.effect.target) < 0) els.push(a.effect.target); });
      var frames = els.map(function (el) { var cs = getComputedStyle(el); return FRAME.map(function (p) { return cs.getPropertyValue(p); }); });
      els.forEach(function (el, i) { held.push([el, el.getAttribute("style")]); FRAME.forEach(function (p, j) { el.style.setProperty(p, frames[i][j]); }); });
      var start = window.UGFigma.toTree(spec, "State=Start");
      anims.forEach(function (a) { a.finish(); });
      if (start && JSON.stringify(start).replace(/"n":"State=[^"]*"/, "") !== JSON.stringify(end).replace(/"n":"State=[^"]*"/, ""))
        variants = [{ props: { State: "Start" }, tree: start }, { props: { State: "End" }, tree: end }];
    } catch (e) { variants = []; }
    finally { held.forEach(function (h) { if (h[1] == null) h[0].removeAttribute("style"); else h[0].setAttribute("style", h[1]); }); }
    if (variants.length < 2) return null;
    var dark = ((spec.closest("[data-preview]") || {}).dataset || {}).preview === "dark" || document.documentElement.dataset.theme === "dark";
    return { name: ((s.componentName || window.UG && UG.componentName) ? (s.componentName || UG.componentName) + "/" : "") + s.name, mode: dark ? "dark" : "light",
      description: s.note || "", url: location.origin + location.pathname + "#creative", motion: "spring", variants: variants };
  }

  /* a card's look with its pointer states (forced.css draws them), one variant each, so the Kalai Kit plugin makes
     an interactive component: hover, press and Tab work in a prototype. States that look the same are left out;
     null when only the default differs, and the copy stays a plain auto layout frame. */
  function pointerStates(spec, s) {
    if (!window.UGFigma.toClipboardSet) return null;
    var was = spec.dataset.force, variants = [], seen = [];
    try {
      [["", "Default"], ["hover", "Hover"], ["active", "Pressed"], ["focus", "Focus"]].forEach(function (st) {
        if (st[0]) spec.dataset.force = st[0]; else delete spec.dataset.force;
        var tree = window.UGFigma.toTree(spec, "State=" + st[1]); if (!tree) return;
        var key = JSON.stringify(tree).replace(/"n":"State=[^"]*"/, "");
        if (seen.indexOf(key) > -1) return;
        seen.push(key); variants.push({ props: { State: st[1] }, tree: tree });
      });
    } catch (e) { variants = []; }
    finally { if (was) spec.dataset.force = was; else delete spec.dataset.force; }
    if (variants.length < 2) return null;
    var dark = ((spec.closest("[data-preview]") || {}).dataset || {}).preview === "dark" || document.documentElement.dataset.theme === "dark";
    return { name: ((s.componentName || window.UG && UG.componentName) ? (s.componentName || UG.componentName) + "/" : "") + s.name, mode: dark ? "dark" : "light",
      description: s.note || "", url: location.origin + location.pathname + "#look-" + (spec.closest(".card").dataset.id || ""), variants: variants };
  }

  /* demos never leave the page: a link inside a specimen moves the selection instead of opening /inbox or ?page=5
     (which don't exist here), so you see how the look changes from one item to another. The highlight glides to the
     new item where the browser has view transitions; otherwise the look's own colour transitions play.
     Gallery only: nothing here is in the copied code. */
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");
  function groupOf(a) {
    for (var el = a.parentElement; el && !el.classList.contains("specimen"); el = el.parentElement) {
      if (/^(NAV|UL|OL)$/.test(el.tagName) || el.getAttribute("role") === "tablist") {
        var cur = el.querySelector("[aria-current]");
        if (cur && cur !== a) return { box: el, cur: cur };
      }
    }
    return null;
  }
  function target(a, g) {
    var rel = a.getAttribute("rel");
    if (rel !== "prev" && rel !== "next") return a;
    var links = Array.prototype.filter.call(g.box.querySelectorAll("a[href]"), function (x) { return !x.getAttribute("rel") && x.getAttribute("aria-disabled") !== "true"; });
    var i = links.indexOf(g.cur); if (i < 0) return null;
    return links[i + (rel === "next" ? 1 : -1)] || null;
  }
  function select(g, to) {
    var val = g.cur.getAttribute("aria-current") || "page";
    var swap = function () { g.cur.removeAttribute("aria-current"); to.setAttribute("aria-current", val); };
    if (!document.startViewTransition || (calm && calm.matches)) { swap(); return; }
    g.cur.style.viewTransitionName = "ug-sel";
    var t = document.startViewTransition(function () { g.cur.style.viewTransitionName = ""; swap(); to.style.viewTransitionName = "ug-sel"; });
    t.ready.catch(function () {}); t.finished.then(function () { to.style.viewTransitionName = ""; }, function () { to.style.viewTransitionName = ""; });
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || !a.closest(".specimen")) return;
    e.preventDefault();
    var g = groupOf(a), to = g && target(a, g);
    if (!(to && to.tagName === "A" && g.cur.tagName === "A")) return;
    var pager = g.box.closest('nav[aria-label="Pagination"], nav[class^="pager-"]');
    if (!pager || (calm && calm.matches)) { select(g, to); return; }
    if (pager.classList.contains("ug-busy")) return;
    pager.classList.add("ug-busy"); pager.setAttribute("aria-busy", "true");
    setTimeout(function () { pager.classList.remove("ug-busy"); pager.removeAttribute("aria-busy"); select(g, to); }, 420);
  });

  /* copied code with fixed ids collides when it's pasted twice on one page (labels, aria-controls, menus):
     one line names them. el gets the line, or is hidden when the code has none. */
  window.UGIds = function (el, html) {
    if (!el) return;
    var seen = {}, ids = [], m, re = /\sid="([^"]+)"/g;
    while ((m = re.exec(html || ""))) if (!seen[m[1]]) { seen[m[1]] = 1; ids.push(m[1]); }
    el.textContent = ""; el.hidden = !ids.length; if (!ids.length) return;
    var MAX = 8; el.appendChild(document.createTextNode("Uses ids: "));
    ids.slice(0, MAX).forEach(function (id, i) { if (i) el.appendChild(document.createTextNode(", ")); var c = document.createElement("code"); c.textContent = id; el.appendChild(c); });
    el.appendChild(document.createTextNode((ids.length > MAX ? " and " + (ids.length - MAX) + " more" : "") + ". Rename them if this look appears more than once on a page."));
  };

  /* code dialog */
  var dlg = $(".code"), code = dlg && $("code", dlg), title = dlg && $(".code__title", dlg), note = dlg && $(".code__note", dlg), tabs = dlg ? $$(".code__tab", dlg) : [], copyBtn = dlg && $("[data-copy-active]", dlg), opener = null, current = null, lang = "html";
  function render() {
    if (!current) return;
    code.textContent = window.UGFormats ? UGFormats.get(current, lang) : current[lang];
    var sz = $("[data-code-size]", dlg), n = new Blob([code.textContent]).size;
    if (sz) sz.textContent = lang === "prompt" || lang === "embed" ? "" : n >= 1024 ? (n / 1024).toFixed(1) + " KB" : n + " B";
    tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.lang === lang)); });
  }
  function open(id, from) {
    current = styles[id]; if (!current || !dlg) return;
    var k = String(id).split(":");  /* the collection keys its styles component:id */
    current = Object.assign({}, current, { slug: k.length > 1 ? k[0] : window.UG && UG.component, sid: k.length > 1 ? k[1] : id });
    opener = from; title.textContent = current.name;
    if (current.note) { note.textContent = current.note; note.hidden = false; } else { note.hidden = true; }
    window.UGIds($("[data-code-ids]", dlg), current.html);
    lang = "html"; render();
    if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
    $(".code__pre", dlg).scrollTop = 0;
  }
  function close() { if (!dlg) return; if (dlg.open) dlg.close(); else dlg.removeAttribute("open"); }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-code]"); if (b) open(b.dataset.code, b);
  });
  if (dlg) {
    tabs.forEach(function (t) { t.addEventListener("click", function () { lang = t.dataset.lang; render(); }); });
    dlg.addEventListener("keydown", function (e) {
      if (e.target.getAttribute("role") !== "tab") return;
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        var i = tabs.map(function (t) { return t.dataset.lang; }).indexOf(lang), n = tabs.length;
        lang = tabs[(i + (e.key === "ArrowRight" ? 1 : n - 1)) % n].dataset.lang; render();
        tabs.filter(function (t) { return t.dataset.lang === lang; })[0].focus();
      }
    });
    copyBtn.addEventListener("click", function () { if (!current) return; copy(window.UGFormats ? UGFormats.get(current, lang) : current[lang], function () { flash(copyBtn); say((window.UGFormats ? UGFormats.label[lang] : lang.toUpperCase()) + " copied · " + current.name); }); });
    $("[data-close]", dlg).addEventListener("click", close);
    dlg.addEventListener("click", function (e) { if (e.target === dlg) close(); }); /* click on the backdrop */
    dlg.addEventListener("close", function () { if (opener && document.contains(opener)) opener.focus(); });
  }

  /* keyboard: "/" focuses the filter, like most catalogues */
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && search && !e.target.closest("input, textarea, [contenteditable]") && !(dlg && dlg.open)) { e.preventDefault(); search.focus(); }
  });

  /* dialogs drawn open on the page: their method="dialog" buttons would close them, so the specimen stays put */
  document.addEventListener("submit", function (e) { if (e.target.closest(".specimen")) e.preventDefault(); }, true);
})();

/* Usage: which components you open and copy from, counted in this browser's localStorage only. Nothing is sent
   anywhere. The overview page shows it, with a button to clear it. */
(function () {
  "use strict";
  var KEY = "ug-usage", slug = window.UG && UG.component;
  try { if (window.top !== window) slug = null; } catch (e) { slug = null; }  /* a page inside a frame isn't a visit */
  function read() { try { var u = JSON.parse(localStorage.getItem(KEY) || "{}"); return { v: u.v || {}, c: u.c || {}, r: Array.isArray(u.r) ? u.r : [] }; } catch (e) { return { v: {}, c: {}, r: [] }; } }
  function bump(kind) { if (!slug) return; var u = read(); u[kind][slug] = (u[kind][slug] || 0) + 1;
    if (kind === "v") { u.r = [slug].concat(u.r.filter(function (k) { return k !== slug; })).slice(0, 8); }  /* most recent first */
    try { localStorage.setItem(KEY, JSON.stringify(u)); } catch (e) {} }
  if (slug && document.querySelector("main[data-component]")) bump("v");
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("[data-copy], [data-figma], [data-figma-set], [data-copy-active], [data-pg-copy]")) bump("c");
  }, true);
  window.UGUsage = { read: read, clear: function () { try { localStorage.removeItem(KEY); } catch (e) {} } };
})();

/* the frame: on narrow screens Menu opens the sections and the component list as a sheet; on wide ones the
   list scrolls to the page you're on. Gallery only. */
(function () {
  "use strict";
  var btn = document.querySelector("[data-menu]"), side = document.getElementById("ug-side"), scrim = document.querySelector("[data-menu-scrim]");
  var main = document.querySelector(".shell__main"), foot = document.querySelector(".foot"), root = document.documentElement;
  var narrow = window.matchMedia("(max-width: 1023px)");
  function set(open, back) {
    if (!btn || !side) return;
    root.classList.toggle("ug-menu", open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    btn.querySelector("span").textContent = open ? "Close" : "Menu";
    if (scrim) scrim.hidden = !open;
    [main, foot].forEach(function (el) { if (el) el.inert = open; });
    if (open) { side.scrollTop = 0; var first = side.querySelector("a"); if (first) first.focus(); }
    else if (back) btn.focus();
  }
  if (btn) btn.addEventListener("click", function () { set(btn.getAttribute("aria-expanded") !== "true", true); });
  if (scrim) scrim.addEventListener("click", function () { set(false, true); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && root.classList.contains("ug-menu")) { e.preventDefault(); set(false, true); } });
  /* a hash link inside the page (Mascots' Sunny / Puppy) doesn't reload: close the sheet */
  if (side) side.addEventListener("click", function (e) { if (e.target.closest && e.target.closest("a[href]")) set(false, false); });
  var onChange = function () { if (!narrow.matches && root.classList.contains("ug-menu")) set(false, false); };
  if (narrow.addEventListener) narrow.addEventListener("change", onChange); else if (narrow.addListener) narrow.addListener(onChange);
  /* wide: keep the current component in view in the long list */
  var list = side && side.querySelector(".side__nav"), here = list && list.querySelector("[aria-current]");
  if (here && !narrow.matches) {
    /* the list used to scroll on its own; since the calm frame the whole column does. With every group open (Index) the
       page you're on can be far down the list, so scroll whichever of the two overflows */
    var box = list.scrollHeight > list.clientHeight + 1 ? list : side;
    var lr = box.getBoundingClientRect(), hr = here.getBoundingClientRect();
    if (hr.bottom > lr.bottom - 24 || hr.top < lr.top) box.scrollTop += hr.top - lr.top - lr.height / 2 + hr.height / 2;
  }
})();

/* The column's list of a page's parts (templates, tokens, releases): the part being read is marked as the page scrolls. */
(function () {
  "use strict";
  var links = Array.prototype.slice.call(document.querySelectorAll('[data-side-own] a[href^="#"]:not([data-side-cat]):not([href="#main"])'));
  var parts = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); }), top = document.querySelector('[data-side-own] a[href="#main"]'), due = 0, held = null;
  if (!links.length || !parts.every(Boolean)) return;
  function show(at) {
    links.forEach(function (a, i) { if (i === at) a.setAttribute("aria-current", top ? "page" : "location"); else a.removeAttribute("aria-current"); });
    if (top) { if (at < 0) top.setAttribute("aria-current", "page"); else top.removeAttribute("aria-current"); }
  }
  function read() {
    due = 0; var at = -1;
    if (held !== null) return show(held);
    parts.forEach(function (p, i) { if (p.getBoundingClientRect().top < 180) at = i; });
    show(at);
  }
  /* a part too near the end to reach the top is still the one that was asked for, until the reader scrolls on */
  links.forEach(function (a, i) { a.addEventListener("click", function () { held = i; show(i); }); });
  if (top) top.addEventListener("click", function (e) { e.preventDefault(); held = null; scrollTo({ top: 0, behavior: "instant" }); history.replaceState(null, "", location.pathname + location.search); });
  ["wheel", "touchmove", "keydown"].forEach(function (k) { addEventListener(k, function () { held = null; }, { passive: true }); });
  addEventListener("scroll", function () { if (!due) due = requestAnimationFrame(read); }, { passive: true });
  read();
})();
