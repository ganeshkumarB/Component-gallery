/* UI Gallery · tree.js · keyboard, opening and selection for role="tree" (WAI-ARIA APG tree view pattern). MIT, no dependencies.
   Mark each tree with data-ug="tree". Items are role="treeitem"; a folder has aria-expanded and its children in a
   role="group" right inside it. One item is in the tab order (roving tabindex): ↑ ↓ move, → opens a folder or moves
   to its first child, ← closes it or moves to the parent (mirrored in right-to-left), Home and End jump, * opens
   every sibling folder, typing jumps to the next name that starts with the typed letters, Enter and Space select.
   Single selection moves aria-selected; with aria-checked (multiple selection) Space and Enter toggle the item,
   checking a folder checks everything inside it, and folders show "mixed" when only some of their files are checked.
   Items with aria-disabled="true" stay focusable but can't be opened or selected. Clicking the chevron opens and
   closes; clicking the row selects.
   Events, for the product's own code (all bubble from the item):
     ug-tree-select  after a selection changes. detail: { item, selected } (single) or { item, checked } (multiple).
     ug-tree-open    when a folder opens. detail: { item, group, lazy }. A folder with no group yet (children not
                     loaded) gets one at once, marked aria-busy="true" with a "Loading…" row (the tree's
                     data-loading, if set), and the tree's role="status" says so; lazy is true. Fill the group with
                     treeitems and remove aria-busy; UGTree.loaded(group) does the clean-up and keeps focus.
     ug-tree-more    when a "Show N more" row (class __item--more) is chosen. detail: { item, group }. The row turns
                     into a loading row; replace it with the next items, then call UGTree.loaded(group). */
(function () {
  var ITEM = '[role="treeitem"]', typed = '', typedAt = 0;
  function off(i) { return i.getAttribute('aria-disabled') === 'true'; }
  function group(i) { for (var k = 0; k < i.children.length; k++) if (i.children[k].getAttribute('role') === 'group') return i.children[k]; return null; }
  function parent(t, i) { var g = i.parentElement && i.parentElement.closest('[role="group"]'); return g && t.contains(g) ? g.closest(ITEM) : null; }
  function shown(t, i) { var p = i; while ((p = parent(t, p))) if (p.getAttribute('aria-expanded') !== 'true') return false; return true; }
  function visible(t) { return Array.prototype.filter.call(t.querySelectorAll(ITEM), function (i) { return shown(t, i); }); }
  function label(i, keep) { var l = i.querySelector('[class$="__label"]'), s = (l ? l.textContent : i.textContent).trim(); return keep ? s : s.toLowerCase(); }
  function rove(t, i) {
    Array.prototype.forEach.call(t.querySelectorAll(ITEM), function (x) { x.tabIndex = x === i ? 0 : -1; });
    if (i) i.focus();
  }
  function fire(i, name, detail) { detail.item = i; i.dispatchEvent(new CustomEvent(name, { bubbles: true, detail: detail })); }
  function tree(i) { return i.closest('[role="tree"]'); }
  function say(t, text) { var s = t.parentElement && t.parentElement.querySelector('[role="status"]'); if (s) s.textContent = text; }
  function loadingRow(t, level, cls) {
    var li = document.createElement('li'), c = cls.replace(/__item.*$/, '');
    li.className = c + '__item ' + c + '__item--note'; li.setAttribute('role', 'treeitem'); li.setAttribute('aria-level', String(level));
    li.setAttribute('aria-disabled', 'true'); li.tabIndex = -1; li.style.setProperty('--_d', String(level - 1));
    li.innerHTML = '<span class="' + c + '__row"><span class="' + c + '__toggle" aria-hidden="true"></span><span class="' + c + '__spin" aria-hidden="true"></span><span class="' + c + '__label"></span></span>';
    li.querySelector('[class$="__label"]').textContent = t.getAttribute('data-loading') || 'Loading…';
    return li;
  }
  function setOpen(i, open) {
    if (!i.hasAttribute('aria-expanded') || off(i)) return;
    i.setAttribute('aria-expanded', String(open));
    var g = group(i), lazy = false;
    if (open && !g) {
      var t = tree(i), cls = i.className.split(' ')[0];
      g = document.createElement('ul'); g.className = cls.replace(/__item$/, '__group'); g.setAttribute('role', 'group'); g.setAttribute('aria-busy', 'true');
      g.appendChild(loadingRow(t, (+i.getAttribute('aria-level') || 1) + 1, cls)); i.appendChild(g); lazy = true;
      say(t, (t.getAttribute('data-loading') || 'Loading…').replace(/…$/, '') + ' ' + label(i, true));
    }
    if (g) g.hidden = !open;
    if (open) fire(i, 'ug-tree-open', { group: g, lazy: lazy });
  }
  function more(t, i) {
    var g = i.parentElement; if (i.getAttribute('aria-busy') === 'true') return;
    i.setAttribute('aria-busy', 'true'); i.setAttribute('aria-disabled', 'true');
    var l = i.querySelector('[class$="__label"]'); if (l) l.textContent = t.getAttribute('data-loading') || 'Loading…';
    say(t, l ? l.textContent : '');
    fire(i, 'ug-tree-more', { group: g });
  }
  function loaded(g) {
    var t = tree(g); if (!t) return;
    g.removeAttribute('aria-busy');
    var had = g.contains(document.activeElement);
    Array.prototype.forEach.call(g.querySelectorAll('[class*="__item--more"][aria-busy="true"]'), function (x) { x.remove(); });
    say(t, '');
    if (had || !t.querySelector(ITEM + '[tabindex="0"]')) { var first = Array.prototype.filter.call(g.children, function (x) { return x.getAttribute('role') === 'treeitem' && !off(x); })[0]; if (first) rove(t, first); }
  }
  function kidsOf(i) { var g = group(i); return g ? Array.prototype.filter.call(g.children, function (x) { return x.getAttribute('role') === 'treeitem'; }) : []; }
  function settle(t, i) { /* a folder's checkbox follows its children: all, none or mixed */
    var p = i;
    while ((p = parent(t, p))) {
      var got = kidsOf(p).filter(function (k) { return k.hasAttribute('aria-checked'); }).map(function (k) { return k.getAttribute('aria-checked'); });
      if (!got.length) continue;
      p.setAttribute('aria-checked', got.every(function (g) { return g === 'true'; }) ? 'true' : got.every(function (g) { return g === 'false'; }) ? 'false' : 'mixed');
      paint(p);
    }
  }
  function paint(i) { /* the drawn checkbox mirrors aria-checked */
    var box = i.querySelector('[class$="__check"]'); if (!box) return;
    var s = i.getAttribute('aria-checked');
    box.innerHTML = s === 'false' ? '' : '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      (s === 'mixed' ? '<path d="M6 12h12"/>' : '<path d="m5 12.5 4.5 4.5L19 7.5"/>') + '</svg>';
  }
  function choose(t, i) {
    if (/__item--more/.test(i.className)) { more(t, i); return; }
    if (off(i)) return;
    if (i.hasAttribute('aria-checked')) {
      var v = i.getAttribute('aria-checked') === 'true' ? 'false' : 'true';
      [i].concat(Array.prototype.slice.call(i.querySelectorAll(ITEM + '[aria-checked]'))).forEach(function (x) { if (!off(x)) { x.setAttribute('aria-checked', v); paint(x); } });
      settle(t, i);
      fire(i, 'ug-tree-select', { checked: i.getAttribute('aria-checked') });
    } else if (i.hasAttribute('aria-selected')) {
      Array.prototype.forEach.call(t.querySelectorAll(ITEM + '[aria-selected="true"]'), function (x) { x.setAttribute('aria-selected', 'false'); });
      i.setAttribute('aria-selected', 'true');
      fire(i, 'ug-tree-select', { selected: true });
    }
  }
  function wire(t) {
    if (t.ugTree) return;
    t.ugTree = true;
    var items = t.querySelectorAll(ITEM);
    if (items.length && !t.querySelector(ITEM + '[tabindex="0"]')) items[0].tabIndex = 0;
    t.addEventListener('keydown', function (e) {
      var i = e.target.closest(ITEM); if (!i || !t.contains(i) || e.altKey || e.ctrlKey || e.metaKey) return;
      var vis = visible(t), at = vis.indexOf(i), rtl = getComputedStyle(t).direction === 'rtl';
      var k = e.key, fwd = rtl ? 'ArrowLeft' : 'ArrowRight', back = rtl ? 'ArrowRight' : 'ArrowLeft', go = null;
      if (k === 'ArrowDown') go = vis[at + 1];
      else if (k === 'ArrowUp') go = vis[at - 1];
      else if (k === 'Home') go = vis[0];
      else if (k === 'End') go = vis[vis.length - 1];
      else if (k === fwd) {
        if (i.getAttribute('aria-expanded') === 'false') setOpen(i, true);
        else if (i.getAttribute('aria-expanded') === 'true') go = kidsOf(i)[0];
      } else if (k === back) {
        if (i.getAttribute('aria-expanded') === 'true' && !off(i)) setOpen(i, false);
        else go = parent(t, i);
      } else if (k === 'Enter' || k === ' ') choose(t, i);
      else if (k === '*') {
        var p = parent(t, i), sibs = p ? kidsOf(p) : Array.prototype.filter.call(t.children, function (x) { return x.getAttribute('role') === 'treeitem'; });
        sibs.forEach(function (s) { setOpen(s, true); });
      } else if (k.length === 1 && /\S/.test(k)) {
        var now = Date.now(); typed = now - typedAt > 500 ? k.toLowerCase() : typed + k.toLowerCase(); typedAt = now;
        var order = vis.slice(at + 1).concat(vis.slice(0, at + 1));
        if (typed.length > 1) order = vis.slice(at).concat(vis.slice(0, at));
        go = order.filter(function (x) { return label(x).indexOf(typed) === 0; })[0] || null;
      } else return;
      e.preventDefault();
      if (go) rove(t, go);
    });
    t.addEventListener('click', function (e) {
      var i = e.target.closest(ITEM); if (!i || !t.contains(i)) return;
      if (e.target.closest('[class$="__toggle"]') && i.hasAttribute('aria-expanded')) setOpen(i, i.getAttribute('aria-expanded') !== 'true');
      else choose(t, i);
      rove(t, i);
    });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tree"]'), wire); }
  window.UGTree = { wire: wire, init: init, loaded: loaded };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
