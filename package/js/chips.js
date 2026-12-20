/* UI Gallery · chips.js · removes input chips and clears filter chips. MIT, no dependencies.
   Works by event delegation, so chip rows added later need no setup.
   - A button with data-ug="remove" removes its chip (on click, or Backspace or Delete while it has focus), moves
     focus to the next chip's Remove (the previous one at the end, or the group when none are left), and says
     "Removed <value>" in a role="status" message. The group gets a "chipremove" event with the value.
   - A button with data-ug="clear" unticks every filter chip in its fieldset and focuses the first one; in a row of
     input chips it removes them all, hides itself and focuses the group. Either way it says so. */
(function () {
  function status(group, text) {
    var s = group.querySelector('[data-ug="chips-status"]');
    if (!s) {
      s = document.createElement("p"); s.setAttribute("role", "status"); s.setAttribute("data-ug", "chips-status");
      s.style.cssText = "position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap";
      group.appendChild(s);
    }
    s.textContent = ""; setTimeout(function () { s.textContent = text; }, 60);
  }
  function remove(btn) {
    var chip = btn.parentElement, group = btn.closest("fieldset") || chip.parentElement;
    var all = Array.prototype.slice.call(group.querySelectorAll('button[data-ug="remove"]:not(:disabled)'));
    var i = all.indexOf(btn), next = all[i + 1] || all[i - 1];
    var name = (chip.textContent || "").replace(/\s+/g, " ").trim();
    chip.remove();
    if (next) next.focus(); else { group.setAttribute("tabindex", "-1"); group.focus(); }
    status(group, "Removed " + name);
    group.dispatchEvent(new CustomEvent("chipremove", { bubbles: true, detail: { value: name } }));
  }
  function clear(btn) {
    var group = btn.closest("fieldset"); if (!group) return;
    var boxes = Array.prototype.slice.call(group.querySelectorAll('input[type="checkbox"]:not(:disabled)'));
    var chips = Array.prototype.slice.call(group.querySelectorAll('button[data-ug="remove"]'));
    boxes.forEach(function (b) { if (b.checked) { b.checked = false; b.dispatchEvent(new Event("change", { bubbles: true })); } });
    chips.forEach(function (r) { r.parentElement.remove(); });
    if (boxes[0]) boxes[0].focus();
    else { group.setAttribute("tabindex", "-1"); group.focus(); btn.hidden = true; }
    status(group, "Filters cleared");
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest('button[data-ug="remove"], button[data-ug="clear"]');
    if (!b || b.disabled) return;
    if (b.getAttribute("data-ug") === "remove") remove(b); else clear(b);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Backspace" && e.key !== "Delete") return;
    var b = e.target.closest && e.target.closest('button[data-ug="remove"]');
    if (b && !b.disabled) { e.preventDefault(); remove(b); }
  });
})();
