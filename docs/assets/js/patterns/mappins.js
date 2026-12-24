/* UI Gallery · mappins.js · map pins for data-ug="mappins". MIT, no dependencies.
   Parts are found by their class suffix under the root's block class (pin-drop__pin → __pin): __plan (the map's box),
   holding the __ground (your map, or the drawing that stands in for it), a __pin per place (an <a> with data-place and
   --_x and --_y as percentages from the left and the top) or per cluster (__pin--many, with data-places, data-title and
   data-names), and one __card with __cname, __caddr, __state, __go and __close (data-go and data-see are the words of
   its link). Then the list: a __place per entry with the same data-place, holding a __name link, an optional __addr, a
   __state and an optional __show button (shipped hidden). __status (role="status") and __retry are optional.
   - Without this script each pin is a link to its entry in the list. With it each pin becomes a <button> with
     aria-expanded and aria-controls: a press opens the one card, a second press closes it.
   - The card is filled from the list entry (so it is in the page's language), put after its pin in the page (so Tab
     goes pin, link, Close, next pin), and kept inside the map: over the pin, under it when there is no room, and in its
     own row under the map when neither side has the height or the container is narrow (the CSS decides that one).
     The open pin and the map's box carry data-open for the CSS; the entry in the list gets aria-current="true".
   - Esc, Close, or a press on the map beside the pins closes the card. Esc and Close put focus back on what opened it.
     __show opens the place on the map and moves focus to its pin; Esc from there returns to the __show button.
   - A pin fires "ug:select" on the root when its card opens and when it closes, with detail { place, name, open }.
     A cluster fires "ug:cluster" first, with detail { places, title, pin }: call preventDefault() and zoom your own map.
     Nobody does? Then the card shows the cluster's places, and its link leads to them in the list.
     __retry only fires "ug:map-retry". Panning, zooming and loading a map are your map's work: none of it is here, and
     the script stores and sends nothing.
   - After your map moves, set the pins' --_x and --_y again and call UGMappins.place(root). UGMappins.open(root, "market")
     and UGMappins.close(root) do what a press does, without moving focus. Pins added to the __plan later are wired as
     they arrive.
   Ids are never guessed: parts are reached by class and by data-place inside the root, so two maps on a page don't meet. */
(function () {
  "use strict";
  var SEL = '[data-ug="mappins"]', GAP = 8;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the block class: the one the parts are named after */
  function blockOf(root) {
    for (var i = 0; i < root.classList.length; i++) {
      var k = root.classList[i];
      if (k.indexOf("--") < 0 && root.querySelector("." + k + "__plan")) return k;
    }
    return "";
  }

  function wire(root) {
    if (root.__ugMappins) { root.__ugMappins.dress(); return; }
    var c = blockOf(root);
    if (!c) return;
    var S = root.__ugMappins = { pin: null, from: null };
    var q = function (part, from) { return (from || root).querySelector("." + c + "__" + part); };
    var qa = function (part, from) { return (from || root).querySelectorAll("." + c + "__" + part); };
    var is = function (el, part) { return !!el && el.classList.contains(c + "__" + part); };
    var plan = q("plan");

    /* ---- places: an entry in the list and the pin that stands for it, by data-place */
    var keysOf = function (pin) { return (pin.getAttribute("data-places") || pin.getAttribute("data-place") || "").split(/\s+/).filter(Boolean); };
    function entry(key) {
      return Array.prototype.filter.call(qa("place"), function (li) { return li.getAttribute("data-place") === key; })[0] || null;
    }
    function pinFor(key) {
      return Array.prototype.filter.call(qa("pin", plan), function (p) { return keysOf(p).indexOf(key) > -1; })[0] || null;
    }
    var text = function (el) { return el ? el.textContent.trim() : ""; };
    function nameOf(pin) {
      return pin.getAttribute("data-title") || text(q("name", entry(keysOf(pin)[0]) || pin)) || pin.getAttribute("aria-label") || "";
    }

    /* ---- a pin's link becomes a button. One the server drew open (aria-current on the link) stays open */
    function dress() {
      var card = q("card");
      each(plan.querySelectorAll("a." + c + "__pin"), function (a) {
        var b = document.createElement("button"), open = a.getAttribute("aria-current") === "true" && !!card && !card.hidden;
        each(a.attributes, function (at) { if (at.name !== "href" && at.name !== "aria-current") b.setAttribute(at.name, at.value); });
        b.type = "button";
        b.setAttribute("aria-expanded", String(open));
        if (card && card.id) b.setAttribute("aria-controls", card.id);
        while (a.firstChild) b.appendChild(a.firstChild);
        a.parentNode.replaceChild(b, a);
        if (open) { S.pin = S.from = b; after(b, card); }
      });
      each(qa("show"), function (b) {
        var li = b.closest("." + c + "__place");
        b.hidden = !card || !li || !pinFor(li.getAttribute("data-place"));
      });
      var retry = q("retry");
      if (retry) retry.hidden = false;
      place();
    }
    function after(pin, card) { if (pin.nextElementSibling !== card) pin.parentNode.insertBefore(card, pin.nextSibling); }

    /* ---- where the card goes. The CSS holds it 8px inside the map sideways; here only the side is chosen */
    function place() {
      var card = q("card"), pin = S.pin;
      if (!pin || !card || card.hidden) return;
      card.setAttribute("data-side", "top");
      var cs = getComputedStyle(card);
      if (cs.position === "static" || cs.position === "relative") return;   /* a narrow container: the card has its own row */
      var ground = q("ground", plan), box = plan.getBoundingClientRect(), k = plan.offsetWidth ? box.width / plan.offsetWidth : 1;
      var high = ground ? ground.getBoundingClientRect().height / (k || 1) : plan.clientHeight;
      var y = pin.offsetTop, need = card.offsetHeight + GAP;
      var over = y - (parseFloat(cs.getPropertyValue("--_rise")) || 0), under = high - y - (parseFloat(cs.getPropertyValue("--_fall")) || 0);
      card.setAttribute("data-side", over >= need ? "top" : under >= need ? "bottom" : "under");
    }

    /* ---- open and close */
    function fire(name, detail) {
      return root.dispatchEvent(new CustomEvent(name, { bubbles: true, cancelable: true, detail: detail }));
    }
    function mark(keys) {
      each(qa("place"), function (li) {
        if (keys.indexOf(li.getAttribute("data-place")) > -1) li.setAttribute("aria-current", "true"); else li.removeAttribute("aria-current");
      });
    }
    function fill(card, pin) {
      var keys = keysOf(pin), li = entry(keys[0]), many = pin.hasAttribute("data-places");
      var put = function (part, words) { var el = q(part, card); if (el) el.textContent = words; };
      var state = q("state", card), from = !many && li ? q("state", li) : null, go = q("go", card), link = li && q("name", li);
      put("cname", nameOf(pin));
      put("caddr", many ? pin.getAttribute("data-names") || "" : text(li && q("addr", li)));
      if (state) {
        state.textContent = text(from);
        state.classList.toggle(c + "__state--off", !!from && from.classList.contains(c + "__state--off"));
      }
      if (go) {
        go.textContent = card.getAttribute(many ? "data-see" : "data-go") || go.textContent;
        if (many && li && li.id) go.setAttribute("href", "#" + li.id);
        else if (link) go.setAttribute("href", link.getAttribute("href"));
      }
    }
    function open(pin, from) {
      var card = q("card"), status = q("status");
      if (!card || !pin) return;
      if (pin.hasAttribute("data-places") && !fire("ug:cluster", { places: keysOf(pin), title: nameOf(pin), pin: pin })) return;
      if (S.pin && S.pin !== pin) shut(true);
      fill(card, pin);
      S.pin = pin;
      S.from = from || pin;
      pin.setAttribute("aria-expanded", "true");
      pin.setAttribute("data-open", "");
      /* the map's box carries the open point too: the card and any mark drawn across the map read it from there */
      ["--_x", "--_y"].forEach(function (v) { plan.style.setProperty(v, pin.style.getPropertyValue(v)); });
      plan.setAttribute("data-open", "");
      after(pin, card);
      card.hidden = false;
      mark(keysOf(pin));
      place();
      if (status) status.textContent = ["cname", "caddr", "state"].map(function (p) { return text(q(p, card)); }).filter(Boolean).join(". ");
      if (!pin.hasAttribute("data-places")) fire("ug:select", { place: keysOf(pin)[0], name: nameOf(pin), open: true });
    }
    /* quiet: another card is about to open, so nothing is announced or focused */
    function shut(quiet, focus) {
      var pin = S.pin, from = S.from, card = q("card"), status = q("status");
      if (!pin) return false;
      S.pin = S.from = null;
      pin.setAttribute("aria-expanded", "false");
      pin.removeAttribute("data-open");
      if (card) card.hidden = true;
      plan.removeAttribute("data-open");
      mark([]);
      if (status && !quiet) status.textContent = "";
      if (focus) (from && from.isConnected ? from : pin).focus();
      if (!pin.hasAttribute("data-places")) fire("ug:select", { place: keysOf(pin)[0], name: nameOf(pin), open: false });
      return true;
    }

    /* ---- events */
    root.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("a, button") : null;
      if (!t || !root.contains(t)) {   /* the map itself, beside the pins and the card */
        if (S.pin && plan.contains(e.target) && !q("card").contains(e.target)) shut(false, q("card").contains(document.activeElement));
        return;
      }
      if (is(t, "pin")) { if (S.pin === t) shut(); else open(t);
        if (document.activeElement !== t && t.isConnected) t.focus({ preventScroll: true });   /* Safari doesn't focus a pressed button: Esc needs it */
      }
      else if (is(t, "close")) shut(false, true);
      else if (is(t, "show")) {
        var pin = pinFor(t.closest("." + c + "__place").getAttribute("data-place"));
        if (!pin) return;
        if (S.pin === pin) S.from = t; else open(pin, t);
        if (S.pin === pin) pin.focus();   /* a map that zoomed instead (ug:cluster was prevented) decides about focus */
      } else if (is(t, "go") && S.pin && S.pin.hasAttribute("data-places")) {   /* to the cluster's places in the list */
        var li = entry(keysOf(S.pin)[0]), link = li && q("name", li);
        if (!link) return;
        e.preventDefault();
        shut();
        link.focus();
      } else if (is(t, "retry")) fire("ug:map-retry", {});
    });
    root.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !S.pin || e.defaultPrevented) return;
      e.preventDefault();   /* a dialog around the map stays open: this Esc was for the card */
      e.stopPropagation();
      shut(false, true);
    });
    if (window.ResizeObserver) new ResizeObserver(function () { place(); }).observe(plan);
    else window.addEventListener("resize", place);

    S.dress = dress;
    S.place = place;
    S.open = function (key) { var pin = pinFor(key); if (pin && pin !== S.pin) open(pin); };
    S.close = function () { shut(); };
    dress();
  }

  function init(scope) { each((scope || document).querySelectorAll(SEL), wire); }
  /* maps drawn later (the gallery's Inspector, an app's own rendering), and pins added to a map that is already wired */
  if (window.MutationObserver) {
    new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        each(m.addedNodes, function (n) {
          if (n.nodeType !== 1 || !n.isConnected) return;
          if (n.matches(SEL)) wire(n);
          init(n);
          var inside = n.tagName === "A" && n.parentElement && n.parentElement.closest(SEL);
          if (inside && inside.__ugMappins) wire(inside);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  var of = function (root) { wire(root); return root.__ugMappins; };
  window.UGMappins = {
    wire: wire, init: init,
    place: function (root) { var s = of(root); if (s) s.place(); },
    open: function (root, key) { var s = of(root); if (s) s.open(key); },
    close: function (root) { var s = of(root); if (s) s.close(); }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
})();
