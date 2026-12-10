/* UI Gallery · menu.js · keyboard for role="menu" (WAI-ARIA APG menu pattern). MIT, no dependencies.
   Mark each menu with data-ug="menu". It gets roving focus: ↑ ↓ move, Home and End jump, a letter
   jumps to the next item starting with it, Enter and Space choose. Checkbox and radio items flip
   aria-checked. Optional trigger: give a button aria-haspopup="menu" aria-controls="<menu id>" and
   hide the menu; the button then opens it (click, ↓ or ↑), and Esc, Tab or a click outside close it. */
(function () {
  var ITEM = '[role^="menuitem"]';
  function items(m) {
    return Array.prototype.filter.call(m.querySelectorAll(ITEM), function (i) {
      return !i.disabled && i.getAttribute('aria-disabled') !== 'true' && i.closest('[role="menu"]') === m;
    });
  }
  function focus(m, item) {
    Array.prototype.forEach.call(m.querySelectorAll(ITEM), function (i) { i.tabIndex = i === item ? 0 : -1; });
    if (item) item.focus();
  }
  function trigger(m) { return m.id ? document.querySelector('[aria-controls="' + CSS.escape(m.id) + '"]') : null; }
  function close(m, refocus) {
    var t = trigger(m); if (!t || m.hidden) return;
    m.hidden = true; t.setAttribute('aria-expanded', 'false'); if (refocus) t.focus();
  }
  function open(m, last) {
    var t = trigger(m), list = items(m);
    m.hidden = false; if (t) t.setAttribute('aria-expanded', 'true');
    focus(m, last ? list[list.length - 1] : list[0]);
  }
  function choose(m, item) {
    var role = item.getAttribute('role');
    if (role === 'menuitemcheckbox') item.setAttribute('aria-checked', String(item.getAttribute('aria-checked') !== 'true'));
    if (role === 'menuitemradio') {
      var group = item.closest('[role="group"]') || m;
      Array.prototype.forEach.call(group.querySelectorAll('[role="menuitemradio"]'), function (r) { r.setAttribute('aria-checked', String(r === item)); });
    }
    if (role === 'menuitem') close(m, true);
  }
  function wire(m) {
    if (m.dataset.ugReady) return; m.dataset.ugReady = '1';
    focus(m, null); var first = items(m)[0]; if (first) first.tabIndex = 0;
    m.addEventListener('keydown', function (e) {
      var list = items(m), at = list.indexOf(document.activeElement), next = null, k = e.key;
      if (k === 'ArrowDown') next = list[(at + 1) % list.length];
      else if (k === 'ArrowUp') next = list[(at - 1 + list.length) % list.length];
      else if (k === 'Home') next = list[0];
      else if (k === 'End') next = list[list.length - 1];
      else if (k === 'Escape') { close(m, true); return; }
      else if (k === 'Tab') { close(m, false); return; }
      else if ((k === 'Enter' || k === ' ') && at > -1 && !/^(BUTTON|A)$/.test(list[at].tagName)) { e.preventDefault(); list[at].click(); return; }
      else if (k.length === 1 && /\S/.test(k) && !e.ctrlKey && !e.metaKey && !e.altKey) {
        for (var n = 1; n <= list.length; n++) {
          var c = list[(at + n) % list.length];
          if (c.textContent.trim().toLowerCase().indexOf(k.toLowerCase()) === 0) { next = c; break; }
        }
      }
      if (next) { e.preventDefault(); focus(m, next); }
    });
    m.addEventListener('click', function (e) {
      var item = e.target.closest(ITEM);
      if (item && items(m).indexOf(item) > -1) { focus(m, item); choose(m, item); }
    });
    var t = trigger(m); if (!t) return;
    t.setAttribute('aria-expanded', String(!m.hidden));
    t.addEventListener('click', function () { if (m.hidden) open(m); else close(m, true); });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(m, e.key === 'ArrowUp'); }
    });
    document.addEventListener('pointerdown', function (e) { if (!m.contains(e.target) && !t.contains(e.target)) close(m, false); });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="menu"]'), wire); }
  window.UGMenu = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
