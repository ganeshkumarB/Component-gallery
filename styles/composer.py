"""Message composers, covered end to end. The anatomy, the six looks, sizes, placement, every state and the edge cases
live in styles/_composer_model.py; tools/build.py renders them into the complete component page. STYLES keeps the
default of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built
and copied as they are. composer.js (optional) adds Enter to send, the live counter and auto-grow in older browsers."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_composer_model", _P(__file__).with_name("_composer_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="composer",
    name="Message composer",
    short="Composer",
    prefix="compose",
    blurb="The field where people write a message, with send, attachments and shortcuts.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_DEMO = {"bar": {}, "box": dict(emoji=True, hint=True), "pill": dict(emoji=True), "minimal": {},
         "card": dict(emoji=True, files=True), "brutalist": dict(hint=True, counter=True)}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "composer", "chat", "message"],
         html=MODEL.render(L, _DEMO.get(L["id"], {}), f"compose-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_S = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
_P_ = {"clip": MODEL.ICONS["clip"], "send": MODEL.ICONS["send"], "x": MODEL.ICONS["x"], "file": MODEL.ICONS["file"], "reply": MODEL.ICONS["reply"],
       "bold": '<path d="M7 5h6a3.5 3.5 0 0 1 0 7H7zM7 12h7a3.5 3.5 0 0 1 0 7H7z"/>',
       "italic": '<path d="M19 4h-9M14 20H5M15 4 9 20"/>',
       "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
       "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>'}
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def _i(name, size=18, cls=""):
    return _S.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", _P_[name])


def _base(c, tools_row=False):
    """The shared box, field, icon buttons and Send of the patterns (the Box look, written out)."""
    return f'''.{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; width: 480px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__box {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(4px * var(--_k)); box-sizing: border-box; padding: calc(4px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: 12px; background: var(--bg, #ffffff); transition: border-color .15s, box-shadow .15s; }}
.{c}__box:hover {{ border-color: var(--fg, #111318); }}
.{c}__box:focus-within {{ border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8); }}
.{c}__field {{ flex: 1 1 100%; box-sizing: border-box; min-width: 0; min-height: calc(2 * 20px + 12px * var(--_k)); max-height: calc(10 * 20px + 12px * var(--_k)); margin: 0; padding: calc(6px * var(--_k)) calc(8px * var(--_k)); border: 0; background: transparent; color: inherit; font: inherit; line-height: 20px; resize: none; overflow-y: auto; field-sizing: content; }}
.{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{c}__field:focus-visible {{ outline: none; }}
.{c}__tools {{ display: flex; flex: 1 1 100%; align-items: center; gap: 2px; }}
.{c}__tool {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; margin: 0; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.{c}__tool:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}
.{c}__send {{ display: inline-flex; flex: none; align-items: center; gap: 6px; height: 32px; margin: 0; margin-inline-start: auto; padding: 0 calc(12px * var(--_k)); border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; }}
.{c}__send:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{c}__send:active {{ scale: .96; }}
.{c}:has(.{c}__field:placeholder-shown) .{c}__send, .{c}__send[aria-disabled="true"] {{ background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); cursor: not-allowed; scale: none; }}
.{c}__tool:focus-visible, .{c}__send:focus-visible {{ {_RING} }}
.{c}:dir(rtl) .{c}__sendicon {{ scale: -1 1; }}'''


def _field(c, placeholder, value="", extra="", label="Message #billing"):
    return f'<textarea class="{c}__field" name="message" rows="1" aria-label="{label}" placeholder="{placeholder}" required{extra}>{value}</textarea>'


def _tools(c, before="", send_attrs=""):
    return (f'<div class="{c}__tools">{before}<button class="{c}__tool" type="button" aria-label="Attach files">{_i("clip")}</button>'
            f'<button class="{c}__send" type="submit"{send_attrs}>{_i("send", 16, c + "__sendicon")}<span>Send</span></button></div>')


_RM = '<button class="{c}__remove" type="button" aria-label="Remove {n}">' + _S.replace("{c}", "").replace("{s}", "14").replace("{p}", _P_["x"]) + "</button>"

# ------------------------------------------------------------------ patterns
c = "compose-attachments"
_FILES = [("DN-88213.pdf", "PDF · 240 KB", None), ("pallet-count.xlsx", "Sheet · 18 KB", None), ("dock-3-photo.jpg", None, 64)]


def _chip(c, name, meta, pct):
    rm = _RM.replace("{c}", c).replace("{n}", name)
    if pct is None:
        return (f'<li class="{c}__file"><span class="{c}__thumb" aria-hidden="true">{_i("file", 16)}</span><span class="{c}__text"><span class="{c}__name">{name}</span>'
                f'<span class="{c}__meta">{meta}</span></span>{rm}</li>')
    return (f'<li class="{c}__file {c}__file--up"><span class="{c}__thumb" aria-hidden="true">{_i("file", 16)}</span><span class="{c}__text"><span class="{c}__name">{name}</span>'
            f'<span class="{c}__bar" role="progressbar" aria-label="Uploading {name}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{pct}"><span class="{c}__fill" style="--_p: {pct}%"></span></span></span>'
            f'<span class="{c}__pct" aria-hidden="true">{pct}%</span>{rm}</li>')


PATTERNS = [
    dict(
        id="attachments",
        name="With attachments",
        family="Pattern",
        tags=["files", "upload", "progress", "chips"],
        html=f'''<form class="{c}" data-ug="composer">
  <ul class="{c}__files" aria-label="Attachments">
    ''' + "\n    ".join(_chip(c, *f) for f in _FILES) + f'''
  </ul>
  <div class="{c}__box">
    {_field(c, "Add a message, or send the files alone…", "Signed delivery note and the recount for dock 3.")}
    {_tools(c, send_attrs=' aria-disabled="true"')}
  </div>
  <p class="{c}__wait">Send waits for 1 upload.</p>
</form>''',
        css=_base(c) + f'''
.{c}__files {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 6px; margin: 0 0 calc(8px * var(--_k)); padding: 0; list-style: none; }}
.{c}__file {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-width: 0; padding: 6px 4px 6px 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #ffffff); font-size: 12px; line-height: 16px; }}
.{c}__thumb {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}
.{c}__text {{ display: grid; flex: 1 1 auto; gap: 4px; min-width: 0; }}
.{c}__name {{ overflow: hidden; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }}
.{c}__meta, .{c}__pct, .{c}__wait {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
.{c}__bar {{ display: block; height: 4px; overflow: hidden; border-radius: 2px; background: var(--line, #e5e7eb); }}
.{c}__fill {{ display: block; width: var(--_p, 0%); height: 100%; background: var(--accent, #2f62e8); }}
.{c}__pct {{ flex: none; }}
.{c}__remove {{ display: grid; flex: none; place-items: center; width: 24px; height: 24px; padding: 0; border: 0; border-radius: 4px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.{c}__remove:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}
.{c}__remove:focus-visible {{ {_RING} }}
.{c}__wait {{ margin: 6px 2px 0; font-size: 12px; line-height: 16px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__box {{ transition: none; }} .{c}__send:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__box, .{c}__file {{ border: 1px solid CanvasText; }} .{c}__box:focus-within {{ outline: 2px solid Highlight; }} .{c}__fill {{ background: Highlight; }} .{c}__send[aria-disabled="true"] {{ color: GrayText; }} }}''',
        note="Files as cards in a grid above the field, each with its type, size and a named Remove; one still uploading shows a named progress bar, and Send stays off with “Send waits for 1 upload” under it, so nobody posts the message without its file.",
    ),
]

c = "compose-mention"
_PEOPLE = [("DO", "Dana Okafor", "Accounts payable", True), ("DB", "Daniel Brooks", "Warehouse", False), ("DC", "Dario Conti", "Logistics", False)]
PATTERNS.append(dict(
    id="mention",
    name="Mention suggestions",
    family="Pattern",
    tags=["mention", "people", "listbox", "autocomplete"],
    html=f'''<form class="{c}" data-ug="composer">
  <div class="{c}__pop">
    <p class="{c}__head" aria-hidden="true">People matching “Da”</p>
    <ul class="{c}__list" role="listbox" aria-label="People">
''' + "\n".join(f'      <li class="{c}__option" role="option" aria-selected="{"true" if on else "false"}"><span class="{c}__avatar" aria-hidden="true">{ini}</span>'
                f'<span class="{c}__who"><span class="{c}__name"><mark>Da</mark>{name[2:]}</span><span class="{c}__role">{role}</span></span></li>'
                for ini, name, role, on in _PEOPLE) + f'''
    </ul>
    <p class="{c}__keys" aria-hidden="true"><kbd>↑</kbd><kbd>↓</kbd> to move · <kbd>Enter</kbd> to pick · <kbd>Esc</kbd> to close</p>
  </div>
  <div class="{c}__box">
    {_field(c, "Write a message…", "Thanks @Da", ' aria-autocomplete="list"')}
    {_tools(c)}
  </div>
  <p class="{c}__status" role="status">3 people match.</p>
</form>''',
    css=_base(c) + f'''
.{c}__pop {{ position: absolute; inset-inline-start: 8px; inset-block-end: calc(100% - 2px); z-index: 2; box-sizing: border-box; width: min(300px, calc(100% - 16px)); padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); box-shadow: 0 12px 28px -12px rgba(17, 19, 24, .4); }}
.{c}__pop[hidden] {{ display: none; }}
/* room for the list in the gallery; in your product the conversation sits behind it */
.{c} {{ margin-block-start: 188px; }}
.{c}__head {{ margin: 4px 8px 4px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; }}
.{c}__list {{ margin: 0; padding: 0; list-style: none; }}
.{c}__option {{ display: flex; align-items: center; gap: 10px; min-height: 40px; padding: 0 8px; border-radius: 6px; cursor: pointer; }}
.{c}__option:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__option[aria-selected="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }}
.{c}__option[aria-selected="true"] .{c}__role, .{c}__option[aria-selected="true"] .{c}__keys {{ color: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg, #ffffff)); }}
.{c}__avatar {{ display: grid; flex: none; place-items: center; width: 26px; height: 26px; border-radius: 999px; background: var(--bg-2, #f4f5f7); font-size: 11px; font-weight: 600; }}
.{c}__who {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 8px; min-width: 0; }}
.{c}__name mark {{ background: transparent; color: inherit; font-weight: 700; }}
.{c}__role, .{c}__keys {{ color: var(--muted, #666e7b); font-size: 12px; }}
.{c}__keys {{ margin: 4px 8px; line-height: 20px; }}
.{c}__keys kbd {{ display: inline-block; min-width: 18px; margin-inline-end: 2px; padding: 0 4px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; font: 500 11px/16px ui-monospace, Menlo, monospace; text-align: center; }}
.{c}__status {{ {_HIDE} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__box {{ transition: none; }} .{c}__send:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__box, .{c}__pop {{ border: 1px solid CanvasText; }} .{c}__box:focus-within {{ outline: 2px solid Highlight; }} .{c}__option[aria-selected="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__option[aria-selected="true"] .{c}__role, .{c}__option[aria-selected="true"] .{c}__keys {{ color: HighlightText; }} }}''',
    note="The @ list floats over the conversation, anchored to the field, with avatars, roles and the keys it answers to. Focus stays in the field: in your product give the list an id and point aria-controls and aria-activedescendant at the highlighted person (the gallery shows many copies, so it can't), and say the count in the status line.",
))

c = "compose-format"
_FMT = [("bold", "Bold", "true"), ("italic", "Italic", "false"), ("link", "Link", "false"), ("list", "Bulleted list", "true")]
PATTERNS.append(dict(
    id="format",
    name="Formatting toolbar",
    family="Pattern",
    tags=["toolbar", "markdown", "bold", "aria-pressed"],
    html=f'''<form class="{c}" data-ug="composer">
  <div class="{c}__box">
    <div class="{c}__bar" role="toolbar" aria-label="Formatting">
''' + "\n".join(f'      <button class="{c}__fmt" type="button" aria-label="{label}" aria-pressed="{on}">{_i(icon, 16)}</button>' for icon, label, on in _FMT) + f'''
    </div>
    {_field(c, "Write a message…", "**Recount done** for dock 3:&#10;- 40 pallets signed for&#10;- 8 never left the warehouse", ' aria-describedby="compose-format-hint"')}
    {_tools(c)}
  </div>
  <p class="{c}__hint" id="compose-format-hint">Markdown works too: **bold**, _italic_, - list.</p>
</form>''',
    css=_base(c) + f'''
.{c}__bar {{ display: flex; flex: 1 1 100%; flex-wrap: wrap; gap: 2px; padding-block-end: 4px; border-block-end: 1px solid var(--line, #e5e7eb); }}
.{c}__fmt {{ display: grid; place-items: center; width: 32px; height: 32px; margin: 0; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.{c}__fmt:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}
.{c}__fmt:active {{ background: color-mix(in srgb, var(--fg, #111318) 14%, transparent); }}
.{c}__fmt[aria-pressed="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #ffffff)); color: var(--fg, #111318); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }}
.{c}__fmt:disabled {{ opacity: .5; cursor: not-allowed; }}
.{c}__fmt:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}
.{c}__hint {{ margin: 6px 2px 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__box {{ transition: none; }} .{c}__send:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__box {{ border: 1px solid CanvasText; }} .{c}__box:focus-within {{ outline: 2px solid Highlight; }} .{c}__fmt[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} }}''',
    note="Bold, Italic, Link and List as real buttons in a role=\"toolbar\": each says on or off with aria-pressed (an underline as well as a tint), and composer.js moves between them with ← → (Home and End jump). A plain textarea can't show bold, so your script wraps the selection in Markdown and the message list renders it.",
))

c = "compose-reply"
PATTERNS.append(dict(
    id="reply",
    name="Reply banner",
    family="Pattern",
    tags=["reply", "quote", "thread", "cancel"],
    html=f'''<form class="{c}" data-ug="composer">
  <div class="{c}__quote">
    {_i("reply", 16, c + "__icon")}
    <p class="{c}__text"><span class="{c}__who">Replying to Dana Okafor <span class="{c}__when">· 10:42</span></span>
      <span class="{c}__said">Hello, we received 40 pallets on 4 December, not 48. Could you send a corrected invoice? Our PO reference is NWT-55120.</span>
      <span class="{c}__file">{_i("file", 14)}delivery-note-scan.pdf</span></p>
    <button class="{c}__cancel" type="button" aria-label="Cancel reply">{_i("x", 16)}</button>
  </div>
  <div class="{c}__box">
    {_field(c, "Reply to Dana…", "Thanks Dana, the credit note for the 8 missing pallets goes out today.", label="Reply to Dana Okafor")}
    {_tools(c)}
  </div>
  <label class="{c}__also"><input class="{c}__check" type="checkbox" checked> Also send to #billing</label>
</form>''',
    css=_base(c) + f'''
.{c}__quote {{ display: flex; align-items: flex-start; gap: 8px; margin-block-end: -1px; padding: 8px 4px 10px 10px; border: 1px solid var(--muted, #666e7b); border-block-end: 0; border-radius: 12px 12px 0 0; background: var(--bg-2, #f4f5f7); font-size: 13px; line-height: 18px; }}
.{c}__quote + .{c}__box {{ border-start-start-radius: 0; border-start-end-radius: 0; }}
.{c}__icon {{ flex: none; margin-block-start: 1px; color: var(--accent, #2f62e8); }}
.{c}:dir(rtl) .{c}__icon {{ scale: -1 1; }}
.{c}__text {{ display: grid; flex: 1 1 auto; gap: 2px; min-width: 0; margin: 0; }}
.{c}__who {{ font-weight: 600; }}
.{c}__when, .{c}__said, .{c}__file {{ color: var(--muted, #666e7b); font-weight: 400; }}
.{c}__said {{ display: -webkit-box; overflow: hidden; -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2; }}
.{c}__file {{ display: inline-flex; align-items: center; gap: 4px; font-size: 12px; }}
.{c}__cancel {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.{c}__cancel:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}
.{c}__cancel:focus-visible {{ {_RING} }}
.{c}__also {{ display: inline-flex; align-items: center; gap: 8px; min-height: 32px; margin-block-start: 4px; color: var(--muted, #666e7b); font-size: 13px; cursor: pointer; }}
.{c}__check {{ width: 16px; height: 16px; margin: 0; accent-color: var(--accent, #2f62e8); }}
.{c}__check:focus-visible {{ {_RING} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__box {{ transition: none; }} .{c}__send:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__box, .{c}__quote {{ border: 1px solid CanvasText; }} .{c}__box:focus-within {{ outline: 2px solid Highlight; }} }}''',
    note="The message you're answering sits on top of the field as one piece: who and when, two lines of what they said and their attachment, with Cancel reply. Replying in a thread, “Also send to #billing” lets the answer reach the channel too.",
))
del c

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
