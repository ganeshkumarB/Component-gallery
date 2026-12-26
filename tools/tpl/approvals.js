(function () {
  var $ = Flow.$, all = Flow.all, main = $("#main"), one = main.dataset.layout === "one", LIMIT = 5000, items, open, box = "wait", ask = $('[data-dialog="ask"] dialog'), no = $('[data-dialog="no"] dialog'), n = 0;
  var SEED = [["PO-20421", "Two spare pumps", 1840, "Marcus Lee", "Harbour Supply", "$6,200 left this quarter", "Friday 20 March", "The pump at dock 3 failed twice this week. With two spares a crew can swap one in an hour instead of waiting for parts.", "wait", "25 min ago"],
    ["PO-20420", "Van service, crew 2", 620, "Aiko Tanaka", "Linden Motors", "$2,100 left this month", "Monday 23 March", "It's 900 km past its service. The brakes were noted at the last check.", "wait", "2 h ago"],
    ["PO-20418", "Winter jackets for 6", 1260, "Sam Ortiz", "Northline Workwear", "$1,900 left this quarter", "1 April", "Six of ours are more than three years old and two no longer close.", "wait", "Yesterday"],
    ["PO-20415", "Tablet for the front desk", 480, "You", "Port Linden Computers", "$900 left this quarter", "31 March", "The old one no longer gets updates.", "sent", "Yesterday"],
    ["PO-20409", "Ladder rack", 390, "Lena Fischer", "Linden Motors", "$2,600 left this month", "12 March", "Crew 1 carries two ladders now.", "approved", "Last week"],
    ["PO-20402", "Second coffee machine", 1150, "Theo Grant", "Bean & Co", "$300 left this quarter", "10 March", "There's a queue at 08:30.", "rejected", "Last week"]];
  function make(r) {
    var x = { id: r[0], name: r[1], sum: r[2], from: r[3], supplier: r[4], budget: r[5], by: r[6], why: r[7], state: r[8], log: [{ t: "made", who: r[3], when: r[9] }] };
    if (x.state === "approved") x.log.push({ t: "changed", who: "You", field: "Status", old: "Waiting", new: "Approved", when: "Last week" });
    if (x.state === "rejected") x.log.push({ t: "changed", who: "You", field: "Status", old: "Waiting", new: "Rejected", when: "Last week" }, { t: "said", who: "You", text: "Over budget this quarter. Ask again in April.", when: "Last week" });
    return x;
  }
  function money(v) { return v.toLocaleString("en-US", { style: "currency", currency: "USD", minimumFractionDigits: v % 1 ? 2 : 0 }); }
  function find(id) { return items.filter(function (x) { return x.id === id; })[0]; }
  function inBox(x) { return box === "done" ? x.state === "approved" || x.state === "rejected" : x.state === box; }
  function data(x) { return { id: x.id, name: x.name, text: x.from + " · " + (x.state === "wait" || x.state === "sent" ? x.log[0].when : x.state === "approved" ? "Approved" : "Rejected"), amount: money(x.sum), why: x.why, from: x.from, supplier: x.supplier || "Not chosen yet", budget: x.budget, by: x.by }; }

  function draw() {
    var hits = items.filter(inBox), wait = items.filter(function (x) { return x.state === "wait"; }).length;
    $("[data-sum]").textContent = wait ? wait + (wait === 1 ? " needs" : " need") + " your answer" : "You're all caught up";
    if (!one) { var b = $("[data-rows]"); Flow.glide(b, function () { Flow.put(b, hits.map(function (x) { var r = Flow.part("row", data(x)); if (x.id === open) $("a", r).setAttribute("aria-current", "true"); return r; })); }); }
    Flow.state("list", hits.length ? "ready" : box === "sent" ? "nothing" : "empty");
    return hits;
  }
  function paint(extra) {
    var x = find(open), b = $("[data-detail]"); if (!x) return b.replaceChildren();
    var d = Flow.part("detail", data(x)), notes = $("[data-notes]", d), say = function (kind, text) { var p = Flow.part("why-" + kind); $('[class$="__text"]', p).textContent = text; notes.append(p); };
    $("[data-badge]", d).replaceWith(Flow.part("badge-" + x.state));
    if (x.state !== "wait") $("[data-decide]", d).remove();
    else if (x.sum > LIMIT) { say("over", "This is over your " + money(LIMIT) + " limit. Your approval sends it on to Lena Fischer, who decides."); $('[data-act="approve"] [class$="__label"]', d).textContent = "Approve and send on"; }
    if (extra) say("decided", extra);
    Flow.put($("[data-events]", d), x.log.map(function (e, i) { return Flow.part("event-" + e.t, Object.assign({ key: "e" + i }, e)); }).reverse());
    b.replaceChildren(d);
  }
  function show(id, quiet, extra) {
    open = id; var x = find(id); if (x && !inBox(x)) pick(x.state === "wait" || x.state === "sent" ? x.state : "done");
    return Flow.swap(function () { if (!one) main.setAttribute("data-open", ""); paint(extra); draw(); if (!quiet) { var h = $("[data-detail] .tpl-title"); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } } });
  }
  function pick(v) { box = v; $('.tpl-find input[value="' + v + '"]').checked = true; }
  function go(v, quiet) { pick(v); var h = items.filter(inBox); open = h[0] ? h[0].id : ""; return Flow.swap(function () { main.removeAttribute("data-open"); paint(); draw(); Flow.at(v === "wait" ? (open ? "list" : "empty") : v === "sent" ? "sent" : "history"); }); }

  function decide(x, to, why) {
    var was = { state: x.state, log: x.log.slice() }, big = x.sum > LIMIT && to === "approved", next = items.filter(inBox), at = next.indexOf(x), then = next[at + 1] || next[at - 1];
    x.state = big ? "sent" : to; x.log.push({ t: "changed", who: "You", field: "Status", old: "Waiting", new: big ? "Sent to Lena Fischer" : to === "approved" ? "Approved" : "Rejected", when: "Just now" });
    if (why) x.log.push({ t: "said", who: "You", text: why, when: "Just now" });
    open = then ? then.id : ""; Flow.swap(function () { if (!one && !then) main.removeAttribute("data-open"); paint(); draw(); });
    Flow.toast({ text: x.name + (big ? " sent to Lena Fischer." : to === "approved" ? " approved. " + x.from + " has been told." : " rejected. " + x.from + " has been told why."), tone: to === "approved" ? "success" : "neutral", act: "Undo", then: function () { x.state = was.state; x.log = was.log; open = x.id; pick("wait"); Flow.swap(function () { paint(); draw(); }); } });
  }
  function reject() { $("form", no).reset(); Flow.wrong($("#no-why")); $("[data-failed]", no).hidden = true; no.showModal(); $("#no-why").focus(); Flow.at("reject"); }
  $("form", no).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") { no.close(); return Flow.at("list"); }
    var why = $("#no-why").value.trim(); if (!Flow.check([[$("#no-why"), why ? "" : "Say why, so they know what to change."]])) return Flow.at("reason");
    send(no, "Rejecting…", function () { decide(find(open), "rejected", why); });
  });
  function send(g, text, then) {
    var done = Flow.busy($("button[value=save]", g), text), bad = $("[data-failed]", g); bad.hidden = true;
    Flow.send().then(function () { done(); g.close(); then(); }, function () { done(); bad.textContent = "Couldn't send. What you typed is still here, so you can try again."; bad.hidden = false; Flow.at("failed"); });
  }
  function fresh() { $("form", ask).reset(); all("input, textarea", ask).forEach(function (i) { Flow.wrong(i); }); $("[data-failed]", ask).hidden = true; ask.showModal(); $("#ask-name").focus(); Flow.at("ask"); }
  $("form", ask).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") { ask.close(); return Flow.at("list"); }
    var v = function (k) { return $("#ask-" + k).value.trim(); }, sum = parseFloat(v("amount").replace(/[$,\s]/g, ""));
    if (!Flow.check([[$("#ask-name"), v("name") ? "" : "Say what you need."], [$("#ask-amount"), sum > 0 ? "" : "Enter an amount above zero."], [$("#ask-why"), v("why") ? "" : "One sentence is enough."]])) return;
    send(ask, "Sending…", function () { var x = make(["PO-" + (20422 + n++), v("name"), sum, "You", v("supplier"), "Checked by Lena Fischer", "As soon as possible", v("why"), "sent", "Just now"]); items.unshift(x); go("sent").then(function () { show(x.id, true); Flow.at("sent"); }); Flow.toast({ text: "Sent to Lena Fischer. You'll get an email with the answer.", tone: "success" }); });
  });

  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), act = b && b.dataset.act, x = find(open); if (!act) return;
    if (act === "new") fresh();
    if (act === "reject") reject();
    if (act === "skip") { var h = items.filter(inBox); show(h[(h.indexOf(x) + 1) % h.length].id); }
    if (act === "approve") {
      if (x.taken) { x.taken = false; x.state = "approved"; x.log.push({ t: "changed", who: "Lena Fischer", field: "Status", old: "Waiting", new: "Approved", when: "2 min ago" }); Flow.at("decided"); return Flow.swap(function () { pick("done"); paint("Lena Fischer approved this 2 minutes ago, so your answer wasn't needed."); draw(); }); }
      var done = Flow.busy(b, "Approving…"); Flow.at("approve"); Flow.send().then(function () { done(); decide(x, "approved"); }, function () { done(); Flow.toast({ text: "Couldn't send your answer. Try again.", tone: "danger" }); });
    }
    if (act === "retry") { Flow.state("list", "loading"); Flow.send().then(function () { go("wait"); }); }
  });
  document.addEventListener("change", function (e) { if (e.target.type === "radio" && e.target.closest(".tpl-find")) { go(e.target.value); Flow.say(items.filter(inBox).length + " requests"); } });
  function type(o) { Object.keys(o).forEach(function (k) { $("#ask-" + k).value = o[k]; }); }
  Flow.start({
    home: "list",
    reset: function () { items = SEED.map(make); main.removeAttribute("data-open"); go("wait", true); },
    routes: { all: function () { main.removeAttribute("data-open"); draw(); var a = $('a[href="#item/' + open + '"]'); if (a) a.focus(); Flow.at("list"); }, item: function (id, quiet) { show(id, quiet); } },
    scenes: {
      list: function () {}, ask: fresh, sent: function () { go("sent", true); }, history: function () { go("done", true); },
      approve: function () { Flow.wait(500).then(function () { var b = $('[data-act="approve"]'); if (b) b.click(); }); },
      reject: reject, reason: function () { reject(); $("form", no).requestSubmit($("button[value=save]", no)); },
      empty: function () { items = items.filter(function (x) { return x.state !== "wait"; }); go("wait", true); },
      decided: function () { find("PO-20421").taken = true; Flow.wait(500).then(function () { var b = $('[data-act="approve"]'); if (b) b.click(); }); },
      over: function () { find("PO-20421").sum = 8400; find("PO-20421").name = "New compressor"; show("PO-20421", true); },
      failed: function () { fresh(); type({ name: "Two spare pumps", amount: "1840", supplier: "Harbour Supply", why: "The one at dock 3 failed twice this week." }); Flow.fail = 1; $("form", ask).requestSubmit($("button[value=save]", ask)); },
      loading: function () { Flow.state("list", "loading"); if (!one) $("[data-detail]").replaceChildren(); }, error: function () { Flow.state("list", "error"); if (!one) $("[data-detail]").replaceChildren(); }
    }
  });
})();
