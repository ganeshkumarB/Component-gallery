"""The Creative set for surfaces: accordions, cards, alerts, toasts, notifications, badges, avatars and meters.

Same family as styles/_creative.py (Water drop, Jelly, Burst), plus motifs that fit these components better:
  Cascade      an accordion's rows arrive one after another as the section opens.
  Fan out      stacked things spread apart (a notification group, an avatar stack).
  Bell swing   a bell rings once when something new arrives.
  Rolling count / Liquid fill / Spring fill / Target burst   numbers and meters that arrive with their value.
Arrivals play when the element is added to the page (that is the state change for an alert, a toast or a count);
choices play on :checked or [open]. Everything is plain HTML and CSS, and with prefers-reduced-motion it shows the
end state at once. Loaded by styles/_creative.py, which merges CREATIVE into its own dict."""


def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')
CLOSE = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>')
CHEV = ('<svg class="{b}__chev" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>')

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
FALL = "cubic-bezier(.5, 0, .9, .5)"
AMBER = "#f59e0b"


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2=AMBER):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


def _spark_kf(b, r, ry=None, c1="var(--accent, #2f62e8)"):
    return f"@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1=c1)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(r, ry, c1=c1)}; }} }}"


def _spark_dot(sel):
    """The 4px point the sparks fly out of (a ::after, hidden until its animation runs)."""
    return (f"{sel} {{ content: \"\"; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; "
            f"border-radius: 50%; opacity: 0; pointer-events: none; }}")


def _drop(b, size=8, c="var(--accent, #2f62e8)"):
    h = size // 2
    return (f".{b}__drop {{ position: absolute; left: 50%; top: 50%; width: {size}px; height: {size}px; margin: -{h}px 0 0 -{h}px; "
            f"border-radius: 50% 0 50% 50%; background: {c}; transform: rotate(-45deg); opacity: 0; pointer-events: none; }}")


def _water_kf(b, scale=1.8):
    return (f"@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -24px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} "
            f"100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}\n"
            f"@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: {scale}; }} }}")


def _ring(sel, c="var(--accent, #2f62e8)", inset="-2px"):
    """The ripple ring: a border that the ripple keyframes scale out and fade."""
    return f"{sel} {{ content: \"\"; position: absolute; inset: {inset}; border: 2px solid {c}; border-radius: 50%; opacity: 0; pointer-events: none; }}"


# ------------------------------------------------------------------ accordions

def _acc_base(b):
    return f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 560px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__item {{ border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b}__head {{ display: flex; align-items: center; gap: 12px; box-sizing: border-box; min-height: 52px; padding: 8px; border-radius: 8px; list-style: none; font-weight: 500; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s; }}
.{b}__head::-webkit-details-marker {{ display: none; }}
.{b}__head:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__head:active {{ background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff)); }}
.{b}__head:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__label {{ flex: 1; min-width: 0; overflow-wrap: break-word; }}
.{b}__body {{ margin: 0; padding: 0 8px 16px; color: var(--muted, #666e7b); }}'''


def _acc_html(b, rows, marker):
    return f'<div class="{b}">\n' + "\n".join(
        f'  <details class="{b}__item"{" open" if on else ""}><summary class="{b}__head"><span class="{b}__label">{t}</span>{marker}</summary>'
        f'<p class="{b}__body">{x}</p></details>' for t, x, on in rows) + "\n</div>"


def _acc_water():
    b = "acc-water-drop"
    sign = (f'<span class="{b}__marker" aria-hidden="true"><span class="{b}__drop"></span><svg class="{b}__sign" width="12" height="12" '
            f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true">'
            f'<path d="M5 12h14"/><path class="{b}__bar" d="M12 5v14"/></svg></span>')
    html = _acc_html(b, [
        ("Data retention", "Deleted records stay recoverable for 30, 90 or 365 days, then they are purged for good.", True),
        ("Single sign-on", "Connect your identity provider over SAML 2.0 and require it for every member.", False),
        ("Audit log", "Export every sign-in, permission change and data export as a CSV file.", False)], sign)
    css = f'''{_acc_base(b)}
.{b}__marker {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 24px; height: 24px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; color: var(--muted, #666e7b); transition: border-color .15s, color .15s; }}
.{b}__marker::before {{ content: ""; position: absolute; inset: -2px; border-radius: 50%; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .18s ease-in; }}
{_ring(f".{b}__marker::after")}
{_drop(b)}
.{b}__sign {{ position: relative; }}
.{b}__bar {{ transform-box: fill-box; transform-origin: center; transition: scale .2s; }}
.{b}__head:hover .{b}__marker {{ border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); }}
.{b}__item[open] .{b}__marker {{ border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); transition: border-color .15s, color .1s .3s; }}
.{b}__item[open] .{b}__marker::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .34s .3s {EASE}; }}
.{b}__item[open] .{b}__marker::after {{ animation: {b}-ripple .5s .3s ease-out; }}
.{b}__item[open] .{b}__drop {{ animation: {b}-fall .34s {FALL}; }}
.{b}__item[open] .{b}__bar {{ scale: 1 0; transition: scale .3s .34s {EASE}; }}
{_water_kf(b)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__marker, .{b}__marker::before, .{b}__bar, .{b}__item[open] .{b}__marker, .{b}__item[open] .{b}__marker::before, .{b}__item[open] .{b}__bar {{ transition: none; }} .{b}__item[open] .{b}__marker::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="Opening a section drops colour into its marker: it fills from where the drop lands, ripples, and the plus turns into a minus. Closing drains it at once, so only the open sections are marked.")


def _acc_jelly():
    b = "acc-jelly"
    disc = f'<span class="{b}__disc" aria-hidden="true">{CHEV.format(b=b)}</span>'
    html = _acc_html(b, [
        ("Plan and seats", "Pro plan, 24 of 30 seats in use. Added seats are billed for the rest of the cycle only.", True),
        ("Invoices", "Sent on the 1st of each month to the billing contact, as PDF and CSV.", False),
        ("Payment method", "Card ending 0137, expires 08/27. A backup card is charged if this one fails.", False)], disc)
    css = f'''{_acc_base(b)}
.{b}__disc {{ flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 9px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); transition: background-color .15s, color .15s, scale .1s; }}
.{b}__chev {{ transition: rotate .3s {EASE}; }}
.{b}__head:active .{b}__disc {{ scale: .86; }}
.{b}__item[open] .{b}__disc {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); animation: {b}-wobble .6s; }}
.{b}__item[open] .{b}__chev {{ rotate: 180deg; transition: rotate .55s {SPRING}; }}
.{b}__item[open] .{b}__body {{ animation: {b}-settle .5s {SPRING} backwards; }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 22% {{ scale: 1.3 .72; }} 38% {{ scale: .82 1.18; }} 54% {{ scale: 1.1 .92; }} 72% {{ scale: .96 1.04; }} 100% {{ scale: 1; }} }}
@keyframes {b}-settle {{ from {{ opacity: 0; translate: 0 -10px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__item[open] .{b}__disc, .{b}__item[open] .{b}__body {{ animation: none; }} .{b}__chev, .{b}__item[open] .{b}__chev, .{b}__disc {{ transition: none; }} .{b}__head:active .{b}__disc {{ scale: 1; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "squash"], html=html, css=css,
                note="The marker squashes and wobbles as the section opens, the chevron overshoots its half turn and the text settles in on a spring. Suits short settings groups; on a long FAQ the wobble repeats too often.")


def _acc_cascade():
    b = "acc-cascade"
    rel = [("Version 4.2", "12 December", ["Bulk edit for invoices", "CSV import is three times faster", "SAML single sign-on on every plan"], True),
           ("Version 4.1", "28 November", ["Saved filters in reports", "Approval rules by amount", "Dark mode for the mobile app"], False)]
    html = f'<div class="{b}">\n' + "\n".join(
        f'  <details class="{b}__item"{" open" if on else ""}><summary class="{b}__head"><span class="{b}__label">{v}<span class="{b}__date">{d}</span></span>'
        f'{CHEV.format(b=b)}</summary><ul class="{b}__body" role="list">' + "".join(f'<li class="{b}__row">{r}</li>' for r in rows) + "</ul></details>"
        for v, d, rows, on in rel) + "\n</div>"
    css = f'''{_acc_base(b)}
.{b}__date {{ margin-inline-start: 10px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}
.{b}__chev {{ flex: none; color: var(--muted, #666e7b); transition: rotate .25s {EASE}; }}
.{b}__item[open] .{b}__chev {{ rotate: 180deg; }}
.{b}__body {{ position: relative; display: grid; gap: 10px; padding: 4px 8px 18px 34px; list-style: none; color: var(--fg, #111318); }}
.{b}__body::before {{ content: ""; position: absolute; inset-block: 4px 22px; inset-inline-start: 15px; width: 2px; border-radius: 1px; background: var(--line, #e5e7eb); transform-origin: top; }}
.{b}__row {{ position: relative; }}
.{b}__row::before {{ content: ""; position: absolute; inset-inline-start: -23px; top: 6px; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); box-shadow: 0 0 0 3px var(--bg, #fff); }}
.{b}__item[open] .{b}__body::before {{ animation: {b}-thread .45s {EASE} backwards; }}
.{b}__item[open] .{b}__row {{ animation: {b}-in .32s {EASE} backwards; }}
.{b}__item[open] .{b}__row:nth-child(2) {{ animation-delay: .07s; }}
.{b}__item[open] .{b}__row:nth-child(3) {{ animation-delay: .14s; }}
.{b}__item[open] .{b}__row:nth-child(4) {{ animation-delay: .21s; }}
@keyframes {b}-thread {{ from {{ scale: 1 0; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 8px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__item[open] .{b}__body::before, .{b}__item[open] .{b}__row {{ animation: none; }} .{b}__chev {{ transition: none; }} }}'''
    return dict(id="cascade", name="Cascade", family="Creative", tags=["motion", "playful", "stagger", "changelog"], html=html, css=css,
                note="A thread draws down the open section and its rows arrive one after another, so the eye reads them in order. Made for changelogs and step lists; keep it to about six rows, or the last ones wait too long.")


# ------------------------------------------------------------------ cards

def _card_water():
    b = "card-water-drop"
    tasks = [("Review Q3 budget", "Finance · Due Friday", False), ("Approve vendor contract", "Legal · Done yesterday", True)]
    html = f'<div class="{b}">\n' + "\n".join(
        f'  <label class="{b}__card"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__wash" aria-hidden="true"></span>'
        f'<span class="{b}__box"><span class="{b}__drop" aria-hidden="true"></span>{TICK.format(b=b)}</span>'
        f'<span class="{b}__body"><span class="{b}__title">{t}</span><span class="{b}__meta">{m}</span></span></label>' for t, m, on in tasks) + "\n</div>"
    css = f'''.{b} {{ display: grid; gap: 10px; width: 100%; max-width: 360px; }}
.{b}__card {{ position: relative; display: flex; align-items: flex-start; gap: 12px; box-sizing: border-box; padding: 16px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: border-color .15s; }}
.{b}__card:hover {{ border-color: var(--muted, #666e7b); }}
.{b}__card:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__card:has(:disabled) {{ opacity: .55; cursor: not-allowed; }}
{_hide(b)}
.{b}__wash {{ position: absolute; inset: 0; background: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #fff)); clip-path: circle(0 at 27px 27px); transition: clip-path .2s ease-in; pointer-events: none; }}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 2px solid var(--muted, #666e7b); border-radius: 7px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: border-color .15s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: -2px; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .18s ease-in; }}
.{b}__box::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
{_drop(b)}
.{b}__tick {{ position: relative; width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}__body {{ position: relative; display: grid; gap: 2px; min-width: 0; }}
.{b}__title {{ font-weight: 600; text-decoration: line-through 1.5px transparent; transition: color .2s, text-decoration-color .2s; }}
.{b}__meta {{ color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__input:checked + .{b}__wash {{ clip-path: circle(150% at 27px 27px); transition: clip-path .6s .34s {EASE}; }}
.{b}__input:checked ~ .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked ~ .{b}__box::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .34s .3s {EASE}; }}
.{b}__input:checked ~ .{b}__box::after {{ animation: {b}-ripple .5s .3s ease-out; }}
.{b}__input:checked ~ .{b}__box .{b}__drop {{ animation: {b}-fall .34s {FALL}; }}
.{b}__input:checked ~ .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s .48s ease-out; }}
.{b}__input:checked ~ .{b}__body .{b}__title {{ color: var(--muted, #666e7b); text-decoration-color: currentColor; transition: color .2s .5s, text-decoration-color .2s .5s; }}
{_water_kf(b)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__wash, .{b}__box, .{b}__box::before, .{b}__path, .{b}__title, .{b}__input:checked + .{b}__wash, .{b}__input:checked ~ .{b}__box::before, .{b}__input:checked ~ .{b}__box .{b}__path, .{b}__input:checked ~ .{b}__body .{b}__title {{ transition: none; }} .{b}__input:checked ~ .{b}__box::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "task", "fill"], html=html, css=css,
                note="Marking a task done drops colour into its box, then a soft tint spreads across the whole card from that spot and the title is struck through. The card is one big label, so the whole surface ticks the checkbox.")


def _card_jelly():
    b = "card-jelly"
    icon = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>')
    html = (f'<a class="{b}" href="/projects/atlas-migration"><span class="{b}__icon" aria-hidden="true">{icon}</span><span class="{b}__body">'
            f'<span class="{b}__title">Atlas migration</span><span class="{b}__text">Move 14 legacy services to the new cluster before the January freeze.</span>'
            f'<span class="{b}__meta">12 of 18 tasks · Updated 2 h ago</span></span></a>')
    css = f'''.{b} {{ position: relative; display: flex; gap: 14px; box-sizing: border-box; width: 100%; max-width: 340px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-decoration: none; -webkit-tap-highlight-color: transparent; transform-origin: 50% 100%; transition: scale .6s {SPRING}, translate .2s {EASE}, box-shadow .2s, border-color .2s; }}
.{b}:hover {{ translate: 0 -2px; border-color: var(--muted, #666e7b); box-shadow: 0 10px 24px -12px rgba(16, 24, 40, .3); }}
.{b}:active {{ scale: 1.02 .95; transition: scale .1s ease-out, translate .2s, box-shadow .2s, border-color .2s; }}
.{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}[aria-disabled="true"] {{ opacity: .55; pointer-events: none; }}
.{b}__icon {{ flex: none; display: grid; place-items: center; width: 40px; height: 40px; border-radius: 12px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); transition: scale .6s .06s {SPRING}; }}
.{b}:active .{b}__icon {{ scale: .8; transition: scale .1s; }}
.{b}__body {{ display: grid; gap: 4px; min-width: 0; }}
.{b}__title {{ font-weight: 600; }}
.{b}:hover .{b}__title {{ text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }}
.{b}__text {{ color: var(--muted, #666e7b); }}
.{b}__meta {{ color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}:hover, .{b}:active {{ scale: 1; translate: none; transition: border-color .2s, box-shadow .2s; }} .{b}__icon, .{b}:active .{b}__icon {{ scale: 1; transition: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "link"], html=html, css=css,
                note="Press the card and it squashes against the surface, then springs back as you let go, with the icon following a beat later. Scale only, so the grid around it never shifts. One link per card: nest no other controls inside.")


def _card_burst():
    b = "card-burst"
    regions = [("Frankfurt", "EU · eu-central-1", True), ("Virginia", "US · us-east-1", False), ("Singapore", "Asia Pacific · ap-southeast-1", False)]
    html = f'<div class="{b}" role="radiogroup" aria-label="Data region">\n' + "\n".join(
        f'  <label class="{b}__option"><input class="{b}__input" type="radio" name="{b}-region"{" checked" if on else ""}>'
        f'<span class="{b}__mark" aria-hidden="true">{TICK.format(b=b)}</span><span class="{b}__title">{t}</span><span class="{b}__meta">{m}</span></label>'
        for t, m, on in regions) + "\n</div>"
    css = f'''.{b} {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; box-sizing: border-box; width: 100%; max-width: 520px; }}
.{b}__option {{ position: relative; display: grid; align-content: start; gap: 2px; box-sizing: border-box; padding: 14px; padding-inline-end: 44px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: border-color .15s, box-shadow .15s; }}
.{b}__option:hover {{ border-color: var(--muted, #666e7b); }}
.{b}__option:has(:checked) {{ border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }}
.{b}__option:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__option:has(:disabled) {{ opacity: .55; cursor: not-allowed; }}
{_hide(b)}
.{b}__mark {{ position: absolute; top: 14px; inset-inline-end: 14px; display: grid; place-items: center; box-sizing: border-box; width: 20px; height: 20px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
{_spark_dot(f".{b}__mark::after")}
.{b}__tick {{ width: 12px; height: 12px; scale: 0; transition: scale .12s ease-in; }}
.{b}__title {{ font-weight: 600; }}
.{b}__meta {{ color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__input:checked + .{b}__mark {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); animation: {b}-pop .4s {EASE}; }}
.{b}__input:checked + .{b}__mark::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__input:checked + .{b}__mark .{b}__tick {{ scale: 1; transition: scale .35s .1s {SPRING}; }}
@keyframes {b}-pop {{ 0% {{ scale: .7; }} 55% {{ scale: 1.18; }} 100% {{ scale: 1; }} }}
{_spark_kf(b, 22)}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__mark, .{b}__input:checked + .{b}__mark::after {{ animation: none; }} .{b}__tick, .{b}__input:checked + .{b}__mark .{b}__tick {{ transition: none; }} }}'''
    return dict(id="burst", name="Burst pick", family="Creative", tags=["motion", "playful", "sparks", "choice"], html=html, css=css,
                note="Choosing a card pops its corner check with a ring of sparks. A real radio group, so arrow keys move the choice. Fits one-off setup choices (a region, a plan); in a long settings form the sparks get old fast.")


# ------------------------------------------------------------------ alerts

def _alert_base(b):
    return f'''.{b} {{ position: relative; display: flex; align-items: flex-start; gap: 12px; box-sizing: border-box; width: 100%; max-width: 560px; padding: 14px 8px 14px 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__content {{ display: grid; flex: 1; gap: 2px; min-width: 0; padding-top: 4px; }}
.{b}__title {{ margin: 0; font-weight: 600; }}
.{b}__text {{ margin: 0; color: var(--muted, #666e7b); }}
.{b}__action {{ justify-self: start; min-height: 28px; margin-top: 4px; padding: 0; border: 0; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 600; cursor: pointer; text-underline-offset: 3px; }}
.{b}__action:hover {{ text-decoration: underline; }}
.{b}__close {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__action:focus-visible, .{b}__close:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 6px; }}
.{b}__action:disabled, .{b}__close:disabled {{ opacity: .45; cursor: not-allowed; }}'''


def _alert_html(b, role, icon, title, text, action):
    return (f'<div class="{b}" role="{role}">\n  <span class="{b}__icon" aria-hidden="true">{icon}</span>\n'
            f'  <div class="{b}__content"><p class="{b}__title">{title}</p><p class="{b}__text">{text}</p>'
            f'<button class="{b}__action" type="button">{action}</button></div>\n'
            f'  <button class="{b}__close" type="button" aria-label="Dismiss">{CLOSE}</button>\n</div>')


def _alert_water():
    b = "alert-water-drop"
    icon = (f'<span class="{b}__drop"></span><svg class="{b}__glyph" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>')
    html = _alert_html(b, "status", icon, "Your export is ready", "invoices-2024-Q4.csv, 2.4 MB. The link works for 7 days.", "Download")
    css = f'''{_alert_base(b)}
.{b} {{ animation: {b}-in .2s ease-out; }}
.{b}__icon {{ position: relative; flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; color: var(--on-accent, #fff); }}
.{b}__icon::before {{ content: ""; position: absolute; inset: 0; border-radius: 50%; background: var(--accent, #2f62e8); animation: {b}-fill .4s .3s {EASE} backwards; }}
{_ring(f".{b}__icon::after", inset="0")}
.{b}__icon::after {{ animation: {b}-ripple .55s .3s ease-out; }}
{_drop(b)}
.{b}__drop {{ animation: {b}-fall .34s {FALL}; }}
.{b}__glyph {{ position: relative; animation: {b}-show .25s .55s ease-out backwards; }}
.{b}__content {{ animation: {b}-rise .35s .1s {EASE} backwards; }}
@keyframes {b}-in {{ from {{ opacity: 0; }} }}
@keyframes {b}-fill {{ from {{ clip-path: circle(0 at 50% 62%); }} to {{ clip-path: circle(75% at 50% 62%); }} }}
@keyframes {b}-show {{ from {{ opacity: 0; scale: .5; }} }}
@keyframes {b}-rise {{ from {{ opacity: 0; translate: 0 4px; }} }}
{_water_kf(b, 2)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}, .{b}__icon::before, .{b}__icon::after, .{b}__glyph, .{b}__content {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "ripple"], html=html, css=css,
                note="When the alert is added, a drop falls into the icon spot, fills it with a ripple, and the text rises in beside it. It plays once on insertion, so it suits results that arrive while people wait (exports, syncs), not alerts that are there on page load.")


def _alert_jelly():
    b = "alert-jelly"
    icon = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg>')
    html = _alert_html(b, "status", icon, "Your trial ends in 3 days", "After 16 December, 8 projects become read-only until you choose a plan.", "Choose a plan")
    css = f'''{_alert_base(b)}
.{b} {{ border-color: color-mix(in srgb, var(--warning, #b54708) 35%, var(--bg, #fff)); background: color-mix(in srgb, var(--warning, #b54708) 9%, var(--bg, #fff)); transform-origin: 50% 100%; animation: {b}-land .65s; }}
.{b}__icon {{ display: grid; flex: none; place-items: center; height: 28px; color: var(--warning, #b54708); }}
.{b}__text {{ color: color-mix(in srgb, var(--fg, #111318) 78%, var(--bg, #fff)); }}
.{b}__action {{ color: var(--fg, #111318); text-decoration: underline; text-decoration-thickness: 1px; }}
.{b}__close:hover {{ background: color-mix(in srgb, var(--warning, #b54708) 14%, var(--bg, #fff)); }}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -14px; animation-timing-function: cubic-bezier(.5, 0, .8, .6); }} 30% {{ opacity: 1; translate: 0 0; scale: 1; animation-timing-function: ease-out; }} 45% {{ scale: 1.015 .9; }} 62% {{ scale: .995 1.04; }} 80% {{ scale: 1.004 .985; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b} {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "arrival", "squash"], html=html, css=css,
                note="The warning drops into place and squashes as it lands, then settles: hard to miss without flashing. Body text is a darker mix than muted, so it keeps 4.5:1 on the amber tint.")


def _alert_burst():
    b = "alert-burst"
    html = _alert_html(b, "status", TICK.format(b=b), "Import finished", "2,340 contacts added to Customers. 12 rows were skipped as duplicates.", "Review skipped rows")
    css = f'''{_alert_base(b)}
.{b}__icon {{ position: relative; flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--success, #067647); color: var(--bg, #fff); animation: {b}-pop .45s {EASE} backwards; }}
{_spark_dot(f".{b}__icon::after")}
.{b}__icon::after {{ animation: {b}-spark .6s .12s ease-out; }}
.{b}__tick {{ width: 16px; height: 16px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 0; animation: {b}-draw .3s .22s ease-out backwards; }}
@keyframes {b}-pop {{ 0% {{ scale: 0; }} 60% {{ scale: 1.18; }} 100% {{ scale: 1; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} }}
{_spark_kf(b, 26, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}__icon, .{b}__icon::after, .{b}__path {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "success"], html=html, css=css,
                note="The check pops in, draws itself and throws sparks in green and amber the moment the alert appears. Keep it for long jobs that finished (an import, a migration); a routine Saved doesn't need fireworks.")


# ------------------------------------------------------------------ toasts

def _toast_base(b):
    return f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 360px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__stack {{ display: flex; flex-direction: column; gap: 8px; }}
.{b}__toast {{ position: relative; display: flex; align-items: center; gap: 10px; box-sizing: border-box; min-height: 52px; padding: 8px; padding-inline-start: 14px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 12px 32px -12px rgba(16, 24, 40, .28), 0 2px 6px -2px rgba(16, 24, 40, .1); }}
.{b}__toast[hidden] {{ display: none; }}
.{b}__icon {{ position: relative; flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; }}
.{b}__text {{ flex: 1; min-width: 0; margin: 0; font-weight: 500; overflow-wrap: break-word; }}
.{b}__action, .{b}__link {{ display: inline-flex; flex: none; align-items: center; min-height: 36px; padding: 0 10px; border: 0; border-radius: 8px; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 600; text-decoration: none; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.{b}__close {{ display: grid; flex: none; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__action:hover, .{b}__link:hover, .{b}__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__action:focus-visible, .{b}__link:focus-visible, .{b}__close:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__action:disabled, .{b}__close:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__timer {{ position: absolute; inset-inline: 0; bottom: 0; height: 3px; background: color-mix(in srgb, var(--accent, #2f62e8) 70%, transparent); transform-origin: left; animation: {b}-drain 6s linear forwards; }}
.{b}__timer:dir(rtl) {{ transform-origin: right; }}
.{b}__toast:hover .{b}__timer, .{b}__toast:focus-within .{b}__timer {{ animation-play-state: paused; }}
@keyframes {b}-drain {{ to {{ transform: scaleX(0); }} }}'''


def _toast_html(b, icon, text, extra=""):
    return (f'<section class="{b}" aria-label="Notifications">\n  <div class="{b}__stack" aria-live="polite">\n'
            f'    <div class="{b}__toast"><span class="{b}__icon" aria-hidden="true">{icon}</span><p class="{b}__text">{text}</p>{extra}'
            f'<button class="{b}__close" type="button" aria-label="Dismiss">{CLOSE}</button><span class="{b}__timer" aria-hidden="true"></span></div>\n'
            f'  </div>\n</section>')


def _toast_water():
    b = "toast-water-drop"
    icon = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 0 0-14.9-3M4 13a8 8 0 0 0 14.9 3"/><path d="M4 4v4h4M20 20v-4h-4"/></svg>')
    html = _toast_html(b, icon, "Changes synced to 3 devices")
    css = f'''{_toast_base(b)}
.{b}__toast {{ animation: {b}-in .7s; }}
.{b}__icon {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); animation: {b}-land .36s .26s ease-out; }}
{_ring(f".{b}__icon::after", inset="0")}
.{b}__icon::after {{ animation: {b}-ripple .55s .28s ease-out; }}
@keyframes {b}-in {{ 0% {{ opacity: 0; translate: 0 -28px; clip-path: circle(14px at 28px 50%); animation-timing-function: {FALL}; }} 12% {{ opacity: 1; }} 40% {{ translate: 0 0; clip-path: circle(14px at 28px 50%); animation-timing-function: {EASE}; }} 100% {{ clip-path: circle(420px at 28px 50%); }} }}
@keyframes {b}-land {{ 0% {{ scale: 1; }} 40% {{ scale: 1.25 .78; }} 100% {{ scale: 1; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 2.2; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__toast, .{b}__icon, .{b}__icon::after, .{b}__timer {{ animation: none; }} .{b}__action, .{b}__link, .{b}__close {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "arrival", "ripple"], html=html, css=css,
                note="The toast arrives as a drop: its icon falls into place, ripples, and the rest of the toast spreads out from where it landed. The region is static here; fix it to a corner in your app. The timer pauses on hover and focus.")


def _toast_jelly():
    b = "toast-jelly"
    icon = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10h14V9M10 13h4"/></svg>')
    html = _toast_html(b, icon, "3 invoices archived", f'<button class="{b}__action" type="button">Undo</button>')
    css = f'''{_toast_base(b)}
.{b}__toast {{ transform-origin: 50% 100%; animation: {b}-in .6s; }}
.{b}__icon {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
@keyframes {b}-in {{ 0% {{ opacity: 0; translate: 0 20px; scale: .96; animation-timing-function: cubic-bezier(.3, .7, .4, 1); }} 38% {{ opacity: 1; translate: 0 0; scale: 1.035 .9; animation-timing-function: ease-out; }} 58% {{ scale: .985 1.04; }} 78% {{ scale: 1.008 .99; }} 100% {{ opacity: 1; translate: 0 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__toast, .{b}__timer {{ animation: none; }} .{b}__action, .{b}__link, .{b}__close {{ transition: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "arrival", "undo"], html=html, css=css,
                note="Rises from below and lands with a soft squash, like something set down on a table. Undo sits next to the message for the whole timer, which pauses while the pointer or focus is on the toast.")


def _toast_burst():
    b = "toast-burst"
    html = _toast_html(b, TICK.format(b=b), "Report published to 12 viewers", f'<a class="{b}__link" href="/reports/q3-revenue">Open</a>')
    css = f'''{_toast_base(b)}
.{b}__toast {{ animation: {b}-in .25s ease-out; }}
.{b}__icon {{ background: var(--success, #067647); color: var(--bg, #fff); animation: {b}-pop .45s .1s {EASE} backwards; }}
{_spark_dot(f".{b}__icon::after")}
.{b}__icon::after {{ animation: {b}-spark .6s .22s ease-out; }}
.{b}__tick {{ width: 16px; height: 16px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 0; animation: {b}-draw .3s .3s ease-out backwards; }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 8px; }} }}
@keyframes {b}-pop {{ 0% {{ scale: 0; }} 60% {{ scale: 1.2; }} 100% {{ scale: 1; }} }}
@keyframes {b}-draw {{ from {{ stroke-dashoffset: 1; }} }}
{_spark_kf(b, 20, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}__toast, .{b}__icon, .{b}__icon::after, .{b}__path, .{b}__timer {{ animation: none; }} .{b}__action, .{b}__link, .{b}__close {{ transition: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "success"], html=html, css=css,
                note="A quiet slide in, then the check pops and sparks fly inside the toast. For finished work worth a moment (published, sent, deployed); errors should stay calm and stay put without a timer.")


# ------------------------------------------------------------------ notifications

def _notif_water():
    b = "notif-water-drop"
    rows = [("PN", "<b>Priya Nair</b> mentioned you in <b>Q3 forecast</b>", "2 min ago", False),
            ("JW", "<b>Jonas Weber</b> assigned you <b>INV-2041</b>", "1 h ago", False),
            ("AO", "<b>Amara Okafor</b> approved your expense report", "Yesterday", True)]
    html = (f'<section class="{b}" aria-label="Notifications">\n  <h2 class="{b}__title">Notifications</h2>\n  <ul class="{b}__list" role="list">\n' + "\n".join(
        f'    <li class="{b}__item"><span class="{b}__lead" aria-hidden="true">{i}</span><p class="{b}__text">{t}<span class="{b}__time">{w}</span></p>'
        f'<label class="{b}__mark"><input class="{b}__input" type="checkbox" aria-label="Read"{" checked" if read else ""}>'
        f'<span class="{b}__dot" aria-hidden="true"><span class="{b}__drop"></span></span></label></li>' for i, t, w, read in rows) + "\n  </ul>\n</section>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 420px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__title {{ margin: 0; padding: 14px 16px 10px; font-size: 15px; font-weight: 600; line-height: 22px; }}
.{b}__list {{ margin: 0; padding: 0; list-style: none; }}
.{b}__item {{ display: flex; align-items: flex-start; gap: 12px; padding: 12px 8px 12px 16px; border-top: 1px solid var(--line, #e5e7eb); transition: background-color .3s; }}
.{b}__item:has(.{b}__input:not(:checked)) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #fff)); }}
.{b}__lead {{ flex: none; display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 600; }}
.{b}__text {{ flex: 1; min-width: 0; margin: 0; overflow-wrap: break-word; }}
.{b}__text b {{ font-weight: 600; }}
.{b}__time {{ display: block; color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__mark {{ position: relative; flex: none; display: grid; place-items: center; width: 32px; height: 32px; border-radius: 8px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__mark:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__mark:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}
.{b}__mark:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
{_hide(b)}
.{b}__dot {{ position: relative; box-sizing: border-box; width: 12px; height: 12px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; transition: border-color .15s; }}
.{b}__dot::before {{ content: ""; position: absolute; inset: -2px; border-radius: 50%; background: var(--accent, #2f62e8); scale: 0; transition: scale .15s ease-in; }}
{_ring(f".{b}__dot::after")}
{_drop(b, 6)}
.{b}__mark:hover .{b}__dot, .{b}__input:not(:checked) + .{b}__dot {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:not(:checked) + .{b}__dot::before {{ scale: 1; animation: {b}-fill .4s .28s {SPRING} backwards; }}
.{b}__input:not(:checked) + .{b}__dot::after {{ animation: {b}-ripple .5s .28s ease-out; }}
.{b}__input:not(:checked) + .{b}__dot .{b}__drop {{ animation: {b}-fall .32s {FALL}; }}
@keyframes {b}-fill {{ from {{ scale: 0; }} }}
{_water_kf(b, 2.4)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__input:not(:checked) + .{b}__dot::before, .{b}__input:not(:checked) + .{b}__dot::after {{ animation: none; }} .{b}__item, .{b}__dot, .{b}__dot::before {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "unread", "ripple"], html=html, css=css,
                note="Each unread dot falls in as a drop and ripples when the item arrives, and again when someone marks it unread. The dot is a real checkbox named Read, so marking read and unread works from the keyboard.")


def _notif_bell():
    b = "notif-bell-swing"
    bell = (f'<svg class="{b}__bell" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>')
    html = (f'<button class="{b} {b}--new" type="button" aria-label="Notifications, 3 unread">{bell}<span class="{b}__count" aria-hidden="true">3</span></button>\n'
            f'<button class="{b}" type="button" aria-label="Notifications">{bell}</button>')
    css = f'''.{b} {{ position: relative; display: inline-grid; place-items: center; box-sizing: border-box; width: 44px; height: 44px; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); cursor: pointer; vertical-align: middle; -webkit-tap-highlight-color: transparent; transition: background-color .15s; }}
.{b} + .{b} {{ margin-inline-start: 16px; }}
.{b}:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__bell {{ transform-origin: 50% 2px; transition: scale .5s {SPRING}; }}
.{b}:active:not(:disabled) .{b}__bell {{ scale: .82 .9; transition: scale .1s; }}
.{b}--new .{b}__bell {{ animation: {b}-swing .7s ease-out; }}
.{b}__count {{ position: absolute; top: -7px; inset-inline-end: -7px; display: grid; place-items: center; box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 5px; border: 2px solid var(--bg, #fff); border-radius: 999px; background: var(--danger, #b42318); color: var(--on-danger, #fff); font-size: 11px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; }}
.{b}--new .{b}__count {{ animation: {b}-pop .5s .15s {SPRING} backwards; }}
@keyframes {b}-swing {{ 0% {{ rotate: 0deg; }} 15% {{ rotate: 16deg; }} 32% {{ rotate: -13deg; }} 48% {{ rotate: 9deg; }} 64% {{ rotate: -5deg; }} 80% {{ rotate: 2deg; }} 100% {{ rotate: 0deg; }} }}
@keyframes {b}-pop {{ from {{ scale: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}--new .{b}__bell, .{b}--new .{b}__count {{ animation: none; }} .{b}__bell, .{b}:active:not(:disabled) .{b}__bell {{ scale: 1; transition: none; }} }}'''
    return dict(id="bell-swing", name="Bell swing", family="Creative", tags=["motion", "playful", "arrival", "bell"], html=html, css=css,
                note="When something new arrives the bell swings twice from its top and the count springs in. Add --new with the new count and drop it after the animation, so the bell rings once per arrival, never on a loop.")


def _notif_fan():
    b = "notif-fan-out"
    rows = [("JW", "Jonas Weber", "Moved the launch to Monday 16 December.", "5 min ago"),
            ("PN", "Priya Nair", "Legal sign-off is done.", "20 min ago"),
            ("AO", "Amara Okafor", "Can we add the pricing page to step 4?", "1 h ago"),
            ("LM", "Luca Moretti", "Agreed, I’ll update the copy today.", "1 h ago")]
    html = (f'<div class="{b}">\n  <details class="{b}__fold">\n'
            f'    <summary class="{b}__head"><span class="{b}__lead" aria-hidden="true">JW</span><span class="{b}__text"><b>Jonas Weber</b> and 3 others commented on '
            f'<b>Launch checklist</b><span class="{b}__time">5 min ago</span></span><span class="{b}__count" aria-hidden="true">4</span>{CHEV.format(b=b)}</summary>\n'
            f'    <ul class="{b}__list" role="list">' + "".join(
                f'<li class="{b}__row"><span class="{b}__lead {b}__lead--sm" aria-hidden="true">{i}</span><p class="{b}__text"><b>{n}</b> {t}<span class="{b}__time">{w}</span></p></li>'
                for i, n, t, w in rows) + "</ul>\n  </details>\n</div>")
    css = f'''.{b} {{ position: relative; isolation: isolate; box-sizing: border-box; width: 100%; max-width: 420px; padding-bottom: 12px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}::before, .{b}::after {{ content: ""; position: absolute; z-index: -1; height: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); transition: translate .25s {EASE}, opacity .2s; }}
.{b}::before {{ inset: auto 18px 0; }}
.{b}::after {{ inset: auto 9px 6px; }}
.{b}:has(.{b}__fold[open])::before, .{b}:has(.{b}__fold[open])::after {{ opacity: 0; translate: 0 -12px; }}
.{b}__fold {{ border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
.{b}__head {{ display: flex; align-items: flex-start; gap: 12px; padding: 12px; border-radius: 11px; list-style: none; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s; }}
.{b}__head::-webkit-details-marker {{ display: none; }}
.{b}__head:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__head:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__lead {{ flex: none; display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 600; }}
.{b}__lead--sm {{ width: 24px; height: 24px; font-size: 11px; }}
.{b}__text {{ flex: 1; min-width: 0; margin: 0; overflow-wrap: break-word; }}
.{b}__text b {{ font-weight: 600; }}
.{b}__time {{ display: block; color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__count {{ flex: none; box-sizing: border-box; min-width: 22px; height: 22px; padding: 0 7px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 12px; font-weight: 600; line-height: 22px; text-align: center; }}
.{b}__chev {{ flex: none; margin-top: 3px; color: var(--muted, #666e7b); transition: rotate .25s {EASE}; }}
.{b}__fold[open] .{b}__chev {{ rotate: 180deg; }}
.{b}__list {{ margin: 0; padding: 0 12px 6px 56px; list-style: none; }}
.{b}__row {{ display: flex; gap: 10px; padding: 10px 0; border-top: 1px solid var(--line, #e5e7eb); }}
.{b}__fold[open] .{b}__row {{ animation: {b}-fan .38s {EASE} backwards; }}
.{b}__fold[open] .{b}__row:nth-child(2) {{ animation-delay: .05s; }}
.{b}__fold[open] .{b}__row:nth-child(3) {{ animation-delay: .1s; }}
.{b}__fold[open] .{b}__row:nth-child(4) {{ animation-delay: .15s; }}
@keyframes {b}-fan {{ from {{ opacity: 0; translate: 0 -24px; scale: .96; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__fold[open] .{b}__row {{ animation: none; }} .{b}::before, .{b}::after, .{b}__chev {{ transition: none; }} }}'''
    return dict(id="fan-out", name="Fan out", family="Creative", tags=["motion", "playful", "group", "stack"], html=html, css=css,
                note="Related notifications sit as one card with two edges peeking out below; opening it tucks the edges away and fans the comments out one by one. Grouping keeps a busy thread to one line in the feed.")


# ------------------------------------------------------------------ badges

def _badge_burst():
    b = "badge-burst"
    html = (f'<span class="{b} {b}--done"><span class="{b}__dot" aria-hidden="true"></span>Deployed</span>\n'
            f'<span class="{b}"><span class="{b}__dot" aria-hidden="true"></span>Queued</span>')
    css = f'''.{b} {{ position: relative; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; height: 24px; padding: 0 10px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 1; white-space: nowrap; vertical-align: middle; }}
.{b} + .{b} {{ margin-inline-start: 8px; }}
.{b}__dot {{ flex: none; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}
.{b}--done {{ background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: var(--success, #067647); animation: {b}-pop .4s {EASE}; }}
{_spark_dot(f".{b}--done::after")}
.{b}--done::after {{ animation: {b}-spark .6s .1s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: .7; }} 55% {{ scale: 1.12; }} 100% {{ scale: 1; }} }}
{_spark_kf(b, 50, 20, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}--done, .{b}--done::after {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "status"], html=html, css=css,
                note="Swap the status to --done and the badge pops and throws a ring of sparks, once. The word changes too (Queued to Deployed), so the colour is never the only signal.")


def _badge_jelly():
    b = "badge-jelly"
    icons = [("Inbox, 3 unread", "3", '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>'),
             ("Comments, 12 unread", "12", '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'),
             ("Tasks, more than 99 due", "99+", '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>')]
    html = "\n".join(
        f'<span class="{b}" role="img" aria-label="{lab}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg><span class="{b}__count" aria-hidden="true">{n}</span></span>' for lab, n, p in icons)
    css = f'''.{b} {{ position: relative; display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); vertical-align: middle; }}
.{b} + .{b} {{ margin-inline-start: 18px; }}
.{b}__count {{ position: absolute; top: -7px; inset-inline-start: calc(100% - 14px); display: grid; place-items: center; box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 6px; border: 2px solid var(--bg, #fff); border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 11px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; white-space: nowrap; transform-origin: 30% 100%; animation: {b}-jelly .7s backwards; }}
.{b}:nth-of-type(2) .{b}__count {{ animation-delay: .1s; }}
.{b}:nth-of-type(3) .{b}__count {{ animation-delay: .2s; }}
@keyframes {b}-jelly {{ 0% {{ scale: 0; }} 30% {{ scale: 1.25 .75; }} 46% {{ scale: .85 1.18; }} 62% {{ scale: 1.08 .94; }} 80% {{ scale: .97 1.03; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__count {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly count", family="Creative", tags=["motion", "playful", "count", "squash"], html=html, css=css,
                note="The count lands on its icon like a blob of jelly: it squashes, stretches and settles in 0.7s. Render the count element afresh when the number changes and it plays again; over 99 shows 99+.")


def _badge_roll():
    b = "badge-rolling-count"

    def one(n, unit, mod=""):
        digits = "".join(f'<span class="{b}__digit">{d}</span>' for d in n)
        return (f'<span class="{b}{mod}"><span class="{b}__sr">{n} {unit}</span><span class="{b}__num" aria-hidden="true">{digits}</span>'
                f'<span class="{b}__unit" aria-hidden="true">{unit}</span></span>')
    html = one("128", "new") + "\n" + one("7", "failed", f" {b}--danger")
    css = f'''.{b} {{ --_t: var(--accent, #2f62e8); position: relative; display: inline-flex; align-items: center; gap: 4px; box-sizing: border-box; height: 24px; padding: 0 10px; border-radius: 999px; background: color-mix(in srgb, var(--_t) 12%, var(--bg, #fff)); color: color-mix(in srgb, var(--_t) 80%, var(--fg, #111318)); font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; vertical-align: middle; }}
.{b}--danger {{ --_t: var(--danger, #b42318); }}
.{b} + .{b} {{ margin-inline-start: 8px; }}
.{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__num {{ display: inline-flex; height: 16px; overflow: hidden; font-variant-numeric: tabular-nums; }}
.{b}__digit {{ display: block; animation: {b}-roll .5s cubic-bezier(.34, 1.5, .64, 1) backwards; }}
.{b}__digit:nth-child(2) {{ animation-delay: .07s; }}
.{b}__digit:nth-child(3) {{ animation-delay: .14s; }}
.{b}__digit:nth-child(4) {{ animation-delay: .21s; }}
@keyframes {b}-roll {{ from {{ translate: 0 110%; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__digit {{ animation: none; }} }}'''
    return dict(id="rolling-count", name="Rolling count", family="Creative", tags=["motion", "playful", "count", "odometer"], html=html, css=css,
                note="Each digit rolls up into the badge, left to right, like an odometer settling on the new number. Screen readers get the whole number once from a hidden label, not digit by digit.")


# ------------------------------------------------------------------ avatars

FACES = {"c0": ("#dbe4ff", "#1d3a8a"), "c1": ("#d3f5e3", "#0b5a35"), "c2": ("#fde9c8", "#7a3b05"), "c3": ("#fde0e4", "#8a1538")}


def _faces(sel):
    return "\n".join(f"{sel}--{k} {{ background: {bg}; color: {ink}; }}" for k, (bg, ink) in FACES.items())


def _avatar_fan():
    b = "avatar-fan-out"
    people = [("c0", "PN"), ("c1", "JW"), ("c2", "AO")]
    html = (f'<button class="{b}" type="button" aria-label="Shared with Priya Nair, Jonas Weber, Amara Okafor and 2 others">'
            + "".join(f'<span class="{b}__face {b}__face--{c}" aria-hidden="true">{i}</span>' for c, i in people)
            + f'<span class="{b}__face {b}__face--more" aria-hidden="true">+2</span></button>')
    css = f'''.{b} {{ --_d: 1; display: inline-flex; align-items: center; box-sizing: border-box; height: 48px; padding: 0; padding-inline: 6px 32px; border: 0; border-radius: 999px; background: none; color: var(--fg, #111318); font: inherit; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .15s, scale .4s {SPRING}; }}
.{b}:dir(rtl) {{ --_d: -1; }}
.{b}:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}:active:not(:disabled) {{ scale: .96; transition: scale .1s; }}
.{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__face {{ display: grid; place-items: center; width: 36px; height: 36px; border: 2px solid var(--bg, #fff); border-radius: 50%; font-size: 13px; font-weight: 600; line-height: 1; user-select: none; transition: translate .25s {SPRING}; }}
.{b}__face + .{b}__face {{ margin-inline-start: -12px; }}
{_faces(f".{b}__face")}
.{b}__face--more {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; }}
.{b}:hover:not(:disabled) .{b}__face:nth-child(2) {{ translate: calc(var(--_d) * 8px) 0; }}
.{b}:hover:not(:disabled) .{b}__face:nth-child(3) {{ translate: calc(var(--_d) * 16px) 0; }}
.{b}:hover:not(:disabled) .{b}__face:nth-child(4) {{ translate: calc(var(--_d) * 24px) 0; }}
.{b}:focus-visible .{b}__face:nth-child(2) {{ translate: calc(var(--_d) * 8px) 0; }}
.{b}:focus-visible .{b}__face:nth-child(3) {{ translate: calc(var(--_d) * 16px) 0; }}
.{b}:focus-visible .{b}__face:nth-child(4) {{ translate: calc(var(--_d) * 24px) 0; }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}__face {{ transition: background-color .15s; }} .{b}:active:not(:disabled) {{ scale: 1; }} }}'''
    return dict(id="fan-out", name="Fan out", family="Creative", tags=["motion", "playful", "stack", "hover"], html=html, css=css,
                note="Hover or tab to the stack and the faces spread apart on a spring so each one reads, inside space the button already reserves. One button with one label that names everyone, so the stack is a single tab stop.")


def _avatar_water():
    b = "avatar-water-drop"
    people = [("c0", "PN", "Priya Nair"), ("c1", "JW", "Jonas Weber"), ("c2", "AO", "Amara Okafor")]
    html = "\n".join(f'<span class="{b} {b}--{c}" role="img" aria-label="{n}, online"><span class="{b}__face" aria-hidden="true">{i}</span>'
                     f'<span class="{b}__status" aria-hidden="true"></span></span>' for c, i, n in people)
    css = f'''.{b} {{ position: relative; display: inline-grid; width: 44px; height: 44px; vertical-align: middle; }}
.{b} + .{b} {{ margin-inline-start: 14px; }}
{chr(10).join(f".{b}--{k} {{ --_bg: {bg}; --_ink: {ink}; }}" for k, (bg, ink) in FACES.items())}
.{b}__face {{ display: grid; place-items: center; border-radius: 50%; background: var(--_bg); color: var(--_ink); font-size: 16px; font-weight: 600; line-height: 1; user-select: none; }}
.{b}__status {{ position: absolute; inset-inline-end: 0; bottom: 0; width: 13px; height: 13px; border-radius: 50%; background: #079455; box-shadow: 0 0 0 2px var(--bg, #fff); animation: {b}-fall .5s backwards; }}
{_ring(f".{b}__status::after", "#079455", "0")}
.{b}__status::after {{ animation: {b}-ripple .55s .36s ease-out; }}
.{b}:nth-of-type(2) .{b}__status {{ animation-delay: .15s; }}
.{b}:nth-of-type(2) .{b}__status::after {{ animation-delay: .51s; }}
.{b}:nth-of-type(3) .{b}__status {{ animation-delay: .3s; }}
.{b}:nth-of-type(3) .{b}__status::after {{ animation-delay: .66s; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -28px; scale: .7 1.2; animation-timing-function: {FALL}; }} 15% {{ opacity: 1; }} 70% {{ translate: 0 0; scale: .8 1.2; animation-timing-function: ease-out; }} 85% {{ scale: 1.35 .7; }} 100% {{ translate: 0 0; scale: 1; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .7; scale: 1; }} to {{ opacity: 0; scale: 2.4; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__status, .{b}__status::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Online drop", family="Creative", tags=["motion", "playful", "presence", "ripple"], html=html, css=css,
                note="When someone comes online the green dot falls onto their avatar like a drop, splashes flat and ripples once. Add the status element at that moment for it to play. The darker green keeps 3:1 against the page, and the label says online.")


def _avatar_burst():
    b = "avatar-burst"
    people = [("c0", "PN", "Priya", True, False), ("c1", "JW", "Jonas", False, False), ("c2", "AO", "Amara", False, False), ("c3", "LM", "Luca", False, True)]
    html = f'<div class="{b}" role="radiogroup" aria-label="Assign to">\n' + "\n".join(
        f'  <label class="{b}__option"><input class="{b}__input" type="radio" name="{b}-assignee"{" checked" if on else ""}{" disabled" if off else ""}>'
        f'<span class="{b}__face {b}__face--{c}" aria-hidden="true">{i}</span><span class="{b}__name">{n}</span></label>' for c, i, n, on, off in people) + "\n</div>"
    css = f'''.{b} {{ display: flex; flex-wrap: wrap; gap: 4px; }}
.{b}__option {{ position: relative; display: grid; justify-items: center; gap: 6px; width: 64px; padding: 8px 0 6px; border-radius: 12px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__option:hover {{ color: var(--fg, #111318); }}
.{b}__option:has(:checked) {{ color: var(--fg, #111318); font-weight: 600; }}
.{b}__option:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
{_hide(b)}
.{b}__face {{ position: relative; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 50%; font-size: 15px; font-weight: 600; line-height: 1; transition: box-shadow .2s; }}
{_faces(f".{b}__face")}
{_spark_dot(f".{b}__face::after")}
.{b}__option:hover .{b}__face {{ box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--muted, #666e7b); }}
.{b}__input:checked + .{b}__face {{ box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8); animation: {b}-pop .45s {EASE}; }}
.{b}__input:checked + .{b}__face::after {{ animation: {b}-spark .6s ease-out; }}
.{b}__input:focus-visible + .{b}__face {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 6px; }}
@keyframes {b}-pop {{ 0% {{ scale: .8; }} 50% {{ scale: 1.12; }} 100% {{ scale: 1; }} }}
{_spark_kf(b, 34)}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__face, .{b}__input:checked + .{b}__face::after {{ animation: none; }} .{b}__face {{ transition: none; }} }}'''
    return dict(id="burst", name="Pick burst", family="Creative", tags=["motion", "playful", "sparks", "assign"], html=html, css=css,
                note="Picking an assignee rings their avatar in the accent and throws sparks around it. A native radio group with visible first names, so arrow keys work and nobody is chosen by colour alone. Luca is shown unavailable.")


# ------------------------------------------------------------------ meters

def _meter_liquid():
    b = "meter-liquid-fill"
    # FG-15: aria-valuenow/max in the units the text gives (27 of 30), the fill as a percentage
    items = [("Storage", 62, 100, 62, "62%", "62 GB of 100 GB", ""), ("Seats", 27, 30, 90, "90%", "27 of 30 · Almost full", f" {b}__item--near")]
    html = f'<div class="{b}">\n' + "\n".join(
        f'  <div class="{b}__item{mod}"><div class="{b}__gauge" role="meter" aria-label="{lab}" aria-valuemin="0" aria-valuemax="{mx}" aria-valuenow="{now}" '
        f'aria-valuetext="{det}" style="--_v: {v}"><span class="{b}__liquid"></span></div><div class="{b}__info" aria-hidden="true">'
        f'<span class="{b}__pct">{p}</span><span class="{b}__label">{lab}</span><span class="{b}__detail">{det}</span></div></div>' for lab, now, mx, v, p, det, mod in items) + "\n</div>"
    css = f'''.{b} {{ display: flex; flex-wrap: wrap; gap: 16px 32px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__item {{ --_c: var(--accent, #2f62e8); display: flex; align-items: center; gap: 14px; }}
.{b}__item--near {{ --_c: var(--warning, #b54708); }}
.{b}__gauge {{ position: relative; flex: none; box-sizing: border-box; width: 64px; height: 64px; overflow: hidden; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); }}
.{b}__liquid {{ position: absolute; inset: 0 -25% -50%; background: var(--_c); transform-origin: 50% 0; translate: 0 calc((100 - var(--_v)) * .6px); animation: {b}-pour .7s {EASE} backwards; }}
.{b}__info {{ display: grid; }}
.{b}__pct {{ font-size: 20px; font-weight: 700; line-height: 26px; font-variant-numeric: tabular-nums; }}
.{b}__label {{ font-weight: 500; }}
.{b}__detail {{ color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__item--near .{b}__detail {{ color: var(--warning, #b54708); font-weight: 500; }}
.{b}__item:nth-child(2) .{b}__liquid {{ animation-delay: .12s; }}
@keyframes {b}-pour {{ 0% {{ translate: 0 60px; rotate: 0deg; }} 45% {{ rotate: 9deg; }} 70% {{ rotate: -5deg; }} 88% {{ rotate: 2deg; }} 100% {{ rotate: 0deg; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__liquid {{ animation: none; }} }}'''
    return dict(id="liquid-fill", name="Liquid fill", family="Creative", tags=["motion", "playful", "gauge", "liquid"], html=html, css=css,
                note="The gauge fills like a glass: the level rises to the value while the surface tilts and settles flat. Set --_v and aria-valuenow together. Near the limit it turns amber and says Almost full, so colour isn't the only cue.")


def _meter_spring():
    b = "meter-spring-fill"
    rows = [("API calls this month", "41,200", "50,000", 41200, 50000, 82, ""), ("Seats", "18", "30", 18, 30, 60, ""),
            ("Storage", "94 GB", "100 GB", 94, 100, 94, f" {b}__row--near")]
    html = f'<div class="{b}">\n' + "\n".join(
        f'  <div class="{b}__row{mod}"><div class="{b}__head" aria-hidden="true"><span class="{b}__label">{lab}</span><span class="{b}__value">'
        f'<span class="{b}__used">{u}</span> of {t}</span></div><div class="{b}__track" role="meter" aria-label="{lab}" aria-valuemin="0" aria-valuemax="{mx}" '
        f'aria-valuenow="{now}" aria-valuetext="{u} of {t}{", almost full" if mod else ""}" style="--_v: {v}"><span class="{b}__bar"></span></div></div>'
        for lab, u, t, now, mx, v, mod in rows) + "\n</div>"
    css = f'''.{b} {{ display: grid; gap: 18px; box-sizing: border-box; width: 100%; max-width: 420px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__row {{ --_c: var(--accent, #2f62e8); display: grid; gap: 8px; }}
.{b}__row--near {{ --_c: var(--warning, #b54708); }}
.{b}__head {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px 12px; }}
.{b}__label {{ font-weight: 500; }}
.{b}__value {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{b}__used {{ color: var(--fg, #111318); font-weight: 600; }}
.{b}__row--near .{b}__value::after {{ content: " · Almost full"; color: var(--warning, #b54708); font-weight: 600; }}
.{b}__track {{ position: relative; height: 10px; border-radius: 999px; background: var(--line, #e5e7eb); }}
.{b}__bar {{ position: absolute; inset-block: 0; inset-inline-start: 0; width: calc(var(--_v) * 1%); border-radius: inherit; background: var(--_c); transform-origin: left center; animation: {b}-grow .7s {EASE} backwards; }}
.{b}__bar:dir(rtl) {{ transform-origin: right center; }}
.{b}__row:nth-child(2) .{b}__bar {{ animation-delay: .08s; }}
.{b}__row:nth-child(3) .{b}__bar {{ animation-delay: .16s; }}
@keyframes {b}-grow {{ 0% {{ scale: 0 1; }} 52% {{ scale: 1.06 1; }} 68% {{ scale: .98 1.5; }} 82% {{ scale: 1.01 .8; }} 92% {{ scale: 1 1.1; }} 100% {{ scale: 1 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__bar {{ animation: none; }} }}'''
    return dict(id="spring-fill", name="Spring fill", family="Creative", tags=["motion", "playful", "usage", "spring"], html=html, css=css,
                note="Each bar shoots slightly past its value, springs back and wobbles in thickness as it settles, one row after another. Scale only, so the layout never moves; near the limit the bar turns amber and the row says Almost full.")


def _meter_burst():
    b = "meter-target-burst"
    tick = ('<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')
    rows = [("Q4 new revenue", "$120,000", 120000, 100, True), ("Q4 renewals", "$81,600", 81600, 68, False)]
    html = f'<div class="{b}">\n' + "\n".join(
        f'  <div class="{b}__row{f" {b}__row--met" if met else ""}"><div class="{b}__head" aria-hidden="true"><span class="{b}__label">{lab}</span>'
        f'<span class="{b}__value"><span class="{b}__used">{u}</span> of $120,000</span>' + (f'<span class="{b}__chip">{tick}Target met</span>' if met else "") +
        f'</div><div class="{b}__track" role="meter" aria-label="{lab}" aria-valuemin="0" aria-valuemax="120000" aria-valuenow="{now}" '
        f'aria-valuetext="{u} of $120,000{", target met" if met else ""}" style="--_v: {v}"><span class="{b}__bar"></span></div></div>'
        for lab, u, now, v, met in rows) + "\n</div>"
    css = f'''.{b} {{ display: grid; gap: 20px; box-sizing: border-box; width: 100%; max-width: 420px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__row {{ display: grid; gap: 8px; }}
.{b}__head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; }}
.{b}__label {{ flex: 1 1 auto; font-weight: 500; }}
.{b}__value {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{b}__used {{ color: var(--fg, #111318); font-weight: 600; }}
.{b}__chip {{ display: inline-flex; align-items: center; gap: 4px; height: 22px; padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: var(--success, #067647); font-size: 12px; font-weight: 600; white-space: nowrap; animation: {b}-pop .45s .62s {SPRING} backwards; }}
.{b}__track {{ position: relative; height: 8px; border-radius: 999px; background: var(--line, #e5e7eb); }}
.{b}__bar {{ position: absolute; inset-block: 0; inset-inline-start: 0; width: calc(var(--_v) * 1%); border-radius: inherit; background: var(--accent, #2f62e8); transform-origin: left center; animation: {b}-grow .6s {EASE} backwards; }}
.{b}__bar:dir(rtl) {{ transform-origin: right center; }}
.{b}__row--met .{b}__bar {{ background: var(--success, #067647); }}
.{b}__row--met .{b}__bar::after {{ content: ""; position: absolute; inset-inline-end: 0; top: 50%; width: 4px; height: 4px; margin-top: -2px; border-radius: 50%; opacity: 0; pointer-events: none; animation: {b}-spark .6s .55s ease-out; }}
@keyframes {b}-grow {{ from {{ scale: 0 1; }} }}
@keyframes {b}-pop {{ from {{ opacity: 0; scale: 0; }} }}
{_spark_kf(b, 20, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}__bar, .{b}__chip, .{b}__row--met .{b}__bar::after {{ animation: none; }} }}'''
    return dict(id="target-burst", name="Target burst", family="Creative", tags=["motion", "playful", "goal", "sparks"], html=html, css=css,
                note="Bars fill to their value; one that reaches its target turns green, sparks fly from its end and a Target met chip springs in. Only goals people chase deserve this; quotas and limits should stay calm.")


CREATIVE = {
    "accordion": [_acc_water(), _acc_jelly(), _acc_cascade()],
    "card": [_card_water(), _card_jelly(), _card_burst()],
    "alert": [_alert_water(), _alert_jelly(), _alert_burst()],
    "toast": [_toast_water(), _toast_jelly(), _toast_burst()],
    "notifications": [_notif_water(), _notif_bell(), _notif_fan()],
    "badge": [_badge_burst(), _badge_jelly(), _badge_roll()],
    "avatar": [_avatar_fan(), _avatar_water(), _avatar_burst()],
    "meter": [_meter_liquid(), _meter_spring(), _meter_burst()],
}
