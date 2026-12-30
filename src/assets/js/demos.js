/* Kalai Kit · demos.js · what the demos do when you use them. Gallery only: none of this is in the copied code.
   Each part works by event delegation on the demos (.specimen), so cards drawn later need no setup.
   prefers-reduced-motion: changes still happen, without the movement; the hover preview and the count-up are off. */
(function () {
  "use strict";
  var calm = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  var fine = window.matchMedia ? matchMedia("(hover: hover) and (pointer: fine)") : { matches: true };
  var EASE = "cubic-bezier(.2, .8, .2, 1)";
  var SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>';
  var P = { check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>', file: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
    alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>', x: '<path d="M17 7 7 17M7 7l10 10"/>' };
  function icon(name, s, cls) { return SVG.replace("{cls}", cls || "").replace(/\{s\}/g, s).replace("{p}", P[name]); }
  function still() { return calm.matches; }
  function spec(el) { return el && el.closest ? el.closest(".specimen") : null; }
  function rootOf(el) { var sp = spec(el), n = el; if (!sp) return null; while (n && n.parentElement !== sp) n = n.parentElement; return n; }
  function blk(el) { var r = rootOf(el); return r ? r.classList[0] : ""; }
  function part(el, name, scope) { var b = blk(el); return b ? (scope || rootOf(el)).querySelector("." + b + "__" + name) : null; }
  function anim(el, frames, opts) { if (still() || !el.animate) return null; return el.animate(frames, Object.assign({ duration: 260, easing: EASE }, opts || {})); }
  function done(a, fn) { if (a) a.finished.then(fn, fn); else fn(); }
  function flip(els, change) {
    var first = els.map(function (e) { return e.getBoundingClientRect(); });
    change();
    els.forEach(function (e, i) {
      var l = e.getBoundingClientRect(), dx = first[i].left - l.left, dy = first[i].top - l.top;
      if (dx || dy) anim(e, [{ transform: "translate(" + dx + "px, " + dy + "px)" }, { transform: "none" }], { duration: 300 });
    });
  }
  var live = document.createElement("p");
  live.className = "ug-sr"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite");
  document.addEventListener("DOMContentLoaded", function () { document.body.appendChild(live); });
  function say(t) { live.textContent = ""; setTimeout(function () { live.textContent = t; }, 30); }
  /* the state a demo shows: the card or edge case it sits in, or its column in the state table */
  function stateOf(el) {
    var td = el.closest("td");
    if (td) { var tb = td.closest("table"), i = Array.prototype.indexOf.call(td.parentElement.children, td), th = tb && tb.tHead && tb.tHead.rows[0].cells[i]; return th ? th.textContent.trim().toLowerCase() : ""; }
    var host = el.closest("[data-id], [id]"); return host ? (host.getAttribute("data-id") || host.id || "").toLowerCase() : "";
  }
  /* a label without its icons: returns a function that puts the old words back */
  function relabel(btn, text) {
    var lab = Array.prototype.filter.call(btn.querySelectorAll("[class]"), function (x) { return /__label$/.test(x.classList[0]); })[0];
    var tn = null;
    if (!lab) { var w = document.createTreeWalker(btn, NodeFilter.SHOW_TEXT); for (var n = w.nextNode(); n; n = w.nextNode()) if (n.nodeValue.trim()) tn = n; }
    var old = lab ? lab.textContent : tn ? tn.nodeValue : "";
    if (lab) lab.textContent = text; else if (tn) tn.nodeValue = " " + text;
    return function () { if (lab) lab.textContent = old; else if (tn) tn.nodeValue = old; };
  }
  function words(btn) { return (btn.textContent || "").replace(/\s+/g, " ").trim(); }
  function lockWidth(el) { var w = el.getBoundingClientRect().width, old = el.style.minWidth; el.style.minWidth = w + "px"; return function () { el.style.minWidth = old; }; }

  /* 1 · selection glides: tabs, segmented controls, single-choice button groups. The click (or arrow key) is replayed
     inside a view transition, so the selected item's look slides to the new one. */
  var replaying = false;
  function groupFor(el) {
    var t;
    if ((t = el.closest('[role="tab"]'))) return { el: t, box: t.closest('[role="tablist"]'), sel: '[role="tab"][aria-selected="true"]' };
    if ((t = el.closest('[role="radio"]'))) return { el: t, box: t.closest('[role="radiogroup"]') || t.parentElement, sel: '[role="radio"][aria-checked="true"]' };
    var lab = el.closest("label"), inp = el.closest('input[type="radio"]') || (lab && lab.querySelector('input[type="radio"]'));
    if (inp && inp.name) { var box = inp.closest('[role="radiogroup"], fieldset') || rootOf(inp); return { el: inp, box: box, sel: 'input[type="radio"][name="' + inp.name + '"]:checked' }; }
    if ((t = el.closest("button[aria-pressed]"))) {
      var g = t.closest('[role="group"], [role="toolbar"]') || t.parentElement;
      if (g.querySelectorAll("button[aria-pressed]").length > 1 && g.querySelectorAll('button[aria-pressed="true"]').length === 1) return { el: t, box: g, sel: 'button[aria-pressed="true"]' };
    }
    return null;
  }
  function visual(el) { if (el.tagName !== "INPUT") return el; return el.closest("label") || (el.id && document.querySelector('label[for="' + el.id + '"]')) || el.parentElement; }
  function glide(g, run) {
    var cur = g.box && g.box.querySelector(g.sel);
    if (!cur || !document.startViewTransition || still()) return false;
    var from = visual(cur), to = null;
    from.style.viewTransitionName = "ug-sel";
    var t = document.startViewTransition(function () {
      from.style.viewTransitionName = "";
      replaying = true; try { run(); } finally { replaying = false; }
      var now = g.box.querySelector(g.sel); if (now && now !== cur) { to = visual(now); to.style.viewTransitionName = "ug-sel"; }
    });
    t.finished.then(clear, clear); t.ready.catch(function () {});
    function clear() { from.style.viewTransitionName = ""; if (to) to.style.viewTransitionName = ""; }
    return true;
  }
  document.addEventListener("click", function (e) {
    if (replaying || !e.isTrusted || !spec(e.target)) return;
    var g = groupFor(e.target); if (!g || !g.box) return;
    var cur = g.box.querySelector(g.sel); if (!cur || cur === g.el || g.el.disabled || g.el.getAttribute("aria-disabled") === "true") return;
    var target = g.el;
    if (glide(g, function () { target.click(); })) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  document.addEventListener("keydown", function (e) {
    if (replaying || !e.isTrusted || !/^(Arrow(Left|Right|Up|Down)|Home|End)$/.test(e.key) || e.altKey) return;
    var t = e.target.closest && e.target.closest('[role="tab"]'); if (!t || !spec(t)) return;
    var g = { el: t, box: t.closest('[role="tablist"]'), sel: '[role="tab"][aria-selected="true"]' }; if (!g.box) return;
    var init = { key: e.key, code: e.code, bubbles: true, cancelable: true, shiftKey: e.shiftKey, ctrlKey: e.ctrlKey, metaKey: e.metaKey };
    if (glide(g, function () { t.dispatchEvent(new KeyboardEvent("keydown", init)); })) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);

  /* 3 · sortable tables: a header's sort button sorts the rows and the rows slide to their places */
  function sortKey(t) {
    t = t.trim();
    if (/^[^\d-]{0,3}-?[\d,]+(\.\d+)?\s?%?$/.test(t)) return { n: parseFloat(t.replace(/[^\d.-]/g, "")) };
    var d = /\d{4}/.test(t) ? Date.parse(t) : NaN; if (!isNaN(d)) return { n: d };
    return { s: t.toLowerCase() };
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("th button"); if (!b || !spec(b) || !/__sort$/.test(b.classList[0])) return;
    var th = b.closest("th"), tr = th.parentElement, table = th.closest("table"), tb = table && table.tBodies[0]; if (!tb) return;
    var i = Array.prototype.indexOf.call(tr.children, th);
    var dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
    var down = Array.prototype.map.call(tr.querySelectorAll('th[aria-sort] button svg'), function (s) { return s.innerHTML; })[0];
    Array.prototype.forEach.call(tr.children, function (h) {
      if (h === th || !h.hasAttribute("aria-sort")) return;
      h.removeAttribute("aria-sort");
      var s = h.querySelector("button svg"); if (s && table.dataset.ugUpdown) s.innerHTML = table.dataset.ugUpdown;
    });
    var mine = b.querySelector("svg");
    if (mine && !table.dataset.ugUpdown && !th.hasAttribute("aria-sort")) table.dataset.ugUpdown = mine.innerHTML;
    if (mine && down) mine.innerHTML = down;
    th.setAttribute("aria-sort", dir);
    var rows = Array.prototype.filter.call(tb.rows, function (r) { return r.cells.length > i && !r.querySelector("[colspan]"); });
    var keyed = rows.map(function (r) { return { r: r, k: sortKey(r.cells[i].textContent) }; });
    keyed.sort(function (a, z) { var x = a.k.n !== undefined && z.k.n !== undefined ? a.k.n - z.k.n : String(a.k.s || a.k.n).localeCompare(String(z.k.s || z.k.n), undefined, { numeric: true }); return dir === "ascending" ? x : -x; });
    flip(rows, function () { keyed.forEach(function (o) { tb.appendChild(o.r); }); });
    say("Sorted by " + b.textContent.trim() + ", " + dir);
  });

  /* 4 · drag to reorder list rows and tree items with the mouse (Alt + ↑ ↓ from the keyboard); 13 · swipe a list row
     sideways on a touch screen to archive it */
  var ITEMS = '[data-ug="list"] [role="list"] > li, [role="tree"] [role="treeitem"]';
  function sibs(it) { return Array.prototype.filter.call(it.parentElement.children, function (x) { return x.matches(ITEMS); }); }
  function solidBg(el) { for (var n = el; n && n !== document.documentElement; n = n.parentElement) { var c = getComputedStyle(n).backgroundColor; if (c && c !== "transparent" && !/rgba\(.*,\s*0\)$/.test(c)) return c; } return ""; }
  var drag = null, swallow = false;
  document.addEventListener("pointerdown", function (e) {
    if (e.button !== 0 || drag) return;
    var it = e.target.closest && e.target.closest(ITEMS); if (!it || !spec(it)) return;
    if (e.target.closest('input, select, textarea, [contenteditable="true"]')) return;
    var touch = e.pointerType !== "mouse";
    if (touch && !it.closest('[data-ug="list"]')) return;
    if (!touch && e.target.closest("button")) return;
    drag = { it: it, id: e.pointerId, x0: e.clientX, y0: e.clientY, on: false, touch: touch, dx: 0 };
  });
  document.addEventListener("pointermove", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var dx = e.clientX - drag.x0, dy = e.clientY - drag.y0, it = drag.it;
    if (!drag.on) {
      if (drag.touch) { if (Math.abs(dx) < 10 || Math.abs(dx) < Math.abs(dy) * 1.4) { if (Math.abs(dy) > 10) drag = null; return; } }
      else if (Math.abs(dy) < 6) return;
      drag.on = true; try { it.setPointerCapture(e.pointerId); } catch (x) {}
      if (drag.touch) { it.classList.add("ug-swipe"); it.parentElement.style.overflow = "clip"; }
      else { it.classList.add("ug-lift"); it.style.background = solidBg(it); document.documentElement.classList.add("ug-dragging"); }
    }
    if (drag.touch) {
      drag.dx = dx; it.style.transform = "translateX(" + dx + "px)";
      it.style.setProperty("--ug-dx", Math.abs(dx) + "px"); it.classList.toggle("ug-swipe--left", dx < 0);
      it.classList.toggle("ug-swipe--far", Math.abs(dx) > it.offsetWidth * .35);
      return;
    }
    var others = sibs(it).filter(function (x) { return x !== it; }), k = 0;
    others.forEach(function (x) { var r = x.getBoundingClientRect(); if (r.top + r.height / 2 < e.clientY) k++; });
    var ref = others[k] || (others.length ? others[others.length - 1].nextSibling : null);
    if (ref !== it.nextSibling && ref !== it) {
      var before = it.getBoundingClientRect().top - (drag.t || 0);
      flip(others, function () { it.parentElement.insertBefore(it, ref); it.style.transform = "none"; });
      drag.y0 += it.getBoundingClientRect().top - before;
    }
    drag.t = e.clientY - drag.y0;
    it.style.transform = "translateY(" + drag.t + "px)";
  });
  function endDrag(e) {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    var d = drag, it = d.it; drag = null;
    if (!d.on) return;
    swallow = true; setTimeout(function () { swallow = false; }, 0);
    if (d.touch) {
      var far = Math.abs(d.dx) > it.offsetWidth * .35, list = it.parentElement;
      if (!far) { done(anim(it, [{ transform: it.style.transform }, { transform: "none" }], { duration: 200 }), reset); return; }
      var out = anim(it, [{ transform: it.style.transform, opacity: 1 }, { transform: "translateX(" + (d.dx < 0 ? -1 : 1) * it.offsetWidth + "px)", opacity: 0 }], { duration: 200 });
      done(out, function () {
        var h = it.offsetHeight; it.style.visibility = "hidden";
        done(anim(it, [{ height: h + "px" }, { height: "0px" }], { duration: 180 }), function () {
          it.hidden = true; say("Archived");
          setTimeout(function () { it.hidden = false; reset(); anim(it, [{ opacity: 0 }, { opacity: 1 }], { duration: 300 }); }, 2400);
        });
      });
      function reset() { it.style.transform = ""; it.style.visibility = ""; it.classList.remove("ug-swipe", "ug-swipe--left", "ug-swipe--far"); list.style.overflow = ""; }
      return;
    }
    var from = it.style.transform;
    it.classList.remove("ug-lift"); document.documentElement.classList.remove("ug-dragging");
    done(anim(it, [{ transform: from }, { transform: "none" }], { duration: 180 }), function () { it.style.transform = ""; it.style.background = ""; });
    it.style.transform = "";
    var n = sibs(it).indexOf(it) + 1; say("Moved to position " + n + " of " + sibs(it).length);
  }
  document.addEventListener("pointerup", endDrag);
  document.addEventListener("pointercancel", endDrag);
  document.addEventListener("click", function (e) { if (swallow) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  document.addEventListener("keydown", function (e) {
    if (!e.altKey || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
    var it = e.target.closest && e.target.closest(ITEMS); if (!it || !spec(it)) return;
    var s = sibs(it), i = s.indexOf(it), j = i + (e.key === "ArrowUp" ? -1 : 1); if (j < 0 || j >= s.length) return;
    e.preventDefault(); e.stopImmediatePropagation();
    var f = document.activeElement;
    flip(s, function () { it.parentElement.insertBefore(it, e.key === "ArrowUp" ? s[j] : s[j].nextSibling); });
    if (f && f.focus) f.focus({ preventScroll: true });
    say("Moved to position " + (j + 1) + " of " + s.length);
  }, true);

  /* 5 · tree folders open with their children sliding down (accordions do it in CSS) */
  if (window.MutationObserver) new MutationObserver(function (list) {
    list.forEach(function (m) {
      var it = m.target; if (!it.matches || !it.matches('[role="treeitem"][aria-expanded="true"]') || m.oldValue === "true" || !spec(it)) return;
      var g = it.querySelector(':scope > [role="group"]'); if (!g || g.hidden) return;
      anim(g, [{ height: "0px", opacity: 0, overflow: "hidden" }, { height: g.offsetHeight + "px", opacity: 1, overflow: "hidden" }], { duration: 220 });
    });
  }).observe(document.documentElement, { subtree: true, attributes: true, attributeFilter: ["aria-expanded"], attributeOldValue: true });

  /* 6 · toasts leave when their timer runs out, when closed or after Undo, and come back a moment later */
  function toastOf(el) { var t = el.closest('[class*="__toast"]'); return t && /__toast$/.test(t.classList[0]) ? t : null; }
  function dismiss(t) {
    if (t.dataset.ugLeaving) return; t.dataset.ugLeaving = "1";
    var focusIn = t.contains(document.activeElement);
    done(anim(t, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: "translateX(24px)" }], { duration: 200, easing: "ease-in" }), function () {
      var h = t.offsetHeight; t.style.visibility = "hidden";
      done(anim(t, [{ height: h + "px", marginBlock: getComputedStyle(t).marginBlock }, { height: "0px", marginBlock: "0px" }], { duration: 160 }), function () {
        t.hidden = true; t.style.visibility = "";
        if (focusIn) { var c = t.closest(".card, .edge, section"), f = c && c.querySelector(".act, button"); if (f) f.focus({ preventScroll: true }); }
        setTimeout(function () { var r = t.ugRestore; if (r) { r(); t.ugRestore = null; } t.hidden = false; delete t.dataset.ugLeaving; }, 2200);
      });
    });
  }
  document.addEventListener("animationend", function (e) {
    if (!/__timer$/.test(e.target.classList[0] || "") || !spec(e.target)) return;
    var t = toastOf(e.target); if (t) dismiss(t);
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b)) return;
    var t = toastOf(b); if (!t) return;
    if (/__close$/.test(b.classList[0])) dismiss(t);
    else if (/__action$/.test(b.classList[0])) {
      var txt = t.querySelector('[class$="__text"]'); if (txt) { var old = txt.textContent; txt.textContent = "Done. Changes undone."; t.ugRestore = function () { txt.textContent = old; }; }
      say("Changes undone"); setTimeout(function () { dismiss(t); }, 1400);
    }
  });

  /* 7 · form fields check themselves: on leaving a field, then live while it's wrong */
  function fieldRoot(f) { var r = rootOf(f); return r && (r.getAttribute("data-ug") === "field" || /^input-/.test(r.classList[0])) ? r : null; }
  function rule(f, r) {
    var c = r.classList[0], msg = r.querySelector("." + c + "__msg"), hint = msg ? (msg.ugOld !== undefined ? msg.ugHint : msg.textContent) : "";
    if (/lowercase letters, numbers and dashes/i.test(hint || "")) return { re: /^[a-z0-9-]*$/, say: "Use only lowercase letters, numbers and dashes." };
    if (f.type === "email") return { re: /^$|^[^\s@]+@[^\s@]+\.[^\s@]+$/, say: "Enter an email address like name@company.com.", onBlur: true };
    return f.required ? {} : null;
  }
  function check(f, typing) {
    var r = fieldRoot(f); if (!r) return; var ru = rule(f, r); if (!ru) return;
    var c = r.classList[0], msg = r.querySelector("." + c + "__msg"), v = f.value.trim(), bad = "";
    if (msg && msg.ugOld === undefined) { msg.ugOld = msg.innerHTML; msg.ugHint = msg.textContent; }
    if (f.required && !v && !typing) bad = "Enter " + ((r.querySelector("." + c + "__label") || {}).textContent || "a value").replace(/\s*\*$/, "").trim().toLowerCase() + ".";
    else if (ru.re && !ru.re.test(v) && !(typing && ru.onBlur && f.getAttribute("aria-invalid") !== "true")) bad = ru.say;
    var was = f.getAttribute("aria-invalid") === "true";
    if (bad) {
      f.setAttribute("aria-invalid", "true"); r.classList.remove(c + "--success");
      if (msg) { Array.prototype.slice.call(msg.childNodes).forEach(function (n) { if (!(n.nodeType === 1 && n.tagName.toLowerCase() === "svg")) n.remove(); }); msg.appendChild(document.createTextNode(bad)); }
      if (!was) anim(r.querySelector("." + c + "__control") || f, [{ transform: "translateX(0)" }, { transform: "translateX(-4px)" }, { transform: "translateX(4px)" }, { transform: "translateX(0)" }], { duration: 240 });
    } else {
      f.removeAttribute("aria-invalid");
      if (msg && msg.ugOld !== undefined && was) msg.innerHTML = msg.ugOld;
      r.classList.toggle(c + "--success", !!v && !typing);
    }
  }
  document.addEventListener("focusout", function (e) { if (e.target.matches && e.target.matches("input, textarea") && spec(e.target)) check(e.target, false); });
  document.addEventListener("input", function (e) { var f = e.target; if (f.matches && f.matches("input, textarea") && spec(f)) check(f, true); });

  /* 8 · action buttons: Saving… then Saved with a check, then back. 14 · Delete is held, not clicked */
  var PAST = { save: "Saved", publish: "Published", send: "Sent", create: "Created", export: "Exported", invite: "Invited", upload: "Uploaded",
    submit: "Submitted", apply: "Applied", update: "Updated", add: "Added", archive: "Archived", approve: "Approved", confirm: "Confirmed",
    share: "Shared", download: "Downloaded", import: "Imported", connect: "Connected", assign: "Assigned", pay: "Paid", upgrade: "Upgraded", deploy: "Deployed" };
  function isBtn(b) { return /^btn-[a-z0-9]+$/.test(b.classList[0] || "") && b === rootOf(b); }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b) || !isBtn(b) || b.disabled || b.getAttribute("aria-disabled") === "true" || b.dataset.ugBusy) return;
    var w = words(b), verb = (w.split(" ")[0] || "").toLowerCase(), past = PAST[verb]; if (!past || /^delete/i.test(w)) return;
    var c = b.classList[0], unlock = lockWidth(b), spin = null; b.dataset.ugBusy = "1";
    b.classList.add(c + "--loading"); b.setAttribute("aria-disabled", "true");
    if (!b.querySelector("." + c + "__spin")) { spin = document.createElement("span"); spin.className = c + "__spin"; spin.setAttribute("aria-hidden", "true"); b.appendChild(spin); }
    setTimeout(function () {
      b.classList.remove(c + "--loading"); if (spin) spin.remove();
      var back = relabel(b, past), tick = document.createElement("span");
      tick.className = "ug-tick"; tick.innerHTML = icon("check", 14, ""); b.insertBefore(tick, b.firstChild); say(past);
      setTimeout(function () { tick.remove(); back(); b.removeAttribute("aria-disabled"); unlock(); delete b.dataset.ugBusy; }, 1500);
    }, 900);
  });
  var hold = null;
  function holdable(el) { var b = el.closest && el.closest("button"); return b && spec(b) && /^delete\b/i.test(words(b)) && !/(…|\.\.\.)\s*$/.test(words(b)) /* "Delete workspace…" opens a confirmation: it is never held */ && !b.disabled && b.getAttribute("aria-disabled") !== "true" ? b : null; }
  document.addEventListener("pointerdown", function (e) {
    if (e.button !== 0) return; var b = holdable(e.target); if (!b || b.dataset.ugBusy) return;
    var bar = document.createElement("span"); bar.className = "ug-hold"; bar.setAttribute("aria-hidden", "true");
    if (getComputedStyle(b).position === "static") b.style.position = "relative";
    b.style.overflow = "hidden"; b.appendChild(bar);
    hold = { b: b, bar: bar, t: setTimeout(function () { finish(true); }, still() ? 600 : 900) };
  });
  function finish(ok) {
    if (!hold) return; var h = hold; hold = null; clearTimeout(h.t); h.bar.remove();
    var b = h.b, unlock = lockWidth(b), back = relabel(b, ok ? "Deleted" : "Hold to delete"); b.dataset.ugBusy = "1";
    if (ok) { say("Deleted"); swallowClick(b); }
    setTimeout(function () { back(); unlock(); b.style.overflow = ""; delete b.dataset.ugBusy; }, ok ? 1500 : 1100);
  }
  function swallowClick(b) { b.addEventListener("click", function k(e) { e.preventDefault(); e.stopImmediatePropagation(); b.removeEventListener("click", k, true); }, true); }
  ["pointerup", "pointercancel", "pointerleave"].forEach(function (ev) { document.addEventListener(ev, function (e) { if (hold && (ev !== "pointerleave" || e.target === hold.b)) { finish(false); } }, true); });
  document.addEventListener("click", function (e) {
    var b = holdable(e.target); if (!b || e.detail !== 0 || b.dataset.ugBusy) return; /* keyboard: Enter or Space deletes at once */
    var unlock = lockWidth(b), back = relabel(b, "Deleted"); b.dataset.ugBusy = "1"; say("Deleted");
    setTimeout(function () { back(); unlock(); delete b.dataset.ugBusy; }, 1500);
  });

  /* 9 · a change that fails rolls back: switches in a "save failed" demo flip, then shake back */
  document.addEventListener("change", function (e) {
    var f = e.target; if (!f.matches || !f.matches('input[type="checkbox"], input[type="radio"]') || !spec(f) || f.dataset.ugBack) return;
    if (!/fail|error|rollback/.test(stateOf(f))) return;
    if (f.closest('[data-ug="signature"]')) return; /* Draw and Type only switch the way to sign: nothing is saved, so nothing can fail */
    var was = !f.checked;
    setTimeout(function () {
      f.dataset.ugBack = "1"; f.checked = was; f.dispatchEvent(new Event("change", { bubbles: true })); delete f.dataset.ugBack;
      anim(rootOf(f), [{ transform: "translateX(0)" }, { transform: "translateX(-5px)" }, { transform: "translateX(5px)" }, { transform: "translateX(-3px)" }, { transform: "translateX(0)" }], { duration: 320 });
      say("Couldn't save. The change was undone.");
    }, 700);
  });

  /* 11 · numbers count up and meters fill the first time they come into view */
  var NUM = /^(\D*?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(.*)$/;
  function fmt(n, dec, sep) { var p = n.toFixed(dec).split("."); if (sep) p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ","); return p.join("."); }
  function count(el) {
    var tn = null; for (var n = el.firstChild; n; n = n.nextSibling) if (n.nodeType === 3 && n.nodeValue.trim()) { tn = n; break; }
    if (!tn) return; var orig = tn.nodeValue, m = orig.trim().match(NUM); if (!m) return;
    if (/\d\s+of\s+\d/.test(orig)) return;  /* a position ("2 of 4"), not an amount: counting it up would show "0 of 4" */
    var dec = m[3] ? m[3].length - 1 : 0, sep = m[2].indexOf(",") > -1, to = parseFloat(m[2].replace(/,/g, "") + (m[3] || ""));
    if (!(to > 0)) return;
    var t0 = performance.now(), dur = to < 20 ? 500 : 1000, fv = el.style.fontVariantNumeric; el.style.fontVariantNumeric = "tabular-nums";
    (function step(now) {
      var k = Math.min(1, (now - t0) / dur), ez = 1 - Math.pow(1 - k, 3);
      tn.nodeValue = m[1] + fmt(to * ez, dec, sep) + m[4];
      if (k < 1) requestAnimationFrame(step); else { tn.nodeValue = orig; el.style.fontVariantNumeric = fv; }
    })(t0);
  }
  function fill(el) { Array.prototype.filter.call(el.querySelectorAll("[class]"), function (f) { return /__(fill|seg)$/.test(f.classList[0]); }).forEach(function (f, i) { anim(f, [{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }], { duration: 900, delay: i * 60, easing: EASE, fill: "backwards" }); }); }
  /* not inside a control: a number there is part of its label (a day, a page), and counting it up would show the wrong one */
  var COUNT = /__(num|used|count|total)$/;
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return; io.unobserve(en.target); if (still()) return;
        var el = en.target;
        if (el.matches('[role="meter"], [role="progressbar"]')) fill(el); else count(el);
      });
    }, { threshold: .6 });
    var seen = function () {
      Array.prototype.forEach.call(document.querySelectorAll(".specimen [class]"), function (el) {
        if (el.ugSeen) return;
        if (el.matches('[role="meter"][aria-valuenow], [role="progressbar"][aria-valuenow]') || (COUNT.test(el.classList[0]) && !el.closest('[aria-live], [role="status"]') && !el.closest('button, a[href], [role="button"], [role="link"], [role="tab"], [role="option"]'))) { el.ugSeen = true; io.observe(el); }
      });
    };
    document.addEventListener("DOMContentLoaded", seen); window.addEventListener("load", seen);
    document.addEventListener("ug:drawn", seen);  /* specimens drawn later (complete.js): an edge case near the screen, another look */
  }

  /* 15 · copy buttons in a demo copy the value and turn into a check */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b) || !/__copy$/.test(b.classList[0]) || b.dataset.ugBusy) return;
    var c = blk(b), val = b.closest("dd, td, li, div"), txt = val && val.querySelector("." + c + "__text");
    var text = (txt || val || b).textContent.trim();
    try { var cp = navigator.clipboard && navigator.clipboard.writeText(text); if (cp && cp.catch) cp.catch(function () {}); } catch (x) {}
    var svg = b.querySelector("svg"), old = svg && svg.innerHTML, lab = b.getAttribute("aria-label");
    b.dataset.ugBusy = "1"; b.classList.add(b.classList[0] + "--done"); if (svg) svg.innerHTML = P.check; b.setAttribute("aria-label", "Copied"); say("Copied");
    if (svg) anim(svg, [{ transform: "scale(.6)" }, { transform: "scale(1.15)" }, { transform: "scale(1)" }], { duration: 300 });
    setTimeout(function () { b.classList.remove(b.classList[0] + "--done"); if (svg) svg.innerHTML = old; if (lab) b.setAttribute("aria-label", lab); delete b.dataset.ugBusy; }, 1600);
  });

  /* 16 · uploads: chosen or dropped files run a progress bar; the first one fails and Retry finishes it. Nothing is sent anywhere. */
  var failedOnce = false;
  function size(n) { return n >= 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB"; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); }
  function row(c, name, sz, st, pct) {
    var dot = name.lastIndexOf("."), base = dot > 0 ? name.slice(0, dot) : name, ext = dot > 0 ? name.slice(dot) : "", meta, acts = "";
    if (st === "failed") meta = icon("alert", 14, c + "__state") + "<span>Upload failed</span>";
    else if (st === "uploading") meta = "<span>" + sz + " · " + pct + "%</span>";
    else meta = icon("check", 14, c + "__state") + "<span>" + sz + "</span>";
    var h = '<li class="' + c + "__file " + c + "__file--" + st + '" data-size="' + sz + '">' + icon("file", 20, c + "__ficon") +
      '<span class="' + c + '__name" title="' + esc(name) + '"><span class="' + c + '__base">' + esc(base) + '</span><span class="' + c + '__ext">' + esc(ext) + "</span></span>" +
      '<span class="' + c + '__meta">' + meta + "</span>";
    if (st === "uploading") h += '<span class="' + c + '__bar" role="progressbar" aria-label="Uploading ' + esc(name) + '" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct + '"><span class="' + c + '__fill" style="--_v: ' + pct + '"></span></span>';
    if (st === "failed") acts += '<button class="' + c + "__btn " + c + '__btn--text" type="button" aria-label="Retry ' + esc(name) + '">Retry</button>';
    acts += '<button class="' + c + '__btn" type="button" aria-label="' + (st === "uploading" ? "Cancel upload of " : "Remove ") + esc(name) + '">' + icon("x", 16, c + "__x") + "</button>";
    return h + '<span class="' + c + '__acts">' + acts + "</span></li>";
  }
  function swap(li, html) { var t = document.createElement("ul"); t.innerHTML = html; var n = t.firstChild; li.replaceWith(n); return n; }
  function status(r) { var c = r.classList[0], s = r.querySelector("." + c + "__sr"), L = r.querySelectorAll("." + c + "__file"); if (!s) return;
    var st = Array.prototype.map.call(L, function (x) { return x.className; }).join(" ");
    s.textContent = /--uploading/.test(st) ? "Uploading files…" : /--failed/.test(st) ? "Some files didn't upload. Retry or remove them." : "All files uploaded."; }
  function run(li, name, sz, fail) {
    var r = rootOf(li), c = r.classList[0], pct = 0; li = swap(li, row(c, name, sz, "uploading", 0)); status(r);
    (function tick() {
      if (!li.isConnected) return;
      pct = Math.min(100, pct + 8 + Math.round(Math.random() * 14));
      if (fail && pct >= 60) { li = swap(li, row(c, name, sz, "failed")); status(r); say(name + " didn't upload"); return; }
      if (pct >= 100) { li = swap(li, row(c, name, sz, "done")); status(r); say(name + " uploaded"); anim(li.querySelector("." + c + "__state") || li, [{ transform: "scale(.4)" }, { transform: "scale(1)" }], { duration: 260 }); return; }
      var bar = li.querySelector("." + c + "__bar"), f = li.querySelector("." + c + "__fill"), m = li.querySelector("." + c + "__meta span");
      bar.setAttribute("aria-valuenow", pct); f.style.setProperty("--_v", pct); if (m) m.textContent = sz + " · " + pct + "%";
      setTimeout(tick, still() ? 160 : 220);
    })();
  }
  document.addEventListener("change", function (e) {
    var inp = e.target; if (inp.type !== "file" || !spec(inp)) return;
    var r = rootOf(inp), c = r.classList[0], list = r.querySelector("." + c + "__list");
    if (!r.querySelector("." + c + "__sr")) return;   /* a look with no status line shows its own state from the chosen file (:valid): keep the file */
    if (!list) { list = document.createElement("ul"); list.className = c + "__list"; list.setAttribute("aria-label", "Uploaded files"); var s = r.querySelector("." + c + "__sr"); r.insertBefore(list, s || null); }
    Array.prototype.slice.call(inp.files || [], 0, 5).forEach(function (f) {
      var li = document.createElement("li"); list.appendChild(li); var fail = !failedOnce; failedOnce = true; run(li, f.name, size(f.size), fail);
    });
    r.classList.remove(c + "--dragover");
    try { inp.value = ""; } catch (x) {}
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b) || !/__btn$/.test(b.classList[0])) return;
    var li = b.closest("li"), r = rootOf(b); if (!li || !r || !r.contains(li)) return; /* a row of the specimen, never the gallery card around it */ var c = r.classList[0];
    var name = (li.querySelector("." + c + "__name") || {}).title || "file", sz = li.dataset.size || ((li.querySelector("." + c + "__meta") || {}).textContent || "").split("·")[0].trim() || "1.2 MB";
    if (/Retry/i.test(b.textContent)) { run(li, name, /\d/.test(sz) ? sz : "1.2 MB", false); return; }
    var h = li.offsetHeight;
    done(anim(li, [{ opacity: 1, height: h + "px" }, { opacity: 0, height: "0px" }], { duration: 200 }), function () {
      li.hidden = true; status(r); say("Removed " + name);
      if (!li.dataset.ugNew) setTimeout(function () { li.hidden = false; status(r); anim(li, [{ opacity: 0 }, { opacity: 1 }]); }, 2600);
    });
  });
  ["dragenter", "dragover"].forEach(function (ev) { document.addEventListener(ev, function (e) { var z = e.target.closest && e.target.closest("label"); var r = z && spec(z) && rootOf(z); if (r && r.querySelector('input[type="file"]')) r.classList.add(r.classList[0] + "--dragover"); }); });
  ["dragleave", "drop"].forEach(function (ev) { document.addEventListener(ev, function (e) { var r = spec(e.target) && rootOf(e.target); if (r && r.querySelector('input[type="file"]')) r.classList.remove(r.classList[0] + "--dragover"); }); });

  /* 17 · a comment thread shows someone typing the first time it comes into view */
  if ("IntersectionObserver" in window) {
    var tio = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return; tio.unobserve(en.target);
        var r = en.target, c = r.classList[0], list = r.querySelector("." + c + "__list"); if (!list) return;
        var other = r.querySelector("." + c + "__comment:not(." + c + "__comment--own)") || r.querySelector("." + c + "__comment");
        var av = other && other.querySelector("." + c + "__avatar"), nm = other && other.querySelector("." + c + "__name");
        var who = nm ? nm.textContent.trim().split(" ")[0] : "Someone";
        setTimeout(function () {
          var li = document.createElement("li"); li.className = "ug-typing"; li.setAttribute("aria-hidden", "true");
          li.innerHTML = (av ? av.outerHTML : "") + "<span>" + esc(who) + " is typing</span><span class=\"ug-typing__dots\"><i></i><i></i><i></i></span>";
          list.appendChild(li); anim(li, [{ opacity: 0, transform: "translateY(4px)" }, { opacity: 1, transform: "none" }]);
          setTimeout(function () { done(anim(li, [{ opacity: 1 }, { opacity: 0 }], { duration: 200 }), function () { li.remove(); }); }, 3400);
        }, 1200);
      });
    }, { threshold: .5 });
    var watch = function () { Array.prototype.forEach.call(document.querySelectorAll('.specimen > [data-ug="comments"]'), function (r) { if (!r.ugWatch) { r.ugWatch = true; tio.observe(r); } }); };
    document.addEventListener("DOMContentLoaded", watch); document.addEventListener("ug:drawn", watch);
  }

  /* 18 · bulk selection: Shift-click a row checkbox to select a range; the bulk bar leaves on Clear and slides back */
  var lastBox = null;
  document.addEventListener("click", function (e) {
    var b = e.target; if (!b.matches || !b.matches('input[type="checkbox"]') || !spec(b)) return;
    var scope = b.closest("tbody, [role='list'], ul, ol"); if (!scope) { lastBox = null; return; }
    var all = Array.prototype.filter.call(scope.querySelectorAll('input[type="checkbox"]'), function (x) { return !x.disabled; });
    if (e.shiftKey && lastBox && lastBox !== b && all.indexOf(lastBox) > -1) {
      var a = all.indexOf(lastBox), z = all.indexOf(b), lo = Math.min(a, z), hi = Math.max(a, z);
      for (var i = lo; i <= hi; i++) if (all[i] !== b && all[i].checked !== b.checked) { all[i].checked = b.checked; all[i].dispatchEvent(new Event("change", { bubbles: true })); }
      say((hi - lo + 1) + " rows " + (b.checked ? "selected" : "cleared"));
    }
    lastBox = b;
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b)) return;
    var r = rootOf(b); if (!r || !/^bulk-/.test(r.classList[0])) return; var c = r.classList[0];
    if (/__clear$/.test(b.classList[0])) {
      done(anim(r, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: "translateY(16px)" }], { duration: 200, easing: "ease-in" }), function () {
        r.style.visibility = "hidden"; say("Selection cleared");
        setTimeout(function () { r.style.visibility = ""; anim(r, [{ opacity: 0, transform: "translateY(16px)" }, { opacity: 1, transform: "none" }], { duration: 320 }); }, 1800);
      });
    } else if (/__all$/.test(b.classList[0])) {
      var cnt = r.querySelector("." + c + "__count"); if (!cnt) return;
      if (!b.ugOld) { b.ugOld = b.textContent; cnt.ugOld = cnt.textContent; var n = (b.textContent.match(/[\d,]+/) || [""])[0]; cnt.textContent = n + " selected"; b.textContent = "Select only " + cnt.ugOld.replace(/\D+$/, "").trim(); count(cnt); }
      else { b.textContent = b.ugOld; cnt.textContent = cnt.ugOld; b.ugOld = null; }
    }
  });

  /* 24 · approvals, rules and imports: no server here either. A decision takes a moment and holds; a rule is tried on forty
     made-up expenses; an import counts up and is done */
  document.addEventListener("ug:approval", function (e) {
    if (!spec(e.target) || e.detail.action === "undo") return;
    e.preventDefault();
    setTimeout(e.detail.done, 700);
  });
  document.addEventListener("ug:rules", function (e) {
    if (!spec(e.target) || !e.detail.valid || !e.detail.count) return;
    var said = e.target.querySelector('[class$="__count"]'), old = said && (said.ugSaid = said.ugSaid || said.textContent); if (!old) return;
    var teams = ["Design", "Sales", "Support"], kinds = ["Travel", "Software", "Meals"], hit = 0;
    for (var i = 0; i < 40; i++) if (UGRules.test(e.detail.value, { amount: (i * 137) % 900, team: teams[i % 3], category: kinds[(i * 7) % 3], note: i % 4 ? "taxi" : "", date: "2025-0" + (i % 9 + 1) + "-12", plan: i % 3 ? "Free" : "Team", invites: i % 6 })) hit++;
    setTimeout(function () { e.detail.count(/^Matches/.test(old) ? "Matches " + (hit === 40 ? "all" : hit || "none") + " of 40 expenses" : old); }, 500);
  });
  document.addEventListener("ug:import", function (e) {
    if (!spec(e.target)) return;
    e.preventDefault();
    var all = e.detail.rows.length, n = 0;
    (function step() { n++; if (n > all) return e.detail.done(); e.detail.progress(n); setTimeout(step, Math.max(60, 900 / all)); })();
  });

  /* 23 · data grids: no server here, so each cell takes a moment to save and works */
  document.addEventListener("ug:cell", function (e) {
    if (!spec(e.target)) return;
    e.preventDefault();
    setTimeout(e.detail.done, 600);
  });

  /* 22 · save bars: there is no server here, so a save takes a second and works; a bar with no form around it comes back */
  document.addEventListener("ug:save", function (e) {
    if (!spec(e.target)) return;
    e.preventDefault();
    setTimeout(function () {
      e.detail.done();
      if (!e.detail.form) setTimeout(function () { if (window.UGSavebar) UGSavebar.state(e.target); }, 2200);
    }, 1100);
  });

  /* 21 · keyboard map (Guidelines): a key pressed in the demo lights its cap and the table rows about it */
  function keyTok(e) {
    if (e.key === " ") return "Space";
    if (e.key.length === 1 && /[a-z]/i.test(e.key)) return "letter";
    return e.key;
  }
  function flash(els, cls, ms) { els.forEach(function (x) { x.classList.add(cls); clearTimeout(x.ugT); x.ugT = setTimeout(function () { x.classList.remove(cls); }, ms); }); }
  document.addEventListener("keydown", function (e) {
    var map = e.target.closest && e.target.closest("[data-kmap]"); if (!map || !e.target.closest(".kmap__demo")) return;
    var toks = [keyTok(e)]; if (e.shiftKey && toks[0] !== "Shift") toks.push("Shift"); if (e.ctrlKey) toks.push("Control"); if (e.metaKey) toks.push("Meta");
    var caps = [], rows = [], gl = map.closest(".gl");
    toks.forEach(function (t) {
      caps = caps.concat(Array.prototype.slice.call(map.querySelectorAll('.kmap__key[data-k="' + t + '"]')));
      rows = rows.concat(Array.prototype.slice.call(gl.querySelectorAll('tr[data-keys~="' + t + '"]')));
    });
    flash(caps, "is-down", 260); flash(rows, "is-hit", 1100);
  }, true);

  /* 22 · state buttons: a button with a __bar part runs 0 to 100% (data-state="busy" and --_p), one with a __done part shows
     data-state="done"; both go back by themselves. The copied looks only style these states: the app sets them */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b || !spec(b) || b !== rootOf(b) || b.disabled || b.dataset.ugBusy) return;
    var c = b.classList[0], bar = b.querySelector("." + c + "__bar"), fin = b.querySelector("." + c + "__done"); if (!bar && !fin) return;
    b.dataset.ugBusy = "1"; b.setAttribute("aria-disabled", "true");
    function reset() { b.removeAttribute("data-state"); b.style.removeProperty("--_p"); b.removeAttribute("aria-disabled"); delete b.dataset.ugBusy; }
    if (fin) { b.setAttribute("data-state", "done"); say(words(fin)); setTimeout(reset, 1800); return; }
    b.setAttribute("data-state", "busy"); b.style.setProperty("--_p", "0");
    var t0 = Date.now(), D = 2400, tick = setInterval(function () {
      var p = Math.min(100, Math.floor((Date.now() - t0) / D * 100)); if (still()) p = Math.min(100, Math.floor(p / 25) * 25);
      b.style.setProperty("--_p", String(p));
      if (p >= 100) { clearInterval(tick); say("Download complete"); setTimeout(reset, 600); }
    }, 40);
  });

  /* 23 · a lone toggle button (aria-pressed, not one of a group) flips on click; a __count inside goes up or down by one */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button[aria-pressed]"); if (!b || !spec(b) || b !== rootOf(b) || b.disabled) return;
    var on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(on));
    var n = b.querySelector('[class$="__count"]');
    if (n) { var v = parseInt(n.textContent.replace(/\D/g, ""), 10) || 0; n.textContent = String(v + (on ? 1 : -1)); }
    say(words(b) + (on ? ", on" : ", off"));
  });

  /* 24 · hold to confirm: a button with data-hold="<ms>" fills while it is held (pointer, Space or Enter) and is done
     when the time is up; letting go early cancels. */
  var held = null;
  function holdStart(b) {
    if (held || b.disabled || b.getAttribute("data-state") === "done") return;
    b.setAttribute("data-state", "holding");
    held = { b: b, t: setTimeout(function () {
      var h = held; held = null; h.b.setAttribute("data-state", "done");
      var ok = h.b.querySelector('[class$="__ok"]'); say(ok ? words(ok) : "Done");
      setTimeout(function () { h.b.removeAttribute("data-state"); }, 2000);
    }, parseInt(b.getAttribute("data-hold"), 10) || 1200) };
  }
  function holdEnd() { if (!held) return; clearTimeout(held.t); held.b.removeAttribute("data-state"); held = null; }
  function holdBtn(el) { var b = el.closest && el.closest("button[data-hold]"); return b && spec(b) ? b : null; }
  document.addEventListener("pointerdown", function (e) { var b = e.button === 0 && holdBtn(e.target); if (b) { e.preventDefault(); b.focus(); holdStart(b); } });
  ["pointerup", "pointercancel", "pointerleave"].forEach(function (ev) { document.addEventListener(ev, function (e) { if (held && (ev !== "pointerleave" || e.target === held.b)) holdEnd(); }, true); });
  document.addEventListener("keydown", function (e) { var b = (e.key === " " || e.key === "Enter") && !e.repeat && holdBtn(e.target); if (b) { e.preventDefault(); holdStart(b); } else if (held && (e.key === " " || e.key === "Enter")) e.preventDefault(); });
  document.addEventListener("keyup", function (e) { if (e.key === " " || e.key === "Enter") holdEnd(); });
  document.addEventListener("contextmenu", function (e) { if (holdBtn(e.target)) e.preventDefault(); });

  /* 20 · Replay on a Creative card: restart every CSS animation in its demo (the markup stays, so scripts stay bound) */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-replay]"), card = b && b.closest(".card"), sp = card && card.querySelector(".specimen");
    if (!sp) return;
    sp.classList.add("ug-replay"); void sp.offsetWidth; sp.classList.remove("ug-replay");
    b.classList.remove("is-done"); void b.offsetWidth; b.classList.add("is-done");
  });

  /* 19 · hover a look for a moment and a cursor plays it: hover, press, loading when the look has it, keyboard focus */
  function loadingCell(card) {
    var name = card.querySelector(".card__name"), mx = document.querySelector(".matrix table"); if (!name || !mx) return null;
    var heads = Array.prototype.map.call(mx.tHead.rows[0].cells, function (th) { return th.textContent.trim().toLowerCase(); });
    var col = -1; heads.forEach(function (h, i) { if (col < 0 && /^(loading|skeleton|saving|uploading|busy)$/.test(h)) col = i; }); if (col < 0) return null;
    var want = name.textContent.trim(), tr = Array.prototype.filter.call(mx.tBodies[0].rows, function (r) { return r.cells[0].textContent.trim() === want; })[0];
    var sp = tr && tr.cells[col] && tr.cells[col].querySelector(".specimen"); if (sp) return sp.innerHTML;
    /* States shows one look's row (FG-24B): draw this look's cells instead */
    var cells = window.UG && UG.stateCells && UG.stateCells(want); return cells && cells[col - 1] != null ? cells[col - 1] : null;
  }
  function targetIn(sp) {
    var els = sp.querySelectorAll('button, a[href], input:not([type="hidden"]), [role="tab"], [role="switch"], summary, [tabindex="0"]');
    for (var i = 0; i < els.length; i++) { var r = els[i].getBoundingClientRect(); if (r.width > 4 && r.height > 4 && !els[i].disabled) return els[i]; } return null;
  }
  /* a look's demo frame: a card's canvas on a component page, a tile's canvas on the overview */
  function frameOf(box) { return box && box.querySelector(box.classList.contains("ov") ? ".ov__canvas" : ".canvas"); }
  /* where a state shows: switch it on with transitions off, and see which elements change. The cursor aims at the first
     of them, so the pointer always lands where the highlight appears (forced styles can mark a part, not the first button) */
  var PROPS = ["backgroundColor", "backgroundImage", "color", "borderTopColor", "borderBottomColor", "boxShadow", "outlineStyle", "outlineColor", "transform", "translate", "textDecorationLine", "opacity"];
  var calmSheet = null;
  function shows(sp, force, frame) {
    var box = frame.getBoundingClientRect();
    function seen(r) { var x = r.left + r.width / 2, y = r.top + r.height / 2; return r.width > 2 && r.height > 2 && x > box.left + 4 && x < box.right - 4 && y > box.top + 4 && y < box.bottom - 4; }
    if (!calmSheet) { calmSheet = document.createElement("style"); calmSheet.textContent = ".ug-measure, .ug-measure * { transition: none !important; animation: none !important; }"; document.head.appendChild(calmSheet); }
    var els = Array.prototype.slice.call(sp.querySelectorAll("*")), keep = sp.dataset.force;
    sp.classList.add("ug-measure"); delete sp.dataset.force;
    var before = els.map(function (e) { var c = getComputedStyle(e); return PROPS.map(function (k) { return c[k]; }).join("|"); });
    sp.dataset.force = force;
    var hit = null;
    for (var i = 0; i < els.length && !hit; i++) {
      var c = getComputedStyle(els[i]);
      if (PROPS.map(function (k) { return c[k]; }).join("|") !== before[i] && seen(els[i].getBoundingClientRect())) hit = els[i];
    }
    if (keep) sp.dataset.force = keep; else delete sp.dataset.force;
    sp.classList.remove("ug-measure");
    if (!hit) return null;
    /* aim at the control the changed part belongs to (an icon inside a button: the button) */
    var ctl = hit.closest('button, a[href], input, select, textarea, summary, label, [role="tab"], [role="switch"], [role="option"], [role="menuitem"], [role="radio"], [tabindex]');
    return ctl && sp.contains(ctl) && seen(ctl.getBoundingClientRect()) ? ctl : hit;
  }
  function play(card) {
    var canvas = frameOf(card), sp = canvas && canvas.querySelector(".specimen"); if (!sp) return null;
    /* a look whose hover and press change nothing in view gets no cursor: pressing empty air would look broken */
    var el = shows(sp, "hover", canvas) || shows(sp, "active", canvas); if (!el) return null;
    var loading = loadingCell(card), stop = false, timers = [], away = null;
    function show() { if (!loading || away) return; away = document.createDocumentFragment(); while (sp.firstChild) away.appendChild(sp.firstChild); sp.innerHTML = loading; }
    function back() { if (!away) return; sp.innerHTML = ""; sp.appendChild(away); away = null; }
    var cur = document.createElement("span"); cur.className = "ug-cursor"; cur.setAttribute("aria-hidden", "true");
    cur.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24"><path d="M5 3l14 8-6 1.6L10 19z" fill="#111318" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>';
    if (getComputedStyle(canvas).position === "static") canvas.style.position = "relative"; canvas.appendChild(cur);
    function at(ms, fn) { timers.push(setTimeout(function () { if (!stop) fn(); }, ms)); }
    /* the arrow's tip sits 4px right and 2px down of the cursor box: put the tip on the middle of the target */
    function place() { var c = canvas.getBoundingClientRect(), r = (el.isConnected ? el : targetIn(sp) || el).getBoundingClientRect(); return { x: r.left - c.left + r.width / 2 - 4 - canvas.clientLeft, y: r.top - c.top + r.height / 2 - 2 - canvas.clientTop }; }
    function loop() {
      var c = canvas.getBoundingClientRect(), p = place();
      cur.style.transition = "none"; cur.style.transform = "translate(" + (c.width - 28) + "px," + (c.height - 24) + "px)"; cur.style.opacity = "0";
      void cur.offsetWidth; cur.style.transition = "";
      at(60, function () { cur.style.opacity = "1"; cur.style.transform = "translate(" + p.x + "px," + p.y + "px)"; });
      at(700, function () { sp.dataset.force = "hover"; });
      at(1350, function () { sp.dataset.force = "active"; cur.classList.add("ug-cursor--down"); });
      at(1550, function () { cur.classList.remove("ug-cursor--down"); delete sp.dataset.force; show(); });
      at(loading ? 2700 : 1700, function () { if (loading) { back(); anim(sp, [{ opacity: .35 }, { opacity: 1 }], { duration: 360 }); } cur.style.opacity = "0"; sp.dataset.force = "focus"; });
      at(loading ? 3700 : 2700, function () { delete sp.dataset.force; });
      at(loading ? 4300 : 3300, loop);
    }
    loop();
    return function () { stop = true; timers.forEach(clearTimeout); delete sp.dataset.force; back(); cur.remove(); };
  }
  /* the card's name link covers the whole card (a click opens the Inspector; on the overview, the component), so the pointer's
     position says when it's over the demo */
  var hov = null;
  function leave() { if (!hov) return; clearTimeout(hov.t); if (hov.stop) hov.stop(); hov = null; }
  document.addEventListener("pointermove", function (e) {
    if (e.pointerType !== "mouse" || !fine.matches || still()) { leave(); return; }
    var card = e.target.closest && e.target.closest(".card, .ov"), canvas = frameOf(card), r = canvas && canvas.getBoundingClientRect();
    var inside = r && e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
    if (!inside) { leave(); return; }
    if (hov && hov.canvas === canvas) return;
    leave(); hov = { canvas: canvas, used: false, stop: null };
    var h = hov; h.t = setTimeout(function () { if (hov === h && !h.used) h.stop = play(card); }, 900);
  }, { passive: true });
  document.addEventListener("pointerout", function (e) { if (!e.relatedTarget) leave(); });
  ["pointerdown", "keydown", "focusin", "scroll"].forEach(function (ev) { document.addEventListener(ev, function () {
    if (!hov) return; clearTimeout(hov.t); hov.used = true; if (hov.stop) { hov.stop(); hov.stop = null; }
  }, true); });
})();

/* Guidelines, Touch: the finger dots act their gestures out twice when the list scrolls into view (hover replays one) */
(function () {
  "use strict";
  var list = document.querySelector("[data-gst]");
  if (!list || !window.IntersectionObserver) return;
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { list.classList.add("is-in"); io.disconnect(); } });
  }, { threshold: 0.5 });
  io.observe(list);
})();

/* Previews hold still while you use them. Canvases centre their specimen, so anything that changes size when it's
   used (a menu that opens, an accordion, a tree, a date picker) used to move its own trigger. The first press or
   key inside a preview pins the specimen where it sits: it keeps that spot, its canvas keeps at least that height,
   and growth goes downward. A resize, or an Inspector control outside the specimen, lets it centre again.
   Gallery only: the copied code is untouched. */
(function () {
  "use strict";
  var pinned = [];
  function pin(sp) {
    if (sp.ugPin) return;
    var box = sp.parentElement; if (!box) return;
    var cs = getComputedStyle(box); if (cs.display.indexOf("grid") < 0 && cs.display.indexOf("flex") < 0) return;
    var b = box.getBoundingClientRect(), r = sp.getBoundingClientRect(), rtl = getComputedStyle(sp).direction === "rtl";
    var top = r.top - b.top - box.clientTop - parseFloat(cs.paddingTop);
    var side = rtl ? (b.right - r.right - box.clientLeft - parseFloat(cs.paddingRight)) : (r.left - b.left - box.clientLeft - parseFloat(cs.paddingLeft));
    var was = { s: sp.getAttribute("style"), b: box.style.minHeight };
    /* measure the component inside before anything moves: a stretched specimen shrinks once it is set to start, and
       measured after that, its centred child had lost its offset and jumped (sliders jumped 64px on the first press) */
    var ch = sp.children.length === 1 ? sp.firstElementChild : null, kid = null;
    var sc = getComputedStyle(sp), cr = ch && ch.getBoundingClientRect(), sr = r;
    sp.style.alignSelf = "start"; sp.style.justifySelf = "start";
    sp.style.marginTop = Math.max(0, top) + "px";  /* top already counts the specimen's own margin */
    sp.style.marginInlineStart = Math.max(0, side) + "px";
    box.style.minHeight = b.height + "px";
    /* and one level down: the component inside the specimen, which the specimen centres in turn */
    if (ch) {
      if (sc.display.indexOf("flex") > -1 || sc.display.indexOf("grid") > -1) {
        kid = { el: ch, s: ch.getAttribute("style") };
        var x = rtl ? (sr.right - cr.right - parseFloat(sc.paddingRight)) : (cr.left - sr.left - parseFloat(sc.paddingLeft));
        var y = cr.top - sr.top - parseFloat(sc.paddingTop);
        sp.style.justifyContent = "flex-start"; sp.style.justifyItems = "start"; sp.style.alignItems = "flex-start"; sp.style.alignContent = "start";
        ch.style.marginInlineStart = x + "px"; ch.style.marginTop = y + "px";  /* may be negative: a child pulled up by its own margin (table rows) */
        ch.style.minWidth = Math.round(cr.width) + "px";  /* it may grow while something is open, never shrink under the pointer */
      }
    }
    sp.ugPin = { box: box, was: was, kid: kid }; pinned.push(sp);
  }
  function unpin(sp) {
    var p = sp.ugPin; if (!p) return;
    if (p.was.s == null) sp.removeAttribute("style"); else sp.setAttribute("style", p.was.s);
    p.box.style.minHeight = p.was.b;
    if (p.kid) { if (p.kid.s == null) p.kid.el.removeAttribute("style"); else p.kid.el.setAttribute("style", p.kid.s); }
    sp.ugPin = null;
  }
  function all() { pinned.forEach(unpin); pinned = []; }
  function from(e) {
    var sp = e.target.closest && e.target.closest(".canvas > .specimen, .insp__canvas > .insp__spec, .pg__canvas > .pg__spec");
    if (sp) pin(sp);
  }
  document.addEventListener("pointerdown", from, true);
  document.addEventListener("keydown", function (e) { if (e.key !== "Tab" && e.key !== "Shift") from(e); }, true);
  var t; window.addEventListener("resize", function () { clearTimeout(t); t = setTimeout(all, 120); });
  /* the Inspector re-renders its specimen from controls outside it: centre the new one */
  ["input", "change", "click"].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var insp = e.target.closest && e.target.closest("[data-insp]");
      if (insp && !e.target.closest(".insp__spec")) insp.querySelectorAll(".insp__spec").forEach(unpin);
    }, true);
  });
})();
