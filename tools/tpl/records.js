(function () {
  var $ = Flow.$, all = Flow.all, main = $("#main"), split = main.dataset.layout === "split", TODAY = "2026-03-17", PER = 8;
  var SEED = [
    [2058, "Northwind Traders", "2026-04-02", 1240, 0, "ap@northwind.example"], [2057, "Halcyon Health", "2026-04-01", 860, 0, "billing@halcyon.example"],
    [2056, "Meridian Labs", "2026-03-31", 2640, 0, "accounts@meridian.example"], [2055, "Juniper Foods", "2026-03-30", 2115, 0, "finance@juniper.example"],
    [2054, "Acme Logistics", "2026-03-28", 312.5, 0, "ap@acme.example"], [2053, "Elm Court School", "2026-03-24", 1480, 1, "office@elmcourt.example"],
    [2052, "Harbour Hotel", "2026-03-22", 3975, 1, "accounts@harbour.example"], [2051, "Pine Street Dental", "2026-03-20", 540, 0, "hello@pinestreet.example"],
    [2050, "Cobalt Gym", "2026-03-14", 725, 0, "desk@cobalt.example"], [2049, "Bluebird Studio", "2026-03-12", 4980, 0, "money@bluebird.example"],
    [2048, "Harbour Hotel", "2026-03-10", 1190, 1, "accounts@harbour.example"], [2047, "Juniper Foods", "2026-03-09", 2300, 1, "finance@juniper.example"],
    [2046, "Meridian Labs", "2026-03-06", 640, 1, "accounts@meridian.example"], [2045, "Oak & Vine", "2026-03-04", 1875, 0, "books@oakvine.example"],
    [2044, "Halcyon Health", "2026-03-03", 860, 1, "billing@halcyon.example"], [2043, "Northwind Traders", "2026-03-02", 1240, 1, "ap@northwind.example"],
    [2042, "Acme Logistics", "2026-02-27", 990, 1, "ap@acme.example"], [2041, "Cobalt Gym", "2026-02-25", 725, 1, "desk@cobalt.example"]];
  var items, picked, page, sort, open, editing, first = "INV-2049", note = 0;
  var form = $('[data-dialog="invoice"] dialog'), field = function (n) { return $("#invoice-" + n); }, failed = $("[data-failed]", form);

  function money(n) { return n.toLocaleString("en-US", { style: "currency", currency: "USD" }); }
  function day(iso) { return new Date(iso + "T12:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }); }
  function status(x) { return x.paid ? "paid" : x.due < TODAY ? "overdue" : "due"; }
  function words(x) { return x.paid ? "Paid" : (status(x) === "overdue" ? "Late since " : "Due ") + day(x.due).replace(/ \d{4}$/, ""); }
  function find(id) { return items.filter(function (x) { return x.id === id; })[0]; }
  function make(r) {
    return { id: "INV-" + r[0], customer: r[1], due: r[2], amount: r[3], paid: !!r[4], contact: r[5], po: "PO-" + (r[0] * 7 % 9000 + 1000),
      log: [{ t: "made", who: "Priya Nair", when: "2 weeks ago" }].concat(r[4] ? [{ t: "changed", who: "Priya Nair", field: "Status", old: "Due", new: "Paid", when: "3 days ago" }] : []) };
  }
  function data(x) {
    return { id: x.id, customer: x.customer, due: day(x.due), dueWords: words(x), amount: money(x.amount), contact: x.contact || "Not set", po: x.po,
      initials: x.customer.replace(/[^A-Za-z ]/g, "").split(/\s+/).slice(0, 2).map(function (w) { return w[0]; }).join("").toUpperCase() };
  }

  /* ---- the list ---- */
  function matches() {
    var q = $(".tpl-find input[type=search]").value.trim().toLowerCase(), on = ($(".tpl-find input[type=radio]:checked") || {}).value || "all";
    return items.filter(function (x) { return (on === "all" || status(x) === on) && (!q || (x.customer + " " + x.id).toLowerCase().indexOf(q) >= 0); })
      .sort(function (a, b) { var k = sort[0], r = a[k] < b[k] ? -1 : a[k] > b[k] ? 1 : a.id < b.id ? -1 : 1; return r * sort[1]; });
  }
  function draw(told) {
    var hits = matches(), pages = Math.max(1, Math.ceil(hits.length / PER)); page = Math.min(page, pages);
    var part = hits.slice((page - 1) * PER, page * PER), box = $("[data-rows]"), owed = items.reduce(function (n, x) { return n + (x.paid ? 0 : x.amount); }, 0);
    Flow.glide(box, function () { Flow.put(box, part.map(function (x) {
      var n = Flow.part("row-" + status(x), data(x)), c = $("input[type=checkbox]", n), a = $("a", n);
      if (c) c.checked = picked.has(x.id);
      if (split && open === x.id) a.setAttribute("aria-current", "true");
      return n;
    })); });
    $("[data-range]").textContent = hits.length ? ((page - 1) * PER + 1) + "–" + ((page - 1) * PER + part.length) + " of " + hits.length : "";
    turn("prev", page > 1); turn("next", page < pages);
    $("[data-sum]").textContent = items.length ? items.length + (items.length === 1 ? " invoice · " : " invoices · ") + money(owed) + " to come" : "";
    all("[data-some]").forEach(function (n) { n.hidden = !items.length; });
    Flow.state("list", !items.length ? "empty" : hits.length ? "ready" : "none");
    if (told) Flow.say(hits.length === 1 ? "1 invoice" : hits.length + " invoices");
    bar();
  }
  function turn(act, on) { $('[data-act="' + act + '"]').disabled = !on; }
  function bar() {
    var b = $("[data-bulk]"); if (!b) return;
    var was = b.hidden; b.hidden = !picked.size;
    $('[class$="__count"]', b).textContent = picked.size + " selected";
    if (was && picked.size && b.animate && !matchMedia("(prefers-reduced-motion: reduce)").matches) b.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 180, easing: "ease-out" });
    var top = $("thead input[type=checkbox]"), on = all("[data-rows] input[type=checkbox]"), n = on.filter(function (c) { return c.checked; }).length;
    if (top) { top.checked = !!n && n === on.length; top.indeterminate = !!n && n < on.length; }
  }
  function heads() {
    all("thead th").forEach(function (th) {
      var k = { Customer: "customer", Due: "due", Amount: "amount" }[th.textContent.trim()];
      if (k && k === sort[0]) th.setAttribute("aria-sort", sort[1] > 0 ? "ascending" : "descending"); else th.removeAttribute("aria-sort");
    });
  }
  function load() {
    Flow.state("list", "loading");
    return Flow.send().then(function () { draw(); }, function () { Flow.state("list", "error"); });
  }

  /* ---- one invoice ---- */
  function paint() {
    var x = find(open), box = $("[data-detail]");
    if (!x) return Flow.put(box, Flow.part(open ? "gone" : "gone"));
    var n = Flow.part("detail", data(x));
    $("[data-badge]", n).replaceWith(Flow.part("badge-" + status(x)));
    if (x.paid) $('[data-act="paid"]', n).remove();
    Flow.put($("[data-events]", n), x.log.map(event).reverse());
    Flow.put(box, n);
  }
  function event(e, i) { return Flow.part("event-" + e.t, Object.assign({ key: "e" + i }, e)); }
  function show(id, quiet) {
    open = id;
    return Flow.swap(function () {
      paint();
      if (split) { main.setAttribute("data-open", ""); all("[data-rows] a").forEach(function (a) { if (a.hash === "#invoice/" + id) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); }); if (!quiet) { var h = $("[data-detail] :is(.tpl-title, h1)"); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } } }
      else Flow.view("detail", quiet);
      Flow.at(find(id) ? "detail" : "gone");
    });
  }
  function list(quiet) {
    var back = open;
    return Flow.swap(function () {
      if (split) main.removeAttribute("data-open"); else { open = ""; Flow.view("list", true); }
      draw(); Flow.at(items.length ? "list" : "empty");
      if (!quiet) { var a = back && $('a[href="#invoice/' + back + '"]'); (a || $("#main")).focus({ preventScroll: !a }); }
    });
  }

  /* ---- adding and changing ---- */
  function edit(x) {
    editing = x || null; failed.hidden = true;
    $('[class$="__title"]', form).textContent = x ? "Edit " + x.id : "New invoice";
    $("button[value=save]", form).textContent = x ? "Save changes" : "Save invoice";
    field("customer").value = x ? x.customer : ""; field("amount").value = x ? x.amount : ""; field("due").value = x ? x.due : "2026-04-16"; field("contact").value = x ? x.contact : "";
    all("input", form).forEach(function (i) { Flow.wrong(i); i.dataset.was = i.value; });
    if (!form.open) form.showModal();
    field("customer").focus(); Flow.at(x ? "edit" : "new");
  }
  function dirty() { return all("input", form).some(function (i) { return i.value !== i.dataset.was; }); }
  function leave() {
    if (!dirty()) { form.close(); return Flow.at(open && !split ? "detail" : items.length ? "list" : "empty"); }
    Flow.at("discard");
    Flow.ask("discard").then(function (yes) { if (yes) { form.close(); Flow.at(items.length ? "list" : "empty"); } else Flow.at(editing ? "edit" : "new"); });
  }
  form.addEventListener("cancel", function (e) { e.preventDefault(); leave(); });
  $("form", form).addEventListener("submit", function (e) {
    e.preventDefault();
    if (e.submitter && e.submitter.value === "cancel") return leave();
    var n = parseFloat(field("amount").value.replace(/[$,\s]/g, "")), mail = field("contact").value.trim();
    if (!Flow.check([[field("customer"), field("customer").value.trim() ? "" : "Add a customer."], [field("amount"), n > 0 ? "" : "Enter an amount above zero, like 1240.50."],
      [field("due"), field("due").value ? "" : "Pick a due date."], [field("contact"), !mail || /^\S+@\S+\.\S+$/.test(mail) ? "" : "This doesn't look like an email address."]])) return;
    var save = $("button[value=save]", form), done = Flow.busy(save, "Saving…"), x = editing; failed.hidden = true;
    Flow.send().then(function () {
      done(); form.close();
      var to = { customer: field("customer").value.trim(), amount: n, due: field("due").value, contact: mail };
      if (x) {
        [["customer", "Customer", String], ["amount", "Amount", money], ["due", "Due", day], ["contact", "Contact", function (v) { return v || "Not set"; }]].forEach(function (f) {
          if (x[f[0]] !== to[f[0]]) x.log.push({ t: "changed", who: "You", field: f[1], old: f[2](x[f[0]]), new: f[2](to[f[0]]), when: "Just now" });
        });
        Object.assign(x, to); if (open) Flow.swap(paint); draw(); Flow.at("detail"); Flow.toast({ text: x.id + " saved.", tone: "success" });
      } else {
        x = Object.assign(make([Math.max.apply(null, items.map(function (i) { return +i.id.slice(4); }).concat(2040)) + 1]), to, { log: [{ t: "made", who: "You", when: "Just now" }] });
        items.push(x); page = 1; sort = ["id", -1]; heads(); clear(); draw(); Flow.at("list");
        Flow.toast({ text: x.id + " added.", tone: "success", act: "Open", then: function () { Flow.go("invoice/" + x.id); } });
      }
    }, function () { done(); failed.textContent = "Couldn't save. What you typed is still here, so you can try again."; failed.hidden = false; Flow.at("unsaved"); });
  });

  /* ---- paying, deleting ---- */
  function pay(ids) {
    var was = ids.map(find).filter(function (x) { return x && !x.paid; });
    if (!was.length) return Flow.toast({ text: "Already paid." });
    was.forEach(function (x) { x.log.push({ t: "changed", who: "You", field: "Status", old: status(x) === "due" ? "Due" : "Overdue", new: "Paid", when: "Just now" }); x.paid = true; });
    again();
    Flow.toast({ text: was.length === 1 ? was[0].id + " marked as paid." : was.length + " invoices marked as paid.", tone: "success", act: "Undo", then: function () { was.forEach(function (x) { x.paid = false; x.log.pop(); }); again(); } });
  }
  function again() { picked.clear(); draw(); if (open && find(open)) Flow.swap(paint); }
  function remove(ids) {
    var was = items.slice(), n = ids.length, here = open;
    items = items.filter(function (x) { return ids.indexOf(x.id) < 0; }); picked.clear();
    if (split && ids.indexOf(open) >= 0) { open = (matches()[0] || {}).id || ""; if (open) paint(); else $("[data-detail]").replaceChildren(); main.removeAttribute("data-open"); }
    if (!split && here) { history.replaceState(null, "", "#all"); list(); } else draw();
    Flow.at("delete");
    Flow.toast({ text: n === 1 ? ids[0] + " deleted." : n + " invoices deleted.", act: "Undo", then: function () {
      items = was; if (split) { open = here; paint(); } draw(); Flow.at("list"); Flow.say("Restored.");
    } });
  }
  function clear() { $(".tpl-find input[type=search]").value = ""; $('.tpl-find input[value="all"]').checked = true; }

  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), s = e.target.closest("thead button"); if (s) {
      var k = { Customer: "customer", Due: "due", Amount: "amount" }[s.textContent.trim()]; sort = [k, sort[0] === k ? -sort[1] : 1]; heads(); return draw();
    }
    if (!b) return; var act = b.dataset.act, ids = Array.from(picked || []);
    if (act === "new") edit();
    else if (act === "edit") edit(find(open));
    else if (act === "paid") pay([open]);
    else if (act === "delete") remove([open]);
    else if (act === "retry") load();
    else if (act === "clear") { clear(); page = 1; draw(true); $(".tpl-find input[type=search]").focus(); }
    else if (act === "back") Flow.go("all");
    else if (act === "prev" || act === "next") { page += act === "next" ? 1 : -1; draw(true); }
    else if (act === "bulk-paid") pay(ids);
    else if (act === "bulk-delete") remove(ids);
    else if (act === "bulk-clear") { picked.clear(); draw(); $("thead input").focus(); }
    else if (act === "export" || act === "bulk-export") {
      var n = act === "export" ? matches().length : ids.length, slot = b.querySelector("[class$=__label]") ? b : null, done = slot && Flow.busy(b, "Exporting…");
      Flow.send(0, 900).then(function () { if (done) done(); Flow.toast({ text: (n === 1 ? "1 invoice" : n + " invoices") + " ready to download.", tone: "success" }); }, function () { if (done) done(); Flow.toast({ text: "Couldn't export. Try again.", tone: "danger" }); });
    }
  });
  document.addEventListener("change", function (e) {
    var c = e.target; if (c.type === "radio" && c.closest(".tpl-find")) { page = 1; return draw(true); }
    if (c.type !== "checkbox") return;
    if (c.closest("thead")) all("[data-rows] tr").forEach(function (r) { if (c.checked) picked.add(r.dataset.key); else picked.delete(r.dataset.key); $("input", r).checked = c.checked; });
    else { var id = c.closest("[data-key]").dataset.key; if (c.checked) picked.add(id); else picked.delete(id); }
    bar(); Flow.at(picked.size ? "select" : "list");
  });
  $(".tpl-find input[type=search]").addEventListener("input", function () { page = 1; draw(true); if (!matches().length) Flow.at("none"); });
  document.addEventListener("submit", function (e) {
    var f = e.target; if (f.closest("dialog") || !f.closest("[data-detail]")) return; e.preventDefault();
    var t = $("textarea", f), text = t.value.trim(), x = find(open), box = $("[data-events]"); if (!text) return;
    x.log.push({ t: "said", who: "You", text: text, when: "Just now" }); t.value = ""; t.dispatchEvent(new Event("input", { bubbles: true }));
    Flow.glide(box, function () { box.prepend(event(x.log[x.log.length - 1], "n" + (++note))); });
  });

  function full() { if (split && !open) open = first; draw(); if (split) paint(); }
  Flow.start({
    home: "list",
    reset: function (scene) {
      items = scene === "empty" || scene === "new" ? [] : SEED.map(make); picked = new Set(); page = 1; sort = ["due", -1]; open = "";
      clear(); heads(); main.removeAttribute("data-open"); document.documentElement.removeAttribute("data-readonly"); $("[data-only]").hidden = true; $("[data-detail]").replaceChildren();
      if (!split) Flow.view("list", true); else if (items.length) { open = first; paint(); }
      draw();
    },
    routes: { all: function (id, quiet) { list(quiet); }, invoice: show },
    scenes: {
      list: full, empty: function () { draw(); }, "new": function () { edit(); },
      detail: function () { show(first, true); }, edit: function () { show(first, true).then(function () { edit(find(first)); }); },
      select: function () { ["INV-2058", "INV-2056", "INV-2054"].forEach(function (id) { picked.add(id); }); draw(); },
      "delete": function () { Flow.wait(500).then(function () { if (items.length === SEED.length) remove([split ? first : "INV-2056"]); }); },
      loading: function () { Flow.state("list", "loading"); if (split) $("[data-detail]").replaceChildren(); },
      failed: function () { Flow.fail = 1; if (split) $("[data-detail]").replaceChildren(); Flow.state("list", "error"); Flow.fail = 0; },
      none: function () { $(".tpl-find input[type=search]").value = "Norwind"; draw(); },
      unsaved: function () { edit(); field("customer").value = "Harbour Hotel"; field("amount").value = "1190"; Flow.fail = 1; $("form", form).requestSubmit($("button[value=save]", form)); },
      discard: function () { edit(); field("customer").value = "Harbour Hotel"; leave(); },
      viewer: function () { document.documentElement.setAttribute("data-readonly", ""); $("[data-only]").hidden = false; },
      "long": function () {
        find("INV-2058").customer = "The International Association of Refrigerated Warehouses and Cold Storage Operators of Northern Europe"; find("INV-2058").amount = 1284903.75;
        find("INV-2057").customer = "Donaudampfschifffahrtselektrizitätenhauptbetriebswerkbauunterbeamtengesellschaft"; draw(); if (split) show("INV-2058", true);
      },
      gone: function () { items = items.filter(function (x) { return x.id !== "INV-2050"; }); draw(); show("INV-2050", true); }
    }
  });
})();
