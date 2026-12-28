"""Side navigation, covered end to end: one anatomy, seven looks, three sizes, a collapsed icon rail, every state
and the edge cases real app shells hit. Rendered by render() here and, in the browser, by
src/assets/js/render-sidenav.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <nav class="sidenav-{look}[ --rail][ --s|--l]" aria-label="Main" [dir] [style="--_max: 320px"]>
            [<div __head><span __mark aria-hidden>FO</span><span __ws><span __text>Field Operations</span><span __sub>…</span></span></div>]
            <div __body>
              <ul __list role="list">  <li __item><a __link href aria-current="page"> __icon <span __text>Inbox</span> [<span __count>12</span>] </a></li> … </ul>
              [<p __label id>Workspace</p>] (or <hr __sep>)
              <ul __list role="list" aria-labelledby>
                <li __item><details __section [open]><summary __link> __icon <span __text>Reports</span> __chev </summary>
                  <ul __list __list--sub role="list"><li __item><a __link __link--sub href>Usage</a></li> …</ul></details></li>
              </ul>
            </div>
            [<ul __list __list--foot role="list"> Settings, Help </ul>]
          </nav>
Every destination is a link, so the sidebar works without JavaScript and opens in new tabs. A section that holds
pages is a <details> disclosure (Enter or Space opens it). In the rail the names stay in the markup, visually
hidden, so screen readers still read them and they show as a label on hover and focus. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "home": '<path d="M4 11 12 4l8 7"/><path d="M6 10v9h12v-9"/>',
    "inbox": '<path d="M4 13h4l1.5 3h5l1.5-3h4"/><path d="M6 5h12l2 8v6H4v-6z"/>',
    "tasks": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "projects": '<path d="M4 6h6l2 2h8v10H4z"/>',
    "reports": '<path d="M5 19V10M12 19V5M19 19v-6"/>',
    "customers": '<circle cx="9" cy="9" r="3.5"/><path d="M3 19c.8-3.2 3.2-5 6-5s5.2 1.8 6 5"/><path d="M16 5.5a3.5 3.5 0 0 1 0 7M18 14c1.6.6 2.6 2.4 3 5"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.7"/><path d="M12 17h.01"/>',
    "chev": '<path d="m9 6 6 6-6 6"/>',
}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# rules: the look's own CSS, with {c} for its class and {L} for the guard that keeps hover off the current page.
LIVE = ":not([aria-current])"
LOOKS = [
    dict(id="quiet", name="Quiet", family="Minimal", rules=[
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c}__link[aria-current] { background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff)); }"],
     note="The reference sidebar: no chrome, a soft hover, and the current page filled in a grey of the ink and set bold, so it isn't told by colour alone."),
    dict(id="bar", name="Accent bar", family="Minimal", rules=[
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c}__link[aria-current] { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }",
        '.{c}__link[aria-current]::before { content: ""; position: absolute; inset-block: 6px; inset-inline-start: -8px; width: 3px; border-start-end-radius: 3px; border-end-end-radius: 3px; background: currentColor; }'],
     note="A tinted row with a bar on the leading edge: the current page reads from across the screen, and the bar mirrors itself in right-to-left."),
    dict(id="pill", name="Pill", family="Filled", rules=[
        ".{c}__link { border-radius: 999px; }",
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c}__link[aria-current] { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }",
        ".{c}__link[aria-current] .{c}__count { background: transparent; box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--on-accent, #fff) 55%, transparent); color: inherit; }"],
     note="Round rows and the current page in the accent: friendly, and the loudest of the looks. Keep it for products with one accent."),
    dict(id="surface", name="Soft surface", family="Filled", rules=[
        ".{c} { border-radius: 16px; background: var(--bg-2, #f4f5f7); }",
        ".{c} :is(.{c}__label, .{c}__sub, .{c}__icon) { color: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318)); }",
        ".{c}__count { background: var(--bg, #fff); }",
        ".{c}__link:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 11%, var(--bg-2, #f4f5f7)); }",
        ".{c}__link[aria-current] { background: var(--bg, #fff); box-shadow: 0 1px 2px rgb(16 24 40 / .08), 0 0 0 1px var(--line, #e5e7eb); }"],
     note="The sidebar on a grey surface with the current page lifted onto the page colour, like a sheet of paper. Its muted text is darkened to keep 4.5:1 on the grey."),
    dict(id="bordered", name="Bordered", family="Panel", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c}__link[aria-current] { background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }"],
     note="A framed panel for layouts where the sidebar floats beside content rather than running edge to edge; the current page is an outlined tile."),
    dict(id="ink", name="Ink", family="Panel", rules=[
        ".{c} { border-radius: 16px; background: #101828; color: #e4e7ec; }",
        ".{c}__link { color: #d0d5dd; }",
        ".{c} :is(.{c}__label, .{c}__sub, .{c}__icon, .{c}__chev) { color: #98a2b3; }",
        ".{c}__mark { background: #fff; color: #101828; }",
        ".{c}__count { background: rgb(255 255 255 / .1); color: #e4e7ec; }",
        ".{c}--rail .{c}__label { background: #344054; }",
        ".{c} :is(.{c}__sep, .{c}__list--foot) { border-color: #344054; background-color: #344054; }",
        ".{c}__list--foot { background-color: transparent; }",
        ".{c}__link:hover{L} { background: #1d2939; color: #fff; }",
        ".{c}__link:active{L} { background: #263244; }",
        ".{c}__link[aria-current] { background: #344054; color: #fff; }",
        ".{c}__link[aria-current] .{c}__icon { color: #fff; }",
        ".{c}__link:focus-visible { outline-color: #84a5ff; }"],
     note="A dark sidebar with its own fixed colours, so it reads the same on light and dark pages. Every text colour holds 4.5:1 on its fill."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); box-shadow: 4px 4px 0 var(--fg, #111318); color: var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__link { border-radius: 0; color: var(--fg, #111318); }",
        ".{c} :is(.{c}__label, .{c}__sub, .{c}__icon, .{c}__chev) { color: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); }",
        ".{c}__mark { border-radius: 0; background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__count { border-radius: 0; background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}--rail .{c}__label { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c} :is(.{c}__sep, .{c}__list--foot) { border-color: var(--fg, #111318); background-color: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__list--foot { background-color: transparent; }",
        ".{c}__link:hover{L} { background: color-mix(in srgb, var(--bg, #ffffff) 85%, #a28002); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--bg, #ffffff) 76%, #977a09); }",
        ".{c}__link[aria-current] { background: #ffd23f; box-shadow: inset 0 0 0 2px var(--fg, #111318); color: #111111; }",
        ".{c}__link[aria-current] .{c}__icon { color: var(--fg, #111318); }"],
     note="Cream, a 2px frame and a hard shadow; the current page is a yellow box. Its own colours in light mode and the page's in dark mode, for playful products and campaigns."),
]
FAMILIES = ["Minimal", "Filled", "Panel", "Playful"]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"sidenav-{L['id']}"
    A = f".{c}__link"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_w: 248px; display: flex; flex-direction: column; box-sizing: border-box; width: var(--_w); max-width: 100%; max-height: var(--_max, none); padding: 12px 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}__head {{ display: flex; align-items: center; gap: 10px; padding: 4px 20px 16px; }}",
        f".{c}__mark {{ flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 11px; font-weight: 700; letter-spacing: .02em; }}",
        f".{c}__ws {{ display: grid; min-width: 0; }}",
        f".{c}__ws .{c}__text {{ font-weight: 650; letter-spacing: -.01em; }}",
        f".{c}__sub {{ overflow: hidden; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__body {{ flex: 1 1 auto; min-height: 0; padding: 0 8px; overflow-y: auto; overscroll-behavior: contain; }}",
        f".{c}__label {{ margin: 20px 12px 6px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; }}",
        f".{c}__sep {{ height: 1px; margin: 8px; border: 0; background: var(--line, #e5e7eb); }}",
        f".{c}__list {{ display: grid; gap: 2px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__list--sub {{ margin: 2px 0 4px; }}",
        f".{c}__list--foot {{ margin-top: auto; padding: 8px 8px 0; border-top: 1px solid var(--line, #e5e7eb); }}",
        f"{A} {{ position: relative; display: flex; align-items: center; gap: 10px; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 12px; border-radius: 8px; color: var(--fg, #111318); font-weight: 500; text-decoration: none; list-style: none; cursor: pointer; transition: background-color .12s, color .12s; }}",
        f"{A}::-webkit-details-marker {{ display: none; }}",
        f"{A}--sub {{ padding-inline-start: 42px; font-weight: 400; }}",
        f"{A}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f"{A}[aria-current] {{ font-weight: 600; }}",
        f".{c}__icon {{ flex: none; width: 20px; height: 20px; color: var(--muted, #666e7b); }}",
        f"{A}[aria-current] .{c}__icon {{ color: currentColor; }}",
        f".{c}__text {{ flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__count {{ flex: none; min-width: 20px; box-sizing: border-box; padding: 0 6px; border-radius: 999px; background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); font-size: 12px; font-weight: 600; line-height: 20px; text-align: center; font-variant-numeric: tabular-nums; }}",
        f".{c}__chev {{ flex: none; width: 16px; height: 16px; color: var(--muted, #666e7b); transition: transform .15s; }}",
        f".{c}__section[open] > {A} .{c}__chev {{ transform: rotate(90deg); }}",
        f".{c}:dir(rtl) .{c}__chev {{ scale: -1 1; }}",
        f".{c}:dir(rtl) .{c}__section[open] > {A} .{c}__chev {{ transform: rotate(-90deg); }}",
        f'{A}--holds .{c}__text::after {{ content: ""; display: inline-block; width: 6px; height: 6px; margin-inline-start: 8px; border-radius: 50%; background: var(--accent, #2f62e8); vertical-align: middle; }}',
        f".{c}__sr {{ {SR} }}",
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); font-size: 13px; }}",
        f".{c}--l {{ --_k: calc(1.22 * var(--density, 1)); }}",
        f".{c}--rail {{ --_w: 64px; }}",
        f".{c}--rail .{c}__head {{ justify-content: center; padding-inline: 0; }}",
        f".{c}--rail :is(.{c}__ws, .{c}__text) {{ {SR} }}",
        f".{c}--rail .{c}__body {{ overflow: visible; }}",
        f".{c}--rail .{c}__label {{ height: 1px; margin: 8px; overflow: hidden; background: var(--line, #e5e7eb); color: transparent; font-size: 0; }}",
        f".{c}--rail {A} {{ justify-content: center; padding: 0; }}",
        f".{c}--rail .{c}__count {{ position: absolute; top: 1px; inset-inline-end: 1px; min-width: 16px; padding: 0 4px; font-size: 10px; line-height: 16px; }}",
        f".{c}--rail {A}:hover > .{c}__text, .{c}--rail {A}:focus-visible > .{c}__text {{ z-index: 2; top: 50%; inset-inline-start: calc(100% + 8px); width: auto; height: auto; padding: 4px 8px; overflow: visible; clip-path: none; border-radius: 6px; background: #111318; color: #fff; font-size: 12px; font-weight: 500; line-height: 16px; transform: translateY(-50%); }}",
    ]
    lines += [x.replace("{c}", c).replace("{L}", LIVE) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {A}, .{c}__chev {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ {A}[aria-current] {{ outline: 2px solid CanvasText; outline-offset: -2px; }} {A}:hover{LIVE} {{ outline: 1px solid Highlight; outline-offset: -1px; }} {A}:focus-visible {{ outline: 2px solid Highlight; }} .{c}__count {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _groups(home, inbox, tasks, ws, projects, reports, kids, customers):
    return [dict(label="", items=[dict(icon="home", text=home, href="/home"),
                                  dict(icon="inbox", text=inbox, href="/inbox", count=12),
                                  dict(icon="tasks", text=tasks, href="/tasks", count=3)]),
            dict(label=ws, items=[dict(icon="projects", text=projects, href="/projects"),
                                  dict(icon="reports", text=reports, href="/reports",
                                       kids=[dict(text=kids[0], href="/reports/revenue"), dict(text=kids[1], href="/reports/usage"),
                                             dict(text=kids[2], href="/reports/exports")]),
                                  dict(icon="customers", text=customers, href="/customers")])]


def _foot(settings, help_):
    return [dict(icon="settings", text=settings, href="/settings"), dict(icon="help", text=help_, href="/help")]


BASE = dict(aria="Main", ws="Field Operations", ws_sub="Team workspace", mark="FO", current="/inbox",
            groups=_groups("Home", "Inbox", "My tasks", "Workspace", "Projects", "Reports", ("Revenue", "Usage", "Exports"), "Customers"),
            foot=_foot("Settings", "Help and support"),
            unread=" unread", more="more than 99 unread", holds=", current page inside", big=0)


def esc(s):
    return _h.escape(str(s))


def _icon(c, name, cls="__icon"):
    return SVG.format(cls=f"{c}{cls}", p=ICONS[name])


def _count(c, it, m):
    if not m.get("counts") or not it.get("count"):
        return ""
    n = m["big"] if m.get("big") else it["count"]
    if n > 99:
        return f'<span class="{c}__count"><span aria-hidden="true">99+</span><span class="{c}__sr">{esc(m["more"])}</span></span>'
    return f'<span class="{c}__count">{n}<span class="{c}__sr">{esc(m["unread"])}</span></span>'


def _link(c, it, m, cur=""):
    if not cur and it["href"] == m["current"]:
        cur = "page"
    a = f' aria-current="{cur}"' if cur else ""
    return (f'<a class="{c}__link" href="{esc(it["href"])}"{a}>{_icon(c, it["icon"])}'
            f'<span class="{c}__text">{esc(it["text"])}</span>{_count(c, it, m)}</a>')


def _item(c, it, m):
    kids = it.get("kids")
    if not kids:
        return f'<li class="{c}__item">{_link(c, it, m)}</li>'
    holds = any(k["href"] == m["current"] for k in kids)
    if m.get("rail") or not m.get("sections"):
        return f'<li class="{c}__item">{_link(c, it, m, "true" if holds else "")}</li>'
    opened = (m.get("open") or holds) and not m.get("closed")
    flag = holds and not opened
    sr = f'<span class="{c}__sr">{esc(m["holds"])}</span>' if flag else ""
    head = (f'<summary class="{c}__link{" " + c + "__link--holds" if flag else ""}">{_icon(c, it["icon"])}'
            f'<span class="{c}__text">{esc(it["text"])}</span>{sr}{_icon(c, "chev", "__chev")}</summary>')
    subs = ""
    for k in kids:
        a = ' aria-current="page"' if k["href"] == m["current"] else ""
        subs += f'<li class="{c}__item"><a class="{c}__link {c}__link--sub" href="{esc(k["href"])}"{a}><span class="{c}__text">{esc(k["text"])}</span></a></li>'

    return (f'<li class="{c}__item"><details class="{c}__section"{" open" if opened else ""}>{head}'
            f'<ul class="{c}__list {c}__list--sub" role="list">{subs}</ul></details></li>')


def render(look, m, uid="nav"):
    """HTML for one sidebar in one state. m is BASE updated with the size, state, content and parts."""
    m = {**BASE, **m}
    c = f"sidenav-{look['id']}"
    mods = ""
    if m.get("rail"):
        mods += f" {c}--rail"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"', f'aria-label="{esc(m["aria"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("max"):
        attrs.append(f'style="--_max: {m["max"]}px"')
    out = [f'<nav {" ".join(attrs)}>']
    if m.get("head"):
        out.append(f'  <div class="{c}__head"><span class="{c}__mark" aria-hidden="true">{esc(m["mark"])}</span>'
                   f'<span class="{c}__ws"><span class="{c}__text">{esc(m["ws"])}</span><span class="{c}__sub">{esc(m["ws_sub"])}</span></span></div>')
    out.append(f'  <div class="{c}__body">')
    for gi, g in enumerate(m["groups"]):
        lab = ""
        if g["label"] and m.get("labels"):
            lid = f"{uid}-g{gi}"
            out.append(f'    <p class="{c}__label" id="{lid}">{esc(g["label"])}</p>')
            lab = f' aria-labelledby="{lid}"'
        elif gi:
            out.append(f'    <hr class="{c}__sep">')
        out.append(f'    <ul class="{c}__list" role="list"{lab}>')
        for it in g["items"]:
            out.append("      " + _item(c, it, m))
        out.append("    </ul>")
    out.append("  </div>")
    if m.get("foot_on"):
        out.append(f'  <ul class="{c}__list {c}__list--foot" role="list">')
        for it in m["foot"]:
            out.append(f'    <li class="{c}__item">{_link(c, it, m)}</li>')
        out.append("  </ul>")
    out.append("</nav>")
    return "\n".join(out)


def named(html):
    """The nav is labelled, and every link and section has a name in its __text (kept, visually hidden, in the rail)."""
    if _re.match(r'<nav [^>]*aria-label="[^"]+"', html) is None:
        return False
    targets = _re.findall(r"<(?:a|summary) [^>]*>(.*?)</(?:a|summary)>", html)
    return bool(targets) and all(_re.search(r'__text">[^<]+<', t) for t in targets)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("aria-current", "focus-visible", ":hover", ":active", ":dir(rtl)", "--rail", "--s ", "--l ", "__count", "__chev",
                "__label", "__sep", "__list--foot", "__link--holds", "details-marker", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="current", name="Current in a section", m=dict(current="/reports/usage")),
    dict(id="collapsed", name="Collapsed rail", m=dict(rail=True)),
]
PARITY_STATES = ("default", "current", "collapsed")

CONTENT = [
    dict(id="long", name="Long names", m=dict(
        ws="Field Operations, North America and Canada", ws_sub="Enterprise workspace · 1,240 members",
        groups=_groups("Home", "Inbox and mentions", "Tasks assigned to me", "Shared workspace", "Projects and programmes",
                       "Reports and dashboards", ("Revenue by region and quarter", "Seat usage", "Scheduled exports"), "Customers and accounts"),
        foot=_foot("Workspace settings and billing", "Help, documentation and support"))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        aria="Hauptnavigation", ws="Außendienst", ws_sub="Team-Arbeitsbereich",
        groups=_groups("Startseite", "Posteingang", "Meine Aufgaben", "Arbeitsbereich", "Projekte", "Berichte",
                       ("Umsatz", "Nutzung", "Exporte"), "Kundinnen und Kunden"),
        foot=_foot("Einstellungen", "Hilfe und Support"),
        unread=" ungelesen", more="mehr als 99 ungelesen", holds=", enthält die aktuelle Seite")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", aria="التنقل الرئيسي", ws="العمليات الميدانية", ws_sub="مساحة عمل الفريق", mark="ع",
        groups=_groups("الرئيسية", "البريد الوارد", "مهامي", "مساحة العمل", "المشاريع", "التقارير",
                       ("الإيرادات", "الاستخدام", "عمليات التصدير"), "العملاء"),
        foot=_foot("الإعدادات", "المساعدة والدعم"),
        unread=" غير مقروءة", more="أكثر من 99 غير مقروءة", holds="، تتضمن الصفحة الحالية")),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="head", name="Workspace", m=dict(head=True), on=True),
    dict(id="labels", name="Group labels", m=dict(labels=True), on=True),
    dict(id="counts", name="Counts", m=dict(counts=True), on=True),
    dict(id="sections", name="Expandable section", m=dict(sections=True), on=True),
    dict(id="foot", name="Footer links", m=dict(foot_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Links", "one per destination")
WIDTH_LABEL = "Container width"
INLINE = True  # the sidebar has its own width: centre it on the canvas
# hover, focus and pressed show on the third link of the first list (the one after the current page)
FORCE_FIRST = ("__list", "__link", ':first-of-type:not([class*="__list--"]) > li:nth-child(3)')
ANATOMY_DEMO = dict(head=True, labels=True, counts=True, sections=True, foot_on=True, open=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__head": "left", "__label": "left", "__link": "right", "__count": "right", "__section": "left", "__list--foot": "left"}
ANATOMY_PICK = {"__link": 1, "__count": 0, "__label": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-sidenav.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-sidenav.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(head=True, labels=True, counts=True, sections=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-name", title="Long names", why="Page and workspace names written by admins run long; a sidebar that wraps them doubles its rows and pushes the rest out of view.",
         rule="Keep each row to one line and end long names in an ellipsis. The full name stays in the link, so screen readers and the browser's own tooltip still have it.",
         ms=[dict(CONTENT[0]["m"], **ON)]),
    dict(id="translation", title="30% longer when translated", why="“Customers” becomes “Kundinnen und Kunden”; a sidebar sized for English cuts German off.",
         rule="Size the sidebar for the longest translation you ship (about 248px holds most), and let names end in an ellipsis rather than wrap.",
         ms=[dict(CONTENT[1]["m"], **ON)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the sidebar sits on the right, the icons lead from the right and the section arrows point left.",
         rule="Use logical properties (inset-inline-start, padding-inline) so everything mirrors itself, and flip the arrows under :dir(rtl).",
         ms=[dict(CONTENT[2]["m"], **ON)]),
    dict(id="many-items", title="More pages than fit", why="Admins add pages over time; when the list outgrows the window, the footer links drop off the bottom of the screen.",
         rule="Pin the workspace and the footer, and let only the middle scroll. Past about twelve top-level pages, group them or move rare ones into Settings.",
         ms=[dict(ON, foot_on=True, open=True, max=330)]),
    dict(id="nesting", title="One level of nesting", why="Sections inside sections push names off the right edge and leave people unsure where a page lives.",
         rule="Nest one level at most. A section opens like a disclosure and lists its pages; deeper structure belongs in the page itself, with tabs or a tree.",
         ms=[dict(ON, open=True)]),
    dict(id="rail-names", title="Icons-only rail", why="A collapsed rail of icons is a guessing game: few icons are clear without a word, and an icon without a name is silent to a screen reader.",
         rule="Keep every name in the markup, visually hidden, and show it as a label on hover and focus. Let people pin the rail open, and remember their choice.",
         ms=[dict(ON, rail=True)]),
    dict(id="counts", title="Counts", why="“1,284” beside a page stretches the row, and the exact number rarely matters in a sidebar.",
         rule="Cap counts at 99+, say “12 unread” to screen readers rather than a bare number, and hide the count at zero.",
         ms=[dict(ON), dict(ON, big=128)]),
    dict(id="current-page", title="The current page", why="A current page shown only by colour is lost on colour-blind people and in high contrast, and screen readers don't announce it at all.",
         rule="Put aria-current=\"page\" on the link, and show it with a fill and bold weight, not hue alone.",
         ms=[dict(ON)]),
    dict(id="current-hidden", title="Current page in a closed section", why="When people collapse the section they're in, nothing in the sidebar says where they are.",
         rule="Open the section that holds the current page when the page loads. If someone closes it, mark the section with a dot and tell screen readers it holds the current page.",
         ms=[dict(ON, current="/reports/usage", closed=True), dict(ON, current="/reports/usage")]),
    dict(id="group-labels", title="Group labels", why="A long flat list of pages has no landmarks; screen reader users hear one undifferentiated list.",
         rule="Give each group a short label and link the list to it with aria-labelledby, so it's read as “Workspace, list, 3 items”. Without labels, use a hairline between groups.",
         ms=[dict(ON), dict(ON, labels=False)]),
    dict(id="keyboard", title="Keyboard order", why="Sidebars built from divs with click handlers can't be reached with Tab, and focus rings get clipped by the scroll area.",
         rule="Use links for pages and <details> for sections: Tab reaches each in reading order, Enter follows a link, Enter or Space opens a section. Pad the scroll area so focus rings show.",
         ms=[dict(ON)]),
    dict(id="links-not-buttons", title="Links, not buttons", why="Pages behind buttons can't be opened in a new tab, bookmarked or shared, and the back button stops working.",
         rule="Every destination is an <a href>. Only the section toggles are buttons (the <summary>).",
         ms=[dict(ON)]),
    dict(id="mobile", title="Small screens", why="A 248px sidebar takes two thirds of a phone; squeezing it next to the content leaves room for neither.",
         rule="Below about 768px, hide the sidebar behind a menu button and open it as a modal drawer (a <dialog> with showModal) that closes when a page is picked.",
         ms=[dict(ON, rail=True), dict(ON, size="l")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so the filled current page looks like every other row.",
         rule="Under forced-colors: active, outline the current page in CanvasText and the hovered row in Highlight.",
         ms=[dict(ON)]),
    dict(id="reduced-motion", title="Reduced motion", why="Rows that fade and arrows that spin as sections open are small movements repeated all day.",
         rule="Under prefers-reduced-motion, hover colours and the section arrow change at once, without a transition.",
         ms=[dict(ON, open=True)]),
]

SPEC = dict(
    use=["The main navigation of an app with five or more top-level areas people switch between all day.",
         "Products where areas have a few sub-pages each: reports, settings, admin.",
         "Wide screens, where a sidebar costs less than a row of tabs."],
    avoid=[("Two to five areas", "a top bar or tabs"),
           ("Switching views of the same data", "tabs or a segmented control"),
           ("Steps in a task", "a stepper"),
           ("Deep hierarchies", "a tree view, or breadcrumbs on the page")],
    anatomy=[("Workspace", "__head", "Optional", "Where people are: the workspace or product name. A switcher, when there is one, is a button here."),
             ("Group label", "__label", "Optional", "A short name for a group; its list points at it with aria-labelledby."),
             ("Link", "__link", "Required", "One per destination: icon, name and optional count. The current page carries aria-current=\"page\"."),
             ("Count", "__count", "Optional", "Up to 99, then 99+; screen readers hear “12 unread”."),
             ("Section", "__section", "Optional", "A <details> that holds a few sub-pages; it opens when the current page is inside."),
             ("Footer", "__list--foot", "Optional", "Settings and help, pinned to the bottom.")],
    keys=[("Tab", "Moves through the links and section toggles in reading order."),
          ("Enter", "Follows the focused link."),
          ("Enter or Space", "Opens or closes the focused section."),
          ("Skip link", "Give the page a “Skip to content” link so keyboard users don't tab through the sidebar on every page.")],
    sr=[("The sidebar", "“Main, navigation.”"),
        ("A group", "“Workspace, list, 3 items.”"),
        ("The current page", "“Inbox, 12 unread, current page, link.”"),
        ("A closed section", "“Reports, collapsed, button.” With the current page inside: “Reports, current page inside, collapsed.”"),
        ("In the rail", "The same names: they stay in the markup, visually hidden.")],
    responsive=[("Wide screens", "248px, always open."),
                ("Laptops", "Offer the 64px rail, with names on hover and focus, and remember the choice."),
                ("Phones", "Below about 768px, a menu button opens the sidebar as a modal drawer."),
                ("Zoom 200%", "Rows grow with the text; the middle scrolls and the workspace and footer stay pinned."),
                ("High contrast", "The current page keeps a CanvasText outline.")],
    dos=[(dict(ON, rail=True, labels=False), "Don't rely on icons alone.",
          dict(ON), "Do show the names, and keep them in the rail for screen readers."),
         (dict(ON, current="/reports/usage", closed=True), "Don't hide the current page in a closed section.",
          dict(ON, current="/reports/usage"), "Do open the section that holds it."),
         (dict(ON, rail=True, size="s"), "Don't shrink rail targets on touch screens.",
          dict(ON, rail=True, size="l"), "Do keep them 44px tall."),
         (dict(ON, labels=False, sections=False), "Don't list every page in one flat run.",
          dict(ON), "Do group pages under short labels."),
         ],
)
