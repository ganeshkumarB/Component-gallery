/* UI Gallery · seats.js · seat pickers for data-ug="seats". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (seat-block__row → __row): __plan (the map),
   holding __row groups of __seat labels, each around an __input (a native checkbox with a value, such as C4, and
   data-price, the price in whole minor units: 1800). Then __limit (role="status", with data-limit), __summary
   (role="status", with data-none, data-one, data-other and the other plural forms a language needs), __picked (the
   chosen seats as text, with an optional data-sep), __fail (with an __error that may carry data-empty), __tools
   (shipped hidden, holding a __best button) and the form's own submit button. Any part may be left out. The root is
   the <form>; its limit is data-max, its currency data-currency (ISO 4217), its language the nearest lang attribute
   (or data-locale).
   - Without this script the markup is a working form: checkboxes and a submit button. With it:
   - The limit. When data-max seats are ticked, every free seat that is left gets aria-disabled="true": it still takes
     focus and says its name, a click or Space on it changes nothing, and __limit says data-limit ({max} is filled in).
     Unticking a seat lifts it. A taken seat is a disabled checkbox and is never touched.
   - The summary. After each change __summary says data-none, or the plural form for the count with {n} and {total}
     filled in; the total is the sum of data-price, written with Intl.NumberFormat in the form's currency. __picked
     lists the chosen values. Nothing is rewritten until something changes, so the server's text is what people see
     first.
   - The keyboard. The map becomes one Tab stop (a roving tabindex on the seat you left, or the first chosen, or the
     first free one). ← → move to the previous or next free seat in the row, following the reading direction; ↑ ↓ to
     the nearest free seat in the row before or after; Home and End to the ends of the row, with Ctrl to the ends of
     the map. Space ticks, as on any checkbox. Disabled seats are skipped.
   - Each change fires "ug:seats" on the form (it bubbles) with detail { seats: ["C4", "C5"], total, currency }, total
     in minor units. The script stores nothing and sends nothing: the form posts the ticked checkboxes as it always did.
   - Submitting with no seat ticked is stopped only when __error carries data-empty: that sentence is shown in __fail
     and focus goes to the map. Any change hides __fail again.
   - __best (Best available) only fires "ug:seats-best" (bubbles, cancelable) with detail { max, seats, free }: pick
     the seats in your own code, tick their checkboxes and call UGSeats.sync(form). On the UI Gallery's own pages
     (<html class="ug-js">) there is no server, so the script ticks the first free neighbours it finds, as a demo.
     None of that happens anywhere else.
   Ids are never guessed: parts are reached by class inside the root, so two pickers on a page don't meet. */
(function () {
  "use strict";
  var SEL = '[data-ug="seats"]';
  var GALLERY = document.documentElement.classList.contains("ug-js");
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var list = function (nodes) { return Array.prototype.slice.call(nodes); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__plan")) return k;
    }
    return "";
  }

  function wire(root) {
    if (root.__ugSeats) return;
    var c = blockOf(root);
    if (!c) return;
    var S = root.__ugSeats = { cur: null, say: 0 };
    var q = function (part, from) { return (from || root).querySelector("." + c + "__" + part); };
    var qa = function (part, from) { return list((from || root).querySelectorAll("." + c + "__" + part)); };

    /* ---- money: one format, from the form's currency and the page's language */
    var currency = root.getAttribute("data-currency") || "USD";
    var holder = root.closest("[lang]");
    var locale = root.getAttribute("data-locale") || (holder && holder.getAttribute("lang")) || undefined;
    var nf, plurals = null;
    try { nf = new Intl.NumberFormat(locale, { style: "currency", currency: currency }); }
    catch (e) {
      try { nf = new Intl.NumberFormat(undefined, { style: "currency", currency: currency }); }
      catch (e2) { nf = new Intl.NumberFormat(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
    }
    try { plurals = new Intl.PluralRules(locale); } catch (e3) { plurals = null; }
    var unit = Math.pow(10, nf.resolvedOptions().maximumFractionDigits);
    var money = function (minor) { return nf.format(minor / unit); };
    var max = function () { return parseInt(root.getAttribute("data-max"), 10) || 0; };

    /* ---- seats */
    var seats = function (from) { return qa("input", from); };
    var free = function (from) { return seats(from).filter(function (i) { return !i.disabled; }); };
    var chosen = function () { return seats().filter(function (i) { return i.checked && !i.disabled; }); };
    var rowOf = function (input) { return input.closest("." + c + "__row"); };

    /* one Tab stop for the map: the seat last used, or the first chosen, or the first free one */
    function rove(to) {
      var all = free();
      if (to && all.indexOf(to) > -1) S.cur = to;
      if (!S.cur || all.indexOf(S.cur) < 0) S.cur = all.filter(function (i) { return i.checked; })[0] || all[0] || null;
      all.forEach(function (i) { i.tabIndex = i === S.cur ? 0 : -1; });
    }

    /* at the limit the free seats that are left can't be added; they keep their focus and their names */
    function hold() {
      var top = max(), full = top > 0 && chosen().length >= top;
      free().forEach(function (i) {
        if (full && !i.checked) i.setAttribute("aria-disabled", "true");
        else i.removeAttribute("aria-disabled");
      });
      return full;
    }

    /* a status line is cleared, then set, so the same sentence is said again */
    function put(el, text) {
      if (!el) return;
      clearTimeout(el.__ugSay);
      el.textContent = "";
      if (text) el.__ugSay = setTimeout(function () { el.textContent = text; }, 60);
    }
    function limitText() {
      var el = q("limit");
      return el ? String(el.getAttribute("data-limit") || "").split("{max}").join(max()) : "";
    }

    /* everything that follows from the ticks: the limit, the summary, the chosen seats, the event */
    function sync(quiet) {
      var picked = chosen(), n = picked.length, total = 0, full = hold();
      picked.forEach(function (i) { total += parseInt(i.getAttribute("data-price"), 10) || 0; });
      rove();
      if (quiet) return;
      var limit = q("limit"), sum = q("summary"), names = q("picked"), fail = q("fail"), words = q("error");
      if (limit && (!full || !limit.textContent)) put(limit, full ? limitText() : "");
      if (sum) {
        var form = plurals ? plurals.select(n) : (n === 1 ? "one" : "other");
        var text = n ? (sum.getAttribute("data-" + form) || sum.getAttribute("data-other") || "") : (sum.getAttribute("data-none") || "");
        put(sum, text.split("{n}").join(n).split("{total}").join(money(total)));
      }
      if (names) names.textContent = picked.map(function (i) { return i.value; }).join(names.getAttribute("data-sep") || ", ");
      if (fail && !fail.hidden) { fail.hidden = true; put(words, ""); }
      if (root.getAttribute("data-state") === "error") root.removeAttribute("data-state");
      root.dispatchEvent(new CustomEvent("ug:seats", { bubbles: true, detail: {
        seats: picked.map(function (i) { return i.value; }), total: total, currency: currency
      } }));
    }

    /* ---- arrow keys */
    function centre(el) { var r = el.getBoundingClientRect(); return r.width ? r.left + r.width / 2 : null; }
    function nearest(items, from) {
      var x = centre(from), best = null, gap = Infinity;
      if (x === null) return items[Math.min(free(rowOf(from)).indexOf(from), items.length - 1)];
      items.forEach(function (i) {
        var d = Math.abs(centre(i) - x);
        if (d < gap) { gap = d; best = i; }
      });
      return best;
    }
    function move(from, key, ctrl) {
      var row = rowOf(from);
      if (!row) return null;
      var mine = free(row), at = mine.indexOf(from);
      var rows = qa("row").filter(function (r) { return free(r).length; });
      var rtl = getComputedStyle(root).direction === "rtl";
      if (key === "ArrowLeft" || key === "ArrowRight") return mine[at + ((key === "ArrowRight") !== rtl ? 1 : -1)] || null;
      if (key === "Home") return ctrl ? free(rows[0])[0] : mine[0];
      if (key === "End") { var last = ctrl ? free(rows[rows.length - 1]) : mine; return last[last.length - 1]; }
      var next = rows[rows.indexOf(row) + (key === "ArrowDown" ? 1 : -1)];
      return next ? nearest(free(next), from) : null;
    }

    /* ---- events */
    root.addEventListener("click", function (e) {
      var t = e.target;
      if (t.classList && t.classList.contains(c + "__input")) {
        if (t.getAttribute("aria-disabled") !== "true") return;
        e.preventDefault();   /* at the limit: the tick doesn't happen, and the limit is said again */
        put(q("limit"), limitText());
        return;
      }
      var b = t.closest ? t.closest("." + c + "__best") : null;
      if (!b || !root.contains(b)) return;
      var open = free().filter(function (i) { return !i.checked; });
      var go = root.dispatchEvent(new CustomEvent("ug:seats-best", { bubbles: true, cancelable: true, detail: {
        max: max(), seats: chosen().map(function (i) { return i.value; }), free: open.map(function (i) { return i.value; })
      } }));
      if (go && GALLERY) demo();
    });
    root.addEventListener("change", function (e) {
      var t = e.target;
      if (!t.classList || !t.classList.contains(c + "__input")) return;
      var top = max();
      if (t.checked && top && chosen().length > top) t.checked = false;   /* ticked from outside, past the limit */
      rove(t);
      sync();
    });
    root.addEventListener("focusin", function (e) {
      if (e.target.classList && e.target.classList.contains(c + "__input")) rove(e.target);
    });
    root.addEventListener("keydown", function (e) {
      var t = e.target;
      if (!t.classList || !t.classList.contains(c + "__input") || e.altKey || e.metaKey || e.shiftKey) return;
      if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End"].indexOf(e.key) < 0) return;
      if (e.ctrlKey && e.key !== "Home" && e.key !== "End") return;
      e.preventDefault();
      var to = move(t, e.key, e.ctrlKey);
      if (!to) return;
      rove(to);
      to.focus();
    });
    root.addEventListener("submit", function (e) {
      var fail = q("fail"), words = q("error");
      var text = words && words.getAttribute("data-empty");
      if (!text || chosen().length) return;
      e.preventDefault();
      root.setAttribute("data-state", "error");
      if (fail) fail.hidden = false;
      put(words, text);
      rove();
      if (S.cur) S.cur.focus();
    });

    /* the gallery's own stand-in for a server: the first two free neighbours (one, when only one more fits) */
    function demo() {
      var top = max(), room = top ? top - chosen().length : 2, want = Math.min(2, room), done = false;
      if (want < 1) { put(q("limit"), limitText()); return; }
      qa("row").forEach(function (row) {
        if (done) return;
        var all = seats(row);
        for (var i = 0; i + want <= all.length && !done; i++) {
          var run = all.slice(i, i + want);
          if (run.every(function (s) { return !s.disabled && !s.checked; })) {
            run.forEach(function (s) { s.checked = true; });
            done = true;
            rove(run[0]);
            sync();
            run[0].focus();
          }
        }
      });
    }

    /* ---- start: one Tab stop, the limit as the ticks stand, and the tools this script drives. No text is rewritten */
    S.sync = sync;
    S.start = function () {
      sync(true);
      var tools = q("tools");
      if (tools) tools.hidden = false;
    };
    S.start();
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* after ticking checkboxes in your own code: bring the limit, the summary and the event up to date */
  function sync(root) { wire(root); if (root.__ugSeats) root.__ugSeats.sync(); }
  /* pickers drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
          var inside = n.closest(SEL);   /* a map redrawn inside a picker that is already wired */
          if (inside && inside !== n && inside.__ugSeats) inside.__ugSeats.start();
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGSeats = { wire: wire, init: init, sync: sync };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
