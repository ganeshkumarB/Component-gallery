/* UI Gallery · toolbar.js · keyboard, toggling, menus and overflow for role="toolbar" (WAI-ARIA APG toolbar pattern).
   MIT, no dependencies. Wrap each toolbar in an element with data-ug="toolbar".
   - One control holds tabindex="0"; ← → move between controls (↑ ↓ with aria-orientation="vertical"), following
     the reading direction, so → moves to the control on the right in right-to-left pages too. Home and End jump.
     Movement wraps at the ends; add data-wrap="false" to the wrapper to stop there.
   - A <select> keeps ↑ ↓ (← → leave it). A text field keeps ← →, Home and End until the caret is at its start or
     end, then the arrow moves on.
   - Buttons with aria-pressed toggle; role="radio" buttons check one in their radiogroup. Controls with
     aria-disabled="true" stay focusable but presses do nothing (other click handlers on them don't run either).
   - A button with aria-haspopup="menu" and aria-controls opens its role="menu" (click, Enter, Space, or ↓ / ↑ in a
     horizontal toolbar): ↑ ↓ Home End move, Enter or Space choose, Esc closes and returns focus, Tab or a click
     outside close. If menu.js is on the page and wires a menu first, toolbar.js leaves that menu to it.
   - Overflow: groups with the class suffix __group--p2 (and their __sep--p2) move into the More menu when the bar
     doesn't fit: the script measures it and sets data-overflow="true" on the wrapper. Controls and their More copies
     with the same data-sync stay in step.
   - Esc hides the tooltip of the focused or pointed-at control until focus or the pointer moves on. */
(function () {
  var MENU = '[role="menu"]', ITEM = '[role^="menuitem"]';
  function off(el) { return el.disabled || el.getAttribute('aria-disabled') === 'true'; }
  function shown(el) { return el.getClientRects().length > 0; }
  function rtl(el) { return getComputedStyle(el).direction === 'rtl'; }

  /* ---- menus (a small menu button, for pages without menu.js) */
  function menuItems(m) { return Array.prototype.filter.call(m.querySelectorAll(ITEM), function (i) { return i.closest(MENU) === m; }); }
  function triggerOf(m, root) { return m.id ? root.querySelector('[aria-controls="' + m.id + '"]') : null; }
  function closeMenu(m, root, refocus) {
    var t = triggerOf(m, root); if (m.hidden) return;
    m.hidden = true; if (t) { t.setAttribute('aria-expanded', 'false'); if (refocus) t.focus(); }
  }
  function openMenu(m, root, last) {
    var t = triggerOf(m, root), list = menuItems(m);
    Array.prototype.forEach.call(root.querySelectorAll(MENU), function (o) { if (o !== m) closeMenu(o, root, false); });
    m.hidden = false; if (t) t.setAttribute('aria-expanded', 'true');
    var to = last ? list[list.length - 1] : list[0];
    list.forEach(function (i) { i.tabIndex = i === to ? 0 : -1; }); if (to) to.focus();
  }
  function wireMenu(m, root) {
    if (m.dataset.ugReady) return; m.dataset.ugReady = '1'; m.ugToolbar = true;
    var t = triggerOf(m, root); if (!t) return;
    t.addEventListener('click', function () { if (off(t)) return; if (m.hidden) openMenu(m, root); else closeMenu(m, root, true); });
    m.addEventListener('keydown', function (e) {
      var list = menuItems(m), at = list.indexOf(document.activeElement), k = e.key, to = null;
      if (k === 'ArrowDown') to = list[(at + 1) % list.length];
      else if (k === 'ArrowUp') to = list[(at - 1 + list.length) % list.length];
      else if (k === 'Home') to = list[0];
      else if (k === 'End') to = list[list.length - 1];
      else if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); closeMenu(m, root, true); return; }
      else if (k === 'Tab') { closeMenu(m, root, false); return; }
      if (to) { e.preventDefault(); list.forEach(function (i) { i.tabIndex = i === to ? 0 : -1; }); to.focus(); }
    });
    m.addEventListener('click', function (e) {
      var i = e.target.closest(ITEM); if (!i || i.closest(MENU) !== m || off(i)) return;
      var role = i.getAttribute('role');
      if (role === 'menuitemcheckbox') i.setAttribute('aria-checked', String(i.getAttribute('aria-checked') !== 'true'));
      else if (role === 'menuitemradio') {
        var g = i.closest('[role="group"]') || m;
        Array.prototype.forEach.call(g.querySelectorAll('[role="menuitemradio"]'), function (r) { r.setAttribute('aria-checked', String(r === i)); });
      } else closeMenu(m, root, true);
    });
    document.addEventListener('pointerdown', function (e) { if (!m.hidden && !m.contains(e.target) && !t.contains(e.target)) closeMenu(m, root, false); });
  }

  /* ---- the toolbar */
  function wire(root) {
    if (root.dataset.ugReady) return;
    var bar = root.querySelector('[role="toolbar"]'); if (!bar) return;
    root.dataset.ugReady = '1';
    var vertical = bar.getAttribute('aria-orientation') === 'vertical';
    function controls() {
      return Array.prototype.filter.call(bar.querySelectorAll('button, select, input, a[href]'), function (el) { return !el.closest(MENU) && shown(el); });
    }
    function stop(to) {
      Array.prototype.forEach.call(bar.querySelectorAll('button, select, input, a[href]'), function (el) { if (!el.closest(MENU)) el.tabIndex = el === to ? 0 : -1; });
    }
    function keepStop() {
      var list = controls(), cur = list.filter(function (el) { return el.tabIndex === 0; })[0];
      if (!cur && list.length) stop(list[0]);
    }
    /* state: a toggle flips, a radio checks; twins with the same data-sync follow */
    function mirror(el) {
      var key = el.getAttribute('data-sync'); if (!key) return;
      var on = (el.getAttribute('aria-pressed') || el.getAttribute('aria-checked')) === 'true';
      Array.prototype.forEach.call(root.querySelectorAll('[data-sync="' + key + '"]'), function (tw) {
        if (tw === el) return;
        var radio = /radio/.test(tw.getAttribute('role') || '');
        if (radio && on) {
          var g = tw.closest('[role="radiogroup"], [role="group"]') || root;
          Array.prototype.forEach.call(g.querySelectorAll('[role="radio"], [role="menuitemradio"]'), function (r) { r.setAttribute('aria-checked', String(r === tw)); });
        } else if (tw.hasAttribute('aria-pressed')) tw.setAttribute('aria-pressed', String(on));
        else if (tw.hasAttribute('aria-checked') && !radio) tw.setAttribute('aria-checked', String(on));
      });
    }
    root.addEventListener('click', function (e) {  /* unavailable controls ignore presses, including other handlers */
      var el = e.target.closest('button, [role^="menuitem"]');
      if (el && root.contains(el) && off(el)) { e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);
    root.addEventListener('click', function (e) {
      var el = e.target.closest('button'); if (!el || !root.contains(el)) return;
      if (el.closest(MENU)) { mirror(el); return; }  /* the menu has already flipped it */
      stop(el);
      if (el.hasAttribute('aria-pressed')) el.setAttribute('aria-pressed', String(el.getAttribute('aria-pressed') !== 'true'));
      else if (el.getAttribute('role') === 'radio') {
        var g = el.closest('[role="radiogroup"]') || bar;
        Array.prototype.forEach.call(g.querySelectorAll('[role="radio"]'), function (r) { r.setAttribute('aria-checked', String(r === el)); });
      } else return;
      mirror(el);
    });
    bar.addEventListener('focusin', function (e) { if (!e.target.closest(MENU) && controls().indexOf(e.target) > -1) stop(e.target); });
    /* an unavailable select stays focusable but can't be opened or changed */
    bar.addEventListener('mousedown', function (e) { if (e.target.matches('select') && off(e.target)) { e.preventDefault(); e.target.focus(); } });
    bar.addEventListener('keydown', function (e) {
      var el = e.target; if (el.closest(MENU)) return;
      var list = controls(), at = list.indexOf(el); if (at < 0) return;
      var k = e.key, r = !vertical && rtl(bar);
      var next = vertical ? 'ArrowDown' : (r ? 'ArrowLeft' : 'ArrowRight'), prev = vertical ? 'ArrowUp' : (r ? 'ArrowRight' : 'ArrowLeft');
      var wrap = root.getAttribute('data-wrap') !== 'false', isSel = el.matches('select'), isField = el.matches('input, textarea');
      if (k === 'Escape') { var it = el.closest('[class*="__item"]'); if (it) it.setAttribute('data-tip', 'off'); return; }
      if (isSel && (k === 'ArrowUp' || k === 'ArrowDown')) { if (off(el)) e.preventDefault(); return; }  /* the select's own keys */
      if (isSel && off(el) && (k === ' ' || k === 'Enter' || k.length === 1)) { e.preventDefault(); return; }
      if (isField && (k === 'Home' || k === 'End')) return;
      if (isField && (k === next || k === prev) && !vertical) {
        var s = el.selectionStart, n = el.value.length;
        if (s === null || el.selectionEnd !== s) return;
        if (k === next && s < n) return; if (k === prev && s > 0) return;
      }
      /* a menu button opens on ↓ / ↑ in a horizontal bar */
      if (!vertical && (k === 'ArrowDown' || k === 'ArrowUp') && el.getAttribute('aria-haspopup') === 'menu' && !off(el)) {
        var m = root.querySelector('[id="' + el.getAttribute('aria-controls') + '"]');
        if (m && m.ugToolbar) { e.preventDefault(); openMenu(m, root, k === 'ArrowUp'); }
        return;  /* a menu wired by menu.js opens itself */
      }
      var to = null;
      if (k === next) to = at + 1 < list.length ? list[at + 1] : (wrap ? list[0] : null);
      else if (k === prev) to = at > 0 ? list[at - 1] : (wrap ? list[list.length - 1] : null);
      else if (k === 'Home') to = list[0];
      else if (k === 'End') to = list[list.length - 1];
      else return;
      e.preventDefault();
      if (to) { stop(to); to.focus(); if (to.matches('input')) to.select(); }  /* a field arrives selected: type to replace */
    });
    /* tooltips: Esc hides the one under the pointer too; it comes back when the pointer or focus moves on */
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      Array.prototype.forEach.call(bar.querySelectorAll('[class*="__item"]'), function (it) { if (it.matches(':hover')) it.setAttribute('data-tip', 'off'); });
    });
    function reset(e) { var it = e.target.closest && e.target.closest('[data-tip="off"]'); if (it && !it.contains(e.relatedTarget)) it.removeAttribute('data-tip'); }
    bar.addEventListener('focusout', reset);
    bar.addEventListener('pointerout', reset);
    Array.prototype.forEach.call(root.querySelectorAll(MENU), function (m) { wireMenu(m, root); });
    /* overflow: measure the full bar without wrapping; if it doesn't fit, the --p2 groups go into More */
    /* the More button is the one whose menu id ends in -more (a page that suffixes its ids, as the gallery does with -more--card, still counts) */
    var more = root.querySelector('[aria-haspopup="menu"][aria-controls$="-more"], [aria-haspopup="menu"][aria-controls*="-more--"]'), lastW = -1;
    function measure() {
      if (vertical || !more) { keepStop(); return; }
      var w = root.clientWidth; if (w === lastW) return; lastW = w;
      /* the room the bar has, taken before measuring: a container that sizes to its content would grow with it */
      var head = bar.parentElement, hs = getComputedStyle(head), room = head.clientWidth - parseFloat(hs.paddingLeft) - parseFloat(hs.paddingRight);
      root.removeAttribute('data-overflow'); root.setAttribute('data-measure', '');
      var over = bar.scrollWidth > room + 1;
      root.removeAttribute('data-measure');
      if (over) root.setAttribute('data-overflow', 'true');
      else { var m = root.querySelector('[id="' + more.getAttribute('aria-controls') + '"]'); if (m) closeMenu(m, root, false); }
      keepStop();
    }
    if (window.ResizeObserver) new ResizeObserver(function () { measure(); }).observe(root);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { lastW = -1; measure(); });
    measure();
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="toolbar"]'), wire); }
  window.UGToolbar = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
