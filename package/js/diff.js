/* Kalai Kit · diff.js · fold and open the long runs of unchanged lines in a version compare. MIT, no dependencies.
   Mark the compare with data-ug="diff". Parts are found by their class suffix under the root's block class
   (diff-classic__run → __run): each __run is a <tbody> of unchanged lines, a row (__row) per line.

   The markup works alone: every line is shown. For each run this script adds, as the run's first row,
     <tr __more role="row"> <td __gap role="cell" colspan> <button type="button" __fold aria-expanded> arrow and <span __n>12 unchanged lines</span>
   A run that already has that row (a copy of a compare this script set up, or one rendered by your app) is taken as it is.
   - A click, Enter or Space hides the run's lines (hidden) or shows them again. Focus stays on the button.
   - The button says how many lines the run holds. The words come from the root: data-one, data-other and, where a
     language has them, data-zero, data-two, data-few and data-many, with {n} for the number. The form is chosen by the
     nearest lang attribute.
   - A run with data-folded starts folded, unless it holds the selected line (aria-current).
   - Each change fires a bubbling "ug:toggle" on the button, detail { open, trigger, run, count }. Remember which runs
     are folded from there if you want to: nothing is stored and nothing is sent.

   Compares added to the page later are found by themselves. UGDiff.wire(root) sets one up by hand and
   UGDiff.toggle(run, open) folds or opens one run without firing the event. */
(function () {
  "use strict";
  var SEL = '[data-ug="diff"]';
  var CHEV = '<svg class="{c}" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__run")) return k;
    }
    return "";
  }

  function words(root, n) {
    var holder = root.closest("[lang]"), form = n === 1 ? "one" : "other";
    try { form = new Intl.PluralRules((holder && holder.getAttribute("lang")) || undefined).select(n); } catch (e) { /* an unknown language: one or other */ }
    return (root.getAttribute("data-" + form) || root.getAttribute("data-other") || "{n}").split("{n}").join(n);
  }

  function set(run, open) {
    var S = run.__ugDiff;
    if (!S) return;
    each(run.children, function (row) { if (row !== S.more) row.hidden = !open; });
    S.button.setAttribute("aria-expanded", String(open));
  }

  function wire(root) {
    var c = blockOf(root);
    if (!c) return;
    each(root.querySelectorAll("." + c + "__run"), function (run) {
      if (run.__ugDiff) return;
      var lines = run.querySelectorAll("." + c + "__row");
      if (!lines.length) return;
      var more = run.querySelector("." + c + "__more"), button = more && more.querySelector("button"), made = !!button;
      if (!made) {
        var span = 0;
        each(lines[0].children, function (cell) { span += cell.colSpan || 1; });
        more = document.createElement("tr");
        more.className = c + "__more";
        more.setAttribute("role", "row");
        more.innerHTML = '<td class="' + c + '__gap" role="cell" colspan="' + span + '"><button type="button" class="' + c + '__fold">' +
          CHEV.replace("{c}", c + "__chev") + '<span class="' + c + '__n"></span></button></td>';
        button = more.querySelector("button");
        run.insertBefore(more, run.firstChild);
      }
      var count = lines.length, label = button.querySelector("." + c + "__n");
      if (label) label.textContent = words(root, count);
      run.__ugDiff = { root: root, more: more, button: button };
      set(run, made && button.hasAttribute("aria-expanded") ? button.getAttribute("aria-expanded") === "true"
        : !run.hasAttribute("data-folded") || !!run.querySelector('[aria-current]:not([aria-current="false"])'));
      button.addEventListener("click", function () {
        var open = button.getAttribute("aria-expanded") !== "true";
        set(run, open);
        button.dispatchEvent(new CustomEvent("ug:toggle", { bubbles: true, detail: { open: open, trigger: button, run: run, count: count } }));
      });
    });
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* compares drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGDiff = { wire: wire, toggle: set };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
