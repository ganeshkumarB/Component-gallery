"""Dialogs, covered end to end: one anatomy on the native <dialog>, seven looks, two tones, three sizes, two
button layouts, every state and the edge cases real products hit. Rendered by render() here and, in the browser,
by src/assets/js/render-modal.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <dialog class="modal-{look}[ --danger][ --s|--l][ --stack][ --busy]" aria-labelledby aria-describedby [dir]>
            <form __form method="dialog">
              <div __header>[<span __icon>]<h2 __title id>…</h2>[<button __close type="submit" value="cancel" formnovalidate aria-label="Close">]</div>
              <div __body><p __text id>…</p>[<p __alert role="alert">]  [<div __field><label __label for><input __input id>[<p __error id>]</div>]</div>
              <div __footer>[<label __option><input type="checkbox">…</label>]<button __btn value="cancel" formnovalidate>Cancel</button><button __btn __btn--primary value="confirm">…</button></div>
            </form>
          </dialog>
Open it with dialog.showModal(): the browser traps focus, closes on Esc and returns focus to the button that
opened it. The form's method="dialog" closes it from any of its buttons with no script, and dialog.returnValue
says which one ("cancel" or "confirm"). autofocus marks where focus starts.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
         "warn": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="classic", name="Classic", family="Standard", rules=[
        ".{c} { border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); }"],
     note="The reference dialog: a 16px panel, a plain header, the actions at the end. Cancel first, the action last."),
    dict(id="divided", name="Divided", family="Standard", rules=[
        ".{c} { border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); }",
        ".{c}__header { padding-bottom: calc(20px * var(--_k)); border-bottom: 1px solid var(--line, #e5e7eb); }",
        ".{c}__body { padding-top: calc(20px * var(--_k)); }",
        ".{c}__footer { padding-block: calc(16px * var(--_k)); border-top: 1px solid var(--line, #e5e7eb); border-end-start-radius: inherit; border-end-end-radius: inherit; background: var(--bg-2, #f4f5f7); }"],
     note="Rules under the header and over a tinted footer: for form dialogs with more than one field, where the body scrolls."),
    dict(id="centered", name="Centered", family="Alert", rules=[
        ".{c} { border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); text-align: center; }",
        ".{c}__header { flex-direction: column; align-items: center; }",
        ".{c}__icon { width: 48px; height: 48px; border-radius: 50%; background: color-mix(in srgb, currentColor 12%, transparent); }",
        ".{c}__close { position: absolute; top: 14px; inset-inline-end: 14px; margin: 0; }",
        ".{c}__field { text-align: start; }",
        ".{c}__footer { justify-content: center; }",
        ".{c}__footer .{c}__btn { flex: 1 1 0; }",
        ".{c}__option { flex-basis: 100%; justify-content: center; margin: 0; }"],
     note="A centred medallion, title and equal buttons: for one short decision, read in a second."),
    dict(id="soft", name="Soft", family="Standard", rules=[
        ".{c} { border-radius: 20px; background: var(--bg, #fff); box-shadow: 0 32px 64px -24px rgba(16, 24, 40, .35), 0 0 0 1px color-mix(in srgb, var(--line, #e5e7eb) 60%, transparent); }",
        ".{c}__icon { width: 36px; height: 36px; border-radius: 10px; background: color-mix(in srgb, currentColor 12%, transparent); }",
        ".{c} :is(.{c}__btn, .{c}__input) { border-radius: 999px; }",
        ".{c}__input { padding-inline: 14px; }"],
     note="A 20px radius, a deeper shadow and pill buttons: consumer and onboarding flows."),
    dict(id="editorial", name="Editorial", family="Minimal", rules=[
        ".{c} { border-top: 3px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -20px rgba(16, 24, 40, .3); }",
        ".{c}__title { font-family: ui-serif, Georgia, serif; font-size: calc(21px * var(--_fk)); font-weight: 600; letter-spacing: -.01em; }",
        ".{c} :is(.{c}__btn, .{c}__input, .{c}__close) { border-radius: 0; }"],
     note="Square corners, a heavy top rule and a serif title: for documents, publishing and legal confirmations."),
    dict(id="dark", name="Dark", family="Alert", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .12); border-radius: 16px; background: #16181e; color: var(--_fg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 24px 56px -16px rgba(0, 0, 0, .6); }",
        ".{c} :is(.{c}__title, .{c}__label, .{c}__option, .{c}__close:hover) { color: var(--_fg); }",
        ".{c} :is(.{c}__text, .{c}__close) { color: var(--_muted); }",
        ".{c}__close:hover { background: rgba(255, 255, 255, .08); }",
        ".{c}__icon { color: #8fb0ff; }",
        ".{c}--danger .{c}__icon { color: #fda29b; }",
        ".{c}__input { border-color: var(--_muted); background: rgba(255, 255, 255, .04); color: var(--_fg); }",
        ".{c}__btn { border-color: rgba(255, 255, 255, .16); background: transparent; color: var(--_fg); }",
        ".{c}__btn:hover:not(:disabled) { background: rgba(255, 255, 255, .08); }",
        ".{c}__btn--primary { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__btn--primary:hover:not(:disabled) { background: #a9c1ff; }",
        ".{c}__btn--primary:active:not(:disabled) { background: #c3d4ff; }",
        ".{c}--danger .{c}__btn--primary { border-color: #f97066; background: #f97066; color: #1a0705; }",
        ".{c}--danger .{c}__btn--primary:hover { background: #fda29b; }",
        ".{c}--danger .{c}__btn--primary:active:not(:disabled) { background: #fecdca; }",
        ".{c} :is(.{c}__error, .{c}__alert) { color: #fda29b; }",
        ".{c}__alert { background: rgba(249, 112, 102, .12); }"],
     note="Its own dark panel and palette, so it reads the same over light and dark pages: media, editors, consoles."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 6px 6px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__title, .{c}__label, .{c}__option, .{c}__close) { color: var(--fg, #111318); }",
        ".{c}__text { color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__header { padding-bottom: calc(16px * var(--_k)); border-bottom: 2px solid var(--fg, #111318); }",
        ".{c}__body { padding-top: calc(16px * var(--_k)); }",
        ".{c}__icon { color: var(--fg, #111318); }",
        ".{c} :is(.{c}__btn, .{c}__input, .{c}__close) { border: 2px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__close { border-color: transparent; }",
        ".{c}__input { background: var(--bg, #ffffff); color: var(--fg, #111318); }",
        ".{c}__btn { background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); }",
        ".{c}__btn--primary { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}--danger .{c}__btn--primary { border-color: var(--fg, #111318); background: #ff5a36; color: #111318; }",
        ".{c}--danger .{c}__btn--primary:hover { background: #ff7a5c; }",
        ".{c}--danger .{c}__btn--primary:active:not(:disabled) { background: #ff8f75; }",
        ".{c}__btn--primary:active:not(:disabled) { transform: translate(2px, 2px); }",
        # the shared hover (accent 86% + black) mixed from --fg too, so the cream-to-dark ink keeps 4.5:1 in dark
        ".{c}:not(.{c}--danger) .{c}__btn--primary:hover:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 23%, #2f67fd); }",
        ".{c}:not(.{c}--danger) .{c}__btn--primary:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 30%, #2c62f1); }"],
     note="Its own cream panel, 2px frame and hard shadow, with an orange action for deletes."),
]
FAMILIES = ["Standard", "Alert", "Minimal", "Playful"]


def look_css(L):
    c = f"modal-{L['id']}"
    A = "var(--accent, #2f62e8)"
    D = "var(--danger, #b42318)"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_w: 440px; position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: var(--_w); max-width: 100%; max-height: 100%; padding: 0; overflow: hidden; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 1.45; text-align: start; overflow-wrap: break-word; }}",
        f".{c}:modal {{ position: fixed; max-width: calc(100vw - 32px); max-height: calc(100dvh - 32px); animation: {c}-in .18s ease-out; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(8px) scale(.98); }} }}",
        f".{c}__form {{ display: contents; }}",
        f".{c}__header {{ display: flex; align-items: flex-start; gap: 12px; padding: calc(24px * var(--_k)) calc(24px * var(--_k)) 0; }}",
        f".{c}__icon {{ display: grid; flex: none; place-items: center; color: {A}; }}",
        f".{c}--danger .{c}__icon {{ color: {D}; }}",
        f".{c}__title {{ flex: 1; min-width: 0; margin: 0; color: var(--fg, #111318); font-size: calc(17px * var(--_fk)); font-weight: 600; line-height: 1.35; letter-spacing: -.015em; }}",
        f".{c}__close {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; margin: -6px -8px 0 0; margin-inline: 0 -8px; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; }}",
        f".{c}__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__body {{ display: grid; flex: 1 1 auto; gap: 16px; min-height: 0; padding: calc(8px * var(--_k)) calc(24px * var(--_k)) calc(24px * var(--_k)); overflow-y: auto; }}",
        f".{c}__text {{ margin: 0; color: var(--muted, #666e7b); }}",
        f".{c}__field {{ display: grid; gap: 6px; }}",
        f".{c}__label {{ color: var(--fg, #111318); font-size: calc(13px * var(--_fk)); font-weight: 500; }}",
        f".{c}__input {{ box-sizing: border-box; width: 100%; height: calc(38px * var(--_k)); padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}",
        f".{c}__input[aria-invalid=\"true\"] {{ border-color: {D}; }}",
        f".{c}__error {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; color: {D}; font-size: calc(13px * var(--_fk)); }}",
        f".{c}__error svg {{ flex: none; margin-top: 2px; }}",
        f".{c}__alert {{ display: flex; align-items: flex-start; gap: 10px; margin: 0; padding: 12px 14px; border-radius: 10px; background: color-mix(in srgb, {D} 9%, var(--bg, #fff)); color: {D}; font-size: calc(13px * var(--_fk)); }}",
        f".{c}__alert svg {{ flex: none; margin-top: 2px; }}",
        f".{c}__footer {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 8px; padding: 0 calc(24px * var(--_k)) calc(24px * var(--_k)); }}",
        f".{c}__option {{ display: inline-flex; align-items: center; gap: 8px; margin-inline-end: auto; color: var(--fg, #111318); font-size: calc(13px * var(--_fk)); cursor: pointer; }}",
        f".{c}__option input {{ width: 16px; height: 16px; margin: 0; accent-color: {A}; }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(14px * var(--_fk)); font-weight: 600; cursor: pointer; transition: background-color .15s, transform .1s; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__btn:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__btn--primary {{ border-color: {A}; background: {A}; color: var(--on-accent, #fff); }}",
        # mixed from --fg, not black: the fill moves away from its own ink in light and in dark
        f".{c}__btn--primary:hover:not(:disabled) {{ background: color-mix(in srgb, {A} 86%, var(--fg, #111318)); }}",
        f".{c}__btn--primary:active:not(:disabled) {{ transform: translateY(1px); background: color-mix(in srgb, {A} 76%, var(--fg, #111318)); }}",
        f".{c}--danger .{c}__btn--primary {{ border-color: {D}; background: {D}; color: var(--on-danger, #fff); }}",
        f".{c}--danger .{c}__btn--primary:hover {{ background: color-mix(in srgb, {D} 84%, var(--fg, #111318)); }}",
        f".{c}--danger .{c}__btn--primary:active:not(:disabled) {{ background: color-mix(in srgb, {D} 74%, var(--fg, #111318)); }}",
        f".{c}__btn:disabled {{ opacity: .6; cursor: not-allowed; }}",
        f".{c}__btn:focus-visible, .{c}__close:focus-visible, .{c}__input:focus-visible, .{c}__option input:focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__btn--primary:focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__spin {{ width: 14px; height: 14px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--busy .{c}__btn--primary:disabled {{ opacity: 1; cursor: progress; }}",
        # sizes and the stacked button layout
        f".{c}--s {{ --_w: 360px; --_k: calc(.85 * var(--density, 1)); --_fk: .95; }}",
        f".{c}--l {{ --_w: 560px; --_k: calc(1.2 * var(--density, 1)); }}",
        f".{c}--l :is(.{c}__btn, .{c}__close) {{ min-height: 44px; min-width: 44px; }}",
        f".{c}--stack .{c}__footer {{ flex-direction: column-reverse; align-items: stretch; }}",
        f".{c}--stack .{c}__footer .{c}__btn {{ flex: none; width: 100%; }}",
        f".{c}--stack .{c}__option {{ margin-inline-end: 0; }}",
        # phones: the modal becomes a sheet on the bottom edge
        f"@media (max-width: 480px) {{ .{c}:modal {{ width: 100%; max-width: none; margin: auto 0 0; border-end-start-radius: 0; border-end-end-radius: 0; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}:modal {{ animation: none; }} .{c}__spin {{ animation-duration: 2.4s; }} .{c}__btn {{ transition: none; }} .{c}__btn:active:not(:disabled) {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__btn--primary {{ border: 2px solid ButtonText; }} :is(.{c}__btn, .{c}__close, .{c}__input):focus-visible {{ outline-color: Highlight; }} .{c}__alert {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(title="Archive “Billing redesign”?", text="The project moves to Archived and stops syncing. You can restore it at any time.",
            primary="Archive project", busy="Archiving…",
            d_title="Delete “Billing redesign”?", d_text="This deletes the project and its 42 files for everyone on the team. You can’t undo this.",
            d_primary="Delete project", d_busy="Deleting…",
            cancel="Cancel", close_label="Close", option_label="Don’t ask me again",
            field_label="Type the project name to confirm", field_value="Billing redesign", field_bad="Billing redesig",
            field_error="The name doesn’t match. Type “Billing redesign”.",
            error_text="Couldn’t archive the project. Check your connection and try again.",
            d_error_text="Couldn’t delete the project. Check your connection and try again.")


def render(look, m, uid="archive"):
    """HTML for one look in one state. m is BASE updated with the tone, size, buttons, state, content and parts."""
    m = {**BASE, **m}
    c = f"modal-{look['id']}"
    d = m.get("tone") == "danger"
    pick = lambda k: m[("d_" + k) if d else k]
    busy, err, field = bool(m.get("loading")), bool(m.get("error")), bool(m.get("field"))
    mods = ""
    if d:
        mods += f" {c}--danger"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("stack"):
        mods += f" {c}--stack"
    if busy:
        mods += f" {c}--busy"
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-title"', f'aria-describedby="{uid}-text"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<dialog {" ".join(attrs)}>', f'  <form class="{c}__form" method="dialog">']
    head = ""
    if m.get("icon"):
        head += f'<span class="{c}__icon">{icon("warn" if d else "info", 20)}</span>'
    head += f'<h2 class="{c}__title" id="{uid}-title">{_h.escape(pick("title"))}</h2>'
    if m.get("close"):
        head += (f'<button class="{c}__close" type="submit" value="cancel" formnovalidate aria-label="{_h.escape(m["close_label"])}"'
                 f'{" disabled" if busy else ""}>{icon("x", 18)}</button>')
    out.append(f'    <div class="{c}__header">{head}</div>')
    out.append(f'    <div class="{c}__body">')
    out.append(f'      <p class="{c}__text" id="{uid}-text">{_h.escape(pick("text"))}</p>')
    if err and not field:
        out.append(f'      <p class="{c}__alert" role="alert">{icon("alert", 16)}{_h.escape(pick("error_text"))}</p>')
    if field:
        bad = err
        val = m["field_bad"] if bad else m["field_value"]
        inv = f' aria-invalid="true" aria-describedby="{uid}-error"' if bad else ""
        out.append(f'      <div class="{c}__field"><label class="{c}__label" for="{uid}-field">{_h.escape(m["field_label"])}</label>'
                   f'<input class="{c}__input" id="{uid}-field" type="text" value="{_h.escape(val)}" required autocomplete="off"{inv}{" disabled" if busy else ""}{" autofocus" if not busy else ""}>'
                   + (f'<p class="{c}__error" id="{uid}-error">{icon("alert", 14)}{_h.escape(m["field_error"])}</p>' if bad else "") + "</div>")
    out.append("    </div>")
    foot = ""
    if m.get("option"):
        foot += f'<label class="{c}__option"><input type="checkbox" name="remember"{" disabled" if busy else ""}>{_h.escape(m["option_label"])}</label>'
    dis = " disabled" if busy else ""
    auto = " autofocus" if (d and not field and not busy) else ""
    foot += f'<button class="{c}__btn" type="submit" value="cancel" formnovalidate{dis}{auto}>{_h.escape(m["cancel"])}</button>'
    if busy:
        foot += f'<button class="{c}__btn {c}__btn--primary" type="submit" value="confirm" disabled><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(pick("busy"))}</button>'
    else:
        foot += f'<button class="{c}__btn {c}__btn--primary" type="submit" value="confirm"{"" if (d or field) else " autofocus"}>{_h.escape(pick("primary"))}</button>'
    out.append(f'    <div class="{c}__footer">{foot}</div>')
    if busy:
        out.append(f'    <p class="{c}__sr" role="status">{_h.escape(pick("busy"))}</p>')
    out += ["  </form>", "</dialog>"]
    return "\n".join(out)


def named(html):
    """The dialog is labelled by its title, every button and field has a name."""
    top = _re.search(r"<dialog [^>]*>", html)
    if not top or 'aria-labelledby="' not in top.group(0):
        return False
    tid = _re.search(r'aria-labelledby="([^"]+)"', top.group(0)).group(1)
    if f'id="{tid}"' not in html:
        return False
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    inputs = _re.findall(r'<input [^>]*type="text"[^>]*>', html)
    return (all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons)
            and all('for="' + _re.search(r'id="([^"]+)"', i).group(1) + '"' in html for i in inputs))


REQUIRED_CSS = ("--danger", "__btn--primary:hover", ":active", "focus-visible", ":modal", "__close", "__icon", "__field", "__error",
                "__alert", "__option", "__spin", "--s ", "--l ", "--stack", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="loading", name="Working", m=dict(loading=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "loading", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(title="Archive “Billing redesign: Q3 invoicing, dunning and revenue recognition”?",
         text="The project moves to Archived and stops syncing with Stripe, NetSuite and the data warehouse. Its 42 files, 318 comments and 12 automations stay as they are, and you can restore everything at any time from Settings → Archived projects.",
         d_title="Delete “Billing redesign: Q3 invoicing, dunning and revenue recognition”?",
         d_text="This deletes the project, its 42 files, 318 comments and 12 automations for everyone on the team, and stops every sync. You can’t undo this.")),
    dict(id="translated", name="Translated (+30%)", m=dict(title="„Billing-Neugestaltung“ archivieren?", text="Das Projekt wird archiviert und nicht mehr synchronisiert. Sie können es jederzeit wiederherstellen.",
         primary="Projekt archivieren", busy="Wird archiviert…", d_title="„Billing-Neugestaltung“ löschen?",
         d_text="Dadurch werden das Projekt und seine 42 Dateien für alle im Team gelöscht. Dies kann nicht rückgängig gemacht werden.",
         d_primary="Projekt endgültig löschen", d_busy="Wird gelöscht…", cancel="Abbrechen", close_label="Schließen", option_label="Nicht mehr fragen",
         field_label="Geben Sie zur Bestätigung den Projektnamen ein", field_value="Billing-Neugestaltung", field_bad="Billing-Neugestaltun",
         field_error="Der Name stimmt nicht überein. Geben Sie „Billing-Neugestaltung“ ein.",
         error_text="Das Projekt konnte nicht archiviert werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
         d_error_text="Das Projekt konnte nicht gelöscht werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="أرشفة «إعادة تصميم الفوترة»؟", text="سينتقل المشروع إلى الأرشيف ويتوقف عن المزامنة. يمكنك استعادته في أي وقت.",
         primary="أرشفة المشروع", busy="جارٍ الأرشفة…", d_title="حذف «إعادة تصميم الفوترة»؟",
         d_text="سيؤدي هذا إلى حذف المشروع وملفاته الـ42 لجميع أعضاء الفريق. لا يمكن التراجع عن ذلك.", d_primary="حذف المشروع", d_busy="جارٍ الحذف…",
         cancel="إلغاء", close_label="إغلاق", option_label="لا تسألني مرة أخرى", field_label="اكتب اسم المشروع للتأكيد", field_value="إعادة تصميم الفوترة",
         field_bad="إعادة تصميم الفوتر", field_error="الاسم غير مطابق. اكتب «إعادة تصميم الفوترة».",
         error_text="تعذرت أرشفة المشروع. تحقق من اتصالك وحاول مرة أخرى.", d_error_text="تعذر حذف المشروع. تحقق من اتصالك وحاول مرة أخرى.")),
]

CONTROLS = [
    dict(id="tone", name="Tone", default="neutral", options=[
        dict(id="neutral", name="Neutral", m={}),
        dict(id="danger", name="Destructive", m=dict(tone="danger"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="buttons", name="Buttons", default="end", options=[
        dict(id="end", name="At the end", m={}),
        dict(id="stack", name="Full width", m=dict(stack=True))]),
]

PARTS = [
    dict(id="icon", name="Icon", m=dict(icon=True)),
    dict(id="close", name="Close button", m=dict(close=True)),
    dict(id="field", name="Confirm field", m=dict(field=True)),
    dict(id="option", name="Checkbox", m=dict(option=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title", "names the dialog")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(icon=True, close=True, field=True, option=True, tone="danger")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__icon": "left", "__title": "top", "__close": "right", "__text": "left", "__field": "left", "__option": "bottom", "__btn": "bottom"}
ANATOMY_PICK = {"__btn": 1}
FORCE_FIRST = ("__btn--primary", "__btn--primary", "")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-modal.js composes the same way; tools/check.py compares the two."""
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
    """What render-modal.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-title", title="Long titles and text", why="Project names and consequences run long; a dialog sized for “Delete file?” clips or overflows.",
         rule="Let the title wrap, keep the dialog's width, and let the body scroll between a fixed header and footer when it outgrows the screen.",
         ms=[dict(CONTENT[0]["m"], tone="danger", close=True)]),
    dict(id="translation", title="30% longer when translated", why="German button labels run 30–40% longer, and two buttons sized for English overflow the footer.",
         rule="Let the footer wrap; on narrow dialogs stack the buttons full width, the action on top.",
         ms=[dict(CONTENT[1]["m"], tone="danger", stack=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the close button, the icon and the button order all mirror.",
         rule="Place everything with logical properties and flex order, never left and right, so the dialog mirrors itself.",
         ms=[dict(CONTENT[2]["m"], icon=True, close=True)]),
    dict(id="focus-start", title="Where focus starts", why="Focus that lands on “Delete” turns an accidental Enter into data loss; focus that lands on the title of a form makes people Tab to the field.",
         rule="Put autofocus on the field in a form, on Cancel in a destructive dialog, and on the action otherwise.",
         ms=[dict(tone="danger")]),
    dict(id="focus-return", title="Closing returns focus", why="When a dialog closes and focus falls to the top of the page, keyboard users lose their place.",
         rule="Open it with showModal() and close it with the form's method=\"dialog\" or dialog.close(): the browser returns focus to the button that opened it.",
         ms=[{}]),
    dict(id="escape", title="Esc and the backdrop", why="Esc that does nothing traps people; a backdrop click that throws away a half-filled form loses their work.",
         rule="Esc always cancels (the browser does it). Close on a backdrop click only when nothing has been typed.",
         ms=[dict(field=True)]),
    dict(id="destructive", title="Destructive actions", why="“Are you sure?” with OK and Cancel says nothing about what will be lost.",
         rule="Name the object in the title, say what's lost in the text, and label the action with the verb and the object: “Delete project”.",
         ms=[dict(tone="danger", icon=True)]),
    dict(id="type-to-confirm", title="Confirming a big delete", why="A second click is too easy for something that deletes data for a whole team.",
         rule="Ask people to type the name. The field is required, so the browser blocks the action until it's filled; check it matches before deleting.",
         ms=[dict(tone="danger", field=True, error=True)]),
    dict(id="close-button", title="The close button", why="An unnamed ✕ is read as “button”, and a dialog with only a ✕ hides how to cancel.",
         rule="Name it “Close”, keep a visible Cancel next to the action, and make both cancel, not confirm.",
         ms=[dict(close=True, icon=True)]),
    dict(id="narrow", title="Narrow screens", why="A 440px dialog on a 360px phone loses its margins and its buttons overflow.",
         rule="Cap the width at the viewport minus 32px; under 480px dock it to the bottom as a sheet with full-width buttons.",
         ms=[dict(stack=True, width="narrow", tone="danger")]),
    dict(id="loading", title="While it works", why="A dialog that closes before the work is done hides failures; one that does nothing looks frozen.",
         rule="Keep it open, disable the buttons, show progress on the action itself (“Deleting…”) and announce it once.",
         ms=[dict(loading=True, tone="danger")]),
    dict(id="error", title="When it fails", why="A failure that closes the dialog loses the context, and a red border alone doesn't say what to do.",
         rule="Keep the dialog open, say what failed and what to do in a role=\"alert\" message, and leave the action ready to try again.",
         ms=[dict(error=True)]),
    dict(id="nesting", title="One dialog at a time", why="A dialog that opens another dialog stacks backdrops and focus traps until nobody knows how to get out.",
         rule="Don't nest dialogs. Swap the content in place, or use a full page for multi-step work.",
         ms=[dict(close=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove shadows, so a dialog has no edge over the page.",
         rule="Under forced-colors: active, give the dialog a CanvasText border and the action a ButtonText border.",
         ms=[dict(icon=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Zooming dialogs and spinning loaders are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion the dialog appears without animation and the spinner slows right down.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["A decision that must be made before going on: confirming a delete, an irreversible change.",
         "A short task that belongs to the current page: rename, invite, a one or two field form.",
         "Something that blocks work until it's acknowledged."],
    avoid=[("Telling people something happened", "a toast or an inline message"),
           ("Long forms or several steps", "a full page"),
           ("Details people compare with the page behind", "a side panel"),
           ("Errors from a form on the page", "inline field errors")],
    anatomy=[("Icon", "__icon", "Optional", "Sets the tone: info for neutral, a warning for destructive. Hidden from screen readers."),
             ("Title", "__title", "Required", "An <h2> that labels the dialog. Name the object: “Delete “Billing redesign”?”"),
             ("Close", "__close", "Optional", "A ✕ named “Close” that cancels; never the only way out."),
             ("Text", "__text", "Required", "Describes the dialog: what happens and what's lost."),
             ("Field", "__field", "Optional", "A labelled input; required fields block the action natively."),
             ("Checkbox", "__option", "Optional", "A choice that goes with the decision, at the start of the footer."),
             ("Buttons", "__btn", "Required", "Cancel first, the action last; the action says the verb and the object.")],
    keys=[("Tab / Shift+Tab", "Move between the dialog's controls; focus stays inside while it's open."),
          ("Esc", "Cancels and closes. The browser does this."),
          ("Enter", "In the field, submits the action (blocked while the field is invalid)."),
          ("Space / Enter", "Press the focused button.")],
    sr=[("Opening", "“Delete “Billing redesign”?, dialog. This deletes the project and its 42 files…”"),
        ("The action", "“Delete project, button.”"),
        ("The close button", "“Close, button.”"),
        ("Working", "“Deleting…”, once."),
        ("Error", "The alert is read as soon as it appears.")],
    responsive=[("Width", "440px, never wider than the viewport minus 32px."),
                ("Phones", "Under 480px it docks to the bottom edge; use Full width buttons."),
                ("Height", "The body scrolls between the header and footer when the dialog outgrows the screen."),
                ("Touch", "Size L gives 44px buttons and a 44px close button."),
                ("High contrast", "A CanvasText border replaces the shadow.")],
    dos=[(dict(tone="danger", d_title="Are you sure?", d_text="This action cannot be undone.", d_primary="OK"), "Don't ask “Are you sure?” with OK.",
          dict(tone="danger"), "Do name the object and the consequence."),
         (dict(close=True, cancel="Close"), "Don't label Cancel “Close” next to a ✕.",
          dict(close=True), "Do give each control one clear meaning."),
         (dict(tone="danger", d_primary="Delete", primary="Delete"), "Don't use a bare verb for a destructive action.",
          dict(tone="danger"), "Do say the verb and the object."),
         (dict(error=True, error_text="Error."), "Don't show a bare “Error”.",
          dict(error=True), "Do say what failed and what to do.")],
)
