/* UI Gallery · palette.js · a command palette: a <dialog> with a combobox and a grouped listbox (the WAI-ARIA APG
   combobox pattern, focus in the field, aria-activedescendant on the result). MIT, no dependencies.
   Mark the dialog with data-ug="palette". Typing filters the results and underlines the match with <mark>; ↑ ↓ move
   the active result (and scroll it into view), Home and End jump, Enter or a click opens it. Esc clears the query
   first and, pressed again, closes the dialog. Backspace in an empty field leaves a scope chip. The status region
   says how many results there are once typing pauses, using its data-results, data-one and data-none templates.
   ⌘K or Ctrl K opens the first closed palette on the page with showModal(); the browser traps focus and returns it
   on close. In a text field or editor the shortcut is left to the field (often "insert link"), unless the dialog has
   data-keys="anywhere". Opening a result fires "ug-palette-choose" on the dialog (detail: the option) and closes it.
   UGPalette.init() wires every palette not yet wired, so it is safe to call again after redrawing. */
(function () {
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  function wire(d) {
    if (d.dataset.ugReady) return;
    d.dataset.ugReady = '1';
    var c = d.className.split(/\s+/)[0];
    var input = d.querySelector('[role="combobox"]');
    if (!input) return;
    var list = d.querySelector('[role="listbox"]'), status = d.querySelector('[role="status"]'), scope = d.querySelector('.' + c + '__scope');
    var opts = list ? Array.prototype.slice.call(list.querySelectorAll('[role="option"]')) : [];
    var timer = 0;
    opts.forEach(function (o) {
      o.ugLabel = o.querySelector('.' + c + '__label');
      o.ugText = (o.ugLabel || o).textContent;
    });

    function shown() { return opts.filter(function (o) { return !o.hidden; }); }
    function current() {
      var id = input.getAttribute('aria-activedescendant');
      return id ? d.querySelector('#' + CSS.escape(id)) : null;
    }
    function setActive(o, scroll) {
      opts.forEach(function (x) { if (x === o) x.setAttribute('aria-selected', 'true'); else x.removeAttribute('aria-selected'); });
      if (!o) { input.removeAttribute('aria-activedescendant'); return; }
      input.setAttribute('aria-activedescendant', o.id);
      if (scroll !== false) o.scrollIntoView({ block: 'nearest' });
    }
    function say(text) {
      clearTimeout(timer);
      timer = setTimeout(function () { if (status) status.textContent = text; }, 400);
    }
    function filter() {
      if (!opts.length) return;
      var q = input.value.trim(), lq = q.toLowerCase(), n = 0;
      opts.forEach(function (o) {
        var t = o.ugText, i = lq ? t.toLowerCase().indexOf(lq) : 0;
        o.hidden = i < 0;
        if (o.ugLabel) o.ugLabel.innerHTML = !lq || i < 0 ? esc(t)
          : esc(t.slice(0, i)) + '<mark class="' + c + '__mark">' + esc(t.slice(i, i + lq.length)) + '</mark>' + esc(t.slice(i + lq.length));
        if (!o.hidden) n++;
      });
      Array.prototype.forEach.call(list.querySelectorAll('[role="group"]'), function (g) {
        g.hidden = !g.querySelector('[role="option"]:not([hidden])');
      });
      list.hidden = !n;
      input.setAttribute('aria-expanded', n ? 'true' : 'false');
      var none = status ? (status.dataset.none || '').replace('{q}', q) : '';
      var empty = d.querySelector('.' + c + '__empty');
      if (!n && q) {
        if (!empty) {
          empty = document.createElement('div');
          empty.className = c + '__empty';
          empty.innerHTML = '<p class="' + c + '__etitle"></p>';
          list.after(empty);
        }
        empty.querySelector('.' + c + '__etitle').textContent = none;
        empty.hidden = false;
      } else if (empty) {
        empty.hidden = true;
      }
      var cur = current();
      if (!cur || cur.hidden) setActive(shown()[0] || null);
      if (!status) return;
      say(!q ? '' : !n ? none : n === 1 ? status.dataset.one || '' : (status.dataset.results || '').replace('{n}', n));
    }
    function choose(o) {
      d.dispatchEvent(new CustomEvent('ug-palette-choose', { bubbles: true, detail: { option: o, label: o.ugText } }));
      if (d.open && d.matches(':modal')) d.close(o.id);
    }

    input.addEventListener('input', filter);
    input.addEventListener('keydown', function (e) {
      var v = shown(), cur = current(), i = v.indexOf(cur), k = e.key;
      if (k === 'ArrowDown' || k === 'ArrowUp') {
        if (!v.length) return;
        e.preventDefault();
        i = k === 'ArrowDown' ? (i + 1) % v.length : (i <= 0 ? v.length - 1 : i - 1);
        setActive(v[i]);
      } else if ((k === 'Home' || k === 'End') && v.length) {
        e.preventDefault();
        setActive(k === 'Home' ? v[0] : v[v.length - 1]);
      } else if (k === 'Enter') {
        if (cur && !cur.hidden) { e.preventDefault(); choose(cur); }
      } else if (k === 'Escape') {
        if (input.value) {  /* the first Esc clears; it must not reach the dialog */
          e.preventDefault();
          e.stopPropagation();
          d.ugCleared = true;
          setTimeout(function () { d.ugCleared = false; }, 0);
          input.value = '';
          filter();
        }
      } else if (k === 'Backspace' && !input.value && scope && !scope.hidden) {
        e.preventDefault();
        scope.hidden = true;
        if (scope.dataset.label) input.setAttribute('aria-label', scope.dataset.label);
        say('');
      }
    });
    d.addEventListener('cancel', function (e) { if (d.ugCleared) e.preventDefault(); });
    if (list) {
      list.addEventListener('mousedown', function (e) { e.preventDefault(); });  /* focus stays in the field */
      list.addEventListener('pointermove', function (e) {
        var o = e.target.closest('[role="option"]');
        if (o && o !== current() && !o.hidden) setActive(o, false);
      });
      list.addEventListener('click', function (e) {
        var o = e.target.closest('[role="option"]');
        if (o && !o.hidden) { setActive(o, false); choose(o); }
      });
    }
  }

  function init() { Array.prototype.forEach.call(document.querySelectorAll('dialog[data-ug="palette"]'), wire); }

  var FIELD = 'input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]):not([type=reset]):not([type=range]), textarea, select, [contenteditable]:not([contenteditable="false"])';
  /* ⌘K / Ctrl K opens the first palette that isn't already open */
  document.addEventListener('keydown', function (e) {
    if (!(e.metaKey || e.ctrlKey) || e.altKey || e.shiftKey || (e.key || '').toLowerCase() !== 'k') return;
    var d = Array.prototype.filter.call(document.querySelectorAll('dialog[data-ug="palette"]'), function (x) { return !x.open; })[0];
    /* in a text field or editor the shortcut usually means "insert link": leave it there unless the palette opts in */
    var t = e.target;
    if (d && d.getAttribute('data-keys') !== 'anywhere' && t && t.closest && t.closest(FIELD)) return;
    if (!d || typeof d.showModal !== 'function') return;
    e.preventDefault();
    wire(d);
    d.showModal();
    var i = d.querySelector('[role="combobox"]');
    if (i) { i.focus(); if (i.value) { i.value = ''; i.dispatchEvent(new Event('input')); } }
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  window.UGPalette = { wire: wire, init: init };
})();
