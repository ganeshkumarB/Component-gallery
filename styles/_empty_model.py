"""Empty states, covered end to end: one anatomy, seven looks, five situations (first use, all done, no results,
failed to load, no access), two alignments, three sizes, the action's states, and the edge cases real screens
hit. Rendered by render() here and, in the browser, by src/assets/js/render-empty.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="empty-{look} --{situation}[ --start][ --s|--l]" [role="status"] [dir]>
            [<span __icon aria-hidden="true">svg</span>]
            <h3 __title>No projects yet</h3>
            <p __help>What will be here, or what to do now.</p>
            [<div __actions>[<button __action>Create project</button>][<a __link>See an example</a>]</div>]
          </div>
Say what the space is for and give one way forward; no button when there is nothing to do. No results is a
status, so it is announced. Match the heading level to the page. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"first": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 10v6M9 13h6"/>',
         "done": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/>',
         "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4.2-4.2"/>',
         "error": '<path d="M7 18a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.5 1.5A3.75 3.75 0 0 1 17.5 18z"/><path d="M12 10.5v3M12 16h.01"/>',
         "access": '<rect x="5" y="10.5" width="14" height="9.5" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>'}
SITUATIONS = ("first", "done", "search", "error", "access")
TONES = {"done": "#067647", "error": "#b42318", "access": "#b54708"}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="plain", name="Plain", family="Open", rules=[
        ".{c}__icon { box-shadow: 0 0 0 6px var(--_panel), 0 0 0 7px var(--line, #e5e7eb); }"],
     note="The reference empty state: no box, an icon with a hairline halo, a heading, one line and one action. It sits where the content will be."),
    dict(id="card", name="Card", family="Contained", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_panel); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }"],
     note="Framed like the cards it stands in for: for dashboards and grids where the empty cell keeps the layout."),
    dict(id="dashed", name="Dashed", family="Contained", rules=[
        ".{c} { border: 1.5px dashed var(--line, #e5e7eb); border-radius: 16px; }",
        ".{c}__icon { background: var(--_panel); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }"],
     note="A dashed outline says “something goes here”: for upload areas and slots people fill themselves."),
    dict(id="tinted", name="Tinted", family="Contained", rules=[
        ".{c} { --_tone: var(--_ac); border-radius: 16px; background: color-mix(in srgb, var(--_ac) 6%, var(--bg, #fff)); }",
        ".{c}__icon { background: color-mix(in srgb, var(--_tone) 14%, var(--bg, #fff)); }",
        ".{c}__help { color: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--fg, #111318)); }"],
     note="A light tint of the accent: for first-run screens that should feel like an invitation."),
    dict(id="editorial", name="Editorial", family="Open", rules=[
        '.{c}__title { font-family: Georgia, "Times New Roman", serif; font-size: calc(21px * var(--_fk)); font-weight: 400; }',
        ".{c}__icon { border-radius: 0; background: none; box-shadow: inset 0 0 0 1px var(--fg, #111318); }",
        ".{c}__action { border-radius: 0; background: var(--fg, #111318); color: var(--bg, #fff); }",
        ".{c}__action:hover { background: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #fff)); }"],
     note="A serif heading, a square ink icon and an ink button: for documentation and reading tools."),
    dict(id="dark", name="Dark panel", family="Bold", rules=[
        ".{c} { --_panel: #14161c; --_ink: #f4f5f7; border-radius: 16px; background: #14161c; color: #f4f5f7; }",
        ".{c}__icon { background: #22252d; }",
        ".{c}__help { color: #a3a9b6; }",
        ".{c}__action { background: #fff; color: #111318; }",
        ".{c}__action:hover { background: #e5e7eb; }",
        ".{c}__link { color: #a9c1ff; }"],
     note="A fixed dark panel with a white button: for empty states inside dark tools and media views."),
    dict(id="brutalist", name="Brutalist", family="Bold", rules=[
        ".{c} { --_panel: var(--bg, #ffffff); --_ink: #111; background: var(--bg, #ffffff); box-shadow: inset 0 0 0 2px var(--fg, #111318), 4px 4px 0 var(--fg, #111318); color: var(--fg, #111318); }",
        '.{c}__title { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__icon { border-radius: 0; background: #ffe14d; box-shadow: inset 0 0 0 2px var(--fg, #111318); color: #111; }",
        ".{c}__help { color: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); }",
        ".{c}__action { border-radius: 0; background: var(--fg, #111318); color: var(--bg, #ffffff); box-shadow: 3px 3px 0 #ffe14d; }",
        ".{c}__action:hover { background: color-mix(in srgb, var(--fg, #111318) 70%, #827e72); }",
        ".{c}__link { color: var(--fg, #111318); }"],
     note="A 2px frame and a hard shadow, a yellow icon square and a black button, in mono; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Open", "Contained", "Bold"]


def look_css(L):
    c = f"empty-{L['id']}"
    lines = [
        f".{c} {{ --_ac: #2f62e8; --_panel: var(--bg, #fff); --_ink: var(--fg, #111318); --_tone: var(--muted, #666e7b); --_k: var(--density, 1); --_fk: 1; display: flex; flex-direction: column; align-items: center; box-sizing: border-box; width: 100%; max-width: 480px; padding: calc(40px * var(--_k)) calc(32px * var(--_k)); color: var(--fg, #111318); font-size: 13px; text-align: center; }}",
        f".{c}--start {{ align-items: flex-start; max-width: none; text-align: start; }}",
    ]
    for k, col in TONES.items():
        lines.append(f".{c}--{k} {{ --_tone: {col}; }}")
    lines += [
        f".{c}__icon {{ display: grid; flex: none; place-items: center; width: calc(48px * var(--_k)); height: calc(48px * var(--_k)); margin-bottom: calc(16px * var(--_k)); border-radius: 50%; background: color-mix(in srgb, var(--_tone) 12%, var(--_panel)); color: color-mix(in srgb, var(--_tone) 75%, var(--_ink)); }}",
        f".{c}__icon svg {{ width: 48%; height: 48%; }}",
        f".{c}__title {{ max-width: 36ch; margin: 0; font-size: calc(16px * var(--_fk)); font-weight: 600; line-height: 1.3; letter-spacing: -.01em; text-wrap: balance; overflow-wrap: break-word; }}",
        f".{c}__help {{ max-width: 46ch; margin: 8px 0 0; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); line-height: 1.5; text-wrap: pretty; }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px 16px; margin-top: calc(20px * var(--_k)); }}",
        f".{c}--start .{c}__actions {{ justify-content: flex-start; }}",
        f".{c}__action {{ display: inline-flex; align-items: center; gap: 6px; height: 36px; padding: 0 14px; border: 0; border-radius: 8px; background: var(--_ac); color: #fff; font: inherit; font-weight: 600; font-size: 13px; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__action:hover {{ background: color-mix(in srgb, var(--_ac) 84%, #000); }}",
        f".{c}__action:active {{ transform: translateY(1px); }}",
        f".{c}__action:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f'.{c}__action[aria-disabled="true"] {{ cursor: progress; opacity: .75; transform: none; }}',
        f".{c}__spin {{ width: 12px; height: 12px; box-sizing: border-box; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}__link {{ color: color-mix(in srgb, var(--_ac) 72%, var(--_ink)); font-weight: 500; text-underline-offset: 3px; }}",
        f".{c}__link:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 2px; }}",
        f".{c}--s {{ --_k: calc(.7 * var(--density, 1)); --_fk: .92; }}",
        f".{c}--l {{ --_k: calc(1.35 * var(--density, 1)); --_fk: 1.2; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-right-color: currentColor; opacity: .6; }} }}",
        f"@media (forced-colors: active) {{ .{c}__icon {{ border: 1px solid CanvasText; }} .{c}__action {{ border: 1px solid ButtonText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _k(title, help, action="", working="", link=""):
    return dict(title=title, help=help, action=action, working=working, link=link)


BASE = dict(kinds=dict(
    first=_k("No projects yet", "Projects keep the files, tasks and people for one piece of work together.", "Create project", "Creating…", "See an example"),
    done=_k("You're all caught up", "New requests from your team will show up here."),
    search=_k("No results for “quarterly roadmap”", "Check the spelling, or try a shorter term like “roadmap”.", "Clear search", "Clearing…", "Search all workspaces"),
    error=_k("Couldn't load projects", "Something went wrong on our side. Your work is safe.", "Try again", "Retrying…", "Check status"),
    access=_k("You don't have access to Billing", "Ask a workspace owner, such as Priya Nair, to give you access.", "Request access", "Sending request…", "Go back")))


def render(look, m, uid="empty"):
    """HTML for one empty state. m is BASE updated with the situation, alignment, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"empty-{look['id']}"
    kind = m.get("kind") or "first"
    k = m["kinds"][kind]
    mods = f" {c}--{kind}"
    if m.get("align") == "start":
        mods += f" {c}--start"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if kind == "search":
        attrs.append('role="status"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = []
    if m.get("icon_on"):
        out.append(f'  <span class="{c}__icon" aria-hidden="true">{SVG.format(p=ICONS[kind])}</span>')
    out.append(f'  <h3 class="{c}__title">{_h.escape(k["title"])}</h3>')
    out.append(f'  <p class="{c}__help">{_h.escape(k["help"])}</p>')
    acts = ""
    if m.get("action_on") and k["action"]:
        if m.get("working"):
            acts += f'<button class="{c}__action" type="button" aria-disabled="true"><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(k["working"])}</button>'
        else:
            acts += f'<button class="{c}__action" type="button">{_h.escape(k["action"])}</button>'
    if m.get("link_on") and k["link"]:
        acts += f'<a class="{c}__link" href="/help">{_h.escape(k["link"])}</a>'
    if acts:
        out.append(f'  <div class="{c}__actions">{acts}</div>')
    return f'<div {" ".join(attrs)}>\n' + "\n".join(out) + "\n</div>"


def named(html):
    """Every empty state has a heading with words."""
    return _re.search(r'__title">[^<]+</h3>', html) is not None


REQUIRED_CSS = ("--done", "--error", "--access", "--start", "__icon", "__title", "__help", "__actions", "__action:hover", "__action:focus-visible",
                'aria-disabled="true"', "__link", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", force="hover", m={}),
    dict(id="focus", name="Focus", force="focus", m={}),
    dict(id="pressed", name="Pressed", force="active", m={}),
    dict(id="working", name="Working", m=dict(working=True)),
]
PARITY_STATES = ("default", "working")
FORCE_FIRST = ("__action", "__action", "")


def _kinds(**over):
    return {**BASE["kinds"], **{k: {**BASE["kinds"][k], **v} for k, v in over.items()}}


CONTENT = [
    dict(id="long", name="Long text", m=dict(kinds=_kinds(
        first=dict(title="No projects in the Northwind Traders customer success workspace yet", help="Projects keep the files, tasks, decisions and people for one piece of work together, so everyone on the team sees the same plan and nobody has to ask where things are."),
        done=dict(title="You're all caught up on approvals, mentions and review requests", help="New requests from your team, your manager and anyone who shares a document with you will show up here."),
        search=dict(title="No results for “quarterly roadmap planning for the enterprise customer advisory board”", help="Check the spelling, remove a filter, or try a shorter term like “roadmap”. Archived projects aren't searched."),
        error=dict(title="Couldn't load the projects in this workspace", help="Something went wrong on our side while loading the list. Your work is safe and nothing was lost. We've been told about it."),
        access=dict(title="You don't have access to Billing and subscription settings", help="Billing is limited to workspace owners. Ask an owner, such as Priya Nair or Jonas Weber, to give you access.")))),
    dict(id="translated", name="Translated (+30%)", m=dict(kinds=dict(
        first=_k("Noch keine Projekte", "Projekte halten Dateien, Aufgaben und Personen für ein Vorhaben zusammen.", "Projekt erstellen", "Wird erstellt…", "Beispiel ansehen"),
        done=_k("Sie sind auf dem neuesten Stand", "Neue Anfragen Ihres Teams werden hier angezeigt."),
        search=_k("Keine Ergebnisse für „Quartalsplanung“", "Prüfen Sie die Schreibweise oder versuchen Sie einen kürzeren Begriff wie „Planung“.", "Suche zurücksetzen", "Wird zurückgesetzt…", "In allen Arbeitsbereichen suchen"),
        error=_k("Projekte konnten nicht geladen werden", "Bei uns ist etwas schiefgelaufen. Ihre Arbeit ist sicher.", "Erneut versuchen", "Wird erneut versucht…", "Status prüfen"),
        access=_k("Sie haben keinen Zugriff auf die Abrechnung", "Bitten Sie eine Person mit Inhaberrechten, z. B. Priya Nair, Ihnen Zugriff zu geben.", "Zugriff anfordern", "Anfrage wird gesendet…", "Zurück")))),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", kinds=dict(
        first=_k("لا توجد مشاريع بعد", "تجمع المشاريع الملفات والمهام والأشخاص لعمل واحد في مكان واحد.", "إنشاء مشروع", "جارٍ الإنشاء…", "عرض مثال"),
        done=_k("لقد اطّلعت على كل شيء", "ستظهر هنا الطلبات الجديدة من فريقك."),
        search=_k("لا نتائج لـ «خطة الربع»", "تحقّق من الإملاء، أو جرّب كلمة أقصر مثل «خطة».", "مسح البحث", "جارٍ المسح…", "البحث في كل مساحات العمل"),
        error=_k("تعذّر تحميل المشاريع", "حدث خطأ من جهتنا. عملك محفوظ.", "إعادة المحاولة", "جارٍ إعادة المحاولة…", "التحقق من الحالة"),
        access=_k("ليست لديك صلاحية الوصول إلى الفوترة", "اطلب من أحد مالكي مساحة العمل، مثل ليلى حداد، منحك الوصول.", "طلب الوصول", "جارٍ إرسال الطلب…", "رجوع")))),
]

CONTROLS = [
    dict(id="kind", name="Situation", default="first", options=[
        dict(id="first", name="First use", m={}),
        dict(id="done", name="All done", m=dict(kind="done")),
        dict(id="search", name="No results", m=dict(kind="search")),
        dict(id="error", name="Failed", m=dict(kind="error")),
        dict(id="access", name="No access", m=dict(kind="access"))]),
    dict(id="align", name="Align", default="center", options=[
        dict(id="center", name="Centre", m={}),
        dict(id="start", name="Start", m=dict(align="start"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="Panel", m=dict(size="s")),
        dict(id="m", name="Section", m={}),
        dict(id="l", name="Page", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icon", name="Icon", m=dict(icon_on=True), on=True),
    dict(id="action", name="Action", m=dict(action_on=True), on=True),
    dict(id="link", name="Second action", m=dict(link_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Heading and help", "say what goes here")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(icon_on=True, action_on=True, link_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__icon": "left", "__title": "right", "__help": "left", "__action": "left", "__link": "right"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-empty.js composes the same way; tools/check.py compares the two."""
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
    """What render-empty.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(icon_on=True, action_on=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long headings", why="Workspace names and search terms make headings run to three lines and help text to a paragraph.",
         rule="Cap the heading at about 36 characters a line with balanced wrapping, and the help at about 46.",
         ms=[dict(CONTENT[0]["m"], **ON)]),
    dict(id="translation", title="30% longer when translated", why="German buttons and headings run 30–40% longer; a button sized for English cuts the label.",
         rule="Let the actions wrap onto two lines, and never fix the button's width.",
         ms=[dict(CONTENT[1]["m"], kind="search", link_on=True, **ON)]),
    dict(id="rtl", title="Right-to-left", why="Start-aligned empty states sit on the right in Arabic and Hebrew.",
         rule="Align with flex-start and text-align: start so it mirrors with the page.",
         ms=[dict(CONTENT[2]["m"], align="start", link_on=True, **ON)]),
    dict(id="one-action", title="One way forward", why="Three buttons in an empty state make people choose before they understand the screen.",
         rule="One button for the first step. A second, quieter action only as a link.",
         ms=[dict(link_on=True, **ON)]),
    dict(id="nothing-to-do", title="Nothing to do", why="A “Create” button on an inbox that's simply empty invents work.",
         rule="When the empty state is good news, say so and leave the button out.",
         ms=[dict(kind="done", **ON)]),
    dict(id="search", title="No results", why="“No results” with no query shown leaves people unsure what was searched, and screen readers hear nothing.",
         rule="Echo the query, suggest a fix, and make it a status so it's announced.",
         ms=[dict(kind="search", **ON)]),
    dict(id="filters", title="Hidden by filters", why="A list emptied by filters looks the same as one with no data.",
         rule="Say the filters hide everything and offer to clear them (see the patterns).",
         ms=[dict(kind="search", size="s", **ON)]),
    dict(id="error", title="Failed to load", why="An empty list after a failed request makes people think their data is gone.",
         rule="Say it failed, that their work is safe, and offer to try again.",
         ms=[dict(kind="error", link_on=True, **ON)]),
    dict(id="access", title="No access", why="“Contact your administrator” sends people looking for someone they can't name.",
         rule="Name who can give access and offer the request in one click.",
         ms=[dict(kind="access", **ON)]),
    dict(id="not-while-loading", title="Not while loading", why="Showing “No projects yet” for half a second before the projects arrive scares people.",
         rule="Show a loader or skeleton until the request finishes; only then decide it's empty.",
         ms=[dict(**ON)]),
    dict(id="first-vs-later", title="First use or just empty", why="Teaching what projects are on the hundredth visit wastes space.",
         rule="Explain on first use; once people know, a short line is enough.",
         ms=[dict(**ON), dict(kind="done", icon_on=True, size="s")]),
    dict(id="heading-level", title="Heading level", why="An h3 straight after the page's h1 breaks the outline screen reader users navigate by.",
         rule="Use the heading level that fits where the empty state sits.",
         ms=[dict(size="s", **ON)]),
    dict(id="size", title="Fit the space", why="A page-sized empty state in a sidebar panel pushes everything else away.",
         rule="Panel size in panels and table bodies, Section by default, Page only for whole screens.",
         ms=[dict(size="s", align="start", **ON), dict(size="l", **ON)]),
    dict(id="working", title="After the click", why="A button that does nothing visible for two seconds gets clicked again.",
         rule="Show the action working in place, keep it focusable with aria-disabled, then replace the empty state with the result.",
         ms=[dict(kind="error", working=True, **ON)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the icon's circle and the button's fill.",
         rule="Under forced-colors: active give the icon and the button a border.",
         ms=[dict(**ON)]),
]

SPEC = dict(
    use=["Lists, tables and dashboards before there is data.",
         "Searches and filters with no results.",
         "Places people can't see, or that failed to load."],
    avoid=[("While the data is still loading", "a loader or skeleton"),
           ("A whole page that's broken", "an error page"),
           ("Marketing for other features", "nothing: help with this screen"),
           ("A message about something that just happened", "an alert or toast")],
    anatomy=[("Icon", "__icon", "Optional", "Says the situation at a glance; decorative, hidden from screen readers."),
             ("Heading", "__title", "Required", "What's empty, in plain words; echo the search term."),
             ("Help", "__help", "Required", "What will be here, or what to do now."),
             ("Action", "__action", "Optional", "One real first step; none when there's nothing to do."),
             ("Second action", "__link", "Optional", "A quieter link for another route.")],
    keys=[("Tab", "Moves to the action, then the link."),
          ("Enter / Space", "Runs the action.")],
    sr=[("First use", "“No projects yet, heading level 3”, then the help and the button."),
        ("No results", "Announced when it appears: “No results for quarterly roadmap”."),
        ("Working", "“Creating…, button, dimmed”."),
        ("The icon", "Nothing: it's hidden.")],
    responsive=[("Width", "Fills its container up to 480px when centred; start-aligned ones take the full width."),
                ("Narrow", "Headings wrap evenly and the actions wrap onto their own lines."),
                ("Sizes", "Panel, Section and Page scale the icon, the spacing and the type together."),
                ("High contrast", "The icon and button keep a border.")],
    dos=[(dict(ON, kinds=_kinds(first=dict(title="No data", help="There is nothing here."))), "Don't just say there's no data.",
          dict(ON), "Do say what will be here."),
         (dict(ON, kind="error", kinds=_kinds(error=dict(help="Error 500: internal server error."))), "Don't show the error code.",
          dict(ON, kind="error"), "Do say their work is safe and how to retry."),
         (dict(ON, kind="search", kinds=_kinds(search=dict(title="No results"))), "Don't hide what was searched.",
          dict(ON, kind="search"), "Do echo the query."),
         (dict(ON, kind="access", kinds=_kinds(access=dict(help="Contact your administrator."))), "Don't send people to a nameless admin.",
          dict(ON, kind="access"), "Do name who can help.")],
)
