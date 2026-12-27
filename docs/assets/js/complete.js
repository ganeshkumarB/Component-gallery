/* Kalai Kit · complete component pages. No dependencies.
   - Four tabs: Styles (every look, pattern, Creative and Spotlight style on one grid), States, Edge cases and
     Guidelines. One shows at a time. With a style open, all four are about that style (#look-solid/states). The URL hash still leads everywhere: #states, #edge-rtl, #anatomy and
     #pattern-<id> pick the tab they sit in and scroll there, so links, search and the back button work.
     Without JavaScript the four stack on one page, each under its heading.
   - A look's tile opens the Inspector for that look (#look-<id>); All styles, Esc or the back button return
     to the grid with focus on that tile. A pattern, Creative or Spotlight style opens the same view from its
     name row (#style-<id>): its markup is fixed, so the view offers its states, words, code and variables.
   - Notes shows what each style is for; the choice is kept.
   - Edge cases redraw in the chosen look.
   - Anatomy: pointing at a part in the list outlines it on the example. */
/* Gallery demos of coachmark.js may store "don't show tips again" (coachmark-off:<id>); clear it so a demo never stays hidden here. */
try { for (var ck = localStorage.length - 1; ck >= 0; ck--) { var kk = localStorage.key(ck); if (kk && kk.indexOf("coachmark-off:") === 0) localStorage.removeItem(kk); } } catch (e) {}

(function () {
  "use strict";
  var UG = window.UG; if (!UG || !UG.inspect) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* as demo() in tools/build.py: dialogs drawn open in place, no autofocus, headings out of the page outline */
  function asDemo(html) {
    return html.replace(/<dialog\b/g, "<dialog open").replace(/ autofocus(?=[\s>])/g, "").replace(/<h([1-6])\b/g, '<h$1 role="presentation"');
  }

  /* FG-24A: an edge case or the anatomy in another look, drawn on demand by the component's renderer (check.py holds
     it to render(), case by case), not shipped as a template of every case in every look. Ids and field names get a
     suffix, as in States, so every drawing is unique on the page. */
  var RD = null, LOOKDATA = {}, lkN = 0;
  function redraw(canvas, id, ms) {
    ready();
    var L = LOOKDATA[id], spec = $(".specimen", canvas); if (!RD || !L || !spec) return false;
    lkN++;
    spec.innerHTML = ms.map(function (m, i) { return asDemo(scopeIds(RD.render(L, m), "lk" + lkN + "-" + i)); }).join("");
    delete spec.dataset.force;
    rewire();
    announce();
    return true;
  }
  /* new specimens on the page: demos.js wires their count-ups and typing, as it does for those there at load */
  function announce() { document.dispatchEvent(new CustomEvent("ug:drawn")); }
  /* FG-24B: States holds one look's row, picked like Edge cases; the sweep (window.__ugAllStates) gets every look's row.
     Each cell as complete.py draws it: the state's content in the look, forced into its state where it has one. */
  function stateRow(id) {
    var I0 = UG.inspect, L = LOOKDATA[id], meta = I0 && I0.looks && I0.looks[id]; if (!RD || !L || !meta) return null;
    var tr = document.createElement("tr"), th = document.createElement("th"); th.scope = "row"; th.textContent = meta.name; tr.appendChild(th);
    lkN++;
    Object.keys(I0.states).forEach(function (k, i) {
      var st = I0.states[k], td = document.createElement("td");
      td.innerHTML = '<div class="canvas canvas--cell"><div class="specimen"' + (st.force ? ' data-force="' + st.force + '"' : "") + "></div></div>";
      $(".specimen", td).innerHTML = asDemo(scopeIds(RD.render(L, st.m), "sr" + lkN + "-" + i));
      tr.appendChild(td);
    });
    return tr;
  }
  function drawStateRows(ids) {
    var body = $("#states .matrix tbody"); if (!body || !ready()) return false;
    var rows = ids.map(stateRow).filter(Boolean); if (!rows.length) return false;
    body.textContent = ""; rows.forEach(function (r) { body.appendChild(r); });
    rewire();
    announce();
    return true;
  }
  function ready() {
    var I0 = UG.inspect;
    if (!RD && I0 && I0.model && window.UGRender && UGRender[UG.component]) {
      RD = UGRender[UG.component](I0.model);
      I0.model.looks.forEach(function (L) { LOOKDATA[L.id] = L; });
    }
    return !!RD;
  }
  /* the hover cursor's loading demo (demos.js) for a look whose row isn't on the page: that look's cells, in column order */
  UG.stateCells = function (name) {
    var I0 = UG.inspect, id = I0 && I0.looks && Object.keys(I0.looks).filter(function (k) { return I0.looks[k].name === name && LOOKDATA[k]; })[0];
    if (!id && ready()) id = Object.keys(I0.looks).filter(function (k) { return I0.looks[k].name === name && LOOKDATA[k]; })[0];
    var tr = id && stateRow(id); return tr ? [].slice.call(tr.cells, 1).map(function (td) { return $(".specimen", td).innerHTML; }) : null;
  };
  /* redrawn specimens are new elements: let the component's script (tabs.js) wire them as it does on load */
  function rewire() { if (window.UGTabs) UGTabs.init(); if (window.UGMenu) UGMenu.init(); if (window.UGTooltip) UGTooltip.init(); if (window.UGSelect) UGSelect.init(); if (window.UGPalette) UGPalette.init(); if (window.UGTree) UGTree.init(); if (window.UGDatepicker) UGDatepicker.init(); if (window.UGTime) UGTime.init(); if (window.UGCalendar) UGCalendar.init(); if (window.UGToolbar) UGToolbar.init(); }

  /* ---- grid first: a card opens that style. While one is open the four tabs are about it alone: its preview,
     its states, its edge cases and its notes. All styles, or Esc, goes back to the grid and to the whole component. */
  var pg = $(".page--complete"), grid = $("[data-styles-grid]"), view = $("[data-insp-view]"), bar = $("[data-tabsbar]"), lastLook = "";
  var openLook = function (id, quiet) {
    if (!view) return;
    var r = $('input[name="insp-look"]');
    if (r && r.value !== id) { r.value = id; r.dispatchEvent(new Event("change", { bubbles: true })); }
    var was = view.hidden; grid.hidden = true; view.hidden = false; lastLook = id;
    scope(id);
    if (was && !quiet) { var t = $("[data-insp-title]"); if (t) { t.focus({ preventScroll: true }); } window.scrollTo(0, 0); }  /* the page head is hidden while a look is open, so the top of the page is the playground; scrolling the sticky tab bar into view left the toolbar under it */
  };
  /* playground: the component list can step aside for a wider canvas (kept in this browser) */
  (function () {
    var tg = $("[data-side-toggle]"), lab = $("[data-side-label]"); if (!tg) return;
    function set(off, quiet) {
      document.documentElement.classList.toggle("side-off", off);
      tg.setAttribute("aria-expanded", String(!off));
      if (lab) lab.textContent = off ? "Show component list" : "Hide component list";
      try { localStorage.setItem("ug-side-off", off ? "1" : ""); } catch (e) {}
      if (!quiet) window.dispatchEvent(new Event("resize"));
    }
    var off0 = false; try { off0 = localStorage.getItem("ug-side-off") === "1"; } catch (e) {}
    set(off0, true);
    tg.addEventListener("click", function () { set(tg.getAttribute("aria-expanded") === "true"); });
  })();
  var closeLook = function (quiet) {
    if (!view || !grid) return;
    var was = !view.hidden; view.hidden = true; grid.hidden = false;
    scope("");
    if (was && lastLook && !quiet) { var a = $('[data-open-look="' + lastLook + '"]') || $('[data-grow="' + lastLook + '"]'); if (a) { a.focus({ preventScroll: true }); a.closest(".card").scrollIntoView({ block: "center" }); } }
  };
  var toGrid = function () { history.pushState(null, "", location.pathname + location.search); setTab("looks"); closeLook(); };
  if (grid && view) {
    view.hidden = true;
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-open-look]");
      if (a && !e.metaKey && !e.ctrlKey && !e.shiftKey) { e.preventDefault(); history.pushState(null, "", a.getAttribute("href")); route(); return; }
      if (e.target.closest("[data-insp-back]")) { e.preventDefault(); toGrid(); }
    });
    /* Esc returns to the grid from any tab, unless it belongs to a field, a menu or a live preview (tooltips, menus and dialogs close on Esc) */
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || e.defaultPrevented || view.hidden) return;
      if (e.target !== document.body && !(pg && pg.contains(e.target))) return;  /* the search box, the theme panel and the menu keep their own Esc */
      if (e.target.matches('input[type="search"], input[type="text"], select, textarea') || e.target.closest(".specimen, [data-menu], dialog")) return;
      e.preventDefault(); toGrid();
    });
  }

  /* ---- tabs: Styles, States, Edge cases and Guidelines show one at a time, with a style open or not. data-tab on the
     page picks the panel (gallery.css); a small script in the page sets it before the first paint, and this keeps it in step. */
  var jump = $("[data-jump]"), tabs = jump ? $$("a", jump) : [], TABS = tabs.map(function (t) { return t.dataset.tab; });
  /* the sweep's page shows every panel at once, so what a tab hides from a visitor is still measured */
  if (window.__ugAllStates) document.documentElement.classList.add("ug-all");
  if (jump) {
    jump.setAttribute("role", "tablist");
    tabs.forEach(function (t) {
      var id = t.dataset.tab, p = document.getElementById(id);
      t.id = "tab-" + id; t.setAttribute("role", "tab"); t.setAttribute("aria-controls", id);
      if (p) { p.setAttribute("role", "tabpanel"); p.setAttribute("aria-labelledby", t.id); }
    });
  }
  var setTab = function (id) {
    if (pg) pg.dataset.tab = id;
    tabs.forEach(function (t) { var on = t.dataset.tab === id; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1; });
  };

  /* ---- the tabs follow the open style. #look-solid is its preview; #look-solid/states, /edges and /guidelines
     are the other three, about that style. With none open (#states and the rest) they cover the whole component. */
  var LOOKS = (UG.inspect && UG.inspect.looks) || {}, FIXED = (UG.inspect && UG.inspect.free) || {}, scoped = "";
  var hashFor = function (id, tab) { return "#" + (id ? (FIXED[id] ? "style-" : "look-") + id + (tab === "looks" ? "" : "/" + tab) : tab); };
  /* a snippet drawn several times on one page: its ids, the references to them and its field names get a suffix */
  var scopeIds = function (html, tag) {
    var ids = {}, m, re = /\sid="([^"]+)"/g;
    while ((m = re.exec(html))) ids[m[1]] = 1;
    /* the tag goes in front, so an id keeps its ending: toolbar.js finds its More button by aria-controls$="-more" */
    var nw = function (i) { return ids[i] ? tag + "--" + i : i; };
    /* a submit button's name is the key its value is sent under (name="consent"), not a group: it keeps it */
    return html.replace(/<([a-z][\w-]*)\b[^>]*>/gi, function (el, name) {
        return name.toLowerCase() === "button" ? el : el.replace(/(\sname=")([^"]+)(")/, function (_, a, b, c) { return a + b + "--" + tag + c; }); })
      .replace(/(\sid=")([^"]+)(")/g, function (_, a, b, c) { return a + nw(b) + c; })
      .replace(/(\s(?:for|aria-labelledby|aria-describedby|aria-controls|aria-activedescendant|aria-owns|aria-errormessage|aria-details|aria-flowto|list|form|headers|popovertarget|commandfor|data-option)=")([^"]*)(")/g,
        function (_, a, b, c) { return a + b.split(/\s+/).map(nw).join(" ") + c; })
      .replace(/(\shref="#)([^"]+)(")/g, function (_, a, b, c) { return a + nw(b) + c; });
  };
  var lead = function (el, text) { if (!el) return; if (el.dataset.all === undefined) el.dataset.all = el.textContent; el.textContent = text || el.dataset.all; };
  /* States: the open style in each of its states, one card each; with none open, every look by every state */
  var drawStates = function () {
    var box = $("[data-state-cards]"), id = scoped; if (!box) return;
    var mx = $("#states .matrix"), L = id && (FIXED[id] || LOOKS[id]);
    box.textContent = ""; box.hidden = !id; if (mx) mx.hidden = !!id;
    var sp = $("[data-state-look]"); if (sp) sp.closest("label").hidden = !!id;
    if (!id) { lead($("[data-states-lead]"), ""); return; }
    var list = UG.inspect.cells ? UG.inspect.cells(id) : [];
    lead($("[data-states-lead]"), list.length > 1 ? L.name + " in each of its states." : L.name + " has no hover, focus or pressed styling of its own.");
    var card = grid && $('.card[data-id="' + id + '"]', grid);
    box.classList.toggle("scards--wide", !!(card && (card.classList.contains("card--wide") || card.closest(".grid--wide"))));
    list.forEach(function (c) {
      var li = document.createElement("li"); li.className = "edge";
      li.innerHTML = '<div class="canvas edge__demo"><div class="specimen"></div></div><div class="edge__body"><h3 class="edge__title"></h3></div>';
      var sp = $(".specimen", li); sp.innerHTML = asDemo(scopeIds(c.html, "st-" + c.id));
      if (c.force) sp.dataset.force = c.force;
      $(".edge__title", li).textContent = c.name;
      box.appendChild(li);
    });
    $$('[data-ug="clear"]', box).forEach(function (b) { var f = b.parentElement.querySelector("input, textarea"); b.hidden = !(f && f.value); });
    rewire();
    /* a style wider than a card (a row of three tiles, say) gets wider cards, so nothing is cut off */
    box.style.removeProperty("--scard");
    var need = 0;
    $$(".edge__demo", box).forEach(function (cv) {
      var a = cv.getBoundingClientRect(); if (!a.width) return;
      [].forEach.call($(".specimen", cv).children, function (k) {
        if (getComputedStyle(k).position === "absolute" || getComputedStyle(k).position === "fixed") return;
        var b = k.getBoundingClientRect(), spill = Math.max(b.right - a.right, a.left - b.left);
        if (b.width && spill > 0) need = Math.max(need, a.width + 2 * spill + 50);
      });
    });
    if (need) box.style.setProperty("--scard", Math.ceil(need) + "px");
  };
  var scope = function (id) {
    if (scoped === id) return; scoped = id;
    var F = id ? FIXED[id] : null, L = id ? (F || LOOKS[id]) : null;
    if (pg) { if (id) pg.dataset.sel = id; else delete pg.dataset.sel; }
    var row = $("[data-sel-row]");
    if (row) {
      row.hidden = !id;
      if (id) { $("[data-sel-name]", row).textContent = L.name; var fam = $("[data-sel-fam]", row); fam.textContent = L.family; fam.hidden = L.family === L.name; }
    }
    tabs.forEach(function (t) { t.setAttribute("href", hashFor(id, t.dataset.tab)); if (t.dataset.tab === "looks") t.textContent = id ? "Style" : "Styles"; });
    drawStates();
    /* Edge cases: drawn in the open look. A fixed style has no content model to redraw, so its cases are listed as rules. */
    var pk = $("[data-edge-look]"), ep = document.getElementById("edges");
    if (pk && ep) {
      var set = function (v) { pk.value = v; pk.dispatchEvent(new Event("change")); };
      if (pk.dataset.was !== undefined) { set(pk.dataset.was); delete pk.dataset.was; }
      if (id && !F) { pk.dataset.was = pk.value; set(id); }
      pk.closest("label").hidden = !!id;
      if (F) ep.dataset.rules = ""; else delete ep.dataset.rules;
      lead($("[data-edges-lead]"), !id ? "" : F ? L.name + " is a fixed style with no content model, so its cases are listed as rules, without a demo."
        : L.name + " with real content, data and environments, and the rule each one follows.");
    }
    /* Guidelines: the open style's own note leads, and the anatomy is drawn in the open look */
    var nb = $("[data-style-note]"), note = id && UG.styles[id] && UG.styles[id].note;
    if (nb) { nb.hidden = !note; if (note) { $("[data-style-note-name]", nb).textContent = L.name; $("[data-style-note-text]", nb).textContent = note; } }
    if (UG.anat) UG.anat(id && !F ? id : "");
  };

  /* ---- the hash: a look or style opens (on the tab the hash names); anything inside another tab shows that tab first */
  var route = function (first) {
    var hash = decodeURIComponent(location.hash.slice(1)), cut = hash.indexOf("/"), base = cut < 0 ? hash : hash.slice(0, cut), sub = cut < 0 ? "" : hash.slice(cut + 1);
    var was = (pg && pg.dataset.tab) || "looks";
    if (/^edge-/.test(base) && typeof drawPending === "function") drawPending();  /* nothing above the case moves after landing */
    /* a new panel starts at its top: when the tab bar is stuck, go back to where it sits (it is sticky, so measure what comes before it) */
    var up = function () {
      if (first === true || !bar) return;
      var head = $(".cph", pg), h = head && head.offsetHeight ? head.getBoundingClientRect().bottom : pg.getBoundingClientRect().top;
      var y = Math.max(0, h + window.scrollY - (parseFloat(getComputedStyle(bar).top) || 0));
      if (window.scrollY > y) window.scrollTo(0, y);
    };
    var m = /^(look|style)-(.+)$/.exec(base), look = m && m[2];
    if (look && (m[1] === "look" ? LOOKS : FIXED)[look]) {
      var t = TABS.indexOf(sub) > 0 ? sub : "looks";
      setTab(t); openLook(look, t !== "looks");
      if (t === "states") drawStates();  /* again, so it follows what the panel was set to */
      if (t !== was) up();
      return;
    }
    var el = hash && document.getElementById(hash);
    /* links from before the styles shared one grid: #patterns, #creative and #spotlight lead to the first such card */
    var old = !el && { patterns: ".card--view", creative: '.card[data-family="Creative"]', spotlight: '.card[data-family="Spotlight"]' }[hash];
    if (old) el = $(old);
    /* no style open: the hash names a tab, or something inside one; anything else is the grid of styles */
    var pane = el && tabs.map(function (x) { return document.getElementById(x.dataset.tab); }).filter(function (p) { return p && p.contains(el); })[0];
    var to = pane ? pane.id : "looks", opened = view && !view.hidden;
    setTab(to); closeLook(!!el);
    if (old) el.scrollIntoView({ block: "center" });
    else if (el && el !== pane) el.scrollIntoView({ block: "start" });  /* not smooth: previews below render as they come into view, so a smooth scroll lands short */
    else if (to !== was || (opened && el)) up();
  };
  window.addEventListener("hashchange", route);
  window.addEventListener("popstate", route);
  /* the same link pressed twice: the hash does not change, so open and scroll by hand */
  document.addEventListener("click", function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (a && a.getAttribute("href") === location.hash && !a.hasAttribute("data-open-look") && !a.closest("[data-jump]")) route();
  });
  /* a tab: a press shows its panel without moving the page; arrows, Home and End move between tabs and show as they go */
  if (jump && tabs.length) {
    var go = function (t, push) {
      var href = t.getAttribute("href");
      if (location.hash !== href) history[push ? "pushState" : "replaceState"](null, "", href);
      route();
    };
    /* any link to a tab, such as a count in the side rail, switches the same way */
    var tabHrefs = TABS.map(function (k) { return "#" + k; });
    document.addEventListener("click", function (e) {
      var t = e.target.closest('a[href^="#"]'); if (!t || e.metaKey || e.ctrlKey || e.shiftKey || e.defaultPrevented) return;
      if (t.hasAttribute("data-insp-back") || t.hasAttribute("data-open-look")) return;
      if (!t.closest("[data-jump]") && tabHrefs.indexOf(t.getAttribute("href")) < 0) return;
      e.preventDefault(); go(t, true);
    });
    jump.addEventListener("keydown", function (e) {
      var i = tabs.indexOf(document.activeElement); if (i < 0) return;
      if (e.key === " ") { e.preventDefault(); go(tabs[i], true); return; }
      var n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (n === undefined) return;
      e.preventDefault(); n = (n + tabs.length) % tabs.length; go(tabs[n], false); tabs[n].focus();
    });
  }


  var calm = function () { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; };

  /* ---- a style grows in place: two columns wide and two tiles tall, with its states, its code and the way to the full Inspector.
     One grows at a time; Esc, the close button or its name again puts it back. */
  var gridList = grid && $(".grid", grid), big = null;
  var colsOf = function () { return gridList ? getComputedStyle(gridList).gridTemplateColumns.split(" ").filter(Boolean).length : 1; };
  var cards = function () { return gridList ? $$(":scope > .card--tile", gridList).filter(function (c) { return !c.hidden && c.offsetParent; }) : []; };
  var ICO = {
    l: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="m12 5-5 5 5 5"/></svg>',
    r: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="m8 5 5 5-5 5"/></svg>',
    x: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="m5 5 10 10M15 5 5 15"/></svg>',
    o: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="M11 4h5v5M16 4l-7 7M14 11v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h4"/></svg>'
  };
  var spanOf = function (card) { var c = colsOf(); return Math.max(1, Math.min(card.classList.contains("card--wide") ? c : 2, c)); };
  var showState = function (card, cell) {
    var sp = $(":scope > .canvas > .specimen", card); if (!sp) return;
    if (sp.dataset.orig === undefined) sp.dataset.orig = sp.innerHTML;
    sp.innerHTML = cell ? asDemo(scopeIds(cell.html, "g-" + cell.id)) : sp.dataset.orig;
    if (cell && cell.force) sp.dataset.force = cell.force; else delete sp.dataset.force;
    $$('[data-ug="clear"]', sp).forEach(function (b) { var f = b.parentElement.querySelector("input, textarea"); b.hidden = !(f && f.value); });
    rewire();
  };
  var shrink = function (focus) {
    if (!big) return; var card = big, id = card.dataset.id; big = null;
    showState(card, null); delete $(":scope > .canvas > .specimen", card).dataset.orig;
    card.classList.remove("is-big"); card.style.removeProperty("--span");
    var bar = $(".grow", card); if (bar) bar.remove();
    var nav = $(".grow__nav", card); if (nav) nav.remove();
    var b = $("[data-grow]", card); b.setAttribute("aria-expanded", "false");
    if (focus) { b.focus({ preventScroll: true }); card.scrollIntoView({ block: "nearest" }); }
    say(card.dataset.name + " closed");
  };
  var grow = function (card, how) {
    if (big === card) return shrink(true);
    var had = !!big; shrink(false);
    big = card; var id = card.dataset.id, b = $("[data-grow]", card), st = UG.styles[id] || {};
    card.dataset.name = b.textContent;
    card.style.setProperty("--span", 1); card.classList.add("is-big"); card.style.setProperty("--span", spanOf(card));  /* measured at one column (the CSS default span is 2) */ b.setAttribute("aria-expanded", "true");
    var cells = UG.inspect && UG.inspect.cells ? UG.inspect.cells(id) : [];
    var nav = document.createElement("span"); nav.className = "grow__nav";
    nav.innerHTML = '<button class="act" type="button" data-grow-step="-1" aria-label="Previous style">' + ICO.l + '</button><button class="act" type="button" data-grow-step="1" aria-label="Next style">' + ICO.r +
      '</button><button class="act" type="button" data-grow-close aria-label="Close ' + card.dataset.name + '">' + ICO.x + "</button>";
    $(".card__act", card).appendChild(nav);
    var bar = document.createElement("div"); bar.className = "grow";
    bar.innerHTML = (cells.length > 1 ? '<div class="grow__states" role="radiogroup" aria-label="State"></div>' : "") +
      (st.note ? '<p class="grow__note"></p>' : "") +
      '<div class="grow__acts"><button class="act act--text" type="button" data-copy="html" data-for="' + id + '">HTML</button><button class="act act--text" type="button" data-copy="css" data-for="' + id + '">CSS</button>' +
      '<a class="act act--text grow__insp" href="' + b.dataset.href + '" data-open-look="' + id + '">' + ICO.o + "<span>Open inspector</span></a></div>";
    if (st.note) $(".grow__note", bar).textContent = st.note;
    var sg = $(".grow__states", bar);
    if (sg) cells.forEach(function (c, i) {
      var r = document.createElement("button"); r.type = "button"; r.setAttribute("role", "radio"); r.setAttribute("aria-checked", String(!i)); r.tabIndex = i ? -1 : 0;
      r.textContent = c.name; r.addEventListener("click", function () { pick(i, false); });
      sg.appendChild(r);
    });
    var pick = function (i, focus) {
      var rs = $$("[role=radio]", sg); i = (i + rs.length) % rs.length;
      rs.forEach(function (r, k) { r.setAttribute("aria-checked", String(k === i)); r.tabIndex = k === i ? 0 : -1; });
      if (focus) rs[i].focus();
      showState(card, i ? cells[i] : null);
    };
    if (sg) sg.addEventListener("keydown", function (e) {
      var rs = $$("[role=radio]", sg), i = rs.indexOf(document.activeElement), n = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: rs.length - 1 }[e.key];
      if (i < 0 || n === undefined) return; e.preventDefault(); pick(n, true);
    });
    card.appendChild(bar);
    if (how !== "step") card.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
    say(card.dataset.name + " open" + (had ? "" : ", Escape closes"));
  };
  var live = document.createElement("p"); live.className = "sr"; live.setAttribute("aria-live", "polite"); document.body.appendChild(live);
  var say = function (t) { live.textContent = ""; setTimeout(function () { live.textContent = t; }, 30); };
  if (gridList) {
    gridList.addEventListener("click", function (e) {
      var t = e.target, card = t.closest(".card--tile");
      if (!card || t.closest(".card__act .act:not([data-grow-step]):not([data-grow-close]), .grow a, .grow [data-copy]")) return;
      if (t.closest("[data-grow-close]")) return shrink(true);
      var st = t.closest("[data-grow-step]");
      if (st) { var all = cards(), i = all.indexOf(card), next = all[(i + +st.dataset.growStep + all.length) % all.length]; grow(next, "step");
        var nb = $('[data-grow-step="' + st.dataset.growStep + '"]', next); if (nb) nb.focus({ preventScroll: true }); next.scrollIntoView({ block: "nearest" }); return; }
      var b = t.closest("[data-grow]");
      if (b) { e.preventDefault(); grow(card); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !big || e.defaultPrevented || (view && !view.hidden)) return;
      if (e.target.closest && e.target.closest('.specimen, input[type="search"], dialog, [data-menu]')) return;
      e.preventDefault(); shrink(true);
    });
    var span = function () { if (!big) return; big.style.setProperty("--span", 1); big.style.setProperty("--span", spanOf(big)); };  /* measured at one column, so its own span never adds a column */
    if ("ResizeObserver" in window) new ResizeObserver(span).observe(gridList); else window.addEventListener("resize", span);
  }

  /* ---- Notes: what each style is for, off until asked, and kept */
  var notes = $("[data-notes]"), page = $(".page--complete");
  if (notes && page) {
    var setNotes = function (on) { page.classList.toggle("show-notes", on); notes.checked = on; };
    try { setNotes(localStorage.getItem("ug-notes") === "1"); } catch (e) {}
    notes.addEventListener("change", function () { setNotes(notes.checked); try { localStorage.setItem("ug-notes", notes.checked ? "1" : "0"); } catch (e) {} });
  }

  /* ---- the Download menu closes on a pick, a press outside, and Esc (focus back on its button) */
  $$("details[data-menu]").forEach(function (m) {
    document.addEventListener("click", function (e) { if (m.open && (!m.contains(e.target) || e.target.closest(".head__menu a, [data-menu-pick]"))) { var had = m.contains(document.activeElement) && m.contains(e.target); m.open = false; if (had) $("summary", m).focus({ preventScroll: true }); } });
    m.addEventListener("keydown", function (e) { if (e.key === "Escape" && m.open) { m.open = false; $("summary", m).focus(); } });
  });

  /* ---- Inspector: look, state, content and parts re-render the one field; copy takes what it shows */
  var insp = $("[data-insp]"), I = UG.inspect, R = insp && I && window.UGRender && UGRender[UG.component];
  if (R) {
    R = R(I.model);
    var spec = $(".insp__spec", insp), canvas = $(".insp__canvas", insp);
    var looks = {}; I.model.looks.forEach(function (L) { looks[L.id] = L; });
    var val = function (name) { var r = $('input[name="' + name + '"]:is(:checked, [type="hidden"])', insp); return r ? r.value : ""; };
    /* playground: the look's own words, and its main icon, changed in place. Edits key on the text as designed,
       so they hold across states and looks that use the same words; every copy reads the edited markup */
    var play = (function () {
      var sec = $("[data-insp-text]", insp); if (!sec) return null;
      var box = $("[data-insp-fields]", sec), iconRow = $("[data-insp-iconrow]", sec), iconSel = $("[data-insp-icon]", sec), reset = $("[data-insp-reset]", sec);
      var edits = {}, icon = "", sig = "", MAX = 8;
      var ICONS = { plus: '<path d="M12 5v14M5 12h14"/>', check: '<path d="m5 12 5 5 9-10"/>', arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
        download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>', trash: '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
        star: '<path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>' };
      function norm(s) { return s.replace(/\s+/g, " ").trim(); }
      function frag(html) { var t = document.createElement("template"); t.innerHTML = html; return t; }
      function role(el, fallback) {
        var m = (el.getAttribute("class") || "").match(/__([a-z0-9-]+)/i), s = m ? m[1].replace(/-/g, " ") : fallback;
        s = { msg: "message", desc: "description", lbl: "label", ttl: "title", txt: "text", sr: "screen reader text", th: "column", td: "cell",
              btn: "button", glabel: "group label", kbd: "key", esc: "key", cta: "action", sub: "subtitle", mark: "logo" }[s] || s;
        return s.charAt(0).toUpperCase() + s.slice(1);
      }
      /* the words a person would change: text, and a field's value and placeholder */
      function words(root) {
        var out = [], seen = {};
        function add(k, name) { if (!k || seen[k] || /^[\d\s.,:%$€£+\-–·/]*$/.test(k)) return; seen[k] = 1; out.push({ k: k, name: name }); }
        (function walk(node) {
          for (var c = node.firstChild; c; c = c.nextSibling) {
            if (c.nodeType === 3) { add(norm(c.nodeValue), c.parentNode.nodeType === 1 ? role(c.parentNode, "Text") : "Text"); continue; }
            if (c.nodeType !== 1 || /^(svg|script|style|template|option)$/i.test(c.localName)) continue;
            if (/^(input|textarea)$/i.test(c.localName)) {
              if (!/^(checkbox|radio|range|color|file|hidden)$/i.test(c.getAttribute("type") || "")) {
                add(norm(c.getAttribute("value") || (c.localName === "textarea" ? c.textContent : "")), "Value");
                add(norm(c.getAttribute("placeholder") || ""), "Placeholder");
              }
              continue;
            }
            walk(c);
          }
        })(root);
        return out;
      }
      function apply(html) {
        var keys = Object.keys(edits).filter(function (k) { return edits[k] !== k; });
        if (!keys.length && !icon) return html;
        var t = frag(html), w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT);
        for (var n = w.nextNode(); n; n = w.nextNode()) {
          var k = norm(n.nodeValue); if (!(k in edits) || edits[k] === k) continue;
          var m = n.nodeValue.match(/^(\s*)[\s\S]*?(\s*)$/); n.nodeValue = m[1] + edits[k] + m[2];
        }
        $$("input, textarea", t.content).forEach(function (f) {
          ["value", "placeholder"].forEach(function (a) { var v = f.getAttribute(a); if (v != null && norm(v) in edits) f.setAttribute(a, edits[norm(v)]); });
        });
        if (icon) {
          var svg = $$("svg[aria-hidden='true']", t.content).filter(function (s) { return !s.closest("[class*='spin'], [class*='load']"); })[0];
          if (svg && icon === "none") svg.remove();
          else if (svg && ICONS[icon]) {
            svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none"); svg.setAttribute("stroke", "currentColor");
            if (!svg.getAttribute("stroke-width")) svg.setAttribute("stroke-width", "2");
            svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
            svg.innerHTML = ICONS[icon];
          }
        }
        return t.innerHTML;
      }
      /* the field list follows the words of what's drawn; typing never rebuilds it, so focus stays put */
      function fields(html) {
        var t = frag(html), list = words(t.content).slice(0, MAX), s = list.map(function (x) { return x.k; }).join("\u0001");
        var hasIcon = $$("svg[aria-hidden='true']", t.content).some(function (x) { return !x.closest("[class*='spin'], [class*='load']"); });
        iconRow.hidden = !hasIcon && !icon;
        if (s === sig) return; sig = s;
        var count = {}; box.textContent = "";
        list.forEach(function (x, i) {
          count[x.name] = (count[x.name] || 0) + 1;
          var lab = document.createElement("label"), sp = document.createElement("span"), inp = document.createElement("input");
          lab.className = "insp__fld"; sp.textContent = x.name + (count[x.name] > 1 ? " " + count[x.name] : "");
          inp.type = "text"; inp.className = "insp__select"; inp.value = x.k in edits ? edits[x.k] : x.k; inp.dataset.k = x.k; inp.spellcheck = false;
          lab.appendChild(sp); lab.appendChild(inp); box.appendChild(lab);
        });
        sec.hidden = !list.length && !hasIcon;
      }
      function changed() { reset.hidden = !icon && !Object.keys(edits).some(function (k) { return edits[k] !== k; }); draw(); }
      box.addEventListener("input", function (e) { var f = e.target.closest("input[data-k]"); if (!f) return; edits[f.dataset.k] = f.value; changed(); });
      iconSel.addEventListener("change", function () { icon = iconSel.value; changed(); });
      reset.addEventListener("click", function () {
        edits = {}; icon = ""; iconSel.value = ""; sig = ""; reset.hidden = true; draw();
        var first = $("input", box); if (first) first.focus();
        if (window.UGCopy) UGCopy.say("Text and icon back to the design");
      });
      return { apply: apply, fields: fields,
        get: function () { var e = {}; Object.keys(edits).forEach(function (k) { if (edits[k] !== k) e[k] = edits[k]; }); return { e: e, i: icon }; },
        set: function (o) {  /* from a link: plain strings only; apply() writes them as text, never as markup */
          edits = {}; Object.keys((o && o.e) || {}).slice(0, 24).forEach(function (k) { if (typeof o.e[k] === "string") edits[k] = o.e[k].slice(0, 200); });
          icon = o && (o.i === "none" || ICONS[o.i]) ? o.i : ""; iconSel.value = icon; sig = "";
          reset.hidden = !icon && !Object.keys(edits).length;
        } };
    })();
    /* a fixed style (pattern, Creative, Spotlight) has no model: the model's switches step aside for its own
       states, what it is for and the variables it reads */
    var FREE = I.free || {}, drawn = null, replayBtn = $("[data-insp-replay]", insp);
    var meta = function (id) { return FREE[id] || I.looks[id]; };
    /* Compare with: a second style of this component beside the open one, drawn with the same state, content, parts and words */
    var pair = "", pairFor = null, pairSel = $("[data-pair]", insp), specB = null, capA = null, capB = null;
    var canPair = function (id) { return !!(FREE[id] ? UG.styles[id] : looks[id]); };
    var pairSync = function (look) {
      if (!pairSel) return;
      if (pair === look || (pair && !canPair(pair))) pair = "";
      if (pairFor !== look) {
        pairFor = look; pairSel.textContent = "";
        var add = function (v, t) { var o = document.createElement("option"); o.value = v; o.textContent = t; pairSel.appendChild(o); };
        add("", "Nothing");
        Object.keys(I.looks || {}).concat(Object.keys(FREE)).forEach(function (id) {
          if (id === look || !canPair(id)) return; var M = meta(id); add(id, FREE[id] && M.family && M.family !== M.name ? M.name + " · " + M.family : M.name);
        });
      }
      pairSel.value = pair;
      if (pair && !specB) {
        capA = document.createElement("p"); capA.className = "insp__cap insp__cap--a";
        capB = document.createElement("p"); capB.className = "insp__cap insp__cap--b";
        specB = document.createElement("div"); specB.className = "specimen insp__spec insp__spec--b"; specB.setAttribute("aria-live", "off");
        canvas.insertBefore(capA, spec); spec.after(capB); capB.after(specB);
      }
      if (specB) [capA, capB, specB].forEach(function (el) { el.hidden = !pair; });
      if (pair) {
        canvas.dataset.pair = ""; capA.textContent = meta(look).name; capB.textContent = meta(pair).name;
        var x = document.createElement("button"); x.type = "button"; x.className = "insp__x"; x.setAttribute("aria-label", "Close the comparison"); x.title = "Close the comparison";
        x.innerHTML = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="m5.5 5.5 9 9M14.5 5.5l-9 9"/></svg>';
        x.addEventListener("click", function () { pairSel.value = ""; pairSel.dispatchEvent(new Event("change")); var t = $("[data-insp-title]", insp); if (t) t.focus({ preventScroll: true }); });
        capB.appendChild(x);
      }
      else { delete canvas.dataset.pair; if (specB) specB.textContent = ""; }
    };
    var mode = function (id) {
      var F = FREE[id];
      $$("[data-insp-model]", insp).forEach(function (el) { el.hidden = !!F; });
      $$("[data-insp-free]", insp).forEach(function (el) { el.hidden = !F; });
      $("[data-insp-kind]", insp).textContent = F ? " style" : " look";
      if (replayBtn) replayBtn.hidden = !(F && F.replay);
      var sb = $("[data-figma-set]", insp); if (sb) sb.hidden = !!(F && !F.states.length);
      if (!F) return;
      $$('input[name="insp-fstate"]', insp).forEach(function (r) {
        r.checked = r.value === "default"; r.parentNode.hidden = r.value !== "default" && F.states.indexOf(r.value) < 0;
      });
      $('input[name="insp-fstate"]', insp).closest("fieldset").hidden = !F.states.length;
      var note = (UG.styles[id] && UG.styles[id].note) || "";
      var about = $("[data-insp-about]", insp); about.textContent = note; about.hidden = !note;
      $("[data-insp-set]", insp).textContent = F.family;
      $("[data-insp-js]", insp).textContent = F.js ? "Needs JS" : "CSS only";
      var box = $("[data-insp-vars]", insp); box.textContent = "";
      F.vars.forEach(function (v) { var c = document.createElement("code"); c.textContent = v; box.appendChild(c); box.appendChild(document.createTextNode(" ")); });
      $("[data-insp-varsec]", insp).hidden = !F.vars.length;
    };
    if (replayBtn) replayBtn.addEventListener("click", function () {
      spec.classList.add("ug-replay"); void spec.offsetWidth; spec.classList.remove("ug-replay");
      replayBtn.classList.remove("is-done"); void replayBtn.offsetWidth; replayBtn.classList.add("is-done");
    });
    var draw = function () {
      var look = val("insp-look"), state = val("insp-state"), content = $("#insp-content", insp).value;
      var parts = $$('input[name="insp-part"]:checked', insp).map(function (c) { return c.value; });
      var st = I.states[state] || { m: {} }, ctl = {}, F = FREE[look], html;
      if (look !== drawn) { drawn = look; mode(look); }
      if (F) {
        var fs = val("insp-fstate"); st = { m: {}, force: F.states.indexOf(fs) > -1 ? fs : "" };
        html = UG.styles[look].html;
      } else {
        Object.keys(I.controls || {}).forEach(function (k) { Object.assign(ctl, I.controls[k][val("insp-ctl-" + k)] || {}); });
        html = R.render(looks[look], R.compose(I.content[content], st.m, parts, ctl));
      }
      if (play) { play.fields(html); html = play.apply(html); }
      /* the drawn copy's radio groups get their own names, so a copy elsewhere on the page can't take their choice */
      spec.innerHTML = asDemo(html.replace(/<input\b[^>]*>/gi, function (el) { return /\stype="radio"/.test(el) ? el.replace(/(\sname=")([^"]+)(")/, "$1$2--insp$3") : el; }));
      if (st.force) spec.dataset.force = st.force; else delete spec.dataset.force;
      /* the clear button hides while the field is empty, as input.js does on a real page */
      $$('[data-ug="clear"]', spec).forEach(function (b) { var f = b.parentElement.querySelector("input, textarea"); b.hidden = !(f && f.value); });
      pairSync(look);
      if (pair && specB) {
        var FB = FREE[pair], hb, fb = "";
        if (FB) { var f2 = F ? val("insp-fstate") : ""; fb = FB.states.indexOf(f2) > -1 ? f2 : ""; hb = UG.styles[pair].html; }
        else {
          var ctlB = {}, sB = F ? { m: {} } : st;
          Object.keys(I.controls || {}).forEach(function (k) { Object.assign(ctlB, I.controls[k][val("insp-ctl-" + k)] || {}); });
          hb = R.render(looks[pair], R.compose(I.content[content], sB.m, parts, ctlB)); fb = sB.force || "";
        }
        if (play) hb = play.apply(hb);
        specB.innerHTML = scopeIds(asDemo(hb), "pair");   /* its ids and field names get a prefix, so nothing repeats on the page */
        if (fb) specB.dataset.force = fb; else delete specB.dataset.force;
      }
      var key = "insp-" + look;
      UG.styles[key] = Object.assign({}, UG.styles[look], { html: html });
      if (window.UGTweak) UG.styles[key].css = UGTweak.css(UG.styles[look].css, html);  /* the copy carries the tweaks */
      $$("[data-for], [data-figma], [data-code]", insp).forEach(function (b) {
        ["for", "figma", "code"].forEach(function (k) { if (b.dataset[k] !== undefined) b.dataset[k] = key; });
      });
      var L = meta(look);
      $("[data-insp-name]", insp).textContent = L.name;
      var sv = $("[data-save]", insp); if (sv) { sv.dataset.save = UG.component + ":" + look; sv.dataset.name = L.name; if (window.UGSaved) UGSaved.sync(); }
      $$("[data-label]", insp).forEach(function (b) { b.setAttribute("aria-label", b.dataset.label.replace("%s", L.name)); });
      var fam = $("[data-insp-fam]", insp); fam.textContent = L.family; fam.hidden = L.family === L.name;
      var note = $("[data-insp-note]", insp);
      /* the note shows only when a part that needs the script is on and the code really uses it (Select all draws nothing for radios) */
      if (note) note.hidden = F ? !F.js : !((I.jsParts || []).some(function (p) { return p === "*" || parts.indexOf(p) > -1; }) && html.indexOf("data-ug=") > -1);
      if (window.UGIds) UGIds($("[data-insp-ids]", insp), html);
      rewire();
      showCode();
    };
    /* the open style in each of its states, for the States tab: a look as the panel has it set up, a fixed style as written */
    I.cells = function (id) {
      var F = FREE[id], out = [];
      if (F) {
        $$('input[name="insp-fstate"]', insp).forEach(function (r) {
          if (r.value !== "default" && F.states.indexOf(r.value) < 0) return;
          out.push({ id: r.value, name: r.parentNode.textContent.trim(), force: r.value === "default" ? "" : r.value, html: UG.styles[id].html });
        });
        return out;
      }
      if (!looks[id]) return out;
      var ctl = {}, parts = $$('input[name="insp-part"]:checked', insp).map(function (c) { return c.value; }), content = I.content[$("#insp-content", insp).value];
      Object.keys(I.controls || {}).forEach(function (k) { Object.assign(ctl, I.controls[k][val("insp-ctl-" + k)] || {}); });
      $$('input[name="insp-state"]', insp).forEach(function (r) {
        var st = I.states[r.value]; if (!st) return;
        out.push({ id: r.value, name: r.parentNode.textContent.trim(), force: st.force || "", html: R.render(looks[id], R.compose(content, st.m, parts, ctl)) });
      });
      return out;
    };
    /* Figma component: every state of the look as it's set up now, one variant each, for the Kalai Kit plugin */
    var setBtn = $("[data-figma-set]", insp);
    if (setBtn) setBtn.addEventListener("click", function () {
      if (!window.UGFigma || !window.UGCopy) return;
      var look = val("insp-look"), free = !!FREE[look];
      var radios = $$('input[name="' + (free ? "insp-fstate" : "insp-state") + '"]', insp).filter(function (r) { return !r.parentNode.hidden; }), was = radios.filter(function (r) { return r.checked; })[0];
      var L = meta(look), name = (UG.componentName ? UG.componentName + "/" : "") + L.name, variants = [];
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
        url: location.origin + location.pathname + (free ? "#style-" : "#look-") + look, variants: variants
      });
      if (!svg) { UGCopy.say("Could not draw " + L.name + " for Figma"); return; }
      UGCopy.copy(svg, function () { UGCopy.flash(setBtn); UGCopy.say("Copied " + L.name + " with " + variants.length + " states · paste into the Kalai Kit plugin"); });
    });
    /* live code under the canvas: always exactly what the copy buttons copy */
    var codeEl = $("[data-insp-code]", insp), ctabs = $$(".insp__tabs [role=tab]", insp), lang = "html", codeCopy = $("[data-insp-copy]", insp);
    /* Changes: what changed in this look, release by release (history.json, made by tools/history.py) */
    var hist = null, histState = "";
    var fmtDate = function (d) { try { return new Date(d + "T00:00:00").toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" }); } catch (e) { return d; } };
    var showChanges = function (look) {
      codeEl.textContent = "";
      var add = function (cls, text) { var el = document.createElement("span"); el.className = cls; el.textContent = text + "\n"; codeEl.appendChild(el); return el; };
      if (!hist) {
        add("d-note", histState === "error" ? "Couldn't load the change history. Try again later." : "Loading the change history…");
        if (!histState) { histState = "loading"; fetch("history.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
          .then(function (h) { hist = h; histState = "ok"; }, function () { histState = "error"; }).then(function () { if (lang === "changes") showCode(); }); }
        return;
      }
      var h = hist[look];
      if (!h || !h.changes) { add("d-note", "No change history for this look."); return; }
      if (!h.changes.length) { add("d-note", "No changes to this look " + (h.since && h.since !== h.first ? "since it was added in " + h.since : "since " + (h.first || "the first recorded release")) + ". Changes are recorded from " + (h.first || "the first release") + " on."); return; }
      h.changes.forEach(function (c, i) {
        add("d-h", (i ? "\n" : "") + c.v + (c.date ? " · " + fmtDate(c.date) : " · not released yet"));
        if (c.added) add("d-note", "Added to the gallery.");
        [["html", "HTML"], ["css", "CSS"]].forEach(function (k) {
          if (!c[k[0]]) return;
          add("d-sub", k[1]);
          c[k[0]].forEach(function (ln) {
            var t = ln.charAt(0);
            if (t === "+") add("d-ins", "+ " + ln.slice(1)); else if (t === "-") add("d-del", "− " + ln.slice(1)); else add("d-ctx", "  " + (t === "…" ? ln : ln.slice(1)));
          });
        });
      });
      add("d-note", "\nChanges are recorded from " + (h.first || "the first release") + " on. − removed, + added.");
    };
    var showCode = function () {
      var s = UG.styles["insp-" + val("insp-look")]; if (!s) return;
      if (codeCopy) codeCopy.hidden = lang === "changes";
      if (lang === "changes") showChanges(val("insp-look"));
      else codeEl.textContent = window.UGFormats ? UGFormats.get(Object.assign({}, s, { slug: UG.component, sid: val("insp-look") }), lang) : (lang === "css" ? s.css : s.html);
      ctabs.forEach(function (t) { var on = t.dataset.lang === lang; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1; });
      $$("[data-lang-pick]", insp).forEach(function (b) { b.setAttribute("aria-current", String(b.dataset.langPick === lang)); });
      $("#insp-code", insp).setAttribute("aria-labelledby", "insp-tab-" + lang);
    };
    ctabs.forEach(function (t) {
      t.addEventListener("click", function () { lang = t.dataset.lang; showCode(); });
      t.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        e.preventDefault();
        var bar = ctabs.filter(function (x) { return !x.hidden; }), i = bar.map(function (x) { return x.dataset.lang; }).indexOf(lang), n = bar.length;
        lang = bar[(i + (e.key === "ArrowRight" ? 1 : n - 1)) % n].dataset.lang; showCode();
        ctabs.filter(function (x) { return x.dataset.lang === lang; })[0].focus();
      });
    });
    /* More: a picked format takes the fifth place in the bar and stays there until another is picked */
    $$("[data-lang-pick]", insp).forEach(function (b) {
      b.addEventListener("click", function () {
        lang = b.dataset.langPick;
        ctabs.forEach(function (t) { if ($('[data-lang-pick="' + t.dataset.lang + '"]', insp)) t.hidden = t.dataset.lang !== lang; });
        showCode(); ctabs.filter(function (t) { return t.dataset.lang === lang; })[0].focus({ preventScroll: true });
      });
    });
    if (codeCopy) codeCopy.addEventListener("click", function () {
      var s = UG.styles["insp-" + val("insp-look")]; if (!s || !window.UGCopy) return;
      UGCopy.copy(codeEl.textContent, function () { UGCopy.flash(codeCopy); UGCopy.say((window.UGFormats ? UGFormats.label[lang] : lang) + " copied · " + s.name); });
    });
    insp.addEventListener("change", function (e) { if (e.target.closest(".insp__panel, .insp__dock") && !e.target.closest("[data-insp-text]")) draw(); });
    /* canvas only: preview the field on the other theme, or at another width, without touching the page */
    var setSeg = function (attr, v) { $$("[" + attr + "]", insp).forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute(attr) === v)); }); };
    var siteTheme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
    setSeg("data-canvas-theme", siteTheme);
    insp.addEventListener("click", function (e) {
      var t = e.target.closest("[data-canvas-theme]"), w = e.target.closest("[data-canvas-width]");
      if (t) { canvas.dataset.preview = t.dataset.canvasTheme; setSeg("data-canvas-theme", t.dataset.canvasTheme); }
      if (w) { canvas.dataset.width = w.dataset.canvasWidth; setSeg("data-canvas-width", w.dataset.canvasWidth); }
      var d = e.target.closest("[data-canvas-device]");
      if (d) { if (d.dataset.canvasDevice === "full") delete canvas.dataset.device; else canvas.dataset.device = d.dataset.canvasDevice; setSeg("data-canvas-device", d.dataset.canvasDevice); }
    });
    /* the canvas's real width, so a size that doesn't fit the window shows as what it is */
    var pxOut = $("[data-canvas-px]", insp);
    if (pxOut && window.ResizeObserver) new ResizeObserver(function () { var cw = Math.round(canvas.getBoundingClientRect().width); if (cw) pxOut.textContent = cw + " px"; }).observe(canvas);
    if (pairSel) pairSel.addEventListener("change", function () {
      pair = pairSel.value;
      var ba = $("[data-compare]", insp); if (ba) { if (pair && ba.getAttribute("aria-pressed") === "true") ba.click(); ba.disabled = !!pair; }
      draw();
      if (window.UGCopy) UGCopy.say(pair ? meta(val("insp-look")).name + " beside " + meta(pair).name : "Comparison closed");
    });
    /* Link: reopens this style as it is set up. Only what differs from the page as built goes in the address. */
    var radiosOf = function (n) { return $$('input[name="' + n + '"]', insp); }, ctlKeys = Object.keys(I.controls || {});
    var dflt = function (n) { var r = radiosOf(n).filter(function (x) { return x.defaultChecked; })[0]; return r ? r.value : ""; };
    var contentSel = $("#insp-content", insp);
    var base = { st: dflt("insp-state") || "default", fs: "default", th: "", w: "default", d: "", cw: "", e: "", i: "",
      c: contentSel && contentSel.options ? (([].filter.call(contentSel.options, function (x) { return x.defaultSelected; })[0] || contentSel.options[0] || {}).value || "") : "",
      p: $$('input[name="insp-part"]', insp).filter(function (c) { return c.defaultChecked; }).map(function (c) { return c.value; }).join(",") };
    ctlKeys.forEach(function (k) { base["k." + k] = dflt("insp-ctl-" + k); });
    var snap = function () {
      var g = play ? play.get() : { e: {}, i: "" };
      var o = { st: val("insp-state") || "default", fs: val("insp-fstate") || "default", c: contentSel ? contentSel.value : "",
        p: $$('input[name="insp-part"]:checked', insp).map(function (c) { return c.value; }).join(","),
        e: Object.keys(g.e).length ? JSON.stringify(g.e) : "", i: g.i || "",
        th: canvas.dataset.preview || "", w: canvas.dataset.width || "default", d: canvas.dataset.device || "", cw: pair };
      ctlKeys.forEach(function (k) { o["k." + k] = val("insp-ctl-" + k); });
      if (FREE[val("insp-look")]) o.st = base.st; else o.fs = base.fs;   /* the other kind's state doesn't apply */
      return o;
    };
    var linkBtn = $("[data-insp-link]", insp);
    if (linkBtn) linkBtn.addEventListener("click", function () {
      if (!window.UGCopy) return;
      var now = snap(), q = new URLSearchParams();
      Object.keys(now).forEach(function (k) { if (now[k] !== base[k]) q.set(k, now[k]); });
      var qs = q.toString(), url = location.origin + location.pathname + (qs ? "?" + qs : "") + location.hash;
      UGCopy.copy(url, function () { UGCopy.flash(linkBtn); UGCopy.say("Link copied · " + meta(val("insp-look")).name + (qs ? " as set up" : "")); });
    });
    I.restore = function () {
      var q; try { q = new URLSearchParams(location.search); } catch (e) { return; }
      var mine = Object.keys(base).filter(function (k) { return q.has(k); }); if (!mine.length) return;
      var pick = function (n, v) { var hit = false; radiosOf(n).forEach(function (r) { if (r.value === v && !r.parentNode.hidden && !r.disabled) { r.checked = true; hit = true; } }); return hit; };
      if (q.has("st")) pick("insp-state", q.get("st"));
      if (q.has("c") && contentSel && [].some.call(contentSel.options || [], function (o) { return o.value === q.get("c"); })) contentSel.value = q.get("c");
      if (q.has("p")) { var want = q.get("p").split(","); $$('input[name="insp-part"]', insp).forEach(function (c) { if (!c.disabled) c.checked = want.indexOf(c.value) > -1; }); }
      ctlKeys.forEach(function (k) { if (q.has("k." + k)) pick("insp-ctl-" + k, q.get("k." + k)); });
      if (play && (q.has("e") || q.has("i"))) { var ed = {}; try { ed = JSON.parse(q.get("e") || "{}"); } catch (e) { ed = {}; } play.set({ e: ed && typeof ed === "object" ? ed : {}, i: q.get("i") || "" }); }
      if (/^(light|dark)$/.test(q.get("th") || "")) { canvas.dataset.preview = q.get("th"); setSeg("data-canvas-theme", q.get("th")); }
      if (/^(narrow|default|wide)$/.test(q.get("w") || "")) { canvas.dataset.width = q.get("w"); setSeg("data-canvas-width", q.get("w")); }
      if (/^(tablet|phone)$/.test(q.get("d") || "")) { canvas.dataset.device = q.get("d"); setSeg("data-canvas-device", q.get("d")); }
      var cw = q.get("cw") || ""; if (cw && cw !== val("insp-look") && canPair(cw)) pair = cw;
      draw();
      if (q.has("fs") && pick("insp-fstate", q.get("fs"))) draw();   /* a fixed style's states exist once it is drawn */
      mine.forEach(function (k) { q.delete(k); });   /* the address goes back to the plain one: what's on screen is now the person's own */
      var rest = q.toString(); history.replaceState(null, "", location.pathname + (rest ? "?" + rest : "") + location.hash);
      if (window.UGCopy) setTimeout(function () { UGCopy.say("Opened as set up in the link"); }, 400);
    };
    /* the site theme switch resets the canvas to match */
    new MutationObserver(function () {
      siteTheme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
      delete canvas.dataset.preview; setSeg("data-canvas-theme", siteTheme);
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    draw();
  }

  /* ---- states in any look (FG-24B); every look's row for the sweep */
  var spick = $("[data-state-look]");
  if (spick) spick.addEventListener("change", function () { drawStateRows([spick.value]); });
  if (window.__ugAllStates && UG.inspect && UG.inspect.model) drawStateRows(UG.inspect.model.looks.map(function (L) { return L.id; }));

  /* ---- edge cases in any look. FG-24B: the demos ship empty and are drawn as they come near the screen, in the picked
     look; picking a look draws them all. A link to a case, printing and the sweep's page draw every waiting one. */
  var pick = $("[data-edge-look]"), EDG = (UG.inspect && UG.inspect.edges) || {}, eio = null;
  var edgeLook = function () { return pick ? pick.value : ((UG.inspect && UG.inspect.model && UG.inspect.model.looks[0]) || {}).id; };
  var drawEdge = function (li) {
    var ms = EDG[li.id.slice(5)], cv = $(".edge__demo", li); if (!ms || !cv) return;
    /* drawn above the screen (scrolling back up): it grows, so keep what's on screen still where the browser doesn't (Safari) */
    var r0 = li.getBoundingClientRect(), above = r0.bottom <= 0, y0 = window.scrollY;
    if (!redraw(cv, edgeLook(), ms)) return;
    delete cv.dataset.pending; if (eio) eio.unobserve(li);
    if (above) { var grew = li.getBoundingClientRect().height - r0.height; if (grew && window.scrollY === y0) window.scrollBy(0, grew); }
  };
  var edgeItems = function () { return $$(".edges > li.edge[id^='edge-']"); };
  var drawPending = function () { edgeItems().forEach(function (li) { var cv = $(".edge__demo", li); if (cv && cv.dataset.pending !== undefined) drawEdge(li); }); };
  if (pick) pick.addEventListener("change", function () { edgeItems().forEach(drawEdge); });
  if ($(".edges .edge__demo[data-pending]")) {
    if (window.__ugAllStates || !("IntersectionObserver" in window)) drawPending();
    else {
      /* an empty row is short, so several count as near at once: each is measured again after the one above it has grown,
         and one pushed out of reach waits until it comes back (the observer reports it again) */
      var AHEAD = 900, near = function (li) { var r = li.getBoundingClientRect(); return r.bottom >= -AHEAD && r.top <= window.innerHeight + AHEAD; };
      eio = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting && near(en.target)) drawEdge(en.target); }); }, { rootMargin: AHEAD + "px 0px" });
      edgeItems().forEach(function (li) { var cv = $(".edge__demo", li); if (cv && cv.dataset.pending !== undefined) eio.observe(li); });
    }
    window.addEventListener("beforeprint", drawPending);
  }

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
    /* the anatomy in another look (the open one), or back in the page's own */
    UG.anat = function (id) {
      var look = id || demo.dataset.look, A = UG.inspect && UG.inspect.anatomy;
      if (!A || (demo.dataset.now || demo.dataset.look) === look) return;
      outline(null);
      if (!redraw(demo, look, [A])) return;
      demo.dataset.now = look; pre = demo.dataset.base + look; place();
    };
  }

  /* everything above is wired: now read the address */
  route(true);
  if (UG.inspect && UG.inspect.restore) UG.inspect.restore();
})();

/* Inspector panel: Setup, Text, Tweak and Checks as tabs. Text leaves the bar when a style has no words to change,
   and Checks carries a mark when what is drawn fails. */
(function () {
  "use strict";
  var insp = document.querySelector("[data-insp]"), list = insp && insp.querySelector("[data-ptabs]"); if (!list) return;
  var all = function (s) { return Array.prototype.slice.call(insp.querySelectorAll(s)); };
  var tabs = all("[data-ptab]"), panes = all("[data-pp]"), now = "setup";
  function show(id, focus) {
    now = id;
    tabs.forEach(function (t) { var on = t.dataset.ptab === id; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1; if (on && focus) t.focus({ preventScroll: true }); });
    panes.forEach(function (p) { p.hidden = p.dataset.pp !== id; });
  }
  list.addEventListener("click", function (e) { var t = e.target.closest("[data-ptab]"); if (t) show(t.dataset.ptab); });
  list.addEventListener("keydown", function (e) {
    var bar = tabs.filter(function (t) { return !t.hidden; }), i = bar.map(function (t) { return t.dataset.ptab; }).indexOf(now), n = bar.length;
    var to = { ArrowRight: (i + 1) % n, ArrowLeft: (i + n - 1) % n, Home: 0, End: n - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault(); show(bar[to].dataset.ptab, true);
  });
  var words = insp.querySelector("[data-insp-text]"), wtab = insp.querySelector('[data-ptab="text"]');
  function wsync() { wtab.hidden = words.hidden; if (words.hidden && now === "text") show("setup"); }
  if (words) { new MutationObserver(wsync).observe(words, { attributes: true, attributeFilter: ["hidden"] }); wsync(); }
  var ax = insp.querySelector("[data-ax-live]"), sum = insp.querySelector("[data-ax-sum]"), flag = insp.querySelector("[data-pt-flag]"), say = insp.querySelector("[data-pt-say]");
  function fsync() { flag.hidden = ax.getAttribute("data-ax-state") !== "fail"; if (say.textContent !== sum.textContent) say.textContent = sum.textContent; }
  if (ax) { new MutationObserver(fsync).observe(ax, { attributes: true, attributeFilter: ["data-ax-state"], subtree: true, childList: true }); fsync(); }
  show(now);
})();

/* Inspector, Before and after: with a customised theme, the gallery's own look sits over the left part of the
   canvas and a slider moves the edge, so the change reads at a glance. The before side is a live copy (inert,
   hidden from screen readers) with the theme panel's tokens put back to the defaults. */
(function () {
  "use strict";
  var insp = document.querySelector("[data-insp]"), btn = insp && insp.querySelector("[data-compare]");
  if (!btn) return;
  var box = btn.parentNode, canvas = insp.querySelector(".insp__canvas"), spec = canvas.querySelector(".insp__spec"), dock = canvas.querySelector(".insp__dock");
  var layer = null, edge = null, range = null, mo = null, raf = 0, pos = 50;
  function themed() { return !!(window.UGTheme && UGTheme.custom()); }
  function defaults() {
    var el = document.getElementById("ug-custom"), txt = el ? el.textContent : "", names = txt.match(/--[\w-]+(?=\s*:)/g) || [], out = {};
    names = names.filter(function (n, i) { return names.indexOf(n) === i; });
    if (el && el.sheet) el.sheet.disabled = true;
    var cs = getComputedStyle(spec), cc = getComputedStyle(canvas);
    names.forEach(function (n) { out[n] = cs.getPropertyValue(n).trim(); });
    var res = { vars: out, font: cs.fontFamily, bg: cc.backgroundColor, img: cc.backgroundImage, size: cc.backgroundSize, at: cc.backgroundPosition };
    if (el && el.sheet) el.sheet.disabled = false;
    return res;
  }
  function draw() {
    raf = 0; if (!layer) return;
    var d = defaults(), inner = layer.firstChild;
    Object.keys(d.vars).forEach(function (n) { layer.style.setProperty(n, d.vars[n] || "initial"); });
    layer.style.fontFamily = d.font; layer.style.backgroundColor = d.bg; layer.style.backgroundImage = d.img; layer.style.backgroundSize = d.size; layer.style.backgroundPosition = d.at;
    layer.style.height = edge.style.height = Math.max(0, canvas.clientHeight - (dock ? dock.offsetHeight + 16 : 0)) + "px";
    inner.className = spec.className; inner.setAttribute("style", spec.getAttribute("style") || "");
    inner.innerHTML = spec.innerHTML.replace(/\s(id|for|aria-controls|aria-labelledby|aria-describedby)="[^"]*"/g, "").replace(/\sname="([^"]*)"/g, ' name="$1-before"');
    var a = spec.querySelectorAll("input, select, textarea"), b = inner.querySelectorAll("input, select, textarea");
    for (var i = 0; i < a.length && i < b.length; i++) { b[i].checked = a[i].checked; b[i].value = a[i].value; }
    clip();
  }
  function later() { if (!raf) raf = requestAnimationFrame(draw); }
  function clip() {
    layer.style.clipPath = "inset(0 " + (100 - pos) + "% 0 0)";
    edge.style.left = pos + "%";
  }
  function on() {
    layer = document.createElement("div"); layer.className = "cmp__before"; layer.setAttribute("aria-hidden", "true"); layer.inert = true;
    layer.appendChild(document.createElement("div"));
    edge = document.createElement("div"); edge.className = "cmp__edge"; edge.setAttribute("aria-hidden", "true");
    edge.innerHTML = '<span class="cmp__tag cmp__tag--l">Before</span><span class="cmp__tag cmp__tag--r">After</span>';
    range = document.createElement("input"); range.type = "range"; range.min = "0"; range.max = "100"; range.value = String(pos); range.className = "cmp__range";
    range.setAttribute("aria-label", "Before and after: how much of the canvas shows the gallery's own theme");
    range.addEventListener("input", function () { pos = +range.value; clip(); });
    canvas.classList.add("is-cmp"); canvas.appendChild(layer); canvas.appendChild(edge); canvas.appendChild(range);
    mo = new MutationObserver(later); mo.observe(spec, { subtree: true, childList: true, attributes: true, characterData: true });
    spec.addEventListener("input", later); spec.addEventListener("change", later);
    window.addEventListener("resize", later);
    btn.setAttribute("aria-pressed", "true"); draw();
  }
  function off() {
    if (!layer) return;
    mo.disconnect(); spec.removeEventListener("input", later); spec.removeEventListener("change", later); window.removeEventListener("resize", later);
    layer.remove(); edge.remove(); range.remove(); layer = edge = range = null;
    canvas.classList.remove("is-cmp"); btn.setAttribute("aria-pressed", "false");
  }
  btn.addEventListener("click", function () { if (layer) off(); else on(); });
  /* shown only while the theme panel has changed something; follows the panel as it changes */
  function sync() { box.hidden = !themed(); if (box.hidden) off(); else later(); }
  new MutationObserver(sync).observe(document.head, { subtree: true, childList: true, characterData: true });
  new MutationObserver(later).observe(canvas, { attributes: true, attributeFilter: ["data-preview", "data-width", "data-device"] });
  new MutationObserver(later).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "dir"] });
  sync();
})();

/* Device preview: the open style on a phone, tablet or desktop screen. The style is drawn again inside a frame of that
   width (its HTML as the canvas shows it, the tokens, the component's CSS and its script), so media and container
   queries answer to the device and not to this window. Wider than the canvas, the frame is scaled down to fit.
   The gallery's own demo layer doesn't run in the frame: what moves there is what the copied code does. */
(function () {
  "use strict";
  var insp = document.querySelector("[data-insp]"); if (!insp) return;
  var canvas = insp.querySelector(".insp__canvas"), spec = insp.querySelector(".insp__spec"), dock = canvas && canvas.querySelector(".insp__dock");
  var btns = Array.prototype.slice.call(insp.querySelectorAll("[data-device]")); if (!canvas || !spec || !btns.length) return;
  var on = "", box = null, frame = null, raf = 0, slowT = null;
  function esc(v) { return String(v).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); }
  function doc() {
    var links = Array.prototype.map.call(document.querySelectorAll('link[rel="stylesheet"]'), function (l) { return l.href; })
      .filter(function (h) { return /\/(theme|styles|forced)\.css/.test(h); }).map(function (h) { return '<link rel="stylesheet" href="' + esc(h) + '">'; }).join("");
    var custom = document.getElementById("ug-custom"), cs = getComputedStyle(spec), cc = getComputedStyle(canvas);
    var theme = canvas.dataset.preview || (document.documentElement.dataset.theme === "dark" ? "dark" : "light");
    var js = window.UG && UG.script ? '<script src="' + esc(new URL("../assets/js/patterns/" + UG.script, location.href).href) + '"><\/script>' : "";
    return '<!doctype html><html lang="en" data-theme="' + theme + '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' +
      '<base href="' + esc(location.href) + '">' + links + (custom ? "<style>" + custom.textContent + "</style>" : "") + (window.UGTweak ? "<style>" + UGTweak.text() + "</style>" : "") +
      "<style>html, body { margin: 0; min-height: 100%; } body { display: grid; place-items: center; min-height: 100vh; box-sizing: border-box; padding: 24px 16px; " +
      "background: " + cc.backgroundColor + "; color: " + cs.color + "; font: " + cs.fontSize + "/" + cs.lineHeight + " " + cs.fontFamily + "; } .specimen { max-width: 100%; }</style></head>" +
      '<body class="canvas dev-body"><div class="specimen"' + (spec.dataset.force ? ' data-force="' + esc(spec.dataset.force) + '"' : "") + ">" + spec.innerHTML + "</div>" + js + "</body></html>";
  }
  function fit() {
    if (!box) return;
    var w = +box.dataset.w, room = canvas.clientWidth - 32, z = Math.min(1, room / w);
    var h = Math.max(320, canvas.clientHeight - (dock ? dock.offsetHeight + 24 : 0) - 32);
    box.style.width = Math.round(w * z) + "px"; box.style.height = h + "px";
    frame.style.width = w + "px"; frame.style.height = Math.round(h / z) + "px"; frame.style.transform = z < 1 ? "scale(" + z + ")" : "";
  }
  function draw() { raf = 0; if (!frame) return; frame.srcdoc = doc(); }
  function later() { if (on && !raf) raf = requestAnimationFrame(draw); }
  function slow() {  /* Slow-mo reaches into the frame too */
    var sw = document.querySelector("[data-slow]"), d = frame && frame.contentDocument;
    if (d && d.getAnimations) d.getAnimations().forEach(function (a) { a.playbackRate = sw && sw.checked ? 0.25 : 1; });
  }
  function set(id) {
    on = id === on ? "" : id;
    btns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.device === on)); });
    /* a device frame shows one style: a comparison closes first, and Compare with waits until the frame is gone */
    var pairSel = insp.querySelector("[data-pair]");
    if (pairSel) { if (on && pairSel.value) { pairSel.value = ""; pairSel.dispatchEvent(new Event("change")); } pairSel.disabled = !!on; }
    Array.prototype.forEach.call(insp.querySelectorAll("[data-canvas-width], [data-compare]"), function (b) { b.disabled = !!on; });
    canvas.classList.toggle("is-device", !!on);
    if (!on) { if (box) box.remove(); box = frame = null; clearInterval(slowT); slowT = null; return; }
    var b = btns.filter(function (x) { return x.dataset.device === on; })[0], name = insp.querySelector("[data-insp-name]");
    if (!box) {
      box = document.createElement("div"); box.className = "dev";
      frame = document.createElement("iframe"); frame.className = "dev__frame"; box.appendChild(frame);
      canvas.insertBefore(box, spec.nextSibling);
      slowT = setInterval(slow, 150);
    }
    box.dataset.w = b.dataset.w;
    frame.title = b.textContent.trim() + " pixels wide: " + (name ? name.textContent : "the open style") + " on a " + on;
    fit(); draw();
    if (window.UGTrack) UGTrack("device", on);
  }
  btns.forEach(function (b) { b.addEventListener("click", function () { set(b.dataset.device); }); });
  new MutationObserver(later).observe(spec, { childList: true, subtree: true, attributes: true, characterData: true });
  new MutationObserver(later).observe(canvas, { attributes: true, attributeFilter: ["data-preview"] });
  new MutationObserver(later).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  if ("ResizeObserver" in window) new ResizeObserver(fit).observe(canvas); else window.addEventListener("resize", fit);
})();

/* A small piece (under 260px) is drawn up to a quarter larger on its card, so a button is not lost in it. Wide pieces, an open style
   and copied code keep the real size. Set before the card is on screen, and the card's height never changes. */
(function () {
  if (!("IntersectionObserver" in window)) return;
  var near = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      near.unobserve(e.target);
      var spec = e.target.querySelector(".canvas > .specimen"), box = spec && spec.parentNode;
      if (!spec || !spec.children.length || !box.clientWidth) return;
      var w = 0; [].forEach.call(spec.children, function (c) { w = Math.max(w, c.getBoundingClientRect().width); });
      var h = spec.getBoundingClientRect().height, k = Math.min(1.25, box.clientWidth * .7 / w, box.clientHeight * .6 / h);
      if (w && w < 260 && k > 1.05) spec.style.zoom = k.toFixed(2);
    });
  }, { rootMargin: "400px" });
  document.querySelectorAll(".card--tile").forEach(function (c) { near.observe(c); });
})();
