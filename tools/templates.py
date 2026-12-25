"""Page templates: whole screens put together from the gallery's own looks, with the words a real
product would use. Each one is written as a single HTML file (tokens, the looks' CSS, a little layout
CSS and the component scripts inline) that opens anywhere, and shown on docs/templates/.

The looks are rendered by their models, so a template changes when a look does. Layout CSS is the
only thing written here, and it reads the same tokens as the looks."""

import html as H

# The templates link to each other; anything else stays on the page (no 404 when one is opened alone).
APP_NAV = [
    {"label": "", "items": [
        {"icon": "home", "text": "Dashboard", "href": "dashboard.html"},
        {"icon": "inbox", "text": "Messages", "href": "chat.html", "count": 3},
        {"icon": "reports", "text": "Invoices", "href": "records.html", "count": 5},
    ]},
    {"label": "Workspace", "items": [
        {"icon": "customers", "text": "Members", "href": "#members"},
        {"icon": "settings", "text": "Settings", "href": "settings.html"},
    ]},
]
# The same pages for a thumb: under 960px the side navigation gives way to this bar.
TAB_NAV = [
    {"icon": "home", "text": "Dashboard", "href": "dashboard.html"},
    {"icon": "inbox", "text": "Messages", "href": "chat.html", "count": 3, "unit": "unread"},
    {"icon": "reports", "text": "Invoices", "href": "records.html", "count": 5, "unit": "due"},
    {"icon": "settings", "text": "Settings", "href": "settings.html"},
]

LAYOUT_CSS = """/* Page layout. The components above are the gallery's looks; only this part is the template's. */
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; background: var(--bg, #ffffff); color: var(--fg, #111318); font: 14px/1.5 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }
.tpl-app { display: grid; grid-template-columns: 256px minmax(0, 1fr); min-height: 100vh; min-height: 100dvh; }
.tpl-side { position: sticky; top: 0; height: 100vh; overflow-y: auto; border-right: 1px solid var(--line, #e5e7eb); }
.tpl-side > * { height: 100%; border-width: 0; border-radius: 0; box-shadow: none; }
.tpl-main { min-width: 0; padding: 32px clamp(16px, 4vw, 48px) 48px; }
.tpl-wrap { max-width: 1040px; margin-inline: auto; }
.tpl-tabs { display: none; }
.tpl-skip { position: fixed; top: 8px; left: 8px; z-index: 10; padding: 10px 14px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg-2, #f4f5f7); font-weight: 600; }
.tpl-skip:not(:focus) { clip-path: inset(50%); }
.tpl-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; margin-bottom: 24px; }
.tpl-title { margin: 0; font-size: 26px; font-weight: 600; letter-spacing: -.01em; line-height: 1.25; }
.tpl-sub { margin: 4px 0 0; color: var(--muted, #666e7b); }
.tpl-sec { display: grid; grid-template-columns: minmax(0, 260px) minmax(0, 1fr); gap: 16px 40px; padding: 28px 0; border-top: 1px solid var(--line, #e5e7eb); }
.tpl-sec__h { margin: 0; font-size: 15px; font-weight: 600; }
.tpl-sec__p { margin: 4px 0 0; color: var(--muted, #666e7b); font-size: 13px; }
.tpl-fields { display: grid; gap: 20px; max-width: 440px; }
/* fields fill their column here; on their own the looks keep a fixed width */
.tpl-fields > [class^="input-"], .tpl-fields > [class^="select-"], .tpl-card > [class^="input-"] { width: 100%; }
.tpl-bar { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; padding-top: 24px; border-top: 1px solid var(--line, #e5e7eb); }
.tpl-stack { display: grid; gap: 16px; }
.tpl-auth { display: grid; place-items: center; min-height: 100vh; padding: 24px; background: var(--bg-2, #f4f5f7); }
.tpl-card { display: grid; gap: 20px; width: min(400px, 100%); padding: 32px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); }
.tpl-brand { display: flex; align-items: center; gap: 10px; font-weight: 600; }
.tpl-mark { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 12px; font-weight: 700; }
.tpl-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.tpl-link { color: var(--fg, #111318); font-size: 13px; text-underline-offset: 3px; }
.tpl-note { margin: 0; color: var(--muted, #666e7b); font-size: 13px; }
.tpl-note:empty { display: none; }
.tpl-foot { margin: 0; color: var(--muted, #666e7b); font-size: 13px; text-align: center; }
.tpl-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
/* Under 960px the side navigation becomes a bar at the bottom, within reach of a thumb. */
@media (max-width: 959px) {
  .tpl-app { grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto; }
  .tpl-side { display: none; }
  .tpl-tabs { display: block; position: sticky; bottom: 0; z-index: 5; border-top: 1px solid var(--line, #e5e7eb); }
  .tpl-main { padding-top: 24px; }
}
@media (max-width: 720px) { .tpl-sec { grid-template-columns: minmax(0, 1fr); } }
"""


# On the gallery's own site a template wears the theme picked there: theme.js keeps the CSS for it in this browser.
# The line is taken out of the files people download (standalone() here, templates.js for the Download button).
THEME_LINE = """<script data-ug-gallery>(function(){var d=document,s=d.createElement("style");s.id="ug-page";d.head.appendChild(s);function a(){try{var m=localStorage.getItem("ug-theme");s.textContent=localStorage.getItem("ug-page")||"";if(m==="light"||m==="dark")d.documentElement.setAttribute("data-theme",m);else d.documentElement.removeAttribute("data-theme")}catch(e){}}a();addEventListener("storage",a)})()</script>
"""


def standalone(doc):
    """A template as people take it away: without the line that follows the gallery's theme."""
    return doc.replace(THEME_LINE, "")


def make(comps, tokens_css, script_src):
    """[(template dict, html file text)]. comps: slug → component (with model); script_src(file) → JS text."""
    n = [0]

    def look(slug, look_id, parts=(), **m):
        M = comps[slug]["model"]
        L = next(x for x in M.LOOKS if x["id"] == look_id)
        n[0] += 1
        used.append((slug, look_id))
        return M.render(L, {**M.compose(None, None, list(parts), {}), **m}, f"t{n[0]}-{slug}")

    look.model = lambda slug: comps[slug]["model"]
    out = []
    for t in TEMPLATES:
        used = []
        body = t["body"](look)
        css, seen, scripts = [tokens_css.strip()], set(), []
        for slug, lid in used:
            if (slug, lid) in seen:
                continue
            seen.add((slug, lid))
            M = comps[slug]["model"]
            css.append(f"/* {comps[slug]['name']} · {next(x for x in M.LOOKS if x['id'] == lid)['name']} */\n" + next(s for s in comps[slug]["styles"] if s["id"] == lid)["css"].strip())  # the CSS people copy, its dialog and motion rules included
            js = (getattr(M, "JS", None) or {}).get("file")
            if js and js not in scripts:
                scripts.append(js)
        css.append(LAYOUT_CSS.strip())
        if t.get("css"):
            css.append(t["css"].strip())
        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{H.escape(t["name"])} · UI Gallery template</title>
<!-- UI Gallery template: {H.escape(t["name"])}. Built from {", ".join(sorted({comps[s]["name"] for s, _ in used}))}. MIT licensed.
     Every style below is the gallery's look as it is today; swap any for another look of the same component. -->
<style>
{chr(10).join(css)}
</style>
{THEME_LINE}</head>
<body>
{body}
{f"<script>{chr(10)}{t['script'].strip()}{chr(10)}</script>{chr(10)}" if t.get("script") else ""}{"".join(f"<script>{chr(10)}{script_src(f)}{chr(10)}</script>{chr(10)}" for f in scripts)}</body>
</html>
"""
        uses = []
        for s, lid in used:
            if (s, lid) not in [(u[0], u[1]) for u in uses]:
                uses.append((s, lid, next(x for x in comps[s]["model"].LOOKS if x["id"] == lid)["name"]))
        out.append((dict(t, uses=uses), doc))
    return out


def app(look, current, main):
    """The signed-in frame: a skip link, the side navigation, the page, and the bar that replaces the side on small screens."""
    nav = look("sidenav", "bordered", ("head", "labels", "counts", "sections"), groups=APP_NAV, current=current)
    tabs = look("bottomnav", "quiet", ("counts",), items=TAB_NAV, n=len(TAB_NAV), current=current)
    return f"""<a class="tpl-skip" href="#main">Skip to content</a>
<div class="tpl-app">
<aside class="tpl-side">{nav}</aside>
{main}
<div class="tpl-tabs">{tabs}</div>
</div>"""


# A form that has nowhere to go yet says so, instead of leaving the page or claiming it saved.
FORM_JS = """/* This template has no server: its forms say so. Give the form your own action and remove this. */
document.querySelectorAll("[data-tpl-form]").forEach(function (f) {
  f.addEventListener("submit", function (e) {
    e.preventDefault();
    f.querySelector("[data-tpl-note]").textContent = "This template isn't connected to a server, so nothing was sent.";
  });
});"""


def settings(look):
    name = look("input", "outline", (), label="Workspace name", value="Field Operations", placeholder="", hint="Shown on invoices, receipts and emails to customers.")
    url = look("input", "outline", (), label="Workspace URL", value="field-ops", placeholder="", prefix="app.example.com/", hint="Lowercase letters, numbers and dashes.")
    owner = look("select", "outline", ("hint",), label="Billing contact", placeholder="Choose a person", hint="Gets receipts and failed-payment emails.")
    save = look("button", "solid", (), label="Save changes", tone="accent")
    prefs = look("settings", "aside", ("lead", "danger"), title="Preferences", lead="Saved as you change them.", action="#", sections=[
        dict(id="notify", title="Notifications", rows=[
            dict(name="mentions", kind="switch", label="Mentions", desc="An email when someone mentions you.", on=True),
            dict(name="late", kind="switch", label="Late visits", desc="An alert when a crew is more than 15 minutes late.", on=True),
            dict(name="digest", kind="switch", label="Weekly summary", desc="Last week's visits and payments, every Monday.", on=False),
        ]),
        dict(id="region", title="Language and region", rows=[
            dict(name="week", kind="select", label="Week starts on", desc="Used in schedules and reports.", value="mon", options=[["mon", "Monday"], ["sun", "Sunday"], ["sat", "Saturday"]]),
            dict(name="distance", kind="select", label="Distance", desc="Used in routes and mileage.", value="km", options=[["km", "Kilometres"], ["mi", "Miles"]]),
        ]),
        dict(id="security", title="Security", rows=[
            dict(name="twostep", kind="switch", label="Two-step sign in", desc="Ask everyone for a code when they sign in.", on=True, locked=True),
        ]),
    ], danger=dict(id="danger", title="Delete", danger=True, rows=[
        dict(name="delete", kind="button", label="Delete workspace", desc="Removes every visit, invoice and file for all members. This can't be undone.", act="Delete workspace…", danger=True)]))
    ask = look("modal", "classic", ("field",), tone="danger", d_title="Delete Field Operations?", d_text="Every visit, invoice and file goes, for all 14 members. You can't undo this.",
               d_primary="Delete workspace", field_label="Type the workspace name to confirm", field_value="", field_error="The name doesn't match. Type “Field Operations”.")
    return app(look, "settings.html", f"""<main class="tpl-main" id="main" tabindex="-1"><div class="tpl-wrap tpl-set">
  <header class="tpl-head"><div><h1 class="tpl-title">Settings</h1><p class="tpl-sub">Field Operations workspace</p></div></header>
  <form class="tpl-general" action="#" method="post" data-tpl-form>
    <h2 class="tpl-sec__h">General</h2>
    <div class="tpl-fields">{name}{url}{owner}
      <div class="tpl-save">{save}<p class="tpl-note" role="status" data-tpl-note></p></div>
    </div>
  </form>
  {prefs}
  <p class="tpl-note" role="status" data-delete-note></p>
</div></main>""") + f"\n<div data-delete-dialog>{ask}</div>"


SETTINGS_CSS = """
/* General lines up with the panel under it: names on the left, controls on the right. */
.tpl-set { max-width: 880px; }
.tpl-general { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 16px 32px; padding: 28px 0 40px; border-top: 1px solid var(--line, #e5e7eb); }
.tpl-general .tpl-fields { max-width: none; }
.tpl-save { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; }
.tpl-set > [class^="set-"] { width: 100%; max-width: none; padding-top: 32px; border-top: 1px solid var(--line, #e5e7eb); }
/* the box to type in shows its edge */
[data-delete-dialog] input { border-color: var(--muted, #666e7b); }
.tpl-set .set-aside__section { column-gap: 32px; }
.tpl-set .set-aside__heading { flex: 0 0 200px; }
.tpl-set .set-aside__rows { flex: 1 1 300px; }
@media (max-width: 720px) { .tpl-general { grid-template-columns: minmax(0, 1fr); } .tpl-set .set-aside__heading { flex-basis: 100%; } }
"""

SETTINGS_JS = FORM_JS + """

/* Preferences are kept in this browser. Send them to your server here instead. */
(function () {
  var KEY = "field-ops-settings", panel = document.querySelector('[data-ug="settings"]'), kept = {};
  try { kept = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  panel.querySelectorAll("[data-name]").forEach(function (row) {
    var c = row.querySelector('input[type="checkbox"], select'), v = kept[row.getAttribute("data-name")];
    if (!c || c.disabled || v === undefined) return;
    if (c.type === "checkbox") c.checked = v; else c.value = v;
  });
  panel.addEventListener("ug:setting", function (e) {
    e.preventDefault();
    kept[e.detail.name] = e.detail.value;
    try { localStorage.setItem(KEY, JSON.stringify(kept)); e.detail.resolve(); } catch (x) { e.detail.reject(); }
  });

  /* Deleting asks first, and only a matching name gets through. */
  var dialog = document.querySelector("[data-delete-dialog] dialog"), field = dialog.querySelector("input"), open = panel.querySelector('[data-name="delete"] button');
  open.addEventListener("click", function () { field.value = ""; field.setCustomValidity(""); dialog.returnValue = ""; dialog.showModal(); });
  field.addEventListener("input", function () { field.setCustomValidity(""); });
  dialog.querySelector("form").addEventListener("submit", function (e) {
    if (e.submitter && e.submitter.value === "cancel") return;
    if (field.value.trim() !== "Field Operations") { e.preventDefault(); field.setCustomValidity("Type Field Operations to confirm."); field.reportValidity(); }
  });
  dialog.addEventListener("close", function () {
    document.querySelector("[data-delete-note]").textContent = dialog.returnValue === "confirm" ? "This template isn't connected to a server, so nothing was deleted." : "";
    open.focus();
  });
})();"""


def sign_in(look):
    email = look("input", "outline", (), label="Work email", value="", placeholder="you@company.com", hint="", type="email", autocomplete="email")
    password = look("input", "outline", (), label="Password", value="", placeholder="", hint="", type="password", action="reveal", autocomplete="current-password")
    keep = look("checkbox", "classic", (), single=True, checked=[], options=[{"value": "keep", "label": "Keep me signed in"}])
    go = look("button", "solid", ("block",), label="Sign in", tone="accent")
    return f"""<main class="tpl-auth">
  <form class="tpl-card" action="#" method="post" data-tpl-form novalidate>
    <div class="tpl-brand"><span class="tpl-mark" aria-hidden="true">FO</span>Field Operations</div>
    <div><h1 class="tpl-title">Sign in</h1><p class="tpl-sub">Use the email your workspace invited.</p></div>
    {email}
    {password}
    <div class="tpl-row">{keep}<a class="tpl-link" href="#">Forgot password?</a></div>
    {go}
    <p class="tpl-note" role="status" data-tpl-note></p>
    <p class="tpl-foot">New here? <a class="tpl-link" href="#">Ask an admin for an invite</a></p>
  </form>
</main>"""


def records(look):
    new = look("button", "solid", ("icon",), label="New invoice", tone="accent", icon="plus")
    export = look("button", "outline", (), label="Export")
    filt = look("filter", "toolbar", ("count",), count="128 invoices")
    table = look("table", "hairline", ("select", "sort", "actions"), caption="Invoices", caption_on=False, stack=True, rows=[
        ["INV-2043", "Bluebird Studio", "overdue", "02 Mar 2026", "$4,980.00"],
        ["INV-2045", "Juniper Foods", "due", "30 Mar 2026", "$2,115.00"],
        ["INV-2041", "Northwind Traders", "paid", "12 Mar 2026", "$1,240.00"],
        ["INV-2044", "Halcyon Health", "paid", "18 Mar 2026", "$860.00"],
        ["INV-2046", "Meridian Labs", "paid", "21 Mar 2026", "$640.00"],
        ["INV-2042", "Acme Logistics", "due", "28 Mar 2026", "$312.50"],
    ])
    pages = look("pagination", "classic", ("range",), page=1, count=128, per=6)
    return app(look, "records.html", f"""<main class="tpl-main" id="main" tabindex="-1"><div class="tpl-wrap tpl-stack">
  <header class="tpl-head"><div><h1 class="tpl-title">Invoices</h1><p class="tpl-sub">128 invoices · $48,920 outstanding</p></div><div class="tpl-row">{export}{new}</div></header>
  {filt}
  {table}
  {pages}
</div></main>""")


# ------------------------------------------------------------------ dashboard
VISITS = [  # today's round, in the order it is driven; x and y are percentages of the map
    dict(key="halcyon", name="Halcyon Health", tag="1", addr="2 Gate Road", status="Done 08:50", kind="done", x=22, y=34),
    dict(key="northwind", name="Northwind Traders", tag="2", addr="4 Dock Street", status="Done 10:05", kind="done", x=17, y=66),
    dict(key="bluebird", name="Bluebird Studio", tag="3", addr="Market Square", status="On site now", kind="now", x=46, y=52),
    dict(key="juniper", name="Juniper Foods", tag="4", addr="21 Garden Row", status="Due 14:30", kind="due", x=69, y=24),
    dict(key="meridian", name="Meridian Labs", tag="5", addr="8 Mill Lane", status="Due 16:00", kind="due", x=80, y=70),
]


def dashboard(look):
    new = look("button", "solid", ("icon",), label="New work order", tone="accent", icon="plus")
    stats = look("stat", "outline", ("delta",), row=True, row_label="Today at a glance", foot_on=False, row_items=[
        dict(label="Visits today", value="24", trend="up", better="either", change_up="Up 3", period="vs last Tuesday"),
        dict(label="Arrived on time", value="94%", trend="up", better="up", change_up="Up 2 points", period="vs last week"),
        dict(label="Needs a crew", value="3", trend="up", better="down", change_up="Up 2", period="since yesterday"),
        dict(label="Outstanding", value="$48,920", trend="down", better="down", change_down="Down 6.1%", period="vs last month", interaction="link", href="records.html"),
    ])
    table = look("table", "hairline", (), caption="Needs attention", caption_on=False, stack=True,
                 cols=["Work order", "Customer", "Status", "Crew", "Due"], status=dict(overdue="Late", due="No crew", paid="Done"), rows=[
        ["WO-318", "Acme Logistics", "overdue", "Marcus Lee", "09:30"],
        ["WO-311", "Cobalt Gym", "overdue", "Sam Ortiz", "09:45"],
        ["WO-322", "Harbour Hotel", "due", "Not assigned", "13:00"],
        ["WO-325", "Elm Court School", "due", "Not assigned", "15:15"],
        ["WO-327", "Pine Street Dental", "due", "Not assigned", "17:15"],
    ])
    t = lambda clock, rel: dict(iso=f"2026-03-17T{clock}", time=clock, rel=rel, exact=f"17 Mar 2026, {clock}")
    M = look.model("timeline")
    feed = look("timeline", "rail", (), filter_ui=False, load=False, ui=dict(M.BASE["ui"], tpl=dict(M.BASE["ui"]["tpl"], create="{actor} opened a work order")), days=[dict(iso="2026-03-17", label="Today", events=[
        dict(id="d1", type="comment", actor="Marcus Lee", text="Gate code changed at Acme. Waiting for security.", **t("09:41", "29 min ago")),
        dict(id="d2", type="change", actor="Aiko Tanaka", field="Halcyon Health", old="On site", new="Done", **t("08:50", "1 h ago")),
        dict(id="d3", type="create", actor="Priya Nair", **t("08:32", "2 h ago")),
        dict(id="d4", type="change", actor="Priya Nair", field="Juniper Foods", old="13:00", new="14:30", **t("08:20", "2 h ago")),
    ])])
    visits = look("mappins", "numbered", (), title="Aiko's round", title_on=False, map_label="Map of Aiko's round", list_label="Aiko's round, in order", places=VISITS,
                  words=dict(done="done", now="on site", due="due"), off=["due"], base="#visit-", go="Open visit")
    sky = look("weather", "week", (), place="Port Linden", units_on=False, temp=9, high=11, low=6, updated_iso="2026-03-17T09:40+01:00", days=[
        ["Wed", "2026-03-18", "rain", "Light rain", 60, 6, 11], ["Thu", "2026-03-19", "partly", "Sunny spells", 10, 5, 13],
        ["Fri", "2026-03-20", "sun", "Sunny", 0, 6, 15], ["Sat", "2026-03-21", "storm", "Storms", 80, 8, 12], ["Sun", "2026-03-22", "cloud", "Cloudy", 20, 5, 10]])
    return app(look, "dashboard.html", f"""<main class="tpl-main" id="main" tabindex="-1"><div class="tpl-wrap tpl-dash">
  <header class="tpl-head"><div><h1 class="tpl-title">Today</h1><p class="tpl-sub">Tuesday 17 March · 5 crews out</p></div>{new}</header>
  <section aria-labelledby="d-glance"><h2 class="tpl-sr" id="d-glance">At a glance</h2>{stats}</section>
  <div class="tpl-cols">
    <section aria-labelledby="d-attn"><h2 class="tpl-h2" id="d-attn">Needs attention</h2>{table}</section>
    <div class="tpl-feed">{feed}</div>
    <section aria-labelledby="d-round"><h2 class="tpl-h2" id="d-round">Aiko's round</h2>{visits}</section>
    <section aria-labelledby="d-sky"><h2 class="tpl-h2" id="d-sky">Weather</h2>{sky}</section>
  </div>
</div></main>""")


DASHBOARD_CSS = """
.tpl-dash { max-width: 1120px; }
.tpl-cols { display: grid; grid-template-columns: minmax(0, 1.75fr) minmax(0, 1fr); gap: 48px 40px; margin-top: 40px; }
.tpl-cols > * { min-width: 0; }
.tpl-h2 { margin: 0 0 12px; font-size: 16px; font-weight: 600; line-height: 24px; }
/* a short list needs no day that follows the scroll */
.tpl-feed .tl-rail__date { position: static; background: none; }
/* the looks fill their column here */
.tpl-cols > * > [class]:not(.tpl-h2) { width: 100%; max-width: 100%; }
.tpl-cols .pin-numbered__ground { height: 340px; }
/* four figures: a row of four, or two by two */
@media (max-width: 960px) { .tpl-dash .stat-outline__row { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 1180px) { .tpl-cols { grid-template-columns: minmax(0, 1fr); } }
"""


# ------------------------------------------------------------------ chat
def _say(i, side, who, ini, clock, text, **kw):
    return dict(dict(id=f"s{i}", side=side, name=who, ini=ini, time=clock, iso=f"2026-03-17T{clock}", text=[text]), **kw)


THREADS = [  # who, initials, about, presence, the list's time, new messages, the conversation
    ("dana", "Dana Okafor", "DO", "Northwind Traders", "online", "10:06", 0, [
        ("theirs", "09:41", "Our count for dock 3 is 40 pallets. The invoice says 48.", {}),
        ("theirs", "09:42", "Could you send a corrected one? Our PO is NWT-55120.", {}),
        ("mine", "09:52", "I checked with the warehouse. 8 pallets never left, so I'm taking them off.", dict(status="read")),
        ("theirs", "09:54", "Thank you. We can pay the rest today.", dict(reacts=[dict(e="🙏", label="Thanks", n=1, on=True)])),
        ("mine", "10:06", "Here's the corrected invoice.", dict(status="delivered", file=dict(name="INV-2041-corrected.pdf", size="84 KB", to="file"))),
    ]),
    ("marcus", "Marcus Lee", "ML", "Crew 2", "online", "09:41", 1, [
        ("theirs", "09:12", "Traffic on the ring road. I'll be 20 minutes late for Acme.", {}),
        ("mine", "09:14", "Thanks. I'll let them know.", dict(status="read")),
        ("theirs", "09:41", "Here now, but the gate code changed. Waiting for security.", {}),
    ]),
    ("theo", "Theo Grant", "TG", "Juniper Foods", "away", "08:24", 0, [
        ("theirs", "08:02", "Could the technician come after 14:00?", {}),
        ("mine", "08:20", "Yes. I've moved it to 14:30.", dict(status="read")),
        ("theirs", "08:24", "Perfect, see you then.", {}),
    ]),
    ("dispatch", "Aiko Tanaka", "AT", "Crew 1", "busy", "Yesterday", 2, [
        ("mine", "16:40", "Can you take Bluebird tomorrow? It's on your way.", dict(status="read")),
        ("theirs", "16:58", "Yes, after Northwind.", {}),
        ("theirs", "16:59", "I'll need the key from the office.", {}),
    ]),
]


def chat(look):
    D = look.model("chat").BASE["data"]
    rows, panes = [], []
    for key, who, ini, about, presence, when, new, talk in THREADS:
        msgs = [_say(f"{key}{i}", side, who if side == "theirs" else "You", ini if side == "theirs" else "", clock, text, **kw) for i, (side, clock, text, kw) in enumerate(talk)]
        rows.append(dict(name=who, text=("You: " if talk[-1][0] == "mine" else "") + talk[-1][2], time=when, dt=f"2026-03-17T{when}" if ":" in when else "2026-03-16", status="",
                         count=str(new) if new else "", initials=ini, icon="msg", href=f"#{key}"))
        log = look("chat", "classic", ("files", "reactions"), avatars=False, day=when != "Yesterday", msgs=msgs, data=dict(D, label=f"Conversation with {who}", them=(who, ini), typing=f"{who} is typing"))
        face = look("avatar", "soft", ("status",), name=who, initials=ini, presence=presence, hue=0)
        write = look("composer", "box", (), label=f"Message {who}", placeholder=f"Message {who.split()[0]}…")
        panes.append(f"""<section class="tpl-thread" id="{key}" aria-labelledby="{key}-name">
    <header class="tpl-thread__head"><a class="tpl-back" href="#chats"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m12 4-6 6 6 6"/></svg><span class="tpl-sr">All messages</span></a>{face}<div><h2 class="tpl-thread__name" id="{key}-name">{who}</h2><p class="tpl-thread__about">{about}</p></div></header>
    <div class="tpl-thread__log" tabindex="0" role="region" aria-label="Messages with {who}">{log}</div>
    <div class="tpl-thread__write">{write}</div>
  </section>""")
    people = look("list", "inset", ("secondary", "meta"), title="Conversations", rows=rows, menu=False, unread=[i for i, x in enumerate(THREADS) if x[6]])
    sent = look("chat", "classic", (), avatars=False, msgs=[_say("new", "mine", "You", "", "00:00", "", status="sent")], data=D)
    sent = sent[sent.index("<li"):sent.rindex("</li>") + 5]
    return app(look, "chat.html", f"""<main class="tpl-chat" id="main" tabindex="-1">
  <section class="tpl-chats" id="chats" aria-labelledby="chats-title">
    <h1 class="tpl-title" id="chats-title">Messages</h1>
    {people}
  </section>
  {"".join(panes)}
</main>
<template data-sent>{sent}</template>""")


CHAT_CSS = """
/* Conversations on the left, the open one on the right; each scrolls on its own. The open one is the page's #fragment,
   so a conversation has a link, Back works, and it all works before any script has loaded. */
.tpl-app { height: 100vh; height: 100dvh; min-height: 0; }
.tpl-chat { display: grid; grid-template-columns: 392px minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); min-width: 0; min-height: 0; height: 100%; outline: none; }
.tpl-chats { overflow-y: auto; min-width: 0; padding: 32px 12px 24px; border-inline-end: 1px solid var(--line, #e5e7eb); }
.tpl-chats .tpl-title { margin: 0 12px 16px; }
.tpl-chats > [class^="list-"] { max-width: none; border: 0; background: none; box-shadow: none; }
.tpl-chats li { border-radius: 10px; }
.tpl-chats li:has(a[aria-current]) { background: var(--bg-2, #f4f5f7); }
.tpl-thread { display: none; grid-template-rows: auto minmax(0, 1fr) auto; grid-column: 2; grid-row: 1; min-width: 0; min-height: 0; }
.tpl-thread:target, .tpl-chat:not(:has(.tpl-thread:target)) .tpl-chats + .tpl-thread { display: grid; }
.tpl-thread__head { display: flex; align-items: center; gap: 12px; padding: 20px 32px 16px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tpl-thread__name { margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; }
.tpl-thread__about { margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }
.tpl-thread__log { overflow-y: auto; padding: 24px 32px; }
.tpl-thread__log:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.tpl-thread__log > *, .tpl-thread__write > * { width: 100%; max-width: 760px; margin-inline: auto; }
.tpl-thread__write { padding: 0 32px 24px; }
.tpl-back { display: none; place-items: center; width: 44px; height: 44px; margin-inline-start: -12px; border-radius: 10px; color: inherit; }
.tpl-back:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
[dir="rtl"] .tpl-back svg { transform: scaleX(-1); }
/* reactions and Reply work here; Add reaction and More need a menu of your own */
.tpl-thread :is([class*="__act--react"], [class*="__act--more"]) { display: none; }
@media (max-width: 1180px) and (min-width: 721px) { .tpl-chat { grid-template-columns: 280px minmax(0, 1fr); } }
/* Phone: one at a time. The list first; a conversation takes the whole screen. */
@media (max-width: 720px) {
  .tpl-chat { grid-template-columns: minmax(0, 1fr); }
  .tpl-chats { padding: 24px 8px; border: 0; }
  .tpl-thread { grid-column: 1; }
  .tpl-chat:not(:has(.tpl-thread:target)) .tpl-chats + .tpl-thread { display: none; }
  .tpl-chat:has(.tpl-thread:target) .tpl-chats, .tpl-app:has(.tpl-thread:target) .tpl-tabs { display: none; }
  .tpl-back { display: grid; }
  .tpl-thread__head { padding: 8px 16px; }
  .tpl-thread__log { padding: 16px; }
  .tpl-thread__write { padding: 0 12px max(12px, env(safe-area-inset-bottom)); }
}
@media (forced-colors: active) { .tpl-chats li:has(a[aria-current]) { outline: 2px solid Highlight; outline-offset: -2px; } }
"""

CHAT_JS = """/* Marks the open conversation, clears its new messages, and puts what you send in the thread.
   Nothing leaves this page: send the text to your server where the comment says so. */
(function () {
  var panes = Array.prototype.slice.call(document.querySelectorAll(".tpl-thread")), list = document.querySelector(".tpl-chats"), sent = document.querySelector("[data-sent]");
  var wide = matchMedia("(min-width: 721px)");
  function end(p) { var log = p.querySelector(".tpl-thread__log"); log.scrollTop = log.scrollHeight; }
  function show() {
    var open = panes.filter(function (p) { return "#" + p.id === location.hash; })[0] || (wide.matches ? panes[0] : null);
    list.querySelectorAll("a").forEach(function (a) {
      var on = !!open && a.getAttribute("href") === "#" + open.id;
      if (on) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      if (!on) return;
      var row = a.closest("li"), k = Array.prototype.filter.call(row.classList, function (c) { return /--unread$/.test(c); })[0];
      if (k) row.classList.remove(k);
      row.querySelectorAll('[class$="__dot"], [class$="__count"], a > span').forEach(function (n) { n.remove(); });
    });
    var left = 0;
    list.querySelectorAll('[class$="__count"]').forEach(function (n) { left += parseInt(n.textContent, 10); });
    document.querySelectorAll('a[href="chat.html"] :is([class$="__count"], [class$="__badge"])').forEach(function (n) { if (left) n.firstChild.data = left; else n.remove(); });
    if (open) end(open);
  }
  addEventListener("hashchange", show); wide.addEventListener("change", show); show();

  document.addEventListener("submit", function (e) {
    var f = e.target, p = f.closest(".tpl-thread"); if (!p) return;
    e.preventDefault();
    var text = f.querySelector("textarea").value.trim(), ol = p.querySelector("ol"), last = ol.lastElementChild, li = sent.content.firstElementChild.cloneNode(true);
    /* send text to your server here */
    var base = li.classList[0], now = new Date(), clock = ("0" + now.getHours()).slice(-2) + ":" + ("0" + now.getMinutes()).slice(-2);
    li.querySelector('[class$="__text"]').textContent = text;
    var time = li.querySelector("time"); time.textContent = clock; time.dateTime = now.toISOString();
    if (last && last.classList.contains(base + "--mine")) {   /* messages in a row share one group */
      var first = last.classList.contains(base + "--single");
      last.classList.remove(base + "--single", base + "--last"); last.classList.add(base + (first ? "--first" : "--middle"));
      li.classList.remove(base + "--single"); li.classList.add(base + "--last");
    }
    ol.appendChild(li); end(p);
    var row = list.querySelector('a[href="#' + p.id + '"]').closest("li");
    row.querySelector('[class$="__secondary"]').textContent = "You: " + text;
    row.querySelector("time").textContent = clock;
  });

  document.addEventListener("click", function (e) {
    var b = e.target.closest("button"), p = b && b.closest(".tpl-thread"); if (!p) return;
    if (b.hasAttribute("aria-pressed")) {
      var on = b.getAttribute("aria-pressed") !== "true", n = b.lastElementChild, count = +n.textContent + (on ? 1 : -1);
      b.setAttribute("aria-pressed", on); n.textContent = count || "";
      b.setAttribute("aria-label", b.getAttribute("aria-label").replace(/\\d+$/, count));
    } else if (/__act--reply/.test(b.className)) p.querySelector("textarea").focus();
  });
})();"""


TEMPLATES = [
    dict(id="dashboard", name="Dashboard", blurb="A day's work on one page: key figures, what needs attention, a round on a map, activity and the weather.", body=dashboard, css=DASHBOARD_CSS),
    dict(id="chat", name="Chat app", blurb="Conversations beside the open one. Send a message and it joins the thread; on a phone each takes the whole screen.", body=chat, css=CHAT_CSS, script=CHAT_JS),
    dict(id="settings", name="Workspace settings", blurb="General details with a Save button, preferences that save as you change them, and a delete that asks first.", body=settings, css=SETTINGS_CSS, script=SETTINGS_JS),
    dict(id="records", name="Records list", blurb="A list of records to work through: page actions, a filter bar, a selectable sortable table and pagination.", body=records, css="\n/* bigger boxes for thumbs */\n@media (max-width: 960px) { .table-hairline__check { width: 24px; height: 24px; } }\n"),
    dict(id="sign-in", name="Sign in", blurb="A centred sign-in card: email, password with show and hide, keep me signed in, and a way in for people without an account.", body=sign_in, script=FORM_JS),
]
