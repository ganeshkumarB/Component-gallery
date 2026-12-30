"""Segmented controls, covered end to end. The anatomy, the six looks, widths, sizes, every state and the edge cases
live in styles/_segmented_model.py; tools/build.py renders them into the complete component page. STYLES keeps the
default of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are
hand-built and copied as they are. Every one is a radio group underneath: one tab stop, arrow keys, no script."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_segmented_model", _P(__file__).with_name("_segmented_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="segmented",
    name="Segmented control",
    prefix="seg",
    blurb="Fit and fill widths, icons, three sizes, every state, and when to use tabs or radios instead.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "choice", "view", "single"],
         html=MODEL.render(L, dict(show_legend=True, icons=True), f"view-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def _base(c, legend=True):
    """Fieldset reset, a hidden radio, and a focus ring on the option that holds it."""
    leg = (f".{c}__legend {{ float: inline-start; width: 100%; margin: 0 0 6px; padding: 0; font-size: 13px; font-weight: 600; line-height: 18px; }}\n.{c}__legend + * {{ clear: both; }}"
           if legend else f".{c}__legend {{ {_HIDE} }}")
    return (f".{c} {{ min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}\n{leg}\n"
            f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}\n"
            f".{c}__option:has(.{c}__input:focus-visible) {{ z-index: 2; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}")


def _opts(c, name, items, checked, inner=lambda v, l: l):
    return "\n".join(
        f'    <label class="{c}__option"><input class="{c}__input" type="radio" name="{name}" value="{v}"{" checked" if v == checked else ""}><span class="{c}__label">{inner(v, l)}</span></label>'
        for v, l in items)


_SUN = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
_MOON = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg>'
_SYS = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'

PATTERNS = [
    dict(
        id="sliding-thumb",
        name="Sliding thumb",
        family="Pattern",
        tags=["motion", "thumb", "css-only"],
        html='''<fieldset class="seg-sliding-thumb">
  <legend class="seg-sliding-thumb__legend">Range</legend>
  <div class="seg-sliding-thumb__track">
''' + _opts("seg-sliding-thumb", "sliding-thumb", [("day", "Day"), ("week", "Week"), ("month", "Month")], "week") + '''
  </div>
</fieldset>''',
        css=_base("seg-sliding-thumb") + '''
.seg-sliding-thumb__track { --_i: 0; position: relative; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); width: 280px; max-width: 100%; box-sizing: border-box; padding: 3px; border-radius: 10px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.seg-sliding-thumb__track::before { content: ""; position: absolute; top: 3px; bottom: 3px; inset-inline-start: 3px; width: calc((100% - 6px) / 3); border-radius: 7px; background: var(--bg, #fff); box-shadow: 0 1px 3px rgba(0, 0, 0, .16), 0 0 0 1px var(--muted, #666e7b); transform: translateX(calc(var(--_i) * 100% * var(--_dir, 1))); transition: transform .22s cubic-bezier(.3, .7, .3, 1); }
.seg-sliding-thumb:dir(rtl) .seg-sliding-thumb__track { --_dir: -1; }
.seg-sliding-thumb__track:not(:has(:checked))::before { opacity: 0; }
.seg-sliding-thumb__track:has(.seg-sliding-thumb__option:nth-child(2) :checked) { --_i: 1; }
.seg-sliding-thumb__track:has(.seg-sliding-thumb__option:nth-child(3) :checked) { --_i: 2; }
.seg-sliding-thumb__option { position: relative; z-index: 1; display: grid; place-items: center; min-height: 32px; border-radius: 7px; color: var(--muted, #666e7b); font-weight: 500; cursor: pointer; transition: color .15s; }
.seg-sliding-thumb__option:hover:not(:has(:checked)) { color: var(--fg, #111318); }
.seg-sliding-thumb__input:checked + .seg-sliding-thumb__label { color: var(--fg, #111318); }
@media (prefers-reduced-motion: reduce) { .seg-sliding-thumb__track::before, .seg-sliding-thumb__option { transition: none; } }
@media (forced-colors: active) { .seg-sliding-thumb__track { border: 1px solid ButtonText; } .seg-sliding-thumb__track::before { display: none; } .seg-sliding-thumb__option { forced-color-adjust: none; background: Canvas; color: ButtonText; } .seg-sliding-thumb__option:has(:checked) { background: Highlight; } .seg-sliding-thumb__input:checked + .seg-sliding-thumb__label { color: HighlightText; } }''',
        note="One thumb that glides between three equal segments, placed by :has() on the checked radio, with no script. The count is fixed in the CSS: three segments, three positions.",
    ),
    dict(
        id="counts",
        name="With counts",
        family="Pattern",
        tags=["filter", "count", "status"],
        html='''<fieldset class="seg-counts">
  <legend class="seg-counts__legend">Status</legend>
  <div class="seg-counts__track">
''' + _opts("seg-counts", "counts", [("all", "All"), ("open", "Open"), ("closed", "Closed")], "open",
            lambda v, l: l + f'<span class="seg-counts__n">{dict(all="1,204", open="38", closed="1,166")[v]}</span>') + '''
  </div>
</fieldset>''',
        css=_base("seg-counts", legend=False) + '''
.seg-counts__track { display: inline-flex; flex-wrap: wrap; max-width: 100%; gap: 2px; padding: 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 9px; background: var(--bg, #fff); }
.seg-counts__option { position: relative; display: flex; align-items: center; min-height: 30px; padding: 0 10px; border-radius: 6px; color: var(--muted, #666e7b); font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }
.seg-counts__label { display: inline-flex; align-items: center; gap: 6px; }
.seg-counts__n { min-width: 20px; padding: 0 6px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; text-align: center; font-variant-numeric: tabular-nums; }
.seg-counts__option:hover:not(:has(:checked)) { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.seg-counts__option:has(:checked) { background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }
.seg-counts__input:checked + .seg-counts__label { color: var(--fg, #111318); }
.seg-counts__input:checked + .seg-counts__label .seg-counts__n { background: var(--fg, #111318); color: var(--bg, #fff); }
@media (prefers-reduced-motion: reduce) { .seg-counts__option { transition: none; } }
@media (forced-colors: active) { .seg-counts__option { forced-color-adjust: none; color: ButtonText; } .seg-counts__option:has(:checked) { background: Highlight; box-shadow: none; } .seg-counts__input:checked + .seg-counts__label, .seg-counts__input:checked + .seg-counts__label .seg-counts__n { color: HighlightText; background: transparent; } .seg-counts__n { border: 1px solid currentColor; } }''',
        note="A status filter with the count in each segment, for issue lists and inboxes. Numbers are tabular, so the segments don't jitter as counts change.",
    ),
    dict(
        id="units",
        name="Units",
        family="Pattern",
        tags=["compact", "unit", "inline"],
        html='''<fieldset class="seg-units">
  <legend class="seg-units__legend">Temperature unit</legend>
  <div class="seg-units__track">
''' + _opts("seg-units", "units", [("c", "°C"), ("f", "°F")], "c") + '''
  </div>
</fieldset>''',
        css=_base("seg-units", legend=False) + '''
.seg-units__track { display: inline-flex; border: 1px solid var(--muted, #666e7b); border-radius: 6px; overflow: hidden; }
.seg-units__option { position: relative; display: grid; place-items: center; min-width: 36px; min-height: 26px; color: var(--fg, #111318); font-size: 12px; font-weight: 600; cursor: pointer; transition: background-color .12s; }
.seg-units__option + .seg-units__option { border-inline-start: 1px solid var(--muted, #666e7b); }
.seg-units__option:hover:not(:has(:checked)) { background: var(--bg-2, #f4f5f7); }
.seg-units__option:has(:checked) { background: var(--fg, #111318); }
.seg-units__input:checked + .seg-units__label { color: var(--bg, #fff); }
@media (prefers-reduced-motion: reduce) { .seg-units__option { transition: none; } }
@media (forced-colors: active) { .seg-units__option { forced-color-adjust: none; color: ButtonText; } .seg-units__option:has(:checked) { background: Highlight; } .seg-units__input:checked + .seg-units__label { color: HighlightText; } }''',
        note="A tiny two-way switch for units beside a value: °C and °F, km and mi. The legend is visually hidden because the symbols say it; screen readers still hear “Temperature unit”.",
    ),
    dict(
        id="theme",
        name="Theme switcher",
        family="Pattern",
        tags=["theme", "icons", "settings"],
        html='''<fieldset class="seg-theme">
  <legend class="seg-theme__legend">Appearance</legend>
  <div class="seg-theme__track">
''' + _opts("seg-theme", "theme", [("light", "Light"), ("dark", "Dark"), ("system", "System")], "system",
            lambda v, l: dict(light=_SUN, dark=_MOON, system=_SYS)[v] + l) + '''
  </div>
</fieldset>''',
        css=_base("seg-theme") + '''
.seg-theme__track { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); max-width: 100%; gap: 4px; padding: 4px; border-radius: 12px; background: var(--bg-2, #f4f5f7); }
.seg-theme__option { position: relative; display: grid; place-items: center; box-sizing: border-box; min-height: 44px; padding-inline: 12px; border-radius: 8px; color: var(--muted, #666e7b); font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s, box-shadow .15s; }
.seg-theme__label { display: inline-flex; align-items: center; gap: 8px; }
.seg-theme__label svg { flex: none; }
.seg-theme__option:hover:not(:has(:checked)) { color: var(--fg, #111318); background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }
.seg-theme__option:has(:checked) { background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .14), 0 0 0 1px var(--muted, #666e7b); }
.seg-theme__input:checked + .seg-theme__label { color: var(--fg, #111318); }
@media (max-width: 360px) { .seg-theme__option { padding-inline: 4px; } .seg-theme__label { flex-direction: column; gap: 2px; font-size: 12px; } }
@media (prefers-reduced-motion: reduce) { .seg-theme__option { transition: none; } }
@media (forced-colors: active) { .seg-theme__option { forced-color-adjust: none; color: ButtonText; } .seg-theme__option:has(:checked) { background: Highlight; box-shadow: none; } .seg-theme__input:checked + .seg-theme__label { color: HighlightText; } }''',
        note="Light, Dark and System with an icon and a word each, filling the width of a settings panel. System is the safe default, so it's the one chosen.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("segmented"):
    STYLES = list(STYLES) + _creative.CREATIVE["segmented"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
