/* UI Gallery · usage numbers. Counts page views and a few named events with GoatCounter: no cookies, nothing that
   identifies a person, no data sold. The site's code comes from <meta name="ug-analytics"> (SITE["analytics"] in
   tools/build.py); without it nothing is loaded and nothing is sent.
   Nothing is sent either when the browser asks not to be tracked (Do Not Track or Global Privacy Control), on a local
   address, or inside a frame. UGTrack("copy", "button", "html") still records the event in UGTrack.log (the last 50,
   this page only), so the events can be checked without an account.

   Events (the path GoatCounter shows is event/<name>/<detail>...):
     copy/<component>/<style>/<what>   a copy button: html, css, both, or the code tab shown (react, vue, prompt...)
     figma/<component>/<style>         Copy for Figma, a single look or a component set
     download/<file>                   a download link or button
     search-none/<words>               a search that found nothing, once the typing stops (first 40 characters)
     vibe/<id>  device/<id>  slowmo/<on|off>  view/<component>/<style>   the Phase 1 tools, and a style opened */
(function () {
  "use strict";
  var meta = document.querySelector('meta[name="ug-analytics"]'), code = meta ? meta.content.replace(/[^a-z0-9-]/gi, "") : "", log = [], wait = [];
  var framed = false; try { framed = window.top !== window; } catch (e) { framed = true; }
  var off = navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl === true || framed ||
            /^(localhost$|127\.|10\.|192\.168\.|\[::1\]|0\.0\.0\.0$)/.test(location.hostname);
  if (code && !off) {
    var s = document.createElement("script"); s.async = true; s.src = "https://gc.zgo.at/count.js";
    s.setAttribute("data-goatcounter", "https://" + code + ".goatcounter.com/count");
    s.onload = function () { wait.splice(0).forEach(send); };  /* events from before the counter arrived */
    document.head.appendChild(s);
  }
  function clean(x) { return String(x == null ? "" : x).toLowerCase().replace(/[^a-z0-9 ._-]+/g, " ").trim().replace(/\s+/g, "-").slice(0, 40); }
  function track() {
    var parts = Array.prototype.map.call(arguments, clean).filter(Boolean); if (!parts.length) return;
    var path = "event/" + parts.join("/");
    log.push(path); if (log.length > 50) log.shift();
    if (code && !off) send({ path: path, title: parts[0], event: true });
  }
  function send(ev) {
    if (window.goatcounter && window.goatcounter.count) window.goatcounter.count(ev);
    else if (wait.length < 20) wait.push(ev);
  }
  track.log = log; track.on = !!code && !off;
  window.UGTrack = track;

  function slug() {
    var m = document.querySelector("main[data-component]"); if (m) return m.getAttribute("data-component");
    var seg = location.pathname.replace(/\/index\.html$/, "").split("/").filter(Boolean); return seg[seg.length - 1] || "home";
  }
  function styleOf(b) {  /* the style a button belongs to: its own data-for / data-figma, or the one open in the Inspector */
    var id = b.getAttribute("data-for") || b.getAttribute("data-figma") || "";
    if (!id) { var look = document.querySelector('.insp input[name="insp-look"]'); id = look ? look.value : ""; }
    return id.replace(/^insp-/, "");
  }
  function shownLang(b) {
    var box = b.closest(".code, .insp__code, .pg"), tab = box && box.querySelector('[role="tab"][aria-selected="true"], [data-lang][aria-pressed="true"]');
    return tab ? tab.getAttribute("data-lang") : "code";
  }
  /* a style opened: the page's address names it (#look-solid, #style-jelly) */
  function opened() {
    var m = /^#(?:look|style)-([\w-]+)$/.exec(location.hash);
    if (m && document.querySelector("[data-insp]")) track("view", slug(), m[1]);
  }
  window.addEventListener("hashchange", opened); opened();

  document.addEventListener("click", function (e) {
    var t = e.target; if (!t || !t.closest) return;
    var b = t.closest("[data-figma], [data-figma-set]");
    if (b) return track("figma", slug(), b.hasAttribute("data-figma-set") ? "component-set" : styleOf(b));
    b = t.closest("[data-copy][data-for]");
    if (b) return track("copy", slug(), styleOf(b), b.getAttribute("data-copy"));
    b = t.closest("[data-copy-active], [data-insp-copy], [data-pg-copy]");
    if (b) return track("copy", slug(), styleOf(b), shownLang(b));
    b = t.closest("[data-tp-copy]");
    if (b) return track("copy", "theme", "tokens.css");
    b = t.closest("a[download]");
    if (b) return track("download", (b.getAttribute("download") || b.getAttribute("href") || "file").split("/").pop());
    b = t.closest("[data-tp-download]");
    if (b) return track("download", "tokens.css");
    b = t.closest("[data-coll-zip], [data-coll-download], [data-icn-download]");
    if (b) return track("download", b.hasAttribute("data-icn-download") ? "icon" : "collection");
  }, true);
})();
