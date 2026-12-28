"""Segmented controls, covered end to end: one anatomy, six looks, two widths, three sizes, text, icon and icon-only
options, every state and the edge cases of picking one of a few views or modes. Rendered by render() here and, in
the browser, by src/assets/js/render-segmented.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <fieldset class="seg-{look}[ --fill][ --size]">
            <legend __legend[ __legend--hidden]>
            <div __track>
              <label __option> <input __input type="radio" name> <span __label> [svg] <span __text[ __text--hidden]> </span> </label> …
            </div>
            [<p __hint>]  why an option is unavailable, linked to the group
          </fieldset>
It is a radio group underneath, so it is one tab stop, the arrow keys move the choice, forms send the value and
screen readers say “2 of 3”, all with no script. A segmented control sets a value; tabs (role="tablist") show panels.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"list": '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
         "board": '<rect x="3" y="4" width="5" height="16" rx="1.5"/><rect x="10" y="4" width="5" height="11" rx="1.5"/><rect x="17" y="4" width="4" height="7" rx="1.5"/>',
         "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
         "timeline": '<path d="M3 6h8M7 12h10M5 18h7"/>',
         "table": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M9 10v10"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# h: option height at size M. pad / gap / radius / oradius: track padding, gap between options, track and option radius.
# track: the track. sel: the chosen option. ink / sel_ink: text colour at rest and when chosen. hover: an option under
# the pointer that isn't chosen. sep: a divider between options. extra: further rules, with {c} for the look's class.
LOOKS = [
    dict(id="classic", name="Classic", family="Track", h=30, pad=3, gap=2, radius="10px", oradius="7px",
         track="background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb);",
         sel="background: var(--bg, #fff); box-shadow: 0 1px 3px rgba(16, 24, 40, .1), 0 1px 2px rgba(16, 24, 40, .06), 0 0 0 1px var(--muted, #666e7b);",
         ink="var(--muted, #666e7b)", sel_ink="var(--fg, #111318)",
         hover="color: var(--fg, #111318); background: color-mix(in srgb, var(--fg, #111318) 6%, transparent);",
         note="A raised thumb on a quiet track, the iOS and macOS control. The thumb has a 1px --muted edge so the choice still reads at 3:1 when the shadow is lost."),
    dict(id="outlined", name="Outlined", family="Joined", h=34, pad=0, gap=0, radius="10px", oradius="0",
         track="border: 1px solid var(--muted, #666e7b); overflow: hidden;",
         sel="background: var(--accent, #2f62e8);",
         ink="var(--fg, #111318)", sel_ink="var(--on-accent, #fff)",
         hover="background: var(--bg-2, #f4f5f7);",
         sep="border-inline-start: 1px solid var(--muted, #666e7b);",
         note="Joined buttons with dividers, filled with the accent when chosen. The most explicit look: for toolbars and filter bars that sit next to buttons."),
    dict(id="ink", name="Ink", family="Track", h=30, pad=3, gap=2, radius="10px", oradius="6px",
         track="border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff);",
         sel="background: var(--fg, #111318);",
         ink="var(--muted, #666e7b)", sel_ink="var(--bg, #fff)",
         hover="color: var(--fg, #111318); background: var(--bg-2, #f4f5f7);",
         note="No accent: the chosen option turns to ink. For tools that keep the brand colour for primary actions."),
    dict(id="pill", name="Pill", family="Track", h=30, pad=3, gap=2, radius="999px", oradius="999px",
         track="background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb);",
         sel="background: var(--accent, #2f62e8);",
         ink="var(--muted, #666e7b)", sel_ink="var(--on-accent, #fff)",
         hover="color: var(--fg, #111318);",
         note="Fully rounded with an accent thumb: friendly, and clear at a glance. Suits consumer products and marketing pages."),
    dict(id="soft", name="Soft", family="Soft", h=32, pad=0, gap=4, radius="0", oradius="10px",
         track="",
         sel="background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8);",
         ink="var(--muted, #666e7b)", sel_ink="var(--fg, #111318)",
         hover="color: var(--fg, #111318); background: var(--bg-2, #f4f5f7);",
         note="No track at all: separate options, the chosen one tinted and outlined. Light enough to sit in a page header beside the title."),
    dict(id="brutalist", name="Brutalist", family="Playful", h=34, pad=0, gap=0, radius="0", oradius="0",
         track="border: 2px solid var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318); background: var(--bg, #fff);",
         sel="background: #ffd60a; box-shadow: inset 0 0 0 2px #111318;",
         ink="var(--fg, #111318)", sel_ink="#111111",
         hover="background: var(--bg-2, #f4f5f7);",
         sep="border-inline-start: 2px solid var(--fg, #111318);",
         note="Hard edges, a hard shadow and a yellow choice. Loud on purpose: playful products, one per screen."),
]
FAMILIES = ["Track", "Joined", "Soft", "Playful"]


def look_css(L):
    c = f"seg-{L['id']}"
    O = f".{c}__option"
    CHK = f"{O}:has(.{c}__input:checked)"
    LIVE = f":not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled))"
    lines = [
        f".{c} {{ --_h: {L['h']}px; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__legend {{ float: left; width: 100%; margin: 0 0 8px; padding: 0; font-size: 14px; font-weight: 600; line-height: 20px; letter-spacing: -.01em; }}",
        f".{c}__legend + * {{ clear: both; }}",
        f".{c}__legend--hidden, .{c}__text--hidden {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__track {{ display: inline-flex; max-width: 100%; box-sizing: border-box; gap: {L['gap']}px; padding: {L['pad']}px; border-radius: {L['radius']}; {L['track']} }}",
        f"{O} {{ position: relative; display: flex; align-items: center; justify-content: center; min-width: 0; min-height: var(--_h); box-sizing: border-box; padding: 4px 16px; border-radius: {L['oradius']}; color: {L['ink']}; font-weight: 500; text-align: center; cursor: pointer; user-select: none; transition: background-color .15s, box-shadow .15s, color .15s, scale .1s; }}",
        f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}",
        f".{c}__label {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__label svg {{ flex: none; width: 16px; height: 16px; }}",
        f"{CHK} {{ color: {L['sel_ink']}; {L['sel']} }}",
        f".{c}__input:checked + .{c}__label {{ color: {L['sel_ink']}; }}",
        f"{O}:hover{LIVE} {{ {L['hover']} }}",
        f"{O}:active:not(:has(.{c}__input:disabled)) {{ scale: .97; }}",
        f"{O}:has(.{c}__input:focus-visible) {{ z-index: 1; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        # widths and sizes
        f".{c}--fill .{c}__track {{ display: flex; width: 100%; }}",
        f".{c}--fill {O} {{ flex: 1 1 0; }}",
        f".{c}--s {{ --_h: {L['h'] - 6}px; font-size: 13px; }}",
        f".{c}--s {O} {{ padding-inline: 12px; }}",
        f".{c}--l {{ --_h: 44px; font-size: 16px; }}",
        f".{c}--l {O} {{ padding-inline: 20px; }}",
        f".{c}--l .{c}__label svg {{ width: 20px; height: 20px; }}",
        # icon-only: a square option; the name stays in the markup and in a tooltip
        f".{c}__option--icon {{ padding-inline: 0; min-width: calc(var(--_h) + 6px); }}",
        # disabled: the whole group (fieldset disabled) or one option; the choice still shows
        f"{O}:has(.{c}__input:disabled) {{ cursor: not-allowed; opacity: .5; }}",
        f".{c}__hint {{ margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ {O} {{ transition: none; }} {O}:active:not(:has(.{c}__input:disabled)) {{ scale: none; }} }}",
        # forced colours: draw the options as buttons and the chosen one in Highlight
        f"@media (forced-colors: active) {{ .{c}__track {{ border: 1px solid ButtonText; }} {O} {{ forced-color-adjust: none; background: Canvas; color: ButtonText; }} {CHK} {{ background: Highlight; color: HighlightText; box-shadow: none; }} .{c}__input:checked + .{c}__label {{ color: HighlightText; }} {O}:has(.{c}__input:disabled) {{ color: GrayText; }} {O}:has(.{c}__input:focus-visible) {{ outline-color: CanvasText; }} }}",
    ]
    if L.get("sep"):
        lines.append(f"{O} + {O} {{ {L['sep']} }}")
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    legend="View", reason="Calendar needs a due date field on this list.",
    options=[dict(value="list", label="List", icon="list"),
             dict(value="board", label="Board", icon="board"),
             dict(value="calendar", label="Calendar", icon="calendar")],
    checked="list",
)


def render(look, m, uid="view"):
    """HTML for one look in one state. m is BASE updated with the width, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"seg-{look['id']}"
    mods = ""
    if m.get("fill"):
        mods += f" {c}--fill"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("disabled"):
        attrs.append("disabled")
    if m.get("disabled_opt"):
        attrs.append(f'aria-describedby="{uid}-hint"')
    only = m.get("icon_only")
    hidden = "" if m.get("show_legend") else f" {c}__legend--hidden"
    out = [f'<fieldset {" ".join(attrs)}>', f'  <legend class="{c}__legend{hidden}">{_h.escape(m["legend"])}</legend>', f'  <div class="{c}__track">']
    for o in m["options"]:
        a = [f'class="{c}__input"', 'type="radio"', f'name="{uid}"', f'value="{o["value"]}"']
        if o["value"] == (m.get("checked") or ""):
            a.append("checked")
        if m.get("disabled_opt") and o["value"] == "calendar":
            a.append("disabled")
        art = icon(o["icon"]) if (m.get("icons") or only) and o.get("icon") else ""
        text = f'<span class="{c}__text{f" {c}__text--hidden" if only else ""}">{_h.escape(o["label"])}</span>'
        mod = f" {c}__option--icon" if only else ""
        tip = f' title="{_h.escape(o["label"])}"' if only else ""
        out += [f'    <label class="{c}__option{mod}"{tip}>', f'      <input {" ".join(a)}>', f'      <span class="{c}__label">{art}{text}</span>', "    </label>"]
    out.append("  </div>")
    if m.get("disabled_opt"):
        out.append(f'  <p class="{c}__hint" id="{uid}-hint">{_h.escape(m["reason"])}</p>')
    out.append("</fieldset>")
    return "\n".join(out)


def named(html):
    """The group has a legend (shown or visually hidden), and every option has its name as text."""
    texts = len(_re.findall(r'__text[^"]*">[^<]+<', html))
    return "<legend" in html and texts == html.count('type="radio"')


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", "focus-visible", ":hover", ":active", "--fill", "--s ", "--l ", "__option--icon",
                "__text--hidden", "__legend--hidden", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="none", name="Nothing chosen", m=dict(checked="")),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
]
PARITY_STATES = ("default", "disabled")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(legend="Show tasks",
         options=[dict(value="mine", label="Assigned to me", icon="list"), dict(value="team", label="My team's open work", icon="board"),
                  dict(value="calendar", label="Everything due this week", icon="calendar")], checked="mine")),
    dict(id="translated", name="Translated (+30%)", m=dict(legend="Ansicht", reason="Der Kalender braucht ein Fälligkeitsdatum in dieser Liste.",
         options=[dict(value="list", label="Liste", icon="list"), dict(value="board", label="Kanban-Board", icon="board"),
                  dict(value="calendar", label="Kalender", icon="calendar")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", legend="العرض", reason="يحتاج التقويم إلى حقل تاريخ الاستحقاق.",
         options=[dict(value="list", label="قائمة", icon="list"), dict(value="board", label="لوحة", icon="board"),
                  dict(value="calendar", label="تقويم", icon="calendar")])),
]

CONTROLS = [
    dict(id="width", name="Width", default="fit", options=[
        dict(id="fit", name="Fit", m={}),
        dict(id="fill", name="Fill", m=dict(fill=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="legend", name="Visible label", m=dict(show_legend=True)),
    dict(id="icons", name="Icons", m=dict(icons=True)),
    dict(id="icon-only", name="Icons only", m=dict(icon_only=True)),
    dict(id="disabled-opt", name="One option disabled", m=dict(disabled_opt=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Options", "two to five, one chosen")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__option", "__input", {"hover": ":nth-child(2)", "active": ":nth-child(2)"})   # hover and press an option that isn't chosen
ANATOMY_DEMO = dict(show_legend=True, icons=True)
ANATOMY_BOX = "__track"
ANATOMY_SIDES = {"__legend": "top", "__track": "left", "__option": "bottom", "__input": "top", "__label": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-segmented.js composes the same way; tools/check.py compares the two."""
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
    """What render-segmented.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_RANGE = [dict(value=v, label=l) for v, l in [("d", "Day"), ("w", "Week"), ("m", "Month"), ("q", "Quarter"), ("y", "Year")]]
EDGES = [
    dict(id="long-label", title="Long labels", why="Segments share one row, so a long label squeezes the others or wraps inside its segment.",
         rule="Keep labels to one or two words. If a label needs a sentence, the choice needs radios.",
         ms=[dict(CONTENT[0]["m"], fill=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer, and a control sized to the English labels overflows.",
         rule="Size options to their text, not a fixed width. Test the longest language; below its width, switch to a select.",
         ms=[dict(CONTENT[1]["m"], show_legend=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first option sits on the right, and the arrow keys follow reading order.",
         rule="Lay the options out with flex and logical properties so dir=\"rtl\" mirrors them. Icons that point (arrows) mirror; others don't.",
         ms=[dict(CONTENT[2]["m"], icons=True)]),
    dict(id="arrow-keys", title="One tab stop, arrow keys inside", why="Each segment as its own button means three Tab presses to pass one control, and no “2 of 3”.",
         rule="Build it on radios with one name. The group is one tab stop, ← → move and choose, and screen readers count the options.",
         ms=[{}]),
    dict(id="segmented-or-tabs", title="Segmented control or tabs", why="Both look alike. Tabs swap whole panels of content; a segmented control sets a value, such as a view or a unit.",
         rule="Changing what's below to a different section: tabs (role=\"tablist\"). Changing how the same content shows or filters: a segmented control.",
         ms=[{}]),
    dict(id="segmented-or-radios", title="Segmented control or radios", why="A segmented control hides how much each option means; there's no room for a description.",
         rule="Two to five short, familiar options: segmented. Options that need a line of explanation or a price: radios.",
         ms=[dict(show_legend=True)]),
    dict(id="icon-only", title="Icons only", why="A row of icons is compact, but nobody can guess what three similar pictures mean, and a screen reader says nothing.",
         rule="Keep each name in the markup (visually hidden) and show it as a tooltip. Use icons only for well-known pairs, like list and grid.",
         ms=[dict(icon_only=True)]),
    dict(id="equal-width", title="Equal widths", why="Options sized to their text make the thumb jump in width as it moves, and short words become small targets.",
         rule="Use Fill to share the width equally where the control spans a panel or a phone screen. Keep Fit inline next to a title.",
         ms=[dict(fill=True), dict(fill=True, icons=True)]),
    dict(id="many-options", title="How many options", why="Past five, segments get too narrow to read and too small to hit.",
         rule="Two to five options. More than five, or any that may be added later, belong in a select.",
         ms=[dict(legend="Range", show_legend=True, options=_RANGE, checked="w")]),
    dict(id="narrow", title="On a phone", why="At 320px a control sized for a desktop toolbar overflows or squeezes its labels.",
         rule="Fill the width and drop the icons. If the labels still don't fit, switch to a select at that breakpoint.",
         ms=[dict(fill=True, size="l")]),
    dict(id="disabled-option", title="One option unavailable", why="A dimmed segment gives no reason, and a disabled radio can't be focused to find one.",
         rule="Say why under the control and link it with aria-describedby on the group. If it will never be available here, leave it out.",
         ms=[dict(disabled_opt=True)]),
    dict(id="applies-now", title="It applies at once", why="Switching a view is a preference, not a decision. A Save button after it, or a confirmation, slows people down.",
         rule="Apply the choice as soon as it changes and remember it for the person. Use radios in a form when the choice waits for Save.",
         ms=[dict(icons=True)]),
    dict(id="not-colour", title="Not colour alone", why="A chosen segment that differs only by hue is invisible to many colour-blind people and in grey-scale.",
         rule="The chosen segment changes fill and lightness, with a 3:1 edge or fill against the track, and its text darkens too.",
         ms=[{}]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a thumb drawn with them disappears.",
         rule="Under forced-colors: active, draw the options with forced-color-adjust: none, Canvas and ButtonText, and the chosen one in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="A thumb that slides or springs can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the choice changes at once, with no press scale; the filled segment still says which one is chosen.",
         ms=[{}]),
]

SPEC = dict(
    use=["Switching how the same content shows: list, board or calendar.",
         "Picking a unit, range or mode from two to five short options: Day, Week, Month.",
         "A compact single choice in a toolbar, a filter bar or a card header."],
    avoid=[("Switching between sections of different content", "tabs"),
           ("Options that need a description or a price", "radios"),
           ("More than five options, or a list that grows", "a select"),
           ("A single on or off setting", "a toggle")],
    anatomy=[("Group", "", "Required", "A <fieldset> with a legend; disabled on it turns off every option."),
             ("Legend", "__legend", "Required", "Names the choice. It can be visually hidden when the context names it, never removed."),
             ("Track", "__track", "Required", "Holds the options in one row."),
             ("Option", "__option", "Required", "A <label> around a hidden radio: the whole segment is the target."),
             ("Radio", "__input", "Required", "A real radio, visually hidden. All share one name."),
             ("Label", "__label", "Required", "The option's name, with an optional icon. Icons-only keeps the name in the markup.")],
    keys=[("Tab / Shift+Tab", "Moves into and out of the control. It's one stop: the chosen option."),
          ("← →", "Moves to the next or previous option and chooses it, wrapping at the ends. Swapped in right-to-left."),
          ("↑ ↓", "The same as ← and →, as in any radio group."),
          ("Space", "Chooses the focused option when nothing is chosen yet.")],
    sr=[("Group", "“View, group.” The legend is read when focus enters, even when it's visually hidden."),
        ("Option", "“Board, radio button, not checked, 2 of 3.”"),
        ("Chosen", "“List, radio button, checked, 1 of 3.”"),
        ("Icons only", "“Board, radio button, 2 of 3.” The hidden text names it; the icon is aria-hidden."),
        ("Disabled option", "“Calendar, radio button, dimmed, 3 of 3. Calendar needs a due date field on this list.”")],
    responsive=[("Touch", "Size L gives 44px segments; Fill shares the width so each one is a wide target."),
                ("Under 480px", "Fill the width and drop icons; switch to a select if the labels still don't fit."),
                ("Labels", "Stay on one line where they can; long ones wrap inside their segment rather than overflow."),
                ("Zoom 200%", "Segments grow with the text; the track never clips them."),
                ("High contrast", "Options draw as buttons and the chosen one in Highlight under forced colours.")],
    dos=[(dict(options=_RANGE + [dict(value="all", label="All time")], checked="w"), "Don't squeeze six or more options into one row.",
          dict(options=_RANGE[:3], checked="w"), "Do keep it to a few short options."),
         (dict(icon_only=True, options=[dict(value="a", label="Overview", icon="timeline"), dict(value="b", label="Details", icon="table"), dict(value="c", label="Activity", icon="list")], checked="a"),
          "Don't use icons only for options nobody can guess.",
          dict(icons=True, options=[dict(value="a", label="Overview", icon="timeline"), dict(value="b", label="Details", icon="table"), dict(value="c", label="Activity", icon="list")], checked="a"),
          "Do show the words."),
         (dict(options=CONTENT[0]["m"]["options"], checked="mine"), "Don't write sentences into segments.",
          dict(options=[dict(value="mine", label="Mine"), dict(value="team", label="Team"), dict(value="calendar", label="This week")], checked="mine"), "Do use one or two words each.")],
)
