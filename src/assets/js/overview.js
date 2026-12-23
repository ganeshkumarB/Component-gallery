/* UI Gallery · overview: group filter (kept in the URL hash) and fitting each tile's specimen into its frame. No dependencies. */
(function () {
  "use strict";
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var tiles = $$(".ov"), chips = $$(".chip[data-group]"), shown = document.querySelector("[data-ov-shown]");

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

  function apply(group) {
    var n = 0;
    tiles.forEach(function (t) { var ok = !group || t.dataset.group === group; t.hidden = !ok; if (ok) n++; });
    chips.forEach(function (c) { c.setAttribute("aria-pressed", String((c.dataset.group || "") === group)); });
    $$(".rail [data-rail]").forEach(function (a) { if (a.dataset.rail === group) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    if (shown) shown.textContent = n;
    var on = chips.filter(function (c) { return (c.dataset.group || "") === group; })[0];
    if (on && on.scrollIntoView) on.scrollIntoView({ block: "nearest", inline: "nearest" });  /* the chip row scrolls on narrow screens */
    fitAll();
  }
  function fromHash() {
    var g = decodeURIComponent(location.hash.slice(1)).toLowerCase();
    return chips.some(function (c) { return c.dataset.group === g; }) ? g : "";
  }
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var g = c.dataset.group || "";
      history.replaceState(null, "", g ? "#" + g : location.pathname + location.search);
      apply(g);
    });
  });
  window.addEventListener("hashchange", function () { apply(fromHash()); });

  var g0 = fromHash();
  if (g0) apply(g0);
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
  var box = document.querySelector("[data-today]"); if (!box) return;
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
