/* UI Gallery · phone.js · phone inputs: a country code picker and the national number. MIT, no dependencies.
   Mark the field's wrapper with data-ug="phone". Inside it: a <button role="combobox" aria-controls="<listbox id>">
   (the country), the <input type="tel"> beside it, and a popup (the listbox's parent) with a search field. Every
   option carries its country's rules: data-dial, data-min and data-max (digits after the code, without the trunk
   prefix), data-fmt (# for a digit), data-trunk (the 0 dialled at home), data-ex (an example, used as placeholder)
   and, on one country of a shared code, data-main (the country a pasted +1 number defaults to).
   Works by event delegation, so fields added later (templates, re-rendered markup) need no setup.

   Country: ↓ ↑ Enter or Space open the list on the chosen country; ↑ ↓ Home End move; typing filters by name, ISO
   code or dialling code and shows the text in the search field (Backspace removes a letter, Space adds one once
   typing has started); Enter chooses; Esc closes; Tab closes and moves on. Focus stays on the button
   (aria-activedescendant); the search field works the same way for people who tap into it.
   Number: digits are grouped in the country's pattern while people type at the end, and always when they leave the
   field. A number starting with + or 00 (typed, pasted or autofilled) sets the country from its code and keeps the
   rest; a status message says so. On leaving the field the length is checked against the country's rules; the
   error clears as soon as the number fits. The hint shows the E.164 number (data-saved="Saved as {n}").
   The rules are only a first check: validate on the server, ideally with libphonenumber. */
(function () {
  var ALERT = '<svg class="{c}__alert" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>';
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function sub(s, key, val) { return s.split(key).join(val); }
  function digits(s) { return String(s).replace(/\D/g, ''); }

  /* the parts of one phone field, looked up inside its own wrapper (the same markup can repeat on a page) */
  function parts(r) {
    var c = r.classList[0], cc = r.querySelector('[role="combobox"][aria-haspopup="listbox"]');
    if (!cc) return null;
    var lid = cc.getAttribute('aria-controls'), list = lid && (r.querySelector('[id="' + lid + '"]') || document.getElementById(lid));
    if (!list) return null;
    var pop = list.parentElement;
    return { r: r, c: c, cc: cc, list: list, pop: pop, field: cc.parentElement.querySelector('input[type="tel"]'),
      find: pop.querySelector('.' + c + '__find'), live: r.querySelector('.' + c + '__live') };
  }
  function of(el) { var r = el && el.closest && el.closest('[data-ug="phone"]'); return r ? parts(r) : null; }
  function opts(P) { return Array.prototype.slice.call(P.list.querySelectorAll('[role="option"]')); }
  function shown(P) { return opts(P).filter(function (o) { return !o.hidden; }); }
  function chosen(P) { return P.list.querySelector('[role="option"][aria-selected="true"]') || opts(P)[0]; }
  function active(P) { return P.list.querySelector('.' + P.c + '__option--active'); }
  function isOpen(P) { return !P.pop.hidden; }
  function name(o) { var t = o.querySelector('[class$="__text"]'); return (t || o).textContent.trim(); }
  function rules(o) {
    return { iso: o.dataset.iso || '', dial: o.dataset.dial || '', min: +o.dataset.min || 0, max: +o.dataset.max || 15,
      fmt: o.dataset.fmt || '', trunk: o.dataset.trunk || '', ex: o.dataset.ex || '', name: name(o) };
  }
  function locked(P) { return P.cc.disabled || P.cc.getAttribute('aria-readonly') === 'true'; }

  /* ---------------------------------------------------------------- numbers */
  function group(d, fmt) {
    var out = '', i = 0;
    for (var k = 0; k < fmt.length && i < d.length; k++) out += fmt.charAt(k) === '#' ? d.charAt(i++) : fmt.charAt(k);
    return out + d.slice(i);
  }
  function national(value, R) {  /* keeps a trunk 0 people typed; it is left out of the saved number */
    var d = digits(value), pre = '';
    if (R.trunk && d.indexOf(R.trunk) === 0) { pre = R.trunk; d = d.slice(R.trunk.length); }
    return pre + group(d, R.fmt);
  }
  function nsn(value, R) {
    var d = digits(value);
    return R.trunk && d.indexOf(R.trunk) === 0 ? d.slice(R.trunk.length) : d;
  }
  function lens(R) { return R.min === R.max ? String(R.max) : R.min + '–' + R.max; }
  function fill(t, R) { return sub(sub(sub(esc(t), '{country}', esc(R.name)), '{len}', '<bdi dir="ltr">' + lens(R) + '</bdi>'), '{code}', '<bdi dir="ltr">+' + R.dial + '</bdi>'); }

  /* ---------------------------------------------------------------- the message: hint and E.164, or the error */
  function msgEl(P) {
    var f = P.field, ids = (f.getAttribute('aria-describedby') || '').split(/\s+/), m = null;
    for (var i = 0; i < ids.length && !m; i++) if (ids[i]) m = P.r.querySelector('[id="' + ids[i] + '"]');
    if (m) return m;
    m = document.createElement('p'); m.className = P.c + '__msg'; m.id = (f.id || 'phone') + '-msg';
    P.r.insertBefore(m, P.live || null);
    f.setAttribute('aria-describedby', ((f.getAttribute('aria-describedby') || '') + ' ' + m.id).trim());
    return m;
  }
  function showHint(P) {
    var R = rules(chosen(P)), n = nsn(P.field.value, R), hint = P.r.dataset.hint || '', saved = '';
    if (P.r.dataset.saved && n) saved = '<span class="' + P.c + '__e164">' + sub(esc(P.r.dataset.saved), '{n}', '<bdi class="' + P.c + '__num" dir="ltr">+' + R.dial + n + '</bdi>') + '</span>';
    if (!hint && !saved && !P.field.getAttribute('aria-describedby')) return;
    var m = msgEl(P);
    m.removeAttribute('role');
    m.innerHTML = esc(hint) + (hint && saved ? ' ' + saved : saved);
    m.hidden = !hint && !saved;
  }
  function showError(P, html) {
    P.field.setAttribute('aria-invalid', 'true');
    var m = msgEl(P);
    m.removeAttribute('role'); m.hidden = false;
    m.innerHTML = ALERT.replace('{c}', P.c) + html;
  }
  function clearError(P) { P.field.removeAttribute('aria-invalid'); showHint(P); }
  function fits(P) {
    var R = rules(chosen(P)), n = nsn(P.field.value, R).length;
    return n >= R.min && n <= R.max;
  }
  function validate(P) {
    var R = rules(chosen(P)), n = nsn(P.field.value, R).length;
    if (!n) { if (P.field.required) showError(P, esc(P.r.dataset.empty || 'Enter a phone number.')); else clearError(P); }
    else if (n < R.min) showError(P, fill(P.r.dataset.short || 'Too short for {country}.', R));
    else if (n > R.max) showError(P, fill(P.r.dataset.long || 'Too long for {country}.', R));
    else clearError(P);
  }
  function say(P, text) {
    if (!P.live) return;
    P.live.textContent = '';
    setTimeout(function () { P.live.textContent = text; }, 60);
  }

  /* ---------------------------------------------------------------- the country list */
  function matches(o, q) {
    q = q.trim().toLowerCase();
    if (!q) return true;
    var d = q.charAt(0) === '+' ? q.slice(1) : q;
    if (d && digits(d) === d) return (o.dataset.dial || '').indexOf(d) === 0;
    return name(o).toLowerCase().indexOf(q) > -1 || q === (o.dataset.iso || '').toLowerCase();
  }
  function setActive(P, o) {
    opts(P).forEach(function (x) { x.classList.toggle(P.c + '__option--active', x === o); });
    [P.cc, P.find].forEach(function (el) {
      if (!el) return;
      if (o) el.setAttribute('aria-activedescendant', o.id); else el.removeAttribute('aria-activedescendant');
    });
    if (!o) return;
    var lr = P.list.getBoundingClientRect(), or = o.getBoundingClientRect();
    if (or.top < lr.top) P.list.scrollTop -= lr.top - or.top;
    else if (or.bottom > lr.bottom) P.list.scrollTop += or.bottom - lr.bottom;
  }
  function firstPick(P, last) {
    var vis = shown(P), sel = chosen(P);
    if (!last && sel && vis.indexOf(sel) > -1) return sel;
    return last ? vis[vis.length - 1] : vis[0];
  }
  function filter(P, q) {
    opts(P).forEach(function (o) { o.hidden = !matches(o, q); });
    var note = P.pop.querySelector('.' + P.c + '__note');
    if (q.trim() && !shown(P).length) {
      if (!note) { note = document.createElement('p'); note.className = P.c + '__note'; note.setAttribute('role', 'status'); P.pop.appendChild(note); }
      note.textContent = P.list.getAttribute('data-none') + ' “' + q.trim() + '”.';
    } else if (note) note.remove();
    setActive(P, isOpen(P) ? firstPick(P, false) : null);
  }
  function open(P, last) {
    if (locked(P)) return;
    P.pop.hidden = false; P.r.ugOpened = true; P.cc.setAttribute('aria-expanded', 'true');
    setActive(P, firstPick(P, last));
  }
  function close(P, refocus) {
    if (P.pop.hidden) return;
    P.pop.hidden = true; P.r.ugOpened = false; P.cc.setAttribute('aria-expanded', 'false');
    if (P.find && P.find.value) { P.find.value = ''; filter(P, ''); }
    setActive(P, null);
    if (refocus) P.cc.focus();
  }
  /* the country's flag as an emoji: its two letters as regional indicator symbols */
  function flag(iso) { return String(iso || '').toUpperCase().replace(/[A-Z]/g, function (ch) { return String.fromCodePoint(0x1F1E6 + ch.charCodeAt(0) - 65); }); }
  function setCountry(P, o) {
    opts(P).forEach(function (x) { x.setAttribute('aria-selected', String(x === o)); });
    var R = rules(o), fl = P.cc.querySelector('.' + P.c + '__flag'), sr = P.cc.querySelector('.' + P.c + '__sr'), dial = P.cc.querySelector('.' + P.c + '__dial');
    if (fl) fl.textContent = flag(R.iso);
    if (sr) sr.textContent = R.name + ' ';
    if (dial) dial.textContent = '+' + R.dial;
    if (P.field) { if (R.ex) P.field.placeholder = R.ex; else P.field.removeAttribute('placeholder'); }
  }
  function choose(P, o) {
    if (!o) return;
    setCountry(P, o);
    if (P.field && digits(P.field.value)) P.field.value = national(P.field.value, rules(o));
    if (P.field && P.field.getAttribute('aria-invalid') === 'true') validate(P); else showHint(P);
    close(P, true);
  }
  function move(P, d) {
    var vis = shown(P), at = vis.indexOf(active(P));
    var next = at < 0 ? firstPick(P, d < 0) : vis[Math.max(0, Math.min(vis.length - 1, at + d))];
    if (next) setActive(P, next);
  }
  function typeInto(P, q) { if (P.find) P.find.value = q; filter(P, q); }

  /* ---------------------------------------------------------------- typing and pasting the number */
  function fromInternational(P, whole) {
    var v = P.field.value, d = digits(v);
    if (/^\s*00/.test(v)) d = d.slice(2);
    for (var len = 1; len <= 3; len++) {  /* country codes are prefix-free: the first match is the only one */
      var code = d.slice(0, len), hits = opts(P).filter(function (o) { return o.dataset.dial === code; });
      if (!hits.length) continue;
      if (d.length === len && !whole) return true;  /* wait for a digit after the code while typing */
      var cur = chosen(P), main = hits.filter(function (x) { return x.hasAttribute('data-main'); })[0];
      var o = hits.indexOf(cur) > -1 ? cur : (main || hits[0]);
      if (o !== cur) { setCountry(P, o); say(P, sub(P.r.dataset.switched || 'Country set to {country}.', '{country}', rules(o).name)); }
      var R = rules(o), rest = d.slice(len);
      if (R.trunk && rest.indexOf(R.trunk) === 0) rest = rest.slice(R.trunk.length);  /* +44 (0)20… */
      P.field.value = group(rest, R.fmt);
      return true;
    }
    return false;
  }
  function onNumber(P, whole) {
    var f = P.field, v = f.value;
    if (/^\s*(\+|00)/.test(v)) fromInternational(P, whole);
    else if (whole || f.selectionStart === v.length) {
      var next = national(v, rules(chosen(P)));
      if (next !== v) f.value = next;
    }
    if (f.getAttribute('aria-invalid') === 'true') { if (fits(P)) clearError(P); }
    else showHint(P);
  }

  document.addEventListener('input', function (e) {
    var t = e.target, P = of(t);
    if (!P) return;
    if (t === P.field) onNumber(P, false);
    else if (t === P.find) { if (!isOpen(P)) open(P, false); filter(P, t.value); }
    else if (t.classList.contains(P.c + '__ext')) { var d = digits(t.value); if (d !== t.value) t.value = d; }
  });

  document.addEventListener('keydown', function (e) {
    var t = e.target, P = of(t);
    if (!P || (t !== P.cc && t !== P.find)) return;
    var k = e.key, was = isOpen(P), q = P.find ? P.find.value : '';
    if (k === 'ArrowDown' || k === 'ArrowUp') { e.preventDefault(); if (!was) open(P, k === 'ArrowUp'); else move(P, k === 'ArrowDown' ? 1 : -1); }
    else if ((k === 'Home' || k === 'End') && was && t === P.cc) { e.preventDefault(); var v = shown(P); setActive(P, k === 'Home' ? v[0] : v[v.length - 1]); }
    else if (k === 'Enter') { e.preventDefault(); if (was && active(P)) choose(P, active(P)); else if (!was) open(P, false); }
    else if (k === 'Escape') { if (was) { e.preventDefault(); e.stopPropagation(); close(P, t === P.find); } }
    else if (k === 'Tab') { if (was) close(P, false); }
    else if (t === P.cc && k === ' ') { e.preventDefault(); if (was && q) typeInto(P, q + ' '); else if (was && active(P)) choose(P, active(P)); else if (!was) open(P, false); }
    else if (t === P.cc && k === 'Backspace') { if (was && q) { e.preventDefault(); typeInto(P, q.slice(0, -1)); } }
    else if (t === P.cc && k.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      if (locked(P)) return;
      if (!was) open(P, false);
      typeInto(P, q + k);
    }
  });
  /* a button activates on Space keyup: the keydown above already handled it */
  document.addEventListener('keyup', function (e) { var P = of(e.target); if (P && e.target === P.cc && e.key === ' ') e.preventDefault(); });

  document.addEventListener('click', function (e) {
    var P = of(e.target);
    if (!P) return;
    var o = e.target.closest('[role="option"]');
    if (o && P.list.contains(o)) { choose(P, o); return; }
    if (P.cc.contains(e.target) && !locked(P)) { if (isOpen(P)) close(P, false); else open(P, false); }
  });
  /* keep focus on the country button while people click through the list */
  document.addEventListener('mousedown', function (e) { var P = of(e.target); if (P && P.list.contains(e.target)) e.preventDefault(); });
  document.addEventListener('pointermove', function (e) {
    var P = of(e.target), o = P && e.target.closest('[role="option"]');
    if (o && P.list.contains(o) && o !== active(P)) setActive(P, o);
  });
  document.addEventListener('focusout', function (e) {
    var P = of(e.target);
    if (!P) return;
    if (e.target === P.field) { onNumber(P, true); validate(P); }
    if (P.r.ugOpened && !P.r.contains(e.relatedTarget)) close(P, false);
  });
  /* a list opened by the script closes when people press anywhere else; lists drawn open by the page stay open */
  document.addEventListener('pointerdown', function (e) {
    each(document.querySelectorAll('[data-ug="phone"]'), function (r) {
      if (r.ugOpened && !r.contains(e.target)) { var P = parts(r); if (P) close(P, false); }
    });
  });

  function init() {}  /* event delegation: nothing to wire; kept so pages can call UGPhone.init() like the other scripts */
  window.UGPhone = { init: init, format: national, group: group };
})();
