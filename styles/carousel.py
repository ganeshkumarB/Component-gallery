"""Carousels, covered end to end. The anatomy, the six looks, slides per view, every state and the edge cases live in
styles/_carousel_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are. Every track is a scroll-snap list, so swiping works with no script; carousel.js drives the arrows."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_carousel_model", _P(__file__).with_name("_carousel_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="carousel",
    name="Carousel",
    prefix="car",
    blurb="Carousels covered end to end: six looks, one to three slides per view, arrows, dots, a counter, autoplay with a pause button, every state and the edge cases.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "carousel", "slider", "slides"],
         html=MODEL.render(L, {}, f"carousel-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_ART = MODEL._ART


def _svg(cls, p, size=18):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')


# ------------------------------------------------------------------ product photos: a radio group of thumbnails
_PHOTOS = ["Front", "Side", "Back", "In use"]
_gallery_css = [
    ".car-gallery { width: 360px; max-width: 100%; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }",
    f".car-gallery__legend {{ {_HIDE} }}",
    ".car-gallery__stage { position: relative; display: grid; aspect-ratio: 4 / 3; border-radius: 12px; overflow: hidden; }",
    ".car-gallery__slide { grid-area: 1 / 1; display: grid; place-items: end start; padding: 12px; color: #ffffff; font-weight: 600; opacity: 0; transition: opacity .25s; }",
    ".car-gallery__thumbs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }",
    ".car-gallery__thumb { position: relative; display: block; width: 56px; height: 56px; box-sizing: border-box; padding: 3px; border: 2px solid transparent; border-radius: 10px; cursor: pointer; transition: border-color .15s; }",
    ".car-gallery__thumb:hover { border-color: var(--muted, #666e7b); }",
    ".car-gallery__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }",
    ".car-gallery__pic { display: block; width: 100%; height: 100%; border-radius: 6px; }",
    f".car-gallery__text {{ {_HIDE} }}",
    ".car-gallery__thumb:has(.car-gallery__input:checked) { border-color: var(--accent, #2f62e8); }",
    f".car-gallery__thumb:has(.car-gallery__input:focus-visible) {{ {_FOCUS} }}",
    ".car-gallery__thumb:active { scale: .96; }",
]
for i, g in enumerate(_ART[:4], 1):
    _gallery_css.append(f".car-gallery__slide:nth-child({i}), .car-gallery__thumb:nth-child({i}) .car-gallery__pic {{ background: {g}; }}")
    _gallery_css.append(f".car-gallery:has(.car-gallery__thumb:nth-child({i}) .car-gallery__input:checked) .car-gallery__slide:nth-child({i}) {{ opacity: 1; }}")
_gallery_css += [
    "@media (prefers-reduced-motion: reduce) { .car-gallery__slide, .car-gallery__thumb { transition: none; } .car-gallery__thumb:active { scale: none; } }",
    "@media (forced-colors: active) { .car-gallery__thumb:has(.car-gallery__input:checked) { border-color: Highlight; } .car-gallery__pic { border: 1px solid CanvasText; } }",
]

# ------------------------------------------------------------------ a scroll row: no arrows, a focusable region
_RECENT = [("Sprint planning", "Edited 2h ago"), ("Customer journey", "Edited yesterday"), ("Weekly report", "Edited Mon"),
           ("OKR tracker", "Edited 3 days ago"), ("Retrospective", "Edited last week"), ("Roadmap", "Edited last week")]
_scroller_css = [
    ".car-scroller { width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }",
    ".car-scroller__head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 8px; }",
    ".car-scroller__title { margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; }",
    ".car-scroller__all { color: var(--accent, #2f62e8); font-weight: 600; text-decoration: none; }",
    ".car-scroller__all:hover { text-decoration: underline; text-underline-offset: 2px; }",
    ".car-scroller__track { display: flex; gap: 12px; margin: -4px; padding: 4px 4px 10px; list-style: none; overflow-x: auto; overscroll-behavior-x: contain; scroll-snap-type: x proximity; scroll-padding-inline: 4px; scrollbar-width: thin; border-radius: 10px; }",
    ".car-scroller__item { flex: none; width: 136px; scroll-snap-align: start; }",
    ".car-scroller__card { display: grid; gap: 6px; padding: 6px; border-radius: 10px; color: inherit; text-decoration: none; transition: background-color .15s; }",
    ".car-scroller__card:hover { background: var(--bg-2, #f4f5f7); }",
    ".car-scroller__pic { display: block; aspect-ratio: 4 / 3; border-radius: 6px; }",
    ".car-scroller__name { font-weight: 600; }",
    ".car-scroller__meta { color: var(--muted, #666e7b); font-size: 12px; }",
    f".car-scroller__all:focus-visible, .car-scroller__card:focus-visible, .car-scroller__track:focus-visible {{ {_FOCUS} }}",
    "@media (prefers-reduced-motion: reduce) { .car-scroller__card { transition: none; } }",
    "@media (forced-colors: active) { .car-scroller__card { border: 1px solid CanvasText; } }",
]
_scroller_css += [f".car-scroller__item:nth-child(5n+{i}) .car-scroller__pic {{ background: {g}; }}" for i, g in enumerate(_ART, 1)]

# ------------------------------------------------------------------ testimonials: one quote per view, carousel.js
_QUOTES = [("We closed the support backlog in a month, and nobody on the team works weekends any more.", "Priya Nair", "Head of Support, Lumen", "PN"),
           ("Setup took an afternoon. The reports our leadership wanted were there on day one.", "Daniel Okafor", "Operations Lead, Kestrel", "DO"),
           ("It's the first tool our sales and success teams both open every morning.", "Mei Lin", "VP Customer Success, Orbit", "ML")]
_PREV = '<path d="m15 18-6-6 6-6"/>'
_NEXT = '<path d="m9 18 6-6-6-6"/>'
_quotes_css = [
    ".car-quotes { width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }",
    ".car-quotes__track { display: grid; grid-auto-flow: column; grid-auto-columns: 100%; gap: 16px; margin: -6px; padding: 6px; scroll-padding-inline: 6px; list-style: none; overflow-x: auto; overscroll-behavior-x: contain; scroll-snap-type: x mandatory; scroll-behavior: smooth; scrollbar-width: none; }",
    ".car-quotes__track::-webkit-scrollbar { display: none; }",
    ".car-quotes__slide { min-width: 0; scroll-snap-align: start; }",
    ".car-quotes__quote { display: grid; gap: 16px; height: 100%; box-sizing: border-box; margin: 0; padding: 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }",
    ".car-quotes__text { margin: 0; font-size: 16px; line-height: 24px; }",
    ".car-quotes__text p { margin: 0; }",
    ".car-quotes__who { display: flex; align-items: center; gap: 10px; align-self: end; font-size: 13px; line-height: 18px; }",
    ".car-quotes__avatar { display: grid; place-items: center; flex: none; width: 36px; height: 36px; border-radius: 50%; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 700; }",
    ".car-quotes__name { display: block; font-weight: 600; }",
    ".car-quotes__role { color: var(--muted, #666e7b); }",
    ".car-quotes__controls { display: flex; align-items: center; justify-content: center; gap: 12px; margin-top: 12px; }",
    ".car-quotes__count { min-width: 4em; color: var(--muted, #666e7b); font-size: 13px; text-align: center; font-variant-numeric: tabular-nums; }",
    ".car-quotes__arrow { display: grid; place-items: center; width: 36px; height: 36px; margin: 0; padding: 0; border: 1px solid var(--muted, #666e7b); border-radius: 50%; background: transparent; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s, opacity .15s; }",
    '.car-quotes__arrow:hover:not([aria-disabled="true"]) { background: var(--bg-2, #f4f5f7); }',
    '.car-quotes__arrow:active:not([aria-disabled="true"]) { scale: .94; }',
    '.car-quotes__arrow[aria-disabled="true"] { opacity: .4; cursor: not-allowed; }',
    f".car-quotes__arrow:focus-visible {{ {_FOCUS} }}",
    "@media (prefers-reduced-motion: reduce) { .car-quotes__track { scroll-behavior: auto; } .car-quotes__arrow { transition: none; } .car-quotes__arrow:active:not([aria-disabled=\"true\"]) { scale: none; } }",
    "@media (forced-colors: active) { .car-quotes__arrow { border-color: ButtonText; } }",
]

# ------------------------------------------------------------------ a logo strip that drifts, with a pause
_LOGOS = [("Lumen", "font-weight: 800; letter-spacing: -.02em;"), ("Orbit", "font-weight: 300; letter-spacing: .12em; text-transform: uppercase;"),
          ("Kestrel", "font-style: italic; font-weight: 700;"), ("Fathom", "font-weight: 600; letter-spacing: .02em;"),
          ("Juniper", "font-family: Georgia, serif; font-weight: 700;"), ("Atlas", "font-weight: 900; text-transform: uppercase;")]
_logos_css = [
    ".car-logos { display: grid; gap: 10px; width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }",
    ".car-logos__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; }",
    ".car-logos__title { margin: 0; color: var(--muted, #666e7b); }",
    ".car-logos__viewport { overflow: hidden; mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent); }",
    ".car-logos__track { display: flex; width: max-content; animation: car-logos-drift 24s linear infinite; }",
    ".car-logos__list { display: flex; flex: none; align-items: center; gap: 36px; margin: 0; padding: 0 18px; list-style: none; }",
    ".car-logos__logo { color: var(--muted, #666e7b); font-size: 18px; line-height: 32px; white-space: nowrap; }",
    ".car-logos__viewport:hover .car-logos__track { animation-play-state: paused; }",
    ".car-logos:has(.car-logos__input:checked) .car-logos__track { animation-play-state: paused; }",
    "@keyframes car-logos-drift { to { translate: -50% 0; } }",
    ".car-logos__pause { position: relative; display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 12px 0 8px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; font-weight: 600; cursor: pointer; }",
    ".car-logos__pause:hover { background: var(--bg-2, #f4f5f7); }",
    ".car-logos__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }",
    ".car-logos__box { display: grid; place-items: center; width: 14px; height: 14px; border: 1.5px solid currentColor; border-radius: 4px; }",
    ".car-logos__box svg { opacity: 0; }",
    ".car-logos__input:checked + .car-logos__box { background: var(--fg, #111318); color: var(--bg, #fff); border-color: var(--fg, #111318); }",
    ".car-logos__input:checked + .car-logos__box svg { opacity: 1; }",
    f".car-logos__pause:has(.car-logos__input:focus-visible) {{ {_FOCUS} }}",
    "@media (prefers-reduced-motion: reduce) { .car-logos__viewport { mask-image: none; } .car-logos__track { width: auto; animation: none; } .car-logos__list { flex-wrap: wrap; flex: 1; gap: 8px 28px; padding: 0; } .car-logos__list + .car-logos__list, .car-logos__pause { display: none; } }",
    "@media (forced-colors: active) { .car-logos__input:checked + .car-logos__box { forced-color-adjust: none; background: Highlight; color: HighlightText; border-color: Highlight; } }",
]
_TICK = '<svg aria-hidden="true" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5 10 17 19 7"/></svg>'


def _logo_list(hidden=False):
    attr = ' aria-hidden="true"' if hidden else ""
    items = "\n".join(f'        <li class="car-logos__logo" style="{st}">{n}</li>' for n, st in _LOGOS)
    return f'      <ul class="car-logos__list"{attr}>\n{items}\n      </ul>'


PATTERNS = [
    dict(
        id="gallery",
        name="Product photos",
        family="Pattern",
        tags=["photos", "thumbnails", "product", "radio"],
        html='''<fieldset class="car-gallery">
  <legend class="car-gallery__legend">Product photos</legend>
  <div class="car-gallery__stage" aria-hidden="true">
''' + "\n".join(f'    <div class="car-gallery__slide">{n}</div>' for n in _PHOTOS) + '''
  </div>
  <div class="car-gallery__thumbs">
''' + "\n".join(f'    <label class="car-gallery__thumb"><input class="car-gallery__input" type="radio" name="car-gallery"{" checked" if i == 0 else ""}><span class="car-gallery__pic"></span><span class="car-gallery__text">Photo {i + 1} of {len(_PHOTOS)}: {n}</span></label>' for i, n in enumerate(_PHOTOS)) + '''
  </div>
</fieldset>''',
        css="\n".join(_gallery_css),
        note="A large photo with a row of thumbnails under it. The thumbnails are one radio group, so it's one Tab stop, the arrow keys move through the photos and it needs no script. Each thumbnail is named “Photo 2 of 4: Side”. Put the real alt text on the large image.",
    ),
    dict(
        id="scroller",
        name="Scroll row",
        family="Pattern",
        tags=["shelf", "recent", "scroll", "no arrows"],
        html='''<section class="car-scroller" aria-label="Recently viewed">
  <div class="car-scroller__head">
    <h3 class="car-scroller__title">Recently viewed</h3>
    <a class="car-scroller__all" href="#">See all</a>
  </div>
  <ul class="car-scroller__track" tabindex="0" aria-label="Recently viewed, scrolls sideways">
''' + "\n".join(f'    <li class="car-scroller__item"><a class="car-scroller__card" href="#"><span class="car-scroller__pic" aria-hidden="true"></span><span class="car-scroller__name">{n}</span><span class="car-scroller__meta">{t}</span></a></li>' for n, t in _RECENT) + '''
  </ul>
</section>''',
        css="\n".join(_scroller_css),
        note="Not a carousel at all: a row that scrolls sideways, with a See all link. Often the better choice. There are no arrows, dots or script; the row is a Tab stop, so the arrow keys scroll it, and every card is a link.",
    ),
    dict(
        id="quotes",
        name="Testimonials",
        family="Pattern",
        tags=["quotes", "reviews", "customers", "one per view"],
        html='''<section class="car-quotes" aria-roledescription="carousel" aria-label="What customers say">
  <ul class="car-quotes__track">
''' + "\n".join(f'    <li class="car-quotes__slide" role="group" aria-roledescription="slide" aria-label="{i} of {len(_QUOTES)}"><figure class="car-quotes__quote"><blockquote class="car-quotes__text"><p>{q}</p></blockquote><figcaption class="car-quotes__who"><span class="car-quotes__avatar" aria-hidden="true">{ini}</span><span><span class="car-quotes__name">{n}</span><span class="car-quotes__role">{r}</span></span></figcaption></figure></li>' for i, (q, n, r, ini) in enumerate(_QUOTES, 1)) + f'''
  </ul>
  <div class="car-quotes__controls">
    <button class="car-quotes__arrow car-quotes__prev" type="button" aria-label="Previous quote" aria-disabled="true">{_svg("car-quotes__icon", _PREV)}</button>
    <span class="car-quotes__count">1 of {len(_QUOTES)}</span>
    <button class="car-quotes__arrow car-quotes__next" type="button" aria-label="Next quote">{_svg("car-quotes__icon", _NEXT)}</button>
  </div>
</section>''',
        css="\n".join(_quotes_css),
        note="One quote at a time with Previous, Next and a counter between them; no dots, no autoplay. carousel.js moves it and says “2 of 3” after each press. Swiping works without the script.",
    ),
    dict(
        id="logos",
        name="Logo strip",
        family="Pattern",
        tags=["logos", "marquee", "social proof", "pause"],
        html=f'''<section class="car-logos" aria-label="Customers">
  <div class="car-logos__head">
    <p class="car-logos__title">Trusted by teams at</p>
    <label class="car-logos__pause"><input class="car-logos__input" type="checkbox"><span class="car-logos__box">{_TICK}</span>Pause</label>
  </div>
  <div class="car-logos__viewport">
    <div class="car-logos__track">
{_logo_list()}
{_logo_list(True)}
    </div>
  </div>
</section>''',
        css="\n".join(_logos_css),
        note="Logos that drift sideways in a loop, with a Pause checkbox (WCAG 2.2.2) and a pause on hover. The second copy that makes the loop seamless is hidden from screen readers. Under reduced motion it holds still and wraps instead, and Pause goes away. CSS only.",
    ),
]

for _p in PATTERNS:
    _p["wide"] = True  # a carousel needs about 500px before a look's slides per view show; two cards a row on wide screens

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
