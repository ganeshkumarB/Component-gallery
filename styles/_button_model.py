"""Buttons, covered end to end: one anatomy, eight looks, three tones, three sizes, every state and the
edge cases real products hit. Rendered by render() here and, in the browser, by src/assets/js/render-button.js
(a line-for-line port; tools/check.py compares the two).

Anatomy:  <button class="btn-{look}[ --tone][ --size][ --block][ --icon-only][ --loading]">
            [__icon] __label [__count] [__arrow] [__spin]
          </button>
          [__why: the reason an unavailable button can't be used, linked with aria-describedby]

Tone and size are modifiers, so every look works in every tone and size. A look sets the private
properties --_t (the tone colour), --_on (text on it) and --_ink (tone-coloured text on the page).
"""
import html as _h
import re as _re

DANGER = "#b42318"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "more": '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    "trash": '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# Hover and pressed never apply to a button that can't be used
NOT = ':not(:disabled):not([aria-disabled="true"])'

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the neutral tone, when the look has its own. box: the resting look. hover / active / focus: what changes.
LOOKS = [
    dict(id="solid", name="Solid", family="Solid", radius="10px",
         box="background: var(--_t); color: var(--_on); box-shadow: var(--lift, 0 0 #0000), var(--raise, 0 0 #0000);",
         hover="background: color-mix(in srgb, var(--_t) 86%, var(--_to, var(--bg, #fff)));",
         active="background: color-mix(in srgb, var(--_t) 74%, var(--_to, var(--bg, #fff)));",
         note="The primary action. Neutral reads as ink on light and as paper on dark; use one Solid accent button per view."),
    dict(id="soft", name="Soft", family="Soft", radius="10px",
         box="background: color-mix(in srgb, var(--_t) 10%, transparent); color: var(--_ink);",
         hover="background: color-mix(in srgb, var(--_t) 16%, transparent);",
         active="background: color-mix(in srgb, var(--_t) 24%, transparent);",
         note="A tinted secondary action. The label carries the contrast (4.5:1 on light and dark); the tint only groups it."),
    dict(id="outline", name="Outline", family="Outline", radius="10px",
         box="border: 1px solid color-mix(in srgb, var(--_t) 55%, var(--muted, #666e7b)); background: var(--bg, #fff); color: var(--_ink); box-shadow: var(--lift, 0 0 #0000), 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--_ink); background: color-mix(in srgb, var(--_t) 6%, var(--bg, #fff));",
         active="background: color-mix(in srgb, var(--_t) 12%, var(--bg, #fff));",
         note="The everyday secondary button: Cancel, Export, Edit. Sits beside a Solid button without competing with it."),
    dict(id="ghost", name="Ghost", family="Ghost", radius="10px",
         box="background: transparent; color: var(--_ink);",
         hover="background: color-mix(in srgb, var(--_t) 8%, transparent);",
         active="background: color-mix(in srgb, var(--_t) 14%, transparent);",
         note="No box until hovered: toolbars, table rows and dense headers where many actions sit together."),
    dict(id="pill", name="Pill", family="Rounded", radius="999px", pad=20,
         box="background: var(--_t); color: var(--_on); box-shadow: var(--lift, 0 0 #0000), var(--raise, 0 0 #0000);",
         hover="background: color-mix(in srgb, var(--_t) 88%, var(--bg, #fff)); box-shadow: 0 6px 14px -8px var(--_t); transform: translateY(-1px);",
         active="background: color-mix(in srgb, var(--_t) 78%, var(--bg, #fff)); box-shadow: none; transform: none;",
         note="Friendly and marketing-led: invitations, onboarding, empty states. Lifts 1px on hover; still under reduced motion."),
    dict(id="mono", name="Mono", family="Developer", radius="6px", mono=True,
         box="background: var(--_t); color: var(--_on); box-shadow: var(--lift, 0 0 #0000), var(--raise, 0 0 #0000);",
         hover="background: color-mix(in srgb, var(--_t) 84%, var(--_to, var(--bg, #fff)));",
         active="background: color-mix(in srgb, var(--_t) 72%, var(--_to, var(--bg, #fff)));",
         note="Monospace capitals for developer tools and admin consoles: Export CSV, Run, Deploy."),
    dict(id="brutalist", name="Brutalist", family="Depth", radius="0", vars="--_t: #ffd60a; --_on: #111318; --_ink: #111318;",
         box="border: 2px solid var(--fg, #111318); background: var(--_t); color: var(--_on); box-shadow: 4px 4px 0 var(--fg, #111318); font-weight: 700;",
         hover="box-shadow: 2px 2px 0 var(--fg, #111318); transform: translate(2px, 2px);",
         active="box-shadow: 0 0 0 var(--fg, #111318); transform: translate(4px, 4px);",
         focus="outline-offset: 4px;",
         note="A hard shadow that presses in on hover. Loud on purpose: one per screen, for campaigns and playful products."),
    dict(id="bevel", name="Bevel", family="Depth", radius="0", mono=True, vars="--_t: #d4d0c8; --_on: #111318; --_ink: #111318;",
         box="border: 2px solid; border-color: rgb(255 255 255 / .8) rgb(0 0 0 / .55) rgb(0 0 0 / .55) rgb(255 255 255 / .8); background: var(--_t); color: var(--_on); box-shadow: 0 0 0 1px #111318;",
         hover="background: color-mix(in srgb, var(--_t) 92%, #fff);",
         active="border-color: rgb(0 0 0 / .55) rgb(255 255 255 / .8) rgb(255 255 255 / .8) rgb(0 0 0 / .55);",
         note="Raised edges that invert when pressed, in the classic desktop tradition. For retro themes and internal tools with character."),
]
FAMILIES = ["Solid", "Soft", "Outline", "Ghost", "Rounded", "Developer", "Depth"]


def look_css(L):
    c = f"btn-{L['id']}"
    pad = L.get("pad", 16)
    font = ('font: 600 12px/20px ui-monospace, SFMono-Regular, Menlo, monospace; letter-spacing: .06em; text-transform: uppercase;'
            if L.get("mono") else "font: inherit; font-size: 14px; font-weight: 600; line-height: 20px; letter-spacing: -.01em;")
    off = f'.{c}:disabled, .{c}[aria-disabled="true"]'
    lines = [
        f".{c} {{ --_t: var(--fg, #111318); --_on: var(--bg, #fff); --_ink: color-mix(in srgb, var(--_t) 65%, var(--fg, #111318)); {L.get('vars', '')} position: relative; box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 40px; padding: 8px {pad}px; border: 0; border-radius: {L['radius']}; {font} text-align: center; text-decoration: none; overflow-wrap: anywhere; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s, border-color .15s, box-shadow .15s, color .15s, transform .15s; {L['box']} }}",
        # tones: the private properties every look reads
        f".{c}--accent {{ --_t: var(--accent, #2f62e8); --_on: var(--on-accent, #fff); --_ink: color-mix(in srgb, var(--accent, #2f62e8) 65%, var(--fg, #111318)); }}",
        f".{c}--danger {{ --_t: {DANGER}; --_on: #fff; --_to: #111318; --_ink: color-mix(in srgb, {DANGER} 65%, var(--fg, #111318)); }}",  # --_to: white words, so its hover and press go darker, never paler
        f".{c}:hover{NOT} {{ {L['hover']} }}",
        f".{c}:active{NOT} {{ {L['active']} }}",
        f".{c}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; {L.get('focus', '')} }}",
        # sizes: M is the default; L clears the 44px touch target
        f".{c}--s {{ min-height: 32px; padding: 6px {pad - 4}px; gap: 6px; font-size: 13px; }}",
        f".{c}--l {{ min-height: 48px; padding: 12px {pad + 4}px; gap: 10px; font-size: 16px; }}",
        f".{c}--block {{ display: flex; width: 100%; }}",
        f".{c}--icon-only {{ width: 40px; padding: 0; }}",
        f".{c}--icon-only.{c}--s {{ width: 32px; }}",
        f".{c}--icon-only.{c}--l {{ width: 48px; }}",
        # parts
        f".{c}__icon, .{c}__arrow {{ flex: none; display: grid; place-items: center; }}",
        f".{c}__arrow {{ transition: translate .15s; }}",
        f".{c}:hover{NOT} .{c}__arrow {{ translate: 2px 0; }}",
        f".{c}:dir(rtl) .{c}__arrow svg {{ transform: scaleX(-1); }}",
        f".{c}:dir(rtl):hover{NOT} .{c}__arrow {{ translate: -2px 0; }}",
        f".{c}__count {{ flex: none; min-width: 20px; padding: 0 6px; box-sizing: border-box; border-radius: 999px; background: color-mix(in srgb, currentColor 16%, transparent); font-size: 12px; font-weight: 600; line-height: 20px; font-variant-numeric: tabular-nums; letter-spacing: 0; }}",
        f".{c}__wrap {{ display: inline-grid; justify-items: start; gap: 8px; }}",
        f".{c}__why {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; text-transform: none; letter-spacing: 0; }}",
        # disabled: unavailable for now. aria-disabled keeps it focusable, so a reason can be found
        f".{c}:disabled, .{c}[aria-disabled=\"true\"]:not(.{c}--loading) {{ opacity: .45; cursor: not-allowed; }}",
        # loading: same width, content hidden but still read (it keeps the name), spinner on top
        f".{c}--loading {{ cursor: progress; }}",
        f".{c}--loading > :not(.{c}__spin) {{ opacity: 0; }}",
        f".{c}__spin {{ position: absolute; inset: 0; box-sizing: border-box; width: 16px; height: 16px; margin: auto; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}, .{c}__arrow {{ transition: none; }} .{c}:hover{NOT}, .{c}:active{NOT} {{ transform: none; }} .{c}:hover{NOT} .{c}__arrow {{ translate: none; }} .{c}__spin {{ animation: none; border-right-color: currentColor; opacity: .6; }} }}",
        # forced colours (Windows high contrast): a visible edge, a Highlight focus ring, GrayText when off
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid ButtonText; }} .{c}:focus-visible {{ outline: 2px solid Highlight; }} {off} {{ border-color: GrayText; color: GrayText; opacity: 1; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Publish changes")


def render(look, m, uid="publish"):
    """HTML for one look in one state. m is BASE updated with the tone, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"btn-{look['id']}"
    mods = ""
    if m.get("tone"):
        mods += f" {c}--{m['tone']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("block"):
        mods += f" {c}--block"
    if m.get("icon_only"):
        mods += f" {c}--icon-only"
    if m.get("loading"):
        mods += f" {c}--loading"
    tag = "a" if m.get("href") else "button"
    attrs = [f'class="{c}{mods}"']
    attrs.append(f'href="{_h.escape(m["href"])}"' if tag == "a" else f'type="{m.get("type", "button")}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("icon_only"):
        attrs.append(f'aria-label="{_h.escape(m["label"])}"')
    if m.get("disabled") and tag == "button":
        attrs.append("disabled")
    if m.get("loading") or m.get("unavailable"):
        attrs.append('aria-disabled="true"')
    if m.get("why"):
        attrs.append(f'aria-describedby="{uid}-why"')
    inner = []
    if m.get("icon_only"):
        inner.append(f'<span class="{c}__icon">{icon(m.get("icon") or "more")}</span>')
    else:
        if m.get("icon"):
            inner.append(f'<span class="{c}__icon">{icon(m["icon"])}</span>')
        inner.append(f'<span class="{c}__label">{_h.escape(m["label"])}</span>')
        if m.get("count"):
            inner.append(f'<span class="{c}__count">{m["count"]}</span>')
        if m.get("arrow"):
            inner.append(f'<span class="{c}__arrow">{icon("arrow")}</span>')
    if m.get("loading"):
        inner.append(f'<span class="{c}__spin" aria-hidden="true"></span>')
    out = [f'<{tag} {" ".join(attrs)}>'] + [f"  {x}" for x in inner] + [f"</{tag}>"]
    if m.get("why"):
        out = [f'<div class="{c}__wrap">'] + [f"  {x}" for x in out] + [f'  <p class="{c}__why" id="{uid}-why">{_h.escape(m["why"])}</p>', "</div>"]
    return "\n".join(out)


def named(html):
    """Every rendered button has an accessible name: a visible label or an aria-label."""
    return 'aria-label="' in html or bool(_re.search(r'__label">[^<]+<', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", 'aria-disabled="true"', "--loading", "__spin", "focus-visible", ":hover", ":active",
                "--accent", "--danger", "--s ", "--l ", "--block", "--icon-only", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "loading")

CONTENT = [
    dict(id="long", name="Long label", m=dict(label="Publish changes to every workspace and notify members")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Änderungen veröffentlichen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="نشر التغييرات")),
    dict(id="icon-only", name="Icon only", m=dict(icon_only=True, label="More actions", icon="more")),
]

# Panel controls: each option is a model update, applied after content and before state
CONTROLS = [
    dict(id="tone", name="Tone", default="neutral", options=[
        dict(id="neutral", name="Neutral", m={}),
        dict(id="accent", name="Accent", m=dict(tone="accent")),
        dict(id="danger", name="Destructive", m=dict(tone="danger"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icon", name="Leading icon", m=dict(icon="send")),
    dict(id="arrow", name="Trailing arrow", m=dict(arrow=True)),
    dict(id="count", name="Count", m=dict(count=3)),
    dict(id="block", name="Full width", m=dict(block=True)),
]

# Page settings read by tools/complete.py
INLINE = True                 # the root is the box: centre it on the canvas, don't stretch it
WIDTH_LABEL = "Container width"
LOCKED = ("Label", "or aria-label")
ANATOMY_DEMO = dict(icon="send", count=3, arrow=True)
ANATOMY_BOX = ""              # pins for inner parts sit above the root
ANATOMY_SIDES = {"": "left"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-button.js composes the same way; tools/check.py compares the two."""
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
    """What render-button.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long label in a narrow space", why="Labels grow once legal and product have reviewed them, and side panels are narrow.",
         rule="Let the label wrap onto two lines and keep the padding. Never truncate an action: people can't act on what they can't read.",
         ms=[dict(label="Publish changes to every workspace", width=200)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish labels run 30–40% longer than English; fixed-width buttons break first.",
         rule="Size buttons to their content, never to the English label. Give rows of buttons room to wrap.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="Arabic, Hebrew and Persian readers expect the icon order and arrows mirrored.",
         rule="dir=\"rtl\" flips the order for free. Arrows and chevrons mirror; icons that don't point (send, plus, trash) stay as they are.",
         ms=[dict(dir="rtl", label="نشر التغييرات", arrow=True)]),
    dict(id="icon-only", title="Icon only", why="An icon without a name is announced as just “button”.",
         rule="Give it an aria-label that names the action, a tooltip for sighted users, and keep it 40px or larger.",
         ms=[CONTENT[3]["m"]]),
    dict(id="loading-width", title="Loading keeps its width", why="A button that shrinks to a spinner moves everything beside it and the next click lands on the wrong thing.",
         rule="Hide the content with opacity, not display: the width stays and the label is still read. Put the spinner on top.",
         ms=[{}, dict(loading=True)]),
    dict(id="double-submit", title="Double clicks and slow networks", why="People click again when nothing seems to happen, and pay or post twice.",
         rule="On the first click set aria-disabled and the loading state, and ignore clicks until the request ends. Re-enable it and say what failed on error.",
         ms=[dict(loading=True, label="Pay $480")]),
    dict(id="disabled-why", title="Disabled vs. unavailable", why="A disabled button can't be focused, so screen-reader and keyboard users never learn why it is off.",
         rule="Use disabled only when the reason is obvious. Otherwise keep it focusable with aria-disabled=\"true\" and link the reason with aria-describedby.",
         ms=[dict(disabled=True), dict(unavailable=True, why="Add a title before publishing.")]),
    dict(id="destructive", title="Destructive actions", why="Delete and Remove are clicked by habit; red alone doesn't stop anyone.",
         rule="Name what goes (Delete workspace, not Delete), then confirm in a dialog that repeats the name, or offer undo.",
         ms=[dict(tone="danger", label="Delete workspace", icon="trash")]),
    dict(id="link-vs-button", title="Link or button", why="A button that navigates breaks open-in-new-tab, history and what screen readers announce.",
         rule="Going somewhere is a link (<a href>) even when it looks like a button. Doing something on this page is a <button>.",
         ms=[dict(href="#billing", label="View billing", arrow=True)]),
    dict(id="form-submit", title="Inside a form", why="A <button> in a form submits it by default, so a Cancel or Add row button posts the form.",
         rule="Always set type: submit for the one that sends the form, button for everything else.",
         ms=[dict(type="submit", label="Save changes")]),
    dict(id="hierarchy", title="One primary per view", why="Two equally loud buttons make people stop and compare instead of acting.",
         rule="Give the main action the accent tone. In a loud look like Solid, move the others to a quieter one (Outline, Ghost). The primary goes last in a row and first when stacked.",
         ms=[dict(label="Save draft"), dict(tone="accent", label="Publish")]),
    dict(id="touch", title="Touch targets", why="Fingers need about 44px; a 32px button gets missed or hits its neighbour.",
         rule="Use L (48px) on touch screens, or pad the hit area of an S button to 44px without growing the visible box.",
         ms=[dict(size="s", label="Edit"), dict(size="l", label="Edit")]),
    dict(id="full-width", title="Full width on phones", why="A small button at the edge of a phone screen is hard to reach and easy to miss.",
         rule="Primary actions in forms and sheets go full width under 480px. Keep inline buttons inline on wider screens.",
         ms=[dict(block=True, tone="accent", label="Continue", width=200)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a filled button becomes plain text.",
         rule="Give every look a ButtonText border and a Highlight focus ring under forced-colors: active; disabled turns GrayText.",
         ms=[dict(tone="accent")]),
    dict(id="reduced-motion", title="Reduced motion", why="Lifts, nudges and spinning can cause discomfort for people with vestibular disorders.",
         rule="Under prefers-reduced-motion, drop the hover movement and stop the spinner; the busy state still shows.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["Actions on this page: save, publish, invite, delete.",
         "Submitting a form, with one primary button.",
         "Opening a dialog, menu or panel."],
    avoid=[("Going to another page", "a link, styled as a button if it must look like one"),
           ("On/off settings", "a toggle"),
           ("Choosing one of a few options", "a segmented control or radios"),
           ("Five or more actions in a row", "two or three buttons and a menu")],
    anatomy=[("Container", "", "Required", "The real <button>: fill, border, focus ring and every state."),
             ("Leading icon", "__icon", "Optional", "Reinforces the action. Decorative: aria-hidden."),
             ("Label", "__label", "Required", "A verb that says what happens: Publish changes, not OK."),
             ("Count", "__count", "Optional", "How many items the action affects."),
             ("Trailing arrow", "__arrow", "Optional", "Moves on to a next step. Mirrors in right-to-left.")],
    keys=[("Tab / Shift+Tab", "Moves to and from the button. Disabled buttons are skipped; aria-disabled ones are not."),
          ("Enter", "Activates a button or a link."),
          ("Space", "Activates a button on release. Links ignore Space."),
          ("Esc", "Not handled by the button; the dialog or menu it opened closes and returns focus to it.")],
    sr=[("Default", "“Publish changes, button.”"),
        ("Icon only", "“More actions, button.” The name comes from aria-label."),
        ("Disabled", "“Publish changes, button, dimmed.” Often skipped when tabbing."),
        ("Unavailable", "“Publish changes, button, dimmed. Add a title before publishing.”"),
        ("Loading", "The label stays in the button. Announce “Publishing…” and the result in a polite live region."),
        ("Link", "“View billing, link.” It says where it goes.")],
    responsive=[("Touch", "Use size L (48px), or keep a 44px hit area around smaller buttons."),
                ("Under 480px", "Primary actions in forms and sheets go full width; rows of buttons stack with the primary on top."),
                ("Labels", "Wrap rather than truncate; never fix the width to the English label."),
                ("Right to left", "Arrows and chevrons mirror; icons that don't point stay."),
                ("High contrast", "In Windows forced colours the button gets a ButtonText border and focus uses Highlight.")],
    dos=[(dict(label="Click here"), "Don't use vague labels. People scan buttons, not the text around them.",
          {}, "Do start with a verb that says what happens."),
         (dict(disabled=True), "Don't disable without saying why: a disabled button can't be focused, so the reason is never found.",
          dict(unavailable=True, why="Add a title before publishing."), "Do keep it focusable with aria-disabled and say what's missing."),
         (dict(tone="danger", label="Delete"), "Don't leave a destructive action unnamed.",
          dict(tone="danger", label="Delete workspace", icon="trash"), "Do name what will be deleted, then confirm it."),
         (dict(label="Saving…", disabled=True), "Don't relabel and disable while saving: focus is lost and the width jumps.",
          dict(loading=True), "Do keep the label and the width, and show a spinner.")],
)
