/* UI Gallery · tags.js · tag inputs (free entry of several values: recipients, labels, keywords). MIT, no dependencies.
   Mark the wrapper with data-ug="tags". Inside it: a text input (class ending in __field), a role="list" of tags
   (__list) whose items are __tag with a __text and a __x remove button, an optional __msg and __count, and a
   visually hidden role="status" (__live) that is in the page from the start. The wrapper's data attributes hold the
   limit (data-max), the kind (data-kind="email" checks addresses) and the words, so the script needs no strings:
   data-remove="Remove {name}", data-added, data-added-n, data-removed, data-dup, data-full, data-bad, data-invalid,
   data-more, data-count="{n} of {max}".
   Enter, comma or semicolon adds what's typed; pasting a list adds every value; leaving the field adds what's left.
   Duplicates (compared without case) and values past the limit are refused with a notice; bad addresses are kept,
   marked and named in the error. Backspace in the empty field moves to the last tag's Remove button; Backspace or
   Delete there removes it; ← → move between Remove buttons and the field; Esc goes back to the field. Each change is
   announced in the status region. It listens on the document, so tag inputs added later work without setup. */
(function () {
  var SEP = /[,;\t\r\n]+/;
  var EMAIL = /^[^\s@,;<>]+@[^\s@,;<>.]+(\.[^\s@,;<>.]+)*\.[^\s@,;<>.]{2,}$/;
  var SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>';
  var P = { x: '<path d="M18 6 6 18M6 6l12 12"/>', alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>' };
  function icon(cls, s, p) { return SVG.replace('{cls}', cls).replace(/\{s\}/g, s).replace('{p}', P[p]); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function fill(t, kw) { t = t || ''; Object.keys(kw).forEach(function (k) { t = t.split('{' + k + '}').join(String(kw[k])); }); return t; }
  function arr(list) { return Array.prototype.slice.call(list); }

  function root(el) { return el && el.closest ? el.closest('[data-ug="tags"]') : null; }
  function q(r, part) { return r.querySelector('.' + r.classList[0] + '__' + part); }
  function all(r) { return arr(r.querySelectorAll('.' + r.classList[0] + '__tag')); }
  function text(li) { var t = li.querySelector('[class$="__text"]'); return (t || li).textContent.trim(); }
  function buttons(r) { return arr(r.querySelectorAll('.' + r.classList[0] + '__x')).filter(function (b) { return !b.closest('[hidden]'); }); }
  function max(r) { var n = parseInt(r.dataset.max, 10); return n > 0 ? n : Infinity; }
  function rtl(r) { return getComputedStyle(r).direction === 'rtl'; }

  function say(r, words) {  /* clear first, so the same words twice are announced twice */
    var live = q(r, 'live'); if (!live || !words) return;
    live.textContent = '';
    setTimeout(function () { live.textContent = words; }, 60);
  }

  /* the message under the field: a notice (duplicate, limit) wins, then the error for bad values, then the hint */
  function remember(r) {
    if (r.ugSeen) return;
    r.ugSeen = true;
    var msg = q(r, 'msg'), f = q(r, 'field');
    var plain = msg && f.getAttribute('aria-invalid') !== 'true' && !msg.classList.contains(r.classList[0] + '__msg--notice');
    r.ugHint = plain ? msg.innerHTML : '';
    r.ugPlaceholder = f.getAttribute('placeholder') || '';
  }
  function msgEl(r) {
    var c = r.classList[0], msg = q(r, 'msg'), f = q(r, 'field');
    if (msg) return msg;
    var foot = q(r, 'foot');
    if (!foot) { foot = document.createElement('div'); foot.className = c + '__foot'; r.insertBefore(foot, q(r, 'live')); }
    msg = document.createElement('p'); msg.className = c + '__msg'; msg.id = (f.id || 'tags') + '-msg';
    foot.insertBefore(msg, foot.firstChild);
    var d = (f.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
    if (d.indexOf(msg.id) < 0) { d.unshift(msg.id); f.setAttribute('aria-describedby', d.join(' ')); }
    return msg;
  }
  function paint(r) {
    remember(r);
    var c = r.classList[0], f = q(r, 'field'), list = q(r, 'list'), tags = all(r), n = tags.length;
    var bad = tags.filter(function (li) { return li.classList.contains(c + '__tag--invalid'); });
    if (list) list.hidden = !list.children.length;
    var count = q(r, 'count');
    if (count && r.dataset.count) {
      count.textContent = fill(r.dataset.count, { n: n, max: r.dataset.max });
      count.classList.toggle(c + '__count--full', n >= max(r));
    }
    if (n) f.removeAttribute('placeholder'); else if (r.ugPlaceholder) f.setAttribute('placeholder', r.ugPlaceholder);
    if (bad.length) f.setAttribute('aria-invalid', 'true'); else f.removeAttribute('aria-invalid');
    var html = '', notice = false;
    if (r.ugNotice) { html = icon(c + '__alert', 14, 'alert') + esc(r.ugNotice); notice = true; }
    else if (bad.length) html = icon(c + '__alert', 14, 'alert') + esc(fill(r.dataset.bad, { name: text(bad[0]) }));
    else html = r.ugHint;
    var msg = q(r, 'msg');
    if (!html && !msg) return;
    msg = msgEl(r);
    msg.innerHTML = html; msg.hidden = !html;
    msg.classList.toggle(c + '__msg--notice', notice);
  }
  function notify(r, words, dupLi) {
    var c = r.classList[0];
    all(r).forEach(function (li) { li.classList.toggle(c + '__tag--dup', li === dupLi); });
    r.ugNotice = words || '';
    paint(r);
  }

  function expand(r) {
    var fold = q(r, 'fold');
    all(r).forEach(function (li) { li.hidden = false; });
    if (fold) fold.remove();
  }
  function makeTag(r, value, bad) {
    var c = r.classList[0], li = document.createElement('li');
    li.className = c + '__tag' + (bad ? ' ' + c + '__tag--invalid' : '');
    li.innerHTML = (bad ? icon(c + '__icon', 14, 'alert') : '') +
      '<span class="' + c + '__text" dir="auto">' + esc(value) + '</span>' +
      (bad ? '<span class="' + c + '__sr">' + esc(r.dataset.invalid || '') + '</span>' : '') +
      '<button class="' + c + '__x" type="button" aria-label="' + esc(fill(r.dataset.remove || 'Remove {name}', { name: value })) + '">' + icon(c + '__xi', 12, 'x') + '</button>';
    return li;
  }

  /* adds every value in raw; returns the text to leave in the field: values past the limit, or a single refused duplicate */
  function add(r, raw) {
    var list = q(r, 'list'), fold = q(r, 'fold'), email = r.dataset.kind === 'email';
    var items = String(raw).split(SEP).map(function (s) { return s.trim(); }).filter(Boolean);
    if (!items.length) return '';
    var have = all(r), keys = have.map(function (li) { return text(li).toLowerCase(); });
    var added = [], dups = [], over = [], dupLi = null;
    items.forEach(function (v) {
      var k = v.toLowerCase(), at = keys.indexOf(k);
      if (at > -1) { dups.push(v); if (at < have.length && !dupLi) dupLi = have[at]; return; }
      if (keys.length >= max(r)) { over.push(v); return; }
      list.insertBefore(makeTag(r, v, email && !EMAIL.test(v)), fold);
      keys.push(k); added.push(v);
    });
    var words = [], note = [];
    if (added.length === 1) words.push(fill(r.dataset.added || 'Added {name}.', { name: added[0] }));
    else if (added.length > 1) words.push(fill(r.dataset.addedN || 'Added {n}.', { n: added.length }));
    if (dups.length) note.push(fill(r.dataset.dup || '{name} is already in the list.', { name: dups[0] }));
    if (over.length) note.push(fill(r.dataset.full || 'You can add up to {max}.', { max: r.dataset.max }));
    if (dupLi && dupLi.hidden) expand(r);
    notify(r, note.join(' '), dupLi);
    say(r, words.concat(note).join(' '));
    if (!added.length && !over.length && items.length === 1) return items[0];
    return over.join(', ');
  }
  function commit(r) {
    var f = q(r, 'field');
    if (!f.value.trim()) return false;
    f.value = add(r, f.value);
    return true;
  }
  function remove(r, li, refocus) {
    var c = r.classList[0], f = q(r, 'field');
    if (!li || li.classList.contains(c + '__tag--locked')) return;
    var bs = buttons(r), b = li.querySelector('.' + c + '__x'), at = bs.indexOf(b);
    var name = text(li);
    li.remove();
    r.ugNotice = '';
    all(r).forEach(function (x) { x.classList.remove(c + '__tag--dup'); });
    paint(r);
    say(r, fill(r.dataset.removed || 'Removed {name}.', { name: name }));
    if (refocus) { var next = buttons(r)[at]; (next || f).focus(); }
  }

  document.addEventListener('keydown', function (e) {
    var r = root(e.target); if (!r) return;
    var c = r.classList[0], f = q(r, 'field'), k = e.key;
    if (!f || f.disabled || f.readOnly) return;
    var back = rtl(r) ? 'ArrowRight' : 'ArrowLeft', fwd = rtl(r) ? 'ArrowLeft' : 'ArrowRight';
    if (e.target === f) {
      if (k === 'Enter' && f.value.trim()) { e.preventDefault(); commit(r); }
      else if ((k === 'Backspace' || k === back) && f.value === '') {
        expand(r);
        var bs = buttons(r);
        if (bs.length) { e.preventDefault(); bs[bs.length - 1].focus(); }
      }
      else if (k === 'Escape' && r.ugNotice) { e.preventDefault(); notify(r, ''); }
      return;
    }
    var x = e.target.closest('.' + c + '__x');
    if (!x) return;
    var list = buttons(r), at = list.indexOf(x);
    if (k === 'Backspace' || k === 'Delete') { e.preventDefault(); remove(r, x.closest('.' + c + '__tag'), true); }
    else if (k === back) { e.preventDefault(); if (at > 0) list[at - 1].focus(); }
    else if (k === fwd) { e.preventDefault(); (list[at + 1] || f).focus(); }
    else if (k === 'Escape') { e.preventDefault(); f.focus(); }
  });

  document.addEventListener('input', function (e) {
    var r = root(e.target); if (!r) return;
    var f = q(r, 'field'); if (e.target !== f) return;
    if (r.ugNotice) notify(r, '');
    if (!SEP.test(f.value)) return;
    var cut = Math.max(f.value.lastIndexOf(','), f.value.lastIndexOf(';'), f.value.lastIndexOf('\n'), f.value.lastIndexOf('\t'));
    var rest = f.value.slice(cut + 1), left = add(r, f.value.slice(0, cut));
    f.value = left ? left + rest : rest.replace(/^\s+/, '');
  });

  document.addEventListener('paste', function (e) {
    var r = root(e.target); if (!r) return;
    var f = q(r, 'field'); if (e.target !== f || f.readOnly || f.disabled) return;
    var data = (e.clipboardData || window.clipboardData).getData('text');
    if (!SEP.test(data)) return;  /* one value: let the browser paste it */
    e.preventDefault();
    var v = f.value, a = f.selectionStart || 0, b = f.selectionEnd || 0;
    f.value = add(r, v.slice(0, a) + data + v.slice(b));
  });

  document.addEventListener('click', function (e) {
    var r = root(e.target); if (!r) return;
    var c = r.classList[0], f = q(r, 'field');
    var x = e.target.closest('.' + c + '__x');
    if (x) { remove(r, x.closest('.' + c + '__tag'), true); return; }
    if (e.target.closest('.' + c + '__more')) { expand(r); f.focus(); return; }
    if (e.target.closest('.' + c + '__control') && !e.target.closest('button') && e.target !== f && !f.disabled) f.focus();
  });

  /* leaving the tag input with text in the field: keep it as a tag rather than losing it */
  document.addEventListener('focusout', function (e) {
    var r = root(e.target); if (!r) return;
    var f = q(r, 'field');
    if (e.target === f && !f.readOnly && !f.disabled && !r.contains(e.relatedTarget)) commit(r);
  });

  window.UGTags = { add: function (r, raw) { return add(r, raw); }, remove: function (r, li) { remove(r, li, false); }, init: function () {} };
})();
