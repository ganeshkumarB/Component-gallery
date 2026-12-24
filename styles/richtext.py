"""Rich text toolbars, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_richtext_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts, the home tile and styles.css) and four hand-built patterns: where the bar sits.

The bar is a control surface: it formats nothing by itself. The text drawn under the patterns is a picture."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_richtext_model", _P(__file__).with_name("_richtext_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="richtext",
    name="Rich text toolbars",
    short="Rich text",
    prefix="rte",
    blurb="Rich text toolbars covered end to end: six looks for formats that are on, off or partly on, a text-style select, a link field, More when narrow and tools that say why they are off.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "rich text", "editor", "formatting", "wysiwyg"], wide=True,
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), **MODEL.SHOW}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns (hand-built: no ids, no More, no link field)
_T = {t["id"]: t for t in MODEL.TOOLS}
_N, _K = MODEL.BASE["names"], MODEL.BASE["keys"]
_FG, _BG, _BG2 = "var(--fg, #111318)", "var(--bg, #ffffff)", "var(--bg-2, #f4f5f7)"
_LINE, _MUTED, _ACC, _ON_ACC = "var(--line, #e5e7eb)", "var(--muted, #666e7b)", "var(--accent, #2f62e8)", "var(--on-accent, #ffffff)"
_UP = MODEL.UP


def _b(c, tid, pressed=None, first=False, off=False):
    """One tool: its name, its keys in the title and in aria-keyshortcuts, its state in aria-pressed."""
    t = _T[tid]
    a = f' aria-pressed="{pressed}"' if pressed else ""
    a += f' aria-label="{_N[tid]}" title="{_N[tid]} ({_K[tid]})" aria-keyshortcuts="{t["ks"]}"'
    if off:
        a += ' aria-disabled="true"'
    return (f'<button class="{c}__btn" type="button" data-cmd="{tid}"{a} tabindex="{0 if first else -1}">'
            f'{MODEL.icon(t["icon"], 18, c + "__flip" if t.get("flip") else "")}</button>')


def _g(c, name, *buttons):
    return f'<div class="{c}__group" role="group" aria-label="{name}">{"".join(buttons)}</div>'


def _sep(c):
    return f'<span class="{c}__sep" role="separator" aria-orientation="vertical"></span>'


def _core(c, h=36, on="", mixed="", ring=_ACC):
    """The rules every pattern's bar shares: groups, tools, focus, unavailable, touch, motion and forced colours."""
    B = f".{c}__btn"
    return [
        f".{c}__frame {{ display: flex; min-width: 0; }} .{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(2px * var(--_k)); box-sizing: border-box; min-width: 0; }}",
        f".{c}__group {{ display: flex; align-items: center; gap: inherit; }} .{c}__sep {{ flex: none; align-self: stretch; margin: calc(8px * var(--_k)) 4px; border-inline-start: 1px solid {_LINE}; }}",
        f"{B} {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: calc({h}px * var(--_k)); height: calc({h}px * var(--_k)); margin: 0; padding: 0; border: 1px solid transparent; border-radius: 6px; background: none; color: {_FG}; font: inherit; cursor: pointer; transition: background-color .15s, color .15s; }}",
        f"{B} svg {{ flex: none; }} .{c}:dir(rtl) .{c}__flip {{ scale: -1 1; }}",
        f"{B}:hover{_UP} {{ background: {_BG2}; }}",
        f"{B}:active{_UP} {{ background: {_LINE}; }}",
        f"{B}:focus-visible {{ outline: 2px solid {ring}; outline-offset: 2px; }}",
        f'{B}[aria-pressed="true"] {{ {on} }}',
        f'{B}[aria-pressed="mixed"] {{ {mixed} }}',
        f'{B}[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}',
        f"@media (pointer: coarse) {{ {B} {{ min-width: 44px; height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ {B} {{ transition: none; }} }}",
        f'@media (forced-colors: active) {{ {B} {{ border-color: ButtonText; }} {B}[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; border-color: Highlight; }} '
        f'{B}[aria-pressed="mixed"] {{ border: 2px dashed Highlight; }} {B}[aria-disabled="true"] {{ opacity: 1; color: GrayText; border-color: GrayText; }} {B}:focus-visible {{ outline-color: Highlight; }} }}',
    ]


PATTERNS = []

# ---- Document editor bar: sticky over the page, the full set, a text-style select
c = "rte-doc"
_OPTS = "".join(f'<option value="{sid}"{" selected" if sid == "p" else ""}>{name}</option>' for sid, name in MODEL.BASE["styles"])
PATTERNS.append(dict(
    id="doc",
    name="Document editor bar",
    family="Pattern",
    tags=["document", "editor", "sticky", "text style", "headings"],
    wide=True,
    html=f'''<div class="{c}">
  <div class="{c}__frame" data-ug="toolbar">
    <div class="{c}__bar" role="toolbar" aria-label="Formatting">
      {_g(c, "History", _b(c, "undo", first=True), _b(c, "redo", off=True))}
      {_sep(c)}
      <label class="{c}__style"><span class="{c}__sr">Text style</span><select class="{c}__select" tabindex="-1">{_OPTS}</select>{MODEL.icon("chev", 14, c + "__caret")}</label>
      {_sep(c)}
      {_g(c, "Text formatting", _b(c, "bold", "true"), _b(c, "italic", "false"), _b(c, "underline", "false"), _b(c, "strike", "false"))}
      {_sep(c)}
      {_g(c, "Lists", _b(c, "bullet", "false"), _b(c, "number", "false"))}
    </div>
  </div>
  <div class="{c}__page">
    <p class="{c}__title">Returns policy</p>
    <p class="{c}__text">Send items back within <strong>30 days<span class="{c}__cursor" aria-hidden="true"></span></strong> of delivery for a full refund.</p>
  </div>
</div>''',
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 600px; max-width: 100%; border: 1px solid {_LINE}; border-radius: 12px; background: {_BG}; color: {_FG}; font-size: 14px; line-height: 20px; }}",
        # the bar stays in view while the page scrolls under it
        f".{c}__frame {{ position: sticky; inset-block-start: 0; z-index: 1; padding: calc(6px * var(--_k)) 8px; border-block-end: 1px solid {_LINE}; border-start-start-radius: 11px; border-start-end-radius: 11px; background: {_BG}; }}",
        *_core(c, on=f"background: color-mix(in srgb, {_ACC} 12%, transparent); color: {_ACC}; box-shadow: inset 0 -2px 0 {_ACC};",
               mixed=f"border-block-end: 2px dashed {_ACC};"),
        f".{c}__style {{ position: relative; display: inline-flex; align-items: center; flex: none; }} .{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__select {{ appearance: none; box-sizing: border-box; max-width: 11em; height: calc(36px * var(--_k)); margin: 0; padding-block: 0; padding-inline: 10px 28px; border: 1px solid transparent; border-radius: 6px; background: transparent; color: {_FG}; font: inherit; font-size: 14px; font-weight: 500; text-overflow: ellipsis; cursor: pointer; }} .{c}__select option {{ background: {_BG}; color: {_FG}; }} .{c}__caret {{ position: absolute; inset-inline-end: 8px; pointer-events: none; }}",
        f".{c}__select:hover {{ background: {_BG2}; }}",
        f".{c}__select:focus-visible {{ outline: 2px solid {_ACC}; outline-offset: 2px; }}",
        f"@media (pointer: coarse) {{ .{c}__select {{ height: 44px; }} }}",
        f".{c}__page {{ padding: calc(20px * var(--_k)) 24px calc(24px * var(--_k)); }} .{c}__title {{ margin: 0 0 8px; font-size: 20px; font-weight: 650; line-height: 28px; letter-spacing: -.01em; }} .{c}__text {{ max-width: 60ch; margin: 0; font-size: 15px; line-height: 24px; }}",
        f".{c}__cursor {{ display: inline-block; height: 1.15em; margin-inline-start: 1px; border-inline-start: 2px solid {_ACC}; vertical-align: text-bottom; }}",
    ]),
    note="The bar is pinned to the top of the page (position: sticky) and the text scrolls under it. The caret is in bold text inside a paragraph, so Bold reads as on and the select shows Paragraph; Redo has nothing to redo, so it is unavailable but stays in the arrow keys. Each tool's title holds its name and keys, and aria-keyshortcuts gives the keys to assistive tech. The page under the bar is a picture: your editor draws the text, sets each aria-pressed from the selection and runs each data-cmd.",
))

# ---- Comment box bar: a short set at the foot of the box, a partly bold selection
c = "rte-comment"
PATTERNS.append(dict(
    id="comment",
    name="Comment box bar",
    family="Pattern",
    tags=["comment", "reply", "compact", "mixed", "selection"],
    wide=True,
    html=f'''<div class="{c}">
  <p class="{c}__draft">The carrier <span class="{c}__sel">missed <strong>two pickups</strong> last week</span>, so the service credit applies.</p>
  <div class="{c}__foot">
    <div class="{c}__frame" data-ug="toolbar">
      <div class="{c}__bar" role="toolbar" aria-label="Comment formatting">
        {_g(c, "Text formatting", _b(c, "bold", "mixed", first=True), _b(c, "italic", "false"), _b(c, "code", "false"))}
        {_sep(c)}
        {_g(c, "Lists", _b(c, "bullet", "false"))}
      </div>
    </div>
    <button class="{c}__send" type="button">Comment</button>
  </div>
</div>''',
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; display: grid; width: 440px; max-width: 100%; border: 1px solid {_MUTED}; border-radius: 12px; background: {_BG}; color: {_FG}; font-size: 14px; line-height: 20px; }}",
        f".{c}__draft {{ min-height: 44px; margin: 0; padding: calc(12px * var(--_k)) 14px calc(8px * var(--_k)); font-size: 15px; line-height: 24px; }}",
        # the selection: a tint, as the browser would draw it
        f".{c}__sel {{ padding-block: 3px; background: color-mix(in srgb, {_ACC} 22%, transparent); }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; padding: calc(6px * var(--_k)) 8px; }}",
        *_core(c, on=f"background: {_FG}; color: {_BG};", mixed=f"border: 1.5px dashed {_FG};"),
        f'.{c}__btn[aria-pressed="true"]:hover {{ background: var(--fg-hover, #2a2d36); }}',
        f".{c}__send {{ box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 14px; border: 1px solid {_FG}; border-radius: 8px; background: {_FG}; color: {_BG}; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__send:hover {{ border-color: var(--fg-hover, #2a2d36); background: var(--fg-hover, #2a2d36); }}",
        f".{c}__send:focus-visible {{ outline: 2px solid {_ACC}; outline-offset: 2px; }}",
        f"@media (pointer: coarse) {{ .{c}__send {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__send {{ transition: none; }} }}",
    ]),
    note="Four tools at the foot of a comment box: the ones people use in a reply, nothing more. The selection runs across plain and bold words, so Bold carries aria-pressed=\"mixed\" and a dashed frame; pressing it makes the whole selection bold. Comment sits outside the toolbar: it sends, it doesn't format, so Tab reaches it in one step. The draft is a picture, not a field.",
))

# ---- Floating selection bar: appears over selected text
c = "rte-selection"
PATTERNS.append(dict(
    id="selection",
    name="Floating selection bar",
    family="Pattern",
    tags=["floating", "selection", "bubble", "inline"],
    wide=True,
    html=f'''<div class="{c}">
  <div class="{c}__frame" data-ug="toolbar">
    <div class="{c}__bar" role="toolbar" aria-label="Format selection">
      {_g(c, "Text formatting", _b(c, "bold", "true", first=True), _b(c, "italic", "false"), _b(c, "underline", "false"), _b(c, "strike", "false"))}
      {_sep(c)}
      {_g(c, "Code", _b(c, "code", "false"))}
    </div>
  </div>
  <p class="{c}__text">Refunds go to <span class="{c}__sel"><strong>the card you paid with</strong></span> within five working days of the parcel reaching us.</p>
</div>''',
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; display: grid; gap: 10px; width: 480px; max-width: 100%; color: {_FG}; font-size: 14px; line-height: 20px; }}",
        f".{c}__frame {{ margin-inline-start: 72px; }}",
        f".{c}__bar {{ position: relative; padding: calc(4px * var(--_k)); border: 1px solid {_LINE}; border-radius: 10px; background: {_BG}; box-shadow: 0 8px 24px rgba(16, 24, 40, .12), 0 1px 2px rgba(16, 24, 40, .06); }}",
        # the pointer: a square turned 45 degrees, edged on its two lower sides
        f'.{c}__bar::after {{ content: ""; position: absolute; inset-block-start: calc(100% - 5px); inset-inline-start: 28px; width: 9px; height: 9px; border: solid {_LINE}; border-width: 0 1px 1px 0; background: {_BG}; rotate: 45deg; }}',
        *_core(c, on=f"background: {_ACC}; color: {_ON_ACC};", mixed=f"border: 2px dashed {_ACC};"),
        f'.{c}__btn[aria-pressed="true"]:hover {{ background: color-mix(in srgb, {_ACC} 86%, {_FG}); }}',
        f".{c}__text {{ margin: 0; font-size: 15px; line-height: 24px; }} .{c}__sel {{ padding-block: 3px; background: color-mix(in srgb, {_ACC} 22%, transparent); }}",
    ]),
    note="A small bar that appears over selected text, with a pointer to it. Selecting text must not move focus into the bar: give a key that does (Alt+F10 is the convention) and let Esc return to the text with the selection kept. The whole selection is bold here, so Bold is on. Position it from the selection's rectangle in your editor, flip it under the text near the top of the page, and keep the same tools reachable from a fixed bar or the keyboard for people who don't select with a pointer.",
))

# ---- Mobile bar above the keyboard: one row, 44px, scrolls sideways
c = "rte-mobile"
PATTERNS.append(dict(
    id="mobile",
    name="Mobile bar above the keyboard",
    family="Pattern",
    tags=["mobile", "touch", "keyboard", "scroll", "44px"],
    html=f'''<div class="{c}">
  <p class="{c}__text">Hi Dana, the <strong>replacement</strong> ships on Monday.<span class="{c}__cursor" aria-hidden="true"></span></p>
  <div class="{c}__frame" data-ug="toolbar">
    <div class="{c}__bar" role="toolbar" aria-label="Formatting">
      {_g(c, "History", _b(c, "undo", first=True), _b(c, "redo", off=True))}
      {_sep(c)}
      {_g(c, "Text formatting", _b(c, "bold", "false"), _b(c, "italic", "false"), _b(c, "underline", "false"), _b(c, "strike", "false"))}
      {_sep(c)}
      {_g(c, "Lists", _b(c, "bullet", "false"), _b(c, "number", "false"))}
    </div>
  </div>
  <div class="{c}__keys" aria-hidden="true">Keyboard</div>
</div>''',
    css="\n".join([
        f".{c} {{ --_k: 1; box-sizing: border-box; display: grid; width: 320px; max-width: 100%; overflow: hidden; border: 1px solid {_LINE}; border-radius: 16px; background: {_BG}; color: {_FG}; font-size: 14px; line-height: 20px; }}",
        f".{c}__text {{ min-height: 72px; margin: 0; padding: 16px; font-size: 16px; line-height: 24px; }}",
        f".{c}__cursor {{ display: inline-block; height: 1.15em; margin-inline-start: 1px; border-inline-start: 2px solid {_ACC}; vertical-align: text-bottom; }}",
        *_core(c, h=44, on=f"background: {_FG}; color: {_BG};", mixed=f"border: 1.5px dashed {_FG};"),
        # one row that scrolls sideways; in a real page: position: sticky; inset-block-end: 0, above the keyboard
        f".{c}__frame {{ position: relative; overflow-x: auto; overscroll-behavior-x: contain; border-block-start: 1px solid {_LINE}; padding-block-end: env(safe-area-inset-bottom, 0px); }}",
        f".{c}__bar {{ flex-wrap: nowrap; width: max-content; padding: 4px 8px; }} .{c}__btn {{ flex: none; }}",
        f".{c}__keys {{ display: grid; place-items: center; height: 72px; border-block-start: 1px solid {_LINE}; background: {_BG2}; color: {_MUTED}; font-size: 12px; }}",
    ]),
    note="On a phone the bar sits just above the keyboard: position: sticky at the foot of the editor, with env(safe-area-inset-bottom) under it. Every tool is 44px and the row scrolls sideways when it doesn't fit, so nothing wraps into a second row that would cover the text. Put the most used tools first: the ones off-screen cost a swipe. Tooltips don't exist on touch, so the names come from aria-label and the icons stay conventional. The grey block stands in for the keyboard.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
