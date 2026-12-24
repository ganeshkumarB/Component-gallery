/* UI Gallery · consent.js · cookie consent for data-ug="consent". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __fold (a <details>) with its __toggle
   (the <summary>), __prefs (a <dialog> holding the switches), __cancel, __status (a role="status" with the sentences
   in data-reject, data-accept and data-custom, where {list} becomes the names of what is on) and __reopen. Any
   part may be left out. A choice is a submit button with name="consent" and value="reject", "accept" or "custom"
   (any other value works too, with its sentence in data-<value>); a category is a checkbox with a name and a value.
   - This file sets no cookie and stores nothing. It tells you what was chosen: every choice fires "ug:consent" on
     the root (it bubbles; detail.choice is the button's value, detail.categories has true or false for each
     checkbox value, for example { preferences: false, analytics: true, marketing: false }). Saving the choice,
     loading or removing scripts and showing the banner again on the next visit are your site's job.
   - The markup works without this file: the buttons post their form, and the preferences open in place inside the
     native <details>. The script stops the post, so nothing reloads.
   - Reject all switches every category off, Accept all switches every one on, Save choices keeps the switches as
     they are. Nothing is ever switched on by the script unless Accept all was pressed.
   - After a choice the root gets data-state="saved", the sentence is said once in __status ("Saved: only necessary
     cookies"), __reopen is shown and takes focus. __reopen opens the preferences again with the switches as saved.
   - The preferences open as a modal dialog (showModal): the browser keeps focus inside and Esc closes them. Closing
     without saving (Esc, __cancel, a press on the backdrop, or any element with data-consent-close) puts the
     switches back as they were and returns focus to what opened the dialog. __cancel ships with hidden and is shown
     only while the dialog is modal.
   - data-consent-prefs="inline" on the root keeps the preferences in place: the <details> opens and closes natively
     and __reopen brings the whole banner back.
   - Any element with data-consent-open inside the root opens the preferences too (a "Cookie settings" link in a
     footer). A link keeps its href for when the script is missing.
   - A dialog outside a <details> that ships with the open attribute is shown in place and goes back in place when
     closed; one that ships with hidden gets it back when closed.
   - The script never opens anything by itself, never moves focus when the page loads, and treats nothing but a
     press on one of the choice buttons as an answer. */
(function () {
  "use strict";
  var SEL = '[data-ug="consent"]';
  var lastPress = null;

  function text(el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; }
  function langOf(el) { var h = el.closest("[lang]"); return (h && h.getAttribute("lang")) || undefined; }
  function isModal(d) { try { return d.matches(":modal"); } catch (e) { return false; } }
  function boxes(st) { return Array.prototype.slice.call(st.root.querySelectorAll('input[type="checkbox"][name]')); }
  function dialogMode(st) { return !!st.prefs && !st.inline && typeof st.prefs.showModal === "function"; }

  function wire(root) {
    if (root._ugConsent) return root._ugConsent;
    var c = (root.classList[0] || "").split("__")[0];
    var q = function (name) { return root.querySelector("." + c + "__" + name); };
    var d = q("prefs");
    var st = root._ugConsent = {
      root: root, c: c, fold: q("fold"), toggle: q("toggle"), prefs: d && d.tagName === "DIALOG" ? d : null, cancel: q("cancel"),
      status: q("status"), reopen: q("reopen"), inline: root.getAttribute("data-consent-prefs") === "inline",
      opener: null, kept: null, timer: 0
    };
    if (st.prefs) {
      st.inPlace = !st.fold && st.prefs.hasAttribute("open");
      st.shipHidden = st.prefs.hidden;
      /* Esc: the fold shuts in the same task as the dialog, so it never shows open and empty. If something else
         stopped the dialog closing, the fold opens again: a modal dialog must stay drawn. */
      st.prefs.addEventListener("cancel", function () {
        if (!st.fold || !isModal(st.prefs)) return;
        st.fold.open = false;
        setTimeout(function () { if (isModal(st.prefs)) st.fold.open = true; }, 0);
      });
      st.prefs.addEventListener("close", function () {
        shut(st, false);
        var to = st.reopen && !st.reopen.hidden ? st.reopen : st.opener;
        if (to && to.isConnected) to.focus();
      });
    }
    return st;
  }

  function say(st, words) {
    if (!st.status) return;
    clearTimeout(st.timer);
    st.status.textContent = "";
    if (words) st.timer = setTimeout(function () { st.status.textContent = words; }, 40);
  }

  /* "Necessary and Analytics": the always-on row first, then what is switched on, joined in the region's language */
  function listed(st, on) {
    var names = [];
    var fixed = st.root.querySelector("." + st.c + "__row--fixed ." + st.c + "__name");
    if (fixed) names.push(text(fixed));
    on.forEach(function (b) {
      var label = b.closest("label");
      names.push(text(label && label.querySelector("." + st.c + "__name")) || text(label) || b.value);
    });
    try { return new Intl.ListFormat(langOf(st.root), { style: "long", type: "conjunction" }).format(names); }
    catch (e) { return names.join(", "); }
  }

  function sentence(st, choice, all) {
    if (!st.status) return "";
    var on = all.filter(function (b) { return b.checked; });
    var kind = choice;
    if (all.length && !on.length) kind = "reject";              /* saved with everything off is "only necessary" */
    else if (all.length && on.length === all.length) kind = "accept";
    var words = st.status.getAttribute("data-" + kind) || st.status.getAttribute("data-" + choice) || "";
    return words.split("{list}").join(listed(st, on));
  }

  /* Close the preferences. keep: the switches stay as they are (a choice was made); otherwise they go back. */
  function shut(st, keep) {
    var d = st.prefs;
    if (!keep && st.kept) boxes(st).forEach(function (b, i) { if (i < st.kept.length) b.checked = st.kept[i]; });
    st.kept = null;
    if (st.cancel) st.cancel.hidden = true;
    if (st.fold) st.fold.open = false;
    if (!d || !dialogMode(st)) return;
    if (isModal(d)) d.close();
    if (st.inPlace && !d.open) d.setAttribute("open", "");
    if (st.shipHidden) d.hidden = true;
  }

  function open(st, opener) {
    var d = st.prefs;
    if (isModal(d)) return;
    st.opener = opener || st.toggle;
    st.kept = boxes(st).map(function (b) { return b.checked; });
    if (st.fold) st.fold.open = true;                           /* a closed <details> doesn't draw what is inside it */
    d.hidden = false;
    if (d.open && !isModal(d)) d.removeAttribute("open");
    if (!d.open) { try { d.showModal(); } catch (e) { d.setAttribute("open", ""); } }
    if (st.cancel) st.cancel.hidden = !isModal(d);
    /* showModal picks its own first stop, but not reliably when the <details> around it opened in the same task */
    var first = isModal(d) && d.querySelector('input:not([disabled]), button:not([disabled]):not([hidden]), a[href]');
    if (first && !d.contains(document.activeElement)) first.focus();
  }

  function decide(st, choice) {
    var all = boxes(st);
    if (choice === "accept") all.forEach(function (b) { b.checked = true; });
    else if (choice === "reject") all.forEach(function (b) { b.checked = false; });
    var categories = {};
    all.forEach(function (b) { categories[b.value] = b.checked; });
    shut(st, true);
    st.root.setAttribute("data-state", "saved");
    if (st.reopen) st.reopen.hidden = false;
    say(st, sentence(st, choice, all));
    st.root.dispatchEvent(new CustomEvent("ug:consent", { bubbles: true, detail: { choice: choice, categories: categories } }));
    var to = st.reopen || st.opener;
    if (to && to.isConnected) to.focus();
  }

  function reopen(st) {
    if (dialogMode(st)) { open(st, st.reopen); return; }
    st.root.removeAttribute("data-state");                      /* in place: the banner comes back, as it was saved */
    st.reopen.hidden = true;
    say(st, "");
    if (st.fold && st.toggle) { st.fold.open = true; st.toggle.focus(); return; }
    var first = st.root.querySelector('button[name="consent"]');
    if (first) first.focus();
  }

  document.addEventListener("click", function (e) {
    var t = e.target, root = t.closest && t.closest(SEL);
    if (!root) return;
    var st = wire(root);
    var press = t.closest('button[name="consent"]');
    if (press) { lastPress = press; return; }                   /* the submit event does the rest */
    if (st.toggle && st.toggle.contains(t)) {
      if (!dialogMode(st)) return;                              /* in place: the <details> opens and closes natively */
      e.preventDefault();
      if (st.fold.open && !isModal(st.prefs)) { shut(st, false); return; }
      open(st, st.toggle);
      return;
    }
    var opener = t.closest("[data-consent-open]");
    if (opener) {
      if (dialogMode(st)) { e.preventDefault(); open(st, opener); }
      else if (st.fold && st.toggle) { e.preventDefault(); st.fold.open = true; st.toggle.focus(); }
      return;
    }
    if ((st.cancel && st.cancel.contains(t)) || t.closest("[data-consent-close]")) {
      var back = st.opener || st.toggle;
      shut(st, false);
      if (back && back.isConnected) back.focus();
      return;
    }
    if (st.reopen && st.reopen.contains(t)) { reopen(st); return; }
    if (st.prefs && t === st.prefs && isModal(st.prefs)) {      /* a press on the backdrop closes without saving */
      var r = st.prefs.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) shut(st, false);
    }
  });

  document.addEventListener("submit", function (e) {
    var form = e.target, root = form.closest && form.closest(SEL);
    if (!root) return;
    var by = e.submitter || (lastPress && form.contains(lastPress) ? lastPress : form.querySelector('button[name="consent"]'));
    lastPress = null;
    if (!by || by.name !== "consent" || !by.value) return;
    e.preventDefault();
    decide(wire(root), by.value);
  });

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); });
  else init();
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGConsent = { wire: wire, init: init };
})();
