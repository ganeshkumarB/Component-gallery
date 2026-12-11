"""Tooltips, covered end to end: one anatomy, seven looks, four placements, icon or text triggers, the trigger's
states, and the edge cases real screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-tooltip.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <span class="tip-{look} --{top|bottom|start|end}[ --arrow]" [dir]>
            <button __trigger[ __trigger--icon] type="button" aria-describedby="{uid}-tip" | aria-labelledby="{uid}-name"
                    [aria-keyshortcuts] [aria-disabled="true"]>Share | svg</button>
            <span __bubble id="{uid}-tip" role="tooltip" data-ug="tip">[<span __title>][<span __text>][<kbd __kbd>]</span>
          </span>
On a text button the tooltip adds a description; on an icon button it is the name. It shows on hover (after a
short delay) and at once on focus, stays while the pointer is over it, and holds no links or buttons. CSS alone
shows and hides it; tooltip.js adds Esc (WCAG 1.4.13).
"""
import html as _h
import re as _re

LINK = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>')
PLACES = ("top", "bottom", "start", "end")

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="dark", name="Dark", family="Dark", rules=[
        ".{c} { --_bg: var(--fg, #111318); --_fg: var(--bg, #fff); }"],
     note="The reference tooltip: the page's ink as the fill and its background as the text, so it inverts with the theme and always holds contrast."),
    dict(id="compact", name="Compact", family="Dark", rules=[
        ".{c} { --_bg: var(--fg, #111318); --_fg: var(--bg, #fff); --_r: 4px; }",
        ".{c}__bubble { padding: 4px 8px; font-size: 11px; }"],
     note="Smaller and squarer: for toolbars full of icon buttons where the tooltip is only the name."),
    dict(id="light", name="Light", family="Light", rules=[
        ".{c} { --_bg: var(--bg, #fff); --_fg: var(--fg, #111318); --_bd: var(--line, #e5e7eb); }",
        ".{c}__bubble { box-shadow: 0 6px 16px rgba(16, 24, 40, .12); }"],
     note="The page's own surface with a hairline and a soft shadow: calmer on light screens with dense content."),
    dict(id="soft", name="Soft", family="Light", rules=[
        ".{c} { --_bg: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); --_fg: var(--fg, #111318); --_bd: color-mix(in srgb, var(--accent, #2f62e8) 28%, var(--bg, #fff)); }"],
     note="A light tint of the accent with a tinted hairline: for hints that belong to the product's own voice."),
    dict(id="accent", name="Accent", family="Bold", rules=[
        ".{c} { --_bg: #2f62e8; --_fg: #fff; }"],
     note="A fixed blue (5:1 with white) for the one tip people should notice, such as a new feature; not for every button."),
    dict(id="editorial", name="Editorial", family="Light", rules=[
        ".{c} { --_bg: var(--bg, #fff); --_fg: var(--fg, #111318); --_bd: var(--fg, #111318); --_r: 0px; }",
        '.{c}__bubble { padding: 8px 12px; font-family: Georgia, "Times New Roman", serif; font-size: 13px; }'],
     note="A square ink frame and a serif: for documentation and reading tools."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        ".{c} { --_bg: #ffe14d; --_fg: #111; --_bd: #111; --_r: 0px; }",
        '.{c}__bubble { border-width: 2px; box-shadow: 3px 3px 0 #111; font-family: ui-monospace, "SF Mono", Menlo, monospace; }'],
     note="Yellow, a 2px frame and a hard shadow, in mono; the colours are fixed, so it reads the same on any page."),
]
FAMILIES = ["Dark", "Light", "Bold", "Playful"]


def look_css(L):
    c = f"tip-{L['id']}"
    a = f".{c}__bubble::after"
    lines = [
        f".{c} {{ --_bg: #111318; --_fg: #fff; --_bd: transparent; --_r: 6px; position: relative; display: inline-flex; vertical-align: middle; }}",
        f".{c}__trigger {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: 500 14px/1 inherit; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__trigger--icon {{ width: 36px; padding: 0; }}",
        f".{c}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f'.{c}__trigger[aria-disabled="true"] {{ background: var(--bg, #fff); color: var(--muted, #6b7280); border-style: dashed; cursor: not-allowed; }}',
        f".{c}__bubble {{ position: absolute; z-index: 20; box-sizing: border-box; width: max-content; max-width: 240px; padding: 6px 10px; border: 1px solid var(--_bd); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font-size: 12px; font-weight: 400; line-height: 1.4; text-align: start; white-space: normal; overflow-wrap: break-word; opacity: 0; visibility: hidden; transition: opacity .12s, visibility .12s; }}",
        f'.{c}__bubble::before {{ content: ""; position: absolute; inset: -10px; }}',
        f".{c}:hover .{c}__bubble {{ opacity: 1; visibility: visible; transition-delay: .3s; }}",
        f".{c}:focus-within .{c}__bubble {{ opacity: 1; visibility: visible; transition-delay: 0s; }}",
        f".{c}--top .{c}__bubble {{ bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); }}",
        f".{c}--bottom .{c}__bubble {{ top: calc(100% + 8px); left: 50%; transform: translateX(-50%); }}",
        f".{c}--start .{c}__bubble {{ inset-inline-end: calc(100% + 8px); top: 50%; transform: translateY(-50%); }}",
        f".{c}--end .{c}__bubble {{ inset-inline-start: calc(100% + 8px); top: 50%; transform: translateY(-50%); }}",
        # the arrow: a square on the bubble's edge, framed like the bubble, clipped to its outer half
        f'.{c}--arrow {a} {{ content: ""; position: absolute; box-sizing: border-box; width: 9px; height: 9px; border: inherit; background: inherit; transform: rotate(45deg); }}',
        f".{c}--arrow.{c}--top {a} {{ top: 100%; left: 50%; margin: -4.5px 0 0 -4.5px; clip-path: polygon(100% 0, 100% 100%, 0 100%); }}",
        f".{c}--arrow.{c}--bottom {a} {{ bottom: 100%; left: 50%; margin: 0 0 -4.5px -4.5px; clip-path: polygon(0 0, 100% 0, 0 100%); }}",
        f".{c}--arrow.{c}--start {a} {{ inset-inline-start: 100%; top: 50%; margin-block-start: -4.5px; margin-inline-start: -4.5px; clip-path: polygon(0 0, 100% 0, 100% 100%); }}",
        f".{c}--arrow.{c}--end {a} {{ inset-inline-end: 100%; top: 50%; margin-block-start: -4.5px; margin-inline-end: -4.5px; clip-path: polygon(0 0, 0 100%, 100% 100%); }}",
        f".{c}--arrow.{c}--start:dir(rtl) {a} {{ clip-path: polygon(0 0, 0 100%, 100% 100%); }}",
        f".{c}--arrow.{c}--end:dir(rtl) {a} {{ clip-path: polygon(0 0, 100% 0, 100% 100%); }}",
        f".{c}__title {{ display: block; margin-bottom: 2px; font-weight: 600; }}",
        f".{c}__kbd {{ margin-inline-start: 8px; padding: 1px 5px; border-radius: 4px; background: color-mix(in srgb, currentColor 16%, transparent); font: 500 11px/1.4 ui-monospace, Menlo, monospace; white-space: nowrap; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bubble {{ transition-property: visibility; }} }}",
        f"@media (forced-colors: active) {{ .{c}__bubble {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Share", tip="Anyone with the link can view", icon_tip="Copy link", title="Link sharing is on",
            disabled_tip="Only owners can share this file", kbd="⌘ L", keys="Meta+L")


def render(look, m, uid="share"):
    """HTML for one tooltip and its trigger. m is BASE updated with the trigger, placement, state, content and parts."""
    m = {**BASE, **m}
    c = f"tip-{look['id']}"
    place = m.get("place") or "top"
    icon, dis = m.get("trigger") == "icon", bool(m.get("disabled"))
    mods = f" {c}--{place}"
    if m.get("arrow"):
        mods += f" {c}--arrow"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    tid = f"{uid}-tip"
    t = [f'class="{c}__trigger{f" {c}__trigger--icon" if icon else ""}"', 'type="button"',
         f'aria-labelledby="{uid}-name"' if icon else f'aria-describedby="{tid}"']
    kbd = bool(m.get("kbd_on")) and not dis
    if kbd:
        t.append(f'aria-keyshortcuts="{m["keys"]}"')
    if dis:
        t.append('aria-disabled="true"')
    text = m["disabled_tip"] if dis else (m["icon_tip"] if icon else m["tip"])
    bubble = ""
    if m.get("title_on") and not icon and not dis:
        bubble += f'<span class="{c}__title">{_h.escape(m["title"])}</span>'
    name_id = f' id="{uid}-name"' if icon else ""
    bubble += f'<span class="{c}__text"{name_id}>{_h.escape(text)}</span>'
    if kbd:
        bubble += f'<kbd class="{c}__kbd" aria-hidden="true">{_h.escape(m["kbd"])}</kbd>'
    trig = LINK if icon else _h.escape(m["label"])
    return (f'<span {" ".join(attrs)}>\n  <button {" ".join(t)}>{trig}</button>\n'
            f'  <span class="{c}__bubble" id="{tid}" role="tooltip" data-ug="tip">{bubble}</span>\n</span>')


def named(html):
    """The trigger has a name: its own text, or the tooltip it points at."""
    m = _re.search(r'<button [^>]*>(.*?)</button>', html, _re.S)
    return m is not None and (bool(_re.sub(r"<[^>]+>", "", m.group(1)).strip()) or "aria-labelledby=" in m.group(0)) and 'role="tooltip"' in html


REQUIRED_CSS = ("--top ", "--bottom ", "--start ", "--end ", "--arrow", "__trigger--icon", 'aria-disabled="true"', "__title", "__kbd",
                ":hover .", ":focus-within .", "transition-delay", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", force="hover", m={}),
    dict(id="focus", name="Focus", force="focus", m={}),
    dict(id="disabled", name="Disabled trigger", m=dict(disabled=True)),
]
PARITY_STATES = ("default", "disabled")

CONTENT = [
    dict(id="long", name="Long text", m=dict(tip="Anyone with the link can view and comment, including people outside your workspace. Turn this off in Settings.",
         icon_tip="Copy a link to this file to the clipboard", title="Link sharing is on for everyone")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Freigeben", tip="Alle Personen mit dem Link können die Datei ansehen",
         icon_tip="Link kopieren", title="Freigabe per Link ist aktiv", disabled_tip="Nur Eigentümer können diese Datei freigeben")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="مشاركة", tip="يمكن لأي شخص لديه الرابط العرض",
         icon_tip="نسخ الرابط", title="المشاركة بالرابط مفعّلة", disabled_tip="يمكن للمالكين فقط مشاركة هذا الملف")),
]

CONTROLS = [
    dict(id="trigger", name="Trigger", default="text", options=[
        dict(id="text", name="Text button", m={}),
        dict(id="icon", name="Icon button", m=dict(trigger="icon"))]),
    dict(id="place", name="Placement", default="top", options=[
        dict(id="top", name="Top", m={}),
        dict(id="bottom", name="Bottom", m=dict(place="bottom")),
        dict(id="start", name="Start", m=dict(place="start")),
        dict(id="end", name="End", m=dict(place="end"))]),
]

PARTS = [
    dict(id="arrow", name="Arrow", m=dict(arrow=True), on=True),
    dict(id="title", name="Title", m=dict(title_on=True)),
    dict(id="kbd", name="Shortcut", m=dict(kbd_on=True)),
]

JS = dict(file="tooltip.js", parts=["*"], required=True, note="Closing on Esc (WCAG 1.4.13) needs", facts="closes it on Esc and links the description")

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Trigger", "a real button, named")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(arrow=True, title_on=True, kbd_on=True, place="bottom")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__trigger": "left", "__bubble": "right", "__title": "right", "__kbd": "right"}
ANATOMY_PICK = {}
INLINE = True  # a tooltip sizes to its trigger: centre it on the canvas


def tile(L):
    """The look tile: a bubble with a grey bar and its arrow, drawn inert."""
    c = f"tip-{L['id']}"
    return f'<span class="{c} {c}--bottom {c}--arrow lk__tip"><span class="{c}__bubble"><span class="lk__bar"></span></span></span>'


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-tooltip.js composes the same way; tools/check.py compares the two."""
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
    """What render-tooltip.js needs to render exactly as render() does."""
    return dict(base=BASE, link=LINK,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long text", why="A tooltip on one line runs off the screen; one cut with an ellipsis hides the part people needed.",
         rule="Wrap at about 240px and never truncate. If it needs more than two lines, it belongs on the page.",
         ms=[dict(CONTENT[0]["m"], arrow=True)]),
    dict(id="translation", title="30% longer when translated", why="German tips run 30–40% longer and wrap where the English one didn't.",
         rule="Let the bubble wrap and test the placement with the longest language.",
         ms=[dict(CONTENT[1]["m"], arrow=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew start and end swap sides, and so does the arrow.",
         rule="Place it with logical properties (start, end) so it mirrors with the page.",
         ms=[dict(CONTENT[2]["m"], arrow=True, place="end")]),
    dict(id="icon-name", title="Icon buttons", why="An icon button with only a tooltip and no name is read as “button” and nothing else.",
         rule="Point aria-labelledby at the tooltip's text so the tooltip is the name.",
         ms=[dict(trigger="icon", arrow=True)]),
    dict(id="no-title", title="Not the title attribute", why="title tooltips never show on focus or touch, can't be styled and appear after a long, fixed delay.",
         rule="Use a real tooltip element shown on hover and focus.",
         ms=[dict(arrow=True)]),
    dict(id="description", title="Add, don't repeat", why="A tooltip that says the button's label again is read twice and tells sighted people nothing.",
         rule="On a text button the tooltip adds what the label doesn't say, linked with aria-describedby.",
         ms=[dict(arrow=True)]),
    dict(id="hoverable", title="Hoverable and dismissible", why="A tooltip that vanishes when the pointer moves onto it can't be read at 200% zoom (WCAG 1.4.13).",
         rule="Keep it open while the pointer is over the trigger or the bubble, and close it on Esc without moving focus.",
         ms=[dict(arrow=True, place="bottom")]),
    dict(id="disabled", title="Disabled buttons", why="A disabled button gets no hover or focus, so the tooltip explaining why it's off never shows.",
         rule="Use aria-disabled=\"true\" instead of disabled: it stays focusable, and the tooltip says what would turn it on.",
         ms=[dict(disabled=True, arrow=True)]),
    dict(id="touch", title="Touch screens", why="There's no hover on a phone, so a tooltip-only explanation is never seen.",
         rule="Never put essential information only in a tooltip. Show it on the page, or use a toggletip people tap.",
         ms=[dict(trigger="icon", arrow=True)]),
    dict(id="placement", title="Near the edges", why="A tooltip above a button in the top bar opens off the screen.",
         rule="Pick the placement from where the trigger lives: below in top bars, to the end in sidebars. Flip it with the Popover API or anchor positioning.",
         ms=[dict(arrow=True, place="bottom"), dict(trigger="icon", arrow=True, place="end")]),
    dict(id="no-links", title="Nothing interactive inside", why="Links and buttons in a tooltip can't be reached: it closes as focus moves toward it.",
         rule="Text only. For links, buttons or forms use a popover (see the patterns).",
         ms=[dict(arrow=True, title_on=True)]),
    dict(id="shortcut", title="Keyboard shortcuts", why="Shortcuts that are only in the docs never get learnt.",
         rule="Show the shortcut in the tooltip, hide the keycap from screen readers and set aria-keyshortcuts on the button.",
         ms=[dict(arrow=True, kbd_on=True), dict(trigger="icon", arrow=True, kbd_on=True)]),
    dict(id="delay", title="Delay", why="Tooltips that open at once flicker across a toolbar as the pointer passes.",
         rule="Wait about 300ms on hover, show at once on focus, and hide at once.",
         ms=[dict(trigger="icon", arrow=True, place="bottom")]),
    dict(id="clipped", title="Clipped by its container", why="A card or table with overflow: hidden cuts the tooltip off at its edge.",
         rule="Render it in the top layer (the Popover API) or outside the clipping container.",
         ms=[dict(arrow=True, place="bottom")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the fill, so the text floats with no edge.",
         rule="Under forced-colors: active give the bubble a CanvasText border.",
         ms=[dict(arrow=True)]),
]

SPEC = dict(
    use=["Naming an icon button: Copy link, Delete, Settings.",
         "A short hint a frequent user doesn't need but a new one might.",
         "A keyboard shortcut next to the action it triggers."],
    avoid=[("Essential information", "text on the page"),
           ("Links, buttons or a form", "a popover (a non-modal dialog)"),
           ("Errors and validation", "an inline message under the field"),
           ("Long explanations", "a help panel or docs link")],
    anatomy=[("Trigger", "__trigger", "Required", "A real button; on icon buttons the tooltip is its name."),
             ("Bubble", "__bubble", "Required", "role=\"tooltip\", shown on hover and focus, text only."),
             ("Title", "__title", "Optional", "A short bold line for richer hints; still text only."),
             ("Shortcut", "__kbd", "Optional", "A keycap, hidden from screen readers; aria-keyshortcuts says it.")],
    keys=[("Tab", "Focuses the trigger and shows the tooltip at once."),
          ("Esc", "Hides the tooltip; focus stays on the trigger (tooltip.js)."),
          ("Enter / Space", "Presses the trigger; the tooltip does nothing itself.")],
    sr=[("Text button", "“Share, button, Anyone with the link can view”."),
        ("Icon button", "“Copy link, button”."),
        ("With a shortcut", "“Share, button, Meta+L”."),
        ("Disabled trigger", "“Share, button, dimmed, Only owners can share this file”.")],
    responsive=[("Width", "As wide as its text up to 240px, then it wraps."),
                ("Touch", "No hover: anything important is also on the page."),
                ("Zoom 200%", "It stays open while the pointer moves onto it."),
                ("High contrast", "A CanvasText border keeps its edge.")],
    dos=[(dict(tip="Share"), "Don't repeat the label.",
          dict(), "Do add what the label doesn't say."),
         (dict(tip=CONTENT[0]["m"]["tip"] + " Links expire after 30 days unless you renew them."), "Don't write paragraphs.",
          dict(), "Do keep it to a line or two."),
         (dict(disabled=True, disabled_tip="Disabled"), "Don't just say it's disabled.",
          dict(disabled=True), "Do say what would turn it on."),
         (dict(tip="Press Command and L to share"), "Don't spell shortcuts out in a sentence.",
          dict(kbd_on=True), "Do show the keys.")],
)
