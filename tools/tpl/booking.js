(function () {
  var $ = Flow.$, all = Flow.all, map = $('[data-ug="seats"]'), form = $("[data-form]"), out = $('[data-dialog="out"] dialog'), time = $(".tpl-hold time"), HOLD = 480, held = false, paid, taken0 = all("input", map).filter(function (i) { return i.disabled; });
  function pounds(p) { return "£" + (p / 100).toFixed(2); }
  function picked() { return all("input:checked", map).map(function (i) { var p = +i.dataset.price; return { id: i.value, seat: "Row " + i.value[0] + ", seat " + i.value.slice(1), tier: p > 2000 ? "Front" : "Standard", price: pounds(p), p: p }; }); }
  function sum(l) { return l.reduce(function (a, x) { return a + x.p; }, 0); }
  function step(n) { all("[data-bar]").forEach(function (b) { b.hidden = +b.dataset.bar !== n; }); }
  function order() {
    var l = picked(); all("[data-lines]").forEach(function (u) { Flow.put(u, l.map(function (x) { return Flow.part("line", x); })); u.hidden = !l.length; }); all("[data-nolines]").forEach(function (n) { n.hidden = !!l.length; });
    all("[data-total]").forEach(function (t) { t.textContent = pounds(sum(l)); }); Flow.label($("button[type=submit]", form), "Pay " + pounds(sum(l))); return l;
  }
  function tick(ids) { all("input", map).forEach(function (i) { i.checked = ids.indexOf(i.value) >= 0; }); UGSeats.sync(map); order(); }
  function fail(text) { var f = $('[class$="__fail"]', map); $('[class$="__error"]', map).textContent = text || ""; f.hidden = !text; }

  /* the hold: a real moment, so the clock is right after a reload or in a sleeping tab. Ask your server for it */
  function hold(sec) { var d = new Date(Date.now() + sec * 1000); held = true; time.textContent = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }); time.dateTime = d.toISOString(); $('[data-act="extend"]').hidden = false; }
  document.addEventListener("countdownend", function () { if (!held || $('[data-view="order"]').hidden) return; ranOut(); });
  function ranOut() { held = false; if (out.open) return; Flow.at("timeout"); Flow.ask("out").then(function () { tick([]); seats(); }); }

  function seats(quiet) { return Flow.swap(function () { step(1); fail(); Flow.state("seats", "ready"); Flow.view("seats", quiet); order(); Flow.at(picked().length ? "chosen" : "look"); }); }
  function toPay(sec, quiet) { return Flow.swap(function () { step(2); order(); Flow.note("declined"); hold(sec || HOLD); Flow.view("order", quiet); Flow.at("pay"); }); }
  map.addEventListener("submit", function (e) {
    e.preventDefault(); if (!picked().length) { fail("Choose at least one seat."); return $("input:not(:disabled)", map).focus(); }
    var done = Flow.busy($('[class$="__book"]', map), "Holding…");
    Flow.send().then(function () { done(); if (held && $('[data-view="order"]').hidden && location.hash === "#pick") history.replaceState(null, "", "#look"); toPay(); }, function () {
      done(); var l = picked(), x = l[l.length - 1], i = $('input[value="' + x.id + '"]', map); i.checked = false; i.disabled = true; i.closest("label").className = taken0[0].closest("label").className; UGSeats.sync(map); order(); fail(x.seat + " has just been taken. Choose another one."); Flow.at("gone"); var n = $("input:not(:disabled)", map); if (n) n.focus();
    });
  });
  document.addEventListener("ug:seats", function () { fail(); var l = order(); Flow.at(l.length > 3 ? "limit" : l.length ? "chosen" : "look"); });

  /* use your payment provider's own card fields here: a real card number should never reach your server */
  var num = $("#bk-card"), exp = $("#bk-exp"), cvc = $("#bk-cvc"), who = $("#bk-name"), mail = $("#bk-mail");
  num.addEventListener("input", function () { if (num.selectionStart === num.value.length) num.value = num.value.replace(/\D/g, "").slice(0, 19).replace(/(.{4})(?=.)/g, "$1 "); });
  exp.addEventListener("input", function (e) { var v = exp.value.replace(/\D/g, "").slice(0, 4); if (e.inputType !== "deleteContentBackward" && exp.selectionStart === exp.value.length) exp.value = v.length > 1 ? v.slice(0, 2) + "/" + v.slice(2) : v; });
  form.addEventListener("submit", function (e) {
    e.preventDefault(); var n = num.value.replace(/\D/g, ""), m = +exp.value.slice(0, 2);
    if (!Flow.check([[who, who.value.trim() ? "" : "Enter your name."], [mail, /^\S+@\S+\.\S+$/.test(mail.value.trim()) ? "" : "Enter an email address, like name@company.com."], [num, n.length > 11 ? "" : "Check the card number."], [exp, /^\d\d\/\d\d$/.test(exp.value) && m > 0 && m < 13 ? "" : "Enter the date as MM/YY."], [cvc, /^\d{3,4}$/.test(cvc.value) ? "" : "Enter the 3 or 4 digits."]])) return;
    var done = Flow.busy($("button[type=submit]", form), "Paying…"); Flow.note("declined");
    Flow.send(0, 900).then(function () { done(); order(); ticket(); }, function () { done(); order(); Flow.note("declined", true); Flow.at("declined"); });
  });
  function ticket(quiet) {
    held = false; var rows = {}; picked().forEach(function (x) { (rows[x.id[0]] = rows[x.id[0]] || []).push(x.id.slice(1)); });
    paid = { name: who.value.trim(), seats: Object.keys(rows).map(function (r) { return "Row " + r + " · " + rows[r].join(", "); }).join("; "), ref: "NT7K-42QX" };
    return Flow.swap(function () { step(4); $("[data-mail]").textContent = mail.value.trim(); $("[data-ticket]").replaceChildren(Flow.part("ticket", paid)); Flow.view("ticket", quiet); Flow.at("ticket"); });
  }
  function fill() { who.value = "Maya Lindqvist"; mail.value = "maya@harbour.example"; num.value = "4242 4242 4242 4242"; exp.value = "09/27"; cvc.value = "123"; }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), act = b && b.dataset.act; if (!act) return;
    if (act === "drop") { var i = $('input[value="' + b.closest("li").dataset.key + '"]', map), box = b.closest(".tpl-cart"); i.checked = false; UGSeats.sync(map); var l = order(); Flow.say(i.value + " removed"); if (!l.length && !$('[data-view="order"]').hidden) { held = false; Flow.toast({ text: "No seats left in your order." }); return seats(); } var n = $("[data-act=drop]", box); if (n) n.focus(); else $("input:not(:disabled)", map).focus(); }
    if (act === "extend") { hold(HOLD); b.hidden = true; Flow.toast({ text: "You have 8 more minutes.", tone: "success" }); $("#bk-name").focus(); }
    if (act === "wallet") Flow.toast({ text: "Added to your wallet.", tone: "success" }); if (act === "download") Flow.toast({ text: "Downloading the ticket." });
    if (act === "again") { tick([]); form.reset(); seats(); } if (act === "waitlist") { b.disabled = true; Flow.toast({ text: "We’ll tell you if seats come back.", tone: "success" }); }
    if (act === "retry") { Flow.state("seats", "loading"); Flow.send().then(function () { seats(); }); }
  });
  Flow.start({
    home: "look",
    reset: function () { held = false; all("input", map).forEach(function (i) { var t = taken0.indexOf(i) >= 0; if (i.disabled && !t) { i.disabled = false; i.closest("label").classList.remove.apply(i.closest("label").classList, Array.prototype.filter.call(i.closest("label").classList, function (c) { return /--taken/.test(c); })); } }); form.reset(); all("input", form).forEach(function (i) { Flow.wrong(i); }); fail(); Flow.note("declined"); step(1); Flow.state("seats", "ready"); Flow.view("seats", true); tick([]); scrollTo(0, 0); },
    routes: { pick: function (x, quiet) { held = false; seats(quiet); } },
    scenes: {
      look: function () {}, chosen: function () { tick(["C4", "C5"]); }, pay: function () { tick(["C4", "C5"]); toPay(0, true); }, ticket: function () { tick(["C4", "C5"]); fill(); ticket(true); },
      gone: function () { tick(["C4", "C5"]); Flow.fail = 1; map.requestSubmit(); }, limit: function () { tick(["C3", "C4", "C5", "C6"]); Flow.wait(60).then(function () { UGSeats.sync(map); }); }, lastminute: function () { tick(["C4", "C5"]); fill(); toPay(52, true); },
      timeout: function () { tick(["C4", "C5"]); toPay(0, true).then(ranOut); }, declined: function () { tick(["C4", "C5"]); fill(); toPay(0, true).then(function () { Flow.fail = 1; form.requestSubmit(); }); },
      soldout: function () { Flow.state("seats", "soldout"); }, loading: function () { Flow.state("seats", "loading"); }, error: function () { Flow.state("seats", "error"); }
    }
  });
})();
