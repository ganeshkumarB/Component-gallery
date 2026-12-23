"""Text inputs, covered end to end. The anatomy, the seven looks, every state and the edge cases live in
styles/_input_model.py; tools/build.py renders them into the complete component page. STYLES keeps the
default of each look (for counts, the home tile and styles.css) plus the specialised patterns below,
which are hand-built and copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_input_model", _P(__file__).with_name("_input_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="input",
    name="Text inputs",
    prefix="input",
    blurb="Text fields covered end to end: seven looks, every state, and the edge cases real forms hit.",
    families=MODEL.FAMILIES + ["Pattern"],
)

# Icons used by the patterns
_SEARCH = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
_PENCIL = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>'

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "field", "form"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="inline-edit",
        name="Inline edit",
        family="Pattern",
        tags=["inline", "title", "borderless"],
        html='''<label class="input-inline-edit">
  <span class="input-inline-edit__text">Page title</span>
  <input class="input-inline-edit__field" type="text" value="Q3 roadmap review">
  ''' + _PENCIL + '''
</label>''',
        css='''.input-inline-edit { position: relative; display: grid; gap: 2px; width: 240px; color: var(--fg, #111318); }
.input-inline-edit__text { font-size: 11px; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--muted, #666e7b); }
.input-inline-edit__field { box-sizing: border-box; width: 100%; height: 36px; margin-left: -8px; padding: 0 32px 0 8px; border: 1px solid transparent; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 17px; font-weight: 600; text-overflow: ellipsis; transition: background-color .15s, border-color .15s; }
.input-inline-edit__field:hover { background: var(--bg-2, #f4f5f7); }
.input-inline-edit__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; background: var(--bg, #fff); }
.input-inline-edit svg { position: absolute; right: 8px; bottom: 10px; color: var(--muted, #666e7b); opacity: 0; pointer-events: none; transition: opacity .15s; }
.input-inline-edit:hover svg { opacity: 1; }
.input-inline-edit:focus-within svg { opacity: 0; }''',
        note="Looks like a heading until hovered; the pencil only hints at editability and hides once editing starts.",
    ),
    dict(
        id="table-cell",
        name="Table cell",
        family="Pattern",
        tags=["dense", "table", "numeric", "compact"],
        html='''<label class="input-table-cell">
  <span class="input-table-cell__text">Qty</span>
  <input class="input-table-cell__field" type="number" value="12" min="0" step="1">
</label>''',
        css='''.input-table-cell { display: grid; grid-template-columns: 1fr 84px; align-items: center; gap: 8px; width: 220px; height: 40px; padding: 0 8px 0 12px; box-sizing: border-box; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; }
.input-table-cell:hover { background: var(--bg-2, #f4f5f7); }
.input-table-cell__field { box-sizing: border-box; width: 100%; height: 30px; padding: 0 8px; border: 1px solid transparent; border-radius: 4px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-variant-numeric: tabular-nums; text-align: right; transition: border-color .15s, background-color .15s; }
.input-table-cell__field:hover { border-color: var(--line, #e5e7eb); background: var(--bg, #fff); }
.input-table-cell__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -1px; border-color: transparent; background: var(--bg, #fff); }''',
        note="Dense on purpose: the 30px field sits in a 40px row and the whole row is the hit area, so pointer targets stay >= 40px while the grid stays tight.",
    ),
    dict(
        id="mono-token",
        name="Mono token",
        family="Pattern",
        tags=["code", "monospace", "api-key"],
        html='''<label class="input-mono-token">
  <span class="input-mono-token__text">API key</span>
  <input class="input-mono-token__field" type="text" value="ugk_7f3a29kd_x1pqz84mt0vn" spellcheck="false" autocomplete="off">
</label>''',
        css='''.input-mono-token { display: grid; gap: 6px; width: 240px; color: var(--fg, #111318); }
.input-mono-token__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-mono-token__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 13px; letter-spacing: .01em; text-overflow: ellipsis; transition: border-color .15s, background-color .15s; }
.input-mono-token__field::placeholder { color: var(--muted, #666e7b); }
.input-mono-token__field:hover { border-color: var(--muted, #666e7b); }
.input-mono-token__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); background: var(--bg, #fff); }
.input-mono-token__field::selection { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }''',
        note="Monospace keeps every character the same width so keys and hashes can be compared by eye; spellcheck is off so nothing gets red-underlined.",
    ),
    dict(
        id="code-boxes",
        name="Code boxes",
        family="Pattern",
        tags=["otp", "verification", "numeric"],
        wide=True,
        html='''<div class="input-code-boxes" role="group" aria-label="Verification code">
  <span class="input-code-boxes__text">Enter the 6-digit code we sent to your phone</span>
  <span class="input-code-boxes__row">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="4" aria-label="Digit 1" autocomplete="one-time-code">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="8" aria-label="Digit 2">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="2" aria-label="Digit 3">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 4">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 5">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 6">
  </span>
</div>''',
        css='''.input-code-boxes { display: grid; gap: 10px; color: var(--fg, #111318); }
.input-code-boxes__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-code-boxes__row { display: flex; min-width: 0; gap: 8px; }
.input-code-boxes__cell { box-sizing: border-box; width: 44px; min-width: 0; height: 48px; padding: 0; border: 1px solid transparent; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 20px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: center; caret-color: var(--accent, #2f62e8); transition: border-color .15s, background-color .15s; }
.input-code-boxes__cell:nth-child(3) { margin-right: 8px; }
.input-code-boxes__cell:hover { border-color: var(--line, #e5e7eb); }
.input-code-boxes__cell:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; background: var(--bg, #fff); }''',
        note="Six single-character cells in a labelled group, split 3 + 3. Moving focus to the next cell on input needs a few lines of JS; the look does not.",
    ),
    dict(
        id="pill-search",
        name="Pill search",
        family="Pattern",
        tags=["search", "pill", "shortcut"],
        html='''<label class="input-pill-search">
  ''' + _SEARCH + '''
  <input class="input-pill-search__field" type="search" placeholder="Search anything…" aria-label="Search" autocomplete="off">
  <kbd class="input-pill-search__kbd">⌘K</kbd>
</label>''',
        css='''.input-pill-search { position: relative; display: flex; align-items: center; width: 240px; height: 40px; padding: 0 8px 0 14px; box-sizing: border-box; border: 1px solid transparent; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); transition: border-color .15s, background-color .15s, box-shadow .15s; }
.input-pill-search:hover { border-color: var(--line, #e5e7eb); }
.input-pill-search:focus-within { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8); }
.input-pill-search svg { flex: none; }
.input-pill-search__field { flex: 1; min-width: 0; height: 100%; margin: 0 8px; padding: 0; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 14px; -webkit-appearance: none; appearance: none; }
.input-pill-search__field::placeholder { color: var(--muted, #666e7b); }
.input-pill-search__field::-webkit-search-decoration, .input-pill-search__field::-webkit-search-cancel-button { -webkit-appearance: none; }
.input-pill-search__field:focus-visible { outline: none; }
.input-pill-search__kbd { flex: none; padding: 2px 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--muted, #666e7b); font: inherit; font-size: 11px; font-weight: 500; line-height: 1.2; }
.input-pill-search:focus-within .input-pill-search__kbd { visibility: hidden; }''',
        note="Global search for a nav bar: the name comes from aria-label, the shortcut badge hides once the field is active.",
    )
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("input"):
    STYLES = list(STYLES) + _creative.CREATIVE["input"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("input"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["input"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
