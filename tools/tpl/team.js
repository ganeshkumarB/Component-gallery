(function () {
  var $ = Flow.$, all = Flow.all, ME = "priya.nair@fieldops.example", SEATS = 10, people, q = $(".tpl-find input"), form = $('[data-dialog="invite"] dialog'), bad = $("[data-failed]", form), fresh = "";
  var SEED = [["Priya Nair", ME, "admin", "active"], ["Marcus Lee", "marcus.lee@fieldops.example", "member", "active"], ["Aiko Tanaka", "aiko.tanaka@fieldops.example", "member", "active"],
    ["Sam Ortiz", "sam.ortiz@fieldops.example", "member", "active"], ["Lena Fischer", "lena.fischer@fieldops.example", "member", "active"], ["Dana Okafor", "dana.okafor@northwind.example", "guest", "active"], ["Theo Grant", "theo.grant@juniper.example", "guest", "active"]];
  function add(p) { return { id: p[1], name: p[0], email: p[1], role: p[2], state: p[3] }; }
  function find(id) { return people.filter(function (p) { return p.id === id; })[0]; }
  function admins() { return people.filter(function (p) { return p.role === "admin" && p.state === "active"; }); }
  function initials(n) { return n.replace(/@.*/, "").split(/[\s._-]+/).slice(0, 2).map(function (w) { return (w[0] || "").toUpperCase(); }).join(""); }

  function draw(told) {
    var t = q.value.trim().toLowerCase(), hits = people.filter(function (p) { return !t || (p.name + " " + p.email).toLowerCase().indexOf(t) >= 0; }), box = $("[data-rows]"), ro = document.documentElement.hasAttribute("data-readonly");
    Flow.glide(box, function () { Flow.put(box, hits.map(function (p) {
      var n = Flow.part("row-" + p.state, { id: p.id, name: p.id === ME ? p.name + " (you)" : p.name, email: p.name === p.email ? "Hasn't joined yet" : p.email, initials: initials(p.name) }), s = $("[data-role]", n);
      s.value = p.role; s.disabled = ro; if (p.id === ME) { var b = $('[data-act="remove"]', n); if (b) b.remove(); }
      if (p.id === fresh) n.classList.add("is-new");
      return n;
    })); }); fresh = "";
    $("[data-seats]").textContent = people.length + " of " + SEATS + " seats used";
    Flow.state("people", hits.length ? "ready" : "none"); Flow.note("alone", people.length === 1); Flow.note("full", people.length >= SEATS);
    if (told) Flow.say(hits.length === 1 ? "1 person" : hits.length + " people");
  }
  function show(v, quiet) { return Flow.swap(function () { Flow.view(v, quiet); Flow.at(v === "people" ? (people.length > 1 ? "list" : "alone") : "roles"); }); }

  function invite() {
    if (people.length >= SEATS) { Flow.at("full"); return $('[data-note="full"]').scrollIntoView({ block: "center" }); }
    bad.hidden = true; $("form", form).reset(); Flow.wrong($("#invite-email")); if (!form.open) form.showModal(); $("#invite-email").focus(); Flow.at("invite");
  }
  $("form", form).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") { form.close(); return Flow.at(people.length > 1 ? "list" : "alone"); }
    var i = $("#invite-email"), mail = i.value.trim().toLowerCase(), was = find(mail);
    if (!Flow.check([[i, !mail ? "Enter an email." : !/^\S+@\S+\.\S+$/.test(mail) ? "This doesn't look like an email address." : was ? (was.state === "active" ? was.name + " is already on the team." : "They already have an invite. You can resend it from the list.") : ""]])) return was && Flow.at("exists");
    var done = Flow.busy($("button[value=save]", form), "Sending…"); bad.hidden = true;
    Flow.send().then(function () {
      done(); form.close(); people.push(add([mail, mail, $("#invite-role").value, "invited"])); fresh = mail; q.value = ""; draw(); Flow.at("pending");
      Flow.toast({ text: "Invite sent to " + mail + ".", tone: "success", act: "Undo", then: function () { cut(mail); } });
    }, function () { done(); bad.textContent = "The invite didn't go out. Check your connection and try again."; bad.hidden = false; Flow.at("unsent"); });
  });
  form.addEventListener("close", function () { bad.hidden = true; });
  function cut(id) { var was = people.slice(); people = people.filter(function (p) { return p.id !== id; }); draw(); return was; }

  function remove(id) {
    var p = find(id), g = $('[data-dialog="remove"]'); $("h2", g).textContent = "Remove " + p.name + "?";
    $('[class$="__text"]', g).textContent = "They lose access right away. Their open visits stay, with no one assigned."; Flow.at("remove");
    return Flow.ask("remove").then(function (yes) {
      Flow.at("list"); if (!yes) return; var was = cut(id); Flow.toast({ text: p.name + " no longer has access.", act: "Undo", then: function () { people = was; fresh = id; draw(); } });
    });
  }
  document.addEventListener("change", function (e) {
    var s = e.target.closest("[data-role]"); if (!s) return;
    var p = find(s.closest("[data-key]").dataset.key), was = p.role, to = s.value, name = s.options[s.selectedIndex].text.toLowerCase();
    if (was === "admin" && admins().length === 1 && p.state === "active") { s.value = was; Flow.at("last"); return Flow.ask("last").then(function () { Flow.at("list"); s.focus(); }); }
    p.role = to; Flow.at("role");
    Flow.send().then(function () { Flow.toast({ text: p.name + " is now " + (to === "admin" ? "an " : "a ") + name + ".", tone: "success", act: "Undo", then: function () { p.role = was; draw(); } }); },
      function () { p.role = was; s.value = was; Flow.toast({ text: "Couldn't change the role. Nothing changed.", tone: "danger" }); });
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"); if (!b) return; var act = b.dataset.act, row = b.closest("[data-key]"), id = row && row.dataset.key;
    if (act === "invite") invite();
    if (act === "roles") Flow.go("to/roles");
    if (act === "clear") { q.value = ""; draw(true); q.focus(); }
    if (act === "remove") remove(id);
    if (act === "cancel") { var was = cut(id); Flow.toast({ text: "Invite cancelled. The link no longer works.", act: "Undo", then: function () { people = was; draw(); } }); }
    if (act === "resend") { var done = Flow.busy(b, "Sending…"); Flow.send().then(function () { done(); find(id).state = "invited"; fresh = id; draw(); Flow.toast({ text: "New invite sent. It works for 7 days.", tone: "success" }); }, function () { done(); Flow.toast({ text: "Couldn't send it. Try again.", tone: "danger" }); }); }
  });
  q.addEventListener("input", function () { draw(true); if ($('[data-states="people"]').dataset.state === "none") Flow.at("none"); });
  function type(mail) { invite(); $("#invite-email").value = mail; $("form", form).requestSubmit($("button[value=save]", form)); }
  Flow.start({
    home: "list",
    reset: function (s) { people = SEED.map(add); if (s === "alone" || s === "invite") people = people.slice(0, 1); q.value = ""; document.documentElement.removeAttribute("data-readonly"); Flow.note("viewer"); Flow.view("people", true); draw(); },
    routes: { to: function (v, quiet) { show(v === "roles" ? "roles" : "people", quiet); } },
    scenes: {
      list: function () {}, alone: function () {}, invite: invite,
      pending: function () { people.push(add(["noor.haddad@fieldops.example", "noor.haddad@fieldops.example", "member", "invited"])); fresh = "noor.haddad@fieldops.example"; draw(); },
      role: function () { Flow.wait(400).then(function () { var s = $('[data-key="aiko.tanaka@fieldops.example"] [data-role]'); if (!s) return; s.value = "admin"; s.dispatchEvent(new Event("change", { bubbles: true })); }); },
      roles: function () { show("roles", true); }, remove: function () { remove("sam.ortiz@fieldops.example"); },
      last: function () { Flow.ask("last"); },
      expired: function () { people.splice(1, 0, add(["noor.haddad@fieldops.example", "noor.haddad@fieldops.example", "member", "expired"])); draw(); },
      full: function () { ["noor.haddad", "ivan.petrov", "grace.kim"].forEach(function (n) { people.push(add([n + "@fieldops.example", n + "@fieldops.example", "member", "invited"])); }); draw(); },
      exists: function () { type("marcus.lee@fieldops.example"); }, unsent: function () { Flow.fail = 1; type("noor.haddad@fieldops.example"); },
      none: function () { q.value = "Robin"; draw(); },
      viewer: function () { document.documentElement.setAttribute("data-readonly", ""); Flow.note("viewer", true); draw(); }
    }
  });
})();
