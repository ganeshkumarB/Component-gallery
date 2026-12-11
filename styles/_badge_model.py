"""Badges, covered end to end: one anatomy, seven looks, five tones, three markers, three sizes, two shapes, the
data states and the edge cases real screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-badge.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <span class="badge-{look} --{tone}[ --s|--l][ --rounded][ --empty|--loading]" [dir]>
            [<span __sr>Status: </span>][<span __dot> | <svg __icon>]<span __label>Paid</span>[<span __count>12</span>]
          </span>
A static label: not a button and not focusable. The tone is said by the word (and a marker), never by colour
alone. Badges that do something (remove, filter) are chips: see the patterns. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"neutral": '<circle cx="12" cy="12" r="8"/>',
         "info": '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l2.5 2"/>',
         "success": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
         "warning": '<path d="M12 7v6M12 17h.01"/>',
         "danger": '<path d="M7 7l10 10M17 7 7 17"/>'}
TONES = ("neutral", "info", "success", "warning", "danger")
# tone: (colour, pastel for the brutalist look); every colour holds 4.5:1 with white text
TONE_VARS = {"neutral": ("#667085", "#eaecf0"), "info": ("#2f62e8", "#dbeafe"), "success": ("#067647", "#dcfce7"),
             "warning": ("#b54708", "#fef0c7"), "danger": ("#b42318", "#fee4e2")}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
INK = "color-mix(in srgb, var(--_t) 58%, var(--fg, #111318))"
LOOKS = [
    dict(id="soft", name="Soft", family="Tinted", rules=[
        ".{c} { background: color-mix(in srgb, var(--_t) 13%, var(--bg, #fff)); color: " + INK + "; }"],
     note="The reference badge: a light tint of the tone and text mixed from the tone and the page's ink, so it reads on light and dark."),
    dict(id="solid", name="Solid", family="Bold", rules=[
        ".{c} { background: var(--_t); color: #fff; }",
        ".{c}__dot { background: currentColor; }"],
     note="The tone as a solid fill with white text (all above 4.5:1): for the one status people must not miss."),
    dict(id="outline", name="Outline", family="Outline", rules=[
        ".{c} { box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--_t) 45%, var(--bg, #fff)); color: " + INK + "; }"],
     note="A hairline in the tone and no fill: quieter than Soft on surfaces that are already tinted."),
    dict(id="dot", name="Dot", family="Neutral", rules=[
        ".{c} { background: var(--bg, #fff); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); }"],
     note="A neutral pill where only the marker carries the tone: the calmest option for long tables of statuses."),
    dict(id="tag", name="Tag", family="Neutral", rules=[
        ".{c} { --_r: 4px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: calc(11px * var(--_fk)); font-weight: 600; letter-spacing: .05em; text-transform: uppercase; }",
        ".{c}__dot { border-radius: 2px; }"],
     note="Square, uppercase and small: metadata labels such as plan names, environments and roles."),
    dict(id="plain", name="Plain", family="Neutral", rules=[
        ".{c} { padding-inline: 0; color: var(--fg, #111318); font-weight: 500; }"],
     note="No box at all: a marker and the word. For status columns where a column of pills would be noise."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_r: 0px; background: var(--_p); box-shadow: inset 0 0 0 1.5px #111, 2px 2px 0 #111; color: #111; font-family: ui-monospace, "SF Mono", Menlo, monospace; font-weight: 600; }',
        ".{c}__dot { border-radius: 0; background: #111; }"],
     note="A pastel per tone with a frame and a hard shadow; the colours are fixed, so it reads the same on any page."),
]
FAMILIES = ["Tinted", "Bold", "Outline", "Neutral", "Playful"]


def look_css(L):
    c = f"badge-{L['id']}"
    lines = [
        f".{c} {{ --_k: 1; --_fk: 1; --_r: 999px; display: inline-flex; align-items: center; gap: calc(6px * var(--_k)); box-sizing: border-box; max-width: 100%; height: calc(22px * var(--_k)); padding: 0 calc(8px * var(--_k)); border-radius: var(--_r); font-size: calc(12px * var(--_fk)); font-weight: 500; line-height: 1; white-space: nowrap; vertical-align: middle; }}",
    ]
    for t in TONES:
        col, pastel = TONE_VARS[t]
        lines.append(f".{c}--{t} {{ --_t: {col}; --_p: {pastel}; }}")
    lines += [
        f".{c}__dot {{ flex: none; width: calc(6px * var(--_k)); height: calc(6px * var(--_k)); border-radius: 50%; background: var(--_t); }}",
        f".{c}__icon {{ flex: none; width: calc(12px * var(--_k)); height: calc(12px * var(--_k)); }}",
        f".{c}__label {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; }}",
        f".{c}__count {{ margin-inline-start: 2px; padding-inline-start: calc(6px * var(--_k)); border-inline-start: 1px solid color-mix(in srgb, currentColor 30%, transparent); font-variant-numeric: tabular-nums; font-weight: 600; }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--empty {{ box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); background: transparent; color: var(--muted, #6b7280); font-style: italic; }}",
        f".{c}--empty .{c}__dot {{ background: transparent; box-shadow: inset 0 0 0 1.5px currentColor; }}",
        f".{c}--loading {{ width: 64px; background: var(--bg-2, #f4f5f7) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 7%, transparent), transparent) 0 0 / 50% 100% no-repeat; box-shadow: none; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}--s {{ --_k: .82; --_fk: .92; }}",
        f".{c}--l {{ --_k: 1.27; --_fk: 1.08; }}",
        f".{c}--rounded {{ --_r: calc(6px * var(--_k)); }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}--loading {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__dot {{ background: CanvasText; forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(labels=dict(neutral="Draft", info="In review", success="Paid", warning="Due soon", danger="Overdue"),
            count="12", many="99+", many_sr="more than 99", empty_label="Not set", loading_label="Loading status", prefix="Status: ")


def render(look, m, uid="status"):
    """HTML for one badge in one state. m is BASE updated with the tone, marker, size, shape, state, content and parts."""
    m = {**BASE, **m}
    c = f"badge-{look['id']}"
    tone = m.get("tone") or "success"
    empty, busy = bool(m.get("empty")), bool(m.get("loading"))
    if empty:
        tone = "neutral"
    mods = f" {c}--{tone}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("rounded"):
        mods += f" {c}--rounded"
    if empty:
        mods += f" {c}--empty"
    if busy:
        mods += f" {c}--loading"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if busy:
        return f'<span {" ".join(attrs)}><span class="{c}__sr">{_h.escape(m["loading_label"])}</span></span>'
    out = ""
    if m.get("prefix_on"):
        out += f'<span class="{c}__sr">{_h.escape(m["prefix"])}</span>'
    marker = m.get("marker", "dot")
    if marker == "dot" or (empty and marker != "none"):
        out += f'<span class="{c}__dot" aria-hidden="true"></span>'
    elif marker == "icon":
        out += SVG.format(cls=f"{c}__icon", s=12, p=ICONS[tone])
    out += f'<span class="{c}__label">{_h.escape(m["empty_label"] if empty else m["labels"][tone])}</span>'
    if m.get("count_on") and not empty:
        if m.get("overflow"):
            out += f'<span class="{c}__count"><span aria-hidden="true">{_h.escape(m["many"])}</span><span class="{c}__sr">{_h.escape(m["many_sr"])}</span></span>'
        else:
            out += f'<span class="{c}__count">{_h.escape(m["count"])}</span>'
    return f'<span {" ".join(attrs)}>{out}</span>'


def named(html):
    """Every badge says its status in words (visible, or hidden while loading)."""
    return _re.search(r'__(?:label|sr)">[^<]+', html) is not None and "<button" not in html


REQUIRED_CSS = ("--neutral", "--info", "--success", "--warning", "--danger", "__dot", "__icon", "__count", "__label", "--empty",
                "--loading", "--s ", "--l ", "--rounded", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="count", name="With a count", m=dict(count_on=True)),
    dict(id="overflow", name="99+", m=dict(count_on=True, overflow=True)),
    dict(id="empty", name="Not set", m=dict(empty=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "count", "overflow", "empty", "loading")

CONTENT = [
    dict(id="long", name="Long text", m=dict(labels=dict(neutral="Draft, not shared", info="Waiting for legal review",
         success="Paid in full on 12 March", warning="Due in 3 days, reminder sent", danger="Overdue by 14 days, escalated"))),
    dict(id="translated", name="Translated (+30%)", m=dict(labels=dict(neutral="Entwurf", info="In Prüfung", success="Bezahlt", warning="Bald fällig", danger="Überfällig"),
         many_sr="mehr als 99", empty_label="Nicht festgelegt", loading_label="Status wird geladen", prefix="Status: ")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", labels=dict(neutral="مسودة", info="قيد المراجعة", success="مدفوعة", warning="مستحقة قريبًا", danger="متأخرة"),
         many_sr="أكثر من 99", empty_label="غير محدد", loading_label="جارٍ تحميل الحالة", prefix="الحالة: ")),
]

CONTROLS = [
    dict(id="tone", name="Tone", default="success", options=[
        dict(id="neutral", name="Neutral", m=dict(tone="neutral")),
        dict(id="info", name="Info", m=dict(tone="info")),
        dict(id="success", name="Success", m={}),
        dict(id="warning", name="Warning", m=dict(tone="warning")),
        dict(id="danger", name="Error", m=dict(tone="danger"))]),
    dict(id="marker", name="Marker", default="dot", options=[
        dict(id="none", name="None", m=dict(marker="none")),
        dict(id="dot", name="Dot", m={}),
        dict(id="icon", name="Icon", m=dict(marker="icon"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="shape", name="Shape", default="pill", options=[
        dict(id="pill", name="Pill", m={}),
        dict(id="rounded", name="Rounded", m=dict(rounded=True))]),
]

PARTS = [
    dict(id="count", name="Count", m=dict(count_on=True)),
    dict(id="prefix", name="Hidden prefix", m=dict(prefix_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "says the status in words")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(count_on=True, prefix_on=True, size="l")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__dot": "left", "__label": "top", "__count": "right"}
ANATOMY_PICK = {}
INLINE = True  # a badge sizes to its content: centre it on the canvas


def tile(L):
    """The look tile: a success badge with a grey bar for its word, drawn inert."""
    c = f"badge-{L['id']}"
    return f'<span class="{c} {c}--success"><span class="{c}__dot"></span><span class="lk__bar"></span></span>'


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-badge.js composes the same way; tools/check.py compares the two."""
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
    """What render-badge.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def tones_row(L, m=None):
    """Every tone side by side: what the look cards and some edge cases show."""
    return "\n".join(render(L, dict(m or {}, tone=t)) for t in TONES)


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Statuses written by people run to whole sentences, and a badge that wraps breaks the row it sits in.",
         rule="Keep labels to one or two words. A badge never wraps: give it a max-width and an ellipsis, and show the full text nearby.",
         ms=[dict(CONTENT[0]["m"], tone="info"), dict(CONTENT[0]["m"], tone="danger", width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="German statuses run 30–40% longer, and a column sized for “Paid” cuts “Bezahlt” or worse.",
         rule="Size status columns to the longest translated label, not the English one.",
         ms=[dict(CONTENT[1]["m"], tone=t) for t in ("info", "warning", "danger")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the marker and the count move to the other side.",
         rule="Lay it out with inline-flex and logical properties so it mirrors itself.",
         ms=[dict(CONTENT[2]["m"], tone=t, count_on=(t == "warning")) for t in ("success", "warning")]),
    dict(id="not-colour", title="Not colour alone", why="Red and green badges look the same to about 1 in 12 men.",
         rule="The word says the status. Add an icon marker when the tones must be told apart at a glance.",
         ms=[dict(tone=t, marker="icon") for t in ("success", "warning", "danger")]),
    dict(id="contrast", title="Text contrast", why="Light tones on light tints (yellow on cream) fall below 4.5:1, and break again in dark mode.",
         rule="Mix the text from the tone and the page's ink, and check both themes. Solid badges use colours that hold 4.5:1 with white.",
         ms=[dict(tone="warning"), dict(tone="warning", size="s")]),
    dict(id="counts", title="Counts", why="“1,284” in a badge stretches it, and the exact number rarely matters past a hundred.",
         rule="Cap counts at 99+, and say “more than 99” to screen readers.",
         ms=[dict(tone="info", count_on=True), dict(tone="info", count_on=True, overflow=True)]),
    dict(id="zero", title="Zero", why="A badge reading “0” draws the eye to nothing.",
         rule="Hide the count at zero; keep the label.",
         ms=[dict(tone="neutral")]),
    dict(id="context", title="Without a column header", why="A badge reading “Paid” on a card means nothing to a screen reader without the word “Status”.",
         rule="In a table the column header gives the context. Elsewhere, add a visually hidden prefix: “Status: Paid”.",
         ms=[dict(tone="success", prefix_on=True)]),
    dict(id="not-a-button", title="Badges aren't buttons", why="A badge that opens something when clicked has no focus, no role and no keyboard access.",
         rule="Keep badges static. If it removes, filters or opens something, use a chip: a real button (see the patterns).",
         ms=[dict(tone="info")]),
    dict(id="in-tables", title="In dense tables", why="Medium badges in 32px rows touch the row lines and make the table look crowded.",
         rule="Use size S in dense tables, and the Dot or Plain look when every row has one.",
         ms=[dict(tone=t, size="s") for t in ("success", "warning", "danger")]),
    dict(id="inline-text", title="Inside a sentence", why="A badge next to a heading or in running text sits on the baseline and looks dropped.",
         rule="inline-flex with vertical-align: middle keeps it centred on the line.",
         ms=[dict(tone="info", size="s")]),
    dict(id="few-tones", title="Few tones, fixed meanings", why="Eight badge colours with private meanings become noise; nobody remembers what purple means.",
         rule="Use the five tones for the same meanings everywhere: neutral by default, colour only for states that need attention.",
         ms=[dict(tone=t) for t in TONES]),
    dict(id="empty", title="No value", why="An empty cell where a status should be looks like a loading bug.",
         rule="Show “Not set” in a dashed, neutral badge.",
         ms=[dict(empty=True)]),
    dict(id="loading", title="Loading", why="Badges that pop in shift every row they appear in.",
         rule="Hold the space with a skeleton pill, and announce loading once for the region, not per badge.",
         ms=[dict(loading=True), dict(loading=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so a Soft badge becomes bare text.",
         rule="Under forced-colors: active give every badge a CanvasText border and keep the dot.",
         ms=[dict(tone=t) for t in ("success", "danger")]),
]

SPEC = dict(
    use=["The status of a record: Paid, Overdue, In review.",
         "Metadata people scan for: a plan, an environment, a role.",
         "A count next to a label: 12 unread, 3 failing."],
    avoid=[("Something people click to filter or remove", "a chip (a button)"),
           ("A message about what just happened", "an alert"),
           ("Long descriptions", "text in the cell"),
           ("A number that's the main content", "a stat")],
    anatomy=[("Marker", "__dot", "Optional", "A dot or an icon in the tone; hidden from screen readers."),
             ("Label", "__label", "Required", "The status in one or two words; it carries the meaning."),
             ("Count", "__count", "Optional", "Up to 99, then 99+ with “more than 99” for screen readers.")],
    keys=[("Tab", "Skips badges: they are not interactive.")],
    sr=[("A badge", "Read as text with its row: “Status, Paid”."),
        ("With a prefix", "“Status: Paid”."),
        ("99+", "“Pending, more than 99”."),
        ("Loading", "“Loading status”.")],
    responsive=[("Width", "As wide as its label, never wider than its container; long labels end in an ellipsis."),
                ("Dense tables", "Size S, or the Dot and Plain looks."),
                ("Zoom 200%", "The badge grows with the text; it never wraps."),
                ("High contrast", "A CanvasText border and the dot keep it visible.")],
    dos=[(dict(tone="success", marker="none", labels=dict(BASE["labels"], success="●")), "Don't use colour without a word.",
          dict(tone="success"), "Do say the status."),
         (dict(tone="danger", labels=dict(BASE["labels"], danger="Overdue, follow up with the customer")), "Don't write sentences in a badge.",
          dict(tone="danger"), "Do keep it to a word or two."),
         (dict(tone="info", count_on=True, count="1,284"), "Don't show exact large counts.",
          dict(tone="info", count_on=True, overflow=True), "Do cap them at 99+."),
         (dict(tone="danger", size="l"), "Don't make every badge loud.",
          dict(tone="neutral"), "Do keep neutral the default.")],
)
