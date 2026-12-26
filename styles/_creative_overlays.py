"""The Creative set, overlays group: date pickers, forms, filters, inline edit, command palettes, modals, drawers and
tooltips. Same three motifs as styles/_creative.py (Water drop, Jelly, Burst), plus a few that fit these components
better: a week strip whose selection glides, a desk calendar that flips its page, a field that shakes its head, a value
that rolls over when it is saved, a checklist that fills like liquid and keys that press themselves.
Plain HTML and CSS; the inline edit and unsaved-changes styles use the component's own script (inline.js, form.js).
Dialogs fade in and out through tools/motion.py already; the motion here plays on what happens inside them.
Every style keeps a :focus-visible ring, and prefers-reduced-motion keeps the end state with no movement.
Loaded by styles/_creative.py, which must not be imported from here (it loads this file)."""
from datetime import date as _date

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
SOFT = "cubic-bezier(.34, 1.4, .64, 1)"  # a gentler spring for longer travel
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def _hide(base, part="__input"):
    return f".{base}{part} {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


P = dict(
    check='<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    x='<path d="M18 6 6 18M6 6l12 12"/>',
    plus='<path d="M12 5v14M5 12h14"/>',
    pencil='<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    search='<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    star='<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/>',
    file='<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4"/>',
    user='<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    gear='<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
    pin='<path d="M12 17v5"/><path d="M9 3h6l-1 6 3 4H7l3-4z"/>',
    flag='<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
    chev='<path d="m6 9 6 6 6-6"/>',
    archive='<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v11h14V9M10 13h4"/>',
)


def _svg(name, s=16, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')


TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')

FALL = "0% {{ opacity: 0; translate: 0 -24px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }}"
JELLY = "0% {{ scale: 1; }} 22% {{ scale: 1.18 .84; }} 40% {{ scale: .9 1.1; }} 58% {{ scale: 1.06 .95; }} 76% {{ scale: .98 1.02; }} 100% {{ scale: 1; }}"


def _kf(name, frames):
    return f"@keyframes {name} {{ {frames.replace('{{', '{').replace('}}', '}')} }}"


def _drop_css(b, sel, color="var(--accent, #2f62e8)"):
    """The falling drop of the Water drop motif: a small teardrop centred on its box, hidden until it falls."""
    return (f".{b}{sel} {{ position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; margin: -4px 0 0 -4px; border-radius: 50% 0 50% 50%; "
            f"background: {color}; transform: rotate(-45deg); opacity: 0; pointer-events: none; }}")


def _btn(b, part="__btn"):
    """Secondary and primary buttons for footers: 36px, hairline, hover, pressed, focus ring, disabled."""
    s = f".{b}{part}"
    return f'''{s} {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s, color .15s; }}
{s}:hover {{ background: var(--bg-2, #f4f5f7); }}
{s}:active {{ background: var(--line, #e5e7eb); }}
{s}--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
{s}--primary:hover, {s}--primary:active {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, #000); }}
{s}:focus-visible {{ {RING} }}
{s}:disabled {{ opacity: .45; cursor: not-allowed; }}'''


def _split(sel):
    """Split a selector list on its top-level commas only."""
    out, depth, cur = [], 0, ""
    for ch in sel:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def _flat(css):
    """Write :is(:hover, :focus-within) out as two selectors, so every selector in the list starts with the scoped class."""
    import re

    def one(part):
        m = re.search(r":is\((:[\w-]+(?:, :[\w-]+)+)\)", part)
        if not m:
            return [part]
        return [x for alt in m.group(1).split(", ") for x in one(part[:m.start()] + alt + part[m.end():])]

    def rule(m):
        return m.group(1) + ", ".join(x for part in _split(m.group(2)) for x in one(part)) + " {"
    return re.sub(r"(\s*)([^{}@;\s][^{}@;]*?)\s*\{", rule, css)


# ------------------------------------------------------------------ date pickers

def _date_water():
    b = "date-water-drop"
    first = _date(2026, 4, 1)
    pads = "".join(f'<span class="{b}__pad" aria-hidden="true"></span>' for _ in range(first.weekday()))
    days = []
    for d in range(1, 31):
        day = _date(2026, 4, d)
        off = day.weekday() >= 5
        days.append(f'<label class="{b}__day"><input class="{b}__input" type="radio" name="{b}" aria-label="{day.strftime("%A")} {d} April 2026"'
                    f'{" checked" if d == 16 else ""}{" disabled" if off else ""}><span class="{b}__num"><span class="{b}__drop" aria-hidden="true"></span>{d}</span></label>')
    weeks = [pads + "".join(days[:5])] + ["".join(days[i:i + 7]) for i in range(5, 30, 7)]
    wd = "".join(f'<span class="{b}__wd" aria-hidden="true">{w}</span>' for w in ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"))
    html = (f'<div class="{b}" role="radiogroup" aria-label="Delivery date, April 2026">\n  <p class="{b}__month" aria-hidden="true">April 2026</p>\n'
            f'  <div class="{b}__grid">\n    {wd}\n    ' + "\n    ".join(weeks) + f'\n  </div>\n  <p class="{b}__hint">Deliveries run Monday to Friday.</p>\n</div>')
    css = f'''.{b} {{ display: inline-grid; gap: 8px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__month {{ margin: 0 0 2px 6px; font-size: 15px; font-weight: 600; }}
.{b}__grid {{ display: grid; grid-template-columns: repeat(7, 36px); gap: 2px; }}
.{b}__wd {{ display: grid; place-items: center; height: 28px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }}
.{b}__day {{ position: relative; display: grid; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__day:has(:disabled) {{ cursor: not-allowed; }}
{_hide(b)}
.{b}__num {{ position: relative; isolation: isolate; display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; font-variant-numeric: tabular-nums; transition: background-color .15s, color .15s; }}
.{b}__num::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .18s ease-in; }}
.{b}__num::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
{_drop_css(b, "__drop")}
.{b}__day:not(:has(:disabled)):hover .{b}__num {{ background: var(--bg-2, #f4f5f7); }}
.{b}__input:checked + .{b}__num {{ color: var(--on-accent, #fff); font-weight: 600; transition: color .2s .3s; }}
.{b}__input:checked + .{b}__num::before {{ clip-path: circle(72% at 50% 62%); transition: clip-path .34s .3s {EASE}; }}
.{b}__input:checked + .{b}__num::after {{ animation: {b}-ripple .5s .3s ease-out; }}
.{b}__input:checked + .{b}__num .{b}__drop {{ animation: {b}-fall .34s cubic-bezier(.5, 0, .9, .5); }}
.{b}__input:focus-visible + .{b}__num {{ {RING} }}
.{b}__input:disabled + .{b}__num {{ color: var(--muted, #666e7b); text-decoration: line-through; }}
.{b}__hint {{ margin: 0 0 0 6px; color: var(--muted, #666e7b); font-size: 12px; }}
{_kf(b + "-fall", FALL)}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.6; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__num, .{b}__num::before, .{b}__input:checked + .{b}__num, .{b}__input:checked + .{b}__num::before {{ transition: none; }} .{b}__input:checked + .{b}__num::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop day", family="Creative", tags=["motion", "playful", "calendar", "ripple"], html=html, css=css, js=False,
                note="An inline month where the chosen day catches a drop and fills from where it lands. Each day is a native radio named with its full date, so arrow keys step a day at a time; for week and month jumps use the calendar looks above.")


def _date_glide():
    b = "date-glide"
    days = [(_date(2026, 4, d)) for d in range(13, 20)]
    opts = "\n    ".join(
        f'<label class="{b}__day"><input class="{b}__input" type="radio" name="{b}" aria-label="{d.strftime("%A")} {d.day} April"'
        f'{" checked" if d.day == 15 else ""}{" disabled" if d.weekday() == 6 else ""}><span class="{b}__wd">{d.strftime("%a")}</span><span class="{b}__num">{d.day}</span></label>'
        for d in days)
    html = f'''<fieldset class="{b}">
  <legend class="{b}__legend">Pick-up day, week of 13 April</legend>
  <div class="{b}__strip">
    <span class="{b}__glide" aria-hidden="true"></span>
    {opts}
  </div>
</fieldset>'''
    idx = "\n".join(f".{b}:has(.{b}__day:nth-of-type({i + 1}) .{b}__input:checked) {{ --_i: {i}; }}" for i in range(1, 7))
    css = f'''.{b} {{ --_i: 0; --_d: 1; --_c: min(44px, calc((100vw - 64px) / 7 - 4px)); min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; }}
.{b}:dir(rtl) {{ --_d: -1; }}
.{b}__legend {{ margin-bottom: 8px; padding: 0; font-size: 13px; font-weight: 600; }}
.{b}__strip {{ position: relative; display: grid; grid-auto-flow: column; grid-auto-columns: var(--_c); gap: 4px; }}
.{b}__glide {{ position: absolute; top: 0; inset-inline-start: 0; width: var(--_c); height: 100%; border-radius: 12px; background: var(--accent, #2f62e8); translate: calc(var(--_i) * (var(--_c) + 4px) * var(--_d)) 0; transition: translate .5s {SOFT}; }}
{idx}
.{b}__day {{ position: relative; display: grid; justify-items: center; gap: 2px; padding: 8px 0; border-radius: 12px; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s; }}
.{b}__day:not(:has(:checked)):not(:has(:disabled)):hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__day:has(:focus-visible) {{ {RING} }}
.{b}__day:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
{_hide(b)}
.{b}__wd {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; transition: color .2s; }}
.{b}__num {{ font-size: 16px; font-weight: 600; font-variant-numeric: tabular-nums; transition: color .2s; }}
.{b}__input:disabled ~ .{b}__num {{ font-weight: 400; text-decoration: line-through; }}
.{b}__input:checked ~ .{b}__wd, .{b}__input:checked ~ .{b}__num {{ color: var(--on-accent, #fff); }}
.{b}__input:checked ~ .{b}__num {{ animation: {b}-jelly .55s .12s; }}
{_kf(b + "-jelly", JELLY)}
@media (prefers-reduced-motion: reduce) {{ .{b}__glide, .{b}__wd, .{b}__num {{ transition: none; }} .{b}__input:checked ~ .{b}__num {{ animation: none; }} }}'''
    return dict(id="glide", name="Jelly glide", family="Creative", tags=["motion", "playful", "week", "spring"], html=html, css=css, js=False,
                note="A week strip where the selection glides to the new day with a soft spring and the number wobbles as it lands, so the eye follows the change. Native radios: arrow keys move the choice; closed days are disabled.")


def _date_flip():
    b = "date-flip"
    picks = [("Today", _date(2026, 4, 14)), ("Tomorrow", _date(2026, 4, 15)), ("Next Monday", _date(2026, 4, 20)), ("End of month", _date(2026, 4, 30))]
    pages = "".join(f'<span class="{b}__page"><span class="{b}__mon">Apr</span><span class="{b}__d">{d.day}</span><span class="{b}__wday">{d.strftime("%A")}</span></span>' for _, d in picks)
    opts = "\n    ".join(
        f'<label class="{b}__opt"><input class="{b}__input" type="radio" name="{b}"{" checked" if i == 0 else ""}><span class="{b}__name">{n}</span>'
        f'<span class="{b}__date">{d.strftime("%a")} {d.day} Apr</span></label>' for i, (n, d) in enumerate(picks))
    html = f'''<fieldset class="{b}">
  <legend class="{b}__legend">Due date</legend>
  <div class="{b}__row">
    <div class="{b}__pad" aria-hidden="true">{pages}</div>
    <div class="{b}__opts">
    {opts}
    </div>
  </div>
</fieldset>'''
    show = "\n".join(f".{b}:has(.{b}__opt:nth-of-type({i}) .{b}__input:checked) .{b}__page:nth-of-type({i}) {{ visibility: visible; animation: var(--_turn) .45s {EASE} both; }}" for i in range(1, 5))
    css = f'''.{b} {{ --_turn: {b}-turn; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__legend {{ margin-bottom: 10px; padding: 0; font-size: 13px; font-weight: 600; }}
.{b}__row {{ display: flex; align-items: flex-start; gap: 16px; }}
.{b}__pad {{ display: grid; flex: none; width: 76px; perspective: 320px; }}
.{b}__page {{ grid-area: 1 / 1; display: grid; justify-items: center; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 6px 14px -8px rgba(16, 24, 40, .3); visibility: hidden; transform-origin: 50% 0; backface-visibility: hidden; }}
.{b}__mon {{ justify-self: stretch; padding: 3px 0; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 11px; font-weight: 700; letter-spacing: .08em; text-align: center; text-transform: uppercase; }}
.{b}__d {{ padding-top: 4px; font-size: 28px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.{b}__wday {{ padding-bottom: 6px; color: var(--muted, #666e7b); font-size: 11px; }}
{show}
.{b}__opts {{ display: grid; gap: 6px; min-width: 0; }}
.{b}__opt {{ position: relative; display: flex; align-items: center; justify-content: space-between; gap: 16px; min-height: 36px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; cursor: pointer; transition: background-color .15s, border-color .15s; }}
.{b}__opt:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__opt:has(:checked) {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--bg, #fff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }}
.{b}__opt:has(:focus-visible) {{ {RING} }}
{_hide(b)}
.{b}__name {{ font-weight: 500; white-space: nowrap; }}
.{b}__date {{ color: var(--muted, #666e7b); font-size: 13px; white-space: nowrap; font-variant-numeric: tabular-nums; }}
@keyframes {b}-turn {{ 0% {{ transform: rotateX(-100deg); opacity: .2; }} 70% {{ transform: rotateX(8deg); opacity: 1; }} 100% {{ transform: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b} {{ --_turn: none; }} .{b}__opt {{ transition: none; }} }}'''
    return dict(id="flip", name="Desk calendar flip", family="Creative", tags=["motion", "playful", "presets", "flip"], html=html, css=css, js=False,
                note="Due-date shortcuts with a desk calendar that turns to the chosen day, so a relative choice like Next Monday becomes a real date at a glance. The calendar is decoration (aria-hidden); every option already says its date.")


# ------------------------------------------------------------------ forms

def _form_input_css(b, part="__input"):
    s = f".{b}{part}"
    return f'''{s} {{ box-sizing: border-box; width: 100%; min-height: 40px; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s; }}
{s}::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
{s}:hover {{ border-color: var(--fg, #111318); }}
{s}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}'''


def _pick_css(b):
    # a select keeps the page's chevron, not the browser's arrow: appearance none, room on the end, the icon laid over it
    return (f".{b}__pick {{ position: relative; display: grid; }} .{b}__pick > .{b}__input {{ appearance: none; padding-inline-end: 36px; cursor: pointer; }}\n"
            f".{b}__caret {{ position: absolute; inset-inline-end: 12px; top: 50%; translate: 0 -50%; color: var(--muted, #666e7b); pointer-events: none; }}")


def _form_water():
    b = "form-water-drop"

    def field(label, control):
        return (f'<label class="{b}__field"><span class="{b}__label">{label}<span class="{b}__mark" aria-hidden="true">'
                f'<span class="{b}__drop"></span>{TICK.format(b=b)}</span></span>{control}</label>')
    html = f'''<form class="{b}" aria-label="Create your workspace">
  {field("Work email", f'<input class="{b}__input" type="email" required value="dana@northwind.example" autocomplete="email">')}
  {field("Company name", f'<input class="{b}__input" type="text" required minlength="2" autocomplete="organization" placeholder="Your company">')}
  {field("Team size", f'<span class="{b}__pick"><select class="{b}__input" required><option value="">Choose…</option><option>1–10 people</option><option>11–50 people</option><option>51–200 people</option></select>{_svg("chev", 16, b + "__caret")}</span>')}
  <div class="{b}__foot"><span class="{b}__count" aria-hidden="true"></span><button class="{b}__submit" type="submit">Create workspace</button></div>
</form>'''
    css = f'''.{b} {{ display: grid; gap: 16px; box-sizing: border-box; width: 360px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; counter-reset: {b}-done; }}
.{b}__field {{ display: grid; gap: 6px; }}
.{b}__field:has(.{b}__input:valid) {{ counter-increment: {b}-done; }}
.{b}__label {{ display: flex; align-items: center; justify-content: space-between; font-size: 13px; font-weight: 500; }}
.{b}__mark {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; color: var(--bg, #fff); transition: border-color .2s; }}
.{b}__mark::before {{ content: ""; position: absolute; inset: -2px; border-radius: 50%; background: var(--success, #067647); clip-path: circle(0 at 50% 62%); transition: clip-path .18s ease-in; }}
{_drop_css(b, "__drop", "var(--success, #067647)")}
.{b}__tick {{ position: relative; width: 11px; height: 11px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}__field:has(.{b}__input:valid) .{b}__mark {{ border-color: var(--success, #067647); transition-delay: .3s; }}
.{b}__field:has(.{b}__input:valid) .{b}__mark::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .32s .3s {EASE}; }}
.{b}__field:has(.{b}__input:valid) .{b}__drop {{ animation: {b}-fall .34s cubic-bezier(.5, 0, .9, .5); }}
.{b}__field:has(.{b}__input:valid) .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .5s ease-out; }}
{_form_input_css(b)}
{_pick_css(b)}
.{b}__foot {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 4px; }}
.{b}__count {{ color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; }}
.{b}__count::before {{ content: counter({b}-done) " of 3 done"; }}
.{b}__submit {{ min-height: 40px; padding: 0 16px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__submit:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, #000); }}
.{b}__submit:focus-visible {{ {RING} }}
.{b}__submit:disabled {{ opacity: .45; cursor: not-allowed; }}
{_kf(b + "-fall", FALL)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__mark, .{b}__mark::before, .{b}__path, .{b}__field:has(.{b}__input:valid) .{b}__mark, .{b}__field:has(.{b}__input:valid) .{b}__mark::before, .{b}__field:has(.{b}__input:valid) .{b}__path {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop fields", family="Creative", tags=["motion", "playful", "validation", "progress"], html=html, css=css, wide=True,
                note="Each required field catches a drop and fills a green mark the moment its value is valid, and the footer counts how many are done. The marks and count are decoration; the browser's own validation still runs on Create workspace.")


def _form_jelly():
    b = "form-jelly-bar"
    html = f'''<form class="{b}" aria-label="Your profile" data-ug="form" data-unsaved="Unsaved changes">
  <label class="{b}__field"><span class="{b}__label">Display name</span><input class="{b}__input" type="text" value="Dana Whitfield" autocomplete="name"></label>
  <label class="{b}__field"><span class="{b}__label">Time zone</span><span class="{b}__pick"><select class="{b}__input"><option selected>(UTC+01:00) Berlin</option><option>(UTC+00:00) London</option><option>(UTC−05:00) New York</option></select>{_svg("chev", 16, b + "__caret")}</span></label>
  <div class="{b}__bar">
    <p class="{b}__status" role="status"></p>
    <button class="{b}__btn {b}__btn--discard" type="reset">Discard</button>
    <button class="{b}__btn {b}__btn--save" type="submit">Save</button>
  </div>
</form>'''
    css = f'''.{b} {{ display: grid; gap: 14px; box-sizing: border-box; width: 380px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__field {{ display: grid; gap: 6px; }}
.{b}__label {{ font-size: 13px; font-weight: 500; }}
{_form_input_css(b)}
{_pick_css(b)}
.{b}__bar {{ display: flex; align-items: center; gap: 8px; margin-top: 4px; padding: 8px 8px 8px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); transform-origin: 50% 100%; transition: background-color .2s, border-color .2s; }}
.{b}__status {{ display: flex; align-items: center; gap: 8px; flex: 1; min-width: 0; min-height: 20px; margin: 0; color: var(--fg, #111318); font-size: 13px; font-weight: 500; }}
.{b}[data-state="dirty"] .{b}__status::before {{ content: ""; flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--warning, #b54708); }}
{_btn(b)}
.{b}__btn--discard {{ visibility: hidden; opacity: 0; transition: opacity .2s, visibility .2s, background-color .15s; }}
.{b}[data-state="dirty"] .{b}__bar {{ border-color: var(--warning, #b54708); background: var(--bg, #fff); animation: {b}-jelly .6s; }}
.{b}[data-state="dirty"] .{b}__btn--discard {{ visibility: visible; opacity: 1; }}
.{b}[data-state="dirty"] .{b}__btn--save {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.{b}[data-state="dirty"] .{b}__btn--save:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, #000); }}
@keyframes {b}-jelly {{ 0% {{ scale: 1; }} 25% {{ scale: 1.04 .9; }} 45% {{ scale: .98 1.06; }} 65% {{ scale: 1.01 .98; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}[data-state="dirty"] .{b}__bar {{ animation: none; }} .{b}__bar, .{b}__btn--discard {{ transition: none; }} }}'''
    return dict(id="jelly-bar", name="Jelly save bar", family="Creative", tags=["motion", "playful", "unsaved", "spring"], html=html, css=css, wide=True, js=True,
                note="With form.js, the first edit makes the save bar wobble once, show Unsaved changes (announced) and offer Discard, and Save turns primary. Discard is a reset button, so undoing the edit settles it again.")


def _form_nudge():
    b = "form-head-shake"
    html = f'''<form class="{b}" aria-label="Invite a teammate">
  <label class="{b}__field"><span class="{b}__label" id="{b}-email">Email address</span><span class="{b}__control"><input class="{b}__input" type="email" required aria-labelledby="{b}-email" aria-describedby="{b}-error" placeholder="name@company.com" autocomplete="off">{TICK.format(b=b)}</span><span class="{b}__error" id="{b}-error">Enter an email address like name@company.com.</span></label>
  <label class="{b}__field"><span class="{b}__label">Role</span><span class="{b}__pick"><select class="{b}__input"><option>Member</option><option>Admin</option><option>Viewer</option></select>{_svg("chev", 16, b + "__caret")}</span></label>
  <button class="{b}__submit" type="submit">Send invite</button>
</form>'''
    css = f'''.{b} {{ display: grid; gap: 14px; box-sizing: border-box; width: 360px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__field {{ display: grid; gap: 6px; }}
.{b}__label {{ font-size: 13px; font-weight: 500; }}
.{b}__control {{ position: relative; display: block; }}
{_form_input_css(b)}
{_pick_css(b)}
.{b}__control .{b}__input {{ padding-inline-end: 38px; }}
.{b}__input:user-invalid {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); animation: {b}-shake .42s {EASE}; }}
.{b}__control .{b}__input:user-valid {{ border-color: var(--success, #067647); }}
.{b}__tick {{ position: absolute; inset-inline-end: 12px; top: 50%; width: 16px; height: 16px; margin-top: -8px; color: var(--success, #067647); pointer-events: none; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__input:user-valid + .{b}__tick .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .28s ease-out; }}
.{b}__error {{ display: none; color: var(--danger, #b42318); font-size: 13px; }}
.{b}__field:has(.{b}__input:user-invalid) .{b}__error {{ display: block; animation: {b}-in .2s ease-out; }}
.{b}__submit {{ justify-self: start; min-height: 40px; padding: 0 16px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__submit:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, #000); }}
.{b}__submit:focus-visible {{ {RING} }}
.{b}__submit:disabled {{ opacity: .45; cursor: not-allowed; }}
@keyframes {b}-shake {{ 0%, 100% {{ translate: 0; }} 18% {{ translate: -6px 0; }} 36% {{ translate: 5px 0; }} 54% {{ translate: -3px 0; }} 72% {{ translate: 2px 0; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -3px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:user-invalid, .{b}__field:has(.{b}__input:user-invalid) .{b}__error {{ animation: none; }} .{b}__input:user-valid + .{b}__tick .{b}__path {{ transition: none; }} }}'''
    return dict(id="head-shake", name="Head shake", family="Creative", tags=["motion", "playful", "validation", "error"], html=html, css=css, wide=True,
                note="A field that shakes its head once when it turns invalid after you've used it (or tried to send), shows why, and draws a tick when it's right. :user-invalid waits for interaction, so nothing turns red before anyone types; the message sits inside the label, so it's read with the field.")


# ------------------------------------------------------------------ filters

def _filter_water():
    b = "filter-water-drop"
    segs = [("All", "248", True), ("Open", "61", False), ("Overdue", "9", False), ("Paid", "178", False)]
    opts = "".join(f'<label class="{b}__opt"><input class="{b}__radio" type="radio" name="{b}"{" checked" if on else ""}><span class="{b}__pill">'
                   f'<span class="{b}__drop" aria-hidden="true"></span>{t}<span class="{b}__n">{n}</span></span></label>' for t, n, on in segs)
    html = f'''<div class="{b}" role="search" aria-label="Filter invoices">
  <label class="{b}__search">{_svg("search", 16, b + "__icon")}<input class="{b}__input" type="search" aria-label="Search invoices" placeholder="Search invoices"></label>
  <div class="{b}__seg" role="radiogroup" aria-label="Status">{opts}</div>
</div>'''
    css = f'''.{b} {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px 12px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__search {{ display: flex; flex: 1 1 200px; align-items: center; gap: 8px; min-height: 36px; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--muted, #666e7b); }}
.{b}__search:focus-within {{ {RING} }}
.{b}__icon {{ flex: none; }}
.{b}__input {{ flex: 1; min-width: 0; height: 34px; padding: 0; border: 0; outline: 0; background: transparent; color: var(--fg, #111318); font: inherit; }}
.{b}__input::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__seg {{ display: flex; flex-wrap: wrap; gap: 4px; padding: 3px; border-radius: 10px; background: var(--bg-2, #f4f5f7); }}
.{b}__opt {{ position: relative; display: flex; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b, "__radio")}
.{b}__pill {{ position: relative; isolation: isolate; display: inline-flex; align-items: center; gap: 6px; min-height: 30px; padding: 0 10px; border-radius: 8px; font-weight: 500; white-space: nowrap; transition: background-color .15s, color .15s; }}
.{b}__pill::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .16s ease-in; }}
.{b}__pill::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
{_drop_css(b, "__drop")}
.{b}__n {{ padding: 0 6px; border-radius: 999px; background: var(--bg, #fff); color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; transition: background-color .2s, color .2s; }}
.{b}__opt:hover .{b}__pill {{ background: var(--bg, #fff); }}
.{b}__radio:checked + .{b}__pill {{ color: var(--on-accent, #fff); transition: color .2s .28s; }}
.{b}__radio:checked + .{b}__pill::before {{ clip-path: circle(80% at 50% 62%); transition: clip-path .36s .28s {EASE}; }}
.{b}__radio:checked + .{b}__pill::after {{ animation: {b}-ripple .5s .28s ease-out; }}
.{b}__radio:checked + .{b}__pill .{b}__drop {{ animation: {b}-fall .32s cubic-bezier(.5, 0, .9, .5); }}
.{b}__radio:checked + .{b}__pill .{b}__n {{ background: transparent; box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--on-accent, #fff) 55%, transparent); color: var(--on-accent, #fff); transition-delay: .28s; }}
.{b}__radio:focus-visible + .{b}__pill {{ {RING} }}
{_kf(b + "-fall", FALL)}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.25 1.6; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__pill, .{b}__pill::before, .{b}__n, .{b}__radio:checked + .{b}__pill, .{b}__radio:checked + .{b}__pill::before, .{b}__radio:checked + .{b}__pill .{b}__n {{ transition: none; }} .{b}__radio:checked + .{b}__pill::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop status", family="Creative", tags=["motion", "playful", "segmented", "ripple"], html=html, css=css, wide=True,
                note="Status tabs as native radios: the chosen one catches a drop and fills from where it lands, counts included. Use it for one exclusive filter with few values; your script reloads the list on change.")


def _filter_jelly():
    b = "filter-jelly-chips"
    chips = [("Assigned to me", True), ("Overdue", False), ("Has attachments", False), ("Over $5,000", True)]
    items = "\n  ".join(
        f'<label class="{b}__chip"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__face"><span class="{b}__glyph">'
        f'{_svg("plus", 14, b + "__plus")}{_svg("check", 14, b + "__check")}</span>{t}</span></label>' for t, on in chips)
    html = f'''<form class="{b}" role="search" aria-label="Quick filters for tasks">
  {items}
  <button class="{b}__clear" type="button">Clear</button>
</form>'''
    css = f'''.{b} {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; color: var(--fg, #111318); font-size: 13px; line-height: 1.3; }}
.{b}__chip {{ position: relative; display: inline-flex; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b)}
.{b}__face {{ display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 12px 0 8px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); font-weight: 500; white-space: nowrap; transition: background-color .15s, border-color .15s; }}
.{b}__chip:hover .{b}__face {{ border-color: var(--muted, #666e7b); }}
.{b}__glyph {{ display: grid; flex: none; width: 16px; height: 16px; place-items: center; color: var(--muted, #666e7b); }}
.{b}__glyph svg {{ grid-area: 1 / 1; transition: scale .15s, rotate .15s; }}
.{b}__check {{ scale: 0; }}
.{b}__input:checked + .{b}__face {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); animation: {b}-jelly .55s; }}
.{b}__input:checked + .{b}__face .{b}__glyph {{ color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__face .{b}__plus {{ scale: 0; rotate: 90deg; }}
.{b}__input:checked + .{b}__face .{b}__check {{ scale: 1; transition: scale .4s .08s {SPRING}; }}
.{b}__input:focus-visible + .{b}__face {{ {RING} }}
.{b}__input:disabled + .{b}__face {{ opacity: .45; cursor: not-allowed; }}
.{b}__clear {{ min-height: 32px; padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 500; cursor: pointer; }}
.{b}__clear:hover {{ text-decoration: underline; text-underline-offset: 3px; }}
.{b}__clear:focus-visible {{ {RING} }}
.{b}__clear:disabled {{ opacity: .45; cursor: not-allowed; }}
{_kf(b + "-jelly", JELLY)}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__face {{ animation: none; }} .{b}__face, .{b}__glyph svg, .{b}__input:checked + .{b}__face .{b}__check {{ transition: none; }} }}'''
    return dict(id="jelly-chips", name="Jelly chips", family="Creative", tags=["motion", "playful", "chips", "spring"], html=html, css=css, wide=True,
                note="Quick filters as checkbox chips: turning one on squashes it like jelly while its plus springs into a tick. Your script applies the filters on change; Clear is a plain button, as in every filter bar here: your script unchecks every chip and applies the change. (A native reset would put back the chips that were checked when the page loaded, and fires no change.)")


def _filter_burst():
    b = "filter-burst-save"
    chips = ["Stage is Negotiation", "Owner is Dana Whitfield", "Close date is this quarter"]
    lis = "".join(f'<li class="{b}__chip">{t}<button class="{b}__remove" type="button" aria-label="Remove filter {t}">{_svg("x", 14)}</button></li>' for t in chips)
    html = f'''<div class="{b}" role="search" aria-label="Filter deals">
  <ul class="{b}__chips" aria-label="Active filters">{lis}</ul>
  <label class="{b}__save"><input class="{b}__input" type="checkbox"><span class="{b}__face"><span class="{b}__icon">{_svg("star", 16, b + "__star")}</span><span class="{b}__off">Save view</span><span class="{b}__on">View saved</span></span></label>
</div>'''
    css = f'''.{b} {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; color: var(--fg, #111318); font-size: 13px; line-height: 1.3; }}
.{b}__chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; list-style: none; }}
.{b}__chip {{ display: inline-flex; align-items: center; gap: 2px; min-height: 30px; padding-inline: 10px 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg-2, #f4f5f7); font-weight: 500; white-space: nowrap; }}
.{b}__remove {{ display: grid; place-items: center; width: 26px; height: 26px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); cursor: pointer; }}
.{b}__remove:hover {{ background: var(--line, #e5e7eb); color: var(--fg, #111318); }}
.{b}__remove:focus-visible {{ {RING} }}
.{b}__save {{ position: relative; display: inline-flex; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b)}
.{b}__face {{ display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 12px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); font-weight: 600; white-space: nowrap; transition: background-color .15s, border-color .15s; }}
.{b}__save:hover .{b}__face {{ background: var(--bg-2, #f4f5f7); }}
.{b}__icon {{ position: relative; display: grid; place-items: center; color: var(--accent, #2f62e8); }}
.{b}__icon::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__on {{ display: none; }}
.{b}__input:checked + .{b}__face {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__face .{b}__off {{ display: none; }}
.{b}__input:checked + .{b}__face .{b}__on {{ display: inline; }}
.{b}__input:checked + .{b}__face .{b}__star {{ fill: currentColor; animation: {b}-pop .4s {EASE}; }}
.{b}__input:checked + .{b}__face .{b}__icon::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__input:focus-visible + .{b}__face {{ {RING} }}
.{b}__input:disabled + .{b}__face {{ opacity: .45; cursor: not-allowed; }}
@keyframes {b}-pop {{ 0% {{ scale: .6; }} 55% {{ scale: 1.3; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(18)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__face .{b}__star, .{b}__input:checked + .{b}__face .{b}__icon::after {{ animation: none; }} .{b}__face {{ transition: none; }} }}'''
    return dict(id="burst-save", name="Burst save view", family="Creative", tags=["motion", "playful", "saved-views", "sparks"], html=html, css=css, wide=True,
                note="Saving the current filters as a view fills the star with a small burst of sparks and the label turns to View saved. One burst for one small win; the remove buttons stay quiet. The checkbox is named by the words it shows (Save view, then View saved), so what people see is what voice control and screen readers use.")


# ------------------------------------------------------------------ inline edit

def _ie(b, label, value, aria, extra_attrs="", field_attrs='type="text"', value_wrap=None, layout=""):
    """The inline.js anatomy: a label, the view (value + Edit), the hidden editor (field, Save, Cancel) and a status line."""
    val = f'<span class="{b}__value">{value}</span>'
    if value_wrap:
        val = f'<span class="{b}__{value_wrap}">{val}</span>'
    return f'''<div class="{b}{layout}" data-ug="inline" data-open="value" data-save="Save" data-saving="Saving…" data-saved="Saved"{extra_attrs}>
  <span class="{b}__label">{label}</span>
  <div class="{b}__view">{val}<button class="{b}__edit" type="button" aria-label="Edit {aria}">{_svg("pencil", 16)}</button></div>
  <div class="{b}__editor" hidden><input class="{b}__field" {field_attrs} value="{value}" autocomplete="off" aria-label="{aria[0].upper() + aria[1:]}"><button class="{b}__btn {b}__btn--save" type="button">Save</button><button class="{b}__btn {b}__btn--cancel" type="button">Cancel</button></div>
  <p class="{b}__status" role="status"></p>
</div>'''


def _ie_base(b):
    return f'''.{b}__label {{ color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; }}
.{b}__view, .{b}__editor {{ display: flex; align-items: center; gap: 6px; min-height: 36px; }}
.{b}__view[hidden], .{b}__editor[hidden] {{ display: none; }}
.{b}__value {{ cursor: text; }}
.{b}__edit {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__edit:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__edit:focus-visible {{ {RING} }}
.{b}__field {{ box-sizing: border-box; flex: 1; width: 0; min-width: 0; height: 36px; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}
.{b}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}
.{b}__btn {{ min-height: 36px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; }}
.{b}__btn:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__btn--save {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.{b}__btn--save:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, #000); }}
.{b}__btn:focus-visible {{ {RING} }}
.{b}__btn[aria-disabled="true"] {{ opacity: .6; cursor: progress; }}
.{b}__status {{ display: flex; align-items: center; gap: 6px; min-height: 18px; margin: 0; color: var(--success, #067647); font-size: 13px; font-weight: 500; transition: opacity .6s; }}
.{b}__status[data-fade] {{ opacity: 0; }}'''


def _ie_water():
    b = "ie-water-drop"
    html = _ie(b, "Deal amount", "€48,000", "deal amount", ' data-empty="Add a deal amount"', 'type="text" inputmode="decimal"')
    css = f'''.{b} {{ display: grid; gap: 4px; width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 15px; line-height: 1.4; }}
{_ie_base(b)}
.{b}__value {{ position: relative; isolation: isolate; margin-inline-start: -6px; padding: 2px 6px; border-radius: 6px; font-weight: 600; font-variant-numeric: tabular-nums; }}
.{b}__value::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 16%, var(--bg, #fff)); clip-path: circle(0 at 8px 70%); opacity: 0; }}
.{b}__value::after {{ content: ""; position: absolute; left: 4px; top: 50%; width: 7px; height: 7px; margin-top: -3px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__value--empty {{ color: var(--muted, #666e7b); font-weight: 400; }}
.{b}[data-state="saved"] .{b}__value::after {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5); }}
.{b}[data-state="saved"] .{b}__value::before {{ animation: {b}-spread 1.1s .26s {EASE} both; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -20px; }} 25% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; scale: 1.7 .45; }} }}
@keyframes {b}-spread {{ 0% {{ opacity: 1; clip-path: circle(0 at 8px 70%); }} 40% {{ opacity: 1; clip-path: circle(150% at 8px 70%); }} 100% {{ opacity: 0; clip-path: circle(150% at 8px 70%); }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}[data-state="saved"] .{b}__value::after, .{b}[data-state="saved"] .{b}__value::before {{ animation: none; }} .{b}__status {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop save", family="Creative", tags=["motion", "playful", "saved", "highlight"], html=html, css=css,
                note="When the value saves, a drop lands at its start and a tint spreads across it, then drains away: the old yellow fade, made to say where the change landed. Needs inline.js, which sets data-state=\"saved\" and announces Saved.")


def _ie_jelly():
    b = "ie-jelly"
    html = _ie(b, "Invoice prefix", "INV-", "invoice prefix", "", 'type="text" maxlength="8" spellcheck="false"')
    css = f'''.{b} {{ display: grid; grid-template-columns: minmax(96px, auto) minmax(0, 1fr); align-items: center; gap: 2px 16px; box-sizing: border-box; width: 400px; max-width: 100%; padding: 8px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
{_ie_base(b)}
.{b}__label {{ grid-row: span 2; color: var(--fg, #111318); font-size: 14px; }}
.{b}__view {{ justify-content: flex-end; }}
.{b}__value {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }}
.{b}__editor {{ transform-origin: 100% 50%; }}
.{b}__editor:not([hidden]) {{ animation: {b}-open .5s; }}
.{b}[data-state="saved"] .{b}__view {{ transform-origin: 100% 50%; animation: {b}-settle .45s; }}
.{b}__status {{ grid-column: 2; justify-content: flex-end; }}
.{b}__status:empty {{ min-height: 0; }}
@keyframes {b}-open {{ 0% {{ opacity: 0; scale: .7 .9; }} 35% {{ opacity: 1; scale: 1.04 .96; }} 60% {{ scale: .98 1.02; }} 80% {{ scale: 1.01 .99; }} 100% {{ scale: 1; }} }}
@keyframes {b}-settle {{ 0% {{ scale: 1.06 .9; }} 45% {{ scale: .97 1.04; }} 75% {{ scale: 1.01 .99; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__editor:not([hidden]), .{b}[data-state="saved"] .{b}__view {{ animation: none; }} .{b}__status {{ transition: none; }} }}'''
    return dict(id="jelly", name="Jelly editor", family="Creative", tags=["motion", "playful", "settings", "spring"], html=html, css=css,
                note="Edit springs the field open out of the value, like something soft stretching to make room, and the saved value settles back with a small wobble. Scale only, so the row never jumps. Needs inline.js.")


def _ie_roll():
    b = "ie-roll-over"
    html = _ie(b, "Licensed seats", "48", "licensed seats", "", 'type="text" inputmode="numeric"', value_wrap="slot")
    css = f'''.{b} {{ display: grid; gap: 2px; width: 280px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
{_ie_base(b)}
.{b}__slot {{ display: inline-block; overflow: clip; padding: 0 2px; }}
.{b}__value {{ display: inline-block; font-size: 24px; font-weight: 700; line-height: 32px; font-variant-numeric: tabular-nums; }}
.{b}__field {{ max-width: 120px; font-variant-numeric: tabular-nums; }}
.{b}[data-state="saved"] .{b}__value {{ animation: {b}-roll .45s {EASE}; }}
.{b}[data-state="saved"] .{b}__status {{ animation: {b}-rise .35s .15s {EASE} both; }}
@keyframes {b}-roll {{ 0% {{ translate: 0 100%; opacity: 0; }} 60% {{ translate: 0 -8%; opacity: 1; }} 100% {{ translate: 0 0; }} }}
@keyframes {b}-rise {{ from {{ translate: 0 6px; opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}[data-state="saved"] .{b}__value, .{b}[data-state="saved"] .{b}__status {{ animation: none; }} .{b}__status {{ transition: none; }} }}'''
    return dict(id="roll-over", name="Roll-over value", family="Creative", tags=["motion", "playful", "number", "saved"], html=html, css=css,
                note="The saved number rolls up into its slot like an odometer, so the change itself is visible, and Saved rises in after it. Best for counts and amounts people change on purpose. Needs inline.js.")


# ------------------------------------------------------------------ command palettes

def _pal_base(b, w=520):
    return f'''.{b} {{ position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: {w}px; max-width: 100%; margin: 0; padding: 0; overflow: hidden; border: 0; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; text-align: start; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); }}
.{b}:not([open]) {{ display: none; }}
.{b}:modal {{ position: fixed; max-width: calc(100vw - 32px); max-height: min(560px, calc(100dvh - 32px)); margin: 12vh auto auto; }}
.{b}::backdrop {{ background: rgba(15, 17, 21, .45); }}
.{b}__search {{ display: flex; flex: none; align-items: center; gap: 10px; padding: 0 16px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); }}
.{b}__search:focus-within {{ box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }}
.{b}__input {{ flex: 1; min-width: 0; height: 52px; padding: 0; border: 0; outline: 2px solid transparent; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 16px; }}
.{b}__input::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__list {{ display: grid; gap: 2px; padding: 6px; overflow-y: auto; }}
.{b}__item {{ display: flex; align-items: center; gap: 10px; box-sizing: border-box; width: 100%; min-height: 40px; padding: 4px 10px; border: 0; border-radius: 8px; background: none; color: var(--fg, #111318); font: inherit; text-align: start; cursor: pointer; }}
.{b}__item:hover {{ background: color-mix(in srgb, var(--fg, #111318) 5%, var(--bg, #fff)); }}
.{b}__item:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }}
.{b}__item:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__item:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__ico {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}
.{b}__text {{ display: grid; flex: 1; min-width: 0; }}
.{b}__desc {{ color: var(--muted, #666e7b); font-size: 12.5px; }}'''


def _pal_search(b, ph="Search or jump to…"):
    return f'<label class="{b}__search">{_svg("search", 18)}<input class="{b}__input" type="search" aria-label="Search commands" placeholder="{ph}" autocomplete="off" spellcheck="false" autofocus></label>'


def _pal_item(b, icon, label, desc="", mod="", tail=""):
    d = f'<span class="{b}__desc">{desc}</span>' if desc else ""
    m = f" {b}__item--{mod}" if mod else ""
    return f'<button class="{b}__item{m}" type="button"><span class="{b}__ico">{_svg(icon, 16)}</span><span class="{b}__text"><span class="{b}__label">{label}</span>{d}</span>{tail}</button>'


def _pal_water():
    b = "palette-water-drop"
    scopes = [("all", "All", True), ("inv", "Invoices", False), ("cust", "Customers", False), ("set", "Settings", False)]
    sc = "".join(f'<label class="{b}__scope {b}__scope--{k}"><input class="{b}__radio" type="radio" name="{b}"{" checked" if on else ""}><span class="{b}__pill">'
                 f'<span class="{b}__drop" aria-hidden="true"></span>{t}</span></label>' for k, t, on in scopes)
    items = [("file", "INV-2041", "Northwind Traders · €4,200.00 · Due 12 March", "inv"), ("file", "INV-2038", "Globex Retail · €1,150.00 · Paid", "inv"),
             ("user", "Northwind Traders", "Customer · 14 invoices", "cust"), ("user", "Dana Whitfield", "Finance lead · Northwind Traders", "cust"),
             ("gear", "Billing settings", "Payment methods and tax", "set"), ("gear", "Invoice numbering", "Prefix and next number", "set")]
    lst = "\n    ".join(_pal_item(b, *it) for it in items)
    html = f'''<dialog class="{b}" aria-label="Command palette">
  {_pal_search(b)}
  <div class="{b}__scopes" role="radiogroup" aria-label="Search in">{sc}</div>
  <div class="{b}__list" role="group" aria-label="Results">
    {lst}
  </div>
</dialog>'''
    filt = "\n".join(f".{b}:has(.{b}__scope--{k} :checked) .{b}__item:not(.{b}__item--{k}) {{ display: none; }}" for k in ("inv", "cust", "set"))
    css = f'''{_pal_base(b)}
.{b}__scopes {{ display: flex; flex-wrap: wrap; gap: 6px; padding: 10px 12px 4px; }}
.{b}__scope {{ position: relative; display: flex; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b, "__radio")}
.{b}__pill {{ position: relative; isolation: isolate; display: inline-flex; align-items: center; min-height: 28px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; font-size: 13px; font-weight: 500; transition: color .15s, border-color .15s; }}
.{b}__pill::before {{ content: ""; position: absolute; inset: -1px; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .16s ease-in; }}
{_drop_css(b, "__drop")}
.{b}__scope:hover .{b}__pill {{ border-color: var(--muted, #666e7b); }}
.{b}__radio:checked + .{b}__pill {{ border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); transition: color .2s .26s; }}
.{b}__radio:checked + .{b}__pill::before {{ clip-path: circle(80% at 50% 62%); transition: clip-path .34s .26s {EASE}; }}
.{b}__radio:checked + .{b}__pill .{b}__drop {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5); }}
.{b}__radio:focus-visible + .{b}__pill {{ {RING} }}
{filt}
.{b}__item {{ animation: {b}-rise .32s .2s {EASE} both; }}
{_kf(b + "-fall", FALL)}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 6px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__item {{ animation: none; }} .{b}__pill, .{b}__pill::before, .{b}__radio:checked + .{b}__pill, .{b}__radio:checked + .{b}__pill::before {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop scopes", family="Creative", tags=["motion", "playful", "scope", "filter"], html=html, css=css, wide=True, js=False,
                note="Visual demo: the search field filters nothing and there is no palette.js wiring, so it does not run commands as pasted. A palette with scopes: the chosen scope fills from a falling drop and the results narrow to it, the new ones rising in. CSS only, so results are real buttons reached with Tab; for typing to filter and arrow keys, use the palette.js looks above.")


def _pal_jelly():
    b = "palette-jelly"
    enter = f'<kbd class="{b}__enter" aria-hidden="true">↵</kbd>'
    items = [("plus", "Create invoice", "Draft a new invoice for a customer"), ("user", "Invite people", "Send an invite by email"),
             ("file", "Q3 invoice run", "Billing › Invoices"), ("archive", "Archive paid invoices", "Moves 178 invoices to the archive"), ("gear", "Workspace settings", "")]
    lst = "\n    ".join(_pal_item(b, i, l, d, tail=enter) for i, l, d in items)
    html = f'''<dialog class="{b}" aria-label="Command palette">
  {_pal_search(b, "Type a command…")}
  <p class="{b}__group" aria-hidden="true">Suggested</p>
  <div class="{b}__list" role="group" aria-label="Suggested">
    {lst}
  </div>
</dialog>'''
    css = f'''{_pal_base(b)}
.{b}[open] {{ animation: {b}-land .5s {EASE}; }}
.{b}__group {{ margin: 0; padding: 10px 16px 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }}
.{b}__ico {{ transition: background-color .15s, color .15s; }}
.{b}__item:is(:hover, :focus-visible) .{b}__ico {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); animation: {b}-jelly .5s; }}
.{b}__enter {{ display: grid; flex: none; place-items: center; min-width: 22px; height: 22px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 5px; color: var(--muted, #666e7b); font: 500 12px/1 ui-monospace, SFMono-Regular, Menlo, monospace; opacity: 0; translate: -6px 0; transition: opacity .15s, translate .2s {EASE}; }}
.{b}__item:is(:hover, :focus-visible) .{b}__enter {{ opacity: 1; translate: 0 0; }}
{_kf(b + "-jelly", JELLY)}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -12px; scale: 1 .97; }} 55% {{ opacity: 1; translate: 0 0; scale: 1.01 .985; }} 80% {{ scale: .997 1.004; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}[open], .{b}__item:is(:hover, :focus-visible) .{b}__ico {{ animation: none; }} .{b}__enter, .{b}__ico {{ transition: none; }} }}'''
    return dict(id="jelly", name="Jelly results", family="Creative", tags=["motion", "playful", "results", "spring"], html=html, css=css, wide=True, js=False,
                note="Visual demo: the search field filters nothing and there is no palette.js wiring, so it does not run commands as pasted. The palette lands with a soft squash, and the result under the pointer or focus wobbles its icon and shows the Enter key, so you always see what Enter will run. Results are real buttons; pair it with palette.js markup for arrow keys.")


def _pal_burst():
    b = "palette-burst-pin"
    rows = [("plus", "Create invoice", "Draft a new invoice", True), ("user", "Invite people", "Send an invite by email", False),
            ("file", "Export to CSV", "Download the current list", False), ("gear", "Tax settings", "VAT and GST numbers", False)]
    lst = "\n    ".join(
        f'<div class="{b}__row">{_pal_item(b, i, l, d)}<label class="{b}__pin"><input class="{b}__check" type="checkbox" aria-label="Pin {l}"{" checked" if on else ""}>'
        f'<span class="{b}__icon">{_svg("star", 16, b + "__star")}</span></label></div>' for i, l, d, on in rows)
    html = f'''<dialog class="{b}" aria-label="Command palette">
  {_pal_search(b)}
  <div class="{b}__list" role="group" aria-label="Commands">
    {lst}
  </div>
  <p class="{b}__foot">Pinned commands show first next time.</p>
</dialog>'''
    css = f'''{_pal_base(b, 480)}
.{b}__row {{ display: flex; align-items: center; gap: 2px; border-radius: 8px; }}
.{b}__row:has(:checked) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #fff)); }}
.{b}__row .{b}__item {{ flex: 1; width: auto; min-width: 0; }}
.{b}__pin {{ position: relative; display: grid; flex: none; place-items: center; width: 36px; height: 36px; border-radius: 8px; color: var(--muted, #666e7b); cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__pin:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__pin:has(:focus-visible) {{ {RING} }}
{_hide(b, "__check")}
.{b}__icon {{ position: relative; display: grid; }}
.{b}__icon::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__check:checked + .{b}__icon {{ color: var(--accent, #2f62e8); }}
.{b}__check:checked + .{b}__icon .{b}__star {{ fill: currentColor; animation: {b}-pop .4s {EASE}; }}
.{b}__check:checked + .{b}__icon::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__check:disabled + .{b}__icon {{ opacity: .45; }}
.{b}__foot {{ margin: 0; padding: 10px 16px; border-top: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; }}
@keyframes {b}-pop {{ 0% {{ scale: .6; }} 55% {{ scale: 1.3; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(18)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__check:checked + .{b}__icon .{b}__star, .{b}__check:checked + .{b}__icon::after {{ animation: none; }} }}'''
    return dict(id="burst-pin", name="Burst pin", family="Creative", tags=["motion", "playful", "favourites", "sparks"], html=html, css=css, wide=True, js=False,
                note="Visual demo: the search field filters nothing and there is no palette.js wiring, so it does not run commands as pasted. Each command has a pin beside it, a real checkbox named Pin and the command: pinning fills the star with a small burst and tints the row. Pinned rows stay where they are, so focus and reading order never jump; your code lists them first next time. For typing to filter and arrow keys, use the palette.js looks.")


# ------------------------------------------------------------------ modals

def _modal_head(b):
    return f'''.{b} {{ position: relative; display: grid; gap: 14px; box-sizing: border-box; width: 420px; max-width: 100%; padding: 20px; border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 1.45; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 20px 48px -16px rgba(16, 24, 40, .32); }}
.{b}:modal {{ position: fixed; max-width: calc(100vw - 32px); max-height: calc(100dvh - 32px); }}
.{b}__form {{ display: contents; }}
.{b}__title {{ margin: 0; font-size: 17px; font-weight: 600; line-height: 1.35; }}
.{b}__text {{ margin: -8px 0 0; color: var(--muted, #666e7b); }}
.{b}__footer {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-top: 4px; }}'''


def _modal_jelly():
    b = "modal-jelly-confirm"
    html = f'''<dialog class="{b}" aria-label="Delete workspace Field Operations">
  <form class="{b}__form" method="dialog">
    <h2 class="{b}__title">Delete Field Operations?</h2>
    <p class="{b}__text">This deletes 214 invoices and every customer record, including Northwind Traders. It can't be undone.</p>
    <label class="{b}__field"><span class="{b}__label">Type <strong class="{b}__name">Field Operations</strong> to confirm</span><input class="{b}__input" type="text" required pattern="Field Operations" title="Type the workspace name exactly: Field Operations" autocomplete="off" spellcheck="false"></label>
    <div class="{b}__footer"><button class="{b}__btn" type="submit" value="cancel" formnovalidate autofocus>Cancel</button><button class="{b}__btn {b}__btn--danger" type="submit" value="delete">Delete workspace</button></div>
  </form>
</dialog>'''
    css = f'''{_modal_head(b)}
.{b}__field {{ display: grid; gap: 6px; }}
.{b}__label {{ font-size: 13px; }}
.{b}__name {{ font-weight: 600; }}
{_form_input_css(b)}
.{b}__input:valid {{ border-color: var(--danger, #b42318); }}
{_btn(b)}
.{b}__btn--danger {{ border-color: color-mix(in srgb, var(--danger, #b42318) 50%, var(--bg, #fff)); color: var(--danger, #b42318); }}
.{b}:has(.{b}__input:valid) .{b}__btn--danger {{ border-color: var(--danger, #b42318); background: var(--danger, #b42318); color: var(--on-danger, #fff); animation: {b}-arm .6s; }}
.{b}:has(.{b}__input:valid) .{b}__btn--danger:hover {{ background: color-mix(in srgb, var(--danger, #b42318) 86%, #000); }}
@keyframes {b}-arm {{ 0% {{ scale: 1; }} 22% {{ scale: 1.14 .84; }} 40% {{ scale: .92 1.08; }} 58% {{ scale: 1.05 .96; }} 78% {{ scale: .99 1.01; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:has(.{b}__input:valid) .{b}__btn--danger {{ animation: none; }} .{b}__btn, .{b}__input {{ transition: none; }} }}'''
    return dict(id="jelly-confirm", name="Jelly confirm", family="Creative", tags=["motion", "playful", "destructive", "confirm"], html=html, css=css, wide=True,
                note="Typing the workspace name arms Delete: it fills red and wobbles once, so the moment it becomes live is unmistakable. The match is the field's pattern, so the browser also blocks a send that doesn't match; focus starts on Cancel.")


def _modal_water():
    b = "modal-water-score"
    cells = "".join(f'<label class="{b}__cell"><input class="{b}__radio" type="radio" name="{b}" value="{n}" required><span class="{b}__num">'
                    f'<span class="{b}__drop" aria-hidden="true"></span>{n}</span></label>' for n in range(11))
    html = f'''<dialog class="{b}" aria-label="Rate your experience">
  <form class="{b}__form" method="dialog">
    <fieldset class="{b}__set"><legend class="{b}__title">How likely are you to recommend us to a colleague?</legend>
      <div class="{b}__scale">{cells}</div>
      <div class="{b}__ends" aria-hidden="true"><span>Not likely</span><span>Very likely</span></div>
    </fieldset>
    <label class="{b}__more"><span class="{b}__label">What's the main reason for your score? <span class="{b}__opt">Optional</span></span><textarea class="{b}__area" rows="2"></textarea></label>
    <div class="{b}__footer"><button class="{b}__btn" type="submit" value="later" formnovalidate>Not now</button><button class="{b}__btn {b}__btn--primary" type="submit" value="send">Send feedback</button></div>
  </form>
</dialog>'''
    css = f'''{_modal_head(b)}
.{b} {{ width: 460px; max-width: 100%; }}
.{b}__set {{ display: grid; gap: 10px; min-width: 0; margin: 0; padding: 0; border: 0; }}
.{b}__title {{ margin-bottom: 10px; padding: 0; font-size: 16px; }}
.{b}__scale {{ display: grid; grid-template-columns: repeat(11, minmax(0, 1fr)); gap: 4px; }}
.{b}__cell {{ position: relative; display: grid; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b, "__radio")}
.{b}__num {{ position: relative; isolation: isolate; display: grid; place-items: center; height: 36px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; font-weight: 600; font-variant-numeric: tabular-nums; transition: background-color .15s, color .15s, border-color .15s; }}
.{b}__num::before {{ content: ""; position: absolute; inset: -1px; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .16s ease-in; }}
{_drop_css(b, "__drop")}
.{b}__cell:hover .{b}__num {{ background: var(--bg-2, #f4f5f7); }}
.{b}__radio:checked + .{b}__num {{ border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); transition: color .2s .28s; }}
.{b}__radio:checked + .{b}__num::before {{ clip-path: circle(80% at 50% 62%); transition: clip-path .34s .28s {EASE}; }}
.{b}__radio:checked + .{b}__num .{b}__drop {{ animation: {b}-fall .32s cubic-bezier(.5, 0, .9, .5); }}
.{b}__radio:focus-visible + .{b}__num {{ {RING} }}
.{b}__ends {{ display: flex; justify-content: space-between; color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__more {{ display: none; gap: 6px; }}
.{b}:has(.{b}__radio:checked) .{b}__more {{ display: grid; animation: {b}-rise .35s .45s {EASE} both; }}
.{b}__label {{ font-size: 13px; font-weight: 500; }}
.{b}__opt {{ color: var(--muted, #666e7b); font-weight: 400; }}
{_form_input_css(b, "__area")}
.{b}__area {{ padding: 8px 12px; resize: vertical; }}
{_btn(b)}
{_kf(b + "-fall", FALL)}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 -6px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}:has(.{b}__radio:checked) .{b}__more {{ animation: none; }} .{b}__num, .{b}__num::before, .{b}__radio:checked + .{b}__num, .{b}__radio:checked + .{b}__num::before {{ transition: none; }} }}'''
    return dict(id="water-score", name="Water drop score", family="Creative", tags=["motion", "playful", "survey", "rating"], html=html, css=css, wide=True,
                note="A 0–10 rating where the chosen score catches a drop and fills, then the optional reason field slides in, so the second question only appears once the first is answered. Native radios in a fieldset: arrow keys move the score.")


def _modal_burst():
    b = "modal-burst-checklist"
    steps = [("Connect a payout account", True), ("Add your tax ID", True), ("Invite at least one admin", False)]
    rows = "\n    ".join(f'<label class="{b}__step"><input class="{b}__check" type="checkbox" required{" checked" if on else ""}><span class="{b}__step-text">{t}</span></label>' for t, on in steps)
    html = f'''<dialog class="{b}" aria-label="Go-live checklist">
  <form class="{b}__form" method="dialog">
    <div class="{b}__head"><span class="{b}__badge" aria-hidden="true">{_svg("flag", 18, b + "__flag")}{_svg("check", 18, b + "__done")}</span><h2 class="{b}__title">Ready to go live?</h2></div>
    <div class="{b}__steps">
    {rows}
    </div>
    <p class="{b}__count" aria-hidden="true"></p>
    <div class="{b}__footer"><button class="{b}__btn" type="submit" value="later" formnovalidate>Later</button><button class="{b}__btn {b}__btn--go" type="submit" value="live">Go live</button></div>
  </form>
</dialog>'''
    done = f".{b}:not(:has(.{b}__check:not(:checked)))"
    css = f'''{_modal_head(b)}
.{b} {{ counter-reset: {b}-n; }}
.{b}__head {{ order: -2; display: flex; align-items: center; gap: 12px; }}
.{b}__badge {{ position: relative; display: grid; flex: none; place-items: center; width: 40px; height: 40px; border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); transition: background-color .25s, color .25s; }}
.{b}__badge svg {{ grid-area: 1 / 1; transition: scale .3s {SPRING}, opacity .15s; }}
.{b}__done {{ scale: 0; opacity: 0; }}
.{b}__badge::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 5px; height: 5px; margin: -2.5px 0 0 -2.5px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__count {{ order: -1; margin: -12px 0 0 52px; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__count::before {{ content: counter({b}-n) " of 3 done"; }}
.{b}__steps {{ display: grid; gap: 2px; }}
.{b}__step {{ display: flex; align-items: center; gap: 10px; min-height: 40px; padding: 0 10px; border-radius: 8px; cursor: pointer; }}
.{b}__step:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__step:has(:checked) {{ counter-increment: {b}-n; }}
.{b}__check {{ flex: none; width: 18px; height: 18px; margin: 0; accent-color: var(--accent, #2f62e8); cursor: pointer; }}
.{b}__check:focus-visible {{ {RING} }}
.{b}__step:has(:checked) .{b}__step-text {{ color: var(--muted, #666e7b); text-decoration: line-through; }}
{_btn(b)}
{done} .{b}__badge {{ background: var(--success, #067647); color: var(--bg, #fff); }}
{done} .{b}__flag {{ scale: 0; opacity: 0; }}
{done} .{b}__done {{ scale: 1; opacity: 1; }}
{done} .{b}__badge::after {{ animation: {b}-spark .6s .1s ease-out; }}
{done} .{b}__btn--go {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(34, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ {done} .{b}__badge::after {{ animation: none; }} .{b}__badge, .{b}__badge svg, .{b}__btn {{ transition: none; }} }}'''
    return dict(id="burst-checklist", name="Burst checklist", family="Creative", tags=["motion", "playful", "checklist", "celebrate"], html=html, css=css, wide=True,
                note="Ticking the last step turns the flag into a green tick with a ring of sparks, and Go live becomes the primary action. The burst marks finishing the list, not each tick; the count is decoration, since each checkbox already says its state.")


# ------------------------------------------------------------------ drawers

def _drawer_base(b, w=380):
    return f'''.{b} {{ position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: {w}px; max-width: 100%; margin: 0; padding: 0; border: 0; overflow: hidden; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 1.45; text-align: start; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 16px 40px -16px rgba(16, 24, 40, .28); }}
.{b}:not([open]) {{ display: none; }}
.{b}:not(:modal) {{ border-radius: 12px; }}
.{b}:modal {{ position: fixed; height: 100dvh; max-width: calc(100vw - 48px); max-height: none; margin-block: 0; margin-inline: auto 0; }}
.{b}::backdrop {{ background: rgba(15, 17, 21, .45); }}
.{b}__form {{ display: contents; }}
.{b}__head {{ display: flex; flex: none; align-items: center; gap: 10px; padding: 12px 12px 12px 20px; border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b}__title {{ flex: 1; min-width: 0; margin: 0; font-size: 16px; font-weight: 600; line-height: 1.35; }}
.{b}__close {{ display: grid; flex: none; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; }}
.{b}__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__close:focus-visible {{ {RING} }}
.{b}__body {{ display: grid; flex: 1 1 auto; align-content: start; gap: 14px; min-height: 0; padding: 16px 20px; overflow-y: auto; }}
.{b}__foot {{ display: flex; flex: none; justify-content: flex-end; gap: 8px; padding: 12px 20px; border-top: 1px solid var(--line, #e5e7eb); }}'''


def _close(b):
    return f'<button class="{b}__close" type="submit" value="close" formnovalidate aria-label="Close">{_svg("x", 18)}</button>'


def _drawer_liquid():
    b = "drawer-liquid"
    steps = [("Connect a payout account", "Stripe or a bank account", True), ("Add your tax ID", "Printed on every invoice", False),
             ("Set invoice numbering", "Prefix and next number", False), ("Send a test invoice", "Goes to your own email", False)]
    rows = "\n      ".join(f'<label class="{b}__step"><input class="{b}__check" type="checkbox"{" checked" if on else ""}><span class="{b}__text"><span class="{b}__name">{t}</span>'
                           f'<span class="{b}__desc">{d}</span></span></label>' for t, d, on in steps)
    html = f'''<dialog class="{b}" aria-label="Set up billing">
  <form class="{b}__form" method="dialog">
    <div class="{b}__head"><h2 class="{b}__title">Set up billing</h2>{_close(b)}</div>
    <div class="{b}__body">
      {rows}
      <div class="{b}__meter" aria-hidden="true"><span class="{b}__fill"></span></div>
      <p class="{b}__count" aria-hidden="true"></p>
    </div>
    <div class="{b}__foot"><button class="{b}__btn {b}__btn--primary" type="submit" value="done">Done</button></div>
  </form>
</dialog>'''
    vars_ = "\n".join(f".{b}:has(.{b}__step:nth-of-type({i + 1}) :checked) {{ --_{k}: 1; }}" for i, k in enumerate("abcd"))
    css = f'''{_drawer_base(b)}
.{b} {{ --_a: 0; --_b: 0; --_c: 0; --_d: 0; --_p: calc((var(--_a) + var(--_b) + var(--_c) + var(--_d)) * 25%); counter-reset: {b}-n; }}
{vars_}
.{b}__meter {{ order: -2; height: 10px; overflow: hidden; border-radius: 999px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }}
.{b}__fill {{ display: block; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); box-shadow: inset 0 3px 0 color-mix(in srgb, var(--on-accent, #fff) 28%, transparent); clip-path: inset(0 calc(100% - var(--_p)) 0 0 round 999px); transition: clip-path .7s {SOFT}, background-color .3s; }}
.{b}:dir(rtl) .{b}__fill {{ clip-path: inset(0 0 0 calc(100% - var(--_p)) round 999px); }}
.{b}:not(:has(.{b}__check:not(:checked))) .{b}__fill {{ background: var(--success, #067647); }}
.{b}__count {{ order: -1; margin: -6px 0 2px; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__count::after {{ content: counter({b}-n) " of 4 steps done"; }}
.{b}__step {{ display: flex; align-items: flex-start; gap: 12px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; cursor: pointer; transition: background-color .15s; }}
.{b}__step:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__step:has(:checked) {{ counter-increment: {b}-n; }}
.{b}__check {{ flex: none; width: 18px; height: 18px; margin: 1px 0 0; accent-color: var(--accent, #2f62e8); cursor: pointer; }}
.{b}__check:focus-visible {{ {RING} }}
.{b}__text {{ display: grid; gap: 2px; }}
.{b}__name {{ font-weight: 500; }}
.{b}__desc {{ color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__step:has(:checked) .{b}__name {{ color: var(--muted, #666e7b); text-decoration: line-through; }}
{_btn(b)}
@media (prefers-reduced-motion: reduce) {{ .{b}__fill, .{b}__step {{ transition: none; }} }}'''
    return dict(id="liquid", name="Liquid checklist", family="Creative", tags=["motion", "playful", "onboarding", "progress"], html=html, css=css, wide=True,
                note="A setup drawer whose meter fills like liquid with each ticked step, sloshing slightly past the mark before it settles, and turns green when all four are done. CSS only: the steps are native checkboxes; the meter and count are decoration.")


def _drawer_spring():
    b = "drawer-spring-sections"
    secs = [("Contact", [("Name", 'type="text" value="Dana Whitfield" autocomplete="name"'), ("Email", 'type="email" value="dana@northwind.example" autocomplete="email"')], True),
            ("Billing address", [("Street", 'type="text" value="12 Harbour Road" autocomplete="street-address"'), ("City", 'type="text" value="Rotterdam" autocomplete="address-level2"')], False),
            ("Payment terms", [("Days until due", 'type="text" inputmode="numeric" value="30"')], False)]

    def sec(title, fields, on):
        fs = "".join(f'<label class="{b}__field"><span class="{b}__label">{l}</span><input class="{b}__input" {a}></label>' for l, a in fields)
        return (f'<details class="{b}__section"{" open" if on else ""}><summary class="{b}__summary">{title}{_svg("chev", 16, b + "__chev")}</summary>'
                f'<div class="{b}__fields">{fs}</div></details>')
    body = "\n      ".join(sec(*s) for s in secs)
    html = f'''<dialog class="{b}" aria-label="Edit customer Northwind Traders">
  <form class="{b}__form" method="dialog">
    <div class="{b}__head"><h2 class="{b}__title">Northwind Traders</h2>{_close(b)}</div>
    <div class="{b}__body">
      {body}
    </div>
    <div class="{b}__foot"><button class="{b}__btn" type="submit" value="cancel" formnovalidate>Cancel</button><button class="{b}__btn {b}__btn--primary" type="submit" value="save">Save changes</button></div>
  </form>
</dialog>'''
    css = f'''{_drawer_base(b)}
.{b}__body {{ gap: 0; padding-block: 4px; }}
.{b}__section {{ border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b}__section:last-child {{ border-bottom: 0; }}
.{b}__summary {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 48px; margin-inline: -8px; padding: 0 8px; border-radius: 8px; font-weight: 600; list-style: none; cursor: pointer; }}
.{b}__summary::-webkit-details-marker {{ display: none; }}
.{b}__summary:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__summary:focus-visible {{ {RING} }}
.{b}__chev {{ flex: none; color: var(--muted, #666e7b); transition: rotate .5s {SPRING}; }}
.{b}__section[open] .{b}__chev {{ rotate: 180deg; }}
.{b}__fields {{ display: grid; gap: 12px; padding: 4px 0 16px; }}
.{b}__section[open] .{b}__field {{ animation: {b}-rise .4s {EASE} both; }}
.{b}__section[open] .{b}__field:nth-child(2) {{ animation-delay: .06s; }}
.{b}__field {{ display: grid; gap: 6px; }}
.{b}__label {{ font-size: 13px; font-weight: 500; }}
{_form_input_css(b)}
{_btn(b)}
@keyframes {b}-rise {{ 0% {{ opacity: 0; translate: 0 -8px; scale: 1 .9; }} 60% {{ opacity: 1; translate: 0 2px; scale: 1 1.02; }} 100% {{ translate: 0 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chev {{ transition: none; }} .{b}__section[open] .{b}__field {{ animation: none; }} }}'''
    return dict(id="spring-sections", name="Spring sections", family="Creative", tags=["motion", "playful", "sections", "spring"], html=html, css=css, wide=True,
                note="An edit drawer in folding sections: the chevron springs past half a turn and the fields drop in one after another, so it's clear where the opened section starts. Built on <details>, so Enter or Space opens a section with no script.")


def _drawer_burst():
    b = "drawer-burst-resolve"
    html = f'''<dialog class="{b}" aria-label="Ticket TCK-4821, Refund not received">
  <form class="{b}__form" method="dialog">
    <div class="{b}__head"><h2 class="{b}__title">Refund not received</h2><span class="{b}__state"><span class="{b}__open">Open</span><span class="{b}__shut">Resolved</span></span>{_close(b)}</div>
    <div class="{b}__body">
      <p class="{b}__meta">TCK-4821 · Northwind Traders · Opened 2 days ago</p>
      <div class="{b}__msg"><p class="{b}__who">Dana Whitfield</p><p class="{b}__line">The refund for INV-2038 still hasn't reached our account.</p></div>
      <div class="{b}__msg {b}__msg--us"><p class="{b}__who">You</p><p class="{b}__line">It was sent on Monday; the bank reference is RF-55120. It can take up to 3 working days.</p></div>
    </div>
    <div class="{b}__foot"><label class="{b}__resolve"><input class="{b}__check" type="checkbox"><span class="{b}__face"><span class="{b}__icon">{_svg("check", 16)}</span>Mark as resolved</span></label></div>
  </form>
</dialog>'''
    on = f".{b}:has(.{b}__check:checked)"
    css = f'''{_drawer_base(b)}
.{b}__state {{ display: inline-grid; flex: none; font-size: 12px; font-weight: 600; }}
.{b}__state > span {{ grid-area: 1 / 1; padding: 2px 8px; border-radius: 999px; transition: opacity .2s, scale .35s {SPRING}, visibility .2s; }}
.{b}__open {{ background: color-mix(in srgb, var(--warning, #b54708) 12%, var(--bg, #fff)); color: color-mix(in srgb, var(--warning, #b54708) 80%, var(--fg, #111318)); }}
.{b}__shut {{ background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: color-mix(in srgb, var(--success, #067647) 80%, var(--fg, #111318)); opacity: 0; scale: .6; visibility: hidden; }}
{on} .{b}__open {{ opacity: 0; scale: .6; visibility: hidden; }}
{on} .{b}__shut {{ opacity: 1; scale: 1; visibility: visible; }}
.{b}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__msg {{ max-width: 85%; padding: 10px 12px; border-radius: 12px; background: var(--bg-2, #f4f5f7); }}
.{b}__msg--us {{ justify-self: end; background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--bg, #fff)); }}
.{b}__who {{ margin: 0 0 2px; font-size: 12px; font-weight: 600; }}
.{b}__line {{ margin: 0; }}
.{b}__resolve {{ position: relative; display: inline-flex; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b, "__check")}
.{b}__face {{ display: inline-flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 14px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; font-weight: 500; white-space: nowrap; transition: background-color .15s, border-color .15s, color .15s; }}
.{b}__resolve:hover .{b}__face {{ background: var(--bg-2, #f4f5f7); }}
.{b}__icon {{ position: relative; display: grid; place-items: center; width: 20px; height: 20px; box-sizing: border-box; border: 2px solid var(--muted, #666e7b); border-radius: 50%; color: transparent; transition: background-color .2s, border-color .2s, color .2s; }}
.{b}__icon svg {{ width: 12px; height: 12px; stroke-width: 3; }}
.{b}__icon::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__check:checked + .{b}__face {{ border-color: var(--success, #067647); color: var(--success, #067647); }}
.{b}__check:checked + .{b}__face .{b}__icon {{ border-color: var(--success, #067647); background: var(--success, #067647); color: var(--bg, #fff); animation: {b}-pop .4s {EASE}; }}
.{b}__check:checked + .{b}__face .{b}__icon::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__check:focus-visible + .{b}__face {{ {RING} }}
.{b}__check:disabled + .{b}__face {{ opacity: .45; cursor: not-allowed; }}
@keyframes {b}-pop {{ 0% {{ scale: .7; }} 55% {{ scale: 1.2; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(20, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__check:checked + .{b}__face .{b}__icon, .{b}__check:checked + .{b}__face .{b}__icon::after {{ animation: none; }} .{b}__state > span, .{b}__face, .{b}__icon {{ transition: none; }} }}'''
    return dict(id="burst-resolve", name="Burst resolve", family="Creative", tags=["motion", "playful", "support", "sparks"], html=html, css=css, wide=True,
                note="Marking the ticket resolved fills the tick with a small green burst and the status pill springs from Open to Resolved. Resolve is a native checkbox, so it can be undone; the burst plays only when it's switched on.")


# ------------------------------------------------------------------ tooltips

def _tip_base(b, bridge="::before"):  # FG-13: the bridge covers the gap so the pointer can move onto the bubble
    return f'''.{b} {{ position: relative; display: inline-flex; }}
.{b}__trigger {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-width: 36px; height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__trigger:focus-visible {{ {RING} }}
.{b}__trigger:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__bubble {{ position: absolute; left: 50%; z-index: 2; width: max-content; max-width: 240px; padding: 6px 10px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 12px; font-weight: 500; line-height: 1.4; text-align: center; translate: -50% 0; opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s; }}
.{b}:is(:hover, :focus-within) .{b}__bubble {{ opacity: 1; visibility: visible; }}
.{b}__bubble{bridge} {{ content: ""; position: absolute; inset: -14px; z-index: -1; }}'''


def _tip_water():
    b = "tip-water-drop"
    html = f'''<span class="{b}">
  <button class="{b}__trigger" type="button">{_svg("archive", 16)}Archive</button>
  <span class="{b}__bubble" data-ug="tip" role="tooltip">Moves it out of the inbox. Find it again under Archived.</span>
</span>'''
    css = f'''{_tip_base(b, "::after")}
.{b}__bubble {{ top: calc(100% + 12px); max-width: 220px; clip-path: circle(0 at 50% 0); transition: opacity .15s, visibility .15s, clip-path .15s ease-in; }}
.{b}__bubble::before {{ content: ""; position: absolute; bottom: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-bottom-color: var(--fg, #111318); }}
.{b}::after {{ content: ""; position: absolute; top: 100%; left: 50%; width: 7px; height: 7px; margin-left: -3.5px; border-radius: 0 50% 50% 50%; background: var(--fg, #111318); rotate: 45deg; opacity: 0; pointer-events: none; }}
.{b}:is(:hover, :focus-within) .{b}__bubble {{ clip-path: circle(150% at 50% 0); transition: opacity .1s .14s, visibility 0s, clip-path .38s .14s {EASE}; }}
.{b}:is(:hover, :focus-within)::after {{ animation: {b}-drip .2s cubic-bezier(.5, 0, .9, .5); }}
@keyframes {b}-drip {{ 0% {{ opacity: 0; translate: 0 -8px; }} 30% {{ opacity: 1; }} 100% {{ opacity: 1; translate: 0 8px; scale: 1.4 .6; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::after {{ display: none; }} .{b}__bubble, .{b}:is(:hover, :focus-within) .{b}__bubble {{ clip-path: none; transition: opacity .15s, visibility .15s; }} }}'''
    return dict(id="water-drop", name="Drip", family="Creative", tags=["motion", "playful", "below", "reveal"], html=html, css=css,
                note="Hover or focus Archive: a drop drips from the button and the tooltip spreads open from where it lands. 0.5s from drip to full, so keep it for a longer hint, not a one-word label.")


def _tip_jelly():
    b = "tip-jelly"
    html = f'''<span class="{b}">
  <button class="{b}__trigger" type="button" aria-label="Pin to sidebar">{_svg("pin", 16)}</button>
  <span class="{b}__bubble" data-ug="tip" role="tooltip">Pin to sidebar</span>
</span>'''
    css = f'''{_tip_base(b)}
.{b}__trigger {{ padding: 0; }}
.{b}__bubble {{ bottom: calc(100% + 10px); transform-origin: 50% calc(100% + 6px); }}
.{b}__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.{b}:is(:hover, :focus-within) .{b}__bubble {{ animation: {b}-pop .5s; }}
@keyframes {b}-pop {{ 0% {{ scale: .4; }} 30% {{ scale: 1.12 .9; }} 50% {{ scale: .94 1.06; }} 70% {{ scale: 1.03 .98; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:is(:hover, :focus-within) .{b}__bubble {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly bubble", family="Creative", tags=["motion", "playful", "icon-button", "spring"], html=html, css=css,
                note="For icon buttons: the label pops out of the arrow and wobbles into shape, which draws the eye to a name that was hidden. The tooltip repeats the button's aria-label, so tooltip.js leaves the name alone.")


def _tip_keys():
    b = "tip-pressed-keys"
    html = f'''<span class="{b}">
  <button class="{b}__trigger" type="button" aria-keyshortcuts="Meta+K Control+K">{_svg("search", 16)}Search</button>
  <span class="{b}__bubble" data-ug="tip" role="tooltip">Search everything<span class="{b}__keys" aria-hidden="true"><kbd class="{b}__key">⌘</kbd><kbd class="{b}__key">K</kbd></span><span class="{b}__sr">, shortcut Command K</span></span>
</span>'''
    css = f'''{_tip_base(b)}
.{b}__bubble {{ bottom: calc(100% + 10px); display: inline-flex; align-items: center; gap: 8px; padding: 6px 6px 6px 10px; }}
.{b}__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.{b}__keys {{ display: inline-flex; gap: 3px; }}
.{b}__key {{ display: inline-grid; place-items: center; min-width: 20px; height: 20px; box-sizing: border-box; padding: 0 5px; border-radius: 4px; background: color-mix(in srgb, var(--bg, #fff) 18%, var(--fg, #111318)); color: var(--bg, #fff); box-shadow: 0 2px 0 color-mix(in srgb, var(--bg, #fff) 8%, var(--fg, #111318)); font: 600 11px/1 ui-monospace, SFMono-Regular, Menlo, monospace; }}
.{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}:is(:hover, :focus-within) .{b}__key {{ animation: {b}-press .3s .2s {EASE} both; }}
.{b}:is(:hover, :focus-within) .{b}__key + .{b}__key {{ animation-delay: .34s; }}
@keyframes {b}-press {{ 0%, 100% {{ translate: 0 0; }} 45% {{ translate: 0 2px; box-shadow: 0 0 0 transparent; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:is(:hover, :focus-within) .{b}__key {{ animation: none; }} }}'''
    return dict(id="pressed-keys", name="Pressed keys", family="Creative", tags=["motion", "playful", "shortcut", "keyboard"], html=html, css=css,
                note="The shortcut keys in the tooltip press down one after the other as it appears, so the shortcut reads as a gesture to repeat. The keys are hidden from screen readers and spelled out instead, and the button carries aria-keyshortcuts.")


CREATIVE = {
    "datepicker": [_date_water(), _date_glide(), _date_flip()],
    "form": [_form_water(), _form_jelly(), _form_nudge()],
    "filter": [_filter_water(), _filter_jelly(), _filter_burst()],
    "inline": [_ie_water(), _ie_jelly(), _ie_roll()],
    "palette": [_pal_water(), _pal_jelly(), _pal_burst()],
    "modal": [_modal_jelly(), _modal_water(), _modal_burst()],
    "drawer": [_drawer_liquid(), _drawer_spring(), _drawer_burst()],
    "tooltip": [_tip_water(), _tip_jelly(), _tip_keys()],
}
for _items in CREATIVE.values():
    for _s in _items:
        _s["css"] = _flat(_s["css"])
