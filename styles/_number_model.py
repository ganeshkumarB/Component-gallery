"""Number input, complete: one anatomy, six looks that skin it, and the states and edge cases every look must
survive. styles/number.py imports this; tools/build.py renders it; src/assets/js/render-number.js is the
browser port of render() and compose() (tools/check.py compares the two).

Anatomy (steppers are left out in read-only fields and when placement is "none"):

  <div class="num-{look}[ num-{look}--split| --end][ num-{look}--s| --l]" data-ug="number"[ dir][ lang]>
    <label class="num-{look}__label" for="{id}">Label[ <span class="num-{look}__opt">(optional)</span>]</label>
    <div class="num-{look}__control">
      [<button class="num-{look}__step num-{look}__step--down" type="button" tabindex="-1" aria-label="Decrease …">]   split only
      <div class="num-{look}__box">
        [<span class="num-{look}__affix">€</span>]
        <input class="num-{look}__field" id="{id}" type="text" inputmode="numeric" role="spinbutton"
               aria-valuenow aria-valuemin aria-valuemax [aria-valuetext] data-step="1" …>
        [<span class="num-{look}__affix">seats</span>]
      </div>
      [split: the up button · end: the down and up buttons]
    </div>
    [<p class="num-{look}__msg" id="{id}-msg">alert svg + helper text or error</p>]
  </div>

Why type="text": type="number" can change a focused value on scroll in some browsers, can't show grouping
(1,250,000), reports an empty value when the text doesn't parse, and has tiny spin buttons. role="spinbutton"
keeps the semantics type="number" would have given; number.js adds the keys, the steppers, checking and
locale formatting. Values in the model are strings: value is what's shown, now the plain number ("" when
empty or not a number), min / max ("" for none) and step.
"""
import html as _h

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "minus": '<path d="M5 12h14"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
}
DANGER = "var(--danger, #b42318)"


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# frame: the element that draws the box (control, or box in Segmented). box: its resting look; hover / focus /
# error / err_focus: what changes. step / step_hover / step_active: the − and + buttons. div: the line between
# a button and the box. h: control height at size M. pad: inline padding of the value. align: value alignment.
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", h=40, pad=14, radius="10px", align="start",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {DANGER}; box-shadow: inset 0 0 0 1px {DANGER};", err_focus=f"outline-color: {DANGER};",
         step="", step_hover="background: var(--bg-2, #f4f5f7);",
         step_active="background: color-mix(in srgb, var(--bg-2, #f4f5f7) 80%, var(--fg, #111318));",
         div="1px solid var(--line, #e5e7eb)",
         note="The default for dense forms: one bordered box with − and + inside it. The --muted border keeps the field edge at 3:1 on light and dark."),
    dict(id="soft", name="Soft fill", family="Filled", h=40, pad=14, radius="10px", align="start",
         box="border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {DANGER}; background: color-mix(in srgb, {DANGER} 6%, var(--bg, #ffffff));", err_focus=f"outline-color: {DANGER};",
         step="align-self: center; width: calc(28px * var(--_k)); height: calc(28px * var(--_k)); min-height: 24px; margin-inline: calc(4px * var(--_k)); border-radius: 8px;",
         step_hover="background: color-mix(in srgb, var(--bg-2, #f4f5f7) 85%, var(--fg, #111318));",
         step_active="background: color-mix(in srgb, var(--bg-2, #f4f5f7) 72%, var(--fg, #111318));",
         div="",
         note="Quieter, for settings panels and cards: a filled field with small ghost buttons and no dividers. A fill alone is under 3:1, so a --muted baseline marks the edge."),
    dict(id="segmented", name="Segmented", family="Segmented", h=40, pad=12, radius="10px", align="start", frame="box", center=True,
         control="gap: calc(4px * var(--_k));",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {DANGER}; box-shadow: inset 0 0 0 1px {DANGER};", err_focus=f"outline-color: {DANGER};",
         step="width: calc(40px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg-2, #f4f5f7);",
         step_hover="border-color: var(--fg, #111318); background: color-mix(in srgb, var(--bg-2, #f4f5f7) 85%, var(--fg, #111318));",
         step_active="background: color-mix(in srgb, var(--bg-2, #f4f5f7) 70%, var(--fg, #111318));",
         div="",
         extra=[".{c}__step:disabled { border-color: var(--line, #e5e7eb); background: transparent; }"],
         note="The value and two separate buttons: the most obvious steppers, for counts people change by one or two (licences, crates, rooms). Takes the most width."),
    dict(id="pill", name="Pill", family="Rounded", h=40, pad=10, radius="999px", align="start", center=True,
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff); padding-inline: calc(4px * var(--_k));",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 2px var(--bg, #ffffff), 0 0 0 4px var(--accent, #2f62e8);",
         error=f"border-color: {DANGER};", err_focus=f"box-shadow: 0 0 0 2px var(--bg, #ffffff), 0 0 0 4px {DANGER};",
         step="align-self: center; width: calc(30px * var(--_k)); height: calc(30px * var(--_k)); min-height: 24px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); color: var(--accent, #2f62e8);",
         step_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 22%, var(--bg, #ffffff));",
         step_active="background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         div="",
         extra=[".{c}__step:disabled { background: transparent; }"],
         note="Round ends and tinted round buttons: a quantity picker for order lines and mobile-first flows. In long label-above forms the round ends look ragged."),
    dict(id="ledger", name="Ledger", family="Tabular", h=32, pad=8, radius="6px", align="end", mono=True,
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {DANGER}; background: color-mix(in srgb, {DANGER} 6%, var(--bg, #ffffff));", err_focus=f"outline-color: {DANGER};",
         step="width: calc(28px * var(--_k));", step_hover="background: var(--bg-2, #f4f5f7);",
         step_active="background: color-mix(in srgb, var(--bg-2, #f4f5f7) 80%, var(--fg, #111318));",
         div="1px solid var(--line, #e5e7eb)",
         extra=["@media (hover: hover) { .{c}__step { opacity: 0; } }",
                ".{c}:has(.{c}__box:hover, .{c}__step:hover, .{c}__field:focus) .{c}__step { opacity: 1; }"],
         note="Monospaced, right-aligned digits at 32px for order lines and finance tables, so columns of values line up. With a mouse the buttons appear on hover or focus; ↑ ↓ do the work."),
    dict(id="brutalist", name="Brutalist", family="Playful", h=44, pad=12, radius="0", align="start",
         box="border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 3px 3px 0 var(--fg, #111318);",
         hover="box-shadow: 4px 4px 0 var(--fg, #111318);",
         focus="outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px;",
         error=f"border-color: {DANGER}; box-shadow: 3px 3px 0 {DANGER};", err_focus=f"outline-color: {DANGER};",
         step="width: calc(44px * var(--_k)); background: #ffd60a; color: #111318;",
         step_hover="background: #ffe24d; color: #111111;", step_active="background: #f0c400; color: #111111;",
         div="2px solid var(--fg, #111318)",
         extra=[".{c}__step svg { stroke-width: 3; }",
                ".{c}__step:disabled { background: var(--bg-2, #f4f5f7); }",
                ".{c}__field { font-weight: 700; }"],
         note="Thick ink border, hard shadow and yellow buttons. Loud on purpose: campaign pages and playful products, one per screen."),
]
FAMILIES = ["Outline", "Filled", "Segmented", "Rounded", "Tabular", "Playful"]


def look_css(L):
    c = f"num-{L['id']}"
    F = f".{c}__{L.get('frame', 'control')}"   # the element that draws the box
    h, pad = L["h"], L["pad"]
    mono = ' font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;' if L.get("mono") else ""
    clip = " overflow: hidden;" if L.get("frame", "control") == "control" else ""
    inv = f'.{c}__field[aria-invalid="true"]'
    lines = [
        f".{c} {{ --_k: var(--density, 1); display: grid; gap: 6px; box-sizing: border-box; width: 260px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); }}",
        f".{c}--l .{c}__field {{ font-size: 16px; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__opt {{ font-weight: 400; color: var(--muted, #666e7b); }}",
        f".{c}__control {{ display: flex; align-items: stretch; box-sizing: border-box; min-height: calc({h}px * var(--_k));{clip} {L.get('control', '')} }}",
        f".{c}__box {{ flex: 1; display: flex; align-items: center; box-sizing: border-box; min-width: 0; cursor: text; }}",
        f"{F} {{ border-radius: {L['radius']}; {L['box']} transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        # digits never truncate: 1,250,0… would read as another number
        f".{c}__field {{ flex: 1; align-self: stretch; box-sizing: border-box; width: 100%; min-width: 0; margin: 0; padding: 0 calc({pad}px * var(--_k)); border: 0; background: transparent; color: inherit; font: inherit; font-size: 14px; font-weight: 500;{mono} font-variant-numeric: tabular-nums; text-align: {L['align']}; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__affix {{ flex: none; padding-inline: calc({pad}px * var(--_k)) calc(4px * var(--_k)); color: var(--muted, #666e7b); font-size: 14px;{mono} white-space: nowrap; }}",
        f".{c}__field + .{c}__affix {{ padding-inline: 0 calc({pad}px * var(--_k)); }}",
        f".{c}__affix + .{c}__field {{ padding-inline-start: 0; }}",
        f".{c}__field:has(+ .{c}__affix) {{ padding-inline-end: calc(4px * var(--_k)); }}",
        # the − and + buttons
        f".{c}__step {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: calc(36px * var(--_k)); min-width: 24px; margin: 0; padding: 0; border: 0; border-radius: 0; background: transparent; color: var(--fg, #111318); font: inherit; cursor: pointer; transition: background-color .15s, color .15s, opacity .15s; {L['step']} }}",
        f".{c}__step svg {{ width: 16px; height: 16px; }}",
        f".{c}__step:not(:disabled):hover {{ {L['step_hover']} }}",
        f".{c}__step:not(:disabled):active {{ {L['step_active']} }}",
        f".{c}__step:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        # at a limit: only the button that would leave the range is off; still visible, so the layout holds
        f".{c}__step:disabled {{ color: color-mix(in srgb, var(--muted, #666e7b) 55%, transparent); cursor: not-allowed; }}",
    ]
    if L["div"]:
        lines += [f".{c}--split .{c}__step--down {{ border-inline-end: {L['div']}; }}",
                  f".{c}--split .{c}__step--up, .{c}--end .{c}__step {{ border-inline-start: {L['div']}; }}"]
    if L.get("center"):
        lines.append(f".{c}--split .{c}__box:not(:has(.{c}__affix)) .{c}__field {{ text-align: center; }}")
    lines += [
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg[hidden] {{ display: none; }}",  # FG-14: number.js hides the message when it has nothing to say
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        # the alert icon is always in the message; it shows only while the value is invalid
        f".{c}:not(:has({inv})) .{c}__msg svg {{ display: none; }}",
        # hover and focus (hover follows the box, so the buttons keep their own)
        f".{c}:has(.{c}__box:hover) {F} {{ {L['hover']} }}",
        f".{c}:has(.{c}__field:focus-visible) {F} {{ {L['focus']} }}",
        # error: border + icon + a message that says how to fix it (never colour alone)
        f".{c}:has({inv}) {F} {{ {L['error']} }}",
        f".{c}:has({inv}:focus-visible) {F} {{ {L['err_focus'] or L['error']} }}",
        f".{c}:has({inv}) .{c}__msg {{ color: {DANGER}; font-weight: 500; }}",
        # disabled: unavailable for now; read-only: visible, focusable and copyable, with no buttons
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) {F} {{ background: var(--bg-2, #f4f5f7); border-color: transparent; box-shadow: none; opacity: .7; cursor: not-allowed; }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}:has(.{c}__field[readonly]) {F} {{ background: var(--bg-2, #f4f5f7); border-color: transparent; box-shadow: none; cursor: default; }}",
        f".{c}:has(.{c}__field[readonly]:focus-visible) {F} {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    lines += [
        # touch: at least size L, never under 44px tall, and 16px text, so iOS doesn't zoom on focus
        f"@media (pointer: coarse) {{ .{c} {{ --_k: max(1.2, var(--density, 1)); }} .{c}__control {{ min-height: max(44px, calc({h}px * var(--_k))); }} .{c}__field {{ font-size: 16px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ {F}, .{c}__step {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ {F} {{ border: 1px solid CanvasText; }} .{c}:has(.{c}__field:focus-visible) {F} {{ outline: 2px solid Highlight; outline-offset: 2px; }} .{c}__step {{ border-color: CanvasText; }} .{c}__step:disabled {{ color: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Seats", value="25", now="25", min="1", max="500", step="1", inputmode="numeric",
            prefix="", suffix="seats", hint="Between 1 and 500. Billed per seat each month.",
            down="Decrease seats", up="Increase seats")


def render(look, m, uid="seats"):
    """HTML for one look in one state. m is BASE updated with the controls, content, state and parts."""
    m = {**BASE, **m}
    c = f"num-{look['id']}"
    esc = _h.escape
    place, size = m.get("placement", "split"), m.get("size", "m")
    mods = (f" {c}--{place}" if place != "none" else "") + (f" {c}--{size}" if size != "m" else "")
    root = [f'class="{c}{mods}"', 'data-ug="number"']
    if m.get("dir"):
        root.append(f'dir="{m["dir"]}"')
    if m.get("lang"):
        root.append(f'lang="{m["lang"]}"')
    opt = f' <span class="{c}__opt">(optional)</span>' if m.get("optional") else ""
    label = f'<label class="{c}__label" for="{uid}">{esc(m["label"])}{opt}</label>'
    msg = m.get("error") or m.get("hint")
    now, lo, hi = m["now"], m["min"], m["max"]
    ok = now != ""
    at_min = ok and lo != "" and float(now) <= float(lo)
    at_max = ok and hi != "" and float(now) >= float(hi)
    pre, suf, val = m["prefix"], m["suffix"], m["value"]
    a = [f'class="{c}__field"', f'id="{uid}"', 'type="text"', f'inputmode="{m["inputmode"]}"', 'role="spinbutton"']
    if val:
        a.append(f'value="{esc(val)}"')
    if ok:
        a.append(f'aria-valuenow="{now}"')
    if lo != "":
        a.append(f'aria-valuemin="{lo}"')
    if hi != "":
        a.append(f'aria-valuemax="{hi}"')
    if ok and val and (pre or suf):
        a.append(f'aria-valuetext="{esc(pre + val + (" " + suf if suf else ""))}"')  # the unit, which the affix can't give
    for k in ("required", "disabled", "readonly"):
        if m.get(k):
            a.append(k)
    if m.get("error") or m.get("invalid"):
        a.append('aria-invalid="true"')
    if msg:
        a.append(f'aria-describedby="{uid}-msg"')
    a += ['autocomplete="off"', 'spellcheck="false"', f'data-step="{m["step"]}"']

    def step(kind, off):
        return (f'<button class="{c}__step {c}__step--{kind}" type="button" tabindex="-1" aria-label="{esc(m[kind])}"'
                f'{" disabled" if off else ""}>{icon("minus" if kind == "down" else "plus")}</button>')
    steps = place != "none" and not m.get("readonly")
    down = step("down", m.get("disabled") or at_min)
    up = step("up", m.get("disabled") or at_max)
    out = [f'<div {" ".join(root)}>', f"  {label}", f'  <div class="{c}__control">']
    if steps and place == "split":
        out.append(f"    {down}")
    out.append(f'    <div class="{c}__box">')
    if pre:
        out.append(f'      <span class="{c}__affix">{esc(pre)}</span>')
    out.append(f'      <input {" ".join(a)}>')
    if suf:
        out.append(f'      <span class="{c}__affix">{esc(suf)}</span>')
    out.append("    </div>")
    if steps:
        out += [f"    {down}", f"    {up}"] if place == "end" else [f"    {up}"]
    out.append("  </div>")
    if msg:
        hint = f' data-hint="{esc(m.get("hint", ""))}"' if m.get("error") else ""  # number.js restores it once the value is fixed
        out.append(f'  <p class="{c}__msg" id="{uid}-msg"{hint}>{icon("alert")}{esc(msg)}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every rendered field has a visible label pointing at it."""
    return '__label" for="' in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', "focus-visible", ":hover", ":active", "__step",
                "--s ", "--l ", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="empty", name="Empty", m=dict(value="", now="")),
    dict(id="limit", name="At the limit", m=dict(value="500", now="500", hint="500 is the most your plan allows. Contact sales for more seats.")),
    dict(id="disabled", name="Disabled", m=dict(disabled=True, hint="You can change seats once the trial ends on 30 June.")),
    dict(id="readonly", name="Read-only", m=dict(value="500", now="500", readonly=True, hint="Set by your contract. Only workspace owners can change it; ask Priya Nair.")),
    dict(id="error", name="Out of range", m=dict(value="650", now="650", error="Enter 500 or fewer. Your plan allows up to 500 seats.")),
]

CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Seats reserved for contractors and external auditors in the Field Operations workspace",
         value="1,250", now="1250", max="5000", hint="Between 1 and 5,000. Contractor seats are billed to the Northwind Traders cost centre every month.",
         down="Decrease contractor seats", up="Increase contractor seats")),
    dict(id="translated", name="Translated (+30%)", m=dict(lang="de", label="Anzahl der Arbeitsplätze", suffix="Plätze",
         hint="Zwischen 1 und 500. Abrechnung monatlich pro Arbeitsplatz.",
         down="Anzahl der Arbeitsplätze verringern", up="Anzahl der Arbeitsplätze erhöhen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="عدد المقاعد", suffix="مقاعد", hint="بين 1 و500. يُحتسب كل مقعد شهريًا.",
         down="تقليل عدد المقاعد", up="زيادة عدد المقاعد")),
    dict(id="price", name="Currency", m=dict(label="Unit price", prefix="$", suffix="", value="1,249.50", now="1249.5", min="0", max="",
         step="0.01", inputmode="decimal", hint="Excluding tax, rounded to the cent.", down="Decrease unit price", up="Increase unit price")),
    dict(id="percent", name="Percentage", m=dict(label="Discount", suffix="%", value="12.5", now="12.5", min="0", max="100", step="0.5",
         inputmode="decimal", hint="Applied to the Acme Logistics annual plan. Steps of 0.5%.", down="Decrease discount", up="Increase discount")),
]

CONTROLS = [
    dict(id="steppers", name="Steppers", default="split", options=[
        dict(id="split", name="Both sides", m={}),
        dict(id="end", name="At the end", m=dict(placement="end")),
        dict(id="none", name="None", m=dict(placement="none"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

# Parts the Inspector switches on and off (Label is always on; Helper text and Unit are on by default)
PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="")),
    dict(id="unit", name="Unit or currency", on=True, off=dict(prefix="", suffix="")),
    dict(id="optional", name="Optional marker", m=dict(optional=True)),
    dict(id="required", name="Required", m=dict(required=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Label", "names the value")
INSPECT_CONTENT = ["long", "translated", "rtl", "price", "percent"]
ANATOMY_DEMO = dict(label="Discount", optional=True, value="12.5", now="12.5", min="0", max="100", step="0.5", inputmode="decimal",
                    suffix="%", hint="Steps of 0.5%.", down="Decrease discount", up="Increase discount")
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__opt": "right", "__control": "left", "__step--down": "top", "__affix": "top", "__field": "top",
                 "__step--up": "top", "__msg": "left"}
ANATOMY_PICK = {"__affix": 0}
FORCE_FIRST = ("__box", "__field", "")   # hover and focus show on the box and field, not on the − and + buttons
JS = dict(file="number.js", parts=["*"], required=True, note="The steppers, the arrow keys, checking and formatting need",
          facts="adds the steppers and arrow keys, and checks and formats the value")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-number.js composes the same way; tools/check.py compares the two."""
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
    """What render-number.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_PRICE = CONTENT[3]["m"]
_PERCENT = CONTENT[4]["m"]
EDGES = [
    dict(id="long-label", title="Long label and long value", why="Labels grow once legal and finance have reviewed them, and a value cut to “1,250,0…” reads as a different number.",
         rule="The label wraps above the field and is never cut. Digits are never truncated: size the field for the largest allowed value and let the value scroll inside it.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German runs 30–40% longer, and the unit beside the value and the button names grow with the label.",
         rule="Let the label and helper text wrap, keep the unit on one line beside the value, and translate the − and + aria-labels with the label.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="Arabic and Hebrew readers expect the field mirrored, but a number's digits still run left to right.",
         rule="Logical properties mirror the row: − sits at the start (the right) and + at the end. The bidi algorithm keeps the digits in order, and the − and + glyphs don't mirror.",
         ms=[CONTENT[2]["m"]]),
    dict(id="locale", title="Decimal comma and grouping", why="In German 1.234,5 is one thousand two hundred and thirty-four and a half. Read with English rules it becomes 1.2345, and type=\"number\" can't show grouping at all.",
         rule="Parse and format with the field's lang: number.js reads the separators from Intl.NumberFormat, accepts the value written that way, formats it on blur and rejects a misplaced separator instead of guessing. Send the server a plain 1234.5. The currency goes where the locale puts it.",
         ms=[dict(lang="de", label="Budget", value="1.234,50", now="1234.5", min="0", max="", step="0.01", inputmode="decimal", suffix="€",
                  hint="Netto, auf den Cent gerundet.", down="Budget verringern", up="Budget erhöhen"),
             dict(label="Budget", value="1,234.50", now="1234.5", min="0", max="", step="0.01", inputmode="decimal", prefix="€", suffix="",
                  hint="Excluding tax, rounded to the cent.", down="Decrease budget", up="Increase budget")]),
    dict(id="out-of-range", title="Out of range", why="Someone types 650 when the plan allows 500. Clamping it to 500 saves a number they never chose; blocking the keystroke hides why.",
         rule="Keep what they typed, set aria-invalid and say the limit and the way back (“Enter 500 or fewer”). ↓ or − returns straight to 500. Check on blur, then on every keystroke until it's valid.",
         ms=[STATES[7]["m"]]),
    dict(id="not-a-number", title="Letters and fractions", why="People type “twenty”, paste “12 seats” or enter 12.5 in a whole-number field. type=\"number\" reports an empty value for text it can't parse, so the product can't say what's wrong.",
         rule="Use type=\"text\" so the typed text survives, keep it on screen and say exactly what to change. A whole-number field says so when a decimal arrives.",
         ms=[dict(value="twenty", now="", error="Enter the number of seats in digits, like 20."),
             dict(value="12.5", now="12.5", error="Seats are whole numbers. Enter 12 or 13.")]),
    dict(id="large", title="Very large values", why="Contract values and quotas reach billions. Ungrouped digits are hard to check, and above 9,007,199,254,740,991 JavaScript numbers silently lose precision.",
         rule="Group digits on blur, use tabular figures and size the field for the largest value. Keep values beyond Number.MAX_SAFE_INTEGER as strings end to end; number.js leaves them unformatted and doesn't step them.",
         ms=[dict(label="Annual contract value", prefix="$", suffix="", value="1,250,000,000", now="1250000000", min="0", max="", step="1000",
                  hint="Acme Logistics, three-year agreement, whole dollars.", down="Decrease annual contract value", up="Increase annual contract value")]),
    dict(id="negative", title="Negative values", why="Stock adjustments, offsets and credits go below zero. The iOS number keypads have no minus key, and red alone doesn't say “negative” to everyone.",
         rule="Accept a leading minus (hyphen or the − sign) and show the sign itself, never just red or brackets. Where negatives are allowed, use inputmode=\"text\" or add a ± button.",
         ms=[dict(label="Stock adjustment", value="-40", now="-40", min="-1000", max="1000", inputmode="text", suffix="units",
                  hint="Negative removes stock. Between -1,000 and 1,000.", down="Decrease stock adjustment", up="Increase stock adjustment")]),
    dict(id="precision", title="Decimal steps", why="In JavaScript 0.1 + 0.2 is 0.30000000000000004, so a naive stepper shows long tails and drifts off the step.",
         rule="Round every step to the step's decimal places and show that many decimals (19.99, 12.5). Store money in minor units, such as cents, on the server.",
         ms=[_PERCENT, dict(_PRICE, value="19.99", now="19.99")]),
    dict(id="limit", title="At a limit", why="At 500 seats + can't do anything. A live button that does nothing looks broken, and one that disappears makes the layout jump.",
         rule="Disable only the button that would leave the range, keep the other and the field live, and say the limit in the helper text. The buttons never take focus, so disabling one never strands it.",
         ms=[STATES[4]["m"], dict(value="1", now="1", hint="1 is the minimum: every workspace needs one seat.")]),
    dict(id="keyboard", title="One tab stop, arrow keys", why="People who live in spreadsheets expect ↑ ↓ to nudge a number, and a field that takes three Tab stops (−, value, +) slows every form.",
         rule="The field is a role=\"spinbutton\": ↑ ↓ step, Page Up and Page Down step by ten, Home and End go to the minimum and maximum. The buttons are tabindex=\"-1\" because the keys do the same job; with Shift or another modifier the keys keep their text-editing meaning.",
         ms=[{}]),
    dict(id="type-number", title="Why not type=\"number\"", why="In some browsers the scroll wheel changes a focused number field as people scroll the page. It also can't show grouping, reads as empty when the text doesn't parse, accepts “1e5”, and its spin buttons are too small to tap.",
         rule="Use type=\"text\" with inputmode for the keypad, role=\"spinbutton\" with aria-valuenow, -min and -max for the semantics, and number.js for the keys. The GOV.UK Design System gives the same advice.",
         ms=[dict(placement="none")]),
    dict(id="permission", title="Set by someone else", why="Seat counts and credit limits often belong to billing admins or the contract. A disabled field can't be focused or copied, and a hidden one makes people think the setting doesn't exist.",
         rule="Show the value read-only, without the buttons, and say who can change it. Use disabled only when the field is unavailable for now, and say why.",
         ms=[STATES[6]["m"], STATES[5]["m"]]),
    dict(id="touch", title="Touch screens", why="Native spin buttons are tiny, and text under 16px makes iOS Safari zoom the page when the field takes focus.",
         rule="On coarse pointers every look grows to at least size L, never under 44px tall, with wider buttons and 16px text. inputmode brings up the number keypad: numeric for whole numbers, decimal for prices.",
         ms=[dict(size="l", width=200)]),
    dict(id="empty-zero", title="Empty is not zero", why="A blank quantity saved as 0 can cancel an order line, a 0 shown as blank looks unset, and a pre-filled 0 hides that nobody answered.",
         rule="Keep empty and 0 apart: empty has no aria-valuenow, the first step from empty sets the minimum (or 0), a required empty field says what to enter, and an optional one says what empty means.",
         ms=[dict(STATES[3]["m"], required=True, error="Enter the number of seats, from 1 to 500."),
             dict(_PERCENT, value="", now="", optional=True, hint="Leave empty for no discount.")]),
]

SPEC = dict(
    use=["Quantities, prices, percentages and limits that people adjust: seats, stock, discounts, quotas.",
         "A value with a known range, where ↑ ↓ and − + save typing and say the limits.",
         "Money and measurements, with the unit or currency beside the value."],
    avoid=[("IDs, account numbers, postcodes and codes", "a text input with inputmode=\"numeric\"; they aren't amounts and keep leading zeros"),
           ("Picking one of a few fixed values (1, 5, 10)", "a select or segmented control"),
           ("Choosing a rough value on a wide range", "a slider, with this field beside it for exact entry"),
           ("Dates and times", "a date picker")],
    anatomy=[("Label", "__label", "Required", "Names the value, and the unit when there's no affix."),
             ("Optional marker", "__opt", "Optional", "Marks the minority, here (optional)."),
             ("Control", "__control", "Required", "The row: the buttons and the box with the affixes and the field. Draws the border in most looks."),
             ("Decrease", "__step--down", "Optional", "A real <button>, tabindex=\"-1\", named “Decrease seats”; disabled at the minimum."),
             ("Unit or currency", "__affix", "Optional", "Outside the value, so it can't be deleted; repeated in aria-valuetext."),
             ("Field", "__field", "Required", "<input type=\"text\" role=\"spinbutton\"> with inputmode, aria-valuenow, -min and -max."),
             ("Increase", "__step--up", "Optional", "Disabled at the maximum. Both buttons sit at the end with Steppers: At the end."),
             ("Message", "__msg", "Optional", "Helper text with the range, replaced by an error that says how to fix it.")],
    keys=[("Tab / Shift+Tab", "Moves into and out of the field. The − and + buttons are skipped; the arrow keys do the same job."),
          ("↑ / ↓", "Steps the value up or down by the step. A value outside the range steps back to the nearest limit."),
          ("Page Up / Page Down", "Steps by ten times the step."),
          ("Home / End", "Sets the minimum or the maximum when the field has one; otherwise moves the caret as usual."),
          ("Typing, ← →", "Native text editing. Separators and a minus sign are accepted; the value is checked and formatted when focus leaves."),
          ("Enter", "Submits the form, as in any text field.")],
    sr=[("Default", "“Seats, spin button, 25 seats. Between 1 and 500. Billed per seat each month.” Wording varies a little between screen readers."),
        ("Stepping", "number.js updates aria-valuenow and aria-valuetext on the focused field, so screen readers read the new value."),
        ("Unit", "The affix sits outside the field, so the unit is repeated in aria-valuetext (“25 seats”, “$1,249.50”)."),
        ("Out of range", "“Seats, spin button, invalid entry, 650 seats. Enter 500 or fewer. Your plan allows up to 500 seats.”"),
        ("Buttons", "Reached in browse mode as “Decrease seats, button”; at a limit the screen reader says it's unavailable (dimmed)."),
        ("Read-only", "“Seats, spin button, read only, 500 seats. Set by your contract…”")],
    responsive=[("Touch", "Coarse pointers get at least size L: 44px or taller, wider buttons and 16px text, so iOS Safari doesn't zoom."),
                ("Keypad", "inputmode=\"numeric\" for whole numbers, \"decimal\" for prices; \"text\" when negatives are allowed."),
                ("Narrow", "The field follows its container (max-width: 100%); affixes and buttons never shrink, the value scrolls inside."),
                ("Zoom 200% and 400%", "Heights are minimums, so larger text grows the control instead of clipping it (WCAG 1.4.10)."),
                ("High contrast", "In Windows forced colours the box gets a CanvasText border, the focus ring uses Highlight and disabled buttons GrayText.")],
    dos=[(dict(value="650", now="650", invalid=True, hint=""), "Don't mark an out-of-range value with a red border alone.",
          STATES[7]["m"], "Do say the limit and how to get back in range."),
         (dict(value="500", now="500", hint=""), "Don't disable + at the limit without saying what the limit is.",
          STATES[4]["m"], "Do say the limit, and keep − and the field live."),
         (dict(label="Session timeout", value="30", now="30", min="5", max="480", suffix="", hint="",
               down="Decrease session timeout", up="Increase session timeout"), "Don't leave the unit to guesswork: 30 seconds or 30 minutes?",
          dict(label="Session timeout", value="30", now="30", min="5", max="480", suffix="minutes", hint="Between 5 and 480 minutes.",
               down="Decrease session timeout", up="Increase session timeout"), "Do show the unit beside the value and say the range."),
         (dict(value="500", now="500", disabled=True, hint=""), "Don't disable a value people need to read or copy.",
          STATES[6]["m"], "Do make it read-only and say who can change it.")],
)
