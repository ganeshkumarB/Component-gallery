/* UI Gallery · tooltip.js · makes CSS tooltips meet WCAG 1.4.13 and reach screen readers. MIT, no dependencies.
   Mark each bubble with data-ug="tip"; its trigger is the first button, link or field beside it.
   - role="tooltip" bubbles are linked to the trigger with aria-describedby (generated id), unless the
     trigger's name already says the same thing or the trigger already points at the bubble.
   - Esc hides the tooltip under the pointer or around the focused element at once, until the pointer
     leaves or focus moves on.
   - A role="dialog" bubble whose trigger has aria-expanded (a popover, a coachmark) is a click disclosure:
     the trigger toggles it, any button inside it closes it, and Esc closes it; closing returns focus to
     the trigger. */
(function () {
  var n = 0, FOCUSABLE = 'button, a[href], input, select, textarea, [tabindex]';
  function host(b) { return b.parentElement; }
  function trigger(b) {
    var all = host(b).querySelectorAll(FOCUSABLE);
    for (var i = 0; i < all.length; i++) if (!b.contains(all[i])) return all[i];
    return null;
  }
  function wire(b) {
    if (b.dataset.ugReady) return; b.dataset.ugReady = '1';
    var t = trigger(b), h = host(b);
    var refs = ((t && t.getAttribute('aria-labelledby')) || '') + ' ' + ((t && t.getAttribute('aria-describedby')) || '');
    var linked = refs.split(/\s+/).some(function (id) { var el = id && document.getElementById(id); return el && (el === b || b.contains(el)); });
    if (t && !linked && b.getAttribute('role') === 'tooltip') {
      var name = (t.getAttribute('aria-label') || t.textContent).trim(), text = b.textContent.trim();
      if (name !== text) {
        if (!b.id) b.id = 'ug-tip-' + (++n);
        var ids = (t.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
        if (ids.indexOf(b.id) < 0) ids.push(b.id);
        t.setAttribute('aria-describedby', ids.join(' '));
      }
    }
    function reset() { b.style.visibility = ''; b.style.opacity = ''; b.style.transition = ''; }
    if (t && b.getAttribute('role') === 'dialog' && t.hasAttribute('aria-expanded')) {
      b.ugClose = function () {
        t.setAttribute('aria-expanded', 'false');
        h.classList.remove(h.classList[0] + '--open');
        if (b.contains(document.activeElement) || document.activeElement === t || document.activeElement === document.body) t.focus();
      };
      t.addEventListener('click', function () {
        if (t.getAttribute('aria-expanded') === 'true') b.ugClose(); else t.setAttribute('aria-expanded', 'true');
      });
      b.addEventListener('click', function (e) { if (e.target.closest('button')) b.ugClose(); });
      return;
    }
    h.addEventListener('pointerleave', reset);
    h.addEventListener('focusout', function (e) { if (!h.contains(e.relatedTarget)) reset(); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tip"]'), function (b) {
      var h = host(b);
      if (b.ugClose) { if (h.contains(document.activeElement) || h.matches(':hover')) b.ugClose(); return; }
      if (h.matches(':hover') || h.contains(document.activeElement)) { b.style.transition = 'none'; b.style.visibility = 'hidden'; b.style.opacity = '0'; }
    });
  });
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tip"]'), wire); }
  window.UGTooltip = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
