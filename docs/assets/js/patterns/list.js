/* UI Gallery · list.js · shows the full text of a cut-off row as a tooltip. MIT, no dependencies.
   List rows keep the name and the preview to one line each, cut with an ellipsis. The full text is already in the
   markup, so screen readers read all of it; this adds it as a title for pointer users, only on rows where a line
   is actually cut, and removes it when the row is wide enough again.
   The title goes on the row's link (or its label, or the row itself), because the stretched link covers the row:
   that is the element under the pointer. Works by event delegation on [data-ug="list"], so lists drawn later
   need no setup. */
(function () {
  function prefix(list) { return list.classList[0]; }
  function text(el, c) {
    var copy = el.cloneNode(true);
    Array.prototype.forEach.call(copy.querySelectorAll("." + c + "__sr"), function (s) { s.remove(); });
    return copy.textContent.replace(/\s+/g, " ").trim();
  }
  function update(row, list) {
    var c = prefix(list);
    var lines = Array.prototype.filter.call(row.querySelectorAll("." + c + "__primary, ." + c + "__secondary"), function (el) { return el.getClientRects().length; });
    var cut = lines.some(function (el) { return el.scrollWidth > el.clientWidth + 1; });
    var target = row.querySelector("." + c + "__link, ." + c + "__pick") || row;
    if (cut) target.title = lines.map(function (el) { return text(el, c); }).join("\n");
    else if (target.hasAttribute("title")) target.removeAttribute("title");
  }
  function check(e) {
    var t = e.target; if (!t || !t.closest) return;
    var list = t.closest('[data-ug="list"]'); if (!list) return;
    var row = t.closest("li"); if (!row || !list.contains(row)) return;
    update(row, list);
  }
  document.addEventListener("pointerover", check);
  document.addEventListener("focusin", check);
})();
