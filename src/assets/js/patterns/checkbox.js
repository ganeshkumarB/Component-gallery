/* UI Gallery · checkbox.js · keeps a "Select all" checkbox in sync with its group. MIT, no dependencies.
   Works by event delegation, so groups added later need no setup.
   - The checkbox with data-ug="all" checks or unchecks every enabled box in its fieldset.
   - When some of them are checked it shows the mixed state (input.indeterminate, announced as "mixed");
     when all are, it is checked. data-mixed in the HTML is the same look before this script runs. */
(function () {
  function items(group) {
    return Array.prototype.filter.call(group.querySelectorAll('input[type="checkbox"]:not([data-ug="all"])'), function (i) { return !i.disabled; });
  }
  function sync(group) {
    var all = group && group.querySelector('input[data-ug="all"]'); if (!all) return;
    var list = items(group), n = list.filter(function (i) { return i.checked; }).length;
    all.removeAttribute("data-mixed");
    all.checked = n > 0 && n === list.length;
    all.indeterminate = n > 0 && n < list.length;
  }
  document.addEventListener("change", function (e) {
    var t = e.target, group = t.closest && t.closest("fieldset"); if (!group) return;
    if (t.matches('input[data-ug="all"]')) items(group).forEach(function (i) { i.checked = t.checked; });
    sync(group);
  });
  function scan() { Array.prototype.forEach.call(document.querySelectorAll('input[data-ug="all"]'), function (a) { sync(a.closest("fieldset")); }); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scan); else scan();
  /* groups drawn later (a gallery redrawing its preview): only the added nodes are searched, never the whole page */
  new MutationObserver(function (list) {
    for (var i = 0; i < list.length; i++) for (var j = 0; j < list[i].addedNodes.length; j++) {
      var n = list[i].addedNodes[j]; if (n.nodeType !== 1) continue;
      if (n.matches('input[data-ug="all"]')) sync(n.closest("fieldset"));
      else if (n.firstElementChild) Array.prototype.forEach.call(n.querySelectorAll('input[data-ug="all"]'), function (a) { sync(a.closest("fieldset")); });
    }
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
