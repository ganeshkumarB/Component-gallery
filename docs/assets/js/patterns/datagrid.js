/* Kalai Kit · datagrid.js · a table people type in, for data-ug="datagrid". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (datagrid-sheet__cell → __cell). Each header says
   what its column holds: data-type (text, number, pick, check), data-options "A|B|C", data-min, data-max, data-whole,
   data-required, data-pre and data-post ("£", " %"), data-readonly (also on one cell). A cell's number is in data-v.
   - Without this script it is a table to read: frozen columns, header and all.
   - One Tab stop (role="grid"). Arrows, Home, End, Page Up and Page Down move; Shift selects; Ctrl or ⌘ goes to the edge.
   - Typing replaces, Enter or F2 opens, Esc puts back, Delete clears. Space turns a tick. Copy and paste work with any
     spreadsheet. Ctrl+Z and Ctrl+Shift+Z undo and redo, a pasted block in one step.
   - A value that breaks its column's rule stays, is marked aria-invalid and explained in __status; it is not sent.
   - A header sorts on a click or Enter, is resized by its edge (double-click fits it) or Shift + ← →, and its __pin,
     or P, freezes the columns up to it. Extra words: data-words='{"below": "{} can’t be below {n}", …}' on the root.
   Events on the root, all bubbling: "ug:cell" for each changed value, detail { row, key, from, to, cell, done(), fail(why) };
   call preventDefault() to save it yourself: the cell shows it is saving until done() or fail(). "ug:row" when __add is
   pressed, detail { row }. Rows are the <tr> elements: put your own id on them.
   Grids added later are wired as they arrive. UGDatagrid.wire(root), .value(cell), .set(cell, value), .freeze(root, n). */
(function () {
  "use strict";
  var SEL = '[data-ug="datagrid"]', MIN = 48;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var arr = function (list) { return Array.prototype.slice.call(list); };
  var text = function (el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; };
  var TICK = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m3.5 8.5 3 3 6-7"/></svg>';
  var WORDS = { below: "{} can’t be below {n}", above: "{} can’t be above {n}", number: "{} needs a number", whole: "{} needs a whole number", required: "{} can’t be blank", option: "{} is one of: {n}",
    readonly: "{} can’t be changed here", saving: "Saving…", saved: "{} saved", failed: "Not saved", pasted: "{n} cells pasted", cleared: "{n} cells cleared", copied: "{n} cells copied", undone: "Undone", redone: "Redone",
    range: "{n} cells", sum: "Sum {n}", yes: "Yes", no: "No", rows: "{n} items" };

  function wire(root) {
    if (root.__ugGrid || root.getAttribute("data-busy") === "true") return;   /* still loading: nothing to stop on yet, it is wired once data-busy goes */
    var c = root.classList[0], q = function (s) { return root.querySelector("." + c + "__" + s); }, k = function (s) { return c + "__" + s; };
    var table = q("table"), scroll = q("scroll");
    if (!table || !table.tHead) return;
    var body = table.tBodies[0], ths = arr(table.tHead.rows[0].cells), cols = arr(table.querySelectorAll("col"));
    var status = q("status"), undoBtn = q("undo"), sep = root.getAttribute("data-sep") || ",", dec = sep === "." ? "," : ".";
    var words = Object.assign({}, WORDS); try { Object.assign(words, JSON.parse(root.getAttribute("data-words") || "{}")); } catch (e) { /* keep the defaults */ }
    var S = root.__ugGrid = { r: 0, c: 0, ar: 0, ac: 0, undo: [], redo: [], ed: null }, rest = text(status);
    var rtl = function () { return getComputedStyle(root).direction === "rtl"; };
    var rows = function () { return arr(body.rows).filter(function (r) { return r.classList.contains(k("row")); }); };
    var type = function (i) { return ths[i].getAttribute("data-type") || "text"; };
    var name = function (i) { return text(ths[i].querySelector("." + k("label"))) || text(ths[i]); };
    var locked = function (cell) { return cell.hasAttribute("data-readonly") || ths[cell.cellIndex].hasAttribute("data-readonly"); };
    var at = function (r, i) { return r < 0 ? ths[i] : (rows()[r] || { cells: [] }).cells[i]; };
    function word(w, n, about) { return words[w].replace("{n}", n == null ? "" : n).replace("{}", about || ""); }
    function say(t, bad) { if (!status) return; status.textContent = t; status.classList.toggle(k("status--bad"), !!bad); }

    /* values */
    function show(n, i) {
      var p = String(Math.abs(n)).split(".");
      return (n < 0 ? "−" : "") + (ths[i].getAttribute("data-pre") || "") + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, sep) + (p[1] ? dec + p[1] : "") + (ths[i].getAttribute("data-post") || "");
    }
    function value(cell) {
      var t = type(cell.cellIndex), v = cell.getAttribute("data-v");
      if (t === "check") return v === "true";
      if (t === "number") return v == null || v === "" ? null : isNaN(+v) ? v : +v;
      return text(cell);
    }
    function parse(raw, i) {
      var t = type(i), s = String(raw == null ? "" : raw).trim();
      if (t === "check") return raw === true || /^(true|yes|1|x|✓)$/i.test(s) || s.toLowerCase() === words.yes.toLowerCase();
      if (t !== "number") return s;
      if (!s) return null;
      var bare = s.replace(/[−–]/g, "-").replace(ths[i].getAttribute("data-pre") || "", "").replace((ths[i].getAttribute("data-post") || "").trim(), "").replace(/[\s\u00a0\u202f'’]/g, "").split(sep).join("").replace(dec, ".");
      return bare !== "" && !isNaN(+bare) ? +bare : s;
    }
    function wrong(v, i) {
      var h = ths[i], t = type(i), n;
      if (v === null || v === "") return h.hasAttribute("data-required") ? word("required", "", name(i)) : "";
      if (t === "number") {
        if (typeof v !== "number") return word("number", "", name(i));
        if (h.hasAttribute("data-whole") && v % 1) return word("whole", "", name(i));
        if ((n = h.getAttribute("data-min")) !== null && v < +n) return word("below", n, name(i));
        if ((n = h.getAttribute("data-max")) !== null && v > +n) return word("above", n, name(i));
      }
      if (t === "pick" && (h.getAttribute("data-options") || "").split("|").indexOf(v) < 0) return word("option", h.getAttribute("data-options").split("|").join(", "), name(i));
      return "";
    }
    function put(cell, v) {
      var i = cell.cellIndex, t = type(i);
      if (t === "check") {
        cell.setAttribute("data-v", String(!!v)); cell.textContent = "";
        var s = document.createElement("span"); s.className = k("tick") + (v ? " " + k("tick--yes") : ""); s.setAttribute("role", "img"); s.setAttribute("aria-label", v ? words.yes : words.no); if (v) s.innerHTML = TICK;
        cell.appendChild(s);
      } else if (t === "number") {
        if (v === null) cell.removeAttribute("data-v"); else cell.setAttribute("data-v", v);
        cell.textContent = v === null ? "" : typeof v === "number" ? show(v, i) : v;
      } else {
        var chip = cell.querySelector("." + k("chip"));   /* a cell may dress its value: the element stays, the words change */
        if (chip && v) { chip.textContent = v; chip.setAttribute("data-is", v); } else { cell.textContent = ""; if (v && ths[i].hasAttribute("data-chip")) { chip = document.createElement("span"); chip.className = k("chip"); chip.textContent = v; chip.setAttribute("data-is", v); cell.appendChild(chip); } else cell.textContent = v; }
      }
      var bad = wrong(v, i);
      if (bad) { cell.setAttribute("aria-invalid", "true"); cell.__why = bad; } else { cell.removeAttribute("aria-invalid"); cell.__why = ""; }
      cell.classList.remove(k("cell--saving"), k("cell--saved"));
      return bad;
    }
    function sums() {
      each(root.querySelectorAll("[data-sum]"), function (f) {
        var i = f.cellIndex, n = 0;
        if (f.parentNode.parentNode === body) each(f.parentNode.cells, function (x) { if (x !== f && type(x.cellIndex) === "number" && !x.hasAttribute("data-sum")) { var v = value(x); if (typeof v === "number") n += v; } });
        else rows().forEach(function (r) { var v = value(r.cells[i]); if (typeof v === "number") n += v; });
        n = Math.round(n * 100) / 100;
        if (f.parentNode.parentNode === body) f.setAttribute("data-v", n);
        f.textContent = show(n, i); f.toggleAttribute("data-minus", n < 0);
      });
      each(body.querySelectorAll("." + k("cell--num")), function (x) { x.toggleAttribute("data-minus", value(x) < 0); });
    }
    function send(ch) {
      var cell = ch.cell, i = cell.cellIndex, over = false;
      var end = function (why) {
        if (over || cell.__turn !== turn) return;
        over = true; cell.classList.remove(k("cell--saving"));
        if (why != null) { cell.setAttribute("aria-invalid", "true"); cell.__why = why || words.failed; cell.__again = ch; if (!S.ed) say(cell.__why, true); return; }
        cell.classList.add(k("cell--saved")); if (!S.ed) say(word("saved", "", name(i)));
        setTimeout(function () { cell.classList.remove(k("cell--saved")); }, 1600);
      }, turn = cell.__turn = (cell.__turn || 0) + 1;
      cell.__again = null;
      var ev = new CustomEvent("ug:cell", { bubbles: true, cancelable: true, detail: { row: cell.parentNode, key: ths[i].getAttribute("data-key"), from: ch.from, to: ch.to, cell: cell, done: function () { end(); }, fail: function (why) { end(why || ""); } } });
      if (!root.dispatchEvent(ev)) { if (!over) { cell.classList.add(k("cell--saving")); say(words.saving); } }
    }
    /* apply a list of { cell, to }; one list is one step for Undo */
    function apply(list, how) {
      var bad = "", done = list.filter(function (x) { if (locked(x.cell)) return false; x.from = value(x.cell); return x.from !== x.to; });
      done.forEach(function (x) { x.bad = put(x.cell, x.to); bad = bad || x.bad; });
      if (!done.length) return 0;
      sums();
      if (how !== "undo" && how !== "redo") { S.undo.push(done.map(function (x) { return { cell: x.cell, from: x.from, to: x.to }; })); S.redo = []; }
      if (undoBtn) undoBtn.hidden = !S.undo.length;
      done.forEach(function (x) { if (!x.bad) send(x); });
      if (bad) say(bad, true);
      return done.length;
    }
    function back(from, to, how) {
      var step = from.pop(); if (!step) return;
      to.push(step);
      apply(step.map(function (x) { return { cell: x.cell, to: how === "undo" ? x.from : x.to }; }), how);
      var r = rows().indexOf(step[0].cell.parentNode);
      if (undoBtn) undoBtn.hidden = !S.undo.length;
      if (r > -1) go(r, step[0].cell.cellIndex);
      if (!root.querySelector("." + k("cell--saving"))) say(how === "undo" ? words.undone : words.redone);
    }

    /* moving and selecting */
    function box() { return [Math.min(S.r, S.ar), Math.min(S.c, S.ac), Math.max(S.r, S.ar), Math.max(S.c, S.ac)]; }
    function picked() { var b = box(), R = rows(), out = []; for (var r = Math.max(0, b[0]); r <= b[2]; r++) for (var i = b[1]; i <= b[3]; i++) out.push(R[r].cells[i]); return out; }
    function paint() {
      each(body.querySelectorAll('[aria-selected="true"]'), function (x) { x.removeAttribute("aria-selected"); });
      if (S.r < 0 || (S.r === S.ar && S.c === S.ac)) return false;
      var list = picked(), n = 0, any = 0;
      list.forEach(function (x) { x.setAttribute("aria-selected", "true"); var v = type(x.cellIndex) === "number" ? value(x) : null; if (typeof v === "number") { n += v; any++; } });
      say(word("range", list.length) + (any > 1 ? " · " + word("sum", show(Math.round(n * 100) / 100, list.filter(function (x) { return type(x.cellIndex) === "number"; })[0].cellIndex)) : ""));
      return true;
    }
    function go(r, i, o) {
      o = o || {};
      var R = rows(), old = root.querySelector('table [tabindex="0"]');
      r = Math.max(o.head === false ? 0 : -1, Math.min(R.length - 1, r)); i = Math.max(0, Math.min(ths.length - 1, i));
      if (old) old.tabIndex = -1;
      each(root.querySelectorAll("." + k("cell--on") + ", ." + k("th--on")), function (x) { x.classList.remove(k("cell--on"), k("th--on"), k("cell--show")); });
      S.r = r; S.c = i; if (!o.extend || r < 0) { S.ar = r; S.ac = i; }
      var x = at(r, i); if (!x) return;
      x.tabIndex = 0; x.classList.add(r < 0 ? k("th--on") : k("cell--on"));
      if (o.focus !== false) { x.focus({ preventScroll: true }); see(x); }
      if (!paint() && o.focus !== false) say(x.getAttribute("aria-invalid") ? x.__why || "" : rest, !!x.getAttribute("aria-invalid"));
    }
    /* keep the cell in view, clear of the frozen columns and the header */
    function see(x) {
      var s = scroll.getBoundingClientRect(), z = s.width / scroll.offsetWidth || 1, b = x.getBoundingClientRect(), pins = 0, R = rtl();
      if (!x.classList.contains(k("cell--pin")) && !x.classList.contains(k("th--pin"))) {
        ths.forEach(function (h) { if (h.classList.contains(k("th--pin"))) pins += h.offsetWidth; });
        var l = s.left + (R ? 0 : pins * z), rr = s.right - (R ? pins * z : 0);
        if (b.left < l) scroll.scrollLeft -= (l - b.left) / z + 1; else if (b.right > rr) scroll.scrollLeft += Math.min(b.right - rr, b.left - l) / z + 1;
      }
      var top = s.top + (x.parentNode.parentNode === table.tHead ? 0 : table.tHead.offsetHeight * z);
      if (b.top < top) scroll.scrollTop -= (top - b.top) / z; else if (b.bottom > s.bottom) scroll.scrollTop += (b.bottom - s.bottom) / z;
      if (x.scrollIntoViewIfNeeded) x.scrollIntoViewIfNeeded(false);
    }

    /* typing */
    function open(first) {
      var x = at(S.r, S.c), i = S.c, t = type(i);
      if (S.r < 0 || !x || S.ed) return;
      if (locked(x)) { say(word("readonly", "", name(i))); return; }
      if (t === "check") { apply([{ cell: x, to: !value(x) }]); return; }
      if (x.__again && first == null && !wrong(value(x), i)) { var again = x.__again; x.removeAttribute("aria-invalid"); send(again); return; }
      var old = value(x), html = arr(x.childNodes), box;
      if (t === "pick") {
        box = document.createElement("select");
        (ths[i].getAttribute("data-options") || "").split("|").forEach(function (o) { box.appendChild(new Option(o, o, false, o === old)); });
        if (!old || wrong(old, i)) { box.insertBefore(new Option(old || "", old || ""), box.firstChild); box.selectedIndex = 0; }
        if (first != null) each(box.options, function (o, n) { if (o.value && o.value.toLowerCase().indexOf(first.toLowerCase()) === 0 && (box.selectedIndex < 1 || box.options[box.selectedIndex].value[0].toLowerCase() !== first.toLowerCase())) box.selectedIndex = n; });
      } else {
        box = document.createElement("input"); box.type = "text"; if (t === "number") box.inputMode = "decimal";
        box.value = first != null ? first : old === null ? "" : typeof old === "number" ? String(old).replace(".", dec) : old; box.autocomplete = "off"; box.spellcheck = false;
      }
      box.className = k("input"); box.setAttribute("aria-label", name(i) + ", " + text(x.parentNode.cells[0]));
      S.ed = { cell: x, box: box, old: old };
      html.forEach(function (n) { x.removeChild(n); }); S.ed.nodes = html;
      x.classList.add(k("cell--edit")); x.appendChild(box); box.focus({ preventScroll: true }); see(x);
      if (box.setSelectionRange && first == null) box.select();
      if (t === "pick" && first == null && box.showPicker) try { box.showPicker(); } catch (e) { /* needs a press; the arrows work either way */ }
      box.addEventListener("keydown", function (e) {
        if (e.isComposing) return;
        e.stopPropagation();
        if (e.key === "Enter") { e.preventDefault(); if (shut(true)) go(S.r + (e.shiftKey ? -1 : 1), S.c, { head: false }); }
        else if (e.key === "Tab") {
          var n = S.c + (e.shiftKey ? -1 : 1), r = S.r;
          if (n < 0) { n = ths.length - 1; r--; } else if (n >= ths.length) { n = 0; r++; }
          if (r < 0 || r >= rows().length) { shut(true); go(S.r, S.c); return; }   /* first or last cell: Tab leaves */
          e.preventDefault(); if (shut(true)) go(r, n, { head: false });
        } else if (e.key === "Escape") { e.preventDefault(); shut(false); go(S.r, S.c); }
      });
      if (t === "pick") box.addEventListener("change", function () { if (S.ed && S.ed.box === box) { shut(true); go(S.r, S.c); } });
      box.addEventListener("blur", function () { if (S.ed && S.ed.box === box && document.hasFocus()) shut(true); });
    }
    /* close the editor; true when the value is good (or was put back) */
    function shut(keep) {
      var E = S.ed; if (!E) return true;
      S.ed = null;
      var v = keep ? parse(E.box.value, E.cell.cellIndex) : E.old;
      E.cell.removeChild(E.box); E.cell.classList.remove(k("cell--edit"));
      E.nodes.forEach(function (n) { E.cell.appendChild(n); });
      if (!keep || v === E.old) return true;
      apply([{ cell: E.cell, to: v }]);
      if (E.cell.getAttribute("aria-invalid")) { go(S.r, S.c); return false; }
      return true;
    }

    /* columns */
    function widths() { table.style.width = cols.reduce(function (a, x) { return a + parseFloat(x.style.width); }, 0) + "px"; freeze(+root.getAttribute("data-pinned") || 0); }
    function size(i, w) { if (cols[i]) { cols[i].style.width = Math.max(MIN, Math.min(640, Math.round(w))) + "px"; widths(); } }
    function fit(i) {
      var r = document.createRange(), w = 0, z = table.getBoundingClientRect().width / table.offsetWidth || 1;
      [ths[i].querySelector("." + k("label"))].concat(rows().map(function (x) { return x.cells[i]; })).forEach(function (x) { if (!x || !x.firstChild) return; r.selectNodeContents(x); w = Math.max(w, r.getBoundingClientRect().width / z); });
      size(i, Math.ceil(w) + (type(i) === "text" ? 26 : 42));
    }
    function freeze(n) {
      root.setAttribute("data-pinned", n);
      var sum = 0, offs = cols.map(function (x) { var a = sum; sum += parseFloat(x.style.width); return a; });
      each(table.rows, function (r) {
        if (r.cells.length !== ths.length) return;
        each(r.cells, function (x, i) {
          var p = r.parentNode === table.tHead ? "th" : "cell", on = i < n;
          x.classList.toggle(k(p + "--pin"), on); x.classList.toggle(k(p + "--edge"), i === n - 1);
          if (on && offs[i]) x.style.setProperty("--_at", offs[i] + "px"); else x.style.removeProperty("--_at");
        });
      });
      ths.forEach(function (h, i) { var b = h.querySelector("." + k("pin")); if (b) b.setAttribute("aria-pressed", String(i === n - 1)); });
    }
    function sort(i) {
      var now = ths[i].getAttribute("aria-sort"), dir = now === "ascending" ? -1 : 1, R = rows(), keep = at(S.r, S.c);
      ths.forEach(function (h) { h.removeAttribute("aria-sort"); });
      ths[i].setAttribute("aria-sort", dir > 0 ? "ascending" : "descending");
      R.map(function (r, n) { return { r: r, v: value(r.cells[i]), n: n }; }).sort(function (a, b) {
        if (a.v === b.v) return a.n - b.n;
        if (a.v === null || a.v === "") return 1; if (b.v === null || b.v === "") return -1;   /* blanks stay at the end */
        return dir * (typeof a.v === "string" || typeof b.v === "string" ? String(a.v).localeCompare(String(b.v), undefined, { numeric: true }) : a.v - b.v);
      }).forEach(function (x) { body.appendChild(x.r); });
      if (S.r > -1 && keep) S.r = S.ar = rows().indexOf(keep.parentNode);
    }
    S.freeze = freeze; S.value = value; S.set = function (cell, v) { apply([{ cell: cell, to: v }]); }; S.paint = sums; S.adopt = adopt;

    /* the grid's roles are the script's to give: without it, this is a table */
    table.setAttribute("role", "grid"); table.setAttribute("aria-multiselectable", "true"); scroll.removeAttribute("tabindex");
    function adopt(r) {
      each(r.cells, function (x, i) { x.tabIndex = -1; if (type(i) === "pick" && !locked(x)) x.classList.add(k("cell--pick")); if (locked(x)) x.setAttribute("aria-readonly", "true"); });
      each(r.querySelectorAll('[aria-invalid="true"]'), function (x) { x.__why = wrong(value(x), x.cellIndex) || text(status); });
    }
    ths.forEach(function (h, i) {
      h.tabIndex = -1; h.setAttribute("data-sortable", "");
      var pin = h.querySelector("." + k("pin")), grip = h.querySelector("." + k("grip"));
      h.addEventListener("click", function (e) {
        if (pin && pin.contains(e.target)) { freeze(pin.getAttribute("aria-pressed") === "true" ? 0 : i + 1); return; }
        if (grip && grip.contains(e.target) || h.__moved) { h.__moved = false; return; }
        shut(true); sort(i); go(-1, i);
      });
      if (!grip) return;
      grip.addEventListener("pointerdown", function (e) {
        if (e.button) return;
        e.preventDefault(); e.stopPropagation(); grip.setPointerCapture(e.pointerId); grip.classList.add(k("grip--on"));
        var x0 = e.clientX, w0 = h.offsetWidth, z = h.getBoundingClientRect().width / w0 || 1, d = rtl() ? -1 : 1;
        var move = function (ev) { h.__moved = true; size(i, w0 + d * (ev.clientX - x0) / z); };
        var up = function () { grip.removeEventListener("pointermove", move); grip.removeEventListener("pointerup", up); grip.removeEventListener("pointercancel", up); grip.classList.remove(k("grip--on")); setTimeout(function () { h.__moved = false; }, 0); };
        grip.addEventListener("pointermove", move); grip.addEventListener("pointerup", up); grip.addEventListener("pointercancel", up);
      });
      grip.addEventListener("dblclick", function (e) { e.stopPropagation(); fit(i); });
    });
    rows().forEach(adopt);
    var was = body.querySelector("." + k("cell--on"));
    if (was) { S.r = S.ar = rows().indexOf(was.parentNode); S.c = S.ac = was.cellIndex; was.tabIndex = 0; } else { var first = rows()[0] ? rows()[0].cells[0] : ths[0]; first.tabIndex = 0; if (!rows()[0]) S.r = S.ar = -1; }
    if (was && status && (was.getAttribute("aria-invalid") || root.querySelector('[aria-selected="true"]'))) rest = "";

    function cellOf(t) { var x = t && t.closest ? t.closest("." + k("cell")) : null; return x && root.contains(x) ? x : null; }
    var moved = function () { scroll.toggleAttribute("data-moved", Math.abs(scroll.scrollLeft) > 1); };
    scroll.addEventListener("scroll", moved, { passive: true }); moved();
    var drag = false;
    table.addEventListener("pointerdown", function (e) {
      var x = cellOf(e.target); if (!x || e.button || (S.ed && S.ed.cell === x)) return;
      shut(true);
      var r = rows().indexOf(x.parentNode), same = r === S.r && x.cellIndex === S.c && document.activeElement === x;
      if (e.pointerType === "mouse") { e.preventDefault(); drag = !e.shiftKey; go(r, x.cellIndex, { extend: e.shiftKey }); if (type(x.cellIndex) === "check" && e.target.closest("." + k("tick"))) { drag = false; open(); } }
      else x.__tap = same;   /* a finger may be about to scroll: wait for the click */
    });
    table.addEventListener("click", function (e) {
      var x = cellOf(e.target); if (!x || e.pointerType === "mouse" || x.__tap === undefined) return;
      var again = x.__tap; x.__tap = undefined;
      go(rows().indexOf(x.parentNode), x.cellIndex); if (again || type(x.cellIndex) === "check" && e.target.closest("." + k("tick"))) open();
    });
    table.addEventListener("pointermove", function (e) { var x = drag && e.buttons & 1 && cellOf(e.target); if (x) { var r = rows().indexOf(x.parentNode); if (r !== S.r || x.cellIndex !== S.c) go(r, x.cellIndex, { extend: true }); } });
    document.addEventListener("pointerup", function () { drag = false; });
    table.addEventListener("dblclick", function (e) { var x = cellOf(e.target); if (x && type(x.cellIndex) !== "check") open(); });
    table.addEventListener("focusin", function (e) {   /* arrived by Tab or by a screen reader's own cursor */
      var x = e.target; if (S.ed || (x !== at(S.r, S.c) && x.tagName !== "TD" && x.tagName !== "TH")) return;
      if (x === at(S.r, S.c)) { x.classList.add(S.r < 0 ? k("th--on") : k("cell--on")); return; }
      var h = ths.indexOf(x); if (h > -1) go(-1, h); else if (cellOf(x)) go(rows().indexOf(x.parentNode), x.cellIndex);
    });
    table.addEventListener("keydown", function (e) {
      if (S.ed || e.isComposing || e.altKey) return;
      var pin = e.target.closest("." + k("pin")); if (pin) return;
      var mod = e.ctrlKey || e.metaKey, d = rtl() ? -1 : 1, R = rows().length, r = S.r, i = S.c, key = e.key, x = at(r, i);
      if (r < 0) {   /* on a header */
        if (e.shiftKey && (key === "ArrowLeft" || key === "ArrowRight")) { e.preventDefault(); size(i, parseFloat(cols[i].style.width) + (key === "ArrowRight" ? d : -d) * 16); return; }
        if (!mod && (key === "Enter" || key === " ")) { e.preventDefault(); sort(i); return; }
        if (!mod && key.toLowerCase() === "p") { e.preventDefault(); freeze(+root.getAttribute("data-pinned") === i + 1 ? 0 : i + 1); return; }
      }
      if (mod && !e.shiftKey && key.toLowerCase() === "z") { e.preventDefault(); back(S.undo, S.redo, "undo"); return; }
      if (mod && (key.toLowerCase() === "y" || e.shiftKey && key.toLowerCase() === "z")) { e.preventDefault(); back(S.redo, S.undo, "redo"); return; }
      if (mod && key.toLowerCase() === "a" && R) { e.preventDefault(); go(0, 0); S.ar = R - 1; S.ac = ths.length - 1; paint(); return; }
      if (key === "ArrowDown") r = mod ? R - 1 : r + 1; else if (key === "ArrowUp") r = mod ? 0 : r - 1;
      else if (key === "ArrowRight") i = mod ? (d > 0 ? ths.length - 1 : 0) : i + d; else if (key === "ArrowLeft") i = mod ? (d > 0 ? 0 : ths.length - 1) : i - d;
      else if (key === "Home") { i = 0; if (mod) r = 0; } else if (key === "End") { i = ths.length - 1; if (mod) r = R - 1; }
      else if (key === "PageDown") r += 10; else if (key === "PageUp") r = Math.max(0, r - 10);
      else if (key === "Escape") { if (S.r !== S.ar || S.c !== S.ac) { e.preventDefault(); go(S.r, S.c); } return; }
      else if (S.r < 0) return;
      else if (key === "Enter" || key === "F2") { e.preventDefault(); open(); return; }
      else if (key === " " && type(i) === "check") { e.preventDefault(); open(); return; }
      else if (key === "Delete" || key === "Backspace") {
        e.preventDefault(); if (locked(x) && S.r === S.ar && S.c === S.ac) { say(word("readonly", "", name(i))); return; }
        var n = apply(picked().map(function (y) { var t = type(y.cellIndex); return { cell: y, to: t === "number" ? null : t === "check" ? false : "" }; }));
        if (n > 1 && !(status && status.classList.contains(k("status--bad")))) say(word("cleared", n)); return;
      }
      else if (key.length === 1 && !mod) { if (type(i) === "check") return; e.preventDefault(); open(key === " " ? "" : key); return; }
      else return;
      e.preventDefault(); go(r, i, { extend: e.shiftKey });
    });
    /* one tab-separated block, the way every spreadsheet speaks */
    function copy(e, cut) {
      if (S.ed || S.r < 0 || !table.contains(document.activeElement)) return;
      var b = box(), R = rows(), lines = [];
      for (var r = b[0]; r <= b[2]; r++) { var line = []; for (var i = b[1]; i <= b[3]; i++) { var v = value(R[r].cells[i]); line.push(v === null ? "" : v === true ? words.yes : v === false ? words.no : typeof v === "number" ? String(v).replace(".", dec) : v); } lines.push(line.join("\t")); }
      e.preventDefault(); e.clipboardData.setData("text/plain", lines.join("\n"));
      if (cut) apply(picked().map(function (y) { var t = type(y.cellIndex); return { cell: y, to: t === "number" ? null : t === "check" ? false : "" }; }));
      say(word("copied", (b[2] - b[0] + 1) * (b[3] - b[1] + 1)));
    }
    root.addEventListener("copy", function (e) { copy(e); }); root.addEventListener("cut", function (e) { copy(e, true); });
    root.addEventListener("paste", function (e) {
      if (S.ed || S.r < 0 || !table.contains(document.activeElement)) return;
      e.preventDefault();
      var lines = e.clipboardData.getData("text/plain").replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n").map(function (l) { return l.split("\t"); }), b = box(), list = [], R = rows();
      var one = lines.length === 1 && lines[0].length === 1, h = one ? b[2] - b[0] + 1 : lines.length, w = one ? b[3] - b[1] + 1 : Math.max.apply(null, lines.map(function (l) { return l.length; }));   /* one value fills the range */
      for (var r = 0; r < h; r++) for (var i = 0; i < w; i++) { var x = R[b[0] + r] && R[b[0] + r].cells[b[1] + i], v = one ? lines[0][0] : lines[r][i]; if (x && v !== undefined) list.push({ cell: x, to: parse(v, x.cellIndex) }); }
      var n = apply(list), bad = status && status.classList.contains(k("status--bad")), said = text(status);
      go(Math.min(R.length - 1, b[0] + h - 1), Math.min(ths.length - 1, b[1] + w - 1)); S.ar = b[0]; S.ac = b[1]; paint();
      if (bad) say(said, true); else say(word("pasted", n));
    });

    if (undoBtn) undoBtn.addEventListener("click", function () { back(S.undo, S.redo, "undo"); });
    var add = q("add");
    if (add) add.addEventListener("click", function () {
      var last = rows().pop(), tr;
      shut(true);
      if (last) { tr = last.cloneNode(true); each(tr.cells, function (x) { x.classList.remove(k("cell--on"), k("cell--show"), k("cell--saving"), k("cell--saved")); each(["aria-selected", "aria-invalid", "data-v", "data-minus"], function (a) { x.removeAttribute(a); }); }); }
      else {
        tr = document.createElement("tr"); tr.className = k("row"); body.textContent = "";
        ths.forEach(function (h, i) { var x = document.createElement(i ? "td" : "th"), t = type(i); if (!i) x.scope = "row"; x.className = k("cell") + (t === "text" ? "" : " " + k("cell--" + (t === "number" ? "num" : t))); if (h.hasAttribute("data-readonly")) x.setAttribute("data-readonly", ""); tr.appendChild(x); });
      }
      body.appendChild(tr);
      each(tr.cells, function (x) { if (x.hasAttribute("data-sum")) return; x.textContent = ""; if (type(x.cellIndex) === "check") put(x, false); x.removeAttribute("aria-invalid"); });
      adopt(tr); freeze(+root.getAttribute("data-pinned") || 0); sums();
      if (/\d/.test(rest) || !rest) rest = word("rows", rows().length) || rest;
      root.dispatchEvent(new CustomEvent("ug:row", { bubbles: true, detail: { row: tr } }));
      go(rows().length - 1, 0); open();
    });
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        if (m.type === "attributes" && m.target.matches(SEL)) wire(m.target);
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["data-busy"] });
  }
  function of(cell) { var root = cell.closest(SEL); wire(root); return root.__ugGrid; }
  window.UGDatagrid = {
    wire: wire, value: function (cell) { return of(cell).value(cell); }, set: function (cell, v) { of(cell).set(cell, v); },
    freeze: function (root, n) { wire(root); root.__ugGrid.freeze(n); }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
