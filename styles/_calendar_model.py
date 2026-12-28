"""Calendars, covered end to end: the scheduling surface, not the date picker. One anatomy with a month grid and a
week view with time slots, six looks, two week starts, three sizes, every state and the edge cases real schedules
hit. Rendered by render() here and, in the browser, by src/assets/js/render-calendar.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="cal-{look}[ --week][ --s|--l]" [dir] data-ug="calendar">
            <div __head> <h2 __title id aria-live="polite">May 2024</h2>
              <div __nav> <button __btn --icon aria-label="Previous month"> <button __btn>Today</button> <button __btn --icon> </div>
              [<span __badge>View only</span>] [<div __views role="group"> <button __view aria-pressed> ×2 </div>] [<button __btn --primary>]
            </div>
            [<ul __legend> <li __key --{category}><span __mark></span>Meeting</li> … </ul>]
            [<p __msg[ --error]>Loading, empty or failed</p>]
            month: <table __grid role="grid" aria-labelledby="{title}"> <th __wd scope="col" abbr> …
                     <td __day[ --today|--weekend|--sel|--out] role="gridcell"> <button __date data-date aria-label="Tuesday 14 May, 3 events">
                       <ul __events> <li __item[ --span|--cont|--extra]> <button __event --{category}[ --allday] aria-label> </li> </ul>
                       [<button __more aria-expanded aria-controls>+3 more</button>]
            week:  <div __week role="grid"> <div __wrow role="row"> <div __gutter aria-hidden> hours </div>
                     <div __day role="gridcell"> <button __date> <ul __allday> <ul __slots> (events placed by --_top, --_len, --_col) </div> ×7
The grid follows the APG grid pattern: one day button holds the tab stop and calendar.js moves it with the arrow
keys; Tab then reaches that day's events. Under 400px of container width the same markup reflows into an agenda
list (a container query). The sample month is fixed (May 2024, today Tuesday the 14th) so every render is the same.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"prev": '<path d="m15 6-6 6 6 6"/>',
         "next": '<path d="m9 6 6 6-6 6"/>',
         "plus": '<path d="M12 5v14M5 12h14"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes and colours, set on the root. rules: its own CSS, with {c} for its class.
LOOKS = [
    dict(id="ruled", name="Ruled", family="Classic", vars="", rules=[],
         note="The reference calendar: hairline rules, timed events as a shape, a time and a title, all-day events as tinted bars. Sits well beside tables and forms."),
    dict(id="cards", name="Event cards", family="Classic", vars="--_r: 4px;", rules=[
        ".{c}__event { --_fill: color-mix(in srgb, var(--_cat) 10%, var(--bg, #ffffff)); border-inline-start: 3px solid var(--_cat); border-radius: 3px; }",
        ".{c}__event--allday { --_fill: color-mix(in srgb, var(--_cat) 22%, var(--bg, #ffffff)); }",
        ".{c}__grid .{c}__day { text-align: end; }",
        ".{c}__day--today { --_wk: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #ffffff)); }"],
     note="Every event a tinted card with a category edge, as in Outlook: for scheduling-heavy products where people open events all day and need each one to read as a target."),
    dict(id="tiles", name="Tiles", family="Tiled", vars="--_r: 10px; --_seam: calc(8px * var(--_k) + 4px);", rules=[
        ".{c}__grid { border-collapse: separate; border-spacing: 4px; margin: -4px; width: calc(100% + 8px); }",
        ".{c}__grid .{c}__day, .{c}__wrow > .{c}__day { border: 0; border-radius: 10px; }",
        ".{c}__day { --_wk: var(--bg-2, #f4f5f7); }",
        ".{c}__day--weekend { --_wk: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); }",
        ".{c}__day--out { --_wk: transparent; }",
        ".{c}__week { border: 0; }",
        ".{c}__wrow { gap: 4px; }",
        ".{c}__day--today { box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }"],
     note="Days as separate rounded tiles, for a dashboard card or a home page where the calendar sits among other cards. The gaps cost width: prefer Ruled for a full-page calendar."),
    dict(id="solid", name="Solid", family="Bold", vars="", rules=[
        ".{c}__event, .{c}__slots .{c}__event { --_fill: var(--_cat); color: var(--bg, #ffffff); }",
        ".{c}__event .{c}__mark { background: currentColor; }",
        ".{c} .{c}__event--focus .{c}__mark { border-color: currentColor; background: none; }",
        ".{c}__event { font-weight: 500; }"],
     note="Events filled with their category colour, for team calendars where the category (customer, internal, away) is the first thing people scan. Busy months get loud."),
    dict(id="editorial", name="Editorial", family="Editorial", vars="--_seam: calc(8px * var(--_k));", rules=[
        ".{c}__title { font-family: ui-serif, Georgia, serif; font-size: 24px; font-weight: 500; letter-spacing: -.01em; line-height: 30px; }",
        ".{c}__wd { border-bottom: 2px solid var(--fg, #111318); font-size: 11px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }",
        ".{c}__grid .{c}__day { border-width: 1px 0 0; }",
        ".{c}__date[aria-current=\"date\"] { border-radius: 0; background: none; box-shadow: inset 0 -2px 0 currentColor; color: var(--accent, #2f62e8); }",
        ".{c}__event--allday, .{c}__slots .{c}__event { --_fill: transparent; border-inline-start: 2px solid var(--_cat); border-radius: 0; }",
        ".{c}__event--allday { box-shadow: inset 0 -1px 0 var(--_cat); }",
        ".{c}__week { border-width: 2px 0 0; border-color: var(--fg, #111318); }"],
     note="Rules only between weeks, a serif month name and events as plain lines: a read-mostly schedule in a report, a status page or an event listing."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=" --fg-hover: var(--fg, #111318); --muted: color-mix(in srgb, var(--fg, #111318) 50%, #8597ae); --line: var(--fg, #111318); --bg-2: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800); --accent: color-mix(in srgb, var(--fg, #111318) 12%, #1f56f2); --on-accent: #fff; --success: color-mix(in srgb, var(--fg, #111318) 30%, #17af4d); --danger: color-mix(in srgb, var(--fg, #111318) 29%, #fe201e); --warning: color-mix(in srgb, var(--fg, #111318) 29%, #dc8200); --_r: 0px; --_seam: calc(8px * var(--_k) + 2px); padding: 20px; border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, \"SF Mono\", Menlo, monospace;",
         rules=[
        ".{c}__grid .{c}__day, .{c}__week { border-width: 2px; }",
        ".{c}__day--weekend { --_wk: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800); }",
        ".{c}__btn, .{c}__view { border-width: 2px; box-shadow: 2px 2px 0 var(--fg, #111318); }",
        ".{c}__date[aria-current=\"date\"] { background: #111; color: #fde047; box-shadow: inset 0 0 0 2px #fde047; }",
        ".{c}__event--allday, .{c}__slots .{c}__event { --_fill: color-mix(in srgb, var(--_cat) 22%, var(--bg, #ffffff)); border-inline-start: 4px solid var(--fg, #111318); }"],
     note="A frame, a hard shadow, a black-and-yellow today and its own colours in light mode and the page's in dark mode: internal tools with a playful brand."),
]
FAMILIES = ["Classic", "Tiled", "Bold", "Editorial", "Playful"]
CATS = ["meeting", "customer", "deadline", "away", "focus"]
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def look_css(L):
    c = f"cal-{L['id']}"
    tint = "color-mix(in srgb, var(--_cat) {p}%, var(--bg, #ffffff))"
    week_rows = "calc(44px * var(--_k)) calc(var(--_lanes) * 24px * var(--_k) + 6px) calc(8 * var(--_hr) * var(--_k))"
    sr = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_row: 108px; --_hr: 44px; --_chip: 22px; --_r: 6px; --_rule: var(--line, #e5e7eb); --_seam: calc(8px * var(--_k) + 1px); {L['vars']} container-type: inline-size; box-sizing: border-box; display: grid; gap: calc(16px * var(--_k)); width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); }} .{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_chip: 28px; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; }}",
        f".{c}__title {{ flex: 1 1 auto; min-width: 8em; margin: 0; font-size: 20px; font-weight: 650; line-height: 28px; letter-spacing: -.01em; overflow-wrap: anywhere; }} .{c}__time {{ flex: none; font-variant-numeric: tabular-nums; }} .{c}__cat {{ display: none; font-size: 11px; }}",
        f".{c}__nav, .{c}__views {{ display: flex; align-items: center; gap: 4px; }}",
        f".{c}__btn, .{c}__view {{ box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-width: calc(32px * var(--_k)); min-height: calc(32px * var(--_k)); padding: 0 calc(12px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: max(var(--_r), 8px); background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}--l :is(.{c}__btn, .{c}__view) {{ min-width: 44px; min-height: 44px; }}",
        f".{c}__btn--icon {{ padding: 0; }} .{c}:dir(rtl) .{c}__btn--icon svg {{ transform: scaleX(-1); }}",
        f".{c}__btn--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        f'.{c}__view[aria-pressed="true"] {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }}',
        f":is(.{c}__btn, .{c}__view, .{c}__more):hover {{ background: var(--bg-2, #f4f5f7); }}",
        f'.{c}__btn--primary:hover, .{c}__view[aria-pressed="true"]:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}',
        f'.{c}__date:not(.{c}__date--out):not([aria-current="date"]):hover {{ background: var(--bg-2, #f4f5f7); }}',
        f'.{c}__date[aria-current="date"]:hover {{ text-decoration: underline; text-underline-offset: 2px; }}',  # today keeps its fill
        f":is(.{c}__btn, .{c}__view, .{c}__date, .{c}__more):focus-visible {{ {FOCUS} }}",
        f":is(.{c}__btn, .{c}__view, .{c}__date, .{c}__more):active {{ transform: translateY(1px); }}",
        f'.{c}__btn:disabled, .{c}__btn[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}',
        f".{c}__badge {{ padding: 3px 10px; border-radius: 999px; background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #ffffff)); color: var(--fg, #111318); font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }}",
        f".{c}__legend {{ display: flex; flex-wrap: wrap; gap: 4px 16px; margin: 0; padding: 0; list-style: none; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }} .{c}__key {{ display: inline-flex; align-items: center; gap: 6px; }}",
        f".{c}__msg {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; overflow-wrap: anywhere; }} .{c}__msg--error {{ color: color-mix(in srgb, var(--danger, #b42318) 72%, var(--fg, #111318)); font-weight: 500; }}",
        f".{c}__sr, .{c}__cont {{ {sr} }}",
        # categories: a colour and a shape, so colour is never the only cue
        f".{c}__event--meeting, .{c}__key--meeting {{ --_cat: var(--accent, #2f62e8); }} .{c}__event--customer, .{c}__key--customer {{ --_cat: var(--success, #067647); }} .{c}__event--deadline, .{c}__key--deadline {{ --_cat: var(--danger, #b42318); }} .{c}__event--away, .{c}__key--away {{ --_cat: var(--warning, #b54708); }} .{c}__event--focus, .{c}__key--focus {{ --_cat: var(--fg, #111318); }}",
        f".{c}__mark {{ flex: none; box-sizing: border-box; width: 8px; height: 8px; border-radius: 50%; background: var(--_cat); }}",
        f".{c} :is(.{c}__event--customer, .{c}__key--customer) .{c}__mark {{ border-radius: 1px; }} .{c} :is(.{c}__event--deadline, .{c}__key--deadline) .{c}__mark {{ width: 10px; border-radius: 0; clip-path: polygon(50% 0, 100% 100%, 0 100%); }} .{c} :is(.{c}__event--away, .{c}__key--away) .{c}__mark {{ border-radius: 1px; transform: rotate(45deg) scale(.85); }} .{c} :is(.{c}__event--focus, .{c}__key--focus) .{c}__mark {{ border: 2px solid var(--_cat); background: none; }}",
        # the month grid
        f".{c}__grid {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}",
        f".{c}__wd {{ padding: 0 calc(6px * var(--_k)) 8px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; text-align: start; }}",
        f".{c}__grid .{c}__day {{ position: relative; box-sizing: border-box; height: calc(var(--_row) * var(--_k)); padding: calc(4px * var(--_k)); border: 1px solid var(--_rule); background: var(--_wk, none); vertical-align: top; }}",
        f".{c}__day--weekend {{ --_wk: color-mix(in srgb, var(--fg, #111318) 4%, var(--bg, #ffffff)); }}",
        f".{c}__day--sel {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}",
        f".{c}__date {{ box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 4px; min-width: max(24px, calc(28px * var(--_k))); height: max(24px, calc(28px * var(--_k))); padding: 0 6px; border: 0; border-radius: 999px; background: none; color: inherit; font: inherit; font-size: 13px; font-weight: 500; font-variant-numeric: tabular-nums; cursor: pointer; }}",
        f".{c}--l .{c}__date {{ min-width: 44px; height: 44px; }}",
        f'.{c}__dow {{ display: none; font-weight: 400; }} .{c}__date[aria-current="date"] {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font-weight: 700; }}',
        f".{c}__date--out {{ color: var(--muted, #666e7b); font-weight: 400; cursor: default; }}",
        # events
        f".{c}__events {{ display: grid; gap: max(2px, calc(24px - var(--_chip) * var(--_k))); margin: 2px 0 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ min-width: 0; }} .{c}__item--cont {{ height: calc(var(--_chip) * var(--_k)); }} .{c}__item--extra {{ display: none; }}",
        f".{c}__item--span {{ position: relative; z-index: 1; width: calc(var(--_span) * 100% + (var(--_span) - 1) * var(--_seam)); }}",
        f".{c}__event {{ box-sizing: border-box; display: flex; align-items: center; gap: 6px; width: 100%; height: calc(var(--_chip) * var(--_k)); padding: 0 6px; border: 0; border-radius: var(--_r); background-color: var(--_fill, transparent); color: var(--fg, #111318); font: inherit; font-size: 12px; line-height: 16px; text-align: start; white-space: nowrap; overflow: hidden; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__event--allday {{ --_fill: {tint.format(p=18)}; }}",
        f".{c}__event--from {{ border-start-start-radius: 0; border-end-start-radius: 0; }} .{c}__event--on {{ border-start-end-radius: 0; border-end-end-radius: 0; }}",
        f".{c}__event:hover {{ background-image: linear-gradient(color-mix(in srgb, var(--fg, #111318) 9%, transparent), color-mix(in srgb, var(--fg, #111318) 9%, transparent)); }}",
        f".{c}__event:focus-visible {{ {FOCUS} }}",
        f".{c}__event:active {{ transform: translateY(1px); }}",
        f".{c}__name {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; font-weight: 500; }}",
        f".{c}__more {{ box-sizing: border-box; display: block; width: 100%; height: calc(var(--_chip) * var(--_k)); margin-top: 2px; padding: 0 6px; border: 0; border-radius: var(--_r); background: none; color: var(--fg, #111318); font: inherit; font-size: 12px; font-weight: 600; text-align: start; cursor: pointer; }}",
        f".{c}__day--open {{ z-index: 2; }} .{c}__day--open .{c}__events {{ position: absolute; top: 100%; inset-inline-start: -1px; z-index: 3; box-sizing: border-box; min-width: max(100% + 2px, 200px); padding: 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); box-shadow: 0 12px 28px -8px rgba(16, 24, 40, .25); }}",
        f".{c}__day--open .{c}__item--extra {{ display: block; }} .{c}__day--open .{c}__item--span {{ width: auto; }}",
        f".{c}__skel {{ display: block; height: calc(14px * var(--_k)); margin-top: 6px; border-radius: 4px; background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); animation: {c}-pulse 1.2s ease-in-out infinite alternate; }}",
        f"@keyframes {c}-pulse {{ to {{ opacity: .4; }} }}",
        # the week: a gutter of hours, then seven columns of all-day bars and timed blocks
        f".{c}__week {{ border: 1px solid var(--_rule); }} .{c}__wrow {{ display: grid; grid-template-columns: calc(52px * var(--_k)) repeat(7, minmax(0, 1fr)); }}",
        f".{c}__gutter, .{c}__wrow > .{c}__day {{ display: grid; grid-template-rows: {week_rows}; min-width: 0; }}",
        f".{c}__wrow > .{c}__day {{ position: relative; border-inline-start: 1px solid var(--_rule); background: linear-gradient(var(--_rule), var(--_rule)) 0 calc(44px * var(--_k)) / 100% 1px no-repeat, repeating-linear-gradient(var(--_rule) 0 1px, transparent 1px calc(var(--_hr) * var(--_k))) bottom / 100% calc(8 * var(--_hr) * var(--_k)) no-repeat var(--_wk, transparent); }}",
        f".{c}__wrow > .{c}__day > .{c}__date {{ grid-row: 1; align-self: center; justify-self: center; }}",
        f".{c}--week .{c}__dow {{ display: inline; }}",
        f".{c}__gutter {{ color: var(--muted, #666e7b); font-size: 11px; line-height: 16px; text-align: end; }}",
        f".{c}__label {{ grid-row: 2; align-self: center; padding-inline-end: 6px; }} .{c}__hours {{ grid-row: 3; display: grid; grid-auto-rows: calc(var(--_hr) * var(--_k)); }} .{c}__hour {{ padding-inline-end: 6px; transform: translateY(-50%); }} .{c}__hour:first-child {{ transform: none; }}",
        f".{c}__allday {{ --_seam: 5px; grid-row: 2; display: grid; align-content: start; gap: 2px; margin: 0; padding: 2px 2px 4px; list-style: none; }}",
        f".{c}__wrow .{c}__skel {{ grid-row: 3; align-self: start; height: calc(var(--_hr) * var(--_k)); margin: calc(var(--_hr) * var(--_k)) 4px 0; }}",
        f".{c}__slots {{ grid-row: 3; position: relative; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__slots > .{c}__item {{ position: absolute; top: calc(var(--_top) / 60 * var(--_hr) * var(--_k) + 1px); height: calc(var(--_len) / 60 * var(--_hr) * var(--_k) - 2px); inset-inline-start: calc(var(--_col) / var(--_cols) * (100% - 4px) + 2px); width: calc((100% - 4px) / var(--_cols) - 2px); }}",
        f".{c}__slots .{c}__event {{ --_fill: {tint.format(p=14)}; display: grid; grid-template-columns: auto minmax(0, 1fr); align-content: start; column-gap: 6px; height: 100%; padding: 2px 6px; border-inline-start: 3px solid var(--_cat); }}",
        f".{c}__slots :is(.{c}__name, .{c}__time, .{c}__cat) {{ grid-column: 2; overflow: hidden; text-overflow: ellipsis; }} .{c}__slots .{c}__mark {{ margin-top: 4px; }} .{c}__slots .{c}__cat {{ display: block; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # narrower than 560px: times leave the month grid; narrower than 400px: the same markup becomes an agenda
        f"@container (401px <= width <= 560px) {{ .{c}__grid .{c}__time {{ display: none; }} }}",
        f"@container (max-width: 400px) {{ .{c}__grid thead, .{c}__gutter, .{c}__more {{ display: none; }} .{c}__grid, .{c}__grid tbody, .{c}__grid tr, .{c}__week, .{c}__wrow {{ display: block; margin: 0; width: auto; border: 0; }} .{c}__grid .{c}__day, .{c}__wrow > .{c}__day {{ display: grid; grid-template-columns: 48px minmax(0, 1fr); align-items: start; gap: 4px 12px; grid-template-rows: none; height: auto; padding: 10px 0; border: 0; border-bottom: 1px solid var(--_rule); border-radius: 0; background: none; box-shadow: none; }} .{c}__day--out, .{c}__day:not(.{c}__day--today):not(:has(.{c}__event, .{c}__skel)) {{ display: none; }} .{c}__day > .{c}__date {{ grid-row: span 2; flex-direction: column; gap: 0; width: 48px; height: auto; min-height: 44px; border-radius: 8px; }} .{c}__dow {{ display: block; font-size: 11px; }} .{c}__events, .{c}__allday, .{c}__slots {{ grid-column: 2; grid-row: auto; position: static; display: grid; gap: 4px; margin: 0; padding: 0; }} .{c}__item--extra {{ display: block; }} .{c}__item--span, .{c}__slots > .{c}__item {{ position: static; width: auto; height: auto; }} .{c}__event, .{c}__slots .{c}__event {{ display: grid; grid-template-columns: auto auto minmax(0, 1fr); align-items: center; gap: 0 8px; height: auto; min-height: 32px; padding: 4px 8px; white-space: normal; }} .{c}__event > .{c}__mark {{ grid-area: 1 / 1; }} .{c}__event > .{c}__name {{ grid-area: 1 / 2 / 2 / -1; }} .{c}__event > .{c}__time {{ display: block; grid-area: 2 / 2; }} .{c}__event > .{c}__cat {{ display: block; grid-area: 2 / 3; }} .{c}__cont {{ position: static; width: auto; height: auto; clip-path: none; white-space: normal; color: var(--muted, #666e7b); font-size: 12px; }} .{c}__item--cont {{ height: auto; }} }}",
        f".{c}__day--open .{c}__cont {{ position: static; width: auto; height: auto; clip-path: none; color: var(--muted, #666e7b); font-size: 12px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ :is(.{c}__btn, .{c}__view, .{c}__event) {{ transition: none; }} .{c}__skel {{ animation: none; }} :is(.{c}__btn, .{c}__view, .{c}__date, .{c}__more, .{c}__event):active {{ transform: none; }} }}",
        # forced colours drop fills and tints: events get a border, the shape markers and today keep system colours
        f'@media (forced-colors: active) {{ :is(.{c}__event, .{c}__btn, .{c}__view, .{c}__badge) {{ border: 1px solid CanvasText; }} .{c}__mark {{ forced-color-adjust: none; background: CanvasText; }} .{c} :is(.{c}__event--focus, .{c}__key--focus) .{c}__mark {{ border-color: CanvasText; background: none; }} :is(.{c}__date[aria-current="date"], .{c}__view[aria-pressed="true"]) {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__day--sel {{ outline: 2px solid Highlight; outline-offset: -3px; }} :is(.{c}__btn, .{c}__view, .{c}__date, .{c}__more, .{c}__event):focus-visible {{ outline-color: Highlight; }} .{c}__grid .{c}__day, .{c}__week, .{c}__wrow > .{c}__day {{ border-color: CanvasText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# May 2024: the 1st is a Wednesday (2, counting Monday as 0). Today is Tuesday the 14th.
MONTH = dict(iso="2024-05", first=2, days=31, prev=30)
WS = dict(mon=0, sun=6, sat=5)
# Events, in day and start order. d: day of May; s, e: start and end (none for all-day); n: days covered.
EVENTS = [
    dict(id="board", d=2, cat="deadline"),
    dict(id="kickoff", d=6, s="09:30", e="10:30", cat="customer"),
    dict(id="panel", d=8, s="14:00", e="15:00", cat="meeting"),
    dict(id="pn", d=10, s="11:00", e="11:30", cat="meeting"),
    dict(id="standup", d=13, s="09:00", e="09:30", cat="meeting"),
    dict(id="onboard", d=13, s="13:00", e="14:30", cat="customer"),
    dict(id="review", d=14, s="10:00", e="11:00", cat="meeting"),
    dict(id="qbr", d=14, s="10:30", e="12:00", cat="customer"),
    dict(id="plan", d=14, s="14:00", e="16:00", cat="focus"),
    dict(id="offsite", d=15, n=2, cat="away"),
    dict(id="vat", d=16, cat="deadline"),
    dict(id="standup2", d=17, s="09:00", e="09:30", cat="meeting"),
    dict(id="ml", d=17, s="11:00", e="11:30", cat="meeting"),
    dict(id="renewal", d=17, s="13:00", e="14:00", cat="customer"),
    dict(id="gonogo", d=17, s="15:00", e="16:00", cat="meeting"),
    dict(id="retro", d=17, s="16:00", e="16:45", cat="meeting"),
    dict(id="security", d=22, s="15:00", e="16:00", cat="meeting"),
    dict(id="leave", d=24, n=4, cat="away"),
    dict(id="sync", d=28, s="10:00", e="11:00", cat="customer"),
    dict(id="close", d=31, cat="deadline"),
]
TITLES = dict(board="Board pack due", kickoff="Northwind Traders kickoff", panel="Hiring panel", pn="1:1 Priya Nair",
              standup="Standup", onboard="Acme Logistics onboarding", review="Design review", qbr="Northwind Traders QBR",
              plan="Q3 planning", offsite="Field Operations offsite", vat="VAT return due", standup2="Standup",
              ml="1:1 Marcus Lee", renewal="Acme Logistics renewal", gonogo="Release go/no-go", retro="Sprint retro",
              security="Security review", leave="Marcus Lee out", sync="Northwind Traders sync", close="Month-end close")
BASE = dict(month_title="May 2024", month_name="May", year="2024", week_fmt="{a} – {b} {month} {year}",
            week=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            week_long=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            weekend=[5, 6], date_fmt="{wd} {d} {month}", day_label="{date}, {count}",
            count=dict(none="no events", one="1 event", many="{n} events"),
            ev_timed="{title}, {date}, {start} to {end}, {cat}", ev_allday="{title}, {date}, all day, {cat}",
            ev_span="{title}, {date} to {end}, all day, {cat}", range_fmt="{start} – {end}", cont="{title}, continued",
            more="+{n} more", more_sr=" on {date}",
            prev_month="Previous month", next_month="Next month", prev_week="Previous week", next_week="Next week", today_btn="Today",
            views_label="View", view_month="Month", view_week="Week", add="New event", readonly_badge="View only",
            legend_label="Categories", cats=dict(meeting="Meeting", customer="Customer", deadline="Deadline", away="Out of office", focus="Focus time"),
            allday="All day", loading_text="Loading events…", empty_month="Nothing scheduled in May. Events you create or accept appear here.",
            empty_week="Nothing scheduled this week. Events you create or accept appear here.",
            error_text="Couldn't load events for May. Nothing in your calendar has changed.", retry="Try again",
            titles=TITLES, today=14, fit=3, marks=True, side=True)


def _fill(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


def _mins(t):
    return int(t[:2]) * 60 + int(t[3:])


def _wd(d):
    """Weekday of day d of May 2024, Monday 0. Works for the April and June days around the month too."""
    return (MONTH["first"] + d - 1) % 7


def _date(m, d):
    return _fill(m["date_fmt"], wd=m["week_long"][_wd(d)], d=d, month=m["month_name"])


def _count(m, n):
    k = m["count"]
    if n == 0:
        return k["none"]
    if n == 1:
        return k["one"]
    if n == 2 and "two" in k:
        return k["two"]
    return _fill(k["many"], n=n)


def _items(d, col, last):
    """What day d shows, in order: all-day bars (a multi-day event starts its bar on its first day and again at the
    start of each row), continuations of bars that started earlier in the row, then timed events. last: the row's last day."""
    alls, timed = [], []
    for e in EVENTS:
        if e.get("s"):
            if e["d"] == d:
                timed.append(dict(ev=e, kind="timed"))
            continue
        n = e.get("n", 1)
        if e["d"] <= d < e["d"] + n:
            if d == e["d"] or col == 0:
                alls.append(dict(ev=e, kind="bar", span=min(e["d"] + n, last + 1) - d, frm=d != e["d"], on=e["d"] + n - 1 > last))
            else:
                alls.append(dict(ev=e, kind="cont"))
    return alls + timed


def _layout(evs, side):
    """Side by side: each timed event's column and the number of columns among the events it overlaps."""
    ends, cols = [], []
    for e in evs:
        s, placed = _mins(e["s"]), False
        for i in range(len(ends)):
            if ends[i] <= s:
                ends[i] = _mins(e["e"])
                cols.append(i)
                placed = True
                break
        if not placed:
            ends.append(_mins(e["e"]))
            cols.append(len(ends) - 1)
    out = []
    for i, e in enumerate(evs):
        n = 1
        for j, f in enumerate(evs):
            if _mins(f["s"]) < _mins(e["e"]) and _mins(e["s"]) < _mins(f["e"]):
                n = max(n, cols[j] + 1)
        out.append((cols[i], n) if side else (0, 1))
    return out


def _ev_name(m, e):
    t, cat, date = m["titles"][e["id"]], m["cats"][e["cat"]], _date(m, e["d"])
    if e.get("s"):
        return _fill(m["ev_timed"], title=t, date=date, start=e["s"], end=e["e"], cat=cat)
    if e.get("n", 1) > 1:
        return _fill(m["ev_span"], title=t, date=date, end=_date(m, e["d"] + e["n"] - 1), cat=cat)
    return _fill(m["ev_allday"], title=t, date=date, cat=cat)


def _li(c, m, it, week, extra, lay=None):
    esc = _h.escape
    e = it["ev"]
    x = f" {c}__item--extra" if extra else ""
    if it["kind"] == "cont":
        return f'<li class="{c}__item {c}__item--cont{x}"><span class="{c}__cont">{esc(_fill(m["cont"], title=m["titles"][e["id"]]))}</span></li>'
    cls, st = f"{c}__item", ""
    if it["kind"] == "bar" and it["span"] > 1:
        cls += f" {c}__item--span"
        st = f' style="--_span: {it["span"]}"'
    if lay:
        top = _mins(e["s"]) - 540
        st = f' style="--_top: {top}; --_len: {_mins(e["e"]) - _mins(e["s"])}; --_col: {lay[0]}; --_cols: {lay[1]}"'
    mods = f" {c}__event--{e['cat']}"
    if not e.get("s"):
        mods += f" {c}__event--allday"
    if it.get("frm"):
        mods += f" {c}__event--from"
    if it.get("on"):
        mods += f" {c}__event--on"
    mark = f'<span class="{c}__mark"></span>' if m.get("marks") else ""
    cat = f'<span class="{c}__cat">{esc(m["cats"][e["cat"]])}</span>' if m.get("marks") else ""
    title = f'<span class="{c}__name">{esc(m["titles"][e["id"]])}</span>'
    if e.get("s") and week:
        inner = mark + title + f'<span class="{c}__time">{esc(_fill(m["range_fmt"], start=e["s"], end=e["e"]))}</span>' + cat
    elif e.get("s"):
        inner = mark + f'<span class="{c}__time">{esc(e["s"])}</span>' + title + cat
    else:
        inner = mark + title + cat
    return (f'<li class="{cls}{x}"{st}><button class="{c}__event{mods}" type="button" aria-label="{esc(_ev_name(m, e))}">'
            f'{inner}</button></li>')


def render(look, m, uid="cal"):
    """HTML for one look in one state. m is BASE updated with the view, week start, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"cal-{look['id']}"
    esc = _h.escape
    week = m.get("view") == "week"
    busy, err, ro = bool(m.get("loading")), bool(m.get("error")), bool(m.get("readonly"))
    none = bool(m.get("empty")) or busy or err
    ws = WS[m.get("week_start") or "mon"]
    today, sel = m["today"], m.get("selected") or 0
    w0 = today - (_wd(today) - ws) % 7
    mods = f" {c}--week" if week else ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="calendar"')
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__head">']
    title = _fill(m["week_fmt"], a=w0, b=w0 + 6, month=m["month_name"], year=m["year"]) if week else m["month_title"]
    unit = "week" if week else "month"
    out.append(f'    <h2 class="{c}__title" id="{uid}-title" aria-live="polite">{esc(title)}</h2>')
    out.append(f'    <div class="{c}__nav"><button class="{c}__btn {c}__btn--icon" type="button" aria-label="{esc(m["prev_" + unit])}">{icon("prev")}</button>'
               f'<button class="{c}__btn" type="button">{esc(m["today_btn"])}</button>'
               f'<button class="{c}__btn {c}__btn--icon" type="button" aria-label="{esc(m["next_" + unit])}">{icon("next")}</button></div>')
    if ro:
        out.append(f'    <span class="{c}__badge">{esc(m["readonly_badge"])}</span>')
    if m.get("views_on"):
        out.append(f'    <div class="{c}__views" role="group" aria-label="{esc(m["views_label"])}">'
                   f'<button class="{c}__view" type="button" aria-pressed="{"false" if week else "true"}">{esc(m["view_month"])}</button>'
                   f'<button class="{c}__view" type="button" aria-pressed="{"true" if week else "false"}">{esc(m["view_week"])}</button></div>')
    if m.get("add_on") and not ro:
        out.append(f'    <button class="{c}__btn {c}__btn--primary" type="button">{icon("plus")}{esc(m["add"])}</button>')
    out.append("  </div>")
    if m.get("legend_on"):
        mark = f'<span class="{c}__mark"></span>' if m.get("marks") else ""
        out.append(f'  <ul class="{c}__legend" aria-label="{esc(m["legend_label"])}">'
                   + "".join(f'<li class="{c}__key {c}__key--{k}">{mark}{esc(m["cats"][k])}</li>' for k in CATS) + "</ul>")
    if busy:
        out.append(f'  <p class="{c}__msg" role="status">{esc(m["loading_text"])}</p>')
    elif err:
        out.append(f'  <p class="{c}__msg {c}__msg--error" role="alert">{icon("alert")}<span>{esc(m["error_text"])}</span>'
                   f'<button class="{c}__btn" type="button">{esc(m["retry"])}</button></p>')
    elif m.get("empty"):
        t = m["empty_week"] if week else m["empty_month"]
        if t:
            out.append(f'  <p class="{c}__msg">{esc(t)}</p>')
    aria = f'role="grid" aria-labelledby="{uid}-title"' + (' aria-busy="true"' if busy else "")

    def day_cls(d):
        cls = f"{c}__day"
        if _wd(d) in m["weekend"]:
            cls += f" {c}__day--weekend"
        if d == today:
            cls += f" {c}__day--today"
        if d == sel:
            cls += f" {c}__day--sel"
        return cls

    def date_btn(d, n, tab):
        date = _date(m, d)
        label = date if (busy or err) else _fill(m["day_label"], date=date, count=_count(m, n))
        cur = ' aria-current="date"' if d == today else ""
        return (f'<button class="{c}__date" type="button" data-date="{MONTH["iso"]}-{d:02d}" tabindex="{0 if tab else -1}" aria-label="{esc(label)}"{cur}>'
                f'<span class="{c}__dow">{esc(m["week"][_wd(d)])}</span><span class="{c}__num">{d}</span></button>')

    skel = f'<span class="{c}__skel" aria-hidden="true"></span>'
    if not week:
        lead = (MONTH["first"] - ws) % 7
        rows = (lead + MONTH["days"] + 6) // 7
        target = sel or today
        out.append(f'  <table class="{c}__grid" {aria}>')
        out.append('    <thead><tr role="row">' + "".join(
            f'<th class="{c}__wd" role="columnheader" scope="col" abbr="{esc(m["week_long"][(ws + i) % 7])}">{esc(m["week"][(ws + i) % 7])}</th>' for i in range(7)) + "</tr></thead>")
        out.append("    <tbody>")
        for r in range(rows):
            cells = []
            for k in range(7):
                d = r * 7 + k - lead + 1
                if d < 1 or d > MONTH["days"]:
                    n = MONTH["prev"] + d if d < 1 else d - MONTH["days"]
                    wk = f" {c}__day--weekend" if (ws + k) % 7 in m["weekend"] else ""
                    cells.append(f'<td class="{c}__day {c}__day--out{wk}" role="gridcell"><span class="{c}__date {c}__date--out" aria-hidden="true">{n}</span></td>')
                    continue
                found = _items(d, k, min(d + 6 - k, MONTH["days"]))
                its = [] if none else found
                over = len(its) > m["fit"]
                show = m["fit"] - 1 if over else len(its)
                body = date_btn(d, len(its), d == target)
                if busy and found:
                    body += skel
                if its:
                    lid = f' id="{uid}-d{d}"' if over else ""
                    body += f'<ul class="{c}__events"{lid}>' + "".join(_li(c, m, it, False, i >= show) for i, it in enumerate(its)) + "</ul>"
                if over:
                    body += (f'<button class="{c}__more" type="button" aria-expanded="false" aria-controls="{uid}-d{d}">{esc(_fill(m["more"], n=len(its) - show))}'
                             f'<span class="{c}__sr">{esc(_fill(m["more_sr"], date=_date(m, d)))}</span></button>')
                sa = ' aria-selected="true"' if d == sel else ""
                cells.append(f'<td class="{day_cls(d)}" role="gridcell"{sa}>{body}</td>')
            out.append('      <tr role="row">' + "".join(cells) + "</tr>")
        out += ["    </tbody>", "  </table>"]
    else:
        days = [w0 + i for i in range(7)]
        per = [_items(d, i, w0 + 6) for i, d in enumerate(days)]
        lanes = 1
        if not none:
            for its in per:
                lanes = max(lanes, len([it for it in its if it["kind"] != "timed"]))
        target = sel if w0 <= sel <= w0 + 6 else today
        out.append(f'  <div class="{c}__week" {aria} style="--_lanes: {lanes}">')
        out.append(f'    <div class="{c}__wrow" role="row">')
        out.append(f'      <div class="{c}__gutter" aria-hidden="true"><span class="{c}__label">{esc(m["allday"])}</span><span class="{c}__hours">'
                   + "".join(f'<span class="{c}__hour">{h:02d}:00</span>' for h in range(9, 17)) + "</span></div>")
        for i, d in enumerate(days):
            its = [] if none else per[i]
            alls = [it for it in its if it["kind"] != "timed"]
            timed = [it for it in its if it["kind"] == "timed"]
            body = date_btn(d, len(its), d == target)
            if busy and per[i]:
                body += skel
            if alls:
                body += f'<ul class="{c}__allday">' + "".join(_li(c, m, it, True, False) for it in alls) + "</ul>"
            if timed:
                lay = _layout([it["ev"] for it in timed], m.get("side"))
                body += f'<ul class="{c}__slots">' + "".join(_li(c, m, it, True, False, lay[j]) for j, it in enumerate(timed)) + "</ul>"
            sa = ' aria-selected="true"' if d == sel else ""
            out.append(f'      <div class="{day_cls(d)}" role="gridcell"{sa}>{body}</div>')
        out += ["    </div>", "  </div>"]
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every button has a name (aria-label or text), and every grid is labelled."""
    for b in _re.findall(r"<button [^>]*>.*?</button>", html, _re.S):
        if 'aria-label="' not in b.split(">")[0] and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    grids = _re.findall(r'<[^>]+role="grid"[^>]*>', html)
    return bool(grids) and all("aria-labelledby=" in g or "aria-label=" in g for g in grids)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__day--today", "__day--weekend", "__day--sel", "__day--out", "__day--open", "__item--extra", "__item--span", "__item--cont",
                "__more", "__skel", "__msg--error", "__badge", 'aria-current="date"', 'aria-pressed="true"', ":disabled", "__slots", "__allday",
                "--s ", "--l ", "@container", ":dir(rtl)", "focus-visible", ":hover", ":active", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="selected", name="Day open", m=dict(selected=16)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="error", name="Error", m=dict(error=True)),
    dict(id="readonly", name="View only", m=dict(readonly=True)),
]
PARITY_STATES = ("default", "selected", "loading", "empty")

DE = dict(month_title="Mai 2024", month_name="Mai", week_fmt="{a}.–{b}. {month} {year}",
          week=["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
          week_long=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
          date_fmt="{wd}, {d}. {month}", count=dict(none="keine Termine", one="1 Termin", many="{n} Termine"),
          ev_timed="{title}, {date}, {start} bis {end} Uhr, {cat}", ev_allday="{title}, {date}, ganztägig, {cat}",
          ev_span="{title}, {date} bis {end}, ganztägig, {cat}", cont="{title}, Fortsetzung", more="+{n} weitere", more_sr=" am {date}",
          prev_month="Vorheriger Monat", next_month="Nächster Monat", prev_week="Vorherige Woche", next_week="Nächste Woche", today_btn="Heute",
          views_label="Ansicht", view_month="Monat", view_week="Woche", add="Neuer Termin", readonly_badge="Nur Ansicht",
          legend_label="Kategorien", cats=dict(meeting="Besprechung", customer="Kunde", deadline="Frist", away="Abwesend", focus="Fokuszeit"),
          allday="Ganztägig", loading_text="Termine werden geladen…",
          empty_month="Im Mai ist nichts geplant. Termine, die Sie erstellen oder annehmen, erscheinen hier.",
          empty_week="Diese Woche ist nichts geplant. Termine, die Sie erstellen oder annehmen, erscheinen hier.",
          error_text="Die Termine für Mai konnten nicht geladen werden. Ihr Kalender ist unverändert.", retry="Erneut versuchen",
          titles=dict(board="Vorstandsunterlagen fällig", kickoff="Kickoff Northwind Traders", panel="Auswahlgespräch", pn="1:1 Priya Nair",
                      standup="Stand-up", onboard="Onboarding Acme Logistics", review="Design-Review", qbr="Quartalsgespräch Northwind Traders",
                      plan="Q3-Planung", offsite="Klausurtagung Field Operations", vat="Umsatzsteuervoranmeldung fällig", standup2="Stand-up",
                      ml="1:1 Marcus Lee", renewal="Vertragsverlängerung Acme Logistics", gonogo="Release-Freigabe", retro="Sprint-Retrospektive",
                      security="Sicherheitsprüfung", leave="Marcus Lee abwesend", sync="Abstimmung Northwind Traders", close="Monatsabschluss"))
AR = dict(dir="rtl", month_title="مايو 2024", month_name="مايو", week_start="sun", weekend=[4, 5],
          week=["إثنين", "ثلاثاء", "أربعاء", "خميس", "جمعة", "سبت", "أحد"],
          week_long=["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"],
          count=dict(none="لا أحداث", one="حدث واحد", two="حدثان", many="{n} أحداث"),
          ev_timed="{title}، {date}، من {start} إلى {end}، {cat}", ev_allday="{title}، {date}، طوال اليوم، {cat}",
          ev_span="{title}، من {date} إلى {end}، طوال اليوم، {cat}", cont="{title}، متواصل", more="+{n} أخرى", more_sr=" يوم {date}",
          prev_month="الشهر السابق", next_month="الشهر التالي", prev_week="الأسبوع السابق", next_week="الأسبوع التالي", today_btn="اليوم",
          views_label="العرض", view_month="شهر", view_week="أسبوع", add="حدث جديد", readonly_badge="للعرض فقط",
          legend_label="الفئات", cats=dict(meeting="اجتماع", customer="عميل", deadline="موعد نهائي", away="خارج المكتب", focus="وقت التركيز"),
          allday="طوال اليوم", loading_text="جارٍ تحميل الأحداث…",
          empty_month="لا شيء مجدول في مايو. ستظهر هنا الأحداث التي تنشئها أو تقبلها.",
          empty_week="لا شيء مجدول هذا الأسبوع. ستظهر هنا الأحداث التي تنشئها أو تقبلها.",
          error_text="تعذّر تحميل أحداث مايو. لم يتغير شيء في تقويمك.", retry="حاول مرة أخرى",
          titles=dict(board="تسليم ملف مجلس الإدارة", kickoff="انطلاق Northwind Traders", panel="لجنة التوظيف", pn="لقاء فردي مع Priya Nair",
                      standup="الاجتماع اليومي", onboard="تهيئة Acme Logistics", review="مراجعة التصميم", qbr="المراجعة الربعية مع Northwind Traders",
                      plan="تخطيط الربع الثالث", offsite="ملتقى Field Operations", vat="موعد إقرار ضريبة القيمة المضافة", standup2="الاجتماع اليومي",
                      ml="لقاء فردي مع Marcus Lee", renewal="تجديد عقد Acme Logistics", gonogo="قرار الإطلاق", retro="مراجعة السباق",
                      security="مراجعة أمنية", leave="Marcus Lee في إجازة", sync="متابعة مع Northwind Traders", close="إقفال نهاية الشهر"))
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        titles=dict(TITLES, review="Design review: Field Operations dispatch board and the technician mobile app",
                    qbr="Northwind Traders International quarterly business review (EMEA region)",
                    offsite="Field Operations leadership offsite and annual planning, Lisbon",
                    renewal="Acme Logistics enterprise contract renewal and pricing negotiation",
                    leave="Marcus Lee out of office (parental leave, back Tuesday 28 May)"),
        cats=dict(meeting="Internal meeting", customer="Customer meeting (billable)", deadline="Regulatory deadline", away="Out of office or travelling", focus="Focus time, no meetings"),
        add="Schedule a customer visit", readonly_badge="View only: shared by Priya Nair")),
    dict(id="translated", name="Translated (+30%)", m=DE),
    dict(id="rtl", name="Right to left", m=AR),
]

CONTROLS = [
    dict(id="view", name="View", default="month", options=[
        dict(id="month", name="Month", m={}),
        dict(id="week", name="Week", m=dict(view="week"))]),
    dict(id="week", name="Week starts", default="mon", options=[
        dict(id="mon", name="Monday", m=dict(week_start="mon")),
        dict(id="sun", name="Sunday", m=dict(week_start="sun"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="views", name="View switch", on=True, m=dict(views_on=True)),
    dict(id="legend", name="Legend", on=True, m=dict(legend_on=True)),
    dict(id="add", name="New event button", m=dict(add_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title", "names the grid")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(views_on=True, legend_on=True, add_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "left", "__nav": "top", "__views": "top", "__legend": "left", "__mark": "left", "__grid": "left",
                 "__day": "top", "__date": "left", "__event": "right", "__more": "right"}
ANATOMY_PICK = {"__mark": 0, "__day": 15, "__date": 15, "__event": 6, "__more": 0}
# hover, focus and pressed show on the first event of today
FORCE_FIRST = ("__day", "__event", {"hover": "--today li:first-child >", "focus": "--today li:first-child >", "active": "--today li:first-child >"})
JS = dict(file="calendar.js", parts=["*"], required=True, note="The arrow keys between days, one tab stop and +more need",
          facts="moves one tab stop between days with the arrow keys, opens a day, and shows a busy day's other events")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-calendar.js composes the same way; tools/check.py compares the two."""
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
    """What render-calendar.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, month=MONTH, ws=WS, events=EVENTS, cats=CATS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="overflow", title="Busy days", why="A day with five meetings doesn't fit a month cell. Letting it grow makes one week twice as tall and pushes the rest of the month off screen.",
         rule="Keep every row the same height: show two events and a +3 more button named with its day. It opens the rest in place, and the narrow list shows them all.",
         ms=[dict()], wide=True),
    dict(id="overlap", title="Overlapping events", why="A 10:00 review and a 10:30 customer call drawn at full width hide each other, and people double-book without seeing it.",
         rule="In the week view, overlapping events share the width in equal columns. Events that only touch, one ending as the next starts, keep the full width.",
         ms=[dict(view="week")], wide=True),
    dict(id="multi-day", title="Events across days", why="An offsite or a leave covers several days, often across a weekend. Repeated in every cell it's noise; drawn once, the other days look free.",
         rule="Draw one bar across the days it covers and start it again, with a squared edge, at the start of each week. Each covered day keeps a hidden “continued” line, so screen readers hear it on every day.",
         ms=[dict()], wide=True),
    dict(id="all-day", title="All-day events", why="Deadlines and holidays have no time. Put in the time grid, they look like a meeting at midnight or vanish above the first hour.",
         rule="Give all-day and multi-day events their own row above the hours in the week view, and in the month view draw them as filled bars before the timed events.",
         ms=[dict(view="week")], wide=True),
    dict(id="not-colour", title="Colour and a label", why="Category colours alone fail colour-blind people, printouts and high contrast, and nobody remembers what teal means.",
         rule="Each category has a colour and a shape, the legend names them, the week view and the narrow list print the category, and every event's accessible name ends with it.",
         ms=[dict(legend_on=True)], wide=True),
    dict(id="today", title="Today and weekends", why="People open a calendar to find today first, and a week with no weekend shading is slow to read.",
         rule="Fill today's date and mark it with aria-current=\"date\", and tint the weekend lightly. The weekend comes from the locale: Saturday and Sunday here, Friday and Saturday in much of the Middle East.",
         ms=[dict()], wide=True),
    dict(id="week-start", title="First day of the week", why="Weeks start on Monday in Germany and most of Europe and on Sunday in the US. The wrong first column makes people read the wrong day.",
         rule="Take the first day and the weekend from the user's locale or settings, and give each column header an abbr with the full day name.",
         ms=[DE, dict(week_start="sun")], wide=True),
    dict(id="translation", title="30% longer when translated", why="German titles, day names and buttons run longer, and the header wraps first.",
         rule="Let the header wrap, truncate event titles with an ellipsis while the full name stays in the button, and translate the names read aloud as well as the visible text.",
         ms=[DE], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the week runs right to left: Previous points right, bars grow to the left, and the weekend may be Friday and Saturday.",
         rule="Use logical properties so dir=\"rtl\" mirrors the grid and the bars, flip the arrow icons, swap ← and → in the script, and take the week start and the weekend from the locale.",
         ms=[AR], wide=True),
    dict(id="narrow", title="Narrow screens", why="Seven columns on a phone leave about 45px a day: titles disappear and the events become tiny targets.",
         rule="Below 400px the same markup becomes an agenda: one row per day with events, times and categories written out, and empty days hidden but today kept.",
         ms=[dict(width="narrow")]),
    dict(id="empty", title="Empty week", why="An empty grid looks like a failed load or a wrong filter, and people reload or ask support.",
         rule="Say there's nothing scheduled and where new events will appear. Keep the grid so people can still open a day, and read each day as “no events”.",
         ms=[dict(view="week", empty=True)], wide=True),
    dict(id="loading", title="Loading", why="Events arrive after the grid. A blank month for a second reads as “nothing on”, and a count read aloud before the data arrives is wrong.",
         rule="Draw the grid at once with placeholders, set aria-busy on the grid and say “Loading events…” in a status line. Leave the event count out of day names until the events arrive.",
         ms=[dict(loading=True)], wide=True),
    dict(id="keyboard", title="Keyboard", why="A month is 35 days and dozens of events. One Tab stop each makes the page unusable from a keyboard.",
         rule="One day holds the tab stop. The arrow keys move between days (↑ ↓ by week), Home and End go to the ends of the week, Enter or Space opens the day. Tab then reaches that day's events and +more, then leaves the calendar.",
         ms=[dict(selected=16)], wide=True),
    dict(id="event-names", title="Names that stand alone", why="A screen reader hearing “Standup, button” can't tell which day or time it is, and voice users can't tell two Standups apart.",
         rule="Name each event with its title, day, time and category (“Design review, Tuesday 14 May, 10:00 to 11:00, Meeting”), and each day button with its date and how many events it has.",
         ms=[dict(view="week")], wide=True),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so category colours, today's circle and the open day disappear.",
         rule="Under forced-colors: active, events get a border, shape markers are drawn in CanvasText, today and the pressed view use Highlight, and the open day gets a Highlight outline.",
         ms=[dict(selected=16)], wide=True),
]

SPEC = dict(
    use=["A person's or a team's schedule over a month or a week: meetings, site visits, shifts, deadlines and absences.",
         "Scheduling where the time of day and clashes matter: the week view, with overlaps side by side.",
         "Planning work against dates: releases, renewals, payroll and month-end close."],
    avoid=[("Picking one date in a form", "a date picker"),
           ("Upcoming items where free time doesn't matter", "an agenda list or a table sorted by date"),
           ("Months or years of history", "a table with a date filter"),
           ("Booking one of a few open slots", "a list of slot buttons grouped by day")],
    anatomy=[("Title", "__title", "Required", "The month or week on screen: a heading and a polite live region; it names the grid."),
             ("Previous, Today, Next", "__nav", "Required", "Change the month or week; the arrows mirror in right-to-left."),
             ("View switch", "__views", "Optional", "Month and Week as toggle buttons with aria-pressed."),
             ("Legend", "__legend", "Optional", "Each category's shape, colour and name."),
             ("Category marker", "__mark", "Required", "A shape per category, so colour is never the only cue."),
             ("Grid", "__grid", "Required", "role=\"grid\": a table in the month, a row of day columns in the week."),
             ("Day", "__day", "Required", "A grid cell: today, weekend, selected and outside-the-month are modifiers."),
             ("Date", "__date", "Required", "The day's button, named with the date and its number of events; holds the tab stop."),
             ("Event", "__event", "Required", "A button named with the title, day, time and category."),
             ("More", "__more", "Optional", "Appears on busy days: “+3 more on Friday 17 May”, opens the rest in place.")],
    keys=[("Tab", "The header buttons, then the day that holds the tab stop, then that day's events and +more, then out of the calendar."),
          ("← →", "Previous and next day (swapped in right-to-left). In the narrow list, the previous and next day shown."),
          ("↑ ↓", "The same day in the previous and next week of the month grid; in the narrow list, the previous and next day shown."),
          ("Home / End", "The first and last day of the week row."),
          ("Enter or Space on a day", "Opens the day: calendar.js marks it selected and sends a calendar:day event with the date, for your app to show it."),
          ("Enter or Space on an event", "Runs your click handler: events are buttons (or links to the event's page)."),
          ("Enter on +3 more", "Shows the day's other events in place and moves focus to the first of them."),
          ("Esc", "Closes the open day and returns focus to its +more button.")],
    sr=[("Entering the grid", "“May 2024, grid”, then the day: “Tuesday 14 May, 3 events, current date, button”."),
        ("Event", "“Design review, Tuesday 14 May, 10:00 to 11:00, Meeting, button.”"),
        ("Busy day", "“+3 more on Friday 17 May, button, collapsed.”"),
        ("Multi-day", "The first day reads the whole span; the next days read “Field Operations offsite, continued”."),
        ("Loading", "“Loading events…” from the status line; the grid is aria-busy."),
        ("Changing month", "The title is a polite live region: “June 2024”."),
        ("Open day", "The cell carries aria-selected=\"true\", so it's read as selected.")],
    responsive=[("Below 560px", "Times leave the month grid; titles truncate and the full name stays in each button."),
                ("Below 400px", "The same markup becomes an agenda: days with events (and today) as rows, times and categories written out, +more expanded."),
                ("Touch", "Use the L size: 44px day buttons, taller events and 44px header buttons."),
                ("Zoom 200%", "The container narrows, so the agenda takes over before the grid becomes unreadable."),
                ("Semantics", "Rows and cells carry explicit row and gridcell roles, so the agenda's display change doesn't depend on the browser keeping table semantics."),
                ("High contrast", "Events keep a border and their shape marker; today and the pressed view use Highlight.")],
    dos=[(dict(marks=False, legend_on=False), "Don't tell categories apart by colour alone.",
          dict(legend_on=True), "Do add a shape, a legend and the category's name."),
         (dict(fit=9), "Don't let one busy day stretch its week.",
          dict(), "Do show two events and +3 more."),
         (dict(view="week", side=False), "Don't draw overlapping events on top of each other.",
          dict(view="week"), "Do place them side by side."),
         (dict(view="week", empty=True, empty_week=""), "Don't leave an empty week unexplained.",
          dict(view="week", empty=True), "Do say nothing is scheduled and where events will appear.")],
)
