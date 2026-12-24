/* UI Gallery · megamenu.js · the panels of a mega menu: a disclosure navigation, not a menu. MIT, no dependencies.
   Mark the <nav> with data-ug="megamenu". Class names are yours: the script reads the structure, not the names.

   The markup works alone. Each top item with a panel is a native <details name="…"> holding a <summary> and one
   panel element, so it opens and closes without this script and the shared name keeps one open at a time. Here each
   <details> becomes  <div> <button type="button" aria-expanded aria-controls> + the panel (hidden while closed) </div>,
   keeping the summary's classes, attributes and content, because a button that says "expanded" or "collapsed" and
   names its panel is what a screen reader expects in a navigation. A panel without an id is given one
   (ug-megamenu-panel-1, -2, …). Markup already written as such buttons is taken as it is. Then:
   - A click, Enter or Space on a top item opens its panel, or closes it if it is open; opening one closes the others.
     Nothing opens on hover. Focus is never moved on open: the panel follows its button in the markup, so the next
     Tab goes to its first link. There is no role="menu" and no arrow-key handling.
   - Esc with a panel open (from its button or from any link inside the nav) closes it and puts focus back on its
     button. The key press is consumed, so something around the nav that also listens for Esc does not get it.
   - A click outside the nav, or focus moving to something outside it, closes a panel that was opened here. A panel
     that was already open in the HTML is left as it is until someone uses that nav.
   - The nav makes room for a panel that is placed under the bar (position: absolute): the distance the open panel
     reaches below the bar is written to --_open on the nav, in px, and kept right as the nav or the panel changes
     size. A panel in the page's flow (the stacked layout) needs no room, so the value is 0px.
   - Each change fires a bubbling "ug:toggle" on the button, detail { open, trigger, panel, label, reason }, where
     reason is "press", "switch" (another panel opened), "escape", "outside" or "blur". Load the panel's content,
     or record the click, from there. Nothing is stored and nothing is sent anywhere.

   Navs added to the page later are found by themselves. UGMegamenu.wire(nav) sets one up by hand,
   UGMegamenu.close(nav) closes its open panel. */
(function () {
  "use strict";
  var SEL = '[data-ug="megamenu"]';
  var BTN = "button[aria-expanded][aria-controls]";
  var seq = 0;

  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function rootOf(el) { return el && el.closest ? el.closest(SEL) : null; }

  // The panel a button controls: the element it names with aria-controls, looked for inside the same nav only,
  // so two navs that were given the same ids by mistake still open their own panels
  function panelOf(btn) {
    var root = rootOf(btn), id = btn.getAttribute("aria-controls"), panel = btn.__ugPanel;
    if (!root || !id) return null;
    if (panel && panel.id === id && root.contains(panel)) return panel;
    panel = null;
    each(root.querySelectorAll("[id]"), function (el) { if (!panel && el.id === id) panel = el; });
    btn.__ugPanel = panel;
    return panel;
  }
  function buttons(root) {
    var out = [];
    each(root.querySelectorAll(BTN), function (b) { if (rootOf(b) === root && panelOf(b)) out.push(b); });
    return out;
  }
  function newId() {
    var id;
    do { seq += 1; id = "ug-megamenu-panel-" + seq; } while (document.getElementById(id));
    return id;
  }

  // <details><summary>…</summary><panel/></details>  →  <div><button aria-expanded aria-controls>…</button><panel/></div>
  function upgrade(root) {
    each(root.querySelectorAll("details"), function (d) {
      if (rootOf(d) !== root) return;
      var sum = null, panel = null, i, n;
      for (i = 0; i < d.children.length; i++) {
        n = d.children[i];
        if (n.tagName === "SUMMARY") { if (!sum) sum = n; } else if (!panel) panel = n;
      }
      if (!sum || !panel) return;
      var open = d.open, focused = document.activeElement === sum;
      var box = document.createElement("div"), btn = document.createElement("button");
      each(d.attributes, function (a) { if (a.name !== "open" && a.name !== "name") box.setAttribute(a.name, a.value); });
      each(sum.attributes, function (a) { btn.setAttribute(a.name, a.value); });
      btn.type = "button";
      while (sum.firstChild) btn.appendChild(sum.firstChild);
      if (!panel.id) panel.id = newId();
      btn.setAttribute("aria-expanded", String(open));
      btn.setAttribute("aria-controls", panel.id);
      panel.hidden = !open;
      box.appendChild(btn);
      box.appendChild(panel);
      d.parentNode.replaceChild(box, d);
      if (focused) btn.focus();
    });
    // buttons written by hand: a closed one's panel is hidden
    each(buttons(root), function (b) {
      var p = panelOf(b);
      p.hidden = b.getAttribute("aria-expanded") !== "true";
      if (ro) ro.observe(p);
    });
  }

  // How far the open panel reaches below the bar it hangs from, for the nav to keep clear (0 when it is in the flow)
  function room(root) {
    var need = 0;
    each(buttons(root), function (b) {
      if (b.getAttribute("aria-expanded") !== "true") return;
      var p = panelOf(b), box = p.offsetParent;
      if (!box || box === root || !root.contains(box) || getComputedStyle(p).position !== "absolute") return;
      var below = p.offsetTop + p.offsetHeight + (parseFloat(getComputedStyle(p).marginBottom) || 0) - (box.offsetHeight - box.clientTop);
      if (below > need) need = below;
    });
    var value = Math.max(0, Math.ceil(need)) + "px";
    if (root.style.getPropertyValue("--_open") !== value) root.style.setProperty("--_open", value);
  }

  function set(btn, open, reason) {
    var panel = panelOf(btn);
    if (!panel || (btn.getAttribute("aria-expanded") === "true") === open) return;
    btn.setAttribute("aria-expanded", String(open));
    panel.hidden = !open;
    btn.__ugOpened = open;
    btn.dispatchEvent(new CustomEvent("ug:toggle", { bubbles: true, detail: {
      open: open, trigger: btn, panel: panel, label: (btn.textContent || "").replace(/\s+/g, " ").trim(), reason: reason } }));
  }
  function openOne(root) {
    var found = null;
    each(buttons(root), function (b) { if (!found && b.getAttribute("aria-expanded") === "true") found = b; });
    return found;
  }
  // Close the open panel; only one this script opened unless every is true. Says whether one was closed.
  function close(root, reason, every) {
    var done = false;
    each(buttons(root), function (b) {
      if (b.getAttribute("aria-expanded") === "true" && (every || b.__ugOpened)) { set(b, false, reason || "close"); done = true; }
    });
    if (done) room(root);
    return done;
  }

  function wire(root) {
    if (!root || !root.matches || !root.matches(SEL)) return;
    upgrade(root);
    room(root);
    if (root.__ugMegamenu) return;
    root.__ugMegamenu = true;
    if (ro) ro.observe(root);

    root.addEventListener("click", function (e) {
      var btn = e.target.closest ? e.target.closest(BTN) : null;
      if (!btn || rootOf(btn) !== root || !panelOf(btn)) return;
      var open = btn.getAttribute("aria-expanded") !== "true";
      if (open) each(buttons(root), function (b) { if (b !== btn) set(b, false, "switch"); });
      set(btn, open, "press");
      room(root);
    });

    root.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || e.defaultPrevented) return;
      var btn = openOne(root);
      if (!btn) return;
      set(btn, false, "escape");
      room(root);
      btn.focus();
      e.preventDefault();
      e.stopPropagation();
    });

    root.addEventListener("focusout", function (e) {
      if (e.relatedTarget && !root.contains(e.relatedTarget)) close(root, "blur");
    });
  }

  // Sizes change (the window, a font arriving, a panel's content): measure again. A nav that has left the page is dropped.
  var ro = window.ResizeObserver ? new ResizeObserver(function (list) {
    var seen = [];
    each(list, function (entry) {
      var t = entry.target, root = rootOf(t);
      if (!t.isConnected || !root) { ro.unobserve(t); return; }
      if (seen.indexOf(root) < 0) { seen.push(root); room(root); }
    });
  }) : null;
  if (!ro) window.addEventListener("resize", function () { each(document.querySelectorAll(SEL), room); });

  document.addEventListener("click", function (e) {
    each(document.querySelectorAll(SEL), function (root) {
      if (root.__ugMegamenu && !root.contains(e.target)) close(root, "outside");
    });
  });

  function init(scope) {
    var el = scope && scope.querySelectorAll ? scope : document;
    if (el.matches && el.matches(SEL)) wire(el);
    each(el.querySelectorAll(SEL), wire);
  }
  window.UGMegamenu = { wire: wire, init: init, close: function (root) { return close(root, "close", true); } };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); });
  else init();
  // navs drawn later, and navs whose content is drawn again: only the added nodes are looked at
  new MutationObserver(function (list) {
    for (var i = 0; i < list.length; i++) for (var j = 0; j < list[i].addedNodes.length; j++) {
      var n = list[i].addedNodes[j];
      if (n.nodeType !== 1) continue;
      if (n.matches(SEL)) { wire(n); continue; }
      var inside = rootOf(n);
      if (inside) { if (n.tagName === "DETAILS" || n.querySelector("details")) wire(inside); } else if (n.firstElementChild) init(n);
    }
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
