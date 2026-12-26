(function () {
  var $ = Flow.$, all = Flow.all, card = $('[data-dialog="card"] dialog'), stop = $('[data-dialog="stop"] dialog'), PEOPLE = 8, LEFT = 15 / 31, plan, year, ends, due, pay, bills, want, next = "";
  var PLANS = { free: ["Starter", 0, 0], team: ["Team", 24, 20], business: ["Business", 48, 40] }, ORDER = ["free", "team", "business"];
  function $$(n) { return "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function price(p, y) { return y ? PLANS[p][2] * 12 * PEOPLE : PLANS[p][1] * PEOPLE; }
  function cents(n) { return Math.round(n * 100) / 100; }
  function every(y) { return y ? "a year" : "a month"; }

  function draw() {
    var free = plan === "free", sum = price(plan, year), when = year ? "17 March 2027" : "1 April";
    $("[data-plan-name]").textContent = PLANS[plan][0]; $("[data-price]").textContent = free ? "$0" : "$" + sum.toLocaleString("en-US"); $("[data-per]").textContent = free ? "for up to 3 people" : every(year) + " for " + PEOPLE + " people";
    $("[data-next]").textContent = free ? "Move up when your team grows." : ends ? "Ends on " + when + ". You won’t be charged again." : due ? "Payment overdue since 1 March." : "Next payment on " + when + ".";
    all("[data-paid]").forEach(function (x) { x.hidden = free; }); $('[data-act="yearly"]').hidden = year || ends || plan !== "team"; $('[data-act="cancel"]').hidden = !!ends;
    all("[data-card]").forEach(function (x) { x.textContent = pay[0] + " ending " + pay[1] + ", expires " + pay[2]; });
    Flow.note("due", due); Flow.note("ends", ends ? PLANS[plan][0] + " stays on until " + when + ". After that you move to Starter and nothing is deleted." : false);
    Flow.put($("[data-rows]"), bills.map(function (b) { var r = Flow.part("row", b); $("[data-status]", r).replaceChildren(Flow.part(b.ok ? "tag-paid" : "tag-failed")); return r; }));
    Flow.state("bills", bills.length ? "some" : "none"); Flow.state("home", "ready");
  }
  function home(quiet) { return Flow.swap(function () { draw(); Flow.view("home", quiet); }); }
  function choose(quiet) { return Flow.swap(function () { Flow.state("plans", plan); Flow.view("plans", quiet); Flow.at("choose"); }); }

  /* what it costs today: the new plan, less what is left of the old one */
  function check(p, y, quiet) {
    want = { plan: p, year: y }; var up = ORDER.indexOf(p) > ORDER.indexOf(plan) || (y && !year), name = PLANS[p][0], full = price(p, y), back = year ? 0 : cents(price(plan, false) * LEFT), first = y ? full : cents(full * LEFT), rows, now;
    if (up) { now = Math.max(0, first - back); rows = [{ name: name + ", " + PEOPLE + " people", why: y ? "17 March 2026 to 16 March 2027" : "17 to 31 March", amount: $$(first) }]; if (back) rows.push({ name: "Unused " + PLANS[plan][0], why: "Rest of March", amount: "−" + $$(back) }); }
    else { now = 0; rows = [{ name: name + ", " + PEOPLE + " people", why: "Starts on " + (year ? "17 March 2027" : "1 April"), amount: $$(full) }]; }
    want.now = now; want.up = up; rows.push({ name: "To pay today", why: up ? (y ? "Then " + $$(full) + " every March" : "Then " + $$(full) + " a month from 1 April") : "You keep " + PLANS[plan][0] + " until then", amount: $$(now) });
    return Flow.swap(function () {
      $("[data-check-title]").textContent = p === plan ? "Pay for " + name + " yearly" : "Move to " + name; Flow.put($("[data-sums]"), rows.map(function (r) { return Flow.part("sum", r); }));
      Flow.note("declined"); Flow.label($('[data-act="confirm"]'), now ? "Pay " + $$(now) : "Move to " + name); Flow.view("check", quiet); Flow.at("review");
    });
  }
  function confirm() {
    var done = Flow.busy($('[data-act="confirm"]'), want.now ? "Paying…" : "Saving…"); Flow.note("declined");
    return Flow.send(0, 900).then(function () {
      var w = want, name = PLANS[w.plan][0]; done(); if (w.now) bills.unshift({ id: "B-0" + (319 + bills.length - 3), date: "17 Mar 2026", what: name + (w.year ? ", 12 months" : ", rest of March"), amount: $$(w.now), qty: PEOPLE, unit: $$(w.now / PEOPLE), ok: true });
      if (w.up) { plan = w.plan; year = w.year; ends = false; } next = "changed"; Flow.go("all"); Flow.toast({ text: w.up ? "You’re on " + name + "." : name + " starts on " + (year ? "17 March 2027." : "1 April."), tone: "success" });
    }, function () { done(); Flow.note("declined", true); Flow.at("declined"); });
  }
  function bill(id, quiet) { var b = bills.filter(function (x) { return x.id === id; })[0]; if (!b) return Flow.go("all"); return Flow.swap(function () { $("[data-inv-title]").textContent = "Invoice " + b.id; $("[data-paper]").replaceChildren(Flow.part(b.ok ? "paper-paid" : "paper-failed", Object.assign({ card: pay[0] + " " + pay[1] }, b))); Flow.view("inv", quiet); Flow.at("invoice"); }); }

  /* the card. Use your payment provider's own fields here: a real card number should never reach your server */
  var num = $("#card-number"), exp = $("#card-exp"), cvc = $("#card-cvc");
  num.addEventListener("input", function () { var p = num.selectionStart === num.value.length, v = num.value.replace(/\D/g, "").slice(0, 19).replace(/(.{4})(?=.)/g, "$1 "); if (p) num.value = v; });
  exp.addEventListener("input", function (e) { var v = exp.value.replace(/\D/g, "").slice(0, 4); if (e.inputType !== "deleteContentBackward" && exp.selectionStart === exp.value.length) exp.value = v.length > 1 ? v.slice(0, 2) + "/" + v.slice(2) : v; });
  function luhn(v) { var s = 0, i; for (i = 0; i < v.length; i++) { var d = +v[v.length - 1 - i]; if (i % 2) { d *= 2; if (d > 9) d -= 9; } s += d; } return v.length > 11 && s % 10 === 0; }
  function openCard() { $("form", card).reset(); all("input", card).forEach(function (i) { Flow.wrong(i); }); $("[data-failed]", card).hidden = true; card.showModal(); $("#card-name").focus(); Flow.at("newcard"); }
  $("form", card).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") return card.close();
    var n = num.value.replace(/\D/g, ""), m = +exp.value.slice(0, 2), y = +exp.value.slice(3), old = y < 26 || (y === 26 && m < 3);
    if (!Flow.check([[$("#card-name"), $("#card-name").value.trim() ? "" : "Enter the name on the card."], [num, luhn(n) ? "" : "Check the card number."], [exp, !/^\d\d\/\d\d$/.test(exp.value) || m < 1 || m > 12 ? "Enter the date as MM/YY." : old ? "This card has expired." : ""], [cvc, /^\d{3,4}$/.test(cvc.value) ? "" : "Enter the 3 or 4 digits."]])) return;
    var done = Flow.busy($("button[value=save]", card), "Saving…");
    Flow.send().then(function () { done(); pay = [n[0] === "5" ? "Mastercard" : n[0] === "3" ? "Amex" : n[0] === "4" ? "Visa" : "Card", n.slice(-4), exp.value]; card.close(); draw(); Flow.note("declined"); Flow.toast({ text: "Card saved.", tone: "success" }); }, function () { done(); var f = $("[data-failed]", card); f.textContent = "Couldn’t save the card. Try again."; f.hidden = false; });
  });

  document.addEventListener("click", function (e) {
    var b = e.target.closest("button"), act = b && b.dataset.act, p = b && b.dataset.plan; if (!b) return;
    if (p) { var y = !!$('[data-when="' + plan + '"] input[value="year"]').checked; if (p === "free") return tooSmall(); return check(p, y); }
    if (act === "plans") Flow.go("pick"); if (act === "yearly") check(plan, true); if (act === "confirm") confirm(); if (act === "card") openCard();
    if (act === "pdf") Flow.toast({ text: "Downloading the PDF." });
    if (act === "cancel") leave();
    if (act === "resume") { ends = false; draw(); Flow.at("home"); Flow.toast({ text: "Good, nothing changes. " + PLANS[plan][0] + " carries on.", tone: "success" }); }
    if (act === "paynow") { var done = Flow.busy(b, "Paying…"); Flow.send(0, 900).then(function () { done(); due = false; bills[0].ok = true; draw(); Flow.at("home"); Flow.toast({ text: "Paid. Thank you.", tone: "success" }); }, function () { done(); Flow.toast({ text: "Your bank said no again. Try another card.", tone: "danger", act: "Change card", then: openCard }); }); }
  });
  function tooSmall() { Flow.at("toosmall"); Flow.ask("small").then(function (ok) { if (ok) location.href = "team.html"; }); }
  function leave() {
    $('[class$="__text"]', stop).textContent = "You keep " + PLANS[plan][0] + " until " + (year ? "17 March 2027" : "1 April") + ". Then you move to Starter. Nothing is deleted, and you can change your mind any time."; Flow.at("cancel");
    Flow.ask("stop").then(function (ok) { if (!ok) return Flow.at("home"); Flow.send(0, 500).then(function () { ends = true; draw(); Flow.at("ending"); }, function () { Flow.toast({ text: "Couldn’t cancel. Your plan is unchanged.", tone: "danger", act: "Try again", then: leave }); }); });
  }
  function start(p) { plan = p; bills = p === "free" ? [] : [["B-0318", "1 Mar 2026", 8], ["B-0305", "1 Feb 2026", 8], ["B-0291", "1 Jan 2026", 7]].map(function (x) { return { id: x[0], date: x[1], what: "Team, 1 month", amount: $$(x[2] * 24), qty: x[2], unit: "$24.00", ok: true }; }); }
  Flow.start({
    home: "home",
    reset: function (s) { year = ends = due = false; pay = ["Visa", "4242", "09/27"]; start(s === "free" ? "free" : "team"); if (s === "overdue") { due = true; bills[0].ok = false; } if (s === "ending") ends = true; all('.tpl-plans input[value="month"]').forEach(function (i) { i.checked = true; }); Flow.note("declined"); draw(); Flow.view("home", true); scrollTo(0, 0); },
    routes: { all: function (x, quiet) { home(quiet).then(function () { Flow.at(next || "home"); next = ""; }); }, pick: function (x, quiet) { choose(quiet); }, inv: bill },
    scenes: {
      home: function () {}, free: function () {}, choose: function () { choose(true); }, review: function () { check("business", false, true); }, changed: function () { check("business", false, true).then(confirm); },
      invoice: function () { bill("B-0318", true); }, newcard: openCard, declined: function () { check("business", false, true).then(function () { Flow.fail = 1; confirm(); }); }, overdue: function () {},
      toosmall: function () { choose(true).then(tooSmall); }, cancel: leave, ending: function () {}, loading: function () { Flow.state("home", "loading"); }
    }
  });
})();
