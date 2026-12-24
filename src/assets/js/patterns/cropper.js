/* UI Gallery · cropper.js · image croppers for data-ug="cropper". MIT, no dependencies.
   The markup is honest without this file: the picture shows, the crop box has the hidden attribute, every control
   sits in one <fieldset disabled> and the hint says that cropping needs JavaScript. This script shows the box,
   enables the controls and swaps the hint for its data-ready text.
   It never draws, exports or uploads pixels. The crop is kept as numbers on the root and sent in an event:
   crop on your server, or with a canvas, from those numbers.
   Parts are found by their class suffix under the root's block (the root's first class, up to any "__"): __canvas
   (the picture area), __pic (your <img>, or the gallery's drawing), __box (the crop box, role="slider", with
   data-text="{w} by {h} at {x}, {y}"), __hint (data-ready), __controls (the fieldset), __pick (ratio radios, value
   "free" or "16:9"), __select (the same choices as a select), __range (zoom, a range input with data-text="{n}%"),
   __num (number fields with data-field="x", "y", "w" or "h"), __size (data-text="{w} × {h} px"), __tag, __reset,
   __apply (data-done), __status (role="status" with data-text="Crop {w} by {h}, {ratio}", data-free, data-reset and
   data-applied), __wait, __fail (holding __error and a __retry button). Buttons with data-rotate="-90" or "90" turn
   the picture; elements with data-handle="nw", "n", "se"… inside the box resize it. Only __canvas and __box are
   needed.
   The root's attributes are the state, read once and kept up to date:
   - data-natural="1600 1200": the picture's size in pixels. Left out, it is read from a loaded <img>.
   - data-box="10 10 80 80": the crop box as left, top, width, height in percent of the picture area.
   - data-zoom="1" (1 to the range's max), data-pan="0 0" (how far the zoomed picture has slid, in percent of the
     area), data-turn="0" (0, 90, 180 or 270), data-ratio="free" or "16:9" (a locked shape).
   - data-mask="round": the box is drawn as a circle and locked to 1:1. The output is still a square.
   - data-state="loading" or "error" hides the picture and the box and disables the controls; aria-disabled="true"
     disables everything. Set or remove them at any time: the script follows. With a real <img> it sets loading and
     error itself, and Try again loads the picture again. It sets data-state="dragging" during a drag.
   - data-crop="12.5 10 75 80" (written, not read): left, top, width, height in percent of the picture as it is
     turned, with zoom taken into account. This is the result.
   What it does:
   - Pointer: drag the box to move it, drag a handle to resize it. A click or tap on the picture outside the box
     centres the box there, so nothing needs a drag. Esc during a drag puts the box back.
   - Keys, on the box: arrow keys move it by 1% of the picture; Shift + arrow keys resize it from its top left corner
     (at the picture's edge the box slides to make room). Zoom, ratios, Rotate, the number fields, Reset and Apply are
     native controls with their own keys.
   - The box never leaves the picture and is never smaller than 20% of it, or the room two handles need on screen.
     With a ratio locked the other side follows, from every handle, key and field.
   - Zoom magnifies the picture around the middle of the box; the box stays put. When a zoomed picture's box is pushed
     against the edge of the area, the picture slides under it. Rotate turns the crop with the picture.
   - When a change stops (pointer up, or 0.6 s after the last key or slider step) the result is said once: as the
     box's aria-valuetext while the box has focus, otherwise in the __status line. Reset and Apply say what they did.
   - Then a ug:crop event is fired on the root (it bubbles). detail: x, y, width, height (percent of the turned
     picture), zoom, rotation, ratio, pixels {x, y, width, height} and applied (true only from Apply).
   root._ugCropper is { root, get(), reset() }; get() returns the same detail. */
(function () {
  "use strict";
  var SEL = '[data-ug="cropper"]', WAIT = 600, MIN = 20, STEP = 1;

  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function r2(v) { return Math.round(v * 100) / 100; }
  function nums(s, d) {
    var a = String(s || "").trim().split(/\s+/).map(parseFloat);
    return a.length === d.length && a.every(isFinite) ? a : d.slice();
  }
  /* "16:9" → 1.777…; "free" → 0 */
  function ratioOf(s) {
    var m = /^(\d+(?:\.\d+)?)\s*[:\/]\s*(\d+(?:\.\d+)?)$/.exec(String(s || "").trim());
    return m && +m[2] ? m[1] / m[2] : 0;
  }
  function copy(o) { var c = {}, k; for (k in o) c[k] = o[k]; return c; }

  function wire(root) {
    if (root._ugCropper) return root._ugCropper;
    var block = root.classList[0].split("__")[0];
    var q = function (s) { return root.querySelector("." + block + "__" + s); }, all = function (s) { return root.querySelectorAll("." + block + "__" + s); };
    var stage = q("stage"), canvas = q("canvas"), pic = q("pic"), box = q("box");
    if (!canvas || !box) return null;
    var hint = q("hint"), controls = q("controls"), status = q("status"), picks = all("pick"), select = q("select"), range = q("range"), fields = all("num"),
        size = q("size"), tag = q("tag"), reset = q("reset"), apply = q("apply"), wait = q("wait"), fail = q("fail"), errorText = q("error"), retry = q("retry");
    var img = pic && pic.tagName === "IMG" ? pic : null;
    var given = root.hasAttribute("data-natural"), nat = nums(root.getAttribute("data-natural"), [0, 0]);
    var round = root.getAttribute("data-mask") === "round", zmax = range ? parseFloat(range.max) || 3 : 3;
    var st, start, drag = null, ready = false, timer = 0, doneTimer = 0, skip = false, refocus = false, applyText = apply ? apply.textContent : "";

    /* ---- geometry: everything in percent of the picture area (the picture as it is turned) */
    function sideways() { return st.t === 90 || st.t === 270; }
    function natural() {
      var n = nat[0] > 0 && nat[1] > 0 ? nat : null;
      if (!n) { var r = canvas.getBoundingClientRect(); n = r.width && r.height ? (st && sideways() ? [r.height, r.width] : [r.width, r.height]) : [4, 3]; }
      return st && sideways() ? [n[1], n[0]] : n;
    }
    /* a locked ratio, as width over height in percent space; 0 when free */
    function lock() { var n = natural(), r = ratioOf(st.ratio); return r ? r / (n[0] / n[1]) : 0; }
    /* the smallest box: 20% of the picture, or two handles' room on screen, on the locked ratio */
    function least() {
      var r = canvas.getBoundingClientRect(), px = (window.matchMedia && window.matchMedia("(pointer: coarse)").matches ? 44 : 24) + 24;
      var w = Math.min(100, r.width ? Math.max(MIN, px / r.width * 100) : MIN), h = Math.min(100, r.height ? Math.max(MIN, px / r.height * 100) : MIN), k = lock();
      if (k) { w = Math.max(w, h * k); if (w > 100) w = 100; h = w / k; if (h > 100) { h = 100; w = h * k; } }
      return { w: w, h: h };
    }
    /* a box made valid: on the ratio (inside what it was), not too small, on the picture */
    function fit(b) {
      var k = lock(), m = least(), w = clamp(b.w, m.w, 100), h = clamp(b.h, m.h, 100), cx = b.x + b.w / 2, cy = b.y + b.h / 2;
      if (k && Math.abs(w / h - k) > k * .001) { if (w / h > k) w = h * k; else h = w / k; }
      if (k && w < m.w) { w = m.w; h = w / k; }
      return { x: clamp(cx - w / 2, 0, 100 - w), y: clamp(cy - h / 2, 0, 100 - h), w: w, h: h };
    }
    function put(b) { st.x = b.x; st.y = b.y; st.w = b.w; st.h = b.h; }
    function pans() { var m = 50 * (st.z - 1); st.px = clamp(st.px, -m, m); st.py = clamp(st.py, -m, m); }
    /* move the box; pushed against an edge, a zoomed picture slides under it instead */
    function move(dx, dy) {
      var nx = st.x + dx, ny = st.y + dy;
      st.px -= nx < 0 ? nx : Math.max(0, nx + st.w - 100);
      st.py -= ny < 0 ? ny : Math.max(0, ny + st.h - 100);
      st.x = clamp(nx, 0, 100 - st.w); st.y = clamp(ny, 0, 100 - st.h);
      pans();
    }
    /* box b with handle hd dragged by dx, dy: the opposite corner or side stays where it is */
    function resize(b, hd, dx, dy) {
      var k = lock(), m = least(), W = hd.indexOf("w") > -1, E = hd.indexOf("e") > -1, N = hd.indexOf("n") > -1, S = hd.indexOf("s") > -1;
      var l = b.x, t = b.y, r = b.x + b.w, u = b.y + b.h;
      if (!k) {
        if (W) l = clamp(l + dx, 0, r - m.w);
        if (E) r = clamp(r + dx, l + m.w, 100);
        if (N) t = clamp(t + dy, 0, u - m.h);
        if (S) u = clamp(u + dy, t + m.h, 100);
        return { x: l, y: t, w: r - l, h: u - t };
      }
      var w = b.w + (E ? dx : W ? -dx : 0), h = b.h + (S ? dy : N ? -dy : 0), cx = b.x + b.w / 2, cy = b.y + b.h / 2;
      /* on a corner the side that moved further leads; the other follows the ratio */
      if ((W || E) && (N || S) ? Math.abs(w - b.w) >= Math.abs(h - b.h) * k : W || E) h = w / k; else w = h * k;
      var maxW = W ? r : E ? 100 - l : 2 * Math.min(cx, 100 - cx), maxH = N ? u : S ? 100 - t : 2 * Math.min(cy, 100 - cy);
      w = clamp(w, m.w, Math.min(maxW, maxH * k)); h = w / k;
      return { x: W ? r - w : E ? l : cx - w / 2, y: N ? u - h : S ? t : cy - h / 2, w: w, h: h };
    }
    /* Shift + arrow: grow or shrink from the top left corner; at the edge the box slides to make room */
    function grow(dw, dh) {
      var k = lock(), m = least(), w = st.w + dw, h = st.h + dh;
      if (k) { if (dw) h = w / k; else w = h * k; w = clamp(w, m.w, Math.min(100, 100 * k)); h = w / k; }
      else { w = clamp(w, m.w, 100); h = clamp(h, m.h, 100); }
      put({ x: Math.min(st.x, 100 - w), y: Math.min(st.y, 100 - h), w: w, h: h });
    }
    /* zoom around the middle of the box: the picture point under it stays under it */
    function zoom(z) {
      z = clamp(z || 1, 1, zmax);
      var cx = st.x + st.w / 2, cy = st.y + st.h / 2;
      st.px = cx - 50 - (cx - 50 - st.px) / st.z * z; st.py = cy - 50 - (cy - 50 - st.py) / st.z * z;
      st.z = z; pans();
    }
    /* the result: the box in percent of the turned picture itself, whatever the zoom */
    function crop() { return { x: 50 + (st.x - 50 - st.px) / st.z, y: 50 + (st.y - 50 - st.py) / st.z, w: st.w / st.z, h: st.h / st.z }; }
    /* the reverse: show picture rectangle q in the box, zooming out and sliding the picture only as far as needed */
    function place(q) {
      var z = st.z;
      if (q.w * z > 100 || q.h * z > 100) z = Math.max(1, Math.min(100 / q.w, 100 / q.h));
      var w = Math.min(100, q.w * z), h = Math.min(100, q.h * z), m = 50 * (z - 1);
      function pan(p, a, s) { var base = 50 + (a - 50) * z; return clamp(p, Math.max(-base, -m), Math.min(100 - s - base, m)); }
      st.z = z; st.px = pan(st.px, q.x, w); st.py = pan(st.py, q.y, h);
      put({ x: clamp(50 + (q.x - 50) * z + st.px, 0, 100 - w), y: clamp(50 + (q.y - 50) * z + st.py, 0, 100 - h), w: w, h: h });
    }
    /* a quarter turn: the crop turns with the picture */
    function turn(deg) {
      var c = crop(), cw = deg > 0;
      st.t = (st.t + (cw ? 90 : 270)) % 360;
      root.setAttribute("data-turn", st.t); root.style.setProperty("--_t", st.t);   /* now, so the new shape can be measured */
      st.px = st.py = 0;
      place(cw ? { x: 100 - c.y - c.h, y: c.x, w: c.h, h: c.w } : { x: c.y, y: 100 - c.x - c.w, w: c.h, h: c.w });
      put(fit(st));
    }
    /* a typed number: one side of the crop, in percent of the picture */
    function type(field, v) {
      if (!isFinite(v)) return;
      var c = crop(), k = lock(), m = least();
      if (field === "x") c.x = clamp(v, 0, 100 - c.w);
      else if (field === "y") c.y = clamp(v, 0, 100 - c.h);
      else if (field === "w") { c.w = clamp(v, m.w / st.z, 100 - c.x); if (k) { c.h = c.w / k; if (c.y + c.h > 100) { c.h = 100 - c.y; c.w = c.h * k; } } }
      else if (field === "h") { c.h = clamp(v, m.h / st.z, 100 - c.y); if (k) { c.w = c.h * k; if (c.x + c.w > 100) { c.w = 100 - c.x; c.h = c.w / k; } } }
      place(c);
    }
    function pixels(c) {
      var n = natural();
      return { x: Math.round(c.x / 100 * n[0]), y: Math.round(c.y / 100 * n[1]), width: Math.round(c.w / 100 * n[0]), height: Math.round(c.h / 100 * n[1]) };
    }

    /* ---- the page: what is drawn, what is said, what is sent */
    function ratioName() {
      var i, o;
      for (i = 0; i < picks.length; i++) if (picks[i].checked) { o = picks[i].closest("label"); return (o ? o.textContent : picks[i].value).trim(); }
      if (select && select.selectedOptions && select.selectedOptions[0]) return select.selectedOptions[0].textContent.trim();
      return st.ratio === "free" ? (status && status.getAttribute("data-free")) || "" : st.ratio;
    }
    function fill(text, p) {
      return String(text || "").replace("{w}", p.width).replace("{h}", p.height).replace("{x}", p.x).replace("{y}", p.y).replace("{ratio}", ratioName()).replace(/[\s,\u060c]+$/, "");
    }
    function detail(applied) {
      var c = crop();
      return { x: r2(c.x), y: r2(c.y), width: r2(c.w), height: r2(c.h), zoom: r2(st.z), rotation: st.t, ratio: st.ratio, pixels: pixels(c), applied: !!applied };
    }
    /* every frame of a change: the CSS variables, the state attributes and the controls. Nothing is said here */
    function paint() {
      var s = root.style, c = crop(), p = pixels(c), i, f;
      s.setProperty("--_x", r2(st.x)); s.setProperty("--_y", r2(st.y)); s.setProperty("--_w", r2(st.w)); s.setProperty("--_h", r2(st.h));
      s.setProperty("--_z", r2(st.z)); s.setProperty("--_px", r2(st.px)); s.setProperty("--_py", r2(st.py)); s.setProperty("--_t", st.t);
      root.setAttribute("data-box", [st.x, st.y, st.w, st.h].map(r2).join(" "));
      root.setAttribute("data-zoom", r2(st.z)); root.setAttribute("data-pan", r2(st.px) + " " + r2(st.py));
      root.setAttribute("data-turn", st.t); root.setAttribute("data-ratio", st.ratio);
      if (range) {
        range.value = st.z;
        range.setAttribute("aria-valuetext", (range.getAttribute("data-text") || "{n}%").replace("{n}", Math.round(st.z * 100)));
        range.style.setProperty("--_p", Math.round((st.z - 1) / ((zmax - 1) || 1) * 100) + "%");
      }
      for (i = 0; i < picks.length; i++) picks[i].checked = picks[i].value === st.ratio;
      if (select) select.value = st.ratio;
      for (i = 0; i < fields.length; i++) { f = fields[i]; if (document.activeElement !== f) f.value = Math.round(c[f.getAttribute("data-field")]); }
      if (size) size.textContent = fill(size.getAttribute("data-text") || "{w} × {h}", p);
      if (tag) tag.textContent = p.width + " \u00d7 " + p.height;
    }
    /* a change has stopped: write the result, say it once, send it. kind: "", "reset" or "applied" */
    function settle(kind, quiet) {
      clearTimeout(timer); timer = 0;
      var c = crop(), p = pixels(c);
      root.setAttribute("data-crop", [c.x, c.y, c.w, c.h].map(r2).join(" "));
      box.setAttribute("aria-valuenow", Math.round(st.w));
      box.setAttribute("aria-valuetext", fill(box.getAttribute("data-text") || "{w} × {h}", p));
      for (var i = 0; i < fields.length; i++) fields[i].value = Math.round(c[fields[i].getAttribute("data-field")]);
      if (quiet) return;
      if (status) {
        var lead = kind ? status.getAttribute("data-" + kind) || "" : "", words = fill(status.getAttribute("data-text"), p);
        /* while the box has focus its own value is read: saying it here as well would be twice */
        status.textContent = !kind && document.activeElement === box ? "" : (lead && words ? lead + " " : lead) + words;
      }
      root.dispatchEvent(new CustomEvent("ug:crop", { bubbles: true, detail: detail(kind === "applied") }));
    }
    function soon() { clearTimeout(timer); timer = setTimeout(function () { settle(""); }, WAIT); }

    /* loading, error and disabled, from the root's attributes */
    function sync() {
      var s = root.getAttribute("data-state"), off = root.getAttribute("aria-disabled") === "true", gone = s === "loading" || s === "error";
      ready = !off && !gone;
      canvas.hidden = gone; box.hidden = false;
      if (wait) wait.hidden = s !== "loading";
      if (fail) fail.hidden = s !== "error";
      if (stage) { if (s === "loading") stage.setAttribute("aria-busy", "true"); else stage.removeAttribute("aria-busy"); }
      if (controls) controls.disabled = !ready;
      if (ready) box.setAttribute("tabindex", "0"); else box.removeAttribute("tabindex");
      if (off) box.setAttribute("aria-disabled", "true"); else box.removeAttribute("aria-disabled");
      if (!ready && drag) end(true);
      if (ready && refocus) { refocus = false; box.focus(); }
    }

    /* ---- pointer: the box moves, a handle resizes; nothing here is the only way */
    function end(cancel) {
      if (!drag) return;
      var d = drag; drag = null;
      try { box.releasePointerCapture(d.id); } catch (e) {}
      if (root.getAttribute("data-state") === "dragging") root.removeAttribute("data-state");
      if (cancel) { st = d.from; paint(); return; }
      if (d.moved) { skip = true; setTimeout(function () { skip = false; }, 0); settle(""); }
    }
    box.addEventListener("pointerdown", function (e) {
      if (!ready || drag || (e.pointerType === "mouse" && e.button !== 0)) return;
      var r = canvas.getBoundingClientRect(), hd = e.target && e.target.closest ? e.target.closest("[data-handle]") : null;
      if (!r.width || !r.height) return;
      drag = { id: e.pointerId, hd: hd && box.contains(hd) ? hd.getAttribute("data-handle") || "" : "", x: e.clientX, y: e.clientY, lx: e.clientX, ly: e.clientY, r: r, from: copy(st), moved: false };
      try { box.setPointerCapture(e.pointerId); } catch (err) {}
      e.preventDefault();
      box.focus({ preventScroll: true });
      root.setAttribute("data-state", "dragging");
    });
    box.addEventListener("pointermove", function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      if (drag.hd) put(resize(drag.from, drag.hd, (e.clientX - drag.x) / drag.r.width * 100, (e.clientY - drag.y) / drag.r.height * 100));
      else move((e.clientX - drag.lx) / drag.r.width * 100, (e.clientY - drag.ly) / drag.r.height * 100);
      drag.lx = e.clientX; drag.ly = e.clientY; drag.moved = true;
      paint();
    });
    box.addEventListener("pointerup", function (e) { if (drag && e.pointerId === drag.id) end(false); });
    box.addEventListener("pointercancel", function (e) { if (drag && e.pointerId === drag.id) end(true); });
    box.addEventListener("lostpointercapture", function () { end(false); });
    /* a click or tap on the picture outside the box centres the box there: the way to move it without a drag */
    canvas.addEventListener("click", function (e) {
      if (skip || !ready || box.contains(e.target)) return;
      var r = canvas.getBoundingClientRect();
      if (!r.width || !r.height) return;
      st.x = clamp((e.clientX - r.left) / r.width * 100 - st.w / 2, 0, 100 - st.w);
      st.y = clamp((e.clientY - r.top) / r.height * 100 - st.h / 2, 0, 100 - st.h);
      paint(); settle("");
    });

    /* ---- keys on the box: arrows move, Shift + arrows resize, Esc cancels a drag */
    box.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && drag) { e.preventDefault(); e.stopPropagation(); end(true); return; }
      var d = { ArrowLeft: [-STEP, 0], ArrowRight: [STEP, 0], ArrowUp: [0, -STEP], ArrowDown: [0, STEP] }[e.key];
      if (!d || !ready || drag || e.altKey || e.ctrlKey || e.metaKey) return;
      e.preventDefault();
      if (e.shiftKey) grow(d[0], d[1]); else move(d[0], d[1]);
      paint(); soon();
    });

    /* ---- the native controls */
    function shape(v) { if (round) return; st.ratio = ratioOf(v) ? v : "free"; put(fit(st)); paint(); settle(""); }
    Array.prototype.forEach.call(picks, function (p) { p.addEventListener("change", function () { if (p.checked) shape(p.value); }); });
    if (select) select.addEventListener("change", function () { shape(select.value); });
    if (range) range.addEventListener("input", function () { zoom(parseFloat(range.value)); paint(); soon(); });
    Array.prototype.forEach.call(fields, function (f) {
      f.addEventListener("change", function () { type(f.getAttribute("data-field"), parseFloat(f.value)); paint(); settle(""); });
    });
    root.addEventListener("click", function (e) {
      var b = e.target && e.target.closest ? e.target.closest("[data-rotate]") : null;
      if (!b || !root.contains(b) || !ready) return;
      turn(parseFloat(b.getAttribute("data-rotate")) || 90); paint(); settle("");
    });
    if (reset) reset.addEventListener("click", function () { st = copy(start); paint(); settle("reset"); });
    if (apply) apply.addEventListener("click", function () {
      settle("applied");
      var done = apply.getAttribute("data-done");
      if (!done) return;
      apply.textContent = done; clearTimeout(doneTimer);
      doneTimer = setTimeout(function () { apply.textContent = applyText; }, 2000);
    });
    if (retry) retry.addEventListener("click", function () {
      var src = img && img.getAttribute("src");
      refocus = true;
      if (src) { root.setAttribute("data-state", "loading"); img.removeAttribute("src"); img.setAttribute("src", src); }
      else root.removeAttribute("data-state");
      sync();
    });

    /* ---- a real picture: its size, and loading and error as they happen */
    function loaded() {
      if (!given && img.naturalWidth) {
        nat = [img.naturalWidth, img.naturalHeight];
        root.style.setProperty("--_nw", nat[0]); root.style.setProperty("--_nh", nat[1]);
      }
      if (root.getAttribute("data-state") === "loading") root.removeAttribute("data-state");
      sync(); put(fit(st)); paint(); settle("", true);
    }
    function failed() {
      root.setAttribute("data-state", "error"); sync();
      if (status && errorText) status.textContent = errorText.textContent.trim();
    }
    if (img) {
      img.addEventListener("load", loaded);
      img.addEventListener("error", failed);
      img.setAttribute("draggable", "false");
    }

    /* ---- start: read the state, make it valid, show what the markup hid */
    var b0 = nums(root.getAttribute("data-box"), [10, 10, 80, 80]), p0 = nums(root.getAttribute("data-pan"), [0, 0]);
    st = { x: b0[0], y: b0[1], w: b0[2], h: b0[3], z: clamp(parseFloat(root.getAttribute("data-zoom")) || 1, 1, zmax), px: p0[0], py: p0[1],
           t: ((Math.round((parseFloat(root.getAttribute("data-turn")) || 0) / 90) * 90) % 360 + 360) % 360,
           ratio: round ? "1:1" : ratioOf(root.getAttribute("data-ratio")) ? root.getAttribute("data-ratio").trim() : "free" };
    if (hint && hint.getAttribute("data-ready")) hint.textContent = hint.getAttribute("data-ready");
    if (img && img.getAttribute("src") && !img.complete) root.setAttribute("data-state", "loading");
    else if (img && img.getAttribute("src") && !img.naturalWidth) root.setAttribute("data-state", "error");
    else if (img && !given && img.naturalWidth) { nat = [img.naturalWidth, img.naturalHeight]; root.style.setProperty("--_nw", nat[0]); root.style.setProperty("--_nh", nat[1]); }
    sync(); pans(); put(fit(st)); start = copy(st);
    paint(); settle("", true);
    if (window.MutationObserver) new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ["data-state", "aria-disabled"] });

    root._ugCropper = { root: root, get: function () { return detail(false); }, reset: function () { st = copy(start); paint(); settle("reset"); } };
    return root._ugCropper;
  }

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  /* croppers drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (mu) {
        Array.prototype.forEach.call(mu.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGCropper = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
