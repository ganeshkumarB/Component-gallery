"""Weather widgets, covered end to end: one anatomy for the weather in one place (the place, the temperature, the
condition as words, the high and low, then the hours or the days ahead), six looks, every state and the edge cases of
units, missing and old data, warnings, time zones and width. Rendered by render() here and, in the browser, by
src/assets/js/render-weather.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <article class="wx-{look}[ --stale]" [lang] [dir] aria-labelledby="{uid}-place">
            <header __head> <h3 __place id="{uid}-place"> [<p __zone>] </header>
            [<p __alert> <svg __ico aria-hidden> <span> <strong __strong>Severe weather warning: wind</strong> … </span> </p>]
            <div __now>
              <p __temp> <span __c>18°</span><span __f>64°</span> </p>
              <p __words> <span __cond> <svg __ico> Light rain </span> [<span __range> <span>High 21°</span> <span>Low 12°</span> </span>] </p>
            </div>
            [<dl __facts> <div __fact> <dt __term> <dd __value> </div> … </dl>]
            strip, curve:  <div __scroll role="region" aria-label="Hourly forecast, Port Linden" tabindex="0">
                             <div __track style="--_n: 6"> [<svg __line aria-hidden>]
                               <ol __hours[ --curve] role="list"> <li __hour[ --none][ style="--_y: 40"]>
                                 <time __at>10:00</time> <span __deg> <span __word> <svg __ico> Light rain </span> <span __rain>60% rain</span> </li> … </ol> </div> </div>
            rows:          <ol __hours --rows role="list" aria-label> the same items, one per line, no region </ol>
            days:          <table __days> <caption __sr> <thead> Day · Weather · Rain · Low · High <tbody> <tr>
                             <th __day scope="row"> <time> … <td __num> <span __reach> <span __bar aria-hidden style="--_s; --_e"> 21° </span> </table>
            <footer __foot> <p __upd>Updated <time>09:40</time></p> [<button __btn>Refresh</button>]
              [<fieldset __units> <legend __sr> <label __opt> <input __radio type="radio" name="{uid}-unit"> <span __unit>°C</span> </label> … </fieldset>] </footer>
          </article>
Loading:  the header, <div __bones aria-busy="true"> bones </div>, <p __sr role="status">Loading forecast…</p>
Error, no place:  the header, <div __fail> <p __error id role="status"> <button __btn aria-describedby> </div>
No script. Both units are in the markup and :has(:checked) shows one; the other is display: none, so it is never read.
"""
import html as _h
import re as _re

# One drawing style: a 2px line, at most three paths. The word beside the icon always says the same thing.
_CLOUD = '<path d="M7 18a4 4 0 0 1-.5-7.97A5.5 5.5 0 0 1 17 10.5a3.75 3.75 0 0 1 .5 7.5z"/>'
_HIGH = '<path d="M7 15a4 4 0 0 1-.5-7.97A5.5 5.5 0 0 1 17 7.5a3.75 3.75 0 0 1 .5 7.5z"/>'
ICONS = dict(
    sun='<circle cx="12" cy="12" r="4"/><path d="M12 3v1.5M12 19.5V21M3 12h1.5M19.5 12H21M5.6 5.6l1.1 1.1M17.3 17.3l1.1 1.1M5.6 18.4l1.1-1.1M17.3 6.7l1.1-1.1"/>',
    moon='<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    partly='<path d="M9 2.5V4M2.5 9H4M4.4 4.4l1.1 1.1M13.6 4.4l-1.1 1.1"/><path d="M5.6 11.4a4 4 0 1 1 6.9-3.9"/><path d="M9.5 20a3.25 3.25 0 0 1-.4-6.47A4.5 4.5 0 0 1 17.7 14a3 3 0 0 1 .3 6z"/>',
    cloud=_CLOUD,
    rain=_HIGH + '<path d="M8 18.5 7 21M12.5 18.5l-1 2.5M17 18.5 16 21"/>',
    storm=_HIGH + '<path d="m12.5 16.5-2 3h3l-2 3"/>',
    snow=_HIGH + '<path d="M8 19h.01M12 21h.01M16 19h.01"/>',
    fog=_HIGH + '<path d="M5 18.5h14M8 21.5h8"/>',
    wind='<path d="M3 9h11a2.75 2.75 0 1 0-2.6-3.6"/><path d="M3 13h15.5a2.5 2.5 0 1 1-2.4 3.2"/><path d="M3 17h7.5a2 2 0 1 1-1.9 2.6"/>',
    alert='<path d="M12 4 2.75 20h18.5z"/><path d="M12 10v4.5M12 17.25h.01"/>',
    clock='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    pin='<path d="M12 21s6.5-6 6.5-11a6.5 6.5 0 0 0-13 0c0 5 6.5 11 6.5 11z"/><circle cx="12" cy="10" r="2.25"/>',
)
ICO = ('<svg class="{c}__ico" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
       'stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
LINE = ('<svg class="{c}__line" aria-hidden="true" viewBox="0 0 {w} 100" preserveAspectRatio="none" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round"><path vector-effect="non-scaling-stroke" d="{p}"/></svg>')
BONES = ["tall", "", "short", ""]
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_MONO = 'ui-monospace, "SF Mono", Menlo, monospace'
_ON2 = "color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7))"   # muted ink on the second surface


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# view: the forecast the look shows unless the model names one (days, curve, strip, rows, none). facts: the look shows
# the details list by default. vars: the look's private colours and shape on the root (--_w design width, --_bg fill,
# --_sf the solid colour behind the text, --_fg ink, --_mut muted ink, --_bd rules and tracks, --_acc the one accent,
# --_ring focus, --_warn the warning's edge and icon, --_on / --_onfg the chosen unit, --_r corner, --_pad padding,
# --_gap space between parts, --_ts / --_tw the temperature's size and weight). extra: further rules, {c} = the look.
_BARE = "--_bg: transparent; --_sf: var(--bg, #ffffff); --_r: 0px; --_pad: 0px;"
LOOKS = [
    dict(id="week", name="Week card", family="Card", view="days",
         vars="--_ts: 44px;",
         extra=[".{c} { border: 1px solid var(--line, #e5e7eb); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }", ".{c}__temp { order: 1; }"],
         note="A white card with the week as a table: a day per row, the rain chance, the low and the high, and a bar between them that shows where the day sits in the week. The temperature stands at the end of the first line. For a dashboard or a travel page."),
    dict(id="curve", name="Temperature line", family="Surface", view="curve",
         vars="--_bg: var(--bg-2, #f4f5f7); --_mut: " + _ON2 + "; --_bd: color-mix(in srgb, var(--fg, #111318) 14%, transparent); --_r: 20px; --_pad: 24px; --_ts: 56px; --_gap: 20px;",
         extra=[".{c}__now { gap: 4px 20px; }"],
         note="A quiet grey surface with the hours drawn as one accent line, each temperature written above its point. The line shows the shape of the day; every value on it is text. For a day view where the change matters more than the week."),
    dict(id="numeral", name="Big numeral", family="Editorial", view="none",
         vars=_BARE + " --_w: 440px; --_tw: 300; --_gap: 20px;",
         extra=[".{c}__now { gap: 12px; }", ".{c}__temp { flex: 1 0 100%; margin-inline-start: -.04em; font-size: min(152px, 42cqi); line-height: .86; letter-spacing: -.06em; }",
                ".{c}__words { display: flex; flex-wrap: wrap; gap: 0 14px; font-size: 18px; line-height: 28px; }  .{c}__range { font-size: 18px; }",
                ".{c}__foot { padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--_bd); }"],
         note="One number, as large as its column allows, and one line of words. No surface, no icon row, no forecast. For a home screen, a kiosk or the top of a page that has one thing to say."),
    dict(id="row", name="Header row", family="Row", view="none",
         vars=_BARE + " --_ts: 36px; --_gap: 0px;",
         extra=[".{c} { grid-template-columns: auto minmax(0, 1fr) auto; column-gap: calc(16px * var(--_k)); padding-block: calc(12px * var(--_k)); border-block: 1px solid var(--_bd); }",
                ".{c}__now { display: contents; }  .{c}__temp { grid-column: 1; grid-row: 1 / span 2; align-self: center; }",
                ".{c}__head:has(~ .{c}__now) { grid-column: 2 / -1; grid-row: 1; }  .{c}__words { grid-column: 2 / -1; grid-row: 2; display: flex; flex-wrap: wrap; gap: 0 12px; }",
                ".{c}__alert { grid-row: 3; }  .{c}__alert, .{c}__facts, .{c}__scroll, .{c}__hours--rows, .{c}__days, .{c}__fail, .{c}__bones { margin-block-start: calc(12px * var(--_k)); }  .{c}__foot { margin-block-start: calc(8px * var(--_k)); }",
                "@container (min-width: 440px) { .{c}:not(.{c}--stale) .{c}__foot { grid-column: 3; grid-row: 1 / span 2; flex-wrap: nowrap; margin: 0; }  .{c}:not(.{c}--stale) .{c}__head:has(~ .{c}__now), .{c}:not(.{c}--stale) .{c}__words { grid-column: 2; } }"],
         note="Two lines between two hairlines: the temperature, the place and its words, then the time and the unit at the end. For the top of a page or a toolbar, where weather is context and not the subject. Under 440px the end part drops to its own line."),
    dict(id="dark", name="Night panel", family="Dark", view="rows",
         vars=("--_bg: #111b27; --_fg: #f2f5f9; --_mut: #b0bbc9; --_bd: #2c3a4b; --_acc: #8ab8ff; --_ring: #f2f5f9; --_warn: #ffc65c; "
               "--_r: 20px; --_pad: 24px; --_ts: 80px; --_tw: 400; --_gap: 20px;"),
         extra=[".{c} { grid-auto-flow: dense; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); column-gap: 24px; }",
                "@container (min-width: 420px) { .{c}__now:has(~ .{c}__hours--rows) { grid-column: 1; flex-direction: column; align-items: flex-start; align-self: start; gap: 12px; }  .{c}__now:has(~ .{c}__hours--rows) .{c}__words { flex: none; }  "
                ".{c}__facts:has(~ .{c}__hours--rows) { grid-column: 1; }  .{c}__hours--rows { grid-column: 2; }  .{c}__facts ~ .{c}__hours--rows { grid-row: span 2; } }"],
         note="Its own dark blue surface in both themes, split in two: now on one side, the hours as a list on the other, a line each. Fill and inks are fixed, so it reads the same on any page. For evening screens and wall displays. Under 420px of inner width the two halves stack."),
    dict(id="mono", name="Station report", family="Mono", view="strip", facts=True,
         vars="--_bd: color-mix(in srgb, var(--fg, #111318) 24%, transparent); --_acc: var(--fg, #111318); --_r: 0px; --_ts: 40px; --_tw: 400;",
         extra=[".{c} { border: 1px solid var(--muted, #666e7b); font-family: " + _MONO + "; font-size: 13px; }",
                ".{c}__place { font-size: 13px; letter-spacing: .06em; text-transform: uppercase; }  .{c}__cond, .{c}__deg, .{c}__value { font-weight: 500; }",
                ".{c}__facts { grid-template-columns: minmax(0, 1fr); gap: calc(4px * var(--_k)); }  .{c}__fact { display: flex; align-items: baseline; gap: 8px; }  .{c}__value { max-inline-size: 60%; text-align: end; }",
                ".{c}__term { display: flex; flex: 1 1 auto; align-items: baseline; gap: 8px; min-width: 0; font-size: 13px; }  .{c}__term::after { content: \"\"; flex: 1 0 16px; border-block-end: 1px dotted var(--_mut); }",
                ".{c}__hours:not(.{c}__hours--rows, .{c}__hours--curve) .{c}__hour + .{c}__hour { border-inline-start: 1px solid var(--_bd); }"],
         note="Set like a printed station log: monospace, square corners, each reading on its own line with dots leading to the value, then the hours in ruled columns. No accent at all. For field teams, marine and aviation tools, or a technical product."),
]
FAMILIES = ["Card", "Surface", "Editorial", "Row", "Dark", "Mono"]

_DEF = ("--_w: 520px; --_bg: var(--bg, #ffffff); --_sf: var(--_bg); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_acc: var(--accent, #2f62e8); "
        "--_ring: var(--accent, #2f62e8); --_warn: var(--warning, #b54708); --_on: var(--_fg); --_onfg: var(--_sf); --_r: 16px; --_pad: 20px; --_gap: 16px; --_ts: 48px; --_tw: 600;")


def look_css(L):
    lines = [
        # the widget is its own container: it follows the room it has, not the screen
        ".{c} { --_k: var(--density, 1); " + _DEF + " " + L["vars"] + " container-type: inline-size; position: relative; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(var(--_gap) * var(--_k)); "
        "box-sizing: border-box; width: var(--_w); max-width: 100%; margin: 0; padding: calc(var(--_pad) * var(--_k)); border-radius: var(--_r); background-color: var(--_bg); color: var(--_fg); "
        "font-size: 14px; line-height: 20px; font-variant-numeric: tabular-nums; text-align: start; }",
        ".{c} > * { grid-column: 1 / -1; min-width: 0; }",
        ".{c}__place { margin: 0; font-size: 15px; font-weight: 650; line-height: 20px; letter-spacing: -.01em; overflow-wrap: anywhere; }  .{c}__zone { margin: 2px 0 0; color: var(--_mut); font-size: 13px; }",
        # a severe warning: a word, a triangle and a full edge, above the temperature
        ".{c}__alert { display: flex; gap: 10px; box-sizing: border-box; margin: 0; padding: calc(12px * var(--_k)) calc(16px * var(--_k)); border: 1px solid var(--_warn); border-radius: min(var(--_r), 12px); background-color: color-mix(in srgb, var(--_warn) 7%, var(--_sf)); }  .{c}__alert .{c}__ico { color: var(--_warn); }  .{c}__strong { display: block; font-weight: 600; }",
        ".{c}__ico { flex: none; display: block; }",
        # now: the temperature, then the condition in words with the high and the low
        ".{c}__now { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 16px; }  .{c}__temp { margin: 0; font-size: var(--_ts); font-weight: var(--_tw); line-height: 1; letter-spacing: -.03em; white-space: nowrap; }",
        ".{c}__words { flex: 1 1 120px; display: grid; gap: 2px; min-width: 0; margin: 0; }  .{c}__cond { display: flex; align-items: center; gap: 8px; font-weight: 600; }  .{c}__range { display: flex; flex-wrap: wrap; gap: 0 12px; color: var(--_mut); }",
        # both units are written; the one that isn't chosen is display: none, for the eye and for a screen reader
        ".{c}__c, .{c}__f, .{c}__v { direction: ltr; unicode-bidi: isolate; }  .{c}__f { display: none; }",
        ".{c}:has(.{c}__radio--f:checked) .{c}__c { display: none; }  .{c}:has(.{c}__radio--f:checked) .{c}__f { display: inline; }",
        ".{c}__facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 96px), 1fr)); gap: calc(10px * var(--_k)) 16px; margin: 0; }  .{c}__fact { min-width: 0; }  .{c}__term { color: var(--_mut); font-size: 13px; }  .{c}__value { margin: 0; font-weight: 600; overflow-wrap: anywhere; }",
        # the hours as columns: a named region that takes focus, so the arrow keys can scroll it
        ".{c}__scroll { position: relative; overflow-x: auto; border-radius: min(var(--_r), 6px); }",
        ".{c}__scroll:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        ".{c}__track { position: relative; min-inline-size: calc(var(--_n) * 72px); padding-block-end: 4px; }  .{c}__hours { display: grid; grid-template-columns: repeat(var(--_n), minmax(0, 1fr)); margin: 0; padding: 0; list-style: none; }",
        ".{c}__hour { position: relative; display: grid; justify-items: center; align-content: start; gap: 4px; min-width: 0; padding-inline: 4px; text-align: center; }  .{c}__at, .{c}__rain { color: var(--_mut); font-size: 12px; line-height: 16px; }  .{c}__at { white-space: nowrap; }",
        ".{c}__deg { font-size: 15px; font-weight: 600; white-space: nowrap; }  .{c}__word { display: grid; justify-items: center; gap: 4px; min-width: 0; max-inline-size: 100%; font-size: 12px; line-height: 16px; overflow-wrap: anywhere; hyphens: auto; }",
        # the line: --_y is a point's place from the top of the plot, 0 to 100; the number sits above its point with a halo
        ".{c}__line { position: absolute; inset-block-start: 46px; inset-inline: 0; display: block; inline-size: 100%; block-size: 56px; overflow: visible; color: var(--_acc); }  .{c}:dir(rtl) .{c}__line { transform: scaleX(-1); }",
        ".{c}__hours--curve .{c}__deg { position: absolute; z-index: 1; inset-block-start: calc(18px + var(--_y) * .56px); inset-inline: 0; text-shadow: 0 1px 2px var(--_sf), 0 -1px 2px var(--_sf), 2px 0 2px var(--_sf), -2px 0 2px var(--_sf); }  .{c}__hours--curve .{c}__word { margin-block-start: 96px; }",
        ".{c}__hours--curve .{c}__hour::after { content: \"\"; position: absolute; inset-block-start: calc(42px + var(--_y) * .56px); inset-inline-start: calc(50% - 4px); inline-size: 8px; block-size: 8px; border-radius: 50%; background-color: var(--_acc); }  .{c}__hours--curve .{c}__hour--none::after { content: none; }",
        # the hours as a list, one line each
        ".{c}__hours--rows { grid-template-columns: minmax(0, 1fr); }  .{c}__hours--rows .{c}__hour { grid-template-columns: 40px 40px minmax(0, 1fr) auto; align-items: center; justify-items: start; gap: 8px; padding: calc(7px * var(--_k)) 0; text-align: start; }",
        ".{c}__hours--rows .{c}__hour + .{c}__hour { border-block-start: 1px solid var(--_bd); }  .{c}__hours--rows .{c}__word { grid-template-columns: auto minmax(0, 1fr); align-items: center; justify-items: start; gap: 8px; font-size: 13px; line-height: 18px; }  .{c}__hours--rows .{c}__at { font-size: 13px; }",
        # the days: a real table; the bar between low and high is decoration beside the two numbers
        ".{c}__days { inline-size: 100%; border-collapse: collapse; }  .{c}__col { padding-block: 0 calc(6px * var(--_k)); padding-inline: 0 12px; color: var(--_mut); font-size: 12px; font-weight: 500; line-height: 16px; text-align: start; }  .{c}__day, .{c}__cell { padding-block: calc(8px * var(--_k)); padding-inline: 0 12px; border-block-start: 1px solid var(--_bd); font-weight: 400; text-align: start; }",
        ".{c}__col--num, .{c}__cell--num { text-align: end; white-space: nowrap; }  .{c}__col--high, .{c}__cell--high { inline-size: 38%; padding-inline-end: 0; }  .{c}__day { font-weight: 600; white-space: nowrap; }  .{c}__cell--low { color: var(--_mut); }",
        ".{c}__days .{c}__word { grid-template-columns: auto minmax(0, 1fr); align-items: center; justify-items: start; gap: 8px; font-size: 14px; line-height: 20px; }",
        ".{c}__reach { display: flex; align-items: center; justify-content: flex-end; gap: 12px; font-weight: 600; }  .{c}__bar { position: relative; flex: 1 1 auto; block-size: 4px; border-radius: 999px; background-color: var(--_bd); }",
        ".{c}__bar::before { content: \"\"; position: absolute; inset-block: 0; inset-inline: calc(var(--_s) * 1%) calc(var(--_e) * 1%); min-inline-size: 4px; border-radius: inherit; background-color: var(--_acc); }  .{c}__top { min-inline-size: 36px; text-align: end; }",
        # when it was updated, and the unit
        ".{c}__foot { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; }  .{c}__upd { display: flex; align-items: center; gap: 6px; margin: 0; color: var(--_mut); font-size: 13px; }  .{c}--stale .{c}__upd { color: var(--_fg); font-weight: 600; }",
        ".{c}__units { display: flex; gap: 2px; min-inline-size: 0; margin: 0; margin-inline-start: auto; padding: 0; border: 0; }  .{c}__opt { position: relative; display: grid; place-items: center; min-inline-size: 36px; min-block-size: 36px; cursor: pointer; }",
        ".{c}__radio { position: absolute; inset: 0; inline-size: 100%; block-size: 100%; margin: 0; opacity: 0; cursor: pointer; }",
        ".{c}__unit { padding: 4px 8px; border-radius: min(var(--_r), 6px); color: var(--_mut); font-size: 13px; font-weight: 600; transition: background-color .15s, color .15s; }",
        ".{c}__opt:hover .{c}__unit { background-color: color-mix(in srgb, var(--_fg) 8%, var(--_sf)); color: var(--_fg); }",
        ".{c}__opt:active .{c}__unit { background-color: color-mix(in srgb, var(--_fg) 14%, var(--_sf)); }",
        ".{c}__radio:checked + .{c}__unit { background-color: var(--_on); color: var(--_onfg); }",
        ".{c}__radio:focus-visible + .{c}__unit { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        ".{c}__btn { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: max(36px, calc(36px * var(--_k))); padding: 0 calc(14px * var(--_k)); border: 1px solid var(--_mut); border-radius: min(var(--_r), 8px); background-color: transparent; color: var(--_fg); font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s, border-color .15s; }",
        ".{c}__btn:hover { border-color: var(--_fg); background-color: color-mix(in srgb, var(--_fg) 8%, var(--_sf)); }",
        ".{c}__btn:active { background-color: color-mix(in srgb, var(--_fg) 14%, var(--_sf)); }",
        ".{c}__btn:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        # nothing to show: what happened, and one button
        ".{c}__fail { display: grid; justify-items: start; gap: calc(12px * var(--_k)); }  .{c}__error { display: flex; gap: 10px; margin: 0; }",
        ".{c}__bones { display: grid; gap: calc(12px * var(--_k)); }  .{c}__bone { inline-size: 100%; block-size: 14px; border-radius: 6px; background-color: color-mix(in srgb, var(--_fg) 14%, var(--_sf)); animation: {c}-wait 1.4s ease-in-out infinite alternate; }  .{c}__bone--tall { inline-size: 36%; block-size: 44px; }  .{c}__bone--short { inline-size: 60%; }",
        "@keyframes {c}-wait { to { opacity: .5; } }",
        ".{c}__sr { " + _HIDE + " }",
    ]
    lines += L.get("extra", [])
    lines += [
        # under 380px the bar goes; under 300px the icons in the table and the list go too: the numbers and the words stay
        "@container (max-width: 380px) { .{c}__bar { display: none; }  .{c}__col--high, .{c}__cell--high { inline-size: auto; } }",
        "@container (max-width: 300px) { .{c}__days .{c}__ico, .{c}__hours--rows .{c}__ico { display: none; }  .{c}__days .{c}__word, .{c}__hours--rows .{c}__word { grid-template-columns: minmax(0, 1fr); font-size: 13px; }  .{c}__days :is(.{c}__col, .{c}__day, .{c}__cell):not(:last-child) { padding-inline-end: 8px; } }",
        "@media (pointer: coarse) { .{c}__opt { min-inline-size: 44px; min-block-size: 44px; }  .{c}__btn { min-height: 44px; } }",
        "@media (prefers-reduced-motion: reduce) { .{c}__bone { animation: none; }  .{c}__unit, .{c}__btn { transition: none; } }",
        "@media (forced-colors: active) { .{c} { border: 1px solid CanvasText; }  .{c}__alert { border-width: 2px; }  .{c}__bar { background-color: GrayText; }  .{c}__bar::before, .{c}__hours--curve .{c}__hour::after { background-color: CanvasText; }  "
        ".{c}__radio:checked + .{c}__unit { forced-color-adjust: none; background-color: Highlight; color: HighlightText; }  .{c}__radio:focus-visible + .{c}__unit, .{c}__btn:focus-visible, .{c}__scroll:focus-visible { outline-color: Highlight; }  .{c}__bone { background-color: GrayText; } }",
    ]
    return "\n".join(lines).replace("{c}", f"wx-{L['id']}")


# ------------------------------------------------------------------ the content model and its renderer
# Every place and every number here is invented. Temperatures are whole degrees Celsius; render() writes both units.
# hours: [time, icon, word, temperature, rain chance]; days: [name, ISO date, icon, word, rain chance, low, high].
# None is a value the service didn't send.
HOURS = [["10:00", "rain", "Light rain", 18, 60], ["11:00", "rain", "Light rain", 18, 55], ["12:00", "cloud", "Cloudy", 19, 30],
         ["13:00", "partly", "Sunny spells", 21, 10], ["14:00", "partly", "Sunny spells", 20, 10], ["15:00", "cloud", "Cloudy", 19, 20]]
DAYS = [["Thu", "2027-06-17", "rain", "Light rain", 60, 12, 21], ["Fri", "2027-06-18", "partly", "Sunny spells", 10, 11, 23], ["Sat", "2027-06-19", "sun", "Sunny", 0, 14, 26],
        ["Sun", "2027-06-20", "storm", "Storms", 80, 15, 22], ["Mon", "2027-06-21", "cloud", "Cloudy", 20, 10, 18]]
BASE = dict(
    place="Port Linden", zone="Times are local to Port Linden, 8 hours ahead of you",
    icon="rain", cond="Light rain", temp=18, high=21, low=12, high_text="High {t}", low_text="Low {t}",
    facts=[["Feels like", 16], ["Rain chance", "60%"], ["Wind", "14 km/h, south-west"]],
    hours=HOURS, hours_label="Hourly forecast, {place}", rain_text="{n}% rain", percent="{n}%",
    days=DAYS, days_label="Daily forecast, {place}", cols=["Day", "Weather", "Rain", "Low", "High"],
    updated="Updated {t}", updated_at="09:40", updated_iso="2027-06-17T09:40+01:00",
    stale_text="Last updated {t}", stale_at="3 hours ago, at 06:40", stale_iso="2027-06-17T06:40+01:00", refresh="Refresh",
    warn_title="Severe weather warning: wind", warn_text="Gusts up to 110 km/h, 14:00 to 21:00. Stay away from the sea front.",
    error_text="Couldn't load the forecast. The weather service didn't answer.", retry="Retry",
    nowhere_title="Weather", nowhere_text="No place chosen. Location is off, so there is nothing to look up yet.", choose="Choose a place",
    loading_text="Loading forecast…", no_data="No data", unit_label="Temperature unit", unit="c", view="",
    units_on=True, hl_on=True, facts_on=False, zone_on=False, warn=False, stale=False, error=False, nowhere=False, loading=False,
)


def esc(s):
    return _h.escape(str(s))


def fahrenheit(c):
    """Whole degrees, rounded; the same integer arithmetic as the browser renderer."""
    return (9 * c + 2) // 5 + 32


def _num(n):
    return ("−" if n < 0 else "") + str(abs(n)) + "°"


def _render(look, m, uid):
    c = f"wx-{look['id']}"
    fail = m["error"] or m["nowhere"]

    def ico(name):
        return ICO.replace("{c}", c).replace("{p}", ICONS[name]) if name else ""

    def deg(n, full=False):
        """A temperature: both units when there is a choice, else one, with its letter on the main reading."""
        if n is None:
            return f'<span aria-hidden="true">–</span><span class="{c}__sr">{esc(m["no_data"])}</span>'
        f = fahrenheit(n)
        if m["units_on"]:
            return f'<span class="{c}__c">{_num(n)}</span><span class="{c}__f">{_num(f)}</span>'
        letter = m["unit"].upper() if full else ""
        return f'<span class="{c}__v">{_num(f if m["unit"] == "f" else n)}{letter}</span>'

    def put(text, inner):
        return esc(text).replace("{t}", inner)

    attrs = f'class="{c}{f" {c}--stale" if m["stale"] and not fail and not m["loading"] else ""}"'
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    place = m["nowhere_title"] if m["nowhere"] else m["place"]
    out = [f'<article {attrs} aria-labelledby="{uid}-place">', f'  <header class="{c}__head">', f'    <h3 class="{c}__place" id="{uid}-place">{esc(place)}</h3>']
    if m["zone_on"] and m["zone"] and not fail and not m["loading"]:
        out.append(f'    <p class="{c}__zone">{esc(m["zone"])}</p>')
    out.append("  </header>")

    if m["loading"]:
        out.append(f'  <div class="{c}__bones" aria-busy="true">')
        for b in BONES:
            out.append(f'    <span class="{c}__bone{f" {c}__bone--{b}" if b else ""}" aria-hidden="true"></span>')
        return out + ["  </div>", f'  <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>', "</article>"]
    if fail:
        return out + [f'  <div class="{c}__fail">',
                      f'    <p class="{c}__error" id="{uid}-error" role="status">{ico("pin" if m["nowhere"] else "alert")}<span>{esc(m["nowhere_text"] if m["nowhere"] else m["error_text"])}</span></p>',
                      f'    <button class="{c}__btn" type="button" aria-describedby="{uid}-error">{esc(m["choose"] if m["nowhere"] else m["retry"])}</button>',
                      "  </div>", "</article>"]

    if m["warn"]:
        out.append(f'  <p class="{c}__alert">{ico("alert")}<span><strong class="{c}__strong">{esc(m["warn_title"])}</strong> {esc(m["warn_text"])}</span></p>')
    out += [f'  <div class="{c}__now">', f'    <p class="{c}__temp">{deg(m["temp"], True)}</p>']
    hl = ""
    if m["hl_on"]:
        hl = f' <span class="{c}__range"><span>{put(m["high_text"], deg(m["high"]))}</span> <span>{put(m["low_text"], deg(m["low"]))}</span></span>'
    out += [f'    <p class="{c}__words"><span class="{c}__cond">{ico(m["icon"])}{esc(m["cond"])}</span>{hl}</p>', "  </div>"]

    if m["facts_on"] or look.get("facts"):
        out.append(f'  <dl class="{c}__facts">')
        for term, value in m["facts"]:
            v = esc(value) if isinstance(value, str) else deg(value)
            out.append(f'    <div class="{c}__fact"><dt class="{c}__term">{esc(term)}</dt><dd class="{c}__value">{v}</dd></div>')
        out.append("  </dl>")

    view = m["view"] or look["view"]
    if view in ("strip", "curve", "rows"):
        hours, n = m["hours"], len(m["hours"])
        label = esc(m["hours_label"].replace("{place}", m["place"]))
        known = [h[3] for h in hours if h[3] is not None]
        top, span = (max(known), max(known) - min(known)) if known else (0, 0)
        ys = [50 if h[3] is None or not span else (top - h[3]) * 100 // span for h in hours]
        pad = "  " if view == "rows" else "      "
        if view == "rows":
            out.append(f'  <ol class="{c}__hours {c}__hours--rows" role="list" aria-label="{label}">')
        else:
            out += [f'  <div class="{c}__scroll" role="region" aria-label="{label}" tabindex="0">', f'    <div class="{c}__track" style="--_n: {n}">']
            if view == "curve":
                d, pen = "", "M"
                for i, h in enumerate(hours):
                    if h[3] is None:
                        pen = "M"   # a gap in the data is a gap in the line
                        continue
                    d += f"{pen}{i * 100 + 50} {ys[i]}"
                    pen = "L"
                out.append("      " + LINE.replace("{c}", c).replace("{w}", str(n * 100)).replace("{p}", d))
            out.append(f'      <ol class="{c}__hours{f" {c}__hours--curve" if view == "curve" else ""}" role="list">')
        for i, (at, icon, word, temp, rain) in enumerate(hours):
            none = f" {c}__hour--none" if temp is None else ""
            y = f' style="--_y: {ys[i]}"' if view == "curve" else ""
            t = deg(temp) if temp is not None else '<span aria-hidden="true">–</span>'
            r = f'<span class="{c}__rain">{esc(m["rain_text"].replace("{n}", str(rain)))}</span>' if rain is not None else ""
            out.append(f'{pad}  <li class="{c}__hour{none}"{y}><time class="{c}__at" datetime="{esc(at)}">{esc(at)}</time> <span class="{c}__deg">{t}</span> '
                       f'<span class="{c}__word">{ico(icon)}<span>{esc(word)}</span></span> {r}</li>')
        out.append(f"{pad}</ol>")
        if view != "rows":
            out += ["    </div>", "  </div>"]
    elif view == "days":
        days, cols = m["days"], m["cols"]
        lows, highs = [d[5] for d in days if d[5] is not None], [d[6] for d in days if d[6] is not None]
        lo, hi = (min(lows), max(highs)) if lows and highs else (0, 0)
        out += [f'  <table class="{c}__days">', f'    <caption class="{c}__sr">{esc(m["days_label"].replace("{place}", m["place"]))}</caption>',
                f'    <thead><tr><th class="{c}__col" scope="col">{esc(cols[0])}</th><th class="{c}__col" scope="col">{esc(cols[1])}</th>'
                f'<th class="{c}__col {c}__col--num" scope="col">{esc(cols[2])}</th><th class="{c}__col {c}__col--num" scope="col">{esc(cols[3])}</th>'
                f'<th class="{c}__col {c}__col--num {c}__col--high" scope="col">{esc(cols[4])}</th></tr></thead>', "    <tbody>"]
        for name, iso, icon, word, rain, low, high in days:
            r = esc(m["percent"].replace("{n}", str(rain))) if rain is not None else f'<span aria-hidden="true">–</span><span class="{c}__sr">{esc(m["no_data"])}</span>'
            bar = ""
            if low is not None and high is not None and hi > lo:
                bar = f'<span class="{c}__bar" aria-hidden="true" style="--_s: {(low - lo) * 100 // (hi - lo)}; --_e: {(hi - high) * 100 // (hi - lo)}"></span>'
            out.append(f'      <tr><th class="{c}__day" scope="row"><time datetime="{esc(iso)}">{esc(name)}</time></th><td class="{c}__cell"><span class="{c}__word">{ico(icon)}<span>{esc(word)}</span></span></td>'
                       f'<td class="{c}__cell {c}__cell--num">{r}</td><td class="{c}__cell {c}__cell--num {c}__cell--low">{deg(low)}</td>'
                       f'<td class="{c}__cell {c}__cell--num {c}__cell--high"><span class="{c}__reach">{bar}<span class="{c}__top">{deg(high)}</span></span></td></tr>')
        out += ["    </tbody>", "  </table>"]

    s = "stale" if m["stale"] else "updated"
    time = f'<time datetime="{esc(m[s + "_iso"])}">{esc(m[s + "_at"])}</time>'
    out += [f'  <footer class="{c}__foot">',
            f'    <p class="{c}__upd">{ico("clock") if m["stale"] else ""}<span>{put(m["stale_text"] if m["stale"] else m["updated"], time)}</span></p>']
    if m["stale"]:
        out.append(f'    <button class="{c}__btn" type="button">{esc(m["refresh"])}<span class="{c}__sr">: {esc(m["place"])}</span></button>')
    if m["units_on"]:
        out.append(f'    <fieldset class="{c}__units"><legend class="{c}__sr">{esc(m["unit_label"])}</legend>')
        for u in ("c", "f"):
            on = " checked" if m["unit"] == u else ""
            out.append(f'      <label class="{c}__opt"><input class="{c}__radio {c}__radio--{u}" type="radio" name="{uid}-unit" value="{u}"{on}><span class="{c}__unit">°{u.upper()}</span></label>')
        out.append("    </fieldset>")
    return out + ["  </footer>", "</article>"]


def render(look, m, uid="weather"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts. uid prefixes the
    ids and names the unit radios, so two widgets on a page keep their own choice."""
    return "\n".join(_render(look, {**BASE, **m}, uid))


def named(html):
    """The widget is an article named by its place; it shows a temperature with its condition in words and when it was
    updated, or says that it is loading or why it can't; every icon is hidden and every button and region has a name."""
    if not _re.search(r'<article [^>]*aria-labelledby="[^"]+"', html) or not _re.search(r'__place" id="[^"]+">[^<\s]', html):
        return False
    if "__bones" in html:
        return bool(_re.search(r'role="status">[^<\s]', html))
    if _re.search(r"<button [^>]*>\s*<", html) or _re.search(r'<svg (?![^>]*aria-hidden="true")', html):
        return False
    if "__fail" in html:
        return bool(_re.search(r'__error" id="[^"]+" role="status"><svg .*?</svg><span>[^<\s]', html))
    if not _re.search(r'__temp"><span [^>]*>(?:−?\d|–)', html) or not _re.search(r'__cond">(?:<svg .*?</svg>)?[^<\s]', html):
        return False
    if any(not _re.search(r'__word">(?:<svg .*?</svg>)?<span>[^<\s]', li) for li in _re.findall(r'<li .*?</li>', html)):
        return False
    return bool(_re.search(r'__upd">.*?<time datetime="[^"]+">[^<\s]', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("container-type", "__alert", "__radio--f:checked", "display: none", "__facts", "__scroll", "__hours--curve", "__hours--rows", "__days", "__bar", "__radio:checked", "--stale", "__fail",
                "__bone", ":hover", ":active", "focus-visible", ":dir(rtl)", "@container", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
NIGHT = dict(icon="moon", cond="Clear night", temp=11, high=21, low=8, facts=[["Feels like", 9], ["Rain chance", "0%"], ["Wind", "6 km/h, north"]],
             updated_at="21:40", updated_iso="2027-06-17T21:40+01:00",
             hours=[["22:00", "moon", "Clear", 11, 0], ["23:00", "moon", "Clear", 10, 0], ["00:00", "cloud", "Cloudy", 10, 10],
                    ["01:00", "cloud", "Cloudy", 9, 10], ["02:00", "fog", "Fog", 8, 5], ["03:00", "fog", "Fog", 8, 5]])
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="night", name="Night", m=NIGHT),
    dict(id="warning", name="Warning", m=dict(warn=True)),
    dict(id="stale", name="Out of date", m=dict(stale=True)),
    dict(id="error", name="Error", m=dict(error=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "warning", "stale", "error", "loading")
# hover is shown on the unit that isn't chosen, focus on the one that is (the fieldset's first child is its legend)
FORCE_FIRST = ("__opt", "__radio", {"hover": ":last-child", "focus": ":nth-child(2)"})

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        place="Llanfair Harbour and the Northern Breakwater Observation Point", cond="Patchy light rain with drizzle and sunny spells", facts_on=True,
        facts=[["Feels like", 16], ["Chance of rain this hour", "60%"], ["Wind", "14 km/h, gusting to 32 km/h from the south-west"]],
        hours=[["10:00", "rain", "Patchy light drizzle", 18, 60], ["11:00", "rain", "Light rain", 18, 55], ["12:00", "cloud", "Mostly overcast", 19, 30],
               ["13:00", "partly", "Sunny spells", 21, 10], ["14:00", "storm", "Thunderstorms", 20, 90], ["15:00", "cloud", "Cloudy", 19, 20]],
        days=[["Thu", "2027-06-17", "rain", "Patchy light drizzle", 60, 12, 21]] + DAYS[1:3] + [["Sun", "2027-06-20", "storm", "Thunderstorms and hail", 100, 15, 22]] + DAYS[4:])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", zone="Ortszeit Port Linden, Ihnen 8 Stunden voraus", cond="Leichter Regen", high_text="Höchstwert {t}", low_text="Tiefstwert {t}",
        facts=[["Gefühlte Temperatur", 16], ["Regenwahrscheinlichkeit", "60 %"], ["Wind", "14 km/h aus Südwest"]],
        hours=[["10:00", "rain", "Leichter Regen", 18, 60], ["11:00", "rain", "Leichter Regen", 18, 55], ["12:00", "cloud", "Bewölkt", 19, 30],
               ["13:00", "partly", "Teils sonnig", 21, 10], ["14:00", "partly", "Teils sonnig", 20, 10], ["15:00", "cloud", "Bewölkt", 19, 20]],
        days=[["Do.", "2027-06-17", "rain", "Leichter Regen", 60, 12, 21], ["Fr.", "2027-06-18", "partly", "Teils sonnig", 10, 11, 23], ["Sa.", "2027-06-19", "sun", "Sonnig", 0, 14, 26],
              ["So.", "2027-06-20", "storm", "Gewitter", 80, 15, 22], ["Mo.", "2027-06-21", "cloud", "Bewölkt", 20, 10, 18]],
        hours_label="Stündliche Vorhersage, {place}", days_label="Tägliche Vorhersage, {place}", cols=["Tag", "Wetter", "Regen", "Tief", "Hoch"], rain_text="{n} % Regen", percent="{n} %",
        updated="Aktualisiert um {t}", updated_at="09:40 Uhr", stale_text="Zuletzt aktualisiert {t}", stale_at="vor 3 Stunden, um 06:40 Uhr", refresh="Aktualisieren",
        warn_title="Unwetterwarnung: Sturm", warn_text="Böen bis 110 km/h, 14:00 bis 21:00 Uhr. Meiden Sie die Uferpromenade.",
        error_text="Die Vorhersage konnte nicht geladen werden. Der Wetterdienst hat nicht geantwortet.", retry="Erneut versuchen",
        nowhere_title="Wetter", nowhere_text="Kein Ort ausgewählt. Der Standort ist ausgeschaltet.", choose="Ort auswählen",
        loading_text="Vorhersage wird geladen…", no_data="Keine Daten", unit_label="Temperatureinheit")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", place="بورت ليندن", zone="الأوقات بتوقيت بورت ليندن، قبلك بـ 8 ساعات", cond="مطر خفيف", high_text="العظمى {t}", low_text="الصغرى {t}",
        facts=[["المحسوسة", 16], ["احتمال المطر", "60%"], ["الرياح", "14 كم/س، جنوبية غربية"]],
        hours=[["10:00", "rain", "مطر خفيف", 18, 60], ["11:00", "rain", "مطر خفيف", 18, 55], ["12:00", "cloud", "غائم", 19, 30],
               ["13:00", "partly", "مشمس جزئيًا", 21, 10], ["14:00", "partly", "مشمس جزئيًا", 20, 10], ["15:00", "cloud", "غائم", 19, 20]],
        days=[["الخميس", "2027-06-17", "rain", "مطر خفيف", 60, 12, 21], ["الجمعة", "2027-06-18", "partly", "مشمس جزئيًا", 10, 11, 23], ["السبت", "2027-06-19", "sun", "مشمس", 0, 14, 26],
              ["الأحد", "2027-06-20", "storm", "عواصف", 80, 15, 22], ["الاثنين", "2027-06-21", "cloud", "غائم", 20, 10, 18]],
        hours_label="توقعات الساعات، {place}", days_label="توقعات الأيام، {place}", cols=["اليوم", "الطقس", "المطر", "الصغرى", "العظمى"], rain_text="مطر {n}%",
        updated="آخر تحديث {t}", stale_text="آخر تحديث {t}", stale_at="قبل 3 ساعات، في 06:40", refresh="تحديث",
        warn_title="تحذير من طقس شديد: رياح", warn_text="هبّات تصل إلى 110 كم/س من 14:00 إلى 21:00. ابتعد عن الواجهة البحرية.",
        error_text="تعذّر تحميل التوقعات. لم تستجب خدمة الطقس.", retry="إعادة المحاولة",
        nowhere_title="الطقس", nowhere_text="لم يتم اختيار مكان. خدمة الموقع متوقفة.", choose="اختر مكانًا",
        loading_text="جارٍ تحميل التوقعات…", no_data="لا توجد بيانات", unit_label="وحدة الحرارة")),
]

CONTROLS = [
    dict(id="view", name="Forecast", default="auto", options=[
        dict(id="auto", name="As drawn", m={}),
        dict(id="days", name="Days", m=dict(view="days")),
        dict(id="curve", name="Line", m=dict(view="curve")),
        dict(id="strip", name="Hours", m=dict(view="strip")),
        dict(id="rows", name="List", m=dict(view="rows")),
        dict(id="none", name="None", m=dict(view="none"))]),
]

PARTS = [
    dict(id="units", name="Unit choice", on=True, m=dict(units_on=True), off=dict(units_on=False)),
    dict(id="range", name="High and low", on=True, m=dict(hl_on=True), off=dict(hl_on=False)),
    dict(id="facts", name="Details", m=dict(facts_on=True)),   # off leaves the look's own choice: Station report always has them
    dict(id="zone", name="Time zone line", m=dict(zone_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Place, temperature, condition, updated", "the condition is always a word, and the time it was updated is always shown")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(facts_on=True, zone_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__place": "left", "__zone": "left", "__temp": "right", "__cond": "left", "__range": "left", "__term": "left", "__value": "right", "__day": "left", "__word": "left", "__bar": "right",
                 "__upd": "left", "__unit": "right"}
ANATOMY_PICK = {"__term": 0, "__value": 2, "__day": 0, "__word": 1, "__bar": 0, "__unit": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the forecast control, then state, then the parts switched on.
    The page's render-weather.js composes the same way; tools/check.py compares the two."""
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
    """What render-weather.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, ico=ICO, line=LINE, bones=BONES,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], view=L["view"], facts=bool(L.get("facts"))) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_LONG, _DE, _AR = CONTENT[0]["m"], CONTENT[1]["m"], CONTENT[2]["m"]
GAPS = dict(hours=[HOURS[0], HOURS[1], ["12:00", "", "No data", None, None], ["13:00", "", "No data", None, None], HOURS[4], HOURS[5]],
            days=[DAYS[0], DAYS[1], ["Sat", "2027-06-19", "", "No data", None, None, None], DAYS[3]])
FREEZE = dict(icon="snow", cond="Snow", temp=-38, high=-29, low=-41, facts=[["Feels like", -52], ["Rain chance", "0%"], ["Wind", "120 km/h, north"]],
              hours=[["10:00", "snow", "Snow", -38, 0], ["11:00", "snow", "Snow", -36, 0], ["12:00", "wind", "Gales", -33, 0], ["13:00", "cloud", "Cloudy", -29, 0], ["14:00", "snow", "Snow", -31, 0], ["15:00", "snow", "Snow", -35, 0]],
              days=[["Thu", "2027-06-17", "snow", "Snow", 0, -41, -29], ["Fri", "2027-06-18", "wind", "Gales", 0, -38, -12], ["Sat", "2027-06-19", "cloud", "Cloudy", 0, -9, 2]])
HEAT = dict(icon="sun", cond="Sunny", temp=48, high=50, low=38, unit="f", facts=[["Feels like", 53], ["Rain chance", "0%"], ["Wind", "9 km/h, east"]],
            hours=[["10:00", "sun", "Sunny", 44, 0], ["11:00", "sun", "Sunny", 46, 0], ["12:00", "sun", "Sunny", 48, 0], ["13:00", "sun", "Sunny", 50, 0], ["14:00", "sun", "Sunny", 50, 0], ["15:00", "sun", "Sunny", 49, 0]],
            days=[["Thu", "2027-06-17", "sun", "Sunny", 0, 38, 50], ["Fri", "2027-06-18", "sun", "Sunny", 0, 36, 49], ["Sat", "2027-06-19", "wind", "Dust", 0, 35, 45]])
LONG_DAY = HOURS + [["16:00", "cloud", "Cloudy", 18, 20], ["17:00", "rain", "Light rain", 17, 45], ["18:00", "rain", "Rain", 16, 70],
                    ["19:00", "rain", "Rain", 15, 75], ["20:00", "cloud", "Cloudy", 14, 30], ["21:00", "moon", "Clear", 13, 10]]
EDGES = [
    dict(id="units", title="Celsius or Fahrenheit", why="“30°” is a beach day in one unit and frost in the other, and a unit guessed from the browser's language is wrong for anyone who has moved or travels.",
         rule="The unit is two native radios in a fieldset. Both values are in the markup; the one that isn't chosen is display: none, so it is neither seen nor read. The chosen unit is a solid fill, not a tint. Without the choice, the main reading carries its letter. Save the choice in your own settings: the widget stores nothing.",
         ms=[dict(unit="f"), dict(units_on=False)]),
    dict(id="condition-as-text", title="The condition is a word", why="A small cloud with two lines under it could be rain, drizzle or fog, and to a screen reader an icon is nothing at all.",
         rule="Every icon has its word beside or under it: for now, for each hour and for each day. The icon is hidden from screen readers, so the condition is said once.",
         ms=[dict(view="strip")]),
    dict(id="missing-data", title="A value is missing", why="Services skip hours and drop fields. A blank reads as a layout bug, and a 0 in place of nothing is a wrong forecast.",
         rule="A missing hour or day keeps its place and says No data; a missing number is a dash that is read as “No data”. It is never 0 and never yesterday's number. In the temperature line a gap in the data is a gap in the line.",
         ms=[dict(GAPS, view="curve"), dict(GAPS, view="days")]),
    dict(id="stale-data", title="The data is old", why="A phone wakes up offline and shows this morning's forecast as if it were now. People dress for it.",
         rule="The last reading stays, and the line under it changes from “Updated 09:40” to “Last updated 3 hours ago, at 06:40” in bold with a clock, next to a Refresh button. Pick the age that counts as old for your service; past a day, show the error instead.",
         ms=[dict(stale=True)]),
    dict(id="no-location", title="No location", why="Location is often refused, and a widget that then shows a default city shows a stranger's weather.",
         rule="With no place there is no forecast: the widget says so and offers Choose a place. It never guesses a city and never asks for location on page load; ask only after the person presses the button.",
         ms=[dict(nowhere=True)]),
    dict(id="extreme-values", title="−41° and 122°", why="Layouts are drawn with “18°”. A minus sign or a third digit pushes the high out of its column or cuts the big number.",
         rule="Negative numbers use a real minus sign, and every column holds three digits and a sign. The large numeral scales with its container. The bars and the line are scaled to the values shown, so a week below zero still draws.",
         ms=[FREEZE, HEAT]),
    dict(id="rain-chance", title="Chance of rain", why="A blue bar with no number is unreadable, and “60%” on its own could be humidity, cloud or battery.",
         rule="Rain is always a number with its word: “60% rain” under an hour, a Rain column in the table, Rain chance in the details. 0% is written, not hidden: it answers the question. It is a chance, not an amount.",
         ms=[dict(view="days", facts_on=True)]),
    dict(id="time-zone", title="Whose 14:00 is it?", why="A forecast for a city eight hours away lists hours that are already past, or not yet today, for the person reading.",
         rule="Hours are always the place's own time. When that differs from the reader's, a line under the name says so and by how much. Leave the line out when both are the same.",
         ms=[dict(zone_on=True, view="strip")]),
    dict(id="hourly-scroll", title="More hours than fit", why="Twelve hours squeezed into a card are unreadable, and a strip that only scrolls by touch is closed to a keyboard.",
         rule="Each hour keeps 72px. When they don't fit, the strip scrolls inside its own region, which is named and takes focus, so the arrow keys scroll it. The page never scrolls sideways. In the list view the hours are lines instead and nothing scrolls.",
         ms=[dict(view="strip", hours=LONG_DAY)]),
    dict(id="severe-warning", title="Severe weather warning", why="A red tint or a small icon beside the temperature is missed by the people who most need it.",
         rule="The warning sits above the temperature with a full edge, a triangle and the word “warning”, then what, how strong, from when to when, and what to do. It isn't dismissible. If it arrives while the page is open, your code puts the same text in a role=\"alert\" once.",
         ms=[dict(warn=True)]),
    dict(id="long-place", title="Long place names", why="Two towns can share the first twenty letters. An ellipsis hides the part that tells them apart.",
         rule="The name wraps and is never cut, and the parts under it move down. Long conditions wrap too, inside their own column.",
         ms=[dict(place=_LONG["place"], cond=_LONG["cond"])]),
    dict(id="touch-size", title="Touch targets", why="°C and °F are two small letters side by side: easy to miss, and easy to hit the wrong one.",
         rule="Each unit is a 36px square around its letters, 44px where the pointer is coarse, and the whole square is the radio. Refresh, Retry and Choose a place grow the same way.",
         ms=[dict(stale=True, view="none")]),
    dict(id="translation", title="30% longer when translated", why="“Low 12°” becomes “Tiefstwert 12°” and “Refresh” becomes “Aktualisieren”.",
         rule="Labels wrap, nothing has a fixed height, and the order of words and numbers comes from the sentence, not from the layout. Write times and percentages as the language does (“60 %”, “09:40 Uhr”), and set lang on the article.",
         ms=[dict(_DE)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic the day runs from right to left. A line that isn't mirrored warms up while the numbers cool down, and “−5°” can come out as “5−°”.",
         rule="The layout uses logical properties and the line is mirrored with dir=\"rtl\", so each point stays over its hour. Each temperature is isolated and kept left-to-right, so the minus sign stays in front.",
         ms=[dict(_AR, view="curve")]),
    dict(id="narrow", title="320px screens", why="A phone leaves about 288px. A week table drawn for a desktop card pushes the high, the number people look for, off the edge.",
         rule="Under 380px of inner width the bar between low and high goes; under 300px the icons in the table and the list go too. The words and every number stay. Side-by-side parts stack.",
         ms=[dict(width="narrow", view="days")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so the chosen unit, the bars and the dark surface would vanish.",
         rule="Under forced-colors: active the widget gets a border, the chosen unit is drawn in Highlight, the bars and points in system colours, the warning keeps a 2px edge, and focus rings use Highlight. Icons follow the text colour.",
         ms=[dict(warn=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Drifting clouds and falling rain are motion behind text that people are trying to read.",
         rule="The weather never moves. Only the loading bones pulse, and with prefers-reduced-motion: reduce they hold still. The loading sentence is said either way.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["The weather where something happens: a trip, an event, a site, a delivery.",
         "Context beside a decision: go outside, move the work, pack a coat.",
         "One place at a time. The numbers come from your weather service; the widget only shows them."],
    avoid=[("Several numbers that aren't weather", "stat tiles"),
           ("A long history of measurements", "a chart or a table"),
           ("A warning about your own product", "an alert"),
           ("Many places to compare or sort", "a table, or the Trip forecast pattern"),
           ("A background that rains or snows", "the condition as a word")],
    anatomy=[("Widget", "", "Required", "An <article> named by its place. Everything in it is about that place."),
             ("Place", "__place", "Required", "The heading. It wraps and is never cut. Set the heading level to fit the page."),
             ("Time zone", "__zone", "Optional", "Whose time the hours are in. Only when it differs from the reader's."),
             ("Warning", "__alert", "Optional", "A severe weather warning: the word, a triangle, and what, when and what to do."),
             ("Temperature", "__temp", "Required", "The current reading, in the chosen unit."),
             ("Condition", "__cond", "Required", "The weather in words, with an icon hidden from screen readers."),
             ("High and low", "__range", "Optional", "The day's two extremes, each with its word."),
             ("Detail label", "__term", "Optional", "The <dt> of each detail: Feels like, Rain chance, Wind."),
             ("Detail value", "__value", "Optional", "The <dd>, with its unit."),
             ("Day", "__day", "Optional", "The row header of the daily table: a <time> with its date."),
             ("Forecast word", "__word", "Optional", "The condition for an hour or a day. The hours are an ordered list; the days are a table."),
             ("Range bar", "__bar", "Optional", "Where the day sits in the week. Decoration beside the two numbers."),
             ("Updated", "__upd", "Required", "When the numbers were fetched, in a <time>. When they are old it says how old."),
             ("Unit", "__unit", "Optional", "°C or °F: two native radios in a named fieldset.")],
    keys=[("Tab / Shift+Tab", "Moves to the hourly strip where there is one, then Refresh when the data is old, then the unit. Nothing else is a stop."),
          ("← →", "On the strip: scroll it when the hours don't fit. On the unit: choose the other one (↑ ↓ do the same)."),
          ("Enter or Space", "Presses Refresh, Retry or Choose a place.")],
    sr=[("Widget", "“Article, Port Linden.” Then the place as a heading, the temperature, the condition and the high and low."),
        ("Now", "“18°. Light rain. High 21°. Low 12°.” Only the chosen unit is read; the icon isn't."),
        ("Hours", "“Hourly forecast, Port Linden, region. List, 6 items. 10:00, 18°, Light rain, 60% rain.”"),
        ("Days", "“Daily forecast, Port Linden, table.” Each cell with its day and its column: “Thu, High, 21°.”"),
        ("Unit", "“Temperature unit, group. °C, radio button, checked, 1 of 2.”"),
        ("Out of date", "“Last updated 3 hours ago, at 06:40. Refresh: Port Linden, button.”"),
        ("Missing value", "“No data.”"),
        ("Loading and error", "“Loading forecast…” or “Couldn't load the forecast. The weather service didn't answer.” The Retry button reads the reason with it.")],
    responsive=[("Width", "The widget fills its container up to its design width, 440 to 520px, and measures itself, not the screen."),
                ("Hours", "72px or more each. When they don't fit they scroll inside their region."),
                ("Days", "The range bar shows from 380px of inner width and the icons from 300px. The words and numbers always show."),
                ("Header row and Night panel", "One line, or two halves, from 440px and 420px of inner width. Below that the parts stack in reading order."),
                ("Zoom 200%", "Text wraps and the widget grows; no part has a fixed height."),
                ("Touch", "Units and buttons are at least 36px, and 44px where the pointer is coarse."),
                ("High contrast", "A border, the chosen unit in Highlight, bars and points in system colours.")],
    dos=[(dict(cond="3/10 PoP, SW 14", view="none"), "Don't show the service's codes or abbreviations as the condition.",
          dict(view="none"), "Do write the condition in the words people use."),
         (dict(updated_at="06:40", view="none"), "Don't show this morning's reading with only a clock time to give it away.",
          dict(stale=True, view="none"), "Do say how old it is and offer to refresh it."),
         (dict(hours=[[h[0], h[1], h[2], h[3] if h[3] else 0, 0] for h in GAPS["hours"]], view="strip"), "Don't fill a missing hour with 0°.",
          dict(GAPS, view="strip"), "Do keep its place and say there is no data.")],
)
