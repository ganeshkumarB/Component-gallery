(function () {
  /* Where your sign-in service goes: replace the Flow.send() calls. Until then any password of eight characters or
     more gets in, any six digits but 000000 are accepted, and dana.okafor@northwind.example is an address in use. */
  var $ = Flow.$, all = Flow.all, USED = "dana.okafor@northwind.example", me = "priya.nair@fieldops.example";
  var tries, email, next, clock, name;
  var form = function (n) { return $('[data-form="' + n + '"]'); }, val = function (id) { return $("#" + id).value.trim(); };
  function goodMail(v) { return !v ? "Enter your work email." : /^\S+@\S+\.\S+$/.test(v) ? "" : "This doesn't look like an email address."; }

  function show(view, quiet) {
    if (view === "code" && !email) view = "forgot";
    return Flow.swap(function () {
      Flow.view(view, true); Flow.at(view);
      if (view === "code") $("#code").value = "";
      if (!quiet) { var f = $('[data-view="' + view + '"] :is(input:not([type="checkbox"]), h1)'); if (f.tagName === "H1") f.tabIndex = -1; f.focus({ preventScroll: true }); scrollTo(0, 0); }
    });
  }
  function code(text, bad) {
    var m = $("#code-msg"); m.textContent = text; m.classList.toggle("tpl-bad", !!bad);
    if (bad) $("#code").setAttribute("aria-invalid", "true"); else $("#code").removeAttribute("aria-invalid");
  }
  function ask(to) {   /* send a code, then go to `to` once it is right */
    next = to; $('[data-view="code"] .tpl-sub').textContent = "We sent a 6-digit code to " + email + ".";
    code("It can take a minute to arrive."); wait(30);
  }
  function wait(s) {
    var b = $('[data-action="resend"]'); if (!b) return;
    b.setAttribute("data-cooldown", s); b.setAttribute("aria-disabled", "true"); b.textContent = (b.getAttribute("data-wait") || "Resend code in {t}").replace("{t}", "0:" + s);
  }
  function failed(where) { Flow.note(where, "We can't reach the server. Check your connection and try again."); }
  function work(f, text, then, where) {
    var b = $('button[type="submit"]', f), done = Flow.busy(b, text);
    return Flow.send().then(function () { done(); then(); }, function () { done(); failed(where); });
  }
  function lock() {
    var left = 900, w = $("[data-wait]"); clearInterval(clock); w.textContent = "15:00";
    clock = setInterval(function () { left--; w.textContent = Math.floor(left / 60) + ":" + ("0" + left % 60).slice(-2); if (left <= 0) { clearInterval(clock); tries = 0; show("signin", true); } }, 1000);
    return show("locked");
  }
  function welcome() { $("[data-hello]").textContent = "Signed in as " + (name || email) + "."; show("done"); }

  var does = {
    signin: function (f) {
      Flow.note("changed"); var p = $("#in-pass").value;
      if (!Flow.check([[$("#in-email"), goodMail(val("in-email"))], [$("#in-pass"), p ? "" : "Enter your password."]])) return;
      email = val("in-email");
      work(f, "Signing in…", function () {
        if (p.length >= 8) { tries = 0; Flow.note("signin"); name = ""; return welcome(); }
        tries++; if (tries >= 5) return lock();
        Flow.note("signin", "That email and password don't match." + (tries > 2 ? " " + (5 - tries) + (tries === 4 ? " try left." : " tries left.") : ""));
        $("#in-pass").value = ""; $("#in-pass").focus(); Flow.at("wrong");
      }, "signin");
    },
    signup: function (f) {
      var p = $("#up-pass").value, weak = p.length < 12 || !/\d/.test(p) || !/[a-z]/i.test(p);
      if (!Flow.check([[$("#up-name"), val("up-name") ? "" : "Enter your name."], [$("#up-email"), goodMail(val("up-email"))], [$("#up-pass"), weak ? "Use at least 12 characters, with a letter and a number." : ""]])) return;
      email = val("up-email"); name = val("up-name");
      work(f, "Creating…", function () {
        if (email === USED) { Flow.note("signup", "There's already an account for this email. Sign in instead, or reset your password."); $("#up-email").focus(); return Flow.at("taken"); }
        Flow.note("signup"); ask(welcome); show("code");
      }, "signup");
    },
    forgot: function (f) {
      if (!Flow.check([[$("#fo-email"), goodMail(val("fo-email"))]])) return;
      email = val("fo-email"); name = "";
      work(f, "Sending…", function () { Flow.note("forgot"); ask(function () { show("reset"); }); show("code"); }, "forgot");
    },
    code: function (f) {
      var v = val("code"); if (v.length < 6) { code("Enter all 6 digits.", true); return $("#code").focus(); }
      var b = $('button[type="submit"]', f), done = Flow.busy(b, "Checking…"); code("");
      Flow.send().then(function () { done(); if (v === "000000") { code("That code isn't right. Check the email and try again.", true); $("#code").select(); return Flow.at("badcode"); } next(); },
        function () { done(); code("We can't reach the server. Try again.", true); });
    },
    reset: function (f) {
      var p = $("#re-pass").value; if (!Flow.check([[$("#re-pass"), p.length < 12 || !/\d/.test(p) || !/[a-z]/i.test(p) ? "Use at least 12 characters, with a letter and a number." : ""]])) return;
      work(f, "Saving…", function () { Flow.note("reset"); $("#in-email").value = email; $("#in-pass").value = ""; Flow.note("changed", true); show("signin").then(function () { $("#in-pass").focus(); }); }, "reset");
    }
  };
  document.addEventListener("submit", function (e) { var f = e.target.closest("[data-form]"); if (!f) return; e.preventDefault(); if (!$('[aria-busy="true"]', f)) does[f.dataset.form](f); });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act], [data-action='resend']"); if (!b) return;
    if (b.dataset.action === "resend") { if (b.getAttribute("aria-disabled") === "true") return; code("A new code is on its way. The old one no longer works."); $("#code").value = ""; wait(30); return $("#code").focus(); }
    if (b.dataset.act === "forgot") { $("#fo-email").value = email; Flow.go("to/forgot"); }
    if (b.dataset.act === "enter") location.href = "dashboard.html";
    if (b.dataset.act === "out") Flow.go("to/signin");
  });

  function fill(o) { Object.keys(o).forEach(function (k) { $("#" + k).value = o[k]; $("#" + k).dispatchEvent(new Event("input", { bubbles: true })); }); }
  function send(n) { form(n).requestSubmit($('button[type="submit"]', form(n))); }
  Flow.start({
    home: "signin",
    reset: function () {
      tries = 0; email = me; name = ""; next = welcome; clearInterval(clock);
      all("form").forEach(function (f) { f.reset(); all("[aria-invalid]", f).forEach(function (i) { Flow.wrong(i); }); });
      all("[data-note]").forEach(function (n) { n.hidden = true; }); code("");
    },
    routes: { to: function (view, quiet) { show(view, quiet); } },
    scenes: {
      signin: function () { show("signin", true); }, signup: function () { show("signup", true); }, forgot: function () { show("forgot", true); },
      code: function () { ask(function () { show("reset"); }); show("code", true); }, reset: function () { show("reset", true); },
      done: function () { name = "Priya Nair"; welcome(); },
      busy: function () { show("signin", true); fill({ "in-email": me, "in-pass": "harbour lantern" }); Flow.busy($('button[type="submit"]', form("signin")), "Signing in…"); },
      wrong: function () { show("signin", true); tries = 2; fill({ "in-email": me, "in-pass": "guess" }); send("signin"); },
      locked: function () { lock(); },
      taken: function () { show("signup", true); fill({ "up-name": "Dana Okafor", "up-email": USED, "up-pass": "harbour lantern 42" }); send("signup"); },
      badcode: function () { ask(welcome); show("code", true).then(function () { $("#code").value = "000000"; send("code"); }); },
      expired: function () { ask(welcome); wait(0); var b = $('[data-action="resend"]'); b.removeAttribute("aria-disabled"); b.removeAttribute("data-cooldown"); b.textContent = b.getAttribute("data-ready") || "Resend code"; show("code", true).then(function () { $("#code").value = "482913"; code("This code has expired. Send a new one to carry on.", true); }); },
      offline: function () { Flow.offline = true; show("signin", true); fill({ "in-email": me, "in-pass": "harbour lantern" }); send("signin"); }
    }
  });
})();
