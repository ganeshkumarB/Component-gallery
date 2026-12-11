/* UI Gallery · tooltip.js · makes CSS tooltips meet WCAG 1.4.13 and reach screen readers. MIT, no dependencies.
   Mark each bubble with data-ug="tip"; its trigger is the first button, link or field beside it.
   - role="tooltip" bubbles are linked to the trigger with aria-describedby (generated id), unless the
     trigger's name already says the same thing or the trigger already points at the bubble.
   - Esc hides the tooltip under the pointer or around the focused element, until the pointer leaves
     or focus moves on. */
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
    function reset() { b.style.visibility = ''; b.style.opacity = ''; }
    h.addEventListener('pointerleave', reset);
    h.addEventListener('focusout', function (e) { if (!h.contains(e.relatedTarget)) reset(); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tip"]'), function (b) {
      var h = host(b);
      if (h.matches(':hover') || h.contains(document.activeElement)) { b.style.visibility = 'hidden'; b.style.opacity = '0'; }
    });
  });
  function init() { Array.prototype.forEach.call(document.querySelectorAll('[data-ug="tip"]'), wire); }
  window.UGTooltip = { wire: wire, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
