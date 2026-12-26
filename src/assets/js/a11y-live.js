/* UI Gallery · the Inspector's live accessibility check.
   Measures the open style as it is drawn right now (this theme, light or dark, this state, these tweaks) and says
   whether it passes WCAG 2.2 AA:
     Text contrast  1.4.3   4.5:1, or 3:1 for large text (24px and up, or 18.66px and up in bold)
     Edge contrast  1.4.11  3:1 for the fill, border or ring of a button or field against what is behind it
     Target size    2.5.8   24 by 24 CSS px for anything pressed
   It re-measures whenever the canvas, the theme or a tweak changes. It reads computed colours only, so text over a
   gradient, an image or a blend is counted as "not measured" and never as a pass. Disabled controls are left out, as
   WCAG leaves them out. */
(function () {
  "use strict";
  var box = document.querySelector("[data-ax-live]"), insp = document.querySelector("[data-insp]"); if (!box || !insp) return;
  var canvas = insp.querySelector(".insp__canvas"); if (!canvas) return;
  var sum = box.querySelector("[data-ax-sum]"), list = box.querySelector("[data-ax-rows]");

  var FIELD = 'input:not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="file"]):not([type="color"]):not([type="hidden"]), select, textarea';

  /* ---- colour */
  function parse(c) {
    var m = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,\/]\s*([\d.]+%?))?\s*\)$/.exec(c || "");
    if (m) { var a = m[4] === undefined ? 1 : (/%$/.test(m[4]) ? parseFloat(m[4]) / 100 : +m[4]); return [+m[1], +m[2], +m[3], a]; }
    m = /^color\(srgb\s+([\d.e-]+)\s+([\d.e-]+)\s+([\d.e-]+)(?:\s*\/\s*([\d.]+%?))?\)$/.exec(c || "");
    if (m) { var b = m[4] === undefined ? 1 : (/%$/.test(m[4]) ? parseFloat(m[4]) / 100 : +m[4]); return [m[1] * 255, m[2] * 255, m[3] * 255, b]; }
    return null;
  }
  function over(top, under) { var a = top[3]; return [0, 1, 2].map(function (i) { return top[i] * a + under[i] * (1 - a); }).concat(1); }
  function lum(c) { return [0, 1, 2].map(function (i) { var v = c[i] / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce(function (s, v, i) { return s + v * [0.2126, 0.7152, 0.0722][i]; }, 0); }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }

  /* ---- what is behind an element: every painted layer from it up to the page, flattened. null = cannot be read */
  function backdrop(el, view) {
    var layers = [], n = el;
    while (n && n.nodeType === 1) {
      var s = view.getComputedStyle(n);
      if (s.backgroundImage && s.backgroundImage !== "none") return null;
      if (s.mixBlendMode !== "normal" || (s.backdropFilter && s.backdropFilter !== "none")) return null;
      var c = parse(s.backgroundColor); if (!c) return null;
      if (c[3] > 0) { layers.push(c); if (c[3] === 1) break; }
      n = n.parentElement;
    }
    var base = layers.length && layers[layers.length - 1][3] === 1 ? layers.pop() : [255, 255, 255, 1];
    while (layers.length) base = over(layers.pop(), base);
    return base;
  }
  function seeThrough(el, view) { var o = 1, n = el; while (n && n.nodeType === 1) { o *= +view.getComputedStyle(n).opacity; n = n.parentElement; } return o; }
  function off(el) { return el.closest("[disabled], [aria-disabled='true'], [inert], [aria-hidden='true']"); }
  function shown(el, view) {
    var s = view.getComputedStyle(el); if (s.visibility !== "visible" || s.display === "none") return false;
    var r = el.getBoundingClientRect(); return r.width > 1 && r.height > 1;
  }
  function words(t) { t = t.replace(/\s+/g, " ").trim(); return t.length > 22 ? t.slice(0, 21) + "…" : t; }

  /* ---- the two measurements */
  function texts(root, view) {
    var out = { n: 0, fail: [], low: Infinity, skip: 0 }, doc = root.ownerDocument;
    var walk = doc.createTreeWalker(root, 4, null), node, seen = [];
    while ((node = walk.nextNode())) {
      if (!/\S/.test(node.nodeValue)) continue;
      var el = node.parentElement; if (!el || seen.indexOf(el) > -1) continue; seen.push(el);
      if (/^(SCRIPT|STYLE|TEMPLATE|OPTION)$/.test(el.tagName) || off(el) || !shown(el, view)) continue;
      var s = view.getComputedStyle(el), fg = parse(s.color), fill = s.webkitTextFillColor && parse(s.webkitTextFillColor);
      if (fill) fg = fill;
      var bg = backdrop(el, view), op = seeThrough(el, view);
      if (op < 0.05) continue;  /* faded out, as a closed menu is: nothing to read */
      if (!fg || !bg || fg[3] < 0.05 || /text/.test(s.backgroundClip || s.webkitBackgroundClip || "")) { out.skip++; continue; }
      var px = parseFloat(s.fontSize), big = px >= 24 || (px >= 18.66 && (+s.fontWeight || 400) >= 700), need = big ? 3 : 4.5;
      var r = ratio(over([fg[0], fg[1], fg[2], fg[3] * op], bg), bg);
      out.n++; if (r < out.low) out.low = r;
      if (r < need - 0.005) out.fail.push({ t: words(node.nodeValue), r: r, need: need });
    }
    /* what is typed in a field, or its placeholder, is text too */
    Array.prototype.forEach.call(root.querySelectorAll(FIELD), function (el) {
      if (off(el) || !shown(el, view) || el.tagName === "SELECT") return;
      var ph = !el.value && el.getAttribute("placeholder"), txt = el.value || ph; if (!txt) return;
      var s = view.getComputedStyle(el), fg = parse(ph ? view.getComputedStyle(el, "::placeholder").color : s.color), bg = backdrop(el, view), op = seeThrough(el, view) * (ph ? +view.getComputedStyle(el, "::placeholder").opacity || 1 : 1);
      if (!fg || !bg) { out.skip++; return; }
      var r = ratio(over([fg[0], fg[1], fg[2], fg[3] * op], bg), bg);
      out.n++; if (r < out.low) out.low = r;
      if (r < 4.495) out.fail.push({ t: words(txt) + (ph ? " (placeholder)" : ""), r: r, need: 4.5 });
    });
    out.fail.sort(function (a, b) { return a.r - b.r; });
    return out;
  }
  var PRESS = 'button, a[href], input:not([type="hidden"]), select, textarea, summary, [role="button"], [role="tab"], [role="menuitem"], [role="option"], [role="switch"], [role="checkbox"], [role="radio"], [role="slider"], [tabindex]:not([tabindex="-1"])';
  function targets(root, view) {
    var out = { n: 0, fail: [], small: Infinity };
    Array.prototype.forEach.call(root.querySelectorAll(PRESS), function (el) {
      if (off(el)) return;
      var hit = el;
      /* a hidden native input is pressed through its label */
      if (el.tagName === "INPUT" && (/^(checkbox|radio)$/.test(el.type) || !shown(el, view) || view.getComputedStyle(el).opacity === "0")) hit = el.closest("label") || (el.id && root.querySelector('label[for="' + el.id + '"]')) || el;
      if (!shown(hit, view)) return;
      var s = view.getComputedStyle(hit);
      if (s.display === "inline" && hit.tagName === "A" && hit.parentElement && /\S/.test(hit.parentElement.textContent.replace(hit.textContent, ""))) return;  /* a link inside a sentence is exempt */
      var r = hit.getBoundingClientRect(), w = Math.round(r.width * 10) / 10, h = Math.round(r.height * 10) / 10, m = Math.min(w, h);
      out.n++; if (m < out.small) out.small = m;
      if (m < 23.95) out.fail.push({ t: words(hit.getAttribute("aria-label") || hit.textContent || hit.tagName.toLowerCase()) || hit.tagName.toLowerCase(), w: w, h: h });
    });
    out.fail.sort(function (a, b) { return Math.min(a.w, a.h) - Math.min(b.w, b.h); });
    return out;
  }

  /* ---- the edge of a control: its fill, border or ring against what is behind it (1.4.11, 3:1). A text field must
     have one; a button that carries a label need not, so a faint one there is a note, never a failure */
  function rings(v) {
    var out = [];
    (v && v !== "none" ? v.split(/,(?![^(]*\))/) : []).forEach(function (part) {
      var c = /(rgba?\([^)]*\)|color\([^)]*\))/.exec(part), n = part.replace(/(rgba?\([^)]*\)|color\([^)]*\))/, "").match(/-?[\d.]+px/g);
      if (c && n && n.length >= 4 && parseFloat(n[2]) === 0 && parseFloat(n[3]) >= 1) out.push(parse(c[1]));
    });
    return out.filter(Boolean);
  }
  function edges(root, view) {
    var out = { n: 0, fail: [], note: [], low: Infinity };
    Array.prototype.forEach.call(root.querySelectorAll('button, [role="button"], a[href], ' + FIELD), function (el) {
      if (off(el) || !shown(el, view)) return;
      var s = view.getComputedStyle(el); if (s.display === "inline") return;
      /* the edge may be drawn by a wrapper (a field's box round its input), so look up to three levels out */
      var best = 0, n = el, hops = 0, bad = false;
      while (n && n !== root && hops < 4) {
        var c = view.getComputedStyle(n), behind = n.parentElement && backdrop(n.parentElement, view), bg = parse(c.backgroundColor);
        if (!behind || !bg || (c.backgroundImage && c.backgroundImage !== "none")) { bad = true; break; }
        var fill = bg[3] > 0 ? over(bg, behind) : behind; best = Math.max(best, ratio(fill, behind));
        var bc = parse(c.borderTopColor);
        if (bc && bc[3] > 0 && parseFloat(c.borderTopWidth) > 0 && c.borderTopStyle !== "none") best = Math.max(best, ratio(over(bc, fill), behind));
        rings(c.boxShadow).forEach(function (k) { if (k[3] > 0) best = Math.max(best, ratio(over(k, fill), behind)); });
        var bb = parse(c.borderBottomColor);  /* an underlined field has only a bottom line */
        if (bb && bb[3] > 0 && parseFloat(c.borderBottomWidth) > 0 && c.borderBottomStyle !== "none") best = Math.max(best, ratio(over(bb, fill), behind));
        n = n.parentElement; hops++;
      }
      if (bad) return;
      var field = el.matches(FIELD);
      if (!field && (best < 1.25 || el.closest('[role="menu"], [role="listbox"], [role="tablist"], nav, li') || seeThrough(el, view) < 0.05)) return;  /* nothing meant as an edge: a text-only button, a link, a row in a list */
      out.n++; if (best < out.low) out.low = best;
      if (best < 2.995) (field ? out.fail : out.note).push({ t: words(el.getAttribute("aria-label") || el.textContent || el.getAttribute("placeholder") || el.tagName.toLowerCase()) || el.tagName.toLowerCase(), r: best });
    });
    return out;
  }

  /* ---- where the style is drawn: the canvas, or the device frame when one is open */
  function stage() {
    var frame = canvas.querySelector("iframe.dev__frame");
    if (frame && frame.offsetParent) { try { var d = frame.contentDocument, sp = d && d.querySelector(".specimen"); if (sp) return { root: sp, view: frame.contentWindow }; } catch (e) {} return null; }
    var sp2 = canvas.querySelector(".insp__spec:not(.insp__spec--b)"); return sp2 ? { root: sp2, view: window } : null;
  }

  function fx(n) { return (Math.floor(n * 10) / 10).toFixed(1) + ":1"; }
  function row(state, term, text, items) {
    var d = document.createElement("div"); d.className = "axl__row axl__row--" + state;
    var dt = document.createElement("dt"), dd = document.createElement("dd"); dt.textContent = term; dd.textContent = text; d.appendChild(dt); d.appendChild(dd);
    if (items && items.length) { var ul = document.createElement("ul"); ul.className = "axl__list"; items.forEach(function (t) { var li = document.createElement("li"); li.textContent = t; ul.appendChild(li); }); dd.appendChild(ul); }
    return d;
  }
  function measure() {
    var st = stage(); if (!st) return;
    var T = texts(st.root, st.view), G = targets(st.root, st.view), rows = [], bad = 0, unsure = 0;
    if (!T.n && !T.skip) rows.push(row("na", "Text contrast", "No text in this style."));
    else if (T.fail.length) {
      bad++;
      rows.push(row("fail", "Text contrast", T.fail.length + " of " + T.n + (T.n === 1 ? " text is" : " texts are") + " too faint. Lowest " + fx(T.low) + ".",
        T.fail.slice(0, 3).map(function (f) { return "“" + f.t + "” " + fx(f.r) + ", needs " + f.need + ":1"; }).concat(T.fail.length > 3 ? ["and " + (T.fail.length - 3) + " more"] : [])));
    } else if (T.n) rows.push(row(T.skip ? "part" : "ok", "Text contrast", (T.n === 1 ? "The text reaches " : "All " + T.n + " texts reach ") + (T.low >= 4.5 ? "4.5:1" : "3:1 as large text") + ". Lowest " + fx(T.low) + "."));
    if (T.skip) { unsure++; rows.push(row("part", "Not measured", T.skip + (T.skip === 1 ? " text sits" : " texts sit") + " on a gradient, image or blend. Check " + (T.skip === 1 ? "it" : "them") + " by eye or with a contrast tool.")); }
    var E = edges(st.root, st.view), named = function (f) { return "“" + f.t + "” " + fx(f.r); };
    if (E.fail.length) { bad++; rows.push(row("fail", "Edge contrast", E.fail.length + (E.fail.length === 1 ? " field has" : " fields have") + " an edge below 3:1 against what is behind it.", E.fail.slice(0, 3).map(named))); }
    else if (E.note.length) { unsure++; rows.push(row("part", "Edge contrast", "The fill or border is " + fx(E.low) + " against what is behind it, under 3:1. A labelled button may pass without an edge, but this one is hard to see.", E.note.length > 1 ? E.note.slice(0, 3).map(named) : null)); }
    else if (E.n) rows.push(row("ok", "Edge contrast", "Fills and borders reach 3:1 against what is behind them. Lowest " + fx(E.low) + "."));
    if (!G.n) rows.push(row("na", "Target size", "Nothing to press."));
    else if (G.fail.length) {
      bad++;
      rows.push(row("fail", "Target size", G.fail.length + " of " + G.n + (G.n === 1 ? " control is" : " controls are") + " smaller than 24 by 24 px.",
        G.fail.slice(0, 3).map(function (f) { return "“" + f.t + "” " + f.w + " × " + f.h + " px"; }).concat(G.fail.length > 3 ? ["and " + (G.fail.length - 3) + " more"] : [])));
    } else rows.push(row("ok", "Target size", (G.n === 1 ? "The control is" : "All " + G.n + " controls are") + " at least 24 by 24 px. Smallest side " + (Math.round(G.small * 10) / 10) + " px."));
    list.textContent = ""; rows.forEach(function (r) { list.appendChild(r); });
    /* everything in it is disabled: WCAG leaves disabled controls out of contrast and size, so nothing was measured */
    var dis = !T.n && !T.skip && !G.n && st.root.querySelector("[disabled], [aria-disabled='true']");
    if (dis) rows = [row("na", "Disabled", "WCAG leaves disabled controls out of the contrast and size rules, so nothing is measured in this state.")];
    var verdict = dis ? "Not measured" : bad ? "Fails AA" : unsure ? "Needs a look" : "Passes AA", state = dis ? "na" : bad ? "fail" : unsure ? "part" : "ok";
    if (sum.textContent !== verdict) sum.textContent = verdict;
    box.setAttribute("data-ax-state", state);
  }

  /* ---- measure again whenever what is drawn can have changed. Twice: at once, and after colour transitions end */
  var t1 = 0, t2 = 0;
  function later() {
    /* soon after the first change (never pushed back by later ones), and once more when things have settled */
    if (!t1) t1 = setTimeout(function () { t1 = 0; measure(); }, 80);
    clearTimeout(t2); t2 = setTimeout(measure, 520);
    /* a device frame is a page of its own and is redrawn after the canvas: measure again each time it loads */
    var f = canvas.querySelector("iframe.dev__frame"); if (!f) return;
    if (!f.__ax) { f.__ax = true; f.addEventListener("load", later); }
    /* ...and whenever the page inside it is changed in place (a tweak or a state is sent into it without a reload) */
    try {
      var d = f.contentDocument;
      if (d && d.documentElement && !d.__ax) { d.__ax = true; new MutationObserver(later).observe(d.documentElement, { subtree: true, childList: true, attributes: true, characterData: true }); }
    } catch (e) {}
  }
  new MutationObserver(later).observe(canvas, { subtree: true, childList: true, attributes: true, characterData: true });
  new MutationObserver(later).observe(document.documentElement, { attributes: true });
  new MutationObserver(later).observe(document.head, { subtree: true, childList: true, characterData: true });
  insp.addEventListener("change", later); insp.addEventListener("input", later);
  document.addEventListener("ug:drawn", later);
  window.addEventListener("hashchange", later); window.addEventListener("resize", later);
  if (window.matchMedia) { try { window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", later); } catch (e) {} }
  window.UGAxLive = { measure: measure };
  later();
})();
