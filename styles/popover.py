"""Popovers, covered end to end. The anatomy, the six looks, bodies, placements, every state and the edge cases live in
styles/_popover_model.py; tools/build.py renders them into the complete component page. STYLES keeps each look drawn
open (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and copied as
they are. CSS only: the popover attribute and popovertarget give light dismiss, Esc, the top layer and the expanded
state with no script; CSS anchor positioning places the panel."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_popover_model", _P(__file__).with_name("_popover_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="popover",
    name="Popovers",
    prefix="pop",
    blurb="A small panel anchored to a button, for details, quick settings or a short form.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_DEMO = {"classic": dict(open=True), "minimal": dict(open=True, body="actions"), "card": dict(open=True),
         "glass": dict(open=True, header=True), "inverted": dict(open=True), "brutalist": dict(open=True, header=True, footer=True, body="form")}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "popover", "panel", "anchor"],
         html=MODEL.render(L, _DEMO.get(L["id"], {}), f"pop-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_S = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
_P_ = {"info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
       "sliders": '<path d="M4 6h9M17 6h3M4 18h3M11 18h9"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="18" r="2"/>',
       "share": '<path d="M12 3v12M7 8l5-5 5 5"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/>',
       "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
       "check": '<path d="m5 12 5 5 9-10"/>',
       "chev": MODEL.ICONS["chev"], "next": MODEL.ICONS["next"]}
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def _i(name, size=16, cls=""):
    return _S.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", _P_[name])


def _shell(c, w="300px"):
    """The shared wrapper, panel, placement, sheet, motion and high-contrast rules of the patterns (the Classic look,
    written out). The panel is drawn open in place by --open; wire it with an id and popovertarget to make it pop."""
    return f'''.{c} {{ --_k: var(--density, 1); anchor-scope: all; display: inline-flex; flex-direction: column; align-items: flex-start; gap: 8px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__panel {{ box-sizing: border-box; width: {w}; max-width: calc(100vw - 16px); padding: calc(12px * var(--_k)) calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)), 0 16px 32px -16px rgba(16, 24, 40, .25); font: inherit; text-align: start; }}
.{c}__panel:popover-open {{ display: block; }}
@supports (position-area: block-end) {{ .{c}__panel {{ inset: auto; margin: 0; margin-block-start: 8px; position-anchor: --pop; position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline; }} }}
/* drawn in place for the gallery; in your product remove --open, give the panel an id and the button popovertarget="that-id" */
.{c}--open > .{c}__panel:not(:popover-open) {{ display: block; position: relative; inset: auto; margin: 0; max-inline-size: 100%; }}
@media (max-width: 480px) {{ .{c}__panel:popover-open {{ position: fixed; inset: auto 0 0; width: auto; max-inline-size: none; margin: 0; position-area: none; border-end-start-radius: 0; border-end-end-radius: 0; padding-block-end: max(12px, env(safe-area-inset-bottom)); }} .{c}__panel:popover-open::backdrop {{ background: rgba(15, 17, 21, .4); }} }}
@media (prefers-reduced-motion: no-preference) {{ .{c}__panel:popover-open {{ transition: opacity .15s, scale .15s; }} @starting-style {{ .{c}__panel:popover-open {{ opacity: 0; scale: .97; }} }} }}'''


def _trigger(c):
    return f'''.{c}__trigger {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding-block: 0; padding-inline: calc(10px * var(--_k)) calc(12px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-weight: 500; white-space: nowrap; cursor: pointer; anchor-name: --pop; transition: background-color .15s; }}
.{c}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__trigger:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }}
.{c}__trigger[aria-expanded="true"] {{ border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}
.{c}__trigger:focus-visible {{ {_RING} }}'''


# ------------------------------------------------------------------ patterns
c = "pop-info"
PATTERNS = [dict(
    id="info",
    name="Info popover",
    family="Pattern",
    tags=["info", "help", "explain", "link"],
    html=f'''<div class="{c} {c}--open">
  <span class="{c}__row"><span class="{c}__term">Billing contact</span>
    <button class="{c}__trigger" type="button" aria-label="About billing contacts" aria-expanded="true">{_i("info", 16)}</button></span>
  <div class="{c}__panel" popover role="dialog" aria-label="About billing contacts">
    <p class="{c}__text">Invoices, receipts and payment reminders go to this person. They don't need admin access to the workspace.</p>
    <a class="{c}__link" href="#">Learn more about billing roles</a>
  </div>
</div>''',
    css=_shell(c, "280px") + f'''
.{c}__row {{ display: inline-flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 600; }}
.{c}__trigger {{ display: grid; place-items: center; width: 28px; height: 28px; margin: 0; padding: 0; border: 0; border-radius: 999px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; anchor-name: --pop; transition: background-color .15s, color .15s; }}
.{c}__trigger:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{c}__trigger:active {{ background: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg, #ffffff)); }}
.{c}__trigger[aria-expanded="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); color: var(--accent, #2f62e8); }}
.{c}__trigger:focus-visible {{ {_RING} }}
.{c}__text {{ margin: 0 0 8px; color: var(--fg, #111318); font-size: 13px; }}
.{c}__link {{ color: var(--accent, #2f62e8); font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}
.{c}__link:hover {{ text-decoration-thickness: 2px; }}
.{c}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 2px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__trigger {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__panel {{ border-color: CanvasText; }} .{c}__trigger[aria-expanded="true"] {{ outline: 2px solid Highlight; }} }}''',
    note="An (i) button named for what it explains, beside the term it explains, opening a short note with a Learn more link. Unlike a tooltip it waits for a click and holds a link. Drawn open in place: give the panel an id and the button popovertarget, then drop --open and aria-expanded (the browser keeps it).",
)]

c = "pop-settings"
PATTERNS.append(dict(
    id="settings",
    name="Quick settings",
    family="Pattern",
    tags=["settings", "switch", "view", "options"],
    html=f'''<div class="{c} {c}--open">
  <button class="{c}__trigger" type="button" aria-expanded="true">{_i("sliders", 16)}<span>View options</span></button>
  <div class="{c}__panel" popover role="dialog" aria-label="View options">
    <label class="{c}__row"><span>Compact rows</span><input class="{c}__switch" type="checkbox" role="switch" checked></label>
    <label class="{c}__row"><span>Show archived invoices</span><input class="{c}__switch" type="checkbox" role="switch"></label>
    <label class="{c}__field"><span class="{c}__flabel">Group by</span>
      <select class="{c}__select"><option>Status</option><option selected>Customer</option><option>Due date</option></select></label>
  </div>
</div>''',
    css=_shell(c, "280px") + "\n" + _trigger(c) + f'''
.{c}__trigger > svg {{ color: var(--muted, #666e7b); }}
.{c}__panel {{ padding-block: 6px 12px; }}
.{c}__row {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 40px; border-block-end: 1px solid var(--line, #e5e7eb); cursor: pointer; }}
.{c}__switch {{ position: relative; flex: none; width: 36px; height: 20px; margin: 0; border: 1px solid var(--muted, #666e7b); border-radius: 999px; background: var(--bg-2, #f4f5f7); appearance: none; cursor: pointer; transition: background-color .15s; }}
.{c}__switch::before {{ content: ""; position: absolute; inset-block-start: 2px; inset-inline-start: 2px; width: 14px; height: 14px; border-radius: 50%; background: var(--muted, #666e7b); transition: translate .15s; }}
.{c}__switch:checked {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.{c}__switch:checked::before {{ background: var(--on-accent, #ffffff); translate: 16px 0; }}
.{c}:dir(rtl) .{c}__switch:checked::before {{ translate: -16px 0; }}
.{c}__switch:focus-visible {{ {_RING} }}
.{c}__field {{ display: grid; gap: 4px; margin-block-start: 10px; }}
.{c}__flabel {{ font-size: 13px; font-weight: 500; }}
.{c}__select {{ box-sizing: border-box; width: 100%; min-height: 36px; margin: 0; padding-block: 0; padding-inline: 10px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; }}
.{c}__select:focus-visible {{ {_RING} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__trigger, .{c}__switch, .{c}__switch::before {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__panel {{ border-color: CanvasText; }} .{c}__switch {{ border-color: ButtonText; }} .{c}__switch::before {{ background: ButtonText; }} .{c}__switch:checked {{ background: Highlight; }} .{c}__switch:checked::before {{ background: HighlightText; }} .{c}__trigger[aria-expanded="true"] {{ outline: 2px solid Highlight; }} }}''',
    note="Two switches and a select that change the list at once, with no Save: the panel can close any time and nothing is lost. Each switch is a native checkbox with role=\"switch\", the whole row its target; the select keeps a visible label.",
))

c = "pop-share"
_PEOPLE = [("DO", "Dana Okafor", "Owner"), ("MB", "Marcus Bell", "Can edit"), ("PN", "Priya Nair", "Can view")]
PATTERNS.append(dict(
    id="share",
    name="Share popover",
    family="Pattern",
    tags=["share", "link", "copy", "people"],
    html=f'''<div class="{c} {c}--open">
  <button class="{c}__trigger" type="button" aria-expanded="true">{_i("share", 16)}<span>Share</span></button>
  <div class="{c}__panel" popover role="dialog" aria-label="Share INV-2041">
    <p class="{c}__title">Share INV-2041</p>
    <div class="{c}__link">
      <label class="{c}__field"><span class="{c}__flabel">Link</span><input class="{c}__input" type="text" readonly value="example.com/i/INV-2041"></label>
      <button class="{c}__copy" type="button" aria-label="Copy link">Copy</button>
    </div>
    <p class="{c}__sub">People with access</p>
    <ul class="{c}__people">
''' + "\n".join(f'      <li class="{c}__person"><span class="{c}__avatar" aria-hidden="true">{ini}</span><span class="{c}__name">{name}</span><span class="{c}__role">{role}</span></li>' for ini, name, role in _PEOPLE) + f'''
    </ul>
  </div>
</div>''',
    css=_shell(c, "320px") + "\n" + _trigger(c) + f'''
.{c}__title {{ margin: 0 0 10px; font-weight: 600; }}
.{c}__link {{ display: flex; align-items: flex-end; gap: 6px; }}
.{c}__field {{ display: grid; flex: 1 1 auto; gap: 4px; min-width: 0; }}
.{c}__flabel, .{c}__sub {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; }}
.{c}__input {{ box-sizing: border-box; width: 100%; min-height: 36px; margin: 0; padding-block: 0; padding-inline: 10px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 13px; }}
.{c}__copy {{ flex: none; min-height: 36px; margin: 0; padding-block: 0; padding-inline: 14px; border: 1px solid var(--accent, #2f62e8); border-radius: 6px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; }}
.{c}__copy:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{c}__copy:active {{ scale: .97; }}
.{c}__input:focus-visible, .{c}__copy:focus-visible {{ {_RING} }}
.{c}__sub {{ margin: 14px 0 4px; }}
.{c}__people {{ margin: 0; padding: 0; list-style: none; }}
.{c}__person {{ display: flex; align-items: center; gap: 10px; min-height: 40px; }}
.{c}__avatar {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 11px; font-weight: 600; }}
.{c}__name {{ flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.{c}__role {{ flex: none; color: var(--muted, #666e7b); font-size: 13px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__trigger {{ transition: none; }} .{c}__copy:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__panel {{ border-color: CanvasText; }} .{c}__copy {{ border-color: ButtonText; }} .{c}__trigger[aria-expanded="true"] {{ outline: 2px solid Highlight; }} }}''',
    note="A read-only link with Copy beside it, then who already has access. Copy is named Copy link; your script writes to the clipboard and says Copied in a role=\"status\" line. Inviting people and changing their access belongs in a dialog, not here.",
))

c = "pop-dates"
_RANGES = [("Today", "21 Dec", False), ("Last 7 days", "15–21 Dec", True), ("Last 30 days", "22 Nov – 21 Dec", False), ("Custom…", "", False)]
PATTERNS.append(dict(
    id="dates",
    name="Date range quick picks",
    family="Pattern",
    tags=["dates", "range", "filter", "aria-pressed"],
    html=f'''<div class="{c} {c}--open">
  <button class="{c}__trigger" type="button" aria-expanded="true">{_i("calendar", 16)}<span>Last 7 days</span>{_i("chev", 16, c + "__chev")}</button>
  <div class="{c}__panel" popover role="dialog" aria-label="Date range">
    <ul class="{c}__list">
''' + "\n".join(f'      <li><button class="{c}__pick" type="button" aria-pressed="{"true" if on else "false"}">{_i("check", 16, c + "__tick")}<span class="{c}__name">{name}</span>'
                + (f'<span class="{c}__range">{rng}</span>' if rng else _i("next", 16, c + "__next")) + "</button></li>" for name, rng, on in _RANGES) + f'''
    </ul>
  </div>
</div>''',
    css=_shell(c, "260px") + "\n" + _trigger(c) + f'''
.{c}__trigger > svg {{ flex: none; color: var(--muted, #666e7b); }}
.{c}__trigger[aria-expanded="true"] .{c}__chev {{ rotate: 180deg; }}
.{c}__panel {{ padding: 4px; }}
.{c}__list {{ margin: 0; padding: 0; list-style: none; }}
.{c}__pick {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; width: 100%; min-height: 36px; margin: 0; padding-block: 0; padding-inline: 8px 10px; border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; text-align: start; cursor: pointer; }}
.{c}__pick:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__pick:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }}
.{c}__pick:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{c}__tick {{ flex: none; color: var(--accent, #2f62e8); visibility: hidden; }}
.{c}__name {{ flex: 1 1 auto; }}
.{c}__range {{ flex: none; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}
.{c}__next {{ flex: none; color: var(--muted, #666e7b); }}
.{c}:dir(rtl) .{c}__next {{ scale: -1 1; }}
.{c}__pick[aria-pressed="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); font-weight: 600; }}
.{c}__pick[aria-pressed="true"] .{c}__tick {{ visibility: visible; }}
.{c}__pick[aria-pressed="true"] .{c}__range {{ color: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg, #ffffff)); }}
@media (prefers-reduced-motion: reduce) {{ .{c}__trigger {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__panel {{ border-color: CanvasText; }} .{c}__pick[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__pick[aria-pressed="true"] .{c}__range, .{c}__pick[aria-pressed="true"] .{c}__tick {{ color: HighlightText; }} .{c}__trigger[aria-expanded="true"] {{ outline: 2px solid Highlight; }} }}''',
    note="Today, Last 7 days, Last 30 days and Custom… as buttons, the current one marked with a tick, a tint and aria-pressed, each with the dates it covers. A pick applies at once and your script closes the panel and renames the button; Custom… opens a calendar in its place.",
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
