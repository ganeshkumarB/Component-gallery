"""Countdown timers, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_countdown_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
countdown.js reads the deadline from the <time> element's datetime, fills and ticks the units, pauses and resumes,
says the milestones and switches to Ended when the moment passes. Without it the markup shows the date in words.

The copied code of a look carries a real datetime and no demo attribute. What the gallery draws (show) adds
data-cd-demo, a deadline relative to page load that countdown.js honours on the gallery's own pages only, so the demos
never run out; the patterns carry it in their code for the same reason, and it is ignored anywhere else."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_countdown_model", _P(__file__).with_name("_countdown_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="countdown",
    name="Countdown timers",
    short="Countdowns",
    prefix="cd",
    blurb="Countdowns to one real moment: labelled units that don't shift, the date in words beside them, Pause, announcements at milestones only, and an honest Ended state.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
_SHOW = {"strip": "5h 12m 30s", "sentence": "9d 3h 45m 10s", "flap": "14h 6m 40s", "brutalist": "42m 10s"}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "countdown", "timer", "deadline"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), "demo": _SHOW.get(L["id"], MODEL.DEMO)}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_icon = MODEL.icon
_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def _unit(c, key, other, one, short=""):
    ab = f'<span class="{c}__abbr" aria-hidden="true">{short}</span> ' if short else ""
    return f'<span class="{c}__unit" data-unit="{key}"><span class="{c}__num">00</span> {ab}<span class="{c}__name" data-one="{one}">{other}</span></span>'


_U = dict(d=("days", "day", "d"), h=("hours", "hour", "h"), m=("minutes", "minute", "m"), s=("seconds", "second", "s"))


def _units(c, keys, short=False, pad="    "):
    return "\n".join(pad + _unit(c, k, _U[k][0], _U[k][1], _U[k][2] if short else "") for k in keys)


def _flag(c, ending="Ending soon"):
    return f'<span class="{c}__flag" data-ending="{ending}" data-paused="Paused" hidden>{_icon("clock", 12)}<span class="{c}__flag-label"></span></span>'


def _pause(c):
    return (f'<button class="{c}__pause" type="button" data-pause="Pause" data-resume="Resume" hidden>{_icon("bars", 14, c + "__bars")}'
            f'{_icon("play", 14, c + "__play")}<span class="{c}__pause-label">Pause</span></button>')


def _core(c, ink="var(--fg, #111318)", edge="var(--muted, #666e7b)", hover="border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7);",
          ring="var(--accent, #2f62e8)", dim="var(--muted, #666e7b)", press="background: var(--line, #e5e7eb);"):
    """What every pattern shares with the looks: hidden parts, steady numbers, the flag, Pause and the status line."""
    return [
        f".{c}__timer[hidden], .{c}__unit[hidden], .{c}__flag[hidden], .{c}__pause[hidden] {{ display: none; }}",
        f".{c}__num {{ min-width: 2ch; text-align: center; font-variant-numeric: tabular-nums; }}",
        f".{c}__flag {{ display: inline-flex; align-items: center; gap: 4px; min-height: 20px; padding: 0 8px 0 6px; border: 1px solid {ink}; border-radius: 999px; color: {ink}; font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }}",
        f".{c}__pause {{ flex: none; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 12px 0 10px; border: 1px solid {edge}; border-radius: 8px; background: transparent; color: {ink}; font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s, box-shadow .15s; }}",
        f".{c}__pause:hover {{ {hover} }}",
        f".{c}__pause:active {{ {press} translate: 0 1px; }}",
        f".{c}__pause:focus-visible {{ outline: 2px solid {ring}; outline-offset: 2px; }}",
        f".{c}__pause:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__play {{ display: none; }}",
        f'.{c}[data-state="paused"] .{c}__num {{ color: {dim}; }}',
        f'.{c}[data-state="paused"] .{c}__play {{ display: block; }} .{c}[data-state="paused"] .{c}__bars {{ display: none; }}',
        f".{c}__live {{ {_HIDE} }}",
        f"@media (pointer: coarse) {{ .{c}__pause {{ min-height: 44px; }} }}",
    ]


PATTERNS = []

# ------------------------------------------------------------------ a sale banner: the offer, the time left in short units, the date and one link
c = "cd-sale"
_ON_A = "var(--on-accent, #ffffff)"
PATTERNS.append(dict(
    id="sale",
    name="Sale banner",
    family="Pattern",
    tags=["banner", "sale", "offer", "promo"],
    wide=True,
    html=f"""<aside class="{c}" aria-label="Spring sale" data-ug="countdown" data-cd-demo="2d 14h 6m 40s">
  <div class="{c}__copy">
    <p class="{c}__label">Spring sale: 20% off annual plans</p>
    <p class="{c}__when">{_flag(c)}<span class="{c}__ends"><span class="{c}__verb" data-ended="Ended">Ends</span> <time class="{c}__date" datetime="2027-06-30T17:00:00+00:00">30 June at 17:00 UTC</time></span></p>
  </div>
  <div class="{c}__timer" role="timer" aria-live="off" aria-label="Time left in the spring sale" hidden>
{_units(c, "dhms", True)}
  </div>
  <div class="{c}__acts"><a class="{c}__link" href="/plans">See plans</a>{_pause(c)}</div>
  <p class="{c}__live" role="status" data-at-3600="1 hour left in the spring sale" data-at-600="10 minutes left in the spring sale" data-at-60="1 minute left in the spring sale" data-ended="The spring sale has ended"></p>
</aside>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: calc(10px * var(--_k)) 20px; width: 640px; max-width: 100%; padding: calc(12px * var(--_k)) 16px; border-radius: 12px; background: var(--accent, #2f62e8); color: {_ON_A}; font-size: 14px; line-height: 20px; }}",
        f".{c}__copy {{ flex: 1 1 200px; display: grid; gap: 2px; min-width: 0; }}",
        f".{c}__label {{ margin: 0; font-weight: 600; overflow-wrap: anywhere; }}",
        f".{c}__when {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; margin: 0; font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__timer {{ display: flex; flex-wrap: wrap; gap: 4px 10px; font-size: 20px; font-weight: 700; line-height: 28px; font-variant-numeric: tabular-nums; }}",
        f".{c}__unit {{ display: inline-flex; align-items: baseline; gap: 2px; }}",
        f".{c}__abbr {{ font-size: 13px; font-weight: 500; }}",
        f".{c}__name {{ {_HIDE} }}",
        f".{c}__acts {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}",
        f".{c}__link {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 14px; border-radius: 8px; background: {_ON_A}; color: var(--accent, #2f62e8); font-size: 13px; font-weight: 600; text-decoration: none; white-space: nowrap; transition: box-shadow .15s; }}",
        f".{c}__link:hover {{ box-shadow: 0 0 0 2px var(--accent, #2f62e8), 0 0 0 4px {_ON_A}; text-decoration: underline; }}",
        f".{c}__link:active {{ translate: 0 1px; }}",
        f".{c}__link:focus-visible {{ outline: 2px solid {_ON_A}; outline-offset: 2px; }}",
        *_core(c, ink=_ON_A, edge=_ON_A, hover=f"box-shadow: inset 0 0 0 1px {_ON_A};", ring=_ON_A, dim=_ON_A, press=f"box-shadow: inset 0 0 0 2px {_ON_A};"),
        f'.{c}[data-state="ended"] .{c}__when {{ font-weight: 600; }}',
        f"@media (pointer: coarse) {{ .{c}__link {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__link, .{c}__pause {{ transition: none; }} .{c}__link:active, .{c}__pause:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__link {{ border: 1px solid LinkText; }} .{c}__flag {{ border-color: CanvasText; }} .{c}__pause {{ border-color: ButtonText; }} .{c}__link:focus-visible, .{c}__pause:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="A real offer with a real end: the saving in words, the time left in short units (the words stay for screen readers), the date with its time zone and one link. Listen for countdownend to take the banner down.",
))

# ------------------------------------------------------------------ a webinar card: starts in days, hours and minutes, with Add to calendar
c = "cd-webinar"
PATTERNS.append(dict(
    id="webinar",
    name="Webinar starts in",
    family="Pattern",
    tags=["webinar", "event", "starts", "calendar"],
    html=f"""<article class="{c}" data-ug="countdown" data-cd-demo="1d 3h 20m">
  <p class="{c}__kicker">Live webinar · 45 minutes</p>
  <h3 class="{c}__label">Onboarding for workspace admins</h3>
  <div class="{c}__timer" role="timer" aria-live="off" aria-label="Time until the webinar starts" hidden>
{_units(c, "dhm")}
  </div>
  <p class="{c}__when">{_flag(c, "Starting soon")}<span class="{c}__ends"><span class="{c}__verb" data-ended="Started">Starts</span> <time class="{c}__date" datetime="2027-09-14T15:00:00+00:00">14 September at 15:00 UTC</time></span></p>
  <div class="{c}__acts"><a class="{c}__cta" href="/webinars/admin-onboarding.ics">Add to calendar</a>{_pause(c)}</div>
  <p class="{c}__live" role="status" data-at-3600="The webinar starts in 1 hour" data-at-600="The webinar starts in 10 minutes" data-at-60="The webinar starts in 1 minute" data-ended="The webinar has started"></p>
</article>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(10px * var(--_k)); width: 320px; max-width: 100%; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__kicker {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; }}",
        f".{c}__label {{ margin: 0; font-size: 17px; font-weight: 600; line-height: 24px; overflow-wrap: anywhere; }}",
        f".{c}__timer {{ display: flex; flex-wrap: wrap; gap: 8px; font-variant-numeric: tabular-nums; }}",
        f".{c}__unit {{ flex: 1 1 64px; box-sizing: border-box; display: grid; justify-items: center; gap: 2px; padding: calc(10px * var(--_k)) 6px calc(8px * var(--_k)); border-radius: 8px; background: var(--bg-2, #f4f5f7); }}",
        f".{c}__num {{ font-size: 26px; font-weight: 600; line-height: 30px; }}",
        f".{c}__name {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__when {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__acts {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}",
        f".{c}__cta {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 14px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 13px; font-weight: 600; text-decoration: none; white-space: nowrap; transition: background-color .15s; }}",
        f".{c}__cta:hover {{ background: var(--fg-hover, #2a2d36); }}",
        f".{c}__cta:active {{ translate: 0 1px; }}",
        f".{c}__cta:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        *_core(c),
        f'.{c}[data-state="ended"] .{c}__when {{ color: var(--fg, #111318); font-weight: 600; }}',
        f"@media (pointer: coarse) {{ .{c}__cta {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__cta, .{c}__pause {{ transition: none; }} .{c}__cta:active, .{c}__pause:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__unit, .{c}__flag {{ border: 1px solid CanvasText; }} .{c}__cta {{ border: 1px solid LinkText; }} .{c}__pause {{ border-color: ButtonText; }} .{c}__cta:focus-visible, .{c}__pause:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="An event that starts at one moment for everyone: days, hours and minutes (no seconds, so it changes once a minute), the start in words with its time zone, and Add to calendar. When it starts the line reads Started.",
))

# ------------------------------------------------------------------ a session about to expire: minutes and seconds, and a way to stay signed in
c = "cd-session"
PATTERNS.append(dict(
    id="session",
    name="Session expires",
    family="Pattern",
    tags=["session", "timeout", "security", "extend"],
    html=f"""<div class="{c}" role="group" aria-label="Your session" data-ug="countdown" data-cd-demo="9m 59s" data-ending="5m">
  <p class="{c}__label">You'll be signed out in</p>
  <div class="{c}__timer" role="timer" aria-live="off" aria-label="Time until you are signed out" hidden>
{_units(c, "ms")}
  </div>
  <p class="{c}__when">{_flag(c, "Signing out soon")}<span class="{c}__ends"><span class="{c}__verb" data-ended="You were signed out on">Signing you out on</span> <time class="{c}__date" datetime="2027-06-30T17:00:00+00:00">30 June at 17:00 UTC</time></span></p>
  <p class="{c}__text">For your security, we sign you out after 30 minutes without activity.</p>
  <div class="{c}__acts"><button class="{c}__extend" type="button" data-cd-extend="30m">Stay signed in</button>{_pause(c)}</div>
  <p class="{c}__live" role="status" data-at-300="You will be signed out in 5 minutes. Choose Stay signed in to continue." data-at-60="You will be signed out in 1 minute. Choose Stay signed in to continue." data-ended="You have been signed out" data-extended="You are signed in for another 30 minutes"></p>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(8px * var(--_k)); width: 320px; max-width: 100%; padding: calc(14px * var(--_k)) 16px; border: 1px solid var(--muted, #666e7b); border-inline-start-width: 4px; border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__label {{ margin: 0; font-weight: 600; overflow-wrap: anywhere; }}",
        f".{c}__timer {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 12px; font-variant-numeric: tabular-nums; }}",
        f".{c}__unit {{ display: inline-flex; align-items: baseline; gap: 5px; }}",
        f".{c}__num {{ font-size: 28px; font-weight: 600; line-height: 34px; }}",
        f".{c}__name {{ color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__when {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__text {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__acts {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-block-start: 2px; }}",
        f".{c}__extend {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 14px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: box-shadow .15s; }}",
        f".{c}__extend:hover {{ box-shadow: 0 0 0 2px var(--bg, #ffffff), 0 0 0 4px var(--accent, #2f62e8); }}",
        f".{c}__extend:active {{ translate: 0 1px; }}",
        f".{c}__extend:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__extend:disabled {{ opacity: .5; cursor: not-allowed; }}",
        *_core(c),
        f'.{c}[data-state="ending"] {{ border-color: var(--fg, #111318); }}',
        f'.{c}[data-state="ended"] .{c}__label {{ display: none; }}',
        f'.{c}[data-state="ended"] .{c}__when {{ color: var(--fg, #111318); font-weight: 600; }}',
        f"@media (pointer: coarse) {{ .{c}__extend {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__extend, .{c}__pause {{ transition: none; }} .{c}__extend:active, .{c}__pause:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__flag {{ border-color: CanvasText; }} .{c}__extend, .{c}__pause {{ border: 1px solid ButtonText; }} .{c}__extend:focus-visible, .{c}__pause:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="A limit on the person's own session, with the way out next to it: Stay signed in fires countdownextend, your code asks the server and writes the new moment to datetime, and the countdown follows. It speaks at 5 minutes and at 1 minute.",
))

# ------------------------------------------------------------------ a launch page: large numerals, the opening date and one action
c = "cd-launch"
PATTERNS.append(dict(
    id="launch",
    name="Launch page",
    family="Pattern",
    tags=["launch", "coming-soon", "hero", "release"],
    wide=True,
    html=f"""<section class="{c}" aria-label="Launch" data-ug="countdown" data-cd-demo="21d 6h 12m 30s">
  <p class="{c}__kicker">Coming soon</p>
  <h3 class="{c}__label">The new reporting workspace</h3>
  <div class="{c}__timer" role="timer" aria-live="off" aria-label="Time until the reporting workspace opens" hidden>
{_units(c, "dhms")}
  </div>
  <p class="{c}__when">{_flag(c, "Opening soon")}<span class="{c}__ends"><span class="{c}__verb" data-ended="Opened">Opens</span> <time class="{c}__date" datetime="2027-09-01T09:00:00+00:00">1 September at 09:00 UTC</time></span></p>
  <div class="{c}__acts"><a class="{c}__cta" href="/updates">Get notified</a>{_pause(c)}</div>
  <p class="{c}__live" role="status" data-at-3600="The reporting workspace opens in 1 hour" data-at-600="The reporting workspace opens in 10 minutes" data-at-60="The reporting workspace opens in 1 minute" data-ended="The reporting workspace is open"></p>
</section>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; justify-items: center; gap: calc(12px * var(--_k)); width: 520px; max-width: 100%; padding: calc(28px * var(--_k)) 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: center; }}",
        f".{c}__kicker {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .08em; text-transform: uppercase; }}",
        f".{c}__label {{ margin: 0; font-size: 22px; font-weight: 600; line-height: 28px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__timer {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 12px 32px; margin-block: calc(6px * var(--_k)); font-variant-numeric: tabular-nums; }}",
        f".{c}__unit {{ position: relative; display: grid; justify-items: center; gap: 4px; }}",
        f".{c}__num {{ font-size: 48px; font-weight: 300; line-height: 52px; letter-spacing: -.02em; }}",
        f".{c}__name {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 16px; letter-spacing: .06em; text-transform: uppercase; }}",
        f".{c}__when {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 4px 8px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__acts {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px; }}",
        f".{c}__cta {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(40px * var(--_k)); padding: 0 18px; border-radius: 999px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 14px; font-weight: 600; text-decoration: none; white-space: nowrap; transition: background-color .15s; }}",
        f".{c}__cta:hover {{ background: var(--fg-hover, #2a2d36); }}",
        f".{c}__cta:active {{ translate: 0 1px; }}",
        f".{c}__cta:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        *_core(c),
        f".{c}__pause {{ min-height: calc(40px * var(--_k)); border-radius: 999px; }}",
        f'.{c}[data-state="ended"] .{c}__when {{ color: var(--fg, #111318); font-size: 16px; font-weight: 600; line-height: 24px; }}',
        f"@media (max-width: 480px) {{ .{c} {{ padding-inline: 12px; }} .{c}__timer {{ gap: 12px 14px; }} .{c}__num {{ font-size: 36px; line-height: 40px; }} .{c}__name {{ font-size: 11px; letter-spacing: 0; }} }}",
        f"@media (pointer: coarse) {{ .{c}__cta {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__cta, .{c}__pause {{ transition: none; }} .{c}__cta:active, .{c}__pause:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__flag {{ border-color: CanvasText; }} .{c}__cta {{ border: 1px solid LinkText; }} .{c}__pause {{ border-color: ButtonText; }} .{c}__cta:focus-visible, .{c}__pause:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="A coming-soon hero: light 48px numerals (36px on phones, so the four stay on one row), the opening date in words and one action. When the moment passes the units go and the line reads Opened, so the page never shows a row of zeros.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
