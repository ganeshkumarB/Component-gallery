"""Gantt charts, covered end to end: one anatomy for a plan over time (tasks as rows, time as columns, a bar per task
from its start to its end), six looks, every state and the edge cases of dates, status and width. Rendered by
render() here and, in the browser, by src/assets/js/render-gantt.js (a line-for-line port; tools/check.py compares
the two).

Anatomy:  <div class="gantt-{look}[ --weekend][ --pinned]" [lang] [dir]>
            <div __scroll role="region" aria-label="Website relaunch" tabindex="0">
              <table __table[ --now] style="--_n: 42; --_g: 7[; --_t: 17]">
                <caption __caption[ __sr]> <span __cap> <span __title> <span __range> <time> to <time> </span>
                                                        [<span __sr>Today, <time></span> | <span __off>Today, …, is after the last day shown</span>] </span> </caption>
                <thead __head> <tr> <th __col --task scope="col"> [<th __col --who>] <th __col --status>
                                    <th __col --time> <span __sr>Timeline</span>
                                       <span __scale aria-hidden> [<span __now>Today, 18 Mar</span>] <span __ticks> <span __tick>1 Mar</span> … </span> </span> </th> </tr> </thead>
                <tbody __group>
                  [<tr __grow> <th __gname scope="rowgroup"> <td __gmeta>2 of 2 done</td>
                               <td __track style="--_s; --_e"> <span __lane> <span __bar --sum> </span> <span __when> dates </span> </td> </tr>]
                  <tr __row --{status}> <th __task scope="row"> <span __name> [<span __dep>after Wireframes</span>] <span __fold> </th>
                    [<td __who> <span __avatar aria-hidden>TL</span> <span __owner>Tomas Lind</span> </td>]
                    <td __status> <span __state> <svg __ico> Done </span> [<span __detail>by 6 days · 60%</span>] </td>
                    <td __track style="--_s: 9; --_e: 12; --_p: 100"> <span __lane> <span __bar --done[ --mile][ --cs][ --ce]>
                         [<span __bar --over style="--_s; --_e">] </span> <span __when[ --end][ --out]> <time> to <time> </span> </td> </tr> …
                </tbody> …
              </table>
            </div>
          </div>
Loading: <div --loading> <div __scroll aria-busy="true"> <div __bones aria-hidden> … </div> </div> <p __sr role="status"> </div>
Empty:   <div --empty> <div __scroll> <div __empty> <p __empty-title> <p __empty-text> </div> </div> </div>
No script. A bar's place comes from real ISO dates: render() turns each into a day number, and writes the bar's first
and last column as custom properties (--_s, --_e) on its cell, so the Python and the browser renderer place it
identically and CSS does the rest. The scale always starts on a Monday. Every date is also text in the row.
"""
import html as _h
import re as _re

SVG = ('<svg class="{c}__ico" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {
    "planned": '<circle cx="12" cy="12" r="9"/>',
    "progress": '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor"/>',
    "done": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>',
    "late": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "blocked": '<circle cx="12" cy="12" r="9"/><path d="m6 6 12 12"/>',
}
STATUSES = ["planned", "progress", "done", "late", "blocked"]
BONES = [[0, 34], [10, 52], [30, 78], [48, 70], [66, 100]]
SEP = " · "
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_MONO = 'ui-monospace, "SF Mono", Menlo, monospace'
_ON2 = "color-mix(in srgb, var(--fg, #111318) 70%, var(--bg-2, #f4f5f7))"   # muted ink on the second surface


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg the frame's fill, --_fg ink, --_mut muted ink, --_bd
# the frame, --_bw its width, --_r its corner, --_cell a row's fill, --_head / --_hfg the header row's fill and ink,
# --_rule the rule under each row, --_hov a hovered row, --_grid the week lines, --_wk the weekend tint, --_bar a
# bar's colour, --_soft the part of a bar not done yet, --_bh a bar's height, --_cr its corner, --_ms a milestone's
# size, --_by where a bar sits in its row, --_va how a row's cells align, --_now / --_nowfg the today line and its
# flag, --_ok / --_late / --_bad the status icons, --_ring focus, --_avbg / --_avfg / --_avr the initials, --_ts the
# title's size, --_py / --_px a cell's padding, --_ps / --_pi the first and the other columns' start padding, --_task /
# --_who / --_st the three text columns, --_day the least width of one day before the chart scrolls).
# when: the dates are written under each bar (else they are visually hidden). fold: under 400px of container width
# the Owner and Status columns fold into a line under each task name (else the chart scrolls with the names pinned).
# extra: further rules, {c} = the look. forced: more rules inside the forced-colors block.
_TOP = "--_va: top; --_by: calc(var(--_py) * var(--_k) + 10px);"
LOOKS = [
    dict(id="hairline", name="Hairline", family="Line", when=True, fold=True,
         vars=("--_bw: 0px; --_r: 0px; --_ps: 0px; --_bar: var(--fg, #111318); --_bh: 6px; --_ms: 10px; --_now: var(--accent, #2f62e8); --_nowfg: var(--on-accent, #ffffff); "
               "--_ok: var(--fg, #111318); --_late: var(--fg, #111318); --_bad: var(--fg, #111318); " + _TOP),
         extra=[".{c}__col { border-block-end-color: var(--_fg); }  .{c}__gname { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; }"],
         note="No frame and no fill: hairlines between the rows, thin ink bars, and the dates written under every bar. The only colour is the today line and its flag. The reference chart for a plan inside a page or a document."),
    dict(id="pills", name="Soft pills", family="Soft", when=False, fold=True,
         vars=("--_r: 16px; --_bh: 22px; --_ms: 14px; --_py: 9px; --_st: 116px; --_rule: transparent; --_grid: transparent; --_head: var(--bg-2, #f4f5f7); --_hfg: " + _ON2 + "; "
               "--_avbg: var(--_soft); --_avfg: var(--fg, #111318);"),
         extra=[".{c}__state { padding: 2px 10px 2px 8px; border-radius: 999px; background-color: color-mix(in srgb, var(--_sc, var(--_mut)) 12%, var(--_bg)); "
                "color: color-mix(in srgb, var(--_sc, var(--_fg)) 80%, var(--_fg)); font-size: 12px; font-weight: 600; }  .{c}__ico { color: inherit; }  .{c}__now { border-radius: 999px; }"],
         forced=".{c}__state { border: 1px solid CanvasText; }",
         note="A rounded card with tall pill bars in a tint of the accent, each owner as initials in a circle and the status as a soft chip. No rules and no grid: the bars carry the picture. For a friendly team plan or a client-facing timeline."),
    dict(id="mono", name="Mono schedule", family="Mono", when=False, fold=False,
         vars=("--_r: 4px; --_bh: 10px; --_cr: 0px; --_ms: 9px; --_py: 5px; --_px: 8px; --_pi: 8px; --_ts: 13px; --_task: 124px; --_st: 124px; --_bar: var(--fg, #111318); --_grid: var(--line, #e5e7eb); "
               "--_now: var(--accent, #2f62e8); --_nowfg: var(--on-accent, #ffffff); --_ok: var(--fg, #111318); --_late: var(--fg, #111318); --_bad: var(--fg, #111318); --_avfg: var(--fg, #111318);"),
         extra=[".{c} { font-family: " + _MONO + "; font-size: 12px; line-height: 18px; }  .{c}__col { font-size: 11px; letter-spacing: .04em; text-transform: uppercase; }",
                ".{c}__col:not(:last-child), .{c}__task, .{c}__who, .{c}__status, .{c}__gname, .{c}__gmeta { border-inline-end: 1px solid var(--_bd); }",
                ".{c}__grow > * { --_mut: " + _ON2 + "; --_sf: var(--bg-2, #f4f5f7); background-color: var(--bg-2, #f4f5f7); }  .{c}__state, .{c}__dep, .{c}__detail, .{c}__gmeta { font-size: 12px; }",
                ".{c}__avatar { inline-size: auto; block-size: auto; font-size: 12px; font-weight: 400; }"],
         note="Monospace at 12px in tight rows with a rule round every cell, square ink bars and the group rows on grey. It keeps every column at any width and scrolls sideways with the task names pinned. For engineers and schedulers who read the chart as a table first."),
    dict(id="lanes", name="Swimlanes", family="Grouped", when=True, fold=False,
         vars=("--_bw: 0px; --_r: 0px; --_ps: 14px; --_ts: 18px; --_bh: 20px; --_cr: 6px; --_ms: 14px; --_rule: transparent; --_cell: var(--bg-2, #f4f5f7); "
               "--_hov: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7)); --_now: var(--fg, #111318); " + _TOP),
         extra=[".{c}__group { --_mut: " + _ON2 + "; }  .{c}__group::before { content: \"\"; display: table-row; block-size: 8px; }",
                ".{c}__group > tr:first-child > :first-child { border-start-start-radius: 10px; }  .{c}__group > tr:first-child > :last-child { border-start-end-radius: 10px; }",
                ".{c}__group > tr:last-child > :first-child { border-end-start-radius: 10px; }  .{c}__group > tr:last-child > :last-child { border-end-end-radius: 10px; }",
                ".{c}__gname { font-size: 15px; }  .{c}__bar--progress, .{c}__bar--done, .{c}__bar--late { border-color: transparent; }"],
         forced=".{c}__group > tr > * { border-block-end: 1px solid CanvasText; }",
         note="Each group is its own grey band with space between, a larger title and chunky bars with the dates written under them. It reads as a roadmap of workstreams more than a table of tasks; at a narrow width it scrolls sideways."),
    dict(id="inverted", name="Night board", family="Inverted", when=False, fold=True,
         vars=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); --_bd: color-mix(in srgb, var(--bg, #ffffff) 24%, var(--fg, #111318)); "
               "--_bw: 0px; --_r: 14px; --_bh: 10px; --_bar: var(--bg, #ffffff); --_hov: color-mix(in srgb, var(--bg, #ffffff) 10%, var(--fg, #111318)); --_grid: color-mix(in srgb, var(--bg, #ffffff) 16%, transparent); --_wk: color-mix(in srgb, var(--bg, #ffffff) 10%, transparent); "
               "--_ok: var(--bg, #ffffff); --_late: var(--bg, #ffffff); --_bad: var(--bg, #ffffff); --_avfg: var(--bg, #ffffff);"),
         extra=[".{c}__avatar { border: 1px solid color-mix(in srgb, var(--_fg) 55%, var(--_bg)); }"],
         note="The page's colours swapped: a dark board on a light page, a light one on a dark page. Fill and ink both come from the tokens, so they flip together, and nothing on it uses the accent or a status colour: bars, icons and the today line are one ink. For a wall display or a dashboard tile."),
    dict(id="brutalist", name="Brutalist", family="Playful", when=True, fold=True,
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0px; --_rule: var(--fg, #111318); --_bar: var(--fg, #111318); --_bh: 16px; --_cr: 0px; "
               "--_grid: color-mix(in srgb, var(--fg, #111318) 24%, transparent); --_st: 124px; --_ok: var(--fg, #111318); --_late: var(--fg, #111318); --_bad: var(--fg, #111318); --_ring: var(--fg, #111318); "
               "--_avbg: var(--fg, #111318); --_avfg: var(--_bg); --_avr: 0; " + _TOP),
         extra=[".{c} { font-family: " + _MONO + "; font-size: 12px; line-height: 18px; }  .{c}__scroll { margin: 0 4px 4px 0; box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__title, .{c}__col { letter-spacing: 0; text-transform: uppercase; }  .{c}__state, .{c}__dep, .{c}__detail { font-size: 12px; }",
                ".{c}__grow > * { --_fg: #111318; --_mut: #3d4048; --_sf: #ffd23f; background-color: #ffd23f; color: #111318; }  .{c}__now { border: 2px solid #111318; background-color: #ffd23f; color: #111318; }"],
         note="Monospace on cream in a 2px frame with a hard shadow, ink rules and square ink bars; the group rows and the today flag are yellow with dark ink in both themes. Loud on purpose: one chart on a page with a personality."),
]
FAMILIES = ["Line", "Soft", "Mono", "Grouped", "Inverted", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 14px; "
        "--_cell: var(--_bg); --_sf: var(--_cell); --_head: var(--_bg); --_hfg: var(--_mut); --_rule: var(--_bd); --_hov: color-mix(in srgb, var(--_fg) 4%, var(--_bg)); "
        "--_grid: color-mix(in srgb, var(--fg, #111318) 10%, transparent); --_wk: color-mix(in srgb, var(--fg, #111318) 6%, transparent); "
        "--_bar: var(--accent, #2f62e8); --_soft: color-mix(in srgb, var(--_bar) 18%, var(--_bg)); --_bh: 12px; --_cr: 999px; --_ms: 12px; --_by: 50%; --_va: middle; "
        "--_now: var(--_fg); --_nowfg: var(--_bg); --_ok: var(--success, #067647); --_late: var(--warning, #b54708); --_bad: var(--danger, #b42318); --_ring: var(--accent, #2f62e8); "
        "--_avbg: transparent; --_avfg: var(--_mut); --_avr: 50%; --_ts: 16px; --_py: 10px; --_px: 14px; --_ps: var(--_px); --_pi: 0px; --_task: 132px; --_who: 36px; --_st: 108px; --_day: 4.2px;")
_PRINT = ("--_bg: #fff; --_fg: #000; --_mut: #444; --_cell: #fff; --_head: #fff; --_hfg: #444; --_rule: #999; --_grid: #ccc; --_wk: #eee; --_bar: #000; --_soft: #ddd; --_now: #000; --_nowfg: #fff; "
          "--_ok: #000; --_late: #000; --_bad: #000; --_avbg: #fff; --_avfg: #000;")
_GRID = "repeating-linear-gradient(var(--_to, to right), var(--_grid) 0 1px, transparent 1px calc(var(--_g) * var(--_u)))"


def look_css(L):
    c = f"gantt-{L['id']}"
    lines = [
        ".{c} { --_k: var(--density, 1); " + _DEF + " " + L["vars"] + " position: relative; container-type: inline-size; box-sizing: border-box; width: 520px; max-width: 100%; "
        "color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }  .{c}:dir(rtl) { --_to: to left; }",
        # the frame: a named region that scrolls sideways when the dates don't fit, and takes focus so the arrow keys can scroll it
        ".{c}__scroll { position: relative; overflow-x: auto; border: var(--_bw) solid var(--_bd); border-radius: var(--_r); background-color: var(--_bg); color: var(--_fg); }",
        ".{c}__scroll:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        ".{c}--pinned .{c}__scroll { max-block-size: 320px; overflow-y: auto; }  .{c}--pinned .{c}__col { position: sticky; inset-block-start: 0; z-index: 3; }  .{c}--pinned .{c}__col--task { z-index: 4; }",
        # the table: three text columns of a fixed width, and the track takes the rest. --_u is one day of the track
        ".{c}__table { --_u: calc(100% / var(--_n)); --_gl: " + _GRID + "; table-layout: fixed; inline-size: 100%; min-inline-size: calc(var(--_task) + var(--_who) + var(--_st) + var(--_n) * var(--_day)); "
        "border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }",
        ".{c}__caption { padding-block: calc(16px * var(--_k)) calc(12px * var(--_k)); text-align: start; }",
        ".{c}__cap { position: sticky; inset-inline-start: 0; display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 12px; box-sizing: border-box; inline-size: fit-content; "
        "max-inline-size: calc(100cqi - 2 * var(--_bw)); padding-inline: var(--_ps) var(--_px); }",
        ".{c}__title { font-size: var(--_ts); font-weight: 650; line-height: 1.35; letter-spacing: -.01em; overflow-wrap: anywhere; }  .{c}__range, .{c}__off { color: var(--_mut); font-size: 12px; line-height: 18px; }  .{c}__off { flex-basis: 100%; }",
        ".{c}__col { box-sizing: border-box; padding-block: calc(8px * var(--_k)); padding-inline: var(--_pi) var(--_px); border-block-end: 1px solid var(--_rule); background-color: var(--_head); color: var(--_hfg); "
        "font-size: 12px; font-weight: 600; line-height: 16px; text-align: start; vertical-align: bottom; white-space: nowrap; }",
        ".{c}__col--task { inline-size: var(--_task); padding-inline-start: var(--_ps); }  .{c}__col--who { inline-size: var(--_who); }  .{c}__col--status { inline-size: var(--_st); }  .{c}__col--time { padding: 0; }",
        # the task names stay in view while the dates scroll under them
        ".{c}__col--task, .{c}__task, .{c}__gname { position: sticky; inset-inline-start: 0; z-index: 2; }",
        # the scale: one tick per week (or per day), and the today flag above it
        ".{c}__scale { position: relative; display: block; }  .{c}__table--now .{c}__scale { padding-block-start: 20px; }  .{c}__ticks { display: flex; }",
        ".{c}__tick { flex: 1 1 0; min-inline-size: 0; padding-block: 2px calc(6px * var(--_k)); padding-inline-start: 4px; border-inline-start: 1px solid var(--_grid); font-size: 11px; line-height: 16px; --_sf: var(--_head); text-shadow: 1px 0 var(--_sf), -1px 0 var(--_sf), 2px 0 var(--_sf), -2px 0 var(--_sf), 0 1px var(--_sf), 0 -1px var(--_sf); }  .{c}__ticks { position: relative; z-index: 1; }  .{c}__ticks--day .{c}__tick { padding-inline-start: 2px; }",
        ".{c}__now { position: absolute; inset-block-start: 0; inset-inline-start: calc((var(--_t) + .5) * var(--_u)); padding: 0 6px; background-color: var(--_now); color: var(--_nowfg); font-size: 11px; font-weight: 600; line-height: 16px; }",
        ".{c}__now--end { inset-inline: auto calc((var(--_n) - var(--_t) - .5) * var(--_u)); }",
        ".{c}__table--now .{c}__lane::after, .{c}__table--now .{c}__scale::after { content: \"\"; position: absolute; inset-block: 0 -1px; inset-inline-start: calc((var(--_t) + .5) * var(--_u) - 1px); inline-size: 2px; background-color: var(--_now); }",
        # rows
        ".{c}__task, .{c}__who, .{c}__status, .{c}__track, .{c}__gname, .{c}__gmeta { box-sizing: border-box; padding-block: calc(var(--_py) * var(--_k)); padding-inline: var(--_pi) var(--_px); border-block-end: 1px solid var(--_rule); "
        "background-color: var(--_cell); font-weight: 400; text-align: start; vertical-align: var(--_va); transition: background-color .12s; }",
        ".{c}__task, .{c}__gname { padding-inline-start: var(--_ps); }  .{c}__track { position: relative; padding-inline: 0; }  .{c}__group:last-child > tr:last-child > * { border-block-end: 0; }",
        ".{c}__row:hover > * { background-color: var(--_hov); }",
        ".{c}__name { display: block; font-weight: 500; overflow-wrap: anywhere; }  .{c}__gname { font-weight: 650; letter-spacing: -.01em; overflow-wrap: anywhere; }",
        ".{c}__dep, .{c}__fold, .{c}__detail, .{c}__gmeta { color: var(--_mut); font-size: 12px; line-height: 16px; }  .{c}__dep, .{c}__detail { display: block; }  .{c}__fold { display: none; }",
        ".{c}__who { white-space: nowrap; }  .{c}__avatar { display: inline-grid; place-items: center; box-sizing: border-box; inline-size: 24px; block-size: 24px; border-radius: var(--_avr); background-color: var(--_avbg); "
        "color: var(--_avfg); font-size: 11px; font-weight: 600; line-height: 1; vertical-align: middle; }",
        ".{c}__owner { display: inline-block; max-inline-size: calc(100% - 32px); vertical-align: middle; white-space: normal; overflow-wrap: anywhere; }  .{c}__avatar + .{c}__owner { margin-inline-start: 8px; }",
        # the status is a word and an icon whose shape differs for each; colour only repeats it
        ".{c}__state { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 500; }  .{c}__ico { flex: none; color: var(--_sc, currentColor); }",
        ".{c}__row--done { --_sc: var(--_ok); }  .{c}__row--late { --_sc: var(--_late); }  .{c}__row--blocked { --_sc: var(--_bad); }",
        # the track: week lines behind, then a bar from --_s to --_e. Planned is hollow, done is solid, the part done is filled, blocked is dashed
        ".{c}__lane { position: absolute; inset: 0; background-image: var(--_gl); }",
        ".{c}--weekend .{c}__lane { background-image: var(--_gl), repeating-linear-gradient(var(--_to, to right), transparent 0 calc(5 * var(--_u)), var(--_wk) calc(5 * var(--_u)) calc(7 * var(--_u))); }",
        ".{c}__bar { position: absolute; inset-block-start: var(--_by); inset-inline-start: calc(var(--_s) * var(--_u)); box-sizing: border-box; inline-size: calc((var(--_e) - var(--_s)) * var(--_u)); min-inline-size: 4px; "
        "block-size: var(--_bh); margin-block-start: calc(var(--_bh) / -2); overflow: hidden; border: 1.5px solid var(--_bar); border-radius: var(--_cr); background-color: var(--_soft); }",
        ".{c}__bar::before { content: \"\"; position: absolute; inset-block: 0; inset-inline-start: 0; inline-size: calc(var(--_p, 0) * 1%); background-color: var(--_bar); }",
        ".{c}__bar--planned, .{c}__bar--blocked { background-color: var(--_cell); }  .{c}__bar--blocked { border-style: dashed; }",
        # late: the days past the end date, hatched, from the bar to today
        ".{c}__bar--over { border-inline-start: 0; border-color: var(--_late); border-start-start-radius: 0; border-end-start-radius: 0; background-color: var(--_cell); "
        "background-image: repeating-linear-gradient(135deg, var(--_late) 0 2px, transparent 2px 5px); }",
        ".{c}__bar--mile { inset-inline-start: calc((var(--_s) + .5) * var(--_u)); inline-size: var(--_ms); min-inline-size: 0; block-size: var(--_ms); margin-block-start: calc(var(--_ms) / -2); "
        "margin-inline-start: calc(var(--_ms) / -2); border-radius: 2px; rotate: 45deg; }",
        ".{c}__bar--sum { block-size: 7px; margin-block-start: -3px; border: 0; border-radius: 0; background-color: var(--_fg); clip-path: polygon(0 0, 100% 0, 100% 100%, calc(100% - 4px) 55%, 4px 55%, 0 100%); }",
        ".{c}__bar--cs { border-inline-start: 0; border-start-start-radius: 0; border-end-start-radius: 0; }  .{c}__bar--ce { border-inline-end: 0; border-start-end-radius: 0; border-end-end-radius: 0; }",
        # the dates as text, under the bar or visually hidden; a task outside the dates shown has no bar and keeps them
        ".{c}__when { position: relative; z-index: 1; display: block; padding-inline: calc(var(--_s) * var(--_u)) 4px; color: var(--_mut); font-size: 11px; line-height: 16px; text-shadow: 1px 0 var(--_sf), -1px 0 var(--_sf), 2px 0 var(--_sf), -2px 0 var(--_sf), 0 1px var(--_sf), 0 -1px var(--_sf); }  .{c}__when time { white-space: nowrap; }",
        ".{c}__when--end { padding-inline: 4px calc((var(--_n) - var(--_e)) * var(--_u)); text-align: end; }  .{c}__when--out { padding-inline-start: 6px; }",
        (".{c}__when:not(.{c}__when--out) { padding-block-start: calc(14px + max(var(--_bh), var(--_ms)) / 2); }" if L["when"] else ".{c}__when:not(.{c}__when--out) { " + _HIDE + " }"),
        # nothing to show yet, and loading: bones at the frame's size, hidden from screen readers, with one sentence said instead
        ".{c}__empty { display: grid; justify-items: center; gap: 4px; padding: calc(40px * var(--_k)) 16px; text-align: center; }  .{c}__empty-title { margin: 0; font-weight: 600; }  .{c}__empty-text { margin: 0; color: var(--_mut); font-size: 13px; }",
        ".{c}__bones { display: grid; gap: calc(18px * var(--_k)); padding: calc(20px * var(--_k)) 16px; }",
        ".{c}__bone { display: block; block-size: var(--_bh); margin-inline-start: calc(var(--_s) * 1%); inline-size: calc((var(--_e) - var(--_s)) * 1%); border-radius: var(--_cr); background-color: color-mix(in srgb, currentColor 14%, transparent); "
        "animation: {c}-wait 1.4s ease-in-out infinite alternate; }",
        "@keyframes {c}-wait { to { opacity: .45; } }",
        ".{c}__sr { " + _HIDE + " }",
    ]
    lines += L.get("extra", [])
    lines += [
        # the owner's name shows beside the initials when there is room for it
        "@container (max-width: 639px) { .{c}__owner { " + _HIDE + " } }",
        "@container (min-width: 640px) { .{c}__table { --_who: 152px; --_day: 5px; } }",
        # a narrow container: Owner and Status fold into a line under each name, or the chart scrolls with the names pinned
        ("@container (max-width: 400px) { .{c}__table { --_task: 118px; --_who: 0px; --_st: 0px; --_day: 4px; } .{c}__col--who, .{c}__col--status, .{c}__who, .{c}__status, .{c}__gmeta { display: none; } .{c}__fold { display: block; } }"
         if L["fold"] else "@container (max-width: 400px) { .{c}__table { --_task: 112px; } }"),
        "@media (prefers-reduced-motion: reduce) { .{c}__bone { animation: none; } .{c}__task, .{c}__who, .{c}__status, .{c}__track { transition: none; } }",
        "@media (forced-colors: active) { .{c}__scroll { border: 1px solid CanvasText; } .{c}__scroll:focus-visible { outline-color: Highlight; } .{c}__bar { border-color: CanvasText; background-color: Canvas; } "
        ".{c}__bar::before, .{c}__bar--sum { background-color: CanvasText; } .{c}__bar--over { border-style: dotted; background-image: none; } "
        ".{c}__table--now .{c}__lane::after, .{c}__table--now .{c}__scale::after { background-color: Highlight; } .{c}__now { background-color: Highlight; color: HighlightText; } "
        ".{c}__avatar { border: 1px solid CanvasText; } .{c}__bone { background-color: GrayText; } " + L.get("forced", "") + " }",
        # paper: the whole track without scrolling, nothing pinned, black on white whatever the theme, and no row split across pages
        "@media print { .{c} { width: auto; max-width: none; } .{c}__scroll { " + _PRINT + " overflow: visible; max-block-size: none; border-color: #999; background: none; color: #000; box-shadow: none; } "
        ".{c}__table { min-inline-size: 0; } .{c}__col--task, .{c}__task, .{c}__gname, .{c}__cap, .{c}--pinned .{c}__col { position: static; } .{c}__group, .{c}__grow > * { --_mut: #444; } .{c}__row, .{c}__grow { break-inside: avoid; } "
        ".{c}__lane, .{c}__bar, .{c}__now { -webkit-print-color-adjust: exact; print-color-adjust: exact; } }",
    ]
    return "\n".join(x.replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every project, task and person here is invented. A task has real ISO dates; where its bar sits is worked out from them.
def _w(name, ini):
    return dict(name=name, ini=ini)


def _t(name, start, end, status, who=None, pct=0, after="", mile=False, alt=None):
    """One task. end is its last day (inclusive); a milestone is one day. alt: what changes in a phase (the Late and
    Due today states), so the same plan can be shown going wrong."""
    return dict(name=name, start=start, end=end, status=status, who=who, pct=pct, after=after, mile=mile, alt=alt or {})


def _g(name, *tasks):
    return dict(name=name, tasks=list(tasks))


MIRA, TOMAS, INES, JO = _w("Mira Rao", "MR"), _w("Tomas Lind", "TL"), _w("Ines Okoro", "IO"), _w("Jo Albrecht", "JA")
_LATE = dict(late=dict(status="late", pct=60))
_STUCK = dict(late=dict(status="blocked"), due=dict(pct=90))
_DUE = dict(due=dict(status="progress", pct=40))
GROUPS = [
    _g("Design",
       _t("Wireframes", "2027-03-01", "2027-03-09", "done", MIRA),
       _t("Design review", "2027-03-10", "2027-03-12", "done", TOMAS, after="Wireframes", alt=_LATE)),
    _g("Build",
       _t("Page templates", "2027-03-15", "2027-03-31", "progress", INES, pct=25, after="Design review", alt=_STUCK),
       _t("Content migration", "2027-03-24", "2027-04-06", "planned", JO, alt=_DUE),
       _t("Go live", "2027-04-09", "2027-04-09", "planned", TOMAS, after="Content migration", mile=True)),
]

BASE = dict(
    title="Website relaunch", start="2027-03-01", weeks=6, unit="week", today="2027-03-18",
    months=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    date_fmt="{d} {mon}", tick_fmt="{d}", year_fmt="{date} {y}", range_fmt="{a} to {b}",
    today_fmt="Today, {date}", today_before="Today, {date}, is before the first day shown", today_after="Today, {date}, is after the last day shown",
    cols=["Task", "Owner", "Status", "Timeline"],
    status_labels=dict(planned="Planned", progress="In progress", done="Done", late="Late", blocked="Blocked"),
    late_one="by 1 day", late_many="by {n} days", pct_fmt="{p}%", due_note="due today", after_fmt="after {name}", mile="Milestone",
    group_fmt="{done} of {n} done", nobody="No owner",
    loading_text="Loading plan…", empty_title="No tasks yet", empty_text="Tasks with a start and an end date are drawn here.",
    groups=GROUPS, phase="",
    caption_on=True, who_on=True, groups_on=True, today_on=True, weekend_on=False, pinned=False, empty=False, loading=False,
)


def esc(s):
    return _h.escape(str(s))


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def dayno(iso):
    """Days since 1 January 1970 for an ISO date, in whole numbers only (so the browser gets the same figure)."""
    y, mo, d = int(iso[0:4]), int(iso[5:7]), int(iso[8:10])
    if mo <= 2:
        y -= 1
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (mo + (-3 if mo > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil(z):
    """The year, month and day of a day number: dayno() backwards."""
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    mo = mp + 3 if mp < 10 else mp - 9
    return (yoe + era * 400 + (1 if mo <= 2 else 0), mo, d)


def iso(z):
    y, mo, d = civil(z)
    return str(y).rjust(4, "0") + "-" + str(mo).rjust(2, "0") + "-" + str(d).rjust(2, "0")


def fmt(z, m, year=False):
    """A day in the plan's own words: 18 Mar, or 11 Apr 2027 where the year is wanted."""
    y, mo, d = civil(z)
    s = fill(m["date_fmt"], d=str(d), mon=m["months"][mo - 1], mo=str(mo))
    return fill(m["year_fmt"], date=s, y=str(y)) if year else s


def when(z, m, year=False):
    return f'<time datetime="{iso(z)}">{esc(fmt(z, m, year))}</time>'


def render(look, m, uid="gantt"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts. The chart has
    no ids (the region is named with aria-label), so uid is only kept for the signature the page's renderers share."""
    m = {**BASE, **m}
    c = f"gantt-{look['id']}"
    attrs = ""
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    mods = ""
    if m.get("weekend_on"):
        mods += f" {c}--weekend"
    if m.get("pinned"):
        mods += f" {c}--pinned"
    if m.get("loading"):
        bones = "".join(f'<span class="{c}__bone" style="--_s: {b[0]}; --_e: {b[1]}"></span>' for b in BONES)
        return "\n".join([
            f'<div class="{c} {c}--loading"{attrs}>',
            f'  <div class="{c}__scroll" aria-busy="true">',
            f'    <div class="{c}__bones" aria-hidden="true">{bones}</div>',
            "  </div>",
            # beside the busy frame, never inside it: a busy region silences the live regions it holds
            f'  <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>',
            "</div>"])
    groups = m["groups"]
    if m.get("empty") or not any(g["tasks"] for g in groups):
        return "\n".join([
            f'<div class="{c} {c}--empty"{attrs}>',
            f'  <div class="{c}__scroll">',
            f'    <div class="{c}__empty"><p class="{c}__empty-title">{esc(m["empty_title"])}</p><p class="{c}__empty-text">{esc(m["empty_text"])}</p></div>',
            "  </div>",
            "</div>"])
    # the scale: whole weeks from a Monday, n days in all; a tick every g days
    day = m["unit"] == "day"
    z0 = dayno(m["start"])
    z0 -= (z0 + 3) % 7
    n = m["weeks"] * 7
    g = 1 if day else 7
    zt = dayno(m["today"])
    ti = zt - z0
    now = bool(m.get("today_on")) and 0 <= ti < n

    def place(zs, ze):
        """A span of days as columns of the scale: first column, last column + 1, whether it is off the scale, and
        whether its start or end is cut off."""
        s, e = zs - z0, ze - z0 + 1
        s2, e2 = max(0, s), min(n, e)
        if e2 <= s2:
            return [0, 0, True, False, False]
        return [s2, e2, False, s < 0, e > n]

    def label(zs, ze, p):
        d = when(zs, m) if zs == ze else esc(m["range_fmt"]).replace("{a}", when(zs, m)).replace("{b}", when(ze, m))
        mod = f" {c}__when--out" if p[2] else f" {c}__when--end" if p[0] + p[1] > n else ""
        return f'<span class="{c}__when{mod}">{d}</span>'

    # the caption names the plan, says which dates are shown and, for screen readers, which day is today
    said = ""
    if m.get("today_on"):
        if now:
            said = f' <span class="{c}__sr">' + esc(m["today_fmt"]).replace("{date}", when(zt, m)) + "</span>"
        else:
            said = f' <span class="{c}__off">' + esc(m["today_after"] if ti >= n else m["today_before"]).replace("{date}", when(zt, m)) + "</span>"
    cap = f"{c}__caption" + ("" if m.get("caption_on") else f" {c}__sr")
    shown = esc(m["range_fmt"]).replace("{a}", when(z0, m)).replace("{b}", when(z0 + n - 1, m, True))
    out = [f'<div class="{c}{mods}"{attrs}>',
           f'  <div class="{c}__scroll" role="region" aria-label="{esc(m["title"])}" tabindex="0">',
           f'    <table class="{c}__table' + (f" {c}__table--now" if now else "") + f'" style="--_n: {n}; --_g: {g}' + (f"; --_t: {ti}" if now else "") + '">',
           f'      <caption class="{cap}"><span class="{c}__cap"><span class="{c}__title">{esc(m["title"])}</span> <span class="{c}__range">{shown}</span>{said}</span></caption>']
    # the header row: the last column's header is the scale, written as text
    cols = m["cols"]
    flag = ""
    if now:
        flag = f'<span class="{c}__now' + (f" {c}__now--end" if ti * 2 >= n else "") + '">' + esc(m["today_fmt"]).replace("{date}", esc(fmt(zt, m))) + "</span>"
    ticks = ""
    prev = 0
    for i in range(0, n, g):
        mo = civil(z0 + i)[1]
        t = fill(m["tick_fmt"], d=str(civil(z0 + i)[2])) if day or mo == prev else fmt(z0 + i, m)
        prev = mo
        ticks += f'<span class="{c}__tick">{esc(t)}</span>'
    who_h = f'<th class="{c}__col {c}__col--who" scope="col"><span class="{c}__owner">{esc(cols[1])}</span></th>' if m.get("who_on") else ""
    out.append(f'      <thead class="{c}__head"><tr><th class="{c}__col {c}__col--task" scope="col">{esc(cols[0])}</th>{who_h}<th class="{c}__col {c}__col--status" scope="col">{esc(cols[2])}</th>'
               f'<th class="{c}__col {c}__col--time" scope="col"><span class="{c}__sr">{esc(cols[3])}</span><span class="{c}__scale" aria-hidden="true">{flag}'
               f'<span class="{c}__ticks' + (f" {c}__ticks--day" if day else "") + f'">{ticks}</span></span></th></tr></thead>')
    # the rows: one <tbody> per group (or one for the whole plan), a heading row, then a row per task
    if m.get("groups_on"):
        sections = groups
    else:
        sections = [dict(name="", tasks=[t for g2 in groups for t in g2["tasks"]])]
    for gr in sections:
        if not gr["tasks"]:
            continue
        rows = []
        done = 0
        lo = hi = 0
        for k, t in enumerate(gr["tasks"]):
            alt = t["alt"].get(m["phase"], {})
            st = "done" if m["phase"] == "done" else alt.get("status", t["status"])
            if st not in STATUSES:
                st = "planned"
            mile = bool(t["mile"])
            zs = dayno(t["start"])
            ze = zs if mile else dayno(t["end"])
            if st == "done":
                done += 1
            if k == 0 or zs < lo:
                lo = zs
            if k == 0 or ze > hi:
                hi = ze
            pct = 100 if st == "done" else alt.get("pct", t["pct"]) if st in ("progress", "late") else 0
            p = place(zs, ze)
            late = zt - ze
            # what the row says after the status word: milestone, how late, how far, due today
            notes = []
            if mile:
                notes.append(m["mile"])
            if st == "late" and late > 0:
                notes.append(m["late_one"] if late == 1 else fill(m["late_many"], n=str(late)))
            if st in ("progress", "late") and not mile:
                notes.append(fill(m["pct_fmt"], p=str(pct)))
            if ze == zt and st != "done":
                notes.append(m["due_note"])
            bars = ""
            if not p[2]:
                bars = (f'<span class="{c}__bar {c}__bar--{st}' + (f" {c}__bar--mile" if mile else "") + (f" {c}__bar--cs" if p[3] and not mile else "")
                        + (f" {c}__bar--ce" if p[4] and not mile else "") + '"></span>')
            if st == "late" and late > 0 and not mile:
                o = place(ze + 1, zt)
                if not o[2]:
                    bars += f'<span class="{c}__bar {c}__bar--over" style="--_s: {o[0]}; --_e: {o[1]}; --_p: 0"></span>'
            dep = f'<span class="{c}__dep">{esc(fill(m["after_fmt"], name=t["after"]))}</span>' if t["after"] else ""
            fold = SEP.join([m["status_labels"][st]] + notes + ([t["who"]["name"]] if t["who"] else []))
            who = ""
            if m.get("who_on"):
                if t["who"]:
                    who = f'<td class="{c}__who"><span class="{c}__avatar" aria-hidden="true">{esc(t["who"]["ini"])}</span><span class="{c}__owner">{esc(t["who"]["name"])}</span></td>'
                else:
                    who = f'<td class="{c}__who"><span class="{c}__owner">{esc(m["nobody"])}</span></td>'
            detail = f'<span class="{c}__detail">{esc(SEP.join(notes))}</span>' if notes else ""
            rows.append(f'        <tr class="{c}__row {c}__row--{st}"><th class="{c}__task" scope="row"><span class="{c}__name">{esc(t["name"])}</span>{dep}<span class="{c}__fold">{esc(fold)}</span></th>{who}'
                        f'<td class="{c}__status"><span class="{c}__state">' + SVG.replace("{c}", c).replace("{p}", ICONS[st]) + f'{esc(m["status_labels"][st])}</span>{detail}</td>'
                        f'<td class="{c}__track" style="--_s: {p[0]}; --_e: {p[1]}; --_p: {pct}"><span class="{c}__lane">{bars}</span>{label(zs, ze, p)}</td></tr>')
        out.append(f'      <tbody class="{c}__group">')
        if m.get("groups_on") and gr["name"]:
            p = place(lo, hi)
            bar = "" if p[2] else f'<span class="{c}__bar {c}__bar--sum"></span>'
            out.append(f'        <tr class="{c}__grow"><th class="{c}__gname" scope="rowgroup">{esc(gr["name"])}</th><td class="{c}__gmeta"' + (' colspan="2"' if m.get("who_on") else "") + ">"
                       + esc(fill(m["group_fmt"], done=str(done), n=str(len(gr["tasks"])))) + "</td>"
                       f'<td class="{c}__track" style="--_s: {p[0]}; --_e: {p[1]}"><span class="{c}__lane">{bar}</span>{label(lo, hi, p)}</td></tr>')
        out += rows
        out.append("      </tbody>")
    out += ["    </table>", "  </div>", "</div>"]
    return "\n".join(out)


def _text(s):
    return _re.sub(r"<[^>]+>", "", s).strip()


def named(html):
    """The chart is a region with the title as its name that can take focus (or it says it is loading, or empty); the table
    has a caption and every header and cell holds text; every task row has a row header, its status as a word beside
    a hidden icon, and its dates as text; every date is a <time> with a machine date."""
    head = html.split(">")[0]
    if "--loading" in head:
        return bool(_re.search(r'role="status">[^<\s]', html))
    if "--empty" in head:
        return bool(_re.search(r'__empty-title">[^<\s]', html))
    if not _re.search(r'role="region" aria-label="[^"\s][^"]*" tabindex="0"', html):
        return False
    if not _re.search(r'<caption class="[^"]*"><span class="[^"]*__cap"><span class="[^"]*__title">[^<\s]', html):
        return False
    cells = _re.findall(r"<t[hd] [^>]*>(.*?)</t[hd]>", html, flags=_re.S)
    if not cells or any(not _text(x) for x in cells):
        return False
    rows = _re.findall(r'<tr class="[^"]*__row [^"]*">(.*?)</tr>', html, flags=_re.S)
    for r in rows:
        if 'scope="row"' not in r:
            return False
        if not _re.search(r'__state"><svg [^>]*aria-hidden="true"[^>]*>.*?</svg>[^<\s]', r):
            return False
        if not _re.search(r'__when[^"]*">(?:<time|[^<\s])', r):
            return False
    if not rows:
        return False
    return all(_re.match(r' datetime="\d{4}-\d{2}-\d{2}">[^<\s]', x) for x in _re.findall(r"<time([^<]*)", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", "focus-visible", "position: sticky", "inset-inline-start", "overflow-x: auto", "table-layout: fixed", "__bar--planned", "__bar--blocked", "__bar--over",
                "__bar--mile", "__bar--sum", "__now", "__when", "__fold", "__bone", "tabular-nums", "container-type", "@container", "@media print", "break-inside: avoid",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="done", name="All done", m=dict(phase="done", today="2027-04-09")),
    dict(id="late", name="Late", m=dict(phase="late")),
    dict(id="today", name="Due today", m=dict(phase="due", today="2027-03-31")),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "late", "today", "empty")

_LONGW = _w("Ines Okoro-Castellanos", "IO")
LONG = dict(
    title="Website relaunch and content migration for the Marlowe Dental Group patient portal",
    groups=[
        _g("Design and research with the clinic teams",
           _t("Wireframes for every template, reviewed with reception staff at two clinics", "2027-03-01", "2027-03-09", "done", MIRA),
           _t("Design review and sign-off (reference WEB-2027-0412-RELAUNCH-PHASE-2-SIGNOFF)", "2027-03-10", "2027-03-12", "done", _w("Tomas Lindqvist-Aaltonen", "TL"),
              after="Wireframes for every template, reviewed with reception staff at two clinics", alt=_LATE)),
        _g("Build",
           _t("Page templates, components and the appointment form, with accessibility checks on each", "2027-03-15", "2027-03-31", "progress", _LONGW, pct=25,
              after="Design review and sign-off (reference WEB-2027-0412-RELAUNCH-PHASE-2-SIGNOFF)", alt=_STUCK),
           _t("Content migration from the old site, including redirects for every moved address", "2027-03-24", "2027-04-06", "planned", JO, alt=_DUE),
           _t("Go live, with the old site kept read-only for two weeks", "2027-04-09", "2027-04-09", "planned", TOMAS,
              after="Content migration from the old site, including redirects for every moved address", mile=True)),
    ],
)
_PAULA, _JONAS, _LENA, _KARL = _w("Paula Reinhardt", "PR"), _w("Jonas Weidmann", "JW"), _w("Lena Hartwig", "LH"), _w("Karl Brückner", "KB")
DE = dict(
    lang="de", title="Neustart der Website",
    months=["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."],
    date_fmt="{d}. {mon}", tick_fmt="{d}.", range_fmt="{a} bis {b}",
    today_fmt="Heute, {date}", today_before="Heute, {date}, liegt vor dem ersten gezeigten Tag", today_after="Heute, {date}, liegt nach dem letzten gezeigten Tag",
    cols=["Aufgabe", "Zuständig", "Status", "Zeitachse"],
    status_labels=dict(planned="Geplant", progress="In Arbeit", done="Erledigt", late="Verspätet", blocked="Blockiert"),
    late_one="seit 1 Tag", late_many="seit {n} Tagen", due_note="heute fällig", after_fmt="nach {name}", mile="Meilenstein",
    group_fmt="{done} von {n} erledigt", nobody="Nicht zugewiesen",
    loading_text="Plan wird geladen…", empty_title="Noch keine Aufgaben", empty_text="Aufgaben mit Start- und Enddatum werden hier gezeichnet.",
    groups=[
        _g("Gestaltung",
           _t("Wireframes", "2027-03-01", "2027-03-09", "done", _PAULA),
           _t("Designabnahme", "2027-03-10", "2027-03-12", "done", _JONAS, after="Wireframes", alt=_LATE)),
        _g("Umsetzung",
           _t("Seitenvorlagen", "2027-03-15", "2027-03-31", "progress", _LENA, pct=25, after="Designabnahme", alt=_STUCK),
           _t("Inhalte übertragen", "2027-03-24", "2027-04-06", "planned", _KARL, alt=_DUE),
           _t("Veröffentlichung", "2027-04-09", "2027-04-09", "planned", _JONAS, after="Inhalte übertragen", mile=True)),
    ],
)
_A1, _A2, _A3, _A4 = _w("ميرا راو", "مر"), _w("طارق ليند", "طل"), _w("إيناس أوكورو", "إأ"), _w("جود ألبرت", "جأ")
AR = dict(
    lang="ar", dir="rtl", title="إعادة إطلاق الموقع",
    months=["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    range_fmt="{a} إلى {b}",
    today_fmt="اليوم، {date}", today_before="اليوم، {date}، قبل أول يوم معروض", today_after="اليوم، {date}، بعد آخر يوم معروض",
    cols=["المهمة", "المسؤول", "الحالة", "الجدول الزمني"],
    status_labels=dict(planned="مخطط لها", progress="قيد التنفيذ", done="منجزة", late="متأخرة", blocked="متوقفة"),
    late_one="بيوم واحد", late_many="بـ {n} أيام", due_note="تستحق اليوم", after_fmt="بعد {name}", mile="محطة رئيسية",
    group_fmt="{done} من {n} منجزة", nobody="بلا مسؤول",
    loading_text="جارٍ تحميل الخطة…", empty_title="لا توجد مهام بعد", empty_text="تُرسم هنا المهام التي لها تاريخ بداية وتاريخ نهاية.",
    groups=[
        _g("التصميم",
           _t("المخططات الأولية", "2027-03-01", "2027-03-09", "done", _A1),
           _t("مراجعة التصميم", "2027-03-10", "2027-03-12", "done", _A2, after="المخططات الأولية", alt=_LATE)),
        _g("التنفيذ",
           _t("قوالب الصفحات", "2027-03-15", "2027-03-31", "progress", _A3, pct=25, after="مراجعة التصميم", alt=_STUCK),
           _t("نقل المحتوى", "2027-03-24", "2027-04-06", "planned", _A4, alt=_DUE),
           _t("الإطلاق", "2027-04-09", "2027-04-09", "planned", _A2, after="نقل المحتوى", mile=True)),
    ],
)

CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]

DAYS = dict(start="2027-03-15", weeks=2, unit="day", weekend_on=True)
CONTROLS = [
    dict(id="scale", name="Dates shown", default="six", options=[
        dict(id="six", name="6 weeks", m={}),
        dict(id="twelve", name="12 weeks", m=dict(weeks=12)),
        dict(id="days", name="2 weeks by day", m=DAYS)]),
]

PARTS = [
    dict(id="caption", name="Visible title", on=True, m=dict(caption_on=True), off=dict(caption_on=False)),
    dict(id="who", name="Owner column", on=True, m=dict(who_on=True), off=dict(who_on=False)),
    dict(id="groups", name="Group headings", on=True, m=dict(groups_on=True), off=dict(groups_on=False)),
    dict(id="today", name="Today line", on=True, m=dict(today_on=True), off=dict(today_on=False)),
    dict(id="weekend", name="Weekend tint", m=dict(weekend_on=True)),
    dict(id="pinned", name="Pinned scale, capped height", m=dict(pinned=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Task, status and dates", "always in the row as text")
WIDTH_LABEL = "Container width"
# hover is shown on one task row (the first task of the last group); focus on the scrolling region
FORCE_FIRST = ("__scroll", "__row", {"hover": " tbody:last-of-type > tr:first-child +", "focus": ""})
ANATOMY_DEMO = {}
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__caption": "left", "__col": "top", "__scale": "top", "__now": "top", "__gname": "left", "__task": "left", "__dep": "left", "__who": "top", "__status": "top",
                 "__track": "right", "__bar": "right", "__when": "right"}
ANATOMY_PICK = {"__col": 0, "__task": 1, "__dep": 0, "__who": 0, "__status": 2, "__track": 3, "__bar": 4, "__when": 2}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel control, then state, then the parts switched on.
    The page's render-gantt.js composes the same way; tools/check.py compares the two."""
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
    """What render-gantt.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, statuses=STATUSES, bones=BONES, sep=SEP,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_FLAT = dict(groups_on=False, who_on=False)   # the tasks only: no group rows and no Owner column
_NIA, _OWEN = _w("Nia Pereira", "NP"), _w("Owen Falk", "OF")
MILES = [_g("",
            _t("Beta build", "2027-03-01", "2027-03-16", "done", INES),
            _t("Beta opens", "2027-03-17", "2027-03-17", "done", TOMAS, after="Beta build", mile=True),
            _t("Fixes from the beta", "2027-03-18", "2027-04-02", "progress", INES, pct=30, after="Beta opens"),
            _t("Pricing signed off", "2027-03-26", "2027-03-26", "planned", MIRA, mile=True),
            _t("Launch day", "2027-04-08", "2027-04-08", "planned", TOMAS, after="Fixes from the beta", mile=True))]
CHAIN = [_g("",
            _t("Strip out", "2027-03-01", "2027-03-03", "done", _NIA),
            _t("First fix electrics", "2027-03-04", "2027-03-08", "done", _OWEN, after="Strip out"),
            _t("Plastering", "2027-03-09", "2027-03-12", "done", _NIA, after="First fix electrics"),
            _t("Fit units and worktops", "2027-03-15", "2027-03-23", "progress", _OWEN, pct=40, after="Plastering"),
            _t("Second fix and tiling", "2027-03-24", "2027-04-01", "planned", _NIA, after="Fit units and worktops"))]
MANY = [
    _g("Discovery",
       _t("Stakeholder interviews", "2027-03-01", "2027-03-05", "done", MIRA),
       _t("Content audit", "2027-03-02", "2027-03-10", "done", JO),
       _t("Analytics review", "2027-03-08", "2027-03-11", "done", INES),
       _t("Findings shared", "2027-03-12", "2027-03-12", "done", MIRA, after="Analytics review", mile=True)),
    _g("Design",
       _t("Sitemap", "2027-03-08", "2027-03-12", "done", MIRA),
       _t("Wireframes", "2027-03-11", "2027-03-19", "progress", MIRA, pct=70, after="Sitemap"),
       _t("Visual design", "2027-03-17", "2027-03-30", "progress", TOMAS, pct=10),
       _t("Prototype test", "2027-03-22", "2027-03-25", "planned", JO, after="Wireframes"),
       _t("Design sign-off", "2027-03-31", "2027-03-31", "planned", TOMAS, after="Visual design", mile=True)),
    _g("Build",
       _t("Component library", "2027-03-22", "2027-04-02", "planned", INES),
       _t("Page templates", "2027-03-29", "2027-04-07", "planned", INES, after="Component library"),
       _t("Content migration", "2027-03-31", "2027-04-08", "planned", JO),
       _t("Accessibility review", "2027-04-05", "2027-04-08", "planned", None, after="Page templates"),
       _t("Go live", "2027-04-09", "2027-04-09", "planned", TOMAS, after="Accessibility review", mile=True)),
]
EDGES = [
    dict(id="table-semantics", title="A real table", why="A chart drawn with divs and absolute boxes looks the same, but a screen reader finds a pile of unnamed shapes: no task, no dates, no status.",
         rule="The chart is a <table> with a <caption>: a <th scope=\"col\"> per column, a <th scope=\"row\"> with each task's name, then cells for the owner, the status and the bar. The time scale is the header of the last column, so a bar's cell is read as “Design review, Timeline, 10 Mar to 12 Mar”. With CSS off it is still a complete table.",
         ms=[{}]),
    dict(id="dates-as-text", title="Dates are text", why="A bar's left and right edges are the only place most charts say when a task starts and ends, and nobody can read an edge to the day.",
         rule="Every bar's start and end are written in its row as <time> elements with the machine date in datetime and the month as a word: under the bar in Hairline, Swimlanes and Brutalist, visually hidden in the others. A task that falls outside the dates shown has no bar and keeps its dates in view; a bar that runs past the edge is cut square there.",
         ms=[DAYS]),
    dict(id="status-not-colour", title="Status in words and shapes", why="Green, amber and red bars mean nothing to someone who can't tell them apart, in greyscale print or in high contrast.",
         rule="The status is a word in its own column beside an icon whose shape differs for each, and the bar repeats it in shape: planned is hollow, in progress is part filled, done is solid, blocked is dashed, and late adds a hatched run from the end date to today. Progress is also a percentage in text. Colour only repeats what is already said.",
         ms=[dict(_FLAT, phase="late", who_on=True)]),
    dict(id="today-marker", title="Today, said and drawn", why="A line with no label is one more rule among the week lines, and when today is off the chart there is no line at all.",
         rule="Today is a 2px line over the track with a flag in the scale that names the day (“Today, 18 Mar”), and the caption says it again for screen readers. The flag turns to the other side of the line past the middle so it never leaves the chart. When today is outside the dates shown, the line goes and a sentence under the title says so.",
         ms=[_FLAT, dict(_FLAT, today="2027-04-20")]),
    dict(id="milestones", title="Milestones", why="A one-day task drawn as a bar is a sliver nobody can see, and a diamond with no words is a shape to guess at.",
         rule="A milestone is one day: a diamond centred on that day, hollow while it is planned and solid once done. Its row says Milestone after the status and carries a single <time>, so it reads “Launch day, Planned, Milestone, 8 Apr”.",
         ms=[dict(groups=MILES, groups_on=False)]),
    dict(id="dependencies", title="Dependencies in words", why="Arrows between bars cross each other, vanish when a bar scrolls out of view and are invisible to a screen reader.",
         rule="What a task waits for is written under its name: “after Plastering”. That line is part of the row header, so it is read with the task. A look or a pattern may also draw a connector; the words still carry it.",
         ms=[dict(groups=CHAIN, groups_on=False)]),
    dict(id="groups", title="Groups", why="A group heading that is only a bold row leaves a screen reader with a task called Design that has no dates and no owner.",
         rule="Each group is its own <tbody>, headed by a <th scope=\"rowgroup\"> that names every row under it. The heading row says how many of its tasks are done and carries a bracket from the group's first day to its last, with those dates as text.",
         ms=[{}]),
    dict(id="long-task-name", title="Long task names", why="Real plans have task names with a sentence of scope or a reference with no spaces. Cut off at the column's edge, three tasks can read the same.",
         rule="Names wrap inside the task column and a string with no spaces breaks where it must (overflow-wrap: anywhere), so the row grows taller and nothing is cut off. The column keeps its width: the track never loses space to a long name.",
         ms=[LONG]),
    dict(id="many-tasks", title="Many tasks", why="A plan with forty rows pushes the scale off the top of the screen, and a bar with no scale above it has no dates.",
         rule="With the pinned option the frame caps its height and scrolls: the header row with the scale stays at the top and the task names stay at the start, so every bar keeps both its headers in view. Without it the chart is as long as its rows, which suits a page that scrolls anyway.",
         ms=[dict(groups=MANY, pinned=True)]),
    dict(id="scroll-region", title="More dates than fit", why="Twelve weeks squeezed into a card make every bar a few pixels wide, and a table that spills out of its card breaks the page.",
         rule="A day never gets narrower than a set width, so a long plan becomes wider than its frame and scrolls inside it. The frame is a region with the chart's title as its aria-label, tabindex=\"0\" and a focus ring, so the arrow keys scroll it, and the task column is sticky so each bar keeps its name beside it.",
         ms=[dict(weeks=12)]),
    dict(id="print", title="On paper", why="A scrolling chart prints only the part that was on screen, and from a dark theme it prints pale bars on white.",
         rule="An @media print rule lets the frame grow to the whole track, unpins the names and the scale, and sets ink and bars to black on white whatever the theme, with the fills kept (print-color-adjust: exact). No row is split across pages.",
         ms=[dict(weeks=12)]),
    dict(id="narrow", title="Narrow containers", why="A chart is opened on a phone or sits in a side panel. Three text columns and a track don't fit in 320px.",
         rule="A container query, not a media query. Under 400px Hairline, Soft pills, Night board and Brutalist fold the Owner and Status columns into one line under each task name, so it is still a table with one short bar per task and nothing scrolls. Mono schedule and Swimlanes keep every column and scroll sideways with the names pinned.",
         ms=[dict(width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="German runs 30 to 40% longer: In progress becomes In Arbeit but Late becomes Verspätet, and dates are written 18. März.",
         rule="Dates, the scale and every label come from the model in the language's own form, and nothing has a fixed height: names, statuses and notes wrap and the row grows. Set lang on the chart so dates and hyphenation are read correctly.",
         ms=[DE]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew time runs from right to left: the first week sits on the right and a bar that grows as work is done grows leftwards.",
         rule="The table follows dir=\"rtl\" on its own, and every offset, size and padding is logical (inset-inline-start, inline-size), so the scale, the bars, their filled part, the today line and the pinned column all mirror with nothing else to change.",
         ms=[AR]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a solid bar, a tinted bar and an empty one all become the same blank box.",
         rule="Under forced-colors: active every bar draws a CanvasText edge and its done part a CanvasText fill, so hollow, part filled and solid still differ; the late run is dotted, the today line and flag use Highlight and the frame gets an edge. The status is a word and an icon, so nothing is lost with its colour.",
         ms=[dict(phase="late")]),
]
for _e in EDGES:
    if _e["id"] not in ("narrow", "scroll-region"):
        _e["wide"] = True   # a chart needs the full width of the page's edge grid; the narrow and the scrolling case keep a narrow box

_BRIEF = dict(groups_on=False, who_on=False, caption_on=False)
_SHOUT = dict(_BRIEF, phase="late", status_labels=dict(BASE["status_labels"], late="OVERDUE!", blocked="STUCK!"), late_many="{n} DAYS LATE")
SPEC = dict(
    use=["A plan over time: which tasks run when, which overlap, and what is late, for a project, a sprint, a launch or a build.",
         "A schedule people read more than they edit, where the dates and the order matter more than the detail of each task.",
         "A roadmap of workstreams across weeks or quarters, with a line for today."],
    avoid=[("Events in order with no durations, such as an activity log or a history", "a timeline"),
           ("Bookings or events laid out by day and hour", "a calendar"),
           ("Work moving through stages with no dates", "a kanban board"),
           ("One figure of progress towards one goal", "a meter"),
           ("More than a few dozen tasks to sort, filter and edit", "a table, with a chart for the rows that are selected")],
    anatomy=[("Chart", "", "Required", "A container, so the layout answers to the space it gets, not to the screen."),
             ("Scrolling region", "__scroll", "Required", "A region with the title as its name that takes focus, so the arrow keys scroll it when the dates don't fit."),
             ("Caption", "__caption", "Required", "The plan's name, the dates shown and, for screen readers, which day is today. It can be visually hidden when a heading already says it."),
             ("Column headers", "__col", "Required", "Task, Owner and Status; the Task column stays in view when the chart scrolls."),
             ("Time scale", "__scale", "Required", "The header of the last column: a tick per week or per day, written as text, with the month where it changes."),
             ("Today flag", "__now", "Optional", "Names today over a 2px line that runs down the track."),
             ("Group heading", "__gname", "Optional", "A <th scope=\"rowgroup\"> at the top of each <tbody>, with a count of what is done and a bracket over the group's dates."),
             ("Task", "__task", "Required", "A <th scope=\"row\"> with the task's name."),
             ("Dependency", "__dep", "Optional", "What the task waits for, in words: “after Wireframes”."),
             ("Owner", "__who", "Optional", "Initials, hidden from screen readers, and the name, shown beside them from 640px of container width."),
             ("Status", "__status", "Required", "A word with an icon, then a short fact: how late, how far, or that it is a milestone."),
             ("Track", "__track", "Required", "The cell under the scale, with the week lines behind."),
             ("Bar", "__bar", "Required", "From the task's first day to its last. Its shape repeats the status and the filled part is the progress."),
             ("Dates", "__when", "Required", "The start and end as <time> elements: under the bar, or visually hidden.")],
    keys=[("Tab / Shift+Tab", "Moves to the chart's scrolling region, the only stop. Rows, bars and headers are read, not operated."),
          ("← →", "On the focused region: scroll the chart sideways when its dates are wider than the frame; the task names stay pinned."),
          ("↑ ↓", "On the focused region with a pinned scale: scroll the rows; the scale stays at the top."),
          ("Ctrl+P or ⌘P", "Prints the whole track without scrolling, in black on white.")],
    sr=[("Region and table", "“Website relaunch, region.” Then: “Website relaunch, 1 Mar to 11 Apr 2027, Today, 18 Mar, table, 4 columns, 8 rows.”"),
        ("Group", "“Design, row group header. 2 of 2 done. 1 Mar to 12 Mar.”"),
        ("Task", "“Design review, after Wireframes, row header.”"),
        ("Status", "“Status, Late, by 6 days · 60%.” The icon is not read."),
        ("Bar", "“Timeline, 10 Mar to 12 Mar.” The bar is drawn; its dates are the cell's text."),
        ("Milestone", "“Go live, after Content migration. Planned, Milestone. 9 Apr.”"),
        ("Loading", "“Loading plan…”; the frame is marked busy and the bones are hidden.")],
    responsive=[("Width", "The chart fills its container up to 520px; six weeks fit there without scrolling."),
                ("From 640px", "The owner's name shows beside the initials and each day gets more room."),
                ("More dates", "A day never gets narrower than a set width: twelve weeks scroll inside the frame with the task names pinned."),
                ("Under 400px", "Hairline, Soft pills, Night board and Brutalist fold Owner and Status under each task name and nothing scrolls. Mono schedule and Swimlanes keep every column and scroll."),
                ("Many rows", "With the pinned option the frame is at most 320px tall and the scale stays at the top."),
                ("Print", "The whole track, nothing pinned or cut off, black on white in any theme."),
                ("Zoom 200%", "Names and notes wrap and rows grow; no part has a fixed height."),
                ("High contrast", "Bars keep an edge and a filled part, today uses the highlight colour and the status is always a word.")],
    dos=[(dict(_BRIEF, date_fmt="{d}/{mo}"), "Don't write dates in numbers alone: 3/4 is 3 April in one country and 4 March in another.",
          _BRIEF, "Do write the month as a word, in a <time> element: 18 Mar."),
         (_SHOUT, "Don't raise the alarm with capitals and exclamation marks.",
          dict(_BRIEF, phase="late"), "Do state it as a fact: Late, by 6 days, with the hatched run from the end date to today."),
         (dict(_BRIEF, unit="day"), "Don't label every day when the plan runs for weeks: the numbers collide and no bar can be read against them.",
          _BRIEF, "Do step the scale up to weeks and write the month where it changes.")],
)
