/* UI Gallery · comments.js · comment threads. MIT, no dependencies.
   Works by event delegation on [data-ug="comments"], so threads drawn or added later need no setup.
   - More actions is a disclosure: the ⋯ button (aria-expanded, aria-controls) shows and hides the list after it.
     Opening one closes any other; Esc closes it and returns focus to the button; Tab out of it or a click outside
     closes it. Choosing an item closes the list, returns focus to the button and fires a bubbling "commentaction"
     event on the comment's <article> (detail.action: "edit", "copy" or "delete"; detail.id: the article's id).
     Your code does the rest: copy the permalink, swap the text for an editor, ask before deleting.
   - Character count: a textarea with data-max updates the counter in its aria-describedby (the element with
     data-count and data-over, templates with {n} and {max}), numbers grouped for the section's language. Past the
     limit the field gets aria-invalid and a validity message (the over text), so the form won't submit; crossing
     the limit, either way, is written once into the section's role="status" line, which screen readers announce.
   - Ctrl+Enter or ⌘+Enter in the field submits its form with requestSubmit(), so the browser's required check and
     your submit handler run as they do for the Comment button.
   - Cancel is a reset button that never throws a draft away in one press: with text in the field, the first press
     turns it into "Discard draft" (its data-discard text) and says so in the role="status" line; a second press
     clears the field, and typing or moving focus away first keeps the draft and restores the label. The count,
     aria-invalid and the validity message follow the cleared field. */
(function () {
  var ROOT = '[data-ug="comments"]';
  var TOGGLE = ROOT + " [aria-expanded][aria-controls]";

  function rootOf(el) { return el && el.closest ? el.closest(ROOT) : null; }
  function inside(root, id) { return id && root ? root.querySelector('[id="' + id + '"]') : null; }

  /* ---- More actions */
  function listOf(btn) { return inside(rootOf(btn), btn.getAttribute("aria-controls")); }
  function setOpen(btn, open) {
    var list = listOf(btn);
    if (!list) return;
    list.hidden = !open;
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  }
  function openOnes() { return Array.prototype.slice.call(document.querySelectorAll(TOGGLE + '[aria-expanded="true"]')); }
  function closeAll(except) { openOnes().forEach(function (b) { if (b !== except) setOpen(b, false); }); }
  function within(b, el) { var l = listOf(b); return b === el || b.contains(el) || !!(l && l.contains(el)); }

  document.addEventListener("click", function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var btn = t.closest(TOGGLE);
    if (btn) {
      var open = btn.getAttribute("aria-expanded") !== "true";
      closeAll(btn);
      setOpen(btn, open);
      return;
    }
    var item = t.closest(ROOT + " [data-action]");
    if (item) {
      var owner = openOnes().filter(function (b) { return within(b, item); })[0];
      var article = item.closest("article");
      if (owner) { setOpen(owner, false); owner.focus(); }
      if (article) article.dispatchEvent(new CustomEvent("commentaction", { bubbles: true, detail: { action: item.getAttribute("data-action"), id: article.id } }));
      return;
    }
    openOnes().forEach(function (b) { if (!within(b, t)) setOpen(b, false); });
  });

  document.addEventListener("focusin", function (e) {
    var t = e.target;
    openOnes().forEach(function (b) { if (!within(b, t)) setOpen(b, false); });
    if (t && t.matches && t.matches(ROOT + " textarea[data-max]")) count(t, true);
  });

  /* ---- Character count */
  function fmt(el, n) {
    var host = el.closest("[lang]");
    var lang = (host && host.getAttribute("lang")) || document.documentElement.getAttribute("lang") || "en";
    try { return new Intl.NumberFormat(lang + "-u-nu-latn").format(n); } catch (x) { return String(n); }
  }
  function count(f, quiet) {
    var root = rootOf(f), max = +f.getAttribute("data-max");
    if (!root || !max) return;
    var counter = null;
    (f.getAttribute("aria-describedby") || "").split(/\s+/).some(function (id) {
      var el = inside(root, id);
      if (el && el.hasAttribute("data-count")) { counter = el; return true; }
      return false;
    });
    var n = Array.from(f.value).length, over = n > max, text = "";
    if (counter) {
      var tpl = counter.getAttribute(over ? "data-over" : "data-count") || "";
      text = tpl.split("{n}").join(fmt(f, over ? n - max : n)).split("{max}").join(fmt(f, max));
      var out = counter.querySelector("span") || counter;
      out.textContent = text;
      counter.classList.toggle(counter.classList[0] + "--over", over);
    }
    var was = f.getAttribute("aria-invalid") === "true";
    if (over) f.setAttribute("aria-invalid", "true");
    else f.removeAttribute("aria-invalid");
    f.setCustomValidity(over ? text || "Too long" : "");
    if (!quiet && over !== was) {
      var status = root.querySelector('[role="status"]');
      if (status) status.textContent = over ? text : "";
    }
  }

  document.addEventListener("input", function (e) {
    var f = e.target;
    if (f && f.matches && f.matches(ROOT + " textarea[data-max]")) count(f, false);
  });

  function disarm(form) {
    var b = form && form.querySelector('[type="reset"][data-armed]'); if (!b) return;
    b.textContent = b.getAttribute("data-label"); b.removeAttribute("data-armed"); b.removeAttribute("data-label");
  }
  document.addEventListener("input", function (e) { if (rootOf(e.target) && e.target.form) disarm(e.target.form); });
  document.addEventListener("focusout", function (e) {
    var b = e.target; if (b && b.matches && b.matches(ROOT + ' [type="reset"][data-armed]')) disarm(b.form);
  });
  document.addEventListener("reset", function (e) {
    var form = e.target;
    var root = rootOf(form); if (!root) return;
    var b = form.querySelector('[type="reset"]');
    var draft = Array.prototype.some.call(form.querySelectorAll("textarea, input[type=text]"), function (f) { return f.value.trim() !== ""; });
    if (b && draft && !b.hasAttribute("data-armed")) {
      e.preventDefault();
      var text = b.getAttribute("data-discard") || "Discard draft";
      b.setAttribute("data-label", b.textContent); b.setAttribute("data-armed", ""); b.textContent = text;
      var status = root.querySelector('[role="status"]'); if (status) status.textContent = text + "?";
      return;
    }
    if (b) { b.removeAttribute("data-armed"); if (b.hasAttribute("data-label")) { b.textContent = b.getAttribute("data-label"); b.removeAttribute("data-label"); } }
    setTimeout(function () {  // the browser clears the fields after the reset event
      Array.prototype.forEach.call(form.querySelectorAll("textarea[data-max]"), function (f) { count(f, false); });
    }, 0);
  });

  /* ---- Keys: Ctrl/⌘+Enter sends, Esc closes More actions */
  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && t && t.matches && t.matches(ROOT + " textarea") && t.form) {
      e.preventDefault();
      if (t.form.requestSubmit) t.form.requestSubmit();
      else { var send = t.form.querySelector('[type="submit"]'); if (send) send.click(); }
      return;
    }
    if (e.key === "Escape") {
      var open = openOnes().filter(function (b) { return within(b, t); })[0];
      if (open) {
        e.preventDefault();
        setOpen(open, false);
        open.focus();
      }
    }
  });

  /* fields drawn with a draft (a restored or over-long one) get their validity at load */
  function init() {
    Array.prototype.forEach.call(document.querySelectorAll(ROOT + " textarea[data-max]"), function (f) { count(f, true); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
