/* UI Gallery · mindmap.js · fold and open the branches of a mind map. MIT, no dependencies.
   Mark the map with data-ug="mindmap". Parts are found by their class suffix under the root's block class
   (mind-curve__branch → __branch): each __branch holds a __head with the __name, and a list of __ideas.

   The markup works alone: every branch is open and its name is plain text. For each branch that has ideas this script
   puts a button in place of the __head span, with the same class, the same content and
     <button type="button" class="…__head …__toggle" aria-expanded aria-controls>  name, arrow, and  <span __count>.
   A list of ideas without an id is given one (ug-mindmap-1, -2, …). A __head that is already a button is taken as it is.
   - A click, Enter or Space folds the ideas (hidden) or opens them. Focus stays on the button.
   - While a branch is folded its button says how many ideas it hides, third level included. The words come from the root:
     data-one, data-other and, where a language has them, data-zero, data-two, data-few and data-many, with {n} for the
     number. The form is chosen by the nearest lang attribute.
   - A branch with data-folded starts folded, unless it holds the current idea (aria-current).
   - Each change fires a bubbling "ug:toggle" on the button, detail { open, trigger, branch, label, count }. Remember
     which branches are folded from there if you want to: nothing is stored and nothing is sent.

   Maps added to the page later are found by themselves. UGMindmap.wire(map) sets one up by hand and
   UGMindmap.toggle(branch, open) folds or opens one branch without firing the event. */
(function () {
  "use strict";
  var SEL = '[data-ug="mindmap"]';
  var CHEV = '<svg class="{c}" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';
  var seq = 0;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__branch")) return k;
    }
    return "";
  }

  function words(root, n) {
    var holder = root.closest("[lang]"), form = n === 1 ? "one" : "other";
    try { form = new Intl.PluralRules((holder && holder.getAttribute("lang")) || undefined).select(n); } catch (e) { /* an unknown language: one or other */ }
    return (root.getAttribute("data-" + form) || root.getAttribute("data-other") || "{n}").split("{n}").join(n);
  }

  function set(branch, open) {
    var S = branch.__ugMind;
    if (!S) return;
    S.ideas.hidden = !open;
    S.button.setAttribute("aria-expanded", String(open));
    S.count.textContent = open ? "" : " " + words(S.root, S.n());
    S.count.hidden = open;
  }

  function wire(root) {
    if (root.__ugMind) return;
    var c = blockOf(root);
    if (!c) return;
    root.__ugMind = true;
    each(root.querySelectorAll("." + c + "__branch"), function (branch) {
      var head = branch.querySelector("." + c + "__head"), ideas = branch.querySelector("." + c + "__ideas");
      if (!head || !ideas || branch.__ugMind) return;
      /* no id yet, or a copy of a map that already has one */
      if (!ideas.id || document.getElementById(ideas.id) !== ideas) {
        do { seq += 1; } while (document.getElementById("ug-mindmap-" + seq));
        ideas.id = "ug-mindmap-" + seq;
      }
      var made = head.tagName === "BUTTON", button = head;   /* a copy of a wired map, or buttons rendered by your app */
      var name = head.querySelector("." + c + "__name") || head, label = name.textContent.trim();
      if (!made) {
        button = document.createElement("button");
        button.type = "button";
        button.className = head.className;
        button.classList.add(c + "__toggle");
        while (head.firstChild) button.appendChild(head.firstChild);
        button.insertAdjacentHTML("beforeend", CHEV.replace("{c}", c + "__chev"));
        head.replaceWith(button);
      }
      button.setAttribute("aria-controls", ideas.id);
      var count = button.querySelector("." + c + "__count");
      if (!count) {
        count = document.createElement("span");
        count.className = c + "__count";
        button.appendChild(count);
      }
      branch.__ugMind = { root: root, button: button, ideas: ideas, count: count,
        n: function () { return ideas.querySelectorAll("." + c + "__idea").length; } };
      set(branch, made && button.hasAttribute("aria-expanded") ? button.getAttribute("aria-expanded") === "true"
        : !branch.hasAttribute("data-folded") || !!ideas.querySelector('[aria-current]:not([aria-current="false"])'));
      button.addEventListener("click", function () {
        var open = button.getAttribute("aria-expanded") !== "true";
        set(branch, open);
        button.dispatchEvent(new CustomEvent("ug:toggle", { bubbles: true, detail: { open: open, trigger: button, branch: branch, label: label, count: branch.__ugMind.n() } }));
      });
    });
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* maps drawn later (the gallery's Inspector, an app's own rendering) are wired as they arrive */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.matches(SEL)) wire(n);
          init(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  window.UGMindmap = { wire: wire, toggle: set };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
