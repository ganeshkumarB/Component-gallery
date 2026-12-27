/* Kalai Kit · flow.js · select, move and remove the steps of a workflow. MIT, no dependencies.
   Mark the workflow with data-ug="flow". Parts are found by their class suffix under the root's block class
   (flow-hairline__item → __item): a list of __item elements, each holding a __step with a __title link.
   It works by event delegation on the document, so flows drawn later need no setup and many can share a page.

   The markup works alone: the whole flow is there to read and every step title is a link to that step's page.
   - A click or Enter on a title selects the step in place of following the link (a click with Ctrl, Cmd, Shift or the
     middle button still follows it). The selected title carries aria-current="true": it is a link, so aria-pressed
     would not be valid, and one step at a time is the current one. Esc on it clears the selection.
   - The selected step gets Move up, Move down and Remove, real buttons added after its title. A move that can't
     happen keeps its button focusable with aria-disabled="true". Buttons already in the markup are taken as they are.
   - Alt+↑ and Alt+↓ on a focused title move that step one place within its own list, selected or not.
   - The first step of the flow (data-fixed="start", the trigger) never moves and has no buttons. An End step
     (data-fixed="end") stays last: it can be removed, not moved, and nothing moves past it.
   - Remove takes the step out, with its branches if it is a condition, and moves focus to the step before it, or to
     the condition that holds the branch, or to the next step.
   - Every change is said in the __live line (role="status"). The words come from the root, with {name}, {pos} and {n}
     filled in: data-up, data-down, data-remove, data-join (button names), data-moved, data-stuck, data-removed (announcements).
   - Removing an End step lets its branch join the flow again, so the condition above gets its "after the branches"
     add button (data-join) when the flow shows add buttons.
   - Events, all bubbling from the root: "ug:flow-select" { step, name, selected }, "ug:flow-move" { step, name, from,
     to, of, list, undo() }, "ug:flow-remove" { step, name } before the step goes (cancel it with preventDefault() to
     ask first or to remove it yourself) and "ug:flow-add" { trigger, after, branch } from an add button (after: the step
     it follows; branch: the branch it starts) or the empty flow's start button: open your step picker from there. Nothing is stored and nothing is sent.

   There is no pointer dragging: a drag needs a pointer and a steady hand, and the buttons and keys do the same job for
   everyone. UGFlow.select(item), UGFlow.move(item, -1 | 1) and UGFlow.remove(item) do the same from your own code. */
(function () {
  "use strict";
  var SEL = '[data-ug="flow"]';
  var ICON = '<svg class="{c}__tico" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>';
  var PATHS = { up: '<path d="m6 15 6-6 6 6"/>', down: '<path d="m6 9 6 6 6-6"/>', remove: '<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>' };
  var WORDS = { up: "Move {name} up", down: "Move {name} down", remove: "Remove {name}", moved: "{name} moved to step {pos} of {n}", stuck: "{name} cannot move further", removed: "{name} removed", join: "Add a step after the branches of {name}" };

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
  function kids(list, c) { return Array.prototype.filter.call(list.children, function (x) { return has(x, c, "item"); }); }
  function titleOf(item, c) {
    var step = Array.prototype.filter.call(item.children, function (x) { return has(x, c, "step"); })[0];
    return step ? step.querySelector("." + c + "__title") : null;
  }
  function nameOf(item, c) { var t = titleOf(item, c); return t ? t.textContent.trim() : ""; }
  function words(root, key, name, pos, n) {
    return (root.getAttribute("data-" + key) || WORDS[key]).split("{name}").join(name).split("{pos}").join(pos).split("{n}").join(n);
  }
  function say(X, text) {
    var live = X.root.querySelector("." + X.c + "__live");
    if (!live) {   /* a flow without the line gets one */
      live = document.createElement("p");
      live.className = X.c + "__live";
      live.setAttribute("role", "status");
      X.root.appendChild(live);
    }
    live.textContent = "";
    setTimeout(function () { live.textContent = text; }, 30);   /* the same words twice in a row are still said */
  }
  function fire(X, name, detail, cancelable) {
    return X.root.dispatchEvent(new CustomEvent(name, { bubbles: true, cancelable: !!cancelable, detail: detail }));
  }

  /* can this step go one place up (-1) or down (1)? The trigger and an End stay where they are */
  function swap(item, dir) {
    if (item.hasAttribute("data-fixed")) return null;
    var other = dir < 0 ? item.previousElementSibling : item.nextElementSibling;
    return other && !other.hasAttribute("data-fixed") ? other : null;
  }

  /* the selected step's buttons: made once, then kept in step with where the step is */
  function tools(X, item) {
    var c = X.c, title = titleOf(item, c);
    if (!title || item.getAttribute("data-fixed") === "start") return;
    var step = title.parentNode, box = step.querySelector("." + c + "__tools"), name = nameOf(item, c);
    if (!box) {
      box = document.createElement("span");
      box.className = c + "__tools";
      (item.hasAttribute("data-fixed") ? ["remove"] : ["up", "down", "remove"]).forEach(function (act) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = c + "__tool" + (act === "remove" ? " " + c + "__tool--remove" : "");
        b.setAttribute("data-act", act);
        b.setAttribute("aria-label", words(X.root, act, name, "", ""));
        b.innerHTML = ICON.replace("{c}", c).replace("{d}", PATHS[act]);
        box.appendChild(b);
      });
      step.appendChild(box);
    }
    Array.prototype.forEach.call(box.querySelectorAll("[data-act]"), function (b) {
      var act = b.getAttribute("data-act");
      if (act === "remove") return;
      if (swap(item, act === "up" ? -1 : 1)) b.removeAttribute("aria-disabled"); else b.setAttribute("aria-disabled", "true");
    });
  }

  function current(X) {
    var t = X.root.querySelector("." + X.c + '__title[aria-current="true"]');
    return t ? t.closest("." + X.c + "__item") : null;
  }
  function clear(X, item) {
    var title = titleOf(item, X.c), box = title && title.parentNode.querySelector("." + X.c + "__tools");
    if (title) title.removeAttribute("aria-current");
    if (box) {
      if (box.contains(document.activeElement)) title.focus();
      box.remove();
    }
  }
  function select(item, quiet) {
    var X = ctx(item);
    if (!X) return;
    var was = current(X), title = titleOf(item, X.c);
    if (!title) return;
    if (was && was !== item) clear(X, was);
    title.setAttribute("aria-current", "true");
    tools(X, item);
    if (!quiet && was !== item) fire(X, "ug:flow-select", { step: item, name: nameOf(item, X.c), selected: true });
  }
  function deselect(item) {
    var X = ctx(item);
    if (!X || current(X) !== item) return;
    clear(X, item);
    fire(X, "ug:flow-select", { step: item, name: nameOf(item, X.c), selected: false });
  }

  /* one place up or down within its own list. keep: the element that had focus, which a moved node loses */
  function move(item, dir, keep, quiet) {
    var X = ctx(item);
    if (!X) return false;
    var c = X.c, list = item.parentNode, name = nameOf(item, c), other = swap(item, dir);
    if (!other) {
      if (!quiet) say(X, words(X.root, "stuck", name, "", ""));
      return false;
    }
    var from = kids(list, c).indexOf(item) + 1;
    list.insertBefore(item, dir < 0 ? other : other.nextSibling);
    var all = kids(list, c), to = all.indexOf(item) + 1;
    all.forEach(function (x) { if (titleOf(x, c) && titleOf(x, c).getAttribute("aria-current") === "true") tools(X, x); });
    if (keep && document.activeElement !== keep) keep.focus();
    if (!quiet) {
      say(X, words(X.root, "moved", name, to, all.length));
      fire(X, "ug:flow-move", { step: item, name: name, from: from, to: to, of: all.length, list: list, undo: function () { move(item, -dir, null, true); } });
    }
    return true;
  }

  /* a list that does not join the flow again: its last step is an End, or a condition whose branches all end */
  function ends(list, c) {
    var all = list ? kids(list, c) : [], last = all[all.length - 1];
    if (!last) return false;
    if (last.getAttribute("data-fixed") === "end") return true;
    var group = Array.prototype.filter.call(last.children, function (x) { return has(x, c, "branches"); })[0];
    return !!group && Array.prototype.every.call(group.children, function (b) { return ends(b.querySelector(":scope > ." + c + "__steps"), c); });
  }
  /* after a remove, the brackets of every group of branches around it are drawn again: which branches still join */
  function shape(group, c) {
    var br = Array.prototype.slice.call(group.children), n = br.length, J = [];
    br.forEach(function (b, i) { if (!ends(b.querySelector(":scope > ." + c + "__steps"), c)) J.push(i); });
    var a = J.length ? J[0] : 0, z = J.length ? J[J.length - 1] : n - 1;
    group.classList.toggle(c + "__branches--end", !J.length);
    group.classList.toggle(c + "__branches--cs", 2 * a >= n - 1);
    group.classList.toggle(c + "__branches--ce", 2 * z <= n - 1);
    group.style.setProperty("--_n", n);
    group.style.setProperty("--_a1", a);
    group.style.setProperty("--_b1", n - 1 - z);
    br.forEach(function (b, i) {
      b.classList.toggle(c + "__branch--end", J.indexOf(i) < 0);
      b.classList.toggle(c + "__branch--turn", !!J.length && ((i === a && 2 * a < n - 1) || (i === z && 2 * z > n - 1)));
    });
  }

  /* a condition whose branches all ended has no add button under them. Once one of them joins the flow again
     (its End step was removed) the button is due: a copy of one the flow already has, named for this condition */
  function join(X, group) {
    var c = X.c, item = group.parentNode, model = X.root.querySelector("." + c + "__add");
    if (!model || !has(item, c, "item") || group.classList.contains(c + "__branches--end")) return;
    if (Array.prototype.some.call(item.children, function (x) { return has(x, c, "add"); })) return;
    var b = model.cloneNode(true);
    b.setAttribute("aria-label", words(X.root, "join", nameOf(item, c), "", ""));
    item.appendChild(b);
  }

  function remove(item) {
    var X = ctx(item);
    if (!X) return false;
    var c = X.c, name = nameOf(item, c), list = item.parentNode;
    if (item.getAttribute("data-fixed") === "start") return false;
    if (!fire(X, "ug:flow-remove", { step: item, name: name }, true)) return false;
    var prev = item.previousElementSibling, next = item.nextElementSibling;
    var up = list.parentNode && list.parentNode.closest ? list.parentNode.closest("." + c + "__item") : null;   /* the condition that holds this branch */
    var to = has(prev, c, "item") ? prev : up || (has(next, c, "item") ? next : null);
    var group = list.parentNode && list.parentNode.closest ? list.parentNode.closest("." + c + "__branches") : null;
    item.remove();
    if (!kids(list, c).length && has(list.parentNode, c, "branch")) list.remove();   /* an empty branch keeps its label and its add button */
    else kids(list, c).forEach(function (x) { if (titleOf(x, c) && titleOf(x, c).getAttribute("aria-current") === "true") tools(X, x); });
    for (; group; group = group.parentNode.closest("." + c + "__branches")) {
      shape(group, c);
      join(X, group);
    }
    var title = to && titleOf(to, c);
    if (title) title.focus();
    say(X, words(X.root, "removed", name, "", ""));
    return true;
  }

  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("a, button") : null, X = ctx(t);
    if (!X) return;
    var c = X.c, item = t.closest("." + c + "__item");
    if (has(t, c, "title")) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
      e.preventDefault();
      select(item);
    } else if (has(t, c, "tool")) {
      var act = t.getAttribute("data-act");
      if (act === "remove") remove(item);
      else move(item, act === "up" ? -1 : 1, t);
    } else if (has(t, c, "add") || has(t, c, "start")) {
      fire(X, "ug:flow-add", { trigger: t, after: has(t.parentNode, c, "item") ? item : null, branch: has(t.parentNode, c, "branch") ? t.parentNode : null });
    }
  });
  document.addEventListener("keydown", function (e) {
    var t = e.target, X = t && t.closest ? ctx(t) : null;
    if (!X) return;
    var item = t.closest("." + X.c + "__item");
    if (!item) return;
    if (e.key === "Escape" && current(X) === item) {
      deselect(item);
    } else if (e.altKey && !e.ctrlKey && !e.metaKey && (e.key === "ArrowUp" || e.key === "ArrowDown") && has(t, X.c, "title")) {
      e.preventDefault();
      move(item, e.key === "ArrowUp" ? -1 : 1, t);
    }
  });

  /* a flow rendered with a selected step (aria-current in the markup) gets its buttons */
  function wire(root) {
    var c = blockOf(root), t = c && root.querySelector("." + c + '__title[aria-current="true"]');
    if (t) select(t.closest("." + c + "__item"), true);
  }
  function init(scope) { Array.prototype.forEach.call((scope || document).querySelectorAll(SEL), wire); }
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
  window.UGFlow = { select: select, deselect: deselect, move: move, remove: remove };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
