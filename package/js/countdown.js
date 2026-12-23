/* UI Gallery · countdown.js · countdown timers for data-ug="countdown". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __timer (role="timer", shipped hidden), __unit
   (with data-unit="d|h|m|s", holding a __num and a __name), __verb ("Ends", with data-ended="Ended"), __flag (with
   data-ending and data-paused, holding a __flag-label), __pause (a button with data-pause and data-resume, holding a
   __pause-label, shipped hidden) and __live (a role="status" with data-at-<seconds> sentences and data-ended). The deadline
   is the root's <time datetime>. Any part but the <time> may be left out, and the root can be any element.
   - The deadline is read from datetime, which must be a full ISO 8601 moment with an offset or Z
     (2027-06-30T17:00:00+00:00), so it is the same instant for every visitor. Nothing is stored and nothing restarts:
     a reload shows the same moment. If datetime is missing or can't be read, nothing counts: the words in the markup
     stay, the timer stays hidden and the root gets data-state="error".
   - Once the first values are known the timer and the Pause button are shown (never zeros first). Numbers are padded
     to two digits in the element's language; a unit name takes data-one, data-two, data-few, data-many or data-zero
     when Intl.PluralRules asks for it. Leading days and hours that are zero are hidden, and the largest unit in the
     markup carries everything above it. Without a seconds unit, minutes round up.
   - Pause holds the digits (data-state="paused", the flag says data-paused, the button says data-resume). The
     deadline doesn't move: Resume shows the real time left now. Milestones and the end still happen while paused.
   - In the last stretch (data-ending on the root, such as "10m"; one hour by default) the root gets
     data-state="ending" and the flag says data-ending.
   - The __live line speaks only when a milestone is crossed while the page is open (each data-at-<seconds>) and once
     at the end (data-ended); two timers saying the same sentence at once say it once.
   - At the deadline: data-state="ended", the timer and the button are hidden, the verb becomes data-ended, and a
     "countdownend" event fires on the root. It stays ended.
   - A button with data-cd-extend inside the root fires a cancelable "countdownextend" event. Extending is your code's
     job: ask the server, then write the new moment to the <time> element's datetime (and its words); the countdown
     follows any change to datetime.
   - data-cd-demo="2d 14h 6m 40s" (or "hold", which leaves the markup untouched) is for the UI Gallery's own demos: a
     deadline that far from page load, so the demos never run out. It only works on a page whose <html> has the
     gallery's ug-js class; anywhere else it is ignored and the real datetime is used, so a copied demo can't become
     a timer that restarts for each visitor. */
(function () {
  var SEL = '[data-ug="countdown"]', SIZE = { d: 86400, h: 3600, m: 60, s: 1 };
  var GALLERY = document.documentElement.classList.contains("ug-js");
  var ISO = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})$/;
  var live = [], timer = 0, warned = false, said = { text: "", at: 0 };

  function span(text) {   /* "2d 14h 6m 40s" in seconds; NaN when nothing in it reads as a duration */
    var n = 0, hit = false;
    String(text || "").replace(/(\d+)\s*([dhms])/g, function (_, v, u) { n += +v * SIZE[u]; hit = true; });
    return hit ? n : NaN;
  }
  function langOf(el) { var l = el.closest("[lang]"); return (l && l.getAttribute("lang")) || undefined; }
  function pad(n, lang) {
    try { return new Intl.NumberFormat(lang, { minimumIntegerDigits: 2, useGrouping: false }).format(n); }
    catch (e) { return (n < 10 ? "0" : "") + n; }
  }
  function plural(n, lang) { try { return new Intl.PluralRules(lang).select(n); } catch (e) { return n === 1 ? "one" : "other"; } }
  function words(date, lang) {   /* the gallery's demo deadlines only: the moment in words, with its time zone */
    try {
      return new Intl.DateTimeFormat(!lang || lang === "en" ? "en-GB" : lang, { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZoneName: "short" }).format(date);
    } catch (e) { return date.toUTCString(); }
  }
  function say(st, text) {
    if (!st.live || !text) return;
    var now = Date.now();
    if (said.text === text && now - said.at < 1500) return;
    said = { text: text, at: now };
    st.live.textContent = text;
  }

  /* the deadline: the gallery's relative demo, or the <time> element's datetime */
  function read(st) {
    var demo = st.root.getAttribute("data-cd-demo"), iso = st.time ? st.time.getAttribute("datetime") || "" : "";
    if (demo && !GALLERY) {
      if (!warned && window.console) { warned = true; console.warn("countdown.js: data-cd-demo only works in the UI Gallery. Using the datetime of the <time> element."); }
      demo = "";
    }
    st.iso = iso;
    if (demo) {
      var s = span(demo);
      if (isNaN(s)) return false;
      st.end = Math.floor(Date.now() / 1000) * 1000 + s * 1000;
      if (st.time) {
        st.iso = new Date(st.end).toISOString();
        st.time.setAttribute("datetime", st.iso);
        st.time.textContent = words(new Date(st.end), st.lang);
      }
      return true;
    }
    if (!ISO.test(iso) || isNaN(Date.parse(iso))) return false;
    st.end = Date.parse(iso);
    return true;
  }

  function draw(st, now) {
    var left = st.end - now, secs = Math.ceil(left / 1000), root = st.root;
    if (st.last !== null) {   /* milestones crossed since the last tick: say only the latest */
      if (st.last > 0 && secs <= 0) say(st, st.live && st.live.getAttribute("data-ended"));
      else {
        var hit = 0;
        st.marks.forEach(function (m) { if (st.last > m && secs <= m && secs > 0 && (!hit || m < hit)) hit = m; });
        if (hit) say(st, st.live.getAttribute("data-at-" + hit));
      }
    }
    st.last = secs;
    if (secs <= 0) {
      root.setAttribute("data-state", "ended");
      if (st.timer) st.timer.hidden = true;
      if (st.pause) st.pause.hidden = true;
      if (st.flag) st.flag.hidden = true;
      if (st.verb && st.verb.getAttribute("data-ended")) st.verb.textContent = st.verb.getAttribute("data-ended");
      if (!st.ended) { st.ended = true; root.dispatchEvent(new CustomEvent("countdownend", { bubbles: true })); }
      return false;
    }
    if (st.ended) { st.ended = false; if (st.verb) st.verb.textContent = st.verbText; }
    var ending = secs <= st.ending, state = st.paused ? "paused" : ending ? "ending" : "";
    if (state) root.setAttribute("data-state", state); else root.removeAttribute("data-state");
    if (st.flag) {
      var text = st.paused ? st.flag.getAttribute("data-paused") : ending ? st.flag.getAttribute("data-ending") : "";
      if (st.ftext && st.ftext.textContent !== (text || "")) st.ftext.textContent = text || "";
      st.flag.hidden = !text;
    }
    if (st.pause) {
      st.pause.hidden = false;
      var label = st.pause.getAttribute(st.paused ? "data-resume" : "data-pause");
      if (st.ptext && label && st.ptext.textContent !== label) st.ptext.textContent = label;
    }
    if (st.paused && st.shown) return true;   /* held: the digits stay as they were */
    var rest = secs, lead = true;
    if (!st.units.some(function (u) { return u.key === "s"; })) rest = Math.ceil(secs / 60) * 60;
    st.units.forEach(function (u, i) {
      var v = Math.floor(rest / u.size);
      rest -= v * u.size;
      var drop = lead && v === 0 && (u.key === "d" || u.key === "h") && i < st.units.length - 1;
      if (!drop) lead = false;
      u.el.hidden = drop;
      var t = pad(v, st.lang);
      if (u.num && u.num.textContent !== t) {
        u.num.textContent = t;
        if (st.shown) u.num.setAttribute("data-tick", u.num.getAttribute("data-tick") === "0" ? "1" : "0");
      }
      if (u.name) {
        var word = u.name.getAttribute("data-" + plural(v, st.lang)) || u.other;
        if (u.name.textContent !== word) u.name.textContent = word;
      }
    });
    if (st.timer) st.timer.hidden = false;
    st.shown = true;
    return true;
  }

  function loop() {
    clearTimeout(timer); timer = 0;
    var now = Date.now(), next = 1000;
    live = live.filter(function (st) { return st.root.isConnected && draw(st, now); });
    if (!live.length) return;
    now = Date.now();
    live.forEach(function (st) { var r = (st.end - now) % 1000; if (r <= 0) r += 1000; if (r < next) next = r; });
    timer = setTimeout(loop, Math.max(16, next) + 4);
  }
  function start(st) {
    if (live.indexOf(st) < 0) live.push(st);
    loop();
  }
  function restart(st) {   /* the deadline changed: read it again */
    st.last = null;
    if (read(st)) { st.root.removeAttribute("data-state"); start(st); }
    else fail(st);
  }
  function fail(st) {
    var i = live.indexOf(st); if (i > -1) live.splice(i, 1);
    st.root.setAttribute("data-state", "error");
    if (st.timer) st.timer.hidden = true;
    if (st.pause) st.pause.hidden = true;
    if (st.flag) st.flag.hidden = true;
  }

  function wire(root) {
    var st = root._ugCountdown;
    if (st) { if (st.on && !st.ended) start(st); return; }   /* moved in the page: keep ticking */
    if (root.getAttribute("data-cd-demo") === "hold" && GALLERY) return;
    var c = root.classList[0], q = function (s) { return root.querySelector("." + c + "__" + s); };
    st = root._ugCountdown = { root: root, time: root.querySelector("time"), timer: q("timer"), verb: q("verb"), flag: q("flag"), ftext: q("flag-label"),
                               pause: q("pause"), ptext: q("pause-label"), live: q("live"), lang: langOf(root), last: null, shown: false, ended: false, on: false,
                               paused: root.getAttribute("data-state") === "paused" };
    st.verbText = st.verb ? st.verb.textContent : "";
    st.units = Array.prototype.map.call(root.querySelectorAll("." + c + "__unit[data-unit]"), function (el) {
      var name = el.querySelector("." + c + "__name"), key = el.getAttribute("data-unit");
      return { el: el, key: key, size: SIZE[key] || 1, num: el.querySelector("." + c + "__num"), name: name, other: name ? name.textContent : "" };
    }).sort(function (a, b) { return b.size - a.size; });
    var e = span(root.getAttribute("data-ending"));
    st.ending = isNaN(e) ? 3600 : e;
    st.marks = [];
    if (st.live) Array.prototype.forEach.call(st.live.attributes, function (a) { var m = /^data-at-(\d+)$/.exec(a.name); if (m) st.marks.push(+m[1]); });
    if (st.pause) st.pause.addEventListener("click", function () {
      if (st.ended) return;
      st.paused = !st.paused;
      loop();
    });
    root.addEventListener("click", function (ev) {
      var b = ev.target.closest && ev.target.closest("[data-cd-extend]");
      if (!b || !root.contains(b)) return;
      var go = root.dispatchEvent(new CustomEvent("countdownextend", { bubbles: true, cancelable: true }));
      if (go && GALLERY && root.hasAttribute("data-cd-demo")) {   /* the gallery's demo stands in for the server */
        if (span(b.getAttribute("data-cd-extend")) > 0) root.setAttribute("data-cd-demo", b.getAttribute("data-cd-extend"));
        restart(st);
        say(st, st.live && st.live.getAttribute("data-extended"));
      }
    });
    if (st.time && window.MutationObserver) {
      new MutationObserver(function () { if (st.time.getAttribute("datetime") !== st.iso) restart(st); }).observe(st.time, { attributes: true, attributeFilter: ["datetime"] });
    }
    st.on = true;
    if (read(st)) start(st); else fail(st);
  }

  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  document.addEventListener("visibilitychange", function () { if (!document.hidden && live.length) loop(); });
  /* countdowns drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGCountdown = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
