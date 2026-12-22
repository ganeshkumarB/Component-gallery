/* UI Gallery · appbar.js · the top app bar's narrow menu and its shortcut hint. MIT, no dependencies.
   Mark the <header> with data-ug="appbar". Works by event delegation, so bars added later need no setup.
   - Menu button (aria-expanded, aria-controls="<nav id>"): shown by CSS only on narrow bars. A click flips
     aria-expanded and CSS shows the links under the bar. Esc inside the open menu closes it and returns focus to
     the button; so does a click outside a menu this script opened (one open in the HTML stays open).
   - Search: on Apple devices the hint reads ⌘ K and aria-keyshortcuts says Meta+K. The shortcut itself belongs to
     your command palette (palette.js listens for Ctrl K and ⌘K); open the same palette from the button's click. */
(function () {
  var BAR = '[data-ug="appbar"]', TOGGLE = '[aria-controls][aria-expanded]';
  var apple = /mac|iphone|ipad|ipod/i.test((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "");
  function shown(el) { return !!(el && el.getClientRects().length); }
  function set(t, open) { t.setAttribute("aria-expanded", String(open)); t.ugOpened = open; }

  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest(BAR + " " + TOGGLE);
    if (t) { set(t, t.getAttribute("aria-expanded") !== "true"); return; }
    Array.prototype.forEach.call(document.querySelectorAll(BAR + ' [aria-controls][aria-expanded="true"]'), function (b) {
      var bar = b.closest(BAR);
      if (b.ugOpened && !bar.contains(e.target)) set(b, false);
    });
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var bar = e.target.closest && e.target.closest(BAR); if (!bar) return;
    var t = bar.querySelector(TOGGLE + '[aria-expanded="true"]');
    if (!t || !shown(t)) return;
    var nav = document.getElementById(t.getAttribute("aria-controls"));
    if (e.target !== t && !(nav && nav.contains(e.target))) return;
    set(t, false); t.focus(); e.preventDefault();
  });

  var HINT = BAR + ' [aria-keyshortcuts="Control+K"]';
  function mac(b) {
    b.setAttribute("aria-keyshortcuts", "Meta+K");
    var k = b.querySelector("kbd"); if (k) k.textContent = "⌘ K";
  }
  function scan() { Array.prototype.forEach.call(document.querySelectorAll(HINT), mac); }
  if (!apple) return;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scan); else scan();
  /* bars drawn later (a gallery redrawing its preview): only the added nodes are searched, never the whole page */
  new MutationObserver(function (list) {
    for (var i = 0; i < list.length; i++) for (var j = 0; j < list[i].addedNodes.length; j++) {
      var n = list[i].addedNodes[j]; if (n.nodeType !== 1) continue;
      if (n.matches(HINT)) mac(n); else if (n.firstElementChild) Array.prototype.forEach.call(n.querySelectorAll(HINT), mac);
    }
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
