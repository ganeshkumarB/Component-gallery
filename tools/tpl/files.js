(function () {
  var $ = Flow.$, all = Flow.all, q = $(".tpl-find input"), pick = $("[data-zone] input"), zone = $("[data-zone] label"), share = $('[data-dialog="share"] dialog'), same = $('[data-dialog="same"] dialog'), files, bin, ups, open, fresh, n = 0, base = 0, ROOM = 10240, MAX = 50;
  var TYPE = { pdf: ["doc", "PDF"], doc: ["doc", "Document"], docx: ["doc", "Document"], txt: ["doc", "Text"], jpg: ["image", "Photo"], jpeg: ["image", "Photo"], png: ["image", "Photo"], heic: ["image", "Photo"], xlsx: ["sheet", "Spreadsheet"], csv: ["sheet", "Spreadsheet"], mp4: ["video", "Video"], mov: ["video", "Video"], zip: ["archive", "Archive"] };
  var SEED = [["Harbour Hotel report.pdf", 2.4, "Marcus Lee", "2026-03-17"], ["dock-3-photo.jpg", 3.8, "Aiko Tanaka", "2026-03-17"], ["March invoices.xlsx", 0.3, "Priya Nair", "2026-03-16"], ["Acme contract, signed.pdf", 1.1, "Priya Nair", "2026-03-12"], ["Site walkthrough.mp4", 46, "Sam Ortiz", "2026-03-10"], ["Elm Court floor plan.pdf", 5.6, "Sam Ortiz", "2026-03-04"], ["Winter photos.zip", 38, "Aiko Tanaka", "2026-02-20"]];
  function make(s) { var t = TYPE[(s[0].split(".").pop() || "").toLowerCase()] || ["archive", "File"]; return { id: "f" + n++, name: s[0], mb: s[1], owner: s[2], iso: s[3], icon: t[0], type: t[1], people: [] }; }
  function size(mb) { return mb < 1 ? Math.max(1, Math.round(mb * 1024)) + " KB" : (mb < 10 ? mb.toFixed(1) : Math.round(mb)) + " MB"; }
  function data(f) { return { id: f.id, name: f.name, type: f.type, iso: f.iso, date: f.iso === "2026-03-17" ? "Today" : new Date(f.iso + "T12:00").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }), bytes: Math.round(f.mb * 1e6), size: size(f.mb), owner: f.owner }; }
  function find(id) { return files.filter(function (f) { return f.id === id; })[0]; }
  function used() { return base + files.concat(bin).reduce(function (a, f) { return a + f.mb; }, 0); }

  function draw(told) {
    var t = q.value.trim().toLowerCase(), hits = files.filter(function (f) { return !t || f.name.toLowerCase().indexOf(t) >= 0; }), box = $("[data-files]");
    Flow.glide(box, function () { Flow.put(box, hits.map(function (f) { var r = Flow.part("row-" + f.icon, data(f)); if (f.id === fresh) r.classList.add("is-new"); return r; })); }); fresh = "";
    if (hits.length) box.dispatchEvent(new Event("change", { bubbles: true }));
    var gb = Math.min(10, used() / 1024), m = $('.tpl-room [role="meter"]'), text = gb.toFixed(1) + " of 10 GB"; m.style.setProperty("--_v", gb * 10); m.setAttribute("aria-valuenow", gb.toFixed(1)); m.setAttribute("aria-valuetext", text); $('.tpl-room [class$="__value"]').textContent = text; m.parentNode.classList.toggle("meter-accent--full", gb > 9.9); m.parentNode.classList.toggle("meter-accent--near", gb > 9 && gb <= 9.9);
    Flow.state("files", !files.length ? "empty" : hits.length ? "ready" : "none"); if (told) Flow.say(hits.length + (hits.length === 1 ? " file" : " files"));
  }

  /* uploads: one row each, with its own progress, stop and retry */
  function add(name, mb) {
    var u = { id: "u" + n++, name: name, mb: mb, pct: 0, st: "uploading" };
    if (mb > MAX) { u.st = "failed"; u.why = "Too big: " + size(mb) + ". The most is " + MAX + " MB."; u.stop = true; ups.push(u); row(u); return Flow.at("big"); }
    if (used() + mb > ROOM) { Flow.note("full", "Storage is full. Delete something or get more space to add " + name + "."); Flow.at("full"); return; }
    var twin = files.filter(function (f) { return f.name === name; })[0]; if (!twin) { ups.push(u); return go(u); }
    $('[class$="__text"]', same).textContent = "There is already a file called " + name + ". Replace it, or keep both and call the new one " + next(name) + "."; Flow.at("same"); same.returnValue = ""; same.showModal(); $('button[value="confirm"]', same).focus();
    same.addEventListener("close", function () { if (same.returnValue === "confirm") u.name = next(name); else if (same.returnValue === "cancel") u.over = twin; else return Flow.at("list"); ups.push(u); go(u); }, { once: true });
  }
  function next(name) { var i = name.lastIndexOf("."), k = 2, b = i > 0 ? name.slice(0, i) : name, x = i > 0 ? name.slice(i) : ""; while (files.some(function (f) { return f.name === b + " " + k + x; })) k++; return b + " " + k + x; }
  function row(u) {
    var i = u.name.lastIndexOf("."), r = Flow.part("up-" + u.st, { id: u.id, name: u.name, size: size(u.mb), why: u.why }), old = $('[data-key="' + u.id + '"]', $("[data-ups]"));
    $('[class$="__base"]', r).textContent = i > 0 ? u.name.slice(0, i) : u.name; $('[class$="__ext"]', r).textContent = i > 0 ? u.name.slice(i) : ""; if (u.stop) { var b = $('[class*="__btn--text"]', r); if (b) b.remove(); }
    if (old) old.replaceWith(r); else $("[data-ups]").append(r); if (u.st === "uploading") tick(u, r); return r;
  }
  function tick(u, r) { r = r || $('[data-key="' + u.id + '"]'); if (!r) return; var b = $('[role="progressbar"]', r); if (!b) return; b.setAttribute("aria-valuenow", u.pct); b.firstElementChild.style.setProperty("--_v", u.pct); $('[class$="__meta"] span', r).textContent = size(u.mb) + " · " + u.pct + "%"; }
  function go(u) {
    u.st = "uploading"; u.pct = 0; row(u); Flow.at("upload"); var bad = Flow.fail > 0 || Flow.offline; if (Flow.fail) Flow.fail--;
    (function step() {
      Flow.wait(180).then(function () {
        if (ups.indexOf(u) < 0) return; u.pct = Math.min(100, u.pct + 14); tick(u);
        if (bad && u.pct > 55) { u.st = "failed"; u.why = "The connection dropped at " + u.pct + "%"; row(u); Flow.say(u.name + " didn't upload"); return Flow.at("failed"); }
        if (u.pct < 100) return step();
        ups = ups.filter(function (x) { return x !== u; }); var f = make([u.name, u.mb, "Priya Nair", "2026-03-17"]); if (u.over) files = files.filter(function (x) { return x !== u.over; }); files.unshift(f); fresh = f.id; var li = $('[data-key="' + u.id + '"]'); if (li) li.remove(); draw(); Flow.say(u.name + " uploaded"); if (!ups.length) Flow.at("list");
      });
    })();
  }
  pick.addEventListener("change", function () { Flow.note("full"); Array.prototype.forEach.call(pick.files, function (f) { add(f.name, f.size / 1048576); }); pick.value = ""; });
  ["dragenter", "dragover"].forEach(function (k) { zone.addEventListener(k, function (e) { e.preventDefault(); $("[data-zone] > *").classList.add("upload-dashed--dragover"); }); });
  ["dragleave", "drop"].forEach(function (k) { zone.addEventListener(k, function (e) { e.preventDefault(); $("[data-zone] > *").classList.remove("upload-dashed--dragover"); }); });
  zone.addEventListener("drop", function (e) { Array.prototype.forEach.call(e.dataTransfer.files, function (f) { add(f.name, f.size / 1048576); }); });

  function shown(f) {
    if (f.icon === "doc" || f.icon === "sheet") { var p = document.createElement("div"); p.className = "tpl-page"; p.setAttribute("role", "img"); p.setAttribute("aria-label", "First page of " + f.name); p.innerHTML = "<b></b>" + "<i></i>".repeat(14); p.firstChild.textContent = f.name.replace(/\.\w+$/, ""); return p; }
    if (f.icon === "image") { var d = document.createElement("div"); d.style.width = "100%"; d.innerHTML = '<svg class="tpl-photo" role="img" viewBox="0 0 480 320"><path fill="#b9cbd8" d="M0 0h480v320H0z"/><circle cx="372" cy="78" r="30" fill="#f4e3bd"/><path fill="#7f95a5" d="M0 190 110 120l90 62 84-88 196 122v104H0z"/><path fill="#4d6070" d="M60 150h170v150H60zm200 40h150v110H260z"/><path fill="#2f3d49" d="M0 270h480v50H0z"/><path fill="#e9eef1" d="M86 206h118v94H86zm200 24h98v70h-98z"/><path stroke="#b9c5cd" stroke-width="3" d="M86 226h118M86 246h118M86 266h118M286 250h98M286 270h98"/></svg>'; d.firstChild.setAttribute("aria-label", f.name); return d; }
    var t = document.createElement("p"); t.className = "tpl-noview"; t.textContent = "No preview for this kind of file. Download it to open it."; return t;
  }
  function access(f) { return f.people.length ? "Your team and " + (f.people.length === 1 ? f.people[0].mail : f.people.length + " others") : "Your team"; }
  function show(id, quiet) { var f = find(id); if (!f) return Flow.go("all"); open = f; return Flow.swap(function () { var b = $("[data-file]"); b.replaceChildren(Flow.part("detail", data(f))); $("[data-stage]", b).replaceChildren(shown(f)); $("[data-who]", b).textContent = access(f); Flow.view("file", quiet); Flow.at(f.icon === "video" || f.icon === "archive" ? "noview" : "preview"); }); }
  function all_(quiet) { return Flow.swap(function () { Flow.view("all", quiet); draw(); Flow.at("list"); }); }
  function trash() { Flow.put($("[data-bin]"), bin.map(function (f) { return Flow.part("trash", Object.assign(data(f), { until: "16 April" })); })); Flow.state("bin", bin.length ? "some" : "none"); }
  function remove(list) {
    var was = files.slice(); files = files.filter(function (f) { return list.indexOf(f) < 0; }); bin = list.concat(bin); if (/^#file/.test(location.hash)) Flow.go("all"); else draw(); if ($('[data-view="all"]').hidden) all_(true); Flow.at("delete");
    Flow.toast({ text: (list.length === 1 ? list[0].name : list.length + " files") + " deleted.", act: "Undo", then: function () { files = was; bin = bin.filter(function (f) { return list.indexOf(f) < 0; }); fresh = list[0].id; draw(); } });
  }
  function people() { var f = open; $("[data-shared]").hidden = !f.people.length; Flow.put($("[data-people]"), f.people.map(function (p) { return Flow.part("person", { mail: p.mail, can: p.can === "edit" ? "Views and replaces" : "Views" }); })); var w = $("[data-who]"); if (w) w.textContent = access(f); }
  function ask() { $("form", share).reset(); Flow.wrong($("#share-to")); $("[data-failed]", share).hidden = true; $("h2", share).textContent = "Share " + open.name; people(); share.showModal(); $("#share-to").focus(); Flow.at("share"); }
  $("form", share).addEventListener("submit", function (e) {
    e.preventDefault(); if (e.submitter && e.submitter.value === "cancel") return share.close();
    var i = $("#share-to"), mail = i.value.trim().toLowerCase(); if (!Flow.check([[i, !/^\S+@\S+\.\S+$/.test(mail) ? "Enter an email address." : open.people.some(function (p) { return p.mail === mail; }) ? "They can already open it." : ""]])) return;
    var done = Flow.busy($("button[value=save]", share), "Sending…");
    Flow.send().then(function () { done(); open.people.push({ mail: mail, can: $("#share-can").value }); people(); share.close(); Flow.toast({ text: "Link sent to " + mail + ".", tone: "success", act: "Undo", then: function () { open.people.pop(); people(); } }); }, function () { done(); var b = $("[data-failed]", share); b.textContent = "Couldn't send the link. Try again."; b.hidden = false; });
  });
  document.addEventListener("ug:files-action", function (e) { var l = all("[data-files] input:checked").map(function (i) { return find(i.value); }).filter(Boolean); if (e.detail.action === "delete") remove(l); else Flow.toast({ text: "Downloading " + (l.length === 1 ? l[0].name : l.length + " files") + "." }); });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button"), act = b && b.dataset.act, up = b && b.closest("[data-ups] [data-key]"); if (!b) return;
    if (up) { var u = ups.filter(function (x) { return x.id === up.dataset.key; })[0]; if (/--text/.test(b.className)) return go(u); ups = ups.filter(function (x) { return x !== u; }); up.remove(); pick.focus(); return Flow.at("list"); }
    if (act === "pick") pick.click();
    if (act === "bin") Flow.go("bin");
    if (act === "clear") { q.value = ""; draw(true); q.focus(); }
    if (act === "share") ask();
    if (act === "download") Flow.toast({ text: "Downloading " + open.name + "." });
    if (act === "delete") remove([open]);
    if (act === "biggest") { files.sort(function (a, c) { return c.mb - a.mb; }); Flow.note("full"); draw(); $("[data-files] a").focus(); }
    if (act === "restore") { var id = b.closest("[data-key]").dataset.key, f = bin.filter(function (x) { return x.id === id; })[0]; bin = bin.filter(function (x) { return x !== f; }); files.unshift(f); fresh = id; trash(); draw(); Flow.at("restore"); Flow.toast({ text: f.name + " is back.", tone: "success", act: "Show", then: function () { Flow.go("all"); } }); var h = $('[data-view="bin"] h1'); h.tabIndex = -1; h.focus(); }
    if (act === "unshare") { var m = b.closest("li").querySelector("span").firstChild.data; open.people = open.people.filter(function (p) { return p.mail !== m; }); people(); Flow.say(m + " removed"); $("#share-to").focus(); }
  });
  q.addEventListener("input", function () { draw(true); });
  Flow.start({
    home: "list",
    reset: function (s) { n = 0; base = 8300; files = SEED.map(make); bin = []; ups = []; open = files[0]; if (s === "empty" || s === "upload") { files = []; base = 0; } $("[data-ups]").replaceChildren(); q.value = ""; Flow.note("full"); Flow.view("all", true); draw(); scrollTo(0, 0); },
    routes: { all: function (x, quiet) { all_(quiet); }, file: show, bin: function (x, quiet) { Flow.swap(function () { trash(); Flow.view("bin", quiet); }); } },
    scenes: {
      list: function () {}, empty: function () {}, upload: function () { add("Harbour Hotel report.pdf", 2.4); add("dock-3-photo.jpg", 3.8); }, preview: function () { show("f0", true); }, share: function () { show("f0", true); open.people = [{ mail: "dana.okafor@northwind.example", can: "view" }]; ask(); },
      "delete": function () { remove([files[3]]); }, restore: function () { bin = [files[3], files[6]]; files = files.filter(function (f) { return bin.indexOf(f) < 0; }); trash(); Flow.view("bin", true); },
      failed: function () { Flow.fail = 1; add("Roof photos.zip", 31); }, same: function () { add("dock-3-photo.jpg", 4.1); }, big: function () { add("Drone survey.mov", 412); }, full: function () { base = 10140; draw(); add("Roof photos.zip", 31); },
      none: function () { q.value = "passport"; draw(); }, noview: function () { show("f6", true); }, loading: function () { Flow.state("files", "loading"); }
    }
  });
})();
