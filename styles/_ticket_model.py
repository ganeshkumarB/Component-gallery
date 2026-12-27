"""Ticket cards, covered end to end: one anatomy for a ticket or pass someone shows at a door (what it is for, when,
where, the seat, the holder, and a stub with a drawn code and the booking reference as text), six looks, every state
and the edge cases of a ticket that must still be read when it is used, cancelled, translated, printed or 320px wide.
Rendered by render() here and, in the browser, by src/assets/js/render-ticket.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <article class="tkt-{look}[ --used | --expired | --cancelled]" [lang] [dir] aria-labelledby="{uid}-title">
            <div __main>
              <header __head> [<p __kicker>] <h3 __title id="{uid}-title"> </header>
              <div __body>
                [<p __status> <span __flag> <svg __ico aria-hidden> Used </span> <span __why>Scanned …</span> </p>]
                <p __when> <time __date datetime> Sat 12 Jun 2027 · 19:30 </time> [<span __zone>] </p>
                <dl __facts> <div __fact> <dt __term> <dd __value> </div> … </dl>
                [<div __actions> <button __btn>Add to wallet<span __sr>: title</span></button>
                                 <button __btn __btn--quiet>Download<span __sr>: title</span></button> </div>]
              </div>
            </div>
            <div __stub>
              [<svg __art __art--bars | __art--grid aria-hidden>]
              <p __ref> <span __ref-label>Booking reference</span> <bdi __ref-value translate="no">NT7K-42QX</bdi> </p>
            </div>
          </article>
Loading:  <article --loading> <div __main aria-busy="true"> <span __bone aria-hidden> ×4 </div>
            <div __stub> <span __bone __bone--art aria-hidden> <p __sr role="status"> </div> </article>
A group (the several-tickets edge): <ul __group role="list" aria-label="2 tickets"> <li __slot> <article …> </li> … </ul>
with each ticket named by its title and its holder (or its seat): aria-labelledby="{uid}-1-title {uid}-1-by".
No script. The drawn code is decoration: random bars or dots that no scanner reads; the reference beside it is the
text a person, a screen reader and a printer get. The card is not a link: only the two buttons take focus.
"""
import html as _h
import re as _re

# Status icons: a different shape each, so the status never rests on colour.
ICONS = dict(
    used='<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    expired='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    cancelled='<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6m0-6-6 6"/>',
)
ICO = ('<svg class="{c}" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
       'stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
# The drawn code. Bars of two widths at uneven gaps, with no guard bars and no quiet zone; dots on a grid with no
# finder squares. Both are made up once and fixed here, so neither is a code a scanner could read.
_THIN = ("M1.25 0v40M10.25 0v40M13.25 0v40M16.25 0v40M19.75 0v40M23.25 0v40M26.25 0v40M35.25 0v40M38.25 0v40M42.75 0v40M46.25 0v40M55.25 0v40M58.25 0v40"
         "M66.25 0v40M69.25 0v40M72.75 0v40M77.25 0v40M80.75 0v40M84.25 0v40M92.75 0v40M96.25 0v40M100.25 0v40M103.25 0v40M111.25 0v40M114.25 0v40")
_THICK = "M5.5 0v40M31.5 0v40M50.5 0v40M62.5 0v40M88.5 0v40M107.5 0v40"
_DOTS = ("M2 2h.01M8 2h.01M11 2h.01M14 2h.01M17 2h.01M20 2h.01M23 2h.01M26 2h.01M2 5h.01M8 5h.01M11 5h.01M20 5h.01M23 5h.01M26 5h.01M17 8h.01M20 8h.01M26 8h.01"
         "M2 11h.01M14 11h.01M23 11h.01M26 11h.01M2 14h.01M11 14h.01M14 14h.01M20 14h.01M2 17h.01M5 17h.01M17 17h.01M20 17h.01M2 20h.01M5 20h.01M17 20h.01"
         "M23 20h.01M2 23h.01M5 23h.01M14 23h.01M17 23h.01M26 23h.01M5 26h.01M8 26h.01M20 26h.01")
ART = dict(
    bars=('<svg class="{c}__art {c}__art--bars" aria-hidden="true" width="120" height="40" viewBox="0 0 120 40" preserveAspectRatio="none" fill="none" '
          f'stroke="currentColor" stroke-width="1.5"><path d="{_THIN}"/><path stroke-width="3" d="{_THICK}"/></svg>'),
    grid=('<svg class="{c}__art {c}__art--grid" aria-hidden="true" width="56" height="56" viewBox="0 0 28 28" fill="none" stroke="currentColor" '
          f'stroke-width="2" stroke-linecap="square"><path d="{_DOTS}"/></svg>'),
)
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_MONO = 'ui-monospace, "SF Mono", Menlo, monospace'


def svg(path, cls):
    return ICO.replace("{c}", cls).replace("{p}", path)


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_w design width, --_bg fill, --_fg ink, --_mut muted ink,
# --_bd edge, --_bw edge width, --_r outer corner, --_rc the corners beside the tear line, --_pad padding, --_sh a
# drop-shadow filter, --_tc / --_tw / --_tk the tear line's colour, width and kind, --_sbg / --_sfg / --_smut the
# stub's fill, ink and muted ink, --_fs / --_fw the title's size and weight, --_btn / --_btnfg / --_btnh the main
# button's fill, ink and hover fill, --_ring focus, --_warn / --_bad the expired and cancelled icons).
# side: the stub sits beside the main part from 380px of container width. extra: further rules, {c} = the look.
# forced: more rules inside the forced-colors block.
_BITE = ("radial-gradient(circle at 0 %s, transparent var(--_n), black calc(var(--_n) + .5px)) 0 0 / 51%% 100%% no-repeat, "
         "radial-gradient(circle at 100%% %s, transparent var(--_n), black calc(var(--_n) + .5px)) 100%% 0 / 51%% 100%% no-repeat")
_INK_BTN = "--_btn: var(--fg, #111318); --_btnfg: var(--bg, #ffffff); --_btnh: var(--fg-hover, #2a2d36);"
LOOKS = [
    dict(id="side", name="Side stub", family="Classic", side=True,
         vars="--_rc: 16px;",
         note="A white ticket with a quiet edge and the stub at the end, behind a dashed tear line. Both parts keep rounded corners, so the notches are drawn by the borders alone. The reference look for an order page or a confirmation email."),
    dict(id="tearoff", name="Tear-off", family="Tinted",
         vars=("--_w: 320px; --_bg: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #ffffff)); --_mut: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg, #ffffff)); "
               "--_bw: 0px; --_r: 16px; --_pad: 24px; --_fs: 22px; --_n: 9px;"),
         extra=[".{c}__main { mask: %s; }" % (_BITE % ("100%", "100%")),
                ".{c}__stub { flex-direction: column; align-items: stretch; mask: %s; }" % (_BITE % ("0", "0")),
                ".{c}__art--bars { inline-size: 100%; block-size: 48px; } .{c}__art--grid { align-self: center; }",
                ".{c}__ref { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 12px; }"],
         note="An upright paper ticket in a tint of the accent, with no border. The stub is at the bottom: two round bites are cut out of the sides at the tear line, and the bars run the full width above the reference. For a phone screen or a narrow column."),
    dict(id="pass", name="Wallet pass", family="Inverted",
         vars=("--_w: 340px; --_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); --_bw: 0px; --_r: 22px; --_pad: 24px; "
               "--_fs: 22px; --_tw: 1px; --_tk: solid; --_tc: color-mix(in srgb, var(--bg, #ffffff) 24%, var(--fg, #111318)); --_btn: var(--bg, #ffffff); --_btnfg: var(--fg, #111318); "
               "--_btnh: color-mix(in srgb, var(--bg, #ffffff) 86%, var(--fg, #111318)); --_ring: var(--bg, #ffffff); --_warn: currentColor; --_bad: currentColor; "
               "--_sh: drop-shadow(0 10px 20px rgba(16, 24, 40, 0.16));"),
         extra=[".{c}__stub { flex-direction: column; align-items: center; padding-block: calc(20px * var(--_k)); }",
                ".{c}__art { box-sizing: border-box; padding: calc(12px * var(--_k)); border-radius: 12px; background-color: var(--bg, #ffffff); color: var(--fg, #111318); }",
                ".{c}__art--bars { inline-size: min(100%, 208px); block-size: calc(48px + 24px * var(--_k)); } .{c}__art--grid { inline-size: calc(64px + 24px * var(--_k)); block-size: calc(64px + 24px * var(--_k)); }",
                ".{c}__ref { justify-items: center; text-align: center; }"],
         note="The page's colours swapped, as a phone wallet shows a pass: a dark card on a light page, a light one on a dark page. No tear line, only a hairline, and the code sits centred on its own light panel with the reference under it. Fill and ink both come from the tokens, so they flip together."),
    dict(id="split", name="Colour block", family="Accent",
         vars="--_w: 480px; --_fs: 24px; --_tk: dotted; --_tw: 2px; " + _INK_BTN,
         extra=[".{c}__main { gap: 0; padding: 0; overflow: hidden; }",
                ".{c}__head { align-content: space-between; gap: calc(20px * var(--_k)); padding: calc(var(--_pad) * var(--_k)); background-color: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }",
                ".{c}__kicker { color: inherit; } .{c}__body { padding: calc(var(--_pad) * var(--_k)); }",
                "@container (min-width: 420px) { .{c}__main { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); } }"],
         forced=".{c}__head { border: 1px solid CanvasText; }",
         note="The name sits in a block of the accent, like a poster: beside the details when there is room, above them when there isn't. The stub is a strip along the bottom behind a dotted line. The accent is spent on the block, so the main button is ink."),
    dict(id="line", name="Line ticket", family="Line", side=True,
         vars="--_bg: transparent; --_bw: 0px; --_r: 0px; --_pad: 0px; --_fs: 22px; --_tw: 1px; --_tc: var(--muted, #666e7b); " + _INK_BTN,
         extra=[".{c} { border-block-start: 2px solid var(--_fg); border-block-end: 1px solid var(--_bd); }",
                ".{c}__main { padding-block: calc(20px * var(--_k)); } .{c}__stub { padding-block: calc(16px * var(--_k)); }",
                ".{c}__kicker { font-family: %s; font-weight: 500; }" % _MONO,
                "@container (min-width: 380px) { .{c}__main { padding-inline-end: calc(20px * var(--_k)); } .{c}__stub { padding: calc(18px * var(--_k)) 0; padding-inline-start: calc(20px * var(--_k)); } }"],
         forced=".{c} { --_bw: 0px; }",
         note="No surface: a 2px rule above, a hairline below and a dashed hairline before the stub. Everything else is type. For receipts, order lists and long pages where a card would be one box too many."),
    dict(id="brutalist", name="Brutalist", family="Playful", side=True,
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0px; --_tc: var(--fg, #111318); --_tw: 2px; --_fw: 800; "
               "--_sbg: #ffd23f; --_sfg: #111318; --_smut: #3d4048; --_sh: drop-shadow(5px 5px 0 var(--fg, #111318)); " + _INK_BTN),
         extra=[".{c} { font-family: %s; }" % _MONO,
                ".{c}__title { letter-spacing: 0; text-transform: uppercase; }"],
         note="Monospace on cream in a 2px frame with a hard shadow, and a yellow stub with dark ink in both themes. Loud on purpose: a gig, a game night, a product with a personality."),
]
FAMILIES = ["Classic", "Tinted", "Inverted", "Accent", "Line", "Playful"]

_DEF = ("--_w: 440px; --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 16px; --_rc: 0px; --_pad: 24px; --_sh: none; "
        "--_tc: color-mix(in srgb, var(--_fg) 34%, transparent); --_tw: 1.5px; --_tk: dashed; --_sbg: var(--_bg); --_sfg: var(--_fg); --_smut: var(--_mut); --_fs: 20px; --_fw: 650; "
        "--_btn: var(--accent, #2f62e8); --_btnfg: var(--on-accent, #ffffff); --_btnh: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); --_ring: var(--accent, #2f62e8); "
        "--_warn: var(--warning, #b54708); --_bad: var(--danger, #b42318);")


def look_css(L):
    c = f"tkt-{L['id']}"
    lines = [
        # the ticket is its own container, so the stub moves by the room the ticket has, not by the screen
        f".{c} {{ --_k: var(--density, 1); {_DEF} {L['vars']} container-type: inline-size; position: relative; display: grid; grid-template-columns: minmax(0, 1fr) auto; box-sizing: border-box; "
        f"width: var(--_w); max-width: 100%; margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; filter: var(--_sh); }}",
        # two pieces, each with its own solid fill and edge: the main part, then the stub under it behind the tear line
        f".{c}__main, .{c}__stub {{ grid-column: 1 / -1; box-sizing: border-box; min-width: 0; border: var(--_bw) solid var(--_bd); background-color: var(--_bg); }}",
        f".{c}__main {{ display: grid; align-content: start; gap: calc(16px * var(--_k)); padding: calc(var(--_pad) * var(--_k)); border-block-end-width: 0; border-radius: var(--_r) var(--_r) var(--_rc) var(--_rc); }}",
        f".{c}__head, .{c}__body {{ display: grid; align-content: start; gap: calc(6px * var(--_k)); min-width: 0; }} .{c}__body {{ gap: calc(12px * var(--_k)); }}",
        f".{c}__kicker {{ margin: 0; color: var(--_mut); font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; }}",
        f".{c}__title {{ margin: 0; font-size: var(--_fs); font-weight: var(--_fw); line-height: 1.25; letter-spacing: -.015em; overflow-wrap: anywhere; text-wrap: balance; }}",
        # used, expired, cancelled: a word and an icon of its own shape; the code fades and a cancelled time is struck
        f".{c}__status {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; margin: 0; font-size: 13px; }}",
        f".{c}__flag {{ display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px 2px 8px; border-radius: 999px; background: color-mix(in srgb, var(--_tone, var(--_mut)) 12%, transparent); color: color-mix(in srgb, var(--_tone, var(--_mut)) 80%, var(--_fg)); font-size: 13px; font-weight: 600; line-height: 18px; }} .{c}__ico {{ flex: none; }} .{c}__why {{ color: var(--_mut); }}",
        f".{c}--expired {{ --_tone: var(--_warn); }} .{c}--cancelled {{ --_tone: var(--_bad); }} .{c}--expired .{c}__ico {{ color: var(--_warn); }} .{c}--cancelled .{c}__ico {{ color: var(--_bad); }} .{c}--cancelled .{c}__date {{ text-decoration: line-through; }}",
        f".{c}--used .{c}__art, .{c}--expired .{c}__art, .{c}--cancelled .{c}__art {{ opacity: .3; }}",
        f".{c}__when {{ display: grid; gap: 2px; margin: 0; }} .{c}__date {{ font-size: 15px; font-weight: 600; font-variant-numeric: tabular-nums; }} .{c}__zone {{ color: var(--_mut); font-size: 13px; }}",
        f".{c}__facts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 96px), 1fr)); gap: calc(12px * var(--_k)) calc(16px * var(--_k)); margin: 0; }}",
        f".{c}__fact {{ display: grid; align-content: start; gap: 2px; min-width: 0; }} .{c}__term {{ color: var(--_mut); font-size: 12px; line-height: 16px; }} .{c}__value {{ margin: 0; font-weight: 600; overflow-wrap: anywhere; }}",
        # at most two actions, both real buttons
        f".{c}__actions {{ display: flex; flex-wrap: wrap; gap: calc(8px * var(--_k)); margin-block-start: calc(4px * var(--_k)); }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(40px * var(--_k)); padding: 0 calc(14px * var(--_k)); border: 1px solid transparent; "
        f"border-radius: min(var(--_r), 8px); background: var(--_btn); color: var(--_btnfg); font: inherit; font-size: 14px; font-weight: 600; line-height: 20px; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__btn--quiet {{ border-color: var(--_mut); background: transparent; color: var(--_fg); }}",
        f".{c}__btn:hover {{ background: var(--_btnh); }}",
        f".{c}__btn--quiet:hover {{ border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, transparent); }}",
        f".{c}__btn:active {{ background: var(--_btnh); transform: translateY(1px); }}",
        f".{c}__btn--quiet:active {{ background: color-mix(in srgb, var(--_fg) 14%, transparent); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        # the stub: the drawn code (decoration) and the reference as text that can be selected in one click
        f".{c}__stub {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: calc(10px * var(--_k)) calc(16px * var(--_k)); padding: calc(16px * var(--_k)) calc(var(--_pad) * var(--_k)); "
        f"border-block-start: var(--_tw) var(--_tk) var(--_tc); border-radius: var(--_rc) var(--_rc) var(--_r) var(--_r); background-color: var(--_sbg); color: var(--_sfg); }}",
        f".{c}__art {{ flex: none; display: block; max-width: 100%; }} .{c}__art--bars {{ inline-size: min(100%, 120px); block-size: 40px; }} .{c}__art--grid {{ inline-size: 56px; block-size: 56px; }}",
        f".{c}__ref {{ display: grid; gap: 2px; min-width: 0; margin: 0; }} .{c}__ref-label {{ color: var(--_smut); font-size: 11px; font-weight: 600; line-height: 14px; letter-spacing: .04em; text-transform: uppercase; }}",
        f".{c}__ref-value {{ font-family: {_MONO}; font-size: 15px; font-weight: 600; letter-spacing: .04em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; user-select: all; }}",
        f".{c}__sr {{ {_HIDE} }}",
        # loading: bones in both pieces, hidden from screen readers, with one sentence said instead
        f".{c}__bone {{ display: block; height: 12px; border-radius: 6px; background: color-mix(in srgb, currentColor 16%, transparent); animation: {c}-wait 1.4s ease-in-out infinite alternate; }}",
        f".{c}__bone--title {{ width: 70%; height: 22px; }} .{c}__bone--short {{ width: 45%; }} .{c}__bone--art {{ width: min(100%, 120px); height: 40px; }}",
        f"@keyframes {c}-wait {{ to {{ opacity: .45; }} }}",
        # several tickets: a list, one whole ticket per item
        f".{c}__group {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--density, 1)); box-sizing: border-box; max-width: 100%; margin: 0; padding: 0; list-style: none; }} .{c}__slot {{ min-width: 0; }}",
    ]
    if L.get("side"):
        # with room, the stub moves beside the main part and the tear line turns upright
        lines.append(
            f"@container (min-width: 380px) {{ .{c}__main {{ grid-column: 1; border-block-end-width: var(--_bw); border-inline-end-width: 0; border-radius: var(--_rc); border-start-start-radius: var(--_r); border-end-start-radius: var(--_r); }} "
            f".{c}__stub {{ grid-column: 2; flex-direction: column; flex-wrap: nowrap; align-items: stretch; justify-content: center; inline-size: calc(148px * var(--_k)); padding: calc(20px * var(--_k)); "
            f"border-block-start: var(--_bw) solid var(--_bd); border-inline-start: var(--_tw) var(--_tk) var(--_tc); border-radius: var(--_rc); border-start-end-radius: var(--_r); border-end-end-radius: var(--_r); }} "
            f".{c}__art--bars {{ inline-size: 100%; }} .{c}__art--grid {{ align-self: flex-start; }} }}")
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    lines += [
        f"@container (max-width: 300px) {{ .{c}__title {{ font-size: min(var(--_fs), 18px); }} }}",
        f"@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bone {{ animation: none; }} .{c}__btn {{ transition: none; }} .{c}__btn:active {{ transform: none; }} }}",
        f"@media print {{ .{c} {{ break-inside: avoid; filter: none; -webkit-print-color-adjust: exact; print-color-adjust: exact; }} .{c}__slot {{ break-inside: avoid; }} .{c}__actions {{ display: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ --_bw: 1px; --_bd: CanvasText; --_tw: 1px; --_tc: CanvasText; filter: none; }} .{c}__main, .{c}__stub {{ mask: none; }} .{c}__btn {{ border-color: ButtonText; }} "
        f".{c}__btn:focus-visible {{ outline-color: Highlight; }} .{c}__bone {{ background: GrayText; }} {L.get('forced', '').replace('{c}', c)} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every event, venue, person and reference here is invented.
BASE = dict(
    kicker="Concert · Admit one", title="Night Tide Orchestra",
    datetime="2027-06-12T19:30+01:00", date="Sat 12 Jun 2027", time="19:30", sep=" · ", zone="Doors 18:45 · Port Linden time",
    place_label="Venue", place="Harbour Hall, Port Linden", seat_label="Seat", seat="Row C · 12", holder_label="Holder", holder="Maya Lindqvist",
    more=[],   # further facts between the seat and the holder, as [term, value] pairs: a gate, a zone
    ref_label="Booking reference", ref="NT7K-42QX", code="bars",
    wallet="Add to wallet", download="Download", btn_sr=": {name}",
    status="", used_text="Used", used_why="Scanned on 12 Jun 2027 at 18:52",
    expired_text="Expired", expired_why="Not used. The event ended on 12 Jun 2027",
    cancelled_text="Cancelled", cancelled_why="By the organiser. Refunded on 2 Jun 2027",
    loading_text="Loading ticket…", group_label="{n} tickets",
    kicker_on=True, zone_on=True, holder_on=True, actions_on=True, loading=False,
)


def esc(s):
    return _h.escape(str(s))


def _ticket(c, m, uid, ind="", n=0):
    """One ticket as lines, indented by ind. n > 0 inside a group: the ids carry the ticket's number, and the ticket
    is named by its title and by its holder, or by its seat when no holder is shown."""
    key = f"{uid}-{n}" if n else uid
    st = m.get("status") or ""
    mods = (f" {c}--{st}" if st else "") + (f" {c}--loading" if m.get("loading") else "")
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("loading"):
        out = [f'{ind}<article {" ".join(attrs)}>', f'{ind}  <div class="{c}__main" aria-busy="true">']
        for mod in (f" {c}__bone--short", f" {c}__bone--title", "", f" {c}__bone--short"):
            out.append(f'{ind}    <span class="{c}__bone{mod}" aria-hidden="true"></span>')
        out += [f"{ind}  </div>", f'{ind}  <div class="{c}__stub"><span class="{c}__bone {c}__bone--art" aria-hidden="true"></span>',
                f'{ind}    <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>', f"{ind}  </div>", f"{ind}</article>"]
        return out
    holder = m["holder"] if m.get("holder_on") else ""
    by = "holder" if holder else "seat"
    who = holder or m["seat"]
    attrs.append(f'aria-labelledby="{key}-title' + (f" {key}-by" if n and who else "") + '"')
    out = [f'{ind}<article {" ".join(attrs)}>', f'{ind}  <div class="{c}__main">', f'{ind}    <header class="{c}__head">']
    if m.get("kicker_on") and m["kicker"]:
        out.append(f'{ind}      <p class="{c}__kicker">{esc(m["kicker"])}</p>')
    out.append(f'{ind}      <h3 class="{c}__title" id="{key}-title">{esc(m["title"])}</h3>')
    out += [f"{ind}    </header>", f'{ind}    <div class="{c}__body">']
    if st:
        out.append(f'{ind}      <p class="{c}__status"><span class="{c}__flag">{svg(ICONS[st], f"{c}__ico")}{esc(m[st + "_text"])}</span>'
                   f'<span class="{c}__why">{esc(m[st + "_why"])}</span></p>')
    zone = f'<span class="{c}__zone">{esc(m["zone"])}</span>' if m.get("zone_on") and m["zone"] else ""
    out.append(f'{ind}      <p class="{c}__when"><time class="{c}__date" datetime="{esc(m["datetime"])}">{esc(m["date"] + m["sep"] + m["time"])}</time>{zone}</p>')
    out.append(f'{ind}      <dl class="{c}__facts">')
    facts = [[m["place_label"], m["place"], ""], [m["seat_label"], m["seat"], "seat"]] + [[x[0], x[1], ""] for x in m["more"]] + [[m["holder_label"], holder, "holder"]]
    for term, value, role in facts:
        if not value:
            continue
        ident = f' id="{key}-by"' if n and role == by else ""
        out.append(f'{ind}        <div class="{c}__fact"><dt class="{c}__term">{esc(term)}</dt><dd class="{c}__value"{ident}>{esc(value)}</dd></div>')
    out.append(f"{ind}      </dl>")
    if m.get("actions_on") and not st:
        sr = f'<span class="{c}__sr">{esc(m["btn_sr"].replace("{name}", who if n and who else m["title"]))}</span>'
        out.append(f'{ind}      <div class="{c}__actions">')
        out.append(f'{ind}        <button class="{c}__btn" type="button">{esc(m["wallet"])}{sr}</button>')
        out.append(f'{ind}        <button class="{c}__btn {c}__btn--quiet" type="button">{esc(m["download"])}{sr}</button>')
        out.append(f"{ind}      </div>")
    out += [f"{ind}    </div>", f"{ind}  </div>", f'{ind}  <div class="{c}__stub">']
    if m.get("code") in ART:
        out.append(f'{ind}    {ART[m["code"]].replace("{c}", c)}')
    out.append(f'{ind}    <p class="{c}__ref"><span class="{c}__ref-label">{esc(m["ref_label"])}</span><bdi class="{c}__ref-value" translate="no">{esc(m["ref"])}</bdi></p>')
    out += [f"{ind}  </div>", f"{ind}</article>"]
    return out


def render(look, m, uid="ticket"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts. m["tickets"] (a
    list of models) draws a group, one whole ticket per list item. uid prefixes the ids that name each ticket."""
    m = {**BASE, **m}
    c = f"tkt-{look['id']}"
    if not m.get("tickets"):
        return "\n".join(_ticket(c, m, uid))
    outer = {k: v for k, v in m.items() if k != "tickets"}
    out = [f'<ul class="{c}__group" role="list" aria-label="{esc(m["group_label"].replace("{n}", str(len(m["tickets"]))))}">']
    for i, x in enumerate(m["tickets"]):
        out += [f'  <li class="{c}__slot">'] + _ticket(c, {**outer, **x}, uid, "    ", i + 1) + ["  </li>"]
    out.append("</ul>")
    return "\n".join(out)


def named(html):
    """Every ticket is an article with a title, a date in a <time datetime> and its reference as text (or says it's
    loading); a status is a word, the drawn code is hidden from screen readers, and each button has text."""
    arts = _re.findall(r"<article .*?</article>", html, flags=_re.S)
    for a in arts:
        if "--loading" in a.split(">")[0]:
            if not _re.search(r'role="status">[^<\s]', a):
                return False
            continue
        if not _re.search(r'<h3 class="[^"]*__title" id="[^"]+">[^<\s]', a):
            return False
        if not _re.search(r'<time class="[^"]*__date" datetime="[^"]+">[^<\s]', a):
            return False
        if not _re.search(r'__ref-value" translate="no">[^<\s]', a):
            return False
        if "__status" in a and not _re.search(r'__flag"><svg [^>]*aria-hidden="true"[^>]*>.*?</svg>[^<\s]', a):
            return False
        if "__art" in a and not _re.search(r'<svg class="[^"]*__art [^"]*" aria-hidden="true"', a):
            return False
        if _re.search(r'<button [^>]*>\s*<', a):
            return False
    return bool(arts)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__stub", "__ref-value", "user-select: all", "__art", "--cancelled", "--expired", "--used", "line-through", "__btn--quiet", ":hover", ":active",
                "focus-visible", "__bone", "__group", "container-type", "@container", "pointer: coarse", "prefers-reduced-motion", "@media print", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="used", name="Used", m=dict(status="used")),
    dict(id="expired", name="Expired", m=dict(status="expired")),
    dict(id="cancelled", name="Cancelled", m=dict(status="cancelled")),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "used", "cancelled", "loading")
FORCE_FIRST = ("__btn", "__btn")   # hover, focus and pressed are shown on the first button, Add to wallet

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        kicker="Concert · Admit one · Restricted view",
        title="The Northern Lights Chamber Orchestra and Choir: An Evening of Film Music, Second Night",
        place="Great Hall, Old Customs House Quarter, Port Linden", seat="Upper circle, row AA · 112",
        holder="Dr Anastasia Konstantinopoulou-Fitzgerald", ref="NT7K-42QX-9M3D-77PL")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", kicker="Konzert · 1 Person", title="Nachtflut-Orchester",
        date="Sa., 12. Juni 2027", time="19:30 Uhr", zone="Einlass 18:45 Uhr · Ortszeit Port Linden",
        place_label="Veranstaltungsort", place="Hafenhalle, Port Linden", seat_label="Platz", seat="Reihe C · 12", holder_label="Ticketinhaberin",
        ref_label="Buchungsnummer", wallet="Zum Wallet hinzufügen", download="Herunterladen",
        used_text="Eingelöst", used_why="Gescannt am 12. Juni 2027 um 18:52 Uhr",
        expired_text="Abgelaufen", expired_why="Nicht eingelöst. Die Veranstaltung endete am 12. Juni 2027",
        cancelled_text="Abgesagt", cancelled_why="Vom Veranstalter. Erstattet am 2. Juni 2027",
        loading_text="Ticket wird geladen…", group_label="{n} Tickets")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", kicker="حفل موسيقي · شخص واحد", title="أوركسترا مدّ الليل",
        date="السبت 12 يونيو 2027", time="19:30", zone="فتح الأبواب 18:45 · بتوقيت بورت ليندن",
        place_label="المكان", place="قاعة الميناء، بورت ليندن", seat_label="المقعد", seat="الصف C · 12", holder_label="حامل التذكرة", holder="مايا ليندكفيست",
        ref_label="رقم الحجز", wallet="أضف إلى المحفظة", download="تنزيل",
        used_text="مستخدمة", used_why="مُسحت في 12 يونيو 2027 الساعة 18:52",
        expired_text="منتهية", expired_why="لم تُستخدم. انتهت الفعالية في 12 يونيو 2027",
        cancelled_text="ملغاة", cancelled_why="من المنظِّم. رُدّ المبلغ في 2 يونيو 2027",
        loading_text="جارٍ تحميل التذكرة…", group_label="{n} تذاكر")),
]

CONTROLS = [
    dict(id="code", name="Drawn code", default="bars", options=[
        dict(id="bars", name="Bars", m={}),
        dict(id="grid", name="Dots", m=dict(code="grid")),
        dict(id="none", name="None", m=dict(code="none"))]),
]

PARTS = [
    dict(id="kicker", name="Type line", on=True, m=dict(kicker_on=True), off=dict(kicker_on=False)),
    dict(id="zone", name="Doors and time zone", on=True, m=dict(zone_on=True), off=dict(zone_on=False)),
    dict(id="holder", name="Holder", on=True, m=dict(holder_on=True), off=dict(holder_on=False)),
    dict(id="actions", name="Actions", on=True, m=dict(actions_on=True), off=dict(actions_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title, time and reference", "what it is for, when, and the code as text")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(status="")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__kicker": "left", "__title": "left", "__status": "left", "__date": "left", "__zone": "left", "__term": "left", "__value": "right",
                 "__btn": "left", "__art": "right", "__ref-label": "right", "__ref-value": "right"}
ANATOMY_PICK = {"__term": 0, "__value": 0, "__btn": 0}   # one term, one value and one button, not all of them


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the drawn-code control, then state, then the parts switched on.
    The page's render-ticket.js composes the same way; tools/check.py compares the two."""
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
    """What render-ticket.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, ico=ICO, art=ART,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_LONG, _DE, _AR = CONTENT[0]["m"], CONTENT[1]["m"], CONTENT[2]["m"]
ONLINE = dict(kicker="Online talk · 1 seat", title="Designing for the Slow Web", datetime="2027-09-16T16:00Z", date="Thu 16 Sep 2027", time="16:00 UTC",
              zone="Shown in UTC. Your calendar converts it when you add the ticket", place_label="Where", place="Online, link sent by email",
              seat_label="Access", seat="1 device", ref="SW27-8HQ4")
PAIR = [dict(seat="Row C · 12", holder="Maya Lindqvist", ref="NT7K-42QX"), dict(seat="Row C · 13", holder="Daniel Okoye", ref="NT7K-42QY")]
EDGES = [
    dict(id="code-as-text", title="The code is also text", why="A barcode nobody can scan (a cracked screen, a dead scanner, a printout in the rain) leaves staff with nothing to type, and a screen reader gets a picture with no meaning.",
         rule="The bars or dots are drawn decoration, hidden from screen readers, and not a real code: put your own scannable image in their place. The booking reference is always printed beside them as text, in a monospace face, selectable in one click and marked translate=\"no\". With no code at all, the reference stands alone.",
         ms=[{}, dict(code="none")]),
    dict(id="status-not-colour", title="Used, expired, cancelled", why="A greyed or red ticket says nothing to someone who can't see the tint, and nothing about why, when or what to do next.",
         rule="The status is a word with an icon of its own shape and one line of what happened and when. The drawn code fades and a cancelled time is struck through, but the title, place and seat stay readable: a cancelled ticket still shows what it was for. Buttons that no longer apply are removed.",
         ms=[dict(status="cancelled"), dict(status="used")]),
    dict(id="time-zone", title="Dates, times and zones", why="“06/07 at 7:30” is two different days and two different hours, and an online event at “16:00” is a different moment for everyone who bought a ticket.",
         rule="The date and time are one <time> element with a machine-readable datetime and its offset. The text names the weekday, the month in letters and the year, uses the 24-hour clock, and the line under it says whose time it is: the venue's city, or UTC for an online event.",
         ms=[ONLINE]),
    dict(id="long-title", title="Long event names", why="Festival days, double bills and subtitled talks run to a dozen words, and an ellipsis hides the part that tells two tickets apart.",
         rule="The title wraps, balanced over its lines, and is never cut; the ticket grows taller. In a container under 300px large titles step down to 18px.",
         ms=[dict(title=_LONG["title"])]),
    dict(id="long-name", title="Long names and places", why="Names are checked against an ID at the door. A holder cut to “Dr Anastasia Konstantinopou…” can't be checked, and a venue cut short can't be found.",
         rule="Every value wraps inside its column, long unbroken words included, and the columns re-flow from three to two to one. A long reference breaks where it must and stays one selectable string.",
         ms=[dict(holder=_LONG["holder"], place=_LONG["place"], seat=_LONG["seat"], ref=_LONG["ref"])]),
    dict(id="perforation", title="The tear line and notches", why="A tear line drawn with a gradient, or notches faked with circles in the page's colour, fall apart on another background, in dark mode and in high contrast.",
         rule="The tear line is a border on the stub and the notches are either the two parts' own rounded corners or a mask cut from a solid fill, so the page shows through on any background. All text sits on a solid background colour, and with forced colours the mask is dropped and both parts get a plain border.",
         ms=[{}]),
    dict(id="stub-stacks", title="The stub moves under", why="A stub beside the details needs about 380px. Squeezed into less, the reference wraps letter by letter or the stub is pushed off the edge.",
         rule="The ticket is its own container. Under 380px of it the stub sits below the main part and the tear line turns horizontal; from 380px the side-stub looks put it beside. It follows the room the ticket has, not the screen.",
         ms=[dict(width="narrow", actions_on=False)]),
    dict(id="several-tickets", title="Several tickets", why="A group booking is a pile of near-identical tickets. Unlabelled, a screen reader hears the same title three times, and “Add to wallet” three times with nothing to tell them apart.",
         rule="A group is a <ul> named with the count, one whole ticket per item. Each ticket is named by its title and its holder (or its seat when no holder is shown), and its buttons carry the same name in hidden text.",
         ms=[dict(tickets=PAIR)]),
    dict(id="actions", title="Two actions at most", why="A ticket wrapped in one big link can't be selected or copied, and a row of five buttons buries the one thing people do: get it onto their phone.",
         rule="At most two real buttons: Add to wallet, then Download. The card is not a link. Each button's name ends with the event (or the holder in a group) in hidden text. A used, expired or cancelled ticket has no buttons.",
         ms=[{}, dict(status="expired")]),
    dict(id="print", title="Printing", why="Printed tickets get cut in half by a page break, lose their dark fills and waste paper on buttons nobody can press.",
         rule="In print each ticket stays in one piece (break-inside: avoid), its colours are kept (print-color-adjust: exact), shadows are dropped and the actions are hidden. The code is an SVG and the reference is text, so both print sharp.",
         ms=[dict(actions_on=False)]),
    dict(id="translation", title="30% longer when translated", why="German runs 30–40% longer: “Booking reference” and “Add to wallet” grow, and a fixed stub or button width cuts them.",
         rule="Labels, values and buttons wrap and nothing has a fixed height. Dates are written the way the language writes them; the datetime attribute stays the same. The reference is marked translate=\"no\"; set lang on the article.",
         ms=[dict(_DE)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the stub belongs on the left, and a reference in Latin letters dropped into right-to-left text can come out in the wrong order.",
         rule="The layout uses logical properties, so dir=\"rtl\" puts the stub at the other end with the tear line on its inner side. The reference is a <bdi>, so it keeps its own order whatever surrounds it.",
         ms=[dict(_AR)]),
    dict(id="narrow", title="320px screens", why="On a small phone a ticket has about 288px. Fixed widths push the stub off screen, and the door is the worst place to scroll sideways.",
         rule="The ticket fills the width it gets up to its design width. The stub is under the main part, the facts fall into one or two columns, the buttons wrap, and nothing is cut or scrolls. On touch screens the buttons are 44px tall.",
         ms=[dict(_LONG, width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, shadows and tints, so a borderless ticket melts into the page and a faded code or coloured icon means nothing.",
         rule="Under forced-colors: active both parts get a 1px CanvasText border, the tear line stays as a dashed border, masks and shadows are dropped, the buttons get a ButtonText edge and focus rings use Highlight. The status is still a word.",
         ms=[dict(status="cancelled")]),
    dict(id="reduced-motion", title="Reduced motion", why="A pulsing placeholder is motion nobody asked for, and for some people it is enough to cause dizziness.",
         rule="Only the loading bones and the buttons move. With prefers-reduced-motion: reduce the bones hold still, the buttons change without a transition and the press doesn't shift. The loading sentence is said either way.",
         ms=[dict(loading=True)]),
]

EDGES[7]["wide"] = True   # two whole tickets need the full width of the page's edge grid

SPEC = dict(
    use=["Something a person shows to get in: an event ticket, a boarding pass, a day pass, a voucher.",
         "An order confirmation or a My tickets page, one ticket per person or seat.",
         "A pass that can run out: show when it stops being valid, and say so when it has."],
    avoid=[("What was bought and what it cost", "an invoice or a receipt"),
           ("A product with a price and a Buy button", "a card or a pricing card"),
           ("An event in a list people browse", "a list row or a card that links to the event"),
           ("A code typed in at sign-in", "a code input"),
           ("A real barcode with no text beside it", "the same ticket with its reference printed as text")],
    anatomy=[("Ticket", "", "Required", "An <article> named by its title. Two parts with solid fills: the main part and the stub."),
             ("Type line", "__kicker", "Optional", "What kind of ticket it is and what it admits: Concert · Admit one."),
             ("Title", "__title", "Required", "What the ticket is for. It wraps and is never cut. Set the heading level to fit the page."),
             ("Status", "__status", "Optional", "Used, Expired or Cancelled: a word, an icon of its own shape, and what happened and when."),
             ("Date and time", "__date", "Required", "A <time> with a datetime. Weekday, month in letters, year, 24-hour time."),
             ("Doors and zone", "__zone", "Optional", "When doors open and whose time it is: the venue's city, or UTC."),
             ("Fact label", "__term", "Required", "The <dt> of each fact: Venue, Seat, Gate, Holder."),
             ("Fact value", "__value", "Required", "The <dd>. It wraps inside its column, long names included."),
             ("Actions", "__btn", "Optional", "At most two real buttons: Add to wallet, then Download. Not shown on a ticket that is no longer valid."),
             ("Drawn code", "__art", "Optional", "Decoration, hidden from screen readers. Replace it with your own scannable image."),
             ("Reference label", "__ref-label", "Required", "Names the code: Booking reference."),
             ("Reference", "__ref-value", "Required", "The code as text in a <bdi>: monospace, selectable in one click, never translated.")],
    keys=[("Tab / Shift+Tab", "Moves to Add to wallet, then Download. The ticket, its code and its reference are not stops."),
          ("Enter or Space", "Presses the focused button. Focus stays on it.")],
    sr=[("Ticket", "“Article, Night Tide Orchestra.” Then, in order: the type line, the title as a heading, the status if there is one, the date and time, each fact as a term and its value, the buttons, and the reference."),
        ("Status", "“Cancelled. By the organiser. Refunded on 2 Jun 2027.” The icon is not read."),
        ("Date and time", "“Sat 12 Jun 2027 · 19:30. Doors 18:45 · Port Linden time.”"),
        ("Buttons", "“Add to wallet: Night Tide Orchestra, button.” In a group: “Add to wallet: Maya Lindqvist, button.”"),
        ("Code and reference", "The drawn code is skipped. “Booking reference, NT7K-42QX.”"),
        ("Group", "“List, 2 tickets.” Each ticket: “Article, Night Tide Orchestra, Maya Lindqvist.”"),
        ("Loading", "“Loading ticket…” in place of the ticket.")],
    responsive=[("Width", "The ticket fills its container up to its design width: 320 to 480px, by look."),
                ("Stub", "Under 380px of container the stub is below the main part and the tear line is horizontal; from 380px the side-stub looks put it beside."),
                ("Facts", "Columns of at least 96px: three, two or one as the width allows, in the same order."),
                ("Zoom 200%", "Text wraps and the ticket grows; no part has a fixed height."),
                ("Touch", "Buttons are 40px tall at the default density, never under 36px, and 44px where the pointer is coarse."),
                ("Print", "One ticket per block, colours kept, no shadows, no buttons."),
                ("High contrast", "Both parts get a CanvasText border, the tear line stays, and focus rings use Highlight.")],
    dos=[(dict(date="12/06/27", time="7:30", zone_on=False), "Don't write a date as digits only or a time without its place: 12/06 is 12 June to some readers and 6 December to others.",
          {}, "Do name the weekday and the month, use the 24-hour clock and say whose time it is."),
         (dict(status="cancelled", title="Cancelled", kicker_on=False, zone_on=False, holder_on=False), "Don't replace a cancelled ticket's details with the word Cancelled.",
          dict(status="cancelled"), "Do keep what it was for, and add the status as a word with what happened and when."),
         (dict(title="The Northern Lights Chamber Orch…", holder="Dr Anastasia Konstantinopou…"), "Don't cut a title or a holder's name with an ellipsis.",
          dict(title=_LONG["title"], holder=_LONG["holder"]), "Do let them wrap: the name is checked against an ID at the door.")],
)
