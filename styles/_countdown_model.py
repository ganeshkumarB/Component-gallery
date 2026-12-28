"""Countdown timers, covered end to end: one anatomy (a label, the time left as labelled units, the absolute date in
a <time> element, a Pause button and a status line that speaks only at milestones), six looks, every state and the
edge cases of counting down to a real moment. Rendered by render() here and, in the browser, by
src/assets/js/render-countdown.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="cd-{look}[ --short]" [dir] [lang] data-ug="countdown" [data-cd-demo] [data-ending] [data-state]>
            [<p __label>Spring sale</p>]
            <div __timer role="timer" aria-live="off" aria-label="Time left in the spring sale" hidden>
              <span __unit data-unit="d"> <span __num>00</span> [<span __abbr aria-hidden>d</span>]
                <span __name data-one="day">days</span> </span>  × d, h, m[, s]
            </div>
            <div __meta>
              <p __when> <span __flag data-ending data-paused hidden> <svg> <span __flag-label> </span>
                <span __ends> <span __verb data-ended="Ended">Ends</span> <time __date datetime>30 June at 17:00 UTC</time> </span> </p>
              [<button __pause type="button" data-pause data-resume hidden> <svg __bars> <svg __play> <span __pause-label>Pause</span> </button>]
            </div>
            <p __live role="status" data-at-3600 data-at-600 data-at-60 data-ended>   countdown.js speaks here, at milestones only
          </div>
The markup is complete without the script: the label and "Ends 30 June at 17:00 UTC". The timer and the Pause button
ship with hidden, so no zeros flash before the first tick; countdown.js fills the units and shows them. The deadline
is the datetime of the <time> element, with its UTC offset: one moment for every visitor. data-cd-demo ("2d 14h") is
a relative deadline for this gallery's demos only; countdown.js ignores it on any other site.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
         "bars": '<path d="M9 5v14M15 5v14"/>',
         "play": '<path d="m8 5 11 7-11 7z"/>'}


def icon(name, size=14, cls=""):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes (numeral size, gap between units). rules: its own CSS, {c} = the look.
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
SEP = ('.{c}__unit:not([hidden]) ~ .{c}__unit::before { content: ":"; content: ":" / ""; position: absolute; inset-block-start: 0; '
       "inset-inline-start: calc(var(--_gap) * var(--_k) / -2 - .3em); width: .6em; color: var(--_sep); font-size: var(--_num); font-weight: 600; line-height: var(--_lh); text-align: center; }")
# a unit that wraps to a new row would start with a colon: the colon sits in the gap, outside the timer's edge, and is clipped
SEP_CLIP = ".{c}__timer { overflow-x: clip; }"
LOOKS = [
    dict(id="plain", name="Plain", family="Minimal", vars="--_gap: 22px;", rules=[SEP, SEP_CLIP],
         note="The reference countdown: large tabular numerals with the unit named under each and a quiet colon between, the date beside it. For checkout pages, event pages and anywhere the surface is already busy."),
    dict(id="tiles", name="Tiles", family="Boxed", vars="--_num: 26px; --_gap: 8px;", rules=[
        ".{c}__unit { min-width: 58px; padding: calc(12px * var(--_k)) 8px calc(10px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); }",
        ".{c}--short .{c}__unit { min-width: 0; padding-inline: 10px; }"],
     note="Each unit in its own tile, so the four numbers read as one object from across a page. For event and launch pages; the tiles wrap two by two in a narrow column."),
    dict(id="strip", name="Strip", family="Dense", vars="--_num: 18px; --_gap: 1px;", rules=[
        ".{c}__timer { gap: 1px; width: fit-content; max-width: 100%; overflow: hidden; border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--line, #e5e7eb); }",
        ".{c}__unit { flex: 1 0 auto; padding: calc(8px * var(--_k)) 12px; background: var(--bg, #fff); }",
        ".{c}__name { font-size: 11px; line-height: 14px; letter-spacing: .03em; text-transform: uppercase; }",
        ".{c}--short .{c}__unit { padding-inline: 10px; }",
        "@media (forced-colors: active) { .{c}__unit { outline: 1px solid CanvasText; } }"],
     note="One outlined strip split into cells by hairlines, with small numerals and capital unit names: a compact countdown for dashboards, tables of auctions and admin screens. Cells that wrap keep their lines."),
    dict(id="sentence", name="Sentence", family="Inline", vars="--_num: 15px; --_gap: 6px; --_lh: 22px;", rules=[
        ".{c}__timer { gap: 0 calc(var(--_gap) * var(--_k)); font-size: 15px; line-height: 22px; }",
        ".{c}__unit { display: inline-flex; align-items: baseline; gap: .3em; }",
        ".{c}__num { min-width: 0; font-weight: 700; }",
        ".{c}__name { color: inherit; font-size: inherit; line-height: inherit; }"],
     note="The time left as a line of text, the numbers in bold: it sits inside a banner, a toast or a paragraph and wraps between units like any sentence."),
    dict(id="flap", name="Split flap", family="Dark", vars="--_num: 28px; --_gap: 20px; --_lh: 44px; --_dim: #b4bac4;", rules=[
        ".{c}__num { box-sizing: border-box; min-width: calc(2ch + 16px); padding-inline: 8px; border-radius: 6px; background: #1c1e23 linear-gradient(#0000 calc(50% - 1px), #000 0, #000 50%, #0000 0); color: #f3f4f6; box-shadow: inset 0 0 0 1px #4a505a; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
        '.{c}__num[data-tick="0"] { animation: {c}-a .18s ease-out; } .{c}__num[data-tick="1"] { animation: {c}-b .18s ease-out; }',
        "@keyframes {c}-a { from { opacity: .55; translate: 0 -3px; } } @keyframes {c}-b { from { opacity: .55; translate: 0 -3px; } }",
        ".{c}--short .{c}__num { min-width: calc(2ch + 12px); padding-inline: 6px; }",
        SEP, SEP_CLIP],
     note="Dark cards with a hinge line, like a departure board, the same on a light or a dark page. A number that changes drops in over 180ms; reduced motion and Pause both stop it."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_num: 24px; --_gap: 10px;", rules=[
        ".{c}__unit { min-width: 50px; padding: calc(8px * var(--_k)) 4px calc(6px * var(--_k)); border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); box-shadow: 3px 3px 0 var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
        ".{c}__name { color: var(--fg, #111318); font-size: 11px; font-weight: 600; text-transform: uppercase; }",
        ".{c}--short .{c}__unit { min-width: 0; padding-inline: 8px; }",
        ".{c}__pause { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 2px 2px 0 var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
        ".{c}__flag { border: 2px solid var(--fg, #111318); border-radius: 0; }"],
     note="Hard frames and a hard shadow on a warm fill that follows the page's theme, in monospace. For internal tools and campaign pages with a personality."),
]
FAMILIES = ["Minimal", "Boxed", "Dense", "Inline", "Dark", "Playful"]


def look_css(L):
    c = f"cd-{L['id']}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_num: 32px; --_gap: 14px; --_lh: 1.15; --_dim: var(--muted, #666e7b); --_sep: var(--muted, #666e7b); {L['vars']} "
        f"position: relative; box-sizing: border-box; display: grid; gap: calc(8px * var(--_k)); width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__label {{ margin: 0; font-size: 14px; font-weight: 650; line-height: 20px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        # the units: tabular numerals in cells at least two digits wide, so nothing shifts as the numbers change
        f".{c}__timer {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(8px * var(--_k)) calc(var(--_gap) * var(--_k)); font-variant-numeric: tabular-nums; }}",
        f".{c}__timer[hidden], .{c}__unit[hidden], .{c}__flag[hidden], .{c}__pause[hidden] {{ display: none; }}",
        f".{c}__unit {{ position: relative; box-sizing: border-box; display: grid; justify-items: center; gap: 2px; }}",
        f".{c}__num {{ min-width: 2ch; font-size: var(--_num); font-weight: 650; line-height: var(--_lh); letter-spacing: -.03em; text-align: center; font-variant-numeric: tabular-nums; }}",
        f".{c}__name, .{c}__abbr {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        # short unit names: d h m s on screen, the words kept for screen readers
        f".{c}--short .{c}__unit {{ display: inline-flex; align-items: baseline; gap: 3px; }}",
        f".{c}--short .{c}__name, .{c}__live {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # the date in words (complete without the script), a flag in words for the last stretch, and Pause
        f".{c}__meta {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; }}",
        f".{c}__when {{ flex: 1 1 10em; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-width: 0; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__ends {{ min-width: 0; }}",
        f".{c}__flag {{ display: inline-flex; align-items: center; gap: 4px; min-height: 22px; padding: 0 10px 0 8px; border: 1px solid transparent; border-radius: 999px; background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #ffffff)); color: var(--fg, #111318); font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }}",
        f".{c}__pause {{ flex: none; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(32px * var(--_k)); margin: 0; padding: 0 10px 0 8px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__pause:hover {{ border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}",
        f".{c}__pause:active {{ background: var(--line, #e5e7eb); translate: 0 1px; }}",
        f".{c}__pause:focus-visible {{ {FOCUS} }}",
        f".{c}__pause:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__play {{ display: none; }}",
        # paused: the digits hold still and dim, the flag says Paused, the button offers Resume
        f'.{c}[data-state="paused"] .{c}__num {{ color: var(--_dim); }}',
        f'.{c}[data-state="paused"] .{c}__play {{ display: block; }} .{c}[data-state="paused"] .{c}__bars {{ display: none; }}',
        # ended: no units, no button; the date line says so in the main ink
        f'.{c}[data-state="ended"] .{c}__when {{ color: var(--fg, #111318); font-weight: 600; }}',
        f"@media (pointer: coarse) {{ .{c}__pause {{ min-height: 44px; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__pause {{ transition: none; }} .{c}__pause:active {{ translate: none; }} .{c}__num {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__timer, .{c}__unit, .{c}__num, .{c}__flag {{ border-color: CanvasText; }} .{c}__num {{ background: Canvas; color: CanvasText; box-shadow: none; }} "
        f'.{c}__pause {{ border-color: ButtonText; }} .{c}__pause:focus-visible {{ outline-color: Highlight; }} .{c}[data-state="paused"] .{c}__num {{ color: GrayText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# a unit: its key, its name (the plural that Intl.PluralRules calls "other"), the other plural forms, its short form
UNITS = [["d", "days", [["one", "day"]], "d"], ["h", "hours", [["one", "hour"]], "h"],
         ["m", "minutes", [["one", "minute"]], "m"], ["s", "seconds", [["one", "second"]], "s"]]
DEMO = "2d 14h 6m 40s"
BASE = dict(
    label="Spring sale", name="Time left in the spring sale", verb="Ends", verb_ended="Ended",
    datetime="2027-06-30T17:00:00+00:00", date="30 June at 17:00 UTC",
    units=UNITS, pause="Pause", resume="Resume", flag_ending="Ending soon", flag_paused="Paused",
    milestones=[[3600, "1 hour left in the spring sale"], [600, "10 minutes left in the spring sale"], [60, "1 minute left in the spring sale"]],
    ended_text="The spring sale has ended",
    demo="", ending="", state="", short=False, show_label=True, show_seconds=True, show_pause=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="sale"):
    """HTML for one look in one state. m is BASE updated with the content, the unit names control, the state and the
    parts. uid is unused (the markup needs no ids) and kept for the page's calling convention."""
    m = {**BASE, **m}
    c = f"cd-{look['id']}"
    state = m.get("state") or ""
    ended, paused = state == "ended", state == "paused"
    attrs = [f'class="{c}{" " + c + "--short" if m.get("short") else ""}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="countdown"')
    if m.get("demo"):
        attrs.append(f'data-cd-demo="{esc(m["demo"])}"')
    if m.get("ending"):
        attrs.append(f'data-ending="{esc(m["ending"])}"')
    if state:
        attrs.append(f'data-state="{state}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("show_label"):
        out.append(f'  <p class="{c}__label">{esc(m["label"])}</p>')
    out.append(f'  <div class="{c}__timer" role="timer" aria-live="off" aria-label="{esc(m["name"])}" hidden>')
    for key, other, forms, short in m["units"]:
        if key == "s" and not m.get("show_seconds"):
            continue
        f = "".join(f' data-{k}="{esc(v)}"' for k, v in forms)
        ab = f'<span class="{c}__abbr" aria-hidden="true">{esc(short)}</span> ' if m.get("short") else ""
        out.append(f'    <span class="{c}__unit" data-unit="{key}"><span class="{c}__num">00</span> {ab}<span class="{c}__name"{f}>{esc(other)}</span></span>')
    out.append("  </div>")
    out.append(f'  <div class="{c}__meta">')
    flag = (f'<span class="{c}__flag" data-ending="{esc(m["flag_ending"])}" data-paused="{esc(m["flag_paused"])}" hidden>'
            f'{icon("clock", 12)}<span class="{c}__flag-label"></span></span>')
    out.append(f'    <p class="{c}__when">{flag}<span class="{c}__ends"><span class="{c}__verb" data-ended="{esc(m["verb_ended"])}">'
               f'{esc(m["verb_ended"] if ended else m["verb"])}</span> <time class="{c}__date" datetime="{esc(m["datetime"])}">{esc(m["date"])}</time></span></p>')
    if m.get("show_pause") and not ended:
        out.append(f'    <button class="{c}__pause" type="button" data-pause="{esc(m["pause"])}" data-resume="{esc(m["resume"])}" hidden>'
                   f'{icon("bars", 14, c + "__bars")}{icon("play", 14, c + "__play")}<span class="{c}__pause-label">{esc(m["resume"] if paused else m["pause"])}</span></button>')
    out.append("  </div>")
    at = "".join(f' data-at-{n}="{esc(t)}"' for n, t in m["milestones"])
    out.append(f'  <p class="{c}__live" role="status"{at} data-ended="{esc(m["ended_text"])}"></p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The timer has a name, the deadline is a <time> element with a datetime and words, every unit is named in
    words and every button has text."""
    if not _re.search(r'role="timer" aria-live="off" aria-label="[^"]+"', html):
        return False
    if not _re.search(r'<time [^>]*datetime="[^"]+"[^>]*>[^<]+</time>', html):
        return False
    if html.count('__unit"') != len(_re.findall(r'__name"[^>]*>[^<]+</span>', html)):
        return False
    return all(_re.search(r"__pause-label\">[^<\s]", b) for b in _re.findall(r"<button .*?</button>", html, flags=_re.S))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", '[data-state="paused"]', '[data-state="ended"]', "--short", "__flag", "tabular-nums", "min-width: 2ch",
                ":hover", ":active", "focus-visible", ":disabled", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
_D = dict(demo=DEMO)
ENDED = dict(datetime="2026-03-04T18:00:00+00:00", date="4 March 2026", state="ended")
BAD = dict(datetime="30 June, 5pm")   # not a date a machine can read: the words stay, nothing counts
STATES = [
    dict(id="default", name="Default", m=_D),
    dict(id="hover", name="Hover", m=_D, force="hover"),
    dict(id="focus", name="Focus", m=_D, force="focus"),
    dict(id="pressed", name="Pressed", m=_D, force="active"),
    dict(id="paused", name="Paused", m=dict(demo=DEMO, state="paused")),
    dict(id="ending", name="Ending", m=dict(demo="42m 10s")),
    dict(id="ended", name="Ended", m=ENDED),
    dict(id="loading", name="Loading", m=dict(demo="hold")),
    dict(id="error", name="Error", m=BAD),
]
PARITY_STATES = ("default", "paused", "ended")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        label="Early-bird pricing for the annual customer conference in Lisbon",
        name="Time left for early-bird pricing for the annual customer conference in Lisbon",
        date="30 June at 18:00 Western European Summer Time",
        milestones=[[3600, "1 hour left for early-bird pricing"], [600, "10 minutes left for early-bird pricing"], [60, "1 minute left for early-bird pricing"]],
        ended_text="Early-bird pricing has ended")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", label="Frühjahrsaktion", name="Verbleibende Zeit der Frühjahrsaktion", verb="Endet am", verb_ended="Beendet am",
        date="30. Juni um 19:00 Uhr MESZ", pause="Anhalten", resume="Fortsetzen", flag_ending="Endet bald", flag_paused="Angehalten",
        units=[["d", "Tage", [["one", "Tag"]], "T"], ["h", "Stunden", [["one", "Stunde"]], "Std"],
               ["m", "Minuten", [["one", "Minute"]], "Min"], ["s", "Sekunden", [["one", "Sekunde"]], "Sek"]],
        milestones=[[3600, "Noch 1 Stunde bis zum Ende der Frühjahrsaktion"], [600, "Noch 10 Minuten bis zum Ende der Frühjahrsaktion"],
                    [60, "Noch 1 Minute bis zum Ende der Frühjahrsaktion"]],
        ended_text="Die Frühjahrsaktion ist beendet")),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", label="تخفيضات الربيع", name="الوقت المتبقي في تخفيضات الربيع", verb="تنتهي في", verb_ended="انتهت في",
        date="30 يونيو، 17:00 بالتوقيت العالمي", pause="إيقاف مؤقت", resume="متابعة", flag_ending="تنتهي قريبًا", flag_paused="متوقف مؤقتًا",
        units=[["d", "يوم", [["one", "يوم"], ["two", "يومان"], ["few", "أيام"], ["many", "يومًا"]], "ي"],
               ["h", "ساعة", [["one", "ساعة"], ["two", "ساعتان"], ["few", "ساعات"], ["many", "ساعة"]], "س"],
               ["m", "دقيقة", [["one", "دقيقة"], ["two", "دقيقتان"], ["few", "دقائق"], ["many", "دقيقة"]], "د"],
               ["s", "ثانية", [["one", "ثانية"], ["two", "ثانيتان"], ["few", "ثوانٍ"], ["many", "ثانية"]], "ث"]],
        milestones=[[3600, "بقيت ساعة واحدة على نهاية تخفيضات الربيع"], [600, "بقيت 10 دقائق على نهاية تخفيضات الربيع"],
                    [60, "بقيت دقيقة واحدة على نهاية تخفيضات الربيع"]],
        ended_text="انتهت تخفيضات الربيع")),
]

CONTROLS = [
    dict(id="names", name="Unit names", default="words", options=[
        dict(id="words", name="Words", m={}),
        dict(id="short", name="Short (d h m s)", m=dict(short=True))]),
]

PARTS = [
    dict(id="label", name="Label", on=True, m=dict(show_label=True), off=dict(show_label=False)),
    dict(id="seconds", name="Seconds", on=True, m=dict(show_seconds=True), off=dict(show_seconds=False)),
    dict(id="pause", name="Pause button", on=True, js=True, m=dict(show_pause=True), off=dict(show_pause=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Units and the date", "the time left and the moment it ends")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(demo=DEMO, state="paused")   # paused, so the flag is on screen with every other part
ANATOMY_BOX = "__timer"
ANATOMY_SIDES = {"__label": "left", "__timer": "right", "__num": "left", "__name": "right", "__flag": "left", "__ends": "left", "__pause": "right"}
ANATOMY_PICK = {"__num": 0, "__name": 3}   # one number and one unit name, not all four
INLINE = True  # the countdown sizes to its content: centre it on the canvas
JS = dict(file="countdown.js", parts=["*"], required=True,
          note="data-cd-demo keeps this demo's deadline ahead of you and works on this gallery only: delete it and put your real deadline in datetime. The units, Pause and the announcements need",
          facts="fills the units from the <time> element's datetime, ticks once a second, pauses and resumes, says the milestones and switches to Ended when the moment passes")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the unit names control, then state, then the parts switched on.
    The page's render-countdown.js composes the same way; tools/check.py compares the two."""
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
    """What render-countdown.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=dict(clock=icon("clock", 12), bars=ICONS["bars"], play=ICONS["play"], svg=SVG.replace("{s}", "14")),
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
EDGES = [
    dict(id="no-per-second-announce", title="Silent while it ticks", why="A live region that changes every second makes a screen reader read numbers without end, over everything else on the page.",
         rule="The units sit in role=\"timer\" with aria-live=\"off\": they change on screen and say nothing. Anyone can still move to the timer and read it (“Time left in the spring sale: 02 days, 14 hours…”).",
         ms=[_D]),
    dict(id="announce", title="Spoken at milestones", why="People who can't see the digits still need to know when time is nearly up, without being interrupted all the way there.",
         rule="A separate role=\"status\" line speaks only when a milestone is crossed while the page is open: 1 hour, 10 minutes, 1 minute, and once when it ends. The sentences are in the markup (data-at-3600, data-at-600, data-at-60, data-ended), so you choose the moments and the language.",
         ms=[dict(demo="1h 0m 20s")]),
    dict(id="pause", title="Pause and Resume", why="Digits that change for more than five seconds distract people with attention or reading difficulties, and WCAG 2.2.2 asks for a way to stop them.",
         rule="Pause holds the digits still and dims them, a Paused flag says so, and the button turns into Resume. The deadline doesn't move: Resume shows the real time left now, so the numbers jump ahead by however long they were held. If the moment passes while paused, it still switches to Ended.",
         ms=[dict(demo=DEMO, state="paused")]),
    dict(id="honest-deadline", title="One real deadline", why="A timer that restarts for each visitor or on every reload is fake urgency: people notice, and it is a dark pattern.",
         rule="The deadline is one fixed moment in the markup, datetime=\"2027-06-30T17:00:00+00:00\", with its UTC offset so it is the same instant for everyone. countdown.js only reads it: nothing is kept per visitor and a reload shows the same moment. data-cd-demo, which this gallery uses to keep its demos ahead of you, is ignored on any other site.",
         ms=[_D]),
    dict(id="absolute-date", title="The date, always beside it", why="“2 days 14 hours” can't be planned around, copied into a calendar or checked later; a countdown alone also hides whether the deadline is real.",
         rule="The date and time are written in words next to the units, with the time zone named (“Ends 30 June at 17:00 UTC”). When the moment passes the line reads “Ended 4 March 2026” and stays that way; the units and Pause go.",
         ms=[_D, ENDED]),
    dict(id="time-element", title="A machine-readable moment", why="A date written only in words can't be read by the script, a search engine or a calendar tool, and one without an offset means a different moment in each time zone.",
         rule="The date is a <time> element whose datetime is a full ISO 8601 moment with an offset or Z. If it is missing, has no offset or can't be read, countdown.js counts nothing: the words stay, no NaN or zeros show, and the root gets data-state=\"error\" for you to log.",
         ms=[BAD]),
    dict(id="days-overflow", title="100 days and more, and none", why="A days cell built for two digits breaks at 128, and “00 days 00 hours 12 minutes” makes people read past zeros to find the number.",
         rule="Cells are at least two digits wide and grow with a third. Leading units that are zero are dropped: under a day it starts at hours, under an hour at minutes. The largest unit you include carries everything above it.",
         ms=[dict(demo="128d 4h 9m 30s"), dict(demo="5h 12m 30s"), dict(demo="12m 30s")]),
    dict(id="tabular-nums", title="Numbers that don't shift", why="In most fonts a 1 is narrower than an 8, so the whole row twitches sideways every second.",
         rule="Every number uses font-variant-numeric: tabular-nums in a cell with min-width: 2ch, and is padded to two digits. The row keeps its width from 59 to 00.",
         ms=[_D]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a row of zeros or empty boxes tells people nothing, or the wrong thing.",
         rule="The timer and the Pause button ship with the hidden attribute. What is left is the label and “Ends 30 June at 17:00 UTC”, which is complete by itself. countdown.js shows the units once it has worked them out, so zeros never flash.",
         ms=[dict(nojs=True)]),
    dict(id="long-label", title="Long labels and dates", why="Real names are long (“Early-bird pricing for the annual customer conference”), and a spelled-out time zone doubles the date line.",
         rule="The label and the date wrap onto more lines; the units keep their size and the Pause button keeps its place at the end of the row, or moves under the date when there is no room.",
         ms=[dict(CONTENT[0]["m"], demo=DEMO)]),
    dict(id="translation", title="30% longer when translated", why="German unit names run longer, plural rules differ by language, and a script that writes English into the page breaks the translation.",
         rule="Every word the script writes comes from the markup: data-one (and data-two, data-few, data-many where a language needs them) on each unit name, data-pause and data-resume, the flags and the spoken sentences. Plurals follow Intl.PluralRules for the element's lang; digits follow its number system.",
         ms=[dict(_DE, demo=DEMO)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the row starts at the right; separators and the Pause button placed with left and right end up on the wrong side.",
         rule="Days sit at the start (the right) and seconds at the end, the separators and cell borders use logical positions, and the Pause button moves to the other end. Arabic gets its own plural forms from the markup.",
         ms=[dict(_AR, demo=DEMO)]),
    dict(id="narrow", title="Narrow columns", why="Four units, their names and a button don't fit across a 240px sidebar or a phone in a large text size.",
         rule="The units wrap as whole cells (never a number away from its name), the date wraps under them and the button drops below it. Nothing is cut off or scrolls sideways. On touch screens the Pause button is 44px tall.",
         ms=[dict(demo=DEMO, width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so tiles lose their edges and a flag marked only by a tint disappears.",
         rule="Cells and the flag get CanvasText borders, the dark cards turn to Canvas with CanvasText numbers, the button uses ButtonText and its focus ring Highlight. The last stretch is always marked in words (“Ending soon”) with an icon, never by colour.",
         ms=[dict(demo="42m 10s")]),
    dict(id="reduced-motion", title="Reduced motion", why="A number that drops or flips every second is constant motion at the edge of someone's vision.",
         rule="Nothing flashes or pulses in any look. Under prefers-reduced-motion the Split flap look's 180ms drop is off and the numbers simply change; the button doesn't move when pressed.",
         ms=[_D]),
]

SPEC = dict(
    use=["Time left until one real, fixed moment that is the same for everyone: a sale closing, a webinar starting, a launch.",
         "A limit on the person's own session or hold (a reserved seat, a sign-in about to expire), with a way to extend it where the limit allows."],
    avoid=[("Making people hurry with a deadline that isn't real, or one that restarts for each visitor", "no timer at all: say the offer and its real end date in plain text"),
           ("Progress through a task or an upload", "a progress bar or a loader"),
           ("A date far away, where the seconds mean nothing", "the date in words, or days left as a stat"),
           ("Choosing a time", "a time picker")],
    anatomy=[("Label", "__label", "Optional", "What the time is for. When it is off, the timer keeps its name in aria-label."),
             ("Timer", "__timer", "Required", "role=\"timer\" with aria-live=\"off\": the units change without being announced."),
             ("Number", "__num", "Required", "Tabular, two digits wide or more, written by countdown.js."),
             ("Unit name", "__name", "Required", "Days, hours, minutes, seconds in words, with the other plural forms in data-one and friends."),
             ("Flag", "__flag", "Required", "“Ending soon” in the last stretch, “Paused” while held: words with an icon, hidden otherwise."),
             ("Date", "__ends", "Required", "“Ends” and a <time> element: the deadline as datetime with an offset, and in words. It reads “Ended” afterwards."),
             ("Pause", "__pause", "Optional", "Stops the digits changing and turns into Resume; the deadline stays where it is.")],
    keys=[("Tab", "Reaches the Pause button. The timer itself is text, not a stop."),
          ("Enter or Space", "On the button: pauses the digits, or resumes at the real time left.")],
    sr=[("Reading the timer", "“Time left in the spring sale, timer. 02 days, 14 hours, 06 minutes, 40 seconds.” It is silent while it ticks."),
        ("The date", "“Ends 30 June at 17:00 UTC.”"),
        ("Pause button", "“Pause, button.” After pressing: “Resume, button.”"),
        ("A milestone", "Politely, once: “10 minutes left in the spring sale.”"),
        ("When it ends", "Politely, once: “The spring sale has ended.” The line then reads “Ended 30 June at 17:00 UTC”.")],
    responsive=[("Width", "The root is 320px wide and never wider than its container; units wrap as whole cells."),
                ("Touch", "The Pause button is 32px tall, 44px where the pointer is coarse."),
                ("Zoom 200%", "Numbers, names and the date reflow; nothing is clipped."),
                ("Background tabs", "Browsers slow timers in hidden tabs. The time left is worked out from the clock on every tick and again when the tab is shown, so it never drifts."),
                ("High contrast", "Cell and flag borders use CanvasText; state is always in words.")],
    dos=[(dict(demo="3h 0m 0s", label="Offer ends soon. Hurry!", name="Time left in the offer"), "Don't invent a deadline, or restart the clock for each visitor, to rush people.",
          _D, "Do count down to one real moment and name what it is."),
         (dict(demo=DEMO, show_pause=False), "Don't leave digits changing every second with no way to stop them.",
          _D, "Do give a Pause button that leaves the deadline alone."),
         (dict(demo="128d 4h 9m 30s"), "Don't tick seconds for something months away.",
          dict(demo="128d 4h 9m 30s", show_seconds=False), "Do drop the seconds until they matter."),
         (dict(demo=DEMO, show_label=False, short=True), "Don't show bare numbers and letters with nothing to say what they count.",
          _D, "Do label the countdown and name each unit in words.")],
)
