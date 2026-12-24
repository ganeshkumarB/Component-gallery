"""Gantt charts, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_gantt_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: a chart is a real <table> in a region that scrolls and takes focus. A bar's place comes from real ISO
dates, written as custom properties on its cell (--_s, --_e: columns of the scale), and every date is also text in
the row. Every project, task and person in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_gantt_model", _P(__file__).with_name("_gantt_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a chart needs its track
    slug="gantt",
    name="Gantt charts",
    short="Gantt",
    prefix="gantt",
    blurb="A plan over time: tasks as rows, time as columns and a bar per task from its start to its end, in a real table that says every date and status as text.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "gantt", "schedule", "plan"],
         html=MODEL.render(L, {}, f"gantt-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = MODEL._HIDE
_ON2 = MODEL._ON2
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_GRID = "repeating-linear-gradient(var(--_to, to right), var(--_grid) 0 1px, transparent 1px calc(var(--_g) * var(--_u)))"
_REST = "repeating-linear-gradient(var(--_to, to right), transparent 0 calc(5 * var(--_u)), color-mix(in srgb, var(--fg, #111318) 6%, transparent) calc(5 * var(--_u)) calc(7 * var(--_u)))"
_WORD = dict(done="Done", progress="In progress", planned="Planned", later="Not committed")
_Z = MODEL.dayno


def _d(z):
    """A day number as text: 5 Apr."""
    return MODEL.fmt(z, MODEL.BASE)


def _time(z, year=False):
    return MODEL.when(z, MODEL.BASE, year)


def _dates(a, b):
    return _time(a) if a == b else f"{_time(a)} to {_time(b)}"


def _ticks(c, z0, n, g):
    """One tick per g days, written as text: the month where it changes, the day alone after that."""
    out, prev = "", 0
    for i in range(0, n, g):
        mo, d = MODEL.civil(z0 + i)[1:]
        out += f'<span class="{c}__tick">{d if mo == prev else _d(z0 + i)}</span>'
        prev = mo
    return out


def _flag(c, text, t, n):
    return f'<span class="{c}__now{" " + c + "__now--end" if t * 2 >= n else ""}">{text}</span>'


def _bar(c, st, mile=False):
    return f'<span class="{c}__bar {c}__bar--{st}{" " + c + "__bar--mile" if mile else ""}"></span>'


def _core(c, cols, day, bh="14px", cr="999px", bar="var(--accent, #2f62e8)"):
    """What every pattern shares: the region that scrolls and takes focus, the table with its caption and header
    row, the pinned first column, the scale, the track with its week lines, a bar and the today line."""
    return "\n".join([
        f".{c} {{ --_k: var(--density, 1); --_bar: {bar}; --_soft: color-mix(in srgb, var(--_bar) 18%, var(--bg, #ffffff)); --_grid: color-mix(in srgb, var(--fg, #111318) 10%, transparent); --_bh: {bh}; --_cr: {cr}; "
        f"position: relative; container-type: inline-size; box-sizing: border-box; width: 520px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}  .{c}:dir(rtl) {{ --_to: to left; }}",
        f".{c}__scroll {{ position: relative; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background-color: var(--bg, #ffffff); }}",
        f".{c}__scroll:focus-visible {{ {_RING} }}",
        f".{c}__table {{ --_u: calc(100% / var(--_n)); table-layout: fixed; inline-size: 100%; min-inline-size: calc({cols} + var(--_n) * {day}); border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }}",
        f".{c}__caption {{ padding-block: calc(14px * var(--_k)) calc(10px * var(--_k)); text-align: start; }}  "
        f".{c}__cap {{ position: sticky; inset-inline-start: 0; display: grid; gap: 2px; box-sizing: border-box; inline-size: fit-content; max-inline-size: calc(100cqi - 2px); padding-inline: 16px; }}",
        f".{c}__title {{ font-size: 16px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; }}  .{c}__sub {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; }}",
        f".{c}__col {{ box-sizing: border-box; padding-block: calc(8px * var(--_k)); padding-inline: 0 12px; border-block-end: 1px solid var(--line, #e5e7eb); background-color: var(--bg, #ffffff); color: var(--muted, #666e7b); "
        f"font-size: 12px; font-weight: 500; line-height: 16px; text-align: start; vertical-align: bottom; white-space: nowrap; }}  .{c}__col--time {{ padding: 0; }}",
        f".{c}__scale {{ position: relative; display: block; padding-block-start: 20px; }}  .{c}__ticks {{ display: flex; }}",
        f".{c}__tick {{ flex: 1 1 0; min-inline-size: 0; padding-block: 2px calc(6px * var(--_k)); padding-inline-start: 4px; border-inline-start: 1px solid var(--_grid); font-size: 11px; line-height: 16px; text-shadow: 1px 0 var(--bg, #ffffff), -1px 0 var(--bg, #ffffff), 2px 0 var(--bg, #ffffff), -2px 0 var(--bg, #ffffff), 0 1px var(--bg, #ffffff), 0 -1px var(--bg, #ffffff); }}  .{c}__ticks {{ position: relative; z-index: 1; }}",
        f".{c}__task, .{c}__cell, .{c}__track {{ box-sizing: border-box; padding-block: calc(10px * var(--_k)); padding-inline: 0 12px; border-block-end: 1px solid var(--line, #e5e7eb); background-color: var(--bg, #ffffff); "
        f"font-weight: 400; text-align: start; vertical-align: middle; }}  .{c}__body:last-child > tr:last-child > * {{ border-block-end: 0; }}",
        # the names stay in view while the dates scroll under them
        f".{c}__col--task, .{c}__task {{ position: sticky; inset-inline-start: 0; z-index: 2; padding-inline-start: 16px; }}",
        f".{c}__name {{ display: block; font-weight: 500; overflow-wrap: anywhere; }}  .{c}__meta {{ display: block; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__track {{ position: relative; padding-inline: 0; }}  .{c}__lane {{ position: absolute; inset: 0; background-image: {_GRID}; }}",
        # a bar from --_s to --_e: hollow while planned, part filled in progress, solid when done; a milestone is a diamond on its day
        f".{c}__bar {{ position: absolute; inset-block-start: 50%; inset-inline-start: calc(var(--_s) * var(--_u)); box-sizing: border-box; inline-size: calc((var(--_e) - var(--_s)) * var(--_u)); min-inline-size: 4px; "
        f"block-size: var(--_bh); margin-block-start: calc(var(--_bh) / -2); overflow: hidden; border: 1.5px solid var(--_bar); border-radius: var(--_cr); background-color: var(--_soft); }}",
        f".{c}__bar::before {{ content: \"\"; position: absolute; inset-block: 0; inset-inline-start: 0; inline-size: calc(var(--_p, 0) * 1%); background-color: var(--_bar); }}  .{c}__bar--planned {{ background-color: var(--bg, #ffffff); }}",
        f".{c}__bar--mile {{ inset-inline-start: calc((var(--_s) + .5) * var(--_u)); inline-size: 12px; min-inline-size: 0; block-size: 12px; margin-block-start: -6px; margin-inline-start: -6px; border-radius: 2px; rotate: 45deg; }}",
        # today: a 2px line over the track and a flag in the scale that names the day
        f".{c}__lane::after, .{c}__scale::after {{ content: \"\"; position: absolute; inset-block: 0 -1px; inset-inline-start: calc((var(--_t) + .5) * var(--_u) - 1px); inline-size: 2px; background-color: var(--fg, #111318); }}",
        f".{c}__now {{ position: absolute; inset-block-start: 0; inset-inline-start: calc((var(--_t) + .5) * var(--_u)); padding: 0 6px; background-color: var(--fg, #111318); color: var(--bg, #ffffff); "
        f"font-size: 11px; font-weight: 600; line-height: 16px; white-space: nowrap; }}  .{c}__now--end {{ inset-inline: auto calc((var(--_n) - var(--_t) - .5) * var(--_u)); }}",
        f".{c}__sr {{ {_HIDE} }}",
    ])


def _tail(c, forced=""):
    """High contrast and paper, the same way in every pattern: bars keep an edge and a filled part, and print shows
    the whole track with nothing pinned."""
    return (f"@media (forced-colors: active) {{ .{c}__scroll {{ border-color: CanvasText; }} .{c}__scroll:focus-visible {{ outline-color: Highlight; }} .{c}__bar {{ border-color: CanvasText; background-color: Canvas; }} "
            f".{c}__bar::before {{ background-color: CanvasText; }} .{c}__lane::after, .{c}__scale::after {{ background-color: Highlight; }} .{c}__now {{ background-color: Highlight; color: HighlightText; }} {forced} }}\n"
            f"@media print {{ .{c} {{ width: auto; max-width: none; }} .{c}__scroll {{ overflow: visible; }} .{c}__table {{ min-inline-size: 0; }} .{c}__col--task, .{c}__task, .{c}__cap {{ position: static; }} "
            f".{c}__body > tr {{ break-inside: avoid; }} .{c}__lane, .{c}__bar, .{c}__now {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }} }}")


def _open(c, label, n, g, t, title, sub, heads, scale):
    """The region, the table, its caption and its header row; heads = [(modifier, text)] for the text columns."""
    cols = "".join(f'<th class="{c}__col {c}__col--{k}" scope="col">{v}</th>' for k, v in heads)
    return (f'<div class="{c}">\n  <div class="{c}__scroll" role="region" aria-label="{label}" tabindex="0">\n    <table class="{c}__table" style="--_n: {n}; --_g: {g}; --_t: {t}">\n'
            f'      <caption class="{c}__caption"><span class="{c}__cap"><span class="{c}__title">{title}</span><span class="{c}__sub">{sub}</span></span></caption>\n'
            f'      <thead><tr>{cols}<th class="{c}__col {c}__col--time" scope="col"><span class="{c}__sr">Timeline</span><span class="{c}__scale" aria-hidden="true">{scale}</span></th></tr></thead>\n')


_CLOSE = "    </table>\n  </div>\n</div>"

# ------------------------------------------------------------------ patterns
# 1. A launch plan: eight weeks, three milestones, and every bar's dates written beside it
c = "gantt-launch"
_z0, _n, _t = _Z("2027-04-05"), 56, _Z("2027-05-06") - _Z("2027-04-05")
_LAUNCH = [("Beta build", "2027-04-05", "2027-04-23", "done", 100), ("Beta opens", "2027-04-26", "", "done", 100),
           ("Fixes and polish", "2027-04-26", "2027-05-14", "progress", 40), ("Launch page and emails", "2027-05-03", "2027-05-21", "progress", 20),
           ("Pricing signed off", "2027-05-14", "", "planned", 0), ("Launch day", "2027-05-27", "", "planned", 0)]
_rows = []
for _name, _a, _b, _st, _p in _LAUNCH:
    _zs, _ze = _Z(_a), _Z(_b or _a)
    _s, _e = _zs - _z0, _ze - _z0 + 1
    _meta = ("Milestone · " if not _b else "") + _WORD[_st] + (f" · {_p}%" if _st == "progress" else "")
    _rows.append(f'        <tr><th class="{c}__task" scope="row"><span class="{c}__name">{_name}</span><span class="{c}__meta">{_meta}</span></th>'
                 f'<td class="{c}__track" style="--_s: {_s}; --_e: {_e}; --_p: {_p}"><span class="{c}__lane">{_bar(c, _st, not _b)}</span>'
                 f'<span class="{c}__when{" " + c + "__when--before" if _s + _e > _n else ""}">{_dates(_zs, _ze)}</span></td></tr>')
PATTERNS = [dict(
    id="launch",
    name="Launch plan, milestones",
    family="Pattern",
    tags=["launch", "milestones", "release", "dates"],
    wide=True,
    html=_open(c, "Spring release plan", _n, 7, _t, "Spring release", f"{_time(_z0)} to {_time(_z0 + _n - 1, True)} · Today, {_time(_z0 + _t)}",
               [("task", "Task")], _flag(c, f"Today, {_d(_z0 + _t)}", _t, _n) + f'<span class="{c}__ticks">{_ticks(c, _z0, _n, 7)}</span>')
    + f'      <tbody class="{c}__body">\n' + "\n".join(_rows) + "\n      </tbody>\n" + _CLOSE,
    css=_core(c, "180px", "5px") + f'''
.{c}__col--task {{ inline-size: 180px; }}
.{c}__when {{ position: absolute; inset-block-start: 50%; inset-inline-start: calc(var(--_e) * var(--_u) + 8px); margin-block-start: -8px; color: var(--muted, #666e7b); font-size: 11px; line-height: 16px; white-space: nowrap; text-shadow: 1px 0 var(--bg, #ffffff), -1px 0 var(--bg, #ffffff), 2px 0 var(--bg, #ffffff), -2px 0 var(--bg, #ffffff), 0 1px var(--bg, #ffffff), 0 -1px var(--bg, #ffffff); }}
.{c}__when--before {{ inset-inline: auto calc((var(--_n) - var(--_s)) * var(--_u) + 8px); }}
{_tail(c)}''',
    note="Eight weeks to a release. Tasks are pill bars, the three milestones are diamonds (solid once reached), and every bar's dates are written beside it as text, on whichever side has room. The status is a word under each name; today is a line with a flag that names the day. With more weeks it scrolls in its region with the names pinned.",
)]

# 2. A sprint by day: fourteen days with the weekends tinted, the owner beside each story and progress as a figure
c = "gantt-sprint"
_z0, _n, _t = _Z("2027-06-07"), 14, _Z("2027-06-10") - _Z("2027-06-07")
_SPRINT = [("Sign in with a passkey", "Mira Rao", "MR", "2027-06-07", "2027-06-09", "done", 100), ("Session timeout warning", "Tomas Lind", "TL", "2027-06-08", "2027-06-11", "progress", 75),
           ("Export to CSV", "Ines Okoro", "IO", "2027-06-10", "2027-06-16", "progress", 20), ("Audit log filters", "Jo Albrecht", "JA", "2027-06-14", "2027-06-17", "planned", 0),
           ("Release notes", "Mira Rao", "MR", "2027-06-17", "2027-06-18", "planned", 0)]
_rows = []
for _name, _who, _ini, _a, _b, _st, _p in _SPRINT:
    _zs, _ze = _Z(_a), _Z(_b)
    _rows.append(f'        <tr><th class="{c}__task" scope="row"><span class="{c}__story"><span class="{c}__avatar" aria-hidden="true">{_ini}</span><span class="{c}__text"><span class="{c}__name">{_name}</span>'
                 f'<span class="{c}__meta">{_who} · {_WORD[_st]}</span></span></span></th><td class="{c}__cell">{_p}%</td>'
                 f'<td class="{c}__track" style="--_s: {_zs - _z0}; --_e: {_ze - _z0 + 1}; --_p: {_p}"><span class="{c}__lane">{_bar(c, _st)}</span><span class="{c}__sr">{_dates(_zs, _ze)}</span></td></tr>')
_days = "".join(f'<span class="{c}__tick{" " + c + "__tick--off" if i % 7 > 4 else ""}"><span class="{c}__dow">{"MTWTFSS"[i % 7]}</span>{MODEL.civil(_z0 + i)[2]}</span>' for i in range(_n))
PATTERNS.append(dict(
    id="sprint",
    name="Sprint by day, owners",
    family="Pattern",
    tags=["sprint", "days", "owners", "progress"],
    wide=True,
    html=_open(c, "Sprint 14 plan", _n, 1, _t, "Sprint 14", f"{_time(_z0)} to {_time(_z0 + _n - 1, True)} · Today, Thu {_time(_z0 + _t)} · Weekends are tinted",
               [("task", "Story"), ("pct", "Progress")], _flag(c, f"Today, {_d(_z0 + _t)}", _t, _n) + f'<span class="{c}__ticks">{_days}</span>')
    + f'      <tbody class="{c}__body">\n' + "\n".join(_rows) + "\n      </tbody>\n" + _CLOSE,
    css=_core(c, "244px", "18px", bh="16px", cr="5px") + f'''
.{c}__col--task {{ inline-size: 176px; }}  .{c}__col--pct {{ inline-size: 68px; }}  .{c}__cell {{ font-weight: 500; }}
.{c}__story {{ display: flex; align-items: center; gap: 8px; }}  .{c}__text {{ min-inline-size: 0; }}
.{c}__avatar {{ flex: none; display: grid; place-items: center; inline-size: 24px; block-size: 24px; border-radius: 50%; background-color: var(--_soft); color: var(--fg, #111318); font-size: 11px; font-weight: 600; line-height: 1; }}
.{c}__tick {{ padding-inline-start: 0; text-align: center; }}  .{c}__dow {{ display: block; color: var(--muted, #666e7b); line-height: 14px; }}  .{c}__tick--off {{ color: var(--muted, #666e7b); }}
.{c}__lane {{ background-image: {_GRID}, {_REST}; }}
{_tail(c, f".{c}__avatar {{ border: 1px solid CanvasText; }}")}''',
    note="Two weeks, one column per day with its weekday letter, and the weekends tinted (the caption says so). Each story has its owner's initials and name beside it and its progress as a figure in its own column, as well as the filled part of its bar. The dates are in each row for screen readers.",
))

# 3. A site schedule: each job starts after another, said in words in its own column and drawn as a small connector
c = "gantt-works"
_z0, _n, _t = _Z("2027-09-06"), 21, _Z("2027-09-14") - _Z("2027-09-06")
_WORKS = [("Strip out", "2027-09-06", "2027-09-08", "done", 100, ""), ("First fix electrics", "2027-09-09", "2027-09-10", "done", 100, "Strip out"),
          ("Plastering", "2027-09-13", "2027-09-15", "progress", 50, "First fix electrics"), ("Fit units and worktops", "2027-09-16", "2027-09-21", "planned", 0, "Plastering"),
          ("Second fix and tiling", "2027-09-22", "2027-09-23", "planned", 0, "Fit units and worktops"), ("Handover", "2027-09-24", "", "planned", 0, "Second fix and tiling")]
_rows, _f = [], 0
for _name, _a, _b, _st, _p, _after in _WORKS:
    _zs, _ze = _Z(_a), _Z(_b or _a)
    _s, _e = _zs - _z0, _ze - _z0 + 1
    _meta = ("Milestone · " if not _b else "") + _WORD[_st] + (f" · {_p}%" if _st == "progress" else "")
    _link = f'<span class="{c}__link" style="--_f: {_f}"></span>' if _after else ""
    _rows.append(f'        <tr><th class="{c}__task" scope="row"><span class="{c}__name">{_name}</span><span class="{c}__meta">{_meta}</span></th>'
                 f'<td class="{c}__cell">{_after or "Nothing: the first job"}</td>'
                 f'<td class="{c}__track" style="--_s: {_s}; --_e: {_e}; --_p: {_p}"><span class="{c}__lane">{_link}{_bar(c, _st, not _b)}</span>'
                 f'<span class="{c}__when{" " + c + "__when--end" if _s + _e > _n else ""}">{_dates(_zs, _ze)}</span></td></tr>')
    _f = _e
PATTERNS.append(dict(
    id="works",
    name="Site schedule, dependencies",
    family="Pattern",
    tags=["construction", "schedule", "dependencies", "jobs"],
    wide=True,
    html=_open(c, "Kitchen refit schedule", _n, 7, _t, "Kitchen refit", f"{_time(_z0)} to {_time(_z0 + _n - 1, True)} · Today, {_time(_z0 + _t)} · Weekends are not worked",
               [("task", "Job"), ("after", "Starts after")], _flag(c, f"Today, {_d(_z0 + _t)}", _t, _n) + f'<span class="{c}__ticks">{_ticks(c, _z0, _n, 7)}</span>')
    + f'      <tbody class="{c}__body">\n' + "\n".join(_rows) + "\n      </tbody>\n" + _CLOSE,
    css=_core(c, "278px", "8px", bh="12px", cr="2px", bar="var(--fg, #111318)") + f'''
.{c}__col--task {{ inline-size: 150px; }}  .{c}__col--after {{ inline-size: 128px; }}  .{c}__task, .{c}__cell, .{c}__track {{ vertical-align: top; }}  .{c}__cell {{ font-size: 13px; overflow-wrap: anywhere; }}
.{c}__lane {{ background-image: {_GRID}, {_REST}; }}  .{c}__bar {{ inset-block-start: calc(10px * var(--_k) + 10px); }}
.{c}__link {{ position: absolute; inset-block-start: -1px; inset-inline-start: calc(var(--_f) * var(--_u) - 5px); box-sizing: border-box; inline-size: calc((var(--_s) - var(--_f)) * var(--_u) + 5px); block-size: calc(10px * var(--_k) + 11px); border-block-end: 1.5px solid var(--muted, #666e7b); border-inline-start: 1.5px solid var(--muted, #666e7b); border-end-start-radius: 5px; }}
.{c}__when {{ position: relative; z-index: 1; display: block; padding-block-start: 22px; padding-inline: calc(var(--_s) * var(--_u)) 4px; color: var(--muted, #666e7b); font-size: 11px; line-height: 16px; text-shadow: 1px 0 var(--bg, #ffffff), -1px 0 var(--bg, #ffffff), 2px 0 var(--bg, #ffffff), -2px 0 var(--bg, #ffffff), 0 1px var(--bg, #ffffff), 0 -1px var(--bg, #ffffff); }}
.{c}__when--end {{ padding-inline: 4px calc((var(--_n) - var(--_e)) * var(--_u)); text-align: end; }}
{_tail(c, f".{c}__link {{ border-color: CanvasText; }}")}''',
    note="Three weeks of a kitchen refit, where no job can start before the one above it. The dependency is a column of its own, in words (“Starts after Plastering”), and a small elbow repeats it from the end of the job before. Square ink bars, the dates under each one, and weekends tinted because nobody is on site.",
))

# 4. A quarterly roadmap: twelve months in quarters, grouped as Now, Next and Later
c = "gantt-roadmap"
_MON = MODEL.BASE["months"]
_ROAD = [("Now", "Being built", [("Self-serve onboarding", 1, 3, "progress", 60), ("Billing in three currencies", 2, 5, "progress", 30)]),
         ("Next", "Planned, dates may move", [("Team roles and permissions", 4, 7, "planned", 0), ("Usage reports", 6, 8, "planned", 0)]),
         ("Later", "Not committed", [("Public API", 9, 12, "later", 0), ("Mobile app", 10, 12, "later", 0)])]
_body = ""
for _g, _gnote, _items in _ROAD:
    _body += (f'      <tbody class="{c}__body">\n        <tr><th class="{c}__ghead" scope="rowgroup" colspan="2"><span class="{c}__gwrap"><span class="{c}__gname">{_g}</span> <span class="{c}__gsub">{_gnote}</span></span></th></tr>\n')
    for _name, _a, _b, _st, _p in _items:
        _when = f'<time datetime="2027-{_a:02d}">{_MON[_a - 1]}</time> to <time datetime="2027-{_b:02d}">{_MON[_b - 1]} 2027</time>'
        _body += (f'        <tr><th class="{c}__task" scope="row"><span class="{c}__name">{_name}</span><span class="{c}__meta">{_WORD[_st]}{f" · {_p}%" if _st == "progress" else ""}</span></th>'
                  f'<td class="{c}__track" style="--_s: {_a - 1}; --_e: {_b}; --_p: {_p}"><span class="{c}__lane">{_bar(c, _st)}</span><span class="{c}__sr">{_when}</span></td></tr>\n')
    _body += "      </tbody>\n"
PATTERNS.append(dict(
    id="roadmap",
    name="Quarterly roadmap",
    family="Pattern",
    tags=["roadmap", "quarters", "now next later", "strategy"],
    wide=True,
    html=_open(c, "Product roadmap 2027", 12, 3, "3.87", "Product roadmap 2027", 'January to December · Today, <time datetime="2027-05-12">12 May</time>',
               [("task", "Initiative")], _flag(c, "Today, 12 May", 3.87, 12) + f'<span class="{c}__ticks">' + "".join(f'<span class="{c}__tick">Q{q}</span>' for q in (1, 2, 3, 4)) + "</span>")
    + _body + _CLOSE,
    css=_core(c, "190px", "22px", bh="20px", cr="6px") + f'''
.{c}__col--task {{ inline-size: 190px; }}
.{c}__ghead {{ padding: calc(6px * var(--_k)) 0; border-block-end: 1px solid var(--line, #e5e7eb); background-color: var(--bg-2, #f4f5f7); font-weight: 400; text-align: start; }}
.{c}__gwrap {{ position: sticky; inset-inline-start: 0; display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 0 10px; box-sizing: border-box; max-inline-size: calc(100cqi - 2px); padding-inline: 16px; }}
.{c}__gname {{ font-size: 12px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; }}  .{c}__gsub {{ color: {_ON2}; font-size: 12px; }}
.{c}__bar--later {{ border-style: dashed; background-color: var(--bg, #ffffff); }}
{_tail(c, f".{c}__ghead {{ border-block: 1px solid CanvasText; }}")}''',
    note="A year in quarters, in three groups that say how sure each line is: Now is being built (part filled bars with a percentage), Next is planned (hollow), Later is not committed (dashed, and it says so in words). Each group is a <tbody> under a row-group header, and each line's months are in its row for screen readers.",
))
del c

STYLES = LOOK_STYLES + PATTERNS
