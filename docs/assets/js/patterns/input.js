/* UI Gallery · input.js · clear button, password reveal and live character counter for text inputs. MIT, no dependencies.
   Works by event delegation, so fields added later need no setup.
   - <button data-ug="clear"> beside the field empties it, fires an input event and returns focus.
     Esc in that field clears it too, and the button hides while the field is empty.
   - <button data-ug="reveal" aria-pressed="false"> switches the field between password and text.
   - A field with data-max inside data-ug="field": the "n / max" counter (the -count element it is
     described by) updates as people type or paste. Over the limit, the field gets aria-invalid and
     the message says how far over it is; back under, the helper text returns. */
(function () {
  function field(btn) { return btn.parentElement.querySelector("input, textarea"); }
  function clearBtn(f) { return f.parentElement.querySelector('[data-ug="clear"]'); }
  function byRef(f, end) {
    var ids = (f.getAttribute("aria-describedby") || "").split(/\s+/);
    for (var i = 0; i < ids.length; i++) if (ids[i].slice(-end.length) === end) return document.getElementById(ids[i]);
    return null;
  }
  function sync(f) {
    var c = clearBtn(f); if (c) c.hidden = !f.value;
    var max = +f.dataset.max; if (!max) return;
    var n = f.value.length, count = byRef(f, "-count"), msg = byRef(f, "-msg");
    if (count) count.textContent = n + " / " + max;
    if (!msg) return;
    var text = msg.lastChild && msg.lastChild.nodeType === 3 ? msg.lastChild : msg.appendChild(document.createTextNode(""));
    if (!("hint" in msg.dataset)) msg.dataset.hint = f.getAttribute("aria-invalid") === "true" ? "" : text.nodeValue;
    if (n > max) {
      f.setAttribute("aria-invalid", "true");
      text.nodeValue = (n - max) + (n - max === 1 ? " character" : " characters") + " over the limit. Shorten it to save.";
    } else {
      f.removeAttribute("aria-invalid");
      text.nodeValue = msg.dataset.hint;
    }
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest('[data-ug="clear"], [data-ug="reveal"]'); if (!b) return;
    var f = field(b); if (!f) return;
    if (b.dataset.ug === "clear") {
      f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true })); f.focus();
    } else {
      var on = f.type === "password"; f.type = on ? "text" : "password";
      b.setAttribute("aria-pressed", String(on));
    }
  });
  document.addEventListener("input", function (e) { if (e.target.matches && e.target.matches("input, textarea")) sync(e.target); });
  document.addEventListener("keydown", function (e) {
    var f = e.target;
    if (e.key === "Escape" && f.matches && f.matches("input, textarea") && f.value && clearBtn(f)) {
      f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true }));
    }
  });
  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-ug="clear"]'), function (b) { var f = field(b); if (f) b.hidden = !f.value; });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
