"""Charts, covered end to end: one anatomy, six looks, five kinds (columns, stacked, line, bars, donut), three heights,
every state a chart goes through and the edge cases real figures hit. Rendered by render() here and, in the browser, by
src/assets/js/render-chart.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <figure class="chart-{look}[ --s|--l][ --values]" data-ug="chart" data-kind="columns" aria-labelledby [dir] [data-busy]>
            <figcaption __head>
              <span __title id>Orders</span> <span __sub>January to June</span>
              [<span __total>2,306</span> <span __change>↑ 12%</span>]
            </figcaption>
            [<ul __legend><li __key style="--_c">Web</li>…</ul>]
            <div __plot>
              <div __axis aria-hidden><span>400</span>…<span>0</span></div>
              <div __area aria-hidden>
                [<svg __svg><path __line/></svg>]
                <div __band><span __bar style="--_v: 80"></span>…<span __label>Jan</span></div>…
              </div>
              [<p __state role="status">…</p>]
            </div>
            [<details __more><summary __sum>Show as table</summary><table __table>…</table></details>]
          </figure>
The drawing is decoration for people who can see it (aria-hidden); the table under it holds every number, so nothing
depends on seeing, hovering or colour. Heights are percentages in custom properties, so it is drawn without a script.
charts.js reads the table: it adds pointing, one Tab stop with arrow keys, a legend that switches series on and off,
and UGCharts.draw(figure) to redraw after the table's numbers change.
"""
import importlib.util as _fu
from pathlib import Path as _FP

_fs = _fu.spec_from_file_location("_flat", _FP(__file__).with_name("_flat.py"))
_flat = _fu.module_from_spec(_fs)
_fs.loader.exec_module(_flat)
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
_CARD = "padding: calc(24px * var(--_k)); border-radius: 20px;"
LOOKS = [
    dict(id="clean", name="Clean", family="Classic", rules=[],
         note="The reference chart: hairline grid, solid marks with a rounded end, nothing else. It sits on the page without a box."),
    dict(id="soft", name="Soft", family="Soft", rules=[
        ".{c} { --_grid: transparent; --_bw: 28px; --_br: 999px; --_surface: var(--bg-2, #f4f5f7); --_2: color-mix(in srgb, var(--accent, #2f62e8) 42%, var(--bg, #ffffff)); " + _CARD + " background: var(--bg-2, #f4f5f7); }",
        # a pale rail behind every bar, from the bottom to the top
        ".{c}__col { --_rail: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }",
        ".{c}__area { border-bottom-color: transparent; }",
        ".{c}__bar { border-radius: 999px; }  .{c}[data-kind=\"stacked\"] .{c}__bar { border-radius: 8px; }",
        ".{c}__fill { opacity: .2; }"],
     note="Round bars in pale rails on a tinted card, with no grid. Friendly; best when the shape matters more than exact values."),
    dict(id="night", name="Night", family="Dark", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a4a6b0; --_grid: rgba(255, 255, 255, .09); --_base: rgba(255, 255, 255, .24); --_on: rgba(255, 255, 255, .07); --_surface: #15161a; --_ring: #ffffff; --_1: #10b494; --_2: #d28e05; --_3: #6d8cff; --_4: #e76624; --_up: #47cd89; --_down: #fda29b; "
        + _CARD + " background: #15161a; }",
        ".{c}__bar { background: linear-gradient(var(--_c), color-mix(in srgb, var(--_c) 62%, #15161a)); }  .{c}[data-kind=\"bars\"] .{c}__bar { background: linear-gradient(to right, color-mix(in srgb, var(--_c) 62%, #15161a), var(--_c)); }",
        ".{c}__line { filter: drop-shadow(0 6px 8px color-mix(in srgb, var(--_c) 45%, transparent)); }"],
     note="Always dark, with colours chosen for it and a slow fade in each bar. For a wall screen or one chart that should stand out."),
    dict(id="outline", name="Outline", family="Line", rules=[
        ".{c} { " + _CARD + " border: 1px solid var(--line, #e5e7eb); background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__bar { border: 1.5px solid var(--_c); border-block-end-width: 0; background: color-mix(in srgb, var(--_c) 12%, var(--bg, #ffffff)); }",
        ".{c}[data-kind=\"stacked\"] .{c}__bar, .{c}[data-kind=\"bars\"] .{c}__bar { border-width: 1.5px; }",
        ".{c}__swatch { border: 1.5px solid var(--_c); background: color-mix(in srgb, var(--_c) 12%, var(--bg, #ffffff)); }",
        ".{c}__slice { stroke-width: 3.2; }"],
     note="Drawn in lines: hollow bars with a light wash and a thin ring. It prints well and stays quiet beside text."),
    dict(id="blocks", name="Blocks", family="Bold", rules=[
        ".{c} { --_grid: transparent; --_bw: 30px; --_br: 0; }",
        # each bar is a stack of small blocks; the pale ones above show how far there is to go
        ".{c}__col { --_rail: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }",
        ".{c}:not([data-kind=\"bars\"]) :is(.{c}__col, .{c}__bar) { -webkit-mask: repeating-linear-gradient(to top, #000 0 6px, transparent 6px 8px); mask: repeating-linear-gradient(to top, #000 0 6px, transparent 6px 8px); }",
        ".{c}[data-kind=\"bars\"] .{c}__track { -webkit-mask: repeating-linear-gradient(to right, #000 0 6px, transparent 6px 8px); mask: repeating-linear-gradient(to right, #000 0 6px, transparent 6px 8px); }",
        ".{c}__area { border-bottom-color: transparent; }",
        ".{c}__line { stroke-dasharray: 1 6; stroke-width: 4; }"],
     note="Every bar is a stack of small blocks on a pale one, like a level meter. The line is a row of dots. Bold, for few values."),
    dict(id="editorial", name="Editorial", family="Editorial", rules=[
        ".{c} { --_grid: transparent; --_bw: 44px; --_br: 0; --_base: var(--fg, #111318); --_1: var(--fg, #111318); --_2: var(--accent, #2f62e8); border-block-start: 2px solid var(--fg, #111318); padding-block-start: calc(14px * var(--_k)); }",
        ".{c}[data-kind=\"columns\"] .{c}__axis { display: none; }",
        ".{c}__title { font-size: calc(22px * var(--_fk)); line-height: 28px; letter-spacing: -.025em; }  .{c}__total .{c}__change { padding: 0; background: none; }",
        ".{c}__cap { display: block; }  .{c}__band:has(.{c}__col ~ .{c}__col) .{c}__col { flex-basis: 30px; }",
        ".{c}__area { padding-block-start: 22px; }"],
     note="A heavy rule, a large title and the value written on every bar, so columns need no axis. For reports and slides."),
]
FAMILIES = ["Classic", "Soft", "Dark", "Line", "Bold", "Editorial"]


def look_css(L):
    c = f"chart-{L['id']}"
    ring = "outline: 2px solid var(--_ring); outline-offset: 3px;"
    vert = f'.{c}:not([data-kind="bars"], [data-kind="donut"])'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_h: 200px; --_bw: 24px; --_br: 4px; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_grid: color-mix(in srgb, var(--fg, #111318) 9%, transparent); --_base: color-mix(in srgb, var(--fg, #111318) 26%, transparent); --_on: color-mix(in srgb, var(--fg, #111318) 5%, transparent); --_surface: var(--bg, #ffffff); --_ring: var(--accent, #2f62e8); --_up: var(--success, #067647); --_down: var(--danger, #b42318); "
        f"--_1: var(--accent, #2f62e8); --_2: light-dark(#e8642a, #e76624); --_3: light-dark(#009e86, #00a888); --_4: light-dark(#e09600, #d28e05); container-type: inline-size; box-sizing: border-box; width: 100%; margin: 0; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; text-align: start; }}",
        f".{c}__head {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: end; gap: 0 16px; }}  .{c}__title {{ font-weight: 650; font-size: calc(16px * var(--_fk)); line-height: 24px; letter-spacing: -.01em; }}  .{c}__sub {{ grid-column: 1; color: var(--_muted); font-size: 13px; }}",
        f".{c}__total {{ grid-area: 1 / 2 / 3; display: flex; align-items: center; gap: 10px; font-weight: 650; font-size: calc(28px * var(--_fk)); line-height: 34px; letter-spacing: -.025em; }}  .{c}__change {{ --_st: var(--_up); padding: 2px 9px; border-radius: 999px; background: color-mix(in srgb, var(--_st) 12%, var(--_surface)); color: color-mix(in srgb, var(--_st) 80%, var(--_fg)); font-size: 12.5px; font-weight: 600; line-height: 18px; letter-spacing: 0; white-space: nowrap; }}  .{c}__change--down {{ --_st: var(--_down); }}",
        f".{c}__legend {{ display: flex; flex-wrap: wrap; gap: 4px 16px; margin: calc(14px * var(--_k)) 0 0; padding: 0; list-style: none; font-size: 13px; }}  .{c}__key {{ display: flex; align-items: center; gap: 8px; min-height: 24px; }}",
        f".{c}__toggle {{ display: flex; align-items: center; gap: 8px; min-height: 36px; margin: -4px -6px; padding: 0 6px; border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; cursor: pointer; }}  .{c}__toggle:hover {{ background: var(--_on); }}  .{c}__toggle:focus-visible {{ {ring} outline-offset: 1px; }}  .{c}__toggle[aria-pressed=\"false\"] {{ color: var(--_muted); text-decoration: line-through; }}  .{c}__toggle[aria-pressed=\"false\"] .{c}__swatch {{ opacity: .3; }}",
        f".{c}__swatch {{ box-sizing: border-box; flex: none; width: 10px; height: 10px; border-radius: 3px; background: var(--_c); }}  .{c}__share {{ margin-inline-start: auto; color: var(--_muted); font-variant-numeric: tabular-nums; }}",
        f".{c}__plot {{ position: relative; display: flex; gap: 10px; margin-block-start: calc(24px * var(--_k)); border-radius: 8px; }}  .{c}__plot:focus-visible {{ {ring} }}",
        f".{c}__axis {{ display: flex; flex: none; flex-direction: column; justify-content: space-between; height: var(--_h); color: var(--_muted); font-size: 12px; text-align: end; font-variant-numeric: tabular-nums; }}  .{c}__axis span {{ height: 0; line-height: 0; }}",
        # bands side by side; a gridline at every quarter is one repeating background
        f"{vert} .{c}__area {{ position: relative; display: grid; grid-auto-columns: minmax(0, 1fr); grid-auto-flow: column; flex: 1; box-sizing: border-box; min-width: 0; height: var(--_h); margin-block-end: 28px; border-block-end: 1px solid var(--_base); background: linear-gradient(var(--_grid) 1px, transparent 1px) 0 0 / 100% 25%; }}",
        f".{c}__band {{ position: relative; display: flex; align-items: end; justify-content: center; gap: 2px; min-width: 0; }}  .{c}__band--on {{ background: var(--_on); }}",
        f".{c}__col {{ position: relative; display: flex; flex: 0 1 var(--_bw); flex-direction: column-reverse; gap: 2px; min-width: 2px; height: 100%; border-radius: var(--_br) var(--_br) 0 0; background: var(--_rail, none); }}  .{c}:not([data-kind=\"stacked\"]) .{c}__band:has(.{c}__col ~ .{c}__col) .{c}__col {{ flex-basis: calc(var(--_bw) * .6); }}",
        f".{c}__bar {{ box-sizing: border-box; flex: none; height: calc(var(--_v) * 1%); border-radius: var(--_br) var(--_br) 0 0; background: var(--_c); transition: height .35s cubic-bezier(.2, 0, 0, 1), opacity .15s; }}  .{c}__bar--part {{ background: repeating-linear-gradient(-45deg, var(--_c) 0 3px, color-mix(in srgb, var(--_c) 35%, var(--_surface)) 3px 6px); }}",
        f'.{c}[data-kind="stacked"] .{c}__col {{ gap: 0; }}  .{c}[data-kind="stacked"] .{c}__bar + .{c}__bar {{ border-block-end: 2px solid var(--_surface); }}  .{c}[data-kind="stacked"] .{c}__bar:not(:last-child) {{ border-radius: 0; }}',
        f".{c}__cap {{ position: absolute; inset-inline: -8px; bottom: calc(var(--_v) * 1% + 4px); z-index: 2; display: none; width: fit-content; margin-inline: auto; padding-inline: 2px; border-radius: 3px; background: var(--_surface); font-size: 12px; font-weight: 600; line-height: 16px; text-align: center; white-space: nowrap; font-variant-numeric: tabular-nums; }}  .{c}--values .{c}__cap {{ display: block; }}",
        f".{c}__label {{ position: absolute; inset-block-start: calc(100% + 8px); inset-inline: -4px; overflow: hidden; color: var(--_muted); font-size: 12px; line-height: 16px; text-align: center; text-overflow: ellipsis; white-space: nowrap; }}  .{c}__label--wide {{ inset-inline: -24px; }}  .{c}__band--on .{c}__label {{ color: var(--_fg); font-weight: 600; }}",
        # the line is one stretched drawing; its dots are HTML, so they stay round
        f".{c}__svg {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }}  .{c}:dir(rtl) .{c}__svg:not(.{c}__svg--ring) {{ transform: scaleX(-1); }}  .{c}__line {{ fill: none; stroke: var(--_c); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; vector-effect: non-scaling-stroke; }}  .{c}__line--part {{ stroke-dasharray: 2 5; }}  .{c}__fill {{ fill: var(--_c); opacity: .1; }}",
        f".{c}__dot {{ position: absolute; inset-inline-start: calc(50% - 5px); bottom: calc(var(--_v) * 1% - 5px); box-sizing: border-box; width: 10px; height: 10px; border: 2px solid var(--_surface); border-radius: 50%; background: var(--_c); opacity: 0; }}  .{c}__band--on .{c}__dot, .{c}__band:nth-last-child(1) .{c}__dot, .{c}__dot--alone {{ opacity: 1; }}",
        # bars: a name, a track and a value on each row
        f'.{c}[data-kind="bars"] .{c}__area {{ display: grid; flex: 1; grid-template-columns: fit-content(40%) minmax(0, 1fr) auto; align-items: center; min-width: 0; border: 0; padding: 0; }}  .{c}__row {{ display: grid; grid-column: 1 / -1; grid-template-columns: subgrid; align-items: center; gap: 0 12px; min-height: calc(36px * var(--_k)); border-radius: 6px; }}  .{c}__name {{ overflow-wrap: anywhere; }}  .{c}__num {{ font-weight: 600; text-align: end; font-variant-numeric: tabular-nums; }}',
        f".{c}__track {{ height: 12px; border-radius: var(--_br); background: var(--_rail, none); }}  .{c}[data-kind=\"bars\"] .{c}__bar {{ display: block; width: calc(var(--_v) * 1%); min-width: 2px; height: 100%; border-radius: 0 var(--_br) var(--_br) 0; transition: width .35s cubic-bezier(.2, 0, 0, 1); }}  .{c}[data-kind=\"bars\"]:dir(rtl) .{c}__bar {{ border-radius: var(--_br) 0 0 var(--_br); }}",
        # donut: a ring of slices with its total in the middle, and its parts named beside it
        f'.{c}[data-kind="donut"] .{c}__plot {{ align-items: center; justify-content: center; flex-wrap: wrap; gap: 16px 32px; }}  .{c}[data-kind="donut"] .{c}__area {{ position: relative; flex: none; width: calc(var(--_h) * .9); height: calc(var(--_h) * .9); border: 0; padding: 0; }}  .{c}__slice {{ fill: none; stroke: var(--_c); stroke-width: 5; transition: stroke-width .15s, opacity .15s; }}  .{c}__mid {{ position: absolute; inset: 0; display: grid; place-content: center; text-align: center; }}  .{c}__mid b {{ font-size: calc(26px * var(--_fk)); font-weight: 600; line-height: 30px; letter-spacing: -.02em; }}  .{c}__mid small {{ color: var(--_muted); font-size: 12px; line-height: 16px; }}',
        f'.{c}[data-kind="donut"] .{c}__legend {{ display: grid; flex: 0 1 200px; gap: 0; min-width: 140px; margin: 0; }}  .{c}[data-kind="donut"] .{c}__key {{ min-height: 32px; }}',
        f".{c}__tip {{ position: absolute; inset-block-end: calc(100% - 8px); inset-inline-start: 0; z-index: 2; display: grid; gap: 2px; box-sizing: border-box; width: max-content; max-width: 220px; padding: 8px 12px; border-radius: 10px; background: #17181c; color: #ffffff; box-shadow: 0 0 0 1px rgba(255, 255, 255, .12), 0 12px 24px -10px rgba(0, 0, 0, .5); font-size: 13px; line-height: 18px; pointer-events: none; }}  .{c}__tip[hidden] {{ display: none; }}  .{c}__tip b {{ font-weight: 600; }}  .{c}__tip span {{ display: flex; align-items: center; gap: 8px; }}  .{c}__tip em {{ margin-inline-start: auto; padding-inline-start: 12px; font-style: normal; font-weight: 600; font-variant-numeric: tabular-nums; }}",
        f".{c}__state {{ position: absolute; inset: 0 0 28px; display: grid; place-content: center; justify-items: center; gap: 4px; margin: 0; color: var(--_muted); text-align: center; }}  .{c}__state b {{ color: var(--_fg); font-weight: 600; }}  .{c}__retry {{ min-height: 36px; margin-block-start: 8px; padding: 0 14px; border: 1px solid var(--_base); border-radius: 8px; background: none; color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer; }}  .{c}__retry:hover {{ background: var(--_on); }}  .{c}__retry:focus-visible {{ {ring} }}",
        f".{c}[data-busy=\"true\"] .{c}__bar {{ background: color-mix(in srgb, var(--_fg) 10%, transparent); border-color: transparent; animation: {c}-wait 1.2s ease-in-out infinite alternate; }}  @keyframes {c}-wait {{ from {{ opacity: 1; }} to {{ opacity: .45; }} }}",
        f".{c}__more {{ margin-block-start: calc(8px * var(--_k)); font-size: 13px; }}  .{c}__sum {{ width: fit-content; min-height: 36px; box-sizing: border-box; padding: 8px 0; border-radius: 4px; color: var(--_muted); cursor: pointer; }}  .{c}__sum:hover {{ color: var(--_fg); }}  .{c}__sum:focus-visible {{ {ring} }}",
        f".{c}__scroll {{ overflow-x: auto; }}  .{c}__scroll:focus-visible {{ {ring} outline-offset: -2px; }}  .{c}__table {{ width: 100%; margin-block-start: 8px; border-collapse: collapse; font-variant-numeric: tabular-nums; }}  .{c}__table :is(th, td) {{ padding: 8px 12px 8px 0; border-block-start: 1px solid var(--_grid); font-weight: 400; text-align: start; white-space: nowrap; }}  .{c}__table thead th {{ border: 0; color: var(--_muted); }}  .{c}__table :is(td, thead th:not(:first-child)) {{ padding-inline: 12px 0; text-align: end; }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; --_h: 140px; }}  .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; --_h: 280px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # under 280px every other date goes; the table and the tip still say them all
        f"@container (max-width: 279px) {{ .{c}__total {{ font-size: calc(24px * var(--_fk)); gap: 6px; }} .{c}__band:nth-child(even of .{c}__band) .{c}__label:not(.{c}__label--wide) {{ visibility: hidden; }} .{c}__label {{ inset-inline: -14px; }} .{c}--values .{c}__band:nth-child(even of .{c}__band) .{c}__cap {{ visibility: hidden; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}[data-kind] :is(.{c}__bar, .{c}__slice) {{ transition: none; animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ --_1: Highlight; --_2: CanvasText; --_3: GrayText; --_4: LinkText; --_grid: transparent; --_base: CanvasText; --_surface: Canvas; }} .{c} :is(.{c}__bar, .{c}__dot, .{c}__swatch, .{c}__line, .{c}__slice) {{ forced-color-adjust: none; }} .{c}__band--on {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__tip, .{c}__change {{ border: 1px solid CanvasText; }} .{c} :is(.{c}__plot, .{c}__sum, .{c}__toggle, .{c}__retry):focus-visible {{ outline-color: Highlight; }} }}",
        f"@media print {{ .{c} {{ break-inside: avoid; }} .{c} :is(.{c}__bar, .{c}__swatch, .{c}__dot) {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    kind="columns", title="Orders", sub="January to June", change="↑ 12%", change_label="up 12% on the six months before", down=False,
    labels=["Jan", "Feb", "Mar", "Apr", "May", "Jun"], full=["January", "February", "March", "April", "May", "June"], when="Month",
    series=[["Web", [184, 212, 246, 228, 291, 318]], ["App", [96, 118, 131, 142, 166, 174]]],
    parts=[["Direct", 948], ["Search", 702], ["Referral", 414], ["Email", 242]], part="Channel", parts_sub="By channel, January to June",
    unit="Orders", pre="", post="", sep=",", more="Show as table", share="Share", all="Total", so_far="so far",
    empty_title="No orders yet", empty_text="The chart starts with the first one.", error_title="Couldn’t load orders", error_text="The rest of the page is up to date.", retry="Try again", loading="Loading orders",
    total_on=True, legend_on=True, table_on=True,
)
KINDS = ("columns", "stacked", "line", "bars", "donut")


def esc(s):
    return _h.escape(str(s))


def num(n, m):
    """1284 -> 1,284 with the unit's sign: whole numbers only, so Python and the browser agree."""
    s, neg = str(abs(n)), n < 0
    out = ""
    while len(s) > 3:
        out, s = m["sep"] + s[-3:] + out, s[:-3]
    return ("−" if neg else "") + m["pre"] + s + out + m["post"]


def short(n, m):
    """A tick: in full under 10,000, then 10K, 1.5M."""
    for size, mark in ((1000000, "M"), (1000, "K")):
        if n >= 10000 and n >= size:
            tenth = n * 10 // size
            return m["pre"] + str(tenth // 10) + (f".{tenth % 10}" if tenth % 10 else "") + mark + m["post"]
    return num(n, m)


def pct(v, top):
    """v of top as a percentage with up to two decimals, in whole-number arithmetic."""
    h = (20000 * v + top) // (2 * top) if top else 0
    return str(h // 100) + ("" if h % 100 == 0 else "." + f"{h % 100:02d}".rstrip("0"))


def ceiling(top):
    """The top of the axis: four equal steps of 1, 1.5, 2, 2.5, 3, 4 or 5 times a power of ten, so every tick is a clean number."""
    p = 1
    while True:
        for tenths in (10, 15, 20, 25, 30, 40, 50):
            step = p * tenths // 10
            if p * tenths % 10 == 0 and step * 4 >= top:
                return step * 4
        p *= 10


def path(vals, top, close):
    """The line through the middle of every band, in a box of 1000 × 1000; a missing value breaks it."""
    n, out, run = len(vals), "", []
    for i, v in enumerate(list(vals) + [None]):
        if v is not None:
            run.append(((2 * i + 1) * 1000 // (2 * n), 1000 - (2000 * v + top) // (2 * top)))
        elif run:
            d = f"M{run[0][0]} {run[0][1]}"
            for (x0, y0), (x1, y1) in zip(run, run[1:]):
                mid = (x0 + x1) // 2
                d += f"C{mid} {y0} {mid} {y1} {x1} {y1}"
            out += d + (f"L{run[-1][0]} 1000L{run[0][0]} 1000Z" if close else "")
            run = []
    return out


def render(look, m, uid="chart"):
    """HTML for one chart in one state. m is BASE updated with the kind, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"chart-{look['id']}"
    kind, ring, rows = m["kind"], m["kind"] == "donut", m["kind"] in ("bars", "donut")
    blank = m.get("loading_on") or m.get("empty_on") or m.get("error_on")
    series, labels, parts = m["series"], m["labels"], m["parts"]
    if m.get("one"):
        series = series[:1]
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("values_on"):
        mods += f" {c}--values"
    attrs = [f'class="{c}{mods}"', 'data-ug="chart"', f'data-kind="{kind}"', f'aria-labelledby="{uid}-title"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("loading_on"):
        attrs.append('data-busy="true"')
    out = [f'<figure {" ".join(attrs)}>', f'  <figcaption class="{c}__head">',
           f'    <span class="{c}__title" id="{uid}-title">{esc(m["title"])}</span>', f'    <span class="{c}__sub">{esc(m["parts_sub"] if rows else m["sub"])}</span>']
    everything = sum(p[1] for p in parts) if rows else sum(v for s in series for v in s[1] if v is not None)
    if m["total_on"] and not blank and not ring:
        down = f" {c}__change--down" if m["down"] else ""
        change = f' <span class="{c}__change{down}" role="img" aria-label="{esc(m["change_label"])}">{esc(m["change"])}</span>' if m["change"] else ""
        out.append(f'    <span class="{c}__total">{num(everything, m)}{change}</span>')
    out.append("  </figcaption>")
    swatch = f'<span class="{c}__swatch" aria-hidden="true"></span>'
    if m["legend_on"] and not blank and not rows and len(series) > 1:
        out.append(f'  <ul class="{c}__legend">')
        for i, s in enumerate(series):
            out.append(f'    <li class="{c}__key" style="--_c: var(--_{i + 1})">{swatch}{esc(s[0])}</li>')
        out.append("  </ul>")
    out.append(f'  <div class="{c}__plot">')
    if blank:
        series = [["", [55, 70, 40, 85, 60, 75]]] if m.get("loading_on") else []
        labels, rows, ring, top = [""] * 6, False, False, 100
    elif not rows:
        if kind == "stacked":
            top = ceiling(max(sum(s[1][i] or 0 for s in series) for i in range(len(labels))))
        else:
            top = ceiling(max(v for s in series for v in s[1] if v is not None))
    if not rows:
        if not blank:
            out.append(f'    <div class="{c}__axis" aria-hidden="true">' + "".join(f"<span>{short(top * k // 4, m)}</span>" for k in (4, 3, 2, 1, 0)) + "</div>")
        out.append(f'    <div class="{c}__area" aria-hidden="true">')
        if kind == "line" and not blank:
            cut = m.get("partial")
            out.append(f'      <svg class="{c}__svg" viewBox="0 0 1000 1000" preserveAspectRatio="none">')
            for i, s in enumerate(series):
                body = path(s[1][:-1] + [None], top, False) if cut else path(s[1], top, False)
                fill = f'<path class="{c}__fill" d="{path(s[1], top, True)}"/>' if len(series) == 1 else ""
                tail = f'<path class="{c}__line {c}__line--part" d="{path([None] * (len(labels) - 2) + s[1][-2:], top, False)}"/>' if cut else ""
                out.append(f'        <g style="--_c: var(--_{i + 1})">{fill}<path class="{c}__line" d="{body}"/>{tail}</g>')
            out.append("      </svg>")
        every = (len(labels) + 7) // 8
        for i, lab in enumerate(labels):
            last = i == len(labels) - 1
            on = f" {c}__band--on" if m.get("active") == i and not blank else ""
            marks = ""
            for j, s in enumerate(series):
                v = s[1][i]
                if v is None:
                    continue
                st = f"--_v: {pct(v, top)}; --_c: var(--_{j + 1})"
                if kind == "line" and not blank:
                    alone = (i == 0 or s[1][i - 1] is None) and (last or s[1][i + 1] is None)
                    marks += f'<span class="{c}__dot{f" {c}__dot--alone" if alone else ""}" style="{st}"></span>'
                    if len(series) == 1:
                        marks += f'<span class="{c}__cap" style="{st}">{num(v, m)}</span>'
                    continue
                part = f" {c}__bar--part" if m.get("partial") and last else ""
                bar = f'<span class="{c}__bar{part}" style="{st}"></span>'
                if kind == "stacked":
                    marks += bar
                else:
                    cap = f'<span class="{c}__cap" style="{st}">{num(v, m)}</span>' if not blank else ""
                    marks += f'<span class="{c}__col">{bar}{cap}</span>'
            if kind == "stacked" and not blank:
                marks = f'<span class="{c}__col">{marks}</span>'
            wide = f" {c}__label--wide" if every > 1 else ""
            text = f'<span class="{c}__label{wide}">{esc(lab)}</span>' if not blank and i % every == 0 else ""
            out.append(f'      <div class="{c}__band{on}">{marks}{text}</div>')
        out.append("    </div>")
    elif ring:
        out += [f'    <div class="{c}__area" aria-hidden="true">', f'      <svg class="{c}__svg {c}__svg--ring" viewBox="0 0 42 42">']
        at = 0
        for i, p in enumerate(parts):
            w = (20000 * p[1] + everything) // (2 * everything) if i < len(parts) - 1 else 10000 - at
            gap = 120 if w > 240 else 0
            out.append(f'        <circle class="{c}__slice" style="--_c: var(--_{i + 1})" cx="21" cy="21" r="17" pathLength="10000" stroke-dasharray="{w - gap} {10000 - w + gap}" stroke-dashoffset="{-at}" transform="rotate(-90 21 21)"/>')
            at += w
        out += ["      </svg>", f'      <div class="{c}__mid"><b>{short(everything, m)}</b><small>{esc(m["unit"])}</small></div>', "    </div>", f'    <ul class="{c}__legend">']
        for i, p in enumerate(parts):
            out.append(f'      <li class="{c}__key" style="--_c: var(--_{i + 1})">{swatch}{esc(p[0])} <span class="{c}__share">{(200 * p[1] + everything) // (2 * everything)}%</span></li>')
        out.append("    </ul>")
    else:
        out.append(f'    <div class="{c}__area" aria-hidden="true">')
        top = max(p[1] for p in parts)
        for i, p in enumerate(parts):
            on = f" {c}__band--on" if m.get("active") == i else ""
            out.append(f'      <div class="{c}__row{on}"><span class="{c}__name">{esc(p[0])}</span><span class="{c}__track"><span class="{c}__bar" style="--_v: {pct(p[1], top)}; --_c: var(--_1)"></span></span><span class="{c}__num">{num(p[1], m)}</span></div>')
        out.append("    </div>")
    if m.get("active") is not None and not blank and not rows:
        i, n = m["active"], len(labels)
        lines = "".join(f'<span style="--_c: var(--_{j + 1})">{swatch}{esc(s[0])}<em>{num(s[1][i], m)}</em></span>' for j, s in enumerate(series) if s[1][i] is not None)
        side = f"inset-inline: auto {pct(n - i, n)}%" if 2 * i >= n else f"inset-inline: {pct(i + 1, n)}% auto"
        out.append(f'    <div class="{c}__tip" aria-hidden="true" style="{side}; inset-block: 0 auto"><b>{esc(m["full"][i])}</b>{lines}</div>')
    if m.get("loading_on"):
        out.append(f'    <p class="{c}__state" role="status"><span style="opacity: 0">{esc(m["loading"])}</span></p>')
    if m.get("empty_on"):
        out.append(f'    <p class="{c}__state"><b>{esc(m["empty_title"])}</b>{esc(m["empty_text"])}</p>')
    if m.get("error_on"):
        out.append(f'    <div class="{c}__state" role="alert"><b>{esc(m["error_title"])}</b><span>{esc(m["error_text"])}</span><button class="{c}__retry" type="button">{esc(m["retry"])}</button></div>')
    out.append("  </div>")
    if m["table_on"] and not blank:
        out += [f'  <details class="{c}__more"{" open" if m.get("open") else ""}>', f'    <summary class="{c}__sum">{esc(m["more"])}</summary>', f'    <div class="{c}__scroll" role="region" aria-labelledby="{uid}-title" tabindex="0"><table class="{c}__table">']
        if rows:
            out.append(f'      <thead><tr><th scope="col">{esc(m["part"])}</th><th scope="col">{esc(m["unit"])}</th><th scope="col">{esc(m["share"])}</th></tr></thead>')
            out.append("      <tbody>" + "".join(f'<tr><th scope="row">{esc(p[0])}</th><td data-v="{p[1]}">{num(p[1], m)}</td><td>{(200 * p[1] + everything) // (2 * everything)}%</td></tr>' for p in parts) + "</tbody>")
        else:
            out.append(f'      <thead><tr><th scope="col">{esc(m["when"])}</th>' + "".join(f'<th scope="col">{esc(s[0])}</th>' for s in series) + "</tr></thead>")
            body = ""
            for i, full in enumerate(m["full"]):
                note = f' ({esc(m["so_far"])})' if m.get("partial") and i == len(labels) - 1 else ""
                body += f'<tr><th scope="row">{esc(full)}{note}</th>' + "".join('<td data-v="">–</td>' if s[1][i] is None else f'<td data-v="{s[1][i]}">{num(s[1][i], m)}</td>' for s in series) + "</tr>"
            out.append(f"      <tbody>{body}</tbody>")
        out += ["    </table></div>", "  </details>"]
    out.append("</figure>")
    return "\n".join(out)


def named(html):
    """The figure is named by its title, its drawing is hidden from screen readers, and the numbers are in a table (or a
    state says in words why there are none)."""
    return (_re.search(r'<figure [^>]*aria-labelledby="', html) is not None and _re.search(r'__title" id="[^"]+">[^<]+', html) is not None
            and _re.search(r'__area" aria-hidden="true"', html) is not None)


REQUIRED_CSS = ("__title", "__legend", "__toggle", "__plot:focus-visible", "__axis", "__band--on", "__bar", "__bar--part", "__line", "__dot", "__slice", "__tip", "__state", "__table",
                ":hover", 'data-busy="true"', "--s ", "--l ", "@container", "prefers-reduced-motion", "forced-colors", "@media print")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Pointed at", m=dict(active=2)),
    dict(id="focus", name="Focus", m=dict(active=5), force="focus"),
    dict(id="partial", name="Month so far", m=dict(partial=True, sub="January to 12 June", series=[["Web", [184, 212, 246, 228, 291, 118]], ["App", [96, 118, 131, 142, 166, 62]]], change="")),
    dict(id="loading", name="Loading", m=dict(loading_on=True)),
    dict(id="empty", name="Nothing yet", m=dict(empty_on=True)),
    dict(id="error", name="Didn’t load", m=dict(error_on=True)),
]
PARITY_STATES = ("default", "partial")

_DE = dict(title="Bestellungen", sub="Januar bis Juni", parts_sub="Nach Kanal, Januar bis Juni", labels=["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni"], full=["Januar", "Februar", "März", "April", "Mai", "Juni"], when="Monat", sep=".",
           change="↑ 12 %", change_label="12 % mehr als im Halbjahr davor", series=[["Webseite", BASE["series"][0][1]], ["Mobile App", BASE["series"][1][1]]],
           parts=[["Direktzugriff", 948], ["Suchmaschinen", 702], ["Empfehlungen", 414], ["E-Mail-Kampagnen", 242]], part="Kanal", unit="Bestellungen", more="Als Tabelle anzeigen", share="Anteil", so_far="bisher",
           empty_title="Noch keine Bestellungen", empty_text="Das Diagramm beginnt mit der ersten.", error_title="Bestellungen konnten nicht geladen werden", error_text="Der Rest der Seite ist aktuell.", retry="Erneut versuchen", loading="Bestellungen werden geladen")
_AR = dict(dir="rtl", title="الطلبات", sub="من يناير إلى يونيو", parts_sub="حسب القناة، من يناير إلى يونيو", labels=["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو"], full=["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو"], when="الشهر",
           change="↑ 12%", change_label="أعلى بنسبة 12% من الأشهر الستة السابقة", series=[["الموقع", BASE["series"][0][1]], ["التطبيق", BASE["series"][1][1]]],
           parts=[["مباشر", 948], ["بحث", 702], ["إحالة", 414], ["بريد", 242]], part="القناة", unit="الطلبات", more="عرض كجدول", share="الحصة", so_far="حتى الآن",
           empty_title="لا توجد طلبات بعد", empty_text="يبدأ الرسم مع أول طلب.", error_title="تعذر تحميل الطلبات", error_text="بقية الصفحة محدثة.", retry="إعادة المحاولة", loading="جارٍ تحميل الطلبات")
CONTENT = [
    dict(id="long", name="Long names", m=dict(title="Orders placed by signed-in business customers", sub="Every calendar month from January to June, all regions and warehouses",
         series=[["Website, signed-in checkout", BASE["series"][0][1]], ["Mobile app, guest checkout", BASE["series"][1][1]]],
         parts=[["Typed the address or used a bookmark", 948], ["Search engines", 702], ["Links from partner websites", 414], ["Email campaigns", 242]])),
    dict(id="translated", name="Translated (+30%)", m=_DE),
    dict(id="rtl", name="Right to left", m=_AR),
]

CONTROLS = [
    dict(id="kind", name="Kind", default="columns", options=[dict(id=k, name=k.capitalize(), m={} if k == "columns" else dict(kind=k)) for k in KINDS]),
    dict(id="size", name="Height", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="total", name="Total", m=dict(total_on=True), off=dict(total_on=False), on=True),
    dict(id="two", name="Second series", m={}, off=dict(one=True), on=True),
    dict(id="values", name="Values on marks", m=dict(values_on=True)),
    dict(id="table", name="Table", m=dict(table_on=True), off=dict(table_on=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="charts.js", parts=["*"], required=True,
          note="Without the script the chart is drawn in full and its table opens. Pointing at a value, the arrow keys, switching a series off and redrawing from the table need",
          facts="shows the values of the point under the pointer, a tap or the arrow keys, turns the legend into switches, and redraws the chart when the numbers in its table change")
LOCKED = ("Title and marks", "say what is counted and draw it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = {}
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "top", "__total": "top", "__legend": "left", "__axis": "left", "__band": "right", "__more": "bottom"}
ANATOMY_PICK = {"__band": 5}
FORCE_FIRST = ("__plot", "__plot", "")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-chart.js composes the same way; tools/check.py compares the two."""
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
    """What render-chart.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_WEEK = [f"{d} Jun" for d in range(1, 31)]
_DAYS = [41, 38, 52, 47, 60, 33, 29, 44, 51, 58, 49, 63, 37, 31, 48, 55, 61, 57, 66, 40, 35, 53, 59, 64, 62, 71, 45, 39, 58, 67]
_ONE = dict(one=True, change="")
EDGES = [
    dict(id="table", title="The same numbers, as a table", why="A picture of data says nothing to a screen reader, and guessing 318 from a bar isn’t reading it.",
         rule="Every chart carries its table, one press away. The drawing itself is hidden from screen readers.",
         ms=[dict(open=True)], wide=True),
    dict(id="from-zero", title="Bars start at zero", why="An axis cut at 250 makes 291 look three times 246.",
         rule="Columns and bars always start at zero. If the change is what matters, use a line and say so.",
         ms=[dict(_ONE)], wide=True),
    dict(id="missing", title="A month with no data", why="A gap drawn as zero reads as “nobody ordered”. The server was down.",
         rule="Leave the gap: the line breaks, the column is absent and the table shows a dash.",
         ms=[dict(_ONE, kind="line", series=[["Web", [184, 212, None, 228, 291, 318]]]), dict(_ONE, series=[["Web", [184, 212, None, 228, 291, 318]]])], wide=True),
    dict(id="partial", title="The month isn’t over", why="Twelve days of June beside five full months looks like a collapse.",
         rule="Hatch the last bar or dash the last stretch of line, and write “so far” in the table.",
         ms=[dict(STATES[3]["m"]), dict(STATES[3]["m"], kind="line")], wide=True),
    dict(id="zero", title="A real zero", why="A zero with no mark looks the same as missing.",
         rule="The table says 0. With values on, the 0 stands on the baseline.",
         ms=[dict(_ONE, values_on=True, series=[["Web", [184, 212, 0, 228, 291, 318]]])], wide=True),
    dict(id="one-value", title="Only one value", why="A line needs two points. With one, the chart is an empty box.",
         rule="A lone value is drawn as a dot.",
         ms=[dict(_ONE, kind="line", labels=["Jan"], full=["January"], sub="January", series=[["Web", [184]]])], wide=True),
    dict(id="many-points", title="Thirty days", why="Thirty dates under thirty columns run into each other.",
         rule="Label about eight, evenly. The tip and the table name every day.",
         ms=[dict(_ONE, sub="1 to 30 June", when="Day", labels=_WEEK, full=[f"{d} June" for d in range(1, 31)], series=[["Orders", _DAYS]])], wide=True),
    dict(id="big-numbers", title="Large numbers", why="“12,400,000” five times down the side takes a third of a phone.",
         rule="Shorten the axis from 10,000 up. The tip and the table give the whole number.",
         ms=[dict(_ONE, title="Revenue", unit="Revenue", pre="£", series=[["Revenue", [8420000, 9100000, 10350000, 9870000, 11600000, 12400000]]])], wide=True),
    dict(id="colour", title="Not by colour alone", why="One man in twelve can’t tell some pairs of colours apart.",
         rule="Four colours at most, checked for colour blindness, always with names. The legend switches one off to compare.",
         ms=[dict(kind="line"), dict(kind="stacked")], wide=True),
    dict(id="too-many", title="Too many slices", why="A ring with nine thin slices can’t be read, and there are no nine clear colours.",
         rule="Keep the three largest and add the rest up as Other. For more, use bars.",
         ms=[dict(kind="donut", parts=[["Direct", 948], ["Search", 702], ["Referral", 414], ["Other (6)", 242]])], wide=True),
    dict(id="keyboard", title="Keyboard", why="Values that only show on hover are lost to anyone without a mouse.",
         rule="The plot is one Tab stop. ← → move along it, and each value is read out.",
         ms=[dict(active=3)], wide=True),
    dict(id="touch", title="Touch", why="A finger covers the bar it points at.",
         rule="Tap anywhere in the column, or drag along. The tip sits beside it, not under the finger.",
         ms=[dict(active=1)], wide=True),
    dict(id="loading", title="Loading", why="A chart that arrives late pushes the page down.",
         rule="Pale bars hold the exact height. They show no numbers, so nobody reads them as real.",
         ms=[dict(loading_on=True)], wide=True),
    dict(id="empty", title="Nothing yet", why="An empty grid looks broken on the first day.",
         rule="Say there is nothing yet and what will start it.",
         ms=[dict(empty_on=True)], wide=True),
    dict(id="error", title="It didn’t load", why="One failed request shouldn’t blank the page.",
         rule="Say it in the chart’s own place, with Try again there.",
         ms=[dict(error_on=True)], wide=True),
    dict(id="long-names", title="Long names", why="“Typed the address or used a bookmark” doesn’t fit under a column.",
         rule="Use bars: the name wraps beside its bar and is never cut.",
         ms=[dict(CONTENT[0]["m"], kind="bars")], wide=True),
    dict(id="translation", title="Other languages", why="Names grow by a third, and 2.306 in German is 2,306 in English.",
         rule="Pass the labels, the separator and every word. Nothing is written in the CSS.",
         ms=[dict(_DE)], wide=True),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew time runs from right to left.",
         rule="Set dir and the bands, the axis and the line all mirror.",
         ms=[dict(_AR), dict(_AR, kind="line")], wide=True),
    dict(id="narrow", title="On a phone", why="Twelve labels don’t fit in 260px.",
         rule="Under 280px every other label goes, and the ring stacks over its names.",
         ms=[dict(width="narrow"), dict(width="narrow", kind="donut")]),
    dict(id="print", title="On paper", why="Browsers drop backgrounds when they print, and the bars go with them.",
         rule="The marks keep their colour in print, and a chart is never split over two pages.",
         ms=[dict(_ONE)], wide=True),
    dict(id="forced-colors", title="High contrast", why="Forced colours paint every bar the same.",
         rule="Each series gets its own system colour, and the names and the table are still there.",
         ms=[{}], wide=True),
]

SPEC = dict(
    use=["Showing how something changes over time, or how a few things compare.",
         "Making one point: the title says what is counted, the shape says the rest.",
         "Dashboards and reports where people also need the exact numbers."],
    avoid=[("A single number", "a stat card"),
           ("Progress to a limit", "a usage meter"),
           ("Looking up exact values", "a table"),
           ("More than four series", "several small charts side by side")],
    anatomy=[("Title", "__title", "Required", "What is counted. The figure’s name."),
             ("Total", "__total", "Optional", "The whole, and how it changed."),
             ("Legend", "__legend", "With two or more series", "Names each colour. charts.js makes each one a switch."),
             ("Axis", "__axis", "Optional", "Five clean numbers from zero."),
             ("Band", "__band", "Required", "One month: its marks and its label. The whole height can be pointed at."),
             ("Table", "__more", "Required", "Every number. Where charts.js reads from.")],
    keys=[("Tab", "The legend’s switches, the plot, then Show as table."),
          ("← →", "Move along the plot, one month at a time. In a right-to-left page they follow the page."),
          ("Home / End", "First and last month."),
          ("Space", "Turns the focused series off or on; opens the table."),
          ("Esc", "Closes the tip.")],
    sr=[("The figure", "“Orders, figure.”"),
        ("Moving along it", "“March. Web 246, App 131.”"),
        ("A switch", "“App, toggle button, pressed.”"),
        ("The table", "A real table with a header for each month and series.")],
    responsive=[("Width", "It fills its container. Bars are at most 24 to 44px wide, whatever the space."),
                ("Under 280px", "Every other label goes, and the ring stacks over its names."),
                ("Height", "S 140, M 200, L 280px. It never changes while loading."),
                ("Touch", "The whole column is the target."),
                ("Print", "Colours are kept and the chart stays on one page.")],
    dos=[(dict(kind="donut", parts=[["Jan", 184], ["Feb", 212], ["Mar", 246], ["Apr", 228]], parts_sub="January to April"), "Don’t show time as a ring.",
          dict(one=True, change=""), "Do use columns or a line."),
         (dict(title="Chart 1", total_on=False), "Don’t name the chart after itself.",
          {}, "Do say what is counted, and when."),
         (dict(values_on=True, one=True, labels=_WEEK[:14], full=[f"{d} June" for d in range(1, 15)], sub="1 to 14 June", series=[["Orders", [v * 37 for v in _DAYS[:14]]]], change=""), "Don’t write a number on every bar when there are many.",
          dict(one=True, active=9, labels=_WEEK[:14], full=[f"{d} June" for d in range(1, 15)], sub="1 to 14 June", series=[["Orders", [v * 37 for v in _DAYS[:14]]]], change=""), "Do show it when it’s pointed at.")],
)
