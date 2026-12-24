/* UI Gallery · video.js · a video player's own controls for data-ug="video". MIT, no dependencies.
   The markup alone is a native <video controls> and its title: the browser's controls work before and without this
   script. The script takes controls off the video and shows the custom bar (shipped hidden) in one step.
   Parts are found by their class suffix under the root's first class. Only the <video> and __bar are needed:
   __frame (the picture: a click on it plays or pauses), __play (a button with data-play, data-pause and data-replay),
   __cur and __dur (the time, as text), __seek (a range in seconds, with data-of="{t} of {d}"), __mute (a button:
   with aria-pressed it is a toggle; with data-mute and data-unmute its name changes instead), __level (a range, 0 to
   100), __cc (a button with aria-pressed, and data-none for when there is no captions track), __cue (the line the
   captions are written in), __speed (a select of rates), __full (a button with data-enter and data-exit), __wait
   (shipped hidden: "Buffering…"), __error (shipped hidden: an __error-text and a __retry button) and __live
   (role="status" with data-playing, data-paused, data-ended, data-cc-on, data-cc-off, data-muted, data-unmuted).
   A button's name is its aria-label, or the text of a __label element inside it when it has one.
   - Nothing plays until the person asks: the script never calls play() by itself.
   - The root says where things stand: data-state="playing", "paused", "buffering", "ended" or "error" (none before
     the first play), and data-idle after 2.6 seconds of playback with the pointer still. A look fades its bar on
     data-idle if it wants to; the attribute is never set while paused or while anything inside has focus, and any
     key, pointer move or tap removes it (a tap on a hidden bar only shows it).
   - Keys, while focus is inside the player: Space or K plays and pauses (Space on a button presses that button),
     M mutes, F goes full screen. The arrow keys, Home and End belong to the native ranges. Keys typed in a text
     field or a select, and keys held with Ctrl, Alt or ⌘, are left alone.
   - The scrubber's aria-valuetext is written in words in the element's language ("1 minute 24 seconds of 4 minutes
     5 seconds") and held still while the video plays with focus on it, so a screen reader isn't read the clock.
   - Captions: the first <track kind="captions"> (or subtitles) is read with mode "hidden" and its cues are written
     into __cue, above the bar; without a __cue element the browser draws them. With no track the button gets
     aria-disabled and its name becomes data-none.
   - Full screen is asked for the element with class __player, or the root, so the bar and the captions come along.
     On phones that only allow the system player, that opens. Where neither works the button is hidden.
   - __live speaks on a change of state only: the data-* sentence for it, the text of __wait, or the error text.
   - A load that fails shows __error and makes the bar inert. Retry loads the video again and plays it.
   - A button with data-seek="<seconds>" anywhere in the root jumps there and plays (a chapter list). They can ship
     disabled, so they are plain text without the script; the one being played gets aria-current="true".
   - Gallery demo: while the <video> has no src and no <source>, and the root has data-duration (seconds), the
     same interface runs on a clock of its own, so every control can be tried before the media exists. Nothing is
     played. With a real source the media element drives everything and data-duration only fills in the length
     until the metadata arrives. With no source and no data-duration the error message shows. */
(function () {
  var SEL = '[data-ug="video"]', GALLERY = document.documentElement.classList.contains("ug-js");
  var TYPING = 'input:not([type="range"]), textarea, select, [contenteditable]:not([contenteditable="false"])';
  var all = [], FMT = {};

  function clock(s, long) {   /* 84 -> "1:24"; in a video an hour long or more, "0:01:24" */
    s = Math.max(0, Math.floor(s));
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h || long ? h + ":" + (m < 10 ? "0" : "") + m : String(m)) + ":" + (x < 10 ? "0" : "") + x;
  }
  function words(s, lang) {   /* 84 -> "1 minute 24 seconds", spelled by the browser for the language */
    s = Math.max(0, Math.floor(s));
    var parts = [[Math.floor(s / 3600), "hour"], [Math.floor(s % 3600 / 60), "minute"], [s % 60, "second"]];
    try {
      return parts.filter(function (p, i) { return p[0] || (i === 2 && s < 60); }).map(function (p) {
        var k = (lang || "") + p[1];
        FMT[k] = FMT[k] || new Intl.NumberFormat(lang, { style: "unit", unit: p[1], unitDisplay: "long" });
        return FMT[k].format(p[0]);
      }).join(" ");
    } catch (e) { return clock(s); }
  }
  function text(el, s) { if (el && el.textContent !== s) el.textContent = s; }
  function show(el, on) { if (!el) return; if (on) el.removeAttribute("hidden"); else el.setAttribute("hidden", ""); }
  function face(btn, i) {   /* a button holds one icon per state: show the i-th */
    if (btn) Array.prototype.forEach.call(btn.querySelectorAll("svg"), function (s, k) { show(s, k === i); });
  }
  function label(btn, attr, c) {
    var t = btn && btn.getAttribute(attr); if (!t) return;
    var w = btn.querySelector("." + c + "__label");
    if (w) text(w, t); else btn.setAttribute("aria-label", t);
  }
  function fill(el) {   /* --_p, 0 to 1: the CSS draws the range's fill from it */
    var min = +el.min || 0, max = +el.max || 0;
    el.style.setProperty("--_p", max > min ? (el.value - min) / (max - min) : 0);
  }
  function isFull(el) { return (document.fullscreenElement || document.webkitFullscreenElement) === el; }

  function wire(root) {
    if (root._ugVideo) return;
    var c = root.classList[0], q = function (s) { return root.querySelector("." + c + "__" + s); };
    var media = root.querySelector("video"), bar = q("bar");
    if (!media || !bar) return;
    var play = q("play"), cur = q("cur"), dur = q("dur"), seek = q("seek"), mute = q("mute"), level = q("level"), cc = q("cc"), cue = q("cue"),
        speed = q("speed"), full = q("full"), wait = q("wait"), err = q("error"), errText = q("error-text"), retry = q("retry"), live = q("live"),
        frame = q("frame"), box = q("player") || root;
    var jumps = Array.prototype.slice.call(root.querySelectorAll("[data-seek]"));
    var langEl = root.closest("[lang]"), lang = langEl ? langEl.getAttribute("lang") : undefined;
    var real = !!(media.getAttribute("src") || media.querySelector("source")), fixed = parseFloat(root.getAttribute("data-duration")) || 0;
    /* the gallery's state pictures (a look drawn as Playing, Buffering, Ended or Error) are held as drawn until used */
    var preset = GALLERY && !real ? root.getAttribute("data-state") || "" : "";
    var st = root._ugVideo = { root: root, t: seek ? +seek.value || 0 : 0, held: !!preset, on: preset === "playing" || preset === "buffering",
                               waiting: preset === "buffering", ended: preset === "ended", error: preset === "error",
                               cc: !!cc && cc.getAttribute("aria-pressed") === "true", ccName: cc ? cc.getAttribute("aria-label") : "" };

    function length() { return real && isFinite(media.duration) && media.duration > 0 ? media.duration : fixed; }
    function now() { return real ? media.currentTime : st.t; }
    function isOn() { return real ? !media.paused && !media.ended : st.on; }
    function captions() { return Array.prototype.filter.call(media.textTracks || [], function (k) { return k.kind === "captions" || k.kind === "subtitles"; }); }
    function say(s) { if (!live || !s) return; live.textContent = ""; setTimeout(function () { live.textContent = s; }, 30); }
    function wake() {
      root.removeAttribute("data-idle"); clearTimeout(st.idle);
      if (isOn() && !st.held) st.idle = setTimeout(function () {
        if (isOn() && !root.contains(document.activeElement) && !bar.matches(":hover")) root.setAttribute("data-idle", "");
      }, 2600);
    }

    /* everything on screen and everything said follows from the video's state, here */
    function sync() {
      var d = length(), t = d ? Math.min(now(), d) : now(), on = isOn(), dead = st.error || (!real && !fixed);
      var state = dead ? "error" : (real ? media.ended : st.ended) ? "ended" : st.waiting ? "buffering" : on ? "playing" : t > 0 ? "paused" : "";
      if (state) root.setAttribute("data-state", state); else root.removeAttribute("data-state");
      label(play, state === "ended" ? "data-replay" : on ? "data-pause" : "data-play", c);
      face(play, state === "ended" ? 2 : on ? 1 : 0);
      text(cur, clock(t, d >= 3600)); text(dur, clock(d, d >= 3600));
      if (seek) {
        if (!st.drag) { seek.max = Math.floor(d); seek.value = Math.floor(t); }
        fill(seek);
        var key = seek.value + "/" + seek.max;
        if (key !== st.spoken && (st.drag || !on || document.activeElement !== seek)) {
          st.spoken = key;
          seek.setAttribute("aria-valuetext", (seek.getAttribute("data-of") || "{t} / {d}").replace("{t}", words(+seek.value, lang)).replace("{d}", words(d, lang)));
        }
      }
      var muted = media.muted;
      if (mute) {
        if (mute.hasAttribute("aria-pressed")) mute.setAttribute("aria-pressed", String(muted));
        label(mute, muted ? "data-unmute" : "data-mute", c); face(mute, muted ? 1 : 0);
      }
      if (level) { level.value = muted ? 0 : Math.round(media.volume * 100); fill(level); }
      if (muted !== st.muted) { if (st.muted !== undefined && live) say(live.getAttribute(muted ? "data-muted" : "data-unmuted")); st.muted = muted; }
      var tracks = captions(), has = real ? tracks.length > 0 : !!(cue && cue.getAttribute("data-cue")), showing = st.cc && has, line = "";
      tracks.forEach(function (k, i) {
        var use = showing && !i;
        k.mode = !use ? "disabled" : cue ? "hidden" : "showing";   /* "hidden" loads the cues without the browser drawing them */
        if (use) { k.oncuechange = sync; line = Array.prototype.map.call(k.activeCues || [], function (x) { return String(x.text || "").replace(/<[^>]+>/g, ""); }).join("\n"); }
      });
      if (showing && !real) line = cue.getAttribute("data-cue");   /* gallery demo: one sample cue stands in for the track */
      if (cc) {
        var why = cc.getAttribute("data-none") || st.ccName;
        cc.setAttribute("aria-pressed", String(showing));
        if (has) { cc.removeAttribute("aria-disabled"); cc.removeAttribute("title"); cc.setAttribute("aria-label", st.ccName); }
        else { cc.setAttribute("aria-disabled", "true"); cc.setAttribute("title", why); cc.setAttribute("aria-label", why); }
      }
      if (cue) { text(cue, line); show(cue, !!line); }
      if (speed) Array.prototype.forEach.call(speed.options, function (o) { if (+o.value === media.playbackRate) speed.value = o.value; });
      label(full, isFull(box) ? "data-exit" : "data-enter", c); face(full, isFull(box) ? 1 : 0);
      show(wait, state === "buffering"); show(err, dead);
      if (dead) bar.setAttribute("inert", ""); else bar.removeAttribute("inert");
      var here = null;
      jumps.forEach(function (b) { if (+b.getAttribute("data-seek") <= t) here = b; });
      jumps.forEach(function (b) { if (b === here) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
      if (state !== st.state) {   /* said once, when it changes; never the time */
        if (st.state !== undefined) {
          say(state === "error" ? (errText ? errText.textContent : "") : state === "buffering" ? (wait ? wait.textContent : "")
              : state && live ? live.getAttribute("data-" + state) : "");
        }
        st.state = state; wake();
      }
    }

    function start() {
      if (st.error || (!real && !fixed)) return;
      st.held = false;
      if (real) { var p = media.play(); if (p && p.catch) p.catch(sync); return; }
      /* gallery demo: no source, so a clock stands in for the media. With a real source this is never reached. */
      if (st.ended || st.t >= fixed) st.t = 0;
      st.on = true; st.ended = st.waiting = false; st.stamp = Date.now();
      clearInterval(st.tick);
      st.tick = setInterval(function () {
        var n = Date.now();
        st.t += (n - st.stamp) / 1000 * media.playbackRate; st.stamp = n;
        if (st.t >= fixed || !root.isConnected) { st.t = Math.min(st.t, fixed); st.ended = st.t >= fixed; st.on = false; clearInterval(st.tick); }
        sync();
      }, 250);
      sync();
    }
    function stop() {
      st.held = false;
      if (real) { media.pause(); return; }
      st.on = st.waiting = false; clearInterval(st.tick); sync();
    }
    function toggle() { if (isOn()) stop(); else start(); }
    function seekTo(t) {
      t = Math.max(0, Math.min(t, length()));
      if (real) { media.currentTime = t; sync(); return; }
      st.t = t; st.ended = false;
      if (st.held && st.on) start(); else sync();
    }
    function setMuted(m) { media.muted = m; if (!m && !media.volume) media.volume = .5; sync(); }
    function goFull() {
      var d = document;
      if (isFull(box)) (d.exitFullscreen || d.webkitExitFullscreen).call(d);
      else if (box.requestFullscreen) { var p = box.requestFullscreen(); if (p && p.catch) p.catch(function () {}); }
      else if (box.webkitRequestFullscreen) box.webkitRequestFullscreen();
      else if (media.webkitEnterFullscreen) media.webkitEnterFullscreen();   /* iPhone: only the system player goes full screen */
    }

    if (play) play.addEventListener("click", toggle);
    if (seek) {
      seek.addEventListener("input", function () { st.drag = true; seekTo(+seek.value); });
      seek.addEventListener("change", function () { st.drag = false; sync(); });
    }
    if (mute) mute.addEventListener("click", function () { setMuted(!media.muted); });
    if (level) level.addEventListener("input", function () { media.volume = level.value / 100; media.muted = +level.value === 0; sync(); });
    if (cc) cc.addEventListener("click", function () {
      if (cc.getAttribute("aria-disabled") === "true") { say(cc.getAttribute("aria-label")); return; }
      st.cc = !st.cc; sync();
      if (live) say(live.getAttribute(st.cc ? "data-cc-on" : "data-cc-off"));
    });
    if (speed) speed.addEventListener("change", function () { media.playbackRate = +speed.value || 1; });
    if (full) {
      if (document.fullscreenEnabled === false || !(box.requestFullscreen || box.webkitRequestFullscreen || media.webkitEnterFullscreen)) show(full, false);
      full.addEventListener("click", goFull);
    }
    if (retry) retry.addEventListener("click", function () {
      st.error = false;
      if (real) { var at = media.currentTime; media.load(); media.currentTime = at; }
      sync();
      if (play && !bar.hasAttribute("inert")) play.focus();
      if (real) start();
    });

    /* the media element's own events (a real source); the demo clock calls sync itself */
    function calm() { clearTimeout(st.w); st.waiting = false; sync(); }
    ["play", "timeupdate", "durationchange", "loadedmetadata", "seeking", "volumechange", "ratechange"].forEach(function (e) { media.addEventListener(e, sync); });
    ["playing", "canplay", "pause", "ended", "seeked"].forEach(function (e) { media.addEventListener(e, calm); });
    media.addEventListener("waiting", function () {   /* a stall shorter than 400ms is not worth saying */
      clearTimeout(st.w); st.w = setTimeout(function () { st.waiting = !media.paused; sync(); }, 400);
    });
    media.addEventListener("error", function () { if (media.error || media.networkState === 3) { clearTimeout(st.w); st.waiting = false; st.error = true; sync(); } }, true);
    if (media.textTracks && media.textTracks.addEventListener) media.textTracks.addEventListener("addtrack", sync);

    root.addEventListener("pointerdown", function () { st.hid = root.hasAttribute("data-idle"); });
    ["pointermove", "pointerdown", "keydown", "focusin", "focusout"].forEach(function (e) { root.addEventListener(e, wake); });
    root.addEventListener("click", function (ev) {
      var jump = ev.target.closest("[data-seek]"), hid = st.hid;
      st.hid = false;
      if (jump && root.contains(jump)) { seekTo(+jump.getAttribute("data-seek") || 0); start(); return; }
      /* a click on the picture itself; a bar that covers the picture lets it through (pointer-events: none) */
      if (!frame || !frame.contains(ev.target) || ev.target.closest("button, input, select, a, label, summary")) return;
      if (hid) return;   /* the bar was hidden: this tap only brought it back */
      toggle();
      if (play) play.focus({ preventScroll: true });   /* so Space and K work next */
    });
    root.addEventListener("keydown", function (ev) {
      if (ev.defaultPrevented || ev.ctrlKey || ev.metaKey || ev.altKey || ev.target.closest(TYPING)) return;
      var k = (ev.key || "").toLowerCase();
      if (k === "k" || (k === " " && !ev.target.closest("button, a, summary"))) toggle();
      else if (k === "m") setMuted(!media.muted);
      else if (k === "f") goFull();
      else return;
      ev.preventDefault();
    });

    media.controls = false; media.removeAttribute("controls");
    show(bar, true);
    jumps.forEach(function (b) { b.disabled = false; });
    if (media.hasAttribute("muted") || (mute && mute.getAttribute("aria-pressed") === "true")) media.muted = true;
    if (level) media.volume = level.value / 100;
    if (speed) media.playbackRate = +speed.value || 1;
    st.sync = sync;
    all = all.filter(function (s) { return s.root.isConnected; });
    all.push(st);
    sync();
  }

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  ["fullscreenchange", "webkitfullscreenchange"].forEach(function (e) {
    document.addEventListener(e, function () { all.forEach(function (s) { if (s.root.isConnected) s.sync(); }); });
  });
  /* players drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGVideo = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
