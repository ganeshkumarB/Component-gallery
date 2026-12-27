"""Radio buttons, covered end to end: one group anatomy, seven looks, three layouts, three sizes, every state and
the edge cases real forms hit when exactly one answer is allowed. Rendered by render() here and, in the browser,
by src/assets/js/render-radio.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <fieldset class="radio-{look}[ --row| --grid][ --size]">
            <legend __legend>   [<p __hint>]
            <div __list>
              <label __option> <input __input type="radio" name> <span __text> __label [__desc] </span> [<span __meta>] </label> …
              [<div __other> <input __field type="text"> </div>]   only while Other is chosen
            </div>
            [<p __msg>]  the error, linked to the group
          </fieldset>
Every radio is a real <input type="radio"> drawn with appearance: none, and all of a group share one name, so the
group is one tab stop, the arrow keys move the choice and forms send the value with no script.
"""
import html as _h
import re as _re

ERR = "var(--danger, #b42318)"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, size=14):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# dot: the dot's colour. on: the ring when chosen. hover: the ring under the pointer. ring: true draws the choice as
# a thick ring instead of a dot. extra: further rules, with {c} for the look's class.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic",
         on="border-color: var(--accent, #2f62e8);", dot="var(--accent, #2f62e8)",
         hover="border-color: var(--fg, #111318);",
         note="The baseline: an 18px ring with an accent dot. The resting ring uses --muted, so it passes 3:1 on light and dark."),
    dict(id="ring", name="Ring", family="Classic", ring=True,
         on="border-color: var(--accent, #2f62e8);", dot="var(--accent, #2f62e8)",
         hover="border-color: var(--fg, #111318);",
         note="The chosen ring thickens until only a small centre is left, like iOS and Fluent. One shape, so it scales cleanly at every size."),
    dict(id="ink", name="Ink", family="Classic",
         on="border-color: var(--fg, #111318); background: var(--fg, #111318);", dot="var(--bg, #fff)",
         hover="border-color: var(--fg, #111318);",
         note="No accent at all: an ink disc with a paper dot. For tools that keep the brand colour for primary actions."),
    dict(id="soft", name="Soft row", family="Row", demo=dict(descs=True),
         on="border-color: var(--accent, #2f62e8);", dot="var(--accent, #2f62e8)",
         hover="border-color: var(--fg, #111318);",
         extra=[".{c}__option { padding: 8px 12px; border-radius: 10px; transition: background-color .15s; }",
                ".{c}__option:hover:not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled)) { background: var(--bg-2, #f4f5f7); }",
                ".{c}__option:has(.{c}__input:checked) { background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); }",
                ".{c}__option:has(.{c}__input:checked) .{c}__desc { color: color-mix(in srgb, var(--muted, #666e7b) 65%, var(--fg, #111318)); }",
                ".{c}__option:has(.{c}__input:disabled) { background: transparent; }"],
         note="The chosen row tints, so the answer reads at a glance down a long list without finding the dot."),
    dict(id="card", name="Card", family="Card", demo=dict(descs=True, metas=True),
         on="border-color: var(--accent, #2f62e8);", dot="var(--accent, #2f62e8)",
         hover="border-color: var(--fg, #111318);",
         extra=[".{c}__list { gap: 10px; }",
                ".{c}__option { padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s, box-shadow .15s, background-color .15s; }",
                ".{c}__option:hover:not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled)) { border-color: var(--muted, #666e7b); }",
                ".{c}__option:has(.{c}__input:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 5%, var(--bg, #fff)); }",
                ".{c}__option:has(.{c}__input:disabled) { border-color: var(--line, #e5e7eb); box-shadow: none; background: var(--bg-2, #f4f5f7); }",
                ".{c}__option:has(.{c}__input[aria-invalid=\"true\"]) { border-color: color-mix(in srgb, " + ERR + " 55%, var(--line, #e5e7eb)); }"],
         note="Each option is a card with its explanation and price, for plans, roles and delivery choices. The whole card is the label."),
    dict(id="tile", name="Tile", family="Card", demo=dict(descs=True, metas=True),
         on="border-color: var(--accent, #2f62e8);", dot="var(--accent, #2f62e8)",
         hover="border-color: var(--fg, #111318);",
         extra=[".{c}__list, .{c}--row .{c}__list, .{c}--grid .{c}__list { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 150px), 1fr)); gap: 10px; }",
                ".{c}__option { position: relative; flex-direction: column; gap: 6px; min-height: 112px; box-sizing: border-box; padding: 18px; padding-inline-end: 44px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s, box-shadow .15s; }",
                ".{c}__option .{c}__input { position: absolute; top: 18px; inset-inline-end: 18px; margin: 0; }",
                ".{c}__option .{c}__meta { margin-inline-start: 0; margin-block-start: auto; font-size: 15px; font-weight: 650; letter-spacing: -.02em; }",
                ".{c}__label { font-weight: 600; }",
                ".{c}__option:hover:not(:has(.{c}__input:checked)):not(:has(.{c}__input:disabled)) { border-color: var(--muted, #666e7b); }",
                ".{c}__option:has(.{c}__input:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }",
                ".{c}__option:has(.{c}__input:disabled) { background: var(--bg-2, #f4f5f7); }",
                ".{c}--l .{c}__option { min-height: 128px; }"],
         note="Equal tiles in a grid with the dot in the corner: for three to six options compared side by side, such as plans or regions."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         box="border: 2px solid var(--fg, #111318); box-shadow: 2px 2px 0 var(--fg, #111318);",
         on="border-color: var(--fg, #111318); background: #ffd60a;", dot="#111318",
         hover="box-shadow: 3px 3px 0 var(--fg, #111318);",
         note="Hard shadow and a yellow disc. Loud on purpose: campaigns and playful products, one group per screen."),
]
FAMILIES = ["Classic", "Row", "Card", "Playful"]


def look_css(L):
    c = f"radio-{L['id']}"
    dot_on = "border-width: 5.5px;" if L.get("ring") else "transform: scale(1);"
    lines = [
        f".{c} {{ --_dot: {L['dot']}; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__legend {{ float: left; width: 100%; margin: 0 0 8px; padding: 0; font-size: 14px; font-weight: 600; line-height: 20px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__legend + * {{ clear: both; }}",
        f".{c}__hint {{ margin: 0 0 8px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__list {{ display: grid; gap: 2px; }}",
        # the whole row is the label: no dead gap between the ring and the text
        f".{c}__option {{ display: flex; align-items: flex-start; gap: 10px; padding-block: 5px; cursor: pointer; }}",
        f".{c}__input {{ -webkit-appearance: none; appearance: none; flex: none; box-sizing: border-box; display: grid; place-content: center; width: 18px; height: 18px; margin: 1px 0 0; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); cursor: inherit; transition: background-color .12s, border-color .12s, border-width .12s, box-shadow .12s, transform .12s; {L.get('box', '')} }}",
        f".{c}__input::before {{ content: \"\"; width: 8px; height: 8px; border-radius: 50%; background: var(--_dot); transform: scale(0); transition: transform .12s ease-out; }}",
        f".{c}__input:checked {{ {L['on']} }}",
        (f".{c}__input:checked {{ {dot_on} }}" if L.get("ring") else f".{c}__input:checked::before {{ {dot_on} }}"),
        f".{c}__text {{ display: grid; gap: 2px; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__label {{ font-weight: 500; }}",
        f".{c}__desc {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__meta {{ flex: none; margin-inline-start: auto; padding-inline-start: 12px; color: var(--fg, #111318); font-size: 13px; font-weight: 600; letter-spacing: -.01em; font-variant-numeric: tabular-nums; }}",
        f".{c}__option:hover .{c}__input:not(:disabled) {{ {L['hover']} }}",
        f".{c}__option:active .{c}__input:not(:disabled) {{ transform: scale(.9); }}",
        f".{c}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        # Other: a text field that appears under its option while it's chosen
        f".{c}__other {{ display: none; padding-inline-start: 28px; padding-block: 2px 6px; }}",
        f".{c}__option:has(.{c}__input:checked) + .{c}__other {{ display: block; }}",
        f".{c}__field {{ box-sizing: border-box; width: 100%; max-width: 320px; height: 36px; padding-inline: 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font-family: inherit; font-size: 14px; }}",
        f".{c}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}",
        # layouts and sizes
        f".{c}--row .{c}__list {{ display: flex; flex-wrap: wrap; gap: 4px 20px; }}",
        f".{c}--grid .{c}__list {{ grid-template-columns: repeat(auto-fill, minmax(min(100%, 200px), 1fr)); gap: 4px 16px; }}",
        f".{c}--s .{c}__option {{ gap: 8px; font-size: 13px; }}",
        f".{c}--s .{c}__input {{ width: 16px; height: 16px; margin-top: 2px; }}",
        f".{c}--s .{c}__input::before {{ width: 6px; height: 6px; }}",
        f".{c}--l .{c}__option {{ align-items: center; min-height: 44px; box-sizing: border-box; gap: 12px; padding-block: 8px; font-size: 16px; }}",
        f".{c}--l .{c}__input {{ width: 24px; height: 24px; margin: 0; }}",
        f".{c}--l .{c}__input::before {{ width: 10px; height: 10px; }}",
        # disabled: the choice still shows (the dot stays, in muted ink); only the control is off
        f".{c}__option:has(.{c}__input:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}",
        f".{c}__input:disabled {{ --_dot: var(--muted, #666e7b); border-color: color-mix(in srgb, var(--muted, #666e7b) 55%, transparent); background: var(--bg-2, #f4f5f7); box-shadow: none; }}",
        f".{c}__input:disabled:checked {{ border-color: var(--muted, #666e7b); }}",
        # error: the rings, an icon and a message that says what's needed (never colour alone)
        f".{c}__input[aria-invalid=\"true\"] {{ border-color: {ERR}; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 8px 0 0; color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__input, .{c}__input::before, .{c}__option {{ transition: none; }} .{c}__option:active .{c}__input:not(:disabled) {{ transform: none; }} }}",
        # forced colours: draw the ring and dot in system colours, which appearance: none would otherwise lose
        f"@media (forced-colors: active) {{ .{c}__input {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; --_dot: HighlightText; box-shadow: none; }} .{c}__input:checked {{ border-color: Highlight; background: Highlight; }} .{c}__input:disabled {{ border-color: GrayText; }} .{c}__input:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    legend="Plan", hint="You can change plans at any time. We prorate the difference.",
    reason="Talk to sales to move to Enterprise.", other_label="Other", other_field="Describe what you need",
    options=[dict(value="starter", label="Starter", desc="Up to 3 projects and 5 members.", meta="Free"),
             dict(value="team", label="Team", desc="Unlimited projects, SSO and audit log.", meta="$12 / seat"),
             dict(value="enterprise", label="Enterprise", desc="SCIM, data residency and a named contact.", meta="Custom")],
    checked="team",
)


def render(look, m, uid="plan"):
    """HTML for one look in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"radio-{look['id']}"
    mods = ""
    if m.get("layout") in ("row", "grid"):
        mods += f" {c}--{m['layout']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("disabled"):
        attrs.append("disabled")
    described = " ".join(x for x in (f"{uid}-hint" if m.get("show_hint") else "", f"{uid}-msg" if m.get("error") else "") if x)
    if described:
        attrs.append(f'aria-describedby="{described}"')
    checked = m.get("checked") or ""
    opts = list(m["options"])
    if m.get("other"):
        opts.append(dict(value="other", label=m["other_label"]))

    out = [f'<fieldset {" ".join(attrs)}>', f'  <legend class="{c}__legend">{_h.escape(m["legend"])}</legend>']
    if m.get("show_hint"):
        out.append(f'  <p class="{c}__hint" id="{uid}-hint">{_h.escape(m["hint"])}</p>')
    out.append(f'  <div class="{c}__list">')
    for o in opts:
        off = m.get("disabled_opt") and o["value"] == "enterprise"
        a = [f'class="{c}__input"', 'type="radio"', f'name="{uid}"', f'value="{o["value"]}"']
        if o["value"] == checked:
            a.append("checked")
        if off:
            a.append("disabled")
        if m.get("required"):
            a.append("required")
        if m.get("error"):
            a.append('aria-invalid="true"')
        desc = m["reason"] if off else (o.get("desc", "") if m.get("descs") else "")
        if desc:
            a.append(f'aria-describedby="{uid}-{o["value"]}-desc"')
        text = f'<span class="{c}__label" id="{uid}-{o["value"]}-label">{_h.escape(o["label"])}</span>'
        if desc:
            text += f'<span class="{c}__desc" id="{uid}-{o["value"]}-desc">{_h.escape(desc)}</span>'
        meta = f'<span class="{c}__meta">{_h.escape(o["meta"])}</span>' if m.get("metas") and o.get("meta") else ""
        out += [f'    <label class="{c}__option">', f'      <input {" ".join(a)}>', f'      <span class="{c}__text">{text}</span>{meta}', "    </label>"]
        if o["value"] == "other":
            out.append(f'    <div class="{c}__other"><input class="{c}__field" type="text" name="{uid}-other" aria-labelledby="{uid}-other-label" placeholder="{_h.escape(m["other_field"])}"></div>')
    out.append("  </div>")
    if m.get("error"):
        out.append(f'  <p class="{c}__msg" id="{uid}-msg">{icon("alert")}{_h.escape(m["error"])}</p>')
    out.append("</fieldset>")
    return "\n".join(out)


def named(html):
    """The group has a legend, every radio has a visible label inside its <label>, and the Other field is labelled."""
    labels = len(_re.findall(r'__label" id="[^"]+">[^<]+<', html))
    fields = html.count('type="text"')
    return "<legend" in html and labels == html.count('type="radio"') and html.count("aria-labelledby=") == fields


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", 'aria-invalid="true"', "focus-visible", ":hover", ":active", "--row", "--grid",
                "--s ", "--l ", "__meta", "__other", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="none", name="Nothing chosen", m=dict(checked="")),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="error", name="Error", m=dict(checked="", required=True, error="Choose a plan to continue.")),
]
PARITY_STATES = ("default", "error")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(legend="Which plan should we bill your workspace on from next month?",
         options=[dict(value="starter", label="Starter, for small teams trying the product", desc="Up to 3 projects and 5 members, with community support.", meta="Free"),
                  dict(value="team", label="Team, for companies that need single sign-on", desc="Unlimited projects, SSO with any SAML provider and a 12-month audit log.", meta="$12 / seat"),
                  dict(value="enterprise", label="Enterprise, with provisioning and data residency", desc="SCIM, EU or US data residency, a named contact and a 99.9% SLA.", meta="Custom")])),
    dict(id="translated", name="Translated (+30%)", m=dict(legend="Tarif", hint="Sie können den Tarif jederzeit wechseln. Die Differenz wird anteilig berechnet.",
         reason="Für Enterprise wenden Sie sich bitte an den Vertrieb.", other_label="Sonstiges", other_field="Beschreiben Sie, was Sie brauchen",
         options=[dict(value="starter", label="Starter", desc="Bis zu 3 Projekte und 5 Mitglieder.", meta="Kostenlos"),
                  dict(value="team", label="Team", desc="Unbegrenzte Projekte, SSO und Prüfprotokoll.", meta="12 $ / Platz"),
                  dict(value="enterprise", label="Enterprise", desc="SCIM, Datenresidenz und ein fester Ansprechpartner.", meta="Individuell")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", legend="الخطة", hint="يمكنك تغيير الخطة في أي وقت.",
         reason="تواصل مع المبيعات للانتقال إلى خطة المؤسسات.", other_label="أخرى", other_field="صف ما تحتاجه",
         options=[dict(value="starter", label="المبتدئة", desc="حتى 3 مشاريع و5 أعضاء.", meta="مجانًا"),
                  dict(value="team", label="الفريق", desc="مشاريع غير محدودة وتسجيل دخول موحد.", meta="12 $ / مقعد"),
                  dict(value="enterprise", label="المؤسسات", desc="SCIM وإقامة البيانات وجهة اتصال مخصصة.", meta="مخصص")])),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="stack", options=[
        dict(id="stack", name="Stacked", m={}),
        dict(id="row", name="Inline", m=dict(layout="row")),
        dict(id="grid", name="Grid", m=dict(layout="grid"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="descs", name="Option descriptions", m=dict(descs=True), on=True),
    dict(id="metas", name="Price or value", m=dict(metas=True)),
    dict(id="hint", name="Group hint", m=dict(show_hint=True)),
    dict(id="other", name="Other, with a field", m=dict(other=True)),
    dict(id="disabled-opt", name="One option disabled", m=dict(disabled_opt=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Legend", "names the group")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__option", "__input")   # hover, focus and pressed are shown on the first option only
ANATOMY_DEMO = dict(show_hint=True, descs=True, metas=True, options=BASE["options"][:2])
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"": "top", "__legend": "right", "__hint": "right", "__option": "right", "__input": "left", "__label": "right", "__desc": "right", "__meta": "right"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-radio.js composes the same way; tools/check.py compares the two."""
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
    """What render-radio.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_MANY = [dict(value=v, label=l) for v, l in [("utc", "UTC"), ("lon", "London"), ("ber", "Berlin"), ("dxb", "Dubai"), ("del", "Delhi"),
                                              ("sgp", "Singapore"), ("tyo", "Tokyo"), ("syd", "Sydney"), ("nyc", "New York"), ("sfo", "San Francisco")]]
_REASONS = [dict(value=v, label=l) for v, l in [("price", "Too expensive"), ("features", "Missing a feature we need"), ("switch", "Moving to another tool")]]
EDGES = [
    dict(id="long-label", title="Long labels", why="Plan and role names grow descriptions, and a ring centred on a two-line label looks detached from it.",
         rule="Align the ring with the first line of the label and let labels wrap. Keep the price at the end, on the first line. Never truncate an option.",
         ms=[dict(CONTENT[0]["m"], descs=True, metas=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer; options laid out inline break first.",
         rule="Stack options unless they are one or two short words. Let descriptions wrap, and translate prices with their units.",
         ms=[dict(CONTENT[1]["m"], descs=True, metas=True, show_hint=True)]),
    dict(id="rtl", title="Right-to-left", why="Arabic and Hebrew readers expect the ring on the right and the price on the left.",
         rule="Use flex and logical properties (margin-inline-start: auto on the price) so dir=\"rtl\" mirrors the row with no extra CSS.",
         ms=[dict(CONTENT[2]["m"], metas=True)]),
    dict(id="arrow-keys", title="One tab stop, arrow keys inside", why="A radio group is a single tab stop and the arrow keys move and select. Hiding the inputs with display: none breaks all of it.",
         rule="Keep the real inputs, draw them with appearance: none, and give every radio in the group the same name. Arrow keys then work with no script.",
         ms=[{}]),
    dict(id="no-default", title="When to preselect", why="A preselected radio gets accepted without being read. That's right for a safe, common answer and wrong when no answer is safe.",
         rule="Preselect the safe, common choice (the current plan, standard delivery). When no answer is safe, leave all off and make the group required.",
         ms=[dict(checked="")]),
    dict(id="required", title="A required group left empty", why="Once nothing is chosen, a radio group can't go back to empty, so the only error is a group that was never answered.",
         rule="Validate on submit. Mark the radios aria-invalid, link the message to the fieldset with aria-describedby, and say what's needed.",
         ms=[STATES[6]["m"]]),
    dict(id="disabled-option", title="One option unavailable", why="A greyed-out option with no reason looks broken, and people can't focus it to find out why.",
         rule="Say why right under the option and how to get it, linked with aria-describedby. If it can never be chosen here, remove it.",
         ms=[dict(disabled_opt=True, descs=True)]),
    dict(id="other", title="Other, with their own answer", why="A fixed list never covers every answer, and a separate field far from the list loses its meaning.",
         rule="Add Other as the last option and show its text field right under it only while it's chosen. Label the field by the Other option.",
         ms=[dict(legend="Why are you cancelling?", options=_REASONS, other=True, checked="other")]),
    dict(id="choose-control", title="Radio, select or segmented control", why="Radios show every option at once, which is right for a few and wrong for many, and slow for a quick view switch.",
         rule="Two to seven options worth comparing: radios. More than seven, or space is tight: a select. Switching a view right away: a segmented control.",
         ms=[{}]),
    dict(id="many-options", title="Many options", why="Past about seven options a list of radios gets long, and people scroll past the right one.",
         rule="Use the grid layout for short labels while the set stays under about twelve, then switch to a searchable select.",
         ms=[dict(legend="Time zone", layout="grid", options=_MANY, checked="lon")]),
    dict(id="inline", title="Inline only for short answers", why="Options in a row are quick to scan when they are a word or two, and unreadable when they wrap.",
         rule="Use the inline layout for two or three short options such as Yes / No. It wraps, so test it at 320px and in translation.",
         ms=[dict(legend="Bill annually?", layout="row", options=[dict(value="yes", label="Yes, save 20%"), dict(value="no", label="No, bill monthly")], checked="yes")]),
    dict(id="card-hit-area", title="The whole card is the target", why="Cards invite a click anywhere. A card where only the ring works, or with a link inside, splits one choice into many targets.",
         rule="Wrap the ring, label, description and price in one <label>. Keep links and buttons out of it; put “Compare plans” after the group.",
         ms=[dict(descs=True, metas=True)]),
    dict(id="consequence", title="Choices with consequences", why="A plan or role choice can change a bill or someone's access. Applying it the moment a radio is clicked surprises people.",
         rule="A radio only records the choice. Apply it with a button that says what happens (“Switch to Team, $12 a seat”).",
         ms=[dict(descs=True, metas=True, show_hint=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours replace backgrounds, so a ring drawn with appearance: none can lose its dot.",
         rule="Under forced-colors: active, set forced-color-adjust: none on the ring and draw it in ButtonText, Highlight and HighlightText.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="A dot that grows in, or a ring that thickens, can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the choice shows at once; the filled ring still says which one is chosen.",
         ms=[{}]),
]

SPEC = dict(
    use=["Choosing exactly one of two to seven options that should all be visible.",
         "Comparing options side by side before choosing, such as plans, roles or delivery speeds.",
         "A required answer where the choices need a line of explanation each."],
    avoid=[("Choosing any number of options", "checkboxes"),
           ("Choosing one of many (more than seven)", "a select or combobox"),
           ("Switching a view or mode right away", "a segmented control or tabs"),
           ("A single on or off setting", "a toggle or one checkbox")],
    anatomy=[("Group", "", "Required", "A <fieldset>: names the set and takes disabled for every option at once."),
             ("Legend", "__legend", "Required", "Names the question; read when focus enters the group."),
             ("Group hint", "__hint", "Optional", "Context for the whole set, linked with aria-describedby."),
             ("Option", "__option", "Required", "A <label> around the ring and text: the whole row is clickable."),
             ("Ring", "__input", "Required", "The real radio, drawn with appearance: none. Every radio in the group shares one name."),
             ("Label", "__label", "Required", "Says what choosing it means."),
             ("Description", "__desc", "Optional", "One line of detail, linked to its radio."),
             ("Value", "__meta", "Optional", "A price or figure at the end of the row, read with the label.")],
    keys=[("Tab / Shift+Tab", "Moves into and out of the group. The group is one stop: on the chosen radio, or the first one if none is chosen."),
          ("↓ →", "Moves to the next option and chooses it, wrapping at the end."),
          ("↑ ←", "Moves to the previous option and chooses it. In right-to-left, ← and → swap."),
          ("Space", "Chooses the focused option if nothing is chosen yet."),
          ("Enter", "Sends the form. It never chooses an option.")],
    sr=[("Group", "“Plan, group. You can change plans at any time.” The legend and hint are read when focus enters."),
        ("Radio", "“Team, radio button, checked, 2 of 3. Unlimited projects, SSO and audit log.”"),
        ("Disabled option", "“Enterprise, radio button, not checked, dimmed, 3 of 3. Talk to sales to move to Enterprise.”"),
        ("Error", "“Starter, radio button, not checked, invalid entry, 1 of 3. Choose a plan to continue.”"),
        ("Other", "“Other, radio button, checked, 4 of 4.” Tab then reaches the field, read as “Other, edit text”.")],
    responsive=[("Touch", "Size L gives 44px rows, and the whole row or card is the hit area."),
                ("Under 480px", "Inline and grid layouts wrap to one column; tiles fill the width."),
                ("Labels", "Wrap, with the ring level with the first line and the price kept on it."),
                ("Zoom 200%", "Rings scale with the text; nothing has a fixed height except the ring."),
                ("High contrast", "Rings draw in ButtonText and the chosen one in Highlight under forced colours.")],
    dos=[(dict(checked=""), "Don't leave a common, safe answer unchosen and make everyone pick it.",
          {}, "Do preselect the safe choice when there is one."),
         (dict(disabled_opt=True, reason=""), "Don't disable an option without saying why.",
          dict(disabled_opt=True), "Do say how to get it."),
         (dict(layout="row", options=CONTENT[0]["m"]["options"]), "Don't lay long options out in a row.",
          dict(options=CONTENT[0]["m"]["options"]), "Do stack them so each label reads as one line of thought."),
         (dict(checked="", error="Required."), "Don't show an error that only says it's required.",
          STATES[6]["m"], "Do say what's needed to continue.")],
)
