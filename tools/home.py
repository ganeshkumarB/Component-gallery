"""UI Gallery home page, built to the tasteskill kit (src/assets/system.css, layout, motion, ui, diagrams, moments).

The page is a software landing page: one section per screen, dealt hero, palette, type and parts (see the plan
comment at the top of <body>). Every specimen on it is a real style from styles/*.py, drawn from its component's
styles.css, so the page never shows a picture of the product: it shows the product.

    render(comps, site, demo, ver) -> str
"""
import html as H
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def esc(s):
    return H.escape(str(s), quote=True)


ARROW = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'
CHEV = '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GRID = '<svg class="ui-brand" aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="6" height="6" rx="1.5"/><rect x="11" y="3" width="6" height="6" rx="1.5"/><rect x="3" y="11" width="6" height="6" rx="1.5"/><rect x="11" y="11" width="6" height="6" rx="1.5"/></svg>'

# Hero collage: three sets of real styles, placed in % of the collage (left, top, width, height).
# One piece in each set ends at 96% x 96% (the pause disc sits on its corner).
SETS = [
    [("button", "accent-pill", "light", (4, 6, 50, 40)),
     ("toggle", "ios-pill", "dark", (58, 6, 38, 40)),
     ("badge", "status-trio", "dark", (4, 50, 42, 46)),
     ("avatar", "presence-set", "light", (50, 50, 46, 46))],
    [("menu", "shortcut-hints", "dark", (4, 6, 48, 60)),
     ("input", "label-above", "light", (56, 6, 40, 34)),
     ("checkbox", "classic-square", "light", (56, 44, 40, 22)),
     ("pagination", "numbered-ellipsis", "light", (4, 70, 48, 26)),
     ("toggle", "setting-row", "dark", (56, 70, 40, 26))],
    [("card", "stat-delta", "light", (4, 6, 46, 50)),
     ("tabs", "underline-accent", "dark", (54, 6, 42, 30)),
     ("alert", "success-check", "dark", (4, 60, 46, 36)),
     ("loader", "ring", "light", (54, 40, 42, 22)),
     ("button", "split-action", "light", (54, 66, 42, 30))],
]
# The open pane of the app window: the button page.
OPEN = ["solid-ink", "accent-pill", "ghost", "hairline", "arrow-nudge", "split-action"]
# Nav panel: one card per sidebar group, each with one of its styles.
NAV_CARDS = [("Actions", "button", "solid-ink", "Buttons, menus, tabs, pagers"),
             ("Forms", "input", "label-above", "Text inputs, checkboxes, toggles"),
             ("Surfaces", "card", "stat-delta", "Cards, tables, dialogs, alerts"),
             ("Display", "badge", "status-trio", "Badges, avatars, tooltips, loaders")]
# Component tiles: how far each specimen is zoomed to fit a 200px tile.
TILE_ZOOM = {"tabs": .55, "table": .42, "modal": .45, "stepper": .5, "empty": .5, "menu": .55, "card": .6,
             "accordion": .55, "alert": .6, "pagination": .6, "input": .7, "checkbox": .75, "tooltip": .75}


def picture(html):
    """A specimen drawn as a picture: it still answers the pointer, but takes no tab stop (its frame is role="img")."""
    html = re.sub(r'\btabindex="0"', 'tabindex="-1"', html)
    # tab sets drawn as pictures carry no tab roles, so the page's own tab script leaves them alone
    html = re.sub(r'\srole="(tablist|tab|tabpanel)"', '', html)
    return re.sub(r'<(button|input|select|textarea|summary|a)\b(?![^>]*\btabindex=)', r'<\1 tabindex="-1"', html)


def render(comps, site, demo, ver):
    _demo = demo
    demo = lambda h: picture(_demo(h))
    by = {c["slug"]: c for c in comps}
    total = sum(len(c["styles"]) for c in comps)
    n = len(comps)

    shown = {}

    def style(slug, sid):
        s = next(s for s in by[slug]["styles"] if s["id"] == sid)
        shown[(slug, sid)] = s["css"].strip()
        return s

    def spec(slug, sid, tone="light"):
        return f'<div class="spec spec--{tone}">{demo(style(slug, sid)["html"])}</div>'

    scripts = sorted((ROOT / "src/assets/js/patterns").glob("*.js"))
    script_kb = round(sum(p.stat().st_size for p in scripts) / 1024)
    mix = sum(1 for c in comps for s in c["styles"] if "color-mix(" in s["css"])

    # ---------------------------------------------------------------- nav
    nav_cards = "".join(f'''
            <div class="menu-card span-3">
              <div class="panel"><div class="stage stage--fade-br"><div class="at-corner" style="--ax:28px;--ay:32px" role="img" aria-label="{esc(label)}: {esc(style(slug, sid)["name"])}">{spec(slug, sid)}</div></div></div>
              <a class="t-card menu-card__link" href="{slug}/">{esc(label)}</a>
              <span class="t-small muted">{esc(line)}</span>
            </div>''' for label, slug, sid, line in NAV_CARDS)

    # ---------------------------------------------------------------- hero collage
    def piece(slug, sid, tone, box):
        l, t, w, h = box
        s = style(slug, sid)
        return (f'<div class="ly-piece pc spec--{tone}" style="left: {l}%; top: {t}%; width: {w}%; height: {h}%">'
                f'<div class="pc__canvas"><div class="spec">{demo(s["html"])}</div></div>'
                f'<div class="pc__foot"><b>{esc(s["name"])}</b><span>{esc(by[slug].get("short") or by[slug]["name"].split(" & ")[0])}</span></div></div>')

    sets = "".join(
        f'<div class="ly-collage__set{" is-on" if i == 0 else ""}"{"" if i == 0 else " aria-hidden=\"true\""}>{"".join(piece(*p) for p in st)}</div>'
        for i, st in enumerate(SETS))

    # ---------------------------------------------------------------- app window
    groups = [("Actions", 6), ("Forms", 3), ("Surfaces", 4), ("Display", 5)]
    side = "".join(f'<span class="ui-win__nav{" is-on" if i == 0 else ""}"><span class="ui-win__hash">#</span>{g}<em>{k}</em></span>'
                   for i, (g, k) in enumerate(groups))
    rows = []
    for i, c in enumerate(comps[:11]):
        fams = []
        for s in c["styles"]:
            if s["family"] not in fams:
                fams.append(s["family"])
        js = c["slug"] in ("menu", "tabs", "tooltip", "modal")
        initials = "".join(w[0] for w in c["name"].replace("&", "").split()[:2]).upper()
        rows.append(f'<li class="ui-win__row{" is-on" if i == 0 else ""}"><span class="ui-avatar" data-tone="{i % 5 + 1}">{esc(initials)}</span>'
                    f'<span class="ui-win__who">{esc(c["name"])}</span><span class="ui-win__sub">{esc(" · ".join(fams[:3]))}</span>'
                    f'<span class="ui-win__st{" is-you" if js else " is-done"}">{"Needs JS" if js else "CSS only"}</span><span class="ui-win__age">{len(c["styles"])}</span></li>')
    btn = by["button"]
    bfams = []
    for s in btn["styles"]:
        if s["family"] not in bfams:
            bfams.append(s["family"])
    chips = '<span class="gx__chip is-on">All 21</span>'.replace("21", str(len(btn["styles"]))) + "".join(
        f'<span class="gx__chip">{esc(f)}</span>' for f in bfams[:3])
    cards = "".join(f'''<div class="gx__card"><div class="gx__canvas">{spec("button", sid)}</div>
          <div class="gx__foot"><b>{esc(style("button", sid)["name"])}</b><span class="gx__acts"><i>HTML</i><i>CSS</i><i>Figma</i></span></div></div>'''
                    for sid in OPEN)

    # ---------------------------------------------------------------- component tiles
    tiles = []
    for c in comps:
        hero = next((s for s in c["styles"] if s.get("hero")), None) or next((s for s in c["styles"] if not s.get("wide")), c["styles"][0])
        z = TILE_ZOOM.get(c["slug"], .85)
        shown[(c["slug"], hero["id"])] = hero["css"].strip()
        tiles.append(f'''<article class="card ct span-2">
          <div class="ct__canvas" role="img" aria-label="{esc(c["name"])}: {esc(hero["name"])}"><div class="spec spec--light" style="--z:{z}">{demo(hero["html"])}</div></div>
          <h3 class="ct__name"><a href="{c["slug"]}/">{esc(c.get("short") or c["name"].split(" & ")[0])}</a></h3><p class="ct__n">{len(c["styles"])} styles</p>
        </article>''')

    diagram = {
        "layout": "hub",
        "alt": "UI Gallery styles drop into plain HTML, Vue, Svelte, Astro, Angular and React pages, and paste into Figma.",
        "center": {"label": "UI Gallery"},
        "spokes": [{"label": "HTML", "icon": "html"}, {"label": "CSS", "icon": "css"}, {"label": "Vue", "icon": "vue"},
                   {"label": "Svelte", "icon": "svelte"}, {"label": "Astro", "icon": "astro"}, {"label": "Angular", "icon": "angular"},
                   {"label": "React", "icon": "react"}, {"label": "Figma", "icon": "figma"}],
    }

    title = f'{site["name"]}: copy-paste UI styles for web apps'
    desc = f'{total} UI component styles in plain HTML and CSS, light and dark, with keyboard scripts and a Figma plugin. Free under the MIT licence.'

    page = f'''<!doctype html>
<html lang="en" data-type="software" data-radius="sharp" data-ground="sand" data-buttons="tonal" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{site["url"]}share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#0a0d14">
<link rel="canonical" href="{site["url"]}">
<meta name="site-kind" content="software">
<meta name="page-type" content="software">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Geist+Mono:wght@400..500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/system.css">
<link rel="stylesheet" href="assets/ui/cards.css">
<link rel="stylesheet" href="assets/motion/motion.css">
<link rel="stylesheet" href="assets/backgrounds/backgrounds.css">
<link rel="stylesheet" href="assets/layout/layout.css">
<link rel="stylesheet" href="assets/icons/icon.css">
<style>
:root {{
  --p-bg: #0a0d14; --p-surface: #131824; --p-ink: #e9edf3; --p-muted: #8891a1;
  --p-accent: #5ab9fc; --p-accent-ink: #0a0d14; --p-action: #5ab9fc; --p-action-ink: #0a0d14;
  --p-inv-bg: #e9edf3; --p-inv-surface: #d7dbe1; --p-inv-ink: #0a0d14; --p-inv-muted: #54575f;
  --p-inv-accent: #0a0d14; --p-inv-accent-ink: #e9edf3; --p-inv-action: #0a0d14; --p-inv-action-ink: #e9edf3;
  --font-display: "Geist", system-ui, sans-serif;
  --font-text: "Geist", system-ui, sans-serif;
  --font-mono: "Geist Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  --display-weight: 500;
  --display-tracking: -0.035em;
  --display-tracking-xl: -0.045em;
}}
</style>
<link rel="stylesheet" href="assets/ui/base.css">
<link rel="stylesheet" href="assets/ui/window/fragment.css">
<link rel="stylesheet" href="assets/ui/code/fragment.css">
<link rel="stylesheet" href="assets/ui/slider/fragment.css">
<link rel="stylesheet" href="assets/diagrams/diagram.css">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script src="assets/backgrounds/backgrounds.js"></script>
<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>
<link rel="modulepreload" href="assets/moments/moments.js">
<link rel="modulepreload" href="assets/moments/lib.js">
<link rel="modulepreload" href="assets/moments/letters-assemble/moment.js">
<!-- the specimens: the CSS of exactly the styles on this page, as the gallery ships it -->
<link rel="stylesheet" href="assets/css/home-specimens.css?v={ver}">
<style>
/* The gallery's canvas tokens, scoped: every specimen reads --bg, --fg, --muted, --line and --accent with fallbacks. */
.spec--light {{ --bg: #ffffff; --bg-2: #f4f5f7; --fg: #111318; --fg-hover: #2a2d36; --muted: #6b7280; --line: #e5e7eb; --accent: #2f62e8; --on-accent: #ffffff; color-scheme: light; color: #111318; font-family: var(--font-text); }}
.spec--dark {{ --bg: #0a0d14; --bg-2: #131824; --fg: #e9edf3; --fg-hover: #ffffff; --muted: #8891a1; --line: #252c3a; --accent: #6d8cff; --on-accent: #0a0d14; color-scheme: dark; color: #e9edf3; font-family: var(--font-text); }}
.spec {{ font-size: 14px; line-height: 1.45; text-align: left; }}
.spec dialog[open] {{ position: static; inset: auto; margin: 0; }}

/* hero collage pieces: a gallery card each, the specimen on its canvas and its name under it */
.ly-collage {{ container-type: inline-size; }}
.ly-collage .ly-piece.pc {{ display: grid; grid-template-rows: minmax(0, 1fr) auto; background: var(--bg); color: var(--fg); box-shadow: 0 1px 2px rgb(0 0 0 / .2), 0 22px 48px -22px rgb(0 0 0 / .6); }}
.pc__canvas {{ display: grid; place-items: center; min-height: 0; overflow: hidden; padding: 12px; }}
.pc__foot {{ display: flex; align-items: baseline; justify-content: space-between; gap: 8px; padding: 10px 14px; border-top: 1px solid var(--line); font: 400 13px/1.3 var(--font-text); white-space: nowrap; overflow: hidden; }}
.pc__foot b {{ font-weight: 500; overflow: hidden; text-overflow: ellipsis; min-width: 0; }}
.pc__foot span {{ color: var(--muted); }}
@media (max-width: 639px) {{ .pc__canvas .spec {{ zoom: .72; }} .pc__foot span {{ display: none; }} }}

/* nav panel cards */
.menu-card {{ position: relative; }}
.menu-card .panel {{ --p-h: 200px; background: #ffffff; }}
.menu-card__link {{ color: inherit; text-decoration: none; }}
.menu-card__link::after {{ content: ""; position: absolute; inset: 0; }}

/* the app window (sections-library app-frame) */
.app.ui {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); margin-top: var(--s-7); background: var(--u-bg); border: 1px solid var(--u-border); border-radius: var(--u-r); box-shadow: var(--u-shadow); }}
.app > .app__pane {{ position: relative; min-width: 0; min-height: 0; overflow: hidden; }}
.app > .app__pane + .app__pane {{ border-left: 1px solid var(--u-line); }}
.app > .app__pane > .ui-panel {{ width: 100%; border: 0; border-radius: 0; box-shadow: none; }}
.app > .app__pane::after {{ content: ""; position: absolute; inset: auto 0 0 0; height: 64px; background: linear-gradient(transparent, var(--u-bg)); pointer-events: none; }}
@media (min-width: 1024px) and (max-width: 1279px) {{ .app.ui {{ grid-template-columns: minmax(0, 4fr) minmax(0, 8fr); }} }}
@media (max-width: 1023px) {{
  .app.ui {{ grid-template-columns: minmax(0, 1fr); grid-template-rows: auto minmax(0, 1fr); }}
  .app > .app__pane--list {{ max-height: 252px; }}
  .app > .app__pane--list::after {{ display: none; }}
  .app .ui-win__side {{ display: none; }}
  .app .ui-win__body {{ grid-template-columns: minmax(0, 1fr); }}
  .app > .app__pane + .app__pane {{ border-left: 0; border-top: 1px solid var(--u-line); }}
}}
@media (max-width: 639px) {{
  .app.ui {{ grid-template-rows: minmax(0, 1fr); }}
  .app > .app__pane--list {{ display: none; }}
  .app > .app__pane + .app__pane {{ border-top: 0; }}
}}
/* the open pane: the gallery's button page */
.gx {{ padding: 20px 24px; font: 400 13px/1.4 var(--font-text); color: var(--u-ink, inherit); }}
.gx__head {{ display: flex; align-items: baseline; gap: 10px; }}
.gx__head b {{ font: 500 20px/1.2 var(--font-display); letter-spacing: -0.01em; }}
.gx__head span {{ color: var(--u-muted, #8891a1); }}
.gx__chips {{ display: flex; gap: 6px; margin: 14px 0 16px; }}
.gx__chip {{ padding: 4px 10px; border: 1px solid var(--u-line); border-radius: 99px; }}
.gx__chip.is-on {{ background: var(--u-ink, #e9edf3); color: var(--u-bg, #0a0d14); border-color: transparent; }}
.gx__grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
.gx__card {{ border: 1px solid var(--u-line); border-radius: 8px; overflow: hidden; }}
.gx__canvas {{ display: grid; place-items: center; height: 112px; background: #ffffff; overflow: hidden; }}
.gx__foot {{ display: grid; gap: 6px; padding: 9px 10px; white-space: nowrap; }}
.gx__foot b {{ font-weight: 500; overflow: hidden; }}
.gx__acts {{ display: flex; gap: 4px; }}
.gx__acts i {{ font-style: normal; padding: 2px 6px; border: 1px solid var(--u-line); border-radius: 4px; color: var(--u-muted, #8891a1); }}
@media (max-width: 639px) {{ .gx__grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .gx__acts {{ display: none; }} }}

/* component tiles: the specimen is a picture, the name is the link and covers the card */
#components .ct {{ position: relative; display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; column-gap: 8px; padding: 8px 8px 4px; }}
#components .ct__canvas {{ position: relative; grid-column: 1 / -1; height: 80px; display: grid; place-items: center; overflow: hidden; margin-bottom: 8px; border-radius: var(--r-md); background: #ffffff; }}
#components .ct__canvas .spec {{ zoom: var(--z); }}
#components .ct__name {{ margin: 0; padding-inline: 6px; font: 500 16px/1.3 var(--font-text); letter-spacing: 0; }}
#components .ct__name a {{ display: inline-flex; align-items: center; min-height: 44px; color: inherit; text-decoration: none; }}
#components .ct__name a::after {{ content: ""; position: absolute; inset: 0; border-radius: inherit; }}
#components .ct__n {{ margin: 0; padding-inline: 6px; font: 400 14px/1.3 var(--font-text); color: var(--muted); }}
@media (min-width: 640px) and (max-width: 1023px) {{ #components .grid > .ct {{ grid-column: auto / span 3; }} #components .ct__canvas {{ height: 64px; }} }}
@media (max-width: 639px) {{ #components .grid > .ct {{ grid-column: auto / span 6; }} #components .ct__canvas {{ height: 52px; }} #components .ct__n {{ display: none; }} #components .ct__canvas .spec {{ zoom: calc(var(--z) * .6); }} }}

/* feature panels */
#features .panel {{ --p-h: 300px; }}
@media (min-width: 1024px) and (max-width: 1279px) {{ #features .panel {{ --p-h: 236px; }} }}
#stack .frame {{ height: 600px; }}
@media (max-width: 1023px) {{ #stack .frame {{ height: 420px; }} }}
#features .panel--split {{ display: grid; grid-template-columns: 1fr 1fr; }}
#features .panel--split::before {{ display: none; }}
.half {{ display: grid; place-items: center; min-width: 0; overflow: hidden; }}
.half--light {{ background: #ffffff; }}
.half--dark {{ background: #0f1115; }}
@media (max-width: 639px) {{ #features .panel {{ --p-h: 160px; }} }}

/* the statement: plain words, then four styles as they ship */
#plain .mo-la__sub {{ color: var(--ink); }}
.plain-strip {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2px; margin-top: var(--s-8); height: 160px; border-radius: var(--r-lg); overflow: hidden; }}
@media (max-width: 639px) {{ .plain-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); height: 240px; margin-top: var(--s-7); }} .plain-strip .spec {{ zoom: .8; }} }}
</style>
</head>
<body>
<!-- type: software (a free developer and design tool: copy-paste UI component styles)
     deal: hero triptych, nav nav-cards, close close-type, footer footer-statement, rhythm dark-band, buttons tonal,
     mark wordmark, palette blue-black-cornflower (a near-black ground and a sky-blue accent: the dark editor room the
     styles are pasted into), type geist, radius sharp, lit ground sand; grounds none; effect none (the specimens are
     the picture, and the client's taste is minimal UI)
     moments: letters-assemble in #plain
     plan:
       hero        the gallery's styles as a collage of three sets          1
       #gallery    app-frame: components beside the button page (object)    1
       #components the 18 components as linked tiles (object)               1 (2 at 768 and 390)
       #features   2x2: scoped CSS, Figma auto layout, keyboard, themes     2 (use, parts)
       #plain      statement, letters-assemble (type)                       1
       #stack      dark-band split: the stacks it drops into (diagram)      1
       #questions  faq                                                      1
       footer      close-type + footer-statement                            1 -->
<header class="nav">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Skip to content</a>
    <a class="nav__logo" href="#top">{esc(site["name"])}</a>
    <nav class="nav__links" aria-label="Main">
      <div class="nav__item">
        <a class="nav__link" href="#components">Components {CHEV}</a>
        <div class="nav__menu">
          <div class="wrap grid">{nav_cards}
          </div>
        </div>
      </div>
      <div class="nav__item"><a class="nav__link" href="#features">Features</a></div>
      <div class="nav__item"><a class="nav__link" href="#stack">Stack</a></div>
      <div class="nav__item"><a class="nav__link" href="#questions">Questions</a></div>
    </nav>
    <div class="nav__actions">
      <a class="nav__link" href="{site["repo"]}" rel="noopener">GitHub</a>
      <a class="btn btn--primary" href="#components">See all {total} styles</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>

<main id="top">
  <section class="hero hero--triptych" data-enter aria-labelledby="hero-h">
    <div class="wrap"><div class="hero-text grid hero__grid">
      <div class="span-3">
        <h1 id="hero-h">Copy-paste UI styles for web apps</h1>
        <p class="hero__lead">{total} styles across {n} components, in plain HTML and CSS. Copy the code, or paste a style into Figma as auto layout.</p>
      </div>
      <div class="ly-collage span-6 start-4" role="img" aria-label="Gallery styles in light and dark: buttons, toggles, badges, avatars, a menu, an input, cards, tabs, an alert and a loader">
        {sets}
      </div>
      <div class="span-3 start-10 hero__cta"><a class="btn btn--primary" href="#components">See all {total} styles</a></div>
    </div></div>
  </section>

  <section class="section" id="gallery" aria-labelledby="gallery-h">
    <div class="wrap">
      <div class="grid">
        <h2 id="gallery-h" class="span-5">Each component on its own page</h2>
        <p class="span-6 start-7">Pick a component on the left. Its styles sit side by side, each with buttons that copy the HTML, the CSS or Figma layers. <a class="link" href="button/">See the button styles</a></p>
      </div>
      <div class="ui app fill" role="img" aria-label="The gallery: the component list beside the button page, where each style has HTML, CSS and Figma copy buttons">
        <div class="app__pane app__pane--list">
          <div class="ui ui-panel ui-win" data-ui="window" data-ui-still data-open="CSS only" data-work="Needs JS" data-done="CSS only">
            <div class="ui-win__bar">
              <span class="ui-dots" aria-hidden="true"><i></i><i></i><i></i></span>
              <span class="ui-win__crumb">{GRID}{esc(site["name"])} <i>/</i> <b>Components</b></span>
              <span class="ui-spacer"></span>
              <span class="ui-win__search" aria-hidden="true"><svg class="ui-icon" viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.5"/><path d="m10.5 10.5 3 3"/></svg><span class="ui-win__ph">Filter</span><span class="ui-kbd">/</span></span>
            </div>
            <div class="ui-win__body">
              <nav class="ui-win__side" aria-hidden="true">{side}</nav>
              <div class="ui-win__main">
                <div class="ui-win__cols" aria-hidden="true"><span>Component</span><span>Families</span><span>Script</span><span>Styles</span></div>
                <ul class="ui-win__rows">{"".join(rows)}</ul>
              </div>
            </div>
          </div>
        </div>
        <div class="app__pane app__pane--open">
          <div class="ui ui-panel gx">
            <div class="gx__head"><b>{esc(btn["name"])}</b><span>{len(btn["styles"])} styles</span></div>
            <div class="gx__chips">{chips}</div>
            <div class="gx__grid">{cards}</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="components" style="--hm: 2" aria-labelledby="components-h">
    <div class="wrap">
      <div class="section-head"><h2 id="components-h">All {n} components. <span class="muted">About 20 styles each.</span></h2></div>
      <div class="grid">
        {"".join(tiles)}
      </div>
    </div>
  </section>

  <section class="section" id="plain" data-moment="letters-assemble" data-moment-opts='{{"spread": 0.6}}' aria-labelledby="plain-h">
    <div class="wrap">
      <h2 id="plain-h" class="mo-la__type">Plain HTML and CSS</h2>
      <p class="mo-la__sub">No framework, build step or sign-up. Open a component, copy a style and paste it into your project.</p>
      <div class="plain-strip" role="img" aria-label="Four styles as they ship: a button, an email field, a toggle and status badges">
        <div class="half half--light">{spec("button", "solid-ink", "light")}</div>
        <div class="half half--light">{spec("input", "label-above", "light")}</div>
        <div class="half half--dark">{spec("toggle", "ios-pill", "dark")}</div>
        <div class="half half--dark">{spec("badge", "status-trio", "dark")}</div>
      </div>
    </div>
  </section>

  <section class="section g2" id="features" aria-labelledby="features-h">
    <div class="wrap">
      <div class="group">
        <div class="section-head">
          <h2 id="features-h">What every style ships with. <span class="muted">States, scripts, themes and Figma layers.</span></h2>
        </div>
        <div class="grid">
          <article class="card card--row span-6 m-nolift">
            <h3>Keeps each class scoped</h3>
            <p>Every style lives under one prefixed class, such as .btn-solid-ink, so it never touches the rest of your CSS.</p>
            <div class="panel panel--flush">
              <div class="stage stage--fade-b"><div class="at-corner" style="--ax:28px;--ay:32px" data-ui-loop>
                <div class="ui ui-panel ui-code" data-ui="code">
                  <div class="ui-code__tabs">
                    <span class="ui-code__tab is-on"><i class="ui-code__lang">CSS</i>styles.css</span>
                    <span class="ui-code__tab"><i class="ui-code__lang">JS</i>menu.js</span>
                    <span class="ui-spacer"></span>
                    <span class="ui-chip ui-chip--plain ui-code__chip" data-code-chip>CSS</span>
                  </div>
                  <pre class="ui-code__pre"><code><span class="ui-code__ln" data-n="1"><span class="f">.btn-solid-ink</span> {{</span>
<span class="ui-code__ln" data-n="2" data-note="Reads the theme, else ink.">  background: <span class="f">var</span>(--fg, <span class="n">#111</span>);</span>
<span class="ui-code__ln is-mark" data-n="3">  color: <span class="f">var</span>(--bg, <span class="n">#fff</span>);</span>
<span class="ui-code__ln" data-n="4">}}</span>
<span class="ui-code__ln" data-n="5" data-note="A visible ring for the keyboard."><span class="f">.btn-solid-ink</span>:focus-visible {{</span>
<span class="ui-code__ln" data-n="6">  outline: <span class="n">2px</span> solid <span class="f">var</span>(--accent);</span>
<span class="ui-code__ln" data-n="7">  outline-offset: <span class="n">2px</span>;</span>
<span class="ui-code__ln" data-n="8">}}</span></code></pre>
                  <div class="ui-code__hint" data-code-hint><span class="ui-dot"></span><span data-code-text>Falls back when no theme is set.</span></div>
                </div>
              </div></div>
            </div>
          </article>
          <article class="card card--row span-6 m-nolift">
            <h3>Pastes into Figma as auto layout</h3>
            <p>The Figma button copies a style as layers. The free plugin rebuilds it as frames with auto layout, gaps and padding set.</p>
            <div class="panel panel--flush">
              <div class="stage stage--fade-b"><div class="at-rise fit" style="--fit-max:320px;--ax:max(24px, 50% - 160px);--ay:40px">
                <div class="ui ui-panel ui-slider" data-ui="slider">
                  <div class="ui-slider__head">
                    <span class="ui-slider__ico" aria-hidden="true"><svg viewBox="0 0 16 16"><rect x="2.5" y="4" width="11" height="8" rx="2" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></span>
                    <span class="ui-slider__name"><span class="ui-title">Solid ink</span><span class="ui-meta">Button · auto layout</span></span>
                    <span class="ui-spacer"></span>
                    <span class="ui-slider__reset">Reset</span>
                  </div>
                  <div class="ui-slider__row">
                    <div class="ui-slider__top"><span>Gap</span><output data-slider-val>8</output></div>
                    <div class="ui-slider__track" data-slider-track style="--v:0.25"><i class="ui-slider__fill"></i><i class="ui-slider__thumb"></i></div>
                  </div>
                  <div class="ui-slider__row">
                    <div class="ui-slider__top"><span>Horizontal padding</span><output>16 px</output></div>
                    <div class="ui-slider__track" style="--v:0.4"><i class="ui-slider__fill"></i><i class="ui-slider__thumb"></i></div>
                  </div>
                  <div class="ui-slider__seg" role="group" aria-label="Direction">
                    <span class="is-on">Row</span><span>Column</span><span>Wrap</span>
                  </div>
                </div>
              </div></div>
            </div>
          </article>
        </div>
      </div>
      <div class="grid">
        <article class="card card--row span-6 m-nolift">
          <h3>Handles the keyboard in menus and tabs</h3>
          <p>Arrow keys, Home, End and Escape follow the ARIA patterns. Each of the three scripts is one small file.</p>
          <div class="panel panel--flush">
            <div class="stage stage--fade-b"><div class="at-rise" style="--ax:max(24px, 50% - 130px);--ay:36px" role="img" aria-label="A dropdown menu with keyboard shortcut hints">{spec("menu", "shortcut-hints")}</div></div>
          </div>
        </article>
        <article class="card card--row span-6 m-nolift">
          <h3>Switches between light and dark</h3>
          <p>Set --bg, --fg and --accent on any parent and the style follows. The gallery shows each one both ways.</p>
          <div class="panel panel--flush panel--split" role="img" aria-label="The same toggle in a light and a dark theme">
            <div class="half half--light">{spec("toggle", "sun-moon", "light")}</div>
            <div class="half half--dark">{spec("toggle", "sun-moon", "dark")}</div>
          </div>
        </article>
      </div>
    </div>
  </section>

  <section class="section" id="questions" aria-labelledby="questions-h">
    <div class="wrap">
      <div class="grid">
        <div class="span-5 stack-4">
          <h2 id="questions-h">Questions</h2>
          <p>Something missing or broken? Issues and pull requests are open on GitHub.</p>
          <a class="link" href="{site["repo"]}/issues" rel="noopener">Open an issue</a>
        </div>
        <div class="faq span-6 start-7">
          <div class="faq__item"><h3>Is UI Gallery free?</h3><p>Yes. Every style is MIT licensed, so you can use it in personal, client and commercial work.</p></div>
          <div class="faq__item"><h3>Do the styles need a framework?</h3><p>No. Each style is HTML and CSS. Copy both into any page that renders HTML.</p></div>
          <div class="faq__item"><h3>Which styles need JavaScript?</h3><p>Menus, tabs and tooltips need one small script each, and dialogs open with showModal(). Every card says CSS only or Needs JS.</p></div>
          <div class="faq__item"><h3>How do I get a style into Figma?</h3><p>Press Figma on a card and paste on the canvas for layers. For auto layout frames, paste into the UI Gallery plugin.</p></div>
          <div class="faq__item"><h3>Which browsers does it support?</h3><p>Current Chrome, Edge, Firefox and Safari. {mix} styles mix colours with color-mix(), which needs a 2023 or later browser.</p></div>
        </div>
      </div>
    </div>
  </section>
  <section class="section ground-inverse" id="stack" aria-labelledby="stack-h">
    <div class="wrap">
      <div class="grid">
        <div class="span-5 stack-4">
          <h2 id="stack-h">Styles for any stack that renders HTML</h2>
          <p class="t-lead">Classes and custom properties are all a style needs, so it drops into Vue, Svelte, Astro or a static page. In React, rename class to className.</p>
          <div class="stack-2">
            <p>MIT licence, free for client work</p>
            <p>One stylesheet per component, {n} in all</p>
            <p>{len(scripts)} keyboard scripts, {script_kb} KB together, no dependencies</p>
          </div>
          <a class="link" href="{site["repo"]}" rel="noopener">Read the source on GitHub</a>
        </div>
        <div class="frame frame--square frame--lit span-6 start-7">
          <div class="dg" data-diagram><script type="application/json">{json.dumps(diagram)}</script></div>
        </div>
      </div>
    </div>
  </section>

</main>

<footer class="footer closing footer--statement" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--type">
      <div class="section-head">
        <h2 id="close-h">Find the style your interface needs</h2>
        <p class="t-small muted">Free, MIT licensed, no account.</p>
      </div>
      <a class="btn btn--primary btn--xl btn--wide" href="#components">See all {total} styles{ARROW}</a>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="#top">{esc(site["name"])}</a>
          <p class="footer__lede">Copy-paste UI component styles in plain HTML and CSS, made by {esc(site["author"])}.</p>
        </div>
        <div class="span-2 footer__col"><h3>Actions</h3><ul><li><a href="button/">Buttons</a></li><li><a href="menu/">Menus</a></li><li><a href="tabs/">Tabs</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Forms</h3><ul><li><a href="input/">Text inputs</a></li><li><a href="checkbox/">Checkboxes</a></li><li><a href="toggle/">Toggles</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Surfaces</h3><ul><li><a href="card/">Cards</a></li><li><a href="table/">Tables</a></li><li><a href="modal/">Dialogs</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Project</h3><ul><li><a href="{site["repo"]}" rel="noopener">GitHub</a></li><li><a href="figma-plugin.zip" download>Figma plugin</a></li><li><a href="{site["author_url"]}" rel="author">{esc(site["author"])}</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; 2026 {esc(site["name"])}. MIT licence.</span>
        <div class="socials"></div>
        <span>Product names and logos are trademarks of their owners.</span>
      </div>
    </div>
  </div>
</footer>

<script type="module" src="assets/system.js"></script>
<script type="module" src="assets/motion/motion.js"></script>
<script type="module" src="assets/layout/layout.js"></script>
<script type="module" src="assets/diagrams/mount.js"></script>
</body>
</html>
'''
    css = "/* UI Gallery home: the styles shown on the page, copied from each component's styles.css */\n" + "\n".join(shown.values()) + "\n"
    return page, css
