/* UI Gallery · menu.js · keyboard and opening for role="menu" (WAI-ARIA APG menu button pattern). MIT, no dependencies.
   Mark each menu with data-ug="menu". It gets roving focus: ↑ ↓ move, Home and End jump, typing jumps to the
   next item whose label starts with what was typed, Enter and Space choose. Checkbox and radio items flip
   aria-checked. Items with aria-disabled="true" stay focusable (so people learn they exist) but can't be chosen.
   Button: give it aria-haspopup="menu" and aria-controls="<menu id>", and hide the menu. The button then opens
   it (click, Enter, Space, ↓ or ↑); Esc, choosing an item, Tab or a click outside close it, and Esc and choosing
   return focus to the button.
   Submenus: an item with aria-haspopup="menu" and aria-controls="<submenu id>", the submenu inside the menu and
   hidden. → opens it and ← or Esc closes it (mirrored in right-to-left); pointing at the item opens it after a
   short delay. A menu that is open when the page loads stays open until someone uses its button. */
(function () {
  var ITEM = '[role^="menuitem"]', typed = '', typedAt = 0;
  function own(m) { return Array.prototype.filter.call(m.querySelectorAll(ITEM), function (i) { return i.closest('[role="menu"]') === m; }); }
  function off(i) { return i.disabled || i.getAttribute('aria-disabled') === 'true'; }
  /* Lookups start at the element and widen one ancestor at a time, so the nearest match wins: a look pasted more
     than once with the same ids still pairs each button with its own menu. A lone copy finds the same element
     document.getElementById would. */
  function near(from, sel) {
    for (var p = from; p && p.nodeType === 1; p = p.parentElement) { var f = p.querySelector(sel); if (f) return f; }
    return document.querySelector(sel);
  }
  function byId(id, from) { return id ? near(from, '[id="' + CSS.escape(id) + '"]') : null; }
  function subOf(i) { return i && i.getAttribute('aria-haspopup') === 'menu' ? byId(i.getAttribute('aria-controls'), i) : null; }
  function parentItem(m) { return m.id ? near(m, ITEM + '[aria-controls="' + CSS.escape(m.id) + '"]') : null; }
  function trigger(m) { return m.id ? near(m, '[aria-controls="' + CSS.escape(m.id) + '"]:not(' + ITEM + ')') : null; }
  function top(m) { var p; while ((p = parentItem(m))) m = p.closest('[role="menu"]'); return m; }
  function rove(m, item) {
    own(m).forEach(function (i) { i.tabIndex = i === item ? 0 : -1; });
    if (item) item.focus();
  }
  function shutSubs(m) {
    own(m).forEach(function (i) {
      var s = subOf(i); if (!s || s.hidden) return;
      shutSubs(s); s.hidden = true; i.setAttribute('aria-expanded', 'false');
    });
  }
  function openSub(i, focus) {
    var s = subOf(i); if (!s || off(i)) return;
    shutSubs(i.closest('[role="menu"]'));
    s.hidden = false; i.setAttribute('aria-expanded', 'true');
    if (focus) rove(s, own(s)[0]);
  }
  function closeSub(s, refocus) {
    var p = parentItem(s); shutSubs(s); s.hidden = true;
    if (p) { p.setAttribute('aria-expanded', 'false'); if (refocus) p.focus(); }
  }
  function close(m, refocus) {
    var t = trigger(m); shutSubs(m);
    if (!t || m.hidden) return;
    m.hidden = true; m.ugOpened = false; t.setAttribute('aria-expanded', 'false');
    if (refocus) t.focus();
  }
  function open(m, last) {
    var t = trigger(m), list = own(m);
    m.hidden = false; m.ugOpened = true; if (t) t.setAttribute('aria-expanded', 'true');
    rove(m, last ? list[list.length - 1] : list[0]);
  }
  function choose(m, item) {
    if (off(item)) return;
    if (subOf(item)) { openSub(item, true); return; }
    var role = item.getAttribute('role');
    if (role === 'menuitemcheckbox') item.setAttribute('aria-checked', String(item.getAttribute('aria-checked') !== 'true'));
    else if (role === 'menuitemradio') {
      var group = item.closest('[role="group"]') || m;
      Array.prototype.forEach.call(group.querySelectorAll('[role="menuitemradio"]'), function (r) { r.setAttribute('aria-checked', String(r === item)); });
    } else close(top(m), true);
  }
  function wire(m) {
    if (m.dataset.ugReady) return; m.dataset.ugReady = '1';
    var first = own(m)[0]; rove(m, null); if (first) first.tabIndex = 0;
    m.addEventListener('keydown', function (e) {
      var menu = e.target.closest('[role="menu"]'); if (!menu || !m.contains(menu)) return;
      var list = own(menu), at = list.indexOf(document.activeElement), k = e.key, next = null;
      var rtl = getComputedStyle(menu).direction === 'rtl', inward = rtl ? 'ArrowLeft' : 'ArrowRight', outward = rtl ? 'ArrowRight' : 'ArrowLeft';
      var nested = !!parentItem(menu);
      if (k === 'ArrowDown') next = list[(at + 1) % list.length];
      else if (k === 'ArrowUp') next = list[(at - 1 + list.length) % list.length];
      else if (k === 'Home') next = list[0];
      else if (k === 'End') next = list[list.length - 1];
      else if (k === inward && at > -1 && subOf(list[at])) { e.preventDefault(); openSub(list[at], true); return; }
      else if (nested && (k === outward || k === 'Escape')) { e.preventDefault(); e.stopPropagation(); closeSub(menu, true); return; }
      else if (k === 'Escape') { if (menu.ugOpened) { e.preventDefault(); e.stopPropagation(); } close(menu, true); return; }
      else if (k === 'Tab') { var t = top(menu); if (t.ugOpened) close(t, false); else shutSubs(t); return; }
      else if ((k === 'Enter' || k === ' ') && at > -1 && !/^(BUTTON|A)$/.test(list[at].tagName)) { e.preventDefault(); choose(menu, list[at]); return; }
      else if (k.length === 1 && /\S/.test(k) && !e.ctrlKey && !e.metaKey && !e.altKey) {
        var now = Date.now(); typed = (now - typedAt < 600 ? typed : '') + k.toLowerCase(); typedAt = now;
        for (var n = typed.length > 1 ? 0 : 1; n <= list.length; n++) {
          var c = list[(at + n + list.length) % list.length];
          if (c && c.textContent.trim().toLowerCase().indexOf(typed) === 0) { next = c; break; }
        }
      }
      if (next) { e.preventDefault(); rove(menu, next); }
    });
    m.addEventListener('click', function (e) {
      var item = e.target.closest(ITEM); if (!item || !m.contains(item)) return;
      var menu = item.closest('[role="menu"]'); rove(menu, item); choose(menu, item);
    });
    /* pointing at an item with a submenu opens it after a short delay; leaving closes it after a longer one,
       so the pointer can cross the gap to the submenu */
    Array.prototype.forEach.call(m.querySelectorAll(ITEM + '[aria-haspopup="menu"]'), function (p) {
      var s = subOf(p), area = p.parentElement, timer; if (!s) return;
      p.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'mouse') return; clearTimeout(timer); timer = setTimeout(function () { openSub(p, false); }, 150); });
      area.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && e.target === area) clearTimeout(timer); });
      area.addEventListener('pointerleave', function (e) {
        if (e.pointerType !== 'mouse') return; clearTimeout(timer);
        timer = setTimeout(function () { if (!s.hidden && !s.contains(document.activeElement)) closeSub(s, false); }, 300);
      });
    });
    var t = trigger(m); if (!t) return;
    t.setAttribute('aria-expanded', String(!m.hidden));
    t.addEventListener('click', function () { if (off(t)) return; if (m.hidden) open(m); else close(m, true); });
    t.addEventListener('keydown', function (e) {
      if (off(t)) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(m, e.key === 'ArrowUp'); }
    });
    document.addEventListener('pointerdown', function (e) { if (m.ugOpened && !m.contains(e.target) && !t.contains(e.target)) close(m, false); });
  }
  /* A <details data-ug="dismiss"> used as a small popup (the Creative split buttons): Esc, a click outside or choosing
     one of its buttons closes it, and Esc and choosing return focus to its summary. Wired once, on the document. */
  var LIGHT = 'details[data-ug="dismiss"][open]';
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || e.defaultPrevented) return;
    var d = e.target.closest && e.target.closest(LIGHT); if (!d) return;
    e.preventDefault(); d.open = false; d.querySelector('summary').focus();
  });
  document.addEventListener('click', function (e) {
    Array.prototype.forEach.call(document.querySelectorAll(LIGHT), function (d) {
      if (!d.contains(e.target)) { d.open = false; return; }
      var b = e.target.closest('button'); if (b && d.contains(b)) { d.open = false; d.querySelector('summary').focus(); }
    });
  });
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="menu"]'), wire); }
  window.UGMenu = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
