/* UI Gallery · time.js · time pickers for data-ug="time" (WAI-ARIA APG editable combobox with a listbox popup). MIT, no dependencies.
   The markup: one text field with role="combobox" and aria-controls="<listbox id>" (two for a range: start, then end),
   and the role="listbox" inside its popup. The list's data-step (minutes), data-clock (12 or 24) and the optional
   data-min and data-max (HH:MM), data-busy and data-skip (space-separated HH:MM, with data-busy-text and
   data-skip-text), data-dur ("{h} h|{m} min|{h} h {m} min") and data-next ("Next day") tell the script what to draw.
   Focus stays in the field; the highlighted time is aria-activedescendant. ↓ ↑ (or Alt+↓) open the list, ↑ ↓ move,
   Page Up and Page Down move an hour, Enter picks, Esc closes and keeps the text, Tab closes. Typing opens the list and
   highlights the nearest suggestion. Times with aria-disabled are reached but can't be picked.
   When the list opens the script builds the whole day (a range's end list: every length up to a day, with durations
   and “Next day” past midnight). Typed times are read when the field changes: 9:30, 0930, 930pm, 9.30, 21:30, 2pm.
   Without AM or PM on a 12-hour clock the hour is read inside data-min..data-max when one reading fits, otherwise as
   a 24-hour time. A readable time is written back in the page language's format (Intl); an unreadable one, or one
   outside data-min..data-max, gets aria-invalid="true", and the message that explains it is yours to write.
   Moving a range's start moves its end by the same amount, keeping the duration.
   A list that is open when the page loads stays open until someone uses it. */
(function () {
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function mod(t) { return ((t % 1440) + 1440) % 1440; }
  function hm(t) { t = mod(t); return pad(Math.floor(t / 60)) + ':' + pad(t % 60); }
  function parseHm(s) { var p = /^(\d{1,2}):(\d{2})$/.exec(s || ''); return p ? +p[1] * 60 + +p[2] : null; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function fire(el) { ['input', 'change'].forEach(function (t) { el.dispatchEvent(new Event(t, { bubbles: true })); }); }
  function times(s) { return (s || '').split(/\s+/).map(parseHm).filter(function (t) { return t !== null; }); }

  function wire(root) {
    if (root.dataset.ugReady) return;
    var fields = Array.prototype.slice.call(root.querySelectorAll('[role="combobox"]'));
    var lid = fields[0] && fields[0].getAttribute('aria-controls');
    var list = lid && (root.querySelector('[id="' + lid + '"]') || document.getElementById(lid));  /* this picker's own list first: the markup can repeat on a page */
    if (!list) return;
    root.dataset.ugReady = '1';
    var c = root.classList[0], pop = list.parentElement, range = fields.length > 1, base = lid.replace(/-list$/, '');
    var ds = list.dataset, step = +ds.step || 30, h12 = ds.clock !== '24';
    var min = parseHm(ds.min), max = parseHm(ds.max), busy = times(ds.busy), skip = times(ds.skip);
    var units = ds.dur ? ds.dur.split('|') : null, next = ds.next || '';
    var tick = (list.querySelector('svg') || {}).outerHTML || '';
    var lang = (root.closest('[lang]') || document.documentElement).lang || undefined;
    var F = new Intl.DateTimeFormat(lang, { hour: 'numeric', minute: '2-digit', hour12: h12, timeZone: 'UTC' });
    function at(t) { t = mod(t); return new Date(Date.UTC(2000, 0, 1, Math.floor(t / 60), t % 60)); }
    function fmt(t) { return F.format(at(t)); }
    /* the page language's own AM and PM, so “9:30 م” reads in Arabic as “9:30 PM” does in English */
    var periods = [1, 13].map(function (h) {
      try {
        var p = new Intl.DateTimeFormat(lang, { hour: 'numeric', hour12: true, timeZone: 'UTC' }).formatToParts(at(h * 60)).filter(function (x) { return x.type === 'dayPeriod'; })[0];
        return p ? p.value.toLowerCase().replace(/[.\s]/g, '') : '';
      } catch (e) { return ''; }
    });
    function within(t) { return (min === null || t >= min) && (max === null || t <= max); }
    /* null: empty; NaN: can't be read; otherwise minutes after midnight */
    function parse(s) {
      s = (s || '').toLowerCase().replace(/[٠-٩]/g, function (d) { return String(d.charCodeAt(0) - 0x660); }).replace(/\s+/g, '');
      if (!s) return null;
      var m = /^(\d{1,4})(?:[:.h](\d{2}))?(.*)$/.exec(s);
      if (!m) return NaN;
      var rest = m[3].replace(/\./g, ''), ap = '';
      if (rest) {
        if (/^am?$/.test(rest) || rest === periods[0]) ap = 'a';
        else if (/^pm?$/.test(rest) || rest === periods[1]) ap = 'p';
        else return NaN;
      }
      var h, mi;
      if (m[2] !== undefined) { if (m[1].length > 2) return NaN; h = +m[1]; mi = +m[2]; }
      else if (m[1].length <= 2) { h = +m[1]; mi = 0; }
      else { h = +m[1].slice(0, -2); mi = +m[1].slice(-2); }
      if (mi > 59) return NaN;
      if (ap) return h < 1 || h > 12 ? NaN : ((h % 12) + (ap === 'p' ? 12 : 0)) * 60 + mi;
      if (h > 23) return NaN;
      if (h12 && h >= 1 && h <= 12 && (min !== null || max !== null)) {
        var am = (h % 12) * 60 + mi, pm = am + 720;
        if (within(am)) return am;
        if (within(pm)) return pm;
      }
      return h * 60 + mi;
    }
    function value(f) { var t = parse(f.value); return t === null || isNaN(t) ? null : t; }

    var owner = null, rows = [], active = -1, stale = false, writing = false, prev = [];
    function snapshot() { prev = fields.map(value); }
    function length() { return range && prev[0] !== null && prev[1] !== null ? mod(prev[1] - prev[0]) || null : null; }
    function dur(d) {
      var h = Math.floor(d / 60), mi = d % 60, t = h && mi ? units[2] : h ? units[0] : units[1];
      return t.replace('{h}', String(h)).replace('{m}', String(mi));
    }
    function rowTime(o) { return parseHm(o.dataset.time); }
    function off(o) { return o.getAttribute('aria-disabled') === 'true'; }

    function build(f) {
      var s = range && f === fields[1] ? value(fields[0]) : null, sel = value(f), html = '', a;
      var from = s === null ? 0 : s + step, to = s === null ? 1440 : s + 1440;
      for (a = from; a < to; a += step) {
        var t = mod(a), nxt = a >= 1440, d = s === null ? null : a - s;
        var dis = !within(t) || (nxt && (min !== null || max !== null)) || skip.indexOf(t) > -1;
        var note = skip.indexOf(t) > -1 ? ds.skipText : busy.indexOf(t) > -1 ? ds.busyText : nxt ? next : '';
        html += '<li class="' + c + '__option" role="option" id="' + base + '-o' + t + '" data-time="' + hm(t) + '" aria-selected="' + (t === sel ? 'true' : 'false') + '"' +
          (dis ? ' aria-disabled="true"' : '') + '>' + tick + '<span class="' + c + '__time">' + esc(fmt(t)) + '</span>' +
          (d !== null && units ? '<span class="' + c + '__dur"> ' + esc(dur(d)) + '</span>' : '') +
          (note ? '<span class="' + c + '__meta"> ' + esc(note) + '</span>' : '') + '</li>';
      }
      list.innerHTML = html;
      if (range) list.setAttribute('aria-label', f.getAttribute('aria-label') || '');
      rows = Array.prototype.slice.call(list.querySelectorAll('[role="option"]'));
      stale = false;
      return s;
    }
    /* the row to highlight for a time: the first at or after it in the list's own order (an end list starts after the start) */
    function nearest(t, s) {
      if (t === null) return -1;
      var key = s === null ? t : s + (mod(t - s) || 1440);
      for (var i = 0; i < rows.length; i++) {
        var a = s === null ? rowTime(rows[i]) : s + (mod(rowTime(rows[i]) - s) || 1440);
        if (a >= key) return i;
      }
      return rows.length - 1;
    }
    function show(i, centre) {
      if (active > -1 && rows[active]) rows[active].classList.remove(c + '__option--active');
      active = i;
      var o = rows[i];
      if (!o) { if (owner) owner.removeAttribute('aria-activedescendant'); return; }
      o.classList.add(c + '__option--active');
      owner.setAttribute('aria-activedescendant', o.id);
      if (centre) list.scrollTop = o.offsetTop - (list.clientHeight - o.offsetHeight) / 2;
      else if (o.offsetTop < list.scrollTop) list.scrollTop = o.offsetTop;
      else if (o.offsetTop + o.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = o.offsetTop + o.offsetHeight - list.clientHeight;
    }
    function open(f) {
      fields.forEach(function (x) { x.setAttribute('aria-expanded', 'false'); x.removeAttribute('aria-activedescendant'); });
      owner = f; active = -1;
      var s = build(f), t = value(f);
      if (t === null) t = s !== null ? s + 60 : min !== null ? min : 540;  /* nothing yet: an hour after the start, or the start of the working day */
      pop.hidden = false; f.setAttribute('aria-expanded', 'true');
      show(nearest(t, s), true);
    }
    function close() {
      pop.hidden = true;
      if (owner) { owner.setAttribute('aria-expanded', 'false'); owner.removeAttribute('aria-activedescendant'); }
      owner = null;
    }
    function write(f, t) {
      f.value = fmt(t);
      f.removeAttribute('aria-invalid');
      writing = true; fire(f); writing = false;
    }
    function choose(i) {
      var o = rows[i], f = owner;
      if (!o || off(o) || !f) return;
      var keep = f === fields[0] ? length() : null, t = rowTime(o);
      write(f, t);
      if (keep) write(fields[1], t + keep);
      snapshot(); close(); f.focus();
    }
    function move(n) {
      if (stale) { var t = active > -1 ? rowTime(rows[active]) : value(owner), s = build(owner); active = -1; show(nearest(t, s), true); }
      var i = active < 0 ? (n > 0 ? 0 : rows.length - 1) : Math.max(0, Math.min(rows.length - 1, active + n));
      show(i, false);
    }

    snapshot();
    if (!pop.hidden) {  /* open on load: adopt the markup's rows until the first key rebuilds the day */
      owner = fields.filter(function (f) { return f.getAttribute('aria-expanded') === 'true'; })[0] || null;
      rows = Array.prototype.slice.call(list.querySelectorAll('[role="option"]'));
      active = rows.indexOf(list.querySelector('.' + c + '__option--active'));
      stale = true;
      if (!owner) pop.hidden = true;
    }

    fields.forEach(function (f) {
      f.addEventListener('focus', function () { if (owner && owner !== f) close(); });  /* the other field of a range: its list is stale */
      f.addEventListener('click', function () { if (owner !== f || stale) open(f); });
      f.addEventListener('input', function () {
        if (writing) return;
        if (owner !== f) open(f);
        var t = parse(f.value);
        if (t !== null && !isNaN(t)) show(nearest(t, f === fields[1] ? value(fields[0]) : null), false);
      });
      f.addEventListener('change', function () {
        if (writing) return;
        var t = parse(f.value);
        if (t === null) { f.removeAttribute('aria-invalid'); snapshot(); return; }
        if (isNaN(t) || !within(t)) { f.setAttribute('aria-invalid', 'true'); return; }
        var keep = range && f === fields[0] ? length() : null;
        write(f, t);
        if (keep) write(fields[1], t + keep);
        snapshot();
      });
      f.addEventListener('keydown', function (e) {
        switch (e.key) {
          case 'ArrowDown': case 'ArrowUp':
            e.preventDefault();
            if (owner !== f) open(f); else if (!e.altKey) move(e.key === 'ArrowDown' ? 1 : -1);
            break;
          case 'PageDown': case 'PageUp':
            if (owner !== f) return;
            e.preventDefault(); move((e.key === 'PageDown' ? 1 : -1) * Math.max(1, Math.round(60 / step)));
            break;
          case 'Enter':
            if (owner === f && active > -1) { e.preventDefault(); choose(active); }
            break;
          case 'Escape':
            if (owner === f) { e.preventDefault(); close(); }
            break;
          case 'Tab':
            if (owner) close();
            break;
        }
      });
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });  /* keep focus in the field */
    list.addEventListener('click', function (e) {
      var o = e.target.closest('[role="option"]');
      if (o && owner) choose(rows.indexOf(o));
    });
    document.addEventListener('pointerdown', function (e) { if (owner && !root.contains(e.target)) close(); });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="time"]'), wire); }
  window.UGTime = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
