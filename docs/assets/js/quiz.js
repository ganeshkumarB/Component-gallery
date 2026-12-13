/* UI Gallery · quiz: each answer shows whether it's right and why; the score counts what's answered. */
(function () {
  "use strict";
  var qz = document.querySelector("[data-qz]"); if (!qz) return;
  var score = document.querySelector("[data-qz-score]"), total = qz.querySelectorAll(".qz__q").length;
  function count() {
    var done = qz.querySelectorAll(".qz__q.is-done").length, right = qz.querySelectorAll(".qz__q.is-right").length;
    score.textContent = done ? right + " of " + done + " right" + (total - done ? " · " + (total - done) + " to go" : " · all answered") : "0 of " + total + " answered";
  }
  qz.addEventListener("change", function (e) {
    var r = e.target, q = r.closest(".qz__q"); if (!q) return;
    var ok = r.hasAttribute("data-right"), why = q.querySelector("[data-why]");
    q.classList.add("is-done"); q.classList.toggle("is-right", ok); q.classList.toggle("is-wrong", !ok);
    q.querySelectorAll(".qz__opt").forEach(function (o) { var i = o.querySelector("input"); o.classList.toggle("is-answer", i.hasAttribute("data-right")); o.classList.toggle("is-miss", i === r && !ok); });
    why.querySelector("[data-verdict]").textContent = ok ? "Right." : "Not quite: " + q.querySelector("[data-right]").nextElementSibling.textContent + ".";
    why.hidden = false; count();
  });
  document.querySelector("[data-qz-reset]").addEventListener("click", function () {
    qz.querySelectorAll("input").forEach(function (i) { i.checked = false; });
    qz.querySelectorAll(".qz__q").forEach(function (q) { q.classList.remove("is-done", "is-right", "is-wrong"); q.querySelector("[data-why]").hidden = true; });
    qz.querySelectorAll(".qz__opt").forEach(function (o) { o.classList.remove("is-answer", "is-miss"); });
    count(); var first = qz.querySelector("input"); if (first) first.focus();
  });
})();
