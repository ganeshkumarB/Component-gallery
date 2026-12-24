/* UI Gallery · audio.js · audio players for data-ug="audio". MIT, no dependencies.
   The markup works without this file: a native <audio controls>, its title and a transcript. Play and the controls
   group ship with the hidden attribute. This script removes `controls` from the <audio> element, shows the custom
   controls and keeps them in step with the media element.
   Parts are found by their class suffix under the root's block (the root's first class, up to any "__"): __media (the
   <audio> element), __play (a button with data-play, data-pause and data-again: its three names), __controls, __seek
   (a range input with data-text="{now} of {total}"), __time--now, __time--left, __mute (aria-pressed), __vol (a range
   input, 0 to 100), __rate (a select of speeds), __status (role="status" with data-playing, data-paused,
   data-buffering and data-ended), __error (holding __error-text and a __retry button) and __bar (a waveform's bars).
   Buttons with data-skip="-15" or data-skip="30" step by that many seconds; buttons with data-seek="130" (the
   timestamps of a transcript) play from that second. Only __media, __play, __controls and __seek are needed.
   - Nothing plays until someone presses Play. Starting one player pauses every other one on the page, and so does
     any other audio or video element that starts with its sound on.
   - The root gets data-state: none before the first press, then "playing", "paused", "buffering" (only when loading
     lasts longer than 400ms), "ended" or "error". Play's name follows it (data-play, data-pause, data-again).
   - The scrubber says the time in words in aria-valuetext ("2 minutes 10 seconds of 18 minutes"), spelled by
     Intl.NumberFormat in the element's language. It is refreshed when the scrubber is moved, when it takes focus and
     when the state changes, but not on every tick while it has focus, so a screen reader doesn't read the clock.
     --_p on the scrubber is the played share, for the CSS that draws it; played __bar elements get data-on.
   - The __status line speaks on state changes only: Playing, Paused, Buffering, Ended, or the error's text.
   - Keys are the native ones: buttons, range inputs and a select. One is added: Space on the scrubber plays and
     pauses. Nothing is listened for outside the player.
   - An error (the file can't be loaded or played) hides the controls and shows __error; focus moves to Retry when it
     was on a control. Retry loads the source again.
   - The length shown before the file's metadata loads is the root's data-duration, in seconds.
   - No source yet: the code copied from the UI Gallery has no src, because the gallery ships no media. While the
     <audio> element has no src and no <source>, and the root has data-duration, the same interface runs on a clock of
     that length so the player can be tried: a gallery demo. data-demo="paused 130" (state, then second) poses that
     demo without playing it and is read in this mode only. With a real source the media element drives everything.
     Without a source or a data-duration the native player is left as it is. */
(function () {
  "use strict";
  var SEL = '[data-ug="audio"]', STATES = /^(playing|paused|buffering|ended|error)$/;
  var players = [];

  function clock(s) {
    s = Math.max(0, Math.floor(s));
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + ":" + (m < 10 ? "0" : "") + m : String(m)) + ":" + (x < 10 ? "0" : "") + x;
  }
  function langOf(el) { var n = el.closest("[lang]"); return (n && n.getAttribute("lang")) || undefined; }
  /* 130 → "2 minutes 10 seconds", in the player's language; 2:10 where Intl can't spell units */
  function words(sec, lang) {
    sec = Math.max(0, Math.round(sec));
    var parts = [["hour", Math.floor(sec / 3600)], ["minute", Math.floor(sec % 3600 / 60)], ["second", sec % 60]];
    try {
      return parts.filter(function (p) { return p[1] || (!sec && p[0] === "second"); }).map(function (p) {
        return new Intl.NumberFormat(lang, { style: "unit", unit: p[0], unitDisplay: "long" }).format(p[1]);
      }).join(" ");
    } catch (e) { return clock(sec); }
  }

  /* Gallery demo: the copied code has no src, so there is nothing to play. Until one is added this stands in for the
     media element: a clock `total` seconds long with the same properties, firing the same events on the <audio>
     element. With a real source the media element drives everything and none of this runs. */
  function demoClock(media, total) {
    var f = { currentTime: 0, duration: total, paused: true, ended: false, muted: media.muted, volume: 1, playbackRate: 1 }, timer = 0, last = 0;
    function fire(type) { media.dispatchEvent(new Event(type)); }
    function tick() {
      var now = Date.now();
      f.currentTime = Math.min(total, f.currentTime + (now - last) / 1000 * f.playbackRate); last = now;
      if (!media.isConnected) { f.pause(); return; }
      if (f.currentTime < total) { fire("timeupdate"); return; }
      f.ended = true; f.pause(); fire("ended");
    }
    f.play = function () {
      if (!f.paused) return;
      if (f.currentTime >= total) f.currentTime = 0;
      f.paused = f.ended = false; last = Date.now(); timer = setInterval(tick, 250);
      fire("play"); fire("playing");
    };
    f.pause = function () { if (f.paused) return; clearInterval(timer); f.paused = true; fire("pause"); };
    f.load = function () { f.pause(); f.currentTime = 0; f.ended = false; };
    return f;
  }

  function wire(root) {
    if (root._ugAudio) return root._ugAudio;
    var block = root.classList[0].split("__")[0], q = function (s) { return root.querySelector("." + block + "__" + s); };
    var media = q("media") || root.querySelector("audio"), play = q("play"), controls = q("controls"), seek = q("seek");
    if (!media || !play || !controls || !seek) return null;
    var length = parseFloat(root.getAttribute("data-duration")) || 0;
    var real = media.hasAttribute("src") || !!media.querySelector("source") || !!media.srcObject;
    if (!real && !length) return null;   /* nothing to play and no length to show: the native player stays */
    var m = real ? media : demoClock(media, length);
    var now = q("time--now"), left = q("time--left"), mute = q("mute"), vol = q("vol"), rate = q("rate"), status = q("status"),
        error = q("error"), errorText = q("error-text"), retry = q("retry"), bars = root.querySelectorAll("." + block + "__bar"),
        stamps = root.querySelectorAll("[data-seek]"), lang = langOf(root);
    var state = "", held = false, asked = false, hush = false, wait = 0;

    function total() { return isFinite(m.duration) && m.duration > 0 ? m.duration : length; }

    /* the state: on the root for the CSS, in Play's name, and spoken once unless quiet */
    function set(next, quiet) {
      clearTimeout(wait); wait = 0;
      var bad = next === "error", lost = bad && !quiet && (play.contains(document.activeElement) || controls.contains(document.activeElement));
      state = next;
      if (next) root.setAttribute("data-state", next); else root.removeAttribute("data-state");
      play.hidden = controls.hidden = bad;
      if (error) error.hidden = !bad;
      var name = play.getAttribute(next === "playing" || next === "buffering" ? "data-pause" : next === "ended" ? "data-again" : "data-play");
      if (name) play.setAttribute("aria-label", name);
      if (lost && retry) retry.focus();
      if (status) status.textContent = quiet ? "" : bad ? (errorText || error || status).textContent.trim() : status.getAttribute("data-" + next) || "";
    }

    /* the time: the scrubber, both clocks, the waveform and the transcript line. say: also the scrubber's words */
    function paint(say) {
      var d = total(), t = Math.min(m.currentTime || 0, d), i, on = null;
      if (+seek.max !== Math.round(d)) seek.max = Math.round(d);
      seek.value = t;
      seek.style.setProperty("--_p", (d ? t / d * 100 : 0).toFixed(2) + "%");
      if (now) now.textContent = clock(t);
      if (left) left.textContent = "\u2212" + clock(Math.round(d) - Math.floor(t));
      for (i = 0; i < bars.length; i++) bars[i].toggleAttribute("data-on", d > 0 && (i + .5) / bars.length <= t / d);
      for (i = 0; i < stamps.length; i++) if (state && state !== "error" && parseFloat(stamps[i].getAttribute("data-seek")) <= t) on = stamps[i];
      for (i = 0; i < stamps.length; i++) { if (stamps[i] === on) stamps[i].setAttribute("aria-current", "true"); else stamps[i].removeAttribute("aria-current"); }
      if (say) seek.setAttribute("aria-valuetext", (seek.getAttribute("data-text") || "{now} / {total}").replace("{now}", words(t, lang)).replace("{total}", words(d, lang)));
    }
    function tick() { paint(m.paused || document.activeElement !== seek); }
    function sound() {
      if (mute) mute.setAttribute("aria-pressed", String(!!m.muted));
      if (vol) { var v = Math.round(m.volume * 100); vol.value = v; vol.style.setProperty("--_p", v + "%"); vol.setAttribute("aria-valuetext", v + "%"); }
    }

    function fail() { set("error"); }
    function start() {
      asked = true; held = false;
      var p = m.play();
      if (p && p.catch) p.catch(function (e) { if (!e || e.name !== "AbortError") fail(); });
    }
    /* quiet: paused because another player started, so "Paused" isn't spoken over it */
    function stop(quiet) {
      if (held) { held = false; set("paused", quiet); paint(true); }
      else if (!m.paused) { hush = !!quiet; m.pause(); }
    }
    function toggle() { if (held || !m.paused) stop(); else start(); }
    function go(t) {
      var d = total();
      m.currentTime = Math.max(0, Math.min(d, t));
      if (!real) m.ended = false;
      if (state === "ended" && m.currentTime < d) set("paused", true);
      paint(true);
      if (held) start();   /* a posed demo comes to life when it is moved */
    }

    play.addEventListener("click", toggle);
    seek.addEventListener("input", function () { go(parseFloat(seek.value)); });
    seek.addEventListener("focus", function () { paint(true); });
    /* the one key this adds: Space on the scrubber plays and pauses. Arrows, Home and End are the range input's own */
    seek.addEventListener("keydown", function (e) {
      if (e.key !== " " || e.altKey || e.ctrlKey || e.metaKey) return;
      e.preventDefault(); toggle();
    });
    root.addEventListener("click", function (e) {
      var b = e.target.closest("[data-skip], [data-seek]");
      if (!b || !root.contains(b) || state === "error") return;
      if (b.hasAttribute("data-skip")) go((m.currentTime || 0) + parseFloat(b.getAttribute("data-skip")));
      else { go(parseFloat(b.getAttribute("data-seek"))); if (m.paused) start(); }
    });
    if (mute) mute.addEventListener("click", function () { m.muted = !m.muted; sound(); });
    if (vol) vol.addEventListener("input", function () { m.volume = vol.value / 100; if (m.volume > 0) m.muted = false; sound(); });
    if (rate) {
      rate.addEventListener("change", function () { m.playbackRate = parseFloat(rate.value) || 1; });
      m.playbackRate = parseFloat(rate.value) || 1;
      if (real) media.defaultPlaybackRate = m.playbackRate;
    }
    if (retry) retry.addEventListener("click", function () {
      set(""); m.load(); paint(true); play.focus();
      if (real && asked) start();
    });

    /* the media element's own events (the demo clock fires the same ones) */
    function loading() { clearTimeout(wait); wait = setTimeout(function () { wait = 0; if (!m.paused) set("buffering"); }, 400); }
    media.addEventListener("play", loading);
    media.addEventListener("waiting", function () { if (!m.paused) loading(); });
    media.addEventListener("playing", function () { set("playing"); paint(true); });
    media.addEventListener("pause", function () { var quiet = hush; hush = false; if (!m.ended && state !== "error") { set("paused", quiet); paint(true); } });
    media.addEventListener("ended", function () { set("ended"); paint(true); });
    media.addEventListener("timeupdate", tick);
    media.addEventListener("durationchange", tick);
    media.addEventListener("volumechange", sound);
    /* capture: a failing <source> reports on itself, not on the <audio> element; only the last one failing is an error */
    media.addEventListener("error", function (e) { if (e.target === media || media.networkState === 3) fail(); }, true);

    media.removeAttribute("controls");
    set("", true); sound(); paint(true);
    if (real && vol) {   /* where the page can't set the volume (iPhone), the slider would do nothing: leave Mute only */
      var v = media.volume; media.volume = v > .5 ? v - .1 : v + .1;
      if (media.volume === v) vol.hidden = true;
      media.volume = v;
    }
    /* gallery demo only: pose the clock in a state, at a second, without playing */
    var pose = !real && (root.getAttribute("data-demo") || "").split(" ");
    if (pose && STATES.test(pose[0])) {
      m.currentTime = pose[0] === "ended" ? length : Math.min(length, parseFloat(pose[1]) || 0);
      m.ended = pose[0] === "ended";
      held = pose[0] === "playing" || pose[0] === "buffering";
      set(pose[0], true); paint(true);
    }
    players.push(root._ugAudio = { root: root, media: media, play: start, pause: stop, seek: go });
    return root._ugAudio;
  }

  /* one at a time: when any audio or video starts with its sound on, every other player here pauses */
  document.addEventListener("play", function (e) {
    if (!e.target || e.target.muted) return;
    players = players.filter(function (p) { return p.root.isConnected; });
    players.forEach(function (p) { if (p.media !== e.target) p.pause(true); });
  }, true);

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  /* players drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGAudio = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
