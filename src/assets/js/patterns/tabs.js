/* UI Gallery · tabs.js · keyboard and panels for role="tablist" (WAI-ARIA APG tabs pattern). MIT, no dependencies.
   Wrap the tablist and its panels in an element with data-ug="tabs": one role="tabpanel" per tab, in
   the same order. The script links each tab to its panel (aria-controls / aria-labelledby, with
   generated ids), keeps one tab in the Tab order, and shows the selected panel.
   Keys: ← → move and select (↑ ↓ when the tablist has aria-orientation="vertical"), Home and End jump. */
(function () {
  var n = 0;
  function off(t) { return t.disabled || t.getAttribute('aria-disabled') === 'true'; }
  function wire(root) {
    if (root.dataset.ugReady) return;
    var list = root.querySelector('[role="tablist"]'); if (!list) return;
    root.dataset.ugReady = '1';
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    var panels = Array.prototype.filter.call(root.querySelectorAll('[role="tabpanel"]'), function (p) { return p.closest('[data-ug="tabs"]') === root; });
    var vertical = list.getAttribute('aria-orientation') === 'vertical';
    tabs.forEach(function (t, i) {
      var p = panels[i]; if (!p) return; n += 1;
      if (!t.id) t.id = 'ug-tab-' + n;
      if (!p.id) p.id = 'ug-panel-' + n;
      t.setAttribute('aria-controls', p.id); p.setAttribute('aria-labelledby', t.id);
    });
    function select(tab, move) {
      tabs.forEach(function (t, i) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
        if (panels[i]) panels[i].hidden = !on;
      });
      if (move) tab.focus();
    }
    select(tabs.filter(function (t) { return t.getAttribute('aria-selected') === 'true'; })[0] || tabs[0], false);
    list.addEventListener('click', function (e) { var t = e.target.closest('[role="tab"]'); if (t && !off(t)) select(t, false); });
    list.addEventListener('keydown', function (e) {
      var live = tabs.filter(function (t) { return !off(t); }), at = live.indexOf(document.activeElement); if (at < 0) return;
      var prev = vertical ? 'ArrowUp' : 'ArrowLeft', next = vertical ? 'ArrowDown' : 'ArrowRight', to = null;
      if (e.key === next) to = live[(at + 1) % live.length];
      else if (e.key === prev) to = live[(at - 1 + live.length) % live.length];
      else if (e.key === 'Home') to = live[0];
      else if (e.key === 'End') to = live[live.length - 1];
      if (to) { e.preventDefault(); select(to, true); }
    });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tabs"]'), wire); }
  window.UGTabs = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
