/* UI Gallery · composer.js · message composers. MIT, no dependencies. Optional: without it a composer is a plain
   <form> (Enter adds a line, Send sends, required stops an empty send). Works by event delegation on any
   form[data-ug="composer"], so composers added later need no setup. No page-wide shortcuts.
   - Enter sends (form.requestSubmit) unless Shift is held, an input method is composing (e.isComposing), the text is
     blank, the field drives an open @ list (aria-activedescendant) or the screen is touch-only (Enter adds a line).
   - Send carries aria-disabled while the text is blank or spaces, over the limit, read-only (sending) or a file is
     uploading (a role="progressbar" in the form); a submit then is stopped before your handler sees it.
   - With data-max on the field: the counter (data-count / data-left / data-over) and the error line follow the text,
     aria-invalid is set past the limit, and the role="status" line speaks only in the last 20 characters and past it.
   - Where CSS field-sizing isn't supported, the field grows with its text up to its max-height, then scrolls.
   - When your submit handler sends with fetch (preventDefault), the field is emptied and keeps focus.
   - ← → Home End move between the buttons of a role="toolbar" inside the composer. */
(function () {
  var NEAR = 20, fits = !!(window.CSS && CSS.supports && CSS.supports("field-sizing", "content"));
  function formOf(el) { return el && el.closest ? el.closest('form[data-ug="composer"]') : null; }
  function part(f, name) {   // the element whose class ends in __name (not __name--mod or __nameX)
    var re = new RegExp("__" + name + "(\\s|$)"), all = f.querySelectorAll('[class*="__' + name + '"]');
    for (var i = 0; i < all.length; i++) if (re.test(all[i].getAttribute("class"))) return all[i];
    return null;
  }
  function fill(s, n) { return String(s || "").split("{n}").join(String(n)); }
  function grow(t) {
    if (fits || !t) return;
    t.style.height = "auto";
    t.style.height = t.scrollHeight + t.offsetHeight - t.clientHeight + "px";   // CSS max-height caps it, then it scrolls
  }
  function sync(f) {
    var t = f.querySelector("textarea"), send = f.querySelector('button[type="submit"]'), status = f.querySelector('[role="status"]');
    if (!t) return;
    var max = +t.getAttribute("data-max") || 0, n = Array.from(t.value).length, over = max > 0 && n > max;
    var count = part(f, "count"), err = part(f, "note--error"), say = "";
    if (max) {
      if (over) t.setAttribute("aria-invalid", "true"); else t.removeAttribute("aria-invalid");
      if (count) {
        count.textContent = (count.getAttribute("data-count") || "{n} / {max}").split("{n}").join(n).split("{max}").join(max);
        count.classList.toggle(count.classList[0] + "--over", over);
        say = over ? fill(count.getAttribute("data-over"), n - max) : max - n <= NEAR ? fill(count.getAttribute("data-left"), max - n) : "";
      }
      if (err) { var span = err.querySelector("span"); if (span) span.textContent = over && count ? fill(count.getAttribute("data-over"), n - max) : ""; err.hidden = !over; }
    }
    if (status && status.textContent !== say) status.textContent = say;
    if (send && !send.disabled) {
      if (!t.value.trim() || over || t.readOnly || f.querySelector('[role="progressbar"]')) send.setAttribute("aria-disabled", "true");
      else send.removeAttribute("aria-disabled");
    }
  }
  function touchOnly() { return !!(window.matchMedia && matchMedia("(pointer: coarse)").matches && !matchMedia("(any-pointer: fine)").matches); }

  document.addEventListener("input", function (e) {
    var f = formOf(e.target);
    if (f && e.target.localName === "textarea") { grow(e.target); sync(f); }
  });
  document.addEventListener("focusin", function (e) { var f = formOf(e.target); if (f) { grow(f.querySelector("textarea")); sync(f); } });
  document.addEventListener("keydown", function (e) {
    var t = e.target, f = formOf(t);
    if (!f) return;
    var bar = t.closest('[role="toolbar"]');
    if (bar && /^(ArrowLeft|ArrowRight|Home|End)$/.test(e.key)) {
      var btns = Array.prototype.filter.call(bar.querySelectorAll("button"), function (b) { return !b.disabled; }), i = btns.indexOf(t);
      var rtl = getComputedStyle(bar).direction === "rtl", step = (e.key === "ArrowRight") !== rtl ? 1 : -1;
      var next = e.key === "Home" ? btns[0] : e.key === "End" ? btns[btns.length - 1] : btns[(i + step + btns.length) % btns.length];
      if (next) { e.preventDefault(); next.focus(); }
      return;
    }
    if (t.localName !== "textarea" || e.key !== "Enter" || e.shiftKey || e.isComposing || e.keyCode === 229) return;
    if (t.getAttribute("aria-activedescendant") || touchOnly()) return;
    e.preventDefault();
    var send = f.querySelector('button[type="submit"]');
    sync(f);
    if (!t.value.trim() || t.readOnly || !send || send.disabled || send.getAttribute("aria-disabled") === "true") return;
    if (f.requestSubmit) f.requestSubmit(send); else send.click();
  });
  document.addEventListener("submit", function (e) {   // capture: a blank, over-limit or busy send never reaches your handler
    var f = e.target;
    if (!(f.matches && f.matches('form[data-ug="composer"]'))) return;
    sync(f);
    var t = f.querySelector("textarea"), send = f.querySelector('button[type="submit"]');
    if (t && (!t.value.trim() || (send && send.getAttribute("aria-disabled") === "true"))) { e.preventDefault(); e.stopImmediatePropagation(); t.focus(); }
  }, true);
  document.addEventListener("submit", function (e) {   // bubble: your handler sent it without leaving the page
    var f = e.target, t = f.matches && f.matches('form[data-ug="composer"]') && e.defaultPrevented && f.querySelector("textarea");
    if (!t) return;
    t.value = ""; grow(t); sync(f); t.focus();
  });
})();
