/* UI Gallery · kanban.js · moving cards on data-ug="kanban" boards. MIT, no dependencies.
   Works by event delegation on the document, so boards drawn later need no setup, and everything is scoped to the
   board an event comes from, so many boards can share a page. The markup: columns ({look}__col, data-limit when they
   have a work-in-progress limit) with a card list ({look}__list) of <li> items, each holding one card ({look}__card)
   with a handle ({look}__grip) and a Move button ({look}__move); one Move panel ({look}__panel) per board; and a
   role="status" line ({look}__live) whose data-picked, data-moved, data-dropped, data-cancelled and data-over hold
   the announcements ({id}, {col}, {pos}, {n}, {max}), so they can be translated with the rest of the markup.
   - Move opens the panel inside its card: a column and a position (native selects), then Move or Cancel. Esc closes
     it and returns focus to Move.
   - The handle (click, Enter or Space) picks the card up: ↑ ↓ move it in its column, ← → to the next or previous
     open column (swapped in right-to-left), Enter or Space drops it, Esc or leaving the handle puts it back.
   - Pointer drag (desktop): the card fades, the column under the pointer is outlined and a dashed slot ({look}__drop)
     shows where it will land.
   - Handles and Move buttons with aria-disabled="true" don't move the card; they say the reason (aria-describedby).
   - After every move: counts, "Over limit", empty-column prompts and the Flow look's meter are brought up to date, the
     step is announced, and a bubbling kanban:move event carries { id, from, to, position, undo() }: save the move in
     your app, and call undo() and show why if the save fails.
   Fold buttons collapse a column; the Board and List buttons switch the layout. */
(function () {
  var ROOT = '[data-ug="kanban"]';
  function each(list, f) { Array.prototype.forEach.call(list, f); }
  function arr(list) { return Array.prototype.slice.call(list); }
  function pre(root) { return root.classList[0]; }
  function part(root, el, name) { return !!el && !!el.classList && el.classList.contains(pre(root) + '__' + name); }
  function up(root, el, name) { return el && el.closest ? el.closest('.' + pre(root) + '__' + name) : null; }
  function off(el) { return el.getAttribute('aria-disabled') === 'true'; }
  function fill(t, kw) { Object.keys(kw).forEach(function (k) { t = t.split('{' + k + '}').join(String(kw[k])); }); return t; }
  function rootOf(el) { return el && el.closest ? el.closest(ROOT) : null; }

  function cols(root) { return arr(root.querySelectorAll('.' + pre(root) + '__col')); }
  function list(col, root) { return col.querySelector('.' + pre(root) + '__list'); }
  function items(col, root) { return arr(list(col, root).children).filter(function (li) { return li.querySelector('.' + pre(root) + '__card'); }); }
  function nameOf(col, root) { var n = col.querySelector('.' + pre(root) + '__name'); return n ? n.textContent : ''; }
  function folded(col, root) { return col.classList.contains(pre(root) + '__col--collapsed'); }
  function idOf(card, root) { var n = card.querySelector('.' + pre(root) + '__id'); return n ? n.textContent : ''; }

  /* where a card is now: { id, col, pos, n } */
  function where(root, li) {
    var col = up(root, li, 'col'), its = items(col, root), card = li.querySelector('.' + pre(root) + '__card');
    return { id: idOf(card, root), col: nameOf(col, root), pos: its.indexOf(li) + 1, n: its.length, el: col };
  }

  function say(root, text) {
    var live = root.querySelector('.' + pre(root) + '__live'); if (!live) return;
    live.textContent = '';
    setTimeout(function () { live.textContent = text; }, 60);  /* cleared first, so the same words are read again */
  }
  function line(root, key, w) {
    var live = root.querySelector('.' + pre(root) + '__live'), t = live && live.getAttribute('data-' + key);
    var out = t ? fill(t, { id: w.id, col: w.col, pos: w.pos, n: w.n }) : '';
    var lim = +w.el.getAttribute('data-limit'), over = live && live.getAttribute('data-over');
    if (lim && w.n > lim && over && key !== 'cancelled') out += ' ' + fill(over, { col: w.col, n: w.n, max: lim });
    return out;
  }

  /* counts, "Over limit", the empty prompt and the meter of every column */
  function recount(root) {
    var c = pre(root);
    cols(root).forEach(function (col) {
      var n = items(col, root).length, lim = +col.getAttribute('data-limit'), over = !!lim && n > lim;
      each(col.querySelectorAll('.' + c + '__n'), function (x) { x.textContent = String(n); });
      col.classList.toggle(c + '__col--over', over);
      col.classList.toggle(c + '__col--empty', n === 0);
      var badge = col.querySelector('.' + c + '__over'); if (badge) badge.hidden = !over;
      var empty = col.querySelector('.' + c + '__empty'); if (empty) empty.hidden = n > 0;
      if (lim) col.style.setProperty('--_fill', Math.min(100, Math.floor(100 * n / lim)) + '%');
    });
  }
  function target(root, col) {
    var c = pre(root);
    cols(root).forEach(function (x) { x.classList.toggle(c + '__col--target', x === col); });
  }
  function moved(root, li, home, next, before) {
    var w = where(root, li), card = li.querySelector('.' + pre(root) + '__card');
    root.dispatchEvent(new CustomEvent('kanban:move', { bubbles: true, detail: {
      id: w.id, from: before.el.getAttribute('data-col'), to: w.el.getAttribute('data-col'), position: w.pos,
      undo: function () { home.insertBefore(li, next && next.parentNode === home ? next : null); recount(root); }
    } }));
    return card;
  }
  function reason(root, btn) {
    var id = btn.getAttribute('aria-describedby'), el = id && document.getElementById(id.split(' ')[0]);
    if (el && !part(root, el, 'hint')) say(root, el.textContent.trim());
  }

  /* ---- keyboard pick-up on the handle */
  function adopt(root, grip) {  /* a card drawn already picked up */
    var card = up(root, grip, 'card'), li = card.parentElement;
    root._kbPick = { li: li, grip: grip, card: card, home: li.parentElement, next: li.nextElementSibling, before: where(root, li) };
  }
  function pick(root, grip) {
    var c = pre(root), card = up(root, grip, 'card'), li = card.parentElement;
    if (root._kbPick) drop(root, false);
    closePanel(root, false);
    root._kbPick = { li: li, grip: grip, card: card, home: li.parentElement, next: li.nextElementSibling, before: where(root, li) };
    grip.setAttribute('aria-pressed', 'true');
    card.classList.add(c + '__card--picked');
    target(root, up(root, li, 'col'));
    say(root, line(root, 'picked', where(root, li)));
  }
  function finish(root) {
    var st = root._kbPick; root._kbPick = null;
    st.grip.setAttribute('aria-pressed', 'false');
    st.card.classList.remove(pre(root) + '__card--picked');
    target(root, null);
    return st;
  }
  function drop(root, announce) {
    var st = finish(root), w = where(root, st.li);
    if (announce !== false) say(root, line(root, 'dropped', w));
    if (st.li.parentElement !== st.home || st.li.nextElementSibling !== st.next) moved(root, st.li, st.home, st.next, st.before);
  }
  function cancel(root, refocus) {
    var st = finish(root);
    root._kbBusy = true;
    st.home.insertBefore(st.li, st.next && st.next.parentNode === st.home ? st.next : null);
    if (refocus) st.grip.focus();
    root._kbBusy = false;
    recount(root);
    say(root, line(root, 'cancelled', where(root, st.li)));
  }
  function step(root, dc, dr) {
    var st = root._kbPick, li = st.li, ol = li.parentElement, col = up(root, ol, 'col');
    var its = items(col, root), at = its.indexOf(li);
    root._kbBusy = true;
    if (dr) {
      var to = at + dr; if (to < 0 || to >= its.length) { root._kbBusy = false; return; }
      ol.insertBefore(li, dr < 0 ? its[to] : its[to].nextSibling);
    } else {
      var open = cols(root).filter(function (x) { return !folded(x, root); }), i = open.indexOf(col) + dc;
      if (i < 0 || i >= open.length) { root._kbBusy = false; return; }
      var there = items(open[i], root);
      list(open[i], root).insertBefore(li, there[Math.min(at, there.length)] || null);
    }
    st.grip.focus();
    root._kbBusy = false;
    li.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    recount(root);
    target(root, up(root, li, 'col'));
    say(root, line(root, 'moved', where(root, li)));
  }

  /* ---- the Move panel */
  function panelOf(root) { return root.querySelector('.' + pre(root) + '__panel'); }
  function closePanel(root, refocus) {
    var p = panelOf(root), b = root.querySelector('.' + pre(root) + '__move[aria-expanded="true"]');
    if (p) p.hidden = true;
    if (b) { b.setAttribute('aria-expanded', 'false'); b.removeAttribute('aria-controls'); if (refocus) b.focus(); }
  }
  function positions(root, p, card) {
    var sel = p.querySelectorAll('select'), col = cols(root)[+sel[0].selectedIndex], li = card.parentElement;
    var its = items(col, root), same = its.indexOf(li) > -1, n = its.length + (same ? 0 : 1), at = same ? its.indexOf(li) : 0;
    sel[1].innerHTML = '';
    for (var i = 0; i < n; i++) sel[1].add(new Option(String(i + 1), String(i + 1), i === at, i === at));
  }
  function openPanel(root, btn) {
    var p = panelOf(root), card = up(root, btn, 'card'); if (!p || !card) return;
    closePanel(root, false);
    var here = up(root, card, 'col'), sel = p.querySelectorAll('select');
    sel[0].innerHTML = '';
    cols(root).forEach(function (col) {
      var name = nameOf(col, root), mine = col === here;
      sel[0].add(new Option(mine ? fill(p.getAttribute('data-current') || '{col}', { col: name }) : name, col.getAttribute('data-col') || name, mine, mine));
    });
    positions(root, p, card);
    p.setAttribute('aria-label', fill(p.getAttribute('data-label') || '{id}', { id: idOf(card, root) }));
    card.appendChild(p);
    p.hidden = false;
    if (!p.id) p.id = 'kb-move-' + Math.random().toString(36).slice(2, 8);
    btn.setAttribute('aria-expanded', 'true');
    btn.setAttribute('aria-controls', p.id);
    sel[0].focus();
  }
  function movePanel(root) {
    var p = panelOf(root), card = up(root, p, 'card'); if (!card) return;
    var sel = p.querySelectorAll('select'), col = cols(root)[sel[0].selectedIndex], li = card.parentElement;
    var home = li.parentElement, next = li.nextElementSibling, before = where(root, li);
    var btn = card.querySelector('.' + pre(root) + '__move');
    closePanel(root, false);
    var its = items(col, root).filter(function (x) { return x !== li; });
    list(col, root).insertBefore(li, its[+sel[1].value - 1] || null);
    if (folded(col, root)) { var f = col.querySelector('.' + pre(root) + '__fold'); if (f) f.click(); }
    recount(root);
    btn.focus();
    li.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    say(root, line(root, 'moved', where(root, li)));
    if (li.parentElement !== home || li.nextElementSibling !== next) moved(root, li, home, next, before);
  }

  /* ---- clicks */
  document.addEventListener('click', function (e) {
    var root = rootOf(e.target); if (!root) return;
    var c = pre(root), btn = e.target.closest('button'); if (!btn || !root.contains(btn)) return;
    if (part(root, btn, 'grip') || part(root, btn, 'move')) {
      if (off(btn)) { reason(root, btn); return; }
      if (part(root, btn, 'grip')) {
        if (!root._kbPick && btn.getAttribute('aria-pressed') === 'true') adopt(root, btn);
        var st = root._kbPick;
        if (st && st.grip === btn) drop(root); else pick(root, btn);
      } else if (btn.getAttribute('aria-expanded') === 'true') closePanel(root, true);
      else openPanel(root, btn);
      return;
    }
    if (up(root, btn, 'panel')) {
      if (part(root, btn, 'btn--primary')) movePanel(root); else closePanel(root, true);
      return;
    }
    if (part(root, btn, 'fold')) {
      var col = up(root, btn, 'col'), open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(open));
      col.classList.toggle(c + '__col--collapsed', !open);
      list(col, root).hidden = !open;
      return;
    }
    if (part(root, btn, 'view')) {
      var views = arr(btn.parentElement.querySelectorAll('.' + c + '__view'));
      views.forEach(function (v) { v.setAttribute('aria-pressed', String(v === btn)); });
      root.classList.toggle(c + '--list', views.indexOf(btn) === 1);
    }
  });
  document.addEventListener('change', function (e) {
    var root = rootOf(e.target); if (!root) return;
    var p = up(root, e.target, 'panel');
    if (p && e.target === p.querySelector('select')) positions(root, p, up(root, p, 'card'));
  });

  /* ---- keys */
  document.addEventListener('keydown', function (e) {
    var root = rootOf(e.target); if (!root) return;
    var t = e.target, k = e.key;
    if (part(root, t, 'grip')) {
      if (!root._kbPick && t.getAttribute('aria-pressed') === 'true' && !off(t)) adopt(root, t);
      var st = root._kbPick; if (!st || st.grip !== t) return;
      var rtl = getComputedStyle(root).direction === 'rtl';
      if (k === 'Escape') { e.preventDefault(); cancel(root, true); }
      else if (k === 'ArrowUp') { e.preventDefault(); step(root, 0, -1); }
      else if (k === 'ArrowDown') { e.preventDefault(); step(root, 0, 1); }
      else if (k === 'ArrowLeft') { e.preventDefault(); step(root, rtl ? 1 : -1, 0); }
      else if (k === 'ArrowRight') { e.preventDefault(); step(root, rtl ? -1 : 1, 0); }
      return;
    }
    if (k === 'Escape') {
      var p = up(root, t, 'panel');
      if (p && !p.hidden) { e.preventDefault(); closePanel(root, true); }
    }
  });
  /* leaving a picked-up card's handle puts the card back */
  document.addEventListener('focusout', function (e) {
    var root = rootOf(e.target); if (!root || root._kbBusy) return;
    var st = root._kbPick;
    if (st && e.target === st.grip) setTimeout(function () { if (root._kbPick === st && document.activeElement !== st.grip) cancel(root, false); }, 0);
  });

  /* ---- pointer drag: an extra on top of Move and the keyboard */
  document.addEventListener('mousedown', function (e) {
    var root = rootOf(e.target); if (!root) return;
    var card = up(root, e.target, 'card'); if (!card) return;
    var grip = card.querySelector('.' + pre(root) + '__grip');
    var ok = !e.target.closest('select, input, .' + pre(root) + '__panel, .' + pre(root) + '__move') && !(grip && off(grip));
    card.draggable = ok;
  });
  document.addEventListener('dragstart', function (e) {
    var root = rootOf(e.target); if (!root) return;
    var card = part(root, e.target, 'card') ? e.target : null; if (!card) return;
    if (root._kbPick) cancel(root, false);
    closePanel(root, false);
    var li = card.parentElement;
    root._kbDrag = { li: li, card: card, home: li.parentElement, next: li.nextElementSibling, before: where(root, li) };
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', idOf(card, root));
    setTimeout(function () { card.classList.add(pre(root) + '__card--dragging'); }, 0);
  });
  function slot(root) {
    if (!root._kbSlot) {
      var s = document.createElement('li');
      s.className = pre(root) + '__drop';
      s.setAttribute('aria-hidden', 'true');
      root._kbSlot = s;
    }
    return root._kbSlot;
  }
  document.addEventListener('dragover', function (e) {
    var root = rootOf(e.target); if (!root || !root._kbDrag) return;
    var col = up(root, e.target, 'col'); if (!col || folded(col, root)) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    var li = root._kbDrag.li, its = items(col, root).filter(function (x) { return x !== li; }), before = null;
    for (var i = 0; i < its.length; i++) {
      var r = its[i].getBoundingClientRect();
      if (e.clientY < r.top + r.height / 2) { before = its[i]; break; }
    }
    var s = slot(root), ol = list(col, root);
    if (s.parentElement !== ol || s.nextElementSibling !== before) ol.insertBefore(s, before);
    target(root, col);
  });
  document.addEventListener('drop', function (e) {
    var root = rootOf(e.target); if (!root || !root._kbDrag) return;
    var s = root._kbSlot; if (!s || !s.parentElement) return;
    e.preventDefault();
    var st = root._kbDrag;
    s.parentElement.insertBefore(st.li, s);
    root._kbDropped = true;
    recount(root);
    say(root, line(root, 'dropped', where(root, st.li)));
    if (st.li.parentElement !== st.home || st.li.nextElementSibling !== st.next) moved(root, st.li, st.home, st.next, st.before);
  });
  document.addEventListener('dragend', function (e) {
    var root = rootOf(e.target); if (!root || !root._kbDrag) return;
    root._kbDrag.card.classList.remove(pre(root) + '__card--dragging');
    root._kbDrag.card.draggable = false;
    if (root._kbSlot && root._kbSlot.parentElement) root._kbSlot.remove();
    target(root, null);
    root._kbDrag = null; root._kbDropped = false;
  });

  window.UGKanban = { recount: recount, say: say };
})();
