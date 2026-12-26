(function () {
  var $ = Flow.$, all = Flow.all, main = $("#main"), q = $(".tpl-find input"), form = $('[data-dialog="new"] dialog'), LIMIT = 25, talks, open, file, n = 0;
  var PEOPLE = { dana: ["Dana Okafor", "DO", "Northwind Traders"], marcus: ["Marcus Lee", "ML", "Crew 2"], theo: ["Theo Grant", "TG", "Juniper Foods"], aiko: ["Aiko Tanaka", "AT", "Crew 1"], sam: ["Sam Ortiz", "SO", "Crew 3"], lena: ["Lena Fischer", "LF", "Finance"] };
  var SEED = [["dana", 0, [["them", "09:41", "Our count for dock 3 is 40 pallets. The invoice says 48."], ["them", "09:42", "Could you send a corrected one? Our PO is NWT-55120."], ["read", "09:52", "I checked with the warehouse. 8 pallets never left, so I'm taking them off."], ["them", "09:54", "Thank you. We can pay the rest today."], ["read", "10:06", "Here's the corrected invoice.", "INV-2041-corrected.pdf", "84 KB"]]],
    ["marcus", 1, [["them", "09:12", "Traffic on the ring road. I'll be 20 minutes late for Acme."], ["read", "09:14", "Thanks. I'll let them know."], ["them", "09:41", "Here now, but the gate code changed. Waiting for security."]]],
    ["theo", 0, [["them", "08:02", "Could the technician come after 14:00?"], ["read", "08:20", "Yes. I've moved it to 14:30."], ["them", "08:24", "Perfect, see you then."]]],
    ["aiko", 2, [["read", "Yesterday", "Can you take Bluebird tomorrow? It's on your way."], ["them", "Yesterday", "Yes, after Northwind."], ["them", "Yesterday", "I'll need the key from the office."]]]];
  var ANSWER = { dana: "Got it, thank you. That matches our count.", marcus: "They let me in. Starting now.", theo: "Great, thanks.", aiko: "On my way.", sam: "Sure, I can do that.", lena: "I'll check and come back to you." };
  function msg(m) { return { id: "m" + n++, by: m[0], time: m[1], text: m[2], file: m[3], size: m[4] }; }
  function find(id) { return talks.filter(function (t) { return t.id === id; })[0]; }
  function who(t) { var p = PEOPLE[t.id]; return { id: t.id, who: p[0], name: p[0], first: p[0].split(" ")[0], initials: p[1], about: p[2] }; }
  function now() { return new Date().toTimeString().slice(0, 5); }

  function list(told) {
    var t = q.value.trim().toLowerCase(), hits = talks.filter(function (x) { return !t || (who(x).who + " " + x.msgs.map(function (m) { return m.text; }).join(" ")).toLowerCase().indexOf(t) >= 0; }), box = $("[data-rows]"), left = 0;
    Flow.glide(box, function () { Flow.put(box, hits.map(function (x) {
      var l = x.msgs[x.msgs.length - 1], r = Flow.part("row", Object.assign(who(x), { text: l.by === "failed" ? "Not sent: " + l.text : (l.by === "them" ? "" : "You: ") + (l.text || l.file), time: l.time }));
      if (x.fresh) { var b = Flow.part("new", { n: x.fresh }); b.classList.add("tpl-new"); b.insertAdjacentHTML("beforeend", '<span class="tpl-sr"> new</span>'); $("a", r).append(b); }
      if (l.by === "failed") $('[class$="__secondary"]', r).classList.add("tpl-bad");
      if (x.id === open) $("a", r).setAttribute("aria-current", "true"); return r;
    })); });
    talks.forEach(function (x) { left += x.fresh; });
    all('a[href="chat.html"] :is([class$="__count"], [class$="__badge"])').forEach(function (b) { b.hidden = !left; if (left) b.firstChild.data = left; });
    Flow.state("list", !talks.length ? "empty" : hits.length ? "ready" : "none"); if (told) Flow.say(hits.length + " found");
  }
  function bubble(m, i, a) {
    var side = function (x) { return x && (x.by === "them"); }, p = a[i - 1], x = a[i + 1], t = find(open), li = Flow.part("say-" + (m.by === "them" ? "theirs" : m.by), Object.assign(who(t), { time: m.time, text: m.text, file: m.file, size: m.size })), c = li.classList[0];
    var up = p && side(p) === side(m), down = x && side(x) === side(m); li.dataset.key = m.id;
    li.classList.remove(c + "--single"); li.classList.add(c + (up ? down ? "--middle" : "--last" : down ? "--first" : "--single"));
    if (!m.file) $('[class$="__file"]', li).remove(); if (!m.text) $('[class$="__text"]', li).remove();
    return li;
  }
  function talk() { var t = find(open), box = $("[data-log]"); if (!t || !box) return; Flow.glide(box, function () { Flow.put(box, t.msgs.map(bubble)); }); var l = $(".tpl-talk__log"); l.scrollTop = l.scrollHeight; }
  function pane(id) {
    open = id; var b = $("[data-detail]"), t = find(id); if (!t) return b.replaceChildren();
    b.replaceChildren(Flow.part("talk", who(t))); file = null; Flow.note("offline", Flow.offline); talk();
  }
  function show(id, quiet) {
    var t = find(id); if (!t) return go("all"); t.fresh = 0;
    return Flow.swap(function () { main.setAttribute("data-open", ""); pane(id); list(); if (!quiet) $("[data-who]").focus({ preventScroll: true }); var l = $(".tpl-talk__log"); l.scrollTop = l.scrollHeight; });
  }
  function go() { main.removeAttribute("data-open"); list(); }

  function send(t, m) {
    m.by = "sending"; m.time = now(); if (t.id === open) talk(); list(); Flow.at("sending");
    if (Flow.offline) return;   /* it waits; see back() */
    Flow.send(0, 700).then(function () {
      m.by = "sent"; if (t.id === open) talk(); list(); return Flow.wait(900);
    }).then(function () { m.by = "read"; if (t.id === open) { talk(); type(true); } Flow.at("typing"); return Flow.send(0, 1800); }).then(function () { answer(t); }, function () {
      type(false); if (m.by !== "sending") return; m.by = "failed"; if (t.id === open) talk(); list(); Flow.at("failed"); Flow.say("Message not sent. You can retry.");
    });
  }
  function type(on) { var x = $("[data-typing]"), l = $(".tpl-talk__log"); if (x) { x.hidden = !on; l.scrollTop = l.scrollHeight; } }
  function answer(t) { type(false); t.msgs.push(msg(["them", now(), ANSWER[t.id]])); if (t.id === open) talk(); else t.fresh++; list(); Flow.at("answer"); }
  function up(t) { talks = [t].concat(talks.filter(function (x) { return x !== t; })); }
  function chips() { Flow.put($("[data-chips] ul"), file ? Flow.part("chip", file) : []); }
  function attach(name, mb) {
    if (mb > LIMIT) { Flow.note("big", name + " is " + Math.round(mb) + " MB. The most you can send here is " + LIMIT + " MB."); return Flow.at("big"); }
    Flow.note("big"); file = { name: name, size: mb < 1 ? Math.max(1, Math.round(mb * 1000)) + " KB" : mb.toFixed(1) + " MB" }; chips(); var f = $("[data-write] textarea"); f.required = false; f.focus(); Flow.at("file"); Flow.say(name + " added");
  }

  document.addEventListener("submit", function (e) {
    var f = e.target; if (e.defaultPrevented || !f.hasAttribute("data-write")) return; e.preventDefault();
    var t = find(open), box = $("textarea", f), m = msg(["sending", now(), box.value.trim(), file && file.name, file && file.size]); if (!m.text && !m.file) return;
    file = null; chips(); box.value = ""; box.required = true; box.dispatchEvent(new Event("input", { bubbles: true })); t.msgs.push(m); up(t); send(t, m);
  });
  $("form", form).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") return form.close();
    var to = $("#new-to"), text = $("#new-text"); if (!Flow.check([[to, to.value ? "" : "Choose who it's for."], [text, text.value.trim() ? "" : "Write something first."]])) return;
    form.close(); var t = find(to.value) || { id: to.value, fresh: 0, msgs: [] }, m = msg(["sending", now(), text.value.trim()]); t.msgs.push(m); up(t); show(t.id, true); send(t, m);
  });
  function fresh() { $("form", form).reset(); all("select, textarea", form).forEach(function (i) { Flow.wrong(i); }); form.showModal(); $("#new-to").focus(); Flow.at("new"); }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button"), a = e.target.closest('a[href="#file"]'); if (a) return e.preventDefault(); if (!b) return; var act = b.dataset.act, key = b.closest("[data-key]");
    if (act === "new") fresh();
    if (act === "attach") $("[data-file]").click();
    if (act === "clear") { q.value = ""; list(true); q.focus(); }
    if (act === "retry") { Flow.state("list", "loading"); Flow.send().then(function () { list(); show("dana", true); }); }
    if (/__remove/.test(b.className)) { file = null; chips(); $("[data-write] textarea").required = true; $("[data-write] textarea").focus(); }
    if (/__retry/.test(b.className) && key && open) { var t = find(open), m = t.msgs.filter(function (x) { return x.id === key.dataset.key; })[0]; if (m) { send(t, m); $("[data-write] textarea").focus(); } }
  });
  document.addEventListener("change", function (e) { if (!e.target.matches("[data-file]") || !e.target.files[0]) return; var f = e.target.files[0]; attach(f.name, f.size / 1e6); e.target.value = ""; });
  q.addEventListener("input", function () { list(true); });
  function back(on) {
    Flow.offline = !on; Flow.note("offline", !on); if (!on) return;
    talks.slice().forEach(function (t) { t.msgs.filter(function (m) { return m.by === "sending"; }).forEach(function (m) { send(t, m); }); });
  }
  addEventListener("offline", function () { back(false); }); addEventListener("online", function () { back(true); });
  function say(text) { var f = $("[data-write]"), t = $("textarea", f); t.value = text; t.dispatchEvent(new Event("input", { bubbles: true })); f.requestSubmit(); }
  Flow.start({
    home: "list",
    reset: function () { talks = SEED.map(function (s) { return { id: s[0], fresh: s[1], msgs: s[2].map(msg) }; }); q.value = ""; main.removeAttribute("data-open"); pane("dana"); list(); },
    routes: { all: function () { var was = open; go(); var a = $('a[href="#talk/' + was + '"]'); if (a) a.focus(); Flow.at("list"); }, talk: function (id, quiet) { show(id, quiet); Flow.at("open"); } },
    scenes: {
      list: function () {}, open: function () { show("marcus", true); },
      sending: function () { show("marcus", true); say("I called them. The new code is on its way to you."); },
      typing: function () { show("marcus", true); find("marcus").msgs.push(msg(["read", now(), "I called them. The new code is on its way to you."])); talk(); list(); type(true); },
      answer: function () { show("marcus", true); find("marcus").msgs.push(msg(["read", now(), "I called them. The new code is on its way to you."])); answer(find("marcus")); },
      file: function () { show("dana", true); attach("dock-3-photo.jpg", 2.4); }, "new": fresh,
      empty: function () { talks = []; pane(""); list(); },
      failed: function () { show("marcus", true); Flow.fail = 1; say("I called them. The new code is on its way to you."); },
      offline: function () { show("marcus", true); back(false); say("I called them. The new code is on its way to you."); Flow.at("offline"); },
      big: function () { show("dana", true); attach("site-walkthrough.mov", 148); },
      none: function () { q.value = "forklift"; list(); }, loading: function () { pane(""); Flow.state("list", "loading"); }, error: function () { pane(""); Flow.state("list", "error"); }
    }
  });
})();
