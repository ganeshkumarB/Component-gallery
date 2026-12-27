"""Text input, complete: one markup structure (the anatomy), seven looks that skin it, and the states and
edge cases every look must survive. styles/input.py imports this; tools/build.py renders it.

Anatomy (every part but the field and its label is optional):

  <div class="input-{look}[ input-{look}--success| --loading]"[ dir="rtl"]>
    <label class="input-{look}__label" for="{id}">Label[ <span class="input-{look}__opt">(optional)</span>]</label>
    <div class="input-{look}__control">
      [<span class="input-{look}__icon">svg</span>]
      [<span class="input-{look}__affix">prefix</span>]
      <input class="input-{look}__field" id="{id}" aria-describedby="{id}-msg"[ aria-invalid="true"]…>
      [<span class="input-{look}__affix">suffix</span>]
      [<span class="input-{look}__status">icon or spinner</span>]
      [<button class="input-{look}__action" type="button" data-ug="clear|reveal">svg</button>]
    </div>
    [<div class="input-{look}__foot"><p class="input-{look}__msg" id="{id}-msg">…</p>[<span class="input-{look}__count" id="{id}-count">n / max</span>]</div>]
  </div>

Floating looks put the label inside the control, after the icon, and need placeholder=" ".
"""
import html as _h

ERR, OK = "var(--danger, #b42318)", "var(--success, #067647)"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "check": '<path d="m5 12 4 4L19 7"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "eye": '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# box: the control's resting look. hover / focus / error / success: what changes. pad: inline padding.
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", h=40, pad=14, radius="10px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR};", err_focus=f"outline-color: {ERR};",
         success=f"border-color: {OK};",
         note="The default. The resting border uses --muted, so the field edge passes 3:1 (WCAG 1.4.11) on light and dark; the safest choice for dense forms."),
    dict(id="soft", name="Soft fill", family="Filled", h=40, pad=14, radius="10px",
         box="border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {ERR}; background: color-mix(in srgb, {ERR} 6%, var(--bg, #fff));", err_focus=f"outline-color: {ERR};",
         success=f"border-color: {OK};",
         note="Quieter than an outline: good inside cards and settings panels. A fill alone is too faint to mark the field (under 3:1), so a --muted baseline carries the edge."),
    dict(id="underline", name="Underline", family="Underline", h=40, pad=0, radius="0",
         box="border: 0; border-bottom: 1px solid var(--muted, #666e7b); background: transparent;",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         error=f"border-bottom-color: {ERR}; box-shadow: inset 0 -2px 0 {ERR};", err_focus=f"outline: 2px solid {ERR}; outline-offset: 2px;",
         success=f"border-bottom-color: {OK};",
         note="Light and editorial. The resting line uses --muted, not --line, so the field edge keeps 3:1 contrast; focus thickens it to 2px."),
    dict(id="float-outline", name="Floating outline", family="Floating", h=48, pad=14, radius="10px", float="outline",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8);",
         error=f"border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR};", err_focus=f"outline: 2px solid {ERR}; outline-offset: 2px;",
         success=f"border-color: {OK};",
         note="The label sits in the field and moves onto the border. It saves a row, but the label shrinks: keep labels short and never rely on the placeholder."),
    dict(id="float-filled", name="Floating filled", family="Floating", h=52, pad=14, radius="10px 10px 0 0", float="filled",
         box="border: 0; border-bottom: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-bottom-color: var(--fg, #111318);",  # FG-34: a darker fill took the label under 4.5:1
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         error=f"border-bottom-color: {ERR}; box-shadow: inset 0 -2px 0 {ERR};", err_focus=f"outline: 2px solid {ERR}; outline-offset: 2px;",
         success=f"border-bottom-color: {OK};",
         note="A filled field with the label inside, in the Material tradition. Tall (52px), so it suits mobile and sparse forms more than dense admin screens."),
    dict(id="pill", name="Pill", family="Rounded", h=40, pad=18, radius="999px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8);",
         error=f"border-color: {ERR}; background: var(--bg, #fff);", err_focus=f"box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px {ERR};",
         success=f"border-color: {OK};",
         note="Friendly and compact, best for search and single-field forms. In long forms the round ends make columns look ragged."),
    dict(id="mono", name="Mono", family="Developer", h=36, pad=10, radius="8px", mono=True,
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;",
         error=f"border-color: {ERR};", err_focus=f"outline-color: {ERR};",
         success=f"border-color: {OK};",
         note="Monospace and a little denser (36px) for IDs, keys, paths and settings screens where values are code."),
]
FAMILIES = ["Outline", "Filled", "Underline", "Floating", "Rounded", "Developer"]


def look_css(L):
    c = f"input-{L['id']}"
    h, pad, fl = L["h"], L["pad"], L.get("float")
    font = "font: 500 13px/1.4 ui-monospace, SFMono-Regular, Menlo, monospace;" if L.get("mono") else "font: inherit; font-size: 14px;"
    filled = f".{c}:has(.{c}__field:focus, .{c}__field:not(:placeholder-shown))"
    lines = [
        f".{c} {{ display: grid; gap: 6px; width: 260px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__opt {{ font-weight: 400; color: var(--muted, #666e7b); }}",
        f".{c}__control {{ position: relative; box-sizing: border-box; display: flex; align-items: center; gap: 8px; min-height: {h}px; padding-inline: {pad}px; border-radius: {L['radius']}; {L['box']} transition: border-color .15s, background-color .15s, box-shadow .15s; cursor: text; }}",
        f".{c}__control:hover {{ {L['hover']} }}",
        f".{c}:has(.{c}__field:focus-visible) .{c}__control {{ {L['focus']} }}",
        f".{c}__field {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; height: {h - 2}px; margin: 0; padding: 0; border: 0; background: transparent; color: inherit; {font} text-overflow: ellipsis; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__field:is(textarea) {{ height: auto; min-height: 76px; padding-block: 9px; line-height: 20px; resize: vertical; }}",
        f".{c}__control:has(textarea) {{ align-items: flex-start; }}",
        f".{c}__field:-webkit-autofill {{ -webkit-text-fill-color: var(--fg, #111318); transition: background-color 9999s; }}",
        f".{c}__control:has(.{c}__field:autofill) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #fff)); }}",
        f".{c}__icon, .{c}__status {{ flex: none; display: grid; place-items: center; color: var(--muted, #666e7b); }}",
        f".{c}__affix {{ flex: none; color: var(--muted, #666e7b); font-size: 14px; white-space: nowrap; }}",
        f".{c}__action {{ flex: none; display: grid; place-items: center; width: 28px; height: 28px; margin-inline-end: -6px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__action[hidden] {{ display: none; }}",  # FG-14: input.js hides the clear button while the field is empty
        f".{c}__action:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__action:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}",
        f".{c}__action[aria-pressed=\"true\"] {{ color: var(--accent, #2f62e8); }}",
        f".{c}__foot {{ display: flex; align-items: flex-start; gap: 12px; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        # a counted field always carries the alert icon; it shows only while the field is over the limit
        f".{c}[data-ug=\"field\"]:not(.{c}--success):not(:has(.{c}__field[aria-invalid=\"true\"])) .{c}__msg svg {{ display: none; }}",
        f".{c}__count {{ flex: none; margin-inline-start: auto; font-variant-numeric: tabular-nums; }}",
        # error: border + icon + message that says how to fix it (never colour alone)
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__control {{ {L['error']} }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control {{ {L['err_focus'] or L['error']} }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) :is(.{c}__msg, .{c}__count) {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-weight: 500; }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__status {{ color: {ERR}; }}",
        # success
        f".{c}--success .{c}__control {{ {L['success']} }}",
        f".{c}--success .{c}__msg {{ color: color-mix(in srgb, {OK} 72%, var(--fg, #111318)); font-weight: 500; }}",
        f".{c}--success .{c}__status {{ color: {OK}; }}",
        # loading: a spinner in the status slot; the field stays editable
        f".{c}__spin {{ box-sizing: border-box; width: 14px; height: 14px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-top-color: var(--muted, #666e7b); }} .{c}__control, .{c}__label {{ transition: none; }} }}",
        # disabled: unavailable for now; read-only: visible, selectable, copyable, not editable
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ background: var(--bg-2, #f4f5f7); border-color: transparent; box-shadow: none; opacity: .7; cursor: not-allowed; }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}:has(.{c}__field[readonly]) .{c}__control {{ background: var(--bg-2, #f4f5f7); border-color: transparent; box-shadow: none; cursor: default; }}",
        f".{c}:has(.{c}__field[readonly]:focus-visible) .{c}__control {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
        # forced colours (Windows high contrast): keep the box and the focus ring visible
        f"@media (forced-colors: active) {{ .{c}__control {{ border: 1px solid CanvasText; }} .{c}:has(.{c}__field:focus-visible) .{c}__control {{ outline: 2px solid Highlight; }} }}",
    ]
    if fl:
        top_on = "0" if fl == "outline" else "13px"
        bg = "background: var(--bg, #fff); padding-inline: 4px; margin-inline-start: -4px;" if fl == "outline" else ""
        field_pad = "padding-top: 0;" if fl == "outline" else "padding-top: 18px;"
        lines += [
            f".{c}__control > .{c}__label {{ position: absolute; inset-inline-start: {pad}px; top: 50%; max-width: calc(100% - {pad * 2}px); {bg} color: var(--muted, #666e7b); font-size: 14px; font-weight: 400; line-height: 18px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; pointer-events: none; transform: translateY(-50%); transform-origin: top left; transition: top .15s ease-out, transform .15s ease-out, color .15s; }}",
            f".{c}:dir(rtl) .{c}__control > .{c}__label {{ transform-origin: top right; }}",
            f".{c}__control:has(.{c}__icon) > .{c}__label {{ inset-inline-start: {pad + 24}px; }}",
            f".{c}__control:has(textarea) > .{c}__label {{ top: 20px; }}",
            f"{filled} .{c}__control > .{c}__label {{ top: {top_on}; inset-inline-start: {pad}px; transform: translateY(-50%) scale(.8); color: var(--fg, #111318); }}" if fl == "outline"
            else f"{filled} .{c}__control > .{c}__label {{ top: {top_on}; transform: translateY(-50%) scale(.78); }}",
            f".{c}:has(.{c}__field:focus-visible) .{c}__control > .{c}__label {{ color: var(--accent, #2f62e8); }}",
            f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__control > .{c}__label {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); }}",
            f".{c}__field::placeholder {{ color: transparent; }}",
            f".{c}__field:not(:is(textarea)) {{ {field_pad} }}",
            f".{c}:not({filled.replace('.' + c, '', 1)}) .{c}__affix {{ opacity: 0; }}",
            f".{c}:has(.{c}__field:disabled, .{c}__field[readonly]) .{c}__control > .{c}__label {{ background: transparent; }}",
        ]
        if fl == "filled":
            lines.append(f".{c}__control:has(textarea) {{ padding-top: 14px; }}")
    if L["pad"] == 0:
        # no inline padding, so a fill would touch the text: read-only and disabled change the line instead
        lines += [f".{c}__action {{ margin-inline-end: 0; }}",
                  f".{c}:has(.{c}__field[readonly]) .{c}__control {{ background: transparent; border-bottom: 1px dashed var(--muted, #666e7b); }}",
                  f".{c}:has(.{c}__field:disabled) .{c}__control {{ background: transparent; border-bottom: 1px dotted var(--muted, #666e7b); }}"]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Workspace name", placeholder="acme-design", hint="Lowercase letters, numbers and dashes.", autocomplete="off")


def render(look, m, uid="workspace"):
    """HTML for one look in one state. m is BASE updated with the state or edge case."""
    m = {**BASE, **m}
    c = f"input-{look['id']}"
    fl = look.get("float")
    mods = "".join(f" {c}--{k}" for k in ("success", "loading") if m.get(k))
    dir_ = f' dir="{m["dir"]}"' if m.get("dir") else ""
    ug = ' data-ug="field"' if m.get("count") else ""
    opt = f' <span class="{c}__opt">(optional)</span>' if m.get("optional") else ""
    label = "" if m.get("aria_only") else f'<label class="{c}__label" for="{uid}">{_h.escape(m["label"])}{opt}</label>'
    msg = m.get("error") or m.get("success_msg") or m.get("hint")
    msg_icon = icon("alert") if m.get("error") else icon("check") if m.get("success_msg") else icon("alert") if m.get("count") else ""
    described = " ".join(x for x in (f"{uid}-msg" if msg else "", f"{uid}-count" if m.get("count") else "", m.get("describe", "")) if x)
    tag = "textarea" if m.get("multiline") else "input"
    attrs = [f'class="{c}__field"', f'id="{uid}"']
    if tag == "input":
        attrs.append(f'type="{m.get("type", "text")}"')
        if m.get("value"):
            attrs.append(f'value="{_h.escape(m["value"])}"')
    else:
        attrs.append('rows="3"')
    if m.get("inputmode"):
        attrs.append(f'inputmode="{m["inputmode"]}"')
    ph = " " if fl else m.get("placeholder", "")
    if ph:
        attrs.append(f'placeholder="{_h.escape(ph)}"')
    for k in ("required", "disabled", "readonly"):
        if m.get(k):
            attrs.append(k)
    if m.get("aria_only"):
        attrs.append(f'aria-label="{_h.escape(m.get("placeholder", ""))}"')
    if m.get("error") or m.get("invalid"):
        attrs.append('aria-invalid="true"')
    if described:
        attrs.append(f'aria-describedby="{described}"')
    if m.get("autocomplete"):
        attrs.append(f'autocomplete="{m["autocomplete"]}"')
    if m.get("spellcheck") is False:
        attrs.append('spellcheck="false"')
    if m.get("count"):
        attrs.append(f'data-max="{m["count"][1]}"')
    field = f'<{tag} {" ".join(attrs)}>' + (f'{_h.escape(m.get("value", ""))}</textarea>' if tag == "textarea" else "")
    parts = []
    if m.get("icon"):
        parts.append(f'<span class="{c}__icon">{icon(m["icon"])}</span>')
    if fl and label:
        parts.append(label)
    if m.get("prefix"):
        parts.append(f'<span class="{c}__affix">{_h.escape(m["prefix"])}</span>')
    parts.append(field)
    if m.get("suffix"):
        parts.append(f'<span class="{c}__affix">{_h.escape(m["suffix"])}</span>')
    if m.get("loading"):
        parts.append(f'<span class="{c}__status"><span class="{c}__spin" aria-hidden="true"></span></span>')
    elif m.get("error"):
        parts.append(f'<span class="{c}__status">{icon("alert")}</span>')
    elif m.get("success"):
        parts.append(f'<span class="{c}__status">{icon("check")}</span>')
    if m.get("action") == "clear":
        parts.append(f'<button class="{c}__action" type="button" data-ug="clear" aria-label="Clear {_h.escape(m["label"].lower())}">{icon("x", 14)}</button>')
    if m.get("action") == "reveal":
        parts.append(f'<button class="{c}__action" type="button" data-ug="reveal" aria-label="Show password" aria-pressed="false">{icon("eye")}</button>')
    out = [f'<div class="{c}{mods}"{dir_}{ug}>']
    if not fl and label:
        out.append(f"  {label}")
    out.append(f'  <div class="{c}__control">')
    out += [f"    {p}" for p in parts]
    out.append("  </div>")
    if msg or m.get("count"):
        foot = [f'<div class="{c}__foot">']
        if msg:
            live = ' aria-live="polite"' if m.get("loading") or m.get("success_msg") else ""
            hint_attr = f' data-hint="{_h.escape(m.get("hint", ""))}"' if m.get("count") else ""  # input.js restores it once the text fits
            foot.append(f'<p class="{c}__msg" id="{uid}-msg"{live}{hint_attr}>{msg_icon}{_h.escape(msg)}</p>')
        if m.get("count"):
            n, mx = len(m.get("value", "")), m["count"][1]  # the count always matches the text shown
            foot.append(f'<span class="{c}__count" id="{uid}-count">{n} / {mx}</span>')
        foot.append("</div>")
        out.append("  " + "".join(foot))
    out.append("</div>")
    return "\n".join(out)


# ------------------------------------------------------------------ states (the switcher on every card, and the matrix)
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="filled", name="Filled", m=dict(value="acme-design")),
    dict(id="disabled", name="Disabled", m=dict(value="acme-design", disabled=True, hint="Available once your email is verified.")),
    dict(id="readonly", name="Read-only", m=dict(value="acme-design", readonly=True, hint="Set by your admin. Ask an admin to change it.")),
    dict(id="error", name="Error", m=dict(value="Acme Design!", error="Use lowercase letters, numbers and dashes, like acme-design.")),
    dict(id="success", name="Success", m=dict(value="acme-design", success=True, success_msg="acme-design is available.")),
    dict(id="loading", name="Loading", m=dict(value="acme-design", loading=True, hint="Checking availability…")),
]

# Content cases on the card switcher (the same look, harder content)
CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Workspace name shown on invoices, receipts and payment failure emails", value="northwind-traders-procurement-and-finance-operations")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Name des Arbeitsbereichs", value="acme-design", hint="Nur Kleinbuchstaben, Zahlen und Bindestriche verwenden.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="اسم مساحة العمل", value="acme-design", hint="أحرف صغيرة وأرقام وشرطات فقط.", action="clear")),
    dict(id="affix", name="Prefix and suffix", m=dict(label="Workspace address", prefix="https://", suffix=".acme.app", value="acme-design", hint="This is where your team signs in.")),
    dict(id="icon-clear", name="Icon and clear", m=dict(label="Filter by owner", icon="search", value="Priya N.", action="clear", hint="")),
    dict(id="multiline", name="Multi-line + counter", m=dict(label="Description", multiline=True, value="Redesign of the billing settings, starting with invoice history and payment methods.", count=(84, 200), hint="Shown to everyone in the workspace.")),
]

# Parts the Inspector switches on and off (Label is always on; Helper text is on by default)
PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="")),
    dict(id="optional", name="Optional marker", m=dict(optional=True)),
    dict(id="required", name="Required", m=dict(required=True)),
    dict(id="icon", name="Leading icon", m=dict(icon="search")),
    dict(id="prefix", name="Prefix", m=dict(prefix="https://")),
    dict(id="suffix", name="Suffix", m=dict(suffix=".acme.app")),
    dict(id="clear", name="Clear button", m=dict(action="clear"), js=True),
    dict(id="counter", name="Character counter", m=dict(count=(0, 40)), js=True),
]


# Page settings read by tools/complete.py
INSPECT_CONTENT = ["long", "translated", "rtl", "multiline"]
ANATOMY_DEMO = dict(label="Workspace address", optional=True, icon="globe", prefix="https://", suffix=".acme.app", value="acme-design",
                    success=True, success_msg="acme-design is available.", action="clear", count=(11, 40), hint="")
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__opt": "right", "__control": "left", "__msg": "left", "__count": "right"}
JS = dict(file="input.js", parts=["clear", "counter"], note="Clear and counter need", facts="adds clear, reveal and counter")
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', "--success", "__spin", "focus-visible", ":hover", "prefers-reduced-motion", "forced-colors")


def named(html):
    """Every rendered field has a label or an aria-label."""
    return "<label" in html or "aria-label" in html


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: base, then content, then state, then the parts switched on.
    The page's render-input.js composes the same way; tools/check.py compares the two."""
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
    """What render-input.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "float") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long label and long value", why="Real labels get long once legal and product have reviewed them, and real values outgrow the field.",
         rule="Labels wrap and are never truncated. Values scroll inside the field; never cut them with an ellipsis while the field is focused.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer than English; fixed-width labels break first.",
         rule="Size fields to the content, not the English copy. Let helper text wrap to two lines.", ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="Arabic, Hebrew and Persian readers expect the label, icons and clear button mirrored.",
         rule="Use logical properties (padding-inline, inset-inline-start) so dir=\"rtl\" mirrors everything with no extra CSS.", ms=[CONTENT[2]["m"]]),
    dict(id="affix", title="Prefix and suffix", why="Units and fixed parts of a value (https://, .acme.app, USD) should not be typed or deleted by accident.",
         rule="Keep affixes outside the value. Say the unit in the label or hint too, because screen readers skip the affix.", ms=[CONTENT[3]["m"]]),
    dict(id="numbers", title="Numbers and units", why="Seats, prices and IDs need the right keyboard and aligned digits.",
         rule="Use inputmode=\"numeric\" with type=\"text\" for IDs and codes; type=\"number\" adds spinners and drops leading zeros.",
         ms=[dict(label="Seats", value="1,250", suffix="seats", inputmode="numeric", hint="Billed monthly per seat.")]),
    dict(id="required", title="Required and optional", why="In enterprise forms most fields are required; marking every one adds noise.",
         rule="Mark the minority. Here most fields are required, so only optional ones say (optional), and required ones carry the required attribute.",
         ms=[dict(label="Legal company name", value="", placeholder="Northwind Traders Ltd", required=True, hint=""), dict(label="VAT number", optional=True, placeholder="GB123456789", hint="")]),
    dict(id="hint-error", title="Helper text and error together", why="When the error appears, the user still needs the rule that the helper text gave them.",
         rule="The error replaces the helper text and repeats the rule in it, linked with aria-describedby. Validate on blur, then on every input until the field is valid.",
         ms=[STATES[6]["m"]]),
    dict(id="counter", title="Over the character limit", why="A pasted paragraph silently cut by maxlength loses the user's words without telling them.",
         rule="Don't use maxlength. Let people paste, show the count, and explain how far over they are.",
         ms=[dict(label="Description", multiline=True, value="Redesign of the billing settings, starting with invoice history and payment methods, then the plan picker, seat management, tax IDs, refunds, dunning emails and the cancellation flow for every region we sell in.", count=(len("Redesign of the billing settings, starting with invoice history and payment methods, then the plan picker, seat management, tax IDs, refunds, dunning emails and the cancellation flow for every region we sell in."), 200), error="11 characters over the limit. Shorten it to save.", hint="Up to 200 characters.")]),
    dict(id="password", title="Password with reveal", why="Masked passwords cause typos, especially on mobile.",
         rule="Offer a reveal button (aria-pressed), never block paste, and set autocomplete to current-password or new-password so managers work.",
         ms=[dict(label="Password", type="password", value="correct-horse-battery", action="reveal", autocomplete="current-password", hint="At least 12 characters.")]),
    dict(id="clear", title="Clear button", why="Filters and searches are cleared far more often than they are edited.",
         rule="The clear button has its own label, returns focus to the field, and Esc clears too. Hide it while the field is empty.",
         ms=[CONTENT[4]["m"]]),
    dict(id="readonly-disabled", title="Read-only vs. disabled", why="Disabled fields can't be focused or copied and skip contrast rules, so people miss what they say.",
         rule="Use read-only for values people must see or copy. Use disabled only when the field is unavailable for now, and say why.",
         ms=[STATES[5]["m"], STATES[4]["m"]]),
    dict(id="permission", title="No permission to edit", why="Hiding a field people can't edit makes them think the setting doesn't exist.",
         rule="Show it read-only with a lock and say who can change it.",
         ms=[dict(label="Billing email", value="finance@northwind.example", readonly=True, icon="lock", hint="Only workspace owners can change this. Ask Priya N.")]),
    dict(id="loading", title="Checking in the background", why="Availability and address checks take time on slow networks.",
         rule="Keep the field editable while checking. Show the spinner after ~300ms, and announce the result in the polite live region.",
         ms=[STATES[8]["m"], STATES[7]["m"]]),
    dict(id="narrow", title="Narrow screens", why="On a 320px phone, fixed widths overflow and small text makes iOS zoom the page on focus.",
         rule="Fields go full width under 480px, keep 16px text on touch screens, and stay at least 44px tall for thumbs.",
         ms=[dict(label="Workspace name", value="acme-design", hint="Lowercase letters, numbers and dashes.", width=180)]),
    dict(id="empty", title="Empty, with a placeholder", why="Placeholders vanish on typing and are often too faint to read.",
         rule="Use the placeholder for an example value only. The label and helper text carry the meaning.",
         ms=[{}]),
]

SPEC = dict(
    use=["Short, free-form text: names, emails, IDs, URLs, search terms.",
         "One value per field, with a visible label above or inside it.",
         "Descriptions and notes (the multi-line version, with a counter when there is a limit)."],
    avoid=[("Picking from a known list", "a select or combobox"),
           ("Dates", "a date picker, or three fields for a date of birth"),
           ("On/off settings", "a toggle or checkbox"),
           ("Long rich text", "a rich-text editor")],
    anatomy=[("Label", "__label", "Required", "Says what to enter. Always visible; never only a placeholder."),
             ("Optional marker", "__opt", "Optional", "Marks the minority, here (optional)."),
             ("Control", "__control", "Required", "The visible box: border, fill, focus ring and every state."),
             ("Leading icon", "__icon", "Optional", "Hints at the type (search, mail, lock). Decorative: aria-hidden."),
             ("Prefix and suffix", "__affix", "Optional", "Fixed parts of the value, outside the field."),
             ("Field", "__field", "Required", "The real <input> or <textarea>."),
             ("Status", "__status", "Optional", "Spinner while checking, then a check or an alert icon."),
             ("Action", "__action", "Optional", "Clear or reveal: a real button with its own label."),
             ("Message", "__msg", "Optional", "Helper text, replaced by the error or success message."),
             ("Counter", "__count", "Optional", "Characters used of the limit; linked to the field.")],
    keys=[("Tab / Shift+Tab", "Moves into and out of the field; the clear or reveal button is the next stop."),
          ("Typing, ← →, Home, End", "Native text editing. Nothing is overridden."),
          ("Esc", "Clears a search or filter field (with input.js)."),
          ("Enter", "Submits the form. In a textarea it adds a new line."),
          ("Space or Enter on the button", "Clears the field and returns focus, or shows the password.")],
    sr=[("Default", "“Workspace name, edit text. Lowercase letters, numbers and dashes.”"),
        ("Required", "“Legal company name, edit text, required.”"),
        ("Error", "“Workspace name, edit text, invalid entry. Use lowercase letters, numbers and dashes, like acme-design.”"),
        ("Loading, then success", "The message is a polite live region, so “acme-design is available” is read when it appears."),
        ("Read-only", "“Billing email, edit text, read only, finance@northwind.example.”"),
        ("Counter", "The count is in aria-describedby, so it is read with the field, not on every keystroke.")],
    responsive=[("Under 480px", "Fields go full width; side-by-side fields stack."),
                ("Touch", "Controls are at least 44px tall and text is 16px, or iOS Safari zooms the page on focus."),
                ("Labels", "Wrap to more lines; floating labels truncate with an ellipsis, so keep them short."),
                ("Zoom 200% and 400%", "Nothing is fixed-height except the control, so the page reflows without sideways scrolling (WCAG 1.4.10)."),
                ("High contrast", "In Windows forced colours the box gets a CanvasText border and the focus ring uses Highlight.")],
    dos=[(dict(label="", placeholder="Work email", hint="", aria_only=True), "Don't use the placeholder as the label. It disappears as soon as someone types.",
          dict(label="Work email", placeholder="name@company.com", hint=""), "Do keep a visible label, and use the placeholder for an example."),
         (STATES[4]["m"], "Don't disable a field just to show a value. Disabled text can't be copied or focused.",
          STATES[5]["m"], "Do make it read-only and say who can change it."),
         (dict(value="Acme Design!", invalid=True, hint=""), "Don't signal an error with a red border alone.",
          STATES[6]["m"], "Do add an icon and a message that says how to fix it."),
         (dict(label="Description", multiline=True, value="Redesign of the billing settings, starting with invoice", hint="Max 60 characters."), "Don't cut pasted text silently with maxlength.",
          EDGES[7]["ms"][0], "Do accept the paste and show how far over the limit it is.")],
)
