/* UI Gallery · settings.js · settings that save as they change, for data-ug="settings". MIT, no dependencies.
   Parts are found by their class suffix under the root's first class: __row (with data-name; a row that depends on a
   switch also has data-parent="<that row's data-name>"), one control per row (a checkbox with role="switch" or a
   <select>; rows that hold only a button are left alone), __label, __fail (shipped hidden, holding __error and a
   __retry button), __why (the reason a dependent row is off), __lock (marks a row decided elsewhere), __foot (the
   Save changes button) and __status (a role="status" line with data-on, data-off and data-set sentences).
   - Without this script the markup is an ordinary form: native controls and a Save changes button. Once running, the
     script hides __foot and saves each row as it changes; Enter no longer submits the form.
   - The script sends nothing itself. Each change fires a cancelable "ug:setting" event on the row (it bubbles), with
     detail { name, value, control, row, resolve(), reject(text) }. value is true or false for a switch and the
     option's value for a select. Your listener saves it and answers:
       form.addEventListener("ug:setting", function (e) {
         e.preventDefault();                                    // "I'll answer this"
         save(e.detail.name, e.detail.value).then(e.detail.resolve, function () { e.detail.reject(); });
       });
     Calling resolve() or reject() straight away works too. A change that was claimed with preventDefault() and not
     answered in 10 seconds counts as failed.
   - While it waits the row has data-state="saving"; on resolve() data-state="saved", which is removed after about
     two seconds. The status line then says data-on, data-off or data-set once, with {label} and {value} filled in
     ("Weekly digest turned on. Saved."). A newer change to the same row replaces an older one that is still waiting.
   - On reject() the control goes back to the value last saved, the row gets data-state="error", __fail is shown and
     the status line says the __error text (reject("…") replaces that text first). Retry puts focus back on the
     control, applies the same change and saves again.
   - A row with data-parent is disabled while that switch is off: __why is shown and its id is added to the control's
     aria-describedby, and both are undone when the switch goes on. A row with a __lock is never touched.
   - If nothing answers a change (no listener called preventDefault(), resolve() or reject()), the script steps back:
     Save changes is shown again and the panel is a plain form from then on. A row is never marked Saved on a guess.
   - On the UI Gallery's own pages (<html class="ug-js">) there is no server, so a timer answers instead, and a row
     with data-demo="fail" fails once. The gallery's "failed save" demos also flip a switch back themselves; the
     script shows that as a failed save. None of this happens anywhere else.
   - A row drawn with data-state already set (a still frame of a state) is left as it is until someone changes it. */
(function () {
  "use strict";
  var SEL = '[data-ug="settings"]';
  var GALLERY = document.documentElement.classList.contains("ug-js");
  var DEMO_MS = 900, SHOW_MS = 2400, WAIT_MS = 10000;
  var warned = false;

  function all(root, name) { return Array.prototype.slice.call(root.querySelectorAll("." + root.classList[0] + "__" + name)); }
  function one(root, scope, name) { return scope.querySelector("." + root.classList[0] + "__" + name); }
  function control(row) { return row.querySelector('input[type="checkbox"], select'); }
  function value(ctl) { return ctl.type === "checkbox" ? ctl.checked : ctl.value; }
  function put(ctl, v) { if (ctl.type === "checkbox") ctl.checked = !!v; else ctl.value = v; }
  function rowOf(root, el) { return el && el.closest ? el.closest("." + root.classList[0] + "__row") : null; }
  function fill(text, label, val) { return String(text || "").split("{label}").join(label).split("{value}").join(val); }

  function describe(ctl, id, add) {   /* add or remove one id in aria-describedby */
    if (!id) return;
    var ids = (ctl.getAttribute("aria-describedby") || "").split(/\s+/).filter(function (x) { return x && x !== id; });
    if (add) ids.push(id);
    if (ids.length) ctl.setAttribute("aria-describedby", ids.join(" ")); else ctl.removeAttribute("aria-describedby");
  }

  function say(root, text) {
    var status = one(root, root, "status");
    if (!status) return;
    clearTimeout(root._ugSay);
    status.textContent = "";
    root._ugSay = setTimeout(function () { status.textContent = text; }, 40);
  }

  function fail(root, row, show) {
    var panel = one(root, row, "fail");
    if (panel) panel.hidden = !show;
  }

  /* rows that depend on a switch follow it, in document order so a chain of them settles in one pass */
  function sync(root) {
    var rows = all(root, "row");
    rows.forEach(function (row) {
      var parent = row.getAttribute("data-parent"), ctl = control(row) || row.querySelector("button");
      if (!parent || !ctl || one(root, row, "lock")) return;
      var above = rows.filter(function (r) { return r.getAttribute("data-name") === parent; })[0];
      var pc = above && control(above);
      var off = !(pc && pc.checked && !pc.disabled);
      var why = one(root, row, "why");
      ctl.disabled = off;
      if (why) { why.hidden = !off; describe(ctl, why.id, off); }
      if (off && row.getAttribute("data-state") === "error") { row.removeAttribute("data-state"); fail(root, row, false); }
    });
  }

  function saved(root, row, ctl, want, token) {
    var status = one(root, root, "status"), label = one(root, row, "label");
    var name = label ? label.textContent.trim() : (row.getAttribute("data-name") || "");
    var text = "";
    row._ugSaved = want;
    row.setAttribute("data-state", "saved");
    if (status) {
      if (ctl.type === "checkbox") text = fill(status.getAttribute(want ? "data-on" : "data-off"), name, "");
      else text = fill(status.getAttribute("data-set"), name, ctl.selectedIndex > -1 ? ctl.options[ctl.selectedIndex].text.trim() : ctl.value);
    }
    if (text) say(root, text);
    row._ugTimer = setTimeout(function () {
      if (token === row._ugToken && row.getAttribute("data-state") === "saved") row.removeAttribute("data-state");
    }, SHOW_MS);
  }

  function failed(root, row, ctl, text) {
    var error = one(root, row, "error");
    if (row._ugSaved !== undefined) put(ctl, row._ugSaved);
    sync(root);
    if (error && text) error.textContent = text;
    row.setAttribute("data-state", "error");
    fail(root, row, true);
    if (error) say(root, error.textContent.trim());
  }

  /* nothing answered: stop pretending, and be the plain form the markup already is */
  function plain(root, row) {
    var foot = one(root, root, "foot");
    root._ugPlain = true;
    row.removeAttribute("data-state");
    if (foot) foot.hidden = false;
    if (!warned && window.console && console.warn) {
      warned = true;
      console.warn('settings.js: no listener answered "ug:setting", so the panel shows Save changes again. Call event.preventDefault(), then detail.resolve() or detail.reject().');
    }
  }

  function save(root, row, ctl, want) {
    var token = (row._ugToken = (row._ugToken || 0) + 1), done = false;
    clearTimeout(row._ugTimer);
    row._ugWant = want;
    fail(root, row, false);
    row.setAttribute("data-state", "saving");
    sync(root);
    function settle(ok, text) {
      if (done || token !== row._ugToken) return;
      done = true;
      clearTimeout(row._ugTimer);
      if (ok) saved(root, row, ctl, want, token); else failed(root, row, ctl, text);
    }
    var claimed = !row.dispatchEvent(new CustomEvent("ug:setting", { bubbles: true, cancelable: true, detail: {
      name: row.getAttribute("data-name"), value: want, control: ctl, row: row,
      resolve: function () { settle(true); }, reject: function (text) { settle(false, typeof text === "string" ? text : ""); } } }));
    if (done) return;
    if (claimed) { row._ugTimer = setTimeout(function () { settle(false, ""); }, WAIT_MS); return; }
    if (GALLERY) {
      row._ugTimer = setTimeout(function () {
        var bad = row.getAttribute("data-demo") === "fail" && !row._ugFailed;
        row._ugFailed = true;
        settle(!bad, "");
      }, DEMO_MS);
      return;
    }
    plain(root, row);
  }

  function wire(root) {
    if (root._ugSettings) return;
    root._ugSettings = true;
    var foot = one(root, root, "foot");
    if (foot) foot.hidden = true;
    all(root, "row").forEach(function (row) { var ctl = control(row); if (ctl) row._ugSaved = value(ctl); });
    sync(root);

    root.addEventListener("change", function (e) {
      var ctl = e.target, row = rowOf(root, ctl);
      if (!row || ctl !== control(row)) return;
      if (root._ugPlain) { sync(root); return; }
      if (GALLERY && ctl.dataset.ugBack) {   /* the gallery's own "failed save" demo has just flipped the switch back */
        row._ugToken = (row._ugToken || 0) + 1;
        clearTimeout(row._ugTimer);
        row._ugSaved = value(ctl);
        failed(root, row, ctl, "");
        return;
      }
      save(root, row, ctl, value(ctl));
    });

    root.addEventListener("click", function (e) {
      var retry = e.target.closest ? e.target.closest("." + root.classList[0] + "__retry") : null;
      var row = retry && rowOf(root, retry), ctl = row && control(row);
      if (!ctl || ctl.disabled) return;
      var want = row._ugWant !== undefined ? row._ugWant : (ctl.type === "checkbox" ? !ctl.checked : ctl.value);
      ctl.focus();            /* before Retry is hidden, so focus is never dropped */
      put(ctl, want);
      save(root, row, ctl, want);
    });

    root.addEventListener("submit", function (e) { if (!root._ugPlain) e.preventDefault(); });
  }

  function init(scope) {
    var s = scope || document;
    if (s.matches && s.matches(SEL)) wire(s);
    Array.prototype.forEach.call(s.querySelectorAll ? s.querySelectorAll(SEL) : [], wire);
  }

  function start() {
    init(document);
    if (!window.MutationObserver) return;
    new MutationObserver(function (list) {   /* panels added later (a dialog's content, the gallery's Inspector) */
      list.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) init(n); });
      });
    }).observe(document.body, { childList: true, subtree: true });
  }

  window.UGSettings = { wire: wire, init: init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
