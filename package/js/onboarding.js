/* UI Gallery · onboarding.js · getting-started checklists for data-ug="onboarding". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __steps (an <ol> with the status words in
   data-done, data-todo, data-locked and data-skipped), __step (an <li> with data-step="key" and data-state="done", "todo",
   "locked" or "skipped", holding a __toggle row, a __name, a __status and a __panel), __count (with data-text
   "{n} of {total} done" and data-skipped-text), __bar, __body, __fold (a button with data-hide and data-show), __skip,
   __foot (holding __dismiss), __complete, __gone (holding __restore) and __live (a role="status" with the sentences in
   data-done, data-skipped, data-complete and data-locked). Any part but the steps may be left out.
   - The markup works without this file: an ordered list of steps, each with its status in words, a sentence and its
     action as a link. The script turns each __toggle row into a <button> (a row that is one already is kept), shows one
     step's panel at a time, and shows the buttons that need it (__fold, __skip, __foot), which ship with hidden.
   - A step is finished by doing the task in your product, not by pressing something here. When it is done, set
     data-state="done" on its <li>, or call UGOnboarding.done(root, "key"). The script then updates the status, the
     count and the bar, opens the next unfinished step and says it once in __live ("Invite your team: done. 3 of 5
     done."). UGOnboarding.skip(root, "key") and data-state="skipped" work the same way; data-state="todo" puts a step
     back. Every change fires "onboardingstep" on the root (detail: step, state), and the last one "onboardingcomplete".
   - Nothing is stored. The markup is the state: render data-state from what your server knows, and listen to the
     events to save a skip or a dismissal there.
   - The first unfinished step is open at the start; data-open on a step opens that one instead. Pressing a step's
     button opens it and closes the other; pressing it again closes it.
   - A locked step keeps its button focusable with aria-disabled="true"; pressing it opens nothing and says the
     data-locked sentence with the step's __why text. data-requires="key" unlocks it when that step is done.
   - Skip step (on steps with data-optional) marks the step skipped: it leaves the total and can still be opened and
     done later.
   - __fold hides and shows __body and swaps its own label (data-state="collapsed" on the root starts hidden).
   - __dismiss fires a cancelable "onboardingdismiss". Unless you cancel it, the checklist is replaced by the __gone
     line, focus moves to its __restore button and the line is said once; __restore brings it back
     ("onboardingrestore"). Without a __gone line the root gets hidden. data-state="dismissed" starts that way.
   - When every step that isn't skipped is done, the list gives way to __complete and the root gets
     data-state="complete".
   - data-onb-demo is for the UI Gallery's own demos: pressing a step's action there finishes the step instead of
     following the link. It only works on a page whose <html> has the gallery's ug-js class; anywhere else it is
     ignored, so a copied demo can't hand out progress nobody earned. */
(function () {
  var SEL = '[data-ug="onboarding"]';
  var GALLERY = document.documentElement.classList.contains("ug-js");
  var seq = 0;

  function fill(text, map) { return String(text || "").replace(/\{(\w+)\}/g, function (all, k) { return k in map ? map[k] : all; }); }
  function stateOf(li) { return li.getAttribute("data-state") || "todo"; }
  function text(el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; }
  function fire(st, name, detail, cancelable) {
    return st.root.dispatchEvent(new CustomEvent(name, { bubbles: true, cancelable: !!cancelable, detail: detail || {} }));
  }
  function say(st, sentence) {   /* cleared first, so the same sentence twice in a row is still said */
    if (!st.live || !sentence) return;
    st.live.textContent = "";
    clearTimeout(st.timer);
    st.timer = setTimeout(function () { st.live.textContent = sentence; }, 40);
  }
  function mark(s, state) { s.seen = state; s.li.setAttribute("data-state", state); }
  function find(st, key) { for (var i = 0; i < st.steps.length; i++) if (st.steps[i].key === key) return st.steps[i]; return null; }
  function isComplete(st) { return st.root.getAttribute("data-state") === "complete"; }

  /* one step open at a time; null closes them all */
  function open(st, s) {
    st.steps.forEach(function (x) {
      var on = x === s;
      if (x.panel) x.panel.hidden = !on;
      x.btn.setAttribute("aria-expanded", on ? "true" : "false");
    });
    st.open = s || null;
  }
  function nextTodo(st, from) {
    var i, n = st.steps.length;
    for (i = 1; i <= n; i++) { var s = st.steps[(from + i) % n]; if (stateOf(s.li) === "todo") return s; }
    return null;
  }
  function reveal(st, s) {   /* inside a list that scrolls: bring the step into the list's own view, never the page's */
    var list = st.list;
    if (!list || !s || list.scrollHeight <= list.clientHeight) return;
    var top = s.li.offsetTop, bottom = top + s.li.offsetHeight;
    if (top < list.scrollTop) list.scrollTop = top;
    else if (bottom > list.scrollTop + list.clientHeight) list.scrollTop = bottom - list.clientHeight;
  }

  /* statuses, locks, the count, the bar and the complete line, all read from the steps' data-state */
  function draw(st) {
    var n = 0, total = 0, k = 0, root = st.root;
    st.steps.forEach(function (s) {
      if (stateOf(s.li) !== "locked") return;
      var need = find(st, s.li.getAttribute("data-requires") || "");
      if (need && stateOf(need.li) === "done") mark(s, "todo");
    });
    st.steps.forEach(function (s) {
      var v = stateOf(s.li), word = st.list.getAttribute("data-" + v);
      s.seen = v;
      if (v === "skipped") k++; else { total++; if (v === "done") n++; }
      if (s.status && word && s.status.textContent !== word) s.status.textContent = word;
      if (v === "locked") s.btn.setAttribute("aria-disabled", "true"); else s.btn.removeAttribute("aria-disabled");
      if (s.why) s.why.hidden = v !== "locked";
      if (s.skip) s.skip.hidden = !(v === "todo" && s.li.hasAttribute("data-optional"));
    });
    if (st.open && stateOf(st.open.li) === "locked") open(st, null);
    if (st.count) {
      var tpl = (k && st.count.getAttribute("data-skipped-text")) || st.count.getAttribute("data-text");
      if (tpl) { var c = fill(tpl, { n: n, total: total, k: k }); if (st.count.textContent !== c) st.count.textContent = c; }
    }
    if (st.bar) st.bar.style.setProperty("--_p", total ? Math.floor((200 * n + total) / (2 * total)) : 0);
    var complete = total > 0 && n === total, now = root.getAttribute("data-state");
    if (now !== "dismissed") {
      if (complete) { fold(st, false); root.setAttribute("data-state", "complete"); }
      else if (now === "complete") root.removeAttribute("data-state");
    }
    st.list.hidden = complete;
    if (st.done) st.done.hidden = !complete;
    if (st.fold) st.fold.hidden = complete;
    return complete;
  }

  /* steps changed state, here or in the product: redraw, say the last one once, open the next unfinished step */
  function settle(st, changed) {
    var was = isComplete(st);
    var had = changed.some(function (s) { return s.li.contains(document.activeElement); }) || !!(st.done && st.done.contains(document.activeElement));
    var complete = draw(st), last = null;
    changed.forEach(function (s) { var v = stateOf(s.li); if (v === "done" || v === "skipped") last = s; fire(st, "onboardingstep", { step: s.key, state: v }); });
    if (last) {
      var kind = complete ? "complete" : stateOf(last.li);
      say(st, fill(st.live && st.live.getAttribute("data-" + kind), { step: text(last.name), count: text(st.count) }));
    } else if (st.live) st.live.textContent = "";   /* a step put back: nothing stale is left to read */
    if (complete) {
      open(st, null);
      if (had && st.next) st.next.focus();
      if (!was) fire(st, "onboardingcomplete");
      return;
    }
    if (!st.open || changed.indexOf(st.open) > -1) {
      var nx = nextTodo(st, last ? st.steps.indexOf(last) : st.steps.indexOf(changed[0]) - 1);   /* a step put back opens itself */
      open(st, nx);
      reveal(st, nx);
      if (had) (nx || last || changed[0]).btn.focus();
    }
  }
  function finish(root, key, state) {
    var st = root && root._ugOnboarding, s = st && find(st, key);
    if (!s || stateOf(s.li) === state || stateOf(s.li) === "locked") return false;
    mark(s, state);
    settle(st, [s]);
    return true;
  }

  function fold(st, shut) {
    if (!st.body) return;
    st.body.hidden = shut;
    if (shut) st.root.setAttribute("data-state", "collapsed"); else if (st.root.getAttribute("data-state") === "collapsed") st.root.removeAttribute("data-state");
    if (st.fold) { var label = st.fold.getAttribute(shut ? "data-show" : "data-hide"); if (label) st.fold.textContent = label; }
  }
  function away(st, gone, focus) {   /* dismissed: one line and a way back; or back again */
    var root = st.root;
    if (gone) { st.before = root.getAttribute("data-state") === "dismissed" ? st.before || "" : root.getAttribute("data-state") || ""; root.setAttribute("data-state", "dismissed"); }
    else if (st.before) root.setAttribute("data-state", st.before); else root.removeAttribute("data-state");
    if (!st.gone) { root.hidden = gone; return; }
    [st.head, st.progress].forEach(function (el) { if (el) el.hidden = gone; });
    if (st.body) st.body.hidden = gone || root.getAttribute("data-state") === "collapsed";
    st.gone.hidden = !gone;
    if (!gone && st.live) st.live.textContent = "";
    if (!focus) return;
    if (gone) { if (st.restore) st.restore.focus(); say(st, text(st.gone.querySelector("." + st.c + "__gone-text") || st.gone)); }
    else if (st.dismiss && !st.body.hidden) st.dismiss.focus(); else if (st.fold) st.fold.focus();
  }

  function wire(root) {
    var old = root._ugOnboarding;
    if (old && old.watch) old.watch.disconnect();
    var c = root.classList[0], q = function (s, el) { return (el || root).querySelector("." + c + "__" + s); };
    var st = root._ugOnboarding = { root: root, c: c, list: q("steps"), count: q("count"), bar: q("bar"), head: q("head"), progress: q("progress"), body: q("body"),
                                    fold: q("fold"), foot: q("foot"), dismiss: q("dismiss"), done: q("complete"), next: q("next"), gone: q("gone"), restore: q("restore"),
                                    live: q("live"), steps: [], open: null, before: "" };
    if (!st.list) { root.setAttribute("data-ug-ready", ""); return; }   /* still loading: wired again when the steps arrive */
    Array.prototype.forEach.call(st.list.querySelectorAll("." + c + "__step"), function (li) {
      var row = q("toggle", li), panel = q("panel", li);
      if (!row) return;
      if (row.tagName !== "BUTTON") {   /* the plain row becomes a disclosure button, with the same class and children */
        var b = document.createElement("button");
        b.type = "button"; b.className = row.className;
        while (row.firstChild) b.appendChild(row.firstChild);
        row.parentNode.replaceChild(b, row); row = b;
      }
      if (panel) { if (!panel.id) panel.id = "ug-onb-" + (++seq); row.setAttribute("aria-controls", panel.id); }
      st.steps.push({ li: li, key: li.getAttribute("data-step") || "", btn: row, panel: panel, name: q("name", li), status: q("status", li), why: q("why", li), skip: q("skip", li), seen: stateOf(li) });
    });
    var start = root.getAttribute("data-state"), first = null;
    st.steps.forEach(function (s) { if (!first && s.li.hasAttribute("data-open") && stateOf(s.li) !== "locked") first = s; });
    if (st.foot) st.foot.hidden = false;
    var complete = draw(st);
    open(st, complete ? null : first || nextTodo(st, -1));
    if (start === "collapsed") fold(st, true);
    if (start === "dismissed") away(st, true, false);
    if (window.MutationObserver) {   /* the product finishes a step by setting data-state on it */
      st.watch = new MutationObserver(function () {
        var changed = st.steps.filter(function (s) { return stateOf(s.li) !== s.seen; });
        if (changed.length) settle(st, changed);
      });
      st.watch.observe(st.list, { attributes: true, subtree: true, attributeFilter: ["data-state"] });
    }
    root.setAttribute("data-ug-ready", "");
  }

  document.addEventListener("click", function (e) {
    var t = e.target, root = t.closest && t.closest(SEL), st = root && root._ugOnboarding;
    if (!st || !st.list) return;
    var c = st.c, hit = function (s) { var el = t.closest("." + c + "__" + s); return el && root.contains(el) ? el : null; };
    var li = hit("step"), s = null;
    if (li) st.steps.forEach(function (x) { if (x.li === li) s = x; });
    if (s && hit("toggle")) {
      if (stateOf(li) === "locked") say(st, fill(st.live && st.live.getAttribute("data-locked"), { step: text(s.name), why: text(s.why) }));
      else open(st, st.open === s ? null : s);
    } else if (s && hit("skip")) finish(root, s.key, "skipped");
    else if (s && hit("action") && GALLERY && root.hasAttribute("data-onb-demo")) { e.preventDefault(); finish(root, s.key, "done"); }   /* the gallery's demo stands in for the product */
    else if (hit("fold")) fold(st, !st.body.hidden);
    else if (hit("dismiss")) { if (fire(st, "onboardingdismiss", {}, true)) away(st, true, true); }
    else if (hit("restore")) { away(st, false, true); fire(st, "onboardingrestore"); }
  });

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), function (el) { if (!el._ugOnboarding) wire(el); }); }
  /* checklists drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive, and one that
     was loading is wired again when its steps arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL) && !n._ugOnboarding) wire(n);
          init(n);
          var host = n.closest(SEL), st = host && host._ugOnboarding;
          if (st && !st.steps.length && host.querySelector("." + st.c + "__step")) wire(host);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGOnboarding = {
    wire: wire, init: init,
    done: function (root, key) { return finish(root, key, "done"); },
    skip: function (root, key) { return finish(root, key, "skipped"); },
    reset: function (root, key) { return finish(root, key, "todo"); }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
