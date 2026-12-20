/* UI Gallery · carousel.js · arrows, dots, a counter and autoplay for carousels. MIT, no dependencies.
   Works by event delegation on any element with aria-roledescription="carousel", so carousels added later need no
   setup. Parts are found by their class suffix: __track (a scroll-snap list), __slide, __prev, __next, __dot,
   __count and __rotate. Swiping and scrolling move the track with no script; this file:
   - moves the track a slide at a time from Previous and Next, and to a slide from a dot;
   - keeps the dots (aria-current, and hidden past the last stop), the ends of the arrows (aria-disabled) and the
     counter in step with however the track was scrolled;
   - says the new position (“2 of 5: Customer journey”) in a polite status after an arrow or a dot, never in autoplay;
   - runs autoplay on data-autoplay="6000" (ms): it pauses while the pointer or focus is inside, the rotate button
     toggles data-paused, and under prefers-reduced-motion it starts paused. */
(function () {
  var SEL = '[aria-roledescription="carousel"]';
  var REDUCE = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  var ICON = { pause: '<path d="M9 5v14M15 5v14"/>', play: '<path d="M7 4v16l13-8Z"/>' };
  function has(el, name) { return Array.prototype.some.call(el.classList, function (c) { return c.slice(-name.length - 2) === "__" + name; }); }
  function parts(root, name) {
    return Array.prototype.filter.call(root.querySelectorAll('[class*="__' + name + '"]'), function (el) { return has(el, name) && el.closest(SEL) === root; });
  }
  function part(root, name) { return parts(root, name)[0] || null; }
  function rootOf(el) { return el && el.closest ? el.closest(SEL) : null; }
  function px(v) { return parseFloat(v) || 0; }

  function measure(root) {
    var track = part(root, "track"), slides = parts(root, "slide");
    if (!track || !slides.length) return null;
    var cs = getComputedStyle(track), w = slides[0].getBoundingClientRect().width, gap = px(cs.columnGap);
    var inner = track.clientWidth - px(cs.paddingLeft) - px(cs.paddingRight);
    var per = Math.max(1, Math.min(slides.length, Math.round((inner + gap) / (w + gap || 1))));
    return { track: track, slides: slides, per: per, stops: Math.max(1, slides.length - per + 1), rtl: cs.direction === "rtl", pad: px(cs.scrollPaddingInlineStart) };
  }
  // the scrollLeft that puts this slide at the start of the track
  function startOf(M, slide) {
    var t = M.track.getBoundingClientRect(), s = slide.getBoundingClientRect();
    return M.track.scrollLeft + (M.rtl ? s.right - t.right + M.pad : s.left - t.left - M.pad);
  }
  function indexOf(M) {
    var max = M.track.scrollWidth - M.track.clientWidth;
    if (max > 0 && Math.abs(M.track.scrollLeft) >= max - 2) return M.stops - 1;
    var best = 0, d = Infinity;
    for (var i = 0; i < M.stops; i++) {
      var dd = Math.abs(startOf(M, M.slides[i]) - M.track.scrollLeft);
      if (dd < d) { d = dd; best = i; }
    }
    return best;
  }
  function current(root, M) { return root._ugTo != null ? root._ugTo : indexOf(M); }

  function sync(root) {
    var M = measure(root); if (!M) return;
    var i = current(root, M);
    parts(root, "dot").forEach(function (d, k) {
      d.hidden = k >= M.stops;
      if (k === i) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current");
    });
    var prev = part(root, "prev"), next = part(root, "next");
    if (prev) prev.setAttribute("aria-disabled", String(i <= 0));
    if (next) next.setAttribute("aria-disabled", String(i >= M.stops - 1));
    var count = part(root, "count");
    if (count) {
      if (!count.dataset.tpl) count.dataset.tpl = count.textContent.replace(/\d+/g, "{#}");
      var tpl = count.dataset.tpl, slots = tpl.split("{#}").length - 1;
      if (M.per === 1 && slots === 3) { tpl = tpl.replace(/\{#\}[^{]{1,3}\{#\}/, "{#}"); slots = 2; }
      var vals = slots === 3 ? [i + 1, i + M.per, M.slides.length] : [i + 1, M.slides.length], k = 0;
      count.textContent = tpl.replace(/\{#\}/g, function () { return vals[k++]; });
    }
  }

  function status(root) {
    var s = root.querySelector('[data-ug="car-status"]');
    if (!s) {
      s = document.createElement("span");
      s.setAttribute("data-ug", "car-status"); s.setAttribute("role", "status");
      s.style.cssText = "position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap";
      root.appendChild(s);
    }
    return s;
  }
  function go(root, i, say) {
    var M = measure(root); if (!M) return;
    i = Math.max(0, Math.min(M.stops - 1, i));
    root._ugTo = i;
    M.track.scrollTo({ left: startOf(M, M.slides[i]) });
    sync(root);
    clearTimeout(root._ugToT);
    root._ugToT = setTimeout(function () { root._ugTo = null; sync(root); }, 700);
    if (say) {
      var slide = M.slides[i], name = slide.querySelector("a, h2, h3, h4, b, strong, p");
      var text = (slide.getAttribute("aria-label") || "") + (name ? ": " + name.textContent.trim() : "");
      var s = status(root); s.textContent = "";
      setTimeout(function () { s.textContent = text; }, 60);
    }
  }

  // autoplay
  function playing(root) {
    return root.hasAttribute("data-autoplay") && !root.hasAttribute("data-paused") && (!REDUCE.matches || root._ugUser);
  }
  function schedule(root) {
    clearTimeout(root._ugPlay);
    if (!playing(root) || root._ugHover || (root._ugFocus && !root._ugUser)) return;
    root._ugPlay = setTimeout(function () {
      if (!root.isConnected) return;
      var M = measure(root); if (!M) return;
      var i = indexOf(M);
      go(root, i >= M.stops - 1 ? 0 : i + 1, false);
      schedule(root);
    }, parseInt(root.getAttribute("data-autoplay"), 10) || 6000);
  }
  function setPaused(root, paused) {
    if (paused) root.setAttribute("data-paused", ""); else root.removeAttribute("data-paused");
    var b = part(root, "rotate");
    if (b) {
      var path = b.querySelector("svg"), word = b.querySelector("span");
      if (path) path.innerHTML = paused ? ICON.play : ICON.pause;
      if (word) word.textContent = b.getAttribute(paused ? "data-play" : "data-pause") || (paused ? "Play" : "Pause");
    }
    schedule(root);
  }
  function init(root) {
    if (root._ugInit) return; root._ugInit = true;
    if (root.hasAttribute("data-autoplay") && REDUCE.matches && !root.hasAttribute("data-paused")) setPaused(root, true);
    sync(root); schedule(root);
  }
  function scan(node) {
    if (!node || node.nodeType !== 1) return;
    if (node.matches(SEL)) init(node);
    Array.prototype.forEach.call(node.querySelectorAll(SEL), init);
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"), root = rootOf(b);
    if (!root) return;
    if (has(b, "rotate")) { root._ugUser = root.hasAttribute("data-paused"); setPaused(root, !root.hasAttribute("data-paused")); return; }
    if (b.getAttribute("aria-disabled") === "true") return;
    var M = measure(root); if (!M) return;
    if (has(b, "prev")) go(root, current(root, M) - 1, true);
    else if (has(b, "next")) go(root, current(root, M) + 1, true);
    else if (has(b, "dot")) go(root, parts(root, "dot").indexOf(b), true);
  });
  document.addEventListener("scroll", function (e) {
    var t = e.target, root = t.nodeType === 1 && has(t, "track") ? rootOf(t) : null;
    if (!root || root._ugRaf) return;
    root._ugRaf = requestAnimationFrame(function () { root._ugRaf = 0; sync(root); });
  }, true);
  document.addEventListener("pointerover", function (e) { var r = rootOf(e.target); if (r && !r._ugHover) { r._ugHover = true; schedule(r); } });
  document.addEventListener("pointerout", function (e) {
    var r = rootOf(e.target); if (r && !r.contains(e.relatedTarget)) { r._ugHover = false; schedule(r); }
  });
  document.addEventListener("focusin", function (e) { var r = rootOf(e.target); if (r) { r._ugFocus = true; schedule(r); } });
  document.addEventListener("focusout", function (e) {
    var r = rootOf(e.target); if (r && !r.contains(e.relatedTarget)) { r._ugFocus = false; schedule(r); }
  });
  window.addEventListener("resize", function () { Array.prototype.forEach.call(document.querySelectorAll(SEL), sync); });
  if (REDUCE.addEventListener) REDUCE.addEventListener("change", function () {
    Array.prototype.forEach.call(document.querySelectorAll("[data-autoplay]" + SEL), function (r) { if (REDUCE.matches && !r._ugUser) setPaused(r, true); });
  });
  function start() {
    scan(document.body);
    if (window.MutationObserver) new MutationObserver(function (list) {
      list.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, scan); });
    }).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
