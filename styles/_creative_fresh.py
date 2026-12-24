"""The Creative set, fresh group: date pickers, time pickers, selects, sliders and file uploads.

Added 2026-12-24, after the curation pass left these five pages with six styles each. Every style here is a
different composition from the ones already on its page, not a recolour of one:
  Date pickers   Split field (day, month, year typed apart), Stay range (two dates in one field), Month grid.
  Time pickers   Digital (large hour and minute tiles with AM/PM), Day parts (tabs that swap the slots),
                 Opening hours (a switch per day that swaps Closed for two times).
  Selects        Inline label (the label sits inside a compact chip), Rich options (icon, name and description
                 per option, on the customisable select where the browser has it), Joined pair (two selects, one group).
  Sliders        Histogram range (two thumbs under a distribution), Level bar (the bar is the control),
                 Stepped labels (the label under the thumb goes bold).
  File uploads   Profile photo, Photo slots, CSV import.
Sliders use slider.js (data-ug="slider"); every other style is CSS only on native controls. Each keeps a
:focus-visible indicator and a disabled state, and with prefers-reduced-motion it changes state at once.
Loaded by styles/_creative.py."""

TOKENS = [("$bg2", "var(--bg-2, #f4f5f7)"), ("$bg", "var(--bg, #fff)"), ("$fg", "var(--fg, #111318)"), ("$muted", "var(--muted, #666e7b)"),
          ("$line", "var(--line, #e5e7eb)"), ("$onacc", "var(--on-accent, #fff)"), ("$acc", "var(--accent, #2f62e8)"),
          ("$danger", "var(--danger, #b42318)"), ("$success", "var(--success, #067647)"),
          ("$ease", "cubic-bezier(.2, .8, .2, 1)"), ("$spring", "cubic-bezier(.34, 1.8, .64, 1)"), ("$soft", "cubic-bezier(.34, 1.3, .64, 1)"),
          ("$ring", "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"),
          ("$hide", "position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none;"),
          ("$sr", "position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;")]


def _t(text, b):
    """A style's CSS or HTML: ~ is its base class, $name a token with its light fallback, an easing or a shared fragment."""
    out = text.strip().replace(" ~ ", " \x00 ").replace("~", b).replace("\x00", "~")   # " ~ " stays the sibling combinator
    for k, v in TOKENS:
        out = out.replace(k, v)
    return out


def _svg(cls, paths, s=16):
    body = "".join(p if p.startswith("<") else f'<path d="{p}"/>' for p in paths)
    return (f'<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


CHECK = ["m5 12.5 4.5 4.5L19 7.5"]
CARET = ["m6 9 6 6 6-6"]
ARROW = ["M5 12h14", "m13 6 6 6-6 6"]
PLUS = ["M12 5v14M5 12h14"]
SUN = ['<circle cx="12" cy="12" r="4"/>', "M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"]
SUNSET = ["M3 18h18", "M7 18a5 5 0 0 1 10 0", "M12 7v2.5M5.6 10.6l1.8 1.8M18.4 10.6l-1.8 1.8"]
MOON = ["M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"]
SORT = ["M4 7h13M4 12h9M4 17h5", "m16 15 3 3 3-3M19 18v-8"]
SHIELD = ["M12 3 5 6v5.5c0 4.3 2.9 7.6 7 9.5 4.1-1.9 7-5.2 7-9.5V6z"]
PEN = ["M4 20h4L19 9l-4-4L4 16z", "m13.5 6.5 4 4"]
EYE = ["M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z", '<circle cx="12" cy="12" r="3"/>']
CAMERA = ["M4 8h3l1.5-2.5h7L17 8h3v11H4z", '<circle cx="12" cy="13" r="3.5"/>']
TABLE = ["M4 5h16v14H4z", "M4 10h16M4 14.5h16M10 5v14"]


def _style(sid, name, tags, html, css, note, js=False):
    """js=False marks a style as CSS only on its card; the sliders pass None and take the component's answer (slider.js)."""
    d = dict(id=sid, name=name, family="Creative", tags=tags, html=html, css=css, note=note)
    if js is not None:
        d["js"] = js
    return d


# ------------------------------------------------------------------ date pickers

def _date_split():
    b = "date-split-field"

    def part(cap, ph, n, pat, ac):
        mod = f" {b}__part--year" if n == 4 else ""
        return (f'<label class="{b}__part{mod}"><span class="{b}__cap">{cap}</span><input class="{b}__input" type="text" inputmode="numeric" '
                f'autocomplete="{ac}" placeholder="{ph}" maxlength="{n}" pattern="{pat}" required aria-describedby="{b}-error"></label>')

    sep = f'<span class="{b}__sep" aria-hidden="true">/</span>'
    parts = [part("Day", "DD", 2, "(0?[1-9]|[12][0-9]|3[01])", "bday-day"), part("Month", "MM", 2, "(0?[1-9]|1[0-2])", "bday-month"),
             part("Year", "YYYY", 4, "(19|20)[0-9][0-9]", "bday-year")]
    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Date of birth</legend>\n  <div class="{b}__box">\n    '
            + f"\n    {sep}\n    ".join(parts) + f'\n    {_svg(f"{b}__done", CHECK, 18)}\n  </div>\n'
            f'  <p class="{b}__hint" id="{b}-hint">For example, 27 03 1994.</p>\n  <p class="{b}__error" id="{b}-error">Enter a real date, like 27 03 1994.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 300px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 6px; padding: 0; font-weight: 600; }
.~__box { display: flex; align-items: flex-end; gap: 6px; padding: 8px 14px 10px; border: 1.5px solid $muted; border-radius: 12px; background: $bg; transition: border-color .15s; }
.~__box:hover { border-color: $fg; }
.~__box:focus-within { border-color: $acc; }
.~__part { display: grid; gap: 2px; }
.~__cap { color: $muted; font-size: 11px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }
.~__input { box-sizing: border-box; width: 46px; height: 36px; padding: 0 4px; border: 0; border-radius: 6px; background: transparent; color: $fg; font: inherit; font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; }
.~__part--year .~__input { width: 72px; }
.~__input::placeholder { color: $muted; font-weight: 400; }
.~__input:focus-visible { $ring }
.~__input:user-invalid { color: $danger; text-decoration: underline; text-underline-offset: 4px; }
.~__sep { padding-bottom: 6px; color: $muted; font-size: 20px; }
.~__done { margin-inline-start: auto; margin-bottom: 9px; color: $success; opacity: 0; scale: .4; transition: opacity .15s, scale .15s; }
.~__box:not(:has(.~__input:invalid)) .~__done { opacity: 1; scale: 1; transition: opacity .2s, scale .45s $spring; }
.~__hint, .~__error { margin: 6px 0 0; font-size: 13px; }
.~__hint { color: $muted; }
.~__error { display: none; color: $danger; }
.~:has(.~__input:user-invalid) .~__error { display: block; }
.~:has(.~__input:user-invalid) .~__hint { display: none; }
.~:has(.~__input:user-invalid) .~__box { border-color: $danger; }
.~__input:disabled { cursor: not-allowed; }
.~__box:has(.~__input:disabled) { border-style: dashed; opacity: .6; }
@media (prefers-reduced-motion: reduce) { .~__done, .~__box:not(:has(.~__input:invalid)) .~__done { transition: none; } }''', b)
    return _style("split-field", "Split field", ["typed", "known-date", "fields", "validation"], html, css,
                  "Day, month and year typed apart, for dates people know by heart: no calendar to page through. Each part checks itself as you leave it, and a tick shows once all three hold a real value. The group is described by its hint and each part by the error text, which CSS shows; set aria-invalid where you validate in script.")


def _date_stay():
    b = "date-stay-range"

    def half(cap, v):
        return (f'<label class="{b}__half"><span class="{b}__cap">{cap}</span>'
                f'<input class="{b}__input" type="date" value="{v}" min="2026-06-01" required></label>')

    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Your stay</legend>\n  <div class="{b}__box">\n    {half("Check in", "2026-06-12")}\n'
            f'    <span class="{b}__arrow" aria-hidden="true">{_svg(f"{b}__tip", ARROW, 14)}</span>\n    {half("Check out", "2026-06-15")}\n  </div>\n'
            f'  <p class="{b}__hint" id="{b}-hint">Check in from 3 pm, check out by 11 am.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 340px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 6px; padding: 0; font-weight: 600; }
.~__box { position: relative; display: grid; grid-template-columns: 1fr 1fr; border: 1.5px solid $muted; border-radius: 14px; background: $bg; transition: border-color .15s; }
.~__box:hover { border-color: $fg; }
.~__half { --_s: 14px; position: relative; display: block; min-width: 0; height: 60px; border-radius: 12px; cursor: pointer; }
.~__half:first-child { border-inline-end: 1px solid $line; border-start-end-radius: 0; border-end-end-radius: 0; }
.~__half:last-child { --_s: 22px; }
.~__half:has(.~__input:focus-visible) { outline: 2px solid $acc; outline-offset: -2px; border-radius: 12px; }
.~__cap { position: absolute; z-index: 1; top: 9px; inset-inline-start: var(--_s); color: $muted; font-size: 12px; font-weight: 500; pointer-events: none; }
.~__input { position: relative; display: block; box-sizing: border-box; width: 100%; height: 100%; min-width: 0; padding-block: 27px 9px; padding-inline: var(--_s) 10px; border: 0; border-radius: inherit; background: transparent; color: $fg; font: inherit; font-size: 15px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; outline: none; }
.~__input:invalid { color: $muted; }
.~__input::-webkit-calendar-picker-indicator { position: absolute; inset: 0; width: auto; height: auto; margin: 0; padding: 0; opacity: 0; cursor: pointer; }
.~__arrow { position: absolute; z-index: 1; inset-inline: 0; top: 50%; display: grid; place-items: center; width: 24px; height: 24px; margin: -12px auto 0; box-sizing: border-box; border: 1px solid $line; border-radius: 50%; background: $bg; color: $muted; pointer-events: none; transition: background-color .2s, border-color .2s, color .2s; }
.~__arrow:dir(rtl) { rotate: 180deg; }
.~__box:not(:has(.~__input:invalid)) .~__arrow { border-color: $acc; background: $acc; color: $onacc; }
.~__box:not(:has(.~__input:invalid)) .~__tip { animation: ~-nudge .5s $ease; }
.~__hint { margin: 6px 0 0; color: $muted; font-size: 13px; }
.~__input:disabled { cursor: not-allowed; }
.~__box:has(.~__input:disabled) { border-style: dashed; opacity: .6; }
@keyframes ~-nudge { 0%, 100% { translate: 0; } 45% { translate: 4px 0; } }
@media (prefers-reduced-motion: reduce) { .~__arrow { transition: none; } .~__box:not(:has(.~__input:invalid)) .~__tip { animation: none; } }''', b)
    return _style("stay-range", "Stay range", ["range", "booking", "joined", "native"], html, css,
                  "Two native date inputs joined in one field, each with its own label. Each input fills its half, so a click anywhere on it opens the browser's calendar and the keyboard still types the date; the arrow between them fills once both dates are set. It does not stop a check-out before the check-in: set the second input's min from the first in script.")


def _date_months():
    b = "date-month-grid"
    names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    cells = []
    for i, n in enumerate(names):
        now = f" {b}__m--now" if i == 5 else ""
        attr = " checked" if i == 4 else (" disabled" if i > 5 else "")
        cells.append(f'<label class="{b}__m{now}"><input class="{b}__input" type="radio" name="{b}" aria-label="{n}"{attr}><span class="{b}__chip">{n[:3]}</span></label>')
    years = "".join(f'<option{" selected" if y == 2026 else ""}>{y}</option>' for y in (2024, 2025, 2026))
    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Statement month</legend>\n  <div class="{b}__panel">\n'
            f'    <label class="{b}__year"><span class="{b}__sr">Year</span><select class="{b}__select">{years}</select>{_svg(f"{b}__caret", CARET, 14)}</label>\n'
            f'    <div class="{b}__grid">\n      ' + "\n      ".join(cells) + f'\n    </div>\n  </div>\n  <p class="{b}__hint" id="{b}-hint">The dot marks this month. Later months have no statement yet.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 280px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 6px; padding: 0; font-weight: 600; }
.~__panel { display: grid; gap: 10px; padding: 12px; border: 1px solid $line; border-radius: 14px; background: $bg; }
.~__year { position: relative; display: inline-flex; align-items: center; justify-self: start; }
.~__sr { $sr }
.~__select { height: 36px; padding-block: 0; padding-inline: 10px 28px; border: 0; border-radius: 8px; background: $bg2; color: $fg; font: inherit; font-weight: 600; font-variant-numeric: tabular-nums; appearance: none; cursor: pointer; transition: background-color .15s; }
.~__select:hover { background: color-mix(in srgb, $fg 10%, $bg); }
.~__select:focus-visible { $ring }
.~__caret { position: absolute; inset-inline-end: 8px; top: 50%; margin-top: -7px; color: $muted; pointer-events: none; }
.~__grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
.~__m { position: relative; display: grid; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.~__m:has(:disabled) { cursor: not-allowed; }
.~__input { $hide }
.~__chip { position: relative; display: grid; place-items: center; height: 40px; border-radius: 10px; font-weight: 500; transition: background-color .15s, color .15s; }
.~__m:not(:has(:disabled)):hover .~__chip { background: $bg2; }
.~__m--now .~__chip::after { content: ""; position: absolute; bottom: 5px; inset-inline: 0; width: 4px; height: 4px; margin-inline: auto; border-radius: 50%; background: currentColor; }
.~__input:checked + .~__chip { background: $acc; color: $onacc; font-weight: 600; animation: ~-pop .35s $ease; }
.~__input:focus-visible + .~__chip { $ring }
.~__input:disabled + .~__chip { opacity: .45; }
.~__hint { margin: 6px 0 0; color: $muted; font-size: 13px; }
@keyframes ~-pop { 0% { scale: .88; } 60% { scale: 1.06; } 100% { scale: 1; } }
@media (prefers-reduced-motion: reduce) { .~__chip { transition: none; } .~__input:checked + .~__chip { animation: none; } }
@media (forced-colors: active) { .~__input:checked + .~__chip { forced-color-adjust: none; background: Highlight; color: HighlightText; } .~__input:disabled + .~__chip { opacity: 1; color: GrayText; } }''', b)
    return _style("month-grid", "Month grid", ["month", "period", "radio", "grid"], html, css,
                  "For choices that are a month, not a day: statements, reports, card expiry. Twelve native radios in a grid with the year as a select, so the arrow keys walk the months and no day is ever asked for. Months that can't be picked are disabled, never hidden.")


# ------------------------------------------------------------------ time pickers

def _time_digital():
    b = "time-digital"

    def num(name, v, pat):
        return (f'<label class="{b}__part"><span class="{b}__sr">{name}</span><input class="{b}__num" type="text" inputmode="numeric" '
                f'maxlength="2" pattern="{pat}" value="{v}" required aria-describedby="{b}-error"></label>')

    def opt(t, on):
        return f'<label class="{b}__opt"><input class="{b}__input" type="radio" name="{b}"{" checked" if on else ""}><span class="{b}__tag">{t}</span></label>'

    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Alarm</legend>\n  <div class="{b}__row">\n    {num("Hour", "07", "(0?[1-9]|1[0-2])")}\n'
            f'    <span class="{b}__colon" aria-hidden="true">:</span>\n    {num("Minute", "30", "[0-5][0-9]")}\n'
            f'    <span class="{b}__ampm" role="radiogroup" aria-label="AM or PM">{opt("AM", True)}{opt("PM", False)}</span>\n  </div>\n'
            f'  <p class="{b}__hint" id="{b}-hint">Rings on weekdays.</p>\n  <p class="{b}__error" id="{b}-error">Use an hour from 1 to 12 and minutes from 00 to 59.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 290px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 8px; padding: 0; font-weight: 600; }
.~__row { display: flex; align-items: stretch; gap: 8px; }
.~__part { display: grid; }
.~__sr { $sr }
.~__num { box-sizing: border-box; width: 78px; height: 78px; padding: 0; border: 1.5px solid transparent; border-radius: 16px; background: $bg2; color: $fg; font: inherit; font-size: 38px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: center; transition: background-color .15s, border-color .15s, translate .2s $ease; }
.~__num:hover { border-color: $muted; }
.~__num:focus-visible { $ring background: color-mix(in srgb, $acc 10%, $bg); translate: 0 -2px; }
.~__num:user-invalid { border-color: $danger; color: $danger; text-decoration: underline; text-underline-offset: 6px; }
.~__colon { align-self: center; color: $muted; font-size: 32px; font-weight: 600; }
.~__ampm { display: grid; grid-template-rows: 1fr 1fr; margin-inline-start: 4px; border: 1.5px solid $muted; border-radius: 12px; overflow: hidden; }
.~__opt { position: relative; display: grid; cursor: pointer; }
.~__opt + .~__opt { border-top: 1.5px solid $muted; }
.~__input { $hide }
.~__tag { display: grid; place-items: center; min-width: 48px; padding: 0 8px; font-size: 13px; font-weight: 600; transition: background-color .15s, color .15s; }
.~__opt:hover .~__tag { background: $bg2; }
.~__input:checked + .~__tag { background: $fg; color: $bg; }
.~__input:focus-visible + .~__tag { outline: 2px solid $acc; outline-offset: -3px; border-radius: 10px; }
.~__hint, .~__error { margin: 8px 0 0; font-size: 13px; }
.~__hint { color: $muted; }
.~__error { display: none; color: $danger; }
.~:has(.~__num:user-invalid) .~__error { display: block; }
.~:has(.~__num:user-invalid) .~__hint { display: none; }
.~__num:disabled { opacity: .5; cursor: not-allowed; }
.~__opt:has(:disabled) { opacity: .5; cursor: not-allowed; }
@media (prefers-reduced-motion: reduce) { .~__num, .~__tag { transition: none; } .~__num:focus-visible { translate: none; } }
@media (forced-colors: active) { .~__input:checked + .~__tag { forced-color-adjust: none; background: Highlight; color: HighlightText; } }''', b)
    return _style("digital", "Digital", ["typed", "large", "am-pm", "alarm"], html, css,
                  "Hour and minute as two large tiles you type into, with AM and PM as a native radio pair: the fastest way to set an exact time on a phone. Each tile checks its own range when you leave it. For a 24-hour clock, drop the AM/PM group and widen the hour pattern.")


def _time_parts():
    b = "time-day-parts"
    parts = [("am", "Morning", SUN, [("8:00 AM", ""), ("8:40 AM", " disabled"), ("9:20 AM", " checked"), ("10:00 AM", ""), ("10:40 AM", ""), ("11:20 AM", "")]),
             ("pm", "Afternoon", SUNSET, [("12:40 PM", ""), ("1:20 PM", ""), ("2:00 PM", " disabled"), ("3:20 PM", ""), ("4:00 PM", "")]),
             ("eve", "Evening", MOON, [("5:20 PM", ""), ("6:00 PM", ""), ("6:40 PM", "")])]
    tabs = "".join(f'<label class="{b}__part"><input class="{b}__input" type="radio" name="{b}-part" value="{k}"{" checked" if k == "am" else ""}>'
                   f'{_svg(f"{b}__icon", ic, 14)}{n}</label>' for k, n, ic, _ in parts)
    groups = []
    for k, n, _, slots in parts:
        chips = "".join(f'<label class="{b}__slot"><input class="{b}__input" type="radio" name="{b}-time"{a}><span class="{b}__chip">{t}'
                        f'{f"<span class={chr(34)}{b}__sr{chr(34)}>, booked</span>" if "disabled" in a else ""}</span></label>' for t, a in slots)
        groups.append(f'  <div class="{b}__slots {b}__slots--{k}" role="radiogroup" aria-label="{n} times">{chips}</div>')
    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Appointment, Thu 18 Jun</legend>\n'
            f'  <div class="{b}__parts" role="radiogroup" aria-label="Part of the day"><span class="{b}__glide" aria-hidden="true"></span>{tabs}</div>\n'
            + "\n".join(groups) + f'\n  <p class="{b}__hint" id="{b}-hint">40 minutes, in your time zone (UTC+5:30).</p>\n</fieldset>')
    shown = ", ".join(f'.~:has(.~__input[value="{k}"]:checked) .~__slots--{k}' for k, *_ in parts)
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 320px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 8px; padding: 0; font-weight: 600; }
.~__parts { --_i: 0; --_x: 100%; position: relative; display: grid; grid-template-columns: repeat(3, 1fr); padding: 3px; border-radius: 12px; background: $bg2; }
.~__parts:dir(rtl) { --_x: -100%; }
.~__parts:has(.~__part:nth-of-type(2) .~__input:checked) { --_i: 1; }
.~__parts:has(.~__part:nth-of-type(3) .~__input:checked) { --_i: 2; }
.~__glide { position: absolute; inset-block: 3px; inset-inline-start: 3px; width: calc((100% - 6px) / 3); border-radius: 9px; background: $bg; box-shadow: 0 1px 2px rgb(0 0 0 / .16); translate: calc(var(--_i) * var(--_x)) 0; transition: translate .35s $soft; }
.~__part { position: relative; display: flex; align-items: center; justify-content: center; gap: 6px; height: 36px; border-radius: 9px; color: $muted; font-size: 13px; font-weight: 600; cursor: pointer; transition: color .15s; }
.~__part:hover, .~__part:has(.~__input:checked) { color: $fg; }
.~__part:has(.~__input:focus-visible) { $ring }
.~__input { $hide }
.~__slots { display: none; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 12px; }
SHOWN { display: grid; }
.~__slot { position: relative; display: grid; cursor: pointer; animation: ~-in .3s $ease backwards; }
.~__slot:nth-child(3n + 2) { animation-delay: .04s; }
.~__slot:nth-child(3n) { animation-delay: .08s; }
.~__slot:has(:disabled) { cursor: not-allowed; }
.~__chip { display: grid; place-items: center; height: 38px; box-sizing: border-box; border: 1.5px solid $muted; border-radius: 999px; font-weight: 500; font-variant-numeric: tabular-nums; white-space: nowrap; transition: background-color .15s, border-color .15s, color .15s; }
.~__slot:hover .~__input:not(:disabled) + .~__chip { border-color: $fg; }
.~__input:checked + .~__chip { border-color: $fg; background: $fg; color: $bg; }
.~__input:focus-visible + .~__chip { $ring }
.~__input:disabled + .~__chip { border-style: dashed; color: $muted; text-decoration: line-through; }
.~__sr { $sr }
.~__hint { margin: 10px 0 0; color: $muted; font-size: 13px; }
@keyframes ~-in { from { opacity: 0; translate: 0 6px; } }
@media (prefers-reduced-motion: reduce) { .~__glide, .~__chip { transition: none; } .~__slot { animation: none; } }
@media (forced-colors: active) { .~__input:checked + .~__chip { forced-color-adjust: none; background: Highlight; color: HighlightText; border-color: Highlight; } .~__part:has(.~__input:checked) { outline: 2px solid Highlight; outline-offset: -2px; } }'''.replace("SHOWN", shown), b)
    return _style("day-parts", "Day parts", ["slots", "tabs", "booking", "radio"], html, css,
                  "Morning, Afternoon and Evening as a switch that swaps the slots under it, so a full day of times never shows at once. Both layers are native radio groups. A time chosen in one part stays chosen when you look at another: clear it in script if a hidden choice would surprise people.")


def _time_hours():
    b = "time-opening-hours"
    rows = [("Mon to Fri", True, "09:00", "18:00"), ("Saturday", True, "10:00", "14:00"), ("Sunday", False, "10:00", "14:00")]

    def row(day, on, a, z):
        def f(what, v):
            return f'<label class="{b}__time"><span class="{b}__sr">{day}, {what}</span><input class="{b}__field" type="time" value="{v}" step="900"></label>'
        return (f'    <div class="{b}__row"><label class="{b}__day"><input class="{b}__input" type="checkbox"{" checked" if on else ""}>'
                f'<span class="{b}__switch" aria-hidden="true"></span>{day}</label>'
                f'<span class="{b}__times">{f("opens at", a)}<span class="{b}__dash" aria-hidden="true">to</span>{f("closes at", z)}</span>'
                f'<span class="{b}__closed">Closed</span></div>')

    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Opening hours</legend>\n  <div class="{b}__list">\n'
            + "\n".join(row(*r) for r in rows) + f'\n  </div>\n  <p class="{b}__hint" id="{b}-hint">Shown on your booking page, in your time zone.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 380px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 6px; padding: 0; font-weight: 600; }
.~__list { display: grid; border: 1px solid $line; border-radius: 14px; background: $bg; }
.~__row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 10px; min-height: 36px; padding: 8px 12px; }
.~__row + .~__row { border-top: 1px solid $line; }
.~__day { position: relative; display: inline-flex; align-items: center; gap: 10px; min-height: 36px; font-weight: 500; cursor: pointer; }
.~__input { $hide }
.~__switch { position: relative; flex: none; width: 34px; height: 20px; border-radius: 999px; background: $muted; transition: background-color .15s; }
.~__switch::after { content: ""; position: absolute; top: 2px; inset-inline-start: 2px; width: 16px; height: 16px; border-radius: 50%; background: $bg; box-shadow: 0 1px 2px rgb(0 0 0 / .25); transition: translate .25s $soft; }
.~__input:checked + .~__switch { background: $acc; }
.~__input:checked + .~__switch::after { translate: 14px 0; }
.~__day:dir(rtl) .~__input:checked + .~__switch::after { translate: -14px 0; }
.~__input:focus-visible + .~__switch { $ring }
.~__times { display: none; align-items: center; gap: 6px; }
.~__row:has(.~__input:checked) .~__times { display: inline-flex; animation: ~-in .25s $ease; }
.~__row:has(.~__input:checked) .~__closed { display: none; }
.~__closed, .~__dash { color: $muted; font-size: 13px; }
.~__sr { $sr }
.~__field { box-sizing: border-box; height: 36px; padding: 0 8px; border: 1.5px solid $muted; border-radius: 8px; background: $bg; color: $fg; font: inherit; font-size: 13px; font-variant-numeric: tabular-nums; transition: border-color .15s; }
.~__field:hover { border-color: $fg; }
.~__field:focus-visible { $ring }
.~__field::-webkit-calendar-picker-indicator { display: none; }
.~__field:disabled { border-style: dashed; cursor: not-allowed; }
.~__day:has(:disabled) { opacity: .5; cursor: not-allowed; }
.~__hint { margin: 6px 0 0; color: $muted; font-size: 13px; }
@keyframes ~-in { from { opacity: 0; translate: 6px 0; } }
@media (prefers-reduced-motion: reduce) { .~__switch, .~__switch::after, .~__field { transition: none; } .~__row:has(.~__input:checked) .~__times { animation: none; } }
@media (forced-colors: active) { .~__switch { forced-color-adjust: none; background: Canvas; outline: 1px solid CanvasText; } .~__switch::after { background: CanvasText; box-shadow: none; } .~__input:checked + .~__switch { background: Highlight; } .~__input:checked + .~__switch::after { background: HighlightText; } }''', b)
    return _style("opening-hours", "Opening hours", ["schedule", "switch", "range", "settings"], html, css,
                  "A week of hours in three rows: a switch per row, and a closed day says Closed where its two times would be. The times are native inputs in 15-minute steps. A closed row's times are hidden, not cleared, so read the switch first when you save.")


# ------------------------------------------------------------------ selects

def _select_inline():
    b = "select-inline-label"
    opts = "".join(f'<option{" selected" if i == 0 else ""}>{o}</option>' for i, o in enumerate(("Newest first", "Oldest first", "Most replies", "Recently updated")))
    html = (f'<label class="{b}">{_svg(f"{b}__icon", SORT, 16)}<span class="{b}__label">Sort</span>'
            f'<select class="{b}__field">{opts}</select>{_svg(f"{b}__caret", CARET, 14)}</label>')
    css = _t('''
.~ { position: relative; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; max-width: 100%; height: 36px; padding-inline: 10px 0; border-radius: 10px; background: $bg2; color: $fg; font-size: 14px; line-height: 1.4; cursor: pointer; transition: background-color .15s; }
.~:hover { background: color-mix(in srgb, $fg 10%, $bg); }
.~:has(.~__field:focus-visible) { $ring }
.~__icon { flex: none; color: $muted; }
.~__label { color: $muted; }
.~__field { field-sizing: content; min-width: 0; height: 36px; padding: 0; padding-inline-end: 30px; border: 0; background: transparent; color: $fg; font: inherit; font-weight: 600; appearance: none; cursor: pointer; outline: none; }
.~__field option { color: $fg; background: $bg; font-weight: 400; }
.~__caret { position: absolute; inset-inline-end: 10px; top: 50%; margin-top: -7px; color: $muted; pointer-events: none; transition: translate .2s $ease; }
.~:hover .~__caret { translate: 0 2px; }
.~:has(.~__field:disabled) { opacity: .55; cursor: not-allowed; }
.~__field:disabled { cursor: not-allowed; }
@media (prefers-reduced-motion: reduce) { .~, .~__caret { transition: none; } .~:hover .~__caret { translate: none; } }
@media (forced-colors: active) { .~ { outline: 1px solid ButtonText; } }''', b)
    return _style("inline-label", "Inline label", ["compact", "toolbar", "chip", "sort"], html, css,
                  "The label lives inside the control, so a toolbar reads as a sentence: Sort, Newest first. A native select that sizes itself to the chosen option where the browser supports field-sizing, and to the longest option elsewhere. For toolbars and table headers, not for forms.")


def _select_rich():
    b = "select-rich-options"
    rows = [("admin", "Admin", "People, billing and settings", SHIELD, ""), ("editor", "Editor", "Creates and edits records", PEN, " selected"),
            ("viewer", "Viewer", "Reads and comments", EYE, "")]
    opts = "".join(f'<option value="{v}"{a}><span class="{b}__ico">{_svg(f"{b}__glyph", ic, 16)}</span><span class="{b}__text">'
                   f'<span class="{b}__name">{n}</span><span class="{b}__dash"> · </span><span class="{b}__desc">{d}</span></span></option>' for v, n, d, ic, a in rows)
    html = (f'<label class="{b}"><span class="{b}__label">Role</span>\n<select class="{b}__field">\n'
            f'  <button class="{b}__button"><selectedcontent></selectedcontent>{_svg(f"{b}__caret", CARET, 16)}</button>\n  {opts}\n</select></label>')
    css = _t('''
.~ { display: grid; gap: 6px; box-sizing: border-box; width: min(100%, 300px); color: $fg; font-size: 14px; line-height: 1.4; }
.~__label { font-weight: 600; }
.~__field { box-sizing: border-box; width: 100%; min-height: 44px; padding: 0 12px; border: 1.5px solid $muted; border-radius: 10px; background: $bg; color: $fg; font: inherit; cursor: pointer; transition: border-color .15s; }
.~__field:hover { border-color: $fg; }
.~__field:focus-visible { $ring }
.~__field:disabled { border-style: dashed; color: $muted; cursor: not-allowed; }
@supports (appearance: base-select) {
  .~__field, .~__field::picker(select) { appearance: base-select; }
  .~__field::picker-icon { display: none; }
  .~__field { display: flex; align-items: center; gap: 10px; }
  .~__button { display: contents; }
  .~__caret { flex: none; margin-inline-start: auto; color: $muted; transition: rotate .2s $ease; }
  .~__field:open .~__caret { rotate: 180deg; }
  .~__field::picker(select) { margin-block: 6px; padding: 4px; border: 1px solid $line; border-radius: 12px; background: $bg; color: $fg; box-shadow: 0 12px 32px rgb(0 0 0 / .14); opacity: 0; translate: 0 -4px; transition: opacity .15s, translate .15s, display .15s allow-discrete, overlay .15s allow-discrete; }
  .~__field:open::picker(select) { opacity: 1; translate: 0 0; }
  @starting-style { .~__field:open::picker(select) { opacity: 0; translate: 0 -4px; } }
  .~__field option { display: grid; grid-template-columns: 32px 1fr auto; align-items: center; gap: 10px; padding: 8px; border-radius: 8px; cursor: pointer; }
  .~__field option::checkmark { order: 3; color: $acc; font-weight: 700; }
  .~__field option:hover, .~__field option:focus-visible { background: $bg2; }
  .~__field option:focus-visible { outline: 2px solid $acc; outline-offset: -2px; }
  .~__field option:checked { background: color-mix(in srgb, $acc 10%, $bg); }
  .~__ico { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 8px; background: $bg2; }
  .~__field option:checked .~__ico { background: $bg; color: $acc; }
  .~__text { display: grid; min-width: 0; }
  .~__name { font-weight: 600; }
  .~__desc { color: $muted; font-size: 13px; }
  .~__dash, .~__field selectedcontent .~__desc { display: none; }
  .~__field selectedcontent { display: flex; flex: 1; align-items: center; gap: 10px; min-width: 0; }
  .~__field selectedcontent .~__ico { width: 24px; height: 24px; background: none; }
}
@media (prefers-reduced-motion: reduce) { .~__caret, .~__field::picker(select) { transition: none; } }
@media (forced-colors: active) { .~__field option:checked { outline: 2px solid Highlight; outline-offset: -2px; } }''', b)
    return _style("rich-options", "Rich options", ["descriptions", "icons", "roles", "base-select"], html, css,
                  "A real select whose options carry an icon, a name and a line that says what the choice means. It uses the customisable select (appearance: base-select) where the browser has it, with the keyboard and screen reader behaviour of a native select; elsewhere it is a plain select that reads Admin · People, billing and settings.")


def _select_pair():
    b = "select-joined-pair"

    def cell(cap, ac, opts, sel):
        o = "".join(f'<option{" selected" if x == sel else ""}>{x}</option>' for x in opts)
        return (f'<label class="{b}__cell"><span class="{b}__cap">{cap}</span><select class="{b}__field" autocomplete="{ac}">{o}</select>'
                f'{_svg(f"{b}__caret", CARET, 16)}</label>')

    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Billing region</legend>\n  <div class="{b}__group">\n'
            f'    {cell("Country", "country-name", ("Australia", "Germany", "India", "United Kingdom", "United States"), "India")}\n'
            f'    {cell("State", "address-level1", ("Karnataka", "Kerala", "Maharashtra", "Tamil Nadu", "Telangana"), "Tamil Nadu")}\n  </div>\n'
            f'  <p class="{b}__hint" id="{b}-hint">Sets the tax shown on your invoices.</p>\n</fieldset>')
    css = _t('''
.~ { box-sizing: border-box; width: min(100%, 300px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }
.~__legend { margin-bottom: 6px; padding: 0; font-weight: 600; }
.~__group { display: grid; }
.~__cell { position: relative; display: block; height: 56px; box-sizing: border-box; border: 1.5px solid $muted; background: $bg; cursor: pointer; transition: border-color .15s; }
.~__cell:first-child { border-radius: 12px 12px 0 0; }
.~__cell + .~__cell { margin-top: -1.5px; border-radius: 0 0 12px 12px; }
.~__cell:hover { z-index: 1; border-color: $fg; }
.~__cell:has(.~__field:focus-visible) { z-index: 2; border-color: $acc; $ring }
.~__cap { position: absolute; z-index: 1; top: 7px; inset-inline-start: 12px; color: $muted; font-size: 12px; font-weight: 500; pointer-events: none; }
.~__field { position: absolute; inset: 0; box-sizing: border-box; width: 100%; height: 100%; padding-block: 24px 6px; padding-inline: 12px 36px; border: 0; border-radius: inherit; background: transparent; color: $fg; font: inherit; font-size: 15px; font-weight: 500; appearance: none; cursor: pointer; outline: none; }
.~__field option { color: $fg; background: $bg; }
.~__caret { position: absolute; inset-inline-end: 12px; top: 50%; margin-top: -8px; color: $muted; pointer-events: none; transition: translate .2s $ease; }
.~__cell:hover .~__caret { translate: 0 2px; }
.~__cell:has(.~__field:disabled) { border-style: dashed; cursor: not-allowed; }
.~__field:disabled { color: $muted; cursor: not-allowed; }
.~__hint { margin: 6px 0 0; color: $muted; font-size: 13px; }
@media (prefers-reduced-motion: reduce) { .~__cell, .~__caret { transition: none; } .~__cell:hover .~__caret { translate: none; } }''', b)
    return _style("joined-pair", "Joined pair", ["grouped", "address", "stacked", "checkout"], html, css,
                  "Two native selects that belong together share one outline, each with its label inside its own cell, so the pair reads as one answer. The cell in use lifts above its neighbour, so its ring is never cut. Fill the second list from the first in script.")


# ------------------------------------------------------------------ sliders (slider.js keeps --_a, --_b and the visible value in step)

def _thumb(sel, body):
    return "\n".join(f"{sel}::{pe} {{ {body} }}" for pe in ("-webkit-slider-thumb", "-moz-range-thumb"))


TRACK = ("~__input::-webkit-slider-runnable-track { height: 100%; background: transparent; }\n"
         ".~__input::-moz-range-track { height: 100%; background: transparent; }")


def _slider_hist():
    b = "slider-histogram"
    bars = [6, 10, 18, 30, 46, 64, 82, 100, 94, 78, 62, 50, 38, 28, 20, 14, 9, 6]
    chart = "".join(f'<i class="{b}__bar" style="--_h: {h}"></i>' for h in bars)

    def inp(name, v):
        return f'<input class="{b}__input" type="range" min="0" max="400" step="20" value="{v}" aria-label="{name}" aria-valuetext="${v}">'

    html = (f'<div class="{b}" data-ug="slider" data-format="${{v}}" data-sep="," style="--_a: 20; --_b: 65" role="group" aria-label="Price per night">\n'
            f'  <div class="{b}__head"><span class="{b}__name">Price per night</span><span class="{b}__value" aria-hidden="true">$80 – $260</span></div>\n'
            f'  <div class="{b}__chart" aria-hidden="true">{chart}</div>\n'
            f'  <div class="{b}__control">{inp("Lowest price", 80)}{inp("Highest price", 260)}</div>\n'
            f'  <div class="{b}__scale" aria-hidden="true"><span>$0</span><span>$400</span></div>\n</div>')
    A = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_a) / 100)"
    B = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_b) / 100)"
    css = _t(f'''
.~ {{ --_k: 24px; --_a: 0; --_b: 100; --_to: to right; --_fill: $acc; --_rail: color-mix(in srgb, $muted 30%, $bg); display: grid; box-sizing: border-box; width: min(100%, 320px); color: $fg; font-size: 14px; line-height: 1.4; }}
.~:dir(rtl) {{ --_to: to left; }}
.~__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 10px; }}
.~__name, .~__value {{ font-weight: 600; }}
.~__value {{ font-variant-numeric: tabular-nums; }}
.~__chart {{ position: relative; display: flex; align-items: flex-end; gap: 3px; height: 52px; padding-inline: calc(var(--_k) / 2); }}
.~__bar {{ flex: 1; height: calc(var(--_h) * 1%); border-radius: 3px 3px 0 0; background: var(--_fill); }}
.~__chart::before, .~__chart::after {{ content: ""; position: absolute; inset-block: 0; background: color-mix(in srgb, $bg 80%, transparent); pointer-events: none; }}
.~__chart::before {{ inset-inline-start: 0; width: {A}; }}
.~__chart::after {{ inset-inline-end: 0; width: calc(100% - {B}); }}
.~__control {{ position: relative; height: var(--_k); margin-top: -2px; }}
.~__control::before {{ content: ""; position: absolute; inset-inline: 0; top: 50%; height: 4px; margin-top: -2px; border-radius: 999px; background: linear-gradient(var(--_to), var(--_rail) {A}, var(--_fill) 0 {B}, var(--_rail) 0); }}
.~__input {{ -webkit-appearance: none; appearance: none; position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; pointer-events: none; }}
.{TRACK}
{_thumb(".~__input", "-webkit-appearance: none; appearance: none; box-sizing: border-box; width: var(--_k); height: var(--_k); border: 2px solid var(--_fill); border-radius: 50%; background: $bg; box-shadow: 0 1px 3px rgb(0 0 0 / .25); pointer-events: auto; cursor: grab; transition: scale .15s")}
{_thumb(".~__input:hover", "scale: 1.08")}
{_thumb(".~__input:active", "scale: 1.14; cursor: grabbing")}
.~__input:focus-visible {{ outline: none; }}
{_thumb(".~__input:focus-visible", "box-shadow: 0 0 0 2px $bg, 0 0 0 4px $acc")}
.~:has(.~__input:disabled) {{ opacity: .5; }}
{_thumb(".~__input:disabled", "cursor: not-allowed")}
.~__scale {{ display: flex; justify-content: space-between; margin-top: 4px; color: $muted; font-size: 12px; font-variant-numeric: tabular-nums; }}
@media (prefers-reduced-motion: reduce) {{ {_thumb(".~__input", "transition: none")} }}
@media (forced-colors: active) {{ .~ {{ --_fill: Highlight; --_rail: CanvasText; }} .~__bar, .~__control::before {{ forced-color-adjust: none; }} .~__input {{ forced-color-adjust: none; }} {_thumb(".~__input", "background: Canvas")} {_thumb(".~__input:focus-visible", "box-shadow: 0 0 0 2px Canvas, 0 0 0 4px Highlight")} .~__chart::before, .~__chart::after {{ forced-color-adjust: none; background: color-mix(in srgb, Canvas 80%, transparent); }} }}''', b)
    return _style("histogram", "Histogram range", ["range", "two-thumbs", "distribution", "filter"], html, css,
                  "A range with two thumbs under a picture of where the results are, so people see what a narrower range costs them before they let go. The bars outside the range fade; the bars are decoration, so say the count in text too. Uses slider.js to keep the thumbs from crossing and the value in step.", js=None)


def _slider_level():
    b = "slider-level"
    html = (f'<div class="{b}" data-ug="slider" data-format="{{v}}%" data-sep="" style="--_b: 60"><label class="{b}__label">'
            f'<span class="{b}__head"><span class="{b}__name">Screen brightness</span><span class="{b}__value" aria-hidden="true">60%</span></span>'
            f'<span class="{b}__control">{_svg(f"{b}__icon", SUN, 18)}<input class="{b}__input" type="range" min="0" max="100" step="5" value="60" aria-valuetext="60%"></span></label></div>')
    css = _t(f'''
.~ {{ --_b: 0; --_to: to right; --_fill: $fg; --_rail: color-mix(in srgb, $muted 22%, $bg); display: grid; box-sizing: border-box; width: min(100%, 320px); color: $fg; font-size: 14px; line-height: 1.4; }}
.~:dir(rtl) {{ --_to: to left; }}
.~__label {{ display: grid; gap: 8px; }}
.~__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }}
.~__name, .~__value {{ font-weight: 600; }}
.~__value {{ font-variant-numeric: tabular-nums; }}
.~__control {{ position: relative; display: block; height: 44px; border-radius: 14px; overflow: hidden; background: linear-gradient(var(--_to), var(--_fill) calc(var(--_b) * 1%), var(--_rail) 0); box-shadow: inset 0 0 0 1px color-mix(in srgb, $muted 75%, $bg); transition: scale .45s $spring; }}
.~__icon {{ position: absolute; z-index: 1; inset-inline-start: 14px; top: 50%; margin-top: -9px; color: #fff; mix-blend-mode: difference; pointer-events: none; }}
.~__input {{ -webkit-appearance: none; appearance: none; position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; cursor: pointer; }}
.{TRACK}
{_thumb(".~__input", "-webkit-appearance: none; appearance: none; width: 1px; height: 44px; border: 0; border-radius: 0; background: transparent; box-shadow: none")}
.~__input:focus-visible {{ outline: none; }}
.~__control:has(.~__input:focus-visible) {{ $ring }}
.~__control:has(.~__input:active) {{ scale: 1.02 1.1; transition: scale .12s ease-out; }}
.~:has(.~__input:disabled) {{ opacity: .5; }}
.~__input:disabled {{ cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .~__control, .~__control:has(.~__input:active) {{ scale: none; transition: none; }} }}
@media (forced-colors: active) {{ .~ {{ --_fill: Highlight; --_rail: Canvas; }} .~__control {{ forced-color-adjust: none; outline: 1px solid CanvasText; }} .~__icon {{ display: none; }} }}''', b)
    return _style("level", "Level bar", ["fill", "touch", "brightness", "large"], html, css,
                  "The bar is the control: no thumb to aim at, a 44px target anywhere along it, and it swells a little under your finger. The icon inverts as the fill passes under it. A native range input, so the arrow keys and a screen reader work as usual; uses slider.js for the fill and the value.", js=None)


def _slider_stepped():
    b = "slider-stepped"
    stops = [50, 75, 100, 125, 150]
    marks = "".join(f'<span class="{b}__stop" style="--_p: {i * 25}"><span class="{b}__text">{s}%</span></span>' for i, s in enumerate(stops))
    html = (f'<div class="{b}" data-ug="slider" data-format="{{v}}%" data-sep="" style="--_b: 50"><label class="{b}__label">'
            f'<span class="{b}__name">Page zoom</span><span class="{b}__control"><input class="{b}__input" type="range" min="50" max="150" step="25" value="100" aria-valuetext="100%"></span></label>'
            f'<div class="{b}__stops" aria-hidden="true">{marks}</div></div>')
    at = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_b) / 100)"
    css = _t(f'''
.~ {{ --_k: 22px; --_b: 0; --_to: to right; --_fill: $acc; --_rail: color-mix(in srgb, $muted 45%, $bg); display: grid; box-sizing: border-box; width: min(100%, 320px); color: $fg; font-size: 14px; line-height: 1.4; }}
.~:dir(rtl) {{ --_to: to left; }}
.~__label {{ display: grid; gap: 8px; }}
.~__name {{ font-weight: 600; }}
.~__control {{ position: relative; display: block; height: 36px; }}
.~__control::before {{ content: ""; position: absolute; inset-inline: 0; top: 50%; height: 8px; margin-top: -4px; border-radius: 999px; background: linear-gradient(var(--_to), var(--_fill) {at}, var(--_rail) 0); }}
.~__control::after {{ content: ""; position: absolute; inset-inline: calc(var(--_k) / 2 - 2px); top: 50%; height: 4px; margin-top: -2px; background: radial-gradient(circle at 2px 50%, $bg 2px, transparent 2.5px) 0 0 / calc((100% - 4px) / 4) 100% repeat-x; pointer-events: none; }}
.~__input {{ -webkit-appearance: none; appearance: none; position: absolute; z-index: 1; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; cursor: pointer; }}
.{TRACK}
.~__input::-webkit-slider-thumb {{ margin-top: 7px; }}
{_thumb(".~__input", "-webkit-appearance: none; appearance: none; box-sizing: border-box; width: var(--_k); height: var(--_k); border: 2px solid var(--_fill); border-radius: 7px; background: $bg; box-shadow: 0 1px 3px rgb(0 0 0 / .25); cursor: grab; transition: scale .15s")}
{_thumb(".~__input:active", "scale: 1.12; cursor: grabbing")}
.~__input:focus-visible {{ outline: none; }}
{_thumb(".~__input:focus-visible", "box-shadow: 0 0 0 2px $bg, 0 0 0 4px $acc")}
.~:has(.~__input:disabled) {{ opacity: .5; }}
.~__input:disabled {{ cursor: not-allowed; }}
.~__stops {{ display: flex; justify-content: space-between; margin-top: -2px; font-size: 12px; font-variant-numeric: tabular-nums; }}
.~__stop {{ --_t: min(1, max(var(--_b) - var(--_p), var(--_p) - var(--_b)) / 12); display: grid; justify-items: center; width: var(--_k); color: color-mix(in srgb, $fg calc(100% - var(--_t) * 100%), $muted); font-weight: calc(700 - var(--_t) * 300); }}
.~__text {{ white-space: nowrap; }}
@media (prefers-reduced-motion: reduce) {{ {_thumb(".~__input", "transition: none")} }}
@media (forced-colors: active) {{ .~ {{ --_fill: Highlight; --_rail: Canvas; }} .~__control::before {{ forced-color-adjust: none; outline: 1px solid CanvasText; }} .~__control::after {{ display: none; }} .~__input {{ forced-color-adjust: none; }} {_thumb(".~__input", "background: Canvas")} {_thumb(".~__input:focus-visible", "box-shadow: 0 0 0 2px Canvas, 0 0 0 4px Highlight")} }}''', b)
    return _style("stepped", "Stepped labels", ["steps", "labels", "discrete", "zoom"], html, css,
                  "Five stops with their values printed under the track; the one under the thumb goes bold, worked out in CSS from the slider's position. For a handful of fixed steps where people should see every choice. Uses slider.js for the fill and the value; add a --_p per stop.", js=None)


# ------------------------------------------------------------------ file uploads (CSS only: the native file input is the target)

def _upload_avatar():
    b = "upload-avatar"
    html = (f'<label class="{b}"><span class="{b}__zone"><input class="{b}__input" type="file" accept="image/png,image/jpeg" required '
            f'aria-labelledby="{b}-label" aria-describedby="{b}-hint"><span class="{b}__face" aria-hidden="true">MK</span>'
            f'<span class="{b}__badge" aria-hidden="true">{_svg(f"{b}__cam", CAMERA, 14)}{_svg(f"{b}__tick", CHECK, 14)}</span></span>'
            f'<span class="{b}__text"><span class="{b}__title" id="{b}-label">Profile photo</span>'
            f'<span class="{b}__hint" id="{b}-hint">JPG or PNG, at least 400 px square.</span>'
            f'<span class="{b}__hint {b}__hint--ready">Photo chosen. It shows once you save.</span></span></label>')
    css = _t('''
.~ { display: inline-flex; align-items: center; gap: 14px; max-width: 100%; color: $fg; font-size: 14px; line-height: 1.4; cursor: pointer; }
.~__zone { position: relative; flex: none; width: 72px; height: 72px; border-radius: 50%; }
.~__input { position: absolute; z-index: 1; inset: 0; width: 100%; height: 100%; margin: 0; border-radius: 50%; opacity: 0; cursor: pointer; }
.~__input::file-selector-button { cursor: pointer; }
.~__face { display: grid; place-items: center; box-sizing: border-box; width: 100%; height: 100%; border: 1.5px dashed $muted; border-radius: 50%; background: color-mix(in srgb, $acc 10%, $bg); color: $acc; font-size: 22px; font-weight: 600; letter-spacing: .02em; transition: border-color .15s; }
.~__badge { position: absolute; z-index: 2; inset-inline-end: -2px; bottom: -2px; display: grid; place-items: center; width: 26px; height: 26px; border: 2px solid $bg; border-radius: 50%; background: $fg; color: $bg; pointer-events: none; transition: background-color .2s, translate .2s $ease; }
.~__cam, .~__tick { grid-area: 1 / 1; transition: opacity .15s, scale .3s $spring; }
.~__tick { opacity: 0; scale: .3; }
.~:hover .~__face { border-color: $acc; }
.~:hover .~__badge { translate: 0 -2px; }
.~__zone:has(.~__input:focus-visible) { outline: 2px solid $acc; outline-offset: 3px; }
.~__input:valid ~ .~__face { border-style: solid; border-color: $acc; }
.~__input:valid ~ .~__badge { background: $acc; color: $onacc; }
.~__input:valid ~ .~__badge .~__cam { opacity: 0; scale: .3; }
.~__input:valid ~ .~__badge .~__tick { opacity: 1; scale: 1; }
.~__text { display: grid; gap: 2px; min-width: 0; }
.~__title { font-weight: 600; }
.~__hint { color: $muted; font-size: 13px; }
.~__hint--ready, .~:has(.~__input:valid) .~__hint { display: none; }
.~:has(.~__input:valid) .~__hint--ready { display: block; color: $fg; }
.~:has(.~__input:disabled) { opacity: .55; cursor: not-allowed; }
.~__input:disabled { cursor: not-allowed; }
@media (prefers-reduced-motion: reduce) { .~__face, .~__badge, .~__cam, .~__tick { transition: none; } .~:hover .~__badge { translate: none; } }''', b)
    return _style("avatar", "Profile photo", ["avatar", "image", "single", "profile"], html, css,
                  "The circle is the drop target: a native file input sits over the initials, so a click, a drop and the keyboard all work without script. Choosing a file turns the camera into a tick and the hint says what happens next. Showing the picture itself needs one line of script (URL.createObjectURL).")


def _upload_slots():
    b = "upload-photo-slots"

    def slot(name, cover=False):
        mod = f" {b}__slot--cover" if cover else ""
        cap = f'<span class="{b}__cap" aria-hidden="true">Cover</span>' if cover else ""
        return (f'<label class="{b}__slot{mod}"><input class="{b}__input" type="file" accept="image/*" aria-label="{name}" required>'
                f'{_svg(f"{b}__plus", PLUS, 20)}{_svg(f"{b}__tick", CHECK, 20)}{cap}</label>')

    html = (f'<fieldset class="{b}" aria-describedby="{b}-hint">\n  <legend class="{b}__legend">Listing photos</legend>\n  <div class="{b}__grid">\n    {slot("Cover photo", True)}\n    '
            + "\n    ".join(slot(f"Photo {i}") for i in range(2, 6)) + f'\n  </div>\n  <p class="{b}__hint" id="{b}-hint">Up to five photos. The cover shows in search results.</p>\n</fieldset>')
    on = "~__slot:has(.~__input:valid)"
    css = _t(f'''
.~ {{ box-sizing: border-box; width: min(100%, 300px); min-width: 0; margin: 0; padding: 0; border: 0; color: $fg; font-size: 14px; line-height: 1.4; }}
.~__legend {{ margin-bottom: 8px; padding: 0; font-weight: 600; }}
.~__grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
.~__slot {{ position: relative; display: grid; place-items: center; aspect-ratio: 1; box-sizing: border-box; border: 1.5px dashed $muted; border-radius: 12px; color: $muted; cursor: pointer; transition: border-color .15s, background-color .15s, color .15s; }}
.~__slot--cover {{ grid-column: span 2; grid-row: span 2; border-radius: 16px; }}
.~__input {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}
.~__input::file-selector-button {{ cursor: pointer; }}
.~__plus, .~__tick {{ grid-area: 1 / 1; pointer-events: none; transition: opacity .15s, scale .3s $spring, rotate .25s $ease; }}
.~__tick {{ opacity: 0; scale: .3; }}
.~__slot:hover {{ border-color: $acc; color: $acc; }}
.~__slot:hover .~__plus {{ rotate: 90deg; }}
.~__slot:has(.~__input:focus-visible) {{ $ring }}
.{on} {{ border-style: solid; border-color: $acc; background: color-mix(in srgb, $acc 10%, $bg); color: $acc; }}
.{on} .~__plus {{ opacity: 0; scale: .3; }}
.{on} .~__tick {{ opacity: 1; scale: 1; }}
.~__cap {{ position: absolute; inset-inline-start: 10px; bottom: 8px; font-size: 12px; font-weight: 600; pointer-events: none; }}
.~__slot:has(.~__input:disabled) {{ opacity: .5; cursor: not-allowed; }}
.~__input:disabled {{ cursor: not-allowed; }}
.~__hint {{ margin: 8px 0 0; color: $muted; font-size: 13px; }}
@media (prefers-reduced-motion: reduce) {{ .~__slot, .~__plus, .~__tick {{ transition: none; }} .~__slot:hover .~__plus {{ rotate: none; }} }}''', b)
    return _style("photo-slots", "Photo slots", ["gallery", "images", "grid", "listing"], html, css,
                  "A cover and four smaller slots, each its own native file input, so people see how many photos are wanted and which one leads. A filled slot turns solid with a tick. The filled look reads :valid, which needs required: for optional slots, set the state in script, where you also draw the thumbnail.")


def _upload_csv():
    b = "upload-csv-import"
    cols = "".join(f'<li class="{b}__col">{c}</li>' for c in ("name", "email", "country"))
    html = (f'<div class="{b}">\n  <div class="{b}__head"><span class="{b}__ico" aria-hidden="true">{_svg(f"{b}__glyph", TABLE, 20)}</span>'
            f'<div class="{b}__titles"><p class="{b}__title" id="{b}-label">Import customers</p>'
            f'<p class="{b}__sub" id="{b}-hint">A CSV with one row per customer, up to 5,000 rows.</p></div></div>\n'
            f'  <input class="{b}__input" type="file" accept=".csv,text/csv" required aria-labelledby="{b}-label" aria-describedby="{b}-hint">\n'
            f'  <p class="{b}__ready">Ready. Next you match its columns to ours.</p>\n'
            f'  <div class="{b}__foot"><ul class="{b}__cols" aria-label="Columns the file needs">{cols}</ul>'
            f'<button class="{b}__link" type="button">Get the template</button></div>\n</div>')
    css = _t('''
.~ { display: grid; gap: 12px; box-sizing: border-box; width: min(100%, 340px); padding: 14px; border: 1px solid $line; border-radius: 16px; background: $bg; color: $fg; font-size: 14px; line-height: 1.4; }
.~__head { display: flex; align-items: center; gap: 12px; }
.~__ico { display: grid; place-items: center; flex: none; width: 40px; height: 40px; border-radius: 10px; background: color-mix(in srgb, $success 12%, $bg); color: $success; }
.~__titles { min-width: 0; }
.~__title { margin: 0; font-weight: 600; }
.~__sub { margin: 0; color: $muted; font-size: 13px; }
.~__input { box-sizing: border-box; width: 100%; padding: 18px 14px; border: 1.5px dashed $muted; border-radius: 12px; background: $bg2; color: $muted; font: inherit; font-size: 13px; cursor: pointer; transition: border-color .15s, background-color .15s; }
.~__input::file-selector-button { margin-inline-end: 10px; padding: 7px 14px; border: 0; border-radius: 8px; background: $fg; color: $bg; font: inherit; font-weight: 600; cursor: pointer; }
.~__input:hover { border-color: $fg; }
.~__input:focus-visible { $ring }
.~__input:valid { border-style: solid; border-color: $success; background: color-mix(in srgb, $success 8%, $bg); color: $fg; }
.~__input:disabled { opacity: .55; cursor: not-allowed; }
.~__ready { display: none; margin: -4px 0 0; color: $success; font-size: 13px; font-weight: 600; }
.~:has(.~__input:valid) .~__ready { display: block; animation: ~-in .3s $ease; }
.~__foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 10px; }
.~__cols { display: flex; gap: 6px; margin: 0; padding: 0; list-style: none; }
.~__col { padding: 2px 8px; border-radius: 6px; background: $bg2; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
.~__link { min-height: 36px; padding: 0; border: 0; border-radius: 4px; background: none; color: $acc; font: inherit; font-size: 13px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.~__link:hover { text-decoration-thickness: 2px; }
.~__link:focus-visible { $ring }
@keyframes ~-in { from { opacity: 0; translate: 0 4px; } }
@media (prefers-reduced-motion: reduce) { .~__input { transition: none; } .~:has(.~__input:valid) .~__ready { animation: none; } }''', b)
    return _style("csv-import", "CSV import", ["import", "data", "template", "card"], html, css,
                  "An import step in one card: what the file is, the drop zone, the columns it must have and a template to start from. The native input is the drop zone and shows the file name itself; once a file is in, the card says what comes next instead of claiming the import is done.")


CREATIVE = {
    "datepicker": [_date_split(), _date_stay(), _date_months()],
    "time": [_time_digital(), _time_parts(), _time_hours()],
    "select": [_select_inline(), _select_rich(), _select_pair()],
    "slider": [_slider_hist(), _slider_level(), _slider_stepped()],
    "upload": [_upload_avatar(), _upload_slots(), _upload_csv()],
}
