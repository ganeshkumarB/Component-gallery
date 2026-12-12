/* UI Gallery · code.js · one-time code fields. MIT, no dependencies.
   Works by event delegation on [data-ug="code"], so fields added later need no setup.
   - Typing, paste and autofill: full-width, Arabic-Indic and Persian digits become 0–9; spaces, dashes and dots
     go; a numeric field (inputmode="numeric") keeps digits only, a backup-code field letters and digits in
     capitals; the value stops at data-length. The caret stays where it was. There is no maxlength on purpose:
     it would cut a pasted "123 456" to "123 45" before this script sees it.
   - Once the code changes after an error, aria-invalid goes and the helper text (data-hint on the message) returns.
   - A wrong code is selected on focus, so typing replaces it.
   - When the code reaches data-length, the field fires a bubbling "codecomplete" event (detail.code). It never
     submits the form by itself; submit from that event only if your helper text says so.
   - Resend ([data-action="resend"]): while it has data-cooldown, its label counts down once a second (data-wait,
     with {t}); at 0, aria-disabled goes and the label becomes data-ready. Clicks while it waits are stopped.
     After your code sends a new one, set aria-disabled="true" and data-cooldown="60" again to restart it. */
(function () {
  var OTHER = /[٠-٩۰-۹]/g;  // Arabic-Indic and Persian digits; full-width ones go through NFKC
  var ends = new WeakMap();

  function isField(f) { return !!(f && f.matches && f.matches('[data-ug="code"] input[data-length]')); }
  function host(f) { return f.closest('[data-ug="code"]'); }
  function clean(f, s) {
    if (s.normalize) s = s.normalize("NFKC");
    s = s.replace(OTHER, function (ch) { var k = ch.charCodeAt(0); return String(k - (k >= 0x06F0 ? 0x06F0 : 0x0660)); });
    s = f.getAttribute("inputmode") === "numeric" ? s.replace(/\D+/g, "") : s.toUpperCase().replace(/[^A-Z0-9]+/g, "");
    var n = +f.getAttribute("data-length") || 0;
    return n ? s.slice(0, n) : s;
  }
  function msgOf(f) { return host(f).querySelector('[id="' + (f.getAttribute("aria-describedby") || "").split(/\s+/)[0] + '"]'); }
  function reset(f) {
    f.removeAttribute("aria-invalid");
    var msg = msgOf(f);
    if (msg && msg.hasAttribute("data-hint")) {
      msg.textContent = msg.getAttribute("data-hint");
      msg.removeAttribute("data-hint");
    }
  }

  document.addEventListener("input", function (e) {
    var f = e.target;
    if (!isField(f)) return;
    var v = clean(f, f.value);
    if (v !== f.value) {
      var at = clean(f, f.value.slice(0, f.selectionStart == null ? f.value.length : f.selectionStart)).length;
      f.value = v;
      try { f.setSelectionRange(at, at); } catch (x) { /* some input types don't allow a selection */ }
    }
    if (f.getAttribute("aria-invalid") === "true") reset(f);
    var n = +f.getAttribute("data-length");
    if (n && v.length === n && f.getAttribute("data-done") !== v) {
      f.setAttribute("data-done", v);
      f.dispatchEvent(new CustomEvent("codecomplete", { bubbles: true, detail: { code: v } }));
    } else if (v.length < n) f.removeAttribute("data-done");
  });

  document.addEventListener("focusin", function (e) {
    var f = e.target;
    if (isField(f) && f.getAttribute("aria-invalid") === "true" && f.value) setTimeout(function () { f.select(); }, 0);
  });

  // Resend: stop clicks while it waits, so your handler never sends a code too early
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest('[data-ug="code"] [data-action="resend"][aria-disabled="true"]');
    if (b) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);

  function fmt(t) { return Math.floor(t / 60) + ":" + (t % 60 < 10 ? "0" : "") + (t % 60); }
  function tick() {
    var now = Date.now();
    Array.prototype.forEach.call(document.querySelectorAll('[data-ug="code"] [data-action="resend"][data-cooldown]'), function (b) {
      var s = b.getAttribute("data-cooldown"), end = ends.get(b);
      // count from the clock, not the number of ticks, so a background tab doesn't slow the countdown
      if (!end || end.s !== s) end = { until: now + (+s || 0) * 1000 };
      var t = Math.ceil((end.until - now) / 1000);
      if (t > 0) {
        end.s = String(t);
        ends.set(b, end);
        b.setAttribute("data-cooldown", end.s);
        b.textContent = (b.getAttribute("data-wait") || "{t}").replace("{t}", fmt(t));
      } else {
        ends.delete(b);
        b.removeAttribute("data-cooldown");
        b.removeAttribute("aria-disabled");
        b.textContent = b.getAttribute("data-ready") || b.textContent;
      }
    });
  }
  function init() { setInterval(tick, 1000); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
