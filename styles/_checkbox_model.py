"""Checkboxes and radios, covered end to end: one group anatomy drawn as checkboxes or radios, seven looks,
three sizes, every state and the edge cases real forms hit. Rendered by render() here and, in the browser,
by src/assets/js/render-checkbox.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <fieldset class="check-{look}[ --radio][ --size][ --end][ --cols]">
            <legend __legend>   [<p __hint>]
            <div __list>
              <label __option[ __option--all]> <input __input> <span __text> __label [__desc] </span> </label> …
            </div>
            [<p __msg>]  the error, linked to the group
          </fieldset>
The input stays a real checkbox or radio (appearance: none draws the box), so Space, arrow keys,
forms and screen readers work with no script. The mixed state needs script: checkbox.js.
"""
import html as _h
import re as _re

ERR = "#e5484d"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, size=14):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: private properties (--_tick: the mark's colour). box: the resting box. on: the box when checked or mixed.
# hover: the box under the pointer. extra: further rules, with {c} for the look's class.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic", radius="4px",
         on="border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8);",
         hover="border-color: var(--fg, #111318);",
         note="The baseline: an 18px box that fills with the accent when checked. The resting border uses --muted, so the box passes 3:1 on light and dark."),
    dict(id="rounded", name="Rounded", family="Classic", radius="6px", vars="--_tick: var(--accent, #2f62e8);",
         on="border-color: var(--accent, #2f62e8);",
         hover="border-color: var(--fg, #111318);",
         note="Stays outlined when checked; the accent mark does the work. Quieter in dense forms with many checked boxes."),
    dict(id="ink", name="Ink", family="Filled", radius="4px", vars="--_tick: var(--bg, #fff);",
         on="border-color: var(--fg, #111318); background: var(--fg, #111318);",
         hover="border-color: var(--fg, #111318);",
         note="No accent at all: for products that keep the brand colour for primary actions."),
    dict(id="soft", name="Soft row", family="Filled", radius="4px",
         on="border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8);",
         hover="border-color: var(--fg, #111318);",
         extra=[".{c}__option { padding: 6px 10px; border-radius: 6px; transition: background-color .15s; }",
                ".{c}__option:hover:not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled)) { background: var(--bg-2, #f4f5f7); }",
                ".{c}__option:has(.{c}__input:disabled) { background: transparent; }",
                ".{c}__option:has(.{c}__input:checked) { background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); }"],
         note="The whole row tints when checked, so a scan down a long filter list reads state without looking at the boxes."),
    dict(id="circle", name="Circle", family="Filled", radius="50%",
         on="border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8);",
         hover="border-color: var(--fg, #111318);",
         note="Reads as done rather than selected: onboarding steps and task completion. As a radio it matches Classic."),
    dict(id="brutalist", name="Brutalist", family="Playful", radius="0", vars="--_tick: #111318;",
         box="border: 2px solid var(--fg, #111318); box-shadow: 2px 2px 0 var(--fg, #111318);",
         on="border-color: var(--fg, #111318); background: #ffd60a;",
         hover="box-shadow: 3px 3px 0 var(--fg, #111318);",
         note="Hard shadow, zero radius and a yellow fill. Loud on purpose: campaigns, playful products, one group per screen."),
    dict(id="card", name="Card", family="Card", radius="4px",
         on="border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8);",
         hover="border-color: var(--fg, #111318);",
         extra=[".{c}__list { gap: 8px; }",
                ".{c}__option { padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); transition: border-color .15s, box-shadow .15s, background-color .15s; }",
                ".{c}__option:hover:not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled)) { border-color: var(--muted, #6b7280); }",
                ".{c}__option:has(.{c}__input:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 4%, var(--bg, #fff)); }",
                ".{c}__option:has(.{c}__input:disabled) { border-color: var(--line, #e5e7eb); box-shadow: none; background: var(--bg-2, #f4f5f7); }",
                ".{c}__list:has(.{c}__option--all) > .{c}__option:not(.{c}__option--all) { padding-inline-start: 14px; margin-inline-start: 28px; }"],
         note="Each option is a card, for plans, roles and choices with a line of explanation. The whole card is the label."),
]
FAMILIES = ["Classic", "Filled", "Playful", "Card"]


def look_css(L):
    c = f"check-{L['id']}"
    lines = [
        f".{c} {{ --_tick: var(--on-accent, #fff); {L.get('vars', '')} min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__legend {{ float: left; width: 100%; margin: 0 0 8px; padding: 0; font-size: 13px; font-weight: 600; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__legend + * {{ clear: both; }}",
        f".{c}__hint {{ margin: 0 0 8px; color: var(--muted, #6b7280); font-size: 12px; line-height: 16px; }}",
        f".{c}__list {{ display: grid; gap: 2px; }}",
        # the whole row is the label: no dead gap between box and text
        f".{c}__option {{ display: flex; align-items: flex-start; gap: 10px; padding: 5px 0; cursor: pointer; }}",
        f".{c}__input {{ -webkit-appearance: none; appearance: none; flex: none; box-sizing: border-box; display: grid; place-content: center; width: 18px; height: 18px; margin: 1px 0 0; border: 1.5px solid var(--muted, #6b7280); border-radius: {L['radius']}; background: var(--bg, #fff); cursor: inherit; transition: background-color .12s, border-color .12s, box-shadow .12s, transform .12s; {L.get('box', '')} }}",
        f".{c}__input::before {{ content: \"\"; box-sizing: border-box; width: 6px; height: 10px; margin-top: -2px; border: solid var(--_tick); border-width: 0 2px 2px 0; transform: rotate(45deg) scale(0); transition: transform .12s ease-out; }}",
        f".{c}__input:checked {{ {L['on']} }}",
        f".{c}__input:checked::before {{ transform: rotate(45deg) scale(1); }}",
        # mixed: set by script (input.indeterminate); data-mixed is the same look before the script runs
        f".{c}__input[type=\"checkbox\"]:indeterminate, .{c}__input[data-mixed] {{ {L['on']} }}",
        f".{c}__input[type=\"checkbox\"]:indeterminate::before, .{c}__input[data-mixed]::before {{ width: 8px; height: 0; margin: 0; border-width: 0 0 2px; transform: none; }}",
        # radio: a circle with a dot
        f".{c}--radio .{c}__input {{ border-radius: 50%; }}",
        f".{c}--radio .{c}__input::before {{ width: 8px; height: 8px; margin: 0; border: 0; border-radius: 50%; background: var(--_tick); transform: scale(0); }}",
        f".{c}--radio .{c}__input:checked::before {{ transform: scale(1); }}",
        f".{c}__option:hover .{c}__input:not(:disabled) {{ {L['hover']} }}",
        f".{c}__option:active .{c}__input:not(:disabled) {{ transform: scale(.9); }}",
        f".{c}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__text {{ display: grid; gap: 2px; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__desc {{ color: var(--muted, #6b7280); font-size: 12px; line-height: 16px; }}",
        f".{c}__list:has(.{c}__option--all) > .{c}__option:not(.{c}__option--all) {{ padding-inline-start: 28px; }}",
        # layouts and sizes
        f".{c}--end .{c}__option {{ flex-direction: row-reverse; justify-content: space-between; }}",
        f".{c}--cols .{c}__list {{ display: block; columns: 2; column-gap: 16px; }}",  # reading order runs down each column
        f".{c}--cols .{c}__option {{ break-inside: avoid; }}",
        f".{c}--s .{c}__option {{ gap: 8px; font-size: 13px; }}",
        f".{c}--s .{c}__input {{ width: 16px; height: 16px; margin-top: 2px; }}",
        f".{c}--s .{c}__input::before {{ width: 5px; height: 9px; }}",
        f".{c}--l .{c}__option {{ align-items: center; min-height: 44px; gap: 12px; padding-block: 8px; font-size: 16px; }}",
        f".{c}--l .{c}__input {{ width: 24px; height: 24px; margin: 0; }}",
        f".{c}--l .{c}__input::before {{ width: 7px; height: 13px; border-width: 0 2.5px 2.5px 0; }}",
        f".{c}--s.{c}--radio .{c}__input::before {{ width: 7px; height: 7px; }}",
        f".{c}--l.{c}--radio .{c}__input::before {{ width: 10px; height: 10px; }}",
        # disabled: the value still shows (the mark stays, in muted ink); only the control is off
        f".{c}__option:has(.{c}__input:disabled) {{ color: var(--muted, #6b7280); cursor: not-allowed; }}",
        f".{c}__input:disabled {{ border-color: color-mix(in srgb, var(--muted, #6b7280) 55%, transparent); background: var(--bg-2, #f4f5f7); box-shadow: none; }}",
        f".{c}__input:disabled:checked {{ --_tick: var(--bg, #fff); border-color: var(--muted, #6b7280); background: var(--muted, #6b7280); }}",
        # error: the boxes, an icon and a message that says what's needed (never colour alone)
        f".{c}__input[aria-invalid=\"true\"] {{ border-color: {ERR}; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 8px 0 0; color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__input, .{c}__input::before, .{c}__option {{ transition: none; }} .{c}__option:active .{c}__input:not(:disabled) {{ transform: none; }} }}",
        # forced colours: draw the box and mark in system colours, which appearance: none would otherwise lose
        f"@media (forced-colors: active) {{ .{c}__input {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; --_tick: Canvas; }} .{c}__input:checked, .{c}__input[data-mixed] {{ border-color: Highlight; background: Highlight; --_tick: HighlightText; }} .{c}__input:disabled {{ border-color: GrayText; }} .{c}__input:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    legend="Send updates by", hint="You can change this any time in Settings.", all_label="All channels",
    reason="Add a phone number to your profile to use SMS.",
    options=[dict(value="email", label="Email", desc="Weekly digest and mentions."),
             dict(value="sms", label="SMS", desc="Urgent alerts only. Carrier rates may apply."),
             dict(value="push", label="Push notification", desc="On this device only.")],
    checked=["email"],
)


def render(look, m, uid="updates"):
    """HTML for one look in one state. m is BASE updated with the type, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"check-{look['id']}"
    radio = m.get("type") == "radio"
    kind = "radio" if radio else "checkbox"
    single = m.get("single")
    mods = ""
    if radio:
        mods += f" {c}--radio"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("end"):
        mods += f" {c}--end"
    if m.get("cols"):
        mods += f" {c}--cols"
    tag = "div" if single else "fieldset"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("disabled") and not single:
        attrs.append("disabled")
    described = " ".join(x for x in (f"{uid}-hint" if m.get("show_hint") and not single else "", f"{uid}-msg" if m.get("error") else "") if x)
    if described:
        attrs.append(f'aria-describedby="{described}"')
    checked = m.get("checked") or []
    opts = m["options"]

    def option(o, extra="", mod=""):
        a = [f'class="{c}__input"', f'type="{kind}"']
        if not extra:
            a += [f'name="{uid}"', f'value="{o["value"]}"']
        a += [x for x in extra.split(" ") if x]
        off = m.get("disabled_opt") and o["value"] == "sms"
        if o["value"] in checked:
            a.append("checked")
        if off or (single and m.get("disabled")):
            a.append("disabled")
        if m.get("error"):
            a.append('aria-invalid="true"')
        desc = m["reason"] if off else (o.get("desc", "") if m.get("descs") else "")
        if desc:
            a.append(f'aria-describedby="{uid}-{o["value"]}-desc"')
        text = f'<span class="{c}__label">{_h.escape(o["label"])}</span>'
        if desc:
            text += f'<span class="{c}__desc" id="{uid}-{o["value"]}-desc">{_h.escape(desc)}</span>'
        return [f'    <label class="{c}__option{mod}">', f'      <input {" ".join(a)}>', f'      <span class="{c}__text">{text}</span>', "    </label>"]

    out = [f'<{tag} {" ".join(attrs)}>']
    if not single:
        out.append(f'  <legend class="{c}__legend">{_h.escape(m["legend"])}</legend>')
        if m.get("show_hint"):
            out.append(f'  <p class="{c}__hint" id="{uid}-hint">{_h.escape(m["hint"])}</p>')
    out.append(f'  <div class="{c}__list">')
    if m.get("all") and not radio and not single:
        n = len([o for o in opts if o["value"] in checked])
        state = "checked" if n == len(opts) else "data-mixed" if n else ""
        out += option(dict(value="all", label=m["all_label"]), 'data-ug="all" ' + state, f" {c}__option--all")
    for o in opts:
        out += option(o)
    out.append("  </div>")
    if m.get("error"):
        out.append(f'  <p class="{c}__msg" id="{uid}-msg">{icon("alert")}{_h.escape(m["error"])}</p>')
    out.append(f"</{tag}>")
    return "\n".join(out)


def named(html):
    """A group has a legend (or is a single option), and every box has a visible label."""
    labels = len(_re.findall(r'__label">[^<]+<', html))
    group_ok = "<legend" in html or not html.startswith("<fieldset")
    return group_ok and labels == html.count("<input")


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", 'aria-invalid="true"', ":indeterminate", "[data-mixed]", "focus-visible", ":hover", ":active",
                "--radio", "--s ", "--l ", "--end", "--cols", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="error", name="Error", m=dict(checked=[], error="Choose at least one way to get updates.")),
]
PARITY_STATES = ("default", "error")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(legend="Send product updates, security notices and billing reminders by",
         options=[dict(value="email", label="Email, to the address your workspace admin set up", desc="Weekly digest, mentions and anything assigned to you."),
                  dict(value="sms", label="SMS to your verified mobile number", desc="Urgent alerts only. Carrier rates may apply."),
                  dict(value="push", label="Push notification on every signed-in device", desc="Mobile and desktop apps.")])),
    dict(id="translated", name="Translated (+30%)", m=dict(legend="Benachrichtigungen senden per", all_label="Alle Kanäle",
         options=[dict(value="email", label="E-Mail", desc="Wöchentliche Zusammenfassung und Erwähnungen."),
                  dict(value="sms", label="SMS", desc="Nur dringende Warnungen. Es können Gebühren anfallen."),
                  dict(value="push", label="Push-Benachrichtigung", desc="Nur auf diesem Gerät.")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", legend="أرسل التحديثات عبر", all_label="كل القنوات",
         options=[dict(value="email", label="البريد الإلكتروني", desc="ملخص أسبوعي وإشارات."),
                  dict(value="sms", label="رسالة نصية", desc="تنبيهات عاجلة فقط."),
                  dict(value="push", label="إشعار فوري", desc="على هذا الجهاز فقط.")])),
]

CONTROLS = [
    dict(id="type", name="Type", default="checkbox", options=[
        dict(id="checkbox", name="Checkbox", m={}),
        dict(id="radio", name="Radio", m=dict(type="radio"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="descs", name="Option descriptions", m=dict(descs=True)),
    dict(id="hint", name="Group hint", m=dict(show_hint=True)),
    dict(id="all", name="Select all", m=dict(all=True), js=True),
    dict(id="disabled-opt", name="One option disabled", m=dict(disabled_opt=True)),
    dict(id="end", name="Box at the end", m=dict(end=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Legend", "names the group")
WIDTH_LABEL = "Container width"
JS = dict(file="checkbox.js", parts=["all"], note="Select all needs", facts="keeps Select all in sync")
FORCE_FIRST = ("__option", "__input")   # hover, focus and pressed are shown on the first option only
ANATOMY_DEMO = dict(show_hint=True, descs=True, options=BASE["options"][:2])
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"": "top", "__legend": "right", "__hint": "right", "__option": "right", "__input": "left", "__label": "right", "__desc": "right"}


def tile(L):
    """The look tile: one checked option, drawn inert, with a grey bar for its label."""
    c = f"check-{L['id']}"
    return (f'<span class="{c}"><span class="{c}__option"><input class="{c}__input" type="checkbox" checked tabindex="-1">'
            f'<span class="lk__bar"></span></span></span>')


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-checkbox.js composes the same way; tools/check.py compares the two."""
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
    """What render-checkbox.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_MANY = [dict(value=v, label=l) for v, l in [("name", "Name"), ("owner", "Owner"), ("status", "Status"), ("due", "Due date"),
                                              ("priority", "Priority"), ("team", "Team"), ("created", "Created"), ("updated", "Last updated")]]
EDGES = [
    dict(id="long-label", title="Long labels", why="Real option labels get long, and a box centred on a two-line label looks detached from it.",
         rule="Align the box with the first line of the label, not the middle of the block, and let labels wrap. Never truncate an option.",
         ms=[dict(CONTENT[0]["m"], descs=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer than English; options laid out in a row break first.",
         rule="Stack options vertically unless they are very short. Let descriptions wrap to two lines.", ms=[dict(CONTENT[1]["m"], descs=True)]),
    dict(id="rtl", title="Right-to-left", why="Arabic, Hebrew and Persian readers expect the box on the right of the label.",
         rule="Use flex and logical properties (padding-inline-start) so dir=\"rtl\" mirrors the row with no extra CSS. The tick itself never mirrors.",
         ms=[CONTENT[2]["m"]]),
    dict(id="select-all", title="Select all and the mixed state", why="A parent checkbox with some children checked is neither on nor off; showing it as either misleads.",
         rule="Show a dash (input.indeterminate = true, announced as “mixed”). Clicking it checks every child; when all are checked it shows a tick. checkbox.js keeps it in sync.",
         ms=[dict(all=True)]),
    dict(id="single", title="One checkbox on its own", why="Consent and opt-ins are a single yes or no; a fieldset and legend around one box add noise.",
         rule="Use a single labelled checkbox. Its label is the whole statement. Never pre-check consent.",
         ms=[dict(single=True, checked=[], options=[dict(value="terms", label="I agree to the Terms of Service and the Privacy Policy")])]),
    dict(id="required-error", title="A required group left empty", why="Checkboxes have no native required-group rule, so an empty group often fails silently.",
         rule="Validate the group on submit. Mark each box aria-invalid, link the message to the fieldset with aria-describedby, and say what's needed.",
         ms=[STATES[5]["m"]]),
    dict(id="disabled-option", title="One option unavailable", why="A disabled option with no reason looks broken, and people can't focus it to find out why.",
         rule="Say why right under the option, and link it with aria-describedby. If it can never be chosen here, remove it instead.",
         ms=[dict(disabled_opt=True)]),
    dict(id="choose-control", title="Checkbox, radio or toggle", why="The wrong control misleads: a radio implies one choice, a toggle implies the change happens now.",
         rule="Several of a set: checkboxes. Exactly one: radios. A setting that applies immediately: a toggle. A choice confirmed by a button: checkbox or radio.",
         ms=[{}, dict(type="radio")]),
    dict(id="no-default", title="Radios with no default", why="A preselected radio gets accepted without being read, which is wrong when no answer is safe.",
         rule="Preselect only a safe, common choice. When none is safe, leave all off and make the group required.",
         ms=[dict(type="radio", checked=[])]),
    dict(id="many-options", title="Many options", why="Past about seven options a single column gets long and hard to scan.",
         rule="Use two columns for short labels, keep reading order down the columns, and switch to a searchable list or select past about 15.",
         ms=[dict(legend="Columns to show", cols=True, options=_MANY, checked=["name", "owner", "status", "due"])]),
    dict(id="touch", title="Touch targets", why="An 18px box is hard to hit with a thumb.",
         rule="The whole row is the label, so the hit area is the row. Use L (a 44px row) on touch screens.",
         ms=[dict(size="l")]),
    dict(id="hit-area", title="The whole label is clickable", why="Gaps between box and text, or a description outside the label, leave dead spots that do nothing.",
         rule="Wrap the input, label and description in one <label>. Keep the gap inside it.",
         ms=[dict(descs=True)]),
    dict(id="radio-keys", title="Radios and the keyboard", why="A radio group is one tab stop; arrow keys move the choice. Hiding the input with display: none breaks all of it.",
         rule="Keep the real input and draw it with appearance: none. Give every radio in the group the same name.",
         ms=[dict(type="radio")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours replace backgrounds, so a box drawn with appearance: none can lose its tick.",
         rule="Under forced-colors: active, set forced-color-adjust: none on the box and draw it in ButtonText, Highlight and HighlightText.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Ticks that grow or draw in can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the tick appears at once; the state change stays clear without movement.",
         ms=[{}]),
]

SPEC = dict(
    use=["Choosing any number of options from a short set (checkboxes).",
         "Choosing exactly one from two to seven options that should all be visible (radios).",
         "A single yes or no that takes effect when the form is sent (one checkbox)."],
    avoid=[("A setting that applies immediately", "a toggle"),
           ("Choosing one of many (more than seven)", "a select or combobox"),
           ("Choosing between views or modes", "a segmented control or tabs"),
           ("Selecting rows in a table", "row checkboxes with a select-all header")],
    anatomy=[("Group", "", "Required", "A <fieldset>: names the set and takes disabled for every option at once."),
             ("Legend", "__legend", "Required", "Names the group; read before each option."),
             ("Group hint", "__hint", "Optional", "Context for the whole set, linked with aria-describedby."),
             ("Option", "__option", "Required", "A <label> around the box and text: the whole row is clickable."),
             ("Box", "__input", "Required", "The real checkbox or radio, drawn with appearance: none."),
             ("Label", "__label", "Required", "Says what checking it means."),
             ("Description", "__desc", "Optional", "One line of detail, linked to its box.")],
    keys=[("Tab / Shift+Tab", "Checkboxes: each box is a tab stop. Radios: the group is one stop, on the checked radio."),
          ("Space", "Checks or unchecks the focused checkbox; selects the focused radio."),
          ("↑ ↓ ← →", "Radios: move to the next option and select it. Checkboxes: nothing."),
          ("Enter", "Sends the form. It never toggles a checkbox.")],
    sr=[("Group", "“Send updates by, group.” The legend is read when focus enters the group."),
        ("Checkbox", "“Email, checkbox, checked. Weekly digest and mentions.”"),
        ("Radio", "“Email, radio button, checked, 1 of 3.”"),
        ("Mixed", "“All channels, checkbox, mixed.” Needs input.indeterminate; a dash drawn in CSS alone isn't announced."),
        ("Disabled option", "“SMS, checkbox, not checked, dimmed. Add a phone number to your profile to use SMS.”"),
        ("Error", "“Email, checkbox, not checked, invalid entry. Choose at least one way to get updates.”")],
    responsive=[("Touch", "Rows are at least 44px tall at size L, and the whole row is the hit area."),
                ("Under 480px", "Options stack in one column; cards go full width."),
                ("Labels", "Wrap, with the box aligned to the first line."),
                ("Zoom 200%", "Boxes scale with the text; nothing has a fixed height except the box."),
                ("High contrast", "Boxes draw in ButtonText and checked boxes in Highlight under forced colours.")],
    dos=[(dict(type="radio"), "Don't use radios when people may pick more than one: they can only ever choose one.",
          dict(checked=["email", "push"]), "Do use checkboxes for any number of choices."),
         (dict(single=True, checked=["terms"], options=[dict(value="terms", label="Send me product news and offers")]), "Don't pre-check consent or marketing opt-ins.",
          dict(single=True, checked=[], options=[dict(value="terms", label="Send me product news and offers")]), "Do leave it for people to choose."),
         (dict(disabled_opt=True, reason=""), "Don't disable an option without saying why.",
          dict(disabled_opt=True), "Do say what would make it available."),
         (dict(checked=[], error="Required."), "Don't show an error that only says it's required.",
          STATES[5]["m"], "Do say what's needed to continue.")],
)
