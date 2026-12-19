"""Date pickers, covered end to end: one anatomy (a typed date field, its calendar button and the calendar dialog),
six looks, single dates and ranges, two week starts, three sizes, every state and the edge cases real product
screens hit. Rendered by render() here and, in the browser, by src/assets/js/render-datepicker.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <div class="date-{look}[ --range][ --s|--l]" [dir] data-ug="datepicker">
            <label __label for>Due date</label>   (a range: <span __label id> and a role="group" control)
            <div __control> <input __field>[ <span __dash> <input __field>] <button __toggle aria-haspopup="dialog"
              aria-expanded aria-controls> </div>
            [<p __msg>format hint, or the error</p>]
            <div __pop role="dialog" aria-labelledby="{label}" [hidden]>
              <div __head> <button __nav> <div __month aria-live="polite"> <button __nav> </div>
              [<div __presets role="group"> <button __preset data-preset> </div>]
              <table __grid role="grid" aria-labelledby="{month}" data-month data-week-start>
                <th __wd scope="col" abbr> ... <td __cell[ --today|--sel|--start|--end|--in|--out] [aria-selected]>
                <button __day data-date tabindex aria-label="14 March 2025"[ aria-current="date"][ aria-disabled]>
              </table>
              [<div __foot> <button __btn data-action> </div>]
            </div>
          </div>
The field always takes typing; the calendar is a shortcut. datepicker.js opens and closes it, moves one roving
tab stop with the arrow, Home, End and Page keys, writes the picked date and returns focus to the button. The
calendar is placed under the field; the gallery shows it in the flow so the page can measure it. The sample month
is fixed (March 2025) so every render is the same. Copied code ships closed and with no "today": datepicker.js
works today out from the clock. A gallery specimen that shows today pins it with data-today on the grid (the 12th).
"""
import html as _h
import re as _re

ERR = "var(--danger, #b42318)"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"cal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
         "prev": '<path d="m15 6-6 6 6 6"/>',
         "next": '<path d="m9 6 6 6-6 6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes and selection colours. rules: its own CSS, with {c} for its class.
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", vars="--_dr: 50%;", rules=[
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__pop { border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 12px 32px -8px rgba(16, 24, 40, .2), 0 2px 6px rgba(16, 24, 40, .06); }"],
     note="The reference picker: an outlined field that sits with the text inputs, and the calendar on a raised card. Round days, a filled selection, a ringed today."),
    dict(id="soft", name="Soft", family="Filled", vars="--_dr: 8px;", rules=[
        ".{c}__control { border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__pop { border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 18px 40px -12px rgba(16, 24, 40, .25); }",
        ".{c}__head { margin: -12px -12px 0; padding: 8px 12px; border-radius: 14px 14px 0 0; background: var(--bg-2, #f4f5f7); }"],
     note="A filled field for settings panels and cards, with a tinted month bar and rounded-square days. The field keeps a --muted baseline so its edge passes 3:1."),
    dict(id="compact", name="Compact", family="Dense", vars="--_cell: 32px; --_h: 32px; --_fr: 6px; --_dr: 4px;", rules=[
        ".{c} { font-size: 13px; }",
        ".{c}__control { padding-inline: 8px 2px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__toggle { width: 28px; height: 28px; }",
        ".{c}__pop { gap: 6px; padding: 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 8px 20px -6px rgba(16, 24, 40, .18); }"],
     note="32px fields and days for dense admin screens and filter bars, where the picker sits beside other compact controls. Days stay above the 24px target size."),
    dict(id="underline", name="Underline", family="Editorial", vars="--_dr: 0px; --_sel: var(--fg, #111318); --_on: var(--bg, #fff); --_band: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff));", rules=[
        ".{c}__control { padding-inline: 0; border-bottom: 1px solid var(--muted, #666e7b); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }",
        ".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control { border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); outline: 2px solid var(--danger, #b42318); outline-offset: 2px; }",  # keep the error edge; focus adds a ring
        ".{c}:has(.{c}__field[readonly]) .{c}__control, .{c}:has(.{c}__field:disabled) .{c}__control { background: transparent; border-bottom: 1px dashed var(--muted, #666e7b); }",
        ".{c}__pop { border-top: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 0 14px 30px -10px rgba(16, 24, 40, .22); }",
        ".{c}__month { font-size: calc(15px * var(--_k)); letter-spacing: -.01em; }"],
     note="A single-line field and an ink selection on square days, for reports and editorial screens. Today keeps its ring, so it never reads as chosen."),
    dict(id="mono", name="Mono", family="Developer", vars="--_h: 36px; --_fr: 6px; --_dr: 4px;", rules=[
        ".{c}__field, .{c}__grid, .{c}__month { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }",
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__pop { border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 6px 16px -6px rgba(16, 24, 40, .2); }"],
     note="Monospace digits that line up, for audit logs, filters and settings where dates sit next to IDs and timestamps."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_dr: 0px; --_sel: #111111; --_on: #fde047; --_band: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800);", rules=[
        ".{c}__control, .{c}__pop {  --muted: color-mix(in srgb, var(--fg, #111318) 50%, #8597ae); --line: var(--fg, #111318); --bg-2: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800); color: var(--fg, #111318); }",
        ".{c}__control { border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__control:hover { box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { " + FOCUS + " }",
        ".{c}__pop { border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, monospace; }"],
     note="A white box with a frame and a hard shadow, and a black-and-yellow selection; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Outline", "Filled", "Dense", "Editorial", "Developer", "Playful"]
SELECTED = ".{c}__cell--sel .{c}__day, .{c}__cell--start .{c}__day, .{c}__cell--end .{c}__day"


def look_css(L):
    c = f"date-{L['id']}"
    sel = SELECTED.replace("{c}", c)
    band = "var(--_band, color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)))"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_cell: 36px; --_h: 40px; --_fr: 8px; --_dr: 8px; {L['vars']} position: relative; display: inline-grid; gap: 6px; width: 240px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--range {{ width: 320px; max-width: 100%; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__control {{ display: flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(var(--_h) * var(--_k)); padding-inline: 12px 4px; border-radius: var(--_fr); transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__field {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; height: calc((var(--_h) - 2px) * var(--_k)); margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__dash {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__toggle {{ flex: none; display: grid; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f'.{c}__toggle:hover, .{c}__toggle[aria-expanded="true"] {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}',
        f".{c}__toggle:focus-visible {{ {FOCUS} }}",
        f".{c}__toggle:disabled {{ cursor: not-allowed; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        # error: a border, an icon and a message that says how to fix it (never colour alone)
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__control {{ border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR}; }}',
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__msg {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-weight: 500; }}',
        # disabled: unavailable for now; read-only: visible and copyable, with no calendar
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; opacity: .7; cursor: not-allowed; }}",
        f".{c}:has(.{c}__field[readonly]) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; }}",
        f".{c}:has(.{c}__field[readonly]:focus-visible) .{c}__control {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
        # the calendar: under the field, aligned to its start
        f".{c}__pop {{ position: absolute; top: calc(100% + 6px); inset-inline-start: 0; z-index: 20; box-sizing: border-box; display: grid; gap: 8px; width: max-content; max-width: calc(100vw - 16px); padding: 12px; animation: {c}-in .14s ease-out; }}",
        f".{c}__pop[hidden] {{ display: none; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(-4px); }} }}",
        f".{c}__head {{ display: flex; align-items: center; gap: 8px; }}",
        f".{c}__month {{ flex: 1; font-size: calc(14px * var(--_k)); font-weight: 600; text-align: center; }}",
        f".{c}__nav {{ flex: none; display: grid; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318); cursor: pointer; }}",
        f".{c}__nav:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__nav:focus-visible {{ {FOCUS} }}",
        f".{c}:dir(rtl) .{c}__nav svg {{ transform: scaleX(-1); }}",
        f".{c}__grid {{ border-collapse: collapse; table-layout: fixed; }}",
        f".{c}__wd {{ width: calc(var(--_cell) * var(--_k)); height: 28px; padding: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-align: center; }}",
        f".{c}__cell {{ padding: 1px 0; text-align: center; }}",
        f".{c}__day {{ position: relative; box-sizing: border-box; display: inline-grid; place-items: center; width: calc(var(--_cell) * var(--_k)); height: calc(var(--_cell) * var(--_k)); margin: 0; padding: 0; border: 0; border-radius: var(--_dr); background: transparent; color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_k)); font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .12s, color .12s; }}",
        f'.{c}__cell:not(.{c}__cell--sel):not(.{c}__cell--start):not(.{c}__cell--end) > .{c}__day:not([aria-hidden]):not([aria-disabled="true"]):hover {{ background: var(--bg-2, #f4f5f7); }}',
        f".{c}__day:focus-visible {{ z-index: 1; {FOCUS} }}",
        f".{c}__day--out {{ color: var(--muted, #666e7b); cursor: default; }}",
        f'.{c}__day[aria-current="date"] {{ box-shadow: inset 0 0 0 1px var(--muted, #666e7b); font-weight: 700; }}',
        f'.{c}__day[aria-disabled="true"] {{ color: var(--muted, #666e7b); text-decoration: line-through; opacity: .55; cursor: not-allowed; }}',
        f"{sel} {{ background: var(--_sel, var(--accent, #2f62e8)); color: var(--_on, var(--on-accent, #fff)); font-weight: 600; }}",
        # a range: the ends are filled, the days between sit on a band that runs through the cells
        f".{c}__cell--in {{ background: {band}; box-shadow: inset 0 1px 0 var(--accent, #2f62e8), inset 0 -1px 0 var(--accent, #2f62e8); }}",  # FG-11: the band is 1.21:1; its edges hold 3:1
        f".{c}__cell--start {{ background: linear-gradient(to right, transparent 50%, {band} 50%); }}",
        f".{c}__cell--end {{ background: linear-gradient(to left, transparent 50%, {band} 50%); }}",
        f".{c}__cell--start.{c}__cell--end {{ background: none; }}",
        f".{c}:dir(rtl) .{c}__cell--start {{ background: linear-gradient(to left, transparent 50%, {band} 50%); }}",
        f".{c}:dir(rtl) .{c}__cell--end {{ background: linear-gradient(to right, transparent 50%, {band} 50%); }}",
        f".{c}__presets {{ display: flex; flex-wrap: wrap; gap: 6px; }}",
        f".{c}__preset {{ min-height: 28px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 12px; cursor: pointer; }}",
        f".{c}__foot {{ display: flex; justify-content: space-between; gap: 8px; padding-top: 8px; border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__btn {{ min-height: 32px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; }}",
        f".{c}__btn--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}",
        f":is(.{c}__preset, .{c}__btn):hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__btn--primary:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}",
        f":is(.{c}__preset, .{c}__btn):focus-visible {{ {FOCUS} }}",
        f":is(.{c}__preset, .{c}__btn, .{c}__day, .{c}__nav):active {{ transform: translateY(1px); }}",
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.22 * var(--density, 1)); }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__pop {{ animation: none; }} .{c}__control, .{c}__toggle, .{c}__day {{ transition: none; }} :is(.{c}__preset, .{c}__btn, .{c}__day, .{c}__nav):active {{ transform: none; }} }}",
        # forced colours drop fills and shadows: outline the field and the calendar, and mark the days with system colours
        f"@media (forced-colors: active) {{ .{c}__control, .{c}__pop {{ border: 1px solid CanvasText; }} {sel} {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} .{c}__cell--in, .{c}__cell--start, .{c}__cell--end {{ background: none; }} .{c}__cell--in .{c}__day {{ outline: 1px dashed CanvasText; outline-offset: -3px; }} .{c}__day[aria-current=\"date\"] {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
EN_MONTHS = dict(mar=dict(title="March 2025", name="March", year="2025", iso="2025-03", first=5, days=31, prev=28),
                 apr=dict(title="April 2025", name="April", year="2025", iso="2025-04", first=1, days=30, prev=31))
BASE = dict(label="Due date", range_label="Billing period", hint="Use DD/MM/YYYY.", placeholder="DD/MM/YYYY",
            value="14/03/2025", start="10/03/2025", end="21/03/2025", start_label="Start date", end_label="End date",
            choose="Choose date", choose_range="Choose dates", prev="Previous month", next="Next month",
            months=EN_MONTHS, week=["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"],
            week_long=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            day_fmt="{d} {month} {year}", presets_label="Shortcuts",
            presets=[["today", "Today"], ["tomorrow", "Tomorrow"], ["next-week", "In a week"]],
            presets_range=[["last-7", "Last 7 days"], ["this-month", "This month"], ["last-month", "Last month"]],
            today_btn="Today", clear="Clear", apply="Apply",
            open=False, month="mar", today=0, sel=14, rs=10, re=21)
SHOW = dict(open=True, today=12)  # the gallery's own specimen: open, with a pinned today


def _day(m, mo, d):
    return m["day_fmt"].replace("{d}", str(d)).replace("{month}", mo["name"]).replace("{year}", mo["year"])


def render(look, m, uid="due"):
    """HTML for one look in one state. m is BASE updated with the mode, week start, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"date-{look['id']}"
    esc = _h.escape
    rng = bool(m.get("range"))
    ro, off = bool(m.get("readonly")), bool(m.get("disabled"))
    opened = bool(m.get("open")) and not ro and not off
    err = m.get("error") or ""
    msg = err or m.get("hint") or ""
    mods = f" {c}--range" if rng else ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="datepicker"')
    out = [f'<div {" ".join(attrs)}>']
    if rng:
        out.append(f'  <span class="{c}__label" id="{uid}-label">{esc(m["range_label"])}</span>')
        out.append(f'  <div class="{c}__control" role="group" aria-labelledby="{uid}-label">')
    else:
        out.append(f'  <label class="{c}__label" id="{uid}-label" for="{uid}">{esc(m["label"])}</label>')
        out.append(f'  <div class="{c}__control">')

    def field(fid, value, name):
        a = [f'class="{c}__field"', f'id="{fid}"', 'type="text"', 'inputmode="numeric"', 'autocomplete="off"', f'placeholder="{esc(m["placeholder"])}"']
        if value:
            a.append(f'value="{esc(value)}"')
        if name:
            a.append(f'aria-label="{esc(name)}"')
        if err:
            a.append('aria-invalid="true"')
        if msg:
            a.append(f'aria-describedby="{uid}-msg"')
        if off:
            a.append("disabled")
        if ro:
            a.append("readonly")
        return f'    <input {" ".join(a)}>'
    if rng:
        out.append(field(uid, m["start"] if m.get("value") else "", m["start_label"]))
        out.append(f'    <span class="{c}__dash" aria-hidden="true">–</span>')
        out.append(field(f"{uid}-end", m["end"] if m.get("value") else "", m["end_label"]))
    else:
        out.append(field(uid, m.get("value") or "", ""))
    if not ro:
        dis = " disabled" if off else ""
        out.append(f'    <button class="{c}__toggle" type="button" aria-label="{esc(m["choose_range"] if rng else m["choose"])}" aria-haspopup="dialog" '
                   f'aria-expanded="{"true" if opened else "false"}" aria-controls="{uid}-cal"{dis}>{icon("cal", 18)}</button>')
    out.append("  </div>")
    if msg:
        out.append(f'  <p class="{c}__msg" id="{uid}-msg">{icon("alert", 14) if err else ""}{esc(msg)}</p>')
    if not ro:
        out += _calendar(c, m, uid, rng, opened)
    out.append("</div>")
    return "\n".join(out)


def _calendar(c, m, uid, rng, opened):
    esc = _h.escape
    mo = m["months"][m.get("month") or "mar"]
    out = [f'  <div class="{c}__pop" role="dialog" id="{uid}-cal" aria-labelledby="{uid}-label"{"" if opened else " hidden"}>',
           f'    <div class="{c}__head">',
           f'      <button class="{c}__nav" type="button" aria-label="{esc(m["prev"])}">{icon("prev")}</button>',
           f'      <div class="{c}__month" id="{uid}-month" aria-live="polite">{esc(mo["title"])}</div>',
           f'      <button class="{c}__nav" type="button" aria-label="{esc(m["next"])}">{icon("next")}</button>',
           "    </div>"]
    if m.get("presets_on"):
        ps = m["presets_range"] if rng else m["presets"]
        out.append(f'    <div class="{c}__presets" role="group" aria-label="{esc(m["presets_label"])}">'
                   + "".join(f'<button class="{c}__preset" type="button" data-preset="{p[0]}">{esc(p[1])}</button>' for p in ps) + "</div>")
    ws = 6 if m.get("week_start") == "sun" else 0
    extra = ""
    if m.get("min"):
        extra += f' data-min="{mo["iso"]}-{m["min"]:02d}"'
    if m.get("blocked"):
        extra += ' data-days="weekdays"'
    if m.get("today"):
        extra += f' data-today="{mo["iso"]}-{m["today"]:02d}"'
    out.append(f'    <table class="{c}__grid" role="grid" aria-labelledby="{uid}-month" data-month="{mo["iso"]}" data-week-start="{0 if ws else 1}"{extra}>')
    out.append("      <thead><tr>" + "".join(f'<th class="{c}__wd" scope="col" abbr="{esc(m["week_long"][(ws + i) % 7])}">{esc(m["week"][(ws + i) % 7])}</th>' for i in range(7)) + "</tr></thead>")
    out.append("      <tbody>")
    lead = (mo["first"] - ws) % 7
    today = m.get("today") or 0
    filled = bool(m.get("value"))
    sel = (m.get("sel") or 0) if filled and not rng else 0
    rs, re_ = (m.get("rs") or 0, m.get("re") or 0) if filled and rng else (0, 0)
    target = sel or ((rs or 1) if re_ else 0) or today or 1
    for r in range(6):
        cells = []
        for k in range(7):
            d = r * 7 + k - lead + 1
            if d < 1 or d > mo["days"]:
                n = mo["prev"] + d if d < 1 else d - mo["days"]
                cells.append(f'<td class="{c}__cell {c}__cell--out"><span class="{c}__day {c}__day--out" aria-hidden="true">{n}</span></td>')
                continue
            cls, chosen = f"{c}__cell", False
            if d == today:
                cls += f" {c}__cell--today"
            if sel and d == sel:
                cls += f" {c}__cell--sel"
                chosen = True
            if re_ and (rs or 1) <= d <= re_:
                chosen = True
                if d == rs:
                    cls += f" {c}__cell--start"
                if d == re_:
                    cls += f" {c}__cell--end"
                if d != rs and d != re_:
                    cls += f" {c}__cell--in"
            wd = (mo["first"] + d - 1) % 7
            a = [f'class="{c}__day"', 'type="button"', f'data-date="{mo["iso"]}-{d:02d}"', f'tabindex="{0 if d == target else -1}"', f'aria-label="{esc(_day(m, mo, d))}"']
            if d == today:
                a.append('aria-current="date"')
            if (m.get("min") and d < m["min"]) or (m.get("blocked") and wd >= 5):
                a.append('aria-disabled="true"')
            picked = ' aria-selected="true"' if chosen else ""
            cells.append(f'<td class="{cls}"{picked}><button {" ".join(a)}>{d}</button></td>')
        out.append("        <tr>" + "".join(cells) + "</tr>")
    out += ["      </tbody>", "    </table>"]
    if m.get("footer"):
        if rng:
            btns = (f'<button class="{c}__btn" type="button" data-action="clear">{esc(m["clear"])}</button>'
                    f'<button class="{c}__btn {c}__btn--primary" type="button" data-action="apply">{esc(m["apply"])}</button>')
        else:
            btns = (f'<button class="{c}__btn" type="button" data-action="today">{esc(m["today_btn"])}</button>'
                    f'<button class="{c}__btn" type="button" data-action="clear">{esc(m["clear"])}</button>')
        out.append(f'    <div class="{c}__foot">{btns}</div>')
    out.append("  </div>")
    return out


def named(html):
    """Every field has a label or an aria-label, and every button has text or an aria-label."""
    fors = set(_re.findall(r'\sfor="([^"]+)"', html))
    for tag in _re.findall(r"<input [^>]*>", html):
        if "aria-label=" not in tag and not any(f'id="{f}"' in tag for f in fors):
            return False
    return all("aria-label=" in b or _re.search(r">[^<\s]", b) for b in _re.findall(r"<button [^>]*>[^<]*", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', 'aria-expanded="true"', "[hidden]", 'aria-current="date"', 'aria-disabled="true"',
                "__cell--sel", "__cell--in", "__cell--start", "__cell--end", "__day--out", "--range", "--s ", "--l ", ":dir(rtl)",
                "focus-visible", ":hover", ":active", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ERROR = dict(open=False, value="31/02/2025", start="31/02/2025", error="There's no 31 February. Enter a date like 14/03/2025.")
STATES = [
    dict(id="default", name="Open", m=dict(open=True)),
    dict(id="empty", name="Empty", m=dict(open=False, value="")),
    dict(id="filled", name="Filled", m=dict(open=False)),
    dict(id="hover", name="Hover", m=dict(open=True), force="hover"),
    dict(id="focus", name="Focus", m=dict(open=True), force="focus"),
    dict(id="disabled", name="Disabled", m=dict(open=False, disabled=True, hint="Available once the invoice is approved.")),
    dict(id="readonly", name="Read-only", m=dict(open=False, readonly=True, hint="Set by the contract. Ask finance to change it.")),
    dict(id="error", name="Error", m=ERROR),
]
PARITY_STATES = ("default", "empty", "error")

DE_MONTHS = dict(mar=dict(EN_MONTHS["mar"], title="März 2025", name="März"), apr=dict(EN_MONTHS["apr"], title="April 2025", name="April"))
AR_MONTHS = dict(mar=dict(EN_MONTHS["mar"], title="مارس 2025", name="مارس"), apr=dict(EN_MONTHS["apr"], title="أبريل 2025", name="أبريل"))
CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Contract renewal date shown on invoices and reminder emails",
         range_label="Reporting period for the quarterly revenue and usage summary", hint="Use DD/MM/YYYY. We send a reminder 30 days before this date.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Fälligkeitsdatum", range_label="Abrechnungszeitraum", hint="Format: TT.MM.JJJJ",
         placeholder="TT.MM.JJJJ", value="14.03.2025", start="10.03.2025", end="21.03.2025", start_label="Startdatum", end_label="Enddatum",
         choose="Datum auswählen", choose_range="Zeitraum auswählen", prev="Vorheriger Monat", next="Nächster Monat", months=DE_MONTHS,
         week=["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"], week_long=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
         day_fmt="{d}. {month} {year}", presets_label="Schnellauswahl",
         presets=[["today", "Heute"], ["tomorrow", "Morgen"], ["next-week", "In einer Woche"]],
         presets_range=[["last-7", "Letzte 7 Tage"], ["this-month", "Dieser Monat"], ["last-month", "Letzter Monat"]],
         today_btn="Heute", clear="Löschen", apply="Übernehmen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="تاريخ الاستحقاق", range_label="فترة الفوترة", hint="استخدم الصيغة يوم/شهر/سنة.",
         placeholder="يوم/شهر/سنة", choose="اختر التاريخ", choose_range="اختر الفترة", start_label="تاريخ البداية", end_label="تاريخ النهاية",
         prev="الشهر السابق", next="الشهر التالي", months=AR_MONTHS, week=["ن", "ث", "ر", "خ", "ج", "س", "ح"],
         week_long=["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"], presets_label="اختصارات",
         presets=[["today", "اليوم"], ["tomorrow", "غدًا"], ["next-week", "بعد أسبوع"]],
         presets_range=[["last-7", "آخر 7 أيام"], ["this-month", "هذا الشهر"], ["last-month", "الشهر الماضي"]],
         today_btn="اليوم", clear="مسح", apply="تطبيق")),
]

CONTROLS = [
    dict(id="mode", name="Mode", default="single", options=[
        dict(id="single", name="Single", m={}),
        dict(id="range", name="Range", m=dict(range=True))]),
    dict(id="week", name="Week starts", default="mon", options=[
        dict(id="mon", name="Monday", m={}),
        dict(id="sun", name="Sunday", m=dict(week_start="sun"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="hint", name="Format hint", on=True, off=dict(hint="")),
    dict(id="presets", name="Shortcuts", m=dict(presets_on=True)),
    dict(id="footer", name="Footer buttons", m=dict(footer=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the field and the calendar")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(presets_on=True, footer=True, open=True)
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__field": "left", "__toggle": "right", "__msg": "left", "__month": "top", "__nav": "right",
                 "__presets": "left", "__day": "left", "__foot": "right"}
ANATOMY_PICK = {}
INLINE = True  # the field and its calendar size to their content: centre them on the canvas
# hover shows on the 3rd (no day is "today" in copied code); focus on the day that holds the tab stop (the selected one)
FORCE_FIRST = ("__cell", "__day", {"hover": ':has(> [data-date$="-03"])', "focus": ':has(> [tabindex="0"])', "active": ':has(> [data-date$="-03"])'})
JS = dict(file="datepicker.js", parts=["*"], required=True, note="Opening the calendar and the arrow keys need",
          facts="opens the calendar, moves by day, week and month, and writes the picked date")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-datepicker.js composes the same way; tools/check.py compares the two."""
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
    """What render-datepicker.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="typing", title="Typing or picking", why="People who know the date type it faster than they can find it in a grid, and many never open the calendar.",
         rule="The field always takes typing. The calendar button is a shortcut, not the only way in, and a typed date moves the calendar to its month.",
         ms=[dict(open=False)]),
    dict(id="formats", title="Date formats", why="03/04/2025 is 3 April in London and 4 March in New York, and nothing in the field says which.",
         rule="Show the format in the placeholder and the hint, accept / . and - as separators, and follow the user's locale. Echo an unambiguous date back.",
         ms=[dict(open=False, value="03/04/2025", hint="Use DD/MM/YYYY. Reads as 3 April 2025.")]),
    dict(id="week-start", title="First day of the week", why="Weeks start on Monday in most of Europe and on Sunday in the US; the wrong first column makes people pick the wrong day.",
         rule="Take the first day from the locale, and give each column header an abbr so screen readers say the full day name.",
         ms=[dict(hint=""), dict(week_start="sun", hint="")], wide=True),
    dict(id="translation", title="30% longer when translated", why="German labels and month names run longer, and day headers change letters.",
         rule="Let the label wrap, size the field to the date format, and translate month names, day names and the day labels read aloud.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the week runs right to left and “previous” points right.",
         rule="The table mirrors itself under dir=\"rtl\"; mirror the arrow icons, swap ← and → in the script, and flip the range band.",
         ms=[CONTENT[2]["m"]]),
    dict(id="min-max", title="Earliest and latest dates", why="A due date in the past or a booking after the contract ends can't be accepted, but a grid of identical days doesn't say so.",
         rule="Mark days out of range with aria-disabled, keep them focusable so the arrow keys don't jump, and say the range in the hint.",
         ms=[dict(min=10, hint="From 10 March 2025, the earliest possible due date.")]),
    dict(id="unavailable", title="Unavailable days", why="Weekends and holidays are often closed for payment runs or delivery, and greyed-out days alone don't explain why.",
         rule="Strike unavailable days through as well as dimming them, never colour alone, and say why in the hint.",
         ms=[dict(blocked=True, hint="Payments run on weekdays only.")]),
    dict(id="range", title="Date ranges", why="Billing periods and reports need a start and an end, and two separate pickers lose the link between them.",
         rule="One picker with two fields. Fill both ends, run a band through the days between, and mark every day in the range as selected.",
         ms=[dict(range=True, footer=True)]),
    dict(id="across-months", title="Ranges across months", why="Periods often cross a month boundary, so the start isn't in the month on screen.",
         rule="Carry the band in from the edge of the month and keep both dates in the fields. On wide screens, show two months side by side.",
         ms=[dict(range=True, month="apr", today=0, rs=0, re=4, start="28/03/2025", end="04/04/2025")]),
    dict(id="today", title="Today and the selected day", why="When today and the chosen date look alike, people think today is already picked.",
         rule="Fill the selected day. Ring and bold today, and mark it with aria-current=\"date\" so screen readers say “current date”.",
         ms=[dict(today=12)]),
    dict(id="keyboard", title="Keyboard", why="A grid of 42 buttons is unusable if Tab stops on every one.",
         rule="One day holds the tab stop. Arrows move by day and week, Home and End to the ends of the week, Page Up and Page Down by month. Enter picks; Esc closes and returns focus to the button.",
         ms=[dict()]),
    dict(id="time-zones", title="Time zones", why="A date saved as midnight UTC shows as the day before for everyone west of London.",
         rule="Store a plain date (2025-03-14) with no time. Add a time and a zone only when the moment matters, and show the zone next to it.",
         ms=[dict(open=False)]),
    dict(id="mobile", title="Phones", why="Seven 32px columns are fiddly under a thumb, and a popup can cover the field it belongs to.",
         rule="On touch screens, use 44px days and open the calendar as a full-width sheet, or use the native date input. Keep typing available either way.",
         ms=[dict(size="l", open=False, width="narrow")]),
    dict(id="invalid", title="Impossible dates", why="Some libraries read 31/02/2025 as 3 March and save the wrong date without a word.",
         rule="Reject impossible dates when the field loses focus, with a message that gives a valid example. Never correct them silently.",
         ms=[ERROR]),
    dict(id="empty", title="No date yet", why="An empty field with no hint leaves people guessing the order of day and month.",
         rule="Show the format as the placeholder and in the hint, and open the calendar on today's month with today in the tab stop.",
         ms=[dict(open=False, value="")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so the selected day and the range band disappear.",
         rule="Under forced-colors: active the selected days use Highlight, the band becomes a dashed outline, and today keeps a border.",
         ms=[dict(range=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="A calendar that slides in on every open bothers people who are sensitive to motion.",
         rule="Under prefers-reduced-motion the calendar appears without sliding and days don't animate when pressed.",
         ms=[dict(open=False)]),
]
EDGES = [dict(e, ms=[{"open": True, **m} for m in e["ms"]]) for e in EDGES]  # open unless the case says closed

SPEC = dict(
    use=["A date people may know or may need to look up: a due date, a start date, a renewal date.",
         "A period for billing, reports and filters, with a start and an end.",
         "Dates near today, where seeing the week helps (deadlines, scheduling)."],
    avoid=[("A date of birth", "three fields or a typed date"),
           ("A moment in time", "a date picker plus a time field and the time zone"),
           ("“Last 30 days” and other relative periods", "a select with presets"),
           ("A month or a year on its own", "a select")],
    anatomy=[("Label", "__label", "Required", "Names the field; the calendar dialog is labelled by it too."),
             ("Field", "__field", "Required", "Takes a typed date; the format is in the placeholder and the hint."),
             ("Calendar button", "__toggle", "Required", "Opens the calendar; aria-expanded says whether it's open."),
             ("Message", "__msg", "Optional", "The format, replaced by the error when the date is wrong."),
             ("Calendar", "__pop", "Required", "A dialog under the field, labelled by the field's label."),
             ("Month", "__month", "Required", "The month on screen, a polite live region."),
             ("Previous and next", "__nav", "Required", "Change the month; the arrows mirror in right-to-left."),
             ("Shortcuts", "__presets", "Optional", "Today, tomorrow or common periods, one click away."),
             ("Day", "__day", "Required", "A button named with the full date; today carries aria-current."),
             ("Footer", "__foot", "Optional", "Today and Clear, or Clear and Apply for a range.")],
    keys=[("Tab", "The field, then the calendar button. Inside the calendar: the month buttons, the day with the tab stop, then the footer."),
          ("Enter or Space on the button", "Opens the calendar with focus on the selected day, or today."),
          ("← →", "Previous and next day (swapped in right-to-left)."),
          ("↑ ↓", "The same day in the previous and next week."),
          ("Home / End", "The first and last day of the week."),
          ("Page Up / Page Down", "The previous and next month; with Shift, the previous and next year."),
          ("Enter or Space on a day", "Picks it, writes the field and closes the calendar."),
          ("Esc", "Closes the calendar and returns focus to the button.")],
    sr=[("Field", "“Due date, edit text, 14/03/2025. Use DD/MM/YYYY.”"),
        ("Button", "“Choose date, button, collapsed, has popup dialog.”"),
        ("Opening", "“Due date, dialog. March 2025, grid. 14 March 2025, selected, button.”"),
        ("Today", "“12 March 2025, current date, button.”"),
        ("Another month", "The month is a polite live region: “April 2025”."),
        ("Unavailable day", "“8 March 2025, dimmed, button.”"),
        ("Error", "“Due date, edit text, invalid entry. There's no 31 February. Enter a date like 14/03/2025.”")],
    responsive=[("Placement", "Under the field, aligned to its start (its end in right-to-left); above it when there's no room below."),
                ("Under 480px", "The calendar opens as a full-width sheet and days grow to 44px."),
                ("Touch", "Use the native date input on phones when you need neither ranges nor unavailable days."),
                ("Zoom 200%", "The calendar reflows inside the screen; the field stays typeable."),
                ("High contrast", "Highlight marks the selected days; today and the range keep borders.")],
    dos=[(dict(open=False, value="", placeholder="", hint=""), "Don't leave people to guess the format.",
          dict(open=False, value=""), "Do show it in the placeholder and the hint."),
         (dict(open=False, value="03/03/2025"), "Don't quietly turn 31/02 into 3 March.",
          ERROR, "Do reject it and give an example."),
         (dict(blocked=True, hint=""), "Don't dim days without saying why.",
          dict(blocked=True, hint="Payments run on weekdays only."), "Do say why in the hint."),
         (dict(hint="Pick the start date, then the end date in a second picker."), "Don't split a period into two pickers.",
          dict(range=True), "Do use one range picker with both ends marked.")],
)
