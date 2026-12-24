/* UI Gallery · signature.js · signature pads for data-ug="signature". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (sig-card__pad → __pad): __pad, holding __draw
   (shipped hidden) with the __surface (an inline <svg> with a viewBox, data-empty and data-drawn for its name, and
   tabindex="-1") and __typed (a label) with the __input; __pick (the two radios, value "draw" and "type"; Draw is
   shipped disabled); __hint and __error (each with data-draw and data-type: the words for each way to sign); __undo
   and __clear (shipped hidden), __adopt (the submit button), __store (a hidden field for the strokes) and __status
   (role="status" with data-added, data-undone, data-cleared and data-restored). Any part may be left out: with no
   __surface it is a typed signature, with no __input a drawn one. The root is a <form>, or any element holding one.
   - Without this script the markup is a form that takes a typed name. With it Draw is enabled and the way named in
     data-start on the root is chosen; the root carries data-mode="draw" or "type" from then on.
   - Drawing: Pointer Events on the surface, so a mouse, a finger and a pen work the same. Only the primary pointer
     draws, and it is captured. Each stroke is one <path class="…__stroke"> appended to the surface, in the surface's
     own viewBox units, joined with curves; a tap leaves a dot. A cancelled touch takes its stroke with it. While the
     pointer is down the root has data-state="drawing". There is no canvas, no image and no data URL.
   - Undo takes back the last stroke; Clear empties the pad (or the name field) and Undo straight after it puts the
     strokes back. With nothing to undo or clear a button gets aria-disabled="true" and stays focusable. Each says
     what it did in __status. Switching between Draw and Type keeps what each side holds.
   - Adopt (the form's submit): with nothing drawn or typed nothing is posted; __error gets its words for the way
     chosen, the root gets data-state="error", and focus moves to the name field or the surface, which the error
     describes. Otherwise the root gets data-state="signed", __status says data-added, __store gets the strokes as
     JSON, and "ug:sign" fires on the root (bubbles, cancelable) with detail { mode: "draw" | "type", name (the typed
     name, "" when drawn), strokes (path data, [] when typed), viewBox, at (the device's time, ISO 8601) }. The form
     then posts as it would without the script; call preventDefault() on the event to keep the page. A form with no
     action attribute is never posted.
   - Any change after that takes the signed state away again and fires "ug:unsign" (bubbles).
   - aria-disabled="true" on the root switches everything off (the script keeps the controls' disabled in step).
   The script stores nothing, sends nothing and sets no cookie. Ids and names are never guessed: parts are reached by
   class inside the root, so two pads on a page don't meet. root._ugSignature is { root, get(), clear() }. */
(function () {
  "use strict";
  var SEL = '[data-ug="signature"]';
  var NS = "http://www.w3.org/2000/svg";
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__pad")) return k;
    }
    return "";
  }

  /* points in viewBox units → path data: curves through the midpoints, a dot for a tap */
  function pathOf(pts) {
    var n = pts.length;
    if (n === 1) return "M" + pts[0][0] + " " + pts[0][1] + "l0.01 0";
    var d = "M" + pts[0][0] + " " + pts[0][1];
    for (var i = 1; i < n - 1; i++) {
      d += "Q" + pts[i][0] + " " + pts[i][1] + " " + Math.round((pts[i][0] + pts[i + 1][0]) * 5) / 10 + " " + Math.round((pts[i][1] + pts[i + 1][1]) * 5) / 10;
    }
    return d + "L" + pts[n - 1][0] + " " + pts[n - 1][1];
  }

  function wire(root) {
    if (root._ugSignature) return root._ugSignature;
    var c = blockOf(root);
    if (!c) return null;
    var q = function (part) { return root.querySelector("." + c + "__" + part); };
    var box = q("draw"), svg = q("surface"), typed = q("typed"), input = q("input");
    var hint = q("hint"), error = q("error"), status = q("status");
    var undo = q("undo"), clear = q("clear"), adopt = q("adopt"), store = q("store");
    var picks = root.querySelectorAll("." + c + "__pick");
    var canDraw = !!(svg && box && window.PointerEvent && svg.createSVGPoint && svg.getScreenCTM);
    if (!canDraw && !input) return null;   // nothing here can be signed: the markup's own hint already says so

    var start = root.getAttribute("data-start");
    var mode = !canDraw ? "type" : !input ? "draw" : start === "type" ? "type" : "draw";
    var signed = root.getAttribute("data-state") === "signed";
    var active = null;       // the stroke being drawn: { id, el, pts }
    var past = [];           // what Undo takes back, oldest first: { ds } after Clear, otherwise one stroke
    var strokes = function () { return svg ? svg.querySelectorAll("." + c + "__stroke") : []; };
    each(strokes(), function () { past.push({}); });   // a signature already in the markup can be undone stroke by stroke

    var off = function () { return root.getAttribute("aria-disabled") === "true"; };
    var empty = function () { return mode === "draw" ? !strokes().length : !(input && input.value.trim()); };
    var words = function (el, key) { return (el && el.getAttribute("data-" + key)) || ""; };
    var said = 0;
    function say(text) {
      if (!status) return;
      clearTimeout(said);
      if (status.textContent !== text) { status.textContent = text; return; }
      status.textContent = "";   // the same words twice: empty the line first, so they are read again
      said = setTimeout(function () { status.textContent = text; }, 60);
    }
    function detail() {
      var ds = [];
      if (mode === "draw") each(strokes(), function (p) { ds.push(p.getAttribute("d")); });
      return { mode: mode, name: mode === "type" && input ? input.value.trim() : "", strokes: ds,
               viewBox: (svg && svg.getAttribute("viewBox")) || "", at: new Date().toISOString() };
    }
    var dim = function (b, on) { if (b) { if (on) b.setAttribute("aria-disabled", "true"); else b.removeAttribute("aria-disabled"); } };

    /* ---- one place that puts the page in step with mode, the strokes and aria-disabled */
    function sync() {
      var dead = off();
      root.setAttribute("data-mode", mode);
      each(picks, function (p) {
        p.checked = p.value === mode;
        p.disabled = dead || (p.value === "draw" && !canDraw);
      });
      if (box) box.hidden = mode !== "draw";
      if (typed) typed.hidden = mode !== "type";
      if (input) input.disabled = dead;
      if (hint && !dead && words(hint, mode)) hint.textContent = words(hint, mode);
      if (svg) svg.setAttribute("aria-label", words(svg, strokes().length ? "drawn" : "empty") || svg.getAttribute("aria-label") || "");
      if (undo) { undo.hidden = mode !== "draw"; undo.disabled = dead; dim(undo, !past.length); }
      if (clear) { clear.hidden = false; clear.disabled = dead; dim(clear, empty()); }
      if (adopt) adopt.disabled = dead;
    }
    function calm() {   // the error goes as soon as there is something to sign with
      if (root.getAttribute("data-state") === "error") root.removeAttribute("data-state");
      if (error) { error.hidden = true; error.textContent = ""; }
      if (input) input.removeAttribute("aria-invalid");
    }
    function unsign() {
      if (!signed) return;
      signed = false;
      if (root.getAttribute("data-state") === "signed") root.removeAttribute("data-state");
      if (store) store.value = "";
      if (status) status.textContent = "";
      root.dispatchEvent(new CustomEvent("ug:unsign", { bubbles: true, detail: { mode: mode } }));
    }
    function fail() {
      var to = mode === "type" ? input : svg;
      if (error) { error.textContent = words(error, mode); error.hidden = false; }
      root.setAttribute("data-state", "error");
      if (mode === "type" && input) input.setAttribute("aria-invalid", "true");
      if (to && to.focus) to.focus();
      if (error && document.activeElement !== to) say(error.textContent);   // focus could not move: say it instead
    }

    /* ---- drawing */
    function point(e) {
      var m = svg.getScreenCTM();
      if (!m) return null;
      var p = svg.createSVGPoint();
      p.x = e.clientX; p.y = e.clientY;
      p = p.matrixTransform(m.inverse());
      return [Math.round(p.x * 10) / 10, Math.round(p.y * 10) / 10];
    }
    function end(cancelled) {
      if (!active) return;
      var a = active;
      active = null;
      if (root.getAttribute("data-state") === "drawing") root.removeAttribute("data-state");
      if (cancelled) { if (a.el.parentNode) a.el.parentNode.removeChild(a.el); }
      else past.push({});
      sync();
    }
    if (canDraw) {
      svg.addEventListener("pointerdown", function (e) {
        if (off() || active || e.isPrimary === false || (e.pointerType === "mouse" && e.button !== 0)) return;
        var p = point(e);
        if (!p) return;
        e.preventDefault();   // no text selection and no drag of the page while a stroke is drawn
        var el = document.createElementNS(NS, "path");
        el.setAttribute("class", c + "__stroke");
        active = { id: e.pointerId, el: el, pts: [p] };
        el.setAttribute("d", pathOf(active.pts));
        svg.appendChild(el);
        try { svg.setPointerCapture(e.pointerId); } catch (err) {}
        calm();
        unsign();
        root.setAttribute("data-state", "drawing");
      });
      svg.addEventListener("pointermove", function (e) {
        if (!active || e.pointerId !== active.id) return;
        var p = point(e), last = active.pts[active.pts.length - 1];
        if (!p || (Math.abs(p[0] - last[0]) < 1 && Math.abs(p[1] - last[1]) < 1)) return;
        active.pts.push(p);
        active.el.setAttribute("d", pathOf(active.pts));
      });
      svg.addEventListener("pointerup", function (e) { if (active && e.pointerId === active.id) end(false); });
      svg.addEventListener("pointercancel", function (e) { if (active && e.pointerId === active.id) end(true); });
      svg.addEventListener("lostpointercapture", function () { end(false); });
    }

    /* ---- Undo and Clear */
    var idle = function (b) { return off() || b.getAttribute("aria-disabled") === "true"; };
    function wipe() {
      if (mode === "draw") {
        var ds = [];
        each(strokes(), function (p) { ds.push(p.getAttribute("d")); });
        if (!ds.length) return false;
        each(ds, function () { var p = strokes()[0]; p.parentNode.removeChild(p); });
        past.push({ ds: ds });
      } else {
        if (!input || !input.value) return false;
        input.value = "";
      }
      calm();
      unsign();
      sync();
      return true;
    }
    if (undo) undo.addEventListener("click", function () {
      if (idle(undo) || !past.length) return;
      var step = past.pop();
      if (step.ds) {
        each(step.ds, function (d) {
          var el = document.createElementNS(NS, "path");
          el.setAttribute("class", c + "__stroke");
          el.setAttribute("d", d);
          svg.appendChild(el);
        });
      } else {
        var all = strokes(), lastStroke = all[all.length - 1];
        if (lastStroke) lastStroke.parentNode.removeChild(lastStroke);
      }
      calm();
      unsign();
      sync();
      say(words(status, step.ds ? "restored" : "undone"));
    });
    if (clear) clear.addEventListener("click", function () {
      if (idle(clear)) return;
      if (wipe()) say(words(status, "cleared"));
    });

    /* ---- Draw or Type, and typing */
    each(picks, function (p) {
      p.addEventListener("change", function () {
        if (!p.checked || (p.value === "draw" && !canDraw)) { sync(); return; }   // a choice taken back from outside: show the way in use
        if (p.value === mode) return;
        mode = p.value === "draw" ? "draw" : "type";
        calm();
        unsign();
        sync();
      });
    });
    if (input) {
      /* both ways to sign are checked here, so the browser's own check must not block a drawn signature */
      input.required = false;
      input.setAttribute("aria-required", "true");
      input.addEventListener("input", function () { calm(); unsign(); sync(); });
    }

    /* ---- Adopt: the form's submit */
    function sign(e) {
      if (off()) { e.preventDefault(); return; }
      if (empty()) { e.preventDefault(); fail(); return; }
      calm();
      var d = detail();
      if (store) store.value = mode === "draw" ? JSON.stringify(d.strokes) : "";
      signed = true;
      root.setAttribute("data-state", "signed");
      say(words(status, "added"));
      var go = root.dispatchEvent(new CustomEvent("ug:sign", { bubbles: true, cancelable: true, detail: d }));
      var form = e.target && e.target.closest ? e.target.closest("form") : null;
      if (!go || !form || !form.hasAttribute("action")) e.preventDefault();
    }
    root.addEventListener("submit", sign);
    if (adopt && !adopt.form) adopt.addEventListener("click", sign);   // a pad that is not in a form: the button alone adopts

    if (window.MutationObserver) new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ["aria-disabled"] });
    sync();
    root._ugSignature = { root: root, get: detail, clear: function () { return wipe(); } };
    return root._ugSignature;
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* pads drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGSignature = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
