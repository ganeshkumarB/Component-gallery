/* UI Gallery · form.js · form sections: unsaved changes and the error summary. MIT, no dependencies.
   Works by event delegation, so sections added later need no setup. Everything is scoped to the form an
   event comes from, so many sections can share a page.
   - A <form data-ug="form"> compares its fields with the values it loaded with. When one differs, the form
     gets data-state="dirty" and its role="status" line says the form's data-unsaved text (announced once),
     which also shows Discard. Changing the value back, or Discard (a reset button), clears both.
   - After a submit, when your code shows an error summary (data-ug="form-summary") in the next few seconds,
     focus moves to it so the problems are read first. A summary the server rendered with data-focus gets
     focus when the page loads.
   - A link in the summary puts focus in its field (the checked or first option of a group) and scrolls the
     field's label into view, instead of jumping the field to the top edge with its label cut off.
   Saving, saved and failed are yours to set: data-state="saving" (with aria-disabled on Save; no aria-busy on the form, which would silence the status line),
   "saved" or "error", and the status line's text. */
(function () {
  var lastSubmit = 0;
  function isForm(f) { return f && f.matches && f.matches('form[data-ug="form"]'); }
  function changed(el) {
    if (el.type === "radio" || el.type === "checkbox") return el.checked !== el.defaultChecked;
    if (el.tagName === "SELECT") {
      if (el.multiple) return Array.prototype.some.call(el.options, function (o) { return o.selected !== o.defaultSelected; });
      var def = 0;
      Array.prototype.forEach.call(el.options, function (o, i) { if (o.defaultSelected) def = i; });
      return el.selectedIndex !== def;
    }
    if (el.tagName === "TEXTAREA" || (el.tagName === "INPUT" && !/^(submit|reset|button|image|file|hidden)$/.test(el.type))) return el.value !== el.defaultValue;
    return false;
  }
  function status(form) { return form.querySelector('[role="status"]'); }
  function sync(form) {
    var state = form.getAttribute("data-state"), dirty = Array.prototype.some.call(form.elements, changed), s = status(form);
    if (dirty && (!state || state === "saved")) {
      form.setAttribute("data-state", "dirty");
      if (s) s.textContent = form.getAttribute("data-unsaved") || "Unsaved changes";
    } else if (!dirty && state === "dirty") {
      form.removeAttribute("data-state");
      if (s) s.textContent = "";
    }
  }
  function onEdit(e) { var f = e.target && e.target.form; if (isForm(f)) sync(f); }
  document.addEventListener("input", onEdit);
  document.addEventListener("change", onEdit);

  /* Discard: the browser restores the loaded values after the reset event; then clear the state and the
     errors that were about the discarded values */
  document.addEventListener("reset", function (e) {
    var form = e.target; if (!isForm(form)) return;
    setTimeout(function () {
      var state = form.getAttribute("data-state");
      if (state === "dirty" || state === "error") {
        form.removeAttribute("data-state");
        var s = status(form); if (s) s.textContent = "";
        Array.prototype.forEach.call(form.querySelectorAll('[aria-invalid="true"]'), function (el) {
          el.removeAttribute("aria-invalid");
          (el.getAttribute("aria-describedby") || "").split(/\s+/).forEach(function (id) {
            var msg = id && /-msg$/.test(id) && document.getElementById(id); if (msg) msg.hidden = true;
          });
        });
        Array.prototype.forEach.call(form.querySelectorAll('[data-ug="form-summary"]'), function (x) { x.hidden = true; });
      }
    }, 0);
  });

  function focusSummary(scope) {
    var s = (scope || document).querySelector('[data-ug="form-summary"]:not([hidden])');
    if (s && document.activeElement !== s) { s.focus(); return true; }
    return false;
  }
  document.addEventListener("submit", function (e) {
    var form = e.target; if (!isForm(form)) return;
    lastSubmit = Date.now();
    setTimeout(function () { if (form.isConnected) focusSummary(form); }, 0);
    watch();
  });
  /* a summary shown a moment after the submit (validated on the server, or a re-rendered form): watched for 5 seconds
     after each submit only, so the host page's other changes cost nothing */
  var watcher = null, stop = 0;
  function quit() { if (watcher) watcher.disconnect(); watcher = null; clearTimeout(stop); }
  function watch() {
    clearTimeout(stop);
    stop = setTimeout(quit, 5000);
    if (watcher) return;
    watcher = new MutationObserver(function (list) {
      for (var i = 0; i < list.length; i++) {
        var r = list[i], nodes = r.type === "attributes" ? [r.target] : r.addedNodes;
        for (var j = 0; j < nodes.length; j++) {
          var el = nodes[j]; if (el.nodeType !== 1) continue;
          var s = el.matches('[data-ug="form-summary"]') ? el : el.querySelector('[data-ug="form-summary"]');
          if (s && !s.hidden) { s.focus(); lastSubmit = 0; quit(); return; }
        }
      }
    });
    watcher.observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });
  }

  /* summary links: focus the field, show its label */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('[data-ug="form-summary"] a[href^="#"]'); if (!a) return;
    var t = document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1))); if (!t) return;
    var group = t.tagName === "FIELDSET";
    var field = group ? (t.querySelector("input:checked:not(:disabled)") || t.querySelector("input:not(:disabled), select:not(:disabled), textarea:not(:disabled)")) : t;
    if (!field) return;
    var label = group ? t.querySelector("legend") : (field.labels && field.labels[0]);
    e.preventDefault();
    (label || field).scrollIntoView({ block: "start" });
    field.focus({ preventScroll: true });
  });

  function init() { var s = document.querySelector('[data-ug="form-summary"][data-focus]:not([hidden])'); if (s) s.focus(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
