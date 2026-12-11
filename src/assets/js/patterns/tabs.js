/* UI Gallery · tabs.js · keyboard and panels for role="tablist" (WAI-ARIA APG tabs pattern). MIT, no dependencies.
   Wrap the tablist and its panels in an element with data-ug="tabs". Each tab finds its panel through
   aria-controls; without it, panels are matched to tabs in order and the script adds the ids and links.
   One tab stays in the Tab order and the selected panel shows.
   Keys: ← → move (↑ ↓ when the tablist has aria-orientation="vertical"), following the reading direction,
   so → moves to the tab on the right in right-to-left pages too. Home and End jump.
   Activation is automatic (arrows select). Add data-activation="manual" to the wrapper when panels load
   data: arrows then only move focus, and Enter or Space selects. */
(function () {
  var n = 0;
  function off(t) { return t.disabled || t.getAttribute('aria-disabled') === 'true'; }
  function wire(root) {
    if (root.dataset.ugReady) return;
    var list = root.querySelector('[role="tablist"]'); if (!list) return;
    root.dataset.ugReady = '1';
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    var own = Array.prototype.filter.call(root.querySelectorAll('[role="tabpanel"]'), function (p) { return p.closest('[data-ug="tabs"]') === root; });
    var vertical = list.getAttribute('aria-orientation') === 'vertical';
    var manual = root.getAttribute('data-activation') === 'manual';
    var panels = tabs.map(function (t, i) {
      var id = t.getAttribute('aria-controls'), p = id && root.querySelector('[id="' + id + '"]');
      if (p) return p;
      p = own[i]; if (!p) return null; n += 1;
      if (!t.id) t.id = 'ug-tab-' + n;
      if (!p.id) p.id = 'ug-panel-' + n;
      t.setAttribute('aria-controls', p.id); p.setAttribute('aria-labelledby', t.id);
      return p;
    });
    function select(tab) {
      tabs.forEach(function (t, i) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
        if (panels[i]) panels[i].hidden = !on;
      });
    }
    function focus(tab) {
      tabs.forEach(function (t) { t.tabIndex = t === tab ? 0 : -1; });
      tab.focus();
    }
    select(tabs.filter(function (t) { return t.getAttribute('aria-selected') === 'true'; })[0] || tabs[0]);
    list.addEventListener('click', function (e) { var t = e.target.closest('[role="tab"]'); if (t && !off(t)) select(t); });
    list.addEventListener('keydown', function (e) {
      var at = tabs.indexOf(document.activeElement); if (at < 0) return;
      var live = tabs.filter(function (t, j) { return !off(t) || j === at; }), i = live.indexOf(tabs[at]);
      var rtl = !vertical && getComputedStyle(list).direction === 'rtl';
      var prev = vertical ? 'ArrowUp' : (rtl ? 'ArrowRight' : 'ArrowLeft'), next = vertical ? 'ArrowDown' : (rtl ? 'ArrowLeft' : 'ArrowRight');
      var to = null;
      if (e.key === next) to = live[(i + 1) % live.length];
      else if (e.key === prev) to = live[(i - 1 + live.length) % live.length];
      else if (e.key === 'Home') to = live[0];
      else if (e.key === 'End') to = live[live.length - 1];
      else if (manual && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); if (!off(tabs[at])) select(tabs[at]); return; }
      if (!to) return;
      e.preventDefault();
      if (manual) focus(to); else { select(to); to.focus(); }
    });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tabs"]'), wire); }
  window.UGTabs = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
