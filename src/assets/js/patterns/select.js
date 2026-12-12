/* UI Gallery · select.js · selects and comboboxes (WAI-ARIA APG combobox with a listbox popup). MIT, no dependencies.
   Mark the field's wrapper with data-ug="select". Inside it: one element with role="combobox" and
   aria-controls="<listbox id>" (a <button> for a plain select, an <input> for a searchable or multiple one), and the
   role="listbox" inside the popup that is its parent. Focus stays on the combobox; the highlighted option is
   aria-activedescendant.
   ↓ ↑ Enter or Space open the list; ↑ ↓ move, Home and End jump (plain select), typing jumps to a name (plain) or
   filters (searchable); Enter chooses, Esc closes, Tab closes and moves on. In multiple mode Enter toggles, chips
   show the first two choices and “+n more”, each chip's button removes it, and Backspace in the empty field removes
   the last. A clear button (class ending in __clear) empties the choice. Options with aria-disabled="true" are
   reached but can't be chosen. A list that is open when the page loads stays open until it is used. */
(function () {
  var typed = '', typedAt = 0;
  var X = '<svg class="{c}__x" aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18M6 6l12 12"/></svg>';
  function byId(id) { return id ? document.getElementById(id) : null; }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function off(o) { return o.getAttribute('aria-disabled') === 'true'; }
  function text(o) { var t = o.querySelector('[class$="__text"]'); return (t || o).textContent.trim(); }

  function wire(r) {
    if (r.dataset.ugReady) return;
    /* the same markup can sit on a page more than once (galleries, templates): look for the list inside this select first */
    var f = r.querySelector('[role="combobox"]'), lid = f && f.getAttribute('aria-controls'), list = lid && (r.querySelector('[id="' + lid + '"]') || byId(lid));
    if (!list) return;
    r.dataset.ugReady = '1';
    var c = r.classList[0], pop = list.parentElement, typing = f.tagName === 'INPUT';
    var multi = list.getAttribute('aria-multiselectable') === 'true';
    function all() { return Array.prototype.slice.call(list.querySelectorAll('[role="option"]')); }
    function shown() { return all().filter(function (o) { return !o.hidden; }); }
    function active() { return list.querySelector('.' + c + '__option--active'); }
    function isOpen() { return !pop.hidden; }
    function setActive(o) {
      all().forEach(function (x) { x.classList.toggle(c + '__option--active', x === o); });
      if (!o) { f.removeAttribute('aria-activedescendant'); return; }
      f.setAttribute('aria-activedescendant', o.id);
      var lr = list.getBoundingClientRect(), or = o.getBoundingClientRect();
      if (or.top < lr.top) list.scrollTop -= lr.top - or.top;
      else if (or.bottom > lr.bottom) list.scrollTop += or.bottom - lr.bottom;
    }
    function firstPick(last) {
      var vis = shown(), sel = vis.filter(function (o) { return o.getAttribute('aria-selected') === 'true'; })[0];
      if (sel && !last) return sel;
      var ok = vis.filter(function (o) { return !off(o); });
      return last ? ok[ok.length - 1] : ok[0];
    }
    function filter(q) {
      q = q.trim().toLowerCase();
      all().forEach(function (o) { o.hidden = !!q && text(o).toLowerCase().indexOf(q) < 0; });
      each(list.querySelectorAll('[role="group"]'), function (g) { g.hidden = !g.querySelector('[role="option"]:not([hidden])'); });
      var note = pop.querySelector('.' + c + '__note');
      if (q && !shown().length) {
        if (!note) { note = document.createElement('p'); note.className = c + '__note'; note.setAttribute('role', 'status'); pop.appendChild(note); }
        note.textContent = list.getAttribute('data-none') + ' “' + q + '”.';
      } else if (note && list.getAttribute('aria-busy') !== 'true') note.remove();
      setActive(isOpen() ? firstPick(false) : null);
    }
    function open(last) {
      if (f.disabled) return;
      pop.hidden = false; r.ugOpened = true; f.setAttribute('aria-expanded', 'true');
      setActive(firstPick(last));
    }
    function close(refocus) {
      if (pop.hidden) return;
      pop.hidden = true; r.ugOpened = false; f.setAttribute('aria-expanded', 'false'); setActive(null);
      if (typing && !multi) { var s = all().filter(function (o) { return o.getAttribute('aria-selected') === 'true'; })[0]; f.value = s ? text(s) : ''; filter(''); setActive(null); }
      if (refocus) f.focus();
    }
    function chips() {
      var entry = f.parentElement, sel = all().filter(function (o) { return o.getAttribute('aria-selected') === 'true'; });
      each(entry.querySelectorAll('.' + c + '__chip, .' + c + '__more'), function (x) { x.remove(); });
      sel.slice(0, 2).forEach(function (o) {
        var name = text(o), chip = document.createElement('span');
        chip.className = c + '__chip';
        chip.innerHTML = '<span class="' + c + '__chip-text">' + esc(name) + '</span><button class="' + c + '__chip-x" type="button" data-option="' + esc(o.id) + '" aria-label="' +
          esc((r.dataset.remove || 'Remove {name}').replace('{name}', function () { return name; })) + '">' + X.replace('{c}', c) + '</button>';
        entry.insertBefore(chip, f);
      });
      if (sel.length > 2) {
        var more = document.createElement('span'); more.className = c + '__more';
        more.textContent = (r.dataset.more || '+{n} more').replace('{n}', String(sel.length - 2));
        entry.insertBefore(more, f);
      }
      if (sel.length) f.removeAttribute('placeholder'); else if (r.dataset.placeholder) f.setAttribute('placeholder', r.dataset.placeholder);
      var clr = r.querySelector('.' + c + '__clear'); if (clr) clr.hidden = !sel.length;
    }
    function show(o) {  /* the plain select's button shows the choice, or the placeholder */
      var v = f.querySelector('.' + c + '__value'); if (!v) return;
      v.textContent = o ? text(o) : (r.dataset.placeholder || '');
      v.classList.toggle(c + '__value--empty', !o);
    }
    function choose(o) {
      if (!o || off(o)) return;
      if (multi) {
        o.setAttribute('aria-selected', String(o.getAttribute('aria-selected') !== 'true'));
        if (f.value) { f.value = ''; filter(''); }
        chips(); setActive(o); return;
      }
      all().forEach(function (x) { x.setAttribute('aria-selected', String(x === o)); });
      if (typing) f.value = text(o); else show(o);
      var clr = r.querySelector('.' + c + '__clear'); if (clr) clr.hidden = false;
      close(true);
    }
    function move(d) {
      var vis = shown(), at = vis.indexOf(active());
      var next = at < 0 ? firstPick(d < 0) : vis[Math.max(0, Math.min(vis.length - 1, at + d))];
      if (next) setActive(next);
    }
    f.addEventListener('keydown', function (e) {
      var k = e.key, was = isOpen();
      if (k === 'ArrowDown' || k === 'ArrowUp') { e.preventDefault(); if (!was) open(k === 'ArrowUp'); else move(k === 'ArrowDown' ? 1 : -1); }
      else if ((k === 'Home' || k === 'End') && was && !typing) { e.preventDefault(); var v = shown(); setActive(k === 'Home' ? v[0] : v[v.length - 1]); }
      else if (k === 'Enter') { if (was && active()) { e.preventDefault(); choose(active()); } else if (!was && !typing) { e.preventDefault(); open(false); } }
      else if (k === ' ' && !typing) { e.preventDefault(); if (was && active()) choose(active()); else if (!was) open(false); }
      else if (k === 'Escape') {
        if (was) { e.preventDefault(); e.stopPropagation(); close(false); }
        else if (typing && f.value) { e.preventDefault(); e.stopPropagation(); f.value = ''; filter(''); }
      }
      else if (k === 'Tab') { if (was) close(false); }
      else if (k === 'Backspace' && multi && !f.value) {
        var sel = all().filter(function (o) { return o.getAttribute('aria-selected') === 'true'; });
        if (sel.length) { sel[sel.length - 1].setAttribute('aria-selected', 'false'); chips(); }
      }
      else if (!typing && k.length === 1 && /\S/.test(k) && !e.ctrlKey && !e.metaKey && !e.altKey) {
        if (!was) open(false);
        var now = Date.now(); typed = (now - typedAt < 600 ? typed : '') + k.toLowerCase(); typedAt = now;
        var vis = shown(), at = vis.indexOf(active());
        for (var n = typed.length > 1 ? 0 : 1; n <= vis.length; n++) {
          var o = vis[(at + n + vis.length) % vis.length];
          if (o && text(o).toLowerCase().indexOf(typed) === 0) { setActive(o); break; }
        }
      }
    });
    if (typing) f.addEventListener('input', function () { if (!isOpen()) open(false); filter(f.value); });
    r.addEventListener('click', function (e) {
      var o = e.target.closest('[role="option"]');
      if (o && list.contains(o)) { choose(o); return; }
      var x = e.target.closest('.' + c + '__chip-x');
      if (x) { var oid = x.getAttribute('data-option'), opt = list.querySelector('[id="' + oid + '"]') || byId(oid); if (opt) opt.setAttribute('aria-selected', 'false'); chips(); f.focus(); return; }
      if (e.target.closest('.' + c + '__clear')) {
        all().forEach(function (o2) { o2.setAttribute('aria-selected', 'false'); });
        if (multi) chips(); else if (typing) f.value = ''; else show(null);
        e.target.closest('.' + c + '__clear').hidden = true; f.focus(); return;
      }
      if (e.target.closest('.' + c + '__control') && !f.disabled) {
        if (e.target === f || f.contains(e.target)) { if (typing) { if (!isOpen()) open(false); } else if (isOpen()) close(false); else open(false); }
        else { f.focus(); if (isOpen()) close(false); else open(false); }
      }
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });  /* keep focus on the field */
    list.addEventListener('pointermove', function (e) { var o = e.target.closest('[role="option"]'); if (o && o !== active()) setActive(o); });
    r.addEventListener('focusout', function (e) { if (r.ugOpened && !r.contains(e.relatedTarget)) close(false); });
    r.ugClose = function () { if (r.ugOpened) close(false); };
  }
  document.addEventListener('pointerdown', function (e) {
    each(document.querySelectorAll('[data-ug="select"]'), function (r) { if (r.ugClose && !r.contains(e.target)) r.ugClose(); });
  });
  function init() { each(document.querySelectorAll('[data-ug="select"]'), wire); }
  window.UGSelect = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
