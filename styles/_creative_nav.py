"""Creative set, navigation and actions group: split buttons, toolbars, menus, tabs, breadcrumbs, pagination, side
navigation and bottom navigation. Loaded by styles/_creative.py, which merges CREATIVE into its own dict.

The same three motifs as the rest of the set (Water drop, Jelly, Burst), plus four that fit navigation better:
  Trail      the breadcrumb is laid down crumb by crumb as the page arrives, ending on the current page.
  Unfold     the folded middle of a breadcrumb slides its hidden levels out in place.
  Page flip  the current page number drops in like a flip-calendar page.
  Rise in    a tab's panel content rises into place when the tab is chosen.
  Cascade    a side navigation section opens and its pages drop in one after another.
Every one is plain HTML and CSS. Tabs, menus and toolbars run on the gallery's existing tabs.js, menu.js and
toolbar.js; links, <details> and buttons need nothing. With prefers-reduced-motion each keeps its end state at once.
Motion on the current page (aria-current) plays when the page loads, which is when the reader arrives there."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
FALLING = "cubic-bezier(.5, 0, .9, .5)"


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


def _svg(cls, paths, size=16, sw=2):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')


def _drop(b, x="50%", y="50%"):
    """The falling drop: a small teardrop of accent, hidden until its fall animation runs."""
    return (f".{b}__drop {{ position: absolute; inset-inline-start: {x}; top: {y}; width: 8px; height: 8px; margin: -4px 0 0 -4px; "
            f"border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}")


def _fall(b):
    return (f"@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -24px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} "
            f"100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}")


def _ripple(b, to=1.8):
    return f"@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: {to}; }} }}"


def _sr(b):
    return f".{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}"


DROP = '<span class="{b}__drop" aria-hidden="true"></span>'
CARET = '<path d="m6 9 6 6 6-6"/>'
CHEV = '<path d="m9 6 6 6-6 6"/>'
CHEV_L = '<path d="m15 6-6 6 6 6"/>'
TICK = '<path d="M5 12.5l4.5 4.5L19 7.5"/>'
HOME = '<path d="M4 11 12 4l8 7"/><path d="M6 10v9h12v-9"/>'
INBOX = '<path d="M4 13h4l1.5 3h5l1.5-3h4"/><path d="M6 5h12l2 8v6H4v-6z"/>'
TASKS = '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8.5 12 2.5 2.5 4.5-5"/>'
FOLDER = '<path d="M4 6h6l2 2h8v10H4z"/>'
CHART = '<path d="M5 19V10M12 19V5M19 19v-6"/>'
PEOPLE = '<circle cx="9" cy="9" r="3.5"/><path d="M3 19c.8-3.2 3.2-5 6-5s5.2 1.8 6 5"/><path d="M16 5.5a3.5 3.5 0 0 1 0 7M18 14c1.6.6 2.6 2.4 3 5"/>'
USER = '<circle cx="12" cy="8" r="4"/><path d="M4 20c1.2-3.6 4.2-5.5 8-5.5s6.8 1.9 8 5.5"/>'
STAR = '<path d="M12 4l2.5 5.1 5.6.8-4 3.9.9 5.6-5-2.6-5 2.6.9-5.6-4-3.9 5.6-.8z"/>'
PIN = '<path d="M9 4h6l-1 6 3 3H7l3-3z"/><path d="M12 13v7"/>'
LINK = '<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>'
SHARE = '<path d="M12 4v11M7 9l5-5 5 5"/><path d="M5 14v5h14v-5"/>'
COPY = '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5h10"/>'
TRASH = '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>'
BELL = '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>'


# ------------------------------------------------------------------ split buttons

def _split_html(b, main, label, opts):
    """A main action and a <details> disclosure for its variants: the summary is the arrow, so no ids; menu.js
    (data-ug="dismiss") closes it on Esc, a click outside and a choice."""
    return (f'<div class="{b}">\n  <button class="{b}__main" type="button">{main}</button>\n'
            f'  <details class="{b}__more" data-ug="dismiss"><summary class="{b}__toggle" aria-label="{label}">{_svg(b + "__caret", CARET)}</summary>\n'
            f'    <div class="{b}__menu">' + "".join(f'<button class="{b}__opt" type="button">{o}</button>' for o in opts) + '</div>\n  </details>\n</div>')


def _split_base(b):
    return f'''.{b} {{ position: relative; display: inline-flex; font-size: 14px; }}
.{b}__main, .{b}__toggle {{ position: relative; box-sizing: border-box; height: 40px; border: 0; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s; }}
.{b}__main {{ padding: 0 16px; border-start-start-radius: 10px; border-end-start-radius: 10px; white-space: nowrap; }}
.{b}__toggle {{ display: grid; place-items: center; width: 40px; border-inline-start: 1px solid color-mix(in srgb, var(--on-accent, #fff) 40%, transparent); border-start-end-radius: 10px; border-end-end-radius: 10px; list-style: none; }}
.{b}__toggle::-webkit-details-marker {{ display: none; }}
.{b}__main:hover, .{b}__toggle:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, #000); }}
.{b}__menu {{ --_x: calc(100% - 20px); position: absolute; z-index: 5; top: calc(100% + 6px); inset-inline-end: 0; display: grid; gap: 1px; min-width: 200px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 12px 32px -12px rgba(0, 0, 0, .3); }}
.{b}:dir(rtl) .{b}__menu {{ --_x: 20px; }}
.{b}__opt {{ height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; text-align: start; white-space: nowrap; cursor: pointer; }}
.{b}__opt:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b} :is(.{b}__main, .{b}__toggle):focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__opt:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b} :is(.{b}__main, .{b}__opt):disabled, .{b} [aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; pointer-events: none; }}'''


def _split_water():
    b = "split-water-drop"
    html = _split_html(b, "Export CSV", "More export options", ["Export as Excel", "Export as PDF", "Schedule a weekly export"])
    css = f'''{_split_base(b)}
.{b}__caret {{ transition: rotate .3s {EASE}; }}
.{b}__more[open] .{b}__caret {{ rotate: 180deg; }}
.{b}__toggle::after {{ content: ""; position: absolute; inset: -3px; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
.{b}__more[open] .{b}__toggle::after {{ animation: {b}-ripple .5s ease-out; }}
.{b}__more[open] .{b}__menu {{ animation: {b}-pour .45s .08s {EASE} both; }}
.{b}__more[open] .{b}__opt {{ animation: {b}-settle .3s .2s {EASE} both; }}
.{b}__more[open] .{b}__opt:nth-child(2) {{ animation-delay: .25s; }}
.{b}__more[open] .{b}__opt:nth-child(3) {{ animation-delay: .3s; }}
@keyframes {b}-pour {{ from {{ clip-path: circle(0 at var(--_x) -6px); }} to {{ clip-path: circle(160% at var(--_x) -6px); }} }}
@keyframes {b}-settle {{ from {{ opacity: 0; translate: 0 -4px; }} }}
{_ripple(b, 1.5)}
@media (prefers-reduced-motion: reduce) {{ .{b}__caret {{ transition: none; }} .{b}__more[open] .{b}__toggle::after, .{b}__more[open] .{b}__menu, .{b}__more[open] .{b}__opt {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "pour", "disclosure"], html=html, css=css,
                note="Opening the arrow sends a ripple round it and the menu pours down from that corner, options settling in order. The arrow is a native <details>, so it opens without a script; menu.js adds Esc, a click outside and choosing an option to close it, with focus back on the arrow.")


def _split_jelly():
    b = "split-jelly"
    html = _split_html(b, "Send invoice", "More send options", ["Send later…", "Send a test to me", "Download PDF"])
    css = f'''{_split_base(b)}
.{b}__main {{ transform-origin: 100% 50%; transition: scale .55s {SPRING}, background-color .15s; }}
.{b}:dir(rtl) .{b}__main {{ transform-origin: 0 50%; }}
.{b}__main:active:not(:disabled) {{ scale: .94 1.06; transition: scale .1s ease-out, background-color .15s; }}
.{b}__caret {{ transition: rotate .45s {SPRING}; }}
.{b}__more[open] .{b}__caret {{ rotate: 180deg; }}
.{b}__menu {{ transform-origin: var(--_x) 0; }}
.{b}__more[open] .{b}__menu {{ animation: {b}-wobble .55s; }}
@keyframes {b}-wobble {{ 0% {{ opacity: 0; scale: .5 .2; }} 30% {{ opacity: 1; scale: 1.05 .9; }} 52% {{ scale: .97 1.04; }} 74% {{ scale: 1.01 .99; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__main, .{b}__main:active:not(:disabled) {{ scale: 1; transition: background-color .15s; }} .{b}__caret {{ transition: none; }} .{b}__more[open] .{b}__menu {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "squash"], html=html, css=css,
                note="The main action squashes against the arrow while pressed and springs back; the menu lands soft from the arrow and wobbles to rest. Scale only, so nothing around it moves.")


def _split_burst():
    b = "split-burst"
    html = _split_html(b, "Publish", "More publish options", ["Schedule…", "Publish to staging", "Save as draft"])
    css = f'''{_split_base(b)}
.{b}__main::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 5px; height: 5px; margin: -2.5px 0 0 -2.5px; border-radius: 50%; box-shadow: {_sparks(62, 30)}; opacity: 0; transition: box-shadow .5s ease-out, opacity .5s ease-in; pointer-events: none; }}
.{b}__main:active:not(:disabled)::after {{ box-shadow: {_sparks(0)}; opacity: 1; transition: none; }}
.{b}__main:active:not(:disabled) {{ scale: .97; }}
.{b}__caret {{ transition: rotate .25s {EASE}; }}
.{b}__more[open] .{b}__caret {{ rotate: 180deg; }}
.{b}__more[open] .{b}__menu {{ animation: {b}-in .2s {EASE}; }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -4px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__main::after {{ display: none; }} .{b}__main:active:not(:disabled) {{ scale: 1; }} .{b}__caret {{ transition: none; }} .{b}__more[open] .{b}__menu {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "celebrate"], html=html, css=css,
                note="Releasing Publish throws sparks past both ends of the button; the variants in the menu stay quiet. Keep it for the one action that finishes a piece of work, never for Save.")


# ------------------------------------------------------------------ toolbars

def _tb_bar(b, label, buttons, group=None):
    inner = "".join(buttons)
    if group:
        inner = f'<div class="{b}__group" role="radiogroup" aria-label="{group}">{inner}</div>'
    return (f'<div class="{b}" data-ug="toolbar">\n  <div class="{b}__bar" role="toolbar" aria-label="{label}">{inner}</div>\n</div>')


def _tb_base(b):
    return f'''.{b}__bar, .{b}__group {{ display: inline-flex; align-items: center; gap: 2px; }}
.{b}__bar {{ padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }}
.{b}__btn {{ position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-width: 36px; height: 36px; padding: 0; border: 0; border-radius: 7px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s, color .15s; }}
.{b}__btn:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; z-index: 1; }}
.{b}__btn:disabled, .{b}__btn[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}
.{b}__sep {{ width: 1px; height: 20px; margin: 0 4px; background: var(--line, #e5e7eb); }}'''


def _tb_jelly():
    b = "tb-jelly"
    fmt = [("Bold", '<path d="M7 5h6a3.5 3.5 0 0 1 0 7H7zM7 12h7a3.5 3.5 0 0 1 0 7H7z"/>', "true"),
           ("Italic", '<path d="M10 5h8M6 19h8M14 5l-4 14"/>', "false"),
           ("Underline", '<path d="M7 4v7a5 5 0 0 0 10 0V4M5 20h14"/>', "false"),
           ("Strikethrough", '<path d="M5 12h14M16 7a4 3 0 0 0-8 0c0 2 2 3 4 3M8 17a4 3 0 0 0 8 0"/>', "false")]
    btns = [f'<button class="{b}__btn" type="button" aria-pressed="{on}" aria-label="{n}" tabindex="{0 if i == 0 else -1}">{_svg(b + "__icon", p)}</button>'
            for i, (n, p, on) in enumerate(fmt)]
    btns += [f'<span class="{b}__sep" role="separator" aria-orientation="vertical"></span>',
             f'<button class="{b}__btn" type="button" aria-label="Insert link" tabindex="-1">{_svg(b + "__icon", LINK)}</button>']
    html = _tb_bar(b, "Text formatting", btns)
    css = f'''{_tb_base(b)}
.{b}__btn {{ transition: background-color .15s, color .15s, scale .45s {SPRING}; }}
.{b}__btn:active:not([aria-disabled="true"]) {{ scale: .86 1.1; transition: background-color .15s, color .15s, scale .1s ease-out; }}
.{b}__btn[aria-pressed="true"] {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); animation: {b}-wobble .55s; }}
.{b}__btn[aria-pressed="true"]:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, #000); color: var(--on-accent, #fff); }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 24% {{ scale: 1.22 .78; }} 44% {{ scale: .88 1.12; }} 64% {{ scale: 1.06 .95; }} 82% {{ scale: .98 1.02; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__btn, .{b}__btn:active:not([aria-disabled="true"]) {{ scale: 1; transition: background-color .15s, color .15s; }} .{b}__btn[aria-pressed="true"] {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "toggle"], html=html, css=css,
                note="Each format toggle squashes as it is pressed and wobbles when it turns on, so a glance confirms Bold took. toolbar.js flips aria-pressed and gives the bar one Tab stop with arrow keys between buttons.")


def _tb_water():
    b = "tb-water-drop"
    al = [("Align left", '<path d="M4 6h16M4 10h10M4 14h16M4 18h10"/>'), ("Align centre", '<path d="M4 6h16M7 10h10M4 14h16M7 18h10"/>'),
          ("Align right", '<path d="M4 6h16M10 10h10M4 14h16M10 18h10"/>'), ("Justify", '<path d="M4 6h16M4 10h16M4 14h16M4 18h16"/>')]
    btns = [f'<button class="{b}__btn" type="button" role="radio" aria-checked="{"true" if i == 0 else "false"}" aria-label="{n}" tabindex="{0 if i == 0 else -1}">'
            f'{DROP.format(b=b)}{_svg(b + "__icon", p)}</button>' for i, (n, p) in enumerate(al)]
    html = _tb_bar(b, "Paragraph", btns, "Alignment")
    css = f'''{_tb_base(b)}
.{b}__btn::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 70%); transition: clip-path .15s ease-in; }}
.{b}__btn::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
.{b}__icon {{ position: relative; }}
{_drop(b)}
.{b}__btn[aria-checked="true"] {{ color: var(--on-accent, #fff); transition: color .15s .32s; }}
.{b}__btn[aria-checked="true"]::before {{ clip-path: circle(75% at 50% 70%); transition: clip-path .34s .28s {EASE}; }}
.{b}__btn[aria-checked="true"]::after {{ animation: {b}-ripple .5s .28s ease-out; }}
.{b}__btn[aria-checked="true"] .{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
{_fall(b)}
{_ripple(b, 1.5)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__btn, .{b}__btn::before, .{b}__btn[aria-checked="true"], .{b}__btn[aria-checked="true"]::before {{ transition: none; }} .{b}__btn[aria-checked="true"]::after {{ animation: none; }} }}
@media (forced-colors: active) {{ /* + forced.py */ .{b}__btn::before, .{b}__btn::after, .{b}__drop {{ display: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="Choosing an alignment drops ink into that button, which fills from where it lands and ripples once. The buttons are role=\"radio\" in a radiogroup, and toolbar.js keeps exactly one checked.")


def _tb_burst():
    b = "tb-burst"
    acts = [("Star", STAR, "false"), ("Pin", PIN, "false"), ("Follow", BELL, "true")]
    btns = [f'<button class="{b}__btn" type="button" aria-pressed="{on}" tabindex="{0 if i == 0 else -1}"><span class="{b}__glyph">{_svg(b + "__icon", p)}</span>{n}</button>'
            for i, (n, p, on) in enumerate(acts)]
    html = _tb_bar(b, "Dashboard actions", btns)
    css = f'''{_tb_base(b)}
.{b}__btn {{ padding: 0 12px 0 10px; }}
.{b}__glyph {{ position: relative; display: grid; }}
.{b}__glyph::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__icon {{ transition: color .15s; }}
.{b}__btn[aria-pressed="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--fg, #111318); }}
.{b}__btn[aria-pressed="true"] .{b}__icon {{ color: var(--accent, #2f62e8); fill: currentColor; animation: {b}-pop .4s {EASE}; }}
.{b}__btn[aria-pressed="true"] .{b}__glyph::after {{ animation: {b}-spark .55s .05s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: .6; }} 55% {{ scale: 1.25; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(16)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__icon {{ transition: none; }} .{b}__btn[aria-pressed="true"] .{b}__icon, .{b}__btn[aria-pressed="true"] .{b}__glyph::after {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "toggle"], html=html, css=css,
                note="Turning Star, Pin or Follow on fills its icon and throws a small ring of sparks; turning it off is quiet. On is shown by the filled icon and tint, not by colour alone.")


# ------------------------------------------------------------------ menus

def _menu_base(b, w=232):
    return f'''.{b} {{ box-sizing: border-box; display: grid; gap: 1px; width: {w}px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }}
.{b}__item {{ display: flex; align-items: center; gap: 10px; height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: start; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .12s; }}
.{b}__item:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__item:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__item[aria-disabled="true"], .{b}__item:disabled {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
.{b}__item[aria-disabled="true"]:hover {{ background: none; }}
.{b}__sep {{ height: 1px; margin: 3px -6px; background: var(--line, #e5e7eb); }}'''


def _menu_water():
    b = "menu-water-drop"

    def radio(label, on, group):
        return (f'<button class="{b}__item" role="menuitemradio" type="button" aria-checked="{"true" if on else "false"}" tabindex="-1">'
                f'<span class="{b}__ring"><span class="{b}__drop" aria-hidden="true"></span></span>{label}</button>')
    html = (f'<div class="{b}" role="menu" aria-label="Sort and order" data-ug="menu">\n'
            f'  <div class="{b}__group" role="group" aria-label="Sort by"><div class="{b}__head" aria-hidden="true">Sort by</div>'
            + "".join(radio(t, i == 0, "s") for i, t in enumerate(["Last updated", "Name", "Owner"])) + '</div>\n'
            f'  <div class="{b}__sep" role="separator"></div>\n'
            f'  <div class="{b}__group" role="group" aria-label="Order"><div class="{b}__head" aria-hidden="true">Order</div>'
            + "".join(radio(t, i == 0, "o") for i, t in enumerate(["Newest first", "Oldest first"])) + '</div>\n</div>')
    css = f'''{_menu_base(b)}
.{b}__group {{ display: grid; gap: 1px; }}
.{b}__head {{ padding: 6px 10px 4px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; }}
.{b}__ring {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 16px; height: 16px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; transition: border-color .15s; }}
.{b}__ring::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); scale: 0; transition: scale .12s ease-in; }}
.{b}__ring::after {{ content: ""; position: absolute; inset: -1.5px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
{_drop(b)}
.{b}__item[aria-checked="true"] {{ font-weight: 600; }}
.{b}__item[aria-checked="true"] .{b}__ring {{ border-color: var(--accent, #2f62e8); }}
.{b}__item[aria-checked="true"] .{b}__ring::before {{ scale: 1; transition: scale .4s .28s {SPRING}; }}
.{b}__item[aria-checked="true"] .{b}__ring::after {{ animation: {b}-ripple .5s .28s ease-out; }}
.{b}__item[aria-checked="true"] .{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
{_fall(b)}
{_ripple(b, 2)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__ring, .{b}__ring::before, .{b}__item[aria-checked="true"] .{b}__ring::before {{ transition: none; }} .{b}__item[aria-checked="true"] .{b}__ring::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "radio", "ripple"], html=html, css=css,
                note="Two one-of-many groups in one menu: the chosen option catches a drop and its dot springs up with a ripple. menuitemradio items inside role=\"group\"; menu.js keeps one checked per group and the menu stays open while you choose.")


def _menu_jelly():
    b = "menu-jelly"
    cols = [("Owner", "true", ""), ("Status", "true", ""), ("Due date", "false", ""), ("Priority", "false", ""), ("Cost centre", "false", ' aria-disabled="true"')]
    rows = [f'<button class="{b}__item" role="menuitemcheckbox" type="button" aria-checked="{on}" tabindex="-1"{x}>'
            f'<span class="{b}__box">{_svg(b + "__tick", TICK, 12, 3)}</span>{t}</button>' for t, on, x in cols]
    html = (f'<div class="{b}" role="menu" aria-label="Columns" data-ug="menu">\n  ' + "\n  ".join(rows)
            + f'\n  <div class="{b}__sep" role="separator"></div>\n  <button class="{b}__item" role="menuitem" type="button" tabindex="-1">Reset to default</button>\n</div>')
    css = f'''{_menu_base(b, 220)}
.{b}__box {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: 16px; height: 16px; border: 1.5px solid var(--muted, #666e7b); border-radius: 4px; color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__tick {{ scale: 0; transition: scale .1s ease-in; }}
.{b}__item[aria-checked="true"] .{b}__box {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); animation: {b}-wobble .55s; }}
.{b}__item[aria-checked="true"] .{b}__tick {{ scale: 1; transition: scale .4s .1s {SPRING}; }}
.{b}__item[aria-disabled="true"] .{b}__box {{ opacity: .45; }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 22% {{ scale: 1.3 .72; }} 40% {{ scale: .82 1.2; }} 58% {{ scale: 1.1 .92; }} 76% {{ scale: .96 1.04; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__item[aria-checked="true"] .{b}__box {{ animation: none; }} .{b}__box, .{b}__tick, .{b}__item[aria-checked="true"] .{b}__tick {{ transition: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "checkbox", "squash"], html=html, css=css,
                note="A column picker where each ticked box squashes flat and wobbles back as its tick springs in. Cost centre stays focusable with aria-disabled, so people find it even though they can't turn it on.")


def _menu_burst():
    b = "menu-burst"
    ic = lambda p, x="": _svg(f"{b}__icon{x}", p)  # noqa: E731
    html = (f'<div class="{b}" role="menu" aria-label="Dashboard" data-ug="menu">\n'
            f'  <button class="{b}__item" role="menuitemcheckbox" type="button" aria-checked="false" tabindex="-1"><span class="{b}__glyph">{_svg(b + "__icon " + b + "__icon--star", STAR)}</span>Favourite</button>\n'
            f'  <button class="{b}__item" role="menuitem" type="button" tabindex="-1">{ic(SHARE)}Share…</button>\n'
            f'  <button class="{b}__item" role="menuitem" type="button" tabindex="-1">{ic(COPY)}Duplicate</button>\n'
            f'  <div class="{b}__sep" role="separator"></div>\n'
            f'  <button class="{b}__item {b}__item--danger" role="menuitem" type="button" tabindex="-1">{ic(TRASH)}Delete dashboard</button>\n</div>')
    css = f'''{_menu_base(b, 220)}
.{b}__icon {{ flex: none; color: var(--muted, #666e7b); transition: color .15s; }}
.{b}__glyph {{ position: relative; display: grid; }}
.{b}__glyph::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__item[aria-checked="true"] .{b}__icon--star {{ color: var(--accent, #2f62e8); fill: currentColor; animation: {b}-pop .4s {EASE}; }}
.{b}__item[aria-checked="true"] .{b}__glyph::after {{ animation: {b}-spark .55s .05s ease-out; }}
.{b}__item--danger, .{b}__item--danger .{b}__icon {{ color: var(--danger, #b42318); }}
@keyframes {b}-pop {{ 0% {{ scale: .5; }} 55% {{ scale: 1.3; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(15)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__icon {{ transition: none; }} .{b}__item[aria-checked="true"] .{b}__icon--star, .{b}__item[aria-checked="true"] .{b}__glyph::after {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "favourite"], html=html, css=css,
                note="Favourite is a menuitemcheckbox: the star fills and sparks fly, and the menu stays open so the result is seen. The other items are plain actions; the destructive one sits apart in the danger colour.")


# ------------------------------------------------------------------ tabs

def _tabs_html(b, label, tabs, panels, sel=0, inner=lambda b, t: t):
    """Tabs with their own panels: tabs.js links each tab to its panel in order and adds the ids."""
    rows = [f'<div class="{b}" data-ug="tabs">', f'  <div class="{b}__list" role="tablist" aria-label="{label}">']
    for i, t in enumerate(tabs):
        rows.append(f'    <button class="{b}__tab" role="tab" type="button" aria-selected="{"true" if i == sel else "false"}"'
                    f'{"" if i == sel else " tabindex=" + chr(34) + "-1" + chr(34)}>{inner(b, t)}</button>')
    rows.append("  </div>")
    rows += [f'  <div class="{b}__panel" role="tabpanel" tabindex="0"{"" if i == sel else " hidden"}>{p}</div>' for i, p in enumerate(panels)]
    rows.append("</div>")
    return "\n".join(rows)


def _tabs_common(b):
    return f'''.{b}__tab:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__tab:disabled, .{b}__tab[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}
.{b}__panel {{ padding: 14px 4px 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__panel:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 6px; }}'''


def _tabs_water():
    b = "tabs-water-drop"
    html = _tabs_html(b, "Invoices", ["All", "Open", "Overdue", "Paid"],
                      ["128 invoices from 42 customers this quarter.", "37 open invoices, $84,200 outstanding.",
                       "4 overdue invoices; the oldest is 23 days late.", "87 paid invoices, paid in 12 days on average."],
                      inner=lambda b, t: f'{DROP.format(b=b)}<span class="{b}__label">{t}</span>')
    css = f'''.{b}__list {{ display: flex; flex-wrap: wrap; gap: 4px; }}
.{b}__tab {{ position: relative; isolation: isolate; height: 34px; padding: 0 14px; border: 0; border-radius: 999px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s, color .15s; }}
.{b}__tab::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 75%); transition: clip-path .15s ease-in; }}
.{b}__tab::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
{_drop(b)}
.{b}__tab:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__tab[aria-selected="true"] {{ color: var(--on-accent, #fff); transition: color .15s .3s; }}
.{b}__tab[aria-selected="true"]::before {{ clip-path: circle(120% at 50% 75%); transition: clip-path .36s .28s {EASE}; }}
.{b}__tab[aria-selected="true"]::after {{ animation: {b}-ripple .5s .3s ease-out; }}
.{b}__tab[aria-selected="true"] .{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
{_tabs_common(b)}
{_fall(b)}
{_ripple(b, 1.35)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__tab, .{b}__tab::before, .{b}__tab[aria-selected="true"], .{b}__tab[aria-selected="true"]::before {{ transition: none; }} .{b}__tab[aria-selected="true"]::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="A drop falls into the chosen tab and the pill fills from where it lands, with one ripple; the old tab drains at once. tabs.js links the panels and moves the selection with the arrow keys.")


def _tabs_jelly():
    b = "tabs-jelly"
    html = _tabs_html(b, "Usage period", ["Day", "Week", "Month", "Quarter"],
                      ["Today: 1,284 API calls, 12 failed.", "This week: 8,930 API calls, 0.4% failed.",
                       "This month: 36,410 API calls, 0.3% failed.", "This quarter: 104,775 API calls, 0.3% failed."], sel=1)
    # FG-15: any count from 2 to 8 tabs. The card is 1/n wide (n read from the last tab's position) and moves by
    # its own width; each position keeps its own keyframes name, so the wobble replays on every change.
    counts = "\n".join(f".{b}__list:has(> .{b}__tab:nth-child({n}):last-child) {{ --_n: {n}; }}" for n in range(2, 9))
    moves = "\n".join(f'.{b}__list:has(.{b}__tab:nth-child({k})[aria-selected="true"])::before {{ translate: calc(var(--_s) * {(k - 1) * 100}%) 0; animation-name: {b}-j{k}; }}' for k in range(2, 9))
    frames = "\n".join(f"@keyframes {b}-j{k} {{ 0% {{ scale: 1; }} 30% {{ scale: 1.18 .82; }} 55% {{ scale: .94 1.06; }} 80% {{ scale: 1.02 .98; }} 100% {{ scale: 1; }} }}" for k in range(1, 9))
    css = f'''.{b}__list {{ --_s: 1; --_n: 4; position: relative; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); box-sizing: border-box; width: 100%; max-width: 360px; padding: 3px; border-radius: 10px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }}
.{b}__list:dir(rtl) {{ --_s: -1; }}
.{b}__list::before {{ content: ""; position: absolute; top: 3px; bottom: 3px; inset-inline-start: 3px; width: calc((100% - 6px) / var(--_n)); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 1px 3px rgba(0, 0, 0, .16), 0 0 0 1px var(--line, #e5e7eb); transition: translate .5s {SPRING}; animation: {b}-j1 .55s; }}
{counts}
{moves}
.{b}__tab {{ position: relative; height: 32px; padding: 0 8px; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: color .15s; }}
.{b}__tab:hover {{ color: var(--fg, #111318); }}
.{b}__tab[aria-selected="true"] {{ color: var(--fg, #111318); font-weight: 600; }}
{_tabs_common(b)}
{frames}
@media (prefers-reduced-motion: reduce) {{ .{b}__list::before {{ transition: none; animation: none; }} .{b}__list:has(.{b}__tab[aria-selected="true"])::before {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "segmented"], html=html, css=css,
                note="One soft card slides to the chosen tab, overshoots and wobbles to rest. Equal columns for 2 to 8 tabs, because the card moves by its own width; for labels of different lengths use the Underline look. Each tab has its own keyframes name so the wobble replays on every change.")


def _tabs_rise():
    b = "tabs-rise-in"
    data = [("Overview", "Enterprise plan, 240 seats", "Renews on 14 March. Account owner: Priya Nair."),
            ("Orders", "38 orders this year", "The last one, two days ago, added 12 seats."),
            ("Tickets", "3 open tickets", "One has been waiting on the customer since Monday."),
            ("Notes", "5 notes", "Latest: asked for SSO setup before the renewal call.")]
    html = _tabs_html(b, "Customer", [d[0] for d in data],
                      [f'<p class="{b}__title">{t}</p><p class="{b}__text">{x}</p>' for _, t, x in data])
    css = f'''.{b}__list {{ display: flex; gap: 4px; overflow-x: auto; overscroll-behavior-x: contain; scrollbar-width: thin; border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b}__tab {{ position: relative; flex: none; height: 40px; padding: 0 12px; border: 0; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: color .15s; }}
.{b}__tab::after {{ content: ""; position: absolute; left: 8px; right: 8px; bottom: 0; height: 2px; border-radius: 2px; background: var(--accent, #2f62e8); scale: 0 1; transition: scale .25s {EASE}; }}
.{b}__tab:hover {{ color: var(--fg, #111318); }}
.{b}__tab[aria-selected="true"] {{ color: var(--fg, #111318); }}
.{b}__tab[aria-selected="true"]::after {{ scale: 1; }}
{_tabs_common(b)}
.{b}__tab:focus-visible {{ outline-offset: -2px; }}
.{b}__panel {{ padding-top: 16px; }}
.{b}__title {{ margin: 0 0 4px; font-weight: 600; animation: {b}-rise .4s {EASE} both; }}
.{b}__text {{ margin: 0; color: var(--muted, #666e7b); animation: {b}-rise .4s .07s {EASE} both; }}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 8px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__tab::after {{ transition: none; }} .{b}__title, .{b}__text {{ animation: none; }} }}'''
    return dict(id="rise-in", name="Rise in", family="Creative", tags=["motion", "playful", "panel", "arrival"], html=html, css=css,
                note="The underline grows under the chosen tab and the panel's heading, then its detail, rise into place. The motion is on the content, so it reads as the new view arriving rather than as decoration on the tab. On a narrow screen the row of tabs scrolls sideways instead of widening the page.")


# ------------------------------------------------------------------ breadcrumbs

def _crumb_base(b):
    return f'''.{b} {{ color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__list {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0 2px; margin: 0; padding: 0; list-style: none; }}
.{b}__item {{ display: inline-flex; align-items: center; gap: 2px; min-width: 0; }}
.{b}__sep {{ flex: none; color: var(--muted, #666e7b); }}
.{b}:dir(rtl) .{b}__sep {{ scale: -1 1; }}
.{b}__link {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: 32px; padding: 0 6px; border-radius: 6px; color: var(--muted, #666e7b); text-decoration: none; text-underline-offset: 3px; white-space: nowrap; transition: color .12s; }}
.{b}__link:hover {{ color: var(--fg, #111318); text-decoration: underline; }}
.{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
{_sr(b)}'''


def _crumb_sep(b, path_cls=False):
    p = f'<path class="{b}__chev" d="m9 6 6 6-6 6" pathLength="1"/>' if path_cls else CHEV
    return _svg(b + "__sep", p)


def _crumb_html(b, mid, current, cur_inner=None, sep_cls=False):
    sep = _crumb_sep(b, sep_cls)
    rows = [f'<nav class="{b}" aria-label="Breadcrumb">', f'  <ol class="{b}__list" role="list">',
            f'    <li class="{b}__item"><a class="{b}__link" href="/">{_svg(b + "__icon", HOME)}<span class="{b}__sr">Home</span></a></li>']
    rows += [f'    <li class="{b}__item">{sep}{m}</li>' for m in mid]
    rows.append(f'    <li class="{b}__item">{sep}<span class="{b}__current" aria-current="page">{cur_inner or current}</span></li>')
    rows += ["  </ol>", "</nav>"]
    return "\n".join(rows)


def _crumb_water():
    b = "crumb-water-drop"
    html = _crumb_html(b, [f'<a class="{b}__link" href="/accounts">Accounts</a>', f'<a class="{b}__link" href="/accounts/northwind">Northwind</a>'],
                       "", cur_inner=f'{DROP.format(b=b)}<span class="{b}__label">Contract renewal</span>')
    css = f'''{_crumb_base(b)}
.{b}__current {{ position: relative; isolation: isolate; display: inline-flex; align-items: center; box-sizing: border-box; height: 28px; margin-inline-start: 4px; padding: 0 12px; border-radius: 999px; color: var(--on-accent, #fff); font-weight: 600; animation: {b}-ink .15s .34s both; }}
.{b}__current::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); animation: {b}-fill .42s .28s {EASE} both; }}
.{b}__current::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; animation: {b}-ripple .55s .3s ease-out; }}
.{b}__label {{ overflow: hidden; max-width: 24ch; text-overflow: ellipsis; white-space: nowrap; }}
{_drop(b)}
.{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
@keyframes {b}-ink {{ from {{ color: var(--fg, #111318); }} }}
@keyframes {b}-fill {{ from {{ clip-path: circle(0 at 50% 70%); }} to {{ clip-path: circle(110% at 50% 70%); }} }}
{_fall(b)}
{_ripple(b, 1.3)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__current, .{b}__current::before, .{b}__current::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "ripple"], html=html, css=css,
                note="When the page loads, a drop lands on the current page and fills it as a pill, with one ripple: you are here. It plays once per page; the links before it stay plain text links.")


def _crumb_trail():
    b = "crumb-trail"
    html = _crumb_html(b, [f'<a class="{b}__link" href="/settings">Settings</a>', f'<a class="{b}__link" href="/settings/security">Security</a>'],
                       "Single sign-on", sep_cls=True)
    css = f'''{_crumb_base(b)}
.{b} {{ --_d: -6px; }}
.{b}:dir(rtl) {{ --_d: 6px; }}
.{b}__item {{ animation: {b}-step .32s {EASE} both; }}
.{b}__item:nth-child(2) {{ animation-delay: .08s; }}
.{b}__item:nth-child(3) {{ animation-delay: .16s; }}
.{b}__item:nth-child(4) {{ animation-delay: .24s; }}
.{b}__chev {{ stroke-dasharray: 1; animation: {b}-draw .25s ease-out both; }}
.{b}__item:nth-child(2) .{b}__chev {{ animation-delay: .1s; }}
.{b}__item:nth-child(3) .{b}__chev {{ animation-delay: .18s; }}
.{b}__item:nth-child(4) .{b}__chev {{ animation-delay: .26s; }}
.{b}__current {{ position: relative; display: block; overflow: hidden; max-width: 24ch; padding: 0 6px 2px; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__current::after {{ content: ""; position: absolute; left: 6px; right: 6px; bottom: 0; height: 2px; border-radius: 2px; background: var(--accent, #2f62e8); transform-origin: 0 50%; animation: {b}-mark .3s .42s {EASE} both; }}
.{b}:dir(rtl) .{b}__current::after {{ transform-origin: 100% 50%; }}
@keyframes {b}-step {{ from {{ opacity: 0; translate: var(--_d) 0; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes {b}-mark {{ from {{ scale: 0 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__item, .{b}__chev, .{b}__current::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="trail", name="Trail", family="Creative", tags=["motion", "playful", "arrival", "stagger"], html=html, css=css,
                note="As the page arrives the path is laid down crumb by crumb, each arrow drawing itself, and ends with an underline under the current page. Under half a second; use it on pages people reach from search or a link, not on every click inside a tree.")


def _crumb_unfold():
    b = "crumb-unfold"
    sep = _crumb_sep(b)
    fold = (f'<details class="{b}__extra"><summary class="{b}__more" aria-label="2 more levels"><span aria-hidden="true">…</span></summary>'
            f'<span class="{b}__hidden"><a class="{b}__link" href="/finance">Finance</a>{sep}<a class="{b}__link" href="/finance/reports">Reports</a></span></details>')
    html = _crumb_html(b, [fold, f'<a class="{b}__link" href="/finance/reports/q3">Q3 close</a>'], "Variance analysis")
    css = f'''{_crumb_base(b)}
.{b} {{ --_d: -10px; }}
.{b}:dir(rtl) {{ --_d: 10px; }}
.{b}__current {{ display: block; overflow: hidden; max-width: 24ch; padding: 0 6px; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__extra {{ display: inline-flex; align-items: center; gap: 2px; }}
.{b}__more {{ display: inline-grid; place-items: center; box-sizing: border-box; min-width: 32px; height: 28px; border-radius: 6px; color: var(--muted, #666e7b); font-weight: 700; letter-spacing: .08em; list-style: none; cursor: pointer; transition: background-color .12s, color .12s; }}
.{b}__more::-webkit-details-marker {{ display: none; }}
.{b}__more:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__more:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__extra[open] .{b}__more {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--accent, #2f62e8); }}
.{b}__hidden {{ display: inline-flex; align-items: center; gap: 2px; }}
.{b}__extra[open] .{b}__hidden > :is(.{b}__link, .{b}__sep) {{ animation: {b}-out .32s {EASE} both; }}
.{b}__extra[open] .{b}__hidden > :nth-child(2) {{ animation-delay: .05s; }}
.{b}__extra[open] .{b}__hidden > :nth-child(3) {{ animation-delay: .1s; }}
@keyframes {b}-out {{ from {{ opacity: 0; translate: var(--_d) 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__extra[open] .{b}__hidden > :is(.{b}__link, .{b}__sep) {{ animation: none; }} .{b}__link, .{b}__more {{ transition: none; }} }}'''
    return dict(id="unfold", name="Unfold", family="Creative", tags=["motion", "playful", "overflow", "disclosure"], html=html, css=css,
                note="A long path folds its middle into … ; opening it slides the hidden levels out in place, one after the other, instead of in a menu. The fold is a native <details>, so Enter or Space opens it and screen readers hear 2 more levels, expanded.")


# ------------------------------------------------------------------ pagination

def _pager_html(b, cur_inner=lambda b, n: str(n), pages=(1, None, 4, 5, 6, None, 12), cur=5):
    li = lambda x: f'    <li class="{b}__item">{x}</li>'  # noqa: E731
    rows = [f'<nav class="{b}" aria-label="Pagination">', f'  <ul class="{b}__list" role="list">',
            li(f'<a class="{b}__link {b}__link--prev" href="?page={cur - 1}" rel="prev" aria-label="Previous page">{_svg(b + "__icon", CHEV_L)}</a>')]
    for n in pages:
        if n is None:
            rows.append(f'    <li class="{b}__item" aria-hidden="true"><span class="{b}__gap">…</span></li>')
        elif n == cur:
            rows.append(li(f'<a class="{b}__link" href="?page={n}" aria-label="Page {n}" aria-current="page">{cur_inner(b, n)}</a>'))
        else:
            rows.append(li(f'<a class="{b}__link" href="?page={n}" aria-label="Page {n}">{n}</a>'))
    rows += [li(f'<a class="{b}__link {b}__link--next" href="?page={cur + 1}" rel="next" aria-label="Next page">{_svg(b + "__icon", CHEV)}</a>'), "  </ul>", "</nav>"]
    return "\n".join(rows)


def _pager_base(b, radius="999px"):
    return f'''.{b}__list {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px; margin: 0; padding: 0; list-style: none; }}
.{b}__link {{ position: relative; display: grid; place-items: center; box-sizing: border-box; min-width: 36px; height: 36px; padding: 0 8px; border-radius: {radius}; color: var(--fg, #111318); font-size: 14px; font-weight: 500; font-variant-numeric: tabular-nums; text-decoration: none; -webkit-tap-highlight-color: transparent; transition: background-color .15s, color .15s; }}
.{b}__link:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__link:not([href]), .{b}__link[aria-disabled="true"] {{ color: var(--muted, #666e7b); opacity: .45; pointer-events: none; }}
.{b}__gap {{ display: block; min-width: 20px; color: var(--muted, #666e7b); text-align: center; }}
.{b}:dir(rtl) .{b}__icon {{ scale: -1 1; }}'''


def _pager_water():
    b = "pager-water-drop"
    html = _pager_html(b, cur_inner=lambda b, n: f'{DROP.format(b=b)}<span class="{b}__num">{n}</span>')
    css = f'''{_pager_base(b)}
.{b}__link[aria-current="page"] {{ isolation: isolate; color: var(--on-accent, #fff); font-weight: 600; animation: {b}-ink .15s .32s both; }}
.{b}__link[aria-current="page"]::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); animation: {b}-fill .38s .28s {EASE} both; }}
.{b}__link[aria-current="page"]::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; animation: {b}-ripple .55s .3s ease-out; }}
.{b}__link[aria-current="page"]:hover {{ background: none; }}
{_drop(b)}
.{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
@keyframes {b}-ink {{ from {{ color: var(--fg, #111318); }} }}
@keyframes {b}-fill {{ from {{ clip-path: circle(0 at 50% 70%); }} to {{ clip-path: circle(75% at 50% 70%); }} }}
{_fall(b)}
{_ripple(b, 1.6)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__link[aria-current="page"], .{b}__link[aria-current="page"]::before, .{b}__link[aria-current="page"]::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "ripple"], html=html, css=css,
                note="Each new page lands with a drop on its number, which fills and ripples once. The current page is a link with aria-current=\"page\"; the motion plays on load, so it marks the page you just moved to.")


def _pager_jelly():
    b = "pager-jelly"
    html = _pager_html(b)
    css = f'''{_pager_base(b)}
.{b}__link {{ transition: background-color .15s, color .15s, scale .5s {SPRING}; }}
.{b}__link:active {{ scale: .84 1.1; transition: background-color .15s, color .15s, scale .1s ease-out; }}
.{b}__link[aria-current="page"] {{ background: var(--fg, #111318); color: var(--bg, #fff); font-weight: 600; animation: {b}-wobble .6s; }}
@keyframes {b}-wobble {{ 0% {{ scale: .6; }} 25% {{ scale: 1.2 .8; }} 45% {{ scale: .9 1.1; }} 65% {{ scale: 1.05 .96; }} 82% {{ scale: .98 1.02; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link, .{b}__link:active {{ scale: 1; transition: background-color .15s, color .15s; }} .{b}__link[aria-current="page"] {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "press"], html=html, css=css,
                note="Page numbers squash under the finger and spring back; the current page wobbles into its ink pill when it loads. Scale only, so the row never reflows.")


def _pager_flip():
    b = "pager-page-flip"
    html = _pager_html(b, cur_inner=lambda b, n: f'<span class="{b}__num">{n}</span>', pages=(1, 2, 3, 4, None, 18), cur=3)
    css = f'''{_pager_base(b, "8px")}
.{b} {{ --_n: 2px; }}
.{b}:dir(rtl) {{ --_n: -2px; }}
.{b}__link {{ border: 1px solid var(--line, #e5e7eb); }}
.{b}__link[aria-current="page"] {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-weight: 600; transform-origin: 50% 0; animation: {b}-flip .5s {EASE} both; }}
.{b}__link[aria-current="page"]:hover {{ background: var(--accent, #2f62e8); }}
.{b}__icon {{ transition: translate .2s {EASE}; }}
.{b}__link--next:hover .{b}__icon {{ translate: var(--_n) 0; }}
.{b}__link--prev:hover .{b}__icon {{ translate: calc(-1 * var(--_n)) 0; }}
@keyframes {b}-flip {{ 0% {{ opacity: 0; transform: perspective(160px) rotateX(80deg); }} 60% {{ opacity: 1; transform: perspective(160px) rotateX(-14deg); }} 100% {{ transform: perspective(160px) rotateX(0); }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link[aria-current="page"] {{ animation: none; }} .{b}__icon, .{b}__link {{ transition: none; }} .{b}__link--next:hover .{b}__icon, .{b}__link--prev:hover .{b}__icon {{ translate: none; }} }}'''
    return dict(id="page-flip", name="Page flip", family="Creative", tags=["motion", "playful", "arrival", "flip"], html=html, css=css,
                note="The current page drops in from its top edge like a flip-calendar page, and the arrows lean the way they go on hover. The flip plays once on load; in right-to-left pages the arrows mirror and lean the other way.")


# ------------------------------------------------------------------ side navigation

def _side_link(b, href, icon, text, cur=False, count=None, extra=""):
    c = f'<span class="{b}__count">{count}<span class="{b}__sr"> unread</span></span>' if count else ""
    return (f'<a class="{b}__link" href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if cur else ""}>{extra}'
            f'{_svg(b + "__icon", icon, 20, 1.8)}<span class="{b}__text">{text}</span>{c}</a>')


def _side_base(b):
    return f'''.{b} {{ box-sizing: border-box; width: 240px; padding: 8px; color: var(--fg, #111318); font-size: 14px; }}
.{b}__list {{ display: grid; gap: 2px; margin: 0; padding: 0; list-style: none; }}
.{b}__link {{ position: relative; isolation: isolate; display: flex; align-items: center; gap: 10px; box-sizing: border-box; min-height: 36px; padding: 0 10px; border-radius: 8px; color: var(--muted, #666e7b); text-decoration: none; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s, color .15s; }}
.{b}__icon {{ position: relative; flex: none; }}
.{b}__text {{ flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__count {{ min-width: 20px; padding: 0 6px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 18px; text-align: center; font-variant-numeric: tabular-nums; }}
.{b}__link:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__link[aria-current="page"] {{ color: var(--fg, #111318); font-weight: 600; }}
{_sr(b)}'''


def _side_simple(b, cur_extra=""):
    rows = [(f"/home", HOME, "Home", False, None), ("/inbox", INBOX, "Inbox", True, 12), ("/tasks", TASKS, "My tasks", False, 3),
            ("/projects", FOLDER, "Projects", False, None), ("/reports", CHART, "Reports", False, None), ("/customers", PEOPLE, "Customers", False, None)]
    items = "\n".join(f'    <li class="{b}__item">{_side_link(b, h, i, t, c, n, cur_extra if c else "")}</li>' for h, i, t, c, n in rows)
    return f'<nav class="{b}" aria-label="Main">\n  <ul class="{b}__list" role="list">\n{items}\n  </ul>\n</nav>'


def _side_water():
    b = "sidenav-water-drop"
    html = _side_simple(b, DROP.format(b=b))
    css = f'''{_side_base(b)}
.{b}__link[aria-current="page"]::before {{ --_x: 20px; content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); animation: {b}-fill .45s .28s {EASE} both; }}
.{b}:dir(rtl) .{b}__link[aria-current="page"]::before {{ --_x: calc(100% - 20px); }}
.{b}__link[aria-current="page"]::after {{ content: ""; position: absolute; inset-inline-start: 10px; top: 50%; width: 20px; height: 20px; margin-top: -10px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; animation: {b}-ripple .55s .28s ease-out; }}
.{b}__link[aria-current="page"] .{b}__icon {{ color: var(--accent, #2f62e8); }}
.{b}__link[aria-current="page"] .{b}__count {{ background: var(--bg, #fff); }}
.{b}__link[aria-current="page"]:hover {{ background: none; }}
{_drop(b, "20px")}
.{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
@keyframes {b}-fill {{ from {{ clip-path: circle(0 at var(--_x) 50%); }} to {{ clip-path: circle(250px at var(--_x) 50%); }} }}
{_fall(b)}
{_ripple(b, 2.2)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__link[aria-current="page"]::before, .{b}__link[aria-current="page"]::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "fill"], html=html, css=css,
                note="On the page you just opened, a drop lands on its icon and a soft tint spreads along the row from there, with one ripple. Current is also shown in bold and with an accent icon, so it doesn't rely on the tint.")


def _side_jelly():
    b = "sidenav-jelly"
    html = _side_simple(b)
    css = f'''{_side_base(b)}
.{b}__link {{ transition: background-color .15s, color .15s, scale .45s {SPRING}; }}
.{b}__link:active {{ scale: .97; transition: background-color .15s, color .15s, scale .1s ease-out; }}
.{b}__link[aria-current="page"] {{ background: var(--bg-2, #f4f5f7); }}
.{b}__link[aria-current="page"] .{b}__icon {{ color: var(--accent, #2f62e8); }}
.{b}__link[aria-current="page"]::before {{ content: ""; position: absolute; inset-inline-start: 0; top: 8px; bottom: 8px; width: 3px; border-radius: 2px; background: var(--accent, #2f62e8); animation: {b}-jelly .6s .1s both; }}
.{b}__link[aria-current="page"] .{b}__count {{ background: var(--bg, #fff); }}
@keyframes {b}-jelly {{ 0% {{ scale: 1 0; }} 30% {{ scale: 1.6 1.3; }} 50% {{ scale: .8 .85; }} 70% {{ scale: 1.15 1.06; }} 86% {{ scale: .95 .98; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__link, .{b}__link:active {{ scale: 1; transition: background-color .15s, color .15s; }} .{b}__link[aria-current="page"]::before {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "indicator"], html=html, css=css,
                note="The current-page bar wobbles into place like jelly when the page loads, and rows give a little under the pointer and spring back. The bar is 3px of accent, so the current page passes 3:1 without the background.")


def _side_cascade():
    b = "sidenav-cascade"
    sub = [("/reports/revenue", "Revenue", True), ("/reports/usage", "Usage", False), ("/reports/exports", "Exports", False)]
    subs = "".join(f'<li class="{b}__item"><a class="{b}__link {b}__link--sub" href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if c else ""}><span class="{b}__text">{t}</span></a></li>' for h, t, c in sub)
    html = (f'<nav class="{b}" aria-label="Main">\n  <ul class="{b}__list" role="list">\n'
            f'    <li class="{b}__item">{_side_link(b, "/home", HOME, "Home")}</li>\n'
            f'    <li class="{b}__item">{_side_link(b, "/inbox", INBOX, "Inbox", count=12)}</li>\n'
            f'    <li class="{b}__item"><details class="{b}__group" open><summary class="{b}__link">{_svg(b + "__icon", CHART, 20, 1.8)}<span class="{b}__text">Reports</span>{_svg(b + "__chev", CHEV)}</summary>'
            f'<ul class="{b}__list {b}__list--sub" role="list">{subs}</ul></details></li>\n'
            f'    <li class="{b}__item">{_side_link(b, "/customers", PEOPLE, "Customers")}</li>\n  </ul>\n</nav>')
    css = f'''{_side_base(b)}
.{b}__group > .{b}__link {{ list-style: none; }}
.{b}__group > .{b}__link::-webkit-details-marker {{ display: none; }}
.{b}__chev {{ flex: none; transition: rotate .4s {SPRING}; }}
.{b}:dir(rtl) .{b}__chev {{ scale: -1 1; }}
.{b}__group[open] .{b}__chev {{ rotate: 90deg; }}
.{b}:dir(rtl) .{b}__group[open] .{b}__chev {{ rotate: -90deg; }}
.{b}__list--sub {{ position: relative; margin-top: 2px; padding-inline-start: 30px; }}
.{b}__list--sub::before {{ content: ""; position: absolute; inset-inline-start: 19px; top: 4px; bottom: 4px; width: 1px; background: var(--line, #e5e7eb); }}
.{b}__link--sub {{ min-height: 32px; }}
.{b}__link--sub[aria-current="page"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); }}
.{b}__group[open] .{b}__link--sub {{ animation: {b}-drop .3s {EASE} both; }}
.{b}__group[open] .{b}__item:nth-child(2) .{b}__link--sub {{ animation-delay: .05s; }}
.{b}__group[open] .{b}__item:nth-child(3) .{b}__link--sub {{ animation-delay: .1s; }}
@keyframes {b}-drop {{ from {{ opacity: 0; translate: 0 -6px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chev, .{b}__link {{ transition: none; }} .{b}__group[open] .{b}__link--sub {{ animation: none; }} }}'''
    return dict(id="cascade", name="Cascade", family="Creative", tags=["motion", "playful", "disclosure", "stagger"], html=html, css=css,
                note="Opening a section springs its arrow round and drops its pages in one after another, so the eye follows them down. The section is a native <details> (Enter or Space), open here because the current page is inside it.")


# ------------------------------------------------------------------ bottom navigation

def _bnav_html(b, cur=1, badge=None, pill_extra=""):
    rows = [("/home", HOME, "Home"), ("/inbox", INBOX, "Inbox"), ("/tasks", TASKS, "Tasks"), ("/account", USER, "Account")]
    items = []
    for i, (h, ic, t) in enumerate(rows):
        on = i == cur
        bd = f'<span class="{b}__badge">{badge}<span class="{b}__sr"> new</span></span>' if badge and t == "Inbox" else ""
        items.append(f'    <li class="{b}__item"><a class="{b}__link" href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if on else ""}>'
                     f'<span class="{b}__pill">{pill_extra if on else ""}{_svg(b + "__icon", ic, 20, 1.8)}{bd}</span><span class="{b}__text">{t}</span></a></li>')
    return f'<nav class="{b}" aria-label="Main">\n  <ul class="{b}__list" role="list">\n' + "\n".join(items) + "\n  </ul>\n</nav>"


def _bnav_base(b):
    return f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 420px; padding: 6px 8px max(6px, env(safe-area-inset-bottom)); border-top: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }}
.{b}__list {{ display: grid; grid-template-columns: repeat(4, 1fr); margin: 0; padding: 0; list-style: none; }}
.{b}__link {{ display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; min-height: 56px; border-radius: 12px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-decoration: none; -webkit-tap-highlight-color: transparent; transition: color .15s; }}
.{b}__pill {{ position: relative; isolation: isolate; display: grid; place-items: center; width: 56px; height: 30px; border-radius: 999px; }}
.{b}__icon {{ position: relative; }}
.{b}__text {{ max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__link:hover {{ color: var(--fg, #111318); }}
.{b}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__link[aria-current="page"] {{ color: var(--fg, #111318); font-weight: 600; }}
{_sr(b)}'''


def _bnav_water():
    b = "bnav-water-drop"
    html = _bnav_html(b, pill_extra=DROP.format(b=b))
    css = f'''{_bnav_base(b)}
.{b}__link[aria-current="page"] .{b}__pill {{ color: var(--on-accent, #fff); animation: {b}-ink .15s .4s both; }}
.{b}__link[aria-current="page"] .{b}__pill::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--accent, #2f62e8); animation: {b}-rise .45s .28s {EASE} both; }}
.{b}__link[aria-current="page"] .{b}__pill::after {{ content: ""; position: absolute; inset: 0; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; animation: {b}-ripple .55s .3s ease-out; }}
{_drop(b, "50%", "60%")}
.{b}__drop {{ animation: {b}-fall .32s {FALLING}; }}
@keyframes {b}-ink {{ from {{ color: var(--fg, #111318); }} }}
@keyframes {b}-rise {{ from {{ clip-path: inset(100% 0 0 0 round 15px); }} to {{ clip-path: inset(0 0 0 0 round 15px); }} }}
{_fall(b)}
{_ripple(b, 1.35)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__link[aria-current="page"] .{b}__pill, .{b}__link[aria-current="page"] .{b}__pill::before, .{b}__link[aria-current="page"] .{b}__pill::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "fill"], html=html, css=css,
                note="Arriving on a tab drops ink into its icon pill, which fills from the bottom up like a glass and ripples once. Each destination is a 56px-tall link, and the bar keeps clear of the home indicator with the safe-area inset.")


def _bnav_jelly():
    b = "bnav-jelly"
    html = _bnav_html(b, cur=0)
    css = f'''{_bnav_base(b)}
.{b}__pill {{ transition: scale .45s {SPRING}; }}
.{b}__link:active .{b}__pill {{ scale: .88 1.06; transition: scale .1s ease-out; }}
.{b}__pill::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 16%, var(--bg, #fff)); scale: 0 1; opacity: 0; }}
.{b}__link[aria-current="page"] .{b}__pill::before {{ scale: 1; opacity: 1; animation: {b}-jelly .6s .05s both; }}
.{b}__link[aria-current="page"] .{b}__icon {{ color: var(--accent, #2f62e8); }}
@keyframes {b}-jelly {{ 0% {{ opacity: 0; scale: .3 1; }} 30% {{ opacity: 1; scale: 1.16 .86; }} 50% {{ scale: .92 1.08; }} 70% {{ scale: 1.04 .97; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pill, .{b}__link:active .{b}__pill {{ scale: 1; transition: none; }} .{b}__link[aria-current="page"] .{b}__pill::before {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "indicator"], html=html, css=css,
                note="The tint behind the current icon stretches out wide and settles with a wobble, and every icon squashes under a tap. Current also gets bold text and an accent icon, not only the tint.")


def _bnav_burst():
    b = "bnav-burst"
    html = _bnav_html(b, cur=0, badge=3)
    css = f'''{_bnav_base(b)}
.{b}__link {{ position: relative; }}
.{b}__link[aria-current="page"] {{ color: var(--accent, #2f62e8); }}
.{b}__link[aria-current="page"]::before {{ content: ""; position: absolute; top: -6px; left: 50%; width: 28px; height: 3px; margin-left: -14px; border-radius: 0 0 3px 3px; background: var(--accent, #2f62e8); }}
.{b}__badge {{ position: absolute; top: -2px; left: calc(50% + 6px); box-sizing: border-box; min-width: 18px; height: 18px; padding: 0 5px; border: 2px solid var(--bg, #fff); border-radius: 999px; background: var(--danger, #b42318); color: var(--on-danger, #fff); font-size: 11px; font-weight: 700; line-height: 14px; text-align: center; font-variant-numeric: tabular-nums; animation: {b}-pop .45s .25s {EASE} both; }}
.{b}__badge::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; animation: {b}-spark .55s .35s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: 0; }} 60% {{ scale: 1.3; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(18)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__badge, .{b}__badge::after {{ animation: none; }} .{b}__link {{ transition: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "badge"], html=html, css=css,
                note="When new items arrive the badge pops in with a small ring of sparks; render a fresh badge element when the count rises and it plays again. The count is read as part of the link (Inbox, 3 new), and current is marked by a bar as well as colour.")


CREATIVE = {
    "split": [_split_water(), _split_jelly(), _split_burst()],
    "toolbar": [_tb_jelly(), _tb_water(), _tb_burst()],
    "menu": [_menu_water(), _menu_jelly(), _menu_burst()],
    "tabs": [_tabs_water(), _tabs_jelly(), _tabs_rise()],
    "breadcrumb": [_crumb_water(), _crumb_trail(), _crumb_unfold()],
    "pagination": [_pager_water(), _pager_jelly(), _pager_flip()],
    "sidenav": [_side_water(), _side_jelly(), _side_cascade()],
    "bottomnav": [_bnav_water(), _bnav_jelly(), _bnav_burst()],
}
