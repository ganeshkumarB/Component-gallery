"""Chips, covered end to end: one anatomy in four kinds (filter, choice, input and action chips), six looks, wrap
or scroll, three sizes, every state and the edge cases of chip rows in real products. Rendered by render() here
and, in the browser, by src/assets/js/render-chips.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <fieldset class="chip-{look}[ --scroll][ --size]">
            <legend __legend[ __legend--hidden]>
            <div __list>
              filter:  <label __chip> <input __input type="checkbox"> <span __label> __check [__icon] __text [__count] </span> </label>
              choice:  the same with type="radio": exactly one
              input:   <span __chip __chip--input> <span __label> __text </span> <button __remove aria-label="Remove …"> </span>
              action:  <button __chip __chip--action> <span __label> [__icon] __text </span> </button>
            </div>
            [<button __clear>]  [<p __hint>]
          </fieldset>
Filter and choice chips are real checkboxes and radios, so they work in forms with no script. Input chips need
chips.js only to remove a chip and move focus; action chips are plain buttons.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"check": '<path d="m5 12 4.5 4.5L19 7"/>',
         "x": '<path d="M17 7 7 17M7 7l10 10"/>',
         "circle": '<circle cx="12" cy="12" r="8"/>',
         "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
         "block": '<circle cx="12" cy="12" r="8"/><path d="m6.5 6.5 11 11"/>',
         "done": '<circle cx="12" cy="12" r="8"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
         "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
         "reply": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/>',
         "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'}


def icon(name, size=16, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# h: chip height at size M. radius. rest: the chip at rest. sel: a chosen chip. ink / sel_ink: text colour at rest
# and when chosen. hover: a chip under the pointer that isn't chosen. extra: further rules, with {c} for the class.
LOOKS = [
    dict(id="outlined", name="Outlined", family="Outlined", h=32, radius="10px",
         rest="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff);",
         sel="border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff));",
         ink="var(--fg, #111318)", sel_ink="var(--fg, #111318)",
         hover="background: var(--bg-2, #f4f5f7);",
         note="The reference chip: an outline at rest, a tint, an accent edge and a tick when chosen. The tick means it never relies on colour."),
    dict(id="pill", name="Pill", family="Filled", h=32, radius="999px",
         rest="border: 1px solid transparent; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb);",
         sel="background: var(--accent, #2f62e8); box-shadow: none;",
         ink="var(--fg, #111318)", sel_ink="var(--on-accent, #fff)",
         hover="box-shadow: inset 0 0 0 1px var(--muted, #666e7b);",
         note="Filled and fully rounded; the accent fill makes the chosen chips the loudest thing in a filter bar. Good for a few high-level filters."),
    dict(id="ink", name="Ink", family="Filled", h=32, radius="8px",
         rest="border: 1px solid var(--line, #e5e7eb); background: transparent;",
         sel="border-color: var(--fg, #111318); background: var(--fg, #111318);",
         ink="var(--fg, #111318)", sel_ink="var(--bg, #fff)",
         hover="border-color: var(--muted, #666e7b);",
         note="No accent: a chosen chip turns to ink. For tools that keep the brand colour for primary actions."),
    dict(id="soft", name="Soft", family="Filled", h=32, radius="999px",
         rest="border: 1px solid transparent; background: transparent;",
         sel="background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8);",
         ink="var(--muted, #666e7b)", sel_ink="var(--fg, #111318)",
         hover="color: var(--fg, #111318); background: var(--bg-2, #f4f5f7);",
         note="No edge at rest, so a long row of suggestions stays quiet; a tint and an accent ring when chosen."),
    dict(id="compact", name="Compact", family="Outlined", h=26, radius="6px",
         rest="padding: 0 12px; border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); font-size: 12px;",
         sel="border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff));",
         ink="var(--fg, #111318)", sel_ink="var(--fg, #111318)",
         hover="border-color: var(--muted, #666e7b);",
         note="26px, square-ish and 12px type, for dense table toolbars where filters sit beside the column headers. Keep 8px between chips for touch."),
    dict(id="brutalist", name="Brutalist", family="Playful", h=32, radius="0",
         rest="border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 2px 2px 0 var(--fg, #111318);",
         sel="background: #ffd60a;",
         ink="var(--fg, #111318)", sel_ink="#111111",
         hover="box-shadow: 3px 3px 0 var(--fg, #111318);",
         note="Hard edges, a hard shadow and a yellow choice. Loud on purpose: playful products, one row per screen."),
]
FAMILIES = ["Outlined", "Filled", "Playful"]


def look_css(L):
    c = f"chip-{L['id']}"
    K = f".{c}__chip"
    CHK = f"{K}:has(.{c}__input:checked)"
    LIVE = f":not(:has(.{c}__input:checked)):not(:has(:disabled)):not(:disabled)"
    lines = [
        f".{c} {{ --_h: {L['h']}px; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}",
        f".{c}__legend {{ float: left; width: 100%; margin: 0 0 10px; padding: 0; font-size: 14px; font-weight: 600; line-height: 20px; letter-spacing: -.01em; }}",
        f".{c}__legend + * {{ clear: both; }}",
        f".{c}__legend--hidden {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__list {{ display: flex; flex-wrap: wrap; gap: 8px; min-width: 0; }}",
        f"{K} {{ position: relative; display: inline-flex; align-items: center; max-width: 100%; min-height: var(--_h); box-sizing: border-box; padding: 0 14px; border-radius: {L['radius']}; color: {L['ink']}; font: inherit; font-weight: 500; text-align: start; cursor: pointer; user-select: none; transition: background-color .15s, border-color .15s, box-shadow .15s, color .15s, scale .1s; {L['rest']} }}",
        f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}",
        f".{c}__label {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; }}",
        f".{c}__text {{ min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__label svg {{ flex: none; width: 16px; height: 16px; }}",
        f".{c}__check {{ display: none; }}",
        f".{c}__input:checked + .{c}__label .{c}__check {{ display: block; }}",
        f".{c}__count {{ margin-inline-start: 2px; color: var(--muted, #666e7b); font-weight: 600; font-variant-numeric: tabular-nums; }}",
        f"{CHK} {{ color: {L['sel_ink']}; {L['sel']} }}",
        f".{c}__input:checked + .{c}__label, .{c}__input:checked + .{c}__label .{c}__count {{ color: {L['sel_ink']}; }}",
        f"{K}:hover{LIVE} {{ {L['hover']} }}",
        f"{K}:active{LIVE} {{ scale: .97; }}",
        f"{K}:has(.{c}__input:focus-visible), .{c}__chip--action:focus-visible, .{c}__remove:focus-visible, .{c}__clear:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        # input chips: the value and a Remove button named with it
        f".{c}__chip--input {{ gap: 2px; padding-inline-end: 5px; cursor: default; }}",
        f".{c}__remove {{ display: grid; place-items: center; flex: none; width: 24px; height: 24px; margin: 0; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__remove svg {{ width: 14px; height: 14px; }}",
        f".{c}__remove:hover:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); color: var(--fg, #111318); }}",
        f".{c}__clear {{ min-height: var(--_h); margin-block-start: 8px; padding: 0 4px; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}",
        f".{c}__clear:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__hint {{ margin: 8px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        # one row that scrolls sideways
        f".{c}--scroll .{c}__list {{ flex-wrap: nowrap; overflow-x: auto; padding: 3px 3px 8px; margin: -3px; scrollbar-width: thin; }}",
        f".{c}--scroll .{c}__chip {{ flex: none; }}",
        f".{c}--scroll .{c}__text {{ white-space: nowrap; }}",
        # sizes
        f".{c}--s {{ --_h: {L['h'] - 6}px; font-size: 12px; }}",
        f".{c}--s .{c}__chip {{ padding-inline: 10px; }}",
        f".{c}--s .{c}__label svg {{ width: 14px; height: 14px; }}",
        f".{c}--l {{ --_h: 44px; font-size: 15px; }}",
        f".{c}--l .{c}__chip {{ padding-inline: 18px; }}",
        f".{c}--l .{c}__remove {{ width: 32px; height: 32px; }}",
        # disabled: the whole group (fieldset disabled) or one chip; a chosen chip still shows it
        f"{K}:has(:disabled), .{c}__chip--action:disabled {{ cursor: not-allowed; opacity: .5; }}",
        f"@media (prefers-reduced-motion: reduce) {{ {K}, .{c}__remove {{ transition: none; }} {K}:active{LIVE} {{ scale: none; }} }}",
        # forced colours: chips draw as buttons, the chosen ones in Highlight
        f"@media (forced-colors: active) {{ {K} {{ forced-color-adjust: none; border: 1px solid ButtonText; background: Canvas; color: ButtonText; box-shadow: none; }} {CHK} {{ border-color: Highlight; background: Highlight; color: HighlightText; }} .{c}__input:checked + .{c}__label, .{c}__input:checked + .{c}__label .{c}__count {{ color: HighlightText; }} .{c}__remove {{ forced-color-adjust: none; color: ButtonText; }} {K}:has(:disabled), .{c}__chip--action:disabled {{ border-color: GrayText; color: GrayText; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    legend="Status", input_legend="Labels", action_legend="Suggested actions", clear_label="Clear filters",
    reason="Nothing is blocked in this project.", remove_label="Remove",
    options=[dict(value="open", label="Open", icon="circle", count="12"),
             dict(value="review", label="In review", icon="eye", count="5"),
             dict(value="blocked", label="Blocked", icon="block", count="0"),
             dict(value="done", label="Done", icon="done", count="31")],
    values=["Design", "Research", "Q3 launch"],
    actions=[dict(value="summarize", label="Summarize", icon="spark"),
             dict(value="reply", label="Draft a reply", icon="reply"),
             dict(value="translate", label="Translate", icon="globe")],
    checked=["open", "review"],
)


def render(look, m, uid="status"):
    """HTML for one look in one state. m is BASE updated with the kind, layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"chip-{look['id']}"
    kind = m.get("kind") or "filter"
    mods = ""
    if m.get("scroll"):
        mods += f" {c}--scroll"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("disabled"):
        attrs.append("disabled")
    hint = m.get("disabled_opt") and kind != "input"
    if hint:
        attrs.append(f'aria-describedby="{uid}-hint"')
    legend = m["input_legend"] if kind == "input" else m["action_legend"] if kind == "action" else m["legend"]
    hidden = "" if m.get("show_legend") else f" {c}__legend--hidden"
    out = [f'<fieldset {" ".join(attrs)}>', f'  <legend class="{c}__legend{hidden}">{_h.escape(legend)}</legend>', f'  <div class="{c}__list">']
    checked = m.get("checked") or []
    if kind == "input":
        for v in m["values"]:
            out.append(f'    <span class="{c}__chip {c}__chip--input"><span class="{c}__label"><span class="{c}__text">{_h.escape(v)}</span></span>'
                       f'<button class="{c}__remove" type="button" data-ug="remove" aria-label="{_h.escape(m["remove_label"] + " " + v)}">{icon("x", 14, "", 2.5)}</button></span>')
    elif kind == "action":
        for o in m["actions"]:
            off = " disabled" if m.get("disabled_opt") and o["value"] == "translate" else ""
            art = icon(o["icon"], 16, f"{c}__icon") if m.get("icons") else ""
            out.append(f'    <button class="{c}__chip {c}__chip--action" type="button"{off}><span class="{c}__label">{art}<span class="{c}__text">{_h.escape(o["label"])}</span></span></button>')
    else:
        radio = kind == "choice"
        first = checked[0] if checked else ""
        for o in m["options"]:
            a = [f'class="{c}__input"', f'type="{"radio" if radio else "checkbox"}"', f'name="{uid}"', f'value="{o["value"]}"']
            if (o["value"] == first) if radio else (o["value"] in checked):
                a.append("checked")
            if m.get("disabled_opt") and o["value"] == "blocked":
                a.append("disabled")
            art = icon(o["icon"], 16, f"{c}__icon") if m.get("icons") else ""
            count = f'<span class="{c}__count">{_h.escape(o["count"])}</span>' if m.get("counts") else ""
            out.append(f'    <label class="{c}__chip"><input {" ".join(a)}><span class="{c}__label">{icon("check", 16, f"{c}__check", 2.5)}{art}'
                       f'<span class="{c}__text">{_h.escape(o["label"])}</span>{count}</span></label>')
    out.append("  </div>")
    if m.get("clear") and kind == "filter":
        out.append(f'  <button class="{c}__clear" type="button" data-ug="clear">{_h.escape(m["clear_label"])}</button>')
    if hint:
        out.append(f'  <p class="{c}__hint" id="{uid}-hint">{_h.escape(m["reason"])}</p>')
    out.append("</fieldset>")
    return "\n".join(out)


def named(html):
    """The group has a legend, every chip has its name as text, and every Remove button is named with its value."""
    chips = html.count('__chip"') + html.count('__chip ')
    texts = len(_re.findall(r'__text">[^<]+<', html))
    removes = html.count('data-ug="remove"')
    return "<legend" in html and texts == chips and removes == len(_re.findall(r'aria-label="[^"]+ [^"]+"', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", "focus-visible", ":hover", ":active", "--scroll", "--s ", "--l ", "__chip--input",
                "__remove", "__check", "__count", "__legend--hidden", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="none", name="Nothing chosen", m=dict(checked=[])),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
]
PARITY_STATES = ("default", "disabled")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(legend="Status", values=["Customer research interviews, round two", "Design", "Accessibility review before launch"],
         options=[dict(value="open", label="Open and waiting for someone to pick it up", icon="circle", count="12"),
                  dict(value="review", label="In review with the design team", icon="eye", count="5"),
                  dict(value="blocked", label="Blocked by another team", icon="block", count="0"),
                  dict(value="done", label="Done", icon="done", count="31")])),
    dict(id="translated", name="Translated (+30%)", m=dict(legend="Status", input_legend="Etiketten", action_legend="Vorgeschlagene Aktionen",
         clear_label="Filter zurücksetzen", reason="In diesem Projekt ist nichts blockiert.", remove_label="Entfernen",
         options=[dict(value="open", label="Offen", icon="circle", count="12"), dict(value="review", label="In Prüfung", icon="eye", count="5"),
                  dict(value="blocked", label="Blockiert", icon="block", count="0"), dict(value="done", label="Erledigt", icon="done", count="31")],
         values=["Gestaltung", "Nutzerforschung", "Markteinführung Q3"],
         actions=[dict(value="summarize", label="Zusammenfassen", icon="spark"), dict(value="reply", label="Antwort entwerfen", icon="reply"),
                  dict(value="translate", label="Übersetzen", icon="globe")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", legend="الحالة", input_legend="التصنيفات", action_legend="إجراءات مقترحة",
         clear_label="مسح عوامل التصفية", reason="لا يوجد شيء محظور في هذا المشروع.", remove_label="إزالة",
         options=[dict(value="open", label="مفتوح", icon="circle", count="12"), dict(value="review", label="قيد المراجعة", icon="eye", count="5"),
                  dict(value="blocked", label="محظور", icon="block", count="0"), dict(value="done", label="منجز", icon="done", count="31")],
         values=["التصميم", "البحث", "إطلاق الربع الثالث"],
         actions=[dict(value="summarize", label="تلخيص", icon="spark"), dict(value="reply", label="مسودة رد", icon="reply"),
                  dict(value="translate", label="ترجمة", icon="globe")])),
]

CONTROLS = [
    dict(id="kind", name="Kind", default="filter", options=[
        dict(id="filter", name="Filter", m={}),
        dict(id="choice", name="Choice", m=dict(kind="choice")),
        dict(id="input", name="Input", m=dict(kind="input")),
        dict(id="action", name="Action", m=dict(kind="action"))]),
    dict(id="layout", name="Layout", default="wrap", options=[
        dict(id="wrap", name="Wrap", m={}),
        dict(id="scroll", name="Scroll", m=dict(scroll=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="legend", name="Visible label", m=dict(show_legend=True), on=True),
    dict(id="icons", name="Icons", m=dict(icons=True)),
    dict(id="counts", name="Counts", m=dict(counts=True)),
    dict(id="clear", name="Clear all", m=dict(clear=True)),
    dict(id="disabled-opt", name="One chip disabled", m=dict(disabled_opt=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Legend", "names the group, visible or not")
WIDTH_LABEL = "Container width"
JS = dict(file="chips.js", parts=[], note="Removing an input chip and moving focus uses",
          facts="removes an input chip, moves focus to the next one and announces it")
FORCE_FIRST = ("__chip", "__input", {"hover": ":nth-child(3)", "active": ":nth-child(3)"})   # hover and press a chip that isn't chosen
ANATOMY_DEMO = dict(show_legend=True, icons=True, counts=True, clear=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__legend": "top", "__chip": "bottom", "__check": "top", "__icon": "top", "__text": "bottom", "__count": "top", "__clear": "right"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-chips.js composes the same way; tools/check.py compares the two."""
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
    """What render-chips.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_MANY = [dict(value=v, label=l, icon="circle", count=n) for v, l, n in [("a", "Mine", "8"), ("b", "Unassigned", "14"), ("c", "Overdue", "3"), ("d", "Due this week", "9"),
                                                                       ("e", "High priority", "5"), ("f", "Bugs", "21"), ("g", "Features", "17"), ("h", "Has attachments", "6")]]
_ACTS = BASE["actions"] + [dict(value="v" + str(i), label=l, icon="spark") for i, l in enumerate(["Shorten", "Make formal", "Add a summary", "Fix spelling", "Turn into a list"])]
EDGES = [
    dict(id="long-label", title="Long labels", why="A chip sized to its text grows across the row, and one long value pushes the rest onto new lines.",
         rule="Keep chip text to a few words. When a value is long, let it wrap inside the chip rather than cut it; never truncate without a way to read it.",
         ms=[dict(CONTENT[0]["m"], show_legend=True), dict(CONTENT[0]["m"], kind="input", show_legend=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer, so a row that fits in English wraps or scrolls in translation.",
         rule="Let the row wrap by default. Translate the Remove label with the value (“Entfernen Gestaltung”).",
         ms=[dict(CONTENT[1]["m"], show_legend=True, counts=True), dict(CONTENT[1]["m"], kind="input", show_legend=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the row starts on the right, and a Remove button belongs at the chip's left end.",
         rule="Use flex and logical properties so dir=\"rtl\" mirrors the row and each chip. The tick and the × never mirror.",
         ms=[dict(CONTENT[2]["m"], show_legend=True, icons=True), dict(CONTENT[2]["m"], kind="input", show_legend=True)]),
    dict(id="chip-or-badge", title="Chip or badge", why="Chips and badges look alike. A badge only labels something; a chip is something you press.",
         rule="If it can be chosen, removed or pressed, it's a chip, with a role and a focus ring. If it only describes, it's a badge and gets neither.",
         ms=[{}]),
    dict(id="filter-or-choice", title="Filter or choice chips", why="Filter chips allow any number; choice chips allow exactly one. Looking the same, they need different controls underneath.",
         rule="Any number: checkboxes, each with a tick. Exactly one: radios with one name, so the group is one tab stop with arrow keys.",
         ms=[dict(show_legend=True), dict(kind="choice", show_legend=True)]),
    dict(id="chip-or-tag-input", title="Input chips or a tag input", why="Input chips show values someone already chose. Adding new values by typing is a different control with its own keyboard.",
         rule="Show chosen values as input chips with Remove. When people type to add them, use the Tag input, which draws the same chips inside a field.",
         ms=[dict(kind="input", show_legend=True)]),
    dict(id="remove-name", title="Name every Remove button", why="A row of × buttons read as “Remove, button; Remove, button” gives no clue which value each one removes.",
         rule="Name each one with its value: aria-label=\"Remove Design\". The × itself is aria-hidden.",
         ms=[dict(kind="input")]),
    dict(id="remove-focus", title="Where focus goes after a remove", why="When the focused chip disappears, focus falls to the page and keyboard users start again from the top.",
         rule="Move focus to the next chip's Remove, or the previous one at the end, or the group's field when none are left. Announce “Removed Design”. chips.js does this.",
         ms=[dict(kind="input", show_legend=True)]),
    dict(id="clear-all", title="Clearing every filter", why="Five chosen filters take five clicks to undo, and people forget one is still on.",
         rule="Once any filter is chosen, show a Clear filters button after the row. Keep the row's height steady when it appears.",
         ms=[dict(show_legend=True, clear=True, checked=["open", "review", "done"])]),
    dict(id="overflow", title="Wrap or scroll", why="Many chips wrap onto several lines and push content down; a single scrolling row hides chips off screen.",
         rule="Wrap by default, so every filter is visible. Scroll only on phones for suggestions, show a cut-off chip at the edge, and keep each chip reachable by Tab.",
         ms=[dict(legend="Quick filters", show_legend=True, options=_MANY, checked=["a"]), dict(legend="Quick filters", show_legend=True, scroll=True, options=_MANY, checked=["a"])]),
    dict(id="zero-count", title="Filters with no results", why="Hiding a filter when its count drops to zero changes the row under people's fingers and hides what isn't there.",
         rule="Keep the chip and show 0. Disable it only when choosing it can never return anything, and say why.",
         ms=[dict(counts=True, show_legend=True), dict(counts=True, show_legend=True, disabled_opt=True)]),
    dict(id="touch", title="Touch targets", why="A 26px chip is quick with a mouse and fiddly with a thumb, and a 24px × even more so.",
         rule="Keep at least 8px between chips so each 24px target has room (WCAG 2.5.8). On touch screens use size L: 44px chips and a 32px Remove.",
         ms=[dict(size="l", show_legend=True), dict(size="l", kind="input")]),
    dict(id="not-colour", title="Not colour alone", why="A chosen chip that only changes hue is invisible to many colour-blind people.",
         rule="A chosen filter chip shows a tick and changes its fill or edge. Choice chips do the same.",
         ms=[{}]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the tints and shadows that mark a chosen chip.",
         rule="Under forced-colors: active, draw chips with forced-color-adjust: none, ButtonText edges, and the chosen ones in Highlight; the tick stays.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Chips that bounce or scale on every press add up in a long row and can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion chips change at once, with no press scale.",
         ms=[{}]),
]

SPEC = dict(
    use=["Filtering a list or table by a few values, several at once (filter chips).",
         "Picking one of a few short options inline, like a size or a time slot (choice chips).",
         "Showing values someone chose, each removable (input chips).",
         "Offering a few suggested next steps, such as smart replies (action chips)."],
    avoid=[("A label that can't be pressed", "a badge"),
           ("Typing new values in", "a tag input"),
           ("A main action on the page", "a button"),
           ("Switching between views", "a segmented control or tabs")],
    anatomy=[("Group", "", "Required", "A <fieldset>: names the row and takes disabled for every chip at once."),
             ("Legend", "__legend", "Required", "Names the row. Visually hidden when a heading beside it says the same."),
             ("Chip", "__chip", "Required", "A <label> around a checkbox or radio, a button, or a value with Remove."),
             ("Tick", "__check", "Filter and choice", "Shows a chip is chosen, so colour isn't the only cue."),
             ("Icon", "__icon", "Optional", "A leading picture; decoration, aria-hidden."),
             ("Text", "__text", "Required", "The value or action, in a few words."),
             ("Count", "__count", "Optional", "How many results the filter has."),
             ("Clear", "__clear", "Optional", "Clears every chosen filter at once.")],
    keys=[("Tab / Shift+Tab", "Filter and action chips: each is a stop. Choice chips: the group is one stop. Input chips: each Remove is a stop."),
          ("Space", "Chooses or clears the focused filter or choice chip; presses an action chip."),
          ("← →", "Choice chips: move and choose, as in any radio group."),
          ("Enter", "Presses an action chip or a Remove button."),
          ("Backspace / Delete", "On a Remove button, removes that chip (chips.js); focus moves to the next one.")],
    sr=[("Filter", "“Open, checkbox, checked. Status, group.”"),
        ("Choice", "“In review, radio button, not checked, 2 of 4.”"),
        ("Input", "“Remove Design, button.” Then “Removed Design” from the status message after a remove."),
        ("Action", "“Draft a reply, button.”"),
        ("Disabled", "“Blocked, checkbox, dimmed. Nothing is blocked in this project.”")],
    responsive=[("Touch", "Size L gives 44px chips with a 32px Remove; 8px gaps keep neighbours apart."),
                ("Under 480px", "Rows wrap; a scrolling row suits suggestions, never filters people need to see."),
                ("Labels", "Short; a long value wraps inside its chip."),
                ("Zoom 200%", "Chips wrap onto more lines and grow with the text; nothing is clipped."),
                ("High contrast", "Chips draw as buttons and chosen ones in Highlight, with the tick.")],
    dos=[(dict(kind="action", icons=True, actions=_ACTS), "Don't line up every possible action as a chip.",
          dict(kind="action", icons=True), "Do offer the two or three most likely next steps."),
         (dict(options=_MANY, checked=["a"], scroll=True), "Don't hide filters people need in a scrolling row.",
          dict(options=_MANY, checked=["a"]), "Do let the row wrap so every filter shows."),
         (dict(kind="choice", checked=["open"]), "Don't use choice chips where people may want several.",
          dict(checked=["open", "review"]), "Do use filter chips, with ticks, for any number.")],
)
