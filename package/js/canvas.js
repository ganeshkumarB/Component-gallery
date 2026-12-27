/* Kalai Kit · canvas.js · move the steps of a node canvas and connect them. MIT, no dependencies.
   Mark the canvas with data-ug="canvas". Parts are found by their class suffix under the root's block class
   (canvas-hairline__node → __node): a list of __node elements, each with data-id, its place in --_x and --_y (pixels
   from the start edge and the top, on the element's own style) and a __title link; and one SVG, __edges, with a
   <g __wire data-from data-to> for each connection, holding the line (__edge) and its arrowhead (__tip).
   It works by event delegation on the document, so canvases drawn later need no setup and many can share a page.

   The markup works alone: every step is in its place, the lines are drawn and each step says its connections in
   words. This script adds the editing, and every drag has a way that is not a drag (WCAG 2.2, 2.5.7):
   - Select: a click or Enter on a title selects the step in place of following the link (a click with Ctrl, Cmd, Shift
     or the middle button still follows it). The selected title carries aria-current="true" and its lines are marked
     (__wire--on). Esc clears the selection.
   - Move: drag a step (mouse, touch or pen; the drag starts after 4px, so a click still selects). Or focus its title
     and press an arrow key: 8px, or 40px with Shift. Or press one of the four Move buttons the selected step shows:
     40px each. A step snaps to the grid (data-grid on the root, 8 by default) and stays on the surface.
   - Connect: drag from a step's port to another step; a dashed line follows the pointer. Or press the port (a real
     button, aria-pressed while connecting) and then press the step the line should reach; Esc, the port again or a
     press on the empty surface cancels. A step can't connect to itself or twice to the same step: the script says why
     and changes nothing.
   - Disconnect: the selected step shows one button for each connection that leaves it; pressing it removes that line.
   - Remove: the Remove button on the selected step, or Delete or Backspace on a focused title. Focus moves to the step
     before it in the list, or the next one.
   - After every change the lines are drawn again with the same sums the server used (a line leaves the end edge of a
     step, --_p below its top, and reaches the start edge of the other), and each step's connections are written again
     in words (__links).
   - Every change is said in the __live line (role="status"); moves are said once the keys or the pointer stop. The
     words come from the root, with {name}, {to}, {x}, {y} and {list} filled in, and fall back to English: data-left,
     data-up, data-down, data-right, data-remove, data-port, data-cut (button names), data-comes, data-goes, data-alone,
     data-sep (connections in words), data-moved, data-stuck, data-linking, data-linked, data-unlinked, data-self,
     data-dup, data-cancelled, data-removed (announcements).
   - A root with data-readonly can be read and a step selected; nothing moves, connects or is removed.
   - Events, all bubbling from the root: "ug:canvas-select" { node, name, selected }, "ug:canvas-move" { node, name, x,
     y, from: { x, y } } once a move is done, "ug:canvas-connect" { from, to, name, toName } before the line is made
     and "ug:canvas-remove" { node, name } before the step goes (cancel either with preventDefault() to ask first or to
     do it yourself), "ug:canvas-disconnect" { from, to, name, toName } and "ug:canvas-add" { trigger } from the empty
     canvas's start button. Nothing is stored and nothing is sent: save what the events tell you.

   UGCanvas.select(node), .deselect(node), .moveTo(node, x, y), .connect(from, to), .disconnect(from, to) and
   .remove(node) do the same from your own code. */
(function () {
  "use strict";
  var SEL = '[data-ug="canvas"]', NS = "http://www.w3.org/2000/svg";
  var GRID = 8, BIG = 5, TIP = 8, PORT = 22, SLOP = 4;
  var ICON = '<svg class="{c}__tico" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>';
  var PATHS = { left: '<path d="m15 6-6 6 6 6"/>', up: '<path d="m6 15 6-6 6 6"/>', down: '<path d="m6 9 6 6 6-6"/>', right: '<path d="m9 6 6 6-6 6"/>',
    remove: '<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>', cut: '<path d="m6 6 12 12M18 6 6 18"/>' };
  var MOVES = { left: [-1, 0], up: [0, -1], down: [0, 1], right: [1, 0] };
  var KEYS = { ArrowLeft: MOVES.left, ArrowUp: MOVES.up, ArrowDown: MOVES.down, ArrowRight: MOVES.right };
  var WORDS = { left: "Move {name} left", up: "Move {name} up", down: "Move {name} down", right: "Move {name} right", remove: "Remove {name}",
    port: "Connect {name} to another step", cut: "Remove connection to {to}", comes: "Comes from {list}.", goes: "Goes to {list}.", alone: "Not connected.", sep: ", ",
    moved: "{name} moved to {x}, {y}", stuck: "{name} cannot move further", linking: "Connecting from {name}. Choose a step, or press Escape to cancel.",
    linked: "{name} connected to {to}", unlinked: "Connection from {name} to {to} removed", self: "A step cannot connect to itself",
    dup: "{name} is already connected to {to}", cancelled: "Connecting cancelled", removed: "{name} removed" };
  var drag = null, skip = false;   /* the one pointer that is down, and the click that follows a drag */

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__scroll")) return k;
    }
    return "";
  }
  function ctx(el) {
    var root = el && el.closest ? el.closest(SEL) : null, c = root ? blockOf(root) : "";
    return c ? { root: root, c: c } : null;
  }
  function has(el, c, part) { return !!el && el.classList.contains(c + "__" + part); }
  function part(X, name) { return X.root.querySelector("." + X.c + "__" + name); }
  function all(X, name, scope) { return Array.prototype.slice.call((scope || X.root).querySelectorAll("." + X.c + "__" + name)); }
  function editable(X) { return !X.root.hasAttribute("data-readonly"); }
  function titleOf(node, c) { return node ? node.querySelector("." + c + "__title") : null; }
  function nameOf(node, c) { var t = titleOf(node, c); return t ? t.textContent.trim() : ""; }
  function idOf(node) { return node.getAttribute("data-id") || ""; }
  function byId(X) { var o = {}; all(X, "node").forEach(function (n) { o[idOf(n)] = n; }); return o; }
  function words(root, key, fill) {
    var s = root.getAttribute("data-" + key) || WORDS[key];
    for (var k in fill || {}) s = s.split("{" + k + "}").join(fill[k]);
    return s;
  }
  /* wait: moves are said once they stop, so a held key is one sentence */
  function say(X, text, wait) {
    var live = part(X, "live");
    if (!live) {   /* a canvas without the line gets one */
      live = document.createElement("p");
      live.className = X.c + "__live";
      live.setAttribute("role", "status");
      X.root.appendChild(live);
    }
    clearTimeout(live._ugT);
    live.textContent = "";
    live._ugT = setTimeout(function () { live.textContent = text; }, wait || 30);   /* the same words twice in a row are still said */
  }
  function fire(X, name, detail, cancelable) {
    return X.root.dispatchEvent(new CustomEvent(name, { bubbles: true, cancelable: !!cancelable, detail: detail }));
  }

  /* ---- geometry: the same sums as render() in the model */
  function pos(node) {
    return { x: parseInt(node.style.getPropertyValue("--_x"), 10) || 0, y: parseInt(node.style.getPropertyValue("--_y"), 10) || 0 };
  }
  function place(node, x, y) { node.style.setProperty("--_x", x); node.style.setProperty("--_y", y); }
  function widthOf(node) { return node.offsetWidth || Math.round(parseFloat(getComputedStyle(node).width)) || 168; }
  function portY(X) { var v = parseFloat(getComputedStyle(X.root).getPropertyValue("--_p")); return isNaN(v) ? PORT : v; }
  function gridOf(X) { var g = parseInt(X.root.getAttribute("data-grid"), 10); return g > 0 ? g : GRID; }
  function rtl(X) { return getComputedStyle(X.root).direction === "rtl"; }
  /* a cubic that leaves its start and reaches its end level, so the arrowhead always points along the row */
  function curve(sx, sy, ex, ey) {
    var d = Math.floor(Math.abs(ex - sx) / 2);
    d = ex >= sx ? Math.max(24, d) : Math.min(120, Math.max(56, d));   /* a line that goes back swings out and around */
    return "M" + sx + " " + sy + "C" + (sx + d) + " " + sy + " " + (ex - d) + " " + ey + " " + ex + " " + ey;
  }
  /* the pointer in the surface's own pixels: x counts from the start edge, which is the right one in right-to-left */
  function point(X, e) {
    var r = part(X, "edges").getBoundingClientRect();
    return { x: Math.round(rtl(X) ? r.right - e.clientX : e.clientX - r.left), y: Math.round(e.clientY - r.top) };
  }
  function wires(X) { return all(X, "wire"); }
  function wireOf(X, a, b) {
    return wires(X).filter(function (g) { return g.getAttribute("data-from") === a && g.getAttribute("data-to") === b; })[0] || null;
  }
  function labelOf(X, a, b) {
    return all(X, "label").filter(function (l) { return l.getAttribute("data-from") === a && l.getAttribute("data-to") === b; })[0] || null;
  }
  /* every line again, from where the steps are now; a line or a label whose step is gone goes too */
  function draw(X) {
    var c = X.c, map = byId(X), p = portY(X);
    wires(X).forEach(function (g) {
      var f = g.getAttribute("data-from"), t = g.getAttribute("data-to"), a = map[f], b = map[t], lab = labelOf(X, f, t);
      if (!a || !b) {
        g.remove();
        if (lab) lab.remove();
        return;
      }
      var A = pos(a), B = pos(b), sx = A.x + widthOf(a), sy = A.y + p, ex = B.x, ey = B.y + p;
      var edge = g.querySelector("." + c + "__edge"), tip = g.querySelector("." + c + "__tip");
      if (edge) edge.setAttribute("d", curve(sx, sy, ex - TIP, ey));
      if (tip) tip.setAttribute("d", "M" + ex + " " + ey + "l-" + TIP + " -4v8z");
      if (lab) place(lab, Math.floor((sx + ex - TIP) / 2), Math.floor((sy + ey) / 2));
    });
  }
  /* each step's connections in words, written again from the lines there are */
  function relink(X) {
    var c = X.c, map = byId(X), sep = words(X.root, "sep");
    all(X, "node").forEach(function (n) {
      var id = idOf(n), ins = [], outs = [], parts = [];
      wires(X).forEach(function (g) {
        var f = g.getAttribute("data-from"), t = g.getAttribute("data-to"), lab = labelOf(X, f, t);
        if (t === id && map[f]) ins.push(nameOf(map[f], c));
        if (f === id && map[t]) outs.push(nameOf(map[t], c) + (lab && lab.textContent.trim() ? " (" + lab.textContent.trim() + ")" : ""));
      });
      if (ins.length) parts.push(words(X.root, "comes", { list: ins.join(sep) }));
      if (outs.length) parts.push(words(X.root, "goes", { list: outs.join(sep) }));
      var line = n.querySelector("." + c + "__links");
      if (!line) {
        line = document.createElement("span");
        line.className = c + "__links";
        n.insertBefore(line, n.querySelector("." + c + "__port"));
      }
      line.textContent = parts.join(" ") || words(X.root, "alone");
    });
  }

  /* ---- selection, and the selected step's buttons */
  function current(X) {
    var t = X.root.querySelector("." + X.c + '__title[aria-current="true"]');
    return t ? t.closest("." + X.c + "__node") : null;
  }
  /* the lines of the selected step are marked, so they can be told from the ones they cross */
  function mark(X) {
    var cur = current(X), id = cur ? idOf(cur) : null;
    wires(X).forEach(function (g) {
      g.classList.toggle(X.c + "__wire--on", id !== null && (g.getAttribute("data-from") === id || g.getAttribute("data-to") === id));
    });
  }
  function button(c, cls, attr, value, label, icon) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = cls;
    b.setAttribute(attr, value);
    b.setAttribute("aria-label", label);
    b.innerHTML = ICON.replace("{c}", c).replace("{d}", PATHS[icon]);
    return b;
  }
  /* one button for each connection that leaves the step; focus stays in the row when one of them goes */
  function cuts(X, node) {
    var c = X.c, box = node.querySelector("." + c + "__tools");
    if (!box) return;
    var old = box.querySelector("." + c + "__cuts"), map = byId(X), id = idOf(node);
    var k = old ? Array.prototype.indexOf.call(old.children, document.activeElement) : -1;
    var row = document.createElement("span");
    row.className = c + "__cuts";
    wires(X).forEach(function (g) {
      var to = map[g.getAttribute("data-to")];
      if (g.getAttribute("data-from") !== id || !to) return;
      var b = button(c, c + "__cut", "data-to", idOf(to), words(X.root, "cut", { to: nameOf(to, c) }), "cut"), s = document.createElement("span");
      s.textContent = nameOf(to, c);
      b.appendChild(s);
      row.appendChild(b);
    });
    if (old) old.remove();
    if (row.children.length) box.appendChild(row);
    if (k > -1) (row.children[k] || row.children[k - 1] || titleOf(node, c)).focus();
  }
  function tools(X, node) {
    var c = X.c;
    if (!editable(X) || node.querySelector("." + c + "__tools")) return;
    var box = document.createElement("span"), row = document.createElement("span"), name = nameOf(node, c);
    box.className = c + "__tools";
    row.className = c + "__moves";
    Object.keys(MOVES).forEach(function (act) { row.appendChild(button(c, c + "__tool", "data-act", act, words(X.root, act, { name: name }), act)); });
    row.appendChild(button(c, c + "__tool " + c + "__tool--remove", "data-act", "remove", words(X.root, "remove", { name: name }), "remove"));
    box.appendChild(row);
    node.appendChild(box);
    cuts(X, node);
  }
  function clear(X, node) {
    var title = titleOf(node, X.c), box = node.querySelector("." + X.c + "__tools");
    if (title) title.removeAttribute("aria-current");
    if (box) {
      if (title && box.contains(document.activeElement)) title.focus();
      box.remove();
    }
    mark(X);
  }
  function select(node, quiet) {
    var X = ctx(node);
    if (!X) return;
    var was = current(X), title = titleOf(node, X.c);
    if (!title) return;
    if (was && was !== node) clear(X, was);
    title.setAttribute("aria-current", "true");
    tools(X, node);
    mark(X);
    if (!quiet && was !== node) fire(X, "ug:canvas-select", { node: node, name: nameOf(node, X.c), selected: true });
  }
  function deselect(node) {
    var X = ctx(node);
    if (!X || current(X) !== node) return;
    clear(X, node);
    fire(X, "ug:canvas-select", { node: node, name: nameOf(node, X.c), selected: false });
  }

  /* ---- moving. A step snaps to the grid and stays on the surface; one that was placed past the edge is not pulled back */
  function fit(X, node, x, y, from) {
    var g = gridOf(X), r = part(X, "edges").getBoundingClientRect();
    var mx = Math.max(Math.floor((r.width - widthOf(node)) / g) * g, from.x, 0), my = Math.max(Math.floor((r.height - node.offsetHeight) / g) * g, from.y, 0);
    return { x: Math.min(Math.max(Math.round(x / g) * g, 0), mx), y: Math.min(Math.max(Math.round(y / g) * g, 0), my) };
  }
  function moved(X, node, from) {
    var at = pos(node), name = nameOf(node, X.c);
    fire(X, "ug:canvas-move", { node: node, name: name, x: at.x, y: at.y, from: from });
    say(X, words(X.root, "moved", { name: name, x: at.x, y: at.y }), 400);
  }
  function moveTo(node, x, y, quiet) {
    var X = ctx(node);
    if (!X || !editable(X) || !part(X, "edges")) return false;
    var from = pos(node), to = fit(X, node, x, y, from);
    if (to.x === from.x && to.y === from.y) return false;
    place(node, to.x, to.y);
    draw(X);
    if (!quiet) moved(X, node, from);
    return true;
  }
  /* dx and dy are the way the arrow points on screen; right to left, x counts the other way */
  function step(node, dx, dy, n) {
    var X = ctx(node);
    if (!X || !editable(X)) return;
    var at = pos(node), g = gridOf(X) * n;
    if (!moveTo(node, at.x + (rtl(X) ? -dx : dx) * g, at.y + dy * g)) say(X, words(X.root, "stuck", { name: nameOf(node, X.c) }));
    else if (node.scrollIntoView) node.scrollIntoView({ block: "nearest", inline: "nearest" });
  }

  /* ---- connecting. What is going on is kept in the markup: --linking on the root, --from on the step the line leaves */
  function source(X) { return part(X, "node--from"); }
  function over(X, node) {
    all(X, "node").forEach(function (n) { n.classList.toggle(X.c + "__node--over", n === node && n !== source(X)); });
  }
  function band(X, node, p) {
    var c = X.c, svg = part(X, "edges"), line = part(X, "band"), at = pos(node);
    if (!line) {
      line = document.createElementNS(NS, "path");
      line.setAttribute("class", c + "__band");
      svg.appendChild(line);
    }
    line.setAttribute("d", curve(at.x + widthOf(node), at.y + portY(X), p.x, p.y));
  }
  function end(X) {
    var c = X.c, src = source(X), line = part(X, "band"), port = src && src.querySelector("." + c + "__port");
    if (port) port.setAttribute("aria-pressed", "false");
    all(X, "node").forEach(function (n) { n.classList.remove(c + "__node--from", c + "__node--bad", c + "__node--over"); });
    if (line) line.remove();
    X.root.classList.remove(c + "--linking");
    return port;
  }
  function begin(node) {
    var X = ctx(node);
    if (!X || !editable(X)) return;
    var c = X.c, map = byId(X), id = idOf(node), port = node.querySelector("." + c + "__port");
    end(X);
    X.root.classList.add(c + "--linking");
    node.classList.add(c + "__node--from");
    if (port) port.setAttribute("aria-pressed", "true");
    wires(X).forEach(function (g) {   /* the steps this one already reaches can't take a second line */
      var to = map[g.getAttribute("data-to")];
      if (g.getAttribute("data-from") === id && to) to.classList.add(c + "__node--bad");
    });
    say(X, words(X.root, "linking", { name: nameOf(node, c) }));
  }
  function cancel(X, focus) {
    if (!source(X)) return;
    var port = end(X);
    say(X, words(X.root, "cancelled"));
    if (focus && port && X.root.contains(document.activeElement)) port.focus();
  }
  function connect(from, to) {
    var X = ctx(from);
    if (!X || !editable(X) || !to || !X.root.contains(to) || !part(X, "edges")) return false;
    var c = X.c, a = idOf(from), b = idOf(to), fill = { name: nameOf(from, c), to: nameOf(to, c) };
    if (from === to) { say(X, words(X.root, "self", fill)); return false; }
    if (wireOf(X, a, b)) { say(X, words(X.root, "dup", fill)); return false; }
    if (!fire(X, "ug:canvas-connect", { from: from, to: to, name: fill.name, toName: fill.to }, true)) return false;
    var g = document.createElementNS(NS, "g"), svg = part(X, "edges");
    g.setAttribute("class", c + "__wire");
    g.setAttribute("data-from", a);
    g.setAttribute("data-to", b);
    ["edge", "tip"].forEach(function (k) {
      var p = document.createElementNS(NS, "path");
      p.setAttribute("class", c + "__" + k);
      g.appendChild(p);
    });
    svg.insertBefore(g, part(X, "band"));
    draw(X);
    relink(X);
    cuts(X, from);
    mark(X);
    say(X, words(X.root, "linked", fill));
    return true;
  }
  function disconnect(from, to) {
    var X = ctx(from);
    if (!X || !editable(X) || !to) return false;
    var c = X.c, g = wireOf(X, idOf(from), idOf(to)), lab = labelOf(X, idOf(from), idOf(to)), fill = { name: nameOf(from, c), to: nameOf(to, c) };
    if (!g) return false;
    g.remove();
    if (lab) lab.remove();
    relink(X);
    cuts(X, from);
    say(X, words(X.root, "unlinked", fill));
    fire(X, "ug:canvas-disconnect", { from: from, to: to, name: fill.name, toName: fill.to });
    return true;
  }
  function remove(node) {
    var X = ctx(node);
    if (!X || !editable(X)) return false;
    var c = X.c, name = nameOf(node, c);
    if (!fire(X, "ug:canvas-remove", { node: node, name: name }, true)) return false;
    var held = node.contains(document.activeElement), to = node.previousElementSibling || node.nextElementSibling;
    if (source(X)) end(X);
    node.remove();
    draw(X);   /* its lines go with it */
    relink(X);
    var cur = current(X);
    if (cur) cuts(X, cur);
    mark(X);
    if (held) (titleOf(to, c) || part(X, "scroll")).focus();
    say(X, words(X.root, "removed", { name: name }));
    return true;
  }

  /* ---- the pointer: one set of Pointer Events for mouse, touch and pen */
  function nodeAt(X, e) {
    var el = document.elementFromPoint(e.clientX, e.clientY), n = el && el.closest ? el.closest("." + X.c + "__node") : null;
    return n && X.root.contains(n) ? n : null;
  }
  /* near an edge of the frame the surface scrolls along, so a step can be taken further than what is in view */
  function nudge(X, e) {
    var s = part(X, "scroll"), r = s.getBoundingClientRect(), m = 28;
    var dx = e.clientX < r.left + m ? -12 : e.clientX > r.right - m ? 12 : 0, dy = e.clientY < r.top + m ? -12 : e.clientY > r.bottom - m ? 12 : 0;
    if (dx || dy) s.scrollBy(dx, dy);
  }
  function stop(d, undo) {
    var X = d.X, c = X.c;
    if (d.port) return;
    d.node.classList.remove(c + "__node--drag");
    if (undo) {
      place(d.node, d.start.x, d.start.y);
      draw(X);
    }
  }
  document.addEventListener("pointerdown", function (e) {
    if (drag || e.button || e.isPrimary === false) return;
    var t = e.target, X = t && t.closest ? ctx(t) : null;
    if (!X || !editable(X) || !part(X, "edges")) return;
    var c = X.c, node = t.closest("." + c + "__node"), port = t.closest("." + c + "__port");
    if (!node || (!port && (t.closest("button") || source(X)))) return;   /* a button is pressed, not dragged; while connecting, a press on a step chooses it */
    var p = point(X, e), at = pos(node);
    drag = { X: X, node: node, port: port, id: e.pointerId, x0: e.clientX, y0: e.clientY, dx: p.x - at.x, dy: p.y - at.y, start: at, live: false };
  });
  document.addEventListener("pointermove", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var X = drag.X, c = X.c;
    if (!drag.live) {
      if (Math.abs(e.clientX - drag.x0) < SLOP && Math.abs(e.clientY - drag.y0) < SLOP) return;
      drag.live = true;
      try { (drag.port || drag.node).setPointerCapture(drag.id); } catch (err) { /* the pointer is already gone */ }
      if (drag.port) { if (source(X) !== drag.node) begin(drag.node); } else drag.node.classList.add(c + "__node--drag");
    }
    e.preventDefault();
    nudge(X, e);
    var p = point(X, e);
    if (drag.port) {
      band(X, drag.node, p);
      over(X, nodeAt(X, e));
    } else {
      var to = fit(X, drag.node, p.x - drag.dx, p.y - drag.dy, drag.start);
      place(drag.node, to.x, to.y);
      draw(X);
    }
  });
  document.addEventListener("pointerup", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var d = drag, X = d.X;
    drag = null;
    if (!d.live) return;   /* a press without a drag: the click that follows does the work */
    skip = true;
    setTimeout(function () { skip = false; }, 60);
    if (d.port) {
      var to = nodeAt(X, e);
      if (to) { connect(d.node, to); end(X); } else cancel(X);
    } else {
      stop(d);
      var at = pos(d.node);
      if (at.x !== d.start.x || at.y !== d.start.y) moved(X, d.node, d.start);
    }
  });
  document.addEventListener("pointercancel", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var d = drag;
    drag = null;
    if (!d.live) return;
    if (d.port) end(d.X); else stop(d, true);
  });
  /* a title is a link, and a browser drags links: on a canvas that can be edited, the step is what moves */
  document.addEventListener("dragstart", function (e) {
    var t = e.target, X = t && t.closest ? ctx(t) : null;
    if (X && editable(X) && t.closest("." + X.c + "__node")) e.preventDefault();
  });

  document.addEventListener("click", function (e) {
    var t0 = e.target, X = t0 && t0.closest ? ctx(t0) : null;
    if (!X) return;
    var c = X.c, t = t0.closest("a, button"), node = t0.closest("." + c + "__node"), src = source(X);
    if (t && !X.root.contains(t)) t = null;
    if (skip) {   /* the click at the end of a drag is not a choice */
      skip = false;
      if (has(t, c, "title")) e.preventDefault();
      return;
    }
    if (has(t, c, "title") && (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button)) return;
    if (src) {
      if (has(t, c, "title")) e.preventDefault();
      if (!node) cancel(X);
      else if (node === src && has(t, c, "port")) cancel(X, true);
      else if (connect(src, node)) end(X);   /* one that can't be made is said, and the choice stays open */
      return;
    }
    if (has(t, c, "title")) {
      e.preventDefault();
      select(node);
    } else if (has(t, c, "port")) {
      begin(node);
    } else if (has(t, c, "tool")) {
      var act = t.getAttribute("data-act");
      if (act === "remove") remove(node);
      else if (MOVES[act]) step(node, MOVES[act][0], MOVES[act][1], BIG);
    } else if (has(t, c, "cut")) {
      disconnect(node, byId(X)[t.getAttribute("data-to")]);
    } else if (has(t, c, "start")) {
      fire(X, "ug:canvas-add", { trigger: t });
    }
  });
  document.addEventListener("keydown", function (e) {
    var t = e.target, X = t && t.closest ? ctx(t) : null;
    if (!X) return;
    var c = X.c, node = t.closest("." + c + "__node");
    if (e.key === "Escape") {
      if (source(X)) cancel(X, true);
      else if (node && current(X) === node) deselect(node);
      return;
    }
    if (!node || !has(t, c, "title") || !editable(X) || e.ctrlKey || e.metaKey || e.altKey) return;
    if (KEYS[e.key]) {
      e.preventDefault();
      step(node, KEYS[e.key][0], KEYS[e.key][1], e.shiftKey ? BIG : 1);
    } else if (e.key === "Delete" || e.key === "Backspace") {
      e.preventDefault();
      remove(node);
    }
  });

  /* a canvas rendered with a selected step (aria-current in the markup) gets its buttons; lines written without a
     path (<g __wire data-from data-to><path __edge/><path __tip/></g>) are drawn */
  function setup(root) {
    var c = blockOf(root);
    if (!c) return;
    var X = { root: root, c: c }, cur = current(X), svg = part(X, "edges");
    if (cur) select(cur, true);
    if (svg && svg.querySelector("path:not([d])")) draw(X);
  }
  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), setup); }
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) setup(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGCanvas = { select: select, deselect: deselect, moveTo: moveTo, connect: connect, disconnect: disconnect, remove: remove };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
