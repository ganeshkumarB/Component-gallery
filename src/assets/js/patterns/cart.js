/* UI Gallery · cart.js · shopping carts for data-ug="cart". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (cart-plain__line → __line): __lines (the list,
   with data-gone, data-undo and data-undo-name), __line (with data-price, the unit price as a plain number: 48.00),
   holding a __name, a __qty with two __step buttons (data-step="-1" and "1", shipped hidden) around an __input
   (type="number" with min and, when there is a limit, max), a __sum, a __drop form with the __remove button and an
   optional __hint. Then __subtotal, __discount (data-percent), __tax (data-percent), __delivery (data-amount), __grand,
   __count (data-one, data-other and the other plural forms), __update (the no-script submit button), __entry (the
   promo form: a __code field and a __msg with data-empty), __fail (with __error and __retry), __empty and __status
   (role="status" with data-subtotal, data-removed and data-restored). Any part may be left out. The root can be any
   element; its currency is data-currency (ISO 4217), its language the nearest lang attribute (or data-locale).
   - Without this script the markup is a working form. With it the step buttons are shown and Update cart is hidden.
     No amount is rewritten until something changes, so the server's text is what people see first.
   - A quantity changes by typing, the arrow keys or the step buttons. It is kept between min and max: at min the
     minus button is disabled, at max the plus button is disabled and the line's __hint is shown. A line without an
     __input (out of stock) and a removed line are not counted.
   - After each change the line total, subtotal, discount, tax, total and item count are rewritten with
     Intl.NumberFormat in the root's currency, and the __status line says data-subtotal once, when the changes stop.
   - Remove hides the line, disables its field and puts an Undo row in its place, with focus on Undo; the row carries
     a hidden input with the Remove button's name and value, so the next form post tells the server. Undo puts the
     line back and returns focus to its Remove button. When no line is left the root gets data-state="empty" and
     __empty is shown.
   - Each change fires "cartchange" on the root (bubbles) with detail { type: "quantity" | "remove" | "restore", line,
     name, quantity, previous, subtotal, currency, wait }. Call detail.wait(promise) to save it yourself: the line shows
     data-state="updating" and aria-busy until the promise settles; if it rejects, the change is taken back, __fail is
     shown and its text is said. Try again repeats the change (or fires "cartretry" when there is none to repeat).
   - Applying an empty promo code shows data-empty under the field and keeps focus there. Otherwise "cartpromo" fires
     (cancelable; detail { code, form, error(text), ok(text) }) and the form posts unless you prevent it. The field is
     never cleared.
   Ids are never guessed: parts are reached by class inside the root, so two carts on a page don't meet. */
(function () {
  "use strict";
  var SEL = '[data-ug="cart"]';
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__status, ." + k + "__lines")) return k;
    }
    return "";
  }

  function wire(root) {
    if (root.__ugCart) return;
    var c = blockOf(root);
    if (!c) return;
    var S = root.__ugCart = { say: 0, set: 0, retry: null };
    var q = function (part, from) { return (from || root).querySelector("." + c + "__" + part); };
    var qa = function (part, from) { return (from || root).querySelectorAll("." + c + "__" + part); };
    var status = q("status"), list = q("lines");

    /* ---- money: one format, from the root's currency and the page's language */
    var currency = root.getAttribute("data-currency") || "USD";
    var holder = root.closest("[lang]");
    var locale = root.getAttribute("data-locale") || (holder && holder.getAttribute("lang")) || undefined;
    var nf, digits = 2, plurals = null;
    try { nf = new Intl.NumberFormat(locale, { style: "currency", currency: currency }); }
    catch (e) {
      try { nf = new Intl.NumberFormat(undefined, { style: "currency", currency: currency }); }
      catch (e2) { nf = new Intl.NumberFormat(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
    }
    digits = nf.resolvedOptions().maximumFractionDigits;
    try { plurals = new Intl.PluralRules(locale); } catch (e3) { plurals = null; }
    var unit = Math.pow(10, digits);
    var minor = function (text) { return Math.round(parseFloat(text) * unit) || 0; };   /* "48.00" → 4800 */
    var money = function (n) { return nf.format(n / unit); };
    var fill = function (text, name, total) {
      return String(text || "").split("{name}").join(name || "").split("{total}").join(total || "");
    };

    /* ---- lines */
    var lines = function () { return Array.prototype.filter.call(qa("line"), function (l) { return l.hasAttribute("data-price"); }); };
    var inputOf = function (line) { return q("input", line); };
    var nameOf = function (line) { var n = q("name", line); return n ? n.textContent.trim() : ""; };
    var counted = function (line) { var i = inputOf(line); return !line.hidden && !!i && !i.disabled; };

    /* the quantity a line holds, kept between min and max; fix writes it back into the field */
    function sync(line, fix) {
      var input = inputOf(line);
      if (!input) return 0;
      var lo = parseInt(input.min, 10) || 1, hi = parseInt(input.max, 10) || Infinity;
      var typed = parseInt(input.value, 10);
      var n = isNaN(typed) ? (line.__qty || lo) : Math.min(hi, Math.max(lo, typed));
      if (fix && String(n) !== input.value) input.value = n;
      each(qa("step", line), function (b) {
        b.disabled = b.getAttribute("data-step") < 0 ? n <= lo : n >= hi;
      });
      var hint = q("hint", line);
      if (hint) hint.hidden = n < hi;
      return n;
    }

    function totals() {
      var sub = 0, count = 0;
      lines().forEach(function (line) {
        if (!counted(line)) return;
        var sum = line.__qty * minor(line.getAttribute("data-price"));
        var el = q("sum", line);
        if (el) el.textContent = money(sum);
        sub += sum;
        count += line.__qty;
      });
      var put = function (part, text) { var el = q(part); if (el) el.textContent = text; return el; };
      var percent = function (part, of) {
        var el = q(part);
        return el && el.hasAttribute("data-percent") ? Math.floor((of * parseFloat(el.getAttribute("data-percent")) + 50) / 100) : 0;
      };
      put("subtotal", money(sub));
      var off = percent("discount", sub);
      if (q("discount") && q("discount").hasAttribute("data-percent")) put("discount", money(-off));
      var tax = percent("tax", sub - off);
      if (q("tax") && q("tax").hasAttribute("data-percent")) put("tax", money(tax));
      var del = q("delivery");
      var ship = del && del.hasAttribute("data-amount") ? minor(del.getAttribute("data-amount")) : 0;
      put("grand", money(sub - off + tax + ship));
      var badge = q("count");
      if (badge) {
        var form = plurals ? plurals.select(count) : (count === 1 ? "one" : "other");
        var text = badge.getAttribute("data-" + form) || badge.getAttribute("data-other");
        if (text) badge.textContent = text.split("{n}").join(count);
      }
      return sub;
    }

    /* ---- the status line: cleared, then set, so the same sentence is said again */
    function say(text, wait) {
      if (!status || !text) return;
      clearTimeout(S.say);
      clearTimeout(S.set);
      S.say = setTimeout(function () {
        status.textContent = "";
        S.set = setTimeout(function () { status.textContent = text; }, 60);
      }, wait || 0);
    }

    function busy(line, on) {
      if (on) { line.setAttribute("data-state", "updating"); line.setAttribute("aria-busy", "true"); }
      else { line.removeAttribute("data-state"); line.removeAttribute("aria-busy"); }
    }
    function failed(again) {
      var panel = q("fail"), words = q("error");
      S.retry = again;
      if (panel) panel.hidden = false;
      say(words ? words.textContent.trim() : "");
    }

    /* tell the page; the page may hand back a promise to wait for */
    function fire(type, line, previous, sub, back, again) {
      var pending = null;
      root.dispatchEvent(new CustomEvent("cartchange", { bubbles: true, detail: {
        type: type, line: line, name: nameOf(line), quantity: counted(line) ? line.__qty : 0, previous: previous,
        subtotal: sub / unit, currency: currency, wait: function (p) { pending = p; }
      } }));
      if (!pending || typeof pending.then !== "function") return;
      busy(line, true);
      pending.then(function () { busy(line, false); }, function () { busy(line, false); back(); failed(again); });
    }

    /* ---- quantity */
    function setQty(line, n, quiet) {
      var input = inputOf(line);
      if (!input) return;
      input.value = n;
      line.__qty = sync(line, true);
      var sub = totals();
      if (!quiet) say(fill(status && status.getAttribute("data-subtotal"), "", money(sub)), 600);
      return sub;
    }
    function fireQty(line, previous) {
      var n = line.__qty;
      fire("quantity", line, previous, totals(), function () { setQty(line, previous, true); }, function () { setQty(line, n); fireQty(line, previous); });
    }
    function changed(line, fix) {
      if (!line) return;
      var previous = line.__qty, n = sync(line, fix);
      if (n === previous) return;
      line.__qty = n;
      say(fill(status && status.getAttribute("data-subtotal"), "", money(totals())), 600);
      if (previous !== undefined) fireQty(line, previous);
    }

    /* ---- remove and undo */
    function isEmpty() { return !lines().some(function (l) { return !l.hidden; }); }
    function showEmpty(on) {
      var empty = q("empty");
      if (on) root.setAttribute("data-state", "empty");
      else if (root.getAttribute("data-state") === "empty") root.removeAttribute("data-state");
      if (empty) empty.hidden = !on;
    }
    function remove(line, quiet) {
      var input = inputOf(line), button = q("remove", line), name = nameOf(line), form = q("summary");
      var row = document.createElement("li"), gone = document.createElement("p"), undo = document.createElement("button");
      row.className = c + "__undo";
      gone.className = c + "__gone";
      gone.textContent = fill(list.getAttribute("data-gone") || "{name}", name);
      undo.type = "button";
      undo.className = c + "__button " + c + "__restore";
      undo.textContent = list.getAttribute("data-undo") || "Undo";
      if (list.getAttribute("data-undo-name")) undo.setAttribute("aria-label", fill(list.getAttribute("data-undo-name"), name));
      row.appendChild(gone);
      row.appendChild(undo);
      if (button && button.name) {   /* so the next form post says which line went */
        var keep = document.createElement("input");
        keep.type = "hidden";
        keep.name = button.name;
        keep.value = button.value;
        if (form && form.id) keep.setAttribute("form", form.id);
        row.appendChild(keep);
      }
      line.hidden = true;
      if (input) input.disabled = true;
      line.parentNode.insertBefore(row, line.nextSibling);
      showEmpty(isEmpty());
      var sub = totals();
      if (quiet) return;
      undo.focus();
      say(fill(status && status.getAttribute("data-removed"), name, money(sub)));
      fire("remove", line, line.__qty, sub, function () { restore(row, true); }, function () { remove(line); });
    }
    function restore(row, quiet) {
      var line = row.previousElementSibling;
      if (!line || !line.classList.contains(c + "__line")) return;
      var input = inputOf(line), button = q("remove", line);
      line.hidden = false;
      if (input) input.disabled = false;
      row.parentNode.removeChild(row);
      if (line.__qty === undefined) line.__qty = sync(line, false);
      showEmpty(false);
      var sub = totals();
      if (quiet) return;
      if (button) button.focus();
      say(fill(status && status.getAttribute("data-restored"), nameOf(line), money(sub)));
      fire("restore", line, 0, sub, function () { remove(line, true); }, function () { var r = line.nextElementSibling; if (r && r.classList.contains(c + "__undo")) restore(r); });
    }

    /* ---- events */
    root.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("button") : null;
      if (!t || !root.contains(t)) return;
      if (t.classList.contains(c + "__step")) {
        var line = t.closest("." + c + "__line"), input = line && inputOf(line);
        if (!input || t.disabled) return;
        var had = document.activeElement === t;
        if (line.__qty === undefined) line.__qty = sync(line, false);
        input.value = line.__qty + Number(t.getAttribute("data-step")) * (parseInt(input.step, 10) || 1);
        changed(line, true);
        /* a button that has just been disabled can't keep focus: the field takes it, where a keyboard is in use */
        if (t.disabled && had && !(window.matchMedia && window.matchMedia("(pointer: coarse)").matches)) input.focus();
      } else if (t.classList.contains(c + "__restore")) {
        restore(t.closest("." + c + "__undo"));
      } else if (t.classList.contains(c + "__retry")) {
        var again = S.retry, panel = q("fail");
        S.retry = null;
        if (again) { if (panel) panel.hidden = true; again(); }
        else root.dispatchEvent(new CustomEvent("cartretry", { bubbles: true }));
      }
    });
    root.addEventListener("input", function (e) {
      var t = e.target;
      if (t.classList.contains(c + "__input")) changed(t.closest("." + c + "__line"), false);
      else if (t.classList.contains(c + "__code")) {   /* our own "enter a code" message goes once there is one */
        var msg = q("msg");
        if (msg && t.value.trim() && msg.textContent === msg.getAttribute("data-empty")) { msg.hidden = true; msg.textContent = ""; t.removeAttribute("aria-invalid"); }
      }
    });
    root.addEventListener("change", function (e) {
      if (e.target.classList.contains(c + "__input")) changed(e.target.closest("." + c + "__line"), true);
    });
    root.addEventListener("keydown", function (e) {   /* Enter in a quantity sets it; it doesn't post the form */
      if (e.key !== "Enter" || !e.target.classList || !e.target.classList.contains(c + "__input")) return;
      e.preventDefault();
      changed(e.target.closest("." + c + "__line"), true);
    });
    root.addEventListener("submit", function (e) {
      var form = e.target;
      if (form.classList.contains(c + "__drop")) {
        var line = form.closest("." + c + "__line");
        if (!line || !list) return;
        e.preventDefault();
        remove(line);
      } else if (form.classList.contains(c + "__entry")) {
        var code = q("code", form), msg = q("msg", form);
        if (!code) return;
        var show = function (text, bad) {
          if (msg) { msg.textContent = text; msg.hidden = !text; }
          if (bad) code.setAttribute("aria-invalid", "true"); else code.removeAttribute("aria-invalid");
        };
        if (!code.value.trim()) {
          e.preventDefault();
          show((msg && msg.getAttribute("data-empty")) || "", true);
          code.focus();
          return;
        }
        var go = root.dispatchEvent(new CustomEvent("cartpromo", { bubbles: true, cancelable: true, detail: {
          code: code.value.trim(), form: form, error: function (text) { show(text, true); }, ok: function (text) { show(text, false); }
        } }));
        if (!go) e.preventDefault();
      }
    });

    /* ---- start: show what the script drives, hide what it replaces; no amount is rewritten yet */
    lines().forEach(function (line) { line.__qty = sync(line, false); });
    each(qa("step"), function (b) { b.hidden = false; });
    var update = q("update");
    if (update) update.hidden = true;
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* carts drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGCart = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
