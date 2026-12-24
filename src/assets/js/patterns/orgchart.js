/* UI Gallery · orgchart.js · org charts for data-ug="orgchart". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (org-hairline__node → __node): __node (an <li>),
   holding a __card with the person's __name and a __count (“3 reports”), and next to the card the person's __reports
   (a <ul> of more __node items). __scroll is the wrapper that scrolls when the chart is wider than its container.
   - Without this script the chart is complete: every branch is open and every count is plain text. With it, each
     __count beside a __reports list becomes a <button> with the same words and classes, plus __toggle, with
     aria-expanded, aria-controls (the list) and aria-labelledby (the count and the person's name, so “3 reports” makes
     sense on its own). Ids that are missing are made. A count with no list beside it stays text.
   - Pressing the button folds the branch (the list gets the hidden attribute) or opens it. Focus stays on the button,
     and __scroll is moved so the button stays where it was on the screen while the chart changes width. Folds inside a
     folded branch are kept.
   - data-folded on a __node starts that branch folded, unless the person with aria-current is inside it.
   - A chart wider than its __scroll starts with the current person in the middle, or the person at the top. Only
     __scroll moves, never the page.
   - Each change fires a bubbling "ug:toggle" on the button, detail { person, open, state, node, reports }: the name as
     text, true or false, "open" or "folded", the <li> and its list. Load a branch or remember the choice from there.
     Nothing is stored and nothing is sent anywhere.
   People added to the page later are wired as they arrive. UGOrgchart.wire(root) sets one chart up by hand;
   UGOrgchart.set(node, open) folds or opens one person's branch and UGOrgchart.all(root, open) every branch. */
(function () {
  "use strict";
  var SEL = '[data-ug="orgchart"]';
  var seq = 0;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__node")) return k;
    }
    return "";
  }
  function rootOf(el) { return el && el.closest ? el.closest(SEL) : null; }
  /* a direct child of el with the part's class */
  function child(el, cls) {
    for (var n = el ? el.firstElementChild : null; n; n = n.nextElementSibling) if (n.classList.contains(cls)) return n;
    return null;
  }
  function idOf(el) {
    if (!el.id) {
      do { seq += 1; } while (document.getElementById("ug-orgchart-" + seq));
      el.id = "ug-orgchart-" + seq;
    }
    return el.id;
  }
  /* the pieces of one person: the count and the list it folds, or null when there is nothing to fold */
  function partsOf(node, c) {
    var card = child(node, c + "__card"), team = child(node, c + "__reports"), tally = card && card.querySelector("." + c + "__count");
    return card && team && tally ? { team: team, count: tally, name: card.querySelector("." + c + "__name") } : null;
  }
  function holdsCurrent(team) { return !!team.querySelector('[aria-current]:not([aria-current="false"])'); }

  /* a count becomes a button with the same words */
  function arm(node, c) {
    var p = partsOf(node, c);
    if (!p || p.count.__ugOrg) return;
    var btn = p.count, ready = btn.tagName === "BUTTON", open;
    if (!ready) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = p.count.className;
      if (p.count.id) btn.id = p.count.id;
      while (p.count.firstChild) btn.appendChild(p.count.firstChild);
      p.count.parentNode.replaceChild(btn, p.count);
    }
    btn.classList.add(c + "__toggle");
    /* a button that already says its state (a chart drawn by your own code) is taken as it is */
    open = ready && btn.hasAttribute("aria-expanded") ? btn.getAttribute("aria-expanded") === "true"
      : !node.hasAttribute("data-folded") || holdsCurrent(p.team);
    btn.setAttribute("aria-expanded", String(open));
    btn.setAttribute("aria-controls", idOf(p.team));
    if (p.name) btn.setAttribute("aria-labelledby", idOf(btn) + " " + idOf(p.name));
    p.team.hidden = !open;
    btn.__ugOrg = true;
  }

  /* fold or open one branch; keep is the button to hold still on the screen */
  function set(node, open) {
    var root = rootOf(node), c = root && blockOf(root), p = c && partsOf(node, c);
    if (!p || p.count.tagName !== "BUTTON" || (p.count.getAttribute("aria-expanded") === "true") === open) return false;
    var box = root.querySelector("." + c + "__scroll"), was = p.count.getBoundingClientRect().left;
    if (!open && p.team.contains(document.activeElement)) p.count.focus({ preventScroll: true });
    p.count.setAttribute("aria-expanded", String(open));
    p.team.hidden = !open;
    if (box) box.scrollLeft += p.count.getBoundingClientRect().left - was;
    p.count.dispatchEvent(new CustomEvent("ug:toggle", { bubbles: true, detail: {
      person: p.name ? p.name.textContent.trim() : "", open: open, state: open ? "open" : "folded", node: node, reports: p.team
    } }));
    return true;
  }
  function all(root, open) {
    var c = blockOf(root);
    if (c) each(root.querySelectorAll("." + c + "__node"), function (node) { set(node, open); });
  }

  /* a chart wider than its box starts on the current person, or on the one at the top */
  function centre(root, c) {
    var box = root.querySelector("." + c + "__scroll");
    if (!box || box.scrollWidth <= box.clientWidth + 1) return;
    var at = box.querySelector('[aria-current]:not([aria-current="false"])') || box.querySelector("." + c + "__card");
    if (!at) return;
    var a = at.getBoundingClientRect(), b = box.getBoundingClientRect();
    box.scrollLeft += a.left + a.width / 2 - b.left - b.width / 2;
  }

  function wire(root) {
    var c = blockOf(root);
    if (!c) return;
    each(root.querySelectorAll("." + c + "__node"), function (node) { arm(node, c); });
    if (root.__ugOrg) return;
    root.__ugOrg = true;
    centre(root, c);
    root.addEventListener("click", function (e) {
      var btn = e.target.closest ? e.target.closest("button[aria-expanded]") : null;
      if (!btn || !root.contains(btn) || !btn.__ugOrg) return;
      set(btn.closest("." + c + "__node"), btn.getAttribute("aria-expanded") !== "true");
    });
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* charts and people drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.tagName === "BUTTON" && n.__ugOrg) return;   /* our own button, just put in */
          var root = rootOf(n);
          if (root) wire(root);
          else init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGOrgchart = { wire: wire, init: init, set: set, all: all };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
