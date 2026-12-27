/* Kalai Kit · savebar.js · save bars for data-ug="savebar". MIT, no dependencies.
   Put the bar inside its <form>, last. Parts are found by their class suffix: __status (a role="status" line), __detail
   (optional), __discard (a reset button), __save (a submit button) and __list (optional: what changed, old and new).
   - Without this script the bar is always on screen and both buttons work: they are the form's own.
   - data-state on the bar: clean (nothing to save, out of sight, its place kept), dirty, invalid, saving, saved,
     failed, conflict, discarded. Style from it; the script changes nothing else about the look.
   - A field counts as changed when it differs from the value the page loaded, so typing it back clears it. __status says
     how many, and is rewritten only when the number changes; __detail names them, from their labels or data-name.
   - Save checks the form first. A field with a problem: "1 field needs a fix", and focus goes to it. Otherwise a
     bubbling, cancelable "ug:save" fires on the bar, detail { form, changes, done(text), fail(text), conflict(text) }.
     Call preventDefault() and save in your own code, then done() or fail(); leave it, and the form submits as usual.
   - done() makes the current values the saved ones, says so for two seconds and goes; if focus was on Save it returns
     to the last field that was edited. fail() keeps everything and Save says Try again.
   - Discard puts the loaded values back at once and offers Undo in the same place for ten seconds, longer while the
     pointer or the focus is on the bar.
   - Ctrl+S or ⌘S saves from any field in the form. data-auto="800" saves on its own, that many ms after the last
     edit. data-leave="ask" on the bar makes the browser ask before the page is left with something unsaved.
   Words: data-one, data-other ("{n} unsaved changes"), data-fix-one, data-fix-other, data-more ("and {n} more"),
   data-saving, data-saved, data-failed, data-discarded, data-undo, data-retry.
   data-was on a text field is its saved value, for a page that loads with a draft. In conflict, the first button fires
   "ug:theirs": show the other version from there.
   Bars added later are wired as they arrive. UGSavebar.wire(bar) sets one up by hand; UGSavebar.sync(form) recounts
   after your own code changes a value; UGSavebar.state(bar, state, text, more) sets one by hand, and with no state puts
   it back to how it was drawn (for a bar with no form around it). */
(function () {
  "use strict";
  var SEL = '[data-ug="savebar"]';
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var WORDS = { one: "1 unsaved change", other: "{n} unsaved changes", "fix-one": "1 field needs a fix", "fix-other": "{n} fields need a fix", more: "and {n} more",
    saving: "Saving…", saved: "Changes saved", failed: "Couldn’t save", discarded: "Changes discarded", undo: "Undo", retry: "Try again" };

  function field(el) { return /^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName) && !/^(submit|reset|button|image|hidden)$/.test(el.type) && !el.disabled; }
  function read(el) {
    if (el.type === "checkbox" || el.type === "radio") return el.checked;
    if (el.tagName === "SELECT") return Array.prototype.map.call(el.options, function (o) { return o.selected ? "1" : "0"; }).join("");
    return el.value;
  }
  function write(el, v) {
    if (el.type === "checkbox" || el.type === "radio") el.checked = v;
    else if (el.tagName === "SELECT") each(el.options, function (o, i) { o.selected = v.charAt(i) === "1"; });
    else if (el.type !== "file") el.value = v;
  }
  /* what the field says, for people: a choice's own words, On or Off, or the text */
  function said(el, v) {
    if (el.type === "checkbox") return v ? "On" : "Off";
    if (el.tagName === "SELECT") return Array.prototype.filter.call(el.options, function (o, i) { return v.charAt(i) === "1"; }).map(function (o) { return o.text; }).join(", ");
    return String(v);
  }
  function name(el) {
    var group = el.type === "radio" && el.closest("fieldset"), legend = group && group.querySelector("legend");
    var holder = el.closest("[data-name]"), label = el.labels && el.labels[0];
    var t = holder ? holder.getAttribute("data-name") : legend ? legend.textContent : el.getAttribute("aria-label");
    if (!t && label) { var own = label.querySelector("[data-label]"); t = own ? own.textContent : Array.prototype.filter.call(label.childNodes, function (n) { return n.nodeType === 3 || !(n.matches("input, select, textarea") || n.querySelector("input, select, textarea")); }).map(function (n) { return n.textContent; }).join(" "); }
    return (t || el.name || "Field").replace(/\s+/g, " ").trim();
  }

  function wire(bar) {
    if (bar.__ugSave) return;
    var c = "", form = bar.closest("form");
    each(bar.querySelectorAll('[class*="__status"]'), function (x) { each(x.classList, function (k) { if (/__status$/.test(k)) c = c || k.slice(0, -8); }); });
    if (!c) return;
    var q = function (s) { return bar.querySelector("." + c + "__" + s); };
    var msg = q("status"), detail = q("detail"), discard = q("discard"), save = q("save"), list = q("list");
    var S = bar.__ugSave = { state: bar.getAttribute("data-state") || "dirty", saved: new Map(), undo: null, last: null, timer: 0, auto: +bar.getAttribute("data-auto") || 0 };
    var label = { save: save && save.textContent, discard: discard && discard.textContent };
    function say(k, n) { return (bar.getAttribute("data-" + k) || WORDS[k]).split("{n}").join(n); }
    function put(el, t) { if (el && el.textContent !== t) el.textContent = t; }
    function fields() { return form ? Array.prototype.filter.call(form.elements, field) : []; }
    function keep() { S.saved = new Map(fields().map(function (el) { return [el, read(el)]; })); }
    /* a radio group is one change, told by the radio that is on now */
    function changes() {
      var seen = {}, out = [];
      fields().forEach(function (el) {
        if (!S.saved.has(el)) S.saved.set(el, read(el));
        if (el.type === "radio" ? !el.checked || S.saved.get(el) : read(el) === S.saved.get(el)) return;
        if (el.type === "radio" && seen[el.name]) return;
        seen[el.name] = 1;
        var was = el;
        if (el.type === "radio") was = fields().filter(function (x) { return x.type === "radio" && x.name === el.name && S.saved.get(x); })[0];
        out.push({ field: el, name: name(el), from: el.type === "radio" ? (was ? was.value : "") : said(el, S.saved.get(el)), to: el.type === "radio" ? el.value : said(el, read(el)) });
      });
      return out;
    }
    function set(state, text, more) {
      S.state = state;
      bar.setAttribute("data-state", state);
      if (text != null) put(msg, text);
      if (detail) { put(detail, more || ""); detail.hidden = !more; }
      var busy = state === "saving";
      [save, discard].forEach(function (b) { if (b) { if (busy) b.setAttribute("aria-disabled", "true"); else b.removeAttribute("aria-disabled"); b.hidden = state === "saved" || (S.auto && b === save && state !== "failed"); } });
      if (save) { put(save, state === "failed" ? say("retry") : label.save); if (state === "discarded") save.hidden = true; }
      put(discard, state === "discarded" ? say("undo") : label.discard);
      if (discard && state === "invalid") discard.hidden = false;
    }
    var first = { state: S.state, text: msg.textContent, more: detail && detail.textContent };
    function back() { set(first.state, first.text, first.more); }
    S.set = set; S.back = back;
    function names(ch) {
      var first = ch.slice(0, 3).map(function (x) { return x.name; }).join(", ");
      return ch.length > 3 ? first + " " + say("more", ch.length - 3) : first;
    }
    function draw(ch) {
      if (!list) return;
      list.textContent = "";
      ch.forEach(function (x) {
        var li = document.createElement("li");
        [["name", x.name], ["from", x.from || "Empty"], ["to", x.to || "Empty"]].forEach(function (p) {
          var e = document.createElement(p[0] === "from" ? "del" : p[0] === "to" ? "ins" : "span");
          e.className = c + "__" + p[0]; e.textContent = p[1]; li.appendChild(e); li.appendChild(document.createTextNode(" "));
        });
        list.appendChild(li);
      });
    }
    function sync() {
      if (!form || S.state === "saving") return;
      clearTimeout(S.timer);
      var ch = changes();
      draw(ch);
      if (!ch.length) { if (S.state !== "clean") leave(); return; }
      S.undo = null;
      set("dirty", say(ch.length === 1 ? "one" : "other", ch.length), names(ch));
      if (S.auto) S.timer = setTimeout(run, S.auto);
    }
    /* out of sight; if focus was in here it goes to the last field edited, never to nowhere */
    function leave() {
      var had = bar.contains(document.activeElement);
      clearTimeout(S.timer);
      if (S.auto) { set("saved", say("saved")); return; }
      S.state = "clean"; bar.setAttribute("data-state", "clean");
      if (had && S.last && S.last.isConnected) S.last.focus({ preventScroll: true });
    }
    function later(ms) {
      clearTimeout(S.timer);
      S.timer = setTimeout(function () {
        if (bar.matches(":hover") || bar.contains(document.activeElement)) { if (S.state === "discarded") { later(2000); return; } }
        S.undo = null; if (form) leave();
      }, ms);
    }
    function run() {
      if (S.state === "saving") return;
      clearTimeout(S.timer);
      if (form && !form.checkValidity()) {
        var bad = fields().filter(function (el) { return !el.validity.valid; });
        if (S.auto) { set("invalid", say(bad.length === 1 ? "fix-one" : "fix-other", bad.length)); return; }
        set("invalid", say(bad.length === 1 ? "fix-one" : "fix-other", bad.length), bad.slice(0, 3).map(name).join(", "));
        bad[0].focus();
        return;
      }
      var ch = changes(), over = false;
      function end(fn) { return function (t, more) { if (!over) { over = true; fn(t, more); } }; }
      set("saving", say("saving"));
      var ev = new CustomEvent("ug:save", { bubbles: true, cancelable: true, detail: { form: form, bar: bar, changes: ch,
        done: end(function (t) { keep(); draw([]); set("saved", t || say("saved")); if (!S.auto) later(2000); }),
        fail: end(function (t, more) { set("failed", t || say("failed"), more); }),
        conflict: end(function (t, more) { set("conflict", t || say("failed"), more); }) } });
      bar.dispatchEvent(ev);
      if (!ev.defaultPrevented && form) { S.leaving = true; HTMLFormElement.prototype.submit.call(form); }
    }

    bar.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b || (b !== save && b !== discard)) return;
      e.preventDefault();
      if (b.getAttribute("aria-disabled") === "true") return;
      if (b === save) { run(); return; }
      if (S.state === "conflict") { bar.dispatchEvent(new CustomEvent("ug:theirs", { bubbles: true })); return; }
      if (S.state === "discarded" && !form) { back(); return; }
      if (S.state === "discarded" && S.undo) { S.undo.forEach(function (v, el) { write(el, v); }); sync(); if (form) form.dispatchEvent(new Event("ug:undo", { bubbles: true })); return; }
      if (!form) { set("discarded", say("discarded")); later(10000); return; }
      S.undo = new Map(fields().map(function (el) { return [el, read(el)]; }));
      S.saved.forEach(function (v, el) { write(el, v); });
      draw([]); set("discarded", say("discarded")); later(10000);
      form.dispatchEvent(new Event("ug:discard", { bubbles: true }));
    });
    if (!form) return;   /* a bar on its own: its buttons report, your code drives data-state */
    form.noValidate = true;
    form.addEventListener("input", function (e) { S.last = e.target; sync(); });
    form.addEventListener("change", function (e) { S.last = e.target; sync(); });
    form.addEventListener("submit", function (e) { e.preventDefault(); if (S.state !== "clean") run(); });
    form.addEventListener("reset", function () { setTimeout(sync, 0); });
    form.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && (e.key || "").toLowerCase() === "s" && S.state !== "clean") { e.preventDefault(); run(); }
    });
    window.addEventListener("beforeunload", function (e) {
      if (bar.isConnected && !S.leaving && bar.getAttribute("data-leave") === "ask" && /^(dirty|invalid|failed|conflict)$/.test(S.state)) { e.preventDefault(); e.returnValue = ""; }
    });
    S.sync = sync;
    keep();
    if (S.auto) set("saved", msg.textContent); else { S.state = "clean"; bar.setAttribute("data-state", "clean"); }
    each(form.querySelectorAll("[data-was]"), function (el) { S.saved.set(el, el.getAttribute("data-was")); });
    if (changes().length) sync();
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGSavebar = { wire: wire, state: function (bar, state, text, more) { var S = bar.__ugSave; if (S) { if (state) S.set(state, text, more); else S.back(); } }, sync: function (form) { each(form.querySelectorAll(SEL), function (b) { if (b.__ugSave && b.__ugSave.sync) b.__ugSave.sync(); }); } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
