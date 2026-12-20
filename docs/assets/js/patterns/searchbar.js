/* UI Gallery · searchbar.js · clear button and suggestions for search bars. MIT, no dependencies.
   Works by event delegation inside any role="search" element, so search bars added later need no setup.
   - <button data-ug="search-clear"> empties the field, fires an input event and returns focus to it.
   - Esc closes the suggestions; pressed again (or with none open) it clears the field.
   - A field with role="combobox" and aria-controls pointing at a role="listbox": typing filters the options and
     bolds the match, ↓ ↑ move the highlight (aria-selected + aria-activedescendant) while focus stays in the
     field, Enter or a click puts the option's text in the field, closes the list and fires "searchpick"
     ({ detail: { value } }) on the field. Focus leaving the search closes the list. */
(function () {
  function rootOf(el) { return el.closest && el.closest('[role="search"]'); }
  function fieldOf(root) { return root && root.querySelector('input[type="search"]'); }
  function listOf(f) { var id = f.getAttribute("aria-controls"); return f.getAttribute("role") === "combobox" && id ? document.getElementById(id) : null; }
  function options(list) { return Array.prototype.filter.call(list.querySelectorAll('[role="option"]'), function (o) { return !o.hidden; }); }
  function labelOf(o) { var s = o.firstElementChild; if (!("label" in s.dataset)) s.dataset.label = s.textContent; return s.dataset.label; }
  function open(f, list, on) { f.setAttribute("aria-expanded", String(on)); list.hidden = !on; if (!on) f.removeAttribute("aria-activedescendant"); }
  function activate(f, list, o) {
    Array.prototype.forEach.call(list.querySelectorAll('[role="option"]'), function (x) { x.setAttribute("aria-selected", String(x === o)); });
    if (o) { f.setAttribute("aria-activedescendant", o.id); o.scrollIntoView({ block: "nearest" }); } else f.removeAttribute("aria-activedescendant");
  }
  function current(list) { return list.querySelector('[role="option"][aria-selected="true"]:not([hidden])'); }
  function pick(f, list, o) {
    f.value = labelOf(o); open(f, list, false);
    f.dispatchEvent(new CustomEvent("searchpick", { bubbles: true, detail: { value: f.value } }));
  }
  function filter(f, list) {
    var q = f.value.trim().toLowerCase(), first = null;
    Array.prototype.forEach.call(list.querySelectorAll('[role="option"]'), function (o) {
      var text = labelOf(o), hit = !!q && text.toLowerCase().indexOf(q) === 0, span = o.firstElementChild;
      o.hidden = !!q && !hit;
      span.textContent = "";
      if (hit) { var m = document.createElement("mark"); m.textContent = text.slice(0, q.length); span.appendChild(m); span.appendChild(document.createTextNode(text.slice(q.length))); }
      else span.textContent = text;
      if (!o.hidden && !first) first = o;
    });
    open(f, list, !!q && !!first); activate(f, list, q ? first : null);
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest('[data-ug="search-clear"]');
    if (b) {
      var f = fieldOf(rootOf(b)); if (!f) return;
      f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true })); f.focus();
      return;
    }
    var o = e.target.closest && e.target.closest('[role="option"]'), root = o && rootOf(o), fld = fieldOf(root), list = fld && listOf(fld);
    if (list && list.contains(o)) { pick(fld, list, o); fld.focus(); }
  });
  document.addEventListener("input", function (e) {
    var f = e.target, list = f.matches && f.matches('input[type="search"]') && rootOf(f) && listOf(f);
    if (list) filter(f, list);
  });
  document.addEventListener("keydown", function (e) {
    var f = e.target; if (!(f.matches && f.matches('input[type="search"]') && rootOf(f))) return;
    var list = listOf(f), isOpen = list && f.getAttribute("aria-expanded") === "true";
    if (e.key === "Escape") {
      if (isOpen) { e.preventDefault(); open(f, list, false); }
      else if (f.value) { e.preventDefault(); f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true })); }
      return;
    }
    if (!list) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!isOpen) { filter(f, list); if (!options(list).length) return; open(f, list, true); }
      var all = options(list), at = all.indexOf(current(list)), n = all.length;
      if (!n) return;
      activate(f, list, all[e.key === "ArrowDown" ? (at + 1) % n : (at - 1 + n) % n]);
    } else if (e.key === "Enter" && isOpen && current(list)) {
      e.preventDefault(); pick(f, list, current(list));
    }
  });
  document.addEventListener("mousedown", function (e) {   // keep focus in the field while an option is clicked
    var o = e.target.closest && e.target.closest('[role="option"]'); if (o && rootOf(o)) e.preventDefault();
  });
  document.addEventListener("focusout", function (e) {
    var root = rootOf(e.target), f = fieldOf(root), list = f && listOf(f);
    if (list && !(e.relatedTarget && root.contains(e.relatedTarget))) open(f, list, false);
  });
})();
