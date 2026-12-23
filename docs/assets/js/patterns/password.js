/* UI Gallery · password.js · rule-based password feedback for data-ug="password". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __field (the new-password input, always
   there), __toggle (a button with a __verb span, data-show and data-hide), __strength (gets data-level) with __seg
   segments, __word and __count inside a __level (data-text "{n} of {total} rules met"), __rules (a list with
   data-met-text, data-unmet-text and data-sep) holding the rules, __err (the field's error, with a span), __caps
   and __space (hidden notices), __confirm with __match (data-match, data-mismatch) and __live (a role="status" with
   data-text and data-need). Any of them but the field may be left out, and the root can be a <form>.
   - On load the root gets data-ug-ready: the look's CSS then shows the meter, the marks and the Show button.
     Without this file the field, its hint and the rules as help text are the whole component.
   - Rules are elements with data-rule inside __rules: "length" (data-min, counted in characters, spaces included),
     "mix" (a letter and a number, in any script), "common" (not in the short COMMON list below, plus the root's
     data-common="one|two") and "pattern" (data-pattern, a regular expression). A rule with any other data-rule is
     yours: set data-state="met" or "unmet" on it and it is counted. Each rule gets data-state and hidden text.
   - The level only counts the rules: all met is Strong, one short is Fair, anything less is Weak (names from the
     root's data-levels="Weak|Fair|Strong"). There is no scoring library and no entropy estimate: COMMON is a small
     floor, not a breach check. Check the same rules, and a real breached-password list, on the server.
   - The value is never trimmed, changed or capped, and paste is never blocked. A space at either end shows __space.
   - The level and what is still needed are said once in __live, a second after the last change, and only when
     they differ from what was said last. Each change also fires "passwordrate" on the root
     ({ detail: { level: -1 | 0 | 1 | 2, met, total, unmet: [rule texts] } }).
   - Show / Hide swaps the field (and a confirm field) between type="password" and type="text", renames itself from
     data-show / data-hide, says data-shown-text / data-hidden-text in __live and keeps focus on the button. The
     fields are masked again when their form is submitted.
   - Caps Lock: while the field has focus and Caps Lock is on, __caps is shown and said once.
   - On submit (and on the browser's own "invalid" event) unmet rules stop the form: the field gets
     aria-invalid="true", __err names the unmet rules (the field's data-error, "… {rules}.") and focus returns to
     the field. The error follows the typing and clears when every rule is met. An empty field that isn't
     required passes. Other submit handlers should respect event.defaultPrevented.
   - A confirm field is compared on every change; "don't match" shows only after leaving it, or on submit. */
(function () {
  var SEL = '[data-ug="password"]';
  var COMMON = ["password", "password1", "password12", "password123", "password1234", "password12345", "passwordpassword",
    "passw0rd", "p@ssw0rd", "123456", "1234567", "12345678", "123456789", "1234567890", "123456789012",
    "111111", "000000", "qwerty", "qwerty123", "qwertyuiop", "qwertyuiop123", "abc123", "abcd1234", "letmein",
    "welcome", "welcome1", "welcome123", "iloveyou", "admin", "admin123", "changeme", "changeme123", "monkey",
    "dragon", "football", "sunshine", "princess", "trustno1", "correct horse battery staple"];
  var LETTER, DIGIT;
  try { LETTER = new RegExp("\\p{L}", "u"); DIGIT = new RegExp("\\p{Nd}", "u"); } catch (e) { LETTER = /[A-Za-z]/; DIGIT = /[0-9]/; }
  var NAMES = ["weak", "fair", "strong"];

  function fill(text, vals) { Object.keys(vals).forEach(function (k) { text = text.split("{" + k + "}").join(String(vals[k])); }); return text; }
  /* true or false for the kinds this file knows; null for a rule the page rates itself */
  function passes(li, v, extra) {
    switch (li.getAttribute("data-rule")) {
      case "length": return Array.from(v).length >= (parseInt(li.getAttribute("data-min"), 10) || 0);
      case "mix": return LETTER.test(v) && DIGIT.test(v);
      case "common": var t = v.trim().toLowerCase(); return COMMON.indexOf(t) < 0 && extra.indexOf(t) < 0;
      case "pattern": try { return new RegExp(li.getAttribute("data-pattern") || "", "u").test(v); } catch (e) { return true; }
      default: return null;
    }
  }

  function wire(root) {
    if (root._ugPassword || !root.classList.length) return;
    var c = root.classList[0];
    function q(s) { return root.querySelector("." + c + "__" + s); }
    var field = q("field");
    if (!field) return;
    root._ugPassword = true;
    var toggle = q("toggle"), verb = q("verb"), strength = q("strength"), word = q("word"), count = q("count"), levelLine = q("level"),
        err = q("err"), caps = q("caps"), space = q("space"), list = q("rules"), confirm = q("confirm"), match = q("match"), live = q("live");
    var segs = Array.prototype.slice.call(root.querySelectorAll("." + c + "__seg"));
    var rules = list ? Array.prototype.slice.call(list.querySelectorAll("[data-rule]")) : [];
    var levels = (root.getAttribute("data-levels") || "Weak|Fair|Strong").split("|");
    var extra = (root.getAttribute("data-common") || "").toLowerCase().split("|").filter(Boolean);
    var sep = (list && list.getAttribute("data-sep")) || "; ";
    var errText = err && (err.querySelector("span") || err), matchText = match && (match.querySelector("span") || match);
    var timer = 0, said = "", left = !!(match && match.getAttribute("data-state") === "mismatch");
    root.setAttribute("data-ug-ready", "");

    function textOf(li) { var t = li.querySelector("." + c + "__text"); return (t || li).textContent.trim(); }
    function say(text) { if (live && text) live.textContent = text; }

    /* tick the rules, fill the meter, name the level: only from the rules listed in the markup */
    function rate() {
      var v = field.value, any = v !== "", unmet = [];
      var n = rules.filter(function (li) {
        var r = passes(li, v, extra), ok = r === null ? li.getAttribute("data-state") === "met" : any && r;
        if (r !== null) { if (any) li.setAttribute("data-state", ok ? "met" : "unmet"); else li.removeAttribute("data-state"); }
        var sr = li.querySelector("." + c + "__sr");
        if (sr) sr.textContent = any ? list.getAttribute(ok ? "data-met-text" : "data-unmet-text") || "" : "";
        if (!ok) unmet.push(textOf(li));
        return ok;
      }).length, total = rules.length;
      var lv = !any ? -1 : n === total ? 2 : n && n === total - 1 ? 1 : 0;
      segs.forEach(function (s, i) { if (i < n) s.setAttribute("data-on", ""); else s.removeAttribute("data-on"); });
      if (strength) { if (lv < 0) strength.removeAttribute("data-level"); else strength.setAttribute("data-level", NAMES[lv]); }
      if (word) word.textContent = lv < 0 ? "" : levels[lv] || "";
      if (count && levelLine) count.textContent = fill(levelLine.getAttribute("data-text") || "", { n: n, total: total });
      if (space) space.hidden = !(any && v !== v.trim());
      return { any: any, level: lv, met: n, total: total, unmet: unmet };
    }
    function settle() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        var r = rate();
        if (!r.any || !live) return;
        var t = fill(live.getAttribute("data-text") || "", { level: levels[r.level] || "", n: r.met, total: r.total });
        if (r.unmet.length && live.getAttribute("data-need")) t += " " + fill(live.getAttribute("data-need"), { rules: r.unmet.join(sep) });
        if (t !== said) { said = t; say(t); }
      }, 1000);
    }
    function fail(r) {
      field.setAttribute("aria-invalid", "true");
      if (err) { errText.textContent = fill(field.getAttribute("data-error") || "", { rules: r.unmet.join(sep) }); err.hidden = false; }
    }
    function clear() {
      field.removeAttribute("aria-invalid");
      if (err) { err.hidden = true; errText.textContent = ""; }
    }
    /* the confirm field: "match" as soon as they agree, "don't match" only once the person has left it (or on submit) */
    function compare(strict) {
      if (!confirm) return true;
      var a = field.value, b = confirm.value, same = !!b && a === b, bad = !same && (strict || (left && !!b));
      if (bad) confirm.setAttribute("aria-invalid", "true"); else confirm.removeAttribute("aria-invalid");
      if (match) {
        if (same || bad) match.setAttribute("data-state", same ? "match" : "mismatch"); else match.removeAttribute("data-state");
        matchText.textContent = same ? match.getAttribute("data-match") || "" : bad ? match.getAttribute("data-mismatch") || "" : "";
      }
      return same;
    }
    function check() {
      var r = rate();
      if (!r.any && !field.required) { clear(); return true; }
      if (r.unmet.length) { fail(r); return false; }
      clear();
      return true;
    }
    function shown(on) {
      field.type = on ? "text" : "password";
      if (confirm) confirm.type = field.type;
      if (toggle && verb) verb.textContent = toggle.getAttribute(on ? "data-hide" : "data-show") || verb.textContent;
    }
    function changed() {
      var r = rate();
      if (field.getAttribute("aria-invalid") === "true") { if (r.unmet.length) fail(r); else clear(); }
      compare(false);
      settle();
      root.dispatchEvent(new CustomEvent("passwordrate", { bubbles: true, detail: { level: r.level, met: r.met, total: r.total, unmet: r.unmet } }));
    }
    function capsLock(e) {
      if (!caps || !e.getModifierState) return;
      var on = e.getModifierState("CapsLock");
      if (on && caps.hidden) say(caps.textContent.trim());
      caps.hidden = !on;
    }

    field.addEventListener("input", changed);
    field.addEventListener("change", changed);
    field.addEventListener("invalid", function (e) {        /* the browser's own minlength / required check: say it our way */
      e.preventDefault(); check();
      var form = field.form;
      if (!form || form.querySelector(":invalid") === field) field.focus();
    });
    [field, confirm].forEach(function (f) {
      if (!f) return;
      f.addEventListener("keydown", capsLock);
      f.addEventListener("keyup", capsLock);
      f.addEventListener("blur", function () { if (caps) caps.hidden = true; });
    });
    if (confirm) {
      confirm.addEventListener("input", function () { compare(false); });
      confirm.addEventListener("change", function () { left = true; compare(false); });
    }
    if (toggle) toggle.addEventListener("click", function () {
      var on = field.type === "password";
      shown(on);
      say(toggle.getAttribute(on ? "data-shown-text" : "data-hidden-text"));
    });

    root._ugPasswordSubmit = function () {                    /* false stops the form and returns the element to focus */
      var ok = check(), same = !confirm || (!field.value && !field.required) || compare(true);
      if (ok && same) { shown(false); return null; }
      return ok ? confirm : field;
    };
    rate();
  }

  document.addEventListener("submit", function (e) {
    var form = e.target, first = null;
    if (!form || !form.querySelectorAll) return;
    var roots = Array.prototype.slice.call(form.querySelectorAll(SEL));
    if (form.matches(SEL)) roots.unshift(form);
    roots.forEach(function (r) { var bad = r._ugPasswordSubmit && r._ugPasswordSubmit(); if (bad && !first) first = bad; });
    if (first) { e.preventDefault(); first.focus(); }
  }, true);

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  /* fields drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGPassword = { wire: wire, init: init, common: COMMON };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
