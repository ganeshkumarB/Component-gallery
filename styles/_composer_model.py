"""Message composers, covered end to end: one anatomy, six looks, three sizes, inline or docked, an optional Emoji
button, a shortcut hint, a counter, attachments and a reply banner, every state and the edge cases of writing and
sending a message. Rendered by render() here and, in the browser, by src/assets/js/render-composer.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <form class="compose-{look}[ --size][ --dock]" data-ug="composer">
            <label __label[ __label--hidden] for>       always there; hidden when the header already names the place
            [<div __reply> <svg> <p __replytext id> <span __reply-to> <span __quote> </p> <button __cancel> </div>]
            [<ul __files> <li __file[ __file--up]> <svg> <span __file-name> [<span __bar role="progressbar"> <span __barfill>]
                                                  <span __file-size> <button __remove> </li> … </ul>]
            [<ul __list role="listbox"> <li __option role="option"> … </ul>]   @ suggestions, above the field
            <div __box>
              <textarea __field id rows="1" required>    grows with field-sizing: content, 1 to 10 lines, then scrolls
              <div __tools> <button __tool "Attach files"> [<button __tool "Add emoji">]
                            <button __send type="submit"> <svg __sendicon> | <span __spin> <span __sendtext> </button> </div>
            </div>
            [<div __foot> [<p __note --lock | --error id>] [<p __hint id>] [<p __count id>] </div>]
            <p __status role="status">                    visually hidden; composer.js speaks near the limit
          </form>
Send is dimmed by CSS while the field shows its placeholder, and the field is required, so a plain form never sends
an empty message. composer.js (optional) adds Enter to send, aria-disabled for blank or over-limit text, the live
counter and auto-grow where field-sizing isn't supported.
"""
import html as _h
import re as _re

SVG = ('<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"clip": '<path d="m21 11.5-8.6 8.6a5.5 5.5 0 0 1-7.8-7.8l8.6-8.6a3.7 3.7 0 0 1 5.2 5.2l-8.6 8.6a1.8 1.8 0 0 1-2.6-2.6l8-8"/>',
         "smile": '<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5s1.3 1.8 3.5 1.8 3.5-1.8 3.5-1.8"/><path d="M9 9.5h.01M15 9.5h.01"/>',
         "send": '<path d="m21 3-7 18-3.5-7.5L3 10z"/><path d="M21 3 10.5 13.5"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
         "reply": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5M12 16.5h.01"/>'}


def svg(cls, name, size=16):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# row: the buttons sit at the end of the field (Send is an icon, its word visually hidden); otherwise they get a row
# under the field and Send shows its word. min: the field's lines at rest. t: button size at M. box / hover / focus:
# the box at rest, under the pointer and while anything in it has focus. send / send_hover: the Send button.
# m: what the look always shows (Card's label is its title). extra: further rules, {c} = the look.
LOOKS = [
    dict(id="bar", name="Bar", family="Bar", row=True, min=1, t=32,
         box="border: 1px solid var(--muted, #666e7b); border-radius: 12px; background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         send="border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         send_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         note="One line with Attach and Send at its end, growing as you write: the composer at the foot of most team chats and support conversations."),
    dict(id="box", name="Box", family="Box", row=False, min=2, t=32,
         box="border: 1px solid var(--muted, #666e7b); border-radius: 14px; background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         send="border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         send_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         extra=[".{c}__tools { padding-block-start: calc(4px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }"],
         note="Two lines to start and a toolbar row under the field, Send with its word at the end. For longer replies, where people add files and emoji as often as text."),
    dict(id="pill", name="Floating pill", family="Floating", row=True, min=1, t=36, tool_r="999px",
         box="border: 1px solid var(--muted, #666e7b); border-radius: 22px; background: var(--bg, #ffffff); box-shadow: 0 10px 28px -12px rgba(17, 19, 24, .45);",
         hover="box-shadow: 0 14px 32px -12px rgba(17, 19, 24, .55);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8), 0 10px 28px -12px rgba(17, 19, 24, .45);",
         send="border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         send_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         extra=[".{c}__box { padding-inline-start: calc(8px * var(--_k)); }"],
         note="Rounded and lifted off the page, with round buttons: for a chat panel or assistant that floats over content. The edge stays --muted, so it holds 3:1 where the shadow can't."),
    dict(id="minimal", name="Minimal", family="Minimal", row=True, min=1, t=32,
         box="border: 1px solid transparent; border-radius: 10px; background: transparent;",
         hover="background: var(--bg-2, #f4f5f7);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         send="border-radius: 8px; background: transparent; color: var(--accent, #2f62e8);",
         send_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 12%, transparent);",
         note="No edge until it has focus, then a full ring. Only where the place makes it plain it's a field, such as under a divider at the end of a thread; the placeholder and buttons carry it at rest."),
    dict(id="card", name="Card", family="Card", row=False, min=3, t=32, m=dict(show_label=True),
         box="border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         send="border-radius: 6px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         send_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         extra=[".{c} { padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
                ".{c}__label { margin-block-end: calc(12px * var(--_k)); font-size: 15px; line-height: 22px; letter-spacing: -.01em; }"],
         note="A titled card with a three-line field and the actions under it: an email-like reply under a ticket or a request. The label is the visible title, so it's never hidden."),
    dict(id="brutalist", name="Brutalist", family="Playful", row=False, min=2, t=36, tool_r="0",
         box="border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--bg, #ffffff); box-shadow: 4px 4px 0 var(--fg, #111318);",
         hover="box-shadow: 6px 6px 0 var(--fg, #111318);",
         focus="outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px;",
         send="border: 2px solid #111318; border-radius: 0; background: #ffd23f; color: #111318;",
         send_hover="background: #ffe07a;",
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
                ".{c}__file, .{c}__list, .{c}__reply { border-radius: 0; }",
                '.{c}:has(.{c}__field:placeholder-shown) .{c}__send, .{c}__send[aria-disabled="true"], .{c}__send:disabled { border-color: var(--muted, #666e7b); }'],
         note="Monospace, a hard edge and shadow, and a yellow Send with dark ink in both themes. Loud on purpose: internal tools with a personality, one per screen."),
]
FAMILIES = ["Bar", "Box", "Floating", "Minimal", "Card", "Playful"]


def look_css(L):
    c = f"compose-{L['id']}"
    B = f".{c}__box"
    row = L["row"]
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    t = L["t"]
    sendtext = f", .{c}__sendtext" if row else ""
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_t: {t}px; position: relative; box-sizing: border-box; width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__label {{ display: block; margin: 0 0 6px; font-size: 13px; font-weight: 600; line-height: 18px; }}",
        f".{c}__label--hidden, .{c}__status{sendtext} {{ {_HIDE} }}",
        # what you're replying to
        f".{c}__reply {{ display: flex; align-items: flex-start; gap: 8px; margin-block-end: calc(6px * var(--_k)); padding-block: calc(8px * var(--_k)); padding-inline: 12px calc(4px * var(--_k)); border-inline-start: 3px solid var(--accent, #2f62e8); border-radius: 8px; background: var(--bg-2, #f4f5f7); font-size: 13px; }}",
        f".{c}__reply > svg {{ flex: none; margin-block-start: 2px; color: var(--muted, #666e7b); }} .{c}__replytext {{ flex: 1 1 auto; min-width: 0; margin: 0; }} .{c}__reply-to {{ display: block; font-weight: 600; }}",
        f".{c}__quote {{ display: block; overflow: hidden; color: var(--muted, #666e7b); text-overflow: ellipsis; white-space: nowrap; }}",
        # files, and a file still uploading
        f".{c}__files {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 calc(6px * var(--_k)); padding: 0; list-style: none; }}",
        f".{c}__file {{ display: flex; align-items: center; gap: 6px; box-sizing: border-box; max-width: 100%; min-height: max(28px, calc(32px * var(--_k))); padding-inline: 8px 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #ffffff); font-size: 12px; line-height: 16px; }}",
        f".{c}__file > svg {{ flex: none; color: var(--muted, #666e7b); }} .{c}__file-name {{ min-width: 0; overflow: hidden; font-weight: 500; text-overflow: ellipsis; white-space: nowrap; }} .{c}__file-size {{ flex: none; color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}",
        f".{c}__bar {{ flex: none; width: 48px; height: 4px; overflow: hidden; border-radius: 2px; background: var(--line, #e5e7eb); }} .{c}__barfill {{ display: block; width: var(--_p, 0%); height: 100%; background: var(--accent, #2f62e8); }}",
        # @ suggestions
        f".{c}__list {{ margin: 0 0 6px; padding: 4px; list-style: none; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); box-shadow: 0 8px 24px -10px rgba(0, 0, 0, .3); }}",
        f".{c}__list[hidden], .{c}__note[hidden] {{ display: none; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 12px; border-radius: 8px; cursor: pointer; }} .{c}__option mark {{ background: transparent; color: inherit; font-weight: 700; }} .{c}__meta {{ margin-inline-start: auto; color: var(--muted, #666e7b); font-size: 12px; }}",
        f".{c}__option:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f'.{c}__option[aria-selected="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }} .{c}__option[aria-selected="true"] .{c}__meta {{ color: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg, #ffffff)); }}',
        # the box: the field grows from {min} line(s) to 10, then scrolls
        f"{B} {{ display: flex; {'align-items: flex-end;' if row else 'flex-wrap: wrap; align-items: center;'} gap: calc(4px * var(--_k)); box-sizing: border-box; padding: calc(4px * var(--_k)); {L['box']} transition: border-color .15s, box-shadow .15s, background-color .15s; }}",
        f".{c}__field {{ flex: {'1 1 0%' if row else '1 1 100%'}; box-sizing: border-box; min-width: 0; min-height: calc({L['min']} * 20px + 12px * var(--_k)); max-height: calc(10 * 20px + 12px * var(--_k)); margin: 0; padding: calc(6px * var(--_k)) calc(8px * var(--_k)); border: 0; border-radius: 0; background: transparent; color: inherit; font: inherit; line-height: 20px; resize: none; overflow-y: auto; field-sizing: content; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__tools {{ display: flex; flex: {'none' if row else '1 1 100%'}; align-items: center; gap: 2px; }}",
        f".{c}__tool, .{c}__cancel, .{c}__remove {{ display: grid; flex: none; place-items: center; width: var(--_t); height: var(--_t); margin: 0; padding: 0; border: 0; border-radius: {L.get('tool_r', '6px')}; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__cancel {{ width: 28px; height: 28px; }} .{c}__remove {{ width: 24px; height: 24px; border-radius: 4px; }}",
        f".{c}__tool:hover:not(:disabled), .{c}__cancel:hover:not(:disabled), .{c}__remove:hover:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}",
        f".{c}__tool:active:not(:disabled), .{c}__cancel:active:not(:disabled), .{c}__remove:active:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 14%, transparent); }}",
        f".{c}__send {{ display: inline-flex; flex: none; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-width: var(--_t); height: var(--_t); margin: 0;{'' if row else ' margin-inline-start: auto;'} padding: 0 {'0' if row else 'calc(12px * var(--_k))'}; border: 0; font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; {L['send']} transition: background-color .15s, color .15s, scale .1s; }}",
        f".{c}__send:hover {{ {L['send_hover']} }}",
        f".{c}__send:active {{ scale: .96; }}",
        f".{c}__tool:focus-visible, .{c}__send:focus-visible, .{c}__cancel:focus-visible, .{c}__remove:focus-visible {{ {ring} }}",
        f"{B}:hover:not(:has(.{c}__field:disabled)) {{ {L['hover']} }}",
        f"{B}:focus-within {{ {L['focus']} }}",
        # Send is off while the field is blank (CSS alone), and while sending, over the limit or uploading (aria-disabled)
        f'.{c}:has(.{c}__field:placeholder-shown) .{c}__send, .{c}__send[aria-disabled="true"], .{c}__send:disabled {{ background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); box-shadow: none; cursor: not-allowed; scale: none; }}',
        f'.{c}__send--busy[aria-disabled="true"] {{ cursor: progress; }} .{c}__field[readonly] {{ color: var(--muted, #666e7b); }}',
        f"{B}:has(.{c}__field:disabled) {{ border-style: dashed; background: var(--bg-2, #f4f5f7); }} .{c}__field:disabled {{ color: var(--muted, #666e7b); cursor: not-allowed; }}",
        f".{c}__tool:disabled, .{c}__cancel:disabled, .{c}__remove:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f'{B}:has(.{c}__field[aria-invalid="true"]) {{ border-color: var(--danger, #b42318); }}',
        # hint, counter, the reason it's locked or the over-limit message
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: 2px 12px; margin-block-start: calc(6px * var(--_k)); padding-inline: 2px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__hint, .{c}__note {{ flex: 1 1 14em; margin: 0; }} .{c}__note {{ display: flex; align-items: flex-start; gap: 6px; }} .{c}__note > svg {{ flex: none; margin-block-start: 1px; }} .{c}__note--error {{ color: var(--danger, #b42318); font-weight: 600; }} .{c}__note--lock {{ color: var(--fg, #111318); }}",
        f".{c}__count {{ flex: none; margin: 0; margin-inline-start: auto; font-variant-numeric: tabular-nums; }} .{c}__count--over {{ color: var(--danger, #b42318); font-weight: 600; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        f".{c}:dir(rtl) .{c}__sendicon, .{c}:dir(rtl) .{c}__reply > svg {{ scale: -1 1; }}",
        # docked at the bottom of a phone screen, clear of the home indicator; sizes
        f".{c}--fill, .{c}--dock {{ width: 100%; }}",
        f".{c}--dock {{ position: sticky; inset-block-end: 0; z-index: 2; padding: calc(8px * var(--_k)) calc(12px * var(--_k)); padding-block-end: max(calc(8px * var(--_k)), env(safe-area-inset-bottom)); border-block-start: 1px solid var(--line, #e5e7eb); background: var(--bg, #ffffff); }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_t: {t - 4}px; font-size: 13px; }} .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_t: 44px; font-size: 16px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ {B}, .{c}__tool, .{c}__send {{ transition: none; }} .{c}__send:active {{ scale: none; }} .{c}__spin {{ animation-duration: 2s; }} }}",
        f'@media (forced-colors: active) {{ {B}, .{c}__file, .{c}__list, .{c}__reply {{ border: 1px solid CanvasText; }} {B}:focus-within {{ outline: 2px solid Highlight; outline-offset: 1px; }} .{c}__send {{ border: 1px solid ButtonText; }} .{c}__barfill {{ background: Highlight; }} .{c}__option[aria-selected="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__option[aria-selected="true"] .{c}__meta {{ color: HighlightText; }} .{c}:has(.{c}__field:placeholder-shown) .{c}__send, .{c}__send[aria-disabled="true"], .{c}__send:disabled {{ border-color: GrayText; color: GrayText; }} }}',
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
OVER_EN = ("Quick update on the Northwind dispute before the 3:30 pm call. Acme Logistics confirmed the signed delivery "
           "note for dock 3 shows 40 pallets, not 48, so the 8 missing pallets never left the warehouse. Marcus has drafted "
           "credit note CN-0412 for the difference, and Dana asked that the corrected invoice list the original quantity, "
           "the missing pallets and the credit as three separate lines, so their accounts payable team can match it to PO "
           "NWT-55120 without calling us. I'll send both once finance approves the credit today.")
BASE = dict(
    label="Message #billing", placeholder="Write a message…", value="",
    draft="Credit note CN-0412 is approved. I'll send it to Dana with the corrected invoice today.",
    over_draft=OVER_EN, mention_draft="Thanks @Da",
    attach_label="Attach files", emoji_label="Add emoji", send_label="Send", sending_label="Sending",
    hint_text="Enter to send · Shift + Enter for a new line",
    max=500, count_text="{n} / {max}", left_text="{n} characters left", over_text="Shorten by {n} characters",
    reason_text="Only admins can post here",
    files_label="Attachments", remove_label="Remove {name}", upload_label="Uploading {name}",
    attachments=[dict(name="DN-88213.pdf", size="240 KB"), dict(name="pallet-count.xlsx", size="18 KB")],
    upload_file=dict(name="dock-3-photo.jpg", pct=64),
    reply_label="Replying to {name}", reply_name="Dana Okafor", cancel_label="Cancel reply",
    quote="Could you send a corrected invoice? Our PO reference is NWT-55120.",
    list_label="People",
    people=[dict(name="Dana Okafor", meta="Accounts payable"), dict(name="Daniel Brooks", meta="Warehouse"),
            dict(name="Dario Conti", meta="Logistics")],
)


def esc(s):
    return _h.escape(str(s))


def _mark(name, q):
    if q and name.lower().startswith(q.lower()):
        return f"<mark>{esc(name[:len(q)])}</mark>{esc(name[len(q):])}"
    return esc(name)


def render(look, m, uid="compose"):
    """HTML for one look in one state. m is BASE updated with the look's own, the size, state, content and parts."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"compose-{look['id']}"
    text = m["value"]
    if m.get("over"):
        text = m["over_draft"]
    elif m.get("mention"):
        text = m["mention_draft"]
    elif m.get("filled"):
        text = m["draft"]
    n, mx = len(text), m["max"]
    counter = bool(m.get("counter") or m.get("over"))
    over = counter and n > mx
    busy = bool(m.get("sending"))
    off = m.get("disabled")
    dis = " disabled" if off else ""
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("fill"):
        mods += f" {c}--fill"
    if m.get("dock"):
        mods += f" {c}--dock"
    attrs = [f'class="{c}{mods}"', 'data-ug="composer"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    hidden = "" if m.get("show_label") else f" {c}__label--hidden"
    out = [f'<form {" ".join(attrs)}>', f'  <label class="{c}__label{hidden}" for="{uid}-msg">{esc(m["label"])}</label>']
    desc = []
    if m.get("reply"):
        who = m["reply_label"].replace("{name}", m["reply_name"])
        out += [f'  <div class="{c}__reply">',
                f'    {svg("", "reply", 16)}',
                f'    <p class="{c}__replytext" id="{uid}-reply"><span class="{c}__reply-to">{esc(who)}</span><span class="{c}__quote">{esc(m["quote"])}</span></p>',
                f'    <button class="{c}__cancel" type="button" aria-label="{esc(m["cancel_label"])}"{dis}>{svg("", "x", 16)}</button>',
                "  </div>"]
        desc.append(f"{uid}-reply")
    if m.get("files") or m.get("uploading"):
        out.append(f'  <ul class="{c}__files" aria-label="{esc(m["files_label"])}">')
        if m.get("files"):
            for f in m["attachments"]:
                out.append(f'    <li class="{c}__file">{svg("", "file", 14)}<span class="{c}__file-name">{esc(f["name"])}</span><span class="{c}__file-size">{esc(f["size"])}</span>'
                           f'<button class="{c}__remove" type="button" aria-label="{esc(m["remove_label"].replace("{name}", f["name"]))}"{dis}>{svg("", "x", 14)}</button></li>')
        if m.get("uploading"):
            u = m["upload_file"]
            out.append(f'    <li class="{c}__file {c}__file--up">{svg("", "file", 14)}<span class="{c}__file-name">{esc(u["name"])}</span>'
                       f'<span class="{c}__bar" role="progressbar" aria-label="{esc(m["upload_label"].replace("{name}", u["name"]))}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{u["pct"]}">'
                       f'<span class="{c}__barfill" style="--_p: {u["pct"]}%"></span></span><span class="{c}__file-size" aria-hidden="true">{u["pct"]}%</span>'
                       f'<button class="{c}__remove" type="button" aria-label="{esc(m["remove_label"].replace("{name}", u["name"]))}"{dis}>{svg("", "x", 14)}</button></li>')
        out.append("  </ul>")
    if m.get("mention"):
        q = text[text.rfind("@") + 1:] if "@" in text else ""
        out.append(f'  <ul class="{c}__list" id="{uid}-list" role="listbox" aria-label="{esc(m["list_label"])}">')
        for i, p in enumerate(m["people"]):
            sel = "true" if i == 0 else "false"
            out.append(f'    <li class="{c}__option" id="{uid}-opt-{i}" role="option" aria-selected="{sel}"><span>{_mark(p["name"], q)}</span><span class="{c}__meta">{esc(p["meta"])}</span></li>')
        out.append("  </ul>")
    foot = []
    if off and m["reason_text"]:
        foot.append(f'<p class="{c}__note {c}__note--lock" id="{uid}-note">{svg("", "lock", 14)}<span>{esc(m["reason_text"])}</span></p>')
        desc.append(f"{uid}-note")
    if counter:
        msg = m["over_text"].replace("{n}", str(n - mx)) if over else ""
        foot.append(f'<p class="{c}__note {c}__note--error" id="{uid}-err"{"" if over else " hidden"}>{svg("", "alert", 14)}<span>{esc(msg)}</span></p>')
        desc.append(f"{uid}-err")
    if m.get("hint") and not off:
        foot.append(f'<p class="{c}__hint" id="{uid}-hint">{esc(m["hint_text"])}</p>')
        desc.append(f"{uid}-hint")
    if counter:
        cnt = m["count_text"].replace("{n}", str(n)).replace("{max}", str(mx))
        foot.append(f'<p class="{c}__count{f" {c}__count--over" if over else ""}" id="{uid}-count" data-count="{esc(m["count_text"])}" '
                    f'data-left="{esc(m["left_text"])}" data-over="{esc(m["over_text"])}">{esc(cnt)}</p>')
        desc.append(f"{uid}-count")
    out.append(f'  <div class="{c}__box">')
    a = [f'class="{c}__field"', f'id="{uid}-msg"', 'name="message"', 'rows="1"', f'placeholder="{esc(m["placeholder"])}"', "required"]
    if counter:
        a.append(f'data-max="{mx}"')
    if m.get("mention"):
        a += ['aria-autocomplete="list"', f'aria-controls="{uid}-list"', f'aria-activedescendant="{uid}-opt-0"']
    if desc:
        a.append(f'aria-describedby="{" ".join(desc)}"')
    if over:
        a.append('aria-invalid="true"')
    if busy:
        a.append("readonly")
    if off:
        a.append("disabled")
    out.append(f'    <textarea {" ".join(a)}>{esc(text)}</textarea>')
    out.append(f'    <div class="{c}__tools">')
    out.append(f'      <button class="{c}__tool" type="button" aria-label="{esc(m["attach_label"])}"{dis}>{svg("", "clip", 18)}</button>')
    if m.get("emoji"):
        out.append(f'      <button class="{c}__tool" type="button" aria-label="{esc(m["emoji_label"])}"{dis}>{svg("", "smile", 18)}</button>')
    sa = [f'class="{c}__send{f" {c}__send--busy" if busy else ""}"', 'type="submit"']
    if off:
        sa.append("disabled")
    elif busy or over or m.get("uploading") or (text and not text.strip()):
        sa.append('aria-disabled="true"')
    if busy:
        inner = f'<span class="{c}__spin" aria-hidden="true"></span><span class="{c}__sendtext">{esc(m["sending_label"])}</span>'
    else:
        inner = f'{svg(c + "__sendicon", "send", 16)}<span class="{c}__sendtext">{esc(m["send_label"])}</span>'
    out.append(f'      <button {" ".join(sa)}>{inner}</button>')
    out += ["    </div>", "  </div>"]
    if foot:
        out += [f'  <div class="{c}__foot">'] + [f"    {x}" for x in foot] + ["  </div>"]
    out.append(f'  <p class="{c}__status" role="status"></p>')
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The field has a label with text, Attach an aria-label, Send its word, and a listbox its own name."""
    ok = bool(_re.search(r'__label[^"]*" for="[^"]+">[^<]+</label>', html))
    ok = ok and bool(_re.search(r'__tool" type="button" aria-label="[^"]+"', html)) and bool(_re.search(r'__sendtext">[^<]+</span>', html))
    return ok and ('role="listbox"' not in html or 'role="listbox" aria-label="' in html)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-within", "focus-visible", ":disabled", ":placeholder-shown", 'aria-disabled="true"',
                'aria-invalid="true"', "[readonly]", "field-sizing", "max-height", "__count--over", "__note--lock", "__spin",
                "aria-selected", "--fill", "--dock", "safe-area-inset-bottom", "--s ", "--l ", ":dir(rtl)", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="filled", name="Filled", m=dict(filled=True)),
    dict(id="sending", name="Sending", m=dict(filled=True, sending=True)),
    dict(id="disabled", name="No permission", m=dict(disabled=True)),
    dict(id="error", name="Over the limit", m=dict(over=True)),
]
PARITY_STATES = ("default", "filled", "error")

OVER_DE = ("Kurzes Update zum Northwind-Fall vor dem Termin um 15 Uhr. Acme Logistics hat bestätigt, dass der unterschriebene "
           "Lieferschein für Rampe 3 40 Paletten ausweist, nicht 48; die 8 fehlenden Paletten haben das Lager nie verlassen. "
           "Marcus hat die Gutschrift CN-0412 über die Differenz vorbereitet, und Dana möchte, dass die korrigierte Rechnung "
           "die ursprüngliche Menge, die fehlenden Paletten und die Gutschrift in drei getrennten Positionen ausweist, damit "
           "ihre Kreditorenbuchhaltung sie der Bestellung NWT-55120 zuordnen kann.")
OVER_AR = ("تحديث سريع بشأن خلاف Northwind قبل اجتماع الساعة الثالثة. أكدت Acme Logistics أن إشعار التسليم الموقّع للرصيف 3 "
           "يذكر 40 منصّة وليس 48، أي أن المنصّات الثماني الناقصة لم تغادر المستودع أصلًا. أعدّ ماركوس الإشعار الدائن CN-0412 "
           "بالفرق، وطلبت دانا أن تُظهر الفاتورة المصحّحة الكمية الأصلية والمنصّات الناقصة والإشعار الدائن في ثلاثة أسطر منفصلة، "
           "حتى يتمكن فريق الحسابات الدائنة لديهم من مطابقتها مع أمر الشراء NWT-55120 دون الاتصال بنا. سأرسل المستندين بعد "
           "موافقة قسم المالية على الإشعار الدائن اليوم. وشكرًا للجميع.")
CONTENT = [
    dict(id="long", name="Long names and words", m=dict(
        label="Message #northwind-rotterdam-cold-store-pallet-dispute", placeholder="Write to #northwind-rotterdam-cold-store-pallet-dispute…",
        draft="Signed copy: files.fieldops.example/acme-logistics/delivery-notes/2026/12/DN-88213_signed_northwind-traders_dock-3-revised-final-v3.pdf",
        attachments=[dict(name="DN-88213_signed_northwind-traders_dock-3-and-dock-7_revised-final-v3.pdf", size="1.2 MB"), dict(name="pallet-count.xlsx", size="18 KB")],
        reply_name="Dana Okafor-Whitfield", quote="Could you send a corrected invoice to accounts-payable.northwind-traders.rotterdam-cold-store@example.com?")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", label="Nachricht an #billing", placeholder="Nachricht schreiben…",
        draft="Gutschrift CN-0412 ist freigegeben. Ich sende sie heute mit der korrigierten Rechnung an Dana.",
        over_draft=OVER_DE, mention_draft="Danke @Da",
        attach_label="Dateien anhängen", emoji_label="Emoji einfügen", send_label="Senden", sending_label="Wird gesendet",
        hint_text="Eingabe zum Senden · Umschalt + Eingabe für eine neue Zeile",
        left_text="Noch {n} Zeichen", over_text="Um {n} Zeichen kürzen", reason_text="Nur Admins können hier schreiben",
        files_label="Anhänge", remove_label="{name} entfernen", upload_label="{name} wird hochgeladen",
        reply_label="Antwort an {name}", cancel_label="Antwort abbrechen",
        quote="Könnten Sie uns eine korrigierte Rechnung schicken? Unsere Bestellnummer ist NWT-55120.", list_label="Personen",
        people=[dict(name="Dana Okafor", meta="Kreditorenbuchhaltung"), dict(name="Daniel Brooks", meta="Lager"), dict(name="Dario Conti", meta="Logistik")])),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", label="رسالة إلى #billing", placeholder="اكتب رسالة…",
        draft="تمت الموافقة على الإشعار الدائن CN-0412. سأرسله إلى دانا مع الفاتورة المصحّحة اليوم.",
        over_draft=OVER_AR, mention_draft="شكرًا @دا",
        attach_label="إرفاق ملفات", emoji_label="إضافة رمز تعبيري", send_label="إرسال", sending_label="جارٍ الإرسال",
        hint_text="Enter للإرسال · Shift + Enter لسطر جديد",
        left_text="بقي {n} حرفًا", over_text="اختصر {n} حرفًا", reason_text="يمكن للمشرفين فقط النشر هنا",
        files_label="المرفقات", remove_label="إزالة {name}", upload_label="جارٍ رفع {name}",
        reply_label="ردًا على {name}", reply_name="دانا أوكافور", cancel_label="إلغاء الرد",
        quote="هل يمكنكم إرسال فاتورة مصحّحة؟ رقم أمر الشراء لدينا NWT-55120.", list_label="الأشخاص",
        people=[dict(name="دانا أوكافور", meta="الحسابات الدائنة"), dict(name="داني بروكس", meta="المستودع"), dict(name="داريو كونتي", meta="الخدمات اللوجستية")])),
]

CONTROLS = [
    dict(id="width", name="Width", default="fit", options=[
        dict(id="fit", name="Fit", m={}),
        dict(id="fill", name="Fill", m=dict(fill=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="place", name="Placement", default="inline", options=[
        dict(id="inline", name="Inline", m={}),
        dict(id="dock", name="Docked", m=dict(dock=True))]),
]

PARTS = [
    dict(id="label", name="Visible label", m=dict(show_label=True)),
    dict(id="emoji", name="Emoji button", m=dict(emoji=True)),
    dict(id="hint", name="Shortcut hint", js=True, m=dict(hint=True)),
    dict(id="counter", name="Counter", js=True, m=dict(counter=True)),
    dict(id="files", name="Attachments", m=dict(files=True)),
    dict(id="reply", name="Reply banner", m=dict(reply=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "always in the markup")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__box", "__field", "")   # hover and focus land on the box, never on a button inside it
JS = dict(file="composer.js", parts=["hint", "counter"], note="Enter to send, the live counter and auto-grow in older browsers use",
          facts="sends on Enter (Shift+Enter adds a line), keeps Send off for blank or over-limit text, keeps the counter live and grows the field where CSS can't")
ANATOMY_DEMO = dict(show_label=True, emoji=True, hint=True, counter=True, files=True, reply=True, filled=True)
ANATOMY_BOX = "__box"
ANATOMY_SIDES = {"__label": "top", "__reply": "top", "__files": "top", "__field": "top", "__tool": "bottom", "__send": "bottom",
                 "__hint": "bottom", "__count": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-composer.js composes the same way; tools/check.py compares the two."""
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
    """What render-composer.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], m=L.get("m", {})) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_NEAR = OVER_EN[:OVER_EN.rfind(" ", 0, 489)]
_LINES = "\n".join(f"{i}. {x}" for i, x in enumerate(
    ["Dock 3: 40 pallets signed for", "Dock 7: 0", "Invoice INV-2041 line 3 says 48", "Credit note CN-0412 drafted",
     "Dana wants three separate lines", "Original quantity", "Missing pallets", "Credit", "PO NWT-55120 on every line",
     "Finance approves this afternoon", "Send to Dana", "Copy Marcus", "Close the dispute", "Archive the thread"], 1))
EDGES = [
    dict(id="translation", title="30% longer when translated", why="German hints and buttons run 30–40% longer, so a hint sized to English runs into the counter.",
         rule="Let the hint wrap onto its own line and keep the counter at the end; in the stacked looks Send grows with its word.",
         ms=[dict(CONTENT[1]["m"], filled=True, hint=True, counter=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the buttons belong at the other end, and an arrow that still points right sends people the wrong way.",
         rule="Lay it out with flex and logical properties so dir=\"rtl\" mirrors it. The send and reply icons flip with :dir(rtl); the paperclip doesn't.",
         ms=[dict(CONTENT[2]["m"], filled=True, reply=True, hint=True)]),
    dict(id="auto-grow", title="Grows as you write", why="A one-line field that scrolls hides what you wrote, and a tall fixed one takes half a phone screen from the conversation.",
         rule="Start at one line and grow with the text: field-sizing: content where it's supported, composer.js sets the height elsewhere. The buttons stay at the bottom edge.",
         ms=[dict(value="Morning team,\nthe Rotterdam delivery is in.\nPallet count to follow.")]),
    dict(id="max-lines", title="Ten lines, then it scrolls", why="A field that keeps growing pushes the messages it answers off the screen.",
         rule="Cap the growth with max-height at 10 lines; past that the field scrolls inside itself and the conversation stays in view.",
         ms=[dict(value=_LINES)]),
    dict(id="enter-send", title="Enter sends, Shift + Enter adds a line", why="In chat people expect Enter to send, but a long reply needs new lines, and people who don't know the shortcut send half a message.",
         rule="composer.js sends on Enter and leaves Shift + Enter as a new line, said in the hint. Without the script, and on touch screens, Enter adds a line and Send sends.",
         ms=[dict(filled=True, hint=True)]),
    dict(id="ime", title="Typing through an input method", why="Japanese, Chinese and Korean are typed through an input method, where Enter confirms the characters. A composer that sends on that Enter sends half a word.",
         rule="Ignore Enter while e.isComposing is true (keyCode 229 in older Safari). Only an Enter after the composition ends sends.",
         ms=[dict(value="明日の便で8パレットを再送します", hint=True)]),
    dict(id="empty-send", title="Nothing to send", why="A Send that works on an empty or space-only field posts blank messages, and people can't tell why nothing useful happened.",
         rule="Keep Send off while the text is blank: :placeholder-shown dims it in CSS and required stops an empty submit; composer.js sets aria-disabled for spaces-only text too.",
         ms=[{}, dict(value="   ")]),
    dict(id="counter", title="A limit people can see", why="A limit nobody sees until the server refuses loses the message, and a counter that talks on every key is noise.",
         rule="Show the count (87 / 500) beside the hint. The role=\"status\" line speaks only in the last 20 characters; past the limit say by how much, mark the field aria-invalid and keep the text.",
         ms=[dict(filled=True, counter=True), dict(value=_NEAR, counter=True)]),
    dict(id="attachments", title="Attachments", why="Files added before the text get lost when there's no sign of them, and a file you can't remove by keyboard is stuck.",
         rule="Show each file as a chip above the field with its size and a Remove button named with the file. Attach opens the native file picker.",
         ms=[dict(files=True, filled=True)]),
    dict(id="upload-progress", title="While a file uploads", why="Sending before an upload finishes posts the message without its file, or fails on the server.",
         rule="Show the upload as a chip with a role=\"progressbar\" named with the file and its percentage. Send waits (aria-disabled) until every upload is done.",
         ms=[dict(uploading=True, filled=True)]),
    dict(id="mention", title="@ mentions", why="Typing a colleague's full name is slow, and a list the keyboard can't reach, or that takes focus away, locks people out.",
         rule="On @, show matching people in a named listbox above the field. Focus stays in the field: ↑ ↓ move aria-activedescendant, Enter picks, Esc closes; Enter doesn't send while it's open.",
         ms=[dict(mention=True)]),
    dict(id="reply", title="Replying to a message", why="In a busy channel a reply without context answers the wrong message, and people need a way out if they picked the wrong one.",
         rule="Show who and what you're replying to above the field, the quote cut to one line, with a Cancel reply button. The field's aria-describedby reads it.",
         ms=[dict(reply=True, filled=True)]),
    dict(id="safe-area", title="Docked on a phone", why="At the bottom of a phone the composer sits under the home indicator, and the on-screen keyboard covers it.",
         rule="Dock it with position: sticky and padding-bottom: max(8px, env(safe-area-inset-bottom)) (with viewport-fit=cover). interactive-widget=resizes-content in the viewport meta keeps it above the keyboard.",
         ms=[dict(dock=True, size="l")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a lifted or borderless composer and a dimmed Send lose their shape.",
         rule="Under forced-colors: active draw the box in CanvasText, focus and the upload's progress in Highlight, and a Send that's off in GrayText.",
         ms=[dict(files=True, uploading=True, hint=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="A spinning loader and buttons that press in can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the spinner turns slowly and the buttons don't scale; the word Sending still says it's working.",
         ms=[dict(filled=True, sending=True)]),
]

SPEC = dict(
    use=["Writing a message that's sent as a whole: team chat, support conversations, a reply under a ticket.",
         "The foot of a conversation, docked so it stays in reach while the messages scroll.",
         "A quick reply that may carry files, mentions or a quote of what it answers."],
    avoid=[("Long, structured writing with headings and tables", "a rich-text editor"),
           ("One value in a form, such as a note or a description", "a text input or textarea"),
           ("Discussion on a record with internal and customer-visible notes", "comment threads"),
           ("A question with a few fixed answers", "buttons or a select")],
    anatomy=[("Form", "", "Required", "A <form>: Send is its submit button, so it sends without a script."),
             ("Label", "__label", "Required", "Names the field, usually the channel or person. Hidden visually when the header says it; the placeholder is never the only name."),
             ("Reply banner", "__reply", "Optional", "Who and what you're replying to, with Cancel reply. The field's aria-describedby reads it."),
             ("Attachments", "__files", "Optional", "File chips, each with a named Remove; an upload shows a progress bar."),
             ("Box", "__box", "Required", "Draws the edge and shows focus for the whole composer with :focus-within."),
             ("Field", "__field", "Required", "A required <textarea>: one line to start, grows with field-sizing: content to 10 lines, then scrolls."),
             ("Attach and Emoji", "__tool", "Required", "Icon buttons named Attach files and Add emoji. Emoji is optional."),
             ("Send", "__send", "Required", "The submit button: an icon and the word Send, shown or visually hidden. Off while blank, sending, over the limit or uploading."),
             ("Hint", "__hint", "Optional", "Enter to send · Shift + Enter for a new line."),
             ("Counter", "__count", "Optional", "Characters used of the limit; with a message, not colour alone, when over."),
             ("Status", "__status", "Required", "A visually hidden role=\"status\" line that speaks near the limit.")],
    keys=[("Tab", "Reaches Cancel reply and each file's Remove, then the field, Attach files, Add emoji and Send."),
          ("Enter", "Sends the message (composer.js). Without the script, and on touch screens, it adds a line and Send sends."),
          ("Shift + Enter", "Adds a new line."),
          ("↑ ↓", "With @ suggestions open: your mention script moves the highlight while focus stays in the field; Enter picks."),
          ("Space", "On Attach files, Add emoji, Send, Remove or Cancel reply: presses it.")],
    sr=[("Field", "“Message #billing, edit text, multi-line, required. Enter to send · Shift + Enter for a new line.”"),
        ("Send, blank", "“Send, button, dimmed” with composer.js. Without it, pressing Send says the field is required."),
        ("Near the limit", "“12 characters left.” From the status line, without moving focus."),
        ("Over the limit", "“Invalid entry. Shorten by 24 characters.” The counter is read too."),
        ("Upload", "“Uploading dock-3-photo.jpg, 64 percent, progress bar.”"),
        ("Sending", "“Sending, button, dimmed.” The field is read-only until it's sent, then empty with focus kept in it.")],
    responsive=[("Width", "320px and never wider than its container; Fill (width: 100%) for the foot of a conversation column. Docked fills too."),
                ("Touch", "Size L gives 44px buttons and 16px text, so phones don't zoom into the field."),
                ("Phones", "Dock it at the bottom: position: sticky with padding-bottom: max(8px, env(safe-area-inset-bottom))."),
                ("On-screen keyboard", "Add interactive-widget=resizes-content to the viewport meta so the page shrinks and the docked composer stays above the keyboard."),
                ("Enter on phones", "composer.js leaves Enter as a new line on touch-only screens; Send sends."),
                ("Zoom 200%", "The field grows with the text up to 10 lines, then scrolls; the buttons keep their size."),
                ("High contrast", "The box draws in CanvasText, focus in Highlight and a Send that's off in GrayText.")],
    dos=[(dict(disabled=True, reason_text=""), "Don't grey out the composer without saying why.",
          dict(disabled=True), "Do say why, and who can post."),
         (dict(over=True, over_text="Message too long"), "Don't only say it's too long…",
          dict(over=True), "…do say by how much, and keep the text."),
         (dict(filled=True), "Don't reply in a busy channel without showing what you're answering.",
          dict(filled=True, reply=True), "Do quote it above the field, with a way to cancel."),
         ],
)
