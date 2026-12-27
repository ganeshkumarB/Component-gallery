"""Form sections, covered end to end: the structure around fields in settings and record pages. One section anatomy,
six looks, one or two columns, every state (unsaved, saving, saved, errors, disabled, read-only) and the edge cases
real settings pages hit. Rendered by render() here and, in the browser, by src/assets/js/render-form.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <form class="form-{look}[ --cols]" aria-labelledby [aria-describedby] novalidate data-ug="form" data-unsaved [data-state] [dir]>
            <div __head><h2 __title id>…</h2>[<p __desc id>…</p>]</div>
            <div __body>
              [<div __summary role="alert" tabindex="-1" data-ug="form-summary"><h3 __sumtitle>…</h3><ul __sumlist><li><a __sumlink href="#field">…</a></li>…</ul></div>]
              [<p __notice>]  why the section can't be edited
              <div __grid>
                <div __field[ __field--wide]><label __label for>… [<span __mark>(optional)</span>]</label>
                  <div __control><input __input id> | <span __pick><select __input id></span> [<p __hint id>] [<p __msg id>]</div></div>
                <fieldset __field __field--wide __group id><legend __label>…</legend>
                  <div __control>[<p __hint>]<div __options><label __option><input __radio type="radio"><span>…</span></label>…</div></div></fieldset>
              </div>
              [<div __bar><p __status role="status">…</p><div __actions><button __btn __btn--discard type="reset"><button __btn __btn--primary type="submit"></div></div>]
            </div>
          </form>
Read-only (no permission): the same head and body in a <section __--ro>, with the values as a <dl> and no save bar.
Fields are native inputs, so typing, autofill and validation states need no script. form.js tracks unsaved changes
and moves focus to the error summary after a submit.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
         "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Every rule reads private colours (--_fg, --_danger …) that the root sets from the tokens; a look with its own
# palette (Brutalist) or an inverted part (the Floating bar) overrides them instead of restating every rule.
LOOKS = [
    dict(id="classic", name="Classic", family="Standard", rules=[],
         note="The reference: heading and description on top, labels above outlined fields, the save bar under a rule. Settings pages with one or a few sections."),
    dict(id="split", name="Split", family="Layout", rules=[
        ".{c} { --_max: 1000px; display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(16px * var(--_k)) calc(40px * var(--_k)); padding-top: calc(24px * var(--_k)); border-top: 1px solid var(--_line); }",
        ".{c}__head { flex: 1 1 220px; }",
        ".{c}__body { flex: 999 1 0; min-width: min(100%, 420px); }"],
     note="Heading and description in a column beside the fields, so a long settings page scans by its section names. Stacks when the section is under about 680px."),
    dict(id="card", name="Card", family="Surface", rules=[
        ".{c} { gap: 0; border: 1px solid var(--_line); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__head { padding: calc(24px * var(--_k)) calc(24px * var(--_k)) 0; }",
        ".{c}__body { padding: calc(24px * var(--_k)); }",
        ".{c}__bar { margin: calc(4px * var(--_k)) calc(-24px * var(--_k)) calc(-24px * var(--_k)); padding: calc(14px * var(--_k)) calc(24px * var(--_k)); border-radius: 0 0 15px 15px; background: var(--_bg2); }"],
     note="Each section is a card with its own Save in a tinted footer: settings pages where every section saves on its own."),
    dict(id="ruled", name="Ruled rows", family="Layout", rules=[
        ".{c} { --_col: 380px; }",
        ".{c}--cols { --_max: 880px; }",
        ".{c}__grid { row-gap: 0; border-top: 1px solid var(--_line); }",
        ".{c}__field { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 6px calc(16px * var(--_k)); padding-block: calc(14px * var(--_k)); border-bottom: 1px solid var(--_line); }",
        ".{c}__label { flex: 1 1 160px; width: auto; padding-top: calc(10px * var(--_k)); }",
        ".{c}__group .{c}__label, .{c}--ro .{c}__label { padding-top: 0; }",
        ".{c}__control { flex: 999 1 0; min-width: min(100%, 260px); }",
        ".{c}--ro .{c}__field { padding-bottom: calc(14px * var(--_k)); }",
        ".{c}__bar { border-top: 0; }"],
     note="Labels beside the fields with a hairline between rows, like a properties panel: admin consoles with many short fields. Labels move above a field when its row gets narrow."),
    dict(id="floating", name="Floating bar", family="Surface", rules=[
        ".{c}__bar { --_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_bg2: color-mix(in srgb, var(--bg, #ffffff) 14%, var(--fg, #111318)); --_muted: color-mix(in srgb, var(--bg, #ffffff) 74%, var(--fg, #111318)); --_edge: color-mix(in srgb, var(--bg, #ffffff) 55%, var(--fg, #111318)); --_success: var(--_fg); --_danger: var(--_fg); --_ring: var(--_fg); position: sticky; bottom: calc(12px * var(--_k)); z-index: 1; padding: calc(8px * var(--_k)) calc(8px * var(--_k)) calc(8px * var(--_k)) calc(16px * var(--_k)); border: 0; border-radius: 14px; background: var(--_bg); color: var(--_fg); box-shadow: 0 12px 32px -12px rgba(16, 24, 40, .45); }",
        ".{c}[data-state=\"dirty\"] .{c}__status { color: var(--_fg); }",
        # --_fg is inverted in the bar, so the hover is mixed from the page's own ink
        ".{c}__bar .{c}__btn--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) { background: color-mix(in srgb, var(--_accent) 86%, var(--fg, #111318)); }"],
     note="The save bar floats in inverted colours and sticks to the bottom of the screen while the section scrolls: long sections where Save would otherwise be out of sight."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bg2: color-mix(in srgb, var(--bg, #ffffff) 82%, #b18a05); --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 56%, #999077); --_line: var(--fg, #111318); --_accent: var(--fg, #111318); --_on: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: var(--fg, #111318); --_ring: #2f62e8; --_r: 0; padding: calc(20px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--_bg); box-shadow: 6px 6px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__title { font-size: 18px; text-transform: uppercase; letter-spacing: .03em; }",
        ".{c}__input { border-width: 2px; }",
        ".{c}__input:hover:not(:disabled) { box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__summary { border: 2px solid var(--fg, #111318); border-inline-start-width: 8px; border-inline-start-color: var(--_danger); background: color-mix(in srgb, var(--bg, #ffffff) 81%, #ff8661); }",
        ".{c}__bar { border-top-width: 2px; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__btn--primary { background: #ffd60a; color: #111111; }",
        ".{c}__btn--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) { background: #ffe34d; color: #111111; }",
        ".{c}__btn:active:not(:disabled):not([aria-disabled=\"true\"]) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 var(--fg, #111318); }"],
     note="A cream panel, 2px frame, hard shadow and a yellow Save, in its own colours in light mode and the page's in dark mode. Loud on purpose: one playful product, not a dense console."),
]
FAMILIES = ["Standard", "Layout", "Surface", "Playful"]


def look_css(L):
    c = f"form-{L['id']}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_bg2: var(--bg-2, #f4f5f7); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_accent: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: color-mix(in srgb, var(--_muted) 85%, var(--_bg)); --_ring: var(--_accent); --_r: 10px; --_max: 720px; --_col: 240px; box-sizing: border-box; display: grid; gap: calc(20px * var(--_k)); max-width: var(--_max); margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; overflow-wrap: anywhere; }}",
        f".{c}__head {{ display: grid; gap: 6px; min-width: 0; }}",
        f".{c}__title {{ margin: 0; color: var(--_fg); font-size: 18px; font-weight: 650; line-height: 26px; letter-spacing: -.015em; }}",
        f".{c}__desc {{ max-width: 60ch; margin: 0; color: var(--_muted); }}",
        f".{c}__body {{ display: grid; gap: calc(20px * var(--_k)); min-width: 0; }}",
        # one column, or as many 240px columns as fit (two at the most): stacks by itself in a narrow container
        f".{c}__grid {{ display: grid; gap: calc(16px * var(--_k)) calc(20px * var(--_k)); margin: 0; }}",
        f".{c}--cols .{c}__grid {{ grid-template-columns: repeat(auto-fit, minmax(min(100%, var(--_col)), 1fr)); }}",
        f".{c}__field {{ display: grid; align-content: start; gap: 6px; min-width: 0; margin: 0; padding: 0; border: 0; }}",
        f".{c}__field--wide {{ grid-column: 1 / -1; }}",
        # the float takes a legend out of the fieldset border, so it lays out like a label (and a grid item ignores it)
        f".{c}__label {{ float: left; width: 100%; padding: 0; color: var(--_fg); font-weight: 500; }}",
        f".{c}__mark {{ color: var(--_muted); font-weight: 400; }}",
        f".{c}__control {{ display: grid; gap: 6px; min-width: 0; margin: 0; }}",
        f".{c}__hint {{ margin: 0; color: var(--_muted); font-size: 13px; line-height: 18px; }}",
        f".{c}__input {{ box-sizing: border-box; width: 100%; min-height: calc(40px * var(--_k)); margin: 0; padding: 0 calc(12px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; transition: border-color .15s, box-shadow .15s; }}",
        f".{c}__input:hover:not(:disabled) {{ border-color: var(--_fg); }}",
        f".{c}__input:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__input[aria-invalid=\"true\"] {{ border-color: var(--_danger); box-shadow: inset 0 0 0 1px var(--_danger); }}",
        f".{c}__input:disabled {{ border-color: color-mix(in srgb, var(--_muted) 40%, transparent); background: var(--_bg2); color: var(--_muted); cursor: not-allowed; }}",
        f".{c}__input[type=\"email\"]:dir(rtl) {{ direction: ltr; text-align: right; }}",
        f".{c}__pick {{ position: relative; display: grid; }}",
        f".{c}__pick::after {{ content: \"\"; position: absolute; top: 50%; inset-inline-end: calc(15px * var(--_k)); width: 7px; height: 7px; margin-top: -6px; border: solid var(--_muted); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); pointer-events: none; }}",
        f".{c}__pick .{c}__input {{ -webkit-appearance: none; appearance: none; padding-inline-end: calc(36px * var(--_k)); cursor: pointer; }}",
        f".{c}__pick:has(.{c}__input:disabled)::after {{ opacity: .5; }}",
        f".{c}__options {{ display: grid; gap: calc(8px * var(--_k)); }}",
        f".{c}__option {{ display: flex; align-items: flex-start; gap: 10px; min-height: 24px; cursor: pointer; }}",
        f".{c}__radio {{ flex: none; width: 18px; height: 18px; margin: 1px 0 0; accent-color: var(--_accent); cursor: inherit; }}",
        f".{c}__radio:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__option:has(.{c}__radio:disabled) {{ color: var(--_muted); cursor: not-allowed; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--_danger); font-size: 13px; font-weight: 500; line-height: 18px; }}",
        f".{c}__msg svg, .{c}__notice svg, .{c}__sumtitle svg {{ flex: none; width: 16px; height: 16px; margin-top: 1px; }}",
        # the error summary: what to fix, each a link to its field; it takes focus after a submit
        f".{c}__summary {{ display: grid; gap: 8px; padding: calc(16px * var(--_k)) calc(18px * var(--_k)); border: 1px solid color-mix(in srgb, var(--_danger) 40%, var(--_bg)); border-inline-start: 4px solid var(--_danger); border-radius: var(--_r); background: color-mix(in srgb, var(--_danger) 6%, var(--_bg)); }}",
        f".{c}__summary:focus {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__summary[hidden], .{c}__msg[hidden] {{ display: none; }}",  # form.js hides them after Discard
        f".{c}__sumtitle {{ display: flex; gap: 8px; margin: 0; color: var(--_fg); font-size: 14px; font-weight: 600; line-height: 20px; }}",
        f".{c}__sumtitle svg {{ color: var(--_danger); }}",
        f".{c}__sumlist {{ display: grid; gap: 4px; margin: 0; padding-inline-start: 44px; }}",
        f".{c}__sumlink {{ color: var(--_danger); font-weight: 500; text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__sumlink:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__sumlink:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; border-radius: 2px; }}",
        # why it can't be edited (read-only or disabled), and the read-only values
        f".{c}__notice {{ display: flex; gap: 8px; margin: 0; padding: calc(12px * var(--_k)) calc(14px * var(--_k)); border-radius: var(--_r); background: var(--_bg2); color: var(--_fg); font-size: 13px; line-height: 18px; }}",
        f".{c}__notice svg {{ color: var(--_muted); }}",
        f".{c}--ro .{c}__field {{ padding-bottom: calc(12px * var(--_k)); border-bottom: 1px solid var(--_line); }}",
        f".{c}--ro .{c}__label {{ color: var(--_muted); font-size: 13px; font-weight: 400; line-height: 18px; }}",
        f".{c}__value {{ color: var(--_fg); }}",
        f".{c}__value--empty {{ color: var(--_muted); font-style: italic; }}",
        # the save bar: status, Discard and Save
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 8px; padding-top: calc(16px * var(--_k)); border-top: 1px solid var(--_line); }}",
        f".{c}__status {{ display: flex; flex: 1 1 auto; align-items: center; gap: 8px; min-width: 0; margin: 0; color: var(--_muted); font-size: 13px; line-height: 18px; }}",
        # the two buttons wrap as a pair, never apart
        f".{c}__actions {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-inline-start: auto; }}",
        f".{c}[data-state=\"dirty\"] .{c}__status {{ color: var(--_fg); }}",
        f".{c}[data-state=\"dirty\"] .{c}__status::before {{ content: \"\"; flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--_warn); }}",
        f".{c}[data-state=\"saving\"] .{c}__status::before {{ content: \"\"; flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # saved and failed read as tinted pills: a 12% wash of the status colour behind its text, moved a fifth of the way
        # to the ink so it holds 4.5:1 on the Card look's tinted footer too
        f".{c}[data-state=\"saved\"] .{c}__status {{ color: color-mix(in srgb, var(--_success) 80%, var(--_fg)); flex: 0 1 auto; margin-inline-end: auto; padding: 3px 10px; border-radius: 999px; background: color-mix(in srgb, currentColor 12%, transparent); font-weight: 600; }}",
        f".{c}[data-state=\"saved\"] .{c}__status::before {{ content: \"\"; flex: none; width: 5px; height: 10px; margin: -3px 3px 0; border: solid currentColor; border-width: 0 2px 2px 0; transform: rotate(45deg); }}",
        f".{c}[data-state=\"error\"] .{c}__status {{ color: color-mix(in srgb, var(--_danger) 80%, var(--_fg)); flex: 0 1 auto; margin-inline-end: auto; padding: 3px 10px; border-radius: 999px; background: color-mix(in srgb, currentColor 12%, transparent); font-weight: 600; }}",
        f".{c}[data-state=\"error\"] .{c}__status::before {{ content: \"\"; flex: none; width: 8px; height: 8px; border-radius: 50%; background: currentColor; }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 calc(16px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .1s; }}",
        f".{c}__btn:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: var(--_bg2); }}",
        f".{c}__btn:active:not(:disabled):not([aria-disabled=\"true\"]) {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__btn--primary {{ border-color: var(--_accent); background: var(--_accent); color: var(--_on); }}",
        f".{c}__btn--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: color-mix(in srgb, var(--_accent) 86%, var(--_fg)); }}",
        f".{c}__btn:disabled {{ opacity: .55; cursor: not-allowed; }}",
        f".{c}__btn[aria-disabled=\"true\"] {{ cursor: progress; }}",
        # Discard only while there is something to discard (form.js sets data-state="dirty")
        f".{c}:not([data-state=\"dirty\"]):not([data-state=\"error\"]) .{c}__btn--discard {{ display: none; }}",
        f"@media (pointer: coarse) {{ .{c}__input, .{c}__btn {{ min-height: 44px; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__input, .{c}__btn {{ transition: none; }} .{c}__btn:active:not(:disabled):not([aria-disabled=\"true\"]) {{ transform: none; }} .{c}[data-state=\"saving\"] .{c}__status::before {{ animation: none; }} }}",
        # forced colours drop backgrounds and shadows: give the summary, notice and fields real edges
        f"@media (forced-colors: active) {{ .{c}__input, .{c}__btn {{ border: 1px solid ButtonText; }} .{c}__btn--primary {{ border-width: 2px; }} .{c}__input:disabled {{ border-color: GrayText; }} .{c}__input[aria-invalid=\"true\"] {{ border-width: 2px; }} .{c}__summary, .{c}__notice {{ border: 1px solid CanvasText; }} .{c}__input:focus-visible, .{c}__btn:focus-visible, .{c}__radio:focus-visible, .{c}__sumlink:focus-visible, .{c}__summary:focus {{ outline-color: Highlight; }} .{c}[data-state=\"dirty\"] .{c}__status::before, .{c}[data-state=\"error\"] .{c}__status::before {{ forced-color-adjust: none; background: CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
ZONES = [dict(value="berlin", label="(UTC+01:00) Berlin"), dict(value="london", label="(UTC+00:00) London"),
         dict(value="new-york", label="(UTC−05:00) New York")]
BASE = dict(
    title="Workspace details", desc="How Field Operations appears to the people you invite and on the invoices you send.",
    fields=[dict(id="name", label="Workspace name", value="Field Operations", auto="organization", err="Enter a workspace name", bad=""),
            dict(id="email", label="Billing email", type="email", value="billing@fieldops.example", auto="email",
                 hint="Invoices and payment receipts go here.", err="Enter an email address in the right format, like name@example.com", bad="billing@fieldops"),
            dict(id="tax", label="Tax ID", value="", hint="VAT or GST number, printed on every invoice.", err="Enter a tax ID of 8 to 12 letters and numbers", bad="DE81"),
            dict(id="zone", label="Time zone", type="select", value="berlin", options=ZONES, err="Choose a time zone", bad="")],
    group=dict(id="remind", legend="Send invoice reminders", hint="Reminders go to the billing contact of each customer, such as Northwind Traders.",
               value="before", err="Choose when to send reminders", bad="",
               options=[dict(value="before", label="3 days before the due date"), dict(value="due", label="On the due date"),
                        dict(value="off", label="Don't send reminders")]),
    required=["name", "email", "zone", "remind"], mark="optional", opt_text="optional", req_text="required",
    desc_on=True, hints=True, group_on=True, bar=True,
    save="Save changes", discard="Discard", unsaved="Unsaved changes", saving_text="Saving…", saved_text="All changes saved",
    sum_one="Fix 1 problem to save", sum_many="Fix {n} problems to save",
    bar_one="Not saved. Fix the problem above.", bar_many="Not saved. Fix the {n} problems above.",
    failed_text="Couldn't save. Check your connection and try again.",
    ro_note="You can view these settings. Only workspace admins can change them; ask Priya Nair.",
    off_note="Invoicing is turned off for Field Operations. Turn it on in Billing to change these settings.",
    empty_value="Not set",
)
esc = _h.escape


def render(look, m, uid="workspace"):
    """HTML for one look in one state. m is BASE updated with the layout, state, content and parts."""
    m = {**BASE, **m}
    c = f"form-{look['id']}"
    ro, off = bool(m.get("readonly")), bool(m.get("disabled"))
    st = "" if ro or off else (m.get("state") or "")
    group = m["group"] if m.get("group_on") else None
    every = m["fields"] + ([group] if group else [])
    bad = [f for f in every if f["id"] in (m.get("invalid") or [])] if st == "error" else []
    ids = [f["id"] for f in bad]
    n = len(bad)
    req = m.get("required") or []
    tag = "section" if ro else "form"
    mods = (f" {c}--cols" if m.get("cols") else "") + (f" {c}--ro" if ro else "")
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-title"']
    if m.get("desc_on"):
        attrs.append(f'aria-describedby="{uid}-desc"')
    if not ro:
        attrs += ["novalidate", 'data-ug="form"', f'data-unsaved="{esc(m["unsaved"])}"']
        if st:
            attrs.append(f'data-state="{"error" if st == "failed" else st}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')

    def mark(f):
        if m.get("mark") == "required":
            return f' <span class="{c}__mark">({esc(m["req_text"])})</span>' if f["id"] in req else ""
        return "" if f["id"] in req else f' <span class="{c}__mark">({esc(m["opt_text"])})</span>'

    def err(f):
        return m.get("err_text") or f["err"]

    def described(f, fid):
        out = ([f"{fid}-hint"] if m.get("hints") and f.get("hint") else []) + ([f"{fid}-msg"] if f["id"] in ids else [])
        return f' aria-describedby="{" ".join(out)}"' if out else ""

    def hint_lines(f, fid):
        return [f'          <p class="{c}__hint" id="{fid}-hint">{esc(f["hint"])}</p>'] if m.get("hints") and f.get("hint") else []

    def msg_lines(f, fid):
        return [f'          <p class="{c}__msg" id="{fid}-msg">{icon("alert")}{esc(err(f))}</p>'] if f["id"] in ids else []

    def value(f):
        return f["bad"] if f["id"] in ids else f["value"]

    def field(f):
        fid = f"{uid}-{f['id']}"
        a = [f'class="{c}__input"', f'id="{fid}"', f'name="{f["id"]}"']
        if f.get("type") != "select":
            a += [f'type="{f.get("type") or "text"}"', f'value="{esc(value(f))}"']
        if f.get("auto"):
            a.append(f'autocomplete="{f["auto"]}"')
        if f["id"] in req:
            a.append("required")
        if f["id"] in ids:
            a.append('aria-invalid="true"')
        tail = described(f, fid) + (" disabled" if off else "")
        out = [f'      <div class="{c}__field">',
               f'        <label class="{c}__label" for="{fid}">{esc(f["label"])}{mark(f)}</label>',
               f'        <div class="{c}__control">']
        if f.get("type") == "select":
            opts = "".join(f'<option value="{o["value"]}"{" selected" if o["value"] == value(f) else ""}>{esc(o["label"])}</option>' for o in f["options"])
            out.append(f'          <span class="{c}__pick"><select {" ".join(a)}{tail}>{opts}</select></span>')
        else:
            out.append(f'          <input {" ".join(a)}{tail}>')
        return out + hint_lines(f, fid) + msg_lines(f, fid) + ["        </div>", "      </div>"]

    def radios(g):
        gid = f"{uid}-{g['id']}"
        out = [f'      <fieldset class="{c}__field {c}__field--wide {c}__group" id="{gid}"{described(g, gid)}>',
               f'        <legend class="{c}__label">{esc(g["legend"])}{mark(g)}</legend>',
               f'        <div class="{c}__control">'] + hint_lines(g, gid) + [f'          <div class="{c}__options">']
        for o in g["options"]:
            a = [f'class="{c}__radio"', 'type="radio"', f'name="{g["id"]}"', f'value="{o["value"]}"']
            if o["value"] == value(g):
                a.append("checked")
            if g["id"] in req:
                a.append("required")
            if g["id"] in ids:
                a.append('aria-invalid="true"')
            if off:
                a.append("disabled")
            out.append(f'            <label class="{c}__option"><input {" ".join(a)}><span>{esc(o["label"])}</span></label>')
        return out + ["          </div>"] + msg_lines(g, gid) + ["        </div>", "      </fieldset>"]

    def shown(f):
        if f.get("options"):
            hit = [o["label"] for o in f["options"] if o["value"] == f["value"]]
            return hit[0] if hit else ""
        return f["value"]

    def row(label, text, wide):
        empty = f" {c}__value--empty" if not text else ""
        return (f'      <div class="{c}__field{" " + c + "__field--wide" if wide else ""}"><dt class="{c}__label">{esc(label)}</dt>'
                f'<dd class="{c}__control {c}__value{empty}">{esc(text or m["empty_value"])}</dd></div>')

    out = [f'<{tag} {" ".join(attrs)}>', f'  <div class="{c}__head">',
           f'    <h2 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h2>']
    if m.get("desc_on"):
        out.append(f'    <p class="{c}__desc" id="{uid}-desc">{esc(m["desc"])}</p>')
    out += ["  </div>", f'  <div class="{c}__body">']
    if n and not m.get("summary_off"):
        title = m["sum_one"] if n == 1 else m["sum_many"].replace("{n}", str(n))
        out.append(f'    <div class="{c}__summary" role="alert" tabindex="-1" aria-labelledby="{uid}-sum" data-ug="form-summary">')
        out.append(f'      <h3 class="{c}__sumtitle" id="{uid}-sum">{icon("alert")}{esc(title)}</h3>')
        out.append(f'      <ul class="{c}__sumlist">')
        out += [f'        <li><a class="{c}__sumlink" href="#{uid}-{f["id"]}">{esc(err(f))}</a></li>' for f in bad]
        out += ["      </ul>", "    </div>"]
    note = m["ro_note"] if ro else m["off_note"] if off else ""
    if note:
        out.append(f'    <p class="{c}__notice">{icon("lock" if ro else "info")}{esc(note)}</p>')
    if ro:
        out.append(f'    <dl class="{c}__grid">')
        out += [row(f["label"], shown(f), False) for f in m["fields"]]
        if group:
            out.append(row(group["legend"], shown(group), True))
        out.append("    </dl>")
    else:
        out.append(f'    <div class="{c}__grid">')
        for f in m["fields"]:
            out += field(f)
        if group:
            out += radios(group)
        out.append("    </div>")
        if m.get("bar"):
            text = {"dirty": m["unsaved"], "saving": m["saving_text"], "saved": m["saved_text"], "failed": m["failed_text"],
                    "error": m["bar_one"] if n == 1 else m["bar_many"].replace("{n}", str(n))}.get(st, "")
            dis = ' aria-disabled="true"' if st == "saving" else " disabled" if off else ""
            out += [f'    <div class="{c}__bar">',
                    f'      <p class="{c}__status" role="status">{esc(text)}</p>',
                    f'      <div class="{c}__actions"><button class="{c}__btn {c}__btn--discard" type="reset"{dis}>{esc(m["discard"])}</button>'
                    f'<button class="{c}__btn {c}__btn--primary" type="submit"{dis}>{esc(m["save"])}</button></div>',
                    "    </div>"]
    out += ["  </div>", f"</{tag}>"]
    return "\n".join(out)


def named(html):
    """The section is named by its heading, every field has a label, every group a legend, every button text."""
    top = _re.match(r"<(?:form|section) [^>]*>", html)
    if not top:
        return False
    ref = _re.search(r'aria-labelledby="([^"]+)"', top.group(0))
    if not ref or f'id="{ref.group(1)}"' not in html:
        return False
    for tag in _re.findall(r"<(?:input|select)\b[^>]*>", html):
        if 'type="radio"' in tag:
            continue
        fid = _re.search(r'\sid="([^"]+)"', tag)
        if not fid or f'for="{fid.group(1)}"' not in html:
            return False
    radios = len(_re.findall(r'type="radio"', html))
    if radios != len(_re.findall(r'<label class="[\w-]+__option"><input [^>]*type="radio"[^>]*><span>[^<]+</span></label>', html)):
        return False
    if html.count("<fieldset") != html.count("<legend") or html.count("<dt") != html.count("<dd"):
        return False
    return all(_re.sub(r"<[^>]+>", "", b).strip() for b in _re.findall(r"<button [^>]*>.*?</button>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":focus-visible", ":active", ":disabled", 'aria-invalid="true"', 'aria-disabled="true"', "--cols", "--ro",
                "__summary", "__notice", "__value--empty", "__btn--discard", '[data-state="dirty"]', '[data-state="saving"]',
                '[data-state="saved"]', '[data-state="error"]', "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ERROR = dict(state="error", invalid=["name", "email"])
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="dirty", name="Unsaved", m=dict(state="dirty")),
    dict(id="saving", name="Saving", m=dict(state="saving")),
    dict(id="saved", name="Saved", m=dict(state="saved")),
    dict(id="error", name="Error", m=ERROR),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="readonly", name="Read-only", m=dict(readonly=True)),
]
PARITY_STATES = ("default", "dirty", "saving", "error", "disabled", "readonly")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Workspace details, invoicing defaults and reminder settings for every customer account",
        desc="How Field Operations appears to the people you invite, on the invoices and receipts you send to customers such as Northwind Traders and Acme Logistics, and in reminder emails.",
        fields=[dict(id="name", label="Legal workspace name, as printed on contracts, invoices and receipts", value="Field Operations Europe, Middle East and Africa (EMEA) Regional Services GmbH",
                     auto="organization", err="Enter the legal name of the workspace, as it appears on your contracts", bad=""),
                dict(id="email", label="Billing email for invoices, receipts and failed-payment notices", type="email", value="accounts-payable.emea.field-operations@northwind-traders.example",
                     auto="email", hint="Invoices, payment receipts and failed-payment notices for every customer go to this address, and only this one.",
                     err="Enter an email address in the right format, like name@example.com, without spaces", bad="accounts-payable.emea@"),
                dict(id="tax", label="Tax or VAT registration number", value="", hint="Printed on every invoice. Required by law for customers in the EU, the UK and Switzerland.",
                     err="Enter a tax ID of 8 to 12 letters and numbers", bad="DE81"),
                dict(id="zone", label="Time zone for due dates, reminder emails and reports", type="select", value="berlin", err="Choose a time zone", bad="",
                     options=[dict(value="berlin", label="(UTC+01:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna"),
                              dict(value="london", label="(UTC+00:00) Dublin, Edinburgh, Lisbon, London"),
                              dict(value="new-york", label="(UTC−05:00) Eastern Time (US and Canada)")])],
        group=dict(id="remind", legend="When should we remind customers about invoices that are about to fall due?",
                   hint="Reminders go to the billing contact of each customer, such as the accounts payable team at Acme Logistics, and copy the account owner.",
                   value="before", err="Choose when to send reminders, or choose not to send them", bad="",
                   options=[dict(value="before", label="Three working days before the due date, then again on the day"),
                            dict(value="due", label="Once, on the morning of the due date in the customer's time zone"),
                            dict(value="off", label="Don't send reminders; the account owner follows up by hand")]))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        title="Details des Arbeitsbereichs", desc="So erscheint Field Operations für eingeladene Personen und auf den Rechnungen, die Sie versenden.",
        fields=[dict(id="name", label="Name des Arbeitsbereichs", value="Field Operations", auto="organization", err="Geben Sie einen Namen für den Arbeitsbereich ein", bad=""),
                dict(id="email", label="E-Mail-Adresse für Rechnungen", type="email", value="billing@fieldops.example", auto="email",
                     hint="Rechnungen und Zahlungsbelege werden an diese Adresse gesendet.", err="Geben Sie eine E-Mail-Adresse im richtigen Format ein, z. B. name@example.com", bad="billing@fieldops"),
                dict(id="tax", label="Umsatzsteuer-Identifikationsnummer", value="", hint="USt-IdNr. oder GST-Nummer, wird auf jeder Rechnung gedruckt.",
                     err="Geben Sie eine Steuernummer mit 8 bis 12 Buchstaben und Ziffern ein", bad="DE81"),
                dict(id="zone", label="Zeitzone", type="select", value="berlin", err="Wählen Sie eine Zeitzone", bad="",
                     options=[dict(value="berlin", label="(UTC+01:00) Berlin"), dict(value="london", label="(UTC+00:00) London"),
                              dict(value="new-york", label="(UTC−05:00) New York")])],
        group=dict(id="remind", legend="Zahlungserinnerungen senden", hint="Erinnerungen gehen an den Rechnungskontakt jedes Kunden, zum Beispiel Northwind Traders.",
                   value="before", err="Wählen Sie, wann Erinnerungen gesendet werden", bad="",
                   options=[dict(value="before", label="3 Tage vor dem Fälligkeitsdatum"), dict(value="due", label="Am Fälligkeitsdatum"),
                            dict(value="off", label="Keine Erinnerungen senden")]),
        opt_text="optional", req_text="Pflichtfeld", save="Änderungen speichern", discard="Verwerfen", unsaved="Ungespeicherte Änderungen",
        saving_text="Wird gespeichert…", saved_text="Alle Änderungen gespeichert",
        sum_one="Beheben Sie 1 Problem, um zu speichern", sum_many="Beheben Sie {n} Probleme, um zu speichern",
        bar_one="Nicht gespeichert. Beheben Sie das Problem oben.", bar_many="Nicht gespeichert. Beheben Sie die {n} Probleme oben.",
        failed_text="Speichern fehlgeschlagen. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
        ro_note="Sie können diese Einstellungen ansehen. Nur Admins des Arbeitsbereichs können sie ändern; wenden Sie sich an Priya Nair.",
        off_note="Die Rechnungsstellung ist für Field Operations ausgeschaltet. Schalten Sie sie unter Abrechnung ein, um diese Einstellungen zu ändern.",
        empty_value="Nicht festgelegt")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", title="تفاصيل مساحة العمل", desc="كيف تظهر Field Operations للأشخاص الذين تدعوهم وعلى الفواتير التي ترسلها.",
        fields=[dict(id="name", label="اسم مساحة العمل", value="العمليات الميدانية", auto="organization", err="أدخل اسمًا لمساحة العمل", bad=""),
                dict(id="email", label="البريد الإلكتروني للفوترة", type="email", value="billing@fieldops.example", auto="email",
                     hint="تُرسل الفواتير وإيصالات الدفع إلى هذا العنوان.", err="أدخل بريدًا إلكترونيًا بالتنسيق الصحيح، مثل name@example.com", bad="billing@fieldops"),
                dict(id="tax", label="الرقم الضريبي", value="", hint="رقم ضريبة القيمة المضافة، يُطبع على كل فاتورة.", err="أدخل رقمًا ضريبيًا من 8 إلى 12 حرفًا ورقمًا", bad="DE81"),
                dict(id="zone", label="المنطقة الزمنية", type="select", value="riyadh", err="اختر منطقة زمنية", bad="",
                     options=[dict(value="riyadh", label="(UTC+03:00) الرياض"), dict(value="dubai", label="(UTC+04:00) دبي"),
                              dict(value="cairo", label="(UTC+02:00) القاهرة")])],
        group=dict(id="remind", legend="إرسال تذكيرات الفواتير", hint="تُرسل التذكيرات إلى جهة اتصال الفوترة لدى كل عميل.",
                   value="before", err="اختر موعد إرسال التذكيرات", bad="",
                   options=[dict(value="before", label="قبل تاريخ الاستحقاق بثلاثة أيام"), dict(value="due", label="في تاريخ الاستحقاق"),
                            dict(value="off", label="عدم إرسال تذكيرات")]),
        opt_text="اختياري", req_text="مطلوب", save="حفظ التغييرات", discard="تجاهل", unsaved="تغييرات غير محفوظة",
        saving_text="جارٍ الحفظ…", saved_text="تم حفظ كل التغييرات", sum_one="أصلح مشكلة واحدة للحفظ", sum_many="أصلح {n} مشكلات للحفظ",
        bar_one="لم يتم الحفظ. أصلح المشكلة أعلاه.", bar_many="لم يتم الحفظ. أصلح المشكلات أعلاه ({n}).",
        failed_text="تعذّر الحفظ. تحقق من اتصالك وحاول مرة أخرى.",
        ro_note="يمكنك عرض هذه الإعدادات. يستطيع مسؤولو مساحة العمل فقط تغييرها؛ تواصل مع Priya Nair.",
        off_note="الفوترة متوقفة في Field Operations. شغّلها من صفحة الفوترة لتغيير هذه الإعدادات.", empty_value="غير محدد")),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="one", options=[
        dict(id="one", name="One column", m={}),
        dict(id="two", name="Two columns", m=dict(cols=True))]),
]

PARTS = [
    dict(id="desc", name="Description", m=dict(desc_on=True), off=dict(desc_on=False), on=True),
    dict(id="hints", name="Field hints", m=dict(hints=True), off=dict(hints=False), on=True),
    dict(id="group", name="Grouped question", m=dict(group_on=True), off=dict(group_on=False), on=True),
    dict(id="bar", name="Save bar", m=dict(bar=True), off=dict(bar=False), on=True, js=True),
]

# Page settings read by tools/complete.py
LOCKED = ("Heading", "names the section")
WIDTH_LABEL = "Container width"
JS = dict(file="form.js", parts=["*"], note="Unsaved changes and focus on the error summary need", facts="tracks unsaved changes and moves focus to the error summary")
FORCE_FIRST = ("__field", "__input", ":first-child")   # hover and focus are shown on the first field only
ANATOMY_DEMO = dict(ERROR)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"": "top", "__title": "left", "__desc": "left", "__summary": "left", "__field": "left", "__label": "right", "__mark": "right",
                 "__hint": "right", "__input": "right", "__msg": "right", "__group": "left", "__bar": "left", "__status": "left"}
ANATOMY_PICK = {"__field": 0, "__label": 0, "__mark": 0, "__hint": 0, "__input": 0, "__msg": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-form.js composes the same way; tools/check.py compares the two."""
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
    """What render-form.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long labels and values", why="Legal names, billing addresses and settings labels in enterprise products run long; fixed label widths and single-line labels push fields out of the section.",
         rule="Labels, hints and the description wrap; inputs take the whole column and scroll their own text. Nothing is truncated, and the section never scrolls sideways.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German labels and buttons run 30–40% longer; a save bar sized for “Discard” and “Save changes” overflows, and two columns squeeze labels onto three lines.",
         rule="The bar wraps with its buttons kept together, and two columns fall back to one when they get too narrow for their labels.",
         ms=[dict(CONTENT[1]["m"], cols=True, state="dirty")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the whole section mirrors; margins set with left and right leave the select arrow and the save buttons on the wrong side.",
         rule="Lay it out with logical properties so dir=\"rtl\" mirrors labels, the select arrow and the save bar. Email addresses stay left-to-right inside their field.",
         ms=[dict(CONTENT[2]["m"], state="dirty")]),
    dict(id="error-summary", title="Errors after Save", why="On a long section, errors under fields below the fold make Save look broken, and screen reader users don't hear about them at all.",
         rule="Show a summary at the top that says how many problems there are and lists each as a link to its field, and move focus to it after the submit (form.js does this). Each link puts focus in its field.",
         ms=[ERROR]),
    dict(id="inline-errors", title="Inline errors match the summary", why="When the summary says one thing and the field another, or the field is emptied, people can't tell what to change.",
         rule="Put the same words under the field, set aria-invalid and link the message with aria-describedby after the hint. Keep what people typed so they can correct it.",
         ms=[dict(ERROR, cols=True, invalid=["email", "tax"])]),
    dict(id="required", title="Mark the minority", why="Marking every field as required adds noise to most of the form and still leaves people guessing about the rest.",
         rule="When most fields are required, mark the optional ones “(optional)”; when most are optional, mark the required ones “(required)”. Always in words, never an asterisk alone. The required attribute tells screen readers either way.",
         ms=[{}, dict(required=["name"], mark="required")]),
    dict(id="group", title="One question, one fieldset", why="Radios without a group name are read as loose options: “On the due date, radio button” answers a question nobody heard.",
         rule="Wrap options that answer one question in a <fieldset> whose <legend> asks it, and link the group's hint to the fieldset. Don't wrap single fields, or the whole form, in fieldsets.",
         ms=[dict(desc_on=False)]),
    dict(id="unsaved", title="Unsaved changes", why="Settings pages have several sections and a sidebar; people change one field, click away and lose it without knowing it wasn't saved.",
         rule="As soon as a value differs from the saved one, the status line says “Unsaved changes” and Discard appears; form.js does both, and clears them when the value goes back. Your app asks before leaving the page or switching sections while it shows.",
         ms=[dict(state="dirty")]),
    dict(id="saving", title="Saving and saved", why="A Save button that becomes disabled drops keyboard focus to the top of the page, and a silent save leaves people unsure it worked.",
         rule="While saving, keep Save in place with aria-disabled (not disabled) so focus stays, and say “Saving…” in the status line (don't mark the form aria-busy: it silences that line). Then say “All changes saved” until the next edit.",
         ms=[dict(state="saving"), dict(state="saved")]),
    dict(id="save-failed", title="When saving fails", why="A failed request that empties the form, or a toast that disappears before it's read, throws away the person's work.",
         rule="Keep every value, say in the status line that nothing was saved and what to do, and leave Save ready to try again. Discard stays available.",
         ms=[dict(state="failed")]),
    dict(id="permission", title="No permission to edit", why="People who can't edit get a form of greyed-out fields they can't read well or copy, and no idea who can change them.",
         rule="Show the values as text in a description list, say why it's read-only and who to ask, and leave out Save and Discard.",
         ms=[dict(readonly=True)]),
    dict(id="disabled-why", title="Disabled or read-only", why="Disabled and read-only look alike but mean different things: one depends on another setting, the other on who you are.",
         rule="Disable the fields only when another setting turns this section off, and say which one and where to change it. For a missing permission, use the read-only view.",
         ms=[dict(disabled=True), dict(readonly=True)]),
    dict(id="narrow", title="Two columns on a narrow screen", why="Side-by-side fields squeezed into a phone, a drawer or a split view leave labels on three lines and inputs too short to read.",
         rule="Fields sit side by side only while each column is at least 240px wide; below that they stack in reading order. It depends on the section's width, not the viewport, so it also works in drawers.",
         ms=[dict(cols=True, width="narrow")]),
    dict(id="sticky-bar", title="Long sections keep Save in reach", why="When a section is taller than the screen, Save and the unsaved note are below the fold and people leave without saving.",
         rule="Make the bar sticky at the bottom of the viewport while its section is on screen (the Floating bar look does this), so the status and Save stay in sight.",
         ms=[dict(state="dirty", cols=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so the summary's tint, the status dot and the field fills disappear.",
         rule="Under forced-colors: active, the summary and notice get a CanvasText border, invalid fields a 2px border, the status dot is drawn in CanvasText and focus rings use Highlight.",
         ms=[ERROR]),
]

SPEC = dict(
    use=["Settings and record pages split into sections, each with its own heading and Save.",
         "Several related fields that are saved together and checked together.",
         "A page some people can edit and others can only read."],
    avoid=[("One setting that takes effect at once", "a toggle"),
           ("A long task done in order, step by step", "a stepper"),
           ("A quick edit of one row from a table", "a drawer"),
           ("Choosing one of many saved records", "a select or a table")],
    anatomy=[("Section", "", "Required", "A <form> named by its heading, so it's a landmark people can jump to."),
             ("Heading", "__title", "Required", "An <h2> that names the section and the form."),
             ("Description", "__desc", "Optional", "What these settings affect; it describes the form."),
             ("Error summary", "__summary", "Optional", "After a failed Save: what to fix, each a link to its field. Takes focus."),
             ("Field", "__field", "Required", "A label and its control; spans both columns when it's wide."),
             ("Label", "__label", "Required", "A <label for> (a <legend> in a group), always visible."),
             ("Marker", "__mark", "Optional", "“(optional)” or “(required)”, on the minority only."),
             ("Hint", "__hint", "Optional", "Format or consequence, linked with aria-describedby."),
             ("Input", "__input", "Required", "A native input or select; keeps what was typed when it's invalid."),
             ("Error message", "__msg", "Optional", "The summary's words under the field, linked to it."),
             ("Group", "__group", "Optional", "A <fieldset> and <legend> around options that answer one question."),
             ("Save bar", "__bar", "Optional", "The status line, Discard and Save, at the end of the section."),
             ("Status", "__status", "Optional", "A role=\"status\" line: unsaved, saving, saved or not saved.")],
    keys=[("Tab / Shift+Tab", "Move through the fields, the group's options and the bar's buttons in reading order."),
          ("Enter", "In a text field, submits the form: the same as Save."),
          ("↑ ↓ ← →", "In the group, move to the next option and select it; the group is one tab stop."),
          ("Space / Enter", "On Discard or Save, press it. On a summary link, Enter puts focus in that field (form.js).")],
    sr=[("Section", "“Workspace details, form.” The heading names the landmark; the description may be read with it."),
        ("Field", "“Billing email, edit text, required. Invoices and payment receipts go here.”"),
        ("Group", "“Send invoice reminders, group. 3 days before the due date, radio button, checked, 1 of 3.”"),
        ("Error summary", "Focus moves to it after Save: “Fix 2 problems to save”, then its links, each named by its problem."),
        ("Invalid field", "“Workspace name, edit text, required, invalid entry. Enter a workspace name.”"),
        ("Status", "“Unsaved changes”, “Saving…” and “All changes saved” are announced once, without moving focus."),
        ("Read-only", "A description list: “Workspace name, Field Operations”, with the reason read first.")],
    responsive=[("Two columns", "Each column is at least 240px; below that the fields stack. It follows the section's width, not the viewport."),
                ("Split and Ruled rows", "The heading column and the side labels move above their fields when there isn't room."),
                ("Save bar", "Wraps, keeping Discard and Save together; the Floating bar sticks to the bottom of the screen."),
                ("Touch", "Fields and buttons grow to 44px on coarse pointers."),
                ("High contrast", "Fields, buttons, the summary and the notice keep real borders under forced colours.")],
    dos=[(dict(ERROR, summary_off=True), "Don't leave errors only under the fields: on a long page Save seems to do nothing.",
          ERROR, "Do list them at the top as links, and move focus there."),
         (dict(mark="required"), "Don't mark every field when most are required.",
          {}, "Do mark the few optional ones."),
         (dict(disabled=True, off_note=""), "Don't grey out fields for people who can't edit, with no reason.",
          dict(readonly=True), "Do show the values as text and say who can change them."),
         (dict(ERROR, err_text="Invalid value"), "Don't say only that a value is invalid.",
          ERROR, "Do say what to enter, in the field's own terms.")],
)
