"""Lightboxes, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_lightbox_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and copied
as they are. lightbox.js opens the viewer as a modal <dialog> on the photo pressed, moves with the buttons, the arrow
keys and swipe, announces each photo and returns focus when it closes. Without it every thumbnail is a link to its
file."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_lightbox_model", _P(__file__).with_name("_lightbox_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="lightbox",
    name="Lightboxes",
    prefix="lb",
    blurb="Thumbnails that open each photo large, with its caption, a counter and the way to the next.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_DEMO = {"dark": dict(open=True), "paper": dict(open=True, download=True), "frosted": dict(open=True),
         "overlay": dict(open=True), "polaroid": dict(open=True, labels=True), "brutalist": dict(open=True, at=8)}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "lightbox", "gallery", "photos"],
         html=MODEL.render(L, _DEMO.get(L["id"], {}), f"lb-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

P = MODEL.PHOTOS
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_DARK = dict(view="--_sub: #b4b9c2; --_well: #1d2026; border-radius: 12px; background: #0b0c0f; color: #ffffff;", fc="#ffffff",
             backdrop="rgba(11, 12, 15, .92)", btn="border: 0; border-radius: 999px; background: rgba(255, 255, 255, .12); color: #ffffff;",
             btn_hover="background: rgba(255, 255, 255, .24);", img="border-radius: 4px;")
_PAPER = dict(view="--_sub: var(--muted, #666e7b); --_well: var(--bg-2, #f4f5f7); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318);",
              fc="var(--accent, #2f62e8)", backdrop="color-mix(in srgb, var(--fg, #111318) 40%, transparent)",
              btn="border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318);",
              btn_hover="background: var(--bg-2, #f4f5f7);", img="border: 1px solid var(--line, #e5e7eb); border-radius: 4px;")


def _thumb(c, p, cur=False, hide=False, extra=""):
    a = ' aria-current="true"' if cur else ""
    return (f'<li class="{c}__cell"{" hidden" if hide else ""}><a class="{c}__thumb" href="photos/{p["file"]}" data-lb-caption="{MODEL.esc(p["cap"])}"{a}>'
            f'{MODEL.pic(c, "pic", p["scene"], p["alt"], "slice")}{extra}</a></li>')


def _viewer(c, p, n, dl=False, strip="", hidden=True):
    """The viewer as lightbox.js expects it, on photo p of n, closed (hidden) unless hidden=False."""
    d = f'\n      <a class="{c}__dl" href="photos/{p["file"]}" download>Download</a>' if dl else ""
    return f'''  <dialog class="{c}__view" aria-label="Photo viewer"{" hidden" if hidden else ""}>
    <form class="{c}__form" method="dialog">
      <div class="{c}__bar">
        <p class="{c}__count">1 of {n}</p>{d}
        <button class="{c}__close" type="submit" value="close" data-lb="close" aria-label="Close">{MODEL.icon("x")}</button>
      </div>
      <figure class="{c}__fig">
        <div class="{c}__stage">
          {MODEL.pic(c, "img", p["scene"], p["alt"], "meet")}
          <p class="{c}__wait" hidden><span class="{c}__spin" aria-hidden="true"></span>Loading photo…</p>
          <p class="{c}__fail" hidden>{MODEL.icon("alert")}This photo couldn't be loaded.</p>
        </div>
        <figcaption class="{c}__cap">{MODEL.esc(p["cap"])}</figcaption>
      </figure>
      <button class="{c}__prev" type="button" data-lb="prev" aria-label="Previous photo" aria-disabled="true">{MODEL.icon("prev")}</button>
      <button class="{c}__next" type="button" data-lb="next" aria-label="Next photo">{MODEL.icon("next")}</button>{strip}
      <p class="{c}__live" role="status"></p>
    </form>
  </dialog>'''


def _viewer_css(c, s, chrome=190, areas='"bar bar bar" "prev fig next"', rows="auto minmax(0, 1fr)"):
    """The viewer's rules for a pattern: a modal <dialog>, full screen, 44px buttons; s is the skin."""
    B = f".{c}__prev, .{c}__next, .{c}__close"
    on = ':not([aria-disabled="true"])'
    return f'''.{c}__view {{ --_fc: {s["fc"]}; position: static; box-sizing: border-box; width: 100%; max-width: none; margin: 12px 0 0; padding: 0; border: 0; {s["view"]} }}
.{c} .{c}__view:modal {{ position: fixed; inset: 0; width: 100%; height: 100%; max-height: none; margin: 0; overflow: auto; overscroll-behavior: contain; border: 0; border-radius: 0; }}
.{c}__view:not([open]) {{ display: none; }}
.{c}__view[hidden] {{ display: none; }}
.{c}__view::backdrop {{ background: {s["backdrop"]}; }}
.{c}__form {{ display: grid; grid-template-columns: auto minmax(0, 1fr) auto; grid-template-rows: {rows}; grid-template-areas: {areas}; align-items: center; gap: calc(10px * var(--_k)) calc(8px * var(--_k)); box-sizing: border-box; min-height: 100%; margin: 0; padding: calc(12px * var(--_k)); }}
.{c}__bar {{ grid-area: bar; display: flex; align-items: center; justify-content: flex-end; gap: 8px; }}
.{c}__count {{ margin: 0; margin-inline-end: auto; color: var(--_sub); font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; }}
.{c}__fig {{ grid-area: fig; display: grid; justify-items: center; gap: calc(10px * var(--_k)); min-width: 0; margin: 0; }}
.{c}__stage {{ display: grid; place-items: center; width: 100%; touch-action: pan-y pinch-zoom; }}
.{c}__img {{ display: block; width: 100%; height: auto; aspect-ratio: auto 4 / 3; object-fit: contain; {s["img"]} }}
.{c}__view:modal .{c}__img {{ width: min(100%, calc((100dvh - {chrome}px) * 4 / 3)); }}
.{c}__wait, .{c}__fail {{ display: flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; width: 100%; aspect-ratio: 4 / 3; margin: 0; padding: 16px; border-radius: 6px; background: var(--_well); text-align: center; }}
.{c}__wait[hidden], .{c}__fail[hidden], .{c}__img[hidden] {{ display: none; }}
.{c}__spin {{ flex: none; box-sizing: border-box; width: 16px; height: 16px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}
@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}
.{c}__cap {{ max-width: 60ch; max-height: 80px; margin: 0; overflow-y: auto; overflow-wrap: anywhere; text-align: center; }}
.{c}__prev {{ grid-area: prev; }}
.{c}__next {{ grid-area: next; }}
{B} {{ display: grid; place-items: center; flex: none; width: 44px; height: 44px; margin: 0; padding: 0; font: inherit; cursor: pointer; transition: background-color .15s, opacity .15s, scale .1s; {s["btn"]} }}
.{c}__prev:hover{on}, .{c}__next:hover{on}, .{c}__close:hover {{ {s["btn_hover"]} }}
.{c}__prev:active{on}, .{c}__next:active{on}, .{c}__close:active {{ scale: .94; }}
.{c}__prev[aria-disabled="true"], .{c}__next[aria-disabled="true"] {{ opacity: .4; cursor: not-allowed; }}
.{c}:dir(rtl) .{c}__prev svg, .{c}:dir(rtl) .{c}__next svg {{ scale: -1 1; }}
.{c}__prev:focus-visible, .{c}__next:focus-visible, .{c}__close:focus-visible, .{c}__cap:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: 2px; }}
.{c}__live {{ {_HIDE} }}
@media (max-width: 480px) {{ .{c} .{c}__form {{ grid-template-columns: 1fr 1fr; grid-template-rows: {rows} auto; grid-template-areas: {areas.replace('"bar bar bar"', '"bar bar"').replace('"prev fig next"', '"fig fig" "prev next"').replace('"strip strip strip"', '"strip strip"')}; padding-inline: 0; }} .{c} .{c}__bar, .{c} .{c}__cap {{ padding-inline: 12px; }} .{c} .{c}__img {{ border-radius: 0; }} .{c} .{c}__prev {{ justify-self: start; margin-inline-start: 12px; }} .{c} .{c}__next {{ justify-self: end; margin-inline-end: 12px; }} }}'''


def _quiet(c, moving, extra=""):
    return f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; }} {moving} {{ transition: none; }}{extra} }}"


def _forced(c, extra=""):
    return (f"@media (forced-colors: active) {{ .{c}__view {{ border: 1px solid CanvasText; }} .{c}__pic, .{c}__img {{ forced-color-adjust: none; }} "
            f".{c}__prev, .{c}__next, .{c}__close {{ border: 1px solid ButtonText; }}{extra} }}")


PATTERNS = []

# ------------------------------------------------------------------ a listing header: one big photo, four small, the rest behind "Show all"
c = "lb-mosaic"
_GRID = "\n".join("      " + _thumb(c, p, hide=i >= 5) for i, p in enumerate(P))
PATTERNS.append(dict(
    id="mosaic",
    name="Listing mosaic",
    family="Pattern",
    tags=["listing", "mosaic", "property", "show-all"],
    html=f'''<div class="{c}" data-ug="lightbox" data-lb-count="{{n}} of {{total}}">
  <div class="{c}__wall">
    <ul class="{c}__grid" aria-label="Photos of Flat 3, 14 Harbour Road">
{_GRID}
    </ul>
    <a class="{c}__all" href="photos/" data-lb-open="0"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><path d="M4 13h7v7H4zM13 13h7v7h-7z"/></svg>Show all 8 photos</a>
  </div>
{_viewer(c, P[0], 8)}
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; box-sizing: border-box; width: 480px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__wall {{ position: relative; }}
.{c}__grid {{ display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 4px; margin: 0; padding: 0; list-style: none; }}
.{c}__cell {{ min-width: 0; }}
.{c}__cell:first-child {{ grid-row: span 2; }}
.{c}__cell[hidden] {{ display: none; }}
.{c}__thumb {{ position: relative; display: block; height: 100%; overflow: hidden; text-decoration: none; cursor: zoom-in; }}
.{c}__cell:nth-child(1) .{c}__thumb {{ border-start-start-radius: 12px; border-end-start-radius: 12px; }}
.{c}__cell:nth-child(3) .{c}__thumb {{ border-start-end-radius: 12px; }}
.{c}__cell:nth-child(5) .{c}__thumb {{ border-end-end-radius: 12px; }}
.{c}__pic {{ display: block; width: 100%; height: 100%; aspect-ratio: 1; object-fit: cover; transition: filter .15s; }}
.{c}__thumb:hover .{c}__pic {{ filter: brightness(.86); }}
.{c}__thumb:active .{c}__pic {{ filter: brightness(.78); }}
.{c}__thumb:focus-visible {{ z-index: 1; {_RING} }}
.{c}__all {{ position: absolute; inset-block-end: 12px; inset-inline-end: 12px; display: inline-flex; align-items: center; gap: 6px; min-height: 36px; padding: 0 12px; border: 1px solid #111318; border-radius: 8px; background: #ffffff; color: #111318; font-size: 13px; font-weight: 600; text-decoration: none; box-shadow: 0 2px 8px rgba(17, 19, 24, .3); white-space: nowrap; }}
.{c}__all:hover {{ background: #eef0f3; }}
.{c}__all:active {{ scale: .97; }}
.{c}__all:focus-visible {{ {_RING} }}
{_viewer_css(c, _DARK)}
@container (max-width: 360px) {{ .{c}__grid {{ grid-template-columns: 1fr; }} .{c}__cell:not(:first-child) {{ display: none; }} .{c}__cell:first-child .{c}__thumb {{ border-radius: 12px; }} }}
{_quiet(c, f".{c}__pic, .{c}__prev, .{c}__next, .{c}__close", f" .{c}__all:active {{ scale: none; }}")}
{_forced(c, f" .{c}__all {{ border-color: ButtonText; }} .{c}__thumb:focus-visible, .{c}__all:focus-visible {{ outline-color: Highlight; }}")}''',
    note="The header of a listing: one large photo, four small ones and “Show all 8 photos”, which opens the viewer on the first. The other photos are in the markup, hidden, so the viewer pages through all eight; under 360px only the large one shows.",
))

# ------------------------------------------------------------------ image attachments on a ticket: file name and size, Download in the viewer
c = "lb-attachments"
_ATT = [dict(P[1], file="kitchen-leak.jpg", size="2.4 MB", cap="Kitchen: the leak is under the sink, left of the oven. Sent 12 May, 09:14"),
        dict(P[3], file="bathroom-ceiling.jpg", size="1.8 MB", cap="Bathroom: the stain is on the ceiling above the shower. Sent 12 May, 09:16"),
        dict(P[6], file="hallway-stopcock.jpg", size="960 KB", cap="Hallway: the stopcock is in the cupboard by the front door. Sent 12 May, 09:20")]
_ROWS = "\n".join("    " + _thumb(c, p, extra=f'<span class="{c}__name">{p["file"]}</span><span class="{c}__size">{p["size"]}</span>') for p in _ATT)
PATTERNS.append(dict(
    id="attachments",
    name="Ticket attachments",
    family="Pattern",
    tags=["attachments", "files", "ticket", "download"],
    html=f'''<div class="{c}" data-ug="lightbox" data-lb-count="{{n}} of {{total}}">
  <h3 class="{c}__title">Photos from the tenant</h3>
  <ul class="{c}__grid">
{_ROWS}
  </ul>
{_viewer(c, _ATT[0], 3, dl=True)}
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 420px; max-width: 100%; padding: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__title {{ margin: 0 0 8px; font-size: 14px; font-weight: 600; line-height: 20px; }}
.{c}__grid {{ display: grid; gap: 2px; margin: 0; padding: 0; list-style: none; }}
.{c}__thumb {{ display: grid; grid-template-columns: 48px minmax(0, 1fr) auto; align-items: center; gap: 12px; min-height: 56px; padding-block: 4px; padding-inline: 4px 10px; border-radius: 8px; color: inherit; text-decoration: none; cursor: zoom-in; transition: background-color .15s; }}
.{c}__thumb:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__thumb:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }}
.{c}__thumb:focus-visible {{ {_RING} }}
.{c}__pic {{ display: block; width: 48px; height: 48px; border-radius: 6px; object-fit: cover; }}
.{c}__name {{ overflow: hidden; font-weight: 500; text-overflow: ellipsis; white-space: nowrap; }}
.{c}__size {{ color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{c}__dl {{ display: inline-flex; align-items: center; min-height: 44px; padding: 0 10px; color: inherit; font-size: 13px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }}
.{c}__dl:hover {{ text-decoration-thickness: 2px; }}
.{c}__dl:focus-visible {{ {_RING} }}
{_viewer_css(c, _PAPER)}
{_quiet(c, f".{c}__thumb, .{c}__prev, .{c}__next, .{c}__close")}
{_forced(c, f" .{c} {{ border: 1px solid CanvasText; }} .{c}__thumb:focus-visible {{ outline-color: Highlight; }}")}''',
    note="Photos attached to a ticket, as rows with the file name and size; each opens the viewer, whose bar adds Download. The link's name is the photo's alt text, then its file name and size, so people can tell two kitchen photos apart.",
))

# ------------------------------------------------------------------ one photo in a document, enlarged in place (CSS only)
c = "lb-inline-zoom"
_ZP = P[4]
PATTERNS.append(dict(
    id="inline-zoom",
    name="Inline zoom",
    family="Pattern",
    tags=["figure", "zoom", "inline", "css-only"],
    js=False,
    html=f'''<figure class="{c}">
  <details class="{c}__toggle">
    <summary class="{c}__sum">{MODEL.pic(c, "pic", _ZP["scene"], _ZP["alt"], "meet")}<span class="{c}__hint"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg><span class="{c}__more">Enlarge photo</span><span class="{c}__less">Make smaller</span></span></summary>
  </details>
  <figcaption class="{c}__cap">{_ZP["cap"]}. Photo taken in June, mid-morning.</figcaption>
</figure>''',
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 480px; max-width: 100%; margin: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__toggle {{ margin: 0; }}
.{c}__sum {{ position: relative; display: block; width: 50%; border-radius: 8px; list-style: none; cursor: zoom-in; transition: width .24s cubic-bezier(.2, .8, .2, 1); }}
.{c}__sum::-webkit-details-marker {{ display: none; }}
.{c}__toggle[open] .{c}__sum {{ width: 100%; cursor: zoom-out; }}
.{c}__pic {{ display: block; width: 100%; height: auto; border-radius: 8px; }}
.{c}__hint {{ position: absolute; inset-block-end: 8px; inset-inline-end: 8px; display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 10px; border-radius: 999px; background: rgba(17, 19, 24, .8); color: #ffffff; font-size: 13px; font-weight: 600; white-space: nowrap; transition: background-color .15s, scale .1s; }}
.{c}__less {{ display: none; }}
.{c}__toggle[open] .{c}__more {{ display: none; }}
.{c}__toggle[open] .{c}__less {{ display: inline; }}
.{c}__sum:hover .{c}__hint {{ background: #111318; }}
.{c}__sum:active .{c}__hint {{ scale: .96; }}
.{c}__sum:focus-visible {{ {_RING} }}
.{c}__cap {{ margin-block-start: calc(8px * var(--_k)); color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__sum, .{c}__hint {{ transition: none; }} .{c}__sum:active .{c}__hint {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__pic {{ forced-color-adjust: none; }} .{c}__hint {{ border: 1px solid CanvasText; }} .{c}__sum:focus-visible {{ outline-color: Highlight; }} }}''',
    note="One photo in an article or a report that grows to the full width in place: a <details> whose summary is the photo, so it needs no script and no dialog. Use it when there's one image and people shouldn't lose their place in the text.",
))

# ------------------------------------------------------------------ an album cover that opens a viewer with a filmstrip
c = "lb-album"
_AP = P[:6]
_STRIP = ("\n      <ul class=\"lb-album__grid\" aria-label=\"All photos\">\n"
          + "\n".join("        " + _thumb(c, p, cur=i == 0) for i, p in enumerate(_AP)) + "\n      </ul>")
_COVER = (f'<svg class="{c}__art" aria-hidden="true" viewBox="0 0 160 120" preserveAspectRatio="xMidYMid slice">{MODEL.SCENES["living"]}</svg>')
_ALBUM = f'''<div class="{c}" data-ug="lightbox" data-lb-count="{{n}} of {{total}}">
  <a class="{c}__cover" href="photos/" data-lb-open="0">{_COVER}<span class="{c}__meta"><span class="{c}__name">Flat 3, 14 Harbour Road</span><span class="{c}__n">6 photos</span></span></a>
{_viewer(c, _AP[0], 6, strip=_STRIP)}
</div>'''
PATTERNS.append(dict(
    id="album",
    name="Album with filmstrip",
    family="Pattern",
    tags=["album", "filmstrip", "thumbnails", "viewer"],
    html=_ALBUM,
    show=_ALBUM.replace(" hidden>\n    <form", ">\n    <form", 1),
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__cover {{ position: relative; display: block; width: 280px; max-width: 100%; overflow: hidden; border-radius: 12px; color: #ffffff; text-decoration: none; cursor: zoom-in; }}
.{c}__art {{ display: block; width: 100%; height: auto; transition: scale .2s; }}
.{c}__cover:hover .{c}__art {{ scale: 1.04; }}
.{c}__cover:active .{c}__art {{ scale: 1.01; }}
.{c}__cover:focus-visible {{ {_RING} }}
.{c}__meta {{ position: absolute; inset-inline: 0; inset-block-end: 0; display: grid; padding: 28px 12px 10px; background: linear-gradient(rgba(0, 0, 0, 0), rgba(0, 0, 0, .78) 40%); }}
.{c}__name {{ font-weight: 600; }}
.{c}__n {{ color: #d5d8de; font-size: 13px; }}
{_viewer_css(c, _DARK, 260, '"bar bar bar" "prev fig next" "strip strip strip"', "auto minmax(0, 1fr) auto")}
.{c}__grid {{ grid-area: strip; display: flex; justify-content: safe center; gap: 6px; min-width: 0; margin: 0; padding: 4px; overflow-x: auto; list-style: none; }}
.{c}__cell {{ flex: none; }}
.{c}__thumb {{ display: block; border-radius: 6px; opacity: .6; text-decoration: none; cursor: pointer; transition: opacity .15s; }}
.{c}__thumb:hover {{ opacity: 1; }}
.{c}__thumb:active {{ opacity: .85; }}
.{c}__thumb[aria-current="true"] {{ opacity: 1; outline: 2px solid #ffffff; outline-offset: 2px; }}
.{c}__thumb:focus-visible {{ opacity: 1; outline: 3px solid #8ab4ff; outline-offset: 2px; }}
.{c}__pic {{ display: block; width: 56px; height: 42px; border-radius: 6px; }}
{_quiet(c, f".{c}__art, .{c}__thumb, .{c}__prev, .{c}__next, .{c}__close", f" .{c}__cover:hover .{c}__art {{ scale: none; }}")}
{_forced(c, f" .{c}__art {{ forced-color-adjust: none; }} .{c}__thumb {{ opacity: 1; }} .{c}__thumb[aria-current=\"true\"] {{ outline-color: Highlight; }} .{c}__thumb:focus-visible, .{c}__cover:focus-visible {{ outline-color: Highlight; }}")}''',
    note="A cover that opens a viewer with every photo in a filmstrip under it: the current one is marked (aria-current, not only brighter), and pressing another shows it. For albums people browse rather than step through.",
))
del c

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
