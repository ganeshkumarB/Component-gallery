(function () {
  var $ = Flow.$, all = Flow.all, cal = $("#main").dataset.layout === "calendar", form = $('[data-dialog="task"] dialog'), box = $("form", form), tasks, crew, open, fresh, both, month, TODAY = "2026-03-17", NOW = "12:00", DAY_MAX = 4, n = 0;
  var SEED = [["Harbour Hotel", "", "2026-03-17", "13:00", "high", "todo"], ["Elm Court School", "", "2026-03-17", "15:15", "medium", "todo"], ["Riverside Clinic", "", "2026-03-24", "09:00", "low", "todo"], ["Juniper Foods", "Aiko Tanaka", "2026-03-17", "14:30", "medium", "progress"], ["Meridian Labs", "Aiko Tanaka", "2026-03-17", "16:00", "medium", "progress"], ["Pine Street Dental", "Sam Ortiz", "2026-03-18", "10:00", "high", "progress"], ["Bluebird Studio", "Aiko Tanaka", "2026-03-17", "11:00", "medium", "review"], ["Acme Logistics", "Marcus Lee", "2026-03-17", "13:30", "urgent", "review"], ["Halcyon Health", "Aiko Tanaka", "2026-03-17", "08:00", "medium", "done"], ["Northwind Traders", "Aiko Tanaka", "2026-03-17", "09:15", "medium", "done"]];
  var MORE = [["Cobalt Gym", "Sam Ortiz", "2026-03-05", "09:30", "medium", "done"], ["Harbour Hotel", "Marcus Lee", "2026-03-10", "11:00", "medium", "done"], ["Elm Court School", "Sam Ortiz", "2026-03-12", "15:00", "medium", "done"], ["Acme Logistics", "Marcus Lee", "2026-03-20", "08:30", "medium", "progress"], ["Juniper Foods", "Aiko Tanaka", "2026-03-25", "14:00", "medium", "progress"], ["Northwind Traders", "Marcus Lee", "2026-03-27", "10:00", "low", "progress"]];
  function make(s) { return { id: "WO-" + (322 + n++), title: s[0], who: s[1], date: s[2], time: s[3], prio: s[4], col: s[5] }; }
  function find(id) { return tasks.filter(function (t) { return t.id === id; })[0]; }
  function date(iso) { var p = iso.split("-"); return new Date(+p[0], p[1] - 1, +p[2]); }
  function iso(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function fmt(d, o) { return d.toLocaleDateString("en-GB", o); }
  function late(t) { return t.col !== "done" && t.col !== "review" && (t.date < TODAY || (t.date === TODAY && t.time < NOW)); }
  function due(t) { return (t.date === TODAY ? "Today" : fmt(date(t.date), { day: "numeric", month: "short" })) + " " + t.time; }
  function ini(w) { return w.split(" ").map(function (x) { return x[0]; }).join(""); }
  function mine() { return tasks.filter(function (t) { return crew === "all" || t.who === crew; }); }
  function mins(t) { return +t.slice(0, 2) * 60 + +t.slice(3); }
  function clash(t) { return t.who && tasks.filter(function (x) { return x.id !== t.id && x.who === t.who && x.date === t.date && x.col !== "done" && Math.abs(mins(x.time) - mins(t.time)) < 60; })[0]; }

  function drawBoard() {
    var root = $('[data-ug="kanban"]'), was = {};
    Flow.glide(root, function () {
      all("[data-col]", root).forEach(function (c) {
        Flow.put($("ol", c), mine().filter(function (t) { return t.col === c.dataset.col; }).map(function (t) {
          var li = Flow.part("card-" + t.prio + (late(t) ? "-late" : "") + (t.who ? "" : "-open"), { id: t.id, title: t.title, due: due(t), who: t.who, initials: ini(t.who) });
          if (t.id === fresh) $("article", li).classList.add("is-new"); return li;
        }));
      });
    });
    UGKanban.recount(root);
  }
  function drawMonth() {
    var root = $('[data-ug="calendar"]'), body = $("[data-days]"), y = month.getFullYear(), m = month.getMonth(), lead = (new Date(y, m, 1).getDay() + 6) % 7, len = new Date(y, m + 1, 0).getDate(), rows = [], c = root.classList[0], stop = TODAY.slice(0, 7) === iso(month).slice(0, 7) ? TODAY : iso(new Date(y, m, 1));
    function cell(name, d) { var t = Flow.part(name, d); return $("td", t); }
    for (var i = 0; i < Math.ceil((lead + len) / 7) * 7; i++) {
      if (i % 7 === 0) { rows.push(document.createElement("tr")); rows[rows.length - 1].setAttribute("role", "row"); }
      var d = new Date(y, m, i - lead + 1), k = iso(d), td;
      if (d.getMonth() !== m) td = cell("day-out", { n: d.getDate() });
      else {
        var its = mine().filter(function (t) { return t.date === k; }).sort(function (a, b) { return a.time < b.time ? -1 : 1; }), long = fmt(d, { weekday: "long", day: "numeric", month: "long" });
        td = cell("day", { iso: k, n: d.getDate(), dow: fmt(d, { weekday: "short" }), label: long + ", " + (its.length ? its.length + (its.length === 1 ? " visit" : " visits") : "no visits") });
        if (k === TODAY) { td.classList.add(c + "__day--today"); $("button", td).setAttribute("aria-current", "date"); } if (k === stop) $("button", td).tabIndex = 0; if (i % 7 > 4) td.classList.add(c + "__day--weekend");
        var ul = $("ul", td), show = its.length > 3 ? 2 : 3; if (!its.length) ul.remove();
        its.forEach(function (t, j) {
          var li = Flow.part("ev-" + (t.col === "done" ? "done" : late(t) ? "late" : t.who ? "planned" : "open"), { id: t.id, time: t.time, title: t.title, label: t.title + ", " + long + ", " + t.time + ", " + (t.who || "no crew") + (t.col === "done" ? ", done" : late(t) ? ", late" : "") });
          if (t.col === "done") li.dataset.done = ""; if (j >= show) li.classList.add(c + "__item--extra"); if (t.id === fresh) li.classList.add("is-new"); ul.append(li);
        });
        if (its.length > show) { ul.id = "d-" + k; var b = Flow.part("more", { n: its.length - show, day: long }); b.setAttribute("aria-controls", ul.id); td.append(b); }
      }
      rows[rows.length - 1].append(td);
    }
    Flow.glide(body, function () { Flow.put(body, rows); }); $('[class$="__title"]', root).textContent = fmt(month, { month: "long", year: "numeric" });
    root.ugGrid = null; UGCalendar.wire(root);
  }
  function draw() {
    if (!tasks.length) { $("[data-sum]").textContent = "Tuesday 17 March"; Flow.note("over"); return Flow.state("page", "empty"); }
    var today = tasks.filter(function (t) { return t.date === TODAY; }), open = tasks.filter(function (t) { return !t.who && t.col !== "done"; }).length, busy = "";
    $("[data-sum]").textContent = today.length + " visits today" + (open ? ", " + open + " without a crew" : "");
    ["Marcus Lee", "Aiko Tanaka", "Sam Ortiz"].forEach(function (w) { var k = today.filter(function (t) { return t.who === w && t.col !== "done"; }).length; if (k > DAY_MAX) busy = w + " has " + k + " visits left today. " + DAY_MAX + " fit in a day."; });
    Flow.note("over", busy || false); if (cal) drawMonth(); else drawBoard(); fresh = ""; Flow.state("page", "ready");
  }

  /* one drawer adds and changes */
  function edit(id, set) {
    var t = open = id ? find(id) : null, v = Object.assign({ title: "", who: "", date: TODAY, time: "13:00", prio: "medium" }, t || {}, set || {}); if (id && !t) return;
    all("input, select", box).forEach(function (i) { Flow.wrong(i); i.value = v[i.name]; }); both = false; warn(); $("[data-failed]", form).hidden = true; $("[data-taskacts]").hidden = !t || t.col === "done";
    $("h2", form).textContent = t ? t.id : "Add visit"; if (!form.open) form.showModal(); $("#task-title").focus(); Flow.at(t ? "task" : "add");
  }
  function read() { var v = {}; all("input, select", box).forEach(function (i) { v[i.name] = i.value.trim(); }); return v; }
  function warn(x, v) { $("[data-clash]").hidden = !x; if (x) { $("[data-clash-text]").textContent = v.who + " is at " + x.title + " at " + x.time + " that day."; Flow.at("clash"); } }
  form.addEventListener("close", function () { if (/^#visit\//.test(location.hash)) history.replaceState(null, "", "#view"); });
  box.addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") { form.close(); return Flow.at("view"); }
    var v = read(), t = open || {}; if (!Flow.check([[$("#task-title"), v.title ? "" : "Say who or what it's for."], [$("#task-date"), v.date ? "" : "Choose a date."], [$("#task-time"), v.time ? "" : "Choose a start time."]])) return;
    var x = clash(Object.assign({ id: t.id }, v)); if (x && !both) return warn(x, v); warn();
    var done = Flow.busy($("button[value=save]", form), "Saving…"); $("[data-failed]", form).hidden = true;
    Flow.send().then(function () {
      var was = open ? Object.assign({}, open) : null; done(); form.close(); var col = !v.who ? "todo" : t.col && t.col !== "todo" ? t.col : "progress";
      if (open) Object.assign(open, v, { col: col }); else tasks.unshift(open = Object.assign(make(["", "", "", "", "", col]), v)); var it = open; fresh = it.id; if (crew !== "all" && it.who !== crew) pick("all"); if (cal) month = date(v.date.slice(0, 8) + "01"); draw(); Flow.at(!was ? "added" : was.date !== it.date || was.time !== it.time ? "move" : "view");
      Flow.toast({ text: it.title + (was ? " saved." : " added for " + due(it) + "."), tone: "success", act: "Undo", then: function () { if (was) Object.assign(it, was); else tasks = tasks.filter(function (y) { return y !== it; }); draw(); } });
    }, function () { done(); var f = $("[data-failed]", form); f.textContent = "Couldn't save. What you typed is still here, so you can try again."; f.hidden = false; });
  });
  ["who", "date", "time"].forEach(function (k) { $("#task-" + k).addEventListener("input", function () { both = false; if (!$("[data-clash]").hidden) warn(); }); });
  function change(t, set, text) { var was = Object.assign({}, t); Object.assign(t, set); fresh = t.id; draw(); Flow.toast({ text: text, tone: "success", act: "Undo", then: function () { Object.assign(t, was); draw(); } }); }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"), act = b && b.dataset.act; if (!act) return;
    if (act === "add") edit("", crew === "all" ? {} : { who: crew });
    if (act === "free") { var v = read(), at = mins(v.time), k; for (k = 0; k < 40 && clash({ id: open && open.id, who: v.who, date: v.date, time: hhmm(at) }); k++) at += 15; $("#task-time").value = hhmm(at); warn(); Flow.say("Start moved to " + hhmm(at)); $("button[value=save]", form).focus(); }
    if (act === "both") { both = true; warn(); box.requestSubmit($("button[value=save]", form)); }
    if (act === "done") { var t = open; form.close(); change(t, { col: "done" }, t.title + " is done."); Flow.at("done"); }
    if (act === "delete") { var x = open, i = tasks.indexOf(x); form.close(); tasks.splice(i, 1); draw(); Flow.toast({ text: x.title + " deleted.", act: "Undo", then: function () { tasks.splice(i, 0, x); fresh = x.id; draw(); } }); }
    if (act === "prev" || act === "next") { month = new Date(month.getFullYear(), month.getMonth() + (act === "next" ? 1 : -1), 1); drawMonth(); }
    if (act === "now") { month = date("2026-03-01"); drawMonth(); }
    if (act === "retry") { Flow.state("page", "loading"); Flow.send().then(draw); }
  });
  function hhmm(m) { return ("0" + Math.floor(m / 60) % 24).slice(-2) + ":" + ("0" + m % 60).slice(-2); }
  document.addEventListener("calendar:day", function (e) { edit("", { date: e.detail.date, who: crew === "all" ? "" : crew }); });
  document.addEventListener("kanban:move", function (e) {
    var t = find(e.detail.id), to = e.detail.to, was = Object.assign({}, t, { col: e.detail.from }); if (!t) return;
    if (to !== "todo" && !t.who) { e.detail.undo(); edit(t.id); Flow.wrong($("#task-who"), "Choose a crew before it can be planned."); return $("#task-who").focus(); }
    t.col = to; Flow.at(to === "done" ? "done" : "move"); if (e.detail.from === to) return;
    Flow.send(0, 500).then(function () { draw(); Flow.toast({ text: t.title + " is " + { todo: "back to plan", progress: "planned", review: "on site", done: "done" }[to] + ".", tone: "success", act: "Undo", then: function () { Object.assign(t, was); draw(); } }); },
      function () { Object.assign(t, was); draw(); var c = $('[data-key="' + t.id + '"] article'); if (c) c.classList.add("is-back"); Flow.at("unsaved"); Flow.toast({ text: "Couldn't save the move. " + t.title + " is back where it was.", tone: "danger", act: "Try again", then: function () { shift(t, to); } }); });
  });
  function shift(t, to) { var from = t.col, was = Object.assign({}, t); t.col = to; draw(); document.dispatchEvent(new CustomEvent("kanban:move", { detail: { id: t.id, from: from, to: to, undo: function () { Object.assign(t, was); draw(); } } })); }
  function pick(w) { crew = w; $('.tpl-find input[value="' + w + '"]').checked = true; }
  document.addEventListener("change", function (e) { if (e.target.type === "radio" && e.target.closest(".tpl-find")) { crew = e.target.value; draw(); Flow.say(mine().length + " visits"); } });
  function add() { edit("", { title: "Cobalt Gym", who: "Sam Ortiz", time: "15:00" }); }
  Flow.start({
    home: "view",
    reset: function (s) { n = 0; tasks = (cal ? SEED.concat(MORE) : SEED).map(make); month = date("2026-03-01"); pick("all"); if (s === "empty") tasks = []; draw(); },
    routes: { visit: function (id) { edit(id); } },
    scenes: {
      view: function () {}, empty: function () {}, add: add, added: function () { add(); box.requestSubmit($("button[value=save]", form)); },
      move: function () { var t = find("WO-325"); if (cal) { edit(t.id, { date: "2026-03-19" }); box.requestSubmit($("button[value=save]", form)); } else Flow.wait(500).then(function () { if (t.col === "progress") shift(t, "review"); }); },
      task: function () { edit("WO-325"); }, done: function () { var t = find("WO-328"); Flow.wait(500).then(function () { change(t, { col: "done" }, t.title + " is done."); }); },
      clash: function () { edit("", { title: "Cobalt Gym", who: "Aiko Tanaka", time: "14:45" }); box.requestSubmit($("button[value=save]", form)); },
      over: function () { find("WO-322").who = find("WO-323").who = "Aiko Tanaka"; find("WO-322").time = "12:00"; find("WO-322").col = find("WO-323").col = "progress"; draw(); },
      unsaved: function () { var t = find("WO-325"); if (cal) { edit(t.id, { date: "2026-03-19" }); Flow.fail = 1; box.requestSubmit($("button[value=save]", form)); } else Flow.wait(500).then(function () { if (t.col === "progress") { Flow.fail = 1; shift(t, "review"); } }); },
      late: function () { find("WO-325").time = "09:30"; find("WO-323").time = "10:15"; draw(); },
      loading: function () { Flow.state("page", "loading"); }, error: function () { Flow.state("page", "error"); }
    }
  });
})();
