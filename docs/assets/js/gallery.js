/* UI Gallery · frame behaviour: theme, filter, copy, code dialog. No dependencies. */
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

  /* the collection: "slug:id" keys in this browser, shown as pressed stars and a count in the sidebar */
  var SAVE_KEY = "ug-saved";
  function savedList() { try { var v = JSON.parse(localStorage.getItem(SAVE_KEY) || "[]"); return Array.isArray(v) ? v.filter(function (k) { return typeof k === "string"; }) : []; } catch (e) { return []; } }
  function setSaved(list) { try { localStorage.setItem(SAVE_KEY, JSON.stringify(list)); } catch (e) {} syncSaved(); }
  function syncSaved() {
    var list = savedList();
    $$("[data-save]").forEach(function (b) {
      var on = list.indexOf(b.dataset.save) > -1, nm = b.dataset.name || "this style";
      b.setAttribute("aria-pressed", String(on));
      b.setAttribute("aria-label", (on ? "Remove " + nm + " from" : "Save " + nm + " to") + " your collection");
      b.title = on ? "Saved · press to remove" : "Save to your collection";
    });
    $$("[data-saved-count]").forEach(function (c) { c.textContent = list.length; c.hidden = !list.length; });
    $$("[data-saved-link]").forEach(function (a) { a.setAttribute("aria-label", "Your collection" + (list.length ? ", " + list.length + " saved" : "")); });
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

  var UG = window.UG; if (!UG) return; /* home page stops here */
  var styles = UG.styles;

  /* filter: one family at a time, plus a text filter on name, family and tags */
  var cards = $$(".card[data-id]"), chips = $$(".chip"), search = $(".search input"), shown = $("[data-shown]"), empty = $(".empty"), family = "", q = "";
  function apply() {
    var n = 0;
    cards.forEach(function (c) {
      var ok = (!family || c.dataset.family === family) && (!q || c.dataset.search.indexOf(q) > -1);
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
  if (search) {
    var st; search.addEventListener("input", function () { clearTimeout(st); st = setTimeout(function () { q = search.value.trim().toLowerCase(); apply(); }, 80); });
    search.addEventListener("keydown", function (e) { if (e.key === "Escape" && search.value) { search.value = ""; q = ""; apply(); } });
  }

  /* copy buttons on cards */
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copy][data-for]"); if (!b) return;
    var s = styles[b.dataset.for]; if (!s) return;
    var kind = b.dataset.copy;
    copy(s[kind], function () { flash(b); say((kind === "html" ? "HTML" : "CSS") + " copied · " + s.name); });
  });

  /* Figma: draw the rendered specimen as SVG; Figma turns pasted SVG code into layers */
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-figma]"); if (!b || !window.UGFigma) return;
    var s = styles[b.dataset.figma], card = b.closest(".card, .insp"), spec = card && card.querySelector(".specimen"); if (!s || !spec) return;
    var svg = "", set = card.classList.contains("card") ? pointerStates(spec, s) : null;
    try { svg = set ? window.UGFigma.toClipboardSet(spec, set) : window.UGFigma.toClipboard(spec, s.name); } catch (err) { try { svg = window.UGFigma.toSVG(spec, s.name); } catch (e2) { svg = ""; } }
    if (!svg) { say("Could not draw " + s.name + " for Figma"); return; }
    copy(svg, function () { flash(b); say("Copied " + s.name + (set ? " with hover, press and focus" : "") + " · paste on the Figma canvas, or into the UI Gallery plugin for " + (set ? "an interactive component" : "auto layout")); });
  });

  /* a card's look with its pointer states (forced.css draws them), one variant each, so the UI Gallery plugin makes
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

  /* code dialog */
  var dlg = $(".code"), code = dlg && $("code", dlg), title = dlg && $(".code__title", dlg), note = dlg && $(".code__note", dlg), tabs = dlg ? $$(".code__tab", dlg) : [], copyBtn = dlg && $("[data-copy-active]", dlg), opener = null, current = null, lang = "html";
  function render() {
    if (!current) return;
    code.textContent = window.UGFormats ? UGFormats.get(current, lang) : current[lang];
    tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.lang === lang)); });
  }
  function open(id, from) {
    current = styles[id]; if (!current || !dlg) return;
    opener = from; title.textContent = current.name;
    if (current.note) { note.textContent = current.note; note.hidden = false; } else { note.hidden = true; }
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
