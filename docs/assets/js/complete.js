/* UI Gallery · complete component pages: the state switcher on each card and the look picker for edge
   cases. Copy, Figma and Code read what the card shows, so they follow the switcher. No dependencies. */
(function () {
  "use strict";
  var UG = window.UG; if (!UG || !UG.states) return;
  function show(canvas, tpl) {
    var spec = canvas.querySelector(".specimen");
    spec.innerHTML = tpl.innerHTML;
    if (tpl.dataset.force) spec.dataset.force = tpl.dataset.force; else delete spec.dataset.force;
  }
  document.querySelectorAll("[data-state-for]").forEach(function (sel) {
    var id = sel.dataset.stateFor, card = sel.closest(".card"), canvas = card.querySelector(".canvas");
    sel.addEventListener("change", function () {
      var tpl = canvas.querySelector('template[data-state="' + sel.value + '"]'); if (!tpl) return;
      show(canvas, tpl);
      UG.styles[id].html = UG.states[id][sel.value];
      card.dataset.state = sel.value;
    });
  });
  var pick = document.querySelector("[data-edge-look]");
  if (pick) pick.addEventListener("change", function () {
    document.querySelectorAll(".edge__demo").forEach(function (canvas) {
      var tpl = canvas.querySelector('template[data-look="' + pick.value + '"]'); if (tpl) show(canvas, tpl);
    });
  });
})();
