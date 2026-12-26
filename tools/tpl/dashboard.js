(function () {
  var $ = Flow.$, all = Flow.all, chart = $("[data-chart]"), tip = $("[data-tip]"), range = "week", dense, on, visits, days, broken, TODAY = new Date(2026, 2, 17);
  var SEED = [["WO-318", "Acme Logistics", "late", "Marcus Lee", "09:30"], ["WO-311", "Cobalt Gym", "late", "Sam Ortiz", "09:45"], ["WO-319", "Bluebird Studio", "now", "Aiko Tanaka", "11:00"], ["WO-322", "Harbour Hotel", "open", "", "13:00"], ["WO-324", "Juniper Foods", "due", "Aiko Tanaka", "14:30"], ["WO-325", "Elm Court School", "open", "", "15:15"], ["WO-326", "Meridian Labs", "due", "Aiko Tanaka", "16:00"], ["WO-327", "Pine Street Dental", "open", "", "17:15"]];
  var NAMES = ["Northwind Traders", "Halcyon Health", "Juniper Foods", "Acme Logistics", "Elm Court School", "Cobalt Gym", "Harbour Hotel", "Meridian Labs"], CREWS = ["Marcus Lee", "Aiko Tanaka", "Sam Ortiz"];
  var FIG = { week: [["Visits", "141", "up", 1, "Up 2%", "vs 7 days before"], ["On time", "94%", "up", 1, "Up 2 points", "vs 7 days before"], ["Late", "8", "up", 0, "Up 2", "vs 7 days before"], ["To collect", "$48,920", "down", 1, "Down 6.1%", "vs 7 days before"]],
    month: [["Visits", "597", "up", 1, "Up 4%", "vs 30 days before"], ["On time", "92%", "down", 0, "Down 1 point", "vs 30 days before"], ["Late", "45", "up", 0, "Up 5", "vs 30 days before"], ["To collect", "$48,920", "down", 1, "Down 2.4%", "vs 30 days before"]],
    quarter: [["Visits", "1,595", "up", 1, "Up 11%", "vs 12 weeks before"], ["On time", "91%", "up", 1, "Up 3 points", "vs 12 weeks before"], ["Late", "148", "down", 1, "Down 12", "vs 12 weeks before"], ["To collect", "$48,920", "up", 0, "Up 3.8%", "vs 12 weeks before"]] };
  var W = [22, 26, 19, 25, 9, 16, 24], M = [21, 23, 24, 8, 12, 25, 22, 20, 24, 26, 9, 13, 23, 21, 22, 25, 24, 10, 14, 24, 19, 23, 24], Q = [118, 126, 121, 133, 129, 138, 142, 135, 135, 139, 138, 141];
  function fmt(d, o) { return d.toLocaleDateString("en-GB", o); }
  function make(r) {
    var v = r === "week" ? W : r === "month" ? M.concat(W) : Q, step = r === "quarter" ? 7 : 1;
    return v.map(function (n, i) { var d = new Date(TODAY); d.setDate(d.getDate() - (v.length - 1 - i) * step);
      return { n: n, day: d, iso: d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2), name: r === "quarter" ? "Week to " + fmt(d, { day: "numeric", month: "long" }) : fmt(d, { weekday: "long", day: "numeric", month: "long" }), tick: r === "week" ? fmt(d, { weekday: "short" }) : fmt(d, { day: "numeric", month: "short" }) }; });
  }
  function figures(kind) {
    Flow.put($("[data-figures]"), FIG[range].map(function (f, i) {
      var k = kind || (broken && i === 3 ? "error" : "") || (i === 3 || f[3] !== undefined ? f[2] + (f[3] ? "-good" : "-bad") : "");
      return Flow.part("stat-" + k, { id: "f" + i, label: f[0], value: f[1], change: f[4], period: f[5] });
    }));
  }
  function bars(fresh) {
    days = make(range); dense = days.length > 14; var top = Math.max.apply(0, days.map(function (d) { return d.n; })), unit = top > 60 ? 50 : 10, max = Math.ceil(top / unit) * unit, sum = days.reduce(function (a, d) { return a + d.n; }, 0), every = Math.ceil(days.length / (innerWidth < 600 ? 4 : 7));
    var lines = []; for (var g = unit; g <= max; g += unit) lines.push('<i style="bottom:' + 100 * g / max + '%" data-n="' + g + '"></i>');
    chart.innerHTML = lines.join("") + days.map(function (d, i) { var tick = (days.length - 1 - i) % every === 0; return (dense ? '<span class="tpl-bar"' : '<a class="tpl-bar" href="#visits/' + d.iso + '"') + ' style="--v:' + 100 * d.n / max + ";--i:" + i + '"' + (i === days.length - 1 ? ' aria-current="date"' : "") + (dense ? "" : ' aria-label="' + d.name + ", " + d.n + ' visits"') + '><span></span>' + (tick ? "<small aria-hidden=\"true\">" + d.tick + "</small>" : "") + (dense ? "</span>" : "</a>"); }).join("");
    if (dense) { on = days.length - 1; chart.tabIndex = 0; chart.setAttribute("role", "slider"); chart.setAttribute("aria-valuemin", 1); chart.setAttribute("aria-valuemax", days.length); tell(); } else { chart.removeAttribute("tabindex"); chart.setAttribute("role", "group"); ["min", "max", "now", "text"].forEach(function (k) { chart.removeAttribute("aria-value" + k); }); }
    chart.classList.toggle("is-fresh", !!fresh);
    $("[data-total]").textContent = sum.toLocaleString("en-US") + " in " + { week: "7 days", month: "30 days", quarter: "12 weeks" }[range];
    $("[data-numbers]").innerHTML = '<table><thead><tr><th scope="col">' + (range === "quarter" ? "Week" : "Day") + '</th><th scope="col">Visits</th></tr></thead><tbody>' + days.slice().reverse().map(function (d) { return '<tr><th scope="row"><a href="#visits/' + d.iso + '">' + d.name + "</a></th><td>" + d.n + "</td></tr>"; }).join("") + "</tbody></table>"; $("[data-numbers]").tabIndex = 0; $("[data-numbers]").setAttribute("role", "region"); $("[data-numbers]").setAttribute("aria-label", "Visits as a table");
  }
  /* too many bars to press one by one: the chart is one stop, the arrow keys move along it and Enter opens the day */
  function tell() { chart.setAttribute("aria-valuenow", on + 1); chart.setAttribute("aria-valuetext", days[on].name + ", " + days[on].n + " visits"); }
  function point(a) {
    all(".is-on", chart).forEach(function (b) { b.classList.remove("is-on"); }); tip.hidden = !a; if (!a) return;
    var d = days[all(".tpl-bar", chart).indexOf(a)], r = $("span", a).getBoundingClientRect(), o = $(".tpl-chartbox").getBoundingClientRect(); a.classList.add("is-on");
    tip.replaceChildren(Object.assign(document.createElement("strong"), { textContent: d.n + " visits" }), Object.assign(document.createElement("span"), { textContent: d.name }));
    var half = tip.offsetWidth / 2; tip.style.left = Math.max(half, Math.min(o.width - half, r.left + r.width / 2 - o.left)) + "px"; tip.style.top = r.top - o.top - 8 + "px";
  }
  chart.addEventListener("pointerover", function (e) { point(e.target.closest(".tpl-bar")); }); chart.addEventListener("pointerleave", function () { point(); });
  chart.addEventListener("focusin", function (e) { if (e.target.matches(":focus-visible")) point(e.target === chart ? all(".tpl-bar", chart)[on] : e.target); }); chart.addEventListener("focusout", function () { point(); });
  chart.addEventListener("keydown", function (e) { if (e.key === "Escape") return point();
    if (dense) { var to = { ArrowRight: on + 1, ArrowUp: on + 1, ArrowLeft: on - 1, ArrowDown: on - 1, Home: 0, End: days.length - 1 }[e.key]; if (e.key === "Enter") Flow.go("visits/" + days[on].iso); if (to === undefined) return; e.preventDefault(); on = Math.max(0, Math.min(days.length - 1, to)); tell(); return point(all(".tpl-bar", chart)[on]); }
    var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key], b = all(".tpl-bar", chart), i = b.indexOf(document.activeElement); if (d && b[i + d]) { e.preventDefault(); b[i + d].focus(); } });

  /* a mouse opens the day it points at; a finger can only be about right, so it shows the day and the table opens it */
  chart.addEventListener("click", function (e) { var b = dense && e.target.closest(".tpl-bar"); if (!b) return; on = all(".tpl-bar", chart).indexOf(b); tell(); if (matchMedia("(pointer: fine)").matches) Flow.go("visits/" + days[on].iso); else point(b); });

  function row(v) {
    var r = Flow.part("row", { id: v[0], name: v[1], crew: v[3] || "Not assigned", time: v[4] }); $("[data-status]", r).replaceWith(Flow.part("tag-" + v[2]));
    if (v[2] === "open") $("[data-crew]", r).replaceWith(Flow.part("assign", { id: v[0], name: v[1] })); return r;
  }
  function attention() { var a = visits.filter(function (v) { return v[2] === "late" || v[2] === "open"; }), b = $("[data-attn]"); Flow.glide(b, function () { Flow.put(b, a.map(row)); }); Flow.state("attn", a.length ? "some" : "clear"); }
  document.addEventListener("change", function (e) {
    var s = e.target;
    if (s.matches("[data-assign]") && s.value) {
      var v = visits.filter(function (x) { return x[0] === s.closest("[data-key], tr").querySelector(".tpl-id").textContent; })[0], who = s.value; s.disabled = true; Flow.at("assign");
      Flow.send(0, 400).then(function () { v[2] = "due"; v[3] = who; attention(); Flow.toast({ text: v[1] + " goes to " + who + ".", tone: "success", act: "Undo", then: function () { v[2] = "open"; v[3] = ""; attention(); } }); }, function () { s.disabled = false; s.value = ""; Flow.toast({ text: "Couldn't save. Try again.", tone: "danger" }); });
    }
    if (s.type === "radio" && s.closest("[data-range]")) load(s.value);
  });
  function load(r) {
    var hold = [$("[data-figures]"), chart]; hold.forEach(function (h) { h.classList.add("is-loading"); }); Flow.at("range"); point();
    return Flow.send(0, 450).then(function () { range = r; figures(); bars(true); $("[data-title]").textContent = r === "week" ? "Today" : r === "month" ? "Last 30 days" : "Last 12 weeks"; Flow.say($("[data-total]").textContent); hold.forEach(function (h) { h.classList.remove("is-loading"); }); });
  }
  function day(iso, quiet) {
    var i = make("week").concat(make("month"), make("quarter")).filter(function (d) { return d.iso === iso; })[0]; if (!i) return Flow.go("home");
    var now = iso === "2026-03-17", rows = now ? visits : NAMES.slice(0, Math.min(8, i.n)).map(function (n, k) { return ["WO-" + (300 - i.day.getDate() * 5 - k), n, k === 5 ? "late" : "done", CREWS[k % 3], ("0" + (8 + k)).slice(-2) + ":" + (k % 2 ? "30" : "00")]; });
    return Flow.swap(function () { Flow.view("day", quiet); $("[data-day]").textContent = i.name; $("[data-daysum]").textContent = i.n + " visits" + (i.n > rows.length ? ", " + rows.length + " shown" : ""); Flow.put($("[data-visits]"), rows.map(row)); Flow.at("day"); });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), map = e.target.closest("[data-map]"); if (map) return e.preventDefault(); if (!b) return; var act = b.dataset.act;
    if (act === "table") { var on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", on); $('[class$="__label"]', b).textContent = on ? "Show as chart" : "Show as table"; chart.hidden = on; $("[data-numbers]").hidden = !on; }
    if (act === "retry-figure" || act === "retry-chart") { if (act === "retry-chart") Flow.state("chart", "loading"); else b.closest("[data-key]").replaceWith(Flow.part("stat-loading", { id: "f3", label: "To collect" })); Flow.send().then(function () { broken = false; figures(); Flow.state("chart", "ready"); bars(true); Flow.say("Loaded"); Flow.at("today"); }); }
    if (act === "refresh") { var done = Flow.busy(b, "Refreshing…"); Flow.send().then(function () { done(); Flow.note("stale"); figures(); Flow.toast({ text: "Up to date.", tone: "success" }); Flow.at("today"); }); }
    if (act === "start") location.href = "planning.html#add";
  });
  var feed = $("[data-events]");
  if (feed) Flow.put(feed, [["said", { who: "Marcus Lee", text: "Gate code changed at Acme. Waiting for security.", when: "29 min ago" }], ["changed", { who: "Aiko Tanaka", field: "Halcyon Health", old: "On site", "new": "Done", when: "1 h ago" }], ["made", { who: "You", when: "2 h ago" }], ["changed", { who: "You", field: "Juniper Foods", old: "13:00", "new": "14:30", when: "2 h ago" }]].map(function (x, i) { return Flow.part("event-" + x[0], Object.assign({ key: "e" + i }, x[1])); }));
  function pick(r) { $('[data-range] input[value="' + r + '"]').checked = true; }
  Flow.start({
    home: "today",
    reset: function () {
      visits = SEED.map(function (v) { return v.slice(); }); range = "week"; pick("week"); broken = false; $("[data-title]").textContent = "Today"; $("[data-range]").hidden = false; Flow.note("stale"); var t = $('[data-act="table"][aria-pressed="true"]'); if (t) t.click();
      Flow.view("home", true); Flow.state("page", "ready"); Flow.state("chart", "ready"); figures(); bars(true); attention(); point(); scrollTo(0, 0);
    },
    routes: { home: function (x, quiet) { Flow.swap(function () { Flow.view("home", quiet); attention(); Flow.at("today"); }); }, visits: day },
    scenes: {
      today: function () {}, first: function () { $("[data-range]").hidden = true; Flow.state("page", "first"); },
      range: function () { pick("month"); load("month"); }, point: function () { Flow.wait(550).then(function () { var b = all(".tpl-bar", chart)[1]; if (b && $('[data-view="day"]').hidden) point(b); }); },
      day: function () { day("2026-03-12", true); }, assign: function () { var s = $("[data-assign]"); $("[data-attn]").scrollIntoView({ block: "center" }); s.value = "Sam Ortiz"; s.dispatchEvent(new Event("change", { bubbles: true })); },
      part: function () { broken = true; figures(); Flow.state("chart", "error"); }, stale: function () { Flow.note("stale", true); },
      clear: function () { visits.forEach(function (v) { v[2] = "due"; v[3] = v[3] || "Sam Ortiz"; }); attention(); $('[data-states="attn"]').scrollIntoView({ block: "center" }); },
      loading: function () { figures("loading"); Flow.state("chart", "loading"); }
    }
  });
})();
