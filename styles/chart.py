"""Charts, covered end to end. The anatomy, the six looks, the five kinds, every state and the edge cases live in
styles/_chart_model.py; tools/build.py renders them into the complete component page. STYLES keeps one chart per look
(for counts and styles.css) plus the patterns below. The first four patterns are drawn by the same renderer with a skin
and one or two parts of their own, then keep only the CSS they use; the last two are hand-built."""
import importlib.util as _u
import re as _re
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_chart_model", _P(__file__).with_name("_chart_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="chart",
    name="Charts",
    short="Chart",
    prefix="chart",
    blurb="Columns, lines, bars and rings that read their numbers from a real table.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "graph", "column", "line", "donut", "dashboard"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
_BYSCRIPT = {"tip", "toggle"}   # parts charts.js adds


def _trim(css, html, kind):
    """Only the rules this pattern's own HTML uses: parts it doesn't have and kinds it isn't are left out."""
    has = set(_re.findall(r"chart-[a-z]+__([a-z]+)", html)) | _BYSCRIPT
    if "__legend" not in html:
        has -= {"toggle"}
    def keep(rule):
        parts = set(_re.findall(r"chart-[a-z]+__([a-z]+)", rule.split("{")[0] if not rule.startswith("@") else ""))
        other = [k for k in _re.findall(r'^[^{]*\[data-kind="(\w+)"\]', rule) if k != kind and ":not(" not in rule.split("{")[0]]
        return parts <= has and not other and not (kind in ("bars", "donut") and ':not([data-kind="bars"]' in rule.split("{")[0])
    out = []
    for line in css.split("\n"):
        kept = [r for r in _re.split(r"(?<=\})  (?=[.@])", line) if keep(r)]
        if kept:
            out.append("  ".join(kept))
    return "\n".join(out)


def _pattern(id, name, m, rules, note, tags, edit=None, wide=True):
    look = dict(id=id, rules=rules)
    html = MODEL.render(look, m, f"chart-{id}")
    if edit:
        html = edit(html, f"chart-{id}")
    return dict(id=id, name=name, family="Pattern", wide=wide, tags=["pattern"] + tags, html=html, note=note,
                css=_trim(MODEL.look_css(look), html, m.get("kind", "columns")))


_CARD = "padding: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"

# 1. A trend whose period can be switched
_DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_DAYF = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_WK = [1240, 1385, 1302, 1510, 1688, 1120, 1045]
_MO = [1180, 1220, 1304, 1275, 1390, 1010, 960, 1240, 1310, 1352, 1420, 1498, 1090, 1005, 1290, 1366, 1401, 1477, 1540, 1132, 1068, 1330, 1418, 1465, 1522, 1611, 1175, 1092, 1385, 1688]
_YR = [28400, 27100, 30900, 31800, 33200, 32600, 30100, 29400, 34800, 36900, 38200, 40100]
_MN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_MNF = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _ranges(html, c):
    opts = [("7 days", "Last 7 days", _DAYF, _DAY, _WK, "↑ 8%", "up 8% on the week before", True),
            ("30 days", "1 to 30 June", [f"{d} June" for d in range(1, 31)], [f"{d} Jun" for d in range(1, 31)], _MO, "↑ 5%", "up 5% on the month before", False),
            ("12 months", "January to December", _MNF, _MN, _YR, "↓ 2%", "down 2% on the year before", False)]
    b = "\n".join(f'    <button class="{c}__range" type="button" aria-pressed="{"true" if on else "false"}" data-sub="{sub}" data-full="{"|".join(full)}" data-labels="{"|".join(lab)}" data-v="{"|".join(map(str, v))}" data-change="{ch}" data-said="{said}">{t}</button>'
                  for t, sub, full, lab, v, ch, said, on in opts)
    return html.replace("  </figcaption>\n", f'  </figcaption>\n  <div class="{c}__ranges" role="group" aria-label="Period">\n{b}\n  </div>\n', 1)


PATTERNS = [
    _pattern("trend", "Trend by period", dict(kind="line", title="Visitors", sub="Last 7 days", unit="Visitors", when="Day", labels=_DAY, full=_DAYF, series=[["Visitors", _WK]], change="↑ 8%", change_label="up 8% on the week before"), [
        ".{c} { --_h: 220px; width: 600px; max-width: 100%; " + _CARD + " }",
        ".{c}__head { grid-template-columns: minmax(0, 1fr); }  .{c}__title { color: var(--_muted); font-size: 14px; font-weight: 500; }  .{c}__total { grid-area: auto; font-size: 36px; line-height: 42px; }  .{c}__sub { font-size: 13px; }",
        ".{c}__ranges { display: flex; gap: 2px; width: fit-content; margin-block-start: 16px; padding: 3px; border-radius: 10px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__range { min-height: 36px; padding: 0 12px; border: 0; border-radius: 8px; background: none; color: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--fg, #111318)); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }  .{c}__range:hover { color: var(--fg, #111318); }  .{c}__range:focus-visible { " + _RING + " }",
        ".{c}__range[aria-pressed=\"true\"] { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__line { stroke-width: 2.5; }  .{c}__fill { opacity: .14; }",
        "@media (forced-colors: active) { .{c}__range { border: 1px solid ButtonText; } .{c}__range[aria-pressed=\"true\"] { background: Highlight; color: HighlightText; forced-color-adjust: none; } }"],
        "One line, its total and three periods. Switching keeps the height, so nothing below it moves.", ["line", "range", "analytics"], _ranges),
    _pattern("ring", "Ring with its parts", dict(kind="donut", title="Where orders come from", parts_sub="January to June", more="Show the numbers"), [
        ".{c} { --_h: 200px; width: 520px; max-width: 100%; " + _CARD + " }",
        ".{c}__slice { stroke-width: 3.4; }  .{c}__key { transition: opacity .15s; }",
        ".{c}[data-kind=\"donut\"] .{c}__plot { gap: 16px 28px; }  .{c}__mid b { font-size: 32px; line-height: 36px; }",
        ".{c}[data-kind=\"donut\"] .{c}__key { min-height: 40px; border-block-start: 1px solid var(--_grid); }  .{c}[data-kind=\"donut\"] .{c}__key:first-child { border: 0; }  .{c}__share { color: var(--_fg); font-weight: 600; }"],
        "Point at a slice or a name and the middle shows its number. Four parts at most.", ["donut", "share", "pie", "ring"]),
    _pattern("rank", "Top pages", dict(kind="bars", title="Top pages", parts_sub="Last 30 days", unit="Views", part="Page", total_on=False, parts=[["Pricing", 8420], ["How it works", 6180], ["Customer stories", 4310], ["Help centre", 2960], ["Careers", 1240]]), [
        ".{c} { --_h: auto; width: 460px; max-width: 100%; " + _CARD + " }",
        # the bar lies behind its own row, so the name and the value read as one line
        ".{c}[data-kind=\"bars\"] .{c}__area { grid-template-columns: minmax(0, 1fr) auto; gap: 6px 0; }  .{c}__row { position: relative; isolation: isolate; min-height: 40px; padding-inline: 12px; border-radius: 8px; }  .{c}__row:hover { background: var(--_on); }",
        ".{c}__track { position: absolute; inset: 0; z-index: -1; height: auto; }  .{c}[data-kind=\"bars\"] .{c}__bar { border-radius: 8px; background: color-mix(in srgb, var(--_c) 14%, var(--bg, #ffffff)); }",
        ".{c}__name { font-weight: 500; }"],
        "The bar lies behind its own row, so a long name has the whole width. For the top five of anything.", ["bars", "ranking", "list"]),
    _pattern("goal", "Against a goal", dict(one=True, title="Sales calls", sub="Goal: 40 a week", unit="Calls", when="Week", change="", total_on=False, values_on=True, labels=["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8"], full=[f"Week {i}" for i in range(1, 9)], series=[["Calls", [28, 34, 41, 37, 46, 52, 39, 48]]]), [
        ".{c} { --_h: 200px; --_bw: 34px; --_br: 8px; --_grid: transparent; width: 520px; max-width: 100%; " + _CARD + " }",
        ".{c}__axis { display: none; }  .{c}__plot { padding-block-start: 12px; }",
        ".{c}__bar { background: color-mix(in srgb, var(--_c) 30%, var(--bg, #ffffff)); }  .{c}__bar--met { background: var(--_c); }",
        ".{c}__goal { position: absolute; inset-inline: 0; bottom: calc(var(--_v) * 1%); z-index: 1; border-block-start: 1.5px dashed color-mix(in srgb, var(--fg, #111318) 55%, transparent); }  .{c}__goal span { position: absolute; inset-inline-end: 0; bottom: 4px; padding-inline: 4px; border-radius: 4px; background: var(--bg, #ffffff); font-size: 12px; font-weight: 600; line-height: 16px; }",
        ".{c}__area { padding-inline-end: 52px; }",
        "@media (forced-colors: active) { .{c}__bar { background: Canvas; border: 1px solid CanvasText; } .{c}__bar--met { background: Highlight; } }"],
        "Weeks that reach the goal are solid, the rest are pale, and the number is on every bar. The goal line carries its own name.", ["goal", "target", "columns", "sales"],
        lambda h, c: _re.sub(r'(__bar)(" style="--_v: (\d+))', lambda m: m.group(1) + (f' {c}__bar--met' if int(m.group(3)) >= 66 else "") + m.group(2), h)
        .replace(f'<div class="{c}__area" aria-hidden="true">', f'<div class="{c}__area" aria-hidden="true">\n      <div class="{c}__goal" data-v="40" style="--_v: 66.67"><span>Goal 40</span></div>', 1)),
]

# 5. Four small charts: one line each, the newest value beside it
c = "chart-small"
_SMALL = [("Sign-ups", "1,284", "↑ 9%", "up 9%", 1, [820, 870, 860, 940, 1010, 990, 1080, 1120, 1110, 1190, 1230, 1284]),
          ("Active teams", "342", "↑ 4%", "up 4%", 1, [301, 305, 312, 309, 316, 320, 318, 325, 329, 333, 338, 342]),
          ("Refunds", "18", "↓ 25%", "down 25%, which is good", 1, [31, 29, 33, 27, 28, 24, 26, 25, 22, 21, 24, 18]),
          ("Reply time", "3.2 h", "↑ 12%", "up 12%, which is slower", 0, [24, 23, 25, 24, 26, 25, 27, 28, 27, 29, 29, 32])]


def _spark(v):
    lo, hi = min(v), max(v)
    pts = [(round(i * 116 / (len(v) - 1) + 2, 1), round(30 - (x - lo) * 26 / (hi - lo), 1)) for i, x in enumerate(v)]
    return " ".join(f"{x:g},{y:g}" for x, y in pts), pts[-1]


def _row(n, val, ch, said, good, v):
    pts, (x, y) = _spark(v)
    return f'''  <li class="{c}__row">
    <a class="{c}__name" href="#">{n}</a>
    <svg class="{c}__spark" viewBox="0 0 120 32" role="img" aria-label="Last 12 weeks: from {v[0]} to {v[-1]}"><polyline class="{c}__line" points="{pts}"/><circle class="{c}__end" cx="{x:g}" cy="{y:g}" r="3.5"/></svg>
    <span class="{c}__value">{val}</span>
    <span class="{c}__change{"" if good else f" {c}__change--bad"}" role="img" aria-label="{said}">{ch}</span>
  </li>'''.replace("from 24 to 32", "from 2.4 to 3.2 hours")


PATTERNS.append(dict(
    id="small", name="Small charts", family="Pattern", wide=True, tags=["pattern", "sparkline", "metrics", "list"],
    html=f'<ul class="{c}" aria-label="This week">\n' + "\n".join(_row(*x) for x in _SMALL) + "\n</ul>",
    css="\n".join([
        f".{c} {{ container-type: inline-size; box-sizing: border-box; width: 520px; max-width: 100%; margin: 0; padding: 8px 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); color: var(--fg, #111318); font-size: 14px; line-height: 20px; list-style: none; }}",
        f".{c}__row {{ position: relative; display: grid; grid-template-columns: minmax(0, 1fr) 120px 64px 52px; align-items: center; gap: 0 16px; min-height: 64px; border-block-start: 1px solid var(--line, #e5e7eb); }}  .{c}__row:first-child {{ border: 0; }}",
        f".{c}__name {{ justify-self: start; color: inherit; font-weight: 500; text-decoration: none; }}  .{c}__name::after {{ content: \"\"; position: absolute; inset: 4px -12px; border-radius: 12px; transition: background-color .15s; }}  .{c}__row:hover .{c}__name::after {{ background: color-mix(in srgb, var(--fg, #111318) 4%, transparent); }}  .{c}__name:focus-visible {{ outline: 0; }}  .{c}__name:focus-visible::after {{ outline: 2px solid var(--accent, #2f62e8); }}  .{c}__value {{ font-size: 17px; font-weight: 650; letter-spacing: -.01em; text-align: end; font-variant-numeric: tabular-nums; }}",
        f".{c}__spark {{ display: block; width: 120px; height: 32px; overflow: visible; }}  .{c}:dir(rtl) .{c}__spark {{ transform: scaleX(-1); }}",
        # the past is grey, today is the colour: the eye lands on the newest value
        f".{c}__line {{ fill: none; stroke: color-mix(in srgb, var(--muted, #666e7b) 60%, var(--bg, #ffffff)); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }}  .{c}__end {{ fill: var(--accent, #2f62e8); stroke: var(--bg, #ffffff); stroke-width: 2; paint-order: stroke; }}",
        f".{c}__change {{ --_st: var(--success, #067647); justify-self: end; padding: 2px 9px; border-radius: 999px; background: color-mix(in srgb, var(--_st) 12%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--_st) 80%, var(--fg, #111318)); font-size: 12.5px; font-weight: 600; line-height: 18px; font-variant-numeric: tabular-nums; white-space: nowrap; }}  .{c}__change--bad {{ --_st: var(--danger, #b42318); }}",
        f"@container (max-width: 399px) {{ .{c}__row {{ grid-template-columns: minmax(0, 1fr) auto auto; gap: 4px 12px; padding-block: 14px; }} .{c}__spark {{ grid-row: 2; grid-column: 1 / -1; width: 100%; }} }}",
        f"@media (forced-colors: active) {{ .{c}__line {{ stroke: CanvasText; }} .{c}__end {{ fill: Highlight; stroke: Canvas; }} }}",
    ]),
    note="One line for each figure: the past in grey, today’s point in colour. Green and red mean good and bad, not up and down.",
))

# 6. Busy hours: a real table whose cells carry the colour
c = "chart-hours"
_H = ["8", "10", "12", "14", "16", "18", "20"]
_HF = ["8 to 10", "10 to 12", "12 to 14", "14 to 16", "16 to 18", "18 to 20", "20 to 22"]
_V = [[4, 18, 26, 31, 22, 9, 3], [6, 21, 29, 38, 27, 12, 4], [5, 24, 33, 44, 30, 14, 6], [7, 22, 31, 40, 28, 11, 5], [3, 16, 24, 27, 17, 6, 2], [0, 5, 9, 11, 8, 4, 1]]
_cell = lambda v: f'<td class="{c}__cell" style="--_v: {0 if not v else 8 + round(v * 50 / 44)}">{v}</td>'
PATTERNS.append(dict(
    id="hours", name="Busy hours", family="Pattern", wide=True, tags=["pattern", "heatmap", "table", "time", "support"],
    html=f'''<div class="{c}">
  <table class="{c}__table">
    <caption class="{c}__title">Busiest hours <span class="{c}__sub">Chats started, by day and hour</span></caption>
    <thead><tr><th class="{c}__corner" scope="col">Day</th>{"".join(f'<th class="{c}__hour" scope="col" aria-label="{f}">{h}</th>' for h, f in zip(_H, _HF))}</tr></thead>
    <tbody>
''' + "\n".join(f'      <tr><th class="{c}__day" scope="row" aria-label="{_DAYF[i]}">{_DAY[i]}</th>{"".join(_cell(v) for v in r)}</tr>' for i, r in enumerate(_V)) + f'''
    </tbody>
  </table>
  <div class="{c}__foot"><a class="{c}__link" href="#">Plan the rota</a><p class="{c}__scale" aria-hidden="true">0 <span class="{c}__ramp"></span> 44</p></div>
</div>''',
    css="\n".join([
        f".{c} {{ --_c: var(--accent, #2f62e8); box-sizing: border-box; width: 520px; max-width: 100%; padding: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); color: var(--fg, #111318); font-size: 13px; line-height: 20px; }}",
        f".{c}__table {{ width: 100%; margin: 0; border-collapse: separate; border-spacing: 3px; table-layout: fixed; font-variant-numeric: tabular-nums; }}",
        f".{c}__title {{ padding: 0 3px 16px; font-size: 16px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; text-align: start; }}  .{c}__sub {{ display: block; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; line-height: 20px; }}",
        f".{c}__corner {{ width: 34px; padding: 0; font-size: 0; }}  .{c}__hour {{ padding: 0 0 4px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 400; text-align: center; }}  .{c}__day {{ padding: 0; color: var(--muted, #666e7b); font-weight: 400; text-align: start; }}",
        # one hue, pale to full; the number stays readable on both ends
        f".{c}__cell {{ height: 34px; padding: 0; border-radius: 6px; background: color-mix(in srgb, var(--_c) calc(var(--_v) * 1%), var(--bg-2, #f4f5f7)); text-align: center; transition: outline-color .15s; outline: 2px solid transparent; outline-offset: 1px; }}  .{c}__cell:hover {{ outline-color: var(--fg, #111318); }}",
        f".{c}__foot {{ display: flex; align-items: center; justify-content: space-between; margin: 10px 3px 0; }}  .{c}__link {{ display: inline-flex; align-items: center; min-height: 36px; border-radius: 6px; color: inherit; font-weight: 500; text-underline-offset: 3px; }}  .{c}__link:hover {{ text-decoration-thickness: 2px; }}  .{c}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__scale {{ display: flex; align-items: center; gap: 8px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; }}  .{c}__ramp {{ width: 96px; height: 8px; border-radius: 4px; background: linear-gradient(to right, var(--bg-2, #f4f5f7), color-mix(in srgb, var(--_c) 58%, var(--bg-2, #f4f5f7))); }}  .{c}:dir(rtl) .{c}__ramp {{ transform: scaleX(-1); }}",
        f"@media (forced-colors: active) {{ .{c}__cell {{ border: 1px solid CanvasText; }} .{c}__scale {{ display: none; }} }}",
    ]),
    note="A real table with one colour, pale to strong: see at a glance when to have people ready. Every cell keeps its number.",
))

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("chart"):
    STYLES = list(STYLES) + _creative.CREATIVE["chart"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
