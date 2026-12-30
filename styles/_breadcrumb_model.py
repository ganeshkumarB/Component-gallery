"""Breadcrumbs, covered end to end: one anatomy, six looks, three separators, three sizes, a collapsed middle, a
back-link layout for small screens, every state and the edge cases real product pages hit. Rendered by render()
here and, in the browser, by src/assets/js/render-breadcrumb.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <nav class="crumb-{look}[ --s|--l]" aria-label="Breadcrumb" [dir]>
            <ol __list role="list">
              <li __item><a __link href="/"> [__icon <span __sr>Home</span> | <span __text>Home</span>] </a></li>
              <li __item> __sep <details __fold><summary __more aria-label="Show 2 more levels">…</summary>
                <ul __menu role="list"><li __mitem><a __mlink href>Workspace</a></li> …</ul></details></li>
              <li __item> __sep <a __link href><span __text>Q3 planning</span></a></li>
              <li __item> __sep <span __current aria-current="page">Q3 revenue report</span></li>
            </ol>
          </nav>
     or   <nav …><a __back href> __arrow <span __sr>Back to </span><span __text>Revenue</span></a></nav>
Levels are links, so the trail works without JavaScript. Separators are drawn inside the items and hidden from
screen readers, which read the trail as a list. The current page is plain text with aria-current="page".
The collapsed middle is a <details> disclosure: Enter or Space opens it, Tab reaches its links. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chevron": '<path d="m9 6 6 6-6 6"/>', "slash": '<path d="M15 4 9 20"/>',
         "dot": '<circle cx="12" cy="12" r="1.5" fill="currentColor"/>',
         "home": '<path d="M4 11 12 4l8 7"/><path d="M6 10v9h12v-9"/>', "back": '<path d="M19 12H5"/><path d="m11 6-6 6 6 6"/>'}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="classic", name="Classic", family="Text", rules=[
        ".{c} :is(.{c}__link, .{c}__back):hover { color: var(--fg, #111318); text-decoration: underline; }",
        ".{c} :is(.{c}__link, .{c}__back):active { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }"],
     note="The reference trail: muted links that darken and underline on hover, and the current page in ink and bold, so it isn't told by colour alone."),
    dict(id="underlined", name="Underlined", family="Text", rules=[
        ".{c} :is(.{c}__link, .{c}__back) { color: var(--accent, #2f62e8); text-decoration: underline; text-decoration-color: color-mix(in srgb, currentColor 40%, transparent); }",
        ".{c} :is(.{c}__link, .{c}__back):hover { text-decoration-color: currentColor; }",
        ".{c} :is(.{c}__link, .{c}__back):active { background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); }"],
     note="Accent links that are always underlined, as links are in body text. The safest choice when the trail sits among other grey text."),
    dict(id="path", name="Path", family="Text", rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__link, .{c}__back) { color: var(--fg, #111318); }",
        ".{c} :is(.{c}__link, .{c}__back):hover { background: var(--bg-2, #f4f5f7); }",
        ".{c} :is(.{c}__link, .{c}__back):active { background: var(--line, #e5e7eb); }",
        ".{c}__current { font-weight: 500; color: var(--accent, #2f62e8); }"],
     note="Monospace, in ink, with soft tiles on hover: reads like a file path. Pair it with the slash separator in developer tools."),
    dict(id="pills", name="Pills", family="Contained", rules=[
        ".{c} :is(.{c}__link, .{c}__back, .{c}__current, .{c}__more) { padding-inline: 12px; border-radius: 999px; }",
        ".{c} :is(.{c}__link, .{c}__back, .{c}__more) { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c} :is(.{c}__link, .{c}__back):hover { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c} :is(.{c}__link, .{c}__back):active { background: color-mix(in srgb, var(--fg, #111318) 16%, var(--bg, #fff)); }",
        ".{c}__current { background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }"],
     note="Each level is a tile, so every target is visible and large; the current page is tinted in the accent. Good on touch screens."),
    dict(id="bar", name="Bar", family="Contained", rules=[
        ".{c} { display: inline-block; max-width: 100%; box-sizing: border-box; padding: 4px 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c} :is(.{c}__link, .{c}__back):hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c} :is(.{c}__link, .{c}__back):active { background: var(--line, #e5e7eb); color: var(--fg, #111318); }"],
     note="The trail inside a framed bar: it reads as one control and holds its place at the top of dense admin pages."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { padding: 4px 8px; border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__link, .{c}__back, .{c}__more) { border-radius: 0; color: var(--fg, #111318); text-decoration: underline; text-decoration-thickness: 2px; }",
        ".{c} :is(.{c}__link, .{c}__back):hover { background: #ffd23f; color: #111111; }",
        ".{c} :is(.{c}__link, .{c}__back):active { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__sep { color: var(--fg, #111318); }",
        ".{c}__current { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); box-shadow: 3px 3px 0 var(--fg, #111318); color: var(--fg, #111318); line-height: calc(var(--_h) - 4px); }",
        ".{c}__menu { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__mlink { border-radius: 0; color: var(--fg, #111318); }"],
     note="Thick underlines and the current page in a framed, hard-shadowed box. Its own colours in light mode and the page's in dark mode, for playful products."),
]
FAMILIES = ["Text", "Contained", "Playful"]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"crumb-{L['id']}"
    A = f".{c} :is(.{c}__link, .{c}__back, .{c}__more, .{c}__mlink)"
    lines = [
        f".{c} {{ --_h: 32px; --_fs: 14px; color: var(--fg, #111318); font-size: var(--_fs); line-height: 20px; }}",
        f".{c}__list {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0 2px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ display: inline-flex; align-items: center; gap: 2px; min-width: 0; }}",
        f".{c}__sep {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__link, .{c}__back {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: var(--_h); padding: 0 8px; border-radius: 8px; color: var(--muted, #666e7b); text-decoration: none; text-underline-offset: 3px; cursor: pointer; transition: color .12s, background-color .12s; }}",
        f"{A}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__text, .{c}__current {{ overflow: hidden; max-width: var(--_max, 24ch); text-overflow: ellipsis; white-space: nowrap; }}",
        f'.{c}__current {{ display: block; box-sizing: border-box; height: var(--_h); padding: 0 8px; color: var(--fg, #111318); line-height: var(--_h); }}',
        f'.{c}__current[aria-current="page"] {{ font-weight: 600; letter-spacing: -.01em; }}',
        f".{c}__icon, .{c}__arrow {{ flex: none; }}",
        f".{c}:dir(rtl) :is(.{c}__sep, .{c}__arrow) {{ scale: -1 1; }}",
        f".{c}__fold {{ position: relative; }}",
        f".{c}__more {{ display: inline-grid; place-items: center; box-sizing: border-box; min-width: var(--_h); height: var(--_h); border-radius: 8px; color: var(--muted, #666e7b); font-weight: 700; letter-spacing: .08em; list-style: none; cursor: pointer; }}",
        f".{c}__more::-webkit-details-marker {{ display: none; }}",
        f".{c}__more:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__menu {{ position: absolute; z-index: 3; top: calc(100% + 4px); inset-inline-start: 0; display: grid; min-width: 180px; margin: 0; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgb(16 24 40 / .04), 0 12px 32px -8px rgb(16 24 40 / .16); list-style: none; }}",
        f".{c}__mitem {{ display: flex; }}",
        f".{c}__mlink {{ display: flex; flex: 1; align-items: center; min-height: 32px; padding: 0 12px; border-radius: 8px; color: var(--fg, #111318); text-decoration: none; white-space: nowrap; }}",
        f".{c}__mlink:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__sr {{ {SR} }}",
        f".{c}--s {{ --_h: 28px; --_fs: 13px; }}",
        f".{c}--l {{ --_h: 44px; --_fs: 16px; line-height: 24px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__link, .{c}__back {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__sep {{ color: CanvasText; }} .{c}__current {{ border: 1px solid CanvasText; }} {A}:focus-visible {{ outline-color: Highlight; }} .{c}__menu {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _lv(*pairs):
    return [dict(text=t, href=h) for t, h in pairs]


PATHS = ("/", "/projects", "/projects/q3", "/projects/q3/report")
DEEP = ("/", "/workspace", "/workspace/projects", "/workspace/projects/q3", "/workspace/projects/q3/revenue", "/workspace/projects/q3/revenue/report")
BASE = dict(aria="Breadcrumb", more="Show {n} more levels", back_sr="Back to ", sep="chevron",
            levels=_lv(*zip(("Home", "Projects", "Q3 planning", "Q3 revenue report"), PATHS)),
            deep=_lv(*zip(("Home", "Workspace", "Projects", "Q3 planning", "Revenue", "Q3 revenue report"), DEEP)))


def esc(s):
    return _h.escape(str(s))


def _svg(c, cls, name, s=16):
    return SVG.format(cls=f"{c}{cls}", s=str(s), p=ICONS[name])


def _link(c, lv, m, first):
    if first and m.get("home"):
        inner = f'{_svg(c, "__icon", "home")}<span class="{c}__sr">{esc(lv["text"])}</span>'
    else:
        inner = f'<span class="{c}__text">{esc(lv["text"])}</span>'
    return f'<a class="{c}__link" href="{esc(lv["href"])}">{inner}</a>'


def render(look, m, uid="crumbs"):
    """HTML for one trail in one state. m is BASE updated with the separator, size, layout, state, content and parts."""
    m = {**BASE, **m}
    c = f"crumb-{look['id']}"
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', f'aria-label="{esc(m["aria"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    levels = m["deep"] if m.get("collapse") or m.get("long_path") else m["levels"]
    if m.get("back"):
        up = levels[-2]
        return (f'<nav {" ".join(attrs)}>\n  <a class="{c}__back" href="{esc(up["href"])}">{_svg(c, "__arrow", "back")}'
                f'<span class="{c}__sr">{esc(m["back_sr"])}</span><span class="{c}__text">{esc(up["text"])}</span></a>\n</nav>')
    trail = levels if m.get("current_on") else levels[:-1]
    sep = _svg(c, "__sep", m["sep"])
    out = [f'<nav {" ".join(attrs)}>', f'  <ol class="{c}__list" role="list">']
    hidden = []
    if m.get("collapse") and len(trail) > 4:
        hidden = trail[1:-2]
        trail = [trail[0], None] + trail[-2:]
    last = len(trail) - 1
    for i, lv in enumerate(trail):
        s = sep if i else ""
        if lv is None:
            items = "".join(f'<li class="{c}__mitem"><a class="{c}__mlink" href="{esc(x["href"])}">{esc(x["text"])}</a></li>' for x in hidden)
            label = m["more"].replace("{n}", str(len(hidden)))
            out.append(f'    <li class="{c}__item">{s}<details class="{c}__fold"><summary class="{c}__more" aria-label="{esc(label)}">…</summary>'
                       f'<ul class="{c}__menu" role="list">{items}</ul></details></li>')
        elif i == last and m.get("current_on"):
            out.append(f'    <li class="{c}__item">{s}<span class="{c}__current" aria-current="page">{esc(lv["text"])}</span></li>')
        else:
            out.append(f'    <li class="{c}__item">{s}{_link(c, lv, m, i == 0)}</li>')
    out += ["  </ol>", "</nav>"]
    return "\n".join(out)


def named(html):
    """The nav is labelled; every link says where it goes (visible text or hidden text), and the fold button has a label."""
    if _re.match(r'<nav [^>]*aria-label="[^"]+"', html) is None:
        return False
    links = _re.findall(r"<a [^>]*>(.*?)</a>", html)
    ok = bool(links) and all(_re.search(r'__(?:text|sr)">[^<]+<', a) or not a.startswith("<") for a in links)
    return ok and all('aria-label="' in s for s in _re.findall(r"<summary [^>]*>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-current="page"', "focus-visible", ":hover", ":active", ":dir(rtl)", "__sep", "__current", "__more", "__menu",
                "__back", "--s ", "--l ", "details-marker", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="collapsed", name="Collapsed", m=dict(collapse=True)),
]
PARITY_STATES = ("default", "collapsed")

CONTENT = [
    dict(id="long", name="Long names", m=dict(
        levels=_lv(*zip(("Home", "Enterprise accounts and contracts", "Northern region renewals", "Renewal terms for the 2026–2027 contract year"), PATHS)),
        deep=_lv(*zip(("Home", "Shared workspace", "Enterprise accounts and contracts", "Northern region renewals", "Pricing", "Renewal terms for the 2026–2027 contract year"), DEEP)))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        aria="Brotkrumennavigation", more="{n} weitere Ebenen anzeigen", back_sr="Zurück zu ",
        levels=_lv(*zip(("Startseite", "Projekte", "Q3-Planung", "Umsatzbericht für Q3"), PATHS)),
        deep=_lv(*zip(("Startseite", "Arbeitsbereich", "Projekte", "Q3-Planung", "Umsatz", "Umsatzbericht für Q3"), DEEP)))),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", aria="مسار التنقل", more="عرض {n} مستويات أخرى", back_sr="العودة إلى ",
        levels=_lv(*zip(("الرئيسية", "المشاريع", "تخطيط الربع الثالث", "تقرير إيرادات الربع الثالث"), PATHS)),
        deep=_lv(*zip(("الرئيسية", "مساحة العمل", "المشاريع", "تخطيط الربع الثالث", "الإيرادات", "تقرير إيرادات الربع الثالث"), DEEP)))),
]

CONTROLS = [
    dict(id="sep", name="Separator", default="chevron", options=[
        dict(id="chevron", name="Chevron", m={}),
        dict(id="slash", name="Slash", m=dict(sep="slash")),
        dict(id="dot", name="Dot", m=dict(sep="dot"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="layout", name="Layout", default="trail", options=[
        dict(id="trail", name="Trail", m={}),
        dict(id="back", name="Back link", m=dict(back=True))]),
]

PARTS = [
    dict(id="current", name="Current page", m=dict(current_on=True), on=True),
    dict(id="home", name="Home icon", m=dict(home=True), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Links", "one per level above this page")
WIDTH_LABEL = "Container width"
INLINE = True  # the trail sizes to its content: centre it on the canvas
# hover, focus and pressed show on the second level (the first after Home)
FORCE_FIRST = ("__item", "__link", ":nth-child(2)")
ANATOMY_DEMO = dict(current_on=True, home=True, collapse=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__link": "bottom", "__sep": "top", "__more": "bottom", "__current": "top"}
ANATOMY_PICK = {"__link": 0, "__sep": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-breadcrumb.js composes the same way; tools/check.py compares the two."""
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
    """What render-breadcrumb.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(current_on=True, home=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long names", why="Record and folder names run to whole sentences; one long level pushes the rest of the trail onto a second line.",
         rule="Cut each level at about 24 characters with an ellipsis. The full name stays in the link, so screen readers read all of it, and the page title repeats it in full.",
         ms=[dict(CONTENT[0]["m"], **ON)], wide=True),
    dict(id="translation", title="30% longer when translated", why="“Q3 revenue report” becomes “Umsatzbericht für Q3”; a trail that just fits in English wraps in German.",
         rule="Let the list wrap between levels, never inside one, and collapse the middle before it reaches a third line.",
         ms=[dict(CONTENT[1]["m"], **ON)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the trail runs from right to left, so the separators must point left.",
         rule="Lay the list out with flex in the page's direction and mirror the separators and the back arrow under :dir(rtl).",
         ms=[dict(CONTENT[2]["m"], **ON)], wide=True),
    dict(id="deep-path", title="Deep paths", why="Six levels of a document tree fill the width and bury the two levels people actually go back to.",
         rule="Past four levels, keep the first and the last two, and fold the middle into a “…” button that lists the hidden levels as links.",
         ms=[dict(ON, long_path=True), dict(ON, collapse=True)], wide=True),
    dict(id="current-page", title="The current page", why="A last level that links to the page you're on reloads it, and one styled like the others doesn't say where you are.",
         rule="Show the current page as plain text with aria-current=\"page\", in ink and bold. Or leave it out and let the page title say it.",
         ms=[dict(ON), dict(home=True)]),
    dict(id="separators", title="Separators", why="Separators typed as text (“/” or “>”) are read aloud between every level: “Home slash Projects slash…”.",
         rule="Draw separators as icons inside each item, hidden with aria-hidden. Screen readers hear a list, and the list says how many levels there are.",
         ms=[dict(ON), dict(ON, sep="slash"), dict(ON, sep="dot")]),
    dict(id="home-icon", title="An icon for Home", why="A house icon with no text is a link with no name: screen readers say “link” and nothing else.",
         rule="Keep the word in the link, visually hidden, when Home is drawn as an icon.",
         ms=[dict(ON)]),
    dict(id="narrow", title="Small screens", why="Four levels and three separators need about 360px; on a phone the trail wraps to three lines above the title.",
         rule="Below about 600px, show only a back link to the parent level: an arrow and its name, read as “Back to Q3 planning”.",
         ms=[dict(ON, back=True, width="narrow")]),
    dict(id="hierarchy", title="Where, not where from", why="Breadcrumbs that replay the pages someone visited change on every visit and duplicate the back button.",
         rule="A breadcrumb shows where the page sits in the structure, the same every time. For history, rely on the browser's back button.",
         ms=[dict(ON)]),
    dict(id="top-level", title="Top-level pages", why="A trail that reads only “Home” takes a row and tells people nothing.",
         rule="Show breadcrumbs from the second level down. On top-level pages, leave them out.",
         ms=[dict(ON, levels=BASE["levels"][:2])]),
    dict(id="touch", title="Touch targets", why="Text links 20px tall sit close together, and a thumb lands on the wrong level.",
         rule="Give each link a 32px hit area (padding, not a bigger font). Size L gives 44px for touch-first screens.",
         ms=[dict(ON, size="l")], wide=True),
    dict(id="placement", title="Placement", why="A trail placed under the title or off to the side is missed; people look for it above the title.",
         rule="Put the trail at the top of the content, above the page title and aligned with it, in a <nav> landmark of its own.",
         ms=[dict(ON, size="s")]),
    dict(id="overflow-menu", title="The “…” button", why="An ellipsis that looks like text but opens a menu is invisible to keyboard and screen reader users.",
         rule="Make it a real control with a name, “Show 2 more levels”: a <summary> works without script. Add Esc to close it if you swap in a custom menu.",
         ms=[dict(ON, collapse=True)], wide=True),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove tints and pills, so the current page looks like the links around it.",
         rule="Under forced-colors: active, frame the current page in CanvasText and keep the separators in CanvasText.",
         ms=[dict(ON)]),
    dict(id="reduced-motion", title="Reduced motion", why="Colour fades on every link are small movements nobody asked for.",
         rule="Under prefers-reduced-motion, hover colours change at once.",
         ms=[dict(ON)]),
]

SPEC = dict(
    use=["Pages three or more levels deep in a hierarchy: a record inside a project inside a workspace.",
         "Products people enter from search or a shared link, landing deep in the structure.",
         "Admin and settings areas with nested sections."],
    avoid=[("Flat sites of one or two levels", "nothing; the page title is enough"),
           ("Steps in a task", "a stepper"),
           ("The pages someone visited", "the browser's back button"),
           ("The main navigation", "a side navigation or top bar")],
    anatomy=[("List", "__list", "Required", "An <ol role=\"list\"> inside <nav aria-label=\"Breadcrumb\">."),
             ("Link", "__link", "Required", "One per level above this page. Home may be an icon with its name visually hidden."),
             ("Separator", "__sep", "Required", "An icon inside each item after the first, hidden from screen readers."),
             ("More", "__more", "Optional", "A <summary> named “Show 2 more levels” that lists the folded levels."),
             ("Current page", "__current", "Optional", "Plain text with aria-current=\"page\"; not a link.")],
    keys=[("Tab", "Moves through the links in order, and to the “…” button when the middle is folded."),
          ("Enter", "Follows the focused link."),
          ("Enter or Space", "Opens or closes the folded levels; Tab then reaches them.")],
    sr=[("The trail", "“Breadcrumb, navigation. List, 4 items.”"),
        ("A level", "“Projects, link.”"),
        ("Home as an icon", "“Home, link.”"),
        ("The current page", "“Q3 revenue report, current page.”"),
        ("The folded middle", "“Show 2 more levels, collapsed, button.”"),
        ("Back link", "“Back to Q3 planning, link.”")],
    responsive=[("Wide screens", "The full trail; long names end in an ellipsis at about 24 characters."),
                ("Deep paths", "Past four levels, fold the middle into “…”."),
                ("Phones", "Below about 600px, a back link to the parent level."),
                ("Zoom 200%", "The list wraps between levels, never inside one."),
                ("High contrast", "The current page keeps a CanvasText frame.")],
    dos=[(dict(ON, long_path=True), "Don't show every level of a deep path.",
          dict(ON, collapse=True), "Do fold the middle and keep the first and last two."),
         (dict(ON, back=True), "Don't cut the trail to a back link on wide screens.",
          dict(ON), "Do show the whole trail where it fits."),
         (dict(ON, size="s", long_path=True), "Don't make small, crowded targets.",
          dict(ON, size="l", collapse=True), "Do give each level room, and fold the rest."),
         (dict(ON, levels=BASE["levels"][:2]), "Don't show a trail on a top-level page.",
          dict(ON), "Do start from the second level down.")],
)
