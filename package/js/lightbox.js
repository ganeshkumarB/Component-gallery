/* UI Gallery · lightbox.js · a photo viewer for a grid of thumbnails. MIT, no dependencies.
   Works by event delegation on any [data-ug="lightbox"] root, so galleries added later need no setup. Parts are found
   by their class suffix: __thumb (a link to the full photo), __view (the <dialog>), __stage, __img, __wait, __fail,
   __cap, __count, __dl, __prev, __next and __live. Without this file each thumbnail is a link that opens its file.
   - Pressing a thumbnail (or an element with data-lb-open="index", such as "Show all") opens the viewer with
     showModal() on that photo and puts focus on Close. Ctrl, ⌘, Shift and middle clicks still open the file.
   - The large photo is the thumbnail's own <svg> or <img>, cloned; an <img> loads the link's file (href), with the
     loading and failed states shown while it does.
   - Previous and Next, ← and → (swapped in right-to-left), Home and End, and a sideways touch or pen swipe of 40px on
     the photo move a photo. The set stops at the ends (Previous and Next say aria-disabled) unless the root has
     data-lb-wrap.
   - Each move writes "4 of 8: caption" into the viewer's role="status" line, once. The counter's words come from
     data-lb-count ("{n} of {total}").
   - Close, Esc (the browser's, or ours while a viewer is shown in place without showModal) and a press on the empty
     area around the photo close it; focus goes back to the thumbnail that opened it. */
(function () {
  var SEL = '[data-ug="lightbox"]';
  function rootOf(el) { return el && el.closest ? el.closest(SEL) : null; }
  function is(el, name) {
    var l = el.classList;
    for (var i = 0; i < l.length; i++) if (l[i].slice(-name.length - 2) === "__" + name) return true;
    return false;
  }
  function parts(scope, name) {
    return Array.prototype.filter.call(scope.querySelectorAll('[class*="__' + name + '"]'), function (x) { return is(x, name); });
  }
  function part(scope, name) { return scope ? parts(scope, name)[0] || null : null; }
  function up(el, name, stop) { for (; el && el !== stop; el = el.parentElement) if (el.classList && is(el, name)) return el; return null; }
  function view(r) { return r && r.querySelector("dialog"); }
  function thumbs(r) { return parts(r, "thumb").filter(function (t) { return rootOf(t) === r; }); }
  function calm() { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); }
  function rtl(el) { return getComputedStyle(el).direction === "rtl"; }

  function now(r) {
    if (r._lbAt != null) return r._lbAt;
    var i = thumbs(r).findIndex(function (t) { return t.getAttribute("aria-current") === "true"; });
    return i < 0 ? 0 : i;
  }
  function say(r, text) {
    var live = part(view(r), "live");
    if (!live) return;
    live.textContent = "";
    setTimeout(function () { live.textContent = text; }, 60);   // cleared first, so the same words are read again
  }
  function state(stage, s) {   // "", "loading" or "error"
    var wait = part(stage, "wait"), fail = part(stage, "fail"), img = part(stage, "img");
    if (wait) wait.hidden = s !== "loading";
    if (fail) fail.hidden = s !== "error";
    if (img) img.hidden = !!s;
    if (s === "loading") stage.setAttribute("aria-busy", "true"); else stage.removeAttribute("aria-busy");
  }

  function show(r, i, dir) {
    var T = thumbs(r), n = T.length, v = view(r);
    if (!n || !v) return;
    i = r.hasAttribute("data-lb-wrap") ? (i % n + n) % n : Math.max(0, Math.min(n - 1, i));
    var t = T[i], stage = part(v, "stage"), media = t.querySelector("img, svg[role='img']");
    r._lbAt = i;
    T.forEach(function (x) { if (x === t) x.setAttribute("aria-current", "true"); else x.removeAttribute("aria-current"); });
    if (v.contains(t)) t.scrollIntoView({ block: "nearest", inline: "nearest", behavior: calm() ? "instant" : "smooth" });
    var count = r.getAttribute("data-lb-count") || "{n} of {total}";
    count = count.split("{n}").join(i + 1).split("{total}").join(n);
    var cap = t.getAttribute("data-lb-caption") || "", href = t.getAttribute("href") || "";
    if (stage && media) {
      var old = part(stage, "img"), big = media.cloneNode(true), base = (r.className.split(" ")[0] || "lb");
      if (old) old.remove();
      big.setAttribute("class", base + "__img");
      big.removeAttribute("hidden");
      if (dir) stage.setAttribute("data-lb-dir", dir); else stage.removeAttribute("data-lb-dir");
      stage.insertBefore(big, stage.firstChild);
      if (big.localName === "img") {
        if (href && href.charAt(0) !== "#") { big.removeAttribute("srcset"); big.src = href; }
        if (!big.complete) {
          state(stage, "loading");
          big.addEventListener("load", function () { if (big.isConnected) state(stage, ""); });
          big.addEventListener("error", function () {
            if (!big.isConnected) return;
            state(stage, "error");
            var f = part(stage, "fail");
            say(r, count + ": " + (f ? f.textContent.trim() + " " : "") + cap);
          });
        } else state(stage, "");
      } else {
        big.setAttribute("preserveAspectRatio", "xMidYMid meet");
        state(stage, "");
      }
    }
    var c = part(v, "count"), capEl = part(v, "cap"), dl = part(v, "dl"), prev = part(v, "prev"), next = part(v, "next");
    if (c) c.textContent = count;
    if (capEl) capEl.textContent = cap;
    if (dl && href) dl.setAttribute("href", href);
    var wrap = r.hasAttribute("data-lb-wrap") && n > 1;
    if (prev) { prev.hidden = n < 2; prev.setAttribute("aria-disabled", String(!wrap && i === 0)); }
    if (next) { next.hidden = n < 2; next.setAttribute("aria-disabled", String(!wrap && i === n - 1)); }
    if (c) c.hidden = n < 2;
    say(r, n > 1 ? count + ": " + cap : cap);
  }
  function go(r, d) {
    var n = thumbs(r).length, was = now(r), to = was + d;
    if (!r.hasAttribute("data-lb-wrap") && (to < 0 || to > n - 1)) return;   // stop at the ends
    show(r, to, d > 0 ? "next" : "prev");
  }

  function open(r, i, from) {
    var v = view(r);
    if (!v) return;
    r._lbFrom = from;
    v.hidden = false;
    if (v.open && !v.matches(":modal")) v.removeAttribute("open");   // drawn open in place by a preview: open it for real
    if (!v.open) { try { v.showModal(); } catch (e) { v.setAttribute("open", ""); } }
    show(r, i);
    var x = part(v, "close");
    if (x) x.focus();
  }
  function closed(r) {   // the viewer has closed: by Close, Esc or a press outside the photo
    var T = thumbs(r), v = view(r), back = r._lbFrom || T[now(r)];
    T.forEach(function (x) { if (!v.contains(x)) x.removeAttribute("aria-current"); });
    r._lbFrom = null;
    if (back && back.isConnected && !v.contains(back) && back.getClientRects().length) back.focus();
    else if (T[0] && !v.contains(T[0])) T[0].focus();
  }

  document.addEventListener("click", function (e) {
    var t = e.target, r = rootOf(t), v = view(r);
    if (!r || !v) return;
    var opener = t.closest("[data-lb-open]"), th = up(t, "thumb", r);
    if ((opener || th) && !v.contains(t)) {
      if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   // a new tab or window: the file itself
      e.preventDefault();
      open(r, opener ? +opener.getAttribute("data-lb-open") || 0 : thumbs(r).indexOf(th), opener || th);
      return;
    }
    if (!v.contains(t)) return;
    if (th) { e.preventDefault(); show(r, thumbs(r).indexOf(th)); return; }   // a filmstrip inside the viewer
    var b = t.closest("[data-lb]");
    if (b) {
      var a = b.getAttribute("data-lb");
      if (a === "close") { e.preventDefault(); v.close("close"); }   // also when a page stops the form's submit
      else if (b.getAttribute("aria-disabled") === "true") e.preventDefault();
      else if (a === "prev") go(r, -1);
      else if (a === "next") go(r, 1);
      return;
    }
    var empty = t === v || is(t, "form") || is(t, "fig") || is(t, "stage");
    if (empty && !(r._lbSwiped && Date.now() - r._lbSwiped < 500)) v.close("backdrop");
  });

  document.addEventListener("keydown", function (e) {
    var r = rootOf(e.target), v = view(r);
    if (!v || !v.open || v.hidden || !v.contains(e.target) || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var k = e.key, n = thumbs(r).length;
    if (k === "ArrowRight" || k === "ArrowLeft") { e.preventDefault(); go(r, (k === "ArrowRight") !== rtl(v) ? 1 : -1); }
    else if (k === "Home" || k === "End") { e.preventDefault(); var to = k === "Home" ? 0 : n - 1; if (to !== now(r)) show(r, to, to > now(r) ? "next" : "prev"); }
    else if (k === "Escape" && !v.matches(":modal")) { e.preventDefault(); v.close("esc"); }   // a modal viewer: the browser does it
  });

  // swipe: a sideways touch or pen move of 40px or more on the photo, mostly horizontal
  document.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "mouse" || !e.isPrimary) return;
    var r = rootOf(e.target), v = view(r), stage = v && up(e.target, "stage", v);
    if (!stage || !v.open) return;
    r._lbSwipe = { x: e.clientX, y: e.clientY, id: e.pointerId };
  });
  document.addEventListener("pointerup", function (e) {
    var r = rootOf(e.target), s = r && r._lbSwipe;
    if (!s || s.id !== e.pointerId) return;
    r._lbSwipe = null;
    var dx = e.clientX - s.x, dy = e.clientY - s.y;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    r._lbSwiped = Date.now();
    go(r, (dx < 0) !== rtl(view(r)) ? 1 : -1);   // swipe left for the next photo; right in right-to-left
  });
  document.addEventListener("pointercancel", function (e) { var r = rootOf(e.target); if (r) r._lbSwipe = null; });

  document.addEventListener("close", function (e) {   // close doesn't bubble: listen while it's captured
    var r = rootOf(e.target);
    if (r && view(r) === e.target) closed(r);
  }, true);

  window.UGLightbox = { open: function (root, i) { open(root, i || 0, document.activeElement); } };
})();
