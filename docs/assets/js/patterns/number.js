/* UI Gallery · number.js · keys, steppers, checking and locale formatting for number inputs. MIT, no dependencies.
   Works by event delegation on [data-ug="number"], so fields added later need no setup. The field is an
   <input type="text" role="spinbutton"> with aria-valuemin / aria-valuemax (optional) and data-step.
   - ↑ ↓ step, Page Up / Page Down step by ten, Home / End go to the minimum / maximum when there is one.
     With Shift, Ctrl, Alt or Cmd the keys keep their text-editing meaning.
   - The − and + buttons (class …__step--down / …__step--up, tabindex="-1") step too and keep focus in the field.
     The one that would leave the range is disabled.
   - Values are read and written in the field's lang (the nearest [lang]): 1.234,5 in German, 1,234.5 in English.
     A misplaced separator is an error, never a guess. aria-valuenow always holds the plain number (1234.5).
   - On blur the value is checked (empty and required, not a number, too many decimals, out of range) and
     formatted; while it's invalid it's checked on every keystroke, so the error clears as soon as it's fixed.
     The message (the …-msg element the field is described by) says how to fix it, and the helper text returns.
   - Values beyond Number.MAX_SAFE_INTEGER are left as typed and not stepped: keep them as strings end to end. */
(function () {
  var ALERT = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>';
  var FIELD = '[data-ug="number"] [role="spinbutton"]';

  function host(el) { return el && el.closest ? el.closest('[data-ug="number"]') : null; }
  function fieldOf(root) { return root.querySelector('[role="spinbutton"]'); }
  function lang(f) { var el = f.closest("[lang]"); return (el && el.getAttribute("lang")) || navigator.language || "en"; }
  function nf(f, opts) {
    try { return new Intl.NumberFormat(lang(f) + "-u-nu-latn", opts); } catch (e) { return new Intl.NumberFormat("en", opts); }
  }
  function seps(f) {
    var g = ",", d = ".";
    nf(f).formatToParts(12345.6).forEach(function (p) { if (p.type === "group") g = p.value; if (p.type === "decimal") d = p.value; });
    return { g: g.replace(/\s/g, ""), d: d };
  }
  function decimals(s) { s = String(s); var i = s.indexOf("."); return i < 0 ? 0 : s.length - i - 1; }
  function attr(f, name) { var v = f.getAttribute(name); return v === null || v === "" ? null : parseFloat(v); }
  function reEsc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  /* Text in the field's locale → { empty } | { bad: "nan" | "format" } | { v: number, plain: "1234.5" } */
  function parse(f) {
    var s = f.value.trim();
    if (!s) return { empty: true };
    s = s.replace(/[٠-٩]/g, function (ch) { return String(ch.charCodeAt(0) - 0x660); })
         .replace(/[۰-۹]/g, function (ch) { return String(ch.charCodeAt(0) - 0x6f0); })
         .replace(/[\s  ]/g, "").replace(/−/g, "-");
    if (/[^\d.,'’+-]/.test(s)) return { bad: "nan" };
    var L = seps(f), sign = "";
    if (/^[+-]/.test(s)) { sign = s.charAt(0) === "-" ? "-" : ""; s = s.slice(1); }
    var parts = s.split(L.d);
    if (parts.length > 2) return { bad: "format" };
    var int = parts[0], frac = parts.length > 1 && parts[1] !== "" ? parts[1] : null;   // "5," and "5." read as 5
    if (L.g && int.indexOf(L.g) > -1) {
      if (!new RegExp("^\\d{1,3}(" + reEsc(L.g) + "\\d{3})+$").test(int)) return { bad: "format" };
      int = int.split(L.g).join("");
    }
    if (!/^\d*$/.test(int) || (frac !== null && !/^\d+$/.test(frac)) || (!int && frac === null)) return { bad: "format" };
    var plain = sign + (int.replace(/^0+(?=\d)/, "") || "0") + (frac !== null ? "." + frac : "");
    if (plain === "-0") plain = "0";
    return { v: parseFloat(plain), plain: plain };
  }
  function format(f, v, dec) { return nf(f, { minimumFractionDigits: dec, maximumFractionDigits: dec }).format(v); }
  function said(f, v) { return nf(f, { maximumFractionDigits: 20 }).format(v); }   // limits in messages: 0, not 0.00
  function safe(v) { return Math.abs(v) <= Number.MAX_SAFE_INTEGER; }

  function parts(f) {
    var root = host(f), base = root.classList[0];
    return { root: root, base: base, down: root.querySelector("." + base + "__step--down"), up: root.querySelector("." + base + "__step--up") };
  }
  function message(f, P) {
    var ids = (f.getAttribute("aria-describedby") || "").split(/\s+/);
    for (var i = 0; i < ids.length; i++) if (/-msg$/.test(ids[i])) { var el = document.getElementById(ids[i]); if (el) return el; }
    if (!f.id) f.id = "num-" + Math.random().toString(36).slice(2, 8);
    var p = document.createElement("p");
    p.className = P.base + "__msg"; p.id = f.id + "-msg"; p.dataset.hint = ""; p.hidden = true;
    P.root.appendChild(p);
    f.setAttribute("aria-describedby", ((f.getAttribute("aria-describedby") || "") + " " + p.id).trim());
    return p;
  }
  function say(f, P, text) {
    var msg = message(f, P);
    if (!msg.querySelector("svg")) msg.insertAdjacentHTML("afterbegin", ALERT);
    var node = msg.lastChild && msg.lastChild.nodeType === 3 ? msg.lastChild : msg.appendChild(document.createTextNode(""));
    if (!("hint" in msg.dataset)) msg.dataset.hint = f.getAttribute("aria-invalid") === "true" ? "" : node.nodeValue;
    if (text) f.setAttribute("aria-invalid", "true"); else f.removeAttribute("aria-invalid");
    node.nodeValue = text || msg.dataset.hint;
    msg.hidden = !node.nodeValue;
  }
  function affixes(P) {
    var a = P.root.querySelectorAll("." + P.base + "__affix"), f = fieldOf(P.root), pre = "", suf = "";
    Array.prototype.forEach.call(a, function (x) {
      if (x.compareDocumentPosition(f) & Node.DOCUMENT_POSITION_FOLLOWING) pre = x.textContent; else suf = x.textContent;
    });
    return { pre: pre, suf: suf };
  }
  /* aria-valuenow / -valuetext and the buttons follow the value */
  function sync(f, r) {
    var P = parts(f), lo = attr(f, "aria-valuemin"), hi = attr(f, "aria-valuemax"), off = f.disabled || f.readOnly;
    if (r && r.plain !== undefined) {
      f.setAttribute("aria-valuenow", r.plain);
      f.dataset.last = r.plain;
      var A = affixes(P);
      if (A.pre || A.suf) f.setAttribute("aria-valuetext", A.pre + f.value.trim() + (A.suf ? " " + A.suf : ""));
    } else {
      f.removeAttribute("aria-valuenow"); f.removeAttribute("aria-valuetext");
    }
    var v = r && r.plain !== undefined ? r.v : null;
    if (P.down) P.down.disabled = off || (v !== null && lo !== null && v <= lo);
    if (P.up) P.up.disabled = off || (v !== null && hi !== null && v >= hi);
  }
  function range(f, lo, hi, dec) {
    return lo !== null && hi !== null ? "from " + said(f, lo) + " to " + said(f, hi) : "";
  }
  /* Check the value; on blur (tidy) also format it. Returns the parse result. */
  function check(f, tidy) {
    var P = parts(f), r = parse(f), lo = attr(f, "aria-valuemin"), hi = attr(f, "aria-valuemax");
    var dec = decimals(f.dataset.step || "1"), err = "";
    if (r.empty) {
      if (f.required) err = "Enter a number" + (range(f, lo, hi, dec) ? " " + range(f, lo, hi, dec) : "") + ".";
    } else if (r.bad === "nan") {
      err = "Enter digits only, like " + format(f, f.dataset.last ? parseFloat(f.dataset.last) : Math.max(lo || 0, 0), dec) + ".";
    } else if (r.bad === "format") {
      err = "Check the separators: in this field, write numbers like " + format(f, 1234.5, Math.max(dec, 1)) + ".";
    } else if (decimals(r.plain.replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "")) > dec) {   // 19.990 is fine for cents
      err = dec ? "Use up to " + dec + (dec === 1 ? " decimal place." : " decimal places.") : "Enter a whole number.";
    } else if (hi !== null && r.v > hi) {
      err = "Enter " + said(f, hi) + " or less.";
    } else if (lo !== null && r.v < lo) {
      err = "Enter " + said(f, lo) + " or more.";
    }
    if (tidy && r.plain !== undefined && !err && safe(r.v)) f.value = format(f, r.v, dec);
    sync(f, r.plain !== undefined ? r : null);
    if (err || f.getAttribute("aria-invalid") === "true") say(f, P, err);
    return r;
  }
  function fire(f) { ["input", "change"].forEach(function (t) { f.dispatchEvent(new Event(t, { bubbles: true })); }); }
  /* n steps (±1, ±10), or "min" / "max" */
  function stepBy(f, n) {
    if (f.disabled || f.readOnly) return;
    var r = parse(f), lo = attr(f, "aria-valuemin"), hi = attr(f, "aria-valuemax");
    var st = parseFloat(f.dataset.step) || 1, dec = decimals(f.dataset.step || "1"), v;
    var clamp = function (x) { return Math.min(hi === null ? x : hi, Math.max(lo === null ? x : lo, x)); };
    if (n === "min" || n === "max") v = n === "min" ? lo : hi;
    else if (r.empty) v = clamp(0);                                   // the first step from empty: the minimum, or 0
    else {
      var from = r.plain !== undefined ? r.v : f.dataset.last ? parseFloat(f.dataset.last) : null;
      if (from === null || !safe(from)) return;                       // nothing to step from, or too big to step exactly
      v = (hi !== null && from > hi) || (lo !== null && from < lo) ? clamp(from) : clamp(from + n * st);
    }
    f.value = format(f, +v.toFixed(dec), dec);
    fire(f);
  }

  document.addEventListener("keydown", function (e) {
    var f = e.target;
    if (!f.matches || !f.matches(FIELD) || e.isComposing || e.shiftKey || e.ctrlKey || e.altKey || e.metaKey) return;
    var k = e.key, n = k === "ArrowUp" ? 1 : k === "ArrowDown" ? -1 : k === "PageUp" ? 10 : k === "PageDown" ? -10 : 0;
    if (k === "Home" && f.hasAttribute("aria-valuemin")) n = "min";
    if (k === "End" && f.hasAttribute("aria-valuemax")) n = "max";
    if (!n || f.readOnly || f.disabled) return;
    e.preventDefault();
    stepBy(f, n);
  });
  /* the buttons never take focus: it stays in (or moves to) the field */
  document.addEventListener("mousedown", function (e) {
    if (e.target.closest && e.target.closest('[data-ug="number"] [class*="__step--"]')) e.preventDefault();
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest('[data-ug="number"] [class*="__step--"]');
    if (!b || b.disabled) return;
    var f = fieldOf(host(b)); if (!f) return;
    stepBy(f, /__step--down/.test(b.className) ? -1 : 1);
    f.focus();
  });
  document.addEventListener("input", function (e) {
    var f = e.target;
    if (!f.matches || !f.matches(FIELD)) return;
    if (f.getAttribute("aria-invalid") === "true") check(f, false);    // live only while it's wrong
    else { var r = parse(f); sync(f, r.plain !== undefined ? r : null); }
  });
  document.addEventListener("change", function (e) {
    if (e.target.matches && e.target.matches(FIELD)) check(e.target, true);
  });
  function init() {
    Array.prototype.forEach.call(document.querySelectorAll(FIELD), function (f) {
      var now = f.getAttribute("aria-valuenow"); if (now !== null) f.dataset.last = now;
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
