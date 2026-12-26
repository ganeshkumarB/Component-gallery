"""List rows, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_list_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job pattern below, which is hand-built and
copied as it is."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_list_model", _P(__file__).with_name("_list_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="list",
    name="List rows",
    short="Lists",
    prefix="list",
    blurb="List rows covered end to end: seven looks, one link per row, selection, unread, unavailable rows, loading, empty and load more.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "list"],
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="connect-rows",
        name="Connect rows",
        family="Pattern",
        tags=["integrations", "settings", "action"],
        wide=True,
        html='''<ul class="list-connect-rows" role="list" aria-label="Integrations">
  <li class="list-connect-rows__row">
    <span class="list-connect-rows__icon"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/></svg></span>
    <div class="list-connect-rows__main"><p class="list-connect-rows__name">Shared calendar</p><p class="list-connect-rows__text">Book site visits from Field Operations into the team calendar.</p></div>
    <p class="list-connect-rows__on"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>Connected</p>
    <button class="list-connect-rows__btn" type="button" aria-label="Manage Shared calendar">Manage</button>
  </li>
  <li class="list-connect-rows__row">
    <span class="list-connect-rows__icon"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16v16H4z"/><path d="m4 6 8 7 8-7"/></svg></span>
    <div class="list-connect-rows__main"><p class="list-connect-rows__name">Email to ticket</p><p class="list-connect-rows__text">Turn emails from Northwind Traders and Acme Logistics into conversations.</p></div>
    <button class="list-connect-rows__btn list-connect-rows__btn--primary" type="button" aria-label="Connect Email to ticket">Connect</button>
  </li>
</ul>''',
        css='''.list-connect-rows { box-sizing: border-box; width: 100%; max-width: 560px; margin: 0; padding: 0; list-style: none; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.list-connect-rows__row { display: flex; align-items: center; gap: 12px; padding: 12px 14px; }
.list-connect-rows__row + .list-connect-rows__row { border-top: 1px solid var(--line, #e5e7eb); }
.list-connect-rows__icon { display: grid; flex: none; place-items: center; width: 36px; height: 36px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }
.list-connect-rows__main { flex: 1; min-width: 0; }
.list-connect-rows__name { margin: 0; font-weight: 600; }
.list-connect-rows__text { margin: 0; overflow: hidden; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; text-overflow: ellipsis; white-space: nowrap; }
.list-connect-rows__on { display: inline-flex; flex: none; align-items: center; gap: 4px; margin: 0; color: var(--success, #067647); font-size: 12px; font-weight: 500; white-space: nowrap; }
.list-connect-rows__btn { flex: none; box-sizing: border-box; height: 32px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.list-connect-rows__btn:hover { background: var(--bg-2, #f4f5f7); }
.list-connect-rows__btn:active { background: var(--line, #e5e7eb); }
.list-connect-rows__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.list-connect-rows__btn:disabled { opacity: .5; cursor: not-allowed; }
.list-connect-rows__btn--primary { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }
.list-connect-rows__btn--primary:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }
.list-connect-rows__btn--primary:active { background: color-mix(in srgb, var(--accent, #2f62e8) 76%, var(--fg, #111318)); }
@media (prefers-reduced-motion: reduce) { .list-connect-rows__btn { transition: none; } }
@media (forced-colors: active) { .list-connect-rows__btn { border-color: ButtonText; } .list-connect-rows__btn:focus-visible { outline-color: Highlight; } }''',
        note="When each row's job is one visible action (Connect, Manage), show the button, not a link plus a menu. The status is a word with a tick, so it isn't colour alone; each button is named with its row.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("list"):
    STYLES = list(STYLES) + _creative.CREATIVE["list"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("list"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["list"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
