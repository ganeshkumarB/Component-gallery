"""Sliders, covered end to end: one anatomy on the native range input, six looks, one value or a range, a visible
value, min and max, ticks and a paired number field, the states and the edge cases real settings hit. Rendered by
render() here and, in the browser, by src/assets/js/render-slider.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <div class="slider-{look}[ --range][ --ticks]" data-ug="slider" data-format="€{v}" data-sep="," style="--_a: 0; --_b: 24" [dir]
               [role="group" aria-labelledby (range)]>
            <div __head><label __label for> | <span __label id> Price per seat </…>[<span __value aria-hidden="true">€120</span>]</div>
            <div __row>
              <div __control>[<span __ticks aria-hidden="true"><i></i>…</span>]
                <input __input type="range" id|aria-label min max step value aria-valuetext="€120" aria-describedby [aria-invalid] [disabled]>
                [<input __input type="range" …> (the range's second thumb)]
              </div>
              [<span __nums><input __num type="number" aria-label …>…</span>]
            </div>
            [<div __scale><span>€0</span><span>€500</span></div>]
            <p __hint id> | <p __msg id>
          </div>
The native input gives the keys, touch and the role for free. aria-valuetext says the value as people read it
(“€120”, not “120”). patterns/slider.js keeps the fill (--_a, --_b), the visible value, aria-valuetext and the
number fields in step while the value changes, and stops a range's thumbs crossing.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>'}
ERR = "#d92d20"


def _thumb(c, decl, state=""):
    """The thumb, once per engine: a selector list with both would be dropped whole by each browser."""
    return [f".{c}__input{state}::-webkit-slider-thumb {{ {decl} }}", f".{c}__input{state}::-moz-range-thumb {{ {decl} }}"]


# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="accent", name="Accent", family="Colour", rules=[],
         note="The reference slider: an accent fill on a grey rail and a white thumb ringed in the accent, which holds 3:1 against the page."),
    dict(id="soft", name="Soft", family="Colour", rules=[
        ".{c} { --_th: 8px; --_rail: color-mix(in srgb, var(--accent, #2f62e8) 20%, var(--bg, #fff)); }",
        *_thumb("{c}", "background: var(--_fill); border: 3px solid var(--bg, #fff); box-shadow: 0 0 0 1px var(--_fill), 0 1px 3px rgb(0 0 0 / .25);")],
     note="A thick tinted rail and a solid thumb with a white ring: friendlier for settings people tune by feel."),
    dict(id="ink", name="Ink", family="Neutral", rules=[
        ".{c} { --_fill: var(--fg, #111318); }"],
     note="The page's ink as the fill, for products that keep the accent for actions; the thumb's ring holds 3:1 on both themes."),
    dict(id="hairline", name="Hairline", family="Neutral", rules=[
        ".{c} { --_th: 2px; --_k: 16px; --_fill: var(--fg, #111318); --_rail: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--bg, #fff)); --_edge: transparent; }",  # a 2px line: its colour is the 3:1
        *_thumb("{c}", "background: var(--fg, #111318); border: 0;")],
     note="A two-pixel line and a small solid thumb: for dense panels and filters. The whole row is still the hit area."),
    dict(id="notch", name="Notch", family="Shape", rules=[
        ".{c} { --_th: 6px; --_kw: 10px; }",
        *_thumb("{c}", "width: var(--_kw); height: 24px; border-radius: 5px; background: var(--_fill); border: 2px solid var(--bg, #fff); box-shadow: 0 0 0 1px var(--_fill);")],
     note="A tall, narrow thumb that points at the value: precise on wide sliders such as time ranges."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_th: 12px; --_k: 24px; --_fill: #111318; --_rail: #ffcf3f; font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__control::before { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 2px 2px 0 var(--fg, #111318); }",
        *_thumb("{c}", "border-radius: 0; background: var(--bg, #ffffff); border: 2px solid var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318);")],
     note="A framed yellow rail with an ink fill and a square thumb with a hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Colour", "Neutral", "Shape", "Playful"]

RAIL = "color-mix(in srgb, var(--muted, #666e7b) 30%, var(--bg, #fff))"
STOP = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_{x}) / 100)"


def look_css(L):
    c = f"slider-{L['id']}"
    a = f"calc((var(--_k) / 2 + (100% - var(--_k)) * var(--_a) / 100) * var(--_r))"
    b = STOP.format(x="b")
    lines = [
        f".{c} {{ --_k: 20px; --_kw: var(--_k); --_h: 28px; --_th: 4px; --_r: 0; --_a: 0; --_b: 0; --_to: to right; --_fill: var(--accent, #2f62e8); --_rail: {RAIL}; --_err: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); display: grid; gap: 8px; box-sizing: border-box; width: min(100%, 360px); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}",
        f".{c}:dir(rtl) {{ --_to: to left; }}",
        f".{c}--range {{ --_r: 1; }}",
        f".{c}__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }}",
        f".{c}__label {{ font-weight: 600; letter-spacing: -.01em; }}",
        f".{c}__value {{ flex: none; font-size: 16px; font-weight: 650; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}",
        f".{c}__row {{ display: flex; align-items: center; gap: 12px; }}",
        f".{c}__control {{ position: relative; flex: 1; min-width: 0; height: var(--_h); }}",
        f".{c}__control::before {{ content: \"\"; position: absolute; inset-inline: 0; top: 50%; height: var(--_th); margin-top: calc(var(--_th) / -2); box-sizing: border-box; border-radius: 999px; background: linear-gradient(var(--_to), var(--_rail) {a}, var(--_fill) 0, var(--_fill) {b}, var(--_rail) 0); box-shadow: inset 0 0 0 1px var(--_edge, color-mix(in srgb, var(--muted, #666e7b) 75%, var(--bg, #fff))); }}",  # FG-11: the rail's extent at 3:1, the fill stays distinct
        f".{c}__input {{ -webkit-appearance: none; appearance: none; position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; cursor: pointer; }}",
        f".{c}--range .{c}__input {{ pointer-events: none; }}",
        f".{c}__input::-webkit-slider-runnable-track {{ height: 100%; background: transparent; }}",
        f".{c}__input::-moz-range-track {{ height: 100%; background: transparent; }}",
        f".{c}__input::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; margin-top: calc((var(--_h) - var(--_k)) / 2); }}",
        *_thumb(c, "box-sizing: border-box; width: var(--_kw); height: var(--_k); border: 2px solid var(--_fill); border-radius: 50%; background: var(--bg, #fff); box-shadow: 0 1px 3px rgb(16 24 40 / .16), 0 1px 2px rgb(16 24 40 / .1); pointer-events: auto; cursor: grab; transition: transform .15s, box-shadow .15s;"),
        *_thumb(c, "box-shadow: 0 0 0 6px color-mix(in srgb, var(--_fill) 18%, transparent);", ":hover"),
        f".{c}__input:focus-visible {{ outline: none; }}",
        *_thumb(c, "box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8);", ":focus-visible"),
        *_thumb(c, "transform: scale(1.12); cursor: grabbing;", ":active"),
        f".{c}__input:disabled {{ cursor: not-allowed; }}",
        f".{c}:has(.{c}__input:disabled) {{ opacity: .5; }}",
        f".{c}:has(.{c}__input[aria-invalid=\"true\"]) {{ --_fill: var(--_err); }}",
        f".{c}__ticks {{ position: absolute; inset-inline: calc(var(--_k) / 2); top: calc(50% + var(--_th) / 2 + 3px); display: flex; justify-content: space-between; pointer-events: none; }}",
        f".{c}__ticks i {{ width: 1px; height: 5px; background: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); }}",
        f".{c}--ticks .{c}__control {{ height: calc(var(--_h) + 8px); }}",
        f".{c}__nums {{ display: flex; flex: none; gap: 6px; }}",
        f".{c}__num {{ box-sizing: border-box; width: 76px; height: 32px; padding: 0 10px; border: 1px solid color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 500; font-variant-numeric: tabular-nums; text-align: end; }}",
        f".{c}__num:hover {{ border-color: var(--muted, #666e7b); }}",
        f".{c}__num:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__num:disabled {{ cursor: not-allowed; }}",
        f".{c}__scale {{ display: flex; justify-content: space-between; gap: 12px; color: color-mix(in srgb, var(--muted, #666e7b) 85%, var(--fg, #111318)); font-size: 12.5px; font-variant-numeric: tabular-nums; }}",
        f".{c}__hint {{ margin: 0; color: color-mix(in srgb, var(--muted, #666e7b) 85%, var(--fg, #111318)); font-size: 13px; }}",
        f".{c}__msg {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; color: var(--_err); font-size: 13px; }}",
        f".{c}__msg svg {{ flex: none; width: 16px; height: 16px; margin-top: 1px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ .{c} {{ --_h: 44px; --_k: 28px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__input::-webkit-slider-thumb {{ transition: none; }} .{c}__input::-moz-range-thumb {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ --_rail: GrayText; --_fill: Highlight; }} .{c}__control::before, .{c}__input {{ forced-color-adjust: none; }} .{c}__input::-webkit-slider-thumb {{ background: Canvas; border-color: CanvasText; }} .{c}__input::-moz-range-thumb {{ background: Canvas; border-color: CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Price per seat", min=0, max=500, step=10, value=120, low=80, high=260, tick=100, format="€{v}", sep=",",
            hint="Per seat, per month, in steps of €10.", error="Plans start at €150 per seat.", min_label="Minimum price",
            max_label="Maximum price", num_suffix=" in euros")


def num(m, v):
    """The value as people read it: grouped thousands and the unit, from the content's format."""
    s = str(v)
    if m.get("sep") and len(s) > 3:
        out = ""
        while len(s) > 3:
            out = m["sep"] + s[-3:] + out
            s = s[:-3]
        s = s + out
    return m["format"].replace("{v}", s)


def pct(m, v):
    return (v - m["min"]) * 100 // (m["max"] - m["min"])


def render(look, m, uid="price"):
    """HTML for one slider in one state. m is BASE updated with the mode, state, content and parts."""
    m = {**BASE, **m}
    c = f"slider-{look['id']}"
    rng = m.get("mode") == "range"
    lo, hi = m["min"], m["max"]
    a = m["low"] if rng else lo
    b = m["high"] if rng else m["value"]
    err, off = bool(m.get("error_on")), bool(m.get("disabled"))
    mods = (f" {c}--range" if rng else "") + (f" {c}--ticks" if m.get("ticks_on") else "")
    attrs = [f'class="{c}{mods}"', 'data-ug="slider"', f'data-format="{_h.escape(m["format"])}"', f'data-sep="{_h.escape(m.get("sep") or "")}"',
             f'style="--_a: {pct(m, a) if rng else 0}; --_b: {pct(m, b)}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if rng:
        attrs.append(f'role="group" aria-labelledby="{uid}-label"')
    desc = f"{uid}-msg" if err else f"{uid}-hint"
    label = (f'<span class="{c}__label" id="{uid}-label">{_h.escape(m["label"])}</span>' if rng
             else f'<label class="{c}__label" for="{uid}">{_h.escape(m["label"])}</label>')
    head = label
    if m.get("value_on"):
        val = f"{num(m, a)} – {num(m, b)}" if rng else num(m, b)
        head += f'<span class="{c}__value" aria-hidden="true">{_h.escape(val)}</span>'
    flags = (' aria-invalid="true"' if err else "") + (" disabled" if off else "")

    def rinput(v, name):
        return (f'<input class="{c}__input" type="range" {name} min="{lo}" max="{hi}" step="{m["step"]}" value="{v}" '
                f'aria-valuetext="{_h.escape(num(m, v))}" aria-describedby="{desc}"{flags}>')
    if rng:
        inputs = rinput(a, f'aria-label="{_h.escape(m["min_label"])}"') + rinput(b, f'aria-label="{_h.escape(m["max_label"])}"')
    else:
        inputs = rinput(b, f'id="{uid}"')
    ticks = ""
    if m.get("ticks_on"):
        ticks = f'<span class="{c}__ticks" aria-hidden="true">' + "<i></i>" * ((hi - lo) // m["tick"] + 1) + "</span>"
    row = f'<div class="{c}__control">{ticks}{inputs}</div>'
    if m.get("number_on"):
        def nfield(v, name):
            return (f'<input class="{c}__num" type="number" inputmode="numeric" min="{lo}" max="{hi}" step="{m["step"]}" value="{v}" '
                    f'aria-label="{_h.escape(name + m["num_suffix"])}"{flags}>')
        row += f'<span class="{c}__nums">' + (nfield(a, m["min_label"]) + nfield(b, m["max_label"]) if rng else nfield(b, m["label"])) + "</span>"
    out = f'<div class="{c}__head">{head}</div><div class="{c}__row">{row}</div>'
    if m.get("scale_on"):
        out += f'<div class="{c}__scale"><span>{_h.escape(num(m, lo))}</span><span>{_h.escape(num(m, hi))}</span></div>'
    if err:
        out += f'<p class="{c}__msg" id="{uid}-msg">{SVG.format(cls=f"{c}__icon", s=16, p=ICONS["alert"])}<span>{_h.escape(m["error"])}</span></p>'
    else:
        out += f'<p class="{c}__hint" id="{uid}-hint">{_h.escape(m["hint"])}</p>'
    return f'<div {" ".join(attrs)}>{out}</div>'


def named(html):
    """Every input has a name: the label's for, or an aria-label."""
    ids = set(_re.findall(r'\sfor="([^"]+)"', html))
    for tag in _re.findall(r"<input[^>]*>", html):
        if "aria-label=" in tag:
            continue
        m = _re.search(r'\sid="([^"]+)"', tag)
        if not (m and m.group(1) in ids):
            return False
    return True


REQUIRED_CSS = ("-webkit-slider-thumb", "-moz-range-thumb", ":focus-visible", ":hover", ":active", ":disabled", 'aria-invalid="true"',
                "--range", "__ticks", "__num", ":dir(rtl)", "prefers-reduced-motion", "forced-colors", "pointer: coarse")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Dragging", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="error", name="Error", m=dict(error_on=True)),
]
PARITY_STATES = ("default", "disabled", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Monthly spend per seat before a manager has to approve the purchase", min=0, max=25000, step=500,
         value=12500, low=4000, high=18000, tick=5000, hint="Requests above this amount go to the finance team for review.",
         error="Set at least €1,000, or every purchase will need approval.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Preis pro Platz", format="{v} €", sep=".", hint="Pro Platz und Monat, in Schritten von 10 €.",
         error="Tarife beginnen bei 150 € pro Platz.", min_label="Mindestpreis", max_label="Höchstpreis", num_suffix=" in Euro")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="السعر لكل مقعد", format="{v} يورو", hint="لكل مقعد شهريًا، بخطوات من 10 يورو.",
         error="تبدأ الخطط من 150 يورو لكل مقعد.", min_label="أدنى سعر", max_label="أعلى سعر", num_suffix=" باليورو")),
]

CONTROLS = [
    dict(id="mode", name="Values", default="one", options=[
        dict(id="one", name="One", m={}),
        dict(id="range", name="Range", m=dict(mode="range"))]),
]

PARTS = [
    dict(id="value", name="Value", m=dict(value_on=True), on=True),
    dict(id="scale", name="Min and max", m=dict(scale_on=True), on=True),
    dict(id="ticks", name="Ticks", m=dict(ticks_on=True)),
    dict(id="number", name="Number field", m=dict(number_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the slider")
WIDTH_LABEL = "Container width"
JS = dict(file="slider.js", parts=["*"], required=True, note="Keeping the fill, the value text and the number fields in step needs", facts="keeps the fill, the value and the number fields in step")
FORCE_FIRST = ("__input", "__input")  # hover, focus and dragging show on the first thumb
ANATOMY_DEMO = dict(value_on=True, scale_on=True, ticks_on=True, number_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__label": "left", "__value": "right", "__control": "left", "__num": "right", "__scale": "left", "__hint": "left"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-slider.js composes the same way; tools/check.py compares the two."""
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
    """What render-slider.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(value_on=True, scale_on=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="formatted", title="Say the value as people read it", why="A screen reader reads a bare range as “120”; people mean “€120 per seat”.",
         rule="Set aria-valuetext to the formatted value (unit, currency, grouping) and update it with the value; show the same text on screen.",
         ms=[dict(ON), dict(ON, value=1250, max=5000, step=50, tick=1000)]),
    dict(id="large-range", title="Large ranges", why="On a 0–25,000 slider one pixel is 80 units, so nobody can land on 12,500 by dragging.",
         rule="Pair a large range with a number field and coarse steps; the slider sets roughly, the field sets exactly.",
         ms=[dict(CONTENT[0]["m"], **ON, number_on=True)]),
    dict(id="steps", title="Steps and ticks", why="A slider that snaps to tens without saying so feels broken when it skips 125.",
         rule="Say the step in the hint, and add ticks when the steps are few enough to count (about ten or fewer).",
         ms=[dict(ON, ticks_on=True), dict(ON, ticks_on=True, min=1, max=5, step=1, value=3, tick=1, format="{v}", hint="1 is lowest, 5 is highest.", label="Priority")]),
    dict(id="range", title="Two thumbs", why="Two unnamed thumbs both read as “Price per seat, slider”, so nobody can tell the ends apart.",
         rule="Group them under the visible label and name each thumb: “Minimum price” and “Maximum price”, each with its own value text.",
         ms=[dict(ON, mode="range")]),
    dict(id="overlap", title="Thumbs that meet", why="When the minimum passes the maximum the range turns inside out, and the top thumb hides the other.",
         rule="Stop the thumbs crossing (slider.js clamps them); equal values are allowed, and the last one moved stays on top.",
         ms=[dict(ON, mode="range", low=240, high=260)]),
    dict(id="typed", title="Typing an exact value", why="Dragging is hard with a tremor, on a trackpad, or for one exact number from an invoice.",
         rule="Offer a number field beside the slider for anything people copy from elsewhere; both stay in step and both are labelled.",
         ms=[dict(ON, number_on=True), dict(ON, mode="range", number_on=True)]),
    dict(id="touch", title="Touch targets", why="A 16px thumb under a fingertip is hidden and easy to miss.",
         rule="The whole row is the hit area (at least 24px tall); on coarse pointers the row grows to 44px and the thumb to 28px.",
         ms=[dict(ON, width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="“Preis pro Platz” plus “1.250 €” no longer fits on the line the English label used.",
         rule="Let the label wrap and keep the value on its own; format numbers per language (1.250 € in German).",
         ms=[dict(CONTENT[1]["m"], **ON, value=1250, max=5000, step=50, tick=1000)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the minimum is on the right, and the fill must grow from there.",
         rule="The native input mirrors with dir=\"rtl\"; draw the fill with a gradient that flips with :dir(rtl).",
         ms=[dict(CONTENT[2]["m"], **ON), dict(CONTENT[2]["m"], **ON, mode="range")]),
    dict(id="keyboard", title="Keyboard", why="Custom sliders built from divs often forget Page Up, Home and End, or skip focus entirely.",
         rule="Keep the native input: arrows move one step, Page Up and Page Down move further, Home and End jump to the ends.",
         ms=[dict(ON, ticks_on=True)]),
    dict(id="visible-value", title="Always show the value", why="A value that appears only in a tooltip while dragging is invisible to keyboard users and to anyone reading the form.",
         rule="Show the current value next to the label at all times, not only during a drag.",
         ms=[dict(ON)]),
    dict(id="error", title="Out of range for the plan", why="A slider can't hold an invalid value by itself, but a plan or a policy can still rule it out.",
         rule="Say what's allowed in words under the slider, link it with aria-describedby and mark the input aria-invalid.",
         ms=[dict(ON, error_on=True)]),
    dict(id="disabled", title="When it's locked", why="A greyed-out slider with no reason looks broken.",
         rule="Say why in the hint (“Set by your admin”), and keep the value readable.",
         ms=[dict(ON, disabled=True, hint="Set by your admin for all seats.")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours flatten the rail and the fill to the page colour, and the value disappears.",
         rule="Under forced-colors: active draw the rail in GrayText, the fill in Highlight and the thumb with a CanvasText border.",
         ms=[dict(ON), dict(ON, mode="range")]),
    dict(id="reduced-motion", title="Reduced motion", why="A thumb that grows and glows on every touch is motion people asked their system to stop.",
         rule="Under prefers-reduced-motion: reduce the thumb changes without a transition; the value still updates at once.",
         ms=[dict(ON)]),
]

SPEC = dict(
    use=["A value people tune by feel and can see the effect of: volume, opacity, a price filter.",
         "A range filter on a list: price, date span, size.",
         "Settings with a few clear steps, such as a 1 to 5 priority."],
    avoid=[("An exact number copied from elsewhere", "a number field (or pair one with the slider)"),
           ("A choice between a few named options", "a segmented control or radios"),
           ("A vertical slider in a form", "a horizontal one; vertical only where the metaphor is vertical, like a mixer"),
           ("A value with no visible effect", "a number field")],
    anatomy=[("Label", "__label", "Required", "Names the slider; a range names each thumb as well."),
             ("Value", "__value", "Optional", "The formatted value, always visible; hidden from screen readers, who get aria-valuetext."),
             ("Rail and thumb", "__control", "Required", "The native range input over a rail whose fill follows the value."),
             ("Number field", "__num", "Optional", "Types an exact value and stays in step with the thumb."),
             ("Min and max", "__scale", "Optional", "The ends of the scale in the same format."),
             ("Hint", "__hint", "Optional", "The unit and the step, or why it's locked.")],
    keys=[("← → or ↓ ↑", "One step down or up (mirrored in right-to-left)."),
          ("Page Down or Page Up", "A larger jump."),
          ("Home or End", "The minimum or the maximum."),
          ("Tab", "From one thumb to the next, then to the number fields.")],
    sr=[("A slider", "“Price per seat, €120, slider”, then the hint."),
        ("A range", "“Price per seat, group”, then “Minimum price, €80, slider” and “Maximum price, €260, slider”."),
        ("While moving", "The new value text, read by the screen reader itself; no live region is needed."),
        ("Error", "“Invalid entry” and the message.")],
    responsive=[("Width", "Fills its column up to 360px; the value stays beside the label."),
                ("Phones", "The row grows to 44px and the thumb to 28px on coarse pointers."),
                ("Zoom 200%", "The label wraps; the value and the number field keep their size."),
                ("High contrast", "GrayText rail, Highlight fill, CanvasText thumb border.")],
    dos=[(dict(ON, value_on=False), "Don't hide the value until someone drags.",
          dict(ON), "Do show it next to the label."),
         (dict(ON, mode="range", min_label="Price per seat", max_label="Price per seat"), "Don't give both thumbs the same name.",
          dict(ON, mode="range"), "Do name each end."),
         (dict(CONTENT[0]["m"], **ON), "Don't make people drag to an exact large number.",
          dict(CONTENT[0]["m"], **ON, number_on=True), "Do pair it with a number field."),
         (dict(ON, format="{v}", hint="In steps of 10."), "Don't leave out the unit.",
          dict(ON), "Do say the unit in the value.")],
)
