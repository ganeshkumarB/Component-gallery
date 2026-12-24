/* UI Gallery · files.js · file managers for data-ug="files". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (fm-hairline__item → __item): __list (with
   data-sortby), holding either a __table (a __caption, header cells __col with an __order button each and a __label
   beside it, a __check--all label round the __all checkbox, and a __body of rows) or a __gridhead (the same __check--all
   and the __order buttons in a __sortby group) above a __tiles list. Every row or tile is an __item (data-kind="folder"
   or "file", data-modified as an ISO date, data-size as a number) with a __check label round its __box checkbox and an
   __entry holding the __name link and a __meta line (__kind, __by, __date, __weight). Then __selected (role="status",
   with data-count-one / -other and data-picked-one / -other, {n} for the number), __actions with __act submit buttons,
   __views with two __view buttons (data-view="list" and "grid"), __fail with __retry, and __status (role="status",
   with data-sorted, data-ascending and data-descending). Any part may be left out. The root can be any element.
   - Without this script the markup is a working page: links, checkboxes in a form, submit buttons. With it the parts
     shipped with the hidden attribute are shown (Select all, the sort buttons, the view switch) and the plain header
     labels are hidden.
   - Selection: ticking fires "ug:files-select" (detail { names, count }). Select all ticks or clears every row and is
     mixed (indeterminate) when only some are ticked. Shift + click ticks or clears the rows between two clicks. The
     __selected line says how many items there are, or how many are ticked; __actions is hidden while nothing is.
   - Actions: pressing an __act button never posts the form. It fires "ug:files-action" (detail { action, names }),
     action being the button's value. Do the work in your handler; nothing is deleted, moved or sent here.
   - Opening: a click or Enter on a __name link fires "ug:files-open" (cancelable; detail { name, kind, href }).
     Call preventDefault() on it to stop the link and open the item your own way.
   - Sorting: an __order button sorts the items in the page by its data-key (name, modified, size, owner), folders
     always first; pressing the sorted one turns the order round. The header gets aria-sort (in the grid the button
     gets aria-pressed), the __status line says data-sorted once and "ug:files-sort" fires (detail { key, direction }).
     Nothing is fetched: with pages of results, sort on your server and render again.
   - Views: a __view button rebuilds the same items as tiles or as table rows, moving the checkboxes and names so
     what is ticked stays ticked, sets data-view on the root, says the view's name and fires "ug:files-view"
     (detail { view }). Nothing is remembered between visits.
   - Try again fires "ug:files-retry".
   Ids are never guessed: parts are reached by class inside the root, so two file managers on a page don't meet. */
(function () {
  "use strict";
  var SEL = '[data-ug="files"]';
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var CELLS = { modified: "date", size: "weight", owner: "by" };   /* a column's key → the part of __meta that holds the same value */

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__status, ." + k + "__list, ." + k + "__top")) return k;
    }
    return "";
  }

  function wire(root) {
    if (root.__ugFiles) return;
    var c = blockOf(root);
    if (!c) return;
    var S = root.__ugFiles = { last: null, say: 0, set: 0 };
    var q = function (part, from) { return (from || root).querySelector("." + c + "__" + part); };
    var qa = function (part, from) { return Array.prototype.slice.call((from || root).querySelectorAll("." + c + "__" + part)); };
    var el = function (tag, part) { var n = document.createElement(tag); if (part) n.className = c + "__" + part; return n; };
    var fire = function (name, detail, cancelable) {
      return root.dispatchEvent(new CustomEvent("ug:files-" + name, { bubbles: true, cancelable: !!cancelable, detail: detail }));
    };
    var holder = root.closest("[lang]");
    var locale = (holder && holder.getAttribute("lang")) || undefined;
    var plurals = null;
    try { plurals = new Intl.PluralRules(locale); } catch (e) { plurals = null; }

    /* ---- the status line: cleared, then set, so the same sentence is said again */
    function say(text) {
      var status = q("status");
      if (!status || !text) return;
      clearTimeout(S.say);
      clearTimeout(S.set);
      S.say = setTimeout(function () {
        status.textContent = "";
        S.set = setTimeout(function () { status.textContent = text; }, 60);
      }, 0);
    }

    /* ---- items and what is ticked */
    var items = function () { var list = q("list"); return list ? qa("item", list) : []; };
    var boxes = function () { var list = q("list"); return list ? qa("box", list).filter(function (b) { return !b.disabled; }) : []; };
    var nameOf = function (item) { var n = q("name", item); return n ? n.textContent.trim() : ""; };
    var picked = function () {
      return boxes().filter(function (b) { return b.checked; }).map(function (b) { return nameOf(b.closest("." + c + "__item")); });
    };

    /* Select all, the count and the actions follow the checkboxes */
    function refresh() {
      var all = boxes(), n = all.filter(function (b) { return b.checked; }).length;
      var top = q("all"), line = q("selected"), acts = q("actions");
      if (top) {
        top.checked = all.length > 0 && n === all.length;
        top.indeterminate = n > 0 && n < all.length;
      }
      if (acts) acts.hidden = n === 0;
      if (line) {
        var count = n || all.length, kind = n ? "picked" : "count";
        var form = plurals ? plurals.select(count) : (count === 1 ? "one" : "other");
        var text = line.getAttribute("data-" + kind + "-" + form) || line.getAttribute("data-" + kind + "-other");
        if (text) {
          text = text.split("{n}").join(count);
          if (line.textContent !== text) line.textContent = text;
        }
      }
      return n;
    }
    function selected() {
      refresh();
      var names = picked();
      fire("select", { names: names, count: names.length });
    }

    /* ---- sorting: the items in the page, folders first, by the value each row carries */
    var orders = function () { return qa("order"); };
    function valueOf(item, key) {
      if (key === "name") return nameOf(item);
      var v = item.getAttribute("data-" + key);
      if (v !== null) return v;
      var part = q(CELLS[key] || key, item);
      return part ? part.textContent.trim() : "";
    }
    function compare(a, b) {
      var x = parseFloat(a), y = parseFloat(b);
      if (/^-?\d+(\.\d+)?$/.test(a) && /^-?\d+(\.\d+)?$/.test(b)) return x - y;
      return String(a).localeCompare(String(b), locale, { numeric: true, sensitivity: "base" });
    }
    function mark(key, dir) {
      orders().forEach(function (b) {
        var on = b.getAttribute("data-key") === key, th = b.closest("th");
        if (on) b.setAttribute("data-dir", dir); else b.removeAttribute("data-dir");
        if (th) { if (on) th.setAttribute("aria-sort", dir); else th.removeAttribute("aria-sort"); }
        else b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    function sort(button) {
      var key = button.getAttribute("data-key");
      var dir = button.getAttribute("data-dir") === "ascending" ? "descending" : "ascending";
      var rows = items();
      if (!key || !rows.length) return;
      var sign = dir === "ascending" ? 1 : -1;
      var keyed = rows.map(function (r, i) { return { r: r, i: i, folder: r.getAttribute("data-kind") === "folder" ? 0 : 1, v: valueOf(r, key), n: nameOf(r) }; });
      keyed.sort(function (a, z) {
        return (a.folder - z.folder) || sign * compare(a.v, z.v) || compare(a.n, z.n) || (a.i - z.i);
      });
      var parent = rows[0].parentNode;
      keyed.forEach(function (o) { parent.appendChild(o.r); });
      mark(key, dir);
      S.last = null;
      var status = q("status"), words = status && status.getAttribute("data-sorted");
      if (words) say(words.split("{column}").join(button.textContent.trim()).split("{direction}").join(status.getAttribute("data-" + dir) || dir));
      fire("sort", { key: key, direction: dir });
    }

    /* ---- views: the same items as tiles, or as table rows. Checkboxes and names are moved, not copied */
    var viewNow = function () { return q("tiles") ? "grid" : "list"; };
    function copyData(from, to) {
      each(from.attributes, function (a) { if (a.name !== "class") to.setAttribute(a.name, a.value); });
    }
    function toGrid(list) {
      var table = q("table", list), top = q("check--all", list), cap = q("caption", table);
      var head = el("div", "gridhead"), group = el("div", "sortby"), ul = el("ul", "tiles");
      if (top) head.appendChild(top);
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", list.getAttribute("data-sortby") || "Sort by");
      orders().forEach(function (b) {
        b.setAttribute("aria-pressed", b.hasAttribute("data-dir") ? "true" : "false");
        group.appendChild(b);
      });
      head.appendChild(group);
      ul.setAttribute("role", "list");
      if (cap) ul.setAttribute("aria-label", cap.textContent.trim());
      qa("item", table).forEach(function (tr) {
        var li = el("li", "item"), box = q("check", tr), entry = q("entry", tr);
        copyData(tr, li);
        if (box) li.appendChild(box);
        if (entry) li.appendChild(entry);
        ul.appendChild(li);
      });
      list.removeChild(table);
      list.appendChild(head);
      list.appendChild(ul);
    }
    function toList(list) {
      var ul = q("tiles", list), head = q("gridhead", list), top = q("check--all", list);
      var table = el("table", "table"), cap = el("caption", "caption"), thead = document.createElement("thead"), row = document.createElement("tr");
      var body = el("tbody", "body"), pick = el("td", "col");
      var keys = [];
      cap.textContent = ul.getAttribute("aria-label") || "";
      table.appendChild(cap);
      pick.className += " " + c + "__col--pick";
      if (top) pick.appendChild(top);
      row.appendChild(pick);
      orders().forEach(function (b) {
        var key = b.getAttribute("data-key"), th = el("th", "col");
        th.className += " " + c + "__col--" + key;
        th.setAttribute("scope", "col");
        if (b.hasAttribute("data-dir")) th.setAttribute("aria-sort", b.getAttribute("data-dir"));
        b.removeAttribute("aria-pressed");
        th.appendChild(b);
        row.appendChild(th);
        keys.push(key);
      });
      thead.appendChild(row);
      table.appendChild(thead);
      qa("item", ul).forEach(function (li) {
        var tr = el("tr", "item"), cell = el("td", "pick"), name = el("th", "cell"), box = q("check", li), entry = q("entry", li);
        copyData(li, tr);
        if (box) cell.appendChild(box);
        name.setAttribute("scope", "row");
        if (entry) name.appendChild(entry);
        tr.appendChild(cell);
        tr.appendChild(name);
        keys.forEach(function (key) {
          if (key === "name") return;
          var td = el("td", key), part = entry && q(CELLS[key] || key, entry);
          if (part && part.tagName === "TIME") {   /* a date stays a <time> with its datetime */
            var time = part.cloneNode(true);
            time.removeAttribute("class");
            td.appendChild(time);
          } else if (part) td.textContent = part.textContent;
          tr.appendChild(td);
        });
        body.appendChild(tr);
      });
      table.appendChild(body);
      if (head) list.removeChild(head);
      list.removeChild(ul);
      list.appendChild(table);
    }
    function setView(view, button) {
      var list = q("list");
      if (!list || view === viewNow() || (view !== "grid" && view !== "list") || !q(view === "grid" ? "table" : "tiles", list)) return;
      if (view === "grid") toGrid(list); else toList(list);
      root.setAttribute("data-view", view);
      qa("view").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-view") === view ? "true" : "false"); });
      S.last = null;
      say(button.getAttribute("aria-label") || button.textContent.trim());
      fire("view", { view: view });
    }

    /* ---- events */
    root.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target : null;
      if (!t) return;
      var box = t.closest("." + c + "__box");
      if (box && root.contains(box)) {   /* Shift + click: the rows between this box and the one clicked before follow it */
        var all = boxes(), a = all.indexOf(S.last), z = all.indexOf(box);
        if (e.shiftKey && a > -1 && z > -1 && a !== z) {
          for (var i = Math.min(a, z); i <= Math.max(a, z); i++) all[i].checked = box.checked;
        }
        S.last = box;
        return;
      }
      var b = t.closest("button, a");
      if (!b || !root.contains(b)) return;
      if (b.classList.contains(c + "__order")) sort(b);
      else if (b.classList.contains(c + "__view")) setView(b.getAttribute("data-view"), b);
      else if (b.classList.contains(c + "__act")) {
        e.preventDefault();   /* the form is not posted: the page's own code does the work */
        fire("action", { action: b.value || b.getAttribute("value") || "", names: picked() });
      } else if (b.classList.contains(c + "__name")) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* a new tab or window is the browser's business */
        var item = b.closest("." + c + "__item");
        var go = fire("open", { name: nameOf(item || root), kind: item && item.getAttribute("data-kind") === "folder" ? "folder" : "file", href: b.getAttribute("href") || "" }, true);
        if (!go) e.preventDefault();
      } else if (b.classList.contains(c + "__retry")) fire("retry", {});
    });
    root.addEventListener("change", function (e) {
      var t = e.target;
      if (!t.classList) return;
      if (t.classList.contains(c + "__all")) {
        boxes().forEach(function (b) { b.checked = t.checked; });
        selected();
      } else if (t.classList.contains(c + "__box")) selected();
    });

    /* ---- start: show what the script drives, hide what it replaces. Run again when the contents are drawn anew */
    S.start = function () {
      var views = q("views"), head = q("gridhead"), top = q("check--all");
      if (views && q("list")) views.hidden = false;
      if (head) head.hidden = false;
      if (top) top.hidden = false;
      orders().forEach(function (b) { b.hidden = false; });
      qa("label").forEach(function (l) { l.hidden = true; });
      refresh();
    };
    S.start();
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* file managers drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
          var inside = n.parentNode && n.parentNode.closest ? n.parentNode.closest(SEL) : null;   /* new contents in a root that is already wired */
          if (inside && inside.__ugFiles) inside.__ugFiles.start();
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGFiles = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
