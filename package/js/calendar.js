/* UI Gallery · calendar.js · keyboard and busy days for data-ug="calendar" (WAI-ARIA APG grid pattern). MIT, no dependencies.
   The markup: a role="grid" (a table for the month, a row of day columns for the week) whose days are cells with the
   class {look}__day, each holding a date button ({look}__date, data-date="YYYY-MM-DD") and its events (buttons or links,
   {look}__event). A busy day ends with a {look}__more button (aria-expanded, aria-controls on the day's list).
   One date button holds the tab stop (roving tabindex), and only that day's events and +more are in the tab order, so
   Tab goes: header, the day, its events, out. ← → move a day (swapped in right-to-left), ↑ ↓ a week in the month grid,
   Home and End to the ends of the week row. Below 400px the grid is drawn as a list: then the arrows move to the
   previous and next day shown. Enter or Space on a day marks it selected (aria-selected on the cell) and sends a
   bubbling calendar:day event with detail.date, for your app to show the day. +more shows the day's other events in
   place and moves focus to the first of them (they sit before the button in the markup, so Tab alone would skip
   back past them); Esc returns focus to +more, and Esc, a click outside or Tab out of the day hides them again. Changing the month, the week or the view is your
   app's job: re-render the grid and call UGCalendar.wire(root) on the new markup. */
(function () {
  function each(list, f) { Array.prototype.forEach.call(list, f); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function parse(s) { var p = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return p ? new Date(+p[1], p[2] - 1, +p[3]) : null; }

  function wire(root) {
    var c = root.classList[0], grid = root.querySelector('[role="grid"]');
    if (!grid || root.ugGrid === grid) return;   /* a grid redrawn inside the same root is wired again */
    root.ugGrid = grid;
    root.dataset.ugReady = '1';
    var DATE = 'button.' + c + '__date[data-date]', DAY = '.' + c + '__day', MORE = '.' + c + '__more';
    function dates() { return Array.prototype.slice.call(grid.querySelectorAll(DATE)); }
    function shown(b) { return !!b && b.getClientRects().length > 0; }
    function cellOf(el) { return el && el.closest(DAY); }
    var current = null;
    /* the day's date button is the grid's one tab stop; its events and +more follow it, every other day's are skipped */
    function stops(b) {
      current = b;
      dates().forEach(function (x) {
        var on = x === b;
        x.tabIndex = on ? 0 : -1;
        each(cellOf(x).querySelectorAll('.' + c + '__event, ' + MORE), function (y) { y.tabIndex = on ? 0 : -1; });
      });
    }
    stops(grid.querySelector(DATE + '[tabindex="0"]') || dates()[0]);
    function go(b) { if (shown(b)) { stops(b); b.focus(); } }
    function byDays(b, n) {
      var d = parse(b.dataset.date); d.setDate(d.getDate() + n);
      return grid.querySelector('button.' + c + '__date[data-date="' + iso(d) + '"]');
    }
    /* the narrow agenda stacks the days: their date buttons then share one left edge */
    function listed(v) { return v.length > 1 && Math.round(v[0].getBoundingClientRect().left) === Math.round(v[1].getBoundingClientRect().left); }
    function expand(more, on) {
      if (on) each(grid.querySelectorAll(MORE + '[aria-expanded="true"]'), function (x) { if (x !== more) expand(x, false); });
      more.setAttribute('aria-expanded', on ? 'true' : 'false');
      var cell = cellOf(more), list = cell.querySelector('.' + c + '__events');
      /* the open list floats below the day: hold its closed height so the "+N more" button stays where it was */
      if (on && list) { var h = list.getBoundingClientRect().height, lm = parseFloat(getComputedStyle(list).marginTop) || 0; }
      cell.classList.toggle(c + '__day--open', on);
      if (on && list && !listed(grid.querySelectorAll(DATE))) more.style.marginTop = (h + lm + (parseFloat(getComputedStyle(more).marginTop) || 0)) + 'px';
      else more.style.marginTop = '';
      if (on) stops(cell.querySelector(DATE));
    }
    function openDay(b) {
      each(grid.querySelectorAll(DAY + '[aria-selected="true"]'), function (x) { x.removeAttribute('aria-selected'); x.classList.remove(c + '__day--sel'); });
      var cell = cellOf(b);
      cell.setAttribute('aria-selected', 'true');
      cell.classList.add(c + '__day--sel');
      stops(b);
      root.dispatchEvent(new CustomEvent('calendar:day', { bubbles: true, detail: { date: b.dataset.date } }));
    }

    grid.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        var open = grid.querySelector(MORE + '[aria-expanded="true"]');
        if (open) { e.preventDefault(); expand(open, false); open.focus(); }
        return;
      }
      var b = e.target.closest(DATE);
      if (!b || e.altKey || e.ctrlKey || e.metaKey) return;
      var v = dates().filter(shown), i = v.indexOf(b), list = listed(v), to = null;
      var rtl = getComputedStyle(root).direction === 'rtl', week = root.classList.contains(c + '--week');
      var row = list ? v : Array.prototype.filter.call(b.closest('[role="row"]').querySelectorAll(DATE), shown);
      function step(n) { return list ? v[i + n] : byDays(b, n); }
      switch (e.key) {
        case 'ArrowLeft': to = step(rtl ? 1 : -1); break;
        case 'ArrowRight': to = step(rtl ? -1 : 1); break;
        case 'ArrowUp': to = list ? v[i - 1] : week ? null : byDays(b, -7); break;
        case 'ArrowDown': to = list ? v[i + 1] : week ? null : byDays(b, 7); break;
        case 'Home': to = row[0]; break;
        case 'End': to = row[row.length - 1]; break;
        default: return;
      }
      e.preventDefault();
      go(to);
    });
    grid.addEventListener('click', function (e) {
      var b = e.target.closest(DATE);
      if (b) { openDay(b); return; }
      var more = e.target.closest(MORE);
      if (!more) return;
      var opening = more.getAttribute('aria-expanded') !== 'true';
      expand(more, opening);
      if (opening) { var first = cellOf(more).querySelector('.' + c + '__item--extra .' + c + '__event'); if (first && shown(first)) first.focus(); }
    });
    /* focus that lands in another day (a click on an event) moves the tab stop with it */
    grid.addEventListener('focusin', function (e) {
      var cell = cellOf(e.target), b = cell && cell.querySelector(DATE);
      if (b && b !== current) stops(b);
    });
    grid.addEventListener('focusout', function (e) {
      var open = grid.querySelector(MORE + '[aria-expanded="true"]');
      if (open && e.relatedTarget && !cellOf(open).contains(e.relatedTarget)) expand(open, false);
    });
    if (root.ugDown) document.removeEventListener('pointerdown', root.ugDown);
    root.ugDown = function (e) {
      var open = grid.querySelector(MORE + '[aria-expanded="true"]');
      if (open && !cellOf(open).contains(e.target)) expand(open, false);
    };
    document.addEventListener('pointerdown', root.ugDown);
  }
  function init() { each(document.querySelectorAll('[data-ug="calendar"]'), wire); }
  window.UGCalendar = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
