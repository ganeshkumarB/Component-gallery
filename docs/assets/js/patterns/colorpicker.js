/* UI Gallery · colorpicker.js · colour pickers for data-ug="colorpicker". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __field (a text input, always there), __native
   (an <input type="color">), __trigger (a button with aria-controls="<panel id>"), __swatch, __pop (the panel, a
   role="dialog"), __area (a role="slider" with a __thumb), __hue and __alpha (range inputs), __opt (format buttons
   with data-format="hex|rgb|hsl"), __drop (the eyedropper, hidden), __chip (swatch buttons with data-color, inside
   __set groups; the one with data-set="recent" keeps recent colours), __contrast (with data-grades and one
   [data-text] per ratio), __msg (the field's aria-describedby, or the root's own __msg) and __live (a role="status").
   Any of them may be left out, and the root can be any element: an <li> in a list of tokens works the same.
   - On load the root gets data-ug-ready: the look's CSS then hides the native input and shows the swatch button.
     Without this file the native input and the text field both work on their own.
   - The swatch button opens the panel (data-open on the root) with focus on the colour area; Alt+↓ in the field
     does too. Esc closes it and returns focus to the button; Tab or a press outside closes it. A panel that is open
     in the markup (as the gallery shows it) stays until someone closes it.
   - The area: drag, or ← → for saturation and ↑ ↓ for brightness (Shift: 10), Page Up and Page Down brightness by
     10, Home and End no and full saturation; ← and → swap in right-to-left. aria-valuetext comes from data-text
     ("Saturation {s}%, brightness {v}%"), the hue's from its data-text and the root's data-names.
   - The field takes #1e6fd9, 1e6fd9, #1e6, #1e6fd9cc, rgb(30 111 217), rgb(30, 111, 217, .8) and hsl(214 76% 48%):
     it previews as you type, switches to the format typed and tidies the value on change (blur or Enter). A value
     that isn't a colour gets aria-invalid="true" and the field's data-invalid message in its aria-describedby.
   - Swatch groups hold one tab stop: ← → ↑ ↓ move, Home and End jump, Enter or Space chooses.
   - The eyedropper appears only where window.EyeDropper exists.
   - The colour is announced once it settles, in the __live status (data-text "{name}, {value}"): on release, 600ms
     after the last key, or when a swatch, a typed value or the eyedropper sets it. When the panel closes with a new
     colour, it goes to the front of the recent swatches (five at most).
   - The field fires input and change when the colour changes, so forms and frameworks see it. */
(function () {
  var SEL = '[data-ug="colorpicker"]';
  function clamp(x, a, b) { return Math.min(b, Math.max(a, x)); }
  function hx(n) { n = Math.round(n); return (n < 16 ? "0" : "") + n.toString(16); }
  function hsv2rgb(h, s, v) {
    s /= 100; v /= 100;
    function f(n) { var k = (n + h / 60) % 6; return Math.round(255 * (v - v * s * Math.max(0, Math.min(k, 4 - k, 1)))); }
    return [f(5), f(3), f(1)];
  }
  function rgb2hsv(r, g, b) {
    var mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn, h = 0;
    if (d) h = mx === r ? 60 * (((g - b) / d + 6) % 6) : mx === g ? 60 * ((b - r) / d + 2) : 60 * ((r - g) / d + 4);
    return [h, mx ? d / mx * 100 : 0, mx / 255 * 100];
  }
  function rgb2hsl(r, g, b) {
    var mx = Math.max(r, g, b) / 255, mn = Math.min(r, g, b) / 255, l = (mx + mn) / 2, d = mx - mn;
    return [rgb2hsv(r, g, b)[0], d ? d / (1 - Math.abs(2 * l - 1)) * 100 : 0, l * 100];
  }
  function hsl2rgb(h, s, l) {
    s /= 100; l /= 100;
    var a = s * Math.min(l, 1 - l);
    function f(n) { var k = (n + h / 30) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); }
    return [f(0), f(8), f(4)];
  }
  function lum(c) {
    return c.map(function (x) { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); })
      .reduce(function (s, x, i) { return s + x * [0.2126, 0.7152, 0.0722][i]; }, 0);
  }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function over(c, a, bg) { return c.map(function (x, i) { return x * a / 100 + bg[i] * (1 - a / 100); }); }
  function grade(r) { return r >= 7 ? 0 : r >= 4.5 ? 1 : r >= 3 ? 2 : 3; }
  function hueIndex(h) { var t = [15, 45, 70, 160, 195, 255, 290, 345]; for (var i = 0; i < t.length; i++) if (h < t[i]) return i; return 0; }
  function nameIndex(h, s, v) { return v < 20 ? 10 : s < 12 && v > 90 ? 9 : s < 15 ? 8 : hueIndex(h); }
  function alphaOf(t) { if (t == null || t === "") return 100; var n = parseFloat(t); return clamp(Math.round(/%$/.test(t) ? n : n * 100), 0, 100); }
  function channel(t) { var n = parseFloat(t); return /%$/.test(t) ? n * 2.55 : n; }

  /* a typed or pasted value: { rgb: [r, g, b], a: 0–100, fmt } or null */
  function parse(text) {
    var t = String(text || "").trim().toLowerCase(), m;
    if ((m = /^#?([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/.exec(t))) {
      var x = m[1].length < 6 ? m[1].split("").map(function (k) { return k + k; }).join("") : m[1];
      return { rgb: [0, 2, 4].map(function (i) { return parseInt(x.substr(i, 2), 16); }), a: x.length === 8 ? Math.round(parseInt(x.substr(6, 2), 16) / 2.55) : 100, fmt: "hex" };
    }
    var n = "(-?[\\d.]+%?)", sep = "\\s*[\\s,]\\s*", tail = "(?:\\s*[,/]\\s*([\\d.]+%?))?\\s*\\)$";
    if ((m = new RegExp("^rgba?\\(\\s*" + n + sep + n + sep + n + tail).exec(t))) {
      var c = [m[1], m[2], m[3]].map(channel);
      if (c.some(function (v) { return isNaN(v) || v < 0 || v > 255; })) return null;
      return { rgb: c.map(Math.round), a: alphaOf(m[4]), fmt: "rgb" };
    }
    if ((m = new RegExp("^hsla?\\(\\s*(-?[\\d.]+)(?:deg)?" + sep + "([\\d.]+)%" + sep + "([\\d.]+)%" + tail).exec(t))) {
      var s = +m[2], l = +m[3];
      if (s > 100 || l > 100) return null;
      return { rgb: hsl2rgb(((+m[1] % 360) + 360) % 360, s, l), a: alphaOf(m[4]), fmt: "hsl" };
    }
    return null;
  }
  function fire(el) { ["input", "change"].forEach(function (t) { el.dispatchEvent(new Event(t, { bubbles: true })); }); }

  function wire(root) {
    if (root._ugColor) return;
    var c = root.classList[0];
    function q(n) { return root.querySelector("." + c + "__" + n); }
    function qa(n) { return Array.prototype.slice.call(root.querySelectorAll("." + c + "__" + n)); }
    var field = q("field");
    if (!field) return;
    root._ugColor = true;
    root.setAttribute("data-ug-ready", "1");
    var nat = q("native"), trigger = q("trigger"), pid = trigger && trigger.getAttribute("aria-controls");
    var pop = pid ? root.querySelector('[id="' + pid + '"]') || document.getElementById(pid) : q("pop");
    var area = q("area"), hue = q("hue"), alpha = q("alpha"), live = q("live"), drop = q("drop"), box = q("contrast");
    var names = (root.getAttribute("data-names") || "Red|Orange|Yellow|Green|Teal|Blue|Purple|Pink|Grey|White|Black").split("|");
    var lang = (root.closest("[lang]") || document.documentElement).lang || undefined;
    var num = new Intl.NumberFormat(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1, numberingSystem: "latn" });
    var opt = qa("opt").filter(function (b) { return b.getAttribute("aria-pressed") === "true"; })[0];
    var st = { h: 0, s: 0, v: 0, a: 100, fmt: opt ? opt.getAttribute("data-format") : "hex", empty: true };
    var writing = false, timer = 0, said = "", start = "", drag = false;

    function set(p, keepFmt) {
      var hsv = rgb2hsv(p.rgb[0], p.rgb[1], p.rgb[2]);
      if (hsv[1] > 0 && hsv[2] > 0) st.h = hsv[0];   /* a grey keeps the hue it had, so the area doesn't jump to red */
      st.s = hsv[1]; st.v = hsv[2]; st.a = alpha ? p.a : 100; st.empty = false;
      if (!keepFmt && p.fmt) st.fmt = p.fmt;
    }
    function rgb() { return hsv2rgb(st.h, st.s, st.v); }
    function hex() { return "#" + rgb().map(hx).join(""); }
    function key() { return st.empty ? "" : hex() + (st.a < 100 ? hx(st.a * 2.55) : ""); }
    function text() {
      if (st.empty) return "";
      var c3 = rgb(), a = st.a < 100 ? " / " + st.a + "%" : "";
      if (st.fmt === "rgb") return "rgb(" + c3.join(" ") + a + ")";
      if (st.fmt === "hsl") { var l = rgb2hsl(c3[0], c3[1], c3[2]); return "hsl(" + Math.round(l[0]) % 360 + " " + Math.round(l[1]) + "% " + Math.round(l[2]) + "%" + a + ")"; }
      return key().toUpperCase();
    }
    function chip() { var k = key(); return qa("chip").filter(function (b) { return (b.getAttribute("data-color") || "").toLowerCase() === k; })[0]; }
    function name() {
      var b = chip(), lab = b && b.getAttribute("aria-label");
      return lab ? lab.split(",")[0] : names[nameIndex(st.h, st.s, st.v)] || "";
    }
    function fill(t, map) { for (var k in map) t = t.split("{" + k + "}").join(map[k]); return t; }

    function draw(writeField) {
      var k = key(), c3 = rgb(), s = Math.round(st.s), v = Math.round(st.v), h = Math.round(st.h) % 360;
      root.style.setProperty("--_hue", h);
      root.style.setProperty("--_x", s + "%");
      root.style.setProperty("--_y", (100 - v) + "%");
      if (st.empty) { root.style.removeProperty("--_o"); root.style.removeProperty("--_c"); }
      else {
        root.style.setProperty("--_o", hex());
        root.style.setProperty("--_c", st.a < 100 ? "rgb(" + c3.join(" ") + " / " + st.a + "%)" : hex());
        root.style.setProperty("--_on", ratio(c3, [255, 255, 255]) >= ratio(c3, [17, 19, 24]) ? "#ffffff" : "#111318");
      }
      root.classList.toggle(c + "--empty", st.empty);
      if (area) {
        area.setAttribute("aria-valuenow", s);
        area.setAttribute("aria-valuetext", fill(area.getAttribute("data-text") || "{s}%, {v}%", { s: s, v: v }));
      }
      if (hue) { hue.value = Math.round(st.h); hue.setAttribute("aria-valuetext", fill(hue.getAttribute("data-text") || "{h}", { h: h, name: names[hueIndex(h)] })); }
      if (alpha) { alpha.value = st.a; alpha.setAttribute("aria-valuetext", fill(alpha.getAttribute("data-text") || "{a}%", { a: st.a })); }
      if (nat && !st.empty) nat.value = hex();
      if (writeField) { field.value = text(); field.removeAttribute("aria-invalid"); message(false); }
      qa("opt").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-format") === st.fmt ? "true" : "false"); });
      qa("chip").forEach(function (b) { b.setAttribute("aria-pressed", (b.getAttribute("data-color") || "").toLowerCase() === k ? "true" : "false"); });
      qa("chips").forEach(rove);
      if (box) {
        box.hidden = st.empty;
        var grades = (box.getAttribute("data-grades") || "AAA|AA|AA large text|Fails").split("|");
        var spans = box.querySelectorAll("[data-text]");
        [[255, 255, 255], [0, 0, 0]].forEach(function (bg, i) {
          if (!spans[i] || st.empty) return;
          var r = ratio(over(c3, st.a, bg), bg);
          spans[i].textContent = fill(spans[i].getAttribute("data-text"), { r: num.format(Math.floor(r * 10) / 10), g: grades[grade(r)] });
        });
      }
    }
    function message(bad) {
      var id = (field.getAttribute("aria-describedby") || "").split(" ")[0];
      var msg = id ? root.querySelector('[id="' + id + '"]') || document.getElementById(id) : q("msg");   /* no ids: the root's own __msg */
      if (bad) field.setAttribute("aria-invalid", "true"); else field.removeAttribute("aria-invalid");
      if (!msg) return;
      if (bad) {
        if (msg.ugHint == null) msg.ugHint = msg.innerHTML;
        msg.textContent = fill(field.getAttribute("data-invalid") || "{v} isn’t a colour.", { v: field.value.trim() });
      } else if (msg.ugHint != null) { msg.innerHTML = msg.ugHint; msg.ugHint = null; }
    }
    function say() {
      if (!live || st.empty) return;
      var t = fill(live.getAttribute("data-text") || "{name}, {value}", { name: name(), value: text() });
      live.textContent = "";
      setTimeout(function () { live.textContent = t; }, 60);   /* cleared first, so the same words are read again */
    }
    function commit() {
      clearTimeout(timer);
      if (key() === said) return;
      said = key();
      writing = true; fire(field); writing = false;
      say();
    }
    function soon() { clearTimeout(timer); timer = setTimeout(commit, 600); }

    function rove(group) {
      var bs = group.querySelectorAll("button"), on = group.querySelector('[aria-pressed="true"]') || bs[0];
      Array.prototype.forEach.call(bs, function (b) { b.tabIndex = b === on ? 0 : -1; });
    }
    function remember() {
      var list = root.querySelector("." + c + '__set[data-set="recent"] .' + c + "__chips");
      if (!list || st.empty) return;
      var k = key(), b = Array.prototype.filter.call(list.children, function (x) { return (x.getAttribute("data-color") || "").toLowerCase() === k; })[0];
      if (!b) {
        var tpl = list.firstElementChild || root.querySelector("." + c + "__chip");
        if (!tpl) return;
        b = tpl.cloneNode(false);
        b.setAttribute("data-color", k);
        b.setAttribute("aria-label", name() + ", " + key().toUpperCase());
        b.style.setProperty("--_c", root.style.getPropertyValue("--_c"));
        b.style.setProperty("--_on", root.style.getPropertyValue("--_on"));
      }
      list.insertBefore(b, list.firstChild);
      while (list.children.length > 5) list.removeChild(list.lastElementChild);
      draw(false);
    }

    function isOpen() { return !!pop && !pop.hidden; }
    function open() {
      if (!pop || !trigger || trigger.disabled) return;
      root.setAttribute("data-open", "");
      pop.hidden = false;
      trigger.setAttribute("aria-expanded", "true");
      start = key();
      (area || pop.querySelector("button, input")).focus();
    }
    function close(refocus) {
      if (!isOpen()) return;
      root.removeAttribute("data-open");
      pop.hidden = true;
      if (trigger) trigger.setAttribute("aria-expanded", "false");
      commit();
      if (key() !== start) remember();
      if (refocus && trigger) trigger.focus();
    }
    root._ugClose = close;

    /* start from the field's value (or the native input's) */
    var first = parse(field.value) || (nat && nat.hasAttribute("value") ? parse(nat.value) : null);
    /* rgb() and hsl() round, so the exact colour comes from the root's --_o (or the native input) when they agree */
    var exact = parse(root.style.getPropertyValue("--_o")) || (nat && nat.hasAttribute("value") ? parse(nat.getAttribute("value")) : null);
    if (first && exact && first.fmt !== "hex" && first.rgb.every(function (v, i) { return Math.abs(v - exact.rgb[i]) <= 3; })) first.rgb = exact.rgb;
    if (first) { var f0 = opt ? st.fmt : first.fmt; set(first); st.fmt = f0; }
    if (alpha && first) st.a = +alpha.value;
    said = key();
    if (drop) drop.hidden = !("EyeDropper" in window);
    if (field.getAttribute("aria-invalid") !== "true") draw(false);

    if (trigger) trigger.addEventListener("click", function () { if (isOpen()) close(true); else open(); });
    if (nat) {
      nat.addEventListener("input", function () { var p = parse(nat.value); if (p) { set(p, true); draw(true); } });
      nat.addEventListener("change", commit);
    }
    field.addEventListener("input", function () {
      if (writing) return;
      var p = parse(field.value);
      if (p) { set(p); draw(false); field.removeAttribute("aria-invalid"); message(false); }
    });
    field.addEventListener("change", function () {
      if (writing) return;
      if (!field.value.trim()) { st.empty = true; draw(true); commit(); return; }
      var p = parse(field.value);
      if (!p) { message(true); return; }
      set(p); draw(true); commit();
    });
    field.addEventListener("keydown", function (e) {
      if (e.altKey && e.key === "ArrowDown") { e.preventDefault(); open(); }
      else if (e.key === "Enter" && field.value.trim() && !parse(field.value)) { e.preventDefault(); message(true); }
    });

    if (area) {
      var point = function (e) {
        var r = area.getBoundingClientRect(), x = clamp((e.clientX - r.left) / r.width, 0, 1), y = clamp((e.clientY - r.top) / r.height, 0, 1);
        if (getComputedStyle(root).direction === "rtl") x = 1 - x;
        st.s = x * 100; st.v = 100 - y * 100; st.empty = false;
        draw(true);
      };
      area.addEventListener("pointerdown", function (e) {
        if (e.button) return;
        e.preventDefault(); area.focus(); drag = true;
        if (area.setPointerCapture) area.setPointerCapture(e.pointerId);
        point(e);
      });
      area.addEventListener("pointermove", function (e) { if (drag) point(e); });
      ["pointerup", "pointercancel"].forEach(function (t) { area.addEventListener(t, function () { if (drag) { drag = false; commit(); } }); });
      area.addEventListener("keydown", function (e) {
        var step = e.shiftKey ? 10 : 1, dx = getComputedStyle(root).direction === "rtl" ? -1 : 1;
        switch (e.key) {
          case "ArrowRight": st.s += step * dx; break;
          case "ArrowLeft": st.s -= step * dx; break;
          case "ArrowUp": st.v += step; break;
          case "ArrowDown": st.v -= step; break;
          case "PageUp": st.v += 10; break;
          case "PageDown": st.v -= 10; break;
          case "Home": st.s = 0; break;
          case "End": st.s = 100; break;
          default: return;
        }
        e.preventDefault();
        st.s = clamp(Math.round(st.s), 0, 100); st.v = clamp(Math.round(st.v), 0, 100); st.empty = false;
        draw(true); soon();
      });
    }
    if (hue) hue.addEventListener("input", function () { st.h = +hue.value; st.empty = false; draw(true); soon(); });
    if (alpha) alpha.addEventListener("input", function () { st.a = +alpha.value; st.empty = false; draw(true); soon(); });
    root.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest("button");
      if (!b || !root.contains(b)) return;
      if (b.classList.contains(c + "__opt")) {
        st.fmt = b.getAttribute("data-format");
        field.placeholder = { hex: "#RRGGBB", rgb: "rgb(R G B)", hsl: "hsl(H S% L%)" }[st.fmt] || field.placeholder;
        draw(!st.empty);
      }
      else if (b.classList.contains(c + "__chip")) { var p = parse(b.getAttribute("data-color")); if (p) { set(p, true); draw(true); commit(); } }
      else if (b === drop && window.EyeDropper) {
        new window.EyeDropper().open().then(function (r) { var p = parse(r.sRGBHex); if (p) { set(p, true); draw(true); commit(); } }).catch(function () {});
      }
    });
    root.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && isOpen() && (pop.contains(e.target) || e.target === trigger)) { e.preventDefault(); close(true); return; }
      var b = e.target.closest && e.target.closest("." + c + "__chip");
      if (!b) return;
      var bs = Array.prototype.slice.call(b.parentNode.querySelectorAll("button")), i = bs.indexOf(b), rtl = getComputedStyle(root).direction === "rtl", to = -1;
      switch (e.key) {
        case "ArrowRight": to = i + (rtl ? -1 : 1); break;
        case "ArrowLeft": to = i + (rtl ? 1 : -1); break;
        case "ArrowDown": to = i + 1; break;
        case "ArrowUp": to = i - 1; break;
        case "Home": to = 0; break;
        case "End": to = bs.length - 1; break;
        default: return;
      }
      e.preventDefault();
      to = (to + bs.length) % bs.length;
      bs.forEach(function (x, j) { x.tabIndex = j === to ? 0 : -1; });
      bs[to].focus();
    });
    root.addEventListener("focusout", function () {
      setTimeout(function () {
        var a = document.activeElement;
        if (root.hasAttribute("data-open") && a && a !== document.body && !root.contains(a)) close(false);
      }, 0);
    });
  }

  document.addEventListener("pointerdown", function (e) {
    Array.prototype.forEach.call(document.querySelectorAll(SEL + "[data-open]"), function (r) { if (!r.contains(e.target) && r._ugClose) r._ugClose(false); });
  });
  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
  /* specimens drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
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
  window.UGColorpicker = { wire: wire, init: init, parse: parse };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
