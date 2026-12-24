"""Creative set, flows group: loaders, empty states, code inputs, comments, description lists, permission matrices,
bulk action bars and top app bars. Same motifs and rules as styles/_creative.py (Water drop, Jelly, Burst, plus a few
of their own where those don't fit): plain HTML and CSS, motion only on a change of state or on arrival, and with
prefers-reduced-motion the end state shows at once. styles/_creative.py loads this file and merges CREATIVE."""


def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


def _sr(sel):
    return f"{sel} {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }}"


TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
FALL = "cubic-bezier(.5, 0, .9, .5)"


def _svg(paths, size=16, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


def _spark_dot(sel):
    return f"{sel} {{ content: \"\"; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}"


GREEN = "var(--success, #067647)"


# ------------------------------------------------------------------ loaders

def _loader_tank():
    b = "loader-water-tank"
    html = (f'<div class="{b}">\n  <span class="{b}__tank" role="progressbar" aria-label="Importing contacts" aria-valuenow="64" aria-valuemin="0" aria-valuemax="100" '
            f'aria-valuetext="64%, 3,210 of 5,000 contacts" style="--_v: 64"><span class="{b}__wave" aria-hidden="true"></span></span>\n'
            f'  <span class="{b}__text"><span class="{b}__label">Importing contacts</span><span class="{b}__value" aria-hidden="true">3,210 of 5,000 · 64%</span></span>\n</div>')
    css = f'''.{b} {{ --_v: 0; display: inline-flex; align-items: center; gap: 12px; max-width: 100%; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }}
.{b}__tank {{ position: relative; flex: none; width: 44px; height: 44px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; overflow: hidden; background: var(--bg, #fff); }}
.{b}__tank::before, .{b}__wave {{ content: ""; position: absolute; left: -50%; top: calc(100% - var(--_v) * 1%); width: 200%; height: 200%; border-radius: 42%; transition: top .6s {EASE}; }}
.{b}__tank::before {{ margin-top: -3px; background: color-mix(in srgb, var(--accent, #2f62e8) 35%, transparent); animation: {b}-turn 6s linear infinite reverse; }}
.{b}__wave {{ background: var(--accent, #2f62e8); animation: {b}-turn 4s linear infinite; }}
.{b}__text {{ display: grid; gap: 2px; min-width: 0; }}
.{b}__label {{ font-weight: 600; overflow-wrap: anywhere; }}
.{b}__value {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
@keyframes {b}-turn {{ to {{ rotate: 1turn; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__tank::before, .{b}__wave {{ animation: none; transition: none; }} }}'''
    return dict(id="water-tank", name="Water tank", family="Creative", tags=["motion", "playful", "progress", "liquid"], html=html, css=css,
                note="A round progress meter that fills like a tank, its surface turning slowly while the import runs. Set --_v and aria-valuenow together; under reduced motion the level stays and the surface holds still.")


def _loader_drop():
    b = "loader-drop-ripple"
    html = (f'<div class="{b}">\n  <span class="{b}__pool" role="progressbar" aria-label="Waiting for the bank to confirm"><span class="{b}__drop"></span></span>\n'
            f'  <span class="{b}__text"><span class="{b}__label" aria-hidden="true">Waiting for the bank to confirm</span><span class="{b}__hint">Usually under a minute</span></span>\n</div>')
    css = f'''.{b} {{ display: inline-flex; align-items: center; gap: 12px; max-width: 100%; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }}
.{b}__pool {{ position: relative; flex: none; width: 40px; height: 40px; }}
.{b}__pool::before, .{b}__pool::after {{ content: ""; position: absolute; left: 2px; right: 2px; bottom: 6px; height: 12px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; scale: .2; animation: {b}-ring 1.6s ease-out infinite; }}
.{b}__pool::after {{ animation-delay: .22s; }}
.{b}__drop {{ position: absolute; left: 50%; top: 4px; width: 9px; height: 9px; margin-left: -4.5px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); rotate: -45deg; opacity: 0; animation: {b}-fall 1.6s {FALL} infinite; }}
.{b}__text {{ display: grid; gap: 2px; min-width: 0; }}
.{b}__label {{ font-weight: 600; overflow-wrap: anywhere; }}
.{b}__hint {{ color: var(--muted, #666e7b); }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -6px; }} 10% {{ opacity: 1; }} 38% {{ opacity: 1; translate: 0 18px; scale: 1; }} 44%, 100% {{ opacity: 0; translate: 0 20px; scale: 1.6 .4; }} }}
@keyframes {b}-ring {{ 0%, 40% {{ opacity: 0; scale: .2; }} 44% {{ opacity: .9; }} 100% {{ opacity: 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ animation: none; opacity: 1; translate: 0 8px; }} .{b}__pool::before {{ animation: none; opacity: .6; scale: 1; }} .{b}__pool::after {{ animation: none; }} }}'''
    return dict(id="drop-ripple", name="Drop and ripple", family="Creative", tags=["motion", "playful", "indeterminate", "ripple"], html=html, css=css,
                note="A drop falls and rings out, again and again, for a wait with no known length. Use it for one calm wait on a page, such as a payment check; for many rows at once a plain spinner is quieter.")


def _loader_done():
    b = "loader-done-burst"

    def row(name, v, done):
        end = (f'<span class="{b}__end"><span class="{b}__check" aria-hidden="true">{TICK.format(b=b)}</span><span role="status">Uploaded</span></span>' if done
               else f'<span class="{b}__end" aria-hidden="true">{v}%</span>')
        return (f'  <div class="{b}__row{" " + b + "__row--done" if done else ""}"><span class="{b}__name">{name}</span>'
                f'<span class="{b}__track" role="progressbar" aria-label="Uploading {name}" aria-valuenow="{v}" aria-valuemin="0" aria-valuemax="100" style="--_v: {v}">'
                f'<span class="{b}__fill"></span></span>{end}</div>')
    html = f'<div class="{b}">\n{row("Q4-forecast.xlsx", 62, False)}\n{row("Q3-actuals.xlsx", 100, True)}\n</div>'
    css = f'''.{b} {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(56px, 1.3fr) max-content; gap: 12px; width: 100%; max-width: 420px; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }}
.{b}__row {{ display: grid; grid-column: 1 / -1; grid-template-columns: subgrid; align-items: center; }}
.{b}__name {{ overflow: hidden; font-weight: 500; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__track {{ position: relative; height: 6px; overflow: hidden; border-radius: 999px; background: var(--line, #e5e7eb); }}
.{b}__fill {{ position: absolute; inset: 0 auto 0 0; width: calc(var(--_v, 0) * 1%); border-radius: inherit; background: var(--accent, #2f62e8); transition: width .3s ease, background-color .2s; }}
.{b}__end {{ display: inline-flex; align-items: center; gap: 6px; color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
.{b}__row--done .{b}__fill {{ background: {GREEN}; }}
.{b}__row--done .{b}__end {{ color: {GREEN}; font-weight: 600; }}
.{b}__check {{ position: relative; display: grid; flex: none; place-items: center; width: 18px; height: 18px; border-radius: 50%; background: {GREEN}; color: var(--bg, #fff); animation: {b}-pop .45s {SPRING} both; }}
{_spark_dot(f".{b}__check::after")}
.{b}__check::after {{ animation: {b}-spark .55s .1s ease-out; }}
.{b}__tick {{ width: 12px; height: 12px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 0; animation: {b}-draw .25s .2s ease-out both; }}
@keyframes {b}-pop {{ from {{ scale: 0; }} to {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1=GREEN)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(16, c1=GREEN)}; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__fill {{ transition: none; }} .{b}__check, .{b}__check::after, .{b}__path {{ animation: none; }} }}'''
    return dict(id="done-burst", name="Finish burst", family="Creative", tags=["motion", "playful", "progress", "complete"], html=html, css=css,
                note="When a row reaches 100%, add __row--done: the bar turns green, a check springs in with a ring of sparks and \"Uploaded\" is announced. It marks the finish once, so a list of uploads stays calm while they run.")


# ------------------------------------------------------------------ empty states

def _empty_base(b):
    return f'''.{b} {{ display: flex; flex-direction: column; align-items: center; box-sizing: border-box; width: 100%; max-width: 420px; padding: 28px 24px; color: var(--fg, #111318); font-size: 13px; text-align: center; }}
.{b}__copy {{ display: flex; flex-direction: column; align-items: center; animation: {b}-rise .4s .3s {EASE} both; }}
.{b}__title {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 1.3; text-wrap: balance; }}
.{b}__help {{ max-width: 44ch; margin: 6px 0 0; color: var(--muted, #666e7b); line-height: 1.5; text-wrap: pretty; }}
.{b}__actions {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px 16px; margin-top: 18px; }}
.{b}__action {{ height: 36px; padding: 0 14px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__action:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{b}__action:active {{ translate: 0 1px; }}
.{b}__action:disabled, .{b}__action[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}
.{b}__link {{ border-radius: 4px; color: var(--accent, #2f62e8); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}
.{b}__link:hover {{ text-decoration-thickness: 2px; }}
.{b}__action:focus-visible, .{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 6px; }} }}'''


def _empty_copy(b, title, help_, actions):
    return f'  <div class="{b}__copy"><h3 class="{b}__title">{title}</h3><p class="{b}__help">{help_}</p>\n  <div class="{b}__actions">{actions}</div></div>'


def _empty_land():
    b = "empty-soft-landing"
    icon = _svg('<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 10v6M9 13h6"/>', 24)
    html = (f'<div class="{b}">\n  <span class="{b}__art" aria-hidden="true"><span class="{b}__tile">{icon}</span></span>\n'
            + _empty_copy(b, "No projects yet", "Projects keep the files, tasks and people for one piece of work together. Start one, or bring yours over from a spreadsheet.",
                          f'<button class="{b}__action" type="button">Create project</button><a class="{b}__link" href="#import">Import from CSV</a>') + "\n</div>")
    css = f'''{_empty_base(b)}
.{b}__art {{ position: relative; margin-bottom: 22px; }}
.{b}__art::after {{ content: ""; position: absolute; left: 10px; right: 10px; bottom: -12px; height: 6px; border-radius: 50%; background: color-mix(in srgb, var(--fg, #111318) 14%, transparent); animation: {b}-shadow .7s {EASE} both; }}
.{b}__tile {{ display: grid; place-items: center; width: 56px; height: 56px; border-radius: 16px; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--accent, #2f62e8); transform-origin: 50% 100%; animation: {b}-land .7s ease-out both; }}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -20px; }} 40% {{ opacity: 1; translate: 0 0; scale: 1; }} 55% {{ scale: 1.12 .86; }} 72% {{ scale: .96 1.05; }} 86% {{ scale: 1.02 .99; }} 100% {{ opacity: 1; scale: 1; }} }}
@keyframes {b}-shadow {{ 0% {{ opacity: 0; scale: .3; }} 40% {{ opacity: 1; scale: 1.1; }} 100% {{ opacity: 1; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__copy, .{b}__tile, .{b}__art::after {{ animation: none; }} .{b}__action:active {{ translate: none; }} }}'''
    return dict(id="soft-landing", name="Soft landing", family="Creative", tags=["motion", "playful", "first-run", "squash"], html=html, css=css,
                note="On a first visit the folder drops onto its shadow, squashes and settles, then the words rise in. It plays once when the empty state appears, so it greets new users without slowing anyone down.")


def _empty_water():
    b = "empty-still-water"
    html = (f'<div class="{b}">\n  <span class="{b}__pool" aria-hidden="true"><span class="{b}__drop"></span></span>\n'
            + _empty_copy(b, "You're all caught up", "New mentions, approvals and assignments will show up here. Anything urgent is also emailed to you.",
                          f'<a class="{b}__link" href="#settings">Notification settings</a>') + "\n</div>")
    css = f'''{_empty_base(b)}
.{b}__pool {{ position: relative; width: 112px; height: 28px; margin: 36px 0 20px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); }}
.{b}__pool::before, .{b}__pool::after {{ content: ""; position: absolute; inset: 4px 30px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; animation: {b}-ring .7s .58s ease-out both; }}
.{b}__pool::before {{ border-width: 1.5px; animation: {b}-settle .7s .4s ease-out both; }}
.{b}__drop {{ position: absolute; left: 50%; top: -30px; width: 10px; height: 10px; margin-left: -5px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); rotate: -45deg; opacity: 0; animation: {b}-fall .45s {FALL} both; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -12px; }} 25% {{ opacity: 1; }} 85% {{ opacity: 1; translate: 0 38px; scale: 1; }} 100% {{ opacity: 0; translate: 0 40px; scale: 1.6 .4; }} }}
@keyframes {b}-ring {{ 0% {{ opacity: .9; scale: .2; }} 100% {{ opacity: 0; scale: 1.9; }} }}
@keyframes {b}-settle {{ 0% {{ opacity: .9; scale: .2; }} 100% {{ opacity: .35; scale: 1.25; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__copy, .{b}__drop, .{b}__pool::after {{ animation: none; }} .{b}__pool::before {{ animation: none; opacity: .35; scale: 1.25; }} }}'''
    return dict(id="still-water", name="Still water", family="Creative", tags=["motion", "playful", "caught-up", "ripple"], html=html, css=css,
                note="One drop falls into a small pool and two ripples fade out, then everything is still: nothing left to do. Use it where an empty list is good news, such as notifications or an inbox.")


def _empty_burst():
    b = "empty-cleared"
    html = (f'<div class="{b}">\n  <span class="{b}__badge" aria-hidden="true">{TICK.format(b=b)}</span>\n'
            + _empty_copy(b, "Review queue cleared", "You've approved or declined all 14 expense reports from this week. New ones from your team will land here.",
                          f'<button class="{b}__action" type="button">View history</button>') + "\n</div>")
    css = f'''{_empty_base(b)}
.{b}__badge {{ position: relative; display: grid; place-items: center; width: 48px; height: 48px; margin-bottom: 18px; border-radius: 50%; background: {GREEN}; color: var(--bg, #fff); animation: {b}-pop .5s {SPRING} both; }}
{_spark_dot(f".{b}__badge::after")}
.{b}__badge::after {{ width: 6px; height: 6px; margin: -3px 0 0 -3px; animation: {b}-spark .6s .12s ease-out; }}
.{b}__tick {{ width: 26px; height: 26px; }}
.{b}__path {{ stroke-dasharray: 1; animation: {b}-draw .3s .25s ease-out both; }}
@keyframes {b}-pop {{ from {{ scale: 0; }} to {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1=GREEN)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(40, c1=GREEN)}; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__copy, .{b}__badge, .{b}__badge::after, .{b}__path {{ animation: none; }} .{b}__path {{ stroke-dashoffset: 0; }} .{b}__action:active {{ translate: none; }} }}'''
    return dict(id="cleared", name="Cleared", family="Creative", tags=["motion", "playful", "complete", "sparks"], html=html, css=css,
                note="The check springs up with a ring of sparks when someone empties a queue they were working through. Keep it for a finish people earned; a list that was simply never filled should get a plain empty state.")


# ------------------------------------------------------------------ code inputs

def _otp_base(b):
    return f'''.{b} {{ display: grid; gap: 8px; width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__wrap {{ display: grid; gap: 8px; }}
.{b}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; }}
.{b}__control {{ position: relative; display: flex; align-items: center; box-sizing: border-box; height: 52px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); transition: border-color .15s; }}
.{b}__control:hover {{ border-color: var(--fg, #111318); }}
.{b}__control:has(.{b}__field:focus-visible) {{ border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__field {{ position: relative; box-sizing: border-box; width: 100%; min-width: 0; height: 100%; margin: 0; padding: 0 16px; border: 0; background: transparent; box-shadow: none; color: var(--fg, #111318); font: 600 22px/1 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; letter-spacing: .4em; font-variant-numeric: tabular-nums; caret-color: var(--accent, #2f62e8); }}
.{b}__field:focus-visible {{ outline: none; }}
.{b}__field:disabled {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
.{b}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}
.{b}__msg svg {{ flex: none; margin-top: 2px; }}'''


def _otp_field(b, extra):
    return (f'<input class="{b}__field" name="code" type="text" inputmode="numeric" autocomplete="one-time-code" spellcheck="false" dir="ltr" '
            f'data-length="6"{extra}>')


def _otp_water():
    b = "otp-water-fill"
    field = _otp_field(b, ' aria-labelledby="{b}-label" aria-describedby="{b}-msg" pattern="[0-9]{{6}}" required value="4829"'.format(b=b))
    html = (f'<div class="{b}" data-ug="code">\n  <label class="{b}__wrap"><span class="{b}__label" id="{b}-label">Verification code</span>\n'
            f'  <span class="{b}__control"><span class="{b}__drop" aria-hidden="true"></span>{field}'
            f'<span class="{b}__done" aria-hidden="true">{TICK.format(b=b)}</span></span>\n'
            f'  <span class="{b}__msg" id="{b}-msg">Enter the 6-digit code from your authenticator app.</span></label>\n</div>')
    css = f'''{_otp_base(b)}
.{b}__field {{ background: repeating-linear-gradient(90deg, var(--line, #e5e7eb) 0 1ch, transparent 0 calc(1ch + .4em)) 16px calc(100% - 11px) / calc(6 * (1ch + .4em)) 2px no-repeat; }}
.{b}__control::before {{ content: ""; position: absolute; inset: 0; border-radius: 8.5px; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); clip-path: inset(100% 0 0 0); transition: clip-path .15s ease-in; }}
.{b}__control::after {{ content: ""; position: absolute; inset: -1.5px; border: 2px solid var(--accent, #2f62e8); border-radius: 10px; opacity: 0; pointer-events: none; }}
.{b}__drop {{ position: absolute; right: 48px; top: -14px; width: 8px; height: 8px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); rotate: -45deg; opacity: 0; pointer-events: none; }}
.{b}__done {{ position: relative; display: grid; flex: none; margin-inline-end: 14px; color: var(--accent, #2f62e8); scale: 0; transition: scale .15s; }}
.{b}__tick {{ width: 18px; height: 18px; }}
.{b}__control:has(.{b}__field:valid) {{ border-color: var(--accent, #2f62e8); }}
.{b}__control:has(.{b}__field:valid)::before {{ clip-path: inset(0 0 0 0); transition: clip-path .5s .22s {EASE}; }}
.{b}__control:has(.{b}__field:valid)::after {{ animation: {b}-ripple .55s .3s ease-out; }}
.{b}__control:has(.{b}__field:valid) .{b}__drop {{ animation: {b}-fall .3s {FALL}; }}
.{b}__control:has(.{b}__field:valid) .{b}__done {{ scale: 1; transition: scale .4s .5s {SPRING}; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -10px; }} 30% {{ opacity: 1; }} 90% {{ opacity: 1; translate: 0 26px; scale: 1; }} 100% {{ opacity: 0; translate: 0 28px; scale: 1.6 .4; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.06 1.3; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__control, .{b}__control::before, .{b}__done, .{b}__control:has(.{b}__field:valid)::before, .{b}__control:has(.{b}__field:valid) .{b}__done {{ transition: none; }} .{b}__control:has(.{b}__field:valid)::after {{ animation: none; }} }}'''
    return dict(id="water-fill", name="Fill on complete", family="Creative", tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="When the sixth digit lands, a drop falls in and the field fills from the bottom with a ripple and a check, so people see the code is complete before they verify. It keys off pattern and :valid, so it needs no script; code.js still cleans pasted codes.")


def _otp_jelly():
    b = "otp-jelly-shake"
    field = _otp_field(b, f' aria-labelledby="{b}-label" aria-describedby="{b}-msg" aria-invalid="true" value="481920"')
    alert = _svg('<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5"/><path d="M12 16h.01"/>', 14)
    html = (f'<div class="{b}" data-ug="code">\n  <label class="{b}__wrap"><span class="{b}__label" id="{b}-label">Verification code</span>\n'
            f'  <span class="{b}__control">{field}</span>\n'
            f'  <span class="{b}__msg" id="{b}-msg">{alert}That code didn&#x27;t match. Codes expire after 10 minutes, so use the newest email.</span></label>\n'
            f'  <button class="{b}__resend" type="button">Send a new code</button>\n</div>')
    css = f'''{_otp_base(b)}
.{b}__control:has(.{b}__field[aria-invalid="true"]) {{ border-color: var(--danger, #b42318); animation: {b}-shake .5s {EASE}; }}
.{b}__wrap:has(.{b}__field[aria-invalid="true"]) .{b}__msg {{ color: var(--danger, #b42318); font-weight: 500; }}
.{b}__resend {{ justify-self: start; min-height: 32px; margin: 0 -4px; padding: 0 4px; border: 0; border-radius: 4px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
.{b}__resend:hover {{ text-decoration-thickness: 2px; }}
.{b}__resend:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__resend:disabled, .{b}__resend[aria-disabled="true"] {{ color: var(--muted, #666e7b); text-decoration: none; cursor: not-allowed; }}
@keyframes {b}-shake {{ 0%, 100% {{ translate: 0; scale: 1; }} 15% {{ translate: -7px 0; scale: 1.03 .95; }} 35% {{ translate: 6px 0; scale: .98 1.03; }} 55% {{ translate: -4px 0; scale: 1.01 .99; }} 75% {{ translate: 2px 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__control {{ transition: none; }} .{b}__control:has(.{b}__field[aria-invalid="true"]) {{ animation: none; }} }}'''
    return dict(id="jelly-shake", name="Jelly shake", family="Creative", tags=["motion", "playful", "error", "squash"], html=html, css=css,
                note="A wrong code makes the field squash and shake its head once, with the reason in words underneath. It replays each time your code sets aria-invalid=\"true\" again; code.js clears it as soon as the code changes.")


def _otp_burst():
    b = "otp-verified"
    field = _otp_field(b, f' aria-labelledby="{b}-label" aria-describedby="{b}-msg" readonly value="481920"')
    html = (f'<div class="{b} {b}--success" data-ug="code">\n  <label class="{b}__wrap"><span class="{b}__label" id="{b}-label">Verification code</span>\n'
            f'  <span class="{b}__control">{field}<span class="{b}__ok" aria-hidden="true">{TICK.format(b=b)}</span></span></label>\n'
            f'  <p class="{b}__msg" id="{b}-msg" role="status">Verified. Signing you in…</p>\n</div>')
    css = f'''{_otp_base(b)}
.{b}__field[readonly] {{ cursor: default; }}
.{b}--success .{b}__control {{ border-color: {GREEN}; }}
.{b}--success .{b}__msg {{ color: {GREEN}; font-weight: 500; }}
.{b}__ok {{ position: relative; display: grid; flex: none; place-items: center; width: 24px; height: 24px; margin-inline-end: 14px; border-radius: 50%; background: {GREEN}; color: var(--bg, #fff); scale: 0; }}
.{b}--success .{b}__ok {{ scale: 1; animation: {b}-pop .45s {SPRING}; }}
{_spark_dot(f".{b}__ok::after")}
.{b}--success .{b}__ok::after {{ animation: {b}-spark .55s .08s ease-out; }}
.{b}__tick {{ width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}--success .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s .2s ease-out; }}
@keyframes {b}-pop {{ from {{ scale: 0; }} to {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1=GREEN)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(22, c1=GREEN)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__control {{ transition: none; }} .{b}--success .{b}__ok, .{b}--success .{b}__ok::after {{ animation: none; }} .{b}--success .{b}__path {{ transition: none; }} }}'''
    return dict(id="verified", name="Verified burst", family="Creative", tags=["motion", "playful", "success", "sparks"], html=html, css=css,
                note="Add --success once the server accepts the code: the edge turns green, a check pops with sparks and the status line says what happens next. Make the field readonly then, so a second Enter can't send it twice.")


# ------------------------------------------------------------------ comments

def _cmt_base(b):
    return f'''.{b} {{ display: grid; gap: 8px; width: 100%; max-width: 460px; color: var(--fg, #111318); font-size: 14px; line-height: 1.5; }}
.{b}__list {{ display: grid; gap: 4px; margin: 0; padding: 0; list-style: none; }}
.{b}__comment {{ position: relative; isolation: isolate; display: grid; grid-template-columns: 32px minmax(0, 1fr); gap: 10px; padding: 10px 12px; border-radius: 10px; }}
.{b}__avatar {{ display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); color: var(--fg, #111318); font-size: 12px; font-weight: 600; }}
.{b}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__name {{ color: var(--fg, #111318); font-weight: 600; }}
.{b}__body {{ margin: 2px 0 0; overflow-wrap: anywhere; transition: color .2s; }}'''


def _comment(b, ini, name, when, dt, body, tag="", cls="", el="li", after=""):
    return (f'<{el} class="{b}__comment{cls}"><span class="{b}__avatar" aria-hidden="true">{ini}</span><div class="{b}__main">'
            f'<p class="{b}__meta"><b class="{b}__name">{name}</b> · <time datetime="{dt}">{when}</time>{tag}</p><p class="{b}__body">{body}</p>{after}</div></{el}>')


def _cmt_new():
    b = "cmt-new-arrival"
    html = (f'<section class="{b}" aria-label="Comments">\n  <ol class="{b}__list">\n    '
            + _comment(b, "PN", "Priya Nair", "2 h ago", "2026-12-11T09:40", "Northwind was billed for 48 pallets on line 3, but only 40 arrived. Can someone check the signed delivery note?")
            + "\n    " + _comment(b, "ML", "Marcus Lee", "just now", "2026-12-11T11:42", "The note from Acme says 40. I'll raise a credit note for the other 8 today.",
                                 tag=f' <span class="{b}__tag">New</span>', cls=f" {b}__comment--new")
            + f'\n  </ol>\n  <p class="{b}__sr" role="status">New comment from Marcus Lee</p>\n</section>')
    css = f'''{_cmt_base(b)}
.{b}__comment--new {{ animation: {b}-in .45s {EASE} both; }}
.{b}__comment--new::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); animation: {b}-fade .6s 1.4s ease-in both; }}
.{b}__comment--new::after {{ content: ""; position: absolute; inset: 10px auto 10px 0; width: 3px; border-radius: 2px; background: var(--accent, #2f62e8); transform-origin: 50% 0; animation: {b}-bar .4s .2s {EASE} both; }}
.{b}__tag {{ display: inline-block; margin-inline-start: 6px; padding: 0 6px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 11px; font-weight: 600; line-height: 18px; animation: {b}-pop .4s .3s {SPRING} both; }}
{_sr(f".{b}__sr")}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 10px; }} }}
@keyframes {b}-fade {{ to {{ opacity: 0; }} }}
@keyframes {b}-bar {{ from {{ scale: 1 0; }} }}
@keyframes {b}-pop {{ from {{ scale: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__comment--new, .{b}__comment--new::after, .{b}__tag {{ animation: none; }} .{b}__comment--new::before {{ animation: none; opacity: 0; }} }}'''
    return dict(id="new-arrival", name="New arrival", family="Creative", tags=["motion", "playful", "live", "slide"], html=html, css=css,
                note="A comment that arrives while the thread is open slides up into place, keeps a soft tint for a moment and leaves an accent bar and a New tag behind. Announce it from the status line, never by moving focus.")


def _cmt_react():
    b = "cmt-reaction-burst"

    def react(emoji, word, n, on):
        return (f'<label class="{b}__react"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__emoji" aria-hidden="true">{emoji}</span>'
                f'<span class="{b}__sr">{word}, </span><span class="{b}__n">{n}</span><span class="{b}__n {b}__n--on">{n + 1}</span></label>')
    reacts = f'<div class="{b}__reactions" role="group" aria-label="Reactions">{react("👍", "Thumbs up", 4, False)}{react("🎉", "Celebrate", 1, True)}</div>'
    html = (f'<section class="{b}" aria-label="Comments">\n  <ul class="{b}__list">\n    '
            + _comment(b, "DO", "Dana Okafor", "20 min ago", "2026-12-11T11:20", "Credit note CN-0457 is approved and sent to Northwind. Closing this out.", after="\n    " + reacts)
            + "\n  </ul>\n</section>")
    css = f'''{_cmt_base(b)}
.{b}__reactions {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}
.{b}__react {{ position: relative; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; height: 30px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); font-size: 13px; font-variant-numeric: tabular-nums; cursor: pointer; user-select: none; transition: background-color .15s, border-color .15s; -webkit-tap-highlight-color: transparent; }}
{_hide(b)}
{_sr(f".{b}__sr")}
.{b}__react:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__react:has(:checked) {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); font-weight: 600; }}
.{b}__react:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__react:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
.{b}__emoji {{ position: relative; display: inline-block; font-size: 15px; line-height: 1; }}
{_spark_dot(f".{b}__emoji::after")}
.{b}__n {{ display: inline-block; }}
.{b}__n--on {{ display: none; }}
.{b}__react:has(:checked) .{b}__n {{ display: none; }}
.{b}__react:has(:checked) .{b}__n--on {{ display: inline-block; animation: {b}-roll .3s {EASE}; }}
.{b}__react:has(:checked) .{b}__emoji {{ animation: {b}-pop .45s {SPRING}; }}
.{b}__react:has(:checked) .{b}__emoji::after {{ animation: {b}-spark .5s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: .5; }} 100% {{ scale: 1; }} }}
@keyframes {b}-roll {{ from {{ opacity: 0; translate: 0 70%; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(18)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__react {{ transition: none; }} .{b}__react:has(:checked) .{b}__n--on, .{b}__react:has(:checked) .{b}__emoji, .{b}__react:has(:checked) .{b}__emoji::after {{ animation: none; }} }}'''
    return dict(id="reaction-burst", name="Reaction burst", family="Creative", tags=["motion", "playful", "reactions", "sparks"], html=html, css=css,
                note="Each reaction is a native checkbox: adding yours pops the emoji with sparks and rolls the count up by one; taking it back is quiet. Your code saves the reaction and sends back the real counts.")


def _cmt_resolve():
    b = "cmt-jelly-resolve"
    foot = (f'<div class="{b}__foot"><span class="{b}__swap"><span class="{b}__info">2 replies · last 4 h ago</span>'
            f'<span class="{b}__info {b}__info--done">Resolved by you just now</span></span>'
            f'<label class="{b}__resolve"><input class="{b}__input" type="checkbox"><span class="{b}__box" aria-hidden="true">{TICK.format(b=b)}</span>Resolved</label></div>')
    html = (f'<article class="{b}" aria-label="Thread on invoice line 3">\n  '
            + _comment(b, "PN", "Priya Nair", "5 h ago", "2026-12-11T09:40", "Line 3 bills 48 pallets but the delivery note says 40. Marcus, can you confirm before I issue the credit note?", el="div")
            + f"\n  {foot}\n</article>")
    css = f'''{_cmt_base(b)}
.{b} {{ box-sizing: border-box; padding: 6px 6px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
.{b}__foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; padding: 0 6px 0 54px; }}
.{b}__swap {{ display: grid; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__info {{ grid-area: 1 / 1; transition: opacity .2s, translate .2s, visibility 0s; }}
.{b}__info--done {{ visibility: hidden; opacity: 0; translate: 0 4px; color: {GREEN}; font-weight: 500; }}
.{b}__resolve {{ display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; height: 32px; padding: 0 12px 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; font-size: 13px; font-weight: 500; cursor: pointer; user-select: none; }}
.{b}__resolve:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__resolve:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__resolve:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
{_hide(b)}
.{b}__box {{ display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; color: var(--bg, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__tick {{ width: 11px; height: 11px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}:has(.{b}__input:checked) {{ animation: {b}-squash .5s; }}
.{b}:has(.{b}__input:checked) .{b}__body {{ color: var(--muted, #666e7b); }}
.{b}:has(.{b}__input:checked) .{b}__info {{ visibility: hidden; opacity: 0; translate: 0 -4px; }}
.{b}:has(.{b}__input:checked) .{b}__info--done {{ visibility: visible; opacity: 1; translate: 0 0; transition: opacity .25s .15s, translate .4s .15s {SPRING}, visibility 0s .15s; }}
.{b}__input:checked + .{b}__box {{ border-color: {GREEN}; background: {GREEN}; animation: {b}-wobble .55s; }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .1s ease-out; }}
@keyframes {b}-squash {{ 0%, 100% {{ scale: 1; }} 25% {{ scale: 1.012 .97; }} 50% {{ scale: .996 1.01; }} 75% {{ scale: 1.002 .998; }} }}
@keyframes {b}-wobble {{ 0%, 100% {{ scale: 1; }} 25% {{ scale: 1.3 .75; }} 45% {{ scale: .85 1.15; }} 65% {{ scale: 1.08 .94; }} 85% {{ scale: .98 1.02; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:has(.{b}__input:checked), .{b}__input:checked + .{b}__box {{ animation: none; }} .{b}__body, .{b}__info, .{b}__box, .{b}:has(.{b}__input:checked) .{b}__info--done, .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} }}'''
    return dict(id="jelly-resolve", name="Jelly resolve", family="Creative", tags=["motion", "playful", "resolve", "squash"], html=html, css=css,
                note="Ticking Resolved squashes the card like it's being tucked away, the body greys and the reply count turns into who resolved it. It's a native checkbox named Resolved, so its state is read as checked or not.")


# ------------------------------------------------------------------ description lists

def _desc_base(b):
    return f'''.{b} {{ container-type: inline-size; width: 100%; max-width: 440px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__title {{ margin: 0 0 8px; font-size: 15px; font-weight: 600; }}
.{b}__list {{ display: grid; isolation: isolate; margin: 0; }}
.{b}__pair {{ position: relative; display: grid; grid-template-columns: minmax(0, 9.5em) minmax(0, 1fr); gap: 2px 16px; padding: 10px 0; border-top: 1px solid var(--line, #e5e7eb); }}
.{b}__term {{ color: var(--muted, #666e7b); }}
.{b}__value {{ min-width: 0; margin: 0; overflow-wrap: anywhere; }}
.{b}__mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; }}
@container (max-width: 300px) {{ .{b}__pair {{ grid-template-columns: minmax(0, 1fr); }} }}'''


def _pair(b, term, value, cls="", style=""):
    return f'<div class="{b}__pair{cls}"{style}><dt class="{b}__term">{term}</dt><dd class="{b}__value">{value}</dd></div>'


def _desc_fresh():
    b = "desc-fresh-value"
    pairs = [_pair(b, "Plan", f'Enterprise, billed annually<span class="{b}__when">Updated just now</span>', f" {b}__pair--updated"),
             _pair(b, "Seats", "48 of 50"), _pair(b, "Renews", '<time datetime="2027-03-12">12 Mar 2027</time>'), _pair(b, "Billing contact", "Dana Okafor")]
    html = (f'<section class="{b}" aria-label="Subscription">\n  <h3 class="{b}__title">Subscription</h3>\n  <dl class="{b}__list">\n    '
            + "\n    ".join(pairs) + f'\n  </dl>\n  <p class="{b}__status" role="status">Plan changed to Enterprise</p>\n</section>')
    css = f'''{_desc_base(b)}
.{b}__pair {{ padding-inline: 8px; }}
.{b}__pair--updated::before {{ content: ""; position: absolute; inset: 1px 0 0; z-index: -1; border-radius: 6px; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); clip-path: circle(0 at 0 50%); animation: {b}-spread .5s {EASE} forwards, {b}-fade .6s 1.3s ease-in forwards; }}
.{b}__when {{ display: block; color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; animation: {b}-rise .35s .35s {EASE} both; }}
{_sr(f".{b}__status")}
@keyframes {b}-spread {{ to {{ clip-path: circle(150% at 0 50%); }} }}
@keyframes {b}-fade {{ to {{ opacity: 0; }} }}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 4px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pair--updated::before, .{b}__when {{ animation: none; }} }}'''
    return dict(id="fresh-value", name="Fresh value", family="Creative", tags=["motion", "playful", "update", "fill"], html=html, css=css,
                note="When someone else changes a value while the page is open, a tint pours across its row from the start and drains away, leaving \"Updated just now\" underneath. Add __pair--updated as the change arrives and write it into the status line.")


def _desc_reveal():
    b = "desc-jelly-reveal"
    eye = _svg('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>', 16)
    secret = (f'<span class="{b}__secret"><span class="{b}__mask"><span aria-hidden="true">•••• •••• •••• 7f3a</span><span class="{b}__sr">Hidden, ends in 7f3a</span></span>'
              f'<span class="{b}__key {b}__mono">nw_prod_8KQ2xT9mVb41Lr7f3a</span></span>'
              f'<label class="{b}__show"><input class="{b}__input" type="checkbox">{eye}Show<span class="{b}__sr"> API key</span></label>')
    pairs = [_pair(b, "Workspace ID", f'<span class="{b}__mono">ws_20418</span>'), _pair(b, "Region", "EU (Frankfurt)"), _pair(b, "API key", secret, f" {b}__pair--secret")]
    html = (f'<section class="{b}" aria-label="API access">\n  <h3 class="{b}__title">API access</h3>\n  <dl class="{b}__list">\n    '
            + "\n    ".join(pairs) + "\n  </dl>\n</section>")
    css = f'''{_desc_base(b)}
.{b}__pair--secret .{b}__value {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
.{b}__secret {{ display: grid; min-width: 0; }}
.{b}__mask, .{b}__key {{ grid-area: 1 / 1; min-width: 0; transform-origin: 0 50%; }}
.{b}__mask {{ color: var(--muted, #666e7b); letter-spacing: .08em; transition: scale .15s, visibility 0s .15s; }}
.{b}__key {{ visibility: hidden; user-select: all; }}
.{b}__show {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; height: 32px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); font-size: 13px; font-weight: 500; cursor: pointer; user-select: none; }}
.{b}__show:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__show:has(:checked) {{ border-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }}
.{b}__show:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__show:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
{_hide(b)}
{_sr(f".{b}__sr")}
.{b}__value:has(:checked) .{b}__mask {{ visibility: hidden; scale: 1 0; }}
.{b}__value:has(:checked) .{b}__key {{ visibility: visible; animation: {b}-jelly .55s .1s both; }}
@keyframes {b}-jelly {{ 0% {{ opacity: 0; scale: .7 1.4; translate: 0 4px; }} 45% {{ opacity: 1; scale: 1.05 .9; translate: 0 0; }} 70% {{ scale: .98 1.04; }} 100% {{ opacity: 1; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__mask {{ transition: none; }} .{b}__value:has(:checked) .{b}__key {{ animation: none; }} }}'''
    return dict(id="jelly-reveal", name="Jelly reveal", family="Creative", tags=["motion", "playful", "secret", "spring"], html=html, css=css,
                note="Show is a native checkbox: the dots squash flat and the key springs up in their place, in the same width, so nothing shifts. In a product fetch the key when Show is ticked rather than shipping it hidden in the page.")


def _desc_stagger():
    b = "desc-stagger"
    rows = [("Customer", "Northwind Traders"), ("Site", "Unit 4, Harbour Road depot"), ("Technician", "Marcus Lee"),
            ("Scheduled", '<time datetime="2026-12-15T08:00">Tue 15 Dec, 08:00–10:00</time>'), ("Priority", f'<span class="{b}__badge">High</span>'), ("SLA", "Respond within 4 h")]
    pairs = [_pair(b, t, v, style=f' style="--_i: {i + 1}"') for i, (t, v) in enumerate(rows)]
    html = (f'<section class="{b}" aria-label="Work order WO-1182">\n  <h3 class="{b}__title">Work order WO-1182</h3>\n  <dl class="{b}__list">\n    '
            + "\n    ".join(pairs) + "\n  </dl>\n</section>")
    css = f'''{_desc_base(b)}
.{b}__title, .{b}__pair {{ animation: {b}-rise .35s {EASE} both; animation-delay: calc(var(--_i, 0) * 45ms); }}
.{b}__badge {{ display: inline-block; padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--warning, #b54708) 12%, var(--bg, #fff)); color: var(--warning, #b54708); font-size: 12px; font-weight: 600; line-height: 20px; }}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 6px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__title, .{b}__pair {{ animation: none; }} }}'''
    return dict(id="stagger", name="Staggered arrival", family="Creative", tags=["motion", "playful", "panel", "stagger"], html=html, css=css,
                note="When a record panel opens, its rows rise in one after another, 45ms apart, so the eye reads them top to bottom. The whole cascade is under half a second; set --_i on each row in order.")


# ------------------------------------------------------------------ permission matrices

ROLES = [("admin", "Admin"), ("member", "Member"), ("guest", "Guest")]
PERMS = [("view", "View", "", None), ("edit", "Edit", "Needs View", "view"), ("approve", "Approve", "Needs View", "view")]
GRANTED = {("admin", "view"), ("admin", "edit"), ("admin", "approve"), ("member", "view"), ("member", "edit")}


def _perm_table(b, inner="", js=False):
    head = "".join(f'<th class="{b}__role" scope="col">{n}</th>' for _, n in ROLES)
    rows = []
    for pid, pname, needs, need in PERMS:
        cells = ""
        for rid, rname in ROLES:
            attrs = f' data-role="{rid}" data-perm="{pid}"' + (f' data-needs="{need}"' if need else "") if js else ""
            on = " checked" if (rid, pid) in GRANTED else ""
            cells += (f'<td class="{b}__cell"><label class="{b}__hit"><input class="{b}__input" type="checkbox" aria-label="{rname} can {pname.lower()} invoices"{attrs}{on}>'
                      f'<span class="{b}__box" aria-hidden="true">{inner}{TICK.format(b=b)}</span></label></td>')
        note = f'<span class="{b}__needs">{needs}</span>' if needs else ""
        rows.append(f'      <tr class="{b}__row"><th class="{b}__perm" scope="row"><span class="{b}__name">{pname}</span>{note}</th>{cells}</tr>')
    return (f'  <table class="{b}__table">\n    <caption class="{b}__caption">Invoices</caption>\n'
            f'    <thead><tr><th class="{b}__corner" scope="col">Permission</th>{head}</tr></thead>\n    <tbody>\n' + "\n".join(rows) + "\n    </tbody>\n  </table>")


def _perm_base(b):
    return f'''.{b} {{ width: 100%; max-width: 420px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__table {{ width: 100%; border-collapse: collapse; }}
.{b}__caption {{ padding-bottom: 8px; font-size: 15px; font-weight: 600; text-align: start; }}
.{b}__corner, .{b}__role {{ padding: 0 4px 8px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; }}
.{b}__corner {{ padding-inline-start: 0; text-align: start; }}
.{b}__row {{ border-top: 1px solid var(--line, #e5e7eb); }}
.{b}__perm {{ padding: 8px 12px 8px 0; font-weight: 500; text-align: start; }}
.{b}__needs {{ display: block; color: var(--muted, #666e7b); font-size: 12px; font-weight: 400; line-height: 16px; }}
.{b}__cell {{ padding: 0; text-align: center; }}
.{b}__hit {{ position: relative; display: grid; place-items: center; min-height: 44px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__hit:has(:disabled) {{ cursor: not-allowed; }}
{_hide(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 20px; height: 20px; border: 2px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__tick {{ position: relative; width: 13px; height: 13px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}__hit:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:focus-visible + .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}'''


def _perm_water():
    b = "perm-water-cells"
    drop = f'<span class="{b}__drop"></span>'
    html = f'<div class="{b}">\n{_perm_table(b, inner=drop)}\n</div>'
    css = f'''{_perm_base(b)}
.{b}__box::before {{ content: ""; position: absolute; inset: -2px; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .15s ease-in; }}
.{b}__hit::before {{ content: ""; position: absolute; inset: 3px; border-radius: 8px; background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); opacity: 0; scale: .3; transition: opacity .15s, scale .15s; }}
.{b}__drop {{ position: absolute; left: 50%; top: 50%; width: 7px; height: 7px; margin: -3.5px 0 0 -3.5px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); rotate: -45deg; opacity: 0; pointer-events: none; }}
.{b}__input:checked + .{b}__box::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .32s .26s {EASE}; }}
.{b}__input:checked + .{b}__box .{b}__drop {{ animation: {b}-fall .3s {FALL}; }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .44s ease-out; }}
.{b}__hit:has(:checked)::before {{ opacity: 1; scale: 1; transition: opacity .3s .26s, scale .45s .26s {EASE}; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -20px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__box, .{b}__box::before, .{b}__hit::before, .{b}__path, .{b}__input:checked + .{b}__box::before, .{b}__input:checked + .{b}__box .{b}__path, .{b}__hit:has(:checked)::before {{ transition: none; }} }}'''
    return dict(id="water-cells", name="Water drop cells", family="Creative", wide=True, tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="Granting access drops colour into the box and spreads a faint tint across the cell, so who can do what reads as one shaded area at a glance. Each cell is a native checkbox named with its role and permission.")


def _perm_linked():
    b = "perm-linked"
    attrs = ('data-ug="permissions" novalidate data-one="1 unsaved change" data-many="{n} unsaved changes" data-added="Added" '
             'data-removed="Removed" data-why="{perm} needs it"')
    html = (f'<form class="{b}" aria-label="Invoice permissions" {attrs}>\n{_perm_table(b, js=True)}\n'
            f'  <div class="{b}__bar"><p class="{b}__status" role="status"></p><button class="{b}__btn" type="reset">Discard</button></div>\n</form>')
    css = f'''{_perm_base(b)}
.{b}__input:checked + .{b}__box {{ background: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .18s .08s ease-out; }}
.{b}__input[data-by]:checked + .{b}__box {{ animation: {b}-jelly .6s .15s; }}
.{b}__input[data-by]:checked + .{b}__box::after {{ content: ""; position: absolute; inset: -7px; border: 2px dashed var(--accent, #2f62e8); border-radius: 10px; animation: {b}-link .45s .15s {SPRING} both; }}
{_sr(f".{b}__note")}
.{b}__bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; min-height: 36px; margin-top: 10px; }}
.{b}__status {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__btn {{ height: 32px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; }}
.{b}__btn:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__btn:disabled {{ opacity: .5; cursor: not-allowed; }}
@keyframes {b}-jelly {{ 0%, 100% {{ scale: 1; }} 22% {{ scale: 1.28 .74; }} 40% {{ scale: .82 1.18; }} 58% {{ scale: 1.1 .92; }} 78% {{ scale: .97 1.03; }} }}
@keyframes {b}-link {{ from {{ opacity: 0; scale: .4; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__path, .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} .{b}__input[data-by]:checked + .{b}__box, .{b}__input[data-by]:checked + .{b}__box::after {{ animation: none; }} }}'''
    return dict(id="linked", name="Linked ticks", family="Creative", wide=True, tags=["motion", "playful", "dependency", "squash"], html=html, css=css,
                note="Grant Edit or Approve to the Guest and permissions.js ticks View for them too: that box wobbles and gets a dashed ring, and the status line says why. Without the script it is a plain matrix with no linking.")


def _perm_marks():
    b = "perm-change-marks"
    html = (f'<form class="{b}" aria-label="Invoice permissions">\n{_perm_table(b)}\n'
            f'  <div class="{b}__bar"><p class="{b}__msg"><span class="{b}__idle">No unsaved changes</span><span class="{b}__dirty">Unsaved changes</span></p>'
            f'<button class="{b}__btn" type="reset">Discard</button><button class="{b}__btn {b}__btn--save" type="button">Save</button></div>\n</form>')
    dirty = f".{b}:has(.{b}__input:checked:not([checked]), .{b}__input[checked]:not(:checked))"
    css = f'''{_perm_base(b)}
.{b}__input:checked + .{b}__box {{ background: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .18s ease-out; }}
.{b}__hit::after {{ position: absolute; top: 2px; left: calc(50% + 9px); display: grid; place-items: center; width: 15px; height: 15px; border-radius: 50%; color: var(--bg, #fff); font-size: 12px; font-weight: 700; line-height: 1; }}
.{b}__hit:has(.{b}__input:checked:not([checked]))::after {{ content: "+"; background: {GREEN}; animation: {b}-drop .45s {SPRING}; }}
.{b}__hit:has(.{b}__input[checked]:not(:checked))::after {{ content: "−"; background: var(--danger, #b42318); animation: {b}-drop .45s {SPRING}; }}
.{b}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 12px; padding: 6px 6px 6px 14px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); transition: background-color .2s, color .2s; }}
.{b}__msg {{ flex: 1 1 0; min-width: 0; margin: 0; font-size: 13px; font-weight: 500; }}
.{b}__dirty, {dirty} .{b}__idle {{ display: none; }}
{dirty} .{b}__dirty {{ display: inline; }}
{dirty} .{b}__bar {{ background: var(--fg, #111318); color: var(--bg, #fff); animation: {b}-jelly .5s; }}
.{b}__btn {{ height: 32px; padding: 0 12px; border: 0; border-radius: 7px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; }}
.{b}__btn:hover {{ background: color-mix(in srgb, currentColor 14%, transparent); }}
.{b}__btn:focus-visible {{ outline: 2px solid currentColor; outline-offset: 2px; }}
.{b}__btn:disabled {{ opacity: .5; cursor: not-allowed; }}
.{b}__btn--save {{ background: var(--bg, #fff); color: var(--fg, #111318); visibility: hidden; opacity: 0; scale: .8; transition: opacity .15s, scale .15s, visibility 0s .15s; }}
.{b}__btn--save:hover {{ background: color-mix(in srgb, var(--bg, #fff) 85%, var(--fg, #111318)); }}
.{b}__btn--save:focus-visible {{ outline-color: var(--bg, #fff); }}
{dirty} .{b}__btn--save {{ visibility: visible; opacity: 1; scale: 1; transition: opacity .2s, scale .4s {SPRING}; }}
@keyframes {b}-drop {{ from {{ opacity: 0; translate: 0 -8px; scale: .4; }} }}
@keyframes {b}-jelly {{ 0%, 100% {{ scale: 1; }} 30% {{ scale: 1.03 .9; }} 55% {{ scale: .99 1.04; }} 80% {{ scale: 1.005 .99; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__path, .{b}__input:checked + .{b}__box .{b}__path, .{b}__bar, .{b}__btn--save, {dirty} .{b}__btn--save {{ transition: none; }} .{b}__hit:has(.{b}__input:checked:not([checked]))::after, .{b}__hit:has(.{b}__input[checked]:not(:checked))::after, {dirty} .{b}__bar {{ animation: none; }} }}'''
    return dict(id="change-marks", name="Change marks", family="Creative", wide=True, tags=["motion", "playful", "unsaved", "spring"], html=html, css=css,
                note="Every box you change from its saved value gets a + or − that drops in, and the bar below turns dark with a wobble and offers Save; Discard is a native reset, so it all goes back with no script. CSS compares :checked with the checked attribute; after saving, update the checked attributes and announce the result.")


# ------------------------------------------------------------------ bulk action bars

def _bulk_btns(b):
    return f'''.{b}__action {{ display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 10px; border: 0; border-radius: 8px; background: color-mix(in srgb, var(--bg, #fff) 12%, transparent); color: inherit; font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__action:hover {{ background: color-mix(in srgb, var(--bg, #fff) 22%, transparent); }}
.{b}__action:active {{ translate: 0 1px; }}
.{b}__action:focus-visible {{ outline: 2px solid var(--bg, #fff); outline-offset: 2px; }}
.{b}__action:disabled, .{b}__action[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}
.{b}__action--icon {{ width: 32px; padding: 0; justify-content: center; background: transparent; }}'''


X = '<path d="M17 7 7 17M7 7l10 10"/>'


def _bulk_spring():
    b = "bulk-spring-up"
    rows = [("INV-2041", "Northwind Traders", "€4,180.00", True), ("INV-2042", "Acme Logistics", "€920.50", False), ("INV-2043", "Harbour Foods", "€12,400.00", False)]
    lis = "\n".join(f'    <li><label class="{b}__row"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box" aria-hidden="true">{TICK.format(b=b)}</span>'
                    f'<span class="{b}__id">{i}</span><span class="{b}__who">{w}</span><span class="{b}__amt">{a}</span></label></li>' for i, w, a, on in rows)
    html = (f'<div class="{b}">\n  <ul class="{b}__rows" aria-label="Invoices">\n{lis}\n  </ul>\n'
            f'  <div class="{b}__bar" role="group" aria-label="Bulk actions"><p class="{b}__count" role="status"></p>'
            f'<button class="{b}__action" type="button">Export</button><button class="{b}__action" type="button">Archive</button>'
            f'<button class="{b}__action {b}__action--icon" type="button" aria-label="Clear selection">{_svg(X)}</button></div>\n</div>')
    css = f'''.{b} {{ counter-reset: {b}-n; width: 100%; max-width: 460px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__rows {{ margin: 0; padding: 0; list-style: none; }}
.{b}__row {{ position: relative; display: grid; grid-template-columns: 20px 6em minmax(0, 1fr) auto; align-items: center; gap: 12px; padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); cursor: pointer; transition: background-color .15s; }}
.{b}__row:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__row:has(:checked) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }}
{_hide(b)}
.{b}__input:checked {{ counter-increment: {b}-n; }}
.{b}__box {{ display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--muted, #666e7b); border-radius: 5px; color: var(--on-accent, #fff); }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.{b}__input:focus-visible + .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__tick {{ width: 12px; height: 12px; visibility: hidden; }}
.{b}__input:checked + .{b}__box .{b}__tick {{ visibility: visible; }}
.{b}__id, .{b}__amt {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{b}__who {{ overflow: hidden; color: var(--muted, #666e7b); text-overflow: ellipsis; white-space: nowrap; }}
.{b}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 12px; padding: 6px 6px 6px 14px; border-radius: 12px; background: var(--fg, #111318); color: var(--bg, #fff); box-shadow: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)); visibility: hidden; opacity: 0; translate: 0 12px; scale: .96; transition: opacity .15s, translate .2s, scale .2s, visibility 0s .2s; }}
.{b}:has(.{b}__input:checked) .{b}__bar {{ visibility: visible; opacity: 1; translate: 0 0; scale: 1; transition: opacity .2s, translate .5s {SPRING}, scale .5s {SPRING}; }}
.{b}__count {{ flex: 1; margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{b}__count::before {{ content: counter({b}-n) " selected"; }}
{_bulk_btns(b)}
@media (prefers-reduced-motion: reduce) {{ .{b}__row, .{b}__bar, .{b}:has(.{b}__input:checked) .{b}__bar, .{b}__action {{ transition: none; }} .{b}__action:active {{ translate: none; }} }}'''
    return dict(id="spring-up", name="Spring up", family="Creative", wide=True, tags=["motion", "playful", "selection", "spring"], html=html, css=css,
                note="The bar springs up under the table the moment the first row is ticked and drops away when none are, without moving the rows. The count here is a CSS counter for the demo; in a product write it as text so the status line is announced.")


def _bulk_flood():
    b = "bulk-scope-flood"
    html = (f'<div class="{b}" role="group" aria-label="Bulk actions">\n'
            f'  <p class="{b}__count" role="status"><span class="{b}__page">50 selected</span><span class="{b}__every">All 2,481 invoices selected</span></p>\n'
            f'  <label class="{b}__scope"><input class="{b}__input" type="checkbox"><span class="{b}__box" aria-hidden="true">{TICK.format(b=b)}</span>Select all 2,481 invoices</label>\n'
            f'  <div class="{b}__actions"><button class="{b}__action" type="button">Export</button><button class="{b}__action" type="button">Assign</button>'
            f'<button class="{b}__action {b}__action--danger" type="button">Delete</button></div>\n'
            f'  <p class="{b}__note"><span class="{b}__page">Actions apply to the 50 invoices on this page.</span><span class="{b}__every">Actions apply to all 2,481 invoices, on every page.</span></p>\n</div>')
    css = f'''.{b} {{ position: relative; isolation: isolate; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; box-sizing: border-box; width: 100%; max-width: 560px; padding: 10px 10px 10px 14px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__count {{ margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{b}__every {{ display: none; }}
.{b}:has(.{b}__input:checked) .{b}__page {{ display: none; }}
.{b}:has(.{b}__input:checked) .{b}__every {{ display: inline; }}
.{b}__scope {{ display: inline-flex; align-items: center; gap: 8px; min-height: 32px; padding: 0 8px; border-radius: 8px; color: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); font-weight: 500; cursor: pointer; user-select: none; }}
.{b}__scope:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); }}
.{b}__scope:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
{_hide(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--accent, #2f62e8); border-radius: 5px; color: var(--on-accent, #fff); }}
.{b}__box::after {{ content: ""; position: absolute; left: 50%; top: 50%; z-index: -1; width: 16px; height: 16px; margin: -8px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); scale: 0; transition: scale .2s ease-in; pointer-events: none; }}
.{b}__tick {{ width: 12px; height: 12px; visibility: hidden; }}
.{b}__input:checked + .{b}__box {{ background: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box .{b}__tick {{ visibility: visible; }}
.{b}__input:checked + .{b}__box::after {{ scale: 90; transition: scale .7s {EASE}; }}
.{b}__actions {{ display: flex; flex-wrap: wrap; gap: 6px; margin-inline-start: auto; }}
.{b}__action {{ height: 32px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; }}
.{b}__action:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__action:active {{ translate: 0 1px; }}
.{b}__action:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__action:disabled, .{b}__action[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}
.{b}__action--danger {{ color: var(--danger, #b42318); }}
.{b}__note {{ flex-basis: 100%; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}:has(.{b}__input:checked) .{b}__note {{ color: var(--fg, #111318); font-weight: 500; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box::after, .{b}__input:checked + .{b}__box::after {{ transition: none; }} .{b}__action:active {{ translate: none; }} }}'''
    return dict(id="scope-flood", name="Scope flood", family="Creative", wide=True, tags=["motion", "playful", "select-all", "fill"], html=html, css=css,
                note="Ticking Select all floods the bar with colour from the checkbox outwards, and the count and the line under the actions say it now covers every page. The flood marks the moment the scope of Delete grows, which is when people need to notice.")


def _bulk_done():
    b = "bulk-done-burst"
    html = (f'<div class="{b}" role="group" aria-label="Bulk actions">\n  <span class="{b}__check" aria-hidden="true">{TICK.format(b=b)}</span>\n'
            f'  <p class="{b}__count" role="status">12 invoices archived</p>\n  <button class="{b}__action" type="button">Undo</button>'
            f'<button class="{b}__action {b}__action--icon" type="button" aria-label="Dismiss">{_svg(X)}</button>\n</div>')
    css = f'''.{b} {{ display: flex; align-items: center; gap: 10px; box-sizing: border-box; width: 100%; max-width: 420px; padding: 6px 6px 6px 12px; border-radius: 12px; background: var(--fg, #111318); color: var(--bg, #fff); box-shadow: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)); font-size: 14px; line-height: 20px; }}
.{b}__check {{ position: relative; display: grid; flex: none; place-items: center; width: 22px; height: 22px; border-radius: 50%; background: var(--bg, #fff); color: {GREEN}; animation: {b}-pop .45s {SPRING} both; }}
{_spark_dot(f".{b}__check::after")}
.{b}__check::after {{ animation: {b}-spark .55s .1s ease-out; }}
.{b}__tick {{ width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; animation: {b}-draw .22s .22s ease-out both; }}
.{b}__count {{ flex: 1; min-width: 0; margin: 0; font-weight: 600; animation: {b}-in .35s .08s {EASE} both; }}
{_bulk_btns(b)}
@keyframes {b}-pop {{ from {{ scale: 0; }} to {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="#47cd89")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(20, c1="#47cd89")}; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 6px 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__check, .{b}__check::after, .{b}__path, .{b}__count {{ animation: none; }} .{b}__path {{ stroke-dashoffset: 0; }} .{b}__action {{ transition: none; }} .{b}__action:active {{ translate: none; }} }}'''
    return dict(id="done-burst", name="Done burst", family="Creative", wide=True, tags=["motion", "playful", "complete", "sparks"], html=html, css=css,
                note="When a bulk action finishes, the bar's contents swap for a check that springs in with sparks, the result in words and Undo. Use it for archive, approve or assign; a delete deserves a plain confirmation, not a celebration.")


# ------------------------------------------------------------------ top app bars

BELL = '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>'


def _bar_html(b, mods="", tail=""):
    cur = ' aria-current="page"'
    links = [("/dispatch", "Dispatch", ""), ("/work-orders", "Work orders", cur), ("/customers", "Customers", ""), ("/reports", "Reports", "")]
    lis = "".join(f'<li class="{b}__item"><a class="{b}__link" href="{h}"{cur}>{t}</a></li>' for h, t, cur in links)
    return (f'<header class="{b}{mods}">\n  <a class="{b}__skip" href="#main">Skip to main content</a>\n'
            f'  <a class="{b}__brand" href="/"><span class="{b}__mark" aria-hidden="true">FO</span><span class="{b}__wsname">Field Operations</span></a>\n'
            f'  <nav class="{b}__nav" aria-label="Main"><ul class="{b}__links" role="list">{lis}</ul></nav>\n'
            f'  <div class="{b}__tools"><button class="{b}__tool" type="button" aria-label="Notifications, 3 unread">{_svg(BELL, 20, f"{b}__bell")}<span class="{b}__count" aria-hidden="true">3</span></button>'
            f'<button class="{b}__tool" type="button" aria-label="Priya Nair, account"><span class="{b}__avatar" aria-hidden="true">PN</span></button></div>{tail}\n</header>')


def _bar_base(b):
    return f'''.{b} {{ position: relative; display: flex; align-items: center; gap: 12px; box-sizing: border-box; width: 100%; min-height: 56px; padding: 0 12px; border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__skip {{ position: absolute; top: 8px; left: 8px; z-index: 2; padding: 8px 12px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font-weight: 600; text-decoration: underline; opacity: 0; pointer-events: none; }}
.{b}__skip:focus-visible {{ opacity: 1; pointer-events: auto; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__brand {{ display: inline-flex; flex: 0 1 auto; align-items: center; gap: 8px; min-width: 0; padding: 6px; border-radius: 8px; color: inherit; font-weight: 600; text-decoration: none; white-space: nowrap; }}
.{b}__wsname {{ overflow: hidden; text-overflow: ellipsis; }}
.{b}__mark {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 11px; font-weight: 700; }}
.{b}__nav {{ flex: 1 1 0; width: 0; overflow-x: auto; scrollbar-width: none; }}
.{b}__links {{ display: flex; margin: 0; padding: 0; list-style: none; }}
.{b}__link {{ position: relative; display: flex; align-items: center; height: 56px; padding: 0 10px; border-radius: 6px; color: var(--muted, #666e7b); font-weight: 500; text-decoration: none; white-space: nowrap; transition: color .15s; }}
.{b}__link:hover, .{b}__link[aria-current="page"] {{ color: var(--fg, #111318); }}
.{b}__tools {{ display: flex; flex: none; align-items: center; gap: 4px; }}
.{b}__tool {{ position: relative; display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: inherit; cursor: pointer; }}
.{b}__tool:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__tool:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__brand:focus-visible, .{b}__tool:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -4px; }}
.{b}__count {{ position: absolute; top: 4px; right: 3px; min-width: 16px; height: 16px; box-sizing: border-box; padding: 0 4px; border-radius: 8px; background: var(--accent, #2f62e8); box-shadow: 0 0 0 2px var(--bg, #fff); color: var(--on-accent, #fff); font-size: 11px; font-weight: 700; line-height: 16px; text-align: center; }}
.{b}__avatar {{ display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 16%, var(--bg, #fff)); font-size: 11px; font-weight: 600; }}'''


def _bar_drop():
    b = "bar-drop-count"
    html = _bar_html(b)
    css = f'''{_bar_base(b)}
.{b}__link[aria-current="page"]::after {{ content: ""; position: absolute; right: 10px; bottom: 0; left: 10px; height: 0; border-top: 2px solid var(--accent, #2f62e8); border-radius: 2px 2px 0 0; }}
.{b}__count {{ animation: {b}-drop .5s ease-out both; }}
.{b}__count::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; animation: {b}-ripple .55s .3s ease-out; }}
.{b}__bell {{ transform-origin: 50% 3px; animation: {b}-swing .6s .3s {EASE}; }}
@keyframes {b}-drop {{ 0% {{ opacity: 0; translate: 0 -14px; scale: .6 1.3; }} 55% {{ opacity: 1; translate: 0 0; scale: 1.3 .7; }} 75% {{ scale: .92 1.08; }} 100% {{ opacity: 1; scale: 1; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .7; scale: 1; }} to {{ opacity: 0; scale: 2.2; }} }}
@keyframes {b}-swing {{ 0%, 100% {{ rotate: 0deg; }} 20% {{ rotate: 14deg; }} 40% {{ rotate: -10deg; }} 60% {{ rotate: 6deg; }} 80% {{ rotate: -3deg; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link {{ transition: none; }} .{b}__count, .{b}__count::after, .{b}__bell {{ animation: none; }} }}'''
    return dict(id="drop-count", name="Drop-in count", family="Creative", wide=True, tags=["motion", "playful", "notifications", "ripple"], html=html, css=css,
                note="The current page has an accent bar under it, not only darker ink (hover darkens too). When a new notification arrives, the count drops onto the bell like a water drop, ripples once and the bell gives a small swing. It plays when the badge is inserted; the button's label carries the number, so the badge itself is hidden from screen readers.")


def _bar_spring():
    b = "bar-spring-underline"
    html = _bar_html(b)
    css = f'''{_bar_base(b)}
.{b}__link::after {{ content: ""; position: absolute; right: 10px; bottom: 0; left: 10px; height: 3px; border-radius: 3px 3px 0 0; background: color-mix(in srgb, var(--muted, #666e7b) 45%, transparent); scale: 0 1; transition: scale .2s {EASE}; }}
.{b}__link:hover::after {{ scale: 1 1; }}
.{b}__link[aria-current="page"]::after {{ background: var(--accent, #2f62e8); scale: 1 1; animation: {b}-spring .6s ease-out both; }}
@keyframes {b}-spring {{ 0% {{ scale: .1 1; }} 50% {{ scale: 1.1 .6; }} 72% {{ scale: .96 1.35; }} 88% {{ scale: 1.02 .95; }} 100% {{ scale: 1 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link, .{b}__link::after {{ transition: none; }} .{b}__link[aria-current="page"]::after {{ animation: none; }} }}'''
    return dict(id="spring-underline", name="Spring underline", family="Creative", wide=True, tags=["motion", "playful", "navigation", "spring"], html=html, css=css,
                note="The current page's underline stretches in and wobbles to rest as the page loads, and other links grow a faint one on hover. It follows aria-current=\"page\", so the marker and what screen readers hear never disagree.")


def _bar_route():
    b = "bar-route-progress"
    html = _bar_html(b, mods=f" {b}--done", tail=f'\n  <span class="{b}__progress" aria-hidden="true"></span>')
    css = f'''{_bar_base(b)}
.{b}__link[aria-current="page"]::after {{ content: ""; position: absolute; right: 10px; bottom: 0; left: 10px; height: 0; border-top: 2px solid var(--accent, #2f62e8); border-radius: 2px 2px 0 0; }}
.{b}__progress {{ position: absolute; right: 0; bottom: -1px; left: 0; height: 2px; background: var(--accent, #2f62e8); transform-origin: 0 50%; scale: 0 1; opacity: 0; pointer-events: none; }}
.{b}:dir(rtl) .{b}__progress {{ transform-origin: 100% 50%; }}
.{b}--loading .{b}__progress {{ opacity: 1; animation: {b}-go .7s {EASE} forwards; }}
.{b}--done .{b}__progress {{ opacity: 1; animation: {b}-go .7s {EASE} forwards, {b}-end .5s .3s ease-out forwards; }}
@keyframes {b}-go {{ from {{ scale: 0 1; }} to {{ scale: .85 1; }} }}
@keyframes {b}-end {{ 60% {{ scale: 1 1; opacity: 1; }} 100% {{ scale: 1 1; opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link {{ transition: none; }} .{b}--loading .{b}__progress {{ animation: none; scale: .85 1; }} .{b}--done .{b}__progress {{ animation: none; opacity: 0; }} }}'''
    return dict(id="route-progress", name="Route progress", family="Creative", wide=True, tags=["motion", "playful", "loading", "navigation"], html=html, css=css,
                note="The current page has an accent bar under it, not only darker ink. A hairline along the bar's bottom edge runs to 85% while the next page loads (--loading), then finishes and fades (--done). Set aria-busy on the main region while it runs; the line itself is hidden from screen readers.")


CREATIVE = {
    "loader": [_loader_tank(), _loader_drop(), _loader_done()],
    "empty": [_empty_land(), _empty_water(), _empty_burst()],
    "code": [_otp_water(), _otp_jelly(), _otp_burst()],
    "comments": [_cmt_new(), _cmt_react(), _cmt_resolve()],
    "description": [_desc_fresh(), _desc_reveal(), _desc_stagger()],
    "permissions": [_perm_water(), _perm_linked(), _perm_marks()],
    "bulk": [_bulk_spring(), _bulk_flood(), _bulk_done()],
    "appbar": [_bar_drop(), _bar_spring(), _bar_route()],
}
