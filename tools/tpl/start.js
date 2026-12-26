(function () {
  /* What is typed stays in `kept` while the page is open. Send it to your server in send() to keep it for good. */
  var $ = Flow.$, all = Flow.all, STEPS = ["workspace", "team", "task", "done"], USED = ["harbour-crew", "acme", "northwind"], kept, at, own, rows;
  var val = function (id) { return $("#" + id).value.trim(); };
  function slug(t) { return t.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 30); }
  function initials(t) { return (t.match(/[\p{L}\p{N}]+/gu) || ["?"]).slice(0, 2).map(function (w) { return w[0].toUpperCase(); }).join(""); }
  function day(iso) { return new Date(iso + "T12:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" }); }

  function bar(view) { var i = view === "later" ? STEPS.indexOf(at) + 1 : STEPS.indexOf(view) + 1; all("[data-bar]").forEach(function (b) { b.hidden = +b.dataset.bar !== i; }); }
  function show(view, quiet) {
    if (view !== "later") at = view;
    return Flow.swap(function () {
      bar(view); Flow.view(view, true); Flow.at(view); see();
      $('[data-act="later"]').hidden = view === "later" || view === "done";
      if (!quiet) { var f = $('[data-view="' + view + '"] :is(input, h1)'); if (f.tagName === "H1") f.tabIndex = -1; f.focus({ preventScroll: true }); scrollTo(0, 0); }
    });
  }
  function see() {
    var name = val("ws-name") || "Your workspace"; all("[data-ws]").forEach(function (n) { n.textContent = name; });
    if (!$("[data-ini]")) return;
    $("[data-ini]").textContent = initials(name); $("[data-url]").textContent = "fieldops.example/" + (val("ws-url") || "…");
    var who = mates(), li = function (t, c) { var n = document.createElement("li"); n.textContent = t; if (c) n.className = c; return n; };
    Flow.put($("[data-team]"), [li("PN")].concat(who.map(function (m) { return li(initials(m.replace(/@.*/, "").replace(/[._-]/g, " "))); })));
    $("[data-task]").textContent = val("tk-name") || "Nothing yet"; $("[data-task]").classList.toggle("is-none", !val("tk-name"));
  }
  function mates() { return all(".tpl-mates input").map(function (i) { return i.value.trim(); }).filter(Boolean); }
  function work(f, text, then, where, bad) {
    var done = Flow.busy($('button[type="submit"]', f), text);
    Flow.send().then(function () { done(); Flow.note(where); then(); }, function () { done(); Flow.note(where, bad); });
  }
  function go(view) { Flow.go("to/" + view); }

  var does = {
    workspace: function (f) {
      var name = val("ws-name"), url = slug(val("ws-url")); $("#ws-url").value = url;
      if (!Flow.check([[$("#ws-name"), name ? "" : "Give your workspace a name."], [$("#ws-url"), url.length > 1 ? "" : "Use at least two letters or numbers."]])) return;
      work(f, "Checking…", function () {
        if (USED.indexOf(url) >= 0) { Flow.wrong($("#ws-url"), "This address is taken. " + url + "-hq is free."); $("#ws-url").focus(); return Flow.at("taken"); }
        go("team");
      }, "workspace", "We couldn't create the workspace. Try again.");
    },
    team: function (f) {
      var who = mates();
      if (!who.length) { Flow.wrong($("#mate-0"), "Add an email, or skip this for now."); return $("#mate-0").focus(); }
      if (!Flow.check(all(".tpl-mates input").map(function (i) { var v = i.value.trim(); return [i, !v || /^\S+@\S+\.\S+$/.test(v) ? "" : "This doesn't look like an email address."]; }))) return Flow.at("badmail");
      work(f, "Sending…", function () { kept.team = who.length; go("task"); }, "team", "The invites didn't go out. Nothing is lost: try again, or skip and invite people later.");
    },
    task: function (f) {
      if (!Flow.check([[$("#tk-name"), val("tk-name") ? "" : "Say what needs doing, or skip this for now."]])) return;
      work(f, "Finishing…", function () { kept.task = val("tk-name"); finish(); }, "task", "We couldn't add the task. Try again.");
    }
  };
  function finish() {
    var n = kept.team, bits = [n ? (n === 1 ? "1 invite sent" : n + " invites sent") : "No one invited yet", kept.task ? "“" + kept.task + "” is due " + day($("#tk-due").value) : "no tasks yet"];
    $("[data-recap]").textContent = bits.join(", ") + "." + (n && kept.task ? "" : " You can do the rest from your dashboard.");
    show("done");
  }
  document.addEventListener("submit", function (e) { var f = e.target.closest("[data-form]"); if (!f) return; e.preventDefault(); if (!$('[aria-busy="true"]', f)) does[f.dataset.form](f); });
  document.addEventListener("input", function (e) {
    if (e.target.id === "ws-url") own = !!e.target.value;
    if (e.target.id === "ws-name" && !own) { $("#ws-url").value = slug(e.target.value); Flow.wrong($("#ws-url")); }
    see();
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), act = b && b.dataset.act; if (!act) return;
    if (act === "skip") { if (at === "team") { kept.team = 0; go("task"); } else { kept.task = ""; finish(); } }
    if (act === "more") {
      var one = $(".tpl-who").cloneNode(true), i = $("input", one), n = ++rows; i.id = "mate-" + n; i.value = ""; $("label", one).htmlFor = i.id; $("label", one).textContent = "Email " + (n + 1);
      all(".tpl-wrong", one).forEach(function (w) { w.remove(); }); i.removeAttribute("aria-invalid"); i.removeAttribute("aria-describedby"); $(".tpl-mates").append(one); i.focus();
    }
    if (act === "later") { $("[data-left]").textContent = "You stopped at step " + (STEPS.indexOf(at) + 1) + " of 3. Everything you typed is still here."; show("later"); }
    if (act === "resume") show(at);
    if (act === "again") Flow.go("workspace");
    if (act === "enter") location.href = "dashboard.html";
  });
  function fill(o) { Object.keys(o).forEach(function (k) { $("#" + k).value = o[k]; }); own = !!$("#ws-url").value; see(); }
  function send(n) { var f = $('[data-form="' + n + '"]'); f.requestSubmit($('button[type="submit"]', f)); }
  var SOME = { "ws-name": "Pier Seven", "ws-url": "pier-seven" }, TEAM = { "mate-0": "marcus.lee@fieldops.example", "mate-1": "aiko.tanaka@fieldops.example" };
  Flow.start({
    home: "workspace",
    reset: function () {
      kept = { team: 0, task: "" }; own = false; rows = 2; all("form").forEach(function (f) { f.reset(); }); all("[aria-invalid]").forEach(function (i) { Flow.wrong(i); });
      all(".tpl-who").slice(3).forEach(function (n) { n.remove(); }); all("[data-note]").forEach(function (n) { n.hidden = true; }); $("#tk-due").value = "2026-03-18"; see();
    },
    routes: { to: function (v, quiet) { show(STEPS.indexOf(v) < 0 ? "workspace" : v, quiet); } },
    scenes: {
      workspace: function () { show("workspace", true); }, team: function () { fill(SOME); show("team", true); },
      task: function () { fill(SOME); fill(TEAM); kept.team = 2; show("task", true); },
      done: function () { fill(SOME); fill(TEAM); fill({ "tk-name": "Check the pump at dock 3" }); kept = { team: 2, task: "Check the pump at dock 3" }; finish(); },
      taken: function () { show("workspace", true); fill({ "ws-name": "Harbour Crew", "ws-url": "harbour-crew" }); send("workspace"); },
      badmail: function () { fill(SOME); fill({ "mate-0": "marcus.lee@fieldops.example", "mate-1": "aiko.tanaka@" }); show("team", true).then(function () { send("team"); }); },
      unsent: function () { fill(SOME); fill(TEAM); Flow.fail = 1; show("team", true).then(function () { send("team"); }); },
      skipped: function () { fill(SOME); finish(); },
      later: function () { fill(SOME); fill({ "mate-0": "marcus.lee@fieldops.example" }); at = "team"; $("[data-left]").textContent = "You stopped at step 2 of 3. Everything you typed is still here."; show("later", true); }
    }
  });
})();
