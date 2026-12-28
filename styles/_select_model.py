"""Selects and comboboxes, covered end to end: one anatomy for a single select, a searchable combobox and a
multi-select with chips (the WAI-ARIA APG combobox with a listbox popup), six looks that sit next to the text
input looks, three sizes, every state and the edge cases real forms hit. Rendered by render() here and, in the
browser, by src/assets/js/render-select.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="select-{look}[ --s|--l][ --multi]" [dir] data-ug="select">
            <label __label id="{uid}-label" for="{uid}">Assignee[ <span __opt>(optional)</span>]</label>
            <div __anchor>
              <div __control>
                <div __entry>
                  [<span __chip><span __chip-text>Name</span><button __chip-x aria-label="Remove Name"></button></span>…][<span __more>+2 more</span>]
                  <button __field role="combobox" aria-haspopup="listbox"> <span __value>…</span> </button>       (single)
                  <input __field role="combobox" aria-autocomplete="list">                                        (searchable, multi)
                </div>
                [<button __clear aria-label="Clear assignee">] <svg __caret>
              </div>
              <div __pop [hidden]>
                <div __list role="listbox" aria-labelledby="{uid}-label"[ aria-multiselectable]>
                  [<div __group role="group" aria-labelledby><div __heading>…</div>…</div>]
                  <div __option role="option" aria-selected[ aria-disabled]><svg __check><span __text>…</span>[<span __meta>…</span>]</div>
                </div>
                [<p __note role="status">No people match “…”. | spinner + Loading people…</p>]
              </div>
            </div>
            [<p __msg id="{uid}-msg">hint or error</p>]
          </div>
Focus stays on the combobox; the highlighted option is aria-activedescendant. select.js opens and closes the list,
moves through it with the arrow keys and type-ahead, filters as people type, toggles chips and clears. The popup
is placed under the field; the gallery shows it in the flow so the canvas fits it.
"""
import html as _h
import re as _re

ERR = "var(--danger, #b42318)"
META = "color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318))"
SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"caret": '<path d="m6 9 6 6 6-6"/>',
         "check": '<path d="m5 12 4.5 4.5L19 7"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(cls, size, name):
    return SVG.format(cls=cls, s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# h: control height at size M. pad: inline padding. box / hover / focus / open / error: the control in each case.
# r: control radius; chip, opt and pop: the radius of chips, options and the popup; font: the look's type.
POP = "border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25), 0 2px 6px -2px rgba(0, 0, 0, .08);"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", h=40, pad=14, r="10px", chip="8px", opt="8px", pop="14px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); " + RING,
         open="border-color: var(--accent, #2f62e8);",
         error=f"border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR};",
         note="The default, matching the Outline text input. The resting border uses --muted, so the edge passes 3:1 on light and dark."),
    dict(id="soft", name="Soft fill", family="Filled", h=40, pad=14, r="10px", chip="8px", opt="8px", pop="14px",
         box="border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + RING,
         open="border-color: var(--accent, #2f62e8); background: var(--bg, #fff);",
         error=f"border-color: {ERR}; background: color-mix(in srgb, {ERR} 6%, var(--bg, #fff));",
         note="Quieter, for settings panels and cards. The fill alone is under 3:1, so a --muted baseline marks the field."),
    dict(id="underline", name="Underline", family="Underline", h=40, pad=0, r="0", chip="4px", opt="4px", pop="6px",
         box="border: 0; border-bottom: 1px solid var(--muted, #666e7b); background: transparent;",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         open="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         error=f"border-bottom-color: {ERR}; box-shadow: inset 0 -2px 0 {ERR};", err_focus=f"outline: 2px solid {ERR}; outline-offset: 2px;",
         note="Light and editorial, next to Underline inputs. Focus thickens the line to 2px; the popup keeps its own frame."),
    dict(id="pill", name="Pill", family="Rounded", h=40, pad=18, r="999px", chip="999px", opt="999px", pop="20px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8);",
         open="border-color: var(--accent, #2f62e8); background: var(--bg, #fff);",
         error=f"border-color: {ERR}; background: var(--bg, #fff);",
         note="Round ends and pill options: for filters and toolbars beside Pill search fields. In long forms the ends look ragged."),
    dict(id="mono", name="Mono", family="Developer", h=36, pad=10, r="8px", chip="6px", opt="6px", pop="10px", mono=True,
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + RING,
         open="border-color: var(--accent, #2f62e8); background: var(--bg, #fff);",
         error=f"border-color: {ERR};",
         note="Monospace and a little denser (36px) for environments, regions and keys, where the values are code."),
    dict(id="quiet", name="Quiet", family="Inline", h=36, pad=10, r="8px", chip="8px", opt="8px", pop="14px",
         box="border: 1px solid transparent; background: transparent;",
         hover="background: var(--bg-2, #f4f5f7); border-color: var(--line, #e5e7eb);",
         focus="background: var(--bg, #fff); border-color: var(--accent, #2f62e8); " + RING,
         open="background: var(--bg-2, #f4f5f7); border-color: var(--muted, #666e7b);",
         error=f"border-color: {ERR};",
         note="No box until it's pointed at, for table toolbars and inline filters where the label and caret say it's a control. Not for forms."),
]
FAMILIES = ["Outline", "Filled", "Underline", "Rounded", "Developer", "Inline"]


def look_css(L):
    c = f"select-{L['id']}"
    h, pad = L["h"], L["pad"]
    font = 'font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px;' if L.get("mono") else "font-size: 14px;"
    lines = [
        f".{c} {{ --_h: {h}px; position: relative; display: grid; grid-template-columns: minmax(0, 1fr); gap: 6px; width: 280px; max-width: 100%; color: var(--fg, #111318); {font} }}",
        f".{c}--s {{ --_h: {h - 8}px; }}",
        f".{c}--l {{ --_h: {h + 8}px; }}",
        f".{c}__label {{ font-family: inherit; font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__opt {{ font-weight: 400; color: var(--muted, #666e7b); }}",
        f".{c}__anchor {{ position: relative; }}",
        f".{c}__control {{ box-sizing: border-box; display: flex; align-items: center; gap: 6px; min-height: var(--_h); padding-inline: {pad}px; border-radius: {L['r']}; {L['box']} transition: border-color .15s, background-color .15s, box-shadow .15s; cursor: pointer; }}",
        f".{c}__control:hover {{ {L['hover']} }}",
        f".{c}:has(.{c}__field[aria-expanded=\"true\"]) .{c}__control {{ {L['open']} }}",
        f".{c}:has(.{c}__field:focus-visible) .{c}__control {{ {L['focus']} }}",
        f".{c}__entry {{ display: flex; flex: 1; flex-wrap: wrap; align-items: center; gap: 4px; min-width: 0; padding-block: 3px; }}",
        f".{c}__field {{ flex: 1 1 64px; box-sizing: border-box; min-width: 0; height: calc(var(--_h) - 8px); margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; text-align: start; cursor: inherit; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: color-mix(in srgb, var(--muted, #666e7b) 82%, var(--fg, #111318)); opacity: 1; }}",
        f".{c}__value {{ display: block; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }}",
        f".{c}__value--empty {{ color: color-mix(in srgb, var(--muted, #666e7b) 82%, var(--fg, #111318)); }}",
        f".{c}__caret {{ flex: none; color: var(--muted, #666e7b); transition: transform .15s; pointer-events: none; }}",
        f".{c}:has(.{c}__field[aria-expanded=\"true\"]) .{c}__caret {{ transform: rotate(180deg); }}",
        f".{c}__clear, .{c}__chip-x {{ flex: none; display: grid; place-items: center; padding: 0; border: 0; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__clear {{ width: 28px; height: 28px; border-radius: 8px; }}",
        f".{c}__clear[hidden] {{ display: none; }}",
        f".{c}__chip-x {{ width: 20px; height: 20px; border-radius: 6px; }}",
        f".{c}__clear:hover, .{c}__chip-x:hover {{ background: color-mix(in srgb, var(--fg, #111318) 9%, transparent); color: var(--fg, #111318); }}",
        f".{c}__clear:focus-visible, .{c}__chip-x:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}",
        f".{c}__chip {{ display: inline-flex; align-items: center; gap: 2px; box-sizing: border-box; max-width: 100%; height: 26px; padding-inline: 8px 2px; border: 1px solid var(--line, #e5e7eb); border-radius: {L['chip']}; background: var(--bg, #fff); font-size: 13px; }}",
        f".{c}__chip-text {{ overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }}",
        f".{c}__more {{ padding-inline: 4px; color: {META}; font-size: 13px; white-space: nowrap; }}",
        f".{c}__pop {{ position: absolute; top: calc(100% + 4px); inset-inline: 0; z-index: 20; box-sizing: border-box; padding: 6px; border-radius: {L['pop']}; {POP} }}",
        f".{c}__pop[hidden] {{ display: none; }}",
        f".{c}__list {{ max-height: 264px; overflow-y: auto; overscroll-behavior: contain; }}",
        f".{c}__group + .{c}__group {{ margin-top: 6px; padding-top: 6px; border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__heading {{ padding: 8px 10px 4px; color: {META}; font-size: 12px; font-weight: 600; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: 8px; min-height: 36px; box-sizing: border-box; padding: 8px 10px; border-radius: {L['opt']}; cursor: pointer; }}",
        f".{c}__option:hover, .{c}__option--active {{ background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); }}",
        f".{c}__option--active {{ box-shadow: inset 2px 0 0 var(--accent, #2f62e8); }}",  # FG-11: the tint alone is 1.15:1; the bar marks the active option at 3:1
        f".{c}__option[aria-selected=\"true\"] {{ font-weight: 600; }}",
        f".{c}__check {{ flex: none; color: var(--accent, #2f62e8); visibility: hidden; }}",
        f".{c}__option[aria-selected=\"true\"] .{c}__check {{ visibility: visible; }}",
        f".{c}__text {{ flex: 1; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__meta {{ flex: none; max-width: 45%; color: {META}; font-size: 12px; font-weight: 400; text-align: end; }}",
        f".{c}__option[aria-disabled=\"true\"] {{ color: var(--muted, #666e7b); cursor: not-allowed; }}",
        f".{c}__option[aria-disabled=\"true\"]:hover {{ background: transparent; }}",
        f".{c}__note {{ display: flex; align-items: center; gap: 8px; margin: 0; padding: 12px 10px; color: {META}; font-size: 13px; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        # error: border, icon and a message that says how to fix it (never colour alone)
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__control {{ {L['error']} }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control {{ {L.get('err_focus', f'outline-color: {ERR};')} }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__msg {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-weight: 500; }}",
        # disabled: unavailable for now; the message says why
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; opacity: .7; cursor: not-allowed; }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}__chip-x:disabled {{ display: none; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-top-color: var(--muted, #666e7b); }} .{c}__control, .{c}__caret, .{c}__clear, .{c}__chip-x {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__control, .{c}__chip {{ border: 1px solid CanvasText; }} .{c}:has(.{c}__field:focus-visible) .{c}__control {{ outline: 2px solid Highlight; }} .{c}__option--active {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__option[aria-selected=\"true\"] .{c}__check {{ color: Highlight; }} }}",
    ]
    if pad == 0:
        lines.append(f".{c}:has(.{c}__field:disabled) .{c}__control {{ background: transparent; border-bottom: 1px dotted var(--muted, #666e7b); }}")
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
OPTIONS = [dict(text="Priya Nair", meta="Design"), dict(text="Marcus Lee", meta="Engineering"),
           dict(text="Aiko Tanaka", meta="Product"), dict(text="Daniel Okafor", meta="Engineering"),
           dict(text="Sofia Reyes", meta="On leave", disabled=True)]
BASE = dict(label="Assignee", label_multi="Watchers", placeholder="Choose a person", placeholder_multi="Add people",
            hint="They get an email when the ticket moves.", options=OPTIONS,
            groups=[dict(name="Design and product", items=[0, 2]), dict(name="Engineering and support", items=[1, 3, 4])],
            none="No people match", loading_text="Loading people…", clear_label="Clear assignee",
            remove="Remove {name}", more="+{n} more", optional_text="(optional)", show_meta=True, chips=2)


def _option(c, uid, i, o, sel, active, show_meta, pad):
    a = [f'class="{c}__option' + (f" {c}__option--active" if i == active else "") + '"', 'role="option"', f'id="{uid}-o{i}"',
         'aria-selected="' + ("true" if i in sel else "false") + '"']
    if o.get("disabled"):
        a.append('aria-disabled="true"')
    s = pad + f'<div {" ".join(a)}>' + icon(f"{c}__check", 16, "check") + f'<span class="{c}__text">{_h.escape(o["text"])}</span>'
    if show_meta and o.get("meta"):
        s += f'<span class="{c}__meta">{_h.escape(o["meta"])}</span>'
    return s + "</div>"


def render(look, m, uid="assignee"):
    """HTML for one look in one state. m is BASE updated with the mode, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"select-{look['id']}"
    mode = m.get("mode") or "single"
    multi = mode == "multi"
    typing = mode != "single"
    opts = m["options"]
    sel = list(m.get("value") or [])
    if not multi:
        sel = sel[:1]
    off = bool(m.get("disabled"))
    shut = not m.get("open") or off
    busy = bool(m.get("loading"))
    q = m.get("query") or ""
    label = m["label_multi"] if multi else m["label"]
    ph = m["placeholder_multi"] if multi else m["placeholder"]
    msg = m.get("error") or m.get("hint") or ""
    shown = []
    if not busy:
        shown = [i for i in range(len(opts)) if not q or q.lower() in opts[i]["text"].lower()]
    active = -1
    if not shut:
        for i in shown:
            if i in sel:
                active = i
                break
        if active < 0:
            for i in shown:
                if not opts[i].get("disabled"):
                    active = i
                    break
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if multi:
        mods += f" {c}--multi"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="select"')
    attrs.append(f'data-placeholder="{_h.escape(ph)}"')
    if multi:
        attrs.append(f'data-remove="{_h.escape(m["remove"])}" data-more="{_h.escape(m["more"])}"')
    opt_html = f' <span class="{c}__opt">{_h.escape(m["optional_text"])}</span>' if m.get("optional") else ""
    out = [f'<div {" ".join(attrs)}>',
           f'  <label class="{c}__label" id="{uid}-label" for="{uid}">{_h.escape(label)}{opt_html}</label>',
           f'  <div class="{c}__anchor">',
           f'    <div class="{c}__control">',
           f'      <div class="{c}__entry">']
    if multi:
        for i in sel[:m["chips"]]:
            name = opts[i]["text"]
            out.append(f'        <span class="{c}__chip"><span class="{c}__chip-text">{_h.escape(name)}</span>'
                       f'<button class="{c}__chip-x" type="button" data-option="{uid}-o{i}" aria-label="{_h.escape(m["remove"].replace("{name}", name))}"'
                       + (" disabled" if off else "") + ">" + icon(f"{c}__x", 12, "x") + "</button></span>")
        if len(sel) > m["chips"]:
            out.append(f'        <span class="{c}__more">{_h.escape(m["more"].replace("{n}", str(len(sel) - m["chips"])))}</span>')
    fa = [f'class="{c}__field"']
    if typing:
        fa += ['type="text"', 'role="combobox"', f'id="{uid}"', 'aria-autocomplete="list"']
    else:
        fa += ['type="button"', 'role="combobox"', f'id="{uid}"', 'aria-haspopup="listbox"']
    fa += ['aria-expanded="' + ("false" if shut else "true") + '"', f'aria-controls="{uid}-list"']
    if active > -1:
        fa.append(f'aria-activedescendant="{uid}-o{active}"')
    if msg:
        fa.append(f'aria-describedby="{uid}-msg"')
    if m.get("error") or m.get("invalid"):
        fa.append('aria-invalid="true"')
    if m.get("required"):
        fa.append("required" if typing else 'aria-required="true"')
    if off:
        fa.append("disabled")
    if typing:
        val = q or (opts[sel[0]]["text"] if sel and not multi else "")
        if val:
            fa.append(f'value="{_h.escape(val)}"')
        if not (multi and sel):
            fa.append(f'placeholder="{_h.escape(ph)}"')
        fa.append('autocomplete="off"')
        out.append(f'        <input {" ".join(fa)}>')
    elif sel:
        out.append(f'        <button {" ".join(fa)}><span class="{c}__value">{_h.escape(opts[sel[0]]["text"])}</span></button>')
    else:
        out.append(f'        <button {" ".join(fa)}><span class="{c}__value {c}__value--empty">{_h.escape(ph)}</span></button>')
    out.append("      </div>")
    if m.get("clear") and sel and not off:
        out.append(f'      <button class="{c}__clear" type="button" aria-label="{_h.escape(m["clear_label"])}">' + icon(f"{c}__x", 14, "x") + "</button>")
    out.append("      " + icon(f"{c}__caret", 16, "caret"))
    out.append("    </div>")
    out.append(f'    <div class="{c}__pop"' + (" hidden" if shut else "") + ">")
    la = [f'class="{c}__list"', 'role="listbox"', f'id="{uid}-list"', f'aria-labelledby="{uid}-label"']
    if multi:
        la.append('aria-multiselectable="true"')
    if busy:
        la.append('aria-busy="true"')
    la.append(f'data-none="{_h.escape(m["none"])}"')
    out.append(f'      <div {" ".join(la)}>')
    if m.get("grouped"):
        for g, grp in enumerate(m["groups"]):
            items = [i for i in grp["items"] if i in shown]
            if not items:
                continue
            out.append(f'        <div class="{c}__group" role="group" aria-labelledby="{uid}-g{g}">')
            out.append(f'          <div class="{c}__heading" id="{uid}-g{g}" role="presentation">{_h.escape(grp["name"])}</div>')
            for i in items:
                out.append(_option(c, uid, i, opts[i], sel, active, m.get("show_meta"), "          "))
            out.append("        </div>")
    else:
        for i in shown:
            out.append(_option(c, uid, i, opts[i], sel, active, m.get("show_meta"), "        "))
    out.append("      </div>")
    if busy:
        out.append(f'      <p class="{c}__note" role="status"><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(m["loading_text"])}</p>')
    elif q and not shown:
        out.append(f'      <p class="{c}__note" role="status">{_h.escape(m["none"])} “{_h.escape(q)}”.</p>')
    out.append("    </div>")
    out.append("  </div>")
    if msg:
        out.append(f'  <p class="{c}__msg" id="{uid}-msg">' + (icon(f"{c}__alert", 14, "alert") if m.get("error") else "") + f"{_h.escape(msg)}</p>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """A visible label names the combobox and the listbox, and every option says its name in words."""
    opts = len(_re.findall(r'role="option"', html))
    return ("<label" in html and 'role="listbox"' in html and 'aria-labelledby="' in html
            and opts == len(_re.findall(r'__text">[^<]+<', html)))


REQUIRED_CSS = ("focus-visible", ":hover", 'aria-expanded="true"', 'aria-selected="true"', 'aria-disabled="true"', ":disabled",
                'aria-invalid="true"', "__option--active", "__chip", "__more", "__heading", "__note", "__spin", "--s ", "--l ",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="open", name="Open", m=dict(open=True, value=[0])),
    dict(id="filled", name="Filled", m=dict(value=[0])),
    dict(id="disabled", name="Disabled", m=dict(value=[0], disabled=True, hint="You can assign it once the ticket is triaged.")),
    dict(id="error", name="Error", m=dict(error="Choose an assignee before moving the ticket to In progress.")),
    dict(id="loading", name="Loading", m=dict(open=True, loading=True)),
]
PARITY_STATES = ("default", "open", "filled", "error")

_DE_OPTS = [dict(text="Priya Nair", meta="Design"), dict(text="Marcus Lee", meta="Entwicklung"), dict(text="Aiko Tanaka", meta="Produkt"),
            dict(text="Daniel Okafor", meta="Entwicklung"), dict(text="Sofia Reyes", meta="Im Urlaub", disabled=True)]
_AR_OPTS = [dict(text="بريا نير", meta="التصميم"), dict(text="ماركوس لي", meta="الهندسة"), dict(text="أيكو تاناكا", meta="المنتج"),
            dict(text="دانيال أوكافور", meta="الهندسة"), dict(text="صوفيا رييس", meta="في إجازة", disabled=True)]
CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Assignee responsible for the escalation and the customer follow-up",
         options=[dict(text="Priya Nair-Venkataraman, Design Systems and Accessibility Lead", meta="Design"), *OPTIONS[1:]],
         hint="They get an email and an in-app notification each time the ticket moves between stages.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Zuständige Person", label_multi="Beobachtende", placeholder="Person auswählen",
         placeholder_multi="Personen hinzufügen", hint="Sie bekommen eine E-Mail, wenn sich das Ticket bewegt.", options=_DE_OPTS,
         groups=[dict(name="Design und Produkt", items=[0, 2]), dict(name="Entwicklung und Support", items=[1, 3, 4])],
         none="Keine Personen gefunden für", loading_text="Personen werden geladen…", clear_label="Zuständige Person entfernen",
         remove="{name} entfernen", more="+{n} weitere", optional_text="(optional)")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="المسؤول", label_multi="المتابعون", placeholder="اختر شخصًا", placeholder_multi="أضف أشخاصًا",
         hint="يصلهم بريد إلكتروني عند تغيّر حالة التذكرة.", options=_AR_OPTS,
         groups=[dict(name="التصميم والمنتج", items=[0, 2]), dict(name="الهندسة والدعم", items=[1, 3, 4])],
         none="لا يوجد أشخاص يطابقون", loading_text="جارٍ تحميل الأشخاص…", clear_label="امسح المسؤول",
         remove="إزالة {name}", more="+{n} آخرين", optional_text="(اختياري)")),
]

CONTROLS = [
    dict(id="mode", name="Mode", default="single", options=[
        dict(id="single", name="Single", m={}),
        dict(id="search", name="Searchable", m=dict(mode="search")),
        dict(id="multi", name="Multiple", m=dict(mode="multi"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="")),
    dict(id="meta", name="Option details", on=True, off=dict(show_meta=False)),
    dict(id="groups", name="Groups", m=dict(grouped=True)),
    dict(id="clear", name="Clear button", m=dict(clear=True), js=True),
    dict(id="optional", name="Optional marker", m=dict(optional=True)),
    dict(id="required", name="Required", m=dict(required=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the field and its list")
WIDTH_LABEL = "Field width"
ANATOMY_DEMO = dict(mode="multi", value=[0, 1, 2], open=True, clear=True, grouped=False)
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__chip": "left", "__more": "right", "__field": "right", "__clear": "right", "__caret": "right",
                 "__option": "left", "__check": "left", "__meta": "right", "__msg": "left"}
ANATOMY_PICK = {}
JS = dict(file="select.js", parts=["*"], required=True, note="Opening the list, choosing and the arrow keys need",
          facts="opens the list, adds the arrow keys and type-ahead, filters and removes chips")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-select.js composes the same way; tools/check.py compares the two."""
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
    """What render-select.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def preview(L):
    """What a look's grid card shows: the list open, with a choice made."""
    return render(L, dict(open=True, value=[0]))


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-option", title="Long options and long values", why="Names with titles and departments outgrow the field, and a list that cuts them off makes two people look the same.",
         rule="Options wrap to a second line; never truncate them. The closed field ends in an ellipsis, so make the full value readable elsewhere.",
         ms=[dict(CONTENT[0]["m"], open=True, value=[0])]),
    dict(id="translation", title="30% longer when translated", why="German labels, placeholders and details run 30–40% longer, and a field sized for “Assignee” clips them.",
         rule="Size the field to the translated label and placeholder; let option details drop under the name when space runs out.",
         ms=[dict(CONTENT[1]["m"], open=True, value=[1])]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the caret, the clear button, the chips and the checkmarks all move to the other side.",
         rule="Build it with flex and logical properties (padding-inline, inset-inline) so dir=\"rtl\" mirrors everything.",
         ms=[dict(CONTENT[2]["m"], mode="multi", value=[0, 1], open=True)]),
    dict(id="many-options", title="Long lists", why="Scrolling through 200 names with the arrow keys is slow, and nobody remembers where “Okafor” sits.",
         rule="Past about ten options, make it searchable and filter as people type. Past a few hundred, ask the server as they type instead of loading everything.",
         ms=[dict(mode="search", open=True, query="an")]),
    dict(id="no-results", title="No results", why="An empty popup looks broken; people retype the same thing or give up.",
         rule="Say what found nothing (“No people match ‘Zhou’”) in a status message, keep the text so they can fix it, and offer a way out where there is one.",
         ms=[dict(mode="search", open=True, query="Zhou")]),
    dict(id="loading", title="Loading options", why="Options fetched as people type arrive late; a list that flashes empty, then fills, makes people pick the wrong row.",
         rule="Show a spinner and “Loading people…” in the popup, set aria-busy on the listbox, and keep the typed text.",
         ms=[dict(mode="search", open=True, loading=True, query="Da")]),
    dict(id="grouped", title="Grouped options", why="In a flat list of 40 people, teams and roles are invisible, and people scan every row.",
         rule="Group options under short headings (role=\"group\" labelled by the heading). Headings are not options: the arrow keys skip them.",
         ms=[dict(open=True, value=[2], grouped=True)]),
    dict(id="disabled-option", title="Options that can't be picked", why="Hiding someone who is on leave makes people think the list is wrong; showing them without a reason makes them try to pick them.",
         rule="Keep the option in the list with aria-disabled and say why next to it. The arrow keys still reach it, but Enter does nothing.",
         ms=[dict(open=True, value=[0])]),
    dict(id="multi-overflow", title="Many selected", why="Ten chips wrap the field into four rows and push the form down.",
         rule="Show the first two chips and “+2 more”, and list every selection in the open list with a check.",
         ms=[dict(mode="multi", value=[0, 1, 2, 3])]),
    dict(id="clearing", title="Clearing a choice", why="A single select with no way back to “none” forces people to pick something wrong.",
         rule="Add a clear button with its own label when “none” is allowed; it returns focus to the field. Chips each have their own remove button.",
         ms=[dict(value=[0], clear=True), dict(mode="multi", value=[0, 1], clear=True)]),
    dict(id="required", title="Required, and the error", why="A required select left on its placeholder only fails at submit, far from the field.",
         rule="Mark required with aria-required (or required on the input). On error, keep the label, add an icon and say what to choose.",
         ms=[dict(required=True, error="Choose an assignee before moving the ticket to In progress.")]),
    dict(id="keyboard", title="Keyboard", why="A list that only works with a pointer locks out keyboard and screen reader users from every form field built on it.",
         rule="↓ or Enter opens the list. ↑ ↓ move, Home and End jump, typing a letter jumps to a name, Enter chooses, Esc closes. Focus never leaves the field.",
         ms=[dict(open=True, value=[1])]),
    dict(id="native", title="Native select on phones", why="On touch screens a custom popup fights the on-screen keyboard and the phone's own picker.",
         rule="For a short list with no search on a phone, a native <select> is better. Use the combobox when people need to search or pick several.",
         ms=[dict(value=[0], size="l")]),
    dict(id="few-options", title="Two to four options", why="A select hides choices behind a click; with three options that's one click too many.",
         rule="Under about five options, use radio buttons or a segmented control so every choice is visible at once.",
         ms=[dict(value=[2])]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so the highlighted option and the field's box vanish.",
         rule="Under forced-colors: active, give the field a CanvasText border and outline the highlighted option in Highlight.",
         ms=[dict(open=True, value=[0])]),
    dict(id="reduced-motion", title="Reduced motion", why="Spinning loaders and sliding popups can make people with vestibular disorders feel ill.",
         rule="Under prefers-reduced-motion, the spinner stops and the caret and popup change without transitions.",
         ms=[dict(open=True, loading=True)]),
]

SPEC = dict(
    use=["Picking one value from a list of five or more: an assignee, a region, a plan.",
         "Searching a long list as you type (searchable).",
         "Picking several values that show as chips: watchers, labels, teams (multiple)."],
    avoid=[("Two to four options", "radio buttons or a segmented control"),
           ("Running an action, such as Archive or Export", "a menu"),
           ("Free text with suggestions people may ignore", "a text input with autocomplete"),
           ("A short list on a phone, with no search", "a native <select>")],
    anatomy=[("Label", "__label", "Required", "Names the field and the list. Always visible."),
             ("Control", "__control", "Required", "The visible box: border, fill, focus ring and every state."),
             ("Chip", "__chip", "Optional", "One per selected value in multiple mode, each with its own remove button."),
             ("Field", "__field", "Required", "The combobox: a button showing the value, or an input people type in."),
             ("Clear", "__clear", "Optional", "Clears the choice when “none” is allowed; a real button with its own label."),
             ("Caret", "__caret", "Required", "Says it opens a list; turns over while open. Hidden from screen readers."),
             ("Option", "__option", "Required", "One choice; role=\"option\" with aria-selected."),
             ("Check", "__check", "Required", "Marks the selected options, so the choice isn't shown by colour alone."),
             ("Detail", "__meta", "Optional", "A second fact that tells options apart: a team, a region, a reason."),
             ("Message", "__msg", "Optional", "Helper text, replaced by the error.")],
    keys=[("↓ / Enter / Space", "Opens the list on the selected option (or the first)."),
          ("↑ ↓", "Moves the highlight; disabled options are reached but can't be chosen."),
          ("Home / End", "Jumps to the first or last option (in a searchable field, they move the cursor)."),
          ("Typing", "Jumps to the next name starting with those letters, or filters a searchable list."),
          ("Enter", "Chooses the highlighted option. In multiple mode it toggles it and keeps the list open."),
          ("Esc", "Closes the list and keeps the value; in a searchable field a second Esc clears the text."),
          ("Tab", "Closes the list and moves on; chips' remove buttons and Clear are their own stops.")],
    sr=[("Closed", "“Assignee, combo box, collapsed, Priya Nair. They get an email when the ticket moves.”"),
        ("Open", "“Expanded” then, as the highlight moves, “Marcus Lee, Engineering, 2 of 5”."),
        ("Selected option", "“Priya Nair, selected”."),
        ("Unavailable option", "“Sofia Reyes, On leave, dimmed” (or “unavailable”)."),
        ("Multiple", "“Watchers, combo box, multi-select”; each chip button says “Remove Priya Nair”."),
        ("No results", "The status message is read when it appears: “No people match ‘Zhou’”."),
        ("Error", "“Assignee, combo box, invalid entry. Choose an assignee before moving the ticket to In progress.”")],
    responsive=[("Width", "Full width of the form column under 480px; the list matches the field's width."),
                ("Popup room", "The list opens below the field and scrolls after about seven rows. It doesn't flip upward, so leave room below it near the bottom of the screen."),
                ("Touch", "At size L the field is 48px tall (44px in Mono and Quiet); option rows stay 36px, so a native select is better for short lists on touch."),
                ("Zoom 200%", "Options and labels wrap; the closed value truncates with an ellipsis."),
                ("High contrast", "The field gets a CanvasText border; the highlighted option an outline in Highlight.")],
    dos=[(dict(open=True, value=[0], show_meta=False), "Don't leave an unavailable option unexplained.",
          dict(open=True, value=[0]), "Do say why it can't be picked."),
         (dict(mode="multi", value=[0, 1, 2, 3], chips=4), "Don't let chips wrap the field into rows.",
          dict(mode="multi", value=[0, 1, 2, 3]), "Do show two and “+2 more”."),
         (dict(invalid=True, hint=""), "Don't mark an error with a red border alone.",
          dict(error="Choose an assignee before moving the ticket to In progress."), "Do add an icon and say what to choose."),
         (dict(open=True, value=[3]), "Don't make people scroll a long list.",
          dict(mode="search", open=True, query="an"), "Do let them type to filter it.")],
)
