/* UI Gallery · complete component pages. No dependencies.
   - Section tabs (Styles, States, Edge cases, Guidelines) follow the URL hash, so links and the back
     button work; an anchor inside a panel (#anatomy, #edge-rtl, #patterns) opens its panel first.
     Without JavaScript every panel shows, one after the other.
   - Styles opens on a grid of looks and patterns. A look card opens the Inspector for that look
     (#look-<id>); All styles, Esc or the back button return to the grid with focus on that card.
   - One preview switch sets the state of every look. Copy, Figma and Code take what the card shows.
   - Edge cases redraw in the chosen look.
   - Anatomy: pointing at a part in the list outlines it on the example. */
(function () {
  "use strict";
  var UG = window.UG; if (!UG || !UG.inspect) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* as demo() in tools/build.py: dialogs drawn open in place, no autofocus, headings out of the page outline */
  function asDemo(html) {
    return html.replace(/<dialog\b/g, "<dialog open").replace(/ autofocus(?=[\s>])/g, "").replace(/<h([1-6])\b/g, '<h$1 role="presentation"');
  }

  function show(canvas, tpl) {
    var spec = $(".specimen", canvas);
    spec.innerHTML = tpl.innerHTML;
    if (tpl.dataset.force) spec.dataset.force = tpl.dataset.force; else delete spec.dataset.force;
    rewire();
  }
  /* redrawn specimens are new elements: let the component's script (tabs.js) wire them as it does on load */
  function rewire() { if (window.UGTabs) UGTabs.init(); if (window.UGMenu) UGMenu.init(); if (window.UGTooltip) UGTooltip.init(); if (window.UGSelect) UGSelect.init(); if (window.UGPalette) UGPalette.init(); if (window.UGTree) UGTree.init(); if (window.UGDatepicker) UGDatepicker.init(); }

  /* ---- grid first: a look card opens the Inspector in place */
  var grid = $("[data-styles-grid]"), view = $("[data-insp-view]"), lastLook = "";
  var openLook = function (id) {
    if (!view) return;
    var r = $('input[name="insp-look"]');
    if (r && r.value !== id) { r.value = id; r.dispatchEvent(new Event("change", { bubbles: true })); }
    var was = view.hidden; grid.hidden = true; view.hidden = false; lastLook = id;
    if (was) { var t = $("[data-insp-title]"); if (t) { t.focus({ preventScroll: true }); } var bar = $(".ctabs"); if (bar) window.scrollTo(0, bar.getBoundingClientRect().top + window.scrollY); }
  };
  var closeLook = function () {
    if (!view || !grid) return;
    var was = !view.hidden; view.hidden = true; grid.hidden = false;
    if (was && lastLook) { var a = $('[data-open-look="' + lastLook + '"]'); if (a) { a.focus({ preventScroll: true }); a.closest(".card").scrollIntoView({ block: "center" }); } }
  };
  if (grid && view) {
    view.hidden = true;
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-open-look]");
      if (a && !e.metaKey && !e.ctrlKey && !e.shiftKey) { e.preventDefault(); history.pushState(null, "", a.getAttribute("href")); openLook(a.dataset.openLook); return; }
      var back = e.target.closest("[data-insp-back]");
      if (back) { e.preventDefault(); history.pushState(null, "", "#styles"); closeLook(); }
    });
    /* Esc returns to the grid, unless it belongs to a field or to the live preview (tooltips, menus and dialogs close on Esc) */
    view.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || e.defaultPrevented) return;
      if (e.target.matches('input[type="search"], input[type="text"], select, textarea') || e.target.closest(".insp__spec")) return;
      e.preventDefault(); history.pushState(null, "", "#styles"); closeLook();
    });
  }

  /* ---- tabs */
  var tabs = $$(".ctab"), panels = $$(".panel"), main = $(".page--complete");
  if (tabs.length && panels.length) {
    main.classList.add("is-tabbed");
    var select = function (id, target) {
      tabs.forEach(function (t) { if (t.dataset.tab === id) t.setAttribute("aria-current", "page"); else t.removeAttribute("aria-current"); });
      panels.forEach(function (p) { p.hidden = p.id !== id; });
      var el = target && target !== id && document.getElementById(target);
      if (el) el.scrollIntoView({ block: "start" });
    };
    var route = function () {
      var hash = decodeURIComponent(location.hash.slice(1)), el = hash && document.getElementById(hash);
      var look = /^look-/.test(hash) && hash.slice(5);
      if (look && UG.inspect.looks[look]) { select("styles"); openLook(look); return; }
      closeLook();
      var panel = el && (el.classList.contains("panel") ? el : el.closest(".panel"));
      if (panel) select(panel.id, hash); else select(panels[0].id);
    };
    tabs.forEach(function (t) {
      t.addEventListener("click", function (e) {
        e.preventDefault();
        if (location.hash !== "#" + t.dataset.tab) history.pushState(null, "", "#" + t.dataset.tab);
        select(t.dataset.tab);
        var bar = $(".ctabs"); if (bar && bar.getBoundingClientRect().top < 1) bar.scrollIntoView({ block: "start" });
      });
    });
    window.addEventListener("hashchange", route);
    window.addEventListener("popstate", route);
    route();
  }

  /* ---- Inspector: look, state, content and parts re-render the one field; copy takes what it shows */
  var insp = $("[data-insp]"), I = UG.inspect, R = insp && I && window.UGRender && UGRender[UG.component];
  if (R) {
    R = R(I.model);
    var spec = $(".insp__spec", insp), canvas = $(".insp__canvas", insp);
    var looks = {}; I.model.looks.forEach(function (L) { looks[L.id] = L; });
    var val = function (name) { var r = $('input[name="' + name + '"]:is(:checked, [type="hidden"])', insp); return r ? r.value : ""; };
    var draw = function () {
      var look = val("insp-look"), state = val("insp-state"), content = $("#insp-content", insp).value;
      var parts = $$('input[name="insp-part"]:checked', insp).map(function (c) { return c.value; });
      var st = I.states[state] || { m: {} }, ctl = {};
      Object.keys(I.controls || {}).forEach(function (k) { Object.assign(ctl, I.controls[k][val("insp-ctl-" + k)] || {}); });
      var html = R.render(looks[look], R.compose(I.content[content], st.m, parts, ctl));
      spec.innerHTML = asDemo(html);
      if (st.force) spec.dataset.force = st.force; else delete spec.dataset.force;
      /* the clear button hides while the field is empty, as input.js does on a real page */
      $$('[data-ug="clear"]', spec).forEach(function (b) { var f = b.parentElement.querySelector("input, textarea"); b.hidden = !(f && f.value); });
      var key = "insp-" + look;
      UG.styles[key] = Object.assign({}, UG.styles[look], { html: html });
      $$("[data-for], [data-figma], [data-code]", insp).forEach(function (b) {
        ["for", "figma", "code"].forEach(function (k) { if (b.dataset[k] !== undefined) b.dataset[k] = key; });
      });
      $("[data-insp-name]", insp).textContent = I.looks[look].name;
      var sv = $("[data-save]", insp); if (sv) { sv.dataset.save = UG.component + ":" + look; sv.dataset.name = I.looks[look].name; if (window.UGSaved) UGSaved.sync(); }
      $$("[data-label]", insp).forEach(function (b) { b.setAttribute("aria-label", b.dataset.label.replace("%s", I.looks[look].name)); });
      var fam = $("[data-insp-fam]", insp); fam.textContent = I.looks[look].family; fam.hidden = I.looks[look].family === I.looks[look].name;
      var note = $("[data-insp-note]", insp);
      /* the note shows only when a part that needs the script is on and the code really uses it (Select all draws nothing for radios) */
      if (note) note.hidden = !((I.jsParts || []).some(function (p) { return p === "*" || parts.indexOf(p) > -1; }) && html.indexOf("data-ug=") > -1);
      rewire();
      showCode();
    };
    /* Figma component: every state of the look as it's set up now, one variant each, for the UI Gallery plugin */
    var setBtn = $("[data-figma-set]", insp);
    if (setBtn) setBtn.addEventListener("click", function () {
      if (!window.UGFigma || !window.UGCopy) return;
      var look = val("insp-look"), radios = $$('input[name="insp-state"]', insp), was = radios.filter(function (r) { return r.checked; })[0];
      var L = I.looks[look], name = (UG.componentName ? UG.componentName + "/" : "") + L.name, variants = [];
      try {
        radios.forEach(function (r) {
          r.checked = true; draw();
          var label = r.nextElementSibling ? r.nextElementSibling.textContent.trim() : r.value;
          var tree = UGFigma.toTree(spec, "State=" + label);
          if (tree) variants.push({ props: { State: label }, tree: tree });
        });
      } finally { if (was) { was.checked = true; draw(); } }
      if (!variants.length) { UGCopy.say("Could not draw " + L.name + " for Figma"); return; }
      var dark = (canvas.dataset.preview || document.documentElement.dataset.theme) === "dark";
      var note = (UG.styles[look] && UG.styles[look].note) || "";
      var svg = UGFigma.toClipboardSet(spec, {
        name: name, mode: dark ? "dark" : "light",
        description: [note, UG.componentBlurb || ""].filter(Boolean).join(" "),
        url: location.origin + location.pathname + "#look-" + look, variants: variants
      });
      if (!svg) { UGCopy.say("Could not draw " + L.name + " for Figma"); return; }
      UGCopy.copy(svg, function () { UGCopy.flash(setBtn); UGCopy.say("Copied " + L.name + " with " + variants.length + " states · paste into the UI Gallery plugin"); });
    });
    /* live code under the canvas: always exactly what the copy buttons copy */
    var codeEl = $("[data-insp-code]", insp), ctabs = $$(".insp__tabs [role=tab]", insp), lang = "html";
    var showCode = function () {
      var s = UG.styles["insp-" + val("insp-look")]; if (!s) return;
      codeEl.textContent = window.UGFormats ? UGFormats.get(s, lang) : (lang === "css" ? s.css : s.html);
      ctabs.forEach(function (t) { var on = t.dataset.lang === lang; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1; });
      $("#insp-code", insp).setAttribute("aria-labelledby", "insp-tab-" + lang);
    };
    ctabs.forEach(function (t) {
      t.addEventListener("click", function () { lang = t.dataset.lang; showCode(); });
      t.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        e.preventDefault();
        var i = ctabs.map(function (x) { return x.dataset.lang; }).indexOf(lang), n = ctabs.length;
        lang = ctabs[(i + (e.key === "ArrowRight" ? 1 : n - 1)) % n].dataset.lang; showCode();
        ctabs.filter(function (x) { return x.dataset.lang === lang; })[0].focus();
      });
    });
    var codeCopy = $("[data-insp-copy]", insp);
    if (codeCopy) codeCopy.addEventListener("click", function () {
      var s = UG.styles["insp-" + val("insp-look")]; if (!s || !window.UGCopy) return;
      UGCopy.copy(codeEl.textContent, function () { UGCopy.flash(codeCopy); UGCopy.say((window.UGFormats ? UGFormats.label[lang] : lang) + " copied · " + s.name); });
    });
    insp.addEventListener("change", function (e) { if (e.target.closest(".insp__panel, .insp__dock")) draw(); });
    /* canvas only: preview the field on the other theme, or at another width, without touching the page */
    var setSeg = function (attr, v) { $$("[" + attr + "]", insp).forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute(attr) === v)); }); };
    var siteTheme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
    setSeg("data-canvas-theme", siteTheme);
    insp.addEventListener("click", function (e) {
      var t = e.target.closest("[data-canvas-theme]"), w = e.target.closest("[data-canvas-width]");
      if (t) { canvas.dataset.preview = t.dataset.canvasTheme; setSeg("data-canvas-theme", t.dataset.canvasTheme); }
      if (w) { canvas.dataset.width = w.dataset.canvasWidth; setSeg("data-canvas-width", w.dataset.canvasWidth); }
    });
    /* the site theme switch resets the canvas to match */
    new MutationObserver(function () {
      siteTheme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
      delete canvas.dataset.preview; setSeg("data-canvas-theme", siteTheme);
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    draw();
  }

  /* ---- edge cases in any look */
  var pick = $("[data-edge-look]");
  if (pick) pick.addEventListener("change", function () {
    $$(".edge__demo").forEach(function (canvas) {
      var tpl = $('template[data-look="' + pick.value + '"]', canvas); if (tpl) show(canvas, tpl);
    });
  });

  /* ---- anatomy: outline the part you point at */
  var demo = $(".anat__demo"), mark = demo && $(".anat__mark", demo);
  if (demo && mark) {
    var pre = demo.dataset.prefix;
    var outline = function (li) {
      var part = li && demo.querySelector("." + pre + li.dataset.part);
      $$(".anat__list li").forEach(function (x) { x.classList.toggle("is-on", x === li && !!part); });
      if (!part) { mark.hidden = true; $$(".anat__pin", demo).forEach(function (p) { p.classList.remove("is-on"); }); return; }
      var a = demo.getBoundingClientRect(), b = part.getBoundingClientRect();
      mark.style.cssText = "left:" + (b.left - a.left - 3) + "px;top:" + (b.top - a.top - 3) + "px;width:" + (b.width + 6) + "px;height:" + (b.height + 6) + "px";
      mark.dataset.n = $(".anat__n", li).textContent;
      $$(".anat__pin", demo).forEach(function (p) { p.classList.toggle("is-on", p.dataset.n === mark.dataset.n); });
      mark.hidden = false;
    };
    $$(".anat__list li").forEach(function (li) { li.addEventListener("mouseenter", function () { outline(li); }); });
    $(".anat__list").addEventListener("mouseleave", function () { outline(null); });
    /* numbered pins on the demo, so the list and the field read together without hovering.
       Parts inside the box get a pin above it; the rest sit beside their part. */
    var pins = $(".anat__pins", demo), lis = $$(".anat__list li");
    var SIDE = JSON.parse(demo.dataset.sides || "{}"), PICK = JSON.parse(demo.dataset.pick || "{}"), BOX = demo.dataset.box || "";
    var place = function () {
      var a = demo.getBoundingClientRect(); if (!a.width) return;
      pins.textContent = "";
      lis.forEach(function (li) {
        var n = $(".anat__n", li).textContent, side = SIDE[li.dataset.part] || "top";
        /* every visible match gets a pin, or only the one the model picks (one tab of four, not all four) */
        var parts = $$("." + pre + li.dataset.part, demo).filter(function (p) { return p.getClientRects().length; });
        if (PICK[li.dataset.part] !== undefined) parts = parts.slice(PICK[li.dataset.part], PICK[li.dataset.part] + 1);
        parts.forEach(function (part) {
          var b = part.getBoundingClientRect(), box = part.closest("." + pre + BOX) || part, c = box.getBoundingClientRect();
          var x = side === "left" ? b.left - 22 : side === "right" ? b.right + 6 : b.left + b.width / 2 - 8;
          var y = side === "top" ? c.top - 22 : b.top + b.height / 2 - 8;
          var pin = document.createElement("span");
          pin.className = "anat__pin"; pin.textContent = n; pin.dataset.n = n;
          pin.style.left = (x - a.left) + "px"; pin.style.top = (y - a.top) + "px";
          pin.addEventListener("mouseenter", function () { outline(li); });
          pin.addEventListener("mouseleave", function () { outline(null); });
          pins.appendChild(pin);
        });
      });
    };
    if (window.ResizeObserver) new ResizeObserver(place).observe(demo);
    if (document.fonts) document.fonts.ready.then(place);
    place();
  }
})();
