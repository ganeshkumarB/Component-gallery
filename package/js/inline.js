/* UI Gallery · inline.js · inline edit: one value edited in place on a record page or in a table cell. MIT, no dependencies.
   Mark the root with data-ug="inline". Inside it (classes start with the root's first class): a __view with the
   __value and an __edit button, a hidden __editor with the __field (input, select or textarea) and __btn--save /
   __btn--cancel, and a role="status" __status line that is in the page from the start. The root's data attributes
   hold the words, so the script needs no strings: data-empty, data-save, data-saving, data-saved, data-retry,
   data-keep, data-theirs, and data-required when the field is required. data-open="value" lets a click on the value open it.
   - Edit (or a click on the value) shows the editor, focuses the field and selects its text.
   - Enter saves (Ctrl+Enter or ⌘+Enter in a textarea; never while an input method is composing). Esc cancels: the
     saved value comes back and focus returns to Edit. Clicking elsewhere does neither; the draft stays.
   - Save fires a cancelable "inline:save" event on the root, with detail { value, force, done(), fail(message),
     invalid(message), conflict(theirs, message) }. While it runs the root has aria-busy, the field is read-only and
     the buttons are aria-disabled (focus stays). Call event.preventDefault() to save on your server, then call one of
     the detail functions. If nobody prevents it, the value is kept on the page as saved (the gallery demo).
   - done() shows the value, says Saved in the status line (announced), returns focus to Edit if it was in the editor,
     and fades Saved after 4 seconds. fail() keeps the editor and text and turns Save into Retry. invalid() marks the
     field (aria-invalid, a linked message). conflict() offers Keep mine (saves with force: true) and Use theirs.
   It listens on the document, so fields added later work without setup. */
(function () {
  var ALERT = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>';
  var CHECK = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4 4L19 7"/></svg>';
  var EDITING = /^(editing|saving|error|failed|conflict)$/;

  function root(el) { return el && el.closest ? el.closest('[data-ug="inline"]') : null; }
  function q(r, part) { return r.querySelector("." + r.classList[0] + "__" + part); }
  function field(r) { return q(r, "field"); }
  function state(r) { return r.getAttribute("data-state") || ""; }
  function setState(r, s) { if (s) r.setAttribute("data-state", s); else r.removeAttribute("data-state"); }
  function busy(r) { return r.getAttribute("aria-busy") === "true"; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function text(f) { return f.tagName === "SELECT" ? (f.selectedIndex > -1 && f.value ? f.options[f.selectedIndex].text : "") : f.value; }
  function buttons(r) { var e = q(r, "editor"); return e ? Array.prototype.slice.call(e.querySelectorAll("button")) : []; }

  function say(r, html) {  /* clear first, so the same words twice are announced twice */
    var s = q(r, "status"); if (!s) return;
    clearTimeout(r.ugFade); s.removeAttribute("data-fade"); s.textContent = "";
    if (html) setTimeout(function () { s.innerHTML = html; }, 60);
  }
  function describe(f, id, on, first) {
    var ids = (f.getAttribute("aria-describedby") || "").split(/\s+/).filter(function (x) { return x && x !== id; });
    if (on && first) ids.unshift(id); else if (on) ids.push(id);
    if (ids.length) f.setAttribute("aria-describedby", ids.join(" ")); else f.removeAttribute("aria-describedby");
  }
  function message(r, words) {
    var f = field(r), id = f.id + "-msg", p = q(r, "msg");
    if (!words) { if (p) p.remove(); describe(f, id, false); f.removeAttribute("aria-invalid"); return; }
    if (!p) { p = document.createElement("p"); p.className = r.classList[0] + "__msg"; p.id = id; q(r, "editor").insertBefore(p, q(r, "hint")); }
    p.innerHTML = ALERT + esc(words);
    describe(f, id, true, true);
  }
  /* the Save button's words for each state: Save, Retry or Keep mine (icon buttons keep their icon for Save) */
  /* remember the Save button as drawn, before any state changes it; a page drawn mid-failure or mid-conflict
     starts from data-save */
  function remember(r) {
    var b = q(r, "btn--save"); if (!b || b.ugFirst !== undefined) return;
    var plain = /^(failed|conflict)$/.test(state(r));
    b.ugFirst = plain ? esc(r.dataset.save || "Save") : b.innerHTML;
    b.ugLabel = plain ? null : b.getAttribute("aria-label");
  }
  function saveAs(r, words) {
    var b = q(r, "btn--save"); if (!b) return;
    var icon = r.classList[0] + "__btn--icon";
    if (words) { b.textContent = words; b.removeAttribute("aria-label"); b.removeAttribute("title"); b.classList.remove(icon); }
    else if (b.ugFirst !== undefined) {
      b.innerHTML = b.ugFirst;
      if (b.ugLabel) { b.setAttribute("aria-label", b.ugLabel); b.setAttribute("title", b.ugLabel); b.classList.add(icon); }
    }
  }
  function theirsButton(r, value) {
    var t = q(r, "btn--theirs"), cancel = q(r, "btn--cancel");
    if (value === null) { if (t) t.remove(); if (cancel) cancel.hidden = false; return; }
    if (!t) {
      t = document.createElement("button"); t.type = "button";
      t.className = r.classList[0] + "__btn " + r.classList[0] + "__btn--theirs";
      q(r, "btn--save").insertAdjacentElement("afterend", t);
    }
    t.textContent = r.dataset.theirs || "Use theirs"; t.dataset.value = value;
    if (cancel) cancel.hidden = true;
  }

  function setBusy(r, on) {
    var f = field(r);
    if (on) r.setAttribute("aria-busy", "true"); else r.removeAttribute("aria-busy");
    if (f.tagName !== "SELECT") f.readOnly = on;
    buttons(r).forEach(function (b) { if (on) b.setAttribute("aria-disabled", "true"); else b.removeAttribute("aria-disabled"); });
  }

  function open(r) {
    if (EDITING.test(state(r))) return;
    var f = field(r);
    r.ugWas = f.value;
    setState(r, "editing"); say(r, "");
    q(r, "view").hidden = true; q(r, "editor").hidden = false;
    f.focus();
    if (f.tagName === "INPUT" && f.select) f.select();
    else if (f.tagName === "TEXTAREA") f.setSelectionRange(f.value.length, f.value.length);
  }
  function close(r) {
    var inside = r.contains(document.activeElement) || document.activeElement === document.body || !document.activeElement;
    q(r, "editor").hidden = true; q(r, "view").hidden = false;
    if (inside) q(r, "edit").focus();
  }
  /* what the field held when the editor opened; for a page drawn mid-edit, the value on show */
  function was(r) {
    if (r.ugWas !== undefined) return r.ugWas;
    var v = q(r, "value");
    if (!v || v.classList.contains(r.classList[0] + "__value--empty")) return "";
    var f = field(r);
    if (f.tagName === "SELECT") {
      var o = Array.prototype.filter.call(f.options, function (x) { return x.text === v.textContent; })[0];
      return o ? o.value : "";
    }
    return v.textContent;
  }
  /* the key hint describes the field, except in a conflict, where Enter keeps mine and Esc uses theirs */
  function hint(r, on) { var h = q(r, "hint"); if (h) describe(field(r), h.id, on); }
  function reset(r) { message(r, ""); saveAs(r, ""); theirsButton(r, null); hint(r, true); }

  function show(r, value) {  /* put a value into the view and the field */
    var f = field(r), v = q(r, "value"), empty = r.classList[0] + "__value--empty";
    f.value = value;
    if (f.tagName !== "SELECT") f.defaultValue = value;
    var t = text(f);
    v.textContent = t || r.dataset.empty || "";
    v.classList.toggle(empty, !t);
    r.ugWas = value;
  }
  function cancel(r) {
    if (busy(r)) return;
    var f = field(r); f.value = was(r);
    reset(r); setState(r, ""); say(r, ""); close(r);
  }
  function useTheirs(r, value) {
    if (busy(r)) return;
    reset(r); show(r, value); setState(r, ""); say(r, ""); close(r);
  }
  function done(r, value) {
    setBusy(r, false); reset(r); show(r, value);
    setState(r, "saved"); close(r);
    say(r, CHECK + esc(r.dataset.saved || "Saved"));
    r.ugFade = setTimeout(function () {
      if (state(r) !== "saved") return;
      var s = q(r, "status"); s.setAttribute("data-fade", "");
      var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
      r.ugFade = setTimeout(function () { s.textContent = ""; s.removeAttribute("data-fade"); setState(r, ""); }, reduce ? 0 : 600);
    }, 4000);
  }
  function fail(r, words) {
    setBusy(r, false); setState(r, "failed");
    message(r, words); field(r).removeAttribute("aria-invalid"); saveAs(r, r.dataset.retry || "Retry"); say(r, esc(words));
  }
  function invalid(r, words) {
    setBusy(r, false); setState(r, "error"); saveAs(r, ""); theirsButton(r, null);
    message(r, words); field(r).setAttribute("aria-invalid", "true"); say(r, esc(words)); field(r).focus();
  }
  function conflict(r, theirs, words) {
    setBusy(r, false); setState(r, "conflict");
    message(r, words); field(r).removeAttribute("aria-invalid"); saveAs(r, r.dataset.keep || "Keep mine"); theirsButton(r, theirs); hint(r, false); say(r, esc(words));
  }
  function save(r) {
    if (busy(r)) return;
    var f = field(r), value = f.value, force = state(r) === "conflict";
    if (f.required && !value.trim()) return invalid(r, r.dataset.required || "Enter a value.");
    setBusy(r, true); setState(r, "saving");
    say(r, '<span class="' + r.classList[0] + '__spin" aria-hidden="true"></span>' + esc(r.dataset.saving || "Saving…"));
    var settled = false;
    function once(fn) { return function () { if (settled) return; settled = true; fn.apply(null, arguments); }; }
    var detail = {
      value: value, force: force,
      done: once(function (v) { done(r, v === undefined ? value : v); }),
      fail: once(function (w) { fail(r, w || ""); }),
      invalid: once(function (w) { invalid(r, w || ""); }),
      conflict: once(function (theirs, w) { conflict(r, theirs, w || ""); })
    };
    var go = r.dispatchEvent(new CustomEvent("inline:save", { bubbles: true, cancelable: true, detail: detail }));
    if (go) detail.done();  /* nobody saves it elsewhere: keep it on the page */
  }

  document.addEventListener("click", function (e) {
    var r = root(e.target); if (!r) return;
    var b = e.target.closest("button"), c = r.classList[0];
    remember(r);
    if (b && r.contains(b)) {
      if (b.getAttribute("aria-disabled") === "true") { e.preventDefault(); return; }
      if (b.classList.contains(c + "__edit")) open(r);
      else if (b.classList.contains(c + "__btn--save")) save(r);
      else if (b.classList.contains(c + "__btn--cancel")) cancel(r);
      else if (b.classList.contains(c + "__btn--theirs")) useTheirs(r, b.dataset.value || "");
      return;
    }
    /* a click on the value opens it, unless people are selecting its text to copy */
    if (r.dataset.open === "value" && e.target.closest("." + c + "__value")) {
      var sel = window.getSelection && getSelection();
      if (!sel || sel.isCollapsed) open(r);
    }
  });

  document.addEventListener("keydown", function (e) {
    var r = root(e.target); if (!r || !EDITING.test(state(r))) return;
    var editor = q(r, "editor"); if (!editor || !editor.contains(e.target)) return;
    remember(r);
    if (e.key === "Escape") {
      if (busy(r)) return;
      e.preventDefault();
      var t = q(r, "btn--theirs");
      if (state(r) === "conflict" && t) useTheirs(r, t.dataset.value || ""); else cancel(r);
      return;
    }
    if (e.key !== "Enter" || e.isComposing || e.keyCode === 229) return;
    var f = field(r); if (e.target !== f) return;
    if (f.tagName === "TEXTAREA" && !(e.ctrlKey || e.metaKey)) return;  /* Enter alone adds a line */
    e.preventDefault();
    save(r);
  });
})();
