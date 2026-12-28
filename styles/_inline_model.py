"""Inline edit, complete: one value on a record page or in a table cell, edited in place without a form. One anatomy
holds both modes (the view and the editor, one of them hidden), six looks skin it, and every state and edge case is
rendered from here. styles/inline.py imports this; src/assets/js/render-inline.js is a line-for-line port that
tools/check.py compares with render(); src/assets/js/patterns/inline.js switches the modes and saves.

Anatomy:

  <div class="ie-{look}[ --multi][ --compact]" data-ug="inline" [data-state] [aria-busy] [data-open="value"] data-empty data-saving …[ dir]>
    <label class="__label" for="{id}">Customer name</label>
    <div class="__view"[ hidden]>
      <span class="__value[ __value--empty]">Northwind Traders</span>
      <button class="__edit" type="button" aria-label="Edit customer name">pencil[ <span>Edit</span>]</button>
    </div>
    <div class="__editor"[ hidden]>
      <div class="__row">
        <input class="__field" id="{id}" …> | <span __selbox><select class="__field"><svg></span> | <textarea class="__field">
        <div class="__actions"><button class="__btn __btn--save">Save</button><button class="__btn __btn--cancel">Cancel</button></div>
      </div>
      [<p class="__hint" id="{id}-hint"><kbd class="__key">Enter</kbd> saves, <kbd class="__key">Esc</kbd> cancels</p>]
      [<p class="__msg" id="{id}-msg">alert icon + validation, server or conflict message</p>]
    </div>
    <p class="__status" role="status">Saving… / Saved</p>
  </div>

Read-only (no permission): <div class="ie-{look} ie-{look}--ro"> with a plain <span> label, the value, a lock and a
__reason line; no button, no editor, no script hook.
"""
import html as _h

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "pencil": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "check": '<path d="m5 12 4 4L19 7"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
}
esc = _h.escape


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Every rule reads private colours (--_fg, --_danger …) set on the root from the tokens; Brutalist overrides them.
# icons: Save and Cancel are a named check and cross. word: the Edit button shows the word next to the pencil.
LOOKS = [
    dict(id="record", name="Record field", family="Standard", rules=[],
         note="The reference for record pages: the label above, the value with a pencil that's always visible, and Save and Cancel as words. Detail pages with a few dozen fields."),
    dict(id="cell", name="Table cell", family="Dense", icons=True, rules=[
        ".{c} { --_h: calc(32px * var(--_k)); gap: 0; width: 280px; border-block: 1px solid var(--_line); background: var(--_bg); }",
        ".{c}__label { justify-self: stretch; padding: calc(6px * var(--_k)) calc(10px * var(--_k)); border-bottom: 1px solid var(--_line); background: var(--_bg2); font-size: 11px; letter-spacing: .04em; text-transform: uppercase; }",
        ".{c}__view, .{c}__editor { padding: calc(2px * var(--_k)) calc(2px * var(--_k)) calc(2px * var(--_k)) calc(10px * var(--_k)); }",
        ".{c}__editor { padding-block: calc(4px * var(--_k)); padding-inline-start: calc(4px * var(--_k)); }",
        ".{c}__view { justify-content: space-between; }",
        ".{c}__view:hover { background: var(--_bg2); }",
        ".{c}__edit { opacity: 0; }",
        ".{c}:hover .{c}__edit, .{c}__edit:focus-visible { opacity: 1; }",
        "@media (hover: none) { .{c}__edit { opacity: 1; } }",
        ".{c}__field { padding-inline: calc(6px * var(--_k)); border-radius: 4px; }",
        ".{c}__btn { border-radius: 4px; }",
        ".{c}__hint, .{c}__msg { padding-inline-start: calc(6px * var(--_k)); }",
        ".{c}__status, .{c}__reason { padding: 0 calc(10px * var(--_k)) calc(4px * var(--_k)); }"],
     note="For a column in a data table: 32px rows, the label stands in for the column header, the pencil shows on row hover or focus (always on touch), and Save and Cancel shrink to a named check and cross. Hiding the pencil keeps 50 rows calm, at the cost of discoverability."),
    dict(id="seamless", name="Seamless title", family="Seamless", rules=[
        ".{c} { --_h: calc(40px * var(--_k)); width: 360px; max-width: 100%; }",
        ".{c}__label { padding-inline: calc(8px * var(--_k)); }",
        ".{c}__value { padding-inline: calc(8px * var(--_k)); border-radius: 8px; font-size: 20px; font-weight: 650; line-height: 28px; letter-spacing: -.015em; transition: background-color .15s; }",
        ".{c}[data-open=\"value\"] .{c}__value:hover { background: var(--_bg2); }",
        ".{c}__field { padding-inline: calc(8px * var(--_k) - 1px); font-size: 20px; font-weight: 650; line-height: 28px; letter-spacing: -.015em; }",
        ".{c}--multi .{c}__value, .{c}--multi .{c}__field { font-size: 14px; font-weight: 400; line-height: 20px; letter-spacing: 0; }",
        ".{c}__hint, .{c}__msg, .{c}__status, .{c}__reason { padding-inline: calc(8px * var(--_k)); }",
        ".{c}__actions { margin-inline-start: auto; }"],
     note="For the record's own name at the top of its page: the value is set like a heading and the field keeps the same type and padding, so nothing jumps when editing starts. Clicking the value opens it, so keep it to one per page."),
    dict(id="settings", name="Settings row", family="Surface", word=True, rules=[
        ".{c} { grid-template-columns: minmax(0, 1fr) auto; column-gap: calc(12px * var(--_k)); row-gap: calc(2px * var(--_k)); width: 440px; max-width: 100%; padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border: 1px solid var(--_line); border-radius: 14px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__label { grid-column: 1; color: var(--_fg); font-size: 13px; font-weight: 600; line-height: 18px; }",
        ".{c}__view { display: contents; }",
        ".{c}__value { grid-column: 1; padding-block: 0; color: var(--_muted); }",
        ".{c}__value:not(.{c}__value--empty) { color: var(--_fg); }",
        ".{c}__edit, .{c}__lock { grid-column: 2; grid-row: 1 / span 2; align-self: center; }",
        ".{c}__edit { gap: 6px; padding-inline: calc(12px * var(--_k)); border-color: var(--_edge); color: var(--_fg); font-weight: 500; }",
        ".{c}__editor, .{c}__status, .{c}__reason { grid-column: 1 / -1; }",
        ".{c}__editor { margin-top: calc(8px * var(--_k)); }",
        ".{c}__actions { margin-inline-start: auto; }"],
     note="Each value in its own bordered row with a worded Edit button at the end, like account settings. The editor opens inside the row; use it where people edit rarely and must be sure what they're changing."),
    dict(id="mono", name="Mono", family="Developer", icons=True, rules=[
        '.{c} { --_h: calc(32px * var(--_k)); --_r: 4px; width: 320px; max-width: 100%; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 13px; }',
        ".{c}__label { font-family: inherit; letter-spacing: .02em; }",
        ".{c}__field { border-width: 0 0 1px; border-radius: 0; background: var(--_bg2); font-family: inherit; font-size: 13px; }",
        ".{c}__field:focus-visible { outline-offset: 0; }",
        ".{c}__key { font-family: inherit; }"],
     note="Monospace values and an underlined field for IDs, keys, paths and config values in developer settings, with check and cross buttons and the key hint drawn as keycaps."),
    dict(id="brutalist", name="Brutalist", family="Playful", word=True, rules=[
        '.{c} { --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bg2: color-mix(in srgb, var(--bg, #ffffff) 82%, #b18a05); --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 56%, #999077); --_line: var(--fg, #111318); --_accent: var(--fg, #111318); --_on: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: var(--fg, #111318); --_ring: #2f62e8; --_r: 0; width: 340px; max-width: 100%; padding: calc(14px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--_bg); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__label { color: var(--_fg); font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }",
        ".{c}__edit { gap: 6px; padding-inline: calc(10px * var(--_k)); border: 2px solid var(--fg, #111318); color: var(--_fg); font-weight: 700; }",
        ".{c}__view:hover .{c}__edit, .{c}__edit:hover { background: #ffd60a; color: #111111; }",
        ".{c}__field { border-width: 2px; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318); font-weight: 700; }",
        ".{c}__btn--save { background: #ffd60a; color: #111111; }",
        ".{c}__btn--save:hover:not([aria-disabled=\"true\"]) { background: #ffe34d; color: #111111; }",
        ".{c}__btn:active:not([aria-disabled=\"true\"]) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 var(--fg, #111318); }"],
     note="A cream card, 2px frame, hard shadow and a yellow Save, in its own colours in light mode and the page's in dark mode. Loud on purpose: one playful product, not a dense console."),
]
FAMILIES = ["Standard", "Dense", "Seamless", "Surface", "Developer", "Playful"]
ERR = "var(--_danger)"


def look_css(L):
    c = f"ie-{L['id']}"
    sr_only = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_bg2: var(--bg-2, #f4f5f7); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_accent: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: var(--_muted); --_ring: var(--_accent); --_r: 8px; --_h: calc(36px * var(--_k)); position: relative; box-sizing: border-box; display: grid; gap: calc(4px * var(--_k)); width: 320px; max-width: 100%; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}--compact {{ --_k: calc(.85 * var(--density, 1)); }}",
        f".{c}__label {{ justify-self: start; color: var(--_muted); font-size: 12px; font-weight: 500; line-height: 16px; overflow-wrap: anywhere; }}",
        # view: the value and its Edit button (or the lock)
        f".{c}__view {{ display: flex; align-items: flex-start; gap: calc(4px * var(--_k)); min-width: 0; }}",
        f".{c}__view[hidden], .{c}__editor[hidden], .{c}__btn[hidden] {{ display: none; }}",
        f".{c}__value {{ min-width: 0; padding-block: calc((var(--_h) - 20px) / 2); overflow-wrap: anywhere; white-space: pre-line; }}",
        f".{c}__value--empty {{ color: var(--_muted); font-style: italic; }}",
        f".{c}[data-open=\"value\"] .{c}__value {{ cursor: pointer; }}",
        f".{c}__edit {{ flex: none; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: var(--_h); height: var(--_h); padding: 0; border: 1px solid transparent; border-radius: var(--_r); background: transparent; color: var(--_muted); font: inherit; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s, opacity .15s; }}",
        f".{c}__edit:hover, .{c}__view:hover .{c}__edit {{ background: var(--_bg2); color: var(--_fg); }}",
        f".{c}__edit:active {{ background: color-mix(in srgb, var(--_fg) 12%, var(--_bg)); }}",
        f".{c}__edit:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__lock {{ flex: none; display: grid; place-items: center; width: var(--_h); height: var(--_h); color: var(--_muted); }}",
        f".{c}__reason {{ margin: 0; color: var(--_muted); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}--ro .{c}__value {{ user-select: text; }}",
        # editor: the field, Save and Cancel on one wrapping row (the buttons wrap together, never apart)
        f".{c}__editor {{ display: grid; gap: calc(6px * var(--_k)); min-width: 0; }}",
        f".{c}__row {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(6px * var(--_k)); }}",
        f".{c}__selbox {{ position: relative; display: grid; flex: 1 1 140px; min-width: 0; }} .{c}__selbox > svg {{ position: absolute; inset-inline-end: calc(10px * var(--_k)); top: 50%; translate: 0 -50%; color: var(--_muted); pointer-events: none; }} .{c}__selbox > .{c}__field {{ appearance: none; width: 100%; padding-inline-end: calc(10px * var(--_k) + 22px); cursor: pointer; }}",
        f".{c}__field {{ flex: 1 1 140px; box-sizing: border-box; min-width: 0; min-height: var(--_h); margin: 0; padding: 0 calc(10px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; transition: border-color .15s, box-shadow .15s; }}",
        f".{c}__field:is(textarea) {{ flex-basis: 100%; min-height: calc(var(--_h) * 2.4); padding-block: calc(7px * var(--_k)); line-height: 20px; resize: vertical; }}",
        f".{c}__field:hover:not([readonly]) {{ border-color: var(--_fg); }}",
        f".{c}__field:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 1px; }}",
        f".{c}__field[aria-invalid=\"true\"] {{ border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR}; }}",
        f".{c}__field[aria-invalid=\"true\"]:focus-visible {{ outline-color: {ERR}; }}",
        f".{c}__field[readonly] {{ background: var(--_bg2); color: var(--_muted); cursor: progress; }}",
        f".{c}__field:disabled {{ background: var(--_bg2); color: var(--_muted); cursor: not-allowed; }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; gap: calc(6px * var(--_k)); }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: var(--_h); min-height: var(--_h); padding: 0 calc(12px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .1s; }}",
        f".{c}__btn--icon {{ padding: 0; }}",
        f".{c}__btn:hover:not([aria-disabled=\"true\"]) {{ background: var(--_bg2); }}",
        f".{c}__btn:active:not([aria-disabled=\"true\"]) {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__btn--save {{ border-color: var(--_accent); background: var(--_accent); color: var(--_on); }}",
        f".{c}__btn--save:hover:not([aria-disabled=\"true\"]) {{ background: color-mix(in srgb, var(--_accent) 86%, var(--_fg)); }}",
        # saving: Save and Cancel keep focus (aria-disabled, not disabled) and ignore presses
        f".{c}__btn[aria-disabled=\"true\"], .{c}__btn:disabled {{ opacity: .6; cursor: progress; }}",
        f".{c}__hint {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px; margin: 0; color: var(--_muted); font-size: 12px; line-height: 18px; }}",
        f".{c}__key {{ padding: 0 5px; border: 1px solid var(--_line); border-bottom-width: 2px; border-radius: 4px; background: var(--_bg2); color: var(--_fg); font: inherit; font-size: 11px; line-height: 16px; white-space: nowrap; }}",
        # messages: icon + words, never colour alone
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: color-mix(in srgb, {ERR} 80%, var(--_fg)); font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; margin-top: 1px; }}",
        f".{c}[data-state=\"conflict\"] .{c}__msg {{ color: var(--_fg); }}",
        f".{c}[data-state=\"conflict\"] .{c}__msg svg {{ color: var(--_warn); }}",
        # in a conflict Enter keeps mine and Esc uses theirs, so the Save / Cancel hint would mislead
        f".{c}[data-state=\"conflict\"] .{c}__hint {{ display: none; }}",
        # status: a live region that is always in the page; visible for Saving… and Saved, read-only for screen readers otherwise
        f".{c}__status {{ display: flex; align-items: center; gap: 6px; margin: 0; color: var(--_muted); font-size: 12px; line-height: 16px; transition: opacity .5s; }}",
        f".{c}__status:empty, .{c}[data-state=\"error\"] .{c}__status, .{c}[data-state=\"failed\"] .{c}__status, .{c}[data-state=\"conflict\"] .{c}__status {{ {sr_only} }}",
        f".{c}__status svg {{ flex: none; width: 14px; height: 14px; }}",
        f".{c}[data-state=\"saved\"] .{c}__status {{ color: color-mix(in srgb, var(--_success) 80%, var(--_fg)); font-weight: 500; }}",
        f".{c}__status[data-fade] {{ opacity: 0; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 12px; height: 12px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}[data-state=\"saving\"] .{c}__field {{ cursor: progress; }}",
        f".{c}[data-state=\"saved\"] .{c}__value {{ border-radius: 4px; animation: {c}-flash 1.6s ease-out; }}",
        f"@keyframes {c}-flash {{ from {{ background-color: color-mix(in srgb, var(--_success) 20%, transparent); }} }}",
        f"@media (pointer: coarse) {{ .{c}__edit, .{c}__btn, .{c}__field:not(textarea) {{ min-height: 44px; }} .{c}__edit, .{c}__btn--icon {{ min-width: 44px; }} .{c}__edit {{ height: 44px; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-inline-end-color: currentColor; border-style: dotted; }} .{c}[data-state=\"saved\"] .{c}__value {{ animation: none; }} .{c}__status, .{c}__edit, .{c}__btn, .{c}__field, .{c}__value {{ transition: none; }} .{c}__btn:active:not([aria-disabled=\"true\"]) {{ transform: none; }} }}",
        # forced colours drop fills and shadows: give the field and buttons real edges and a Highlight focus ring
        f"@media (forced-colors: active) {{ .{c}__field, .{c}__btn, .{c}__edit {{ border: 1px solid ButtonText; }} .{c}__btn--save {{ border-width: 2px; }} .{c}__field[aria-invalid=\"true\"] {{ border-width: 2px; }} .{c}__key {{ border-color: CanvasText; }} .{c}__edit {{ opacity: 1; }} .{c}__edit:focus-visible, .{c}__field:focus-visible, .{c}__btn:focus-visible {{ outline: 2px solid Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Customer name", value="Northwind Traders", draft="Northwind Traders Ltd", bad="Acme Logistics", theirs="Northwind Trading Co.",
    edit="Edit customer name", edit_word="Edit", empty="Add a customer name",
    save="Save", cancel="Cancel", retry="Retry", keep="Keep mine", use_theirs="Use theirs", saving="Saving…", saved="Saved",
    error="A customer called Acme Logistics already exists. Use another name.",
    failed="Couldn't save. Check your connection, then retry. Your text is kept.",
    conflict="Marcus Lee changed this to Northwind Trading Co. 2 minutes ago.",
    reason="Only account owners can rename customers. Ask Priya Nair.",
    required_msg="Enter a customer name.",
    keys=[["Enter", "saves,"], ["Esc", "cancels"]],
    keys_multi=[["Ctrl+Enter", "or"], ["⌘+Enter", "saves,"], ["Esc", "cancels"]],
    type="text", kbd=True, click=True,
)
WORDS = (("empty", "empty"), ("save", "save"), ("saving", "saving"), ("saved", "saved"), ("retry", "retry"), ("keep", "keep"), ("theirs", "use_theirs"))
EDITING = ("editing", "saving", "error", "failed", "conflict")


def render(look, m, uid="customer-name"):
    """HTML for one look in one state. m is BASE updated with the content, size, state and parts."""
    m = {**BASE, **m}
    c = f"ie-{look['id']}"
    ro = bool(m.get("readonly"))
    st = "" if ro else (m.get("state") or "")
    editing = st in EDITING
    both = bool(m.get("both"))  # the anatomy diagram draws the view and the editor together
    multi, opts = bool(m.get("multiline")), m.get("options")
    mods = (f" {c}--multi" if multi else "") + (f" {c}--compact" if m.get("compact") else "") + (f" {c}--ro" if ro else "")
    attrs = [f'class="{c}{mods}"']
    if not ro:
        attrs.append('data-ug="inline"')
        if st:
            attrs.append(f'data-state="{st}"')
        if m.get("click"):
            attrs.append('data-open="value"')
        attrs += [f'data-{k}="{esc(m[w])}"' for k, w in WORDS]
        if m.get("required"):
            attrs.append(f'data-required="{esc(m["required_msg"])}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    shown = m["draft"] if st == "saved" else m["value"]
    out = [f'<div {" ".join(attrs)}>']
    out.append(f'  <span class="{c}__label">{esc(m["label"])}</span>' if ro else f'  <label class="{c}__label" for="{uid}">{esc(m["label"])}</label>')
    out.append(f'  <div class="{c}__view"{" hidden" if editing and not both else ""}>')
    out.append(f'    <span class="{c}__value{"" if shown else " " + c + "__value--empty"}">{esc(shown or m["empty"])}</span>')
    if ro:
        out.append(f'    <span class="{c}__lock">{icon("lock")}</span>')
    else:
        word = f'<span>{esc(m["edit_word"])}</span>' if look.get("word") else ""
        out.append(f'    <button class="{c}__edit" type="button" aria-label="{esc(m["edit"])}">{icon("pencil")}{word}</button>')
    out.append("  </div>")
    if ro:
        if m.get("reason"):
            out.append(f'  <p class="{c}__reason">{esc(m["reason"])}</p>')
        out.append("</div>")
        return "\n".join(out)

    val = m["bad"] if st == "error" else m["draft"] if editing or st == "saved" else m["value"]
    msg = {"error": m["error"], "failed": m["failed"], "conflict": m["conflict"]}.get(st, "")
    described = " ".join(x for x in (f"{uid}-msg" if msg else "", f"{uid}-hint" if m.get("kbd") and st != "conflict" else "") if x)
    fa = [f'class="{c}__field"', f'id="{uid}"']
    if not multi and not opts:
        fa += [f'type="{m["type"]}"', f'value="{esc(val)}"', 'autocomplete="off"']
    if multi:
        fa.append('rows="3"')
    if m.get("required"):
        fa.append("required")
    if st == "saving" and not opts:
        fa.append("readonly")
    if st == "error":
        fa.append('aria-invalid="true"')
    if described:
        fa.append(f'aria-describedby="{described}"')
    if multi:
        field = f'<textarea {" ".join(fa)}>{esc(val)}</textarea>'
    elif opts:
        blank = f'<option value="" selected>{esc(m["empty"])}</option>' if not val else ""
        field = f'<span class="{c}__selbox"><select {" ".join(fa)}>{blank}' + "".join(f'<option{" selected" if o == val else ""}>{esc(o)}</option>' for o in opts) + f'</select>{icon("chev", 14)}</span>'
    else:
        field = f'<input {" ".join(fa)}>'
    dis = ' aria-disabled="true"' if st == "saving" else ""

    def btn(kind, text, ico):
        if look.get("icons") and ico:
            return f'<button class="{c}__btn {c}__btn--{kind} {c}__btn--icon" type="button" aria-label="{esc(text)}" title="{esc(text)}"{dis}>{icon(ico)}</button>'
        return f'<button class="{c}__btn {c}__btn--{kind}" type="button"{dis}>{esc(text)}</button>'

    if st == "conflict":
        # Cancel stays in the markup, hidden: Use theirs does its job here, and inline.js brings it back afterwards
        btns = [btn("save", m["keep"], ""), f'<button class="{c}__btn {c}__btn--theirs" type="button" data-value="{esc(m["theirs"])}">{esc(m["use_theirs"])}</button>',
                f'<button class="{c}__btn {c}__btn--cancel" type="button" hidden>{esc(m["cancel"])}</button>']
    else:
        btns = [btn("save", m["retry"], "") if st == "failed" else btn("save", m["save"], "check"), btn("cancel", m["cancel"], "x")]
    out.append(f'  <div class="{c}__editor"{"" if editing or both else " hidden"}>')
    out.append(f'    <div class="{c}__row">')
    out.append(f"      {field}")
    out.append(f'      <div class="{c}__actions">{"".join(btns)}</div>')
    out.append("    </div>")
    if msg:  # the message comes first: it matters more than the key hint
        out.append(f'    <p class="{c}__msg" id="{uid}-msg">{icon("alert")}{esc(msg)}</p>')
    if m.get("kbd"):
        keys = m["keys_multi"] if multi else m["keys"]
        out.append(f'    <p class="{c}__hint" id="{uid}-hint">' + " ".join(f'<kbd class="{c}__key">{esc(k)}</kbd> {esc(w)}' for k, w in keys) + "</p>")
    out.append("  </div>")
    status = (f'<span class="{c}__spin" aria-hidden="true"></span>{esc(m["saving"])}' if st == "saving"
              else icon("check", 14) + esc(m["saved"]) if st == "saved" else esc(msg))
    out.append(f'  <p class="{c}__status" role="status">{status}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every field is labelled by a <label for>, every button has words or an aria-label."""
    import re
    for tag in re.findall(r"<(?:input|select|textarea)\b[^>]*>", html):
        fid = re.search(r'\sid="([^"]+)"', tag)
        if not fid or f'for="{fid.group(1)}"' not in html:
            return False
    for attrs, inner in re.findall(r"<button ([^>]*)>(.*?)</button>", html, re.S):
        if 'aria-label="' not in attrs and not re.sub(r"<[^>]+>", "", inner).strip():
            return False
    return True


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":focus-visible", ":active", ":disabled", '[aria-disabled="true"]', 'aria-invalid="true"', "[readonly]", "[hidden]",
                '[data-state="saving"]', '[data-state="saved"]', '[data-state="conflict"]', "__msg", "__value--empty", "--ro", "--compact",
                "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ states (the Inspector's dock and the matrix)
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="editing", name="Editing", m=dict(state="editing")),
    dict(id="saving", name="Saving", m=dict(state="saving")),
    dict(id="saved", name="Saved", m=dict(state="saved")),
    dict(id="error", name="Invalid", m=dict(state="error")),
    dict(id="failed", name="Save failed", m=dict(state="failed")),
    dict(id="conflict", name="Conflict", m=dict(state="conflict")),
    dict(id="empty", name="Empty", m=dict(value="")),
    dict(id="readonly", name="Read-only", m=dict(readonly=True)),
]
PARITY_STATES = ("default", "editing", "saving", "error", "conflict", "readonly")

# Content cases on the Inspector (the same look, harder content). Each carries its own words for every state.
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        label="Registered customer name, as printed on contracts and invoices",
        value="Northwind Traders Europe, Middle East and Africa (EMEA) Regional Procurement Services GmbH",
        draft="Northwind Traders EMEA Regional Procurement and Logistics Services GmbH & Co. KG",
        bad="Acme Logistics International Freight Forwarding and Customs Brokerage Ltd",
        theirs="Northwind Traders EMEA Procurement Services GmbH",
        edit="Edit registered customer name", empty="Add the registered customer name",
        error="A customer called Acme Logistics International Freight Forwarding and Customs Brokerage Ltd already exists in Field Operations. Use the name on the contract, or open the existing customer.",
        failed="Couldn't save the registered customer name because the connection dropped. Your text is kept; check the connection, then retry.",
        conflict="Marcus Lee changed this to Northwind Traders EMEA Procurement Services GmbH 2 minutes ago, while you were editing.",
        reason="Only account owners and finance admins can change the registered name, because it's printed on contracts and invoices. Ask Priya Nair, the account owner.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        label="Kundenname", value="Northwind Traders", draft="Northwind Traders GmbH", bad="Acme Logistics", theirs="Northwind Trading Co.",
        edit="Kundennamen bearbeiten", edit_word="Bearbeiten", empty="Kundennamen hinzufügen",
        save="Speichern", cancel="Abbrechen", retry="Erneut versuchen", keep="Meine behalten", use_theirs="Neuere übernehmen",
        saving="Wird gespeichert…", saved="Gespeichert",
        error="Es gibt bereits einen Kunden namens Acme Logistics. Verwenden Sie einen anderen Namen.",
        failed="Speichern fehlgeschlagen. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut. Ihr Text bleibt erhalten.",
        conflict="Marcus Lee hat dies vor 2 Minuten in Northwind Trading Co. geändert.",
        reason="Nur Account-Inhaber können Kunden umbenennen. Wenden Sie sich an Priya Nair.",
        required_msg="Geben Sie einen Kundennamen ein.",
        keys=[["Enter", "speichert,"], ["Esc", "bricht ab"]],
        keys_multi=[["Strg+Enter", "oder"], ["⌘+Enter", "speichert,"], ["Esc", "bricht ab"]])),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", label="اسم العميل", value="نورثويند للتجارة", draft="نورثويند للتجارة المحدودة", bad="أكمي للخدمات اللوجستية",
        theirs="شركة نورثويند التجارية", edit="تعديل اسم العميل", edit_word="تعديل", empty="أضف اسم العميل",
        save="حفظ", cancel="إلغاء", retry="إعادة المحاولة", keep="الإبقاء على تعديلي", use_theirs="استخدام الأحدث",
        saving="جارٍ الحفظ…", saved="تم الحفظ",
        error="يوجد عميل باسم أكمي للخدمات اللوجستية بالفعل. استخدم اسمًا آخر.",
        failed="تعذّر الحفظ. تحقق من اتصالك ثم أعد المحاولة. نصّك محفوظ.",
        conflict="غيّر Marcus Lee هذا إلى شركة نورثويند التجارية قبل دقيقتين.",
        reason="يستطيع مالكو الحسابات فقط إعادة تسمية العملاء. تواصل مع Priya Nair.",
        required_msg="أدخل اسم العميل.",
        keys=[["Enter", "للحفظ،"], ["Esc", "للإلغاء"]],
        keys_multi=[["Ctrl+Enter", "أو"], ["⌘+Enter", "للحفظ،"], ["Esc", "للإلغاء"]])),
    dict(id="multiline", name="Multi-line note", m=dict(
        label="Billing notes", multiline=True,
        value="Invoices go to accounts payable, not the buyer.\nAdd the PO number to every invoice from March.",
        draft="Invoices go to accounts payable, not the buyer.\nAdd the PO number to every invoice from March.\nCopy Marcus Lee on overdue reminders.",
        bad="Invoices go to accounts payable, not the buyer.\nCard details: ask Priya Nair, extension 4410.",
        theirs="Invoices go to accounts payable.\nPO number required from March.",
        edit="Edit billing notes", empty="Add billing notes",
        error="Remove payment details from the note. Notes are visible to everyone in Field Operations.",
        conflict="Marcus Lee changed these notes 2 minutes ago. Keep yours, or use his version.",
        reason="Only finance admins can change billing notes. Ask Priya Nair.", required_msg="Add a note.")),
    dict(id="select", name="Select (owner)", m=dict(
        label="Account owner", options=["Priya Nair", "Marcus Lee", "Unassigned"], value="Priya Nair", draft="Marcus Lee",
        bad="Unassigned", theirs="Unassigned", edit="Edit account owner", empty="Choose an account owner",
        error="Customers with open invoices need an owner. Choose Priya Nair or Marcus Lee.",
        conflict="Marcus Lee set the owner to Unassigned 2 minutes ago.",
        reason="Only sales managers can reassign customers. Ask Priya Nair.", required_msg="Choose an account owner.")),
]

# The Inspector's panel controls and parts (the label, value and Edit button are always on)
CONTROLS = [
    dict(id="size", name="Size", default="default", options=[
        dict(id="default", name="Default", m={}),
        dict(id="compact", name="Compact", m=dict(compact=True))]),
]
PARTS = [
    dict(id="kbd", name="Key hint", on=True, m=dict(kbd=True), off=dict(kbd=False)),
    dict(id="click", name="Click the value to edit", on=True, m=dict(click=True), off=dict(click=False), js=True),
    dict(id="required", name="Required", m=dict(required=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Label, value and Edit", "always on")
WIDTH_LABEL = "Container width"
JS = dict(file="inline.js", parts=["*"], required=True, note="Edit, Save, Cancel, Enter and Esc need",
          facts="switches between the value and the editor, saves on Enter, cancels on Esc and announces Saved")
ANATOMY_DEMO = dict(state="error", both=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__label": "left", "__value": "left", "__edit": "right", "__editor": "left", "__field": "left", "__btn": "right",
                 "__hint": "left", "__msg": "left", "__status": "left", "__reason": "left"}
ANATOMY_PICK = {"__btn": 1, "__status": 9, "__reason": 9}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-inline.js composes the same way; tools/check.py compares the two."""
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
    """What render-inline.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, words=[list(w) for w in WORDS], editing=list(EDITING),
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "icons", "word") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
PHONE = dict(label="Phone", value="", draft="", type="tel", edit="Edit phone", empty="Add a phone number")
EDGES = [
    dict(id="long", title="Long values wrap", why="Registered names, department suffixes and notes in enterprise records run long. A value cut with an ellipsis hides exactly the part people need to check before they change it.",
         rule="The value wraps and is never truncated; the Edit button stays beside its first line. In the editor the input scrolls its own text, and anything longer than a line belongs in the multi-line field.",
         ms=[CONTENT[0]["m"], dict(CONTENT[0]["m"], state="error")]),
    dict(id="translation", title="30% longer when translated", why="German labels and button words (Speichern, Abbrechen, Erneut versuchen) run 30–40% longer, so Save and Cancel no longer fit beside the field in a narrow column.",
         rule="The field and the buttons share one wrapping row: when they don't fit, the buttons move under the field together. Button words never truncate, and the Edit button's name is translated with the label.",
         ms=[dict(CONTENT[1]["m"], state="editing"), dict(CONTENT[1]["m"], state="failed")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the record mirrors; layouts built with left and right leave the pencil and the buttons on the wrong side of the value.",
         rule="Logical properties mirror the whole field under dir=\"rtl\": the Edit button follows the value and Save comes first in reading order. Latin names inside the text, like Marcus Lee, keep their own direction.",
         ms=[CONTENT[2]["m"], dict(CONTENT[2]["m"], state="conflict")]),
    dict(id="keyboard", title="Enter saves, Esc cancels", why="Inline edit is for quick, repeated corrections. Reaching for the mouse to press Save on every field doubles the time, and an Esc that does nothing traps people in the editor.",
         rule="Edit opens the editor with focus in the field, a one-line value selected so typing replaces it. Enter saves (but not while an input method is still composing), Esc puts the old value back and closes. The key hint under the field says so.",
         ms=[dict(state="editing"), dict(CONTENT[4]["m"], state="editing")]),
    dict(id="focus-return", title="Focus comes back to Edit", why="When the editor closes, the focused field disappears; browsers then drop focus to the top of the page and keyboard users lose their place in a 40-field record.",
         rule="After Save, Cancel, Esc or Use theirs, inline.js moves focus to the field's Edit button, so the next Tab carries on from there. It never takes focus that has already moved elsewhere.",
         ms=[dict(state="saved")]),
    dict(id="saving", title="Saving keeps focus", why="Disabling Save while the request runs drops keyboard focus, and a second Enter on a slow network sends the change twice.",
         rule="While saving, the field is read-only, Save and Cancel get aria-disabled (not disabled) so focus stays on them, and the status line says Saving…. Presses and Enter are ignored until it ends. The root isn't marked aria-busy: that would silence the status line.",
         ms=[dict(state="saving")]),
    dict(id="saved", title="Saved is announced, then fades", why="A silent save leaves people unsure it worked, and a toast in a corner of the screen is far from the field and often missed by screen reader users.",
         rule="Saved appears under the value with a check, announced from a role=\"status\" line that was in the page from the start. It fades after 4 seconds; with reduced motion it disappears without the fade or the highlight.",
         ms=[dict(state="saved")]),
    dict(id="validation", title="Invalid values are kept", why="Editors that reject a value by snapping back to the old one throw away what people typed, and they can't see what was wrong with it.",
         rule="The editor stays open with the typed value, the field gets aria-invalid and a message linked by aria-describedby that says how to fix it. The old value comes back only on Cancel.",
         ms=[dict(state="error"), dict(CONTENT[3]["m"], state="error")]),
    dict(id="failed", title="When saving fails", why="Networks drop and sessions expire mid-save. Closing the editor as if it worked, or emptying it, loses the edit without anyone noticing.",
         rule="Keep the editor open with the text, say in words that nothing was saved and what to do, and turn Save into Retry. Cancel still puts the saved value back.",
         ms=[dict(state="failed")]),
    dict(id="conflict", title="Someone else changed it", why="On shared records two people edit the same field; the second save silently overwrites the first person's change.",
         rule="When the server reports a newer value, say who changed it and to what, and offer Keep mine (save over it) and Use theirs (drop the draft). Never merge or overwrite silently.",
         ms=[dict(state="conflict")]),
    dict(id="permission", title="No permission to edit", why="A greyed-out pencil, or one that opens an editor and then fails on Save, looks broken; hiding the field hides data people still need to read.",
         rule="Show the value as plain, selectable text with no Edit button, a lock and the reason in words, including who can change it. Nothing is focusable, so Tab skips it.",
         ms=[dict(readonly=True), dict(CONTENT[4]["m"], readonly=True)]),
    dict(id="empty", title="Empty values", why="A blank space or a dash for a missing phone number gives people nothing to aim at, and they can't tell missing from still loading.",
         rule="Say what's missing as an action, like Add a phone number, in muted italics so it isn't read as a value. The Edit button still carries the field's name.",
         ms=[PHONE, dict(PHONE, state="editing")]),
    dict(id="multiline", title="Multi-line notes", why="In a note, Enter is a new line; if Enter saves, people submit half a sentence.",
         rule="Use a textarea: Enter adds a line, Ctrl+Enter or ⌘+Enter saves and Esc cancels, and the key hint says so. The value keeps its line breaks when it's shown.",
         ms=[CONTENT[3]["m"], dict(CONTENT[3]["m"], state="editing")]),
    dict(id="click-away", title="Clicking away decides nothing", why="Saving on blur commits half-finished or invalid values when people click away to copy something; discarding on blur loses their text.",
         rule="The editor stays open with its draft until Save, Enter, Cancel or Esc. Your app warns before leaving the page while any editor has changes. Several fields that must change together don't belong here: use a form.",
         ms=[dict(state="editing")]),
    dict(id="narrow", title="Narrow screens and touch", why="In a 320px phone layout or a side panel the field and two buttons don't fit on one line, and 32px icon buttons are hard to hit with a thumb.",
         rule="The buttons wrap under the field, kept together, and the value wraps. On coarse pointers Edit, Save, Cancel and the field grow to 44px, and the Table cell pencil is always shown.",
         ms=[dict(state="editing", width=200), dict(width=200)]),
]

SPEC = dict(
    use=["Correcting one value on a record page or in a table cell: a name, an owner, a phone number, a note.",
         "Values people change often and one at a time, where opening a form costs more than the edit.",
         "Pages where most people read and a few edit: the value stays the main thing on screen."],
    avoid=[("Several fields that must change together, like an address or a price and its currency", "a form section with one Save"),
           ("Creating a record", "a form or a drawer"),
           ("Changes with consequences people must confirm, like a plan or a billing contact", "a dialog that states the consequence"),
           ("On/off settings", "a toggle that saves at once")],
    anatomy=[("Label", "__label", "Required", "Names the value; it's the field's <label> while editing."),
             ("Value", "__value", "Required", "The saved value as text, or a muted prompt when it's empty."),
             ("Edit button", "__edit", "Required", "A real button named for the field (Edit customer name): a pencil, or the pencil and a word."),
             ("Editor", "__editor", "Required", "Takes the value's place: the field, Save and Cancel."),
             ("Field", "__field", "Required", "A native input, select or textarea, labelled by the label."),
             ("Buttons", "__btn", "Required", "Save and Cancel as words or a named check and cross; Retry, Keep mine and Use theirs when needed."),
             ("Message", "__msg", "Optional", "The validation, server or conflict message, linked to the field."),
             ("Key hint", "__hint", "Optional", "Which keys save and cancel, linked to the field."),
             ("Status", "__status", "Required", "A role=\"status\" line: Saving…, then Saved, announced without moving focus."),
             ("Reason", "__reason", "Optional", "Read-only only: why it can't be edited and who can, with a lock.")],
    keys=[("Tab / Shift+Tab", "Reach the Edit button after the value; in the editor, the field, then Save and Cancel."),
          ("Enter or Space on Edit", "Opens the editor with focus in the field; a one-line value is selected, a note keeps the caret at its end."),
          ("Enter", "In a text field or select, saves. Not while an input method is still composing text."),
          ("Ctrl+Enter / ⌘+Enter", "Saves a multi-line note; Enter alone adds a line."),
          ("Esc", "Cancels: the saved value comes back and focus returns to Edit. In a conflict, it uses theirs.")],
    sr=[("View", "“Customer name, Northwind Traders, Edit customer name, button.”"),
        ("Editing", "“Customer name, edit text, selected Northwind Traders. Enter saves, Esc cancels.”"),
        ("Saving", "“Saving…” is announced from the status line; Save keeps focus and is read as dimmed or unavailable."),
        ("Saved", "“Saved” is announced once, as focus lands on Edit customer name again."),
        ("Invalid", "“Customer name, edit text, invalid entry, Acme Logistics. A customer called Acme Logistics already exists. Use another name.”"),
        ("Read-only", "“Customer name, Northwind Traders. Only account owners can rename customers. Ask Priya Nair.” There's no button to reach.")],
    responsive=[("Under 480px", "The buttons wrap under the field, kept together; values and messages wrap."),
                ("Touch", "Edit, Save, Cancel and the field grow to 44px on coarse pointers; the Table cell pencil shows without hover."),
                ("Zoom 200% and 400%", "Only the controls have a height, so the record reflows without sideways scrolling (WCAG 1.4.10)."),
                ("Reduced motion", "The spinner stops, the Saved highlight is off and Saved disappears without fading."),
                ("High contrast", "In forced colours the field, Edit and the buttons keep a ButtonText border, invalid fields a 2px one, and focus rings use Highlight.")],
    dos=[(dict(readonly=True, reason=""), "Don't leave a locked value unexplained.",
          dict(readonly=True), "Do say why it's locked and who can change it."),
         (dict(state="error", error="Invalid value."), "Don't say only that a value is invalid.",
          dict(state="error"), "Do say what's wrong, and keep what was typed."),
         (dict(PHONE, empty="—"), "Don't show a dash for a missing value.",
          PHONE, "Do say what to add."),
         (dict(CONTENT[3]["m"], state="editing", kbd=False), "Don't leave people to guess that Ctrl+Enter saves a note.",
          dict(CONTENT[3]["m"], state="editing"), "Do say which keys save and cancel.")],
)
