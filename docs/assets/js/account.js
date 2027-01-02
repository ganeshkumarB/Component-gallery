/* Kalai Kit · optional sign in. Nothing on the site needs an account; signing in with Google only keeps the two lists
   this browser already holds (saved styles in ug-saved, favourite components in ug-fav) the same on every device.

   The project's settings come from <meta name="ug-signin"> (SITE["signin"] in tools/build.py; setup in account/README.md).
   Without it this file is not even on the page. With it, the sign-in library (Firebase, from gstatic.com) is fetched
   only when the account button is opened, or when this browser is already signed in: a visitor who never signs in
   sends nothing to Google.

   Where the lists live: one document per person, users/<their id>, { saved: [...], fav: [...] }. The rules in
   account/firestore.rules let a person read and write their own document and nobody else's.

   How the two copies meet:
     first sign in on a browser    both lists are joined (nothing saved here or there is lost), then written to both
     a later visit, signed in      the account's lists replace the browser's
     a change here                 written to the account a moment later; until that lands the browser is marked as
                                   ahead (ug-acct-dirty), and a visit that starts that way joins the lists again
     sign out                      the lists stay in this browser; they just stop following the account
     delete account                the document and the account are removed; the lists stay in this browser */
(function () {
  "use strict";
  var meta = document.querySelector('meta[name="ug-signin"]'); if (!meta) return;
  var cfg = null; try { cfg = JSON.parse(meta.content); } catch (e) {}
  var tools = document.querySelector(".nav__tools");
  if (!cfg || !cfg.apiKey || !cfg.projectId || !tools) return;
  var rel = meta.getAttribute("data-rel") || "";
  /* the WhatsApp channel (SITE["channel"]): an invitation above the Google button. Following can't be checked from
     here, so it is asked, never required. */
  var chan = /^https:\/\/(www\.)?whatsapp\.com\/channel\//.test(meta.getAttribute("data-channel") || "") ? meta.getAttribute("data-channel") : "";
  var SDK = "https://www.gstatic.com/firebasejs/11.0.2/";
  var K = { saved: "ug-saved", fav: "ug-fav", acct: "ug-acct", dirty: "ug-acct-dirty" };
  var LIMIT = { saved: 500, fav: 200 }, RE = { saved: /^[a-z0-9-]+:[a-z0-9-]+$/, fav: /^[a-z0-9-]+$/ };
  var local = /^(localhost$|127\.|\[::1\]|0\.0\.0\.0$)/.test(location.hostname);

  /* ---- the two lists in this browser */
  function flag(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} return null; }
  function clean(k, v) {
    var seen = {}, out = [];
    (Array.isArray(v) ? v : []).forEach(function (x) { if (typeof x === "string" && x.length <= 80 && RE[k].test(x) && !seen[x]) { seen[x] = 1; out.push(x); } });
    return out.slice(0, LIMIT[k]);
  }
  function get(k) { try { return clean(k, JSON.parse(localStorage.getItem(K[k]) || "[]")); } catch (e) { return []; } }
  function mine() { return { saved: get("saved"), fav: get("fav") }; }
  function join(a, b) { return a.concat(b.filter(function (x) { return a.indexOf(x) < 0; })); }
  function same(a, b) { return a.saved.join() === b.saved.join() && a.fav.join() === b.fav.join(); }
  var applying = false;
  function apply(next) { /* the account's lists into this browser, then every page part that draws them is told */
    applying = true;
    ["saved", "fav"].forEach(function (k) { try { localStorage.setItem(K[k], JSON.stringify(next[k])); } catch (e) {} });
    if (window.UGSaved) UGSaved.sync();
    ["saved", "fav"].forEach(function (k) { try { window.dispatchEvent(new StorageEvent("storage", { key: K[k] })); } catch (e) {} });
    document.dispatchEvent(new CustomEvent("ug:favs"));
    applying = false;
  }

  /* ---- the service. Everything below this block only knows these six calls, so the checks can stand in for it
     on a local address (window.UGAccountBackend) without a Google account. */
  function firebase() {
    var A, F, auth, db, ready;
    function boot() {
      return ready || (ready = Promise.all([import(SDK + "firebase-app.js"), import(SDK + "firebase-auth.js"), import(SDK + "firebase-firestore-lite.js")]).then(function (m) {
        var app = m[0].initializeApp(cfg); A = m[1]; F = m[2]; auth = A.getAuth(app); db = F.getFirestore(app);
      }, function (e) { ready = null; throw e; }));
    }
    function who(u) { return u ? { uid: u.uid, name: u.displayName || "", email: u.email || "" } : null; }
    function doc(uid) { return F.doc(db, "users", uid); }
    return {
      start: function (onUser) { return boot().then(function () { A.onAuthStateChanged(auth, function (u) { onUser(who(u)); }); }); },
      signIn: function () { return A.signInWithPopup(auth, new A.GoogleAuthProvider()); },
      signOut: function () { return A.signOut(auth); },
      read: function (uid) { return F.getDoc(doc(uid)).then(function (s) { return s.exists() ? s.data() : null; }); },
      fire: function () { return boot().then(function () { return { F: F, db: db }; }); },   /* requests.js keeps its own documents */
      write: function (uid, d) { return F.setDoc(doc(uid), { saved: d.saved, fav: d.fav, at: F.serverTimestamp() }); },
      remove: function (again) {
        var u = auth.currentUser; if (!u) return Promise.resolve();
        return (again ? A.reauthenticateWithPopup(u, new A.GoogleAuthProvider()) : Promise.resolve())
          .then(function () { return F.getDocs(F.query(F.collection(db, "requests"), F.where("uid", "==", u.uid))); })
          .then(function (all) {   /* what they asked for goes with the account, pictures included */
            return Promise.all(all.docs.map(function (r) { var b = F.writeBatch(db); b.delete(r.ref); b.delete(F.doc(db, "requestDetails", r.id)); return b.commit(); }));
          })
          .then(function () { return F.deleteDoc(doc(u.uid)); }).then(function () { return A.deleteUser(u); });
      }
    };
  }
  var backend = (local && window.UGAccountBackend) || firebase();

  /* ---- the button and its panel */
  var G = '<svg class="acct__g" viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path fill="#4285F4" d="M17.64 9.2c0-.64-.06-1.25-.16-1.84H9v3.48h4.84a4.14 4.14 0 0 1-1.8 2.72v2.26h2.92c1.7-1.57 2.68-3.88 2.68-6.62z"/><path fill="#34A853" d="M9 18c2.43 0 4.47-.8 5.96-2.18l-2.92-2.26c-.8.54-1.84.86-3.04.86-2.34 0-4.32-1.58-5.03-3.7H.96v2.33A9 9 0 0 0 9 18z"/><path fill="#FBBC05" d="M3.97 10.72a5.41 5.41 0 0 1 0-3.44V4.95H.96a9 9 0 0 0 0 8.1l3.01-2.33z"/><path fill="#EA4335" d="M9 3.58c1.32 0 2.5.45 3.44 1.35l2.58-2.58A8.97 8.97 0 0 0 9 0 9 9 0 0 0 .96 4.95l3.01 2.33C4.68 5.16 6.66 3.58 9 3.58z"/></svg>';
  var PERSON = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><circle cx="10" cy="7" r="3.2"/><path d="M3.8 17c.6-3 3.1-4.8 6.2-4.8s5.6 1.8 6.2 4.8"/></svg>';
  function icon(d) { return '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false">' + d + "</svg>"; }
  var I = { star: '<path d="m10 3 2.1 4.4 4.9.6-3.6 3.3.9 4.8L10 13.8l-4.3 2.3.9-4.8L3 8l4.9-.6z"/>', out: '<path d="M8 4H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/><path d="M12.5 13.5 16 10l-3.5-3.5M16 10H8"/>',
    bin: '<path d="M4 6h12M8 6V4h4v2M6 6l.7 10h6.6L14 6"/>', lock: '<rect x="4.5" y="9" width="11" height="7.5" rx="2"/><path d="M7 9V6.8a3 3 0 0 1 6 0V9"/>' };
  function channel() {
    if (!chan) return "";
    var mark = document.querySelector(".side__wa .ico");   /* the left column carries the channel's real mark on every page */
    return '<a class="acct__chan" href="' + esc(chan) + '" target="_blank" rel="noopener"><span class="acct__wa">' + (mark ? mark.outerHTML : "") + "</span><span><strong>Join the WhatsApp community</strong>" +
      '<small>New styles, first</small></span><span class="acct__new">Opens WhatsApp</span></a>';
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function say(t) { if (window.UGCopy && UGCopy.say) UGCopy.say(t); }
  function count(n, one, many) { return n + " " + (n === 1 ? one : many); }

  var box = document.createElement("div"); box.className = "acct";
  box.innerHTML = '<button class="side__btn acct__btn" type="button" aria-expanded="false" aria-controls="ug-acct" aria-haspopup="dialog"></button>' +
    '<div class="acct__pop" id="ug-acct" role="dialog" aria-labelledby="ug-acct-h" hidden></div>';
  tools.insertBefore(box, tools.querySelector("[data-menu]"));
  var btn = box.firstChild, pop = box.lastChild;

  /* what the panel shows: user (null when signed out), known (the service has answered), view, sync state, a message */
  var st = { user: null, known: false, loading: false, view: "main", sync: "", busy: "", err: "", reauth: false };

  /* the collection page says its list is kept in this browser only: signed in, that is no longer the whole truth */
  var blurb = document.querySelector("[data-coll-blurb]"), ONLY = "Kept in this browser only.";
  function drawBlurb() {
    if (!blurb) return; var t = blurb.textContent;
    if (st.user && t.indexOf(ONLY) > -1) blurb.textContent = t.replace(ONLY, "Synced with your account.");
    else if (!st.user && t.indexOf("Synced with your account.") > -1) blurb.textContent = t.replace("Synced with your account.", ONLY);
  }
  function drawBtn() {
    drawBlurb();
    var u = st.user, label = u ? "Account: " + (u.name || u.email || "signed in") : "Sign in";
    btn.innerHTML = u ? '<span class="acct__dot" aria-hidden="true">' + esc(((u.name || u.email || "?").trim()[0] || "?").toUpperCase()) + "</span>" : PERSON;
    btn.setAttribute("aria-label", label); btn.title = label;
  }
  function syncLine() {
    var m = mine(), have = count(m.saved.length, "style", "styles") + (m.fav.length ? ", " + count(m.fav.length, "component", "components") : "");
    if (st.sync === "busy") return '<p class="acct__sync" role="status">Syncing…</p>';
    if (st.sync === "fail") return '<p class="acct__sync acct__sync--bad" role="status">Couldn\'t sync. Your changes are kept in this browser.</p><button class="acct__link" type="button" data-acct-do="retry">Try again</button>';
    return '<p class="acct__sync" role="status"><svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="m4 10 4 4 8-8"/></svg>Synced · ' + have + "</p>";
  }
  function draw(focus) {
    var u = st.user, h, err = st.err ? '<p class="acct__err" role="alert">' + esc(st.err) + "</p>" : "";
    if (!u) {
      var wait = st.loading || st.busy === "in";
      h = '<h2 class="acct__h" id="ug-acct-h">Your collection, everywhere</h2>' +
        '<p class="acct__p">Sign in to keep what you save on every device. The rest works without it.</p>' +
        channel() +
        '<button class="acct__google" type="button" data-acct-do="in"' + (wait ? ' aria-disabled="true"' : "") + ">" + G + "<span>" + (st.busy === "in" ? "Waiting for Google…" : st.loading ? "Getting ready…" : "Continue with Google") + "</span></button>" + err +
        '<p class="acct__fine">We keep your name, email and saved list. <a href="' + rel + 'privacy/">Privacy</a></p>';
    } else if (st.view === "delete") {
      h = '<h2 class="acct__h" id="ug-acct-h">Delete your account?</h2>' +
        '<p class="acct__p">This removes your saved list, your requests and your account from our server. It can\'t be undone. The styles saved in this browser stay here.</p>' + err +
        '<div class="acct__row"><button class="acct__danger" type="button" data-acct-do="delete"' + (st.busy === "delete" ? ' aria-disabled="true"' : "") + ">" + (st.busy === "delete" ? "Deleting…" : "Delete account") + "</button>" +
        '<button class="acct__ghost" type="button" data-acct-do="back">Cancel</button></div>';
    } else {
      h = '<div class="acct__id"><span class="acct__dot acct__dot--lg" aria-hidden="true">' + esc(((u.name || u.email || "?").trim()[0] || "?").toUpperCase()) + "</span>" +
        '<div><h2 class="acct__h" id="ug-acct-h">' + esc(u.name || "Signed in") + "</h2>" + (u.email ? '<p class="acct__mail">' + esc(u.email) + "</p>" : "") + "</div></div>" +
        '<div class="acct__state">' + syncLine() + "</div>" + err +
        '<div class="acct__menu"><a href="' + rel + 'collection/">' + icon(I.star) + "Your collection</a>" +
        '<a href="' + rel + 'privacy/">' + icon(I.lock) + "Privacy</a>" +
        '<button type="button" data-acct-do="out"' + (st.busy === "out" ? ' aria-disabled="true"' : "") + ">" + icon(I.out) + (st.busy === "out" ? "Signing out…" : "Sign out") + "</button>" +
        '<button type="button" data-acct-do="ask-delete">' + icon(I.bin) + "Delete account…</button></div>";
    }
    /* the panel is redrawn whole, so the control that had focus is found again by what it does */
    var at = document.activeElement, had = pop.contains(at) ? at.getAttribute("data-acct-do") || at.getAttribute("href") || "" : null;
    pop.innerHTML = h; drawBtn();
    if ((focus || had !== null) && !pop.hidden) {
      var f = null;
      if (had && !focus) [].some.call(pop.querySelectorAll("button, a"), function (x) { return (x.getAttribute("data-acct-do") || x.getAttribute("href")) === had && (f = x); });
      f = f || pop.querySelector("[data-acct-do=in]") || (st.view === "delete" && pop.querySelector("[data-acct-do=back]")) || pop.querySelector("button:not([aria-disabled]), a[href]") || pop.querySelector("button, a"); if (f) f.focus();
    }
  }
  function set(patch, focus) { for (var k in patch) st[k] = patch[k]; draw(focus); }

  function open() {
    pop.hidden = false; btn.setAttribute("aria-expanded", "true"); st.err = ""; st.view = "main"; draw(true);
    if (!st.known) begin();
  }
  function shut(back) { if (pop.hidden) return; pop.hidden = true; btn.setAttribute("aria-expanded", "false"); if (back) btn.focus(); }
  btn.addEventListener("click", function () { if (pop.hidden) open(); else shut(true); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) { e.stopPropagation(); shut(true); } }, true);
  document.addEventListener("pointerdown", function (e) { if (!pop.hidden && !box.contains(e.target)) shut(false); });
  box.addEventListener("focusout", function (e) { if (!pop.hidden && e.relatedTarget && !box.contains(e.relatedTarget)) shut(false); });

  /* ---- the service's answers */
  var started = null;
  function begin() {
    if (started) return started;
    set({ loading: true });
    return (started = backend.start(onUser).then(function () { set({ loading: false }); }, function () {
      started = null; set({ loading: false, known: false, err: "Couldn't reach the sign-in service. Check your connection and try again." });
    }));
  }
  function onUser(u) {
    var first = !st.known, was = st.user;
    st.known = true; st.user = u; st.busy = ""; st.view = "main";
    document.dispatchEvent(new CustomEvent("ug:account"));
    if (!u) { flag(K.acct, null); flag(K.dirty, null); st.sync = ""; draw(!first && !!was); return; }
    var fresh = flag(K.acct) !== u.uid;
    draw(!first && !was);
    pull(fresh).then(function (ok) { if (ok && fresh) { var m = mine(); say("Signed in" + (u.name ? " as " + u.name : "") + " · " + count(m.saved.length, "style", "styles") + " in your collection"); } });
  }
  var stamp = 0, pulled = 0;
  function pull(fresh) { /* → true when this browser and the account hold the same lists */
    var u = st.user; if (!u) return Promise.resolve(false);
    set({ sync: "busy" });
    return backend.read(u.uid).then(function (cloud) {
      if (!st.user || st.user.uid !== u.uid) return false;
      var here = mine(), there = cloud ? { saved: clean("saved", cloud.saved), fav: clean("fav", cloud.fav) } : null;
      var ahead = fresh || flag(K.dirty) === "1";
      var next = !there ? here : ahead ? { saved: join(there.saved, here.saved).slice(0, LIMIT.saved), fav: join(there.fav, here.fav).slice(0, LIMIT.fav) } : there;
      if (!same(next, here)) apply(next);
      flag(K.acct, u.uid); pulled = Date.now();
      if (there && same(next, there)) { flag(K.dirty, null); return true; }
      var at = ++stamp;
      return backend.write(u.uid, next).then(function () { if (at === stamp) flag(K.dirty, null); return true; });
    }).then(function (ok) { if (ok !== false) set({ sync: "" }); return ok; }, function () { set({ sync: "fail" }); return false; });
  }
  var timer = 0;
  function changed() { /* a star pressed, a favourite added, the collection cleared or kept from a shared link */
    if (applying || !st.user) return;
    flag(K.dirty, "1"); clearTimeout(timer); timer = setTimeout(push, 700);
  }
  function push() {
    var u = st.user; if (!u) return;
    var at = ++stamp; set({ sync: "busy" });
    backend.write(u.uid, mine()).then(function () { if (at !== stamp) return; flag(K.dirty, null); set({ sync: "" }); }, function () { if (at === stamp) set({ sync: "fail" }); });
  }
  ["ug:store", "ug:saved", "ug:favs"].forEach(function (n) { document.addEventListener(n, changed); });
  window.addEventListener("pagehide", function () { if (timer) { clearTimeout(timer); timer = 0; push(); } });
  /* coming back to a tab left open: another device may have saved something since */
  document.addEventListener("visibilitychange", function () { if (!document.hidden && st.user && flag(K.dirty) !== "1" && Date.now() - pulled > 30000) pull(false); });

  var MSG = {
    "auth/popup-blocked": "Your browser blocked the Google window. Allow pop-ups for this site, then try again.",
    "auth/network-request-failed": "Couldn't reach Google. Check your connection and try again.",
    "auth/too-many-requests": "Too many tries. Wait a minute, then try again."
  };
  pop.addEventListener("click", function (e) {
    var b = e.target.closest("[data-acct-do]"); if (!b || b.getAttribute("aria-disabled") === "true") return;
    var what = b.getAttribute("data-acct-do");
    if (what === "in") {
      set({ busy: "in", err: "" });
      backend.signIn().then(function () { /* onUser draws the signed-in panel */ }, function (er) {
        var code = (er && er.code) || "", quiet = code === "auth/popup-closed-by-user" || code === "auth/cancelled-popup-request" || code === "auth/user-cancelled";
        set({ busy: "", err: quiet ? "" : MSG[code] || "Sign in didn't work. Try again." });
      });
    } else if (what === "out") {
      set({ busy: "out", err: "" });
      backend.signOut().then(function () { say("Signed out. Your saved styles stay in this browser."); }, function () { set({ busy: "", err: "Couldn't sign out. Try again." }); });
    } else if (what === "retry") { if (pulled) push(); else pull(flag(K.dirty) === "1"); }   /* once the lists have met, this browser is the newer copy */
    else if (what === "ask-delete") { set({ view: "delete", err: "", reauth: false }, true); }
    else if (what === "back") { set({ view: "main", err: "" }, true); }
    else if (what === "delete") {
      set({ busy: "delete", err: "" });
      backend.remove(st.reauth).then(function () { say("Account deleted. The styles saved in this browser are still here."); }, function (er) {
        var code = (er && er.code) || "";
        if (code === "auth/requires-recent-login") set({ busy: "", reauth: true, err: "Google needs you to sign in again before deleting. Press Delete account once more." });
        else set({ busy: "", err: MSG[code] || "Couldn't delete the account. Try again." });
      });
    }
  });

  /* for the requests page (requests.js): who is signed in, and the same service */
  window.UGAccount = {
    user: function () { return st.user; }, known: function () { return st.known; }, returning: function () { return !!flag(K.acct); },
    begin: begin, signIn: function () { return backend.signIn(); }, fire: function () { return backend.fire(); }, google: G,
    why: function (er) {   /* the words for a sign in that didn't happen; empty when the person closed the window themself */
      var c = (er && er.code) || ""; return /popup-closed-by-user|cancelled-popup-request|user-cancelled/.test(c) ? "" : MSG[c] || "Sign in didn't work. Try again.";
    }
  };

  draw(false);
  /* already signed in on this browser: catch up quietly once the page is idle */
  if (flag(K.acct)) (window.requestIdleCallback || function (f) { setTimeout(f, 1200); })(function () { begin(); });
})();
