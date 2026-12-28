"""Bottom navigation, covered end to end: one anatomy, six looks, three sizes, three to five destinations, a centre
New button, every state and the edge cases mobile web apps hit. Rendered by render() here and, in the browser, by
src/assets/js/render-bottomnav.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <nav class="bnav-{look}[ --s|--l][ --autohide]" aria-label="Main" [lang] [dir] [data-ug="bottomnav"] [style="--_inset: 34px"]>
            [<p __status id role="status">You're offline. …</p>]
            <ul __list role="list">
              <li __item><a __link href aria-current="page|true"><span __glyph> __icon </span><span __text[ __text--long]>Inbox</span> [<span __badge>12<span __sr> unread</span></span>]</a></li>
              [<li __item><button __action type="button" [aria-disabled aria-describedby]><span __fab> __icon </span><span __text>New</span></button></li>]  (in the middle)
              …
            </ul>
          </nav>
Every destination is a link with a visible label, so the bar works without JavaScript and each area can be opened
in a new tab or shared. The centre New is a button: it opens something over the page, it is never a destination.
The badge sits after the label in the markup, so the link reads “Inbox 12 unread”. Put the nav after the main
content: it sticks to the bottom of the viewport (position: sticky) and pads itself above the home indicator.
Hiding on scroll is optional and the only part that needs a script (bottomnav.js).
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "home": '<path d="M4 11 12 4l8 7"/><path d="M6 10v9h12v-9"/>',
    "inbox": '<path d="M4 13h4l1.5 3h5l1.5-3h4"/><path d="M6 5h12l2 8v6H4v-6z"/>',
    "tasks": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "customers": '<circle cx="9" cy="9" r="3.5"/><path d="M3 19c.8-3.2 3.2-5 6-5s5.2 1.8 6 5"/><path d="M16 5.5a3.5 3.5 0 0 1 0 7M18 14c1.6.6 2.6 2.4 3 5"/>',
    "reports": '<path d="M5 19V10M12 19V5M19 19v-6"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
    "more": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# rules: the look's own CSS, with {c} for its class and {L} for the guard that keeps hover off the current page.
LIVE = ":not([aria-current])"
LOOKS = [
    dict(id="quiet", name="Top bar", family="Minimal", rules=[
        ".{c} { box-shadow: inset 0 1px 0 var(--line, #e5e7eb); }",
        ".{c}__link:hover{L} { color: var(--fg, #111318); }",
        ".{c}__link:hover{L} .{c}__glyph { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} .{c}__glyph { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }",
        ".{c}__link[aria-current] { color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }",
        '.{c}__link[aria-current]::before { content: ""; position: absolute; top: 0; inset-inline: 25%; height: 3px; border-radius: 0 0 3px 3px; background: currentColor; }'],
     note="The reference bar: a hairline above, and the current page bold in the accent with a short bar on the top edge, so it reads without colour. Start here."),
    dict(id="pill", name="Pill indicator", family="Indicator", rules=[
        ".{c} { --_bar: var(--bg-2, #f4f5f7); --_g: 32px; }",
        ".{c} :is(.{c}__link, .{c}__action) { color: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318)); }",
        ".{c}__glyph { width: 56px; }",
        ".{c}__status { border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #ffffff); }",
        ".{c}__link:hover{L} .{c}__glyph { background: color-mix(in srgb, var(--fg, #111318) 7%, var(--bg-2, #f4f5f7)); }",
        ".{c}__link:active{L} .{c}__glyph { background: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg-2, #f4f5f7)); }",
        ".{c}__link[aria-current] { color: var(--fg, #111318); }",
        ".{c}__link[aria-current] .{c}__glyph { background: color-mix(in srgb, var(--accent, #2f62e8) 18%, var(--bg-2, #f4f5f7)); color: color-mix(in srgb, var(--accent, #2f62e8) 70%, var(--fg, #111318)); }",
        ".{c}__fab { border-radius: 16px; }"],
     note="Material-style: a tinted surface and the current icon in a pill, with a rounded-square New. The natural choice for the Android build of a Capacitor app."),
    dict(id="filled", name="Filled icon", family="Indicator", rules=[
        ".{c} { box-shadow: inset 0 1px 0 var(--line, #e5e7eb); }",
        ".{c}__link:hover{L} { color: var(--fg, #111318); }",
        ".{c}__link:active{L} { color: var(--fg, #111318); }",  # FG-34: press shows in full ink, not by fading
        ".{c}__link[aria-current] { color: color-mix(in srgb, var(--accent, #2f62e8) 85%, var(--fg, #111318)); }",
        ".{c}__link[aria-current] .{c}__icon { fill: currentColor; fill-opacity: 1; stroke-width: 2.2; }  /* FG-11: a solid glyph marks the page at 3:1 */",
        ".{c}__fab { width: 44px; height: 44px; margin-top: -16px; box-shadow: 0 2px 6px -1px rgb(16 24 40 / .25), 0 0 0 4px var(--_bar); }"],
     note="iOS-style: no shape behind the icon; the current icon fills in, thickens and turns bold in the accent, and a press dims the item. Feels native on iPhone."),
    dict(id="floating", name="Floating dock", family="Floating", rules=[
        ".{c} { padding: 0 calc(8px * var(--_k)) calc(12px * var(--_k) + var(--_inset, env(safe-area-inset-bottom, 0px))); background: transparent; }",
        ".{c}__list { padding: calc(6px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 18px; background: var(--_bar); box-shadow: 0 8px 24px -8px rgb(16 24 40 / .28); }",
        ".{c} :is(.{c}__link, .{c}__action) { border-radius: 12px; }",
        ".{c}__status { margin: 0 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; }",
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); color: var(--fg, #111318); }",  # FG-34: full ink on the pressed tint
        ".{c}__link[aria-current] { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__link[aria-current] .{c}__badge { border-color: var(--fg, #111318); }",
        ".{c}__fab { width: 40px; height: 40px; margin-top: 0; box-shadow: none; }"],
     note="A dock lifted off the screen edge, for full-bleed content (maps, boards, photos) that should run under it. New sits flush inside; the dock costs about 12px of height."),
    dict(id="ink", name="Ink", family="Dark", rules=[
        ".{c} { --_bar: #101828; --_fab: #84a5ff; --_on-fab: #101828; color: #e4e7ec; }",
        ".{c} :is(.{c}__link, .{c}__action) { padding-bottom: calc(10px * var(--_k)); color: #b4bcc8; }",
        ".{c}__action { color: #e4e7ec; }",
        ".{c}__status { border-bottom: 1px solid #344054; background: #1d2939; color: #e4e7ec; }",
        ".{c}__link:hover{L} { color: #ffffff; }",
        ".{c}__link:hover{L} .{c}__glyph { background: #1d2939; }",
        ".{c}__link:active{L} .{c}__glyph { background: #263244; }",
        ".{c}__link[aria-current] { color: #ffffff; }",
        '.{c}__link[aria-current]::after { content: ""; position: absolute; bottom: 3px; inset-inline: 38%; height: 3px; border-radius: 3px; background: currentColor; }',
        ".{c}__link:focus-visible, .{c}__action:focus-visible .{c}__fab { outline-color: #84a5ff; }",
        '.{c}__action[aria-disabled="true"] { color: #b4bcc8; }',
        '.{c}__action[aria-disabled="true"] .{c}__fab { background: #263244; color: #b4bcc8; box-shadow: inset 0 0 0 1px #475467; }'],
     note="Dark chrome with its own fixed colours, so the bar reads the same on light and dark pages; the current page is white, bold and underlined with a short bar."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_bar: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_fab: #ffd23f; --_on-fab: var(--fg, #111318); border-top: 2px solid var(--fg, #111318); color: var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__link, .{c}__action) { border-radius: 0; color: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); }",
        ".{c}__action { color: var(--fg, #111318); }",
        ".{c}__glyph { border-radius: 0; }",
        ".{c}__status { border-bottom: 2px solid var(--fg, #111318); background: #111111; color: #fffdf5; }",
        ".{c}__badge { border-radius: 0; border-color: var(--fg, #111318); background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__link:hover{L} .{c}__glyph { background: color-mix(in srgb, var(--bg, #ffffff) 85%, #a28002); }",
        ".{c}__link:active{L} .{c}__glyph { background: color-mix(in srgb, var(--bg, #ffffff) 76%, #977a09); }",
        ".{c}__link[aria-current] { color: var(--fg, #111318); }",
        ".{c}__link[aria-current] .{c}__glyph { background: #ffd23f; box-shadow: inset 0 0 0 2px var(--fg, #111318); color: #111111; }",
        ".{c}__fab { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        '.{c}__action[aria-disabled="true"] .{c}__fab { border-style: dashed; border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 85%, #a28002); color: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); box-shadow: none; }'],
     note="Cream, a 2px rule, monospace labels and the current page in a yellow box. Its own colours in light mode and the page's in dark mode, for playful products and campaigns; monospace labels wrap sooner in German."),
]
FAMILIES = ["Minimal", "Indicator", "Floating", "Dark", "Playful"]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"bnav-{L['id']}"
    A = f".{c}__link"
    B = f".{c}__action"
    T = f".{c} :is({A}, {B})"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_g: 28px; --_bar: var(--bg, #ffffff); --_fab: var(--accent, #2f62e8); --_on-fab: var(--on-accent, #ffffff); position: sticky; bottom: 0; display: block; box-sizing: border-box; width: 100%; padding: 0 calc(4px * var(--_k)) var(--_inset, env(safe-area-inset-bottom, 0px)); background: var(--_bar); color: var(--fg, #111318); font-size: 12px; line-height: 14px; text-align: center; }}",
        f".{c}__status {{ margin: 0 calc(-4px * var(--_k)); padding: calc(8px * var(--_k)) 16px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}__list {{ display: flex; justify-content: center; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ display: flex; flex: 1 1 72px; min-width: 0; max-width: 168px; }}",
        f"{T} {{ position: relative; display: flex; flex: 1; flex-direction: column; align-items: center; gap: calc(4px * var(--_k)); box-sizing: border-box; min-width: 0; min-height: max(48px, calc(56px * var(--_k))); margin: 0; padding: calc(6px * var(--_k)) 1px; border: 0; border-radius: 12px; background: none; color: var(--muted, #666e7b); font: inherit; font-weight: 500; text-decoration: none; cursor: pointer; -webkit-tap-highlight-color: transparent; touch-action: manipulation; transition: color .15s, background-color .15s, opacity .15s; }}",
        f".{c}__glyph {{ display: grid; place-items: center; flex: none; width: 48px; max-width: 100%; height: var(--_g); border-radius: 999px; transition: background-color .15s; }}",
        f".{c}__icon {{ flex: none; width: 20px; height: 20px; }}",
        f".{c}__text {{ max-width: 100%; overflow-wrap: anywhere; hyphens: auto; }}",
        f".{c}__text--long {{ font-size: 11px; line-height: 13px; letter-spacing: -.01em; }}",
        f"{A}[aria-current] {{ font-weight: 600; }}",
        f".{c}__badge {{ position: absolute; top: calc(6px * var(--_k) - 4px); inset-inline-start: calc(50% + 4px); min-width: 20px; box-sizing: border-box; padding: 0 6px; border: 2px solid var(--_bar); border-radius: 999px; background: var(--danger, #b42318); color: var(--on-danger, #ffffff); font-size: 11px; font-weight: 600; line-height: 14px; font-variant-numeric: tabular-nums; }}",
        f".{c}__sr {{ {SR} }}",
        f"{B} {{ color: var(--fg, #111318); }}",
        f".{c}__fab {{ display: grid; place-items: center; flex: none; box-sizing: border-box; width: 48px; height: 48px; margin-top: -20px; border-radius: 999px; background: var(--_fab); color: var(--_on-fab); box-shadow: 0 4px 12px -2px rgb(16 24 40 / .3), 0 0 0 4px var(--_bar); transition: background-color .15s, transform .15s; }}",
        f'{B}:hover:not([aria-disabled="true"]) .{c}__fab {{ background: color-mix(in srgb, var(--_fab) 86%, var(--fg, #111318)); }}',
        f'{B}:active:not([aria-disabled="true"]) .{c}__fab {{ background: color-mix(in srgb, var(--_fab) 76%, var(--fg, #111318)); transform: translateY(1px); }}',
        f"{A}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f"{B}:focus-visible {{ outline: none; }}",
        f"{B}:focus-visible .{c}__fab {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f'{B}[aria-disabled="true"] {{ color: var(--muted, #666e7b); cursor: not-allowed; }}',
        f'{B}[aria-disabled="true"] .{c}__fab {{ width: 48px; height: var(--_g); margin-top: 0; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }}',
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.14 * var(--density, 1)); --_g: 32px; }}",
        f".{c}--autohide {{ transition: transform .25s ease; }}",
        f".{c}--hidden {{ transform: translateY(calc(100% + 24px)); }}",
        f".{c}--hidden:focus-within {{ transform: none; }}",
    ]
    lines += [x.replace("{c}", c).replace("{L}", LIVE) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {T}, .{c}__glyph, .{c}__fab, .{c}--autohide {{ transition: none; }} .{c}--hidden {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border-top: 1px solid CanvasText; }} {A}[aria-current] .{c}__glyph {{ outline: 2px solid CanvasText; outline-offset: -2px; }} {A}[aria-current] .{c}__text {{ text-decoration: underline 2px; text-underline-offset: 2px; }} {A}:focus-visible, {B}:focus-visible .{c}__fab {{ outline: 2px solid Highlight; }} .{c}__badge {{ border-color: CanvasText; }} .{c}__fab {{ border: 1px solid CanvasText; }} {B}[aria-disabled=\"true\"] {{ color: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _items(home, inbox, tasks, customers, reports, settings):
    return [dict(icon="home", text=home, href="/home"),
            dict(icon="inbox", text=inbox, href="/inbox", count=12, unit="unread"),
            dict(icon="tasks", text=tasks, href="/tasks", count=3, unit="due"),
            dict(icon="customers", text=customers, href="/customers"),
            dict(icon="reports", text=reports, href="/reports"),
            dict(icon="settings", text=settings, href="/settings")]


BASE = dict(aria="Main", lang="", current="/inbox", n=4,
            items=_items("Home", "Inbox", "Tasks", "Customers", "Reports", "Settings"),
            more_item=dict(icon="more", text="More", href="/more"),
            new="New", unread=" unread", due=" due today", over="more than 99 unread",
            status="You're offline. New is unavailable until you reconnect.", why=True, big=0)

LONG = 8  # labels longer than this step down from 12 to 11px


def esc(s):
    return _h.escape(str(s))


def _icon(c, name, cls="__icon"):
    return SVG.format(cls=f"{c}{cls}", p=ICONS[name])


def _badge(c, it, m):
    if not m.get("counts") or not it.get("count"):
        return ""
    n = m["big"] if (m.get("big") and it["unit"] == "unread") else it["count"]
    if n > 99:
        return f' <span class="{c}__badge"><span aria-hidden="true">99+</span><span class="{c}__sr">{esc(m["over"])}</span></span>'
    return f' <span class="{c}__badge">{n}<span class="{c}__sr">{esc(m[it["unit"]])}</span></span>'


def _text(c, s):
    long = f" {c}__text--long" if len(s) > LONG else ""
    return f'<span class="{c}__text{long}">{esc(s)}</span>'


def _link(c, it, m):
    cur = ""
    if it["href"] == m["current"]:
        cur = "page"
    elif m["current"].startswith(it["href"] + "/"):
        cur = "true"
    a = f' aria-current="{cur}"' if cur else ""
    return (f'<a class="{c}__link" href="{esc(it["href"])}"{a}><span class="{c}__glyph">{_icon(c, it["icon"])}</span>'
            f'{_text(c, it["text"])}{_badge(c, it, m)}</a>')


def _action(c, m, uid):
    dis = ""
    if m.get("offline"):
        dis = ' aria-disabled="true"' + (f' aria-describedby="{uid}-status"' if m.get("why") else "")
    return (f'<button class="{c}__action" type="button"{dis}><span class="{c}__fab">{_icon(c, "plus")}</span>'
            f'{_text(c, m["new"])}</button>')


def render(look, m, uid="bnav"):
    """HTML for one bar in one state. m is BASE updated with the size, state, content and parts."""
    m = {**BASE, **m}
    c = f"bnav-{look['id']}"
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("autohide"):
        mods += f" {c}--autohide"
    attrs = [f'class="{c}{mods}"', f'aria-label="{esc(m["aria"])}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("autohide"):
        attrs.append('data-ug="bottomnav"')
    if m.get("inset"):
        attrs.append(f'style="--_inset: {m["inset"]}px"')
    out = [f'<nav {" ".join(attrs)}>']
    if m.get("offline") and m.get("action") and m.get("why"):
        out.append(f'  <p class="{c}__status" id="{uid}-status" role="status">{esc(m["status"])}</p>')
    out.append(f'  <ul class="{c}__list" role="list">')
    items = m["items"][:4] + [m["more_item"]] if m.get("more_tab") else m["items"][:m["n"]]
    mid = (len(items) + 1) // 2
    for i, it in enumerate(items):
        if m.get("action") and i == mid:
            out.append(f'    <li class="{c}__item">{_action(c, m, uid)}</li>')
        out.append(f'    <li class="{c}__item">{_link(c, it, m)}</li>')
    out.append("  </ul>")
    out.append("</nav>")
    return "\n".join(out)


def named(html):
    """The nav is labelled, and every link and button has a visible name in its __text."""
    if _re.match(r'<nav [^>]*aria-label="[^"]+"', html) is None:
        return False
    targets = _re.findall(r"<(?:a|button) [^>]*>(.*?)</(?:a|button)>", html)
    return bool(targets) and all(_re.search(r'__text[^"]*">[^<]+<', t) for t in targets)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("aria-current", "focus-visible", ":hover", ":active", 'aria-disabled="true"', "safe-area-inset-bottom", "__badge",
                "__fab", "__text--long", "__status", "--autohide", "--hidden", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ON = dict(counts=True, action=True)

# every state shows the whole bar (badges and New); the Inspector's part switches still turn them off
STATES = [
    dict(id="default", name="Default", m=dict(ON)),
    dict(id="hover", name="Hover", m=dict(ON), force="hover"),
    dict(id="focus", name="Focus", m=dict(ON), force="focus"),
    dict(id="pressed", name="Pressed", m=dict(ON), force="active"),
    dict(id="inside", name="On a detail page", m=dict(ON, current="/inbox/T-2041")),
    dict(id="overflow", name="Count over 99", m=dict(ON, big=128)),
    dict(id="offline", name="New unavailable", m=dict(ON, offline=True)),
]
PARITY_STATES = ("default", "inside", "offline")

CONTENT = [
    dict(id="long", name="Long names", m=dict(
        items=_items("Home", "Inbox and mentions", "Assigned to me", "Customer accounts", "Reports and analytics", "Workspace settings"),
        more_item=dict(icon="more", text="More pages", href="/more"), new="New record")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        aria="Hauptnavigation", lang="de",
        items=_items("Startseite", "Post\u00adeingang", "Aufgaben", "Kundinnen und Kunden", "Berichte", "Ein\u00adstellungen"),
        more_item=dict(icon="more", text="Mehr", href="/more"), new="Neu",
        unread=" ungelesen", due=" heute fällig", over="mehr als 99 ungelesen",
        status="Sie sind offline. „Neu“ ist wieder verfügbar, sobald Sie verbunden sind.")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", lang="ar", aria="التنقل الرئيسي",
        items=_items("الرئيسية", "البريد الوارد", "المهام", "العملاء", "التقارير", "الإعدادات"),
        more_item=dict(icon="more", text="المزيد", href="/more"), new="جديد",
        unread=" غير مقروءة", due=" مستحقة اليوم", over="أكثر من 99 غير مقروءة",
        status="أنت غير متصل. «جديد» غير متاح حتى تعود للاتصال.")),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="n", name="Destinations", default="4", options=[
        dict(id="3", name="3", m=dict(n=3)),
        dict(id="4", name="4", m=dict(n=4)),
        dict(id="5", name="5", m=dict(n=5))]),
]

PARTS = [
    dict(id="counts", name="Badges", m=dict(counts=True), off=dict(counts=False), on=True),
    dict(id="action", name="New button", m=dict(action=True), off=dict(action=False), on=True),
    dict(id="hide", name="Hide on scroll", m=dict(autohide=True), js=True),
]

JS = dict(file="bottomnav.js", parts=["hide"], note="Hiding on scroll needs",
          facts="hides a docked bar while scrolling down and brings it back on scroll up, at the top and on focus")

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Destinations", "links with icon and label")
WIDTH_LABEL = "Screen width"
# hover, focus and pressed show on the first destination (Home; the current page is Inbox)
FORCE_FIRST = ("__item", "__link")
ANATOMY_DEMO = dict(counts=True, action=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"": "left", "__link": "top", "__glyph": "top", "__text": "top", "__badge": "right", "__action": "top"}
ANATOMY_PICK = {"__link": 0, "__glyph": 1, "__text": 4, "__badge": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-bottomnav.js composes the same way; tools/check.py compares the two."""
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
    """What render-bottomnav.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, long=LONG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long names", why="Admins name areas “Customer accounts” or “Assigned to me”; at a fifth of a phone's width a label cut to “Custo…” leaves people guessing.",
         rule="Labels wrap at spaces and step down from 12 to 11px past eight characters; they are never cut with an ellipsis, so the bar grows a line instead. Prefer one short word.",
         ms=[dict(CONTENT[0]["m"], **ON)]),
    dict(id="translation", title="30% longer when translated", why="“Customers” becomes “Kundinnen und Kunden”; a bar sized for English either cuts German off or pushes past the screen edge.",
         rule="Labels wrap and shrink one step instead of truncating. Put a soft hyphen (&shy;) in long compound words such as Post&shy;eingang, and set lang so hyphens: auto can help where the browser has a dictionary.",
         ms=[dict(CONTENT[1]["m"], **ON)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first destination sits on the right and the badge belongs on the other side of the icon.",
         rule="The flex row and logical properties (inset-inline-start) mirror the bar under dir=\"rtl\" with no extra rules. Keep the same order of destinations, mirrored.",
         ms=[dict(CONTENT[2]["m"], **ON)]),
    dict(id="too-many", title="Three to five destinations", why="Every team wants its area in the bar; at six, each slot on a 360px phone is 60px wide and no label fits.",
         rule="Three to five. Past five, keep the four most used and make the fifth “More”, a page that lists the rest.",
         ms=[dict(ON, action=False, n=6), dict(ON, action=False, more_tab=True)]),
    dict(id="current-page", title="The current page", why="A current tab shown only by a colour change is lost on colour-blind people and in bright sunlight, and screen readers don't hear it at all.",
         rule="aria-current=\"page\" on the link, plus bold weight and a shape that depends on the look: a bar, a pill, a filled icon, a tile or an underline.",
         ms=[dict(ON)]),
    dict(id="inside", title="On a detail page", why="Open task T-2041 from Inbox and nothing in the bar is current any more, so people lose track of which area they're in.",
         rule="Keep the area marked while people are deeper inside it: aria-current=\"true\" (not \"page\") on its link, with the same look. Tapping it returns to the area's list.",
         ms=[dict(ON, current="/inbox/T-2041")]),
    dict(id="badges", title="Counts", why="“1,284” on an icon covers its neighbour, and a bare number tells a screen reader nothing about what it counts.",
         rule="Cap at 99+, put the meaning in the link's name (“Inbox 12 unread”), and remove the badge at zero rather than showing 0.",
         ms=[dict(ON), dict(ON, big=1284)]),
    dict(id="centre-action", title="The centre New button", why="A raised New button looks like a destination; when it navigates, people tap it to get back to “New” and lose their place.",
         rule="Make it a <button> that opens a sheet or form over the current page, never a link: it has no current state. Keep four destinations with it, two on each side.",
         ms=[dict(ON)]),
    dict(id="labels", title="Labels, not icons alone", why="Few icons are clear without a word: a bell, a grid or a pie can mean three things, and bars that show only the current label hide the rest.",
         rule="Every destination shows its label, always. Icons are aria-hidden; the link's name comes from the visible text, so voice control users can say it.",
         ms=[dict(ON)]),
    dict(id="safe-area", title="Home indicator", why="On iPhones without a home button the system's home gesture starts in the bottom 34px; targets placed there are hard to tap and fight the gesture.",
         rule="Pad the bottom with env(safe-area-inset-bottom), which needs viewport-fit=cover in the viewport meta tag (the demo fakes 34px). The bar's colour runs under the indicator; the targets stay above it.",
         ms=[dict(ON, inset=34)]),
    dict(id="touch", title="Touch targets", why="The icons are 20px; a bar that reacts only on the icon misses thumbs, and gaps between items swallow taps.",
         rule="The whole slot is the link: at least 48px tall at any density and the full width of its slot, with no gaps between slots.",
         ms=[dict(ON)]),
    dict(id="hide-on-scroll", title="Hiding on scroll", why="On a phone the bar takes 56px of a 640px screen; long reading pages want the room back, but a bar that vanishes for good strands people.",
         rule="Optional, with bottomnav.js: hide while scrolling down, come back on any scroll up, near the top and when focus enters the bar. Only a bar docked to the viewport hides.",
         ms=[dict(ON, autohide=True)]),
    dict(id="offline", title="New while offline", why="Offline, a New button that does nothing on tap looks broken, and one that disappears leaves a hole in the bar.",
         rule="Keep it with aria-disabled=\"true\", so it stays focusable, flatten it into the bar and link it to a visible reason with aria-describedby. If people can never create here, remove it instead.",
         ms=[dict(ON, offline=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so the pills, tiles and tints that mark the current page disappear.",
         rule="Under forced-colors: active, outline the current icon in CanvasText and underline its label; focus rings use Highlight.",
         ms=[dict(ON)]),
    dict(id="reduced-motion", title="Reduced motion", why="A bar sliding away and back with every flick of the thumb is constant movement at the edge of vision.",
         rule="Under prefers-reduced-motion the bar never hides on scroll, and hover and press change at once, without transitions.",
         ms=[dict(ON, autohide=True)]),
]

SPEC = dict(
    use=["Mobile web apps and the phone build of a Capacitor app, with three to five top-level areas people switch between often.",
         "Areas of equal weight that each keep their place (scroll, filters) when people come back.",
         "Phones held in one hand: the bar sits in thumb reach."],
    avoid=[("Wide screens (from about 600px)", "a navigation rail, side navigation or a top app bar"),
           ("Six or more areas", "four plus More, or side navigation in a drawer"),
           ("Switching views of the same data", "tabs or a segmented control"),
           ("Actions such as Save or Share", "a toolbar or the page's own buttons"),
           ("Steps in a flow (setup, checkout)", "hide the bar and use a stepper")],
    anatomy=[("Bar", "", "Required", "A <nav> with an aria-label, placed after the main content; it sticks to the bottom and pads itself above the home indicator."),
             ("Destination", "__link", "Required", "One link per top-level area, the whole slot wide and at least 48px tall. The current one carries aria-current."),
             ("Icon", "__glyph", "Required", "A 20px inline SVG, hidden from screen readers. Most looks draw the current-page shape here."),
             ("Label", "__text", "Required", "Always visible; shrinks one step past eight characters and wraps at spaces, never cut with an ellipsis."),
             ("Badge", "__badge", "Optional", "Up to 99, then 99+; read as part of the link's name, “Inbox 12 unread”."),
             ("New button", "__action", "Optional", "A <button> in the middle that opens a sheet or form; never a destination.")],
    keys=[("Tab", "Moves through the destinations and the New button in order. Put the nav after the main content so Tab reaches the page first."),
          ("Enter", "Follows the focused link."),
          ("Enter or Space", "Presses New."),
          ("Focus", "A bar hidden on scroll comes back as soon as focus enters it.")],
    sr=[("The bar", "“Main, navigation.”"),
        ("A destination", "“Home, link.”"),
        ("The current page", "“Inbox 12 unread, current page, link.”"),
        ("On a detail page", "The area's link is read as current (aria-current=\"true\"); the exact word depends on the screen reader."),
        ("New, offline", "“New, button”, announced as unavailable or dimmed, then the reason from aria-describedby.")],
    responsive=[("Phones", "Full width, docked to the bottom, with the safe area below the targets."),
                ("Tablets", "Slots stop at 168px and the group centres. From about 600px wide, move the same destinations into a navigation rail."),
                ("Wide screens", "No bottom bar: hide it with a media query and show side navigation or a top app bar."),
                ("On-screen keyboard", "Hide the bar while a text field has focus, so it doesn't ride on top of the keyboard."),
                ("Zoom 200%", "Labels wrap and the bar grows taller rather than cutting names; consider hiding on scroll so it doesn't cover the page."),
                ("High contrast", "The current icon keeps a CanvasText outline and its label an underline.")],
    dos=[(dict(ON, action=False, n=6), "Don't squeeze six areas into the bar.",
          dict(ON, action=False, more_tab=True), "Do keep five at most; the fifth can be More."),
         (dict(ON, n=3), "Don't put New off-centre between uneven halves.",
          dict(ON), "Do balance it: two destinations each side."),
         (dict(ON, offline=True, why=False), "Don't disable New without saying why.",
          dict(ON, offline=True), "Do link it to a visible reason."),
         ],
)
