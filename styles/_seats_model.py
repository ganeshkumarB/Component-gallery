"""Seat pickers, covered end to end: one anatomy (a form whose seats are native checkboxes in a fieldset, grouped in
rows with a visible row letter; a word for the front of the room; a key made of the same shapes with words; one status
line for the limit and one for the summary beside the submit button), six looks, every state and the edge cases of
choosing seats. Rendered by render() here and, in the browser, by src/assets/js/render-seats.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <form class="seat-{look}" [lang] [dir] data-ug="seats" [data-max="4"] data-currency="GBP" [data-state] action method="post">
            <fieldset __map aria-describedby="{uid}-hint {uid}-error">
              <legend __title>Choose your seats</legend>
              [<p __sub>Screen 2 · Fri 12 Mar, 19:30</p>]
              [<p __hint id>Choose up to 4 seats.</p>]
              <div __fail role="alert" hidden> <svg __warn> <p __error id data-empty></p> </div>
              [<div __tools hidden> <button __button __best type="button">Best available</button> </div>]
              <div __scroll [role="region" aria-label="Seat map" tabindex="0"]> <div __plan [aria-busy]>
                <p __front>Screen</p>
                <div __row role="group" aria-label="Row A">
                  <span __letter aria-hidden>A</span>
                  <label __seat[ __seat--t2][ __seat--access]>
                    <input __input type="checkbox" name="seats" value="A3" data-price="1800" aria-label="Row A, seat 3, standard, £18.00" [checked] [disabled] [aria-disabled]>
                    <span __mark aria-hidden>3</span> </label>
                  <span __gap></span>  an aisle;  <span __gap __gap--seat></span>  a place with no seat
                  <span __letter __letter--end aria-hidden>A</span>
                </div> …
              </div> </div>
            </fieldset>
            [<ul __key aria-label="Key"> <li __keyitem> <span __mark [__mark--on | --taken | --access | --t2] aria-hidden></span> Available £18.00 </li> … </ul>]
            <div __foot>
              [<p __limit role="status" data-limit>You can choose up to 4 seats. Unselect one to choose another.</p>]
              <div __sum> <p __summary role="status" data-none data-one data-other>2 seats, £36.00</p> [<p __picked>C4, C5</p>] </div>
              <button __book type="submit">Continue</button>
            </div>
          </form>
The markup alone is a working form: every free seat is a checkbox named "Row C, seat 4, standard, £18.00", a taken
seat is a disabled checkbox whose name still says taken, and Continue posts the ticked values. seats.js adds the
limit (data-max), the live summary in the form's currency (data-currency, through Intl.NumberFormat), arrow keys with
one Tab stop for the whole map, and a ug:seats event; it stores and sends nothing. Prices are whole minor units
(data-price="1800"). Every venue, event, route and price here is invented.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         # a wheelchair space: head, body and seat, wheel
         "access": '<circle cx="10.5" cy="4.5" r="1.5"/><path d="M10.5 8v6h5l2.5 5"/><path d="M14.5 18a5.5 5.5 0 1 1-7-7.6"/>'}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# fit: what the map does when it is wider than its container. True: the seats shrink with the container, down to a
#   24px mark, and only then does the map scroll inside its wrapper. False: the seats keep their size and the wrapper
#   is a named, focusable scroll region (role="region", tabindex="0").
# root: the look's variables and surface, written into the root rule (--_w width, --_s a seat's cell, --_gap the room
#   around a mark inside its cell, --_r the mark's corners, --_rg the gap between rows, --_on / --_onfg the chosen
#   seat's fill and tick, --_cbg / --_cfg / --_chover Continue's fill, ink and hover, --_bad the error colour).
# rules: its own CSS, {c} = the look.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
ACCENT_BTN = ("--_cbg: var(--accent, #2f62e8); --_cfg: var(--on-accent, #ffffff); "
              "--_chover: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); ")
# the outline of a vehicle around the map, with the word for its front in the nose
HULL = [".{c}__plan { padding: calc(14px * var(--_k)) 10px calc(16px * var(--_k)); border: 1.5px solid var(--_edge); border-radius: 120px 120px 28px 28px / 72px 72px 28px 28px; }",
        ".{c}__front { width: 44%; margin-block: calc(6px * var(--_k)) calc(14px * var(--_k)); padding: 0 0 6px; border: 0; border-block-end: 1px solid var(--_rule); border-radius: 0; }",
        # a seat seen from above: taller than wide, with a headrest
        ".{c}__mark { width: calc(100% - 6px); aspect-ratio: 5 / 6; border-block-start-width: 4px; border-radius: 9px 9px 5px 5px; } .{c}__gap { min-width: 14px; }"]
LOOKS = [
    dict(id="block", name="Cinema block", family="Rounded", fit=True, root="--_w: 400px;", rules=[],
         note="The reference seat map: rounded squares with their numbers under a curved line marked Screen, a key of the same shapes, and the summary beside one dark Continue. The seats shrink with the container down to 24px before the map scrolls."),
    dict(id="arc", name="Theatre arc", family="Soft", fit=False,
         root=("--_w: 420px; --_r: 50%; --_gap: 6px; --_rg: 8px; " + ACCENT_BTN +
               "padding: calc(20px * var(--_k)); border: 1px solid transparent; border-radius: 24px; background: var(--bg-2, #f4f5f7);"),
         rules=[
             ".{c}__front { width: 64%; margin-block-end: calc(24px * var(--_k)); padding: 6px 0 14px; border: 1px solid transparent; border-radius: 0 0 50% 50% / 0 0 100% 100%; background: var(--bg, #ffffff); }",
             # each row bends towards the stage: the nearer a seat is to either end of its row, the higher it sits
             ".{c}__row > * { translate: 0 var(--_y, 0px); }",
             ".{c}__row > :nth-child(-n+4), .{c}__row > :nth-last-child(-n+4) { --_y: -2px; }",
             ".{c}__row > :nth-child(-n+3), .{c}__row > :nth-last-child(-n+3) { --_y: -5px; }",
             ".{c}__row > :nth-child(-n+2), .{c}__row > :nth-last-child(-n+2) { --_y: -9px; }",
             ".{c}__row > :first-child, .{c}__row > :last-child { --_y: -14px; }",
             ".{c}__foot { padding-block-start: 0; border: 0; } .{c}__book { border-radius: 999px; }",
             "@media (forced-colors: active) { .{c}, .{c}__front { border-color: CanvasText; } }"],
         note="Round seats on a soft panel, each row bent towards a stage that pushes into the room, with an accent pill to continue. The bend is drawn with CSS on the row's ends, so the markup stays plain rows. The seats keep their size: a wide house scrolls sideways inside a named region."),
    dict(id="cabin", name="Cabin", family="Outlined", fit=True, root="--_w: 380px; --_rg: 8px;", rules=HULL,
         note="The map inside the outline of a vehicle, the word Front in its nose, and seats drawn from above with a headrest. For coaches, trains, ferries and aircraft, where people look for the window, the aisle and the front. The seats shrink with the container."),
    dict(id="rows", name="Row list", family="Rows", fit=True,
         root="--_w: 400px; --_r: 999px; --_rg: 0px; --_on: var(--fg, #111318); --_onfg: var(--bg, #ffffff);",
         rules=[
             '.{c}__front { justify-self: start; width: auto; margin-block-end: calc(8px * var(--_k)); padding: 0; border: 0; border-radius: 0; } .{c}__front::before { content: "↑ "; content: "↑ " / ""; }',
             ".{c}__row { padding-block: calc(6px * var(--_k)); border-block-start: 1px solid var(--_rule); } .{c}__row:last-child { border-block-end: 1px solid var(--_rule); }",
             ".{c}__letter { width: 28px; color: var(--_fg); font-size: 14px; text-align: start; } .{c}__letter--end { display: none; }",
             ".{c}__seat { max-width: none; } .{c}__mark { aspect-ratio: auto; height: 30px; } .{c}__key .{c}__mark { width: 28px; height: 18px; }",
             ".{c}__seat--access .{c}__mark, .{c}__key .{c}__mark--access { border-radius: 7px; }",
             ".{c}__foot { padding-block-start: 0; border: 0; }"],
         note="A small room as a list: each row is a ruled line with its letter at the start and its seats as pills that share the width, so nothing ever scrolls sideways in an ordinary room. Chosen seats fill with the page's ink, not the accent. For studios, classrooms and screening rooms."),
    dict(id="house", name="Dark house", family="Dark", fit=False,
         root=("--_w: 420px; --_bg: #15171c; --_fg: #f4f5f7; --_mut: #b6bbc6; --_rule: #353a45; --_edge: #8d93a0; --_ring: #ffffff; --_on: #ffc53d; --_onfg: #15171c; --_bad: #ff9a8f; "
               "--_cbg: #ffc53d; --_cfg: #15171c; --_chover: #ffd369; --_r: 50%; --_gap: 10px; "
               "padding: calc(22px * var(--_k)) calc(20px * var(--_k)); border: 1px solid transparent; border-radius: 22px; background: var(--_bg);"),
         rules=[
             ".{c}__front { width: 78%; padding-block-start: 10px; border-block-start: 4px solid #e9ebf0; border-radius: 3px; }",
             ".{c}__seat--access .{c}__mark, .{c}__key .{c}__mark--access { border-radius: 7px; }",
             ".{c}__summary { font-size: 20px; line-height: 28px; letter-spacing: -.01em; } .{c}__book { border-radius: 12px; }",
             "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"],
         note="The auditorium with the lights down: its own dark surface with fixed light inks, so it reads the same on a light or a dark page. Small round seats under a lit bar marked Screen, amber for what is chosen, and the total in large figures. A wide house scrolls sideways inside a named region."),
    dict(id="brutalist", name="Brutalist", family="Playful", fit=False,
         root=("--_w: 420px; --_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_rule: var(--fg, #111318); --_edge: var(--fg, #111318); --_r: 0px; " + ACCENT_BTN +
               "--_chover: var(--accent, #2f62e8); padding: calc(20px * var(--_k)); border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); " + MONO),
         rules=[
             ".{c}__title { font-size: 16px; letter-spacing: .04em; text-transform: uppercase; } .{c}__front { width: 100%; padding: 4px 0; border: 2px solid var(--_fg); border-radius: 0; background: var(--_fg); color: var(--bg, #ffffff); }",
             ".{c}__mark { border-width: 2px; font-size: 12px; } .{c}__input:checked + .{c}__mark, .{c}__mark--on { border-color: var(--_fg); box-shadow: 2px 2px 0 var(--_fg); }",
             # taken: a solid block with a cross in the page's own colour
             ".{c}__input:disabled + .{c}__mark, .{c}__mark--taken { --_mut: var(--bg, #ffffff); background: var(--_fg); }",
             '.{c}__input:disabled + .{c}__mark::before, .{c}__mark--taken::before { content: ""; position: absolute; inset-block: 20%; inset-inline-start: calc(50% - 1px); border-inline-start: 2px solid var(--_mut); rotate: -45deg; }',
             ".{c}__foot { border-block-start-width: 2px; } .{c}__fail, .{c}__button { border-width: 2px; border-radius: 0; }",
             ".{c}__book { border: 2px solid var(--_fg); border-radius: 0; box-shadow: 3px 3px 0 var(--_fg); letter-spacing: .04em; text-transform: uppercase; transition: translate .12s, box-shadow .12s; }",
             ".{c}__book:hover { translate: -1px -1px; box-shadow: 4px 4px 0 var(--_fg); }",
             ".{c}__book:active { translate: 2px 2px; box-shadow: 1px 1px 0 var(--_fg); }",
             # forced colours give the word on the solid bar the bar's own ink: make the bar an outline instead
             "@media (forced-colors: active) { .{c}__front { background: Canvas; color: CanvasText; } }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: square seats, a solid bar for the screen, taken seats as solid blocks with a cross, and an accent Continue that lifts on hover and lands when pressed. A wide house scrolls sideways inside a named region."),
]
FAMILIES = ["Rounded", "Soft", "Outlined", "Rows", "Dark", "Playful"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: var(--line, #e5e7eb); --_edge: var(--muted, #666e7b); --_ring: var(--accent, #2f62e8); "
    "--_on: var(--accent, #2f62e8); --_onfg: var(--on-accent, #ffffff); --_bad: var(--danger, #b42318); --_s: 36px; --_r: 8px; "
    "container-type: inline-size; position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); width: var(--_w, 400px); max-width: 100%; margin: 0; "
    "color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    # the group: a fieldset whose legend is the title. The legend floats so it lays out like any block
    ".{c}__map { min-width: 0; margin: 0; padding: 0; border: 0; } .{c}__title { float: inline-start; width: 100%; margin: 0; padding: 0; color: inherit; font-size: 18px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__title + * { clear: both; }",
    ".{c}__sub, .{c}__hint { margin: 2px 0 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__fail { clear: both; display: flex; align-items: flex-start; gap: 8px; margin-block-start: calc(12px * var(--_k)); padding: calc(12px * var(--_k)) 14px; border: 1px solid var(--_bad); border-radius: 12px; background: color-mix(in srgb, var(--_bad) 6%, var(--_bg)); } "
    ".{c}__warn { flex: none; margin-block-start: 1px; color: var(--_bad); } .{c}__error { flex: 1 1 0; min-width: 0; margin: 0; font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__tools { clear: both; display: flex; margin-block-start: calc(12px * var(--_k)); } .{c}__fail[hidden], .{c}__tools[hidden] { display: none; }",
    # the map: its wrapper is the only thing that ever scrolls sideways. The padding keeps a seat's focus ring inside it
    ".{c}__scroll { position: relative; clear: both; box-sizing: border-box; max-width: 100%; margin-block-start: calc(14px * var(--_k)); padding: 4px; overflow-x: auto; overscroll-behavior-x: contain; border-radius: 8px; }",
    ".{c}__scroll:focus-visible { " + FOCUS + " }",
    ".{c}__plan { box-sizing: border-box; display: grid; gap: calc(var(--_rg, 4px) * var(--_k)); min-width: min-content; } .{c}__plan[aria-busy=\"true\"] { pointer-events: none; }",
    # the front of the room: a word, on a line that curves like a screen
    ".{c}__front { box-sizing: border-box; justify-self: center; width: 72%; margin: 0 0 calc(12px * var(--_k)); padding-block-start: 8px; border-block-start: 3px solid var(--_edge); border-radius: 50% / 12px 12px 0 0; "
    "color: var(--_mut); font-size: 11px; font-weight: 600; line-height: 16px; letter-spacing: .1em; text-align: center; text-transform: uppercase; }",
    ".{c}__row { display: flex; align-items: center; justify-content: center; } "
    ".{c}__letter { flex: none; width: 20px; color: var(--_mut); font-size: 12px; font-weight: 600; line-height: 16px; text-align: center; font-variant-numeric: tabular-nums; }",
    # aisles and places with no seat are empty spans: nothing to focus, nothing to read
    ".{c}__gap { flex: none; width: calc(var(--_s) / 2); } .{c}__gap--seat { width: var(--_s); }",
    # a seat: a label around a native checkbox that covers the whole cell, and the mark that draws it
    ".{c}__seat { position: relative; flex: none; display: grid; place-items: center; width: var(--_s); height: var(--_h, var(--_s)); cursor: pointer; -webkit-tap-highlight-color: transparent; } "
    ".{c}__input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }",
    ".{c}__mark { box-sizing: border-box; display: grid; place-content: center; place-items: center; width: calc(100% - var(--_gap, 4px)); aspect-ratio: 1; border: 1.5px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); "
    "color: var(--_fg); font-size: 11px; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; transition: background-color .15s, border-color .15s, scale .15s; }",
    ".{c}__seat:hover .{c}__mark { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, var(--_bg)); }",
    ".{c}__seat:active .{c}__mark { scale: .92; }",
    ".{c}__input:focus-visible + .{c}__mark { " + FOCUS + " }",
    # chosen: filled, with a tick in place of the number
    ".{c}__input:checked + .{c}__mark, .{c}__mark--on { border-color: var(--_on); background: var(--_on); color: var(--_onfg); font-size: 0; }",
    ".{c}__seat:hover .{c}__input:checked + .{c}__mark { border-color: color-mix(in srgb, var(--_on) 84%, var(--_bg)); background: color-mix(in srgb, var(--_on) 84%, var(--_bg)); }",
    '.{c}__input:checked + .{c}__mark::after, .{c}__mark--on::after { content: ""; grid-area: 1 / 1; width: 5px; height: 9px; margin-block-start: -2px; border: solid currentColor; border-width: 0 2px 2px 0; rotate: 45deg; }',
    # taken: no edge, a quiet fill and a stroke through it; the checkbox is disabled
    ".{c}__input:disabled + .{c}__mark, .{c}__mark--taken { position: relative; border-color: transparent; background: color-mix(in srgb, var(--_fg) 10%, var(--_bg)); font-size: 0; scale: none; }",
    '.{c}__input:disabled + .{c}__mark::after, .{c}__mark--taken::after { content: ""; position: absolute; inset-block: 20%; inset-inline-start: calc(50% - 1px); border-inline-start: 2px solid var(--_mut); rotate: 45deg; }',
    # at the limit: the seats that can't be added keep their number, with a dashed edge
    '.{c}__input[aria-disabled="true"] + .{c}__mark { border-style: dashed; border-color: var(--_edge); background: var(--_bg); color: var(--_mut); scale: none; } '
    '.{c}__seat:has(:disabled), .{c}__seat:has([aria-disabled="true"]) { cursor: not-allowed; }',
    # a wheelchair space: another shape, and a glyph in place of the number
    ".{c}__seat--access .{c}__mark, .{c}__key .{c}__mark--access { border-radius: 50%; } .{c}__glyph { display: block; } "
    ".{c}__input:checked + .{c}__mark .{c}__glyph, .{c}__input:disabled + .{c}__mark .{c}__glyph { display: none; }",
    # price tiers: a heavier base, then a double edge
    ".{c}__seat--t2 .{c}__mark, .{c}__mark--t2 { border-block-end-width: 4px; } .{c}__seat--t3 .{c}__mark, .{c}__mark--t3 { border-width: 4px; border-style: double; }",
    ".{c}__seat--bone { cursor: default; } .{c}__mark--bone { border-color: transparent; background: color-mix(in srgb, var(--_fg) 14%, transparent); }",
    # the key: the same shapes, each with its word
    ".{c}__key { display: flex; flex-wrap: wrap; gap: 6px 16px; margin: 0; padding: 0; list-style: none; color: var(--_mut); font-size: 13px; line-height: 20px; } "
    ".{c}__keyitem { display: inline-flex; align-items: center; gap: 8px; font-weight: 500; } .{c}__key .{c}__mark { flex: none; width: 20px; }",
    # the foot: what the limit is, what is chosen and what it costs, then the way on
    ".{c}__foot { display: flex; flex-wrap: wrap; align-items: center; gap: calc(10px * var(--_k)) 16px; padding-block-start: calc(14px * var(--_k)); border-block-start: 1px solid var(--_rule); } "
    ".{c}__limit { flex: 1 1 100%; margin: 0; font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; } .{c}__limit:empty, .{c}__picked:empty { display: none; }",
    ".{c}__sum { flex: 1 1 9em; min-width: 0; } .{c}__summary { margin: 0; font-size: 18px; font-weight: 650; line-height: 24px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; } "
    ".{c}__picked { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__book { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: max(36px, calc(44px * var(--_k))); margin: 0; padding: 0 20px; border: 1px solid transparent; border-radius: 10px; "
    "background: var(--_cbg, var(--_fg)); color: var(--_cfg, var(--_bg)); font: inherit; font-size: 15px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }",
    ".{c}__book:hover { background: var(--_chover, var(--fg-hover, #2a2d36)); }",
    ".{c}__book:active { translate: 0 1px; }",
    ".{c}__book:disabled { opacity: .5; cursor: not-allowed; translate: none; }",
    ".{c}__button { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; margin: 0; padding: 0 14px; border: 1px solid var(--_edge); border-radius: 8px; background: transparent; color: var(--_fg); "
    "font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }",
    ".{c}__button:hover { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, transparent); }",
    ".{c}__book:focus-visible, .{c}__button:focus-visible { " + FOCUS + " }",
]
# a look whose seats shrink with the container: each seat takes an equal share of its row, between a 24px mark and --_s
FIT_CSS = [
    ".{c}__seat, .{c}__gap--seat { flex: 1 1 0; width: auto; min-width: calc(24px + var(--_gap, 4px)); max-width: var(--_s); } .{c}__gap { flex: .5 1 0; width: auto; min-width: 8px; max-width: calc(var(--_s) / 2); }",
    "@container (max-width: 340px) { .{c}__plan { --_gap: 2px; } .{c}__letter { width: 14px; } .{c}__letter--end { display: none; } }",
]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c} { {coarse} } .{c}__book, .{c}__button { min-height: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__mark, .{c}__book, .{c}__button { transition: none; } .{c}__seat:active .{c}__mark { scale: none; } .{c}__book:hover, .{c}__book:active { translate: none; } }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_rule: CanvasText; --_edge: CanvasText; --_ring: Highlight; --_on: Highlight; --_onfg: HighlightText; --_bad: CanvasText; } "
    ".{c}__input:disabled + .{c}__mark, .{c}__mark--taken { --_mut: GrayText; border: 1px solid GrayText; } .{c}__book { border-color: ButtonText; } .{c}__book:disabled { border-color: GrayText; color: GrayText; opacity: 1; } "
    ".{c}__mark--bone { background: GrayText; } }",
]


def look_css(L):
    c = f"seat-{L['id']}"
    fit = bool(L.get("fit"))
    # touch: a look that scrolls gives every seat a 44px cell; a look that shrinks keeps the cell 44px tall
    coarse = "--_h: 44px;" if fit else "--_s: 44px; --_h: 44px;"
    lines = BASE_CSS + (FIT_CSS if fit else []) + L["rules"] + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{coarse}", coarse).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A row is its letter and one character per place: a tier's key for a seat, "_" for an aisle, "." for a place with no
# seat. Seats are numbered from 1 along the row (or from "start"); with labels="ABCDEF" each place takes its letter
# instead, as in an aircraft. A seat's id is its row and its number or letter: C4, 12A.
# Every room, event and price here is invented. Prices are in the currency's smallest unit (pence).
ROOM = [dict(row=r, cells="ss_ssss_ss") for r in "ABCDEF"]
TAKEN = ["B4", "B5", "D1", "D2", "D7", "E3", "E4", "E5", "E6", "F8"]
ACCESS = ["A1", "A8"]
ONE = [dict(key="s", name="standard", label="Standard", price=1800)]
TWO = [dict(key="s", name="standard", label="Standard", price=1800), dict(key="p", name="premium", label="Premium", price=2400)]
BACK = [dict(row=r, cells="ss_ssss_ss") for r in "ABCD"] + [dict(row=r, cells="pp_pppp_pp") for r in "EF"]   # the two back rows cost more
BASE = dict(
    title="Choose your seats", sub="Screen 2 · Fri 12 Mar, 19:30", sub_on=True,
    front="Screen", map_label="Seat map", row_name="Row {row}",
    currency="GBP", money=dict(pre="£", neg="-£", post="", group=",", dec="."),
    rows=ROOM, tiers=ONE, labels="", taken=TAKEN, access=ACCESS, picked=[],
    max=4, hint="Choose up to {max} seats.", limit="You can choose up to {max} seats. Unselect one to choose another.",
    seat_name="Row {row}, seat {n}, {tier}, {price}", access_name="wheelchair space", taken_name="taken", join=", ",
    key_on=True, key_label="Key", k_free="Available", k_picked="Selected", k_taken="Taken", k_access="Wheelchair space", k_price=True,
    s_none="No seats chosen", s_count=[["one", "{n} seat, {total}"], ["other", "{n} seats, {total}"]], s_loading="Loading seats",
    picked_on=True, sep=", ",
    best="", book="Continue", action="/book", field="seats",
    error="Seat C5 has just been taken. Choose another seat.", empty="Choose at least one seat.",
    state="", nojs=False,
)


def esc(s):
    return _h.escape(str(s))


def money(f, minor):
    """An amount in the smallest unit as text, the way Intl.NumberFormat writes it for the same currency and language:
    seats.js formats with Intl, so the server's text and the script's agree."""
    n = abs(int(minor))
    whole, cents = str(n // 100), n % 100
    groups = []
    while len(whole) > 3:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    groups.insert(0, whole)
    return (f["neg"] if minor < 0 else f["pre"]) + f["group"].join(groups) + f["dec"] + ("0" if cents < 10 else "") + str(cents) + f["post"]


def plural(n, lang):
    """The plural category of n, as Intl.PluralRules names it (Arabic has six, most languages here two)."""
    if (lang or "")[:2] == "ar":
        if n == 0:
            return "zero"
        if n == 1:
            return "one"
        if n == 2:
            return "two"
        if 3 <= n % 100 <= 10:
            return "few"
        if 11 <= n % 100 <= 99:
            return "many"
        return "other"
    return "one" if n == 1 else "other"


def layout(m):
    """The rows as [row, cells], each cell "_" (an aisle), "." (a place with no seat) or a seat; then the ids of the
    chosen seats, their total, and whether any seat is a wheelchair space."""
    tix = {}
    for i, t in enumerate(m["tiers"]):
        tix[t["key"]] = i
    rows, chosen, total, wheel = [], [], 0, False
    for r in m["rows"]:
        n, i, cells = r.get("start", 1), 0, []
        for ch in r["cells"]:
            if ch == "_":
                cells.append("_")
                continue
            if ch == ".":
                cells.append(".")
                i += 1
                continue
            label = m["labels"][i] if m["labels"] else str(n)
            sid = str(r["row"]) + label
            ti = tix.get(ch, 0)
            t = m["tiers"][ti]
            taken = sid in m["taken"]
            acc = sid in m["access"]
            on = sid in m["picked"] and not taken
            if on:
                chosen.append(sid)
                total += t["price"]
            if acc:
                wheel = True
            cells.append(dict(id=sid, label=label, ti=ti, tier=t["name"], price=t["price"], taken=taken, acc=acc, on=on))
            n += 1
            i += 1
        rows.append([str(r["row"]), cells])
    return rows, chosen, total, wheel


def render(look, m, uid="seats"):
    """HTML for one look in one state. m is BASE updated with the content, the Prices choice, the state and the
    parts. uid starts every id the markup has (the hint and the error text): two pickers on a page need two uids."""
    m = {**BASE, **m}
    c = f"seat-{look['id']}"
    f = m["money"]
    state = m["state"] or ""
    loading = state == "loading"
    rows, chosen, total, wheel = layout(m)
    top = m["max"] or 0
    hint = bool(top and m["hint"])
    full = bool(top) and len(chosen) >= top
    fill = lambda s: str(s).replace("{max}", str(top))
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="seats"')
    if top:
        attrs.append(f'data-max="{top}"')
    attrs.append(f'data-currency="{esc(m["currency"])}"')
    if state in ("error", "loading"):
        attrs.append(f'data-state="{state}"')
    attrs.append(f'action="{esc(m["action"])}" method="post"')
    out = [f'<form {" ".join(attrs)}>']
    out.append(f'  <fieldset class="{c}__map" aria-describedby="{uid + "-hint " if hint else ""}{uid}-error">')
    out.append(f'    <legend class="{c}__title">{esc(m["title"])}</legend>')
    if m["sub_on"] and m["sub"]:
        out.append(f'    <p class="{c}__sub">{esc(m["sub"])}</p>')
    if hint:
        out.append(f'    <p class="{c}__hint" id="{uid}-hint">{esc(fill(m["hint"]))}</p>')
    out.append(f'    <div class="{c}__fail" role="alert"{"" if state == "error" else " hidden"}>{icon("alert", c + "__warn")}'
               f'<p class="{c}__error" id="{uid}-error" data-empty="{esc(m["empty"])}">{esc(m["error"]) if state == "error" else ""}</p></div>')
    if m["best"] and not loading:
        out.append(f'    <div class="{c}__tools" hidden><button class="{c}__button {c}__best" type="button">{esc(m["best"])}</button></div>')
    region = "" if look.get("fit") else f' role="region" aria-label="{esc(m["map_label"])}" tabindex="0"'
    out.append(f'    <div class="{c}__scroll"{region}><div class="{c}__plan"{" aria-busy=\"true\"" if loading else ""}>')
    out.append(f'      <p class="{c}__front">{esc(m["front"])}</p>')
    for row, cells in rows:
        line = []
        for s in cells:
            if s == "_":
                line.append(f'<span class="{c}__gap"></span>')
            elif s == ".":
                line.append(f'<span class="{c}__gap {c}__gap--seat"></span>')
            elif loading:
                line.append(f'<span class="{c}__seat {c}__seat--bone"><span class="{c}__mark {c}__mark--bone"></span></span>')
            else:
                cls = f"{c}__seat" + (f" {c}__seat--t{s['ti'] + 1}" if s["ti"] else "") + (f" {c}__seat--access" if s["acc"] else "")
                name = str(m["seat_name"]).replace("{row}", row).replace("{n}", s["label"]).replace("{tier}", s["tier"]).replace("{price}", money(f, s["price"]))
                if s["acc"]:
                    name += m["join"] + m["access_name"]
                if s["taken"]:
                    name += m["join"] + m["taken_name"]
                a = f'class="{c}__input" type="checkbox" name="{esc(m["field"])}" value="{esc(s["id"])}" data-price="{s["price"]}" aria-label="{esc(name)}"'
                if s["on"]:
                    a += " checked"
                if s["taken"]:
                    a += " disabled"
                elif full and not s["on"] and not m["nojs"]:
                    a += ' aria-disabled="true"'
                inner = icon("access", c + "__glyph", 14) if s["acc"] else esc(s["label"])
                line.append(f'<label class="{cls}"><input {a}><span class="{c}__mark" aria-hidden="true">{inner}</span></label>')
        if loading:
            out.append(f'      <div class="{c}__row" aria-hidden="true">{"".join(line)}</div>')
        else:
            out.append(f'      <div class="{c}__row" role="group" aria-label="{esc(str(m["row_name"]).replace("{row}", row))}"><span class="{c}__letter" aria-hidden="true">{esc(row)}</span>'
                       f'{"".join(line)}<span class="{c}__letter {c}__letter--end" aria-hidden="true">{esc(row)}</span></div>')
    out.append("    </div></div>")
    out.append("  </fieldset>")
    if m["key_on"]:
        def item(mod, text, inner=""):
            return f'<li class="{c}__keyitem"><span class="{c}__mark{" " + c + "__mark--" + mod if mod else ""}" aria-hidden="true">{inner}</span>{text}</li>'
        items = []
        for i, t in enumerate(m["tiers"]):
            text = esc(t["label"] if len(m["tiers"]) > 1 else m["k_free"])
            if m["k_price"] and t["price"]:
                text += " " + money(f, t["price"])
            items.append(item(f"t{i + 1}" if i else "", text))
        items.append(item("on", esc(m["k_picked"])))
        items.append(item("taken", esc(m["k_taken"])))
        if wheel:
            items.append(item("access", esc(m["k_access"]), icon("access", c + "__glyph", 14)))
        out.append(f'  <ul class="{c}__key" aria-label="{esc(m["key_label"])}">{"".join(items)}</ul>')
    out.append(f'  <div class="{c}__foot">')
    if top:
        out.append(f'    <p class="{c}__limit" role="status" data-limit="{esc(m["limit"])}">{esc(fill(m["limit"])) if full and not loading else ""}</p>')
    n = len(chosen)
    if loading:
        said = m["s_loading"]
    elif n == 0:
        said = m["s_none"]
    else:
        form, said = plural(n, m.get("lang")), ""
        for k, v in m["s_count"]:
            if k == form or k == "other":
                said = v
                if k == form:
                    break
        said = said.replace("{n}", str(n)).replace("{total}", money(f, total))
    forms = "".join(f' data-{k}="{esc(v)}"' for k, v in m["s_count"])
    picked = ""
    if m["picked_on"]:
        picked = f'<p class="{c}__picked"{"" if m["sep"] == ", " else f" data-sep=\"{esc(m["sep"])}\""}>{"" if loading else esc(m["sep"].join(chosen))}</p>'
    out.append(f'    <div class="{c}__sum"><p class="{c}__summary" role="status" data-none="{esc(m["s_none"])}"{forms}>{esc(said)}</p>{picked}</div>')
    out.append(f'    <button class="{c}__book" type="submit"{" disabled" if loading else ""}>{esc(m["book"])}</button>')
    out.append("  </div>")
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The picker is a form with one fieldset and a legend that says what to do; every row is a group with a name;
    every seat is a checkbox inside a label, with a value, a price and a name that starts with its row; a taken seat
    is disabled and a seat is never both; there is one status line for the summary and one for the limit when there
    is one; and the button has text."""
    if not _re.match(r'<form [^>]*data-currency="[A-Z]{3}"', html):
        return False
    if html.count("<fieldset") != 1 or not _re.search(r'<legend class="[^"]*__title">[^<\s]', html):
        return False
    if len(_re.findall(r'role="group"', html)) != len(_re.findall(r'role="group" aria-label="[^"]*[^"\s][^"]*"', html)):
        return False
    boxes = _re.findall(r'<input\b[^>]*type="checkbox"[^>]*>', html)
    if "aria-busy" not in html and not boxes:
        return False
    for b in boxes:
        if not _re.search(r' value="[^"]+"', b) or not _re.search(r' data-price="\d+"', b) or not _re.search(r' aria-label="[^"]*[^"\s][^"]*"', b):
            return False
        if " disabled" in b and (" checked" in b or "aria-disabled" in b):
            return False
    if len(boxes) != len(_re.findall(r'<label class="[^"]*__seat[^"]*"><input\b', html)):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    return html.count('role="status"') == 1 + ("data-max=" in html)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", 'aria-disabled="true"', "__seat--access", "__seat--t2", "__mark--taken", "__mark--bone", 'aria-busy="true"', "__fail", "[hidden]", "__limit:empty",
                "overflow-x: auto", "container-type", ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
PAIR = ["C4", "C5"]
FOUR = ["C3", "C4", "C5", "C6"]
SOLD = [r + str(n) for r in "ABC" for n in range(1, 9) if r + str(n) not in ("A1", "A8", "C7")] + TAKEN
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(picked=PAIR)),
    dict(id="unavailable", name="Unavailable", m=dict(taken=SOLD)),
    dict(id="limit", name="At the limit", m=dict(picked=FOUR)),
    # named for what happened, not "Error": the gallery's demo script undoes a checkbox it finds under a heading with that word
    dict(id="error", name="Seat taken", m=dict(state="error", picked=["C4"], taken=TAKEN + ["C5"])),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "limit", "error", "loading")
# Hover and Focus are drawn on one seat: the third of the first row
FORCE_FIRST = ("__seat", "__input", ':nth-of-type(3):not([data-force] [role="group"] ~ [role="group"] *)')

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Choose your seats for the Saturday matinee of The Lighthouse Keeper's Daughter",
        sub="Screen 2, upstairs past the café · Saturday 13 March, doors 13:45, film 14:15",
        front="Screen, this way", hint="Choose up to {max} seats. Seats next to each other are held together until you continue.",
        tiers=[dict(key="s", name="standard seat with a shared armrest", label="Standard", price=1800)],
        k_free="Available, standard seat", k_access="Wheelchair space with a companion seat beside it",
        error="Seat C5 was taken by someone else while you were choosing. Your other seat is still held. Choose another seat to go with it.",
        book="Continue to payment")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Sitzplätze wählen", sub="Saal 2 · Fr., 12. März, 19:30 Uhr", front="Leinwand", map_label="Saalplan", row_name="Reihe {row}",
        currency="EUR", money=dict(pre="", neg="-", post="\u00a0€", group=".", dec=","),
        tiers=[dict(key="s", name="Standard", label="Standard", price=1800)],
        hint="Wählen Sie bis zu {max} Plätze.", limit="Sie können bis zu {max} Plätze wählen. Heben Sie eine Auswahl auf, um einen anderen Platz zu wählen.",
        seat_name="Reihe {row}, Platz {n}, {tier}, {price}", access_name="Rollstuhlplatz", taken_name="belegt",
        key_label="Legende", k_free="Frei", k_picked="Gewählt", k_taken="Belegt", k_access="Rollstuhlplatz",
        s_none="Keine Plätze gewählt", s_count=[["one", "{n} Platz, {total}"], ["other", "{n} Plätze, {total}"]], s_loading="Sitzplätze werden geladen",
        book="Weiter", error="Platz C5 wurde soeben vergeben. Bitte wählen Sie einen anderen Platz.", empty="Wählen Sie mindestens einen Platz.")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="اختر مقاعدك", sub="القاعة 2 · الجمعة 12 مارس، 19:30", front="الشاشة", map_label="مخطط المقاعد", row_name="الصف {row}",
        currency="AED", money=dict(pre="\u200f", neg="\u200f\u200e-", post="\u00a0د.إ.\u200f", group=",", dec="."),
        tiers=[dict(key="s", name="عادي", label="عادي", price=4500)],
        hint="اختر حتى {max} مقاعد.", limit="يمكنك اختيار {max} مقاعد كحد أقصى. ألغِ اختيار مقعد لتختار غيره.",
        seat_name="الصف {row}، المقعد {n}، {tier}، {price}", access_name="مكان لكرسي متحرك", taken_name="محجوز", join="، ", sep="، ",
        key_label="مفتاح الرموز", k_free="متاح", k_picked="مختار", k_taken="محجوز", k_access="مكان لكرسي متحرك",
        s_none="لم تختر أي مقعد",
        s_count=[["zero", "لم تختر أي مقعد"], ["one", "مقعد واحد، {total}"], ["two", "مقعدان، {total}"], ["few", "{n} مقاعد، {total}"], ["many", "{n} مقعدًا، {total}"], ["other", "{n} مقعد، {total}"]],
        s_loading="جارٍ تحميل المقاعد", book="متابعة", error="حُجز المقعد C5 للتو. اختر مقعدًا آخر.", empty="اختر مقعدًا واحدًا على الأقل.")),
]

CONTROLS = [
    dict(id="prices", name="Prices", default="one", options=[
        dict(id="one", name="One price", m={}),
        dict(id="two", name="Two tiers", m=dict(rows=BACK, tiers=TWO))]),
]

PARTS = [
    dict(id="event", name="Event line", on=True, m=dict(sub_on=True), off=dict(sub_on=False)),
    dict(id="key", name="Key", on=True, m=dict(key_on=True), off=dict(key_on=False)),
    dict(id="picked", name="Chosen seats", on=True, m=dict(picked_on=True), off=dict(picked_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Seat map", "rows of checkboxes, the summary and Continue")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(picked=FOUR)   # at the limit, so the limit message is on screen with every other part
ANATOMY_BOX = "__plan"
ANATOMY_SIDES = {"__title": "left", "__sub": "right", "__hint": "right", "__front": "top", "__row": "left", "__letter": "left", "__seat": "top", "__gap": "top",
                 "__key": "left", "__limit": "left", "__summary": "left", "__picked": "left", "__book": "right"}
ANATOMY_PICK = {"__row": 2, "__letter": 4, "__seat": 16, "__gap": 4}   # one row, one letter, one seat and one aisle, not all of them
JS = dict(file="seats.js", parts=["*"], required=True,
          note="Without the script this is already a working form: tick seats and press Continue. The limit, the live summary, arrow keys with one Tab stop and the ug:seats event need",
          facts="holds the selection to the limit and says so, keeps the summary and the chosen seats right in the form's currency, moves between seats with the arrow keys from one Tab stop, and fires ug:seats on every change")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Prices choice, then state, then the parts switched on.
    The page's render-seats.js composes the same way; tools/check.py compares the two."""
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
    """What render-seats.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], fit=bool(L.get("fit"))) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
THREE = [dict(key="s", name="standard", label="Standard", price=1800), dict(key="p", name="premium", label="Premium", price=2400),
         dict(key="b", name="box", label="Box", price=3200)]
TIERED = dict(rows=[dict(row="A", cells="ss_ssss_ss"), dict(row="B", cells="ss_ssss_ss"), dict(row="C", cells="pp_pppp_pp"), dict(row="D", cells="pp_pppp_pp"),
                    dict(row="E", cells="bb_.pp._bb"), dict(row="F", cells="bb_.pp._bb")], tiers=THREE, taken=["B4", "B5", "D1", "D2", "E1", "F6"], access=ACCESS)
PILLAR = dict(rows=[dict(row="A", cells=".s_ssss_s."), dict(row="B", cells="ss_ssss_ss"), dict(row="C", cells="ss_s..s_ss"), dict(row="D", cells="ss_s..s_ss"),
                    dict(row="E", cells="ss_ssss_ss"), dict(row="F", cells="..ssssss..")], taken=["B4", "B5", "E7"], access=["B1", "B8"])
HALL = dict(rows=[dict(row=r, cells="sss_ssssssss_sss") for r in "ABCDEFGHJKLM"], access=["A1", "A14", "M1", "M14"], max=6, hint="Choose up to {max} seats.",
            taken=["B7", "B8", "C7", "C8", "D4", "D5", "D6", "F9", "F10", "G1", "G2", "G3", "H7", "H8", "H9", "H10", "K12", "K13", "L5", "L6"])
EDGES = [
    dict(id="seat-names", title="A seat says everything in its name", why="A grid of unlabelled squares is silent to a screen reader, and “seat 12” alone doesn't say which row, what it costs or whether it can be chosen.",
         rule="Every seat is a native checkbox inside a label, named in full: “Row C, seat 4, standard, £18.00”, with “wheelchair space” or “taken” added when it applies. Rows are groups named “Row C”, inside a fieldset whose legend says what to do. The number drawn in the seat is hidden from screen readers, so it isn't read twice.",
         ms=[{}]),
    dict(id="status-not-colour", title="Status is never colour alone", why="About one man in twelve can't tell a red seat from a green one, and on a phone in sunlight nobody can.",
         rule="Each status has its own shape: a free seat is an outline with its number, a chosen one is filled with a tick, a taken one has no edge and a stroke through it, and a wheelchair space is another shape with a glyph. The key under the map is made of the same shapes, each with its word.",
         ms=[dict(picked=PAIR)]),
    dict(id="selection-limit", title="A limit that says so", why="A fifth seat that silently refuses to tick reads as broken, and unticking the first one without asking loses a seat someone chose on purpose.",
         rule="The limit is in the hint from the start (“Choose up to 4 seats.”) and in data-max. At the limit the seats that are left get a dashed edge and aria-disabled, so they still take focus and still say their name, and a role=\"status\" line says “You can choose up to 4 seats. Unselect one to choose another.” Nothing is unticked for you.",
         ms=[dict(picked=FOUR)]),
    dict(id="live-total", title="The count and the cost, said once per change", why="When a seat is ticked the total changes at the other end of the form, and a screen reader user hears nothing.",
         rule="A role=\"status\" line beside Continue says the result of each change: “2 seats, £42.00”. The chosen seats are listed under it. seats.js adds each seat's data-price (whole minor units) and formats the total with Intl.NumberFormat in the form's currency; the sentences come from data-one and data-other, so they are yours to translate.",
         ms=[dict(rows=BACK, tiers=TWO, picked=["D4", "E4"])]),
    dict(id="accessible-seats", title="Wheelchair spaces", why="A wheelchair space shown only as a blue square can't be found by the people who need it, and one that vanishes when it is taken looks like a wall.",
         rule="A wheelchair space is a checkbox like any other, with its own shape, a glyph in place of the number, “wheelchair space” in its name and its own line in the key. Chosen or taken, it keeps its shape. The key's line appears only when the room has one.",
         ms=[dict(access=["A1", "A8", "F1"], taken=["B4", "B5", "D1", "D2", "D7", "E3", "E4", "E5", "E6", "F8", "A8"], picked=["A1"])]),
    dict(id="price-tiers", title="Price tiers", why="Tiers drawn only as tints can't be told apart in greyscale, and a price that shows up only at checkout is a surprise.",
         rule="Each tier is a letter in the row's pattern and a class on the seat: the second tier has a heavier base, the third a double edge. The key lists every tier with its price, the seat's name says both (“Row E, seat 4, premium, £24.00”), and data-price carries the amount the summary adds.",
         ms=[TIERED]),
    dict(id="aisles-and-gaps", title="Aisles and missing seats", why="A room has aisles, pillars and rows that stop short. Empty cells that take focus make a keyboard user step through nothing.",
         rule="An aisle and a place with no seat are empty spans: they hold the space, take no focus and are skipped by screen readers. Numbers run along the real seats, so a row behind a pillar goes 3, 4, then 5 on the far side. Rows are centred, so a short row sits in the middle.",
         ms=[PILLAR]),
    dict(id="many-seats", title="A large house", why="Twelve rows of fourteen don't fit a phone, and a page that scrolls sideways loses its header and its button.",
         rule="Only the map scrolls. In the looks that keep their seat size the map sits in a region named “Seat map” that takes focus, so arrow keys scroll it; in the looks that shrink, seats go down to a 24px mark first and scroll after that. The title, key, summary and Continue stay where they are.",
         ms=[HALL], wide=True),
    dict(id="keyboard-grid", title="Arrow keys, one Tab stop", why="Tabbing through 168 seats to reach Continue isn't usable, and a custom grid that swallows Tab is worse.",
         rule="With seats.js the whole map is one Tab stop. ← and → move along the row in reading order, ↑ and ↓ go to the nearest seat in the next row, Home and End go to the ends of the row, and taken seats are skipped. Space ticks, as on any checkbox. Tab leaves for Continue and comes back to the seat you left.",
         ms=[{}]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a map built from divs is a picture: nothing can be chosen.",
         rule="The markup alone is a form: checkboxes with name=\"seats\" and the seat as value, taken seats disabled, and Continue as its submit button. Every free seat is then a Tab stop and the summary shows what the server wrote. The limit is still in the hint; your server enforces it.",
         ms=[dict(nojs=True, picked=PAIR)]),
    dict(id="touch-size", title="Touch targets", why="A seat is small by nature, and a thumb covers three of them.",
         rule="The checkbox covers its whole cell, not only the drawn mark: 36px by default. Where the pointer is coarse, the looks that scroll make every cell 44px square; the looks that shrink keep the cell 44px tall and as wide as the row allows, never under 26px. Continue is 44px tall.",
         ms=[{}]),
    dict(id="translation", title="30% longer when translated", why="German labels run long, the currency moves behind the figure, and a script that writes English into the page breaks the translation.",
         rule="Every word the script says comes from the markup: the seat names, data-limit, data-none, data-one and data-other. Amounts follow the page's language: 36,00 € in German. The key wraps, the summary wraps, and Continue grows with its text.",
         ms=[dict(_DE, picked=PAIR)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew seat 1 is on the right, and arrow keys that still move left to right go against what is on screen.",
         rule="Rows are flex rows with logical properties, so they run from the right, the row letter leads, and the key and summary follow. → moves to the seat on the right, whichever way the row is numbered. The summary takes its plural form from data-zero to data-other.",
         ms=[dict(_AR, picked=["C4", "C5", "C6"])]),
    dict(id="narrow", title="Narrow columns", why="Eight seats and two aisles at 36px need 350px; a phone column gives 288.",
         rule="In the looks that shrink, seats share the row down to a 24px mark and the second row letter is dropped. In the looks that keep their size, the map scrolls inside its region. The key wraps and Continue drops under the summary. Nothing else scrolls sideways.",
         ms=[dict(width="narrow", picked=PAIR)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a filled seat, a greyed seat and a tinted tier all turn into the same empty box.",
         rule="A chosen seat uses Highlight with a HighlightText tick, a taken one a GrayText edge and stroke, and focus rings use Highlight. Tiers, wheelchair spaces and the limit are drawn with borders and shapes, which survive. The error is words in every case.",
         ms=[dict(rows=BACK, tiers=TWO, picked=PAIR)]),
]

# the same room with its taken seats left out, for the second Don't
_HOLES = [dict(row="A", cells="ss_ssss_ss"), dict(row="B", cells="ss_s..s_ss"), dict(row="C", cells="ss_ssss_ss"), dict(row="D", cells=".._ssss_.s"),
          dict(row="E", cells="ss_...._ss"), dict(row="F", cells="ss_ssss_s.")]
SPEC = dict(
    use=["Choosing particular seats or places where position matters: a cinema, a theatre, a coach, a train, a flight, a classroom.",
         "Up to a few hundred places on one screen, each of which can be named and priced."],
    avoid=[("Buying a number of tickets with no choice of place", "a number input: quantity, not position"),
           ("Choosing one option from a few, such as a time slot", "radios or a segmented control"),
           ("A whole stadium or arena", "a picker of sections first, then this for one section"),
           ("Showing a booked seat", "a ticket card: read-only, with the seat as text")],
    anatomy=[("Title", "__title", "Required", "The fieldset's legend: it names the group of seats and says what to do."),
             ("Event line", "__sub", "Optional", "Which room and when, so the map is never out of context."),
             ("Limit hint", "__hint", "Optional", "How many seats can be chosen, linked to the group with aria-describedby."),
             ("Front marker", "__front", "Required", "The word for what the seats face: Screen, Stage, Front. Never a shape alone."),
             ("Row", "__row", "Required", "A group named “Row C”, so each seat is heard with its row."),
             ("Row letter", "__letter", "Required", "The row's letter at each end, hidden from screen readers because the group says it."),
             ("Seat", "__seat", "Required", "A label around a native checkbox that covers the cell, and the mark that draws its status."),
             ("Aisle", "__gap", "Optional", "An empty span: it holds the space and takes no focus."),
             ("Key", "__key", "Optional", "The same shapes as the map, each with its word and, for tiers, its price."),
             ("Limit message", "__limit", "Optional", "A status line that speaks when the limit is reached. Empty until then."),
             ("Summary", "__summary", "Required", "A status line: how many seats and what they cost."),
             ("Chosen seats", "__picked", "Optional", "The chosen seats by id, to check before going on."),
             ("Continue", "__book", "Required", "The form's submit button: the ticked seats go with it.")],
    keys=[("Tab / Shift+Tab", "Moves to the map (in a look that scrolls: its region first), then to Continue. With seats.js the map is one stop, on the seat you left; without it every free seat is a stop."),
          ("← →", "Moves to the previous or next free seat in the row, following the reading direction."),
          ("↑ ↓", "Moves to the nearest free seat in the row in front or behind."),
          ("Home / End", "Moves to the first or last free seat in the row; with Ctrl, in the whole map."),
          ("Space", "Ticks or unticks the seat, as on any checkbox. At the limit an unticked seat stays unticked and the limit is said again."),
          ("Enter", "On Continue: submits the form with the ticked seats.")],
    sr=[("The group", "“Choose your seats, group. Choose up to 4 seats.”"),
        ("A free seat", "“Row C, seat 4, standard, £18.00, checkbox, not checked.” The row is heard on entering it: “Row C, group”."),
        ("A wheelchair space", "“Row A, seat 1, standard, £18.00, wheelchair space, checkbox, not checked.”"),
        ("A taken seat", "“Row B, seat 4, standard, £18.00, taken, checkbox, unavailable.” It takes no focus."),
        ("After a change", "Politely, once: “2 seats, £36.00”."),
        ("At the limit", "“You can choose up to 4 seats. Unselect one to choose another.” The seats that are left say “unavailable” and keep their names."),
        ("A seat lost while choosing", "“Seat C5 has just been taken. Choose another seat.” It is read with the group, and at once when it appears.")],
    responsive=[("Width", "Each look has its own width, from 380 to 420px, and never exceeds its container."),
                ("Narrow", "Cinema block, Cabin and Row list shrink their seats to a 24px mark. Theatre arc, Dark house and Brutalist keep their size and scroll the map inside a named, focusable region."),
                ("Large rooms", "Past what fits, only the map scrolls; the title, key, summary and Continue stay put."),
                ("Touch", "The checkbox covers the cell: 44px square in the looks that scroll, 44px tall in the looks that shrink. Continue is 44px tall."),
                ("Zoom 200%", "Text wraps, the key wraps, Continue drops under the summary, and the map scrolls inside its own wrapper."),
                ("High contrast", "System colours for chosen, taken and focus; every status is also a shape and a word.")],
    dos=[(dict(key_on=False), "Don't leave the shapes unexplained.",
          {}, "Do put a key under the map, made of the same shapes, each with its word."),
         (dict(rows=_HOLES, taken=[], access=ACCESS), "Don't take sold seats off the map: the holes read as aisles.",
          {}, "Do keep every seat in its place, drawn as taken and named as taken."),
         (dict(hint="", picked=FOUR[:3]), "Don't keep the limit a secret until it is hit.",
          dict(picked=FOUR[:3]), "Do say the limit before anyone starts choosing.")],
)
