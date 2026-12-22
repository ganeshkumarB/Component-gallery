/* UI Gallery · permissions.js · permission matrices: Select all per area, dependencies and unsaved changes. MIT, no dependencies.
   Works by event delegation on <form data-ug="permissions">, so matrices added later need no setup, and everything
   is scoped to the form an event comes from, so many matrices can share a page.
   - Select all (data-ug="perm-all") checks or clears every editable box of its role in its area (its <tbody>). It shows
     the mixed state (input.indeterminate, announced as "mixed") when some are on; data-mixed in the HTML is the same
     look before this script runs. Locked and inherited (disabled) boxes are left alone.
   - Dependencies: a box with data-needs="inv-view" ticks that permission in the same role when it is ticked, marks it
     data-by and says why; clearing a needed permission clears the ones that need it. Both are announced.
   - Unsaved changes: each box is compared with its saved value. Changed cells get data-changed="add" or "remove" and a
     note that describes the box; the role="status" line counts them and the list under it says each in words. Discard
     (a reset button) returns every box to its saved value.
   Saving, saved and failed are yours to set: data-state="saving" (with aria-disabled on Save), "saved" or "error",
   and the status line's text. While the form is saving, or Save has aria-disabled="true", this script stops a
   second submit (a double click, Enter again) before your handler sees it, and boxes can't be changed or
   discarded until you set "saved" or "error", so nothing edited mid-save is silently lost. The narrow role picker needs no script (CSS :has() on the chosen option). */
(function () {
  var SEL = 'form[data-ug="permissions"]';
  function $$(sel, el) { return Array.prototype.slice.call(el.querySelectorAll(sel)); }
  function pre(form) { return form.classList[0]; }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function boxes(form) { return $$('input[type="checkbox"][data-perm]', form); }
  function box(form, role, perm) { return form.querySelector('input[data-role="' + role + '"][data-perm="' + perm + '"]'); }
  function name(form, perm) {   /* the permission's short name, from its row header */
    var b = form.querySelector('input[data-perm="' + perm + '"]'), row = b && b.closest("tr"), n = row && row.querySelector("." + pre(form) + "__name");
    return n ? n.textContent : perm;
  }
  /* the saved value: what the server rendered, before any unsaved change it marked (data-changed) */
  function prime(form) {
    if (form._perm) return;
    form._perm = true;
    boxes(form).forEach(function (b) {
      var ch = b.closest("td").getAttribute("data-changed");
      b._saved = ch === "add" ? false : ch === "remove" ? true : b.defaultChecked;
    });
  }

  function syncAll(form) {
    $$('input[data-ug="perm-all"]', form).forEach(function (all) {
      var list = $$('input[data-role="' + all.getAttribute("data-role") + '"][data-perm]:not(:disabled)', all.closest("tbody"));
      all.removeAttribute("data-mixed");
      if (!list.length || all.disabled) return;
      var n = list.filter(function (i) { return i.checked; }).length;
      all.checked = n === list.length;
      all.indeterminate = n > 0 && n < list.length;
    });
  }

  function note(form, b, text) {
    var c = pre(form), td = b.closest("td"), el = td.querySelector("." + c + "__note");
    if (!text) {
      if (el) { if (b.getAttribute("aria-describedby") === el.id) b.removeAttribute("aria-describedby"); el.remove(); }
      return;
    }
    if (!el) {
      var title = form.querySelector("[id]");
      el = document.createElement("span");
      el.className = c + "__note";
      el.id = (title ? title.id : "perm") + "-" + b.getAttribute("data-role") + "-" + b.getAttribute("data-perm");
      td.appendChild(el);
    }
    el.textContent = text;
    b.setAttribute("aria-describedby", el.id);
  }

  function sync(form, said) {
    var c = pre(form), d = form.dataset, list = form.querySelector("." + c + "__changes"), status = form.querySelector("." + c + "__bar [role=\"status\"]");
    var n = 0;
    if (list) list.textContent = "";
    boxes(form).forEach(function (b) {
      if (b.disabled) return;
      var td = b.closest("td"), on = b.checked, diff = on !== b._saved;
      if (!diff || !on) b.removeAttribute("data-by");
      if (!diff) { td.removeAttribute("data-changed"); note(form, b, ""); return; }
      n++;
      var by = b.getAttribute("data-by"), why = by ? fill(d.why || "", { perm: name(form, by) }) : "";
      td.setAttribute("data-changed", on ? "add" : "remove");
      note(form, b, on ? (d.added || "") + (why ? ": " + why : "") : (d.removed || ""));
      if (!list) return;
      var li = document.createElement("li"), word = document.createElement("span");
      li.className = c + "__chg " + c + "__chg--" + (on ? "add" : "remove");
      word.className = c + "__chgword"; word.textContent = on ? d.added : d.removed;
      li.appendChild(word);
      li.appendChild(document.createTextNode(" " + b.getAttribute("aria-label")));
      if (why) { var w = document.createElement("span"); w.className = c + "__why"; w.textContent = "(" + why + ")"; li.appendChild(document.createTextNode(" ")); li.appendChild(w); }
      var risk = on && b.hasAttribute("data-risk") && b.closest("tr").querySelector("th ." + c + "__risk");
      if (risk) { li.appendChild(document.createTextNode(" ")); li.appendChild(risk.cloneNode(true)); }
      list.appendChild(li);
    });
    var state = form.getAttribute("data-state");
    if (state === "saving") return;
    if (n) form.setAttribute("data-state", "dirty");
    else if (state === "dirty" || state === "error") form.removeAttribute("data-state");
    if (status && (n || state === "dirty" || state === "error")) {
      var count = n ? (n === 1 ? d.one : (d.many || "").replace("{n}", String(n))) : "";
      status.textContent = count + (said ? (count ? ". " : "") + said : "");
    }
    syncAll(form);
  }

  /* tick what a permission needs, or clear what needs it; returns what to announce */
  function depend(form, b) {
    var role = b.getAttribute("data-role"), perm = b.getAttribute("data-perm"), d = form.dataset, said = [];
    if (b.checked && b.hasAttribute("data-needs")) {
      var need = box(form, role, b.getAttribute("data-needs"));
      if (need && !need.checked && !need.disabled) {
        need.checked = true; need.setAttribute("data-by", perm);
        said.push(need.getAttribute("aria-label") + " (" + fill(d.why || "", { perm: name(form, perm) }) + ")");
      }
    }
    if (!b.checked) {
      $$('input[data-role="' + role + '"][data-needs="' + perm + '"]', form).forEach(function (x) {
        if (x.checked && !x.disabled) { x.checked = false; said.push((d.removed || "") + ": " + x.getAttribute("aria-label")); }
      });
      $$('input[data-role="' + role + '"][data-by="' + perm + '"]', form).forEach(function (x) { x.removeAttribute("data-by"); });
    }
    return said.join(". ");
  }

  document.addEventListener("change", function (e) {
    var t = e.target, form = t && t.closest && t.closest(SEL);
    if (!form || t.type !== "checkbox") return;
    prime(form);
    var said = "";
    if (t.getAttribute("data-ug") === "perm-all") {
      $$('input[data-role="' + t.getAttribute("data-role") + '"][data-perm]:not(:disabled)', t.closest("tbody")).forEach(function (b) {
        if (b.checked === t.checked) return;
        b.checked = t.checked;
        depend(form, b);   /* a whole area at once: the count says enough */
      });
    } else {
      said = depend(form, t);
    }
    sync(form, said);
  });

  /* One save at a time: no second submit, no edits and no discard while saving */
  function saving(form) { return form.getAttribute("data-state") === "saving"; }
  document.addEventListener("submit", function (e) {
    var form = e.target; if (!form.matches || !form.matches(SEL)) return;
    var by = e.submitter;
    if (saving(form) || (by && by.getAttribute("aria-disabled") === "true")) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  document.addEventListener("click", function (e) {
    var b = e.target && e.target.closest && e.target.closest('input[type="checkbox"]'), form = b && b.closest(SEL);
    if (form && saving(form)) e.preventDefault();
  }, true);

  /* Discard: back to the saved values */
  document.addEventListener("reset", function (e) {
    var form = e.target; if (!form.matches || !form.matches(SEL)) return;
    if (saving(form)) { e.preventDefault(); return; }
    prime(form);
    setTimeout(function () {
      boxes(form).forEach(function (b) { if (!b.disabled) { b.checked = b._saved; b.removeAttribute("data-by"); } });
      form.removeAttribute("data-state");
      var s = form.querySelector("." + pre(form) + "__bar [role=\"status\"]"); if (s) s.textContent = "";
      sync(form, "");
    }, 0);
  });

  /* the mixed state, on load and for matrices drawn later (a gallery redrawing its preview) */
  function scan() { $$(SEL, document).forEach(syncAll); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scan); else scan();
  new MutationObserver(function (list) {   /* only the added nodes are searched, never the whole page */
    for (var i = 0; i < list.length; i++) for (var j = 0; j < list[i].addedNodes.length; j++) {
      var n = list[i].addedNodes[j]; if (n.nodeType !== 1) continue;
      var f = n.closest(SEL);
      if (f) syncAll(f); else if (n.firstElementChild) $$(SEL, n).forEach(syncAll);
    }
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
