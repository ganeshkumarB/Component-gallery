"""Avatars, covered end to end: one anatomy, seven looks, four sizes, two shapes, presence, a count, the data states
and the edge cases real people's names hit. Rendered by render() here and, in the browser, by
src/assets/js/render-avatar.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <span class="avatar-{look} --c{0-5}[ --s|--l|--xl][ --square][ --loading|--unnamed|--off]" role="img" aria-label="Priya Nair, online" [dir]>
            <span __face aria-hidden="true">PN | svg</span>
            [<span __status __status--{presence} aria-hidden="true"></span>]
            [<span __count aria-hidden="true">3</span>]
          </span>
One image with one name: the name, the presence and the count are all in aria-label, so the parts are hidden.
When the person's name is printed right next to it, drop the role and label and hide the whole avatar.
The colour pair comes from the name (hash it to one of six); every pair holds 4.5:1 or better. No JavaScript.
"""
import html as _h
import re as _re

PERSON = '<svg aria-hidden="true" width="60%" height="60%" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>'
PRESENCE = ("online", "away", "busy", "offline")
# (soft background, ink): the ink doubles as the solid fill under white text
PAIRS = [("#dbe4ff", "#1d3a8a"), ("#d3f5e3", "#0b5a35"), ("#fde9c8", "#7a3b05"),
         ("#fde0e4", "#8a1538"), ("#e9e1ff", "#4c2a9c"), ("#ccf2f0", "#0d5452")]
PEOPLE = [dict(name="Priya Nair", initials="PN", hue=0, presence="online"), dict(name="Jonas Weber", initials="JW", hue=1, presence="away"),
          dict(name="Amara Okafor", initials="AO", hue=2, presence="busy"), dict(name="Luca Moretti", initials="LM", hue=4, presence="offline")]

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="soft", name="Soft", family="Initials", rules=[
        ".{c}__face { background: var(--_bg); color: var(--_ink); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--_ink) 10%, transparent); }"],
     note="The reference avatar: a pastel from the name's colour pair with its dark ink (7:1 or better), the same on light and dark pages."),
    dict(id="solid", name="Solid", family="Initials", rules=[
        ".{c}__face { background: var(--_ink); color: #fff; }"],
     note="The pair's ink as a solid fill under white initials: stronger, for people lists that need to scan by colour."),
    dict(id="neutral", name="Neutral", family="Neutral", rules=[
        ".{c}__face { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }"],
     note="No colour at all: the initials on the page's second surface. Calmest in dense tables and comment threads."),
    dict(id="gradient", name="Gradient", family="Initials", rules=[
        ".{c}__face { background: linear-gradient(135deg, color-mix(in srgb, var(--_ink) 78%, #fff), var(--_ink)); color: #fff; }"],
     note="A short gradient on the pair's ink; both stops stay dark enough for white text."),
    dict(id="outline", name="Outline", family="Neutral", rules=[
        ".{c}__face { background: var(--bg, #fff); color: color-mix(in srgb, var(--_ink) 62%, var(--fg, #111318)); box-shadow: inset 0 0 0 1.5px color-mix(in srgb, var(--_ink) 50%, var(--bg, #fff)); }"],
     note="A ring in the pair's colour around ink initials: light enough for avatars repeated down a long list."),
    dict(id="mono", name="Mono", family="Neutral", rules=[
        ".{c}__face { background: var(--fg, #111318); color: var(--bg, #fff); }"],
     note="The page's ink inverted: one colour for everyone, for products where colour is reserved for status."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c}__face { background: var(--_bg); color: #111318; box-shadow: inset 0 0 0 2px var(--fg, #111318), 2px 2px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }'],
     note="The pair's pastel with a 2px frame and a hard shadow, in mono."),
]
FAMILIES = ["Initials", "Neutral", "Playful"]


def look_css(L):
    c = f"avatar-{L['id']}"
    lines = [
        f".{c} {{ --_s: 40px; position: relative; display: inline-grid; flex: none; width: var(--_s); height: var(--_s); vertical-align: middle; }}",
    ]
    for i, (bg, ink) in enumerate(PAIRS):
        lines.append(f".{c}--c{i} {{ --_bg: {bg}; --_ink: {ink}; }}")
    lines += [
        f".{c}__face {{ display: grid; place-items: center; overflow: hidden; border-radius: 50%; font-size: calc(var(--_s) * .38); font-weight: 600; line-height: 1; letter-spacing: -.01em; white-space: nowrap; user-select: none; }}",
        f".{c}--square .{c}__face {{ border-radius: 25%; }}",
        f".{c}__status {{ position: absolute; inset-inline-end: 0; bottom: 0; box-sizing: border-box; width: max(8px, calc(var(--_s) * .28)); height: max(8px, calc(var(--_s) * .28)); border-radius: 50%; box-shadow: 0 0 0 2px var(--bg, #fff); }}",
        f".{c}--square .{c}__status {{ inset-inline-end: -2px; bottom: -2px; }}",
        f".{c}__status--online {{ background: color-mix(in srgb, #12b76a 90%, var(--fg, #111318)); }}",  # FG-11: 3:1 on the light page too
        f".{c}__status--away {{ background: radial-gradient(circle at 28% 28%, var(--bg, #fff) 0 34%, color-mix(in srgb, #f79009 85%, var(--fg, #111318)) 35%); }}",
        f".{c}__status--busy {{ background: #d92d20; }}",
        f'.{c}__status--busy::after {{ content: ""; position: absolute; inset: 42% 22%; border-radius: 1px; background: #fff; }}',
        f".{c}__status--offline {{ background: var(--bg, #fff); box-shadow: 0 0 0 2px var(--bg, #fff), inset 0 0 0 2px color-mix(in srgb, #98a2b3 85%, var(--fg, #111318)); }}",
        f".{c}__count {{ position: absolute; top: -4px; inset-inline-end: -6px; box-sizing: border-box; min-width: 18px; height: 18px; padding: 0 6px; border-radius: 999px; background: #b42318; color: #fff; font-size: 11px; font-weight: 650; line-height: 18px; text-align: center; font-variant-numeric: tabular-nums; box-shadow: 0 0 0 2px var(--bg, #fff); }}",
        f".{c}--unnamed .{c}__face {{ background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }}",
        f".{c}--off .{c}__face {{ background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); box-shadow: inset 0 0 0 1.5px var(--line, #e5e7eb); font-weight: 500; text-decoration: line-through; text-decoration-thickness: 1.5px; }}",
        f".{c}--loading .{c}__face {{ background: var(--bg-2, #f4f5f7) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 7%, transparent), transparent) 0 0 / 50% 100% no-repeat; box-shadow: none; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}--s {{ --_s: 28px; }}",
        f".{c}--s .{c}__count {{ top: -6px; }}",
        f".{c}--l {{ --_s: 56px; }}",
        f".{c}--xl {{ --_s: 80px; }}",
        f".{c}--xl .{c}__face {{ font-size: 28px; letter-spacing: -.02em; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}--loading .{c}__face {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__face {{ border: 1px solid CanvasText; }} .{c}__status, .{c}__count {{ forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(name="Priya Nair", initials="PN", hue=0, presence="online",
            presence_words=dict(online="online", away="away", busy="busy", offline="offline"),
            count="3", count_label="3 unread", unnamed_label="Invited user", off_label="deactivated", loading_label="Loading")


def render(look, m, uid="person"):
    """HTML for one avatar in one state. m is BASE updated with the size, shape, presence, state, content and parts."""
    m = {**BASE, **m}
    c = f"avatar-{look['id']}"
    busy, unnamed, off = bool(m.get("loading")), bool(m.get("unnamed")), bool(m.get("off"))
    mods = f" {c}--c{m['hue']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("square"):
        mods += f" {c}--square"
    if busy:
        mods += f" {c}--loading"
    elif unnamed:
        mods += f" {c}--unnamed"
    elif off:
        mods += f" {c}--off"
    if busy:
        label = m["loading_label"]
    else:
        label = m["unnamed_label"] if unnamed else m["name"]
        if off:
            label += ", " + m["off_label"]
        elif m.get("status_on"):
            label += ", " + m["presence_words"][m["presence"]]
        if m.get("count_on") and not off:
            label += ", " + m["count_label"]
    attrs = [f'class="{c}{mods}"', 'role="img"', f'aria-label="{_h.escape(label)}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    face = "" if busy else (PERSON if unnamed else _h.escape(m["initials"]))
    out = f'<span class="{c}__face" aria-hidden="true">{face}</span>'
    if m.get("status_on") and not busy and not off:
        out += f'<span class="{c}__status {c}__status--{m["presence"]}" aria-hidden="true"></span>'
    if m.get("count_on") and not busy and not off:
        out += f'<span class="{c}__count" aria-hidden="true">{_h.escape(m["count"])}</span>'
    return f'<span {" ".join(attrs)}>{out}</span>'


def named(html):
    """Every avatar is one image with a name."""
    tops = _re.findall(r'<span class="avatar-[a-z]+ avatar-[a-z]+--c\d[^"]*"[^>]*>', html)
    return bool(tops) and all('role="img"' in t and _re.search(r'aria-label="[^"]+"', t) for t in tops)


REQUIRED_CSS = ("--c0", "--c5", "__face", "__status--online", "__status--away", "__status--busy", "__status--offline", "__count",
                "--square", "--unnamed", "--off", "--loading", "--s ", "--l ", "--xl ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="unnamed", name="No name", m=dict(unnamed=True)),
    dict(id="off", name="Deactivated", m=dict(off=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "unnamed", "off", "loading")

CONTENT = [
    dict(id="long", name="Long name", m=dict(name="Maria Fernanda de los Ángeles García-Villanueva", initials="MG", hue=3)),
    dict(id="translated", name="Translated", m=dict(name="Jürgen Weiß", initials="JW", hue=1,
         presence_words=dict(online="online", away="abwesend", busy="beschäftigt", offline="offline"),
         count_label="3 ungelesen", unnamed_label="Eingeladene Person", off_label="deaktiviert", loading_label="Wird geladen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", name="ليلى حداد", initials="ل", hue=5,
         presence_words=dict(online="متصلة", away="بعيدة", busy="مشغولة", offline="غير متصلة"),
         count_label="3 غير مقروءة", unnamed_label="مستخدم مدعو", off_label="معطّل", loading_label="جارٍ التحميل")),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="28", m=dict(size="s")),
        dict(id="m", name="40", m={}),
        dict(id="l", name="56", m=dict(size="l")),
        dict(id="xl", name="80", m=dict(size="xl"))]),
    dict(id="shape", name="Shape", default="circle", options=[
        dict(id="circle", name="Person", m={}),
        dict(id="square", name="Team", m=dict(square=True))]),
    dict(id="presence", name="Presence", default="online", options=[
        dict(id="online", name="Online", m={}),
        dict(id="away", name="Away", m=dict(presence="away")),
        dict(id="busy", name="Busy", m=dict(presence="busy")),
        dict(id="offline", name="Offline", m=dict(presence="offline"))]),
]

PARTS = [
    dict(id="status", name="Presence", m=dict(status_on=True), on=True),
    dict(id="count", name="Count", m=dict(count_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Name", "in aria-label")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(status_on=True, count_on=True, size="xl")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__face": "left", "__status": "right", "__count": "top"}
ANATOMY_PICK = {}
INLINE = True  # an avatar sizes to itself: centre it on the canvas


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-avatar.js composes the same way; tools/check.py compares the two."""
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
    """What render-avatar.js needs to render exactly as render() does."""
    return dict(base=BASE, person=PERSON,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def people_row(L, m=None):
    """Four people side by side, each with their presence: what the look cards show."""
    return "\n".join(render(L, dict(m or {}, status_on=True, **p)) for p in PEOPLE)


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-name", title="Long names", why="Names run to five words and two surnames; initials from every word overflow the circle.",
         rule="Use two initials at most: the first letter of the first and last names. The full name goes in aria-label.",
         ms=[dict(CONTENT[0]["m"], status_on=True), dict(CONTENT[0]["m"], size="s")]),
    dict(id="scripts", title="Names in other scripts", why="Two initials make no sense in Arabic, Chinese or Korean names, and break joined scripts apart.",
         rule="For scripts without capital letters show one character, or the first character of the given name; never split a joined word.",
         ms=[dict(CONTENT[2]["m"], status_on=True), dict(name="王小明", initials="明", hue=2), dict(name="김민준", initials="민준", hue=4)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the presence dot and the count move to the other corner.",
         rule="Place them with inset-inline-end so they mirror with the page.",
         ms=[dict(CONTENT[2]["m"], status_on=True, count_on=True, size="l")]),
    dict(id="translation", title="Translated labels", why="“Online”, “Away” and “3 unread” are read aloud, so they need translating like any other text.",
         rule="Build aria-label from translated words, not from the colour of the dot.",
         ms=[dict(CONTENT[1]["m"], status_on=True, presence="busy")]),
    dict(id="presence", title="Presence without colour", why="Green, amber and red dots look the same to about 1 in 12 men, and vanish in forced colours.",
         rule="Give each presence its own shape: solid for online, a crescent for away, a bar for busy, a hollow ring for offline. Say it in aria-label.",
         ms=[dict(status_on=True, presence=p, size="l", **{k: v for k, v in PEOPLE[i].items() if k != "presence"}) for i, p in enumerate(PRESENCE)]),
    dict(id="colour", title="One colour per person", why="Random colours change on every reload, and some pairs (yellow on white) fall below 4.5:1.",
         rule="Hash the name (or the user id) to one of a few fixed pairs, each checked for contrast. The same person always gets the same colour.",
         ms=[dict(p) for p in PEOPLE]),
    dict(id="beside-name", title="Next to the name", why="An avatar labelled “Priya Nair” next to the text “Priya Nair” is read twice.",
         rule="When the name is printed beside it, drop role and aria-label and add aria-hidden=\"true\" to the avatar.",
         ms=[dict(size="s")]),
    dict(id="no-name", title="No name yet", why="Invited people and deleted accounts have no initials, and a blank circle looks like a bug.",
         rule="Show a person outline in a neutral circle and name it for what it is: “Invited user”.",
         ms=[dict(unnamed=True), dict(unnamed=True, size="l")]),
    dict(id="photo", title="Photos that fail", why="A broken image shows an empty box with the browser's icon, or nothing.",
         rule="Put the photo over the initials, with alt=\"\" because the label is on the avatar: when the photo fails, the initials show through.",
         ms=[dict(size="l")]),
    dict(id="teams", title="People and teams", why="Round avatars for teams, bots and workspaces make them look like people.",
         rule="Circles for people, rounded squares for teams and workspaces.",
         ms=[dict(square=True, name="Billing team", initials="B", hue=4, size="l"), dict(size="l")]),
    dict(id="sizes", title="Sizes", why="Initials sized for 40px vanish at 24px and look clumsy at 80px.",
         rule="Set the initials at about 38% of the diameter, and drop the presence dot below 28px.",
         ms=[dict(size=s, status_on=True) for s in ("s", "m", "l", "xl")]),
    dict(id="count", title="Counts on avatars", why="A count and a presence dot in the same corner collide, and nobody knows what the number means.",
         rule="Count in the top corner, presence in the bottom; say both in aria-label: “Priya Nair, online, 3 unread”.",
         ms=[dict(status_on=True, count_on=True, size="l")]),
    dict(id="deactivated", title="Deactivated people", why="A deactivated person who still looks active gets assigned work that never gets done.",
         rule="Strike the initials, drop presence and counts, and say “deactivated” in aria-label.",
         ms=[dict(off=True), dict(off=True, size="l")]),
    dict(id="loading", title="Loading", why="Avatars that pop in after the names shift the whole list.",
         rule="Hold the space with a skeleton circle the size of the avatar.",
         ms=[dict(loading=True), dict(loading=True, size="l")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the fills, so initials float with no circle.",
         rule="Under forced-colors: active give the face a CanvasText border, and keep the presence and count colours.",
         ms=[dict(status_on=True)]),
]

SPEC = dict(
    use=["Showing who: the owner of a record, the author of a comment, the people on a project.",
         "Presence in tools people use together: online, away, busy.",
         "Teams, workspaces and bots, as rounded squares."],
    avoid=[("A list of more than five people", "a stack with +N (see the patterns)"),
           ("Choosing a person", "a combobox with avatars in its options"),
           ("Something to click", "a button with the avatar inside it (see the patterns)"),
           ("Decoration", "nothing: avatars mean a person")],
    anatomy=[("Face", "__face", "Required", "Initials, a photo or a person outline; hidden, because the avatar's label names it."),
             ("Presence", "__status", "Optional", "A shape per presence in the bottom corner."),
             ("Count", "__count", "Optional", "Unread or pending items, in the top corner.")],
    keys=[("Tab", "Skips avatars: they are images. Wrap one in a button or link to make it interactive.")],
    sr=[("An avatar", "“Priya Nair, online, image”."),
        ("With a count", "“Priya Nair, online, 3 unread, image”."),
        ("No name", "“Invited user, image”."),
        ("Beside the name", "Nothing: it's hidden, and the name is read once.")],
    responsive=[("Sizes", "28, 40, 56 and 80px; 28 in dense tables and comments."),
                ("Zoom 200%", "Sizes are in px with letters at 38%, so they scale with the page."),
                ("RTL", "Presence and count mirror to the other corner."),
                ("High contrast", "A CanvasText border keeps the circle.")],
    dos=[(dict(initials="MFG", name="Maria Fernanda García"), "Don't use three initials.",
          dict(initials="MG", name="Maria Fernanda García"), "Do use the first and last."),
         (dict(status_on=True, presence="busy", presence_words=dict(BASE["presence_words"], busy="")), "Don't leave presence to the dot's colour.",
          dict(status_on=True, presence="busy"), "Do say it in the label and give it a shape."),
         (dict(unnamed=True, unnamed_label="User"), "Don't call an empty avatar “User”.",
          dict(unnamed=True), "Do say who it stands for: “Invited user”."),
         (dict(square=True), "Don't draw people as squares.",
          dict(), "Do keep circles for people and squares for teams.")],
)
