"""Page templates: whole screens put together from the gallery's own looks, with the words a real
product would use. Each one is written as a single HTML file (tokens, the looks' CSS, a little layout
CSS and the component scripts inline) that opens anywhere, and shown on docs/templates/.

The looks are rendered by their models, so a template changes when a look does. Layout CSS is the
only thing written here, and it reads the same tokens as the looks."""

import html as H
import rounding

# The two pages that exist link to each other; the rest stay on the page (no 404 when the template is opened alone).
APP_NAV = [
    {"label": "", "items": [
        {"icon": "home", "text": "Home", "href": "#home"},
        {"icon": "inbox", "text": "Inbox", "href": "#inbox", "count": 4},
        {"icon": "projects", "text": "Projects", "href": "#projects"},
    ]},
    {"label": "Finance", "items": [
        {"icon": "reports", "text": "Invoices", "href": "records.html", "count": 128},
        {"icon": "tasks", "text": "Payments", "href": "#payments"},
    ]},
    {"label": "Workspace", "items": [
        {"icon": "customers", "text": "Members", "href": "#members"},
        {"icon": "settings", "text": "Settings", "href": "settings.html"},
    ]},
]

LAYOUT_CSS = """/* Page layout. The components above are the gallery's looks; only this part is the template's. */
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; background: var(--bg, #ffffff); color: var(--fg, #111318); font: 14px/1.5 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }
.tpl-app { display: grid; grid-template-columns: 256px minmax(0, 1fr); min-height: 100vh; }
.tpl-side { position: sticky; top: 0; height: 100vh; overflow-y: auto; border-right: 1px solid var(--line, #e5e7eb); }
.tpl-side > * { height: 100%; }
.tpl-main { min-width: 0; padding: 32px clamp(16px, 4vw, 48px) 48px; }
.tpl-wrap { max-width: 1040px; }
.tpl-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; margin-bottom: 24px; }
.tpl-title { margin: 0; font-size: 24px; font-weight: 600; letter-spacing: -.01em; line-height: 1.25; }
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
.tpl-foot { margin: 0; color: var(--muted, #666e7b); font-size: 13px; text-align: center; }
.tpl-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
/* Narrow screens: the sidebar steps aside. Put your own menu button here. */
@media (max-width: 860px) {
  .tpl-app { grid-template-columns: minmax(0, 1fr); }
  .tpl-side { display: none; }
  .tpl-sec { grid-template-columns: minmax(0, 1fr); }
}
"""


def make(comps, tokens_css, script_src):
    """[(template dict, html file text)]. comps: slug → component (with model); script_src(file) → JS text."""
    n = [0]

    def look(slug, look_id, parts=(), **m):
        M = comps[slug]["model"]
        L = next(x for x in M.LOOKS if x["id"] == look_id)
        n[0] += 1
        used.append((slug, look_id))
        return M.render(L, {**M.compose(None, None, list(parts), {}), **m}, f"t{n[0]}-{slug}")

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
            css.append(f"/* {comps[slug]['name']} · {next(x for x in M.LOOKS if x['id'] == lid)['name']} */\n" + rounding.apply(M.look_css(next(x for x in M.LOOKS if x["id"] == lid)).strip()))
            js = (getattr(M, "JS", None) or {}).get("file")
            if js and js not in scripts:
                scripts.append(js)
        css.append(LAYOUT_CSS.strip())
        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(t["name"])} · UI Gallery template</title>
<!-- UI Gallery template: {H.escape(t["name"])}. Built from {", ".join(sorted({comps[s]["name"] for s, _ in used}))}. MIT licensed.
     Every style below is the gallery's look as it is today; swap any for another look of the same component. -->
<style>
{chr(10).join(css)}
</style>
</head>
<body>
{body}
{"".join(f"<script>{chr(10)}{script_src(f)}{chr(10)}</script>{chr(10)}" for f in scripts)}</body>
</html>
"""
        uses = []
        for s, lid in used:
            if (s, lid) not in [(u[0], u[1]) for u in uses]:
                uses.append((s, lid, next(x for x in comps[s]["model"].LOOKS if x["id"] == lid)["name"]))
        out.append((dict(t, uses=uses), doc))
    return out


def settings(look):
    nav = look("sidenav", "bordered", ("head", "labels", "counts", "sections"), groups=APP_NAV, current="settings.html")
    name = look("input", "outline", (), label="Workspace name", value="Field Operations", placeholder="", hint="Shown on invoices, receipts and emails to customers.")
    url = look("input", "outline", (), label="Workspace URL", value="field-ops", placeholder="", prefix="app.example.com/", hint="Lowercase letters, numbers and dashes.")
    owner = look("select", "outline", ("hint",), label="Billing contact", placeholder="Choose a person", hint="Gets receipts and failed-payment emails.")
    mail = look("toggle", "pill", ("descs",), label="Email notifications", desc="Mentions, assignments and the weekly digest.", checked=True, layout="row")
    digest = look("toggle", "pill", ("descs",), label="Weekly summary", desc="A Monday email with last week's invoices and payments.", checked=False, layout="row")
    cancel = look("button", "outline", (), label="Cancel")
    save = look("button", "solid", (), label="Save changes", tone="accent")
    return f"""<div class="tpl-app">
<aside class="tpl-side">{nav}</aside>
<main class="tpl-main"><div class="tpl-wrap">
  <header class="tpl-head"><div><h1 class="tpl-title">Settings</h1><p class="tpl-sub">Field Operations workspace</p></div></header>
  <section class="tpl-sec" aria-labelledby="s-general">
    <div><h2 class="tpl-sec__h" id="s-general">General</h2><p class="tpl-sec__p">How your workspace appears to members and customers.</p></div>
    <div class="tpl-fields">{name}{url}{owner}</div>
  </section>
  <section class="tpl-sec" aria-labelledby="s-notify">
    <div><h2 class="tpl-sec__h" id="s-notify">Notifications</h2><p class="tpl-sec__p">What lands in your inbox. Members choose their own.</p></div>
    <div class="tpl-fields">{mail}{digest}</div>
  </section>
  <div class="tpl-bar">{cancel}{save}</div>
</div></main>
</div>"""


def sign_in(look):
    email = look("input", "outline", (), label="Work email", value="", placeholder="you@company.com", hint="", type="email", autocomplete="email")
    password = look("input", "outline", (), label="Password", value="", placeholder="", hint="", type="password", action="reveal", autocomplete="current-password")
    keep = look("checkbox", "classic", (), single=True, checked=[], options=[{"value": "keep", "label": "Keep me signed in"}])
    go = look("button", "solid", ("block",), label="Sign in", tone="accent")
    return f"""<main class="tpl-auth">
  <form class="tpl-card" action="#" method="post" novalidate>
    <div class="tpl-brand"><span class="tpl-mark" aria-hidden="true">FO</span>Field Operations</div>
    <div><h1 class="tpl-title">Sign in</h1><p class="tpl-sub">Use the email your workspace invited.</p></div>
    {email}
    {password}
    <div class="tpl-row">{keep}<a class="tpl-link" href="#">Forgot password?</a></div>
    {go}
    <p class="tpl-foot">New here? <a class="tpl-link" href="#">Ask an admin for an invite</a></p>
  </form>
</main>"""


def records(look):
    nav = look("sidenav", "bordered", ("head", "labels", "counts", "sections"), groups=APP_NAV, current="records.html")
    new = look("button", "solid", ("icon",), label="New invoice", tone="accent", icon="plus")
    export = look("button", "outline", (), label="Export")
    filt = look("filter", "toolbar", ("count",), count="128 invoices")
    table = look("table", "hairline", ("select", "sort", "actions"), caption="Invoices", caption_on=False, stack=True, rows=[
        ["INV-2041", "Northwind Traders", "paid", "12 Mar 2026", "$1,240.00"],
        ["INV-2042", "Acme Logistics", "due", "28 Mar 2026", "$312.50"],
        ["INV-2043", "Bluebird Studio", "overdue", "02 Mar 2026", "$4,980.00"],
        ["INV-2044", "Halcyon Health", "paid", "18 Mar 2026", "$860.00"],
        ["INV-2045", "Juniper Foods", "due", "30 Mar 2026", "$2,115.00"],
        ["INV-2046", "Meridian Labs", "paid", "21 Mar 2026", "$640.00"],
    ])
    pages = look("pagination", "classic", ("range",), page=1, count=128, per=6)
    return f"""<div class="tpl-app">
<aside class="tpl-side">{nav}</aside>
<main class="tpl-main"><div class="tpl-wrap tpl-stack">
  <header class="tpl-head"><div><h1 class="tpl-title">Invoices</h1><p class="tpl-sub">128 invoices · $48,920 outstanding</p></div><div class="tpl-row">{export}{new}</div></header>
  {filt}
  {table}
  {pages}
</div></main>
</div>"""


TEMPLATES = [
    dict(id="settings", name="Workspace settings", blurb="A settings page: sidebar, sections with a title and a note on the left, fields on the right, and the save bar at the end.", body=settings),
    dict(id="sign-in", name="Sign in", blurb="A centred sign-in card: email, password with show/hide, keep me signed in, and the way in for people without an account.", body=sign_in),
    dict(id="records", name="Records list", blurb="A list of records to work through: sidebar, page actions, a filter bar, a selectable sortable table and pagination.", body=records),
]
