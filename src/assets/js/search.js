/* Kalai Kit · search across every component: looks, patterns, states, edge cases and guideline sections.
   The index (assets/search.json) is built with the site and fetched the first time search opens.
   Opens from the sidebar button, "/" or Ctrl/Cmd+K. A combobox with a listbox: arrows move, Enter goes, Esc closes. */
(function () {
  "use strict";
  var KIND = { Page: 30, Component: 30, Look: 8, Pattern: 6, Creative: 6, "Edge case": 4, State: 2, Guideline: 0 };
  var MAX = 40, noneT;
  var dlg, input, list, status, ask, index = null, loading = null, items = [], active = -1;

  function norm(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function load() {
    if (index) return Promise.resolve(index);
    if (!loading) loading = fetch(dlg.getAttribute("data-gs-index")).then(function (r) { return r.json(); }).then(function (data) {
      index = data.map(function (e) { e.tt = norm(e.t); e.hay = " " + norm([e.t, e.c, e.k, e.x].join(" ")).replace(/[^a-z0-9]+/g, " "); return e; });
      return index;
    }).catch(function () { loading = null; throw new Error("index"); });
    return loading;
  }
  function score(e, words, q) {
    for (var i = 0; i < words.length; i++) if (e.hay.indexOf(" " + words[i]) < 0) return -1;  /* each word starts a word */
    var s = 0;
    if (e.tt === q) s = 100;
    else if (e.tt.indexOf(q) === 0) s = 60;
    else if ((" " + e.tt).indexOf(" " + q) >= 0) s = 40;
    else if (e.tt.indexOf(q) >= 0) s = 20;
    s += s ? KIND[e.k] || 0 : (KIND[e.k] || 0) / 10;  /* a component outranks the rest only when its name matches */
    if (e.c && norm(e.c).indexOf(words[0]) === 0) s += 10;
    return s;
  }
  function search(q) {
    q = norm(q).trim();
    if (!q) return index.filter(function (e) { return e.k === "Component"; });
    var words = q.replace(/[^a-z0-9]+/g, " ").trim().split(" "), out = [];
    if (!words[0]) return [];
    index.forEach(function (e, i) { var s = score(e, words, q); if (s >= 0) out.push({ e: e, s: s, i: i }); });
    out.sort(function (a, b) { return b.s - a.s || a.i - b.i; });
    return out.map(function (x) { return x.e; });
  }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function render() {
    var q = input.value, found = search(q);
    items = found.slice(0, MAX);
    list.textContent = "";
    items.forEach(function (e, i) {
      var li = el("li", "gs__opt"); li.id = "gs-opt-" + i; li.setAttribute("role", "option"); li.setAttribute("aria-selected", "false");
      li.appendChild(el("span", "gs__title", e.t));
      li.appendChild(el("span", "gs__meta", e.c ? e.k + " · " + e.c : e.k));
      list.appendChild(li);
    });
    status.textContent = !q.trim() ? "All " + items.length + " components. Type to search looks, states and edge cases."
      : found.length ? (found.length > MAX ? "Showing " + MAX + " of " + found.length + " results" : found.length + (found.length === 1 ? " result" : " results"))
      : "No results for “" + q.trim() + "”.";
    if (ask) { ask.hidden = !q.trim() || !!found.length; ask.href = dlg.getAttribute("data-gs-root") + "describe/?q=" + encodeURIComponent(q.trim().slice(0, 300)); }
    var req = dlg.querySelector(".gs__ask--req"); if (req) { req.hidden = !q.trim() || !!found.length; req.href = dlg.getAttribute("data-gs-root") + "requests/?name=" + encodeURIComponent(q.trim().slice(0, 60)); }
    setActive(items.length ? 0 : -1);
    /* a search that finds nothing is worth knowing about: counted once the typing stops (track.js) */
    clearTimeout(noneT);
    if (q.trim() && !found.length && window.UGTrack) { var miss = q.trim(); noneT = setTimeout(function () { UGTrack("search-none", miss); }, 1200); }
  }
  function setActive(i) {
    var opts = list.children;
    if (active >= 0 && opts[active]) opts[active].setAttribute("aria-selected", "false");
    active = i;
    if (i < 0) { input.removeAttribute("aria-activedescendant"); return; }
    opts[i].setAttribute("aria-selected", "true");
    input.setAttribute("aria-activedescendant", opts[i].id);
    var lr = list.getBoundingClientRect(), or = opts[i].getBoundingClientRect();
    if (or.top < lr.top) list.scrollTop -= lr.top - or.top;
    else if (or.bottom > lr.bottom) list.scrollTop += or.bottom - lr.bottom;
  }
  function go(e) {
    var url = new URL(dlg.getAttribute("data-gs-root") + e.u, location.href);
    dlg.close();
    if (url.pathname === location.pathname) {
      if (url.hash && url.hash !== location.hash) location.hash = url.hash;
      else if (!url.hash) window.scrollTo(0, 0);
    } else location.href = url.href;
  }
  function open() {
    if (dlg.open) { input.focus(); input.select(); return; }
    dlg.showModal();
    input.select();
    status.textContent = "Loading…";
    load().then(render, function () { status.textContent = "Search could not load. Check your connection and try again."; });
  }
  function editable(t) { return t && (t.isContentEditable || /^(input|textarea|select)$/i.test(t.tagName)); }

  function init() {
    dlg = document.querySelector("[data-gs]");
    if (!dlg) return;
    input = dlg.querySelector(".gs__input"); list = dlg.querySelector(".gs__list"); status = dlg.querySelector(".gs__status"); ask = dlg.querySelector(".gs__ask");
    document.querySelectorAll("[data-gs-open]").forEach(function (b) { b.addEventListener("click", open); });
    document.addEventListener("keydown", function (ev) {
      if (ev.defaultPrevented || ev.altKey) return;
      var k = ev.key;
      if ((k === "k" || k === "K") && (ev.metaKey || ev.ctrlKey) && !ev.shiftKey) { ev.preventDefault(); open(); }
      else if (k === "/" && !ev.metaKey && !ev.ctrlKey && !editable(ev.target) && !(dlg.open)) { ev.preventDefault(); open(); }
    });
    input.addEventListener("input", function () { if (index) render(); });
    input.addEventListener("keydown", function (ev) {
      if (!items.length) return;
      if (ev.key === "ArrowDown") { ev.preventDefault(); setActive((active + 1) % items.length); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); setActive((active - 1 + items.length) % items.length); }
      else if (ev.key === "PageDown") { ev.preventDefault(); setActive(Math.min(items.length - 1, active + 8)); }
      else if (ev.key === "PageUp") { ev.preventDefault(); setActive(Math.max(0, active - 8)); }
      else if (ev.key === "Enter" && active >= 0) { ev.preventDefault(); go(items[active]); }
    });
    list.addEventListener("mousedown", function (ev) { ev.preventDefault(); });  /* keep focus in the field */
    list.addEventListener("click", function (ev) {
      var o = ev.target.closest(".gs__opt"); if (o) go(items[Array.prototype.indexOf.call(list.children, o)]);
    });
    list.addEventListener("pointermove", function (ev) {
      var o = ev.target.closest(".gs__opt"); if (o) { var i = Array.prototype.indexOf.call(list.children, o); if (i !== active) setActive(i); }
    });
    dlg.addEventListener("click", function (ev) {  /* a click on the backdrop closes it */
      if (ev.target !== dlg) return;
      var r = dlg.getBoundingClientRect();
      if (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom) dlg.close();
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
