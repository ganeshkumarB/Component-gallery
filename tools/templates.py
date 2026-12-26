"""Page templates: whole screens put together from the gallery's own looks, with the words a real
product would use. Each one is written as a single HTML file (tokens, the looks' CSS, a little layout
CSS and the component scripts inline) that opens anywhere, and shown on docs/templates/.

The looks are rendered by their models, so a template changes when a look does. Layout CSS is the
only thing written here, and it reads the same tokens as the looks."""

import html as H

import tpl
import tpl.kit

# The templates link to each other; anything else stays on the page (no 404 when one is opened alone).
APP_NAV = [
    {"label": "", "items": [
        {"icon": "home", "text": "Dashboard", "href": "dashboard.html"},
        {"icon": "inbox", "text": "Messages", "href": "chat.html", "count": 3},
        {"icon": "tasks", "text": "Approvals", "href": "approvals.html"},
    ]},
    {"label": "Work", "items": [
        {"icon": "doc", "text": "Invoices", "href": "records.html"},
        {"icon": "plan", "text": "Planning", "href": "planning.html"},
        {"icon": "projects", "text": "Files", "href": "files.html"},
    ]},
    {"label": "Workspace", "items": [
        {"icon": "customers", "text": "Team", "href": "team.html"},
        {"icon": "card", "text": "Billing", "href": "billing.html"},
        {"icon": "settings", "text": "Settings", "href": "settings.html"},
    ]},
]
# The same pages for a thumb: under 960px the side navigation gives way to this bar.
TAB_NAV = [
    {"icon": "home", "text": "Dashboard", "href": "dashboard.html"},
    {"icon": "inbox", "text": "Messages", "href": "chat.html", "count": 3, "unit": "unread"},
    {"icon": "doc", "text": "Invoices", "href": "records.html"},
    {"icon": "settings", "text": "Settings", "href": "settings.html"},
]
# three icons the side navigation doesn't carry itself
NAV_ICONS = {"doc": '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M10 12h5M10 16h5"/>',
             "plan": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
             "card": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/>'}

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

    for k, v in NAV_ICONS.items():
        comps["sidenav"]["model"].ICONS.setdefault(k, v)
        comps["bottomnav"]["model"].ICONS.setdefault(k, v)

    def look(slug, look_id, parts=(), uid=None, **m):
        M = comps[slug]["model"]
        L = next(x for x in M.LOOKS if x["id"] == look_id)
        n[0] += 1
        used.append((slug, look_id))
        return M.render(L, {**M.compose(None, None, list(parts), {}), **m}, uid or f"t{n[0]}-{slug}")

    look.model = lambda slug: comps[slug]["model"]
    out = []
    for t in FILES:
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
        if t.get("flow"):
            css.append(tpl.kit.text("flow.css").strip())
        if t.get("css"):
            css.append(t["css"].strip())
        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{H.escape(t["name"])} · Kalai Kit template</title>
<!-- Kalai Kit template: {H.escape(t["name"])}. Built from {", ".join(sorted({comps[s]["name"] for s, _ in used}))}. MIT licensed.
     Every style below is the gallery's look as it is today; swap any for another look of the same component. -->
<style>
{chr(10).join(css)}
</style>
{THEME_LINE}</head>
<body>
{body}
{f"<script>{chr(10)}{t['script'].strip()}{chr(10)}</script>{chr(10)}" if t.get("script") and not t.get("flow") else ""}{"".join(f"<script>{chr(10)}{script_src(f)}{chr(10)}</script>{chr(10)}" for f in scripts)}{f"<script>{chr(10)}{tpl.kit.text('flow.js').strip()}{chr(10)}</script>{chr(10)}<script>{chr(10)}{t['script'].strip()}{chr(10)}</script>{chr(10)}" if t.get("flow") else ""}</body>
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


def _files():
    """One file for each layout of each module: the first keeps the module's own name."""
    out = []
    for m in tpl.MODULES:
        css, js = tpl.kit.text(f"{m['id']}.css"), tpl.kit.text(f"{m['id']}.js")
        for i, (lid, lname) in enumerate(m["layouts"]):
            out.append(dict(id=m["id"] if not i else f"{m['id']}-{lid}", name=m["name"] if not i else f"{m['name']}, {lname.lower()}", blurb=m["blurb"], module=m["id"], layout=lid,
                            css=css, script=js, flow=True, body=lambda look, m=m, lid=lid: m["body"](look, lid, app)))
    return out


FILES = _files()
