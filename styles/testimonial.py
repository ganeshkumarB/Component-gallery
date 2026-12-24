"""Testimonial cards, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_testimonial_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: a card is a <figure> with a <blockquote> and a <figcaption>, and Read more is a native <details>.
Every person and company in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_testimonial_model", _P(__file__).with_name("_testimonial_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="testimonial",
    name="Testimonial cards",
    short="Testimonials",
    prefix="tst",
    blurb="A customer's words on a card: the quote, who said it, initials, their own rating, a company mark and a link to the source.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "testimonial", "quote", "customer"],
         html=MODEL.render(L, {}, f"tst-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_LINK = ("display: inline-flex; align-items: center; min-height: 24px; border-radius: 2px; color: var(--fg, #111318); font-size: 13px; font-weight: 600; "
         "line-height: 20px; text-decoration: underline; text-underline-offset: 3px;")
_AVATAR = ("flex: none; display: grid; place-items: center; box-sizing: border-box; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); "
           "color: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); font-weight: 600; line-height: 1;")
_S = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">{p}</svg>'


def _fig(c, quote, initials, name, meta):
    return (f'<figure class="{c}__card"><blockquote class="{c}__quote"><p>{quote}</p></blockquote>'
            f'<figcaption class="{c}__by"><span class="{c}__avatar" aria-hidden="true">{initials}</span>'
            f'<span class="{c}__who"><span class="{c}__name">{name}</span><span class="{c}__meta">{meta}</span></span></figcaption></figure>')


# ------------------------------------------------------------------ patterns
c = "tst-wall"
_WALL = [
    ("Month-end used to take us nine working days. With approvals and the audit trail in one place, we close in four.", "IC", "Ines Carvalho", "Finance Operations Lead, Fernhill Logistics"),
    ("Setup took one afternoon.", "DO", "Daniel Okoye", "IT Manager, Copperline Studio"),
    ("I send invoices from my phone between jobs, and I'm paid about a week sooner than before.", "MT", "Mei-Ling Tan", "Freelance bookkeeper"),
    ("Our auditors asked for half as many documents as last year. That alone paid for it.", "CB", "Camille Besson", "Finance Director, Atelier Brume"),
    ("New starters approve their first expense on day one, without a walkthrough.", "RN", "Rahul Nair", "People Operations, Juniper Row"),
]
PATTERNS = [dict(
    id="wall",
    name="Wall of quotes",
    family="Pattern",
    tags=["grid", "masonry", "customers", "page"],
    wide=True,
    html=f'''<div class="{c}">
  <ul class="{c}__list" aria-label="What customers say">
''' + "\n".join(f'    <li class="{c}__item">{_fig(c, *q)}</li>' for q in _WALL) + f'''
  </ul>
  <a class="{c}__all" href="#stories">Read all 24 customer stories</a>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 720px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__list {{ columns: 3 200px; column-gap: calc(16px * var(--_k)); margin: 0; padding: 0; list-style: none; }}
.{c}__item {{ break-inside: avoid; padding-block-end: calc(16px * var(--_k)); }}
.{c}__card {{ display: grid; gap: calc(12px * var(--_k)); margin: 0; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); }}
.{c}__quote {{ margin: 0; font-size: 15px; line-height: 23px; overflow-wrap: break-word; }}
.{c}__quote p {{ margin: 0; }}
.{c}__by {{ display: flex; align-items: center; gap: 10px; }}
.{c}__avatar {{ {_AVATAR} width: 32px; height: 32px; font-size: 12px; }}
.{c}__who {{ display: grid; min-width: 0; }}
.{c}__name {{ font-size: 13px; font-weight: 600; }}
.{c}__meta {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}
.{c}__all {{ {_LINK} }}
.{c}__all:hover {{ text-decoration-thickness: 2px; }}
.{c}__all:active {{ color: var(--muted, #666e7b); }}
.{c}__all:focus-visible {{ {_RING} }}
@media (forced-colors: active) {{ .{c}__card, .{c}__avatar {{ border: 1px solid CanvasText; }} }}''',
    note="Many quotes of different lengths in CSS columns: three, two or one as the width allows, and no card is split across columns. Reading and screen-reader order run down each column. One link under the wall leads to the full stories; show how many there are.",
)]

c = "tst-hero"
_LOGOS = [("Fernhill", '<path d="M3 18 12 4l9 14z"/>'), ("Copperline", '<circle cx="12" cy="12" r="8"/><path d="M4 12h16"/>'),
          ("Atelier Brume", '<rect x="4" y="4" width="16" height="16" rx="4"/>'), ("Juniper Row", '<path d="M12 3l9 9-9 9-9-9z"/>')]
PATTERNS.append(dict(
    id="hero",
    name="Featured quote, logo row",
    family="Pattern",
    tags=["featured", "landing", "logos", "hero"],
    wide=True,
    html=f'''<section class="{c}" aria-label="Customer story">
  <figure class="{c}__figure">
    <blockquote class="{c}__quote"><p>We replaced three tools and a weekly status meeting. People check the board instead of asking me.</p></blockquote>
    <figcaption class="{c}__by"><span class="{c}__avatar" aria-hidden="true">DO</span><span class="{c}__who"><span class="{c}__name">Daniel Okoye</span><span class="{c}__meta">IT Manager, Copperline Studio</span></span></figcaption>
  </figure>
  <a class="{c}__link" href="#copperline">Read Copperline's story</a>
  <p class="{c}__label">Also used by teams at</p>
  <ul class="{c}__logos">
''' + "\n".join(f'    <li class="{c}__logo">{_S.replace("{p}", p)}<span>{n}</span></li>' for n, p in _LOGOS) + f'''
  </ul>
</section>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; display: grid; justify-items: center; gap: calc(16px * var(--_k)); box-sizing: border-box; width: 640px; max-width: 100%; padding: calc(8px * var(--_k)); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: center; }}
.{c}__figure {{ display: grid; justify-items: center; gap: calc(16px * var(--_k)); margin: 0; }}
.{c}__quote {{ margin: 0; font-size: clamp(20px, 5cqi + 8px, 28px); font-weight: 600; line-height: 1.3; letter-spacing: -.01em; text-wrap: balance; overflow-wrap: break-word; }}
.{c}__quote p {{ margin: 0; }}
.{c}__by {{ display: flex; align-items: center; gap: 12px; text-align: start; }}
.{c}__avatar {{ {_AVATAR} width: 44px; height: 44px; font-size: 15px; }}
.{c}__who {{ display: grid; min-width: 0; }}
.{c}__name {{ font-weight: 600; }}
.{c}__meta {{ color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
.{c}__link {{ {_LINK} }}
.{c}__link:hover {{ text-decoration-thickness: 2px; }}
.{c}__link:active {{ color: var(--muted, #666e7b); }}
.{c}__link:focus-visible {{ {_RING} }}
.{c}__label {{ margin: calc(8px * var(--_k)) 0 0; padding-block-start: calc(16px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); width: 100%; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }}
.{c}__logos {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 8px 24px; margin: 0; padding: 0; list-style: none; }}
.{c}__logo {{ display: inline-flex; align-items: center; gap: 6px; color: var(--muted, #666e7b); font-size: 14px; font-weight: 700; white-space: nowrap; }}
@media (forced-colors: active) {{ .{c}__avatar {{ border: 1px solid CanvasText; }} .{c}__label {{ border-color: CanvasText; }} }}''',
    note="One quote in large type for a landing page, with a link to the full story and a row of other customers under it. The logos are a list of names with a drawn mark each, so a screen reader reads the companies; only list customers who agreed to be shown.",
))

c = "tst-metric"
PATTERNS.append(dict(
    id="metric",
    name="Quote beside a metric",
    family="Pattern",
    tags=["metric", "result", "case study", "number"],
    wide=True,
    html=f'''<div class="{c}">
  <p class="{c}__stat"><span class="{c}__num">4 days</span><span class="{c}__label">to close the month, down from 9</span></p>
  <figure class="{c}__figure">
    <blockquote class="{c}__quote"><p>Month-end used to take us nine working days. With approvals and the audit trail in one place, we close in four.</p></blockquote>
    <figcaption class="{c}__by"><span class="{c}__name">Ines Carvalho</span><span class="{c}__meta">Finance Operations Lead, Fernhill Logistics</span>
      <a class="{c}__link" href="#fernhill">Read the case study<span class="{c}__sr">: Fernhill Logistics</span></a></figcaption>
  </figure>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); position: relative; display: flex; flex-wrap: wrap; gap: calc(16px * var(--_k)) calc(28px * var(--_k)); box-sizing: border-box; width: 600px; max-width: 100%; padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__stat {{ flex: 1 1 150px; display: grid; align-content: start; gap: 4px; margin: 0; }}
.{c}__num {{ font-size: 40px; font-weight: 700; line-height: 44px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}
.{c}__label {{ color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
.{c}__figure {{ flex: 3 1 260px; display: grid; gap: calc(12px * var(--_k)); min-width: 0; margin: 0; padding-inline-start: calc(20px * var(--_k)); border-inline-start: 3px solid var(--accent, #2f62e8); }}
.{c}__quote {{ margin: 0; font-size: 16px; line-height: 24px; overflow-wrap: break-word; }}
.{c}__quote p {{ margin: 0; }}
.{c}__by {{ display: grid; justify-items: start; }}
.{c}__name {{ font-weight: 600; }}
.{c}__meta {{ color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
.{c}__link {{ margin-block-start: 6px; {_LINK} }}
.{c}__link:hover {{ text-decoration-thickness: 2px; }}
.{c}__link:active {{ color: var(--muted, #666e7b); }}
.{c}__link:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__figure {{ border-color: Highlight; }} }}''',
    note="A result in large numerals beside the quote it comes from. The number must be the customer's own, stated in the quote or the case study the link opens, with its unit and what it was before. The two halves stack when the card is narrow.",
))

c = "tst-compact"
PATTERNS.append(dict(
    id="compact",
    name="Compact quote",
    family="Pattern",
    tags=["compact", "sign-up", "pricing", "inline"],
    html=f'''<figure class="{c}">
  <span class="{c}__avatar" aria-hidden="true">MT</span>
  <blockquote class="{c}__quote"><p>I'm paid about a week sooner than before.</p></blockquote>
  <figcaption class="{c}__by"><span class="{c}__who"><span class="{c}__name">Mei-Ling Tan</span>, freelance bookkeeper</span> <a class="{c}__link" href="#stories">More customer stories</a></figcaption>
</figure>''',
    css=f'''.{c} {{ display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 2px 12px; align-items: center; box-sizing: border-box; width: 340px; max-width: 100%; margin: 0; padding: 12px 14px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{c}__avatar {{ {_AVATAR} grid-row: 1 / span 2; align-self: start; width: 36px; height: 36px; background: var(--bg, #ffffff); font-size: 13px; }}
.{c}__quote {{ margin: 0; font-size: 14px; font-weight: 500; line-height: 20px; overflow-wrap: break-word; }}
.{c}__quote p {{ margin: 0; }}
.{c}__by {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0 8px; grid-column: 2; color: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7)); }}
.{c}__name {{ color: var(--fg, #111318); font-weight: 600; }}
.{c}__link {{ {_LINK} }}
.{c}__link:hover {{ text-decoration-thickness: 2px; }}
.{c}__link:active {{ color: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7)); }}
.{c}__link:focus-visible {{ {_RING} }}
@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__avatar {{ border: 1px solid CanvasText; }} }}''',
    note="One short sentence with a name, sized to sit under a sign-up form or beside a plan's price without competing with the button. Use a whole sentence the person said, not a fragment; the link leads to the longer stories.",
))
del c

STYLES = LOOK_STYLES + PATTERNS
