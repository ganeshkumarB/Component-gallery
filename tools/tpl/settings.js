(function () {
  /* General is saved with a button, because its fields belong together. Each switch saves by itself.
     Flow.send() stands in for your server in both. */
  var $ = Flow.$, all = Flow.all, main = $("#main"), form = $("#general"), bar = $("[data-savebar]"), save = $('button[type="submit"]', bar), panel = $('[data-ug="settings"]');
  var fields = all("input", form), START = fields.map(function (i) { return i.value; }), kept, first = all("[data-name] :is(input, select)", panel).map(function (c) { return [c, c.type === "checkbox" ? c.checked : c.value]; }), tab;
  function dirty() { return fields.some(function (i, n) { return i.value !== kept[n]; }); }
  function sync(step) { var on = dirty(), was = bar.hidden; bar.hidden = !on; if (was && on && bar.animate && !matchMedia("(prefers-reduced-motion: reduce)").matches) bar.animate([{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], { duration: 200, easing: "ease-out" }); if (step) Flow.at(on ? "change" : "view"); }
  form.addEventListener("input", function () { sync(true); });
  form.addEventListener("submit", function (e) {
    e.preventDefault(); if (save.getAttribute("aria-busy")) return;
    var v = fields.map(function (i) { return i.value.trim(); });
    if (!Flow.check([[fields[0], v[0] ? "" : "Enter a name for the workspace."], [fields[1], /^[a-z0-9-]{2,}$/.test(v[1]) ? "" : "Use lowercase letters, numbers and dashes."], [fields[2], /^\S+@\S+\.\S+$/.test(v[2]) ? "" : "This doesn't look like an email address."]])) return Flow.at("invalid");
    var done = Flow.busy(save, "Saving…"); Flow.note("failed"); Flow.at("saving");
    Flow.send(0, 900).then(function () { done(); kept = v; fields.forEach(function (i, n) { i.value = v[n]; }); sync(); Flow.at("saved"); Flow.toast({ text: "Changes saved.", tone: "success" }); },
      function () { done(); Flow.note("failed", true); Flow.at("failed"); $('[data-note="failed"]').scrollIntoView({ block: "nearest" }); });
  });
  function drop() { fields.forEach(function (i, n) { i.value = kept[n]; Flow.wrong(i); }); Flow.note("failed"); sync(); }

  /* leaving with something unsaved asks first: links here, Back and closing the tab */
  function leave(then) { if (!dirty()) return then(); Flow.at("leaving"); Flow.ask("leave").then(function (yes) { if (yes) { drop(); then(); } else { Flow.at("change"); if (tab) open("general", true); } }); }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[href]"), b = e.target.closest("[data-act]");
    if (a && dirty() && a.getAttribute("href") !== "#main" && !(tab && a.dataset.tab === "general")) { e.preventDefault(); var to = a.getAttribute("href"); return leave(function () { if (to[0] === "#") Flow.go(to.slice(1)); else location.href = to; }); }
    if (!b) return;
    if (b.dataset.act === "discard") { drop(); fields[0].focus({ preventScroll: true }); Flow.say("Changes discarded."); Flow.at("view"); }
    if (b.dataset.act === "retry") { Flow.state("page", "loading"); Flow.send().then(function () { Flow.state("page", "ready"); }); }
  });
  if (parent === window) addEventListener("beforeunload", function (e) { if (dirty()) e.preventDefault(); });

  panel.addEventListener("ug:setting", function (e) {
    e.preventDefault(); Flow.at("switch");
    Flow.send().then(e.detail.resolve, function () { e.detail.reject(); Flow.at("switchfail"); });
  });

  /* deleting asks for the name */
  var word = $("[data-del]"), gone = $('[data-dialog="delete"] dialog');
  $('[data-name="delete"] button', panel).addEventListener("click", ask);
  function ask() { word.value = ""; Flow.wrong(word); Flow.at("delete"); return Flow.ask("delete").then(function (yes) { Flow.at("view"); if (yes) Flow.toast({ text: "Deletion booked. You have 7 days to change your mind.", act: "Undo", then: function () { Flow.say("Kept."); } }); }); }
  $("form", gone).addEventListener("submit", function (e) { if (e.submitter && e.submitter.value === "cancel") return; if (word.value.trim() !== "Field Operations") { e.preventDefault(); Flow.wrong(word, "Type Field Operations to confirm."); word.focus(); } });

  function open(name, quiet) {
    if (main.dataset.layout !== "sections") return;
    tab = name; form.hidden = name !== "general";
    all(".set-aside__section", panel).forEach(function (s) { s.hidden = s.getAttribute("aria-labelledby").split("-").pop() !== name; });
    panel.hidden = name === "general";
    all("[data-tab]").forEach(function (a) { if (a.dataset.tab === name) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    if (!quiet) { var h = name === "general" ? $(".tpl-set__h") : $('[id$="-' + name + '"]', panel); h.tabIndex = -1; h.focus({ preventScroll: true }); }
  }
  function lock(on) { all("input, select, button", form).concat(all("[data-name] :is(input, select, button)", panel)).forEach(function (c) { if (on && !c.disabled) { c.disabled = true; c.dataset.off = ""; } else if (!on && c.dataset.off === "") { c.disabled = false; delete c.dataset.off; } }); }
  function type(n, v) { fields[n].value = v; fields[n].dispatchEvent(new Event("input", { bubbles: true })); }
  function flip(name) { var c = $('[data-name="' + name + '"] input', panel); c.click(); }
  Flow.start({
    home: "view",
    reset: function () {
      kept = START.slice(); lock(false); drop(); first.forEach(function (f) { if (typeof f[1] === "boolean") f[0].checked = f[1]; else f[0].value = f[1]; });
      all('[class$="__fail"]', panel).forEach(function (f) { f.hidden = true; }); all("[data-note]").forEach(function (n) { n.hidden = true; });
      Flow.state("page", "ready"); open("general", true); scrollTo(0, 0);
    },
    routes: { to: function (name, quiet) { open(name || "general", quiet); } },
    scenes: {
      view: function () {}, change: function () { type(0, "Field Operations North"); },
      saving: function () { type(0, "Field Operations North"); Flow.busy(save, "Saving…"); },
      saved: function () { type(0, "Field Operations North"); form.requestSubmit(save); },
      "switch": function () { open("notify", true); flip("digest"); if (!tab) $('[data-name="digest"]').scrollIntoView({ block: "center" }); },
      "delete": function () { open("danger", true); ask(); },
      invalid: function () { type(0, ""); type(1, "Field Ops!"); form.requestSubmit(save); },
      failed: function () { type(0, "Field Operations North"); Flow.fail = 1; form.requestSubmit(save); },
      switchfail: function () { open("notify", true); Flow.fail = 1; flip("digest"); if (!tab) $('[data-name="digest"]').scrollIntoView({ block: "center" }); },
      leaving: function () { type(0, "Field Operations North"); leave(function () {}); },
      admin: function () { Flow.note("admin", true); lock(true); }, loading: function () { Flow.state("page", "loading"); }, error: function () { Flow.state("page", "error"); }
    }
  });
})();
