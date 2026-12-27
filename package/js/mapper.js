/* Kalai Kit · mapper.js · import mappers for data-ug="mapper". MIT, no dependencies.
   Parts are found by their class suffix: __list, __row, __name, __sample, __pick, __is, __bad, __fixes, __fix, __where,
   __why, __skip, __map, __count (role="status"), __foot and __go.
   - The rows come from data-csv, or from UGMapper.load(el, text, "team.csv"): comma, semicolon or tab, quotes and line
     breaks inside quotes, with or without a byte order mark. Nothing leaves the browser until you send it.
   - Your fields are the <option>s of the first list: data-type (email, date, number, choice), data-options
     ("Design|Sales"), data-need for one that must be there, data-like ("mail|e-mail") for other names it goes by. A
     column is matched when its name is one of these, whatever the case, spaces or dashes.
   - One column for each field: choosing a field that is taken moves it here, and the other column is left out.
   - Every row is checked after each change. Up to five are shown to fix (data-show); Enter or leaving the field checks
     it again, and a fixed row hands the focus to the next. Skip row leaves it out, with Undo.
   - Import: if a needed field has no column, the focus goes to the first column left out. If not, a bubbling, cancelable
     "ug:import" event fires, detail { rows: [{ name, email }], skipped: [3], bad: [5], progress(n), done(title, text),
     fail(text) }. rows are the good ones. Call preventDefault() and then progress, done or fail as your server answers;
     nothing else can be pressed meanwhile. Not prevented, it is done at once.
   - After done, "ug:import-undo" fires when Undo is pressed: take out exactly those rows.
   UGMapper.state(el) reads { map, ready, bad, skipped, missing }. Maps added later are wired as they arrive.
   Words: data-word-<name>; the names and the English are in WORDS below. "{n}" is a number, "{s}" a name. */
(function () {
  "use strict";
  var SEL = '[data-ug="mapper"]', seq = 0;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var WORDS = { matched: "Matched", chosen: "Chosen", out: "Left out", fix: "{n} to fix", ready: "{n} ready", "ready-one": "1 row is ready", "ready-all": "{n} rows are ready", skipped: "{n} skipped", need: "Choose the column for {s}", go: "Import {n}", "go-none": "Import",
    row: "Row {n}", skip: "Skip row", more: "and {n} more", undo: "Undo", value: "{s}, row {n}", file: "In {s}", into: "{s} goes into", empty: "{s} has no rows. Choose another file.",
    email: "Not a full address.", date: "Write it as 2025-01-31.", dates: "Day or month first? Write it as 2025-01-31.", number: "Not a number.", choice: "Choose {s}.", or: "or", blank: "Can’t be empty.", running: "{n} of {s} rows", done: "{n} rows added", failed: "It didn’t work. Nothing was added." };

  function parse(text) {
    text = String(text).replace(/^\uFEFF/, "");
    var first = text.split(/\r?\n/)[0], sep = [",", ";", "\t"].sort(function (a, b) { return first.split(b).length - first.split(a).length; })[0];
    var rows = [], row = [], cell = "", quoted = false;
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (quoted) { if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else quoted = false; } else cell += ch; }
      else if (ch === '"' && !cell) quoted = true;
      else if (ch === sep) { row.push(cell.trim()); cell = ""; }
      else if (ch === "\n" || ch === "\r") { if (ch === "\r" && text[i + 1] === "\n") i++; row.push(cell.trim()); rows.push(row); row = []; cell = ""; }
      else cell += ch;
    }
    if (cell || row.length) { row.push(cell.trim()); rows.push(row); }
    return { head: rows.shift() || [], rows: rows.map(function (r, n) { return { n: n + 2, c: r }; }).filter(function (r) { return r.c.some(Boolean); }) };   // numbered as the spreadsheet numbers them
  }
  var plain = function (s) { return String(s).toLowerCase().replace(/[\s_.-]+/g, ""); };

  function wire(root) {
    if (root.__ugMapper || root.getAttribute("data-state") === "reading") return;
    var any = root.querySelector('[class*="__foot"]'), c = "";
    if (any) each(any.classList, function (k) { if (/__foot$/.test(k)) c = k.slice(0, -6); });
    if (!c) return;
    var q = function (s, el) { return (el || root).querySelector("." + c + "__" + s); }, all = function (s, el) { return (el || root).querySelectorAll("." + c + "__" + s); };
    var word = function (k, n, s) { return (root.getAttribute("data-word-" + k) || WORDS[k]).split("{n}").join(n === undefined ? "" : typeof n === "number" ? n.toLocaleString(root.lang || document.documentElement.lang || undefined) : n).split("{s}").join(s === undefined ? "" : s); };
    var id = c + "-m" + (++seq), list = q("list"), shape = list && q("row", list) ? q("row", list).cloneNode(true) : null;
    if (!shape) return;
    var fields = [], data, map = [], hand = {}, over = {}, skip = [], bad = [], file = "", busy = false, undo = null, map0 = q("map"), max = +root.getAttribute("data-show") || 5;
    each(q("in", shape).options, function (o) { if (o.value) fields.push({ k: o.value, t: o.textContent.trim(), type: o.getAttribute("data-type") || "", need: o.hasAttribute("data-need"), like: (o.getAttribute("data-like") || "").split("|").filter(Boolean), options: (o.getAttribute("data-options") || "").split("|").filter(Boolean) }); });
    var field = function (k) { return fields.filter(function (f) { return f.k === k; })[0]; };

    function wrong(f, v) {
      if (!v) return f.need ? word("blank") : "";
      if (f.type === "email") return /^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/.test(v) ? "" : word("email");
      if (f.type === "number") return isNaN(+v.replace(/[\s,]/g, "")) ? word("number") : "";
      if (f.type === "date") {
        var m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(v);
        if (m) { var d = new Date(+m[1], m[2] - 1, +m[3]); return d.getMonth() === m[2] - 1 && d.getDate() === +m[3] ? "" : word("date"); }
        m = /^(\d{1,2})[\/.](\d{1,2})[\/.]\d{4}$/.exec(v);
        return m && m[1] <= 12 && m[2] <= 12 && m[1] !== m[2] ? word("dates") : word("date");
      }
      if (f.type === "choice" && f.options.length) {
        if (f.options.some(function (o) { return plain(o) === plain(v); })) return "";
        var last = f.options[f.options.length - 1], rest = f.options.slice(0, -1).join(", ");
        return word("choice", "", (rest ? rest + " " + word("or") + " " : "") + last);
      }
      return "";
    }
    var val = function (r, i) { var o = over[r.n + ":" + map[i]]; return o === undefined ? r.c[i] || "" : o; };

    function check() {
      bad = [];
      data.rows.forEach(function (r) {
        if (skip.indexOf(r.n) > -1) return;
        map.forEach(function (k, i) { if (!k) return; var w = wrong(field(k), val(r, i)); if (w) bad.push({ n: r.n, i: i, k: k, v: val(r, i), why: w }); });
      });
    }
    var badRows = function () { return bad.map(function (b) { return b.n; }).filter(function (n, i, a) { return a.indexOf(n) === i; }); };
    var missing = function () { return fields.filter(function (f) { return f.need && map.indexOf(f.k) < 0; }); };

    function paint(quiet) {
      check();
      each(all("row", list), function (li, i) {
        var n = bad.filter(function (b) { return b.i === i; }).length, s = q("in", li), w = q("is", li);
        if (s.value !== map[i]) s.value = map[i];
        li.setAttribute("data-is", !map[i] ? "none" : n ? "bad" : "ok");
        if (w) w.textContent = !map[i] ? word("out") : n ? word("fix", n) : hand[i] ? word("chosen") : word("matched");
      });
      var box = q("bad"), b = badRows().length;
      if (!bad.length) { if (box) box.remove(); }
      else {
        if (!box) { box = document.createElement("div"); box.className = c + "__bad"; box.setAttribute("role", "group"); box.setAttribute("aria-label", word("fix", b)); box.innerHTML = '<ul class="' + c + '__fixes"></ul>'; map0.insertAdjacentElement("afterend", box); }
        var ul = q("fixes", box), have = {};
        each(all("fix", ul), function (li) { have[li.getAttribute("data-row") + ":" + li.getAttribute("data-field")] = li; });
        bad.slice(0, max).forEach(function (x, i) {
          var key = x.n + ":" + x.k, li = have[key] || fixRow(x); delete have[key];
          q("why", li).textContent = x.why; q("in", li).setAttribute("aria-invalid", "true");
          if (ul.children[i] !== li) ul.insertBefore(li, ul.children[i] || null);
        });
        Object.keys(have).forEach(function (k) { have[k].remove(); });
        var more = q("more", box);
        if (bad.length > max) { if (!more) { more = document.createElement("p"); more.className = c + "__more"; box.appendChild(more); } more.textContent = word("more", bad.length - max); } else if (more) more.remove();
      }
      if (quiet) return;
      var ready = data.rows.length - skip.length - b, miss = missing(), go = q("go");
      var text = miss.length ? word("need", "", miss[0].t) : !b && !skip.length ? (ready === 1 ? word("ready-one") : word("ready-all", ready)) : [word("ready", ready), b ? word("fix", b) : "", skip.length ? word("skipped", skip.length) : ""].filter(Boolean).join(", ");
      say(text, miss.length); if (go) go.textContent = miss.length || !ready ? word("go-none") : word("go", ready);
      root.dispatchEvent(new CustomEvent("ug:mapper", { bubbles: true, detail: read() }));
    }
    function fixRow(x) {
      var li = document.createElement("li"), wid = id + "-" + (++seq), f = field(x.k);
      li.className = c + "__fix"; li.setAttribute("data-row", x.n); li.setAttribute("data-field", x.k);
      li.innerHTML = '<span class="' + c + '__where"></span><input class="' + c + '__in" type="text" autocomplete="off" aria-describedby="' + wid + '"><button class="' + c + "__btn " + c + '__skip" type="button"></button><p class="' + c + '__why" id="' + wid + '"></p>';
      q("where", li).textContent = word("row", x.n); q("in", li).value = x.v; q("in", li).setAttribute("aria-label", word("value", x.n, f.t));
      q("skip", li).textContent = word("skip"); q("skip", li).setAttribute("aria-label", word("skip") + ", " + x.n);
      return li;
    }
    function say(t, isBad) { var x = q("count"); if (!x) return; x.classList.toggle(c + "__count--bad", !!isBad); if (x.textContent !== t) x.textContent = t; }
    function read() { return { map: data.head.reduce(function (o, h, i) { o[h] = map[i]; return o; }, {}), ready: data.rows.length - skip.length - badRows().length, bad: badRows(), skipped: skip.slice(), missing: missing().map(function (f) { return f.k; }) }; }
    function setUndo(fn) {
      var u = q("undo"), go = q("go"); undo = fn;
      if (!u && fn) { u = document.createElement("button"); u.type = "button"; u.className = c + "__btn " + c + "__undo"; u.textContent = word("undo"); q("foot").insertBefore(u, go || null); }
      if (u) u.hidden = !fn;
    }

    function guess() {
      var used = {};
      map = data.head.map(function (h) {
        var f = fields.filter(function (x) { return !used[x.k] && [x.k, x.t].concat(x.like).some(function (n) { return plain(n) === plain(h); }); })[0];
        if (f) used[f.k] = 1; return f ? f.k : "";
      });
    }
    function load(text, name) {
      data = parse(text); file = name || file; over = {}; skip = []; hand = {}; setUndo(null); guess(); root.setAttribute("data-csv", "");
      if (name) { var h = q("heads"); if (h) h.firstElementChild.textContent = word("file", "", name); }
      list.textContent = ""; var box = q("bad"); if (box) box.remove();
      data.head.forEach(function (n, i) {
        var li = shape.cloneNode(true), s = q("sample", li), v = data.rows.filter(function (r) { return r.c[i]; })[0];
        q("name", li).textContent = n || "–"; if (s) s.textContent = v ? v.c[i] : ""; q("sr", li).textContent = word("into", "", n); each(q("in", li).options, function (o) { o.defaultSelected = false; });
        list.appendChild(li);
      });
      var go = q("go"); if (go) go.hidden = !data.rows.length;
      if (data.rows.length) paint(); else { say(word("empty", "", file || "The file"), true); }
    }

    /* what is on the page is the first answer: the lists as they stand, and rows already shown as skipped */
    data = parse(root.getAttribute("data-csv") || "");
    map = Array.prototype.map.call(all("row", list), function (li) { return q("in", li).value; });

    function hold(on) { busy = on; root.toggleAttribute("aria-busy", false); if (on) root.setAttribute("data-state", "importing"); else root.removeAttribute("data-state"); each(root.querySelectorAll("." + c + "__map select, ." + c + "__bad input, ." + c + "__bad button"), function (x) { x.disabled = on; }); var go = q("go"); if (go) go.hidden = on; }
    function send() {
      if (busy) return;
      var miss = missing();
      if (miss.length) { say(word("need", "", miss[0].t), true); var free = map.indexOf(""); q("in", all("row", list)[free < 0 ? 0 : free]).focus(); return; }
      var b = badRows(), good = data.rows.filter(function (r) { return skip.indexOf(r.n) < 0 && b.indexOf(r.n) < 0; });
      if (!good.length) { var f = q("bad"); if (f) q("in", f).focus(); return; }
      var rows = good.map(function (r) { var o = {}; map.forEach(function (k, i) { if (k) o[k] = val(r, i); }); return o; }), bar = null;
      setUndo(null); hold(true); var u = q("count"); u.tabIndex = -1; u.focus();
      var ev = new CustomEvent("ug:import", { bubbles: true, cancelable: true, detail: { rows: rows, skipped: skip.slice(), bad: b,
        progress: function (n) {
          if (!bar) { bar = document.createElement("progress"); bar.className = c + "__bar"; bar.max = rows.length; bar.setAttribute("aria-label", (q("title") || root).textContent.trim().slice(0, 80)); q("foot").insertBefore(bar, q("foot").firstChild); }
          bar.value = n; say(word("running", n, rows.length));
        },
        done: function (title, text) {
          if (bar) bar.remove(); busy = false; root.setAttribute("data-state", "done");
          var end = document.createElement("div"), box = q("bad"); end.className = c + "__end"; end.appendChild(document.createElement("b")).textContent = title || word("done", rows.length);
          if (text) { end.appendChild(document.createTextNode(" ")); end.appendChild(document.createElement("span")).textContent = text; }
          map0.hidden = true; map0.style.display = "none"; if (box) box.remove(); map0.insertAdjacentElement("beforebegin", end); say(""); u.textContent = "";
          end.setAttribute("role", "status"); end.tabIndex = -1; end.focus();
          setUndo(function () { root.dispatchEvent(new CustomEvent("ug:import-undo", { bubbles: true, detail: { rows: rows } })); end.remove(); map0.hidden = false; map0.style.display = ""; setUndo(null); hold(false); paint(); q("go").focus(); });
        },
        fail: function (text) { if (bar) bar.remove(); hold(false); say(text || word("failed"), true); q("go").focus(); } } });
      if (root.dispatchEvent(ev)) ev.detail.done();
    }

    root.addEventListener("change", function (e) {
      var li = e.target.closest("." + c + "__row"), i = li ? Array.prototype.indexOf.call(list.children, li) : -1;
      if (i < 0) return;
      var k = e.target.value, was = k ? map.indexOf(k) : -1;
      if (was > -1 && was !== i) { map[was] = ""; delete hand[was]; }
      map[i] = k; hand[i] = true; setUndo(null); paint();
    });
    function fixed(li, on) {
      var n = +li.getAttribute("data-row"), k = li.getAttribute("data-field"), key = n + ":" + k, input = q("in", li), v = input.value.trim(), next = li.nextElementSibling || li.previousElementSibling;
      var was = bad.filter(function (b) { return b.n === n && b.k === k; })[0];
      if (!was || was.v === v) return;
      over[key] = v; setUndo(null); paint();
      if (on && !li.isConnected) { var t = next && next.isConnected ? q("in", next) : q("bad") ? q("in", q("bad")) : q("go"); if (t) t.focus(); }
    }
    root.addEventListener("focusout", function (e) { var li = e.target.closest("." + c + "__fix"); if (li && e.target.tagName === "INPUT" && li.isConnected && !busy) { var to = e.relatedTarget; if (!to || !li.contains(to)) fixed(li, false); } });
    root.addEventListener("keydown", function (e) {
      var li = e.target.closest("." + c + "__fix");
      if (li && e.key === "Enter" && e.target.tagName === "INPUT") { e.preventDefault(); fixed(li, true); }
    });
    root.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || !root.contains(b)) return;
      if (b.classList.contains(c + "__go")) send();
      else if (b.classList.contains(c + "__undo") && undo) undo();
      else if (b.classList.contains(c + "__skip")) {
        var n = +b.closest("." + c + "__fix").getAttribute("data-row"); skip.push(n); paint();
        setUndo(function () { skip.splice(skip.indexOf(n), 1); setUndo(null); paint(); var li = root.querySelector('[data-row="' + n + '"]'); if (li) q("in", li).focus(); });
        var t = q("bad"); (t ? q("in", t) : q("go")).focus();
      }
    });
    check();
    root.__ugMapper = { load: load, state: read };
  }

  function init(el) { if (el.matches && el.matches(SEL)) wire(el); if (el.querySelectorAll) each(el.querySelectorAll(SEL), wire); }
  function start() {
    init(document);
    new MutationObserver(function (list) { list.forEach(function (r) { each(r.addedNodes, function (x) { if (x.nodeType === 1) init(x); }); }); }).observe(document.documentElement, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  window.UGMapper = { wire: wire, parse: parse, load: function (el, text, name) { wire(el); el.__ugMapper.load(text, name); }, state: function (el) { wire(el); return el.__ugMapper.state(); } };
})();
