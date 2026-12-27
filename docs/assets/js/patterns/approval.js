/* Kalai Kit · approval.js · approval chains for data-ug="approval". MIT, no dependencies.
   Parts are found by their class suffix: __step (an <li data-is>), __name, __is, __when, __status (role="status"),
   __form, __acts, and buttons with name="decision" and value approve, back, remind or withdraw.
   - Without this script the chain reads the same and the form posts decision=approve or decision=back.
   - data-is on a step: sent, approved, waiting, next, returned, declined, skipped. Style from it; the script writes it,
     the words in __is and __when, and aria-current, and changes nothing else about the look.
   - Approve lets the step through and moves "waiting" to the next one; after the last, data-state on the chain is
     approved. Send back first asks for a reason (required) and where it goes back to: whoever asked, or an earlier
     approver. Everyone after that is asked again. Esc or Cancel closes the question and keeps the text.
   - Undo stands in the buttons' place for ten seconds, longer while the pointer or the focus is on it.
   - Each decision first fires a bubbling, cancelable "ug:approval" on the chain, detail { action, step, reason, to,
     done(), fail(text) }: approve, back, remind, withdraw or undo. Call preventDefault() to save it in your own code,
     then done(), or fail("why"): the chain stays as it was and says so. Leave it, and it moves on at once.
     "ug:approval-final" follows when Undo is gone: the moment to tell the next person.
   Words, on the chain: data-waiting ("Waiting for {name}"), data-w-approved, data-w-waiting, data-w-next,
   data-w-returned, data-w-change, data-w-skipped, data-now, data-all, data-sent-back ("Sent back to {name}"), data-why, data-to,
   data-need, data-cancel, data-undo, data-reminded, data-withdrawn, data-failed, data-saving, data-approve.
   Chains added later are wired as they arrive. UGApproval.wire(el) sets one up by hand. */
(function () {
  "use strict";
  var SEL = '[data-ug="approval"]', n = 0;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var WORDS = { waiting: "Waiting for {name}", "w-approved": "Approved", "w-waiting": "Waiting", "w-next": "Next", "w-returned": "Sent back", "w-change": "To change", "w-skipped": "Not needed", now: "Just now", all: "Approved by everyone",
    "sent-back": "Sent back to {name}", why: "What needs to change?", to: "Goes back to", need: "Say what needs to change.", cancel: "Cancel", undo: "Undo", reminded: "Reminded today", withdrawn: "Withdrawn", failed: "That didn’t go through. Try again.", saving: "Saving…" };

  function wire(el) {
    if (el.__ugApproval) return;
    var first = el.querySelector('[class*="__form"]'), c = "";
    if (first) each(first.classList, function (k) { if (/__form$/.test(k)) c = k.slice(0, -6); });
    if (!c) return;
    el.__ugApproval = true;
    var q = function (s) { return el.querySelector("." + c + "__" + s); };
    var steps = function () { return Array.prototype.slice.call(el.querySelectorAll("." + c + "__step")); };
    var status = q("status"), form = q("form"), acts = q("acts"), ask = null, timer = 0, before = null, busy = false, id = c + "-a" + (++n);
    var say = function (k, name) { return (el.getAttribute("data-" + k) || WORDS[k]).split("{name}").join(name || ""); };
    var part = function (li, s) { return li.querySelector("." + c + "__" + s); };
    var nameOf = function (li) { var x = part(li, "name"); return x ? x.textContent.trim() : ""; };
    var current = function () { return steps().filter(function (s) { return s.getAttribute("data-is") === "waiting"; })[0]; };
    function put(node, t) { if (node && node.textContent !== t) node.textContent = t; }
    function make(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls.split(" ").map(function (k) { return c + "__" + k; }).join(" "); if (text) x.textContent = text; return x; }

    function set(li, is, word, when, note) {
      li.setAttribute("data-is", is);
      if (is === "waiting") li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
      put(part(li, "is"), word);
      var w = part(li, "when"), said = part(li, "is"), old = part(li, "note");
      if (when && !w && said && said.parentNode !== li) { w = make("span", "when"); said.parentNode.appendChild(document.createTextNode(" ")); said.parentNode.appendChild(w); }
      if (w) { if (when) w.textContent = when; else w.remove(); }
      if (note !== undefined) { if (old) old.remove(); if (note) li.appendChild(make("p", "note", note)); }
    }
    /* what the chain looked like, so Undo puts back exactly that */
    function keep() { return { state: el.getAttribute("data-state"), status: status && status.textContent, form: Array.prototype.slice.call(form.childNodes), steps: steps().map(function (li) { return { li: li, is: li.getAttribute("data-is"), html: li.innerHTML }; }) }; }
    function restore(k) {
      k.steps.forEach(function (s) { s.li.innerHTML = s.html; s.li.setAttribute("data-is", s.is); if (s.is === "waiting") s.li.setAttribute("aria-current", "step"); else s.li.removeAttribute("aria-current"); });
      el.setAttribute("data-state", k.state); put(status, k.status);
      form.textContent = ""; k.form.forEach(function (x) { form.appendChild(x); });
      acts = q("acts");
    }
    function problem(t) {
      var b = q("bad");
      if (!t) { if (b) b.remove(); return; }
      if (!b) { b = make("p", "bad"); b.setAttribute("role", "alert"); form.insertBefore(b, acts); }
      b.textContent = ""; b.textContent = t;
    }
    function lock(on) { busy = on; each(acts.querySelectorAll("button"), function (b) { if (on) b.setAttribute("aria-disabled", "true"); else b.removeAttribute("aria-disabled"); }); }

    /* tell the page first; it answers now, later, or not at all */
    function send(action, extra, then) {
      var over = false, was = status && status.textContent, late = false;
      var d = Object.assign({ action: action, step: current() || null }, extra, {
        done: function () { if (over) return; over = true; if (late) { lock(false); put(status, was); } problem(""); then(); },
        fail: function (t) { if (over) return; over = true; if (late) { lock(false); put(status, was); } problem(t || say("failed")); } });
      var go = el.dispatchEvent(new CustomEvent("ug:approval", { bubbles: true, cancelable: true, detail: d }));
      if (go) d.done(); else if (!over) { late = true; lock(true); put(status, say("saving")); }
    }
    function settle() {   /* Undo has gone: the decision stands */
      clearTimeout(timer); before = null;
      var had = form.contains(document.activeElement);
      form.hidden = true;
      if (had && status) { status.tabIndex = -1; status.focus({ preventScroll: true }); }
      el.dispatchEvent(new CustomEvent("ug:approval-final", { bubbles: true }));
    }
    function wait() { clearTimeout(timer); timer = setTimeout(function () { if (el.matches(":hover") || form.contains(document.activeElement)) wait(); else settle(); }, 10000); }
    function offerUndo(k) {
      before = k;
      form.textContent = ""; acts = make("div", "acts");
      var b = make("button", "btn undo", say("undo")); b.type = "submit"; b.name = "decision"; b.value = "undo";
      acts.appendChild(b); form.appendChild(acts); b.focus({ preventScroll: true }); wait();
    }

    function approve() {
      send("approve", {}, function () {
        var k = keep(), li = current(), all = steps(), nx = all.slice(all.indexOf(li) + 1).filter(function (s) { return s.getAttribute("data-is") === "next"; })[0];
        if (!li) return;
        set(li, "approved", say("w-approved"), say("now"));
        if (nx) { set(nx, "waiting", say("w-waiting"), ""); put(status, say("waiting", nameOf(nx))); }
        else { el.setAttribute("data-state", "approved"); put(status, say("all")); }
        offerUndo(k);
      });
    }
    function open() {
      ask = q("ask");
      if (!ask) {
        ask = make("div", "ask");
        var l1 = make("label", "field", say("why") + " "), t = make("textarea", "input"), l2 = make("label", "field", say("to") + " "), p = make("span", "pick"), s = make("select", "input");
        t.name = "reason"; t.rows = 2; s.name = "to"; l1.appendChild(t); p.appendChild(s); l2.appendChild(p); ask.appendChild(l1); ask.appendChild(l2);
        form.insertBefore(ask, form.firstChild);
      }
      var sel = ask.querySelector("select"), cur = current(), all = steps(), was = sel.value;
      sel.textContent = "";
      all.slice(0, all.indexOf(cur)).forEach(function (li) { if (/^(sent|approved)$/.test(li.getAttribute("data-is"))) { var o = document.createElement("option"); o.textContent = nameOf(li); o.value = nameOf(li); sel.appendChild(o); } });
      if (was) sel.value = was;
      if (sel.selectedIndex < 0) sel.selectedIndex = 0;
      ask.hidden = false;
      var ok = q("approve"), no = q("cancel");
      if (ok) ok.hidden = true;
      if (!no) { no = make("button", "btn cancel", say("cancel")); no.type = "submit"; no.name = "decision"; no.value = "cancel"; acts.insertBefore(no, acts.firstChild); }
      no.hidden = false;
      ask.querySelector("textarea").focus({ preventScroll: true });
    }
    function close() {
      problem(""); if (ask) { ask.hidden = true; ask.querySelector("textarea").removeAttribute("aria-invalid"); }
      var ok = q("approve"), no = q("cancel"), b = q("back");
      if (!ok) { ok = make("button", "btn approve", el.getAttribute("data-approve") || "Approve"); ok.type = "submit"; ok.name = "decision"; ok.value = "approve"; acts.appendChild(ok); }
      ok.hidden = false; if (no) no.hidden = true;
      if (b) b.focus({ preventScroll: true });
    }
    function back() {
      ask = q("ask");
      if (!ask || ask.hidden) return open();
      var t = ask.querySelector("textarea"), why = t.value.trim(), to = ask.querySelector("select").value;
      if (!why) { t.setAttribute("aria-invalid", "true"); problem(say("need")); var b = q("bad"); b.id = id; t.setAttribute("aria-describedby", id); t.focus({ preventScroll: true }); return; }
      send("back", { reason: why, to: to }, function () {
        close();
        var k = keep(), all = steps(), cur = current(), at = all.map(nameOf).indexOf(to);
        if (!cur) return;
        set(cur, "returned", say("w-returned"), say("now"), why);
        all.slice(at, all.indexOf(cur)).forEach(function (li, i) { if (i) set(li, "next", say("w-next"), ""); else set(li, "waiting", li.getAttribute("data-is") === "sent" ? say("w-change") : say("w-waiting"), ""); });
        put(status, say("sent-back", to));
        offerUndo(k);
      });
    }
    function remind(b) { send("remind", {}, function () { b.textContent = say("reminded"); b.setAttribute("aria-disabled", "true"); }); }
    function withdraw() {
      send("withdraw", {}, function () {
        var k = keep();
        steps().forEach(function (li) { if (/^(waiting|next)$/.test(li.getAttribute("data-is"))) set(li, "skipped", say("w-skipped"), ""); });
        el.setAttribute("data-state", "withdrawn"); put(status, say("withdrawn")); offerUndo(k);
      });
    }

    if (!form || !acts) return;
    form.noValidate = true;
    form.addEventListener("submit", function (e) {
      var b = e.submitter, v = b && b.value;
      e.preventDefault();
      if (busy || !b || b.getAttribute("aria-disabled") === "true") return;
      if (v === "approve") approve();
      else if (v === "back") back();
      else if (v === "cancel") close();
      else if (v === "remind") remind(b);
      else if (v === "withdraw") withdraw();
      else if (v === "undo") {
        if (!before) { settle(); return; }
        send("undo", {}, function () { clearTimeout(timer); restore(before); before = null; var x = q("approve") || q("withdraw"); if (x) x.focus({ preventScroll: true }); });
      }
    });
    form.addEventListener("input", function (e) { if (e.target.getAttribute("aria-invalid") && e.target.value.trim()) { e.target.removeAttribute("aria-invalid"); e.target.removeAttribute("aria-describedby"); problem(""); } });
    form.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && ask && !ask.hidden) { e.preventDefault(); e.stopPropagation(); close(); }
      if (e.key === "Enter" && (e.metaKey || e.ctrlKey) && e.target.tagName === "TEXTAREA") { e.preventDefault(); back(); }
    });
  }

  function all(root) { if (root.matches && root.matches(SEL)) wire(root); if (root.querySelectorAll) each(root.querySelectorAll(SEL), wire); }
  function start() {
    all(document);
    new MutationObserver(function (list) { list.forEach(function (r) { each(r.addedNodes, function (x) { if (x.nodeType === 1) all(x); }); }); }).observe(document.documentElement, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  window.UGApproval = { wire: wire };
})();
