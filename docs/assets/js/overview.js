/* Kalai Kit · overview: the list's filters (a group comes from the address, #forms) and fitting each tile's specimen into its frame. No dependencies. */
(function () {
  "use strict";
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var tiles = $$(".ov"), shown = document.querySelector("[data-ov-shown]"),
      inGroup = document.querySelector("[data-ov-in]"), allBtn = document.querySelector("[data-ov-all]");

  /* fit: shrink a specimen until it fits its frame; past a floor it is cropped from the top instead */
  var MIN = 0.42;
  function fit(t) {
    var cv = t.querySelector(".ov__canvas"), sp = t.querySelector(".ov__spec");
    if (!cv || !sp || t.hidden) return;
    sp.style.setProperty("--fit", "1"); sp.classList.remove("is-cropped");
    var cs = getComputedStyle(cv), w = cv.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight),
        h = cv.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom),
        r = sp.getBoundingClientRect(), z = Math.min(1, w / r.width, h / r.height);
    if (z < MIN) { z = Math.min(1, Math.max(MIN, w / r.width)); sp.classList.toggle("is-cropped", r.height * z > h); }
    sp.style.setProperty("--fit", String(Math.floor(z * 100) / 100));
  }
  function fitAll() { tiles.forEach(fit); }

  /* the browser's tools (on the front page): a name filter, a sort, grid or list, and favourite components.
     Favourites are whole components, kept in this browser (ug-fav); saved styles stay in the collection (ug-saved). */
  var grid = document.querySelector("[data-ov-grid]"), qIn = document.querySelector("[data-ov-q]"), sortSel = document.querySelector("[data-ov-sort]"),
      viewBtns = $$("[data-ov-view]"), favChip = document.querySelector("[data-ov-favs]"), favN = document.querySelector("[data-ov-favn]"),
      empty = document.querySelector("[data-ov-empty]"), ask = document.querySelector("[data-ov-request]"), vibeSel = document.querySelector("[data-ov-vibe]"),
      st = { group: "", q: "", fav: false, sort: "group", view: "grid", vibe: "" };
  /* how many of a component's styles have the chosen vibe (data-vibes="classic:3 soft:2") */
  function vn(t) { var m = (" " + (t.dataset.vibes || "") + " ").match(new RegExp(" " + st.vibe + ":(\\d+) ")); return m ? +m[1] : 0; }
  function favs() { try { var v = JSON.parse(localStorage.getItem("ug-fav") || "[]"); return Array.isArray(v) ? v.filter(function (k) { return typeof k === "string"; }) : []; } catch (e) { return []; } }
  function say(m) { if (window.UGCopy && UGCopy.say) UGCopy.say(m); }
  function syncFavs() {
    var list = favs();
    $$("[data-fav]").forEach(function (b) {
      var on = list.indexOf(b.dataset.fav) > -1;
      b.setAttribute("aria-pressed", String(on));
      b.setAttribute("aria-label", (on ? "Remove " + b.dataset.name + " from" : "Add " + b.dataset.name + " to") + " favourites");
      b.title = on ? "Favourite · press to remove" : "Add to favourites";
    });
    if (favChip) { favChip.hidden = !list.length && !st.fav; if (favN) favN.textContent = list.length; }
    return list;
  }
  /* the filter also finds styles: the search index (loaded on first use) gives each look and pattern with its component */
  var stylesBox = document.querySelector("[data-ov-styles]"), index = null, loading = null, hitSlugs = {};
  function loadIndex() {
    if (index || loading || !grid || !grid.dataset.index) return;
    loading = fetch(grid.dataset.index).then(function (r) { return r.json(); }).then(function (d) {
      index = d.filter(function (e) { return e.k === "Look" || e.k === "Pattern" || e.k === "Creative"; })
               .map(function (e) { return { t: e.t, n: e.t.toLowerCase(), x: (e.x || "").toLowerCase(), c: e.c, u: e.u, s: e.u.split("/")[0] }; });
      if (st.q) apply(st.group);
    }, function () { index = []; });
  }
  function styleHits() {
    hitSlugs = {};
    if (!stylesBox) return;
    var q = st.q, hits = [];
    if (index && q.length >= 2) {
      hits = index.filter(function (e) { return e.n.indexOf(q) > -1; });
      if (!hits.length) hits = index.filter(function (e) { return e.x.indexOf(q) > -1; });  /* then families and tags */
      hits.forEach(function (e) { hitSlugs[e.s] = true; });
    }
    stylesBox.hidden = !hits.length;
    var ul = stylesBox.querySelector("ul"), more = stylesBox.querySelector("[data-ov-styles-more]"), n = stylesBox.querySelector("[data-ov-styles-n]");
    ul.innerHTML = ""; if (n) n.textContent = hits.length;
    hits.slice(0, 12).forEach(function (e) {
      var li = document.createElement("li"), a = document.createElement("a"), c = document.createElement("span");
      a.href = "../" + e.u; a.textContent = e.t + " "; c.textContent = e.c; a.appendChild(c); li.appendChild(a); ul.appendChild(li);
    });
    if (more) { more.hidden = hits.length <= 12; more.textContent = hits.length > 12 ? "and " + (hits.length - 12) + " more: keep typing to narrow them" : ""; }
  }
  function flat() { if (grid) grid.toggleAttribute("data-flat", st.sort !== "group" || st.view === "list"); }

  function apply(group) {
    st.group = group;
    var n = 0, list = st.fav ? favs() : null;
    styleHits();
    tiles.forEach(function (t) {
      var ok = (!group || t.dataset.group === group) && (!st.q || (t.dataset.name || "").indexOf(st.q) > -1 || hitSlugs[t.dataset.slug]) && (!list || list.indexOf(t.dataset.slug) > -1) && (!st.vibe || vn(t) > 0);
      t.hidden = !ok; if (ok) n++;
      /* with a vibe chosen, a tile counts its styles of that vibe */
      var nEl = t.querySelector(".ov__n"), unit = nEl && nEl.querySelector(".ov__unit");
      if (unit && t.dataset.n && vibeSel) {
        nEl.firstChild.nodeValue = st.vibe ? vn(t) : t.dataset.n;
        unit.textContent = st.vibe ? " " + vibeSel.options[vibeSel.selectedIndex].text.toLowerCase() : " styles";
      }
    });
    $$(".rail [data-rail]").forEach(function (a) { if (a.dataset.rail === group) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    if (shown) shown.textContent = n;
    if (empty) empty.hidden = n > 0;
    if (!n && ask) ask.href = "requests/" + (st.q ? "?name=" + encodeURIComponent(st.q.slice(0, 60)) : "");
    /* no buttons for the groups: the count says which one is showing, and Show all is the way back */
    if (inGroup) { inGroup.hidden = !group; inGroup.querySelector("[data-ov-group]").textContent = group.charAt(0).toUpperCase() + group.slice(1); }
    if (allBtn) allBtn.hidden = !group;
    fitAll();
  }
  function fromHash() {
    var g = decodeURIComponent(location.hash.slice(1)).toLowerCase();
    return tiles.some(function (t) { return t.dataset.group === g; }) ? g : "";
  }
  if (allBtn) allBtn.addEventListener("click", function () {
    history.replaceState(null, "", location.pathname + location.search);
    apply(""); toList();
    if (qIn) qIn.focus({ preventScroll: true });  /* the button is gone now, so the focus goes to the filter */
  });
  /* the list stands under the front page's first screen: a group in the address, or a filter used far down, brings its start into view */
  var all = document.getElementById("components"), bar = document.querySelector(".bar");
  function toList(always) {
    if (!all) return;
    var top = grid.getBoundingClientRect().top, under = bar.getBoundingClientRect().bottom;
    if (always || top < under - 60) all.scrollIntoView({ block: "start", behavior: "instant" });
  }
  window.addEventListener("hashchange", function () { apply(fromHash()); if (fromHash()) toList(true); });
  window.addEventListener("load", function () { if (fromHash()) toList(true); });

  if (grid) {
    if (qIn) {
      qIn.addEventListener("focus", loadIndex);
      qIn.addEventListener("input", function () { loadIndex(); st.q = qIn.value.trim().toLowerCase(); apply(st.group); });
      qIn.addEventListener("keydown", function (e) { if (e.key === "Escape" && qIn.value) { qIn.value = ""; st.q = ""; apply(st.group); e.stopPropagation(); } });
    }
    if (sortSel) sortSel.addEventListener("change", function () {
      st.sort = sortSel.value;
      var key = st.sort === "az" ? function (a, b) { return a.dataset.name < b.dataset.name ? -1 : 1; }
              : st.sort === "new" ? function (a, b) { var x = a.dataset.added || "", y = b.dataset.added || ""; return x === y ? a.dataset.i - b.dataset.i : (x < y ? 1 : -1); }
              : st.sort === "styles" ? function (a, b) { return b.dataset.n - a.dataset.n || (a.dataset.name < b.dataset.name ? -1 : 1); }
              : function (a, b) { return a.dataset.i - b.dataset.i; };
      tiles.slice().sort(key).forEach(function (t) { grid.appendChild(t); });
      flat(); fitAll();
      say("Sorted " + sortSel.options[sortSel.selectedIndex].text.toLowerCase());
    });
    function setView(v, quiet) {
      st.view = v === "list" ? "list" : "grid";
      grid.dataset.view = st.view;
      viewBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.ovView === st.view)); });
      try { localStorage.setItem("ug-ov-view", st.view); } catch (e) {}
      flat(); fitAll();
      if (!quiet) say(st.view === "list" ? "List view" : "Grid view");
    }
    viewBtns.forEach(function (b) { b.addEventListener("click", function () { setView(b.dataset.ovView); }); });
    var v0 = "grid"; try { v0 = localStorage.getItem("ug-ov-view") || "grid"; } catch (e) {}
    setView(v0, true);
    grid.addEventListener("click", function (e) {
      var b = e.target.closest("[data-fav]"); if (!b) return;
      var list = favs(), i = list.indexOf(b.dataset.fav);
      if (i > -1) list.splice(i, 1); else list.push(b.dataset.fav);
      try { localStorage.setItem("ug-fav", JSON.stringify(list)); } catch (err) {}
      syncFavs();
      document.dispatchEvent(new CustomEvent("ug:store"));
      say(i > -1 ? "Removed " + b.dataset.name + " from favourites" : "Added " + b.dataset.name + " to favourites · " + list.length + " in all");
      if (st.fav) { if (!list.length) { st.fav = false; favChip.setAttribute("aria-pressed", "false"); syncFavs(); } apply(st.group); }
    });
    if (favChip) favChip.addEventListener("click", function () {
      st.fav = !st.fav; favChip.setAttribute("aria-pressed", String(st.fav)); syncFavs(); apply(st.group);
    });
    /* the vibe is the same choice the component pages keep (ug-vibe), so it follows the reader into a page */
    if (vibeSel) {
      try { st.vibe = localStorage.getItem("ug-vibe") || ""; } catch (e) {}
      if (!vibeSel.querySelector('option[value="' + st.vibe + '"]')) st.vibe = "";
      vibeSel.value = st.vibe;
      vibeSel.addEventListener("change", function () {
        st.vibe = vibeSel.value;
        try { if (st.vibe) localStorage.setItem("ug-vibe", st.vibe); else localStorage.removeItem("ug-vibe"); } catch (e) {}
        apply(st.group);
        say(st.vibe ? vibeSel.options[vibeSel.selectedIndex].text + " styles only" : "Every vibe");
        if (window.UGTrack) UGTrack("vibe", st.vibe || "all");
      });
    }
    var reset = document.querySelector("[data-ov-reset]");
    if (reset) reset.addEventListener("click", function () {
      if (vibeSel && st.vibe) { st.vibe = ""; vibeSel.value = ""; try { localStorage.removeItem("ug-vibe"); } catch (e) {} }
      st.q = ""; st.fav = false; if (qIn) qIn.value = ""; if (favChip) favChip.setAttribute("aria-pressed", "false");
      history.replaceState(null, "", location.pathname + location.search); syncFavs(); apply("");
      if (qIn) qIn.focus();
    });
    window.addEventListener("storage", function (e) { if (e.key === "ug-fav") { syncFavs(); if (st.fav) apply(st.group); } });
    syncFavs();
  }

  var g0 = fromHash();
  if (g0 || st.vibe) apply(g0);
  /* loading step: each preview stays behind a soft placeholder until the fonts are in and it has been fitted,
     so tiles don't jump from full size to their fitted size; a slow font never holds them past 2.5s */
  var shownAll = false;
  function reveal() { if (shownAll) return; shownAll = true; fitAll(); requestAnimationFrame(function () { tiles.forEach(function (t) { t.classList.add("is-fit"); }); }); }
  setTimeout(reveal, 2500);
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(function () { fitAll(); reveal(); });
  var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(fitAll, 120); });
  fitAll();
})();

/* Component of the day (the same pick for everyone on a given date, from the components with a Creative set,
   drawn live through the embed page) and Your usage (from UGUsage, this browser only). */
(function () {
  "use strict";
  var box = document.querySelector(".today[data-today]"); if (!box) return;
  var list = []; try { list = JSON.parse(box.dataset.today); } catch (e) {}
  var names = {}; try { names = JSON.parse(box.dataset.names || "{}"); } catch (e) {}
  document.querySelectorAll(".ov__name").forEach(function (a) { names[a.getAttribute("href").replace(/\/$/, "")] = a.textContent; });
  if (list.length) {
    var d = new Date(), day = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5), p = list[day % list.length];
    var frame = box.querySelector("[data-today-frame]"), f = document.createElement("iframe");
    f.title = p.t + ", from " + p.n + ", live"; f.loading = "lazy";
    var src = function () { return "embed/?c=" + encodeURIComponent(p.s) + "&s=" + encodeURIComponent(p.i) + "&bare=1&theme=" + (document.documentElement.dataset.theme === "dark" ? "dark" : "light"); };
    f.src = src(); frame.appendChild(f);
    window.addEventListener("message", function (e) {
      if (e.source === f.contentWindow && e.data && e.data.ug === "embed-height") f.style.height = Math.max(160, Math.min(440, +e.data.h || 0)) + "px";
    });
    new MutationObserver(function () { f.src = src(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    var a = box.querySelector("[data-today-link]"); a.href = p.s + "/#creative"; a.textContent = p.n;
    box.querySelector("[data-today-style]").textContent = " · " + p.t;
  }
  var u = window.UGUsage && UGUsage.read(), wrap = box.querySelector("[data-usage]");
  function fill(sel, counts, unit) {
    var ol = wrap.querySelector(sel), top = Object.keys(counts).filter(function (k) { return names[k]; }).sort(function (x, y) { return counts[y] - counts[x]; }).slice(0, 4);
    ol.innerHTML = "";
    top.forEach(function (k) {
      var li = document.createElement("li"), link = document.createElement("a"), n = document.createElement("span");
      link.href = k + "/"; link.textContent = names[k]; n.className = "usage__n"; n.textContent = counts[k] + " " + unit + (counts[k] === 1 ? "" : "s");
      li.appendChild(link); li.appendChild(n); ol.appendChild(li);
    });
    if (!top.length) { var e = document.createElement("li"); e.className = "usage__none"; e.textContent = "Nothing yet"; ol.appendChild(e); }
    return top.length;
  }
  function show() {
    u = UGUsage.read();
    var any = fill("[data-usage-v]", u.v, "visit") + fill("[data-usage-c]", u.c, "copy");
    wrap.hidden = !any; box.classList.toggle("today--solo", !any);
  }
  if (u) {
    show();
    wrap.querySelector("[data-usage-clear]").addEventListener("click", function () { UGUsage.clear(); show(); var b = box.querySelector("[data-today-link]"); if (b) b.focus(); });
  } else box.classList.add("today--solo");
})();

/* Pick up where you left off (Discover): the components opened last in this browser, newest first. It stands on its
   own, because the front page has no Today box. */
(function () {
  "use strict";
  var sec = document.querySelector("[data-recent]"), ul = sec && sec.querySelector("[data-recent-list]"); if (!sec || !ul) return;
  var names = {}; try { names = JSON.parse(sec.dataset.names || "{}"); } catch (e) {}
  var u = window.UGUsage && UGUsage.read();
  var list = ((u && u.r) || []).filter(function (k) { return names[k]; }).slice(0, 6);
  ul.innerHTML = "";
  list.forEach(function (k) { var li = document.createElement("li"), a = document.createElement("a"); a.href = k + "/"; a.textContent = names[k]; li.appendChild(a); ul.appendChild(li); });
  sec.hidden = !list.length;
})();
