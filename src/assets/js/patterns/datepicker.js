/* UI Gallery · datepicker.js · the calendar for data-ug="datepicker" (WAI-ARIA APG date picker dialog). MIT, no dependencies.
   The markup: a field (or two, for a range), a button with aria-haspopup="dialog" and aria-controls="<calendar id>",
   and the calendar: a role="dialog" with a month title (aria-live), two month buttons and a role="grid" table whose
   days are buttons with data-date="YYYY-MM-DD". The grid's data-month, data-week-start (1 Monday, 0 Sunday) and the
   optional data-min, data-max (YYYY-MM-DD) and data-days="weekdays" tell the script what to draw.
   The button opens the calendar with focus on the selected day (or today); one day holds the tab stop. ← → move a
   day (swapped in right-to-left), ↑ ↓ a week, Home and End to the ends of the week, Page Up and Page Down a month
   (with Shift, a year). Enter or Space picks a day, writes the field in its placeholder's order and closes; Esc
   closes and returns focus to the button; Tab stays inside while it's open. Days with aria-disabled stay focusable
   but can't be picked. A range takes two picks (or a shortcut); with an Apply button it closes on Apply.
   Typed dates are read when the field changes. A date that can't exist (31/02/2025) gets aria-invalid="true" and
   the field's message (its aria-describedby) says so: the field's data-invalid text, or a short English default;
   the message comes back once the date is valid or cleared. Today is the visitor's own date; data-today="YYYY-MM-DD"
   on the grid pins it (for a demo). Month and day names come from Intl in the page's language.
   A calendar that is open when the page loads stays open until someone uses it. */
(function () {
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function parseIso(s) { var p = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return p ? new Date(+p[1], p[2] - 1, +p[3]) : null; }
  function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; }
  function addMonths(d, n) {
    var x = new Date(d.getFullYear(), d.getMonth() + n, 1);
    x.setDate(Math.min(d.getDate(), new Date(x.getFullYear(), x.getMonth() + 1, 0).getDate()));
    return x;
  }
  function same(a, b) { return !!a && !!b && iso(a) === iso(b); }
  function fire(el) { ['input', 'change'].forEach(function (t) { el.dispatchEvent(new Event(t, { bubbles: true })); }); }

  function wire(root) {
    if (root.dataset.ugReady) return;
    var c = root.classList[0], toggle = root.querySelector('.' + c + '__toggle');
    var pid = toggle && toggle.getAttribute('aria-controls');
    var pop = pid && (root.querySelector('[id="' + pid + '"]') || document.getElementById(pid));  /* this picker's own calendar first: the markup can repeat on a page */
    var grid = pop && pop.querySelector('[role="grid"]');
    if (!grid) return;
    root.dataset.ugReady = '1';
    var fields = root.querySelectorAll('.' + c + '__field'), title = pop.querySelector('[aria-live]'), body = grid.tBodies[0];
    var navs = pop.querySelectorAll('.' + c + '__nav'), range = root.classList.contains(c + '--range');
    var lang = (root.closest('[lang]') || document.documentElement).lang || undefined;
    var weekStart = grid.dataset.weekStart === '0' ? 0 : 1;
    var min = parseIso(grid.dataset.min), max = parseIso(grid.dataset.max), weekdays = grid.dataset.days === 'weekdays';
    var now = new Date(), today = parseIso(grid.dataset.today) || new Date(now.getFullYear(), now.getMonth(), now.getDate());
    /* the field's order and separator come from its placeholder: DD/MM/YYYY, MM-DD-YYYY, YYYY.MM.DD, TT.MM.JJJJ */
    var ph = fields[0].getAttribute('placeholder') || 'DD/MM/YYYY';
    var order = /^[YJ]/i.test(ph) ? 'ymd' : /^M/i.test(ph) ? 'mdy' : 'dmy', sep = (/[\/.\-]/.exec(ph) || ['/'])[0];
    function read(input) {
      var p = (input && input.value.trim().split(/[\/.\-\s]+/)) || [];
      if (p.length !== 3 || p.some(function (x) { return !/^\d+$/.test(x); })) return null;
      var y = +p[order.indexOf('y')], m = +p[order.indexOf('m')], d = +p[order.indexOf('d')];
      var date = new Date(y, m - 1, d);
      return date.getFullYear() === y && date.getMonth() === m - 1 && date.getDate() === d ? date : null;
    }
    /* an impossible date is reported, never corrected: aria-invalid plus words in the field's own message */
    function check(input) {
      var msg = input.getAttribute('aria-describedby'), box = msg && (root.querySelector('[id="' + msg.split(' ')[0] + '"]') || document.getElementById(msg.split(' ')[0]));
      var bad = input.value.trim() !== '' && !read(input);
      if (bad) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid');
      if (!box) return;
      if (bad) { if (box.ugHint == null) box.ugHint = box.innerHTML; box.textContent = input.dataset.invalid || 'That date doesn\u2019t exist. Use ' + ph + '.'; }
      else if (box.ugHint != null) { box.innerHTML = box.ugHint; box.ugHint = null; }
    }
    function write(input, date) {
      if (!input) return;
      var v = { d: pad(date ? date.getDate() : 0), m: pad(date ? date.getMonth() + 1 : 0), y: date ? String(date.getFullYear()) : '' };
      input.value = date ? order.split('').map(function (k) { return v[k]; }).join(sep) : '';
      input.removeAttribute('aria-invalid');
      writing = true; fire(input); writing = false;
      check(input);
    }
    var sel = null, start = null, end = null, writing = false;
    function sync() { if (range) { start = read(fields[0]); end = read(fields[1]); } else sel = read(fields[0]); }
    sync();
    var view = parseIso((grid.dataset.month || iso(today).slice(0, 7)) + '-01'), active = null, modal = false;
    function inView(d) { return d && d.getFullYear() === view.getFullYear() && d.getMonth() === view.getMonth(); }
    function off(d) { return (min && d < min) || (max && d > max) || (weekdays && (d.getDay() === 0 || d.getDay() === 6)); }
    function key() { return [iso(view), sel && iso(sel), start && iso(start), end && iso(end)].join('|'); }
    var drawn = key();
    function day(d) { return grid.querySelector('[data-date="' + iso(d) + '"]'); }
    function rove() {
      Array.prototype.forEach.call(grid.querySelectorAll('button[data-date]'), function (b) { b.tabIndex = b.dataset.date === iso(active) ? 0 : -1; });
    }
    function draw() {
      var y = view.getFullYear(), mth = view.getMonth(), first = new Date(y, mth, 1);
      var from = addDays(first, -((first.getDay() - weekStart + 7) % 7));
      var name = new Intl.DateTimeFormat(lang, { day: 'numeric', month: 'long', year: 'numeric' }), html = '';
      title.textContent = new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric' }).format(view);
      for (var r = 0; r < 6; r++) {
        html += '<tr>';
        for (var k = 0; k < 7; k++) {
          var d = addDays(from, r * 7 + k);
          if (d.getMonth() !== mth) { html += '<td class="' + c + '__cell ' + c + '__cell--out"><span class="' + c + '__day ' + c + '__day--out" aria-hidden="true">' + d.getDate() + '</span></td>'; continue; }
          var cls = c + '__cell', chosen = false, lo = start, hi = end || start;
          if (same(d, today)) cls += ' ' + c + '__cell--today';
          if (!range && same(d, sel)) { cls += ' ' + c + '__cell--sel'; chosen = true; }
          if (range && lo && d >= lo && d <= hi) {
            chosen = true;
            if (same(d, lo)) cls += ' ' + c + '__cell--start';
            if (same(d, hi)) cls += ' ' + c + '__cell--end';
            if (!same(d, lo) && !same(d, hi)) cls += ' ' + c + '__cell--in';
          }
          html += '<td class="' + cls + '"' + (chosen ? ' aria-selected="true"' : '') + '><button class="' + c + '__day" type="button" data-date="' + iso(d) +
            '" tabindex="' + (same(d, active) ? 0 : -1) + '" aria-label="' + name.format(d) + '"' + (same(d, today) ? ' aria-current="date"' : '') +
            (off(d) ? ' aria-disabled="true"' : '') + '>' + d.getDate() + '</button></td>';
        }
        html += '</tr>';
      }
      body.innerHTML = html;
      grid.dataset.month = y + '-' + pad(mth + 1);
      drawn = key();
    }
    function show(d, focus) {
      active = d;
      if (!inView(d)) view = new Date(d.getFullYear(), d.getMonth(), 1);
      if (key() !== drawn) draw(); else rove();
      if (focus) { var b = day(d); if (b) b.focus(); }
    }
    function open() {
      sync();
      var d = (range ? start : sel) || today;
      modal = true; pop.hidden = false; toggle.setAttribute('aria-expanded', 'true');
      show(d, true);
    }
    function close(refocus) {
      modal = false; pop.hidden = true; toggle.setAttribute('aria-expanded', 'false');
      if (refocus) toggle.focus();
    }
    var apply = pop.querySelector('[data-action="apply"]');
    function done() { if (!apply) close(true); }
    function pick(d) {
      if (off(d)) return;
      if (!range) { sel = d; write(fields[0], d); show(d, false); close(true); return; }
      if (!start || end) { start = d; end = null; }
      else if (d < start) { end = start; start = d; }
      else end = d;
      write(fields[0], start); write(fields[1], end);
      show(d, true);
      if (end) done();
    }
    function period(a, b) { start = a; end = b; write(fields[0], a); write(fields[1], b); show(b, true); done(); }

    toggle.addEventListener('click', function () { if (pop.hidden) open(); else close(true); });
    Array.prototype.forEach.call(fields, function (f) {
      f.addEventListener('change', function () { if (writing) return; check(f); sync(); var d = range ? start : sel; if (d && !pop.hidden) show(d, false); });
      f.addEventListener('keydown', function (e) { if (e.altKey && e.key === 'ArrowDown') { e.preventDefault(); open(); } });
    });
    navs.forEach(function (n, i) {
      n.addEventListener('click', function () {
        view = addMonths(view, i === 0 ? -1 : 1);
        active = addMonths(active || today, i === 0 ? -1 : 1);
        if (!inView(active)) active = new Date(view);
        draw();
      });
    });
    grid.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-date]');
      if (b && b.getAttribute('aria-disabled') !== 'true') pick(parseIso(b.dataset.date));
    });
    grid.addEventListener('keydown', function (e) {
      var b = e.target.closest('button[data-date]'); if (!b) return;
      var d = parseIso(b.dataset.date), back = (d.getDay() - weekStart + 7) % 7, rtl = getComputedStyle(root).direction === 'rtl', to = null;
      switch (e.key) {
        case 'ArrowLeft': to = addDays(d, rtl ? 1 : -1); break;
        case 'ArrowRight': to = addDays(d, rtl ? -1 : 1); break;
        case 'ArrowUp': to = addDays(d, -7); break;
        case 'ArrowDown': to = addDays(d, 7); break;
        case 'Home': to = addDays(d, -back); break;
        case 'End': to = addDays(d, 6 - back); break;
        case 'PageUp': to = addMonths(d, e.shiftKey ? -12 : -1); break;
        case 'PageDown': to = addMonths(d, e.shiftKey ? 12 : 1); break;
        default: return;
      }
      e.preventDefault(); show(to, true);
    });
    pop.addEventListener('click', function (e) {
      var p = e.target.closest('[data-preset]'), a = e.target.closest('[data-action]');
      if (p) {
        var v = p.dataset.preset, m0 = new Date(today.getFullYear(), today.getMonth(), 1);
        if (v === 'today') pick(today);
        else if (v === 'tomorrow') pick(addDays(today, 1));
        else if (v === 'next-week') pick(addDays(today, 7));
        else if (v === 'last-7') period(addDays(today, -6), today);
        else if (v === 'this-month') period(m0, addDays(addMonths(m0, 1), -1));
        else if (v === 'last-month') period(addMonths(m0, -1), addDays(m0, -1));
      }
      if (a) {
        if (a.dataset.action === 'today') pick(today);
        else if (a.dataset.action === 'clear') { sel = start = end = null; Array.prototype.forEach.call(fields, function (f) { write(f, null); }); show(active || today, false); }
        else if (a.dataset.action === 'apply') close(true);
      }
    });
    pop.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); close(true); return; }
      if (e.key !== 'Tab' || !modal) return;
      var stops = Array.prototype.filter.call(pop.querySelectorAll('button'), function (b) { return b.tabIndex >= 0 && !b.disabled; });
      var first = stops[0], last = stops[stops.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    document.addEventListener('pointerdown', function (e) { if (modal && !root.contains(e.target)) close(false); });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="datepicker"]'), wire); }
  window.UGDatepicker = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
