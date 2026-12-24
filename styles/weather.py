"""Weather widgets, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_weather_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: an <article> named by its place, times in <time>, the days as a table and the hours as a list. Every place,
event and number in the samples is invented; the real ones come from the product's own weather service."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_weather_model", _P(__file__).with_name("_weather_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a week or six hours need more than a tile
    slug="weather",
    name="Weather widgets",
    short="Weather",
    prefix="wx",
    blurb="The weather in one place: temperature, condition in words, high and low, the hours or days ahead.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "weather", "forecast", "temperature"],
         html=MODEL.render(L, {}, f"wx-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_CARD = ("--_k: var(--density, 1); container-type: inline-size; position: relative; display: grid; grid-template-columns: minmax(0, 1fr); box-sizing: border-box; width: 520px; max-width: 100%; margin: 0; padding: calc(20px * var(--_k)); "
         "border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background-color: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; font-variant-numeric: tabular-nums; text-align: start;")
_TITLE = "margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere;"
_SUB = "margin: 0; color: var(--muted, #666e7b); font-size: 13px;"
_FOOT = "display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; margin-block-start: calc(12px * var(--_k));"
_TICK = '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>'
_STOP = '<path d="M8.3 3h7.4L21 8.3v7.4L15.7 21H8.3L3 15.7V8.3z"/><path d="m9 9 6 6M15 9l-6 6"/>'


def _ico(c, path):
    return MODEL.ICO.replace("{c}", c).replace("{p}", MODEL.ICONS.get(path, path))


def _press(c, part, forced=""):
    """The button rules the patterns share: an outlined button, hover, press, focus, touch size, motion, high contrast."""
    b = f".{c}__{part}"
    return f'''{b} {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: max(36px, calc(36px * var(--_k))); padding: 0 14px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background-color: transparent; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s, border-color .15s; }}
{b}:hover {{ border-color: var(--fg, #111318); background-color: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }}
{b}:active {{ background-color: color-mix(in srgb, var(--fg, #111318) 14%, transparent); }}
{b}:focus-visible {{ {_RING} }}
@media (pointer: coarse) {{ {b} {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ {b} {{ transition: none; }} }}
@media (forced-colors: active) {{ {b}:focus-visible {{ outline-color: Highlight; }} {forced} }}'''


def _links(c, part):
    """The link rules the patterns share: underlined text, 36px tall, 44px on touch."""
    a = f".{c}__{part}"
    return f'''{a} {{ display: inline-flex; align-items: center; min-height: 36px; border-radius: 4px; color: var(--fg, #111318); font-weight: 600; text-decoration: underline; text-decoration-color: color-mix(in srgb, var(--fg, #111318) 40%, transparent); text-decoration-thickness: 1px; text-underline-offset: 3px; transition: text-decoration-color .15s; }}
{a}:hover {{ text-decoration-color: currentColor; }}
{a}:active {{ color: var(--accent, #2f62e8); }}
{a}:focus-visible {{ {_RING} }}
@media (pointer: coarse) {{ {a} {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ {a} {{ transition: none; }} }}'''


# ------------------------------------------------------------------ patterns
c = "wx-trip"
_STOPS = [("Port Linden", "2027-06-18", "Fri 18", "2027-06-19", "Sat 19 Jun", "partly", "Sunny spells", 10, 23, 11),
          ("Sant Aurel", "2027-06-20", "Sun 20", "2027-06-21", "Mon 21 Jun", "storm", "Storms", 80, 29, 19),
          ("Vestre Fjell", "2027-06-22", "Tue 22", "2027-06-24", "Thu 24 Jun", "cloud", "Cloudy", 20, 12, 4)]
PATTERNS = [dict(
    id="trip",
    name="Trip forecast",
    family="Pattern",
    tags=["trip", "travel", "cities", "itinerary"],
    html=f'''<article class="{c}">
  <h3 class="{c}__title">Three stops, six nights</h3>
  <p class="{c}__sub">Highs and lows for the days you are there</p>
  <ol class="{c}__stops" role="list">
''' + "\n".join(f'''    <li class="{c}__stop">
      <div class="{c}__where"><h4 class="{c}__city"><a class="{c}__link" href="#">{p}</a></h4><p class="{c}__dates"><time datetime="{a}">{at}</time> to <time datetime="{b}">{bt}</time></p></div>
      <p class="{c}__word">{_ico(c, i)}<span>{w} <span class="{c}__rain">{r}% rain</span></span></p>
      <p class="{c}__temps"><span>High <b class="{c}__deg">{h}°</b></span> <span>Low <b class="{c}__deg">{lo}°</b></span></p>
    </li>''' for p, a, at, b, bt, i, w, r, h, lo in _STOPS) + f'''
  </ol>
  <p class="{c}__sub">Updated <time datetime="2027-06-17T09:40+01:00">Thu 17 Jun, 09:40</time>. Degrees Celsius.</p>
</article>''',
    css=f'''.{c} {{ {_CARD} }}
.{c}__title {{ {_TITLE} }}
.{c}__sub {{ {_SUB} }}
.{c}__stops {{ margin: calc(10px * var(--_k)) 0; padding: 0; list-style: none; }}
.{c}__stop {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(4px * var(--_k)) 16px; padding-block: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }}
.{c}__city {{ margin: 0; font-size: 15px; font-weight: 600; overflow-wrap: anywhere; }}
.{c}__dates {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__word {{ display: flex; align-items: center; gap: 10px; margin: 0; font-weight: 600; }}
.{c}__ico {{ flex: none; }}
.{c}__rain {{ display: block; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}
.{c}__temps {{ display: flex; gap: 0 16px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__deg {{ color: var(--fg, #111318); font-size: 15px; font-weight: 600; }}
{_links(c, "link")}
@container (min-width: 400px) {{ .{c}__stop {{ grid-template-columns: minmax(0, 5fr) minmax(0, 4fr) auto; align-items: center; }} .{c}__temps {{ display: grid; justify-items: end; }} }}
@media (forced-colors: active) {{ .{c}__link:focus-visible {{ outline-color: Highlight; }} }}''',
    note="One line per stop, in the order of the trip: the place and the dates you are there, the weather in words with the chance of rain, and the high and low for those days only. Each place is a link to its own forecast. On a narrow card a stop becomes three short lines.",
)]

c = "wx-site"
_SLOTS = [("08:00", 28, "0", "go", "Go"), ("10:00", 36, "0", "go", "Go"), ("12:00", 47, "0.5", "care", "Take care"), ("14:00", 58, "2", "stop", "Stop"), ("16:00", 62, "3", "stop", "Stop")]
_CALL = dict(go=_TICK, care="alert", stop=_STOP)
PATTERNS.append(dict(
    id="site",
    name="Site day",
    family="Pattern",
    tags=["site", "wind", "safety", "decision"],
    html=f'''<article class="{c}">
  <p class="{c}__sub">North yard · <time datetime="2027-06-18">Fri 18 Jun 2027</time></p>
  <h3 class="{c}__title">Crane work until 14:00, with care from 12:00</h3>
  <table class="{c}__table">
    <caption class="{c}__sr">Go or no-go by time, North yard, Fri 18 Jun 2027</caption>
    <thead><tr><th class="{c}__col" scope="col">From</th><th class="{c}__col {c}__col--num" scope="col">Gusts, km/h</th><th class="{c}__col {c}__col--num" scope="col">Rain, mm/h</th><th class="{c}__col" scope="col">Crane work</th></tr></thead>
    <tbody>
''' + "\n".join(f'      <tr><th class="{c}__from" scope="row"><time datetime="{t}">{t}</time></th><td class="{c}__cell {c}__cell--num">{g}</td><td class="{c}__cell {c}__cell--num">{r}</td>'
                 f'<td class="{c}__cell"><span class="{c}__call {c}__call--{k}">{_ico(c, _CALL[k])}{w}</span></td></tr>' for t, g, r, k, w in _SLOTS) + f'''
    </tbody>
  </table>
  <p class="{c}__sub">Take care from 40 km/h, stop at 50 km/h: the site's own limits.</p>
  <div class="{c}__foot"><p class="{c}__sub">Updated <time datetime="2027-06-18T06:30+01:00">06:30</time></p><button class="{c}__btn" type="button">Refresh</button></div>
</article>''',
    css=f'''.{c} {{ {_CARD} gap: calc(4px * var(--_k)); }}
.{c}__title {{ {_TITLE} }}
.{c}__sub {{ {_SUB} }}
.{c}__table {{ inline-size: 100%; margin-block: calc(12px * var(--_k)) calc(8px * var(--_k)); border-collapse: collapse; }}
.{c}__col {{ padding-block: 0 calc(6px * var(--_k)); padding-inline: 0 12px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 16px; text-align: start; vertical-align: bottom; }}
.{c}__from, .{c}__cell {{ padding-block: calc(9px * var(--_k)); padding-inline: 0 12px; border-block-start: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: start; }}
.{c}__from {{ font-weight: 600; }}
.{c}__col--num, .{c}__cell--num {{ padding-inline-end: 20px; text-align: end; }}
.{c}__col:last-child, .{c}__cell:last-child {{ inline-size: 32%; padding-inline-end: 0; }}
.{c}__call {{ display: flex; align-items: center; gap: 8px; font-weight: 600; }}
.{c}__ico {{ flex: none; }}
.{c}__call--go .{c}__ico {{ color: var(--success, #067647); }}
.{c}__call--care .{c}__ico {{ color: var(--warning, #b54708); }}
.{c}__call--stop {{ color: var(--danger, #b42318); font-weight: 700; }}
.{c}__foot {{ {_FOOT} }}
.{c}__sr {{ {MODEL._HIDE} }}
@container (max-width: 300px) {{ .{c}__col, .{c}__from, .{c}__cell {{ padding-inline-end: 8px; }} }}
{_press(c, "btn", f".{c}__call--stop {{ text-decoration: underline; text-underline-offset: 3px; }}")}''',
    note="The decision comes first, as a sentence; the table under it shows why. Each time has its gusts, its rain and one of three calls, and each call is a word with an icon of its own shape. The limits are written under the table because they belong to the site: compare them with your forecast in code, never by eye.",
))

c = "wx-rain"
_MM = [2, 2, 2, 14, 24, 40, 56, 44, 30, 16, 2, 2]   # bar heights in px, five minutes each; 2 is dry
PATTERNS.append(dict(
    id="rain",
    name="Rain next hour",
    family="Pattern",
    tags=["rain", "hour", "now", "commute"],
    html=f'''<article class="{c}">
  <p class="{c}__sub">Port Linden, next hour</p>
  <h3 class="{c}__title">Rain from <time datetime="10:15">10:15</time> to <time datetime="10:50">10:50</time></h3>
  <p class="{c}__sub">Heaviest at <time datetime="10:30">10:30</time>, moderate. Dry after that.</p>
  <div class="{c}__chart" aria-hidden="true">
    <div class="{c}__bars">{"".join(f'<span class="{c}__bar{f" {c}__bar--dry" if h == 2 else ""}" style="--_h: {h}"></span>' for h in _MM)}</div>
    <p class="{c}__scale"><span>10:00</span><span>10:30</span><span>11:00</span></p>
  </div>
  <div class="{c}__foot"><p class="{c}__sub">Updated <time datetime="2027-06-17T10:00+01:00">10:00</time></p><a class="{c}__link" href="#">All hours today</a></div>
</article>''',
    css=f'''.{c} {{ {_CARD} gap: calc(4px * var(--_k)); width: 400px; }}
.{c}__title {{ {_TITLE} font-size: 24px; line-height: 30px; letter-spacing: -.02em; }}
.{c}__sub {{ {_SUB} }}
.{c}__chart {{ margin-block-start: calc(20px * var(--_k)); }}
.{c}__bars {{ display: flex; align-items: flex-end; gap: 4px; block-size: 56px; }}
.{c}__bar {{ flex: 1 1 0; min-inline-size: 0; block-size: calc(var(--_h) * 1px); border-radius: 3px 3px 0 0; background-color: var(--accent, #2f62e8); }}
.{c}__bar--dry {{ border-radius: 0; background-color: color-mix(in srgb, var(--fg, #111318) 30%, transparent); }}
.{c}__scale {{ display: flex; justify-content: space-between; margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
.{c}__foot {{ {_FOOT} margin-block-start: calc(8px * var(--_k)); }}
{_links(c, "link")}
@media (forced-colors: active) {{ .{c}__bar {{ background-color: CanvasText; }} .{c}__bar--dry {{ background-color: GrayText; }} .{c}__link:focus-visible {{ outline-color: Highlight; }} }}''',
    note="The answer is the heading: when it starts and when it stops. The line under it says when it is heaviest and how heavy, in a word. The bars are five minutes each and only repeat what the sentences say, so they are hidden from screen readers. For a dry hour, write “No rain before 11:00” and leave the bars out.",
))

c = "wx-event"
_MOMENTS = [("16:00", "Gates open", "sun", "Sunny", 24, 0), ("19:30", "Main stage", "partly", "Sunny spells", 20, 20), ("23:00", "Last ferry", "rain", "Light rain", 14, 70)]
PATTERNS.append(dict(
    id="event",
    name="Event day",
    family="Pattern",
    tags=["event", "festival", "plan", "day"],
    html=f'''<article class="{c}">
  <p class="{c}__sub"><time datetime="2027-06-19">Sat 19 Jun 2027</time> · Saltmarsh Fields</p>
  <h3 class="{c}__title">Bring a coat for the last ferry</h3>
  <ol class="{c}__day" role="list">
''' + "\n".join(f'    <li class="{c}__moment"><h4 class="{c}__name"><time class="{c}__at" datetime="{t}">{t}</time> {n}</h4><p class="{c}__temp">{d}°</p>'
                 f'<p class="{c}__word">{_ico(c, i)}<span>{w}</span></p><p class="{c}__sub">{r}% rain</p></li>' for t, n, i, w, d, r in _MOMENTS) + f'''
  </ol>
  <div class="{c}__foot"><p class="{c}__sub">Updated <time datetime="2027-06-17T09:40+01:00">Thu 17 Jun, 09:40</time>. Degrees Celsius.</p><button class="{c}__btn" type="button">Refresh</button></div>
</article>''',
    css=f'''.{c} {{ {_CARD} gap: calc(4px * var(--_k)); }}
.{c}__title {{ {_TITLE} }}
.{c}__sub {{ {_SUB} }}
.{c}__day {{ display: grid; margin: calc(12px * var(--_k)) 0 0; padding: 0; list-style: none; }}
.{c}__moment {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; align-content: start; gap: calc(4px * var(--_k)) 16px; min-width: 0; padding-block: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }}
.{c}__name {{ margin: 0; font-size: 14px; font-weight: 600; overflow-wrap: anywhere; }}
.{c}__at {{ display: block; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}
.{c}__temp {{ margin: 0; font-size: 32px; font-weight: 500; line-height: 40px; letter-spacing: -.02em; }}
.{c}__word {{ display: flex; align-items: center; gap: 8px; margin: 0; }}
.{c}__ico {{ flex: none; }}
.{c}__foot {{ {_FOOT} }}
@container (min-width: 420px) {{ .{c}__day {{ grid-template-columns: repeat(3, minmax(0, 1fr)); column-gap: 20px; }} .{c}__moment {{ grid-template-columns: minmax(0, 1fr); border-block-start: 2px solid var(--fg, #111318); }} }}
{_press(c, "btn")}''',
    note="Three moments that matter to a guest instead of twenty-four hours: arriving, the main part and going home. Each has its time, its name, the temperature, the weather in words and the chance of rain. The heading is the one thing to do about it, written by the organiser. In a narrow card the moments are rows.",
))
del c

STYLES = LOOK_STYLES + PATTERNS
