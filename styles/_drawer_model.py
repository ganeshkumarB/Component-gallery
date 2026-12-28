"""Drawers and side sheets, covered end to end: one anatomy on the native <dialog>, six looks, three sides, three
sizes, an edit form or a read-only details view, every state and the edge cases real products hit. Rendered by
render() here and, in the browser, by src/assets/js/render-drawer.js (a line-for-line port; tools/check.py compares
the two).

Anatomy:  <dialog class="drawer-{look}[ --start|--bottom][ --s|--l][ --busy]" aria-labelledby [aria-describedby] [dir]>
            <form __form method="dialog">
              [<span __handle>]  (bottom sheets)
              <div __header><div __heading><h2 __title id>…</h2>[<p __meta id>…</p>]</div>
                [<div __nav><button __step aria-label="Previous invoice"><button __step aria-label="Next invoice"></div>]
                <button __close type="submit" value="cancel" formnovalidate aria-label="Close"></div>
              <div __body>[<p __alert role="alert">] <div __field><label __label for><input __input id>…</div> | <dl __list>…</dl>
                          | <div __skeleton aria-hidden>…</div><p __sr role="status">Loading…</p></div>
              [<div __footer>[<p __note>Unsaved changes</p>]<button __btn value="cancel">Cancel</button><button __btn __btn--primary value="save">…</button></div>]
            </form>
          </dialog>
Modal: open it with dialog.showModal(); it docks to the inline-end edge, the browser traps focus, Esc closes it and
focus returns to the row that opened it. Beside a table: open it with dialog.show() inside a grid column, so the
panel pushes the table instead of covering it and the table stays usable. No JavaScript beyond show()/showModal().
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "up": '<path d="m6 15 6-6 6 6"/>',
         "down": '<path d="m6 9 6 6 6-6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
SHADOW = "0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .28)"
LOOKS = [
    dict(id="classic", name="Classic", family="Standard", rules=[
        ".{c} { box-shadow: " + SHADOW + "; }"],
     note="The reference drawer: a plain panel with rules under the header and over the footer. Edit forms and record details next to a table."),
    dict(id="tinted", name="Tinted", family="Standard", rules=[
        ".{c} { box-shadow: " + SHADOW + "; }",
        ".{c}__header, .{c}__footer { background: var(--bg-2, #f4f5f7); }",
        ".{c}__meta { color: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--fg, #111318)); }"],
     note="A tinted header and footer frame the scrolling body, so it's always clear what stays put. Long forms."),
    dict(id="floating", name="Floating", family="Floating", rules=[
        ".{c} { border-radius: 16px; box-shadow: 0 0 0 1px color-mix(in srgb, var(--line, #e5e7eb) 70%, transparent), 0 32px 64px -24px rgba(16, 24, 40, .35); }",
        ".{c}:modal { height: calc(100dvh - 24px); margin-block: 12px; margin-inline: auto 12px; border-radius: 16px; }",
        ".{c}--start:modal { margin-inline: 12px auto; }",
        ".{c}--bottom:modal { width: calc(100% - 24px); height: fit-content; margin: auto 12px 12px; }",
        ".{c}__header { border-bottom-color: transparent; }",
        ".{c} :is(.{c}__btn, .{c}__input) { border-radius: 10px; }"],
     note="Inset 12px from the screen edges with a 16px radius: lighter on wide screens, for previews and quick edits."),
    dict(id="editorial", name="Editorial", family="Minimal", rules=[
        ".{c} { border-inline-start: 3px solid var(--fg, #111318); box-shadow: " + SHADOW + "; }",
        ".{c}--bottom { border-inline-start: 0; border-top: 3px solid var(--fg, #111318); }",
        ".{c}__title { font-family: ui-serif, Georgia, serif; font-size: calc(21px * var(--_fk)); letter-spacing: -.01em; }",
        ".{c} :is(.{c}__btn, .{c}__input, .{c}__close, .{c}__step) { border-radius: 0; }"],
     note="A heavy rule on the open edge, square corners and a serif title: documents, contracts and review queues."),
    dict(id="dark", name="Dark", family="Floating", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .12); background: #16181e; color: var(--_fg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 24px 56px -16px rgba(0, 0, 0, .6); }",
        ".{c} :is(.{c}__title, .{c}__label, .{c}__row dd) { color: var(--_fg); }",
        ".{c} :is(.{c}__meta, .{c}__close, .{c}__step, .{c}__row dt) { color: var(--_muted); }",
        ".{c} :is(.{c}__header, .{c}__footer, .{c}__row) { border-color: var(--_line); }",
        ".{c}__footer { background: #16181e; }",
        ".{c} :is(.{c}__close, .{c}__step):hover { background: rgba(255, 255, 255, .08); color: var(--_fg); }",
        ".{c}__input { border-color: rgba(255, 255, 255, .4); background: rgba(255, 255, 255, .04); color: var(--_fg); }",
        ".{c}__btn { border-color: rgba(255, 255, 255, .16); background: transparent; color: var(--_fg); }",
        ".{c}__btn:hover:not(:disabled) { background: rgba(255, 255, 255, .08); }",
        ".{c}__btn--primary { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__btn--primary:hover:not(:disabled) { background: #a9c1ff; }",
        ".{c}__btn--primary:active:not(:disabled) { background: #c3d4ff; }",
        ".{c}__alert { background: rgba(249, 112, 102, .12); color: #fda29b; }",
        ".{c}__note { background: rgba(254, 200, 75, .12); color: #fec84b; } .{c}__dot { background: #fec84b; }",
        ".{c}__skeleton span { background: rgba(255, 255, 255, .08); }"],
     note="Its own dark panel and palette, so it reads the same over light and dark pages: consoles, editors and media tools."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 6px 6px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__title, .{c}__label, .{c}__close, .{c}__step, .{c}__row dd) { color: var(--fg, #111318); }",
        ".{c} :is(.{c}__meta, .{c}__row dt) { color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__note { border: 1.5px solid var(--fg, #111318); border-radius: 0; background: #ffd23f; color: #111111; } .{c}__dot { background: #111111; }",
        ".{c} :is(.{c}__header, .{c}__footer) { border-color: var(--fg, #111318); } .{c} .{c}__header { border-bottom-width: 2px; } .{c} .{c}__footer { border-top-width: 2px; }",
        ".{c}__footer { background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c} :is(.{c}__btn, .{c}__input) { border: 2px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__input { background: var(--bg, #ffffff); color: var(--fg, #111318); }",
        ".{c}__btn { background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); }",
        ".{c}__btn--primary { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__btn--primary:hover:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 70%, #827e72); }",
        ".{c}__btn--primary:active:not(:disabled) { transform: translate(2px, 2px); background: var(--fg, #111318); color: var(--bg, #ffffff); }"],
     note="Its own cream panel, 2px frame and hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Standard", "Floating", "Minimal", "Playful"]


def look_css(L):
    c = f"drawer-{L['id']}"
    A = "var(--accent, #2f62e8)"
    D = "var(--danger, #b42318)"
    FIELD = "color-mix(in srgb, var(--muted, #666e7b) 85%, var(--bg, #fff))"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_w: 400px; --_fx: 24px; --_fy: 0px; position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: var(--_w); max-width: 100%; max-height: 100%; margin: 0; padding: 0; border: 0; overflow: hidden; background: var(--bg, #fff); color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 1.45; text-align: start; overflow-wrap: break-word; }}",
        f".{c}:not([open]) {{ display: none; }}",
        f".{c}::backdrop {{ background: rgba(15, 17, 21, .45); }}",
        # modal: docked to the inline-end edge, full height
        f".{c}:modal {{ position: fixed; height: 100dvh; max-width: calc(100vw - 48px); max-height: none; margin-block: 0; margin-inline: auto 0; animation: {c}-in .2s ease-out; }}",
        f".{c}:dir(rtl), .{c}--start {{ --_fx: -24px; }}",
        f".{c}--start:dir(rtl) {{ --_fx: 24px; }}",
        f".{c}--start:modal {{ margin-inline: 0 auto; }}",
        f".{c}--bottom {{ --_w: 100%; --_fx: 0px; --_fy: 24px; border-start-start-radius: 16px; border-start-end-radius: 16px; }}",
        f".{c}--bottom:modal {{ width: 100%; max-width: none; height: fit-content; max-height: 85dvh; margin: auto 0 0; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translate(var(--_fx), var(--_fy)); }} }}",
        f".{c}__form {{ display: contents; }}",
        f".{c}__handle {{ align-self: center; flex: none; width: 36px; height: 4px; margin-top: 8px; border-radius: 2px; background: color-mix(in srgb, currentColor 30%, transparent); }}",
        f".{c}__header {{ display: flex; flex: none; align-items: flex-start; gap: 4px; padding-block: calc(16px * var(--_k)); padding-inline: calc(24px * var(--_k)) calc(16px * var(--_k)); border-bottom: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__heading {{ display: grid; flex: 1; gap: 2px; min-width: 0; padding-block: 6px; margin-inline-end: 8px; }}",
        f".{c}__title {{ margin: 0; color: var(--fg, #111318); font-size: calc(17px * var(--_fk)); font-weight: 600; line-height: 1.35; letter-spacing: -.015em; }}",
        f".{c}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); }}",
        f".{c}__nav {{ display: flex; flex: none; gap: 2px; padding-inline-end: 4px; margin-inline-end: 2px; border-inline-end: 1px solid var(--line, #e5e7eb); }}",
        f".{c} :is(.{c}__close, .{c}__step) {{ display: grid; flex: none; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c} :is(.{c}__close, .{c}__step):hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c} :is(.{c}__close, .{c}__step):active {{ background: color-mix(in srgb, var(--fg, #111318) 12%, transparent); }}",
        f".{c}__body {{ display: grid; flex: 1 1 auto; align-content: start; gap: calc(20px * var(--_k)); min-height: 0; padding: calc(24px * var(--_k)); overflow-y: auto; overscroll-behavior: contain; }}",
        f".{c}__field {{ display: grid; gap: 6px; }}",
        f".{c}__label {{ color: var(--fg, #111318); font-size: calc(13px * var(--_fk)); font-weight: 500; }}",
        f".{c}__input {{ box-sizing: border-box; width: 100%; min-height: calc(38px * var(--_k)); padding: 8px 10px; border: 1px solid {FIELD}; border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}",
        f".{c}__input--area {{ min-height: calc(88px * var(--_k)); resize: vertical; }}",
        f".{c}__alert {{ display: flex; align-items: flex-start; gap: 10px; margin: 0; padding: 12px 14px; border-radius: 10px; background: color-mix(in srgb, {D} 9%, var(--bg, #fff)); color: color-mix(in srgb, {D} 65%, var(--fg, #111318)); font-size: calc(13px * var(--_fk)); }}",
        f".{c}__alert svg {{ flex: none; margin-top: 2px; }}",
        f".{c}__list {{ display: grid; margin: 0; }}",
        f".{c}__row {{ display: grid; grid-template-columns: minmax(88px, 1fr) 2fr; gap: 12px; padding-block: 12px; border-bottom: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__row dt {{ color: var(--muted, #666e7b); }}",
        f".{c}__row dd {{ min-width: 0; margin: 0; color: var(--fg, #111318); }}",
        f".{c}__skeleton {{ display: grid; gap: 12px; }}",
        f".{c}__skeleton span {{ display: block; height: 38px; border-radius: 8px; background: var(--bg-2, #f4f5f7); animation: {c}-pulse 1.4s ease-in-out infinite; }}",
        f".{c}__skeleton span:first-child {{ width: 55%; height: 14px; }}",
        f"@keyframes {c}-pulse {{ 50% {{ opacity: .5; }} }}",
        f".{c}__footer {{ display: flex; flex: none; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 8px; padding: calc(16px * var(--_k)) calc(24px * var(--_k)); border-top: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }}",
        # the unsaved note is a status: a tinted pill in the warning tone, its text moved toward ink so it holds 4.5:1
        f".{c}__note {{ display: inline-flex; align-items: center; gap: 6px; margin: 0; margin-inline-end: auto; padding: 3px 10px 3px 8px; border-radius: 999px; background: color-mix(in srgb, var(--warning, #b54708) 12%, transparent); color: color-mix(in srgb, var(--warning, #b54708) 80%, var(--fg, #111318)); font-size: calc(12px * var(--_fk)); font-weight: 600; line-height: 16px; }}",
        f".{c}__dot {{ flex: none; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(14px * var(--_fk)); font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .1s; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__btn:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__btn--primary {{ border-color: {A}; background: {A}; color: var(--on-accent, #fff); }}",
        f".{c}__btn--primary:hover:not(:disabled) {{ background: color-mix(in srgb, {A} 86%, var(--fg, #111318)); }}",
        f".{c}__btn--primary:active:not(:disabled) {{ transform: translateY(1px); background: color-mix(in srgb, {A} 76%, var(--fg, #111318)); }}",
        f".{c}__input:disabled, .{c}__btn:disabled {{ opacity: .6; cursor: not-allowed; }}",
        f".{c}--busy .{c}__btn--primary:disabled {{ opacity: 1; cursor: progress; }}",
        f".{c} :is(.{c}__btn, .{c}__close, .{c}__step, .{c}__input):focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__spin {{ width: 14px; height: 14px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # sizes
        f".{c}--s {{ --_w: 320px; --_k: calc(.88 * var(--density, 1)); --_fk: .95; }}",
        f".{c}--l {{ --_w: 560px; }}",
        f".{c}--l :is(.{c}__btn, .{c}__close, .{c}__step) {{ min-width: 44px; min-height: 44px; }}",
        # phones: a side drawer takes the whole width
        f"@media (max-width: 480px) {{ .{c}:modal {{ width: 100%; max-width: none; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}:modal {{ animation: none; }} .{c}__skeleton span {{ animation: none; }} .{c}__spin {{ animation-duration: 2.4s; }} .{c} :is(.{c}__btn, .{c}__close, .{c}__step) {{ transition: none; }} .{c}__btn:active:not(:disabled) {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__btn--primary {{ border: 2px solid ButtonText; }} .{c} :is(.{c}__btn, .{c}__close, .{c}__step, .{c}__input):focus-visible {{ outline-color: Highlight; }} .{c}__alert {{ border: 1px solid CanvasText; }} .{c}__dot {{ background: CanvasText; forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(title="Invoice INV-2041", meta="Acme Corp · Due 12 March 2026",
            prev="Previous invoice", next="Next invoice", close_label="Close",
            customer_label="Customer", customer="Acme Corp", amount_label="Amount", amount="€4,200.00",
            notes_label="Notes", notes="Net 30. Send a reminder three days before the due date.",
            status_label="Status", status="Due in 12 days",
            cancel="Cancel", primary="Save changes", busy="Saving…", loading_text="Loading invoice…",
            dirty_text="Unsaved changes", error_text="Couldn’t save the invoice. Check your connection and try again.")


def render(look, m, uid="invoice"):
    """HTML for one look in one state. m is BASE updated with the side, size, view, state, content and parts."""
    m = {**BASE, **m}
    c = f"drawer-{look['id']}"
    busy, loading, err, dirty = bool(m.get("saving")), bool(m.get("loading")), bool(m.get("error")), bool(m.get("dirty"))
    details = m.get("view") == "details"
    mods = ""
    if m.get("side") in ("start", "bottom"):
        mods += f" {c}--{m['side']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if busy:
        mods += f" {c}--busy"
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-title"']
    if m.get("meta_on"):
        attrs.append(f'aria-describedby="{uid}-meta"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    dis = " disabled" if busy else ""
    out = [f'<dialog {" ".join(attrs)}>', f'  <form class="{c}__form" method="dialog">']
    if m.get("side") == "bottom":
        out.append(f'    <span class="{c}__handle" aria-hidden="true"></span>')
    head = f'<div class="{c}__heading"><h2 class="{c}__title" id="{uid}-title">{_h.escape(m["title"])}</h2>'
    if m.get("meta_on"):
        head += f'<p class="{c}__meta" id="{uid}-meta">{_h.escape(m["meta"])}</p>'
    head += "</div>"
    if m.get("nav"):
        head += (f'<div class="{c}__nav"><button class="{c}__step" type="button" aria-label="{_h.escape(m["prev"])}"{dis}>{icon("up", 18)}</button>'
                 f'<button class="{c}__step" type="button" aria-label="{_h.escape(m["next"])}"{dis}>{icon("down", 18)}</button></div>')
    head += (f'<button class="{c}__close" type="submit" value="cancel" formnovalidate aria-label="{_h.escape(m["close_label"])}"'
             f'{dis}{" autofocus" if details else ""}>{icon("x", 18)}</button>')
    out.append(f'    <div class="{c}__header">{head}</div>')
    out.append(f'    <div class="{c}__body">')
    if loading:
        out.append(f'      <div class="{c}__skeleton" aria-hidden="true" aria-busy="true"><span></span><span></span><span></span></div>')
        out.append(f'      <p class="{c}__sr" role="status">{_h.escape(m["loading_text"])}</p>')
    else:
        if err:
            out.append(f'      <p class="{c}__alert" role="alert">{icon("alert", 16)}{_h.escape(m["error_text"])}</p>')
        if details:
            rows = "".join(f'<div class="{c}__row"><dt>{_h.escape(m[k + "_label"])}</dt><dd>{_h.escape(m[k])}</dd></div>'
                           for k in ("customer", "amount", "status"))
            out.append(f'      <dl class="{c}__list">{rows}</dl>')
        else:
            auto = "" if busy else " autofocus"
            out.append(f'      <div class="{c}__field"><label class="{c}__label" for="{uid}-customer">{_h.escape(m["customer_label"])}</label>'
                       f'<input class="{c}__input" id="{uid}-customer" type="text" value="{_h.escape(m["customer"])}" autocomplete="organization"{dis}{auto}></div>')
            out.append(f'      <div class="{c}__field"><label class="{c}__label" for="{uid}-amount">{_h.escape(m["amount_label"])}</label>'
                       f'<input class="{c}__input" id="{uid}-amount" type="text" inputmode="decimal" value="{_h.escape(m["amount"])}"{dis}></div>')
            out.append(f'      <div class="{c}__field"><label class="{c}__label" for="{uid}-notes">{_h.escape(m["notes_label"])}</label>'
                       f'<textarea class="{c}__input {c}__input--area" id="{uid}-notes" rows="3"{dis}>{_h.escape(m["notes"])}</textarea></div>')
    out.append("    </div>")
    if not details:
        foot = ""
        if dirty and not busy:
            foot += f'<p class="{c}__note"><span class="{c}__dot" aria-hidden="true"></span>{_h.escape(m["dirty_text"])}</p>'
        foot += f'<button class="{c}__btn" type="submit" value="cancel" formnovalidate{dis}>{_h.escape(m["cancel"])}</button>'
        if busy:
            foot += f'<button class="{c}__btn {c}__btn--primary" type="submit" value="save" disabled><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(m["busy"])}</button>'
        else:
            foot += f'<button class="{c}__btn {c}__btn--primary" type="submit" value="save"{" disabled" if loading else ""}>{_h.escape(m["primary"])}</button>'
        out.append(f'    <div class="{c}__footer">{foot}</div>')
        if busy:
            out.append(f'    <p class="{c}__sr" role="status">{_h.escape(m["busy"])}</p>')
    out += ["  </form>", "</dialog>"]
    return "\n".join(out)


def named(html):
    """The drawer is labelled by its title; every button and field has a name."""
    top = _re.search(r"<dialog [^>]*>", html)
    if not top or 'aria-labelledby="' not in top.group(0):
        return False
    tid = _re.search(r'aria-labelledby="([^"]+)"', top.group(0)).group(1)
    if f'id="{tid}"' not in html:
        return False
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    fields = _re.findall(r"<(?:input|textarea) [^>]*>", html)
    return (all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons)
            and all('for="' + _re.search(r'id="([^"]+)"', f).group(1) + '"' in html for f in fields))


REQUIRED_CSS = ("--start", "--bottom", "--s ", "--l ", ":modal", "::backdrop", "__close", "__step", "__meta", "__note", "__alert",
                "__skeleton", "__spin", "__btn--primary:hover", ":active", "focus-visible", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="dirty", name="Unsaved", m=dict(dirty=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="saving", name="Saving", m=dict(saving=True)),
    dict(id="error", name="Error", m=dict(error=True, dirty=True)),
]
PARITY_STATES = ("default", "dirty", "loading", "saving", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(title="Invoice INV-2041 · Q3 platform subscription, overage and professional services",
         meta="Acme Corporation (EMEA holding), Finance operations · Due 12 March 2026 · Net 30 · Reminder scheduled",
         customer="Acme Corporation (EMEA holding) GmbH & Co. KG", notes="Net 30. Send a reminder three days before the due date, copy the account manager, and attach the signed statement of work and the usage export for February.")),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Rechnung INV-2041", meta="Acme GmbH · Fällig am 12. März 2026",
         prev="Vorherige Rechnung", next="Nächste Rechnung", close_label="Schließen", customer_label="Kunde", customer="Acme GmbH",
         amount_label="Betrag", amount="4.200,00 €", notes_label="Notizen", notes="Zahlbar in 30 Tagen. Drei Tage vor Fälligkeit erinnern.",
         status_label="Status", status="Fällig in 12 Tagen", cancel="Abbrechen", primary="Änderungen speichern", busy="Wird gespeichert…",
         loading_text="Rechnung wird geladen…", dirty_text="Ungespeicherte Änderungen",
         error_text="Die Rechnung konnte nicht gespeichert werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="الفاتورة INV-2041", meta="شركة أكمي · مستحقة في 12 مارس 2026",
         prev="الفاتورة السابقة", next="الفاتورة التالية", close_label="إغلاق", customer_label="العميل", customer="شركة أكمي",
         amount_label="المبلغ", amount="4٬200٫00 €", notes_label="ملاحظات", notes="الدفع خلال 30 يومًا. أرسل تذكيرًا قبل الاستحقاق بثلاثة أيام.",
         status_label="الحالة", status="مستحقة خلال 12 يومًا", cancel="إلغاء", primary="حفظ التغييرات", busy="جارٍ الحفظ…",
         loading_text="جارٍ تحميل الفاتورة…", dirty_text="تغييرات غير محفوظة", error_text="تعذر حفظ الفاتورة. تحقق من اتصالك وحاول مرة أخرى.")),
]

CONTROLS = [
    dict(id="view", name="Content", default="form", options=[
        dict(id="form", name="Edit form", m={}),
        dict(id="details", name="Details", m=dict(view="details"))]),
    dict(id="side", name="Side", default="end", options=[
        dict(id="end", name="End", m={}),
        dict(id="start", name="Start", m=dict(side="start")),
        dict(id="bottom", name="Bottom", m=dict(side="bottom"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="meta", name="Subtitle", m=dict(meta_on=True), on=True),
    dict(id="nav", name="Previous and next", m=dict(nav=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title and Close", "name the drawer and close it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(meta_on=True, nav=True, dirty=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "top", "__meta": "left", "__step": "top", "__close": "right", "__field": "left", "__note": "bottom", "__btn": "bottom"}
ANATOMY_PICK = {"__btn": 1}
FORCE_FIRST = ("__btn--primary", "__btn--primary", "")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-drawer.js composes the same way; tools/check.py compares the two."""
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
    """What render-drawer.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-title", title="Long titles and record names", why="Record names and customers run long; a header sized for “INV-2041” pushes the close button off the panel.",
         rule="Let the title wrap, keep Close and the record arrows pinned to the top of the header, and let the subtitle wrap under the title.",
         ms=[dict(CONTENT[0]["m"], meta_on=True, nav=True)]),
    dict(id="translation", title="30% longer when translated", why="German labels and buttons run 30–40% longer; two footer buttons sized for English overflow a 320px drawer.",
         rule="Let the footer wrap, and size the drawer from its content, not from the English labels.",
         ms=[dict(CONTENT[1]["m"], meta_on=True, size="s", dirty=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the drawer opens from the left and its header mirrors.",
         rule="Dock it with margin-inline and lay out the header with logical properties, so “end” means the left edge and everything mirrors.",
         ms=[dict(CONTENT[2]["m"], meta_on=True, nav=True)]),
    dict(id="modal-or-beside", title="Modal or beside the table", why="A modal drawer blocks the table people are comparing against; a non-modal one floating over it hides rows.",
         rule="Use showModal() for a task that blocks the page (an edit that must be saved or cancelled). To work next to a table, open it with show() inside a grid column so it pushes the table instead of covering it.",
         ms=[dict(view="details", meta_on=True)]),
    dict(id="focus-start", title="Where focus starts", why="Focus left on the table row means a keyboard user doesn't know the drawer opened; focus on the title of a form means an extra Tab.",
         rule="Put autofocus on the first field of an edit form, and on Close in a read-only details view.",
         ms=[{}, dict(view="details")]),
    dict(id="focus-return", title="Closing returns focus", why="When a drawer closes and focus falls to the top of the page, people lose their place in a 200-row table.",
         rule="Close it with the form's method=\"dialog\" or dialog.close(): after showModal() the browser returns focus to the row's button. After show(), move focus back to that row yourself.",
         ms=[dict(meta_on=True)]),
    dict(id="escape", title="Esc", why="A drawer that ignores Esc traps keyboard users; one that closes on Esc with typed changes loses their work.",
         rule="Esc closes it (the browser does this for modal drawers). With unsaved changes, listen for the cancel event, prevent it and ask before discarding.",
         ms=[dict(dirty=True)]),
    dict(id="unsaved", title="Unsaved changes", why="Clicking a different row, Close or the backdrop throws away a half-edited form without warning.",
         rule="Say “Unsaved changes” in the footer as soon as a field changes, and confirm before closing or switching records; never close on a backdrop click when something was typed.",
         ms=[dict(dirty=True, meta_on=True, nav=True)]),
    dict(id="sticky-footer", title="Long content scrolls, the actions stay", why="When the body is longer than the screen, Save scrolls away with it and people hunt for it.",
         rule="Only the body scrolls: the header and the footer stay fixed, and overscroll-behavior stops the page behind from scrolling.",
         ms=[dict(CONTENT[0]["m"], size="s")]),
    dict(id="narrow", title="Phones", why="A 400px drawer on a 360px phone leaves a sliver of page that's impossible to tap and pointless to see.",
         rule="Under 480px a side drawer takes the full width. For short choices, use the bottom side: a sheet with a handle that keeps the page's context visible.",
         ms=[dict(side="bottom", width="narrow", meta_on=True)]),
    dict(id="record-nav", title="Next record without closing", why="Reviewing 40 invoices by opening and closing a drawer 40 times is slow and loses the scroll position each time.",
         rule="Add Previous and Next buttons named for the record (“Next invoice”), and keep the drawer open while the table's selection follows.",
         ms=[dict(nav=True, meta_on=True, view="details")]),
    dict(id="stacking", title="One drawer at a time", why="A drawer that opens another drawer stacks backdrops and focus traps until nobody knows how deep they are.",
         rule="Don't stack drawers. Replace the content in place with a back button, or open the record as a full page.",
         ms=[dict(meta_on=True)]),
    dict(id="loading", title="Loading the record", why="An empty drawer that fills in a second later looks broken, and the layout jumps under the cursor.",
         rule="Open it at once with the title, hold the space with a skeleton marked aria-busy and announce “Loading invoice…” once, outside it. Save stays disabled until the data is there.",
         ms=[dict(loading=True, meta_on=True)]),
    dict(id="error", title="When saving fails", why="A drawer that closes on failure loses the edits; a red toast elsewhere doesn't say which record failed.",
         rule="Keep it open with the edits, say what failed and what to do in a role=\"alert\" message at the top of the body, and leave Save ready to try again.",
         ms=[dict(error=True, dirty=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the shadow, so the drawer has no edge against the page.",
         rule="Under forced-colors: active, give the drawer a CanvasText border and the main action a ButtonText border.",
         ms=[dict(meta_on=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="A panel sliding across the screen and a pulsing skeleton are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion the drawer appears without sliding, the skeleton stops pulsing and the spinner slows right down.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["Viewing or editing one record without leaving the list: an invoice, a ticket, a user.",
         "A form of a few fields that belongs to the page behind it.",
         "Details people compare with the table next to them."],
    avoid=[("A decision that must be made before going on", "a dialog"),
           ("Long, multi-step work or anything people link to", "a full page"),
           ("Navigation between sections", "the side navigation"),
           ("A message about what just happened", "a toast")],
    anatomy=[("Title", "__title", "Required", "An <h2> that labels the drawer; name the record."),
             ("Subtitle", "__meta", "Optional", "The record's context: customer, due date. Describes the drawer."),
             ("Previous / Next", "__step", "Optional", "Move through records without closing; named for the record."),
             ("Close", "__close", "Required", "A ✕ named “Close” that cancels."),
             ("Body", "__body", "Required", "Fields or details; the only part that scrolls."),
             ("Unsaved note", "__note", "Optional", "“Unsaved changes”, as soon as a field changes."),
             ("Buttons", "__btn", "Required", "Cancel first, the main action last; the footer stays in view.")],
    keys=[("Tab / Shift+Tab", "Move through the drawer; a modal drawer keeps focus inside."),
          ("Esc", "Closes it (the browser does this for modal drawers); ask first if there are unsaved changes."),
          ("Enter", "In a field, saves the form."),
          ("Space / Enter", "Press the focused button.")],
    sr=[("Opening", "“Invoice INV-2041, dialog. Acme Corp · Due 12 March 2026.”"),
        ("Previous / Next", "“Next invoice, button.”"),
        ("Loading", "“Loading invoice…”, once."),
        ("Saving", "“Saving…”, once."),
        ("Error", "The alert is read as soon as it appears.")],
    responsive=[("Width", "400px (S 320, L 560), never wider than the viewport minus 48px."),
                ("Phones", "Under 480px it takes the full width; Bottom makes it a sheet up to 85% of the height."),
                ("Height", "Full height; only the body scrolls between the header and the footer."),
                ("Touch", "Size L gives 44px buttons, Close and record arrows."),
                ("High contrast", "A CanvasText border replaces the shadow.")],
    dos=[(dict(title="Details"), "Don't title it “Details” or “Edit”.",
          dict(meta_on=True), "Do name the record."),
         (dict(dirty=True, dirty_text="", cancel="Close"), "Don't let Close discard edits silently.",
          dict(dirty=True), "Do say there are unsaved changes."),
         (dict(error=True, error_text="Error."), "Don't show a bare “Error”.",
          dict(error=True), "Do say what failed and what to do."),
         (dict(loading=True, loading_text="", meta=""), "Don't open an empty panel.",
          dict(loading=True, meta_on=True), "Do show the title and a skeleton at once.")],
)
