/* Kalai Kit · Request a component. A form anyone can fill, and the list of what was asked for.

   Reading the list needs no account and no library: it is one request to the database, which only answers with what the
   owner has marked planned, building or added. Sending needs Google sign in (account.js), so the library is fetched
   when someone starts on the form, or when this browser is already signed in.

   Only a request's name and status are ever public. What it should do, and the picture, are a second document that its
   sender and the owner can open (account/firestore.rules). The picture is made smaller here before it is sent: the
   database holds it, so there is no file storage to pay for, and nothing the camera wrote into the file goes with it.

   The owner is whoever has a document in admins/. For them each request has a status to set (account/README.md). */
(function () {
  "use strict";
  var root = document.querySelector("[data-rq]"), acct = window.UGAccount; if (!root || !acct) return;
  var $ = function (s, r) { return (r || root).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || root).querySelectorAll(s)); };
  var cfg = JSON.parse(document.querySelector('meta[name="ug-signin"]').content), rel = root.getAttribute("data-rel");
  var comps = JSON.parse($("[data-rq-comps]").textContent), bySlug = {}; comps.forEach(function (c) { bySlug[c[0]] = c[1]; });
  var local = /^(localhost$|127\.|\[::1\])/.test(location.hostname), MAX = 20, IMG = 690000;
  var PUBLIC = ["planned", "building", "added"];
  var STATUS = { "new": "Received", planned: "Planned", building: "In progress", added: "Added", declined: "Not planned" };
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function say(t) { if (window.UGCopy && UGCopy.say) UGCopy.say(t); }
  function day(ms) { return ms ? new Date(ms).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : ""; }
  function picture(s) { return typeof s === "string" && /^data:image\/(webp|jpeg|png);base64,[A-Za-z0-9+/=]+$/.test(s) ? s : ""; }
  function tidy(id, d) { return { id: id, name: String(d.name || ""), status: STATUS[d.status] ? d.status : "new", component: bySlug[d.component] ? d.component : "", at: d.at || 0, changed: d.changed || 0 }; }

  /* ---- the service. The checks stand in for it on a local address (window.UGRequestsBackend). */
  function firestore() {
    function ms(t) { return t && t.toMillis ? t.toMillis() : 0; }
    function rows(s) { return s.docs.map(function (d) { var x = d.data(); return tidy(d.id, { name: x.name, status: x.status, component: x.component, at: ms(x.at), changed: ms(x.changed) }); }); }
    function f(fn) { return acct.fire().then(function (o) { return fn(o.F, o.db); }); }
    return {
      list: function () {
        var url = "https://firestore.googleapis.com/v1/projects/" + cfg.projectId + "/databases/(default)/documents:runQuery?key=" + cfg.apiKey;
        var field = function (n) { return { fieldPath: n }; };
        return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ structuredQuery: {
          select: { fields: ["name", "status", "component", "at", "changed"].map(field) }, from: [{ collectionId: "requests" }],
          where: { fieldFilter: { field: field("status"), op: "IN", value: { arrayValue: { values: PUBLIC.map(function (s) { return { stringValue: s }; }) } } } }, limit: 300 } }) })
          .then(function (r) { if (!r.ok) throw new Error("list " + r.status); return r.json(); })
          .then(function (a) {
            return a.filter(function (x) { return x.document; }).map(function (x) {
              var v = x.document.fields || {}, g = function (k, t) { return v[k] && v[k][t]; };
              return tidy(x.document.name.split("/").pop(), { name: g("name", "stringValue"), status: g("status", "stringValue"), component: g("component", "stringValue"), at: Date.parse(g("at", "timestampValue")) || 0, changed: Date.parse(g("changed", "timestampValue")) || 0 });
            });
          });
      },
      mine: function (uid) { return f(function (F, db) { return F.getDocs(F.query(F.collection(db, "requests"), F.where("uid", "==", uid))).then(rows); }); },
      all: function () { return f(function (F, db) { return F.getDocs(F.collection(db, "requests")).then(rows); }); },
      owner: function (uid) { return f(function (F, db) { return F.getDoc(F.doc(db, "admins", uid)).then(function (s) { return s.exists(); }, function () { return false; }); }); },
      detail: function (id) { return f(function (F, db) { return F.getDoc(F.doc(db, "requestDetails", id)).then(function (s) { return s.exists() ? s.data() : { use: "", image: "" }; }); }); },
      send: function (uid, id, d) { return f(function (F, db) {
        var b = F.writeBatch(db);
        b.set(F.doc(db, "requests", id), { uid: uid, name: d.name, status: "new", at: F.serverTimestamp() });
        b.set(F.doc(db, "requestDetails", id), { use: d.use, image: d.image });
        return b.commit();
      }); },
      mark: function (id, status, component) { return f(function (F, db) { return F.updateDoc(F.doc(db, "requests", id), { status: status, component: component, changed: F.serverTimestamp() }); }); },
      drop: function (id) { return f(function (F, db) { var b = F.writeBatch(db); b.delete(F.doc(db, "requests", id)); b.delete(F.doc(db, "requestDetails", id)); return b.commit(); }); }
    };
  }
  var api = (local && window.UGRequestsBackend) || firestore();

  /* ---- what the page knows */
  var st = { pub: null, pubErr: false, mine: null, all: null, owner: false, mineErr: false, tab: "", open: "", sure: "" };
  var user = function () { return acct.user(); };

  /* ---- the form */
  var form = $("[data-rq-form]"), name = $("[data-rq-name]"), use = $("[data-rq-use]"), file = $("[data-rq-file]"), drop = $("[data-rq-zone]"), shot = $("[data-rq-shot]");
  var go = $("[data-rq-go]"), told = $("[data-rq-told]"), near = $("[data-rq-near]"), image = "", busy = false, reading = 0;

  function fieldErr(el, text) {
    var e = document.getElementById(el.id + "-err"); e.textContent = text || ""; e.hidden = !text;
    if (text) el.setAttribute("aria-invalid", "true"); else el.removeAttribute("aria-invalid");
  }
  function tell(text, bad) { told.textContent = text || ""; told.classList.toggle("is-bad", !!bad); }
  function drawGo() {
    go.innerHTML = busy ? "<span>" + (busy === "in" ? "Waiting for Google…" : "Sending…") + "</span>" : user() ? "<span>Send request</span>" : acct.google + "<span>Sign in and send</span>";
    if (busy) go.setAttribute("aria-disabled", "true"); else go.removeAttribute("aria-disabled");
  }

  /* what is typed, against what the gallery has and what was already asked for */
  function words(s) { return s.toLowerCase().split(/[^a-z0-9]+/).filter(function (w) { return w.length > 2; }).map(function (w) { return w.replace(/ies$/, "y").replace(/([^s])s$/, "$1"); }); }
  var seen = {}; comps.forEach(function (c) { words(c[1]).forEach(function (w) { seen[w] = (seen[w] || 0) + 1; }); });
  function match() {
    var ws = words(name.value).filter(function (w) { return !(seen[w] > 2) && !/^(component|the|and|with|for|style|button)$/.test(w) || words(name.value).length === 1; });
    var here = !ws.length ? [] : comps.map(function (c) { var n = words(c[1]); return [ws.reduce(function (t, w) { return t + (n.indexOf(w) > -1 ? 1 / seen[w] : 0); }, 0), c]; }).filter(function (x) { return x[0]; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 2).map(function (x) { return x[1]; });
    var full = words(name.value), asked = !full.length ? [] : (st.pub || []).filter(function (r) { var n = words(r.name); return r.status !== "added" && full.every(function (w) { return n.indexOf(w) > -1; }); }).slice(0, 1);
    near.innerHTML = (here.length ? "In the gallery now: " + here.map(function (c) { return '<a href="' + rel + c[0] + '/">' + esc(c[1]) + "</a>"; }).join(", ") : "") +
      (asked.length ? (here.length ? ". " : "") + "Already requested: " + esc(asked[0].name) + ", " + STATUS[asked[0].status].toLowerCase() : "");
    near.hidden = !near.innerHTML;
  }

  function shrink(f) {   /* any PNG, JPG or WebP → a picture small enough to keep in the database */
    return new Promise(function (ok, no) {
      var url = URL.createObjectURL(f), im = new Image();
      im.onerror = function () { URL.revokeObjectURL(url); no(new Error("read")); };
      im.onload = function () {
        URL.revokeObjectURL(url);
        var tries = [[1600, .85], [1400, .75], [1200, .65], [900, .6], [640, .5]], c = document.createElement("canvas"), out = "";
        for (var i = 0; i < tries.length; i++) {
          var k = Math.min(1, tries[i][0] / Math.max(im.naturalWidth, im.naturalHeight)), x = c.getContext("2d");
          c.width = Math.max(1, Math.round(im.naturalWidth * k)); c.height = Math.max(1, Math.round(im.naturalHeight * k));
          x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
          out = c.toDataURL("image/webp", tries[i][1]);
          if (out.indexOf("data:image/webp") !== 0) out = c.toDataURL("image/jpeg", tries[i][1]);   /* Safari writes no WebP */
          if (out.length <= IMG) return ok(out);
        }
        no(new Error("big"));
      };
      im.src = url;
    });
  }
  function setImage(data, label) {
    image = data; shot.hidden = !data; drop.hidden = !!data;
    if (data) { $("img", shot).src = data; $("[data-rq-shotname]").textContent = label || "Image"; } else { $("img", shot).removeAttribute("src"); file.value = ""; }
  }
  function take(f) {
    if (!f) return;
    if (!/^image\/(png|jpeg|webp)$/.test(f.type)) { fieldErr(file, "Use a PNG, JPG or WebP image."); return; }
    if (f.size > 20 * 1024 * 1024) { fieldErr(file, "That image is over 20 MB. Use a smaller one."); return; }
    fieldErr(file, ""); var at = ++reading; drop.classList.add("is-busy");
    shrink(f).then(function (d) { if (at === reading) { setImage(d, f.name); tell("Image added."); $("[data-rq-unshot]").focus(); } }, function () { if (at === reading) { fieldErr(file, "That image couldn't be read. Try another one."); file.value = ""; } })
      .then(function () { drop.classList.remove("is-busy"); });
  }
  file.addEventListener("change", function () { take(file.files[0]); });
  $("[data-rq-unshot]").addEventListener("click", function () { reading++; setImage(""); tell("Image removed."); file.focus(); });
  ["dragover", "dragleave", "drop"].forEach(function (t) {
    form.addEventListener(t, function (e) {
      if (!e.dataTransfer || [].indexOf.call(e.dataTransfer.types, "Files") < 0) return;
      e.preventDefault(); drop.classList.toggle("is-over", t === "dragover"); if (t === "drop") take(e.dataTransfer.files[0]);
    });
  });
  form.addEventListener("paste", function (e) { var f = e.clipboardData && [].filter.call(e.clipboardData.files, function (x) { return /^image\//.test(x.type); })[0]; if (f) { e.preventDefault(); take(f); } });
  name.addEventListener("input", function () { match(); if (name.getAttribute("aria-invalid") && name.value.trim().length > 1) fieldErr(name, ""); });

  /* the sign-in window may only open straight from a press, so the library is made ready while the form is filled in */
  form.addEventListener("focusin", function () { acct.begin(); }, { once: true });
  form.addEventListener("pointerenter", function () { acct.begin(); }, { once: true });

  function whenIn() { return new Promise(function (ok) { if (user()) return ok(user()); document.addEventListener("ug:account", function on() { if (user()) { document.removeEventListener("ug:account", on); ok(user()); } }); }); }
  form.addEventListener("submit", function (e) {
    e.preventDefault(); if (busy) return;
    var d = { name: name.value.trim().replace(/\s+/g, " "), use: use.value.trim(), image: image };
    tell("");
    if (d.name.length < 2) { fieldErr(name, "Name the component you need."); name.focus(); return; }
    var u = user(), step = u ? Promise.resolve(u) : (busy = "in", drawGo(), acct.begin().then(function () {
      if (!acct.known() && !user()) return new Promise(function (r) { setTimeout(r, 1500); });
    }).then(function () { return user() || acct.signIn().then(whenIn); }, null));
    step.catch(function (er) { er = er || {}; throw { said: acct.why(er) || "Sign in to send your request. Nothing you wrote is lost." }; }).then(function (u) {
      busy = "send"; drawGo();
      return (st.mine ? Promise.resolve(st.mine) : api.mine(u.uid)).then(function (mine) {
        var used = {}; mine.forEach(function (r) { used[r.id] = 1; });
        for (var n = 0; n < MAX && used[u.uid + "_" + n]; n++);
        if (n === MAX) throw { said: "You've sent " + MAX + " requests, the most one account can have. Delete one under Yours to send another." };
        return api.send(u.uid, u.uid + "_" + n, d).then(function () { return u; });
      });
    }).then(function () {
      busy = false; form.reset(); setImage(""); match(); drawGo(); tell("Sent. It's under Yours, and we'll mark it when it's added.");
      st.tab = st.owner ? "new" : "yours"; st.mine = null; return account();
    }).catch(function (er) { busy = false; drawGo(); tell((er && er.said) || "Couldn't send it. What you wrote is still here, so try again.", true); });
  });

  /* ---- the list */
  var tabs = $("[data-rq-tabs]"), panel = $("[data-rq-panel]");
  function later(a, b) { return (b.changed || b.at) - (a.changed || a.at); }
  function sets() {
    var all = st.owner ? st.all : st.pub, by = function (l) { return all ? all.filter(function (r) { return l.indexOf(r.status) > -1; }).sort(later) : null; };
    var out = [];
    if (st.owner) out.push(["new", "New", by(["new"])]);
    out.push(["next", "Coming up", by(["planned", "building"])], ["added", "Added", by(["added"])]);
    if (st.owner) out.push(["declined", "Not planned", by(["declined"])]);
    else if (user()) out.push(["yours", "Yours", st.mine && st.mine.slice().sort(function (a, b) { return b.at - a.at; })]);
    return out;
  }
  var EMPTY = { "new": "No new requests.", next: "Nothing coming up yet. Yours could be first.", added: "Nothing added from a request yet.", declined: "Nothing here.", yours: "You haven't asked for anything yet." };
  function row(r) {
    var can = st.owner || st.tab === "yours", open = st.open === r.id, id = "rq-" + r.id;
    var when = r.status === "added" && r.changed ? "Added " + day(r.changed) : "Requested " + day(r.at);
    return '<li class="rq__row" data-id="' + esc(r.id) + '"><div class="rq__top"><h3 class="rq__name">' + esc(r.name) + '</h3><span class="rq__st" data-st="' + r.status + '">' + (st.owner && r.status === "new" ? "New" : STATUS[r.status]) + "</span></div>" +
      '<p class="rq__meta">' + when + (r.component ? ' <a href="' + rel + r.component + '/">See ' + esc(bySlug[r.component]) + "</a>" : "") + "</p>" +
      (can ? '<button class="rq__more" type="button" aria-expanded="' + open + '" aria-controls="' + esc(id) + '" data-rq-open><span>Details<span class="rq__sr"> of ' + esc(r.name) + '</span></span><svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="m5 8 5 5 5-5"/></svg></button><div class="rq__in" id="' + esc(id) + '"' + (open ? "" : " hidden") + "></div>" : "") + "</li>";
  }
  function draw() {
    var all = sets(), had = document.activeElement && document.activeElement.getAttribute("data-rq-tab");
    if (!all.some(function (s) { return s[0] === st.tab; })) {   /* open where there is something to see */
      var first = all.filter(function (s) { return s[2] && s[2].length; })[0]; st.tab = (first || all[0])[0];
      if (!first && !st.pub && !st.pubErr) st.tab = all[0][0];
    }
    tabs.innerHTML = all.map(function (s) {
      var on = s[0] === st.tab;
      return '<button class="rq__tab" type="button" role="tab" id="rq-tab-' + s[0] + '" aria-controls="rq-panel" aria-selected="' + on + '" tabindex="' + (on ? 0 : -1) + '" data-rq-tab="' + s[0] + '">' + s[1] + (s[2] && s[2].length ? '<span class="rq__n">' + s[2].length + "</span>" : "") + "</button>";
    }).join("");
    if (had) { var back = $('[data-rq-tab="' + st.tab + '"]'); if (back) back.focus(); }
    panel.setAttribute("aria-labelledby", "rq-tab-" + st.tab);
    var list = all.filter(function (s) { return s[0] === st.tab; })[0][2], bad = st.tab === "yours" || st.owner ? st.mineErr : st.pubErr;
    panel.setAttribute("aria-busy", String(!list && !bad));
    panel.innerHTML = bad && !list ? '<p class="rq__none">Couldn\'t load the list. <button class="link" type="button" data-rq-again>Try again</button></p>'
      : !list ? '<p class="rq__none">Loading…</p>' : list.length ? '<ul class="rq__list">' + list.map(row).join("") + "</ul>" : '<p class="rq__none">' + EMPTY[st.tab] + "</p>";
    if (st.open) fill();
  }
  function find(id) { return [].concat(st.all || [], st.mine || []).filter(function (r) { return r.id === id; })[0]; }
  var kept = {};
  function fill(focus) {   /* the open row: what was written, the picture, and what can be done with it */
    var li = $$(".rq__row", panel).filter(function (x) { return x.getAttribute("data-id") === st.open; })[0], r = find(st.open); if (!li || !r) return;
    var box = $(".rq__in", li), d = kept[r.id];
    if (!d) {
      box.innerHTML = '<p class="rq__none">Loading…</p>';
      api.detail(r.id).then(function (x) { kept[r.id] = x || {}; if (st.open === r.id) fill(focus); }, function () { if (st.open === r.id) box.innerHTML = '<p class="rq__none">Couldn\'t load the details. <button class="link" type="button" data-rq-redo>Try again</button></p>'; });
      return;
    }
    var pic = picture(d.image), s = r.id;
    box.innerHTML = '<p class="rq__use">' + (d.use ? esc(d.use) : "No description.") + "</p>" + (pic ? '<img class="rq__img" src="' + pic + '" alt="Picture sent with ' + esc(r.name) + '">' : "") +
      (st.owner ? '<form class="rq__mark" data-rq-mark><label class="rq__lab" for="ms-' + s + '">Status</label><select class="rq__sel" id="ms-' + s + '" data-rq-status>' +
        Object.keys(STATUS).map(function (k) { return '<option value="' + k + '"' + (k === r.status ? " selected" : "") + ">" + (k === "new" ? "New" : STATUS[k]) + "</option>"; }).join("") + "</select>" +
        '<div class="rq__pick" data-rq-pick' + (r.status === "added" ? "" : " hidden") + '><label class="rq__lab" for="mc-' + s + '">Component</label><select class="rq__sel" id="mc-' + s + '" data-rq-comp aria-describedby="mc-' + s + '-err"><option value="">Choose one</option>' +
        comps.map(function (c) { return '<option value="' + c[0] + '"' + (c[0] === r.component ? " selected" : "") + ">" + esc(c[1]) + "</option>"; }).join("") + '</select><p class="rq__err" id="mc-' + s + '-err" hidden></p></div>' +
        '<button class="rq__save" type="submit">Save</button></form>' : "") +
      '<p class="rq__del">' + (st.sure === r.id ? '<span>Delete for good?</span> <button class="rq__danger" type="button" data-rq-drop>Delete</button> <button class="rq__ghost" type="button" data-rq-keep>Keep</button>' : '<button class="link" type="button" data-rq-sure>Delete request</button>') + "</p>" + '<p class="rq__err" role="alert" data-rq-rowerr hidden></p>';
    if (focus) { var f = $(focus, box); if (f) f.focus(); }
  }
  function rowErr(t) { var e = $("[data-rq-rowerr]", panel); if (e) { e.textContent = t; e.hidden = !t; } }

  tabs.addEventListener("click", function (e) { var b = e.target.closest("[data-rq-tab]"); if (b) { st.tab = b.getAttribute("data-rq-tab"); st.open = st.sure = ""; draw(); $('[data-rq-tab="' + st.tab + '"]').focus(); } });
  tabs.addEventListener("keydown", function (e) {
    var l = $$("[data-rq-tab]", tabs), i = l.indexOf(document.activeElement), to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: l.length - 1 }[e.key];
    if (i < 0 || to === undefined) return; e.preventDefault(); l[(to + l.length) % l.length].click();
  });
  panel.addEventListener("change", function (e) { if (e.target.matches("[data-rq-status]")) $("[data-rq-pick]", panel).hidden = e.target.value !== "added"; });
  panel.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.hasAttribute("data-rq-again")) { st.pubErr = st.mineErr = false; draw(); load(); if (acct.known()) account(); }
    else if (b.hasAttribute("data-rq-open")) {
      var id = b.closest(".rq__row").getAttribute("data-id"), was = st.open === id;
      $$("[data-rq-open]", panel).forEach(function (x) { x.setAttribute("aria-expanded", "false"); var i = x.nextSibling; i.hidden = true; i.innerHTML = ""; });
      st.open = was ? "" : id; st.sure = ""; if (!was) { b.setAttribute("aria-expanded", "true"); b.nextSibling.hidden = false; fill(); }
    }
    else if (b.hasAttribute("data-rq-redo")) fill();
    else if (b.hasAttribute("data-rq-sure")) { st.sure = st.open; fill("[data-rq-keep]"); }
    else if (b.hasAttribute("data-rq-keep")) { st.sure = ""; fill("[data-rq-sure]"); }
    else if (b.hasAttribute("data-rq-drop") && b.getAttribute("aria-disabled") !== "true") {
      var gone = st.open; b.setAttribute("aria-disabled", "true"); b.textContent = "Deleting…";
      api.drop(gone).then(function () {
        ["pub", "mine", "all"].forEach(function (k) { if (st[k]) st[k] = st[k].filter(function (r) { return r.id !== gone; }); });
        st.open = st.sure = ""; delete kept[gone]; tell(""); draw(); $('[data-rq-tab="' + st.tab + '"]').focus(); say("Request deleted");
      }, function () { st.sure = ""; fill("[data-rq-sure]"); rowErr("Couldn't delete it. Try again."); });
    }
  });
  panel.addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target, s = $("[data-rq-status]", f).value, sel = $("[data-rq-comp]", f), c = s === "added" ? sel.value : "", b = $(".rq__save", f), r = find(st.open);
    if (b.getAttribute("aria-disabled") === "true" || !r) return;
    fieldErr(sel, s === "added" && !c ? "Choose the component it became." : ""); if (s === "added" && !c) { sel.focus(); return; }
    b.setAttribute("aria-disabled", "true"); b.textContent = "Saving…"; rowErr("");
    api.mark(r.id, s, c).then(function () {
      [st.all, st.mine, st.pub].forEach(function (l) { (l || []).forEach(function (x) { if (x.id === r.id) { x.status = s; x.component = c; x.changed = Date.now(); } }); });
      if (st.pub) { st.pub = st.pub.filter(function (x) { return x.id !== r.id; }); if (PUBLIC.indexOf(s) > -1) st.pub.push(r); }
      st.open = ""; draw(); $('[data-rq-tab="' + st.tab + '"]').focus(); say(r.name + ": " + (s === "new" ? "New" : STATUS[s]));
    }, function () { b.removeAttribute("aria-disabled"); b.textContent = "Save"; rowErr("Couldn't save it. Try again."); });
  });

  /* ---- loading */
  function load() { return api.list().then(function (l) { st.pub = l; st.pubErr = false; }, function () { st.pubErr = true; }).then(function () { draw(); match(); }); }
  function account() {
    var u = user(); drawGo();
    if (!u) { st.mine = st.all = null; st.owner = false; st.open = ""; if (!busy) tell(""); draw(); return Promise.resolve(); }
    return api.owner(u.uid).then(function (o) { return Promise.all([api.mine(u.uid), o ? api.all() : null]).then(function (x) { if (!user() || user().uid !== u.uid) return; var was = st.owner; st.mine = x[0]; st.all = x[1]; st.owner = o; st.mineErr = false; if (o && !was) st.tab = "new"; }); })
      .catch(function () { st.mineErr = true; }).then(draw);
  }
  document.addEventListener("ug:account", function () { if (busy) { drawGo(); return; } st.mine = null; account(); });
  var ask = new URLSearchParams(location.search).get("name"); if (ask) { name.value = ask.trim().slice(0, 60); }
  drawGo(); draw(); load(); if (acct.known()) account(); else if (acct.returning()) acct.begin();
})();
