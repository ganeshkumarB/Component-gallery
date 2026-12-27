/* Kalai Kit · rules.js · rule builders for data-ug="rules". MIT, no dependencies.
   Parts are found by their class suffix: __list, __row, __row--nest, __group, __field, __op, __val, __join, __add
   (data-add="row", "group" or "do"), __remove, __and, __count (role="status") and __undo.
   - Without this script every choice is a real select or input and can still be changed and posted.
   - What a field needs is on its own <option>: data-type (number, choice, text, date), data-options ("Design|Sales"),
     data-pre ("£"). The operators of each type are on the form: data-ops-number="over:is over|under:is under"; one
     that needs no value ends in "!": "none!:is empty". Choosing a field swaps both, and keeps the value if it fits.
   - A new condition copies the shape of the first one ever drawn, so the look stays yours, and takes the focus.
     Enter in a value adds the next. The only action can't be removed; the last condition can, and the rule then says it
     applies to everything (data-empty).
   - Remove works at once. Undo stands beside the count until the next change; Ctrl+Z or ⌘Z on it works too.
   - After each change a bubbling "ug:rules" event fires on the form, detail { value, valid, count(text) }. value is
     { join, rows: [{ field, op, value } | { join, rows }], do: [{ field, value }] }. Call count("Matches 5 of 40") when
     your server has tried it out; it waits for a pause in typing, so it is fired and read out once.
   - A value left empty is marked when the field is left, with data-need ("Enter a value.") under it.
   UGRules.value(form) reads the rule, UGRules.test(value, record) tries it on one object, UGRules.check(form) marks what
   is missing and focuses the first, UGRules.wire(form) sets one up by hand. Forms added later are wired as they arrive.
   Words: data-and, data-or, data-empty, data-need, data-missing-one, data-missing ("{n} values are missing"),
   data-removed, data-undo, data-checking. */
(function () {
  "use strict";
  var SEL = '[data-ug="rules"]', seq = 0;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var kids = function (el, sel) { return Array.prototype.filter.call(el ? el.children : [], function (x) { return x.matches(sel); }); };
  var WORDS = { and: "and", or: "or", empty: "Everything.", need: "Enter a value.", "missing-one": "1 value is missing", missing: "{n} values are missing", removed: "Condition removed", undo: "Undo", checking: "Checking…" };

  function wire(form) {
    if (form.__ugRules) return;
    var any = form.querySelector('[class*="__list"]'), c = "";
    if (any) each(any.classList, function (k) { if (/__list$/.test(k)) c = k.slice(0, -6); });
    if (!c) return;
    var q = function (s, el) { return (el || form).querySelector("." + c + "__" + s); };
    var timer = 0, undo = null, id = c + "-w" + (++seq);
    var say = function (k, n) { return (form.getAttribute("data-" + k) || WORDS[k]).split("{n}").join(n); };
    var ifPart = q("part--if") || form, thenPart = q("part--then");
    var top = q("list", ifPart), doList = thenPart && q("list", thenPart);
    var words = {}, joinShape = null, rowShape = null, doShape = null, fieldSelect = null;

    /* learn the words and the shapes from what is on the page, once */
    (function () {
      each(form.querySelectorAll("." + c + "__and"), function (x) {
        var r = x.closest("." + c + "__row"), l = r.parentNode, j = joinOf(l);
        if (x.textContent.trim() && j && l !== doList) words[j.value === "any" ? "or" : "and"] = x.textContent.trim();
      });
      var r = top && top.querySelector("." + c + "__row:not(." + c + "__row--nest)");
      if (r) rowShape = r.cloneNode(true);
      var w = head(top); if (w && w.querySelector("select")) joinShape = w.cloneNode(true);
      var d = doList && q("row", doList); if (d) doShape = d.cloneNode(true);
    })();
    function head(list) { var w = list && list.previousElementSibling; return w && w.classList.contains(c + "__word") ? w : null; }
    function joinOf(list) { var w = head(list); return w && w.querySelector("select"); }
    function make(tag, cls, text) { var x = document.createElement(tag); x.className = cls.split(" ").map(function (k) { return c + "__" + k; }).join(" "); if (text) x.textContent = text; return x; }
    function chosen(row) { var s = q("field", row); return s && s.options[s.selectedIndex]; }
    function opsOf(type) { return (form.getAttribute("data-ops-" + type) || "is:is").split("|").map(function (x) { var n = x.indexOf(":"), k = x.slice(0, n); return { k: k.replace(/!$/, ""), t: x.slice(n + 1), none: /!$/.test(k) }; }); }
    function nameOf(x) { var l = x.closest("label"), s = l && l.querySelector("." + c + "__sr"); return x.getAttribute("aria-label") || (s ? s.textContent : ""); }
    function input(row) { var v = q("val", row); return v && v.querySelector("input, select"); }

    /* the operators and the control a field asks for */
    function fit(row, keep) {
      var o = chosen(row); if (!o) return;
      var type = o.getAttribute("data-type") || "", op = q("op", row), was = input(row), text = was ? was.value : "", box = q("val", row), none = !type;
      if (op) {
        var list = opsOf(type), now = op.value;
        if (!keep || !op.options.length) { op.textContent = ""; list.forEach(function (x) { var y = document.createElement("option"); y.value = x.k; y.textContent = x.t; op.appendChild(y); }); if (list.some(function (x) { return x.k === now; })) op.value = now; }
        none = list.some(function (x) { return x.k === op.value && x.none; });
      }
      var label = (form.getAttribute("data-value") || (was && nameOf(was) || "Value").split(":")[0]) + ": " + o.textContent.trim();
      var cross = q("remove", row); if (cross) cross.setAttribute("aria-label", (cross.getAttribute("aria-label") || "Remove").split(":")[0] + ": " + o.textContent.trim());
      if (keep && was && !none) return;
      clear(row); box.textContent = ""; box.removeAttribute("data-pre");
      if (none) return;
      var el;
      if (type === "choice") {
        var pick = make("label", "pick"), opts = (o.getAttribute("data-options") || "").split("|");
        el = make("select", "in"); opts.forEach(function (t) { var y = document.createElement("option"); y.textContent = t; el.appendChild(y); });
        if (opts.indexOf(text) > -1) el.value = text;
        pick.appendChild(make("span", "sr", label)); pick.appendChild(el); box.appendChild(pick);
      } else {
        el = make("input", "in"); el.type = type === "date" ? "date" : "text"; el.autocomplete = "off";
        if (type === "number") el.inputMode = "decimal";
        if (type !== "number" || number(text) !== null) el.value = text;
        if (o.getAttribute("data-pre")) box.setAttribute("data-pre", o.getAttribute("data-pre"));
        el.setAttribute("aria-label", label); box.appendChild(el);
      }
    }
    function number(t) { t = String(t).replace(/[^\d.,-]/g, "").replace(/,(?=\d{3}(\D|$))/g, "").replace(",", "."); return t && !isNaN(+t) ? +t : null; }

    /* the joining words, and what stands above an empty list */
    function tidy() {
      each(form.querySelectorAll("." + c + "__list"), function (list) {
        var rows = kids(list, "." + c + "__row"), j = joinOf(list), w = head(list), word = list === doList || !j || j.value === "all" ? words.and || say("and") : words.or || say("or");
        rows.forEach(function (r, i) { var a = kids(r, "." + c + "__and")[0]; if (a) a.textContent = i ? word : ""; });
        if (list === top && w) {
          if (!rows.length && j) { joinShape = w.cloneNode(true); joinShape.querySelector("select").value = j.value; var lead = w.firstChild && w.firstChild.nodeType === 3 ? w.firstChild.textContent : ""; w.textContent = lead; w.appendChild(make("span", "rest", say("empty"))); }
          else if (rows.length && !j && joinShape) { var back = joinShape.cloneNode(true); while (w.firstChild) w.removeChild(w.firstChild); while (back.firstChild) w.appendChild(back.firstChild); }
        }
        if (list === doList) rows.forEach(function (r) { var x = q("remove", r); if (rows.length < 2) { if (x) x.remove(); } else if (!x) { x = make("button", "remove"); x.type = "button"; x.setAttribute("aria-label", (form.getAttribute("data-remove") || "Remove") + ": " + chosen(r).textContent.trim()); r.appendChild(x); } });
      });
    }
    function clear(row) { var i = input(row), w = q("why", row); if (i) { i.removeAttribute("aria-invalid"); i.removeAttribute("aria-describedby"); } if (w) w.remove(); }
    function lacks(row) { var i = input(row); if (!i) return false; var o = chosen(row); return !i.value.trim() || (o && o.getAttribute("data-type") === "number" && number(i.value) === null); }
    function mark(row) {
      clear(row); if (!lacks(row)) return false;
      var w = make("p", "why", say("need")); w.id = id + "-" + (++seq); row.appendChild(w);
      var i = input(row); i.setAttribute("aria-invalid", "true"); i.setAttribute("aria-describedby", w.id); return true;
    }
    function leaves() { return Array.prototype.filter.call(form.querySelectorAll("." + c + "__row"), function (r) { return !r.classList.contains(c + "__row--nest"); }); }

    function read(list) {
      var j = joinOf(list);
      return { join: j ? j.value : "all", rows: kids(list, "." + c + "__row").map(function (r) {
        var g = kids(r, "." + c + "__group")[0]; if (g) return read(q("list", g));
        var o = chosen(r), i = input(r), op = q("op", r), v = i ? i.value.trim() : "";
        return { field: o.value, op: op ? op.value : "is", value: o.getAttribute("data-type") === "number" ? number(v) : v };
      }) };
    }
    function value() {
      var v = read(top);
      v["do"] = doList ? kids(doList, "." + c + "__row").map(function (r) { var o = chosen(r), i = input(r); return { field: o.value, value: i ? i.value.trim() : "" }; }) : [];
      return v;
    }
    function put(text, bad) { var x = q("count"); if (!x) return; x.classList.toggle(c + "__count--bad", !!bad); if (x.textContent !== text) x.textContent = text; }
    function changed(text) {
      clearTimeout(timer);
      if (text) put(text);
      timer = setTimeout(function () {
        var miss = leaves().filter(lacks).length, marked = form.querySelectorAll('[aria-invalid="true"]').length;
        if (marked && !text) put(marked === 1 ? say("missing-one") : say("missing", marked), true);
        var my = timer;
        form.dispatchEvent(new CustomEvent("ug:rules", { bubbles: true, detail: { value: value(), valid: !miss, count: function (t) { if (my === timer && !form.querySelector('[aria-invalid="true"]')) put(t); } } }));
      }, text ? 1600 : 350);
    }
    function noUndo() { undo = null; var u = q("undo"); if (u) u.hidden = true; }

    function add(kind, list, after) {
      noUndo(); var row;
      if (kind === "do") { row = doShape.cloneNode(true); }
      else if (kind === "group") {
        row = make("li", "row row--nest"); row.appendChild(make("span", "and"));
        var g = make("div", "group"), w = joinShape.cloneNode(true), l = make("ul", "list"), adds = make("div", "adds"), src = q("add", ifPart).cloneNode(true);
        if (w.firstChild && w.firstChild.nodeType === 3) w.removeChild(w.firstChild);
        w.querySelector("select").value = "any"; g.setAttribute("role", "group"); g.setAttribute("aria-label", (form.querySelector('[data-add="group"]') || src).textContent.trim());
        src.setAttribute("data-add", "row"); adds.appendChild(src); g.appendChild(w); g.appendChild(l); g.appendChild(adds); row.appendChild(g);
        var r1 = rowShape.cloneNode(true); l.appendChild(r1); fresh(r1);
      } else row = rowShape.cloneNode(true);
      if (after) after.insertAdjacentElement("afterend", row); else list.appendChild(row);
      if (kind !== "group") fresh(row);
      tidy(); var f = q("field", row); if (f) f.focus({ preventScroll: false });
      changed();
    }
    function fresh(row) { clear(row); each(row.querySelectorAll("option"), function (o) { o.defaultSelected = false; }); var i = input(row); if (i && i.tagName === "INPUT") i.value = ""; var f = q("field", row); if (f) f.selectedIndex = 0; fit(row); }
    function remove(row) {
      var list = row.parentNode, next = row.nextElementSibling || row.previousElementSibling, nest = list.closest("." + c + "__row--nest"), target = row;
      if (nest && kids(list, "." + c + "__row").length === 1) { target = nest; list = nest.parentNode; next = nest.nextElementSibling || nest.previousElementSibling; }   // an empty group goes with its last condition
      var before = target.nextSibling;
      target.remove(); tidy();
      var u = q("undo"), foot = q("foot");
      if (!u && foot) { u = make("button", "undo", say("undo")); u.type = "button"; foot.appendChild(document.createTextNode(" ")); foot.appendChild(u); }
      if (u) u.hidden = false;
      undo = function () { list.insertBefore(target, before && before.parentNode === list ? before : null); tidy(); noUndo(); var x = q("remove", target) || q("field", target); if (x) x.focus(); changed(); };
      var f = next && next.isConnected ? q("field", next) : null, a = list.parentNode.querySelector("." + c + "__add");
      (f || a || form).focus();
      changed(say("removed"));
    }

    form.noValidate = true;
    form.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || !form.contains(b)) return;
      if (b.classList.contains(c + "__add")) { var l = b.closest("." + c + "__adds").previousElementSibling; add(b.getAttribute("data-add") || "row", l); }
      else if (b.classList.contains(c + "__remove")) remove(b.closest("." + c + "__row"));
      else if (b.classList.contains(c + "__undo") && undo) undo();
    });
    form.addEventListener("change", function (e) {
      var t = e.target, row = t.closest("." + c + "__row");
      if (t.classList.contains(c + "__field")) fit(row); else if (t.classList.contains(c + "__op")) fit(row, true); else if (t.classList.contains(c + "__join")) tidy(); else if (row && lacks(row)) mark(row);
      noUndo(); changed();
    });
    form.addEventListener("input", function (e) { var row = e.target.closest("." + c + "__row"); if (e.target.tagName !== "INPUT") return; if (row && !lacks(row)) clear(row); noUndo(); changed(); });
    form.addEventListener("focusout", function (e) { var row = e.target.closest("." + c + "__row"); if (e.target.tagName === "INPUT" && row && e.target.defaultValue !== e.target.value && lacks(row)) { mark(row); changed(); } });
    form.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target.tagName === "INPUT") { e.preventDefault(); var r = e.target.closest("." + c + "__row"); if (r.parentNode !== doList) { if (!mark(r)) add("row", r.parentNode, r); else changed(); } }
      if (undo && (e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === "z" && e.target.tagName !== "INPUT") { e.preventDefault(); undo(); }
    });
    form.addEventListener("submit", function (e) { if (!check()) e.preventDefault(); });
    function check() {
      var bad = leaves().filter(mark);
      if (!bad.length) return true;
      put(bad.length === 1 ? say("missing-one") : say("missing", bad.length), true); input(bad[0]).focus(); return false;
    }
    form.__ugRules = { value: value, check: check };
  }

  /* one rule against one record: { amount: 640, team: "Design" } */
  function test(rule, rec) {
    var one = function (r) {
      if (r.rows) return test(r, rec);
      var v = rec[r.field], w = r.value, s = String(v == null ? "" : v).toLowerCase(), t = String(w == null ? "" : w).toLowerCase();
      switch (r.op) {
        case "over": case "after": return v > w; case "under": case "before": return v < w;
        case "not": return s !== t; case "has": return s.indexOf(t) > -1; case "hasnt": return s.indexOf(t) < 0; case "none": return !s;
        default: return s === t;
      }
    };
    return rule.join === "any" && rule.rows.length ? rule.rows.some(one) : rule.rows.every(one);
  }

  function all(root) { if (root.matches && root.matches(SEL)) wire(root); if (root.querySelectorAll) each(root.querySelectorAll(SEL), wire); }
  function start() {
    all(document);
    new MutationObserver(function (list) { list.forEach(function (r) { each(r.addedNodes, function (x) { if (x.nodeType === 1) all(x); }); }); }).observe(document.documentElement, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  window.UGRules = { wire: wire, test: test, value: function (f) { wire(f); return f.__ugRules.value(); }, check: function (f) { wire(f); return f.__ugRules.check(); } };
})();
