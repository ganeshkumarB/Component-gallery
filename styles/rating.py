"""Ratings, covered end to end. The anatomy, the six looks, both kinds, sizes, every state and the edge cases live in
styles/_rating_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are. Every input is a radio group underneath: one tab stop, arrow keys, no script."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_rating_model", _P(__file__).with_name("_rating_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="rating",
    name="Rating",
    prefix="rate",
    blurb="Ratings covered end to end: six looks, an input and a read-only score, words for each point, No rating, three sizes, every state and the edge cases.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "rating", "stars", "feedback"],
         html=MODEL.render(L, dict(words_on=True), f"rating-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_STAR = '<svg class="rate-summary__star" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24">' + MODEL.SHAPES["star"] + "</svg>"


def _svg(cls, p, size=24):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')


def _group(c, legend):
    """Fieldset reset, a legend above, hidden radios and a focus ring on the option that holds one."""
    return (f".{c} {{ min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}\n"
            f".{c}__legend {{ float: inline-start; width: 100%; margin: 0 0 8px; padding: 0; font-size: 13px; font-weight: 600; line-height: 18px; }}\n"
            f".{c}__legend + * {{ clear: both; }}\n"
            f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}\n"
            f".{c}__option:has(.{c}__input:focus-visible) {{ {_FOCUS} }}")


_UP = '<path d="M7 10v11"/><path d="M15 5.9 14 10h5.8a2 2 0 0 1 2 2.3l-1.4 7A2 2 0 0 1 18.5 21H4a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1h2.8a2 2 0 0 0 1.8-1.1L12 2a3.1 3.1 0 0 1 3 3.9Z"/>'
_DOWN = '<path d="M17 14V3"/><path d="M9 18.1 10 14H4.2a2 2 0 0 1-2-2.3l1.4-7A2 2 0 0 1 5.5 3H20a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-2.8a2 2 0 0 0-1.8 1.1L12 22a3.1 3.1 0 0 1-3-3.9Z"/>'
_FACE = '<circle cx="12" cy="12" r="9.5"/><path d="M9 9.5h.01M15 9.5h.01"/>'
_MOUTHS = ["M8 17c1.5-2.2 6.5-2.2 8 0", "M8.5 16c1.5-1 5.5-1 7 0", "M8.5 15h7", "M8.5 14.5c1.5 1 5.5 1 7 0", "M7.5 14c1.5 2.8 7.5 2.8 9 0"]
_FEEL = ["Very unhappy", "Unhappy", "Neutral", "Happy", "Very happy"]
_BARS = [(5, 72), (4, 18), (3, 6), (2, 2), (1, 2)]

PATTERNS = [
    dict(
        id="summary",
        name="Review summary",
        family="Pattern",
        tags=["score", "reviews", "distribution", "bars"],
        html='''<div class="rate-summary">
  <div class="rate-summary__score">
    <span class="rate-summary__big" aria-hidden="true">4.6</span>
    <span class="rate-summary__meter" role="img" aria-label="Rated 4.6 out of 5"><span class="rate-summary__track">''' + _STAR * 5 + '''</span><span class="rate-summary__fill">''' + _STAR * 5 + '''</span></span>
    <a class="rate-summary__total" href="#reviews">1,284 reviews</a>
  </div>
  <ul class="rate-summary__bars">
''' + "\n".join(f'    <li class="rate-summary__row"><span class="rate-summary__label">{n} {"star" if n == 1 else "stars"}</span><span class="rate-summary__bar" aria-hidden="true"><span class="rate-summary__part" style="--_p: {p}%"></span></span><span class="rate-summary__pct">{p}%</span></li>' for n, p in _BARS) + '''
  </ul>
</div>''',
        css=f'''.rate-summary {{ display: flex; flex-wrap: wrap; align-items: center; gap: 16px 24px; width: 420px; max-width: 100%; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.rate-summary__score {{ display: grid; justify-items: start; gap: 4px; }}
.rate-summary__big {{ font-size: 40px; font-weight: 700; line-height: 44px; font-variant-numeric: tabular-nums; }}
.rate-summary__meter {{ position: relative; display: inline-flex; }}
.rate-summary__track, .rate-summary__fill {{ display: flex; }}
.rate-summary__fill {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 92%; overflow: hidden; }}
.rate-summary__star {{ flex: none; padding: 1px; fill: transparent; stroke: var(--muted, #666e7b); stroke-width: 1.5; stroke-linejoin: round; }}
.rate-summary__fill .rate-summary__star {{ fill: light-dark(#d97706, #fbbf24); stroke: light-dark(#d97706, #fbbf24); }}
.rate-summary__total {{ color: var(--muted, #666e7b); text-decoration: underline; text-underline-offset: 2px; }}
.rate-summary__total:hover {{ color: var(--fg, #111318); }}
.rate-summary__total:focus-visible {{ {_FOCUS} border-radius: 2px; }}
.rate-summary__bars {{ display: grid; flex: 1 1 200px; gap: 6px; margin: 0; padding: 0; list-style: none; }}
.rate-summary__row {{ display: grid; grid-template-columns: 4.5em 1fr 3em; align-items: center; gap: 10px; }}
.rate-summary__label {{ white-space: nowrap; }}
.rate-summary__bar {{ height: 8px; border-radius: 999px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); overflow: hidden; }}
.rate-summary__part {{ display: block; width: var(--_p); height: 100%; border-radius: inherit; background: light-dark(#d97706, #fbbf24); }}
.rate-summary__pct {{ color: var(--muted, #666e7b); text-align: end; font-variant-numeric: tabular-nums; }}
@media (forced-colors: active) {{ .rate-summary__star {{ forced-color-adjust: none; fill: Canvas; stroke: CanvasText; }} .rate-summary__fill .rate-summary__star, .rate-summary__part {{ forced-color-adjust: none; fill: Highlight; stroke: Highlight; background: Highlight; }} .rate-summary__bar {{ border: 1px solid CanvasText; }} }}''',
        note="The average, its stars (one image named “Rated 4.6 out of 5”), the count and how the ratings spread. Each bar row reads as text, “5 stars 72%”, so the chart needs no extra description.",
    ),
    dict(
        id="thumbs",
        name="Thumbs",
        family="Pattern",
        tags=["helpful", "binary", "feedback", "docs"],
        html='''<fieldset class="rate-thumbs">
  <legend class="rate-thumbs__legend">Was this page helpful?</legend>
  <div class="rate-thumbs__row">
    <label class="rate-thumbs__option"><input class="rate-thumbs__input" type="radio" name="rate-thumbs" value="yes">''' + _svg("rate-thumbs__icon", _UP, 18) + '''<span>Yes</span></label>
    <label class="rate-thumbs__option"><input class="rate-thumbs__input" type="radio" name="rate-thumbs" value="no">''' + _svg("rate-thumbs__icon", _DOWN, 18) + '''<span>No</span></label>
  </div>
</fieldset>''',
        css=_group("rate-thumbs", True) + '''
.rate-thumbs__row { display: flex; gap: 8px; }
.rate-thumbs__option { position: relative; display: inline-flex; align-items: center; gap: 6px; min-height: 36px; padding: 0 14px 0 12px; box-sizing: border-box; border: 1px solid var(--muted, #666e7b); border-radius: 999px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }
.rate-thumbs__option:dir(rtl) { padding: 0 12px 0 14px; }
.rate-thumbs__icon { flex: none; }
.rate-thumbs__option:hover { background: var(--bg-2, #f4f5f7); }
.rate-thumbs__option:has(.rate-thumbs__input:checked) { border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }
.rate-thumbs__option:has(.rate-thumbs__input:checked) .rate-thumbs__icon { fill: currentColor; fill-opacity: .25; }
@media (prefers-reduced-motion: reduce) { .rate-thumbs__option { transition: none; } }
@media (forced-colors: active) { .rate-thumbs__option:has(.rate-thumbs__input:checked) { forced-color-adjust: none; border-color: Highlight; background: Highlight; color: HighlightText; } }''',
        note="Yes or No for a help article or an AI answer: two radios with words beside the thumbs, so the choice is clear without the icons. Follow a No with one optional question about what was missing.",
    ),
    dict(
        id="faces",
        name="Faces",
        family="Pattern",
        tags=["csat", "emoji", "satisfaction", "survey"],
        html='''<fieldset class="rate-faces">
  <legend class="rate-faces__legend">How satisfied are you with support?</legend>
  <div class="rate-faces__row">
''' + "\n".join(f'    <label class="rate-faces__option"><input class="rate-faces__input" type="radio" name="rate-faces" value="{i + 1}"{" checked" if i == 3 else ""}>{_svg("rate-faces__face", _FACE + f"<path d=\"{d}\"/>", 32)}<span class="rate-faces__text">{t}</span></label>' for i, (d, t) in enumerate(zip(_MOUTHS, _FEEL))) + '''
  </div>
</fieldset>''',
        css=_group("rate-faces", True) + f'''
.rate-faces__row {{ display: flex; gap: 4px; }}
.rate-faces__option {{ position: relative; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 50%; color: var(--muted, #666e7b); cursor: pointer; transition: color .15s, background-color .15s, scale .15s; }}
.rate-faces__text {{ {_HIDE} }}
.rate-faces__face {{ flex: none; }}
.rate-faces__option:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.rate-faces__option:has(.rate-faces__input:checked) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 14%, transparent); color: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); scale: 1.08; }}
.rate-faces__option:has(.rate-faces__input:checked) .rate-faces__face {{ stroke-width: 2.4; }}
@media (prefers-reduced-motion: reduce) {{ .rate-faces__option {{ transition: none; }} .rate-faces__option:has(.rate-faces__input:checked) {{ scale: none; }} }}
@media (forced-colors: active) {{ .rate-faces__option {{ forced-color-adjust: none; color: CanvasText; }} .rate-faces__option:has(.rate-faces__input:checked) {{ background: Highlight; color: HighlightText; }} }}''',
        note="Five faces from very unhappy to very happy for a satisfaction survey (CSAT). Each face has its word as hidden text, read as “Happy, 4 of 5”; the chosen face fills with the accent and grows a little.",
    ),
    dict(
        id="nps",
        name="0 to 10",
        family="Pattern",
        tags=["nps", "survey", "scale", "recommend"],
        html='''<fieldset class="rate-nps">
  <legend class="rate-nps__legend">How likely are you to recommend us to a friend?</legend>
  <div class="rate-nps__row">
''' + "\n".join(f'    <label class="rate-nps__option"><input class="rate-nps__input" type="radio" name="rate-nps" value="{n}"{" checked" if n == 8 else ""}><span>{n}</span></label>' for n in range(11)) + '''
  </div>
  <p class="rate-nps__ends" aria-hidden="true"><span>Not likely</span><span>Very likely</span></p>
</fieldset>''',
        css=_group("rate-nps", True) + '''
.rate-nps { width: 440px; max-width: 100%; }
.rate-nps__row { display: grid; grid-template-columns: repeat(11, minmax(24px, 1fr)); gap: 4px; }
.rate-nps__option { position: relative; display: grid; place-items: center; min-height: 36px; box-sizing: border-box; border: 1px solid var(--muted, #666e7b); border-radius: 6px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, color .15s; }
.rate-nps__option:hover { background: var(--bg-2, #f4f5f7); }
.rate-nps__option:has(.rate-nps__input:checked) { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.rate-nps__ends { display: flex; justify-content: space-between; margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; }
@media (prefers-reduced-motion: reduce) { .rate-nps__option { transition: none; } }
@media (forced-colors: active) { .rate-nps__option:has(.rate-nps__input:checked) { forced-color-adjust: none; background: Highlight; color: HighlightText; } }''',
        note="The Net Promoter question: eleven numbered radios from 0 to 10 in one group, with the end labels under them. The numbers are the names, so they stay at least 24px wide and wrap on a phone rather than shrink.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
