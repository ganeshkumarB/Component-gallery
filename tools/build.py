#!/usr/bin/env python3
"""Build UI Gallery into docs/ (GitHub Pages serves that folder).

    python3 tools/build.py            # all components
    python3 tools/build.py button     # one component (plus the home page)

Reads styles/*.py (see styles/SCHEMA.md) and src/ (frame CSS, JS, fonts). Output:
    docs/index.html                   home
    docs/<slug>/index.html            one page per component
    docs/<slug>/styles.css            every style of that component, copy-ready
    docs/assets/…                     frame assets
"""
import html as H
import importlib.util
import json
import re
import shutil
import sys
import time
from pathlib import Path

import behaviour
import home
import complete

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, STYLES = ROOT / "src", ROOT / "docs", ROOT / "styles"
VER = str(int(time.time()))

SITE = dict(
    name="UI Gallery",
    tagline="Copy-paste UI styles. Plain HTML and CSS, no framework.",
    description="A gallery of UI component styles you can copy and paste: buttons, inputs, toggles, cards, badges and more. Plain HTML and CSS, light and dark, with focus and reduced-motion states built in.",
    url="https://ganeshkumarb.github.io/Component-gallery/",
    author="Ganeshkumar B",
    author_url="https://ganeshuxcraft.in/",
    repo="https://github.com/ganeshkumarB/Component-gallery",
)
# Sidebar groups (label, slugs). ORDER below still decides sequence inside a group and on the home page.
GROUPS = [
    ("Actions", ["button", "menu", "pagination", "tabs", "stepper", "accordion"]),
    ("Forms", ["input", "checkbox", "toggle"]),
    ("Surfaces", ["card", "table", "modal", "alert"]),
    ("Display", ["badge", "avatar", "tooltip", "loader", "empty"]),
]
ORDER = ["button", "input", "checkbox", "toggle", "tabs", "menu", "pagination", "stepper", "accordion", "card", "table", "modal", "alert", "badge", "avatar", "tooltip", "loader", "empty"]

# Small inline icons for the frame (16px, stroke).
ICO = {
    "copy": '<path d="M8 8h9v9H8z"/><path d="M5 12H4V4h8v1"/>',
    "figma": '<path d="M7 2h3v5H7a2.5 2.5 0 0 1 0-5z"/><path d="M10 2h3a2.5 2.5 0 0 1 0 5h-3z"/><path d="M7 7h3v5H7a2.5 2.5 0 0 1 0-5zM10 9.5a2.5 2.5 0 1 1 5 0 2.5 2.5 0 0 1-5 0zM7 12h3v2.5A2.5 2.5 0 1 1 7 12z"/>',
    "code": '<path d="m7 7-4 5 4 5"/><path d="m13 7 4 5-4 5"/>',
    "sun": '<circle cx="10" cy="10" r="3.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M4.3 15.7l1.4-1.4M14.3 5.7l1.4-1.4"/>',
    "moon": '<path d="M16.5 12.5A7 7 0 0 1 7.5 3.5a7 7 0 1 0 9 9Z"/>',
    "github": '<path d="M10 2a8 8 0 0 0-2.5 15.6c.4 0 .5-.2.5-.4v-1.5c-2.2.5-2.7-1-2.7-1-.4-.9-.9-1.2-.9-1.2-.7-.5.1-.5.1-.5.8.1 1.2.8 1.2.8.7 1.3 1.9.9 2.4.7 0-.5.3-.9.5-1.1-1.8-.2-3.6-.9-3.6-4a3 3 0 0 1 .8-2.1 3 3 0 0 1 .1-2.1s.7-.2 2.2.8a7.6 7.6 0 0 1 4 0c1.5-1 2.2-.8 2.2-.8.4 1 .2 1.8.1 2.1a3 3 0 0 1 .8 2.1c0 3.1-1.9 3.8-3.6 4 .3.3.5.7.5 1.4v2.2c0 .2.1.5.6.4A8 8 0 0 0 10 2Z"/>',
    "arrow": '<path d="M4 10h12"/><path d="m11 5 5 5-5 5"/>',
    "search": '<circle cx="9" cy="9" r="5.5"/><path d="m13 13 4 4"/>',
    "x": '<path d="m5 5 10 10M15 5 5 15"/>',
    "check": '<path d="m4 10 4 4 8-8"/>',
    "download": '<path d="M10 3v10"/><path d="m6 9 4 4 4-4"/><path d="M4 17h12"/>',
    "grid": '<rect x="3" y="3" width="6" height="6" rx="1.5"/><rect x="11" y="3" width="6" height="6" rx="1.5"/><rect x="3" y="11" width="6" height="6" rx="1.5"/><rect x="11" y="11" width="6" height="6" rx="1.5"/>',
}


def ico(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 20 20" aria-hidden="true" focusable="false">{ICO[name]}</svg>'


def esc(s):
    return H.escape(str(s), quote=True)


def load_components(only=None):
    comps = []
    for p in sorted(STYLES.glob("*.py")):
        if p.stem.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        comp = dict(mod.COMPONENT)
        comp["styles"] = behaviour.apply(comp, list(mod.STYLES))
        comp["model"] = getattr(mod, "MODEL", None)  # complete components (see tools/complete.py)
        comps.append(comp)
    comps.sort(key=lambda c: (ORDER.index(c["slug"]) if c["slug"] in ORDER else 99, c["slug"]))
    if only:
        comps = [c for c in comps if c["slug"] in only] or comps
    return comps


# ---------------------------------------------------------------- shell

def head(title, description, rel, extra_css="", canonical=""):
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a0d14" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
{f'<link rel="canonical" href="{esc(canonical)}">' if canonical else ''}
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<script>(function(){{try{{var t=localStorage.getItem("ug-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;else if(matchMedia("(prefers-color-scheme: dark)").matches)document.documentElement.dataset.theme="dark";}}catch(e){{}}}})();</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Geist+Mono:wght@400..500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/css/gallery.css?v={VER}">
{extra_css}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


def short(comp):
    """Nav label: the first noun of the name ("Checkboxes & radios" → "Checkboxes", "Text inputs" → "Inputs")."""
    return comp.get("short") or comp["name"].split(" & ")[0].replace("Text inputs", "Inputs")


def sidebar(rel, comps, current=None):
    def link(c):
        cur = ' aria-current="page"' if current == c["slug"] else ""
        return f'<li><a href="{rel}{c["slug"]}/"{cur}><span>{esc(short(c))}</span><span class="side__n">{len(c["styles"])}</span></a></li>'
    by_slug = {c["slug"]: c for c in comps}
    groups = []
    for label, slugs in GROUPS:
        items = [by_slug[x] for x in slugs if x in by_slug]
        if items:
            groups.append((label, items))
    rest = [c for c in comps if not any(c["slug"] in sl for _, sl in GROUPS)]
    if rest:
        groups.append(("Other", rest))
    nav = "".join(f'<p class="side__label">{esc(label)}</p><ul>{"".join(link(c) for c in items)}</ul>' for label, items in groups)
    return f'''<div class="shell">
<aside class="side">
  <a class="side__brand" href="{rel}">{ico("grid", "ico side__mark")}<span>{esc(SITE["name"])}</span></a>
  <nav class="side__nav" aria-label="Components">{nav}</nav>
  <div class="side__tools">
    <a class="side__btn" href="{SITE["repo"]}" aria-label="Source on GitHub" title="Source on GitHub" rel="noopener">{ico("github")}</a>
    <button class="side__btn" type="button" data-theme-toggle aria-label="Switch to dark theme" title="Theme">{ico("sun", "ico ico--sun")}{ico("moon", "ico ico--moon")}</button>
  </div>
</aside>
<div class="shell__main">
'''


def footer(rel):
    return f'''<footer class="foot">
  <p>{esc(SITE["name"])} is made by <a href="{SITE["author_url"]}" rel="author">{esc(SITE["author"])}</a>. Every style is plain HTML and CSS, MIT licensed. <a href="{SITE["repo"]}" rel="noopener">Source and issues on GitHub</a>.</p>
</footer>
<div class="toast" role="status" aria-live="polite"></div>
'''


# ---------------------------------------------------------------- component page

def demo(html):
    """The specimen as drawn in the gallery: dialogs shown open in place (non-modal, so the page stays
    usable), and headings inside demos kept out of the page outline. Copied code keeps the original."""
    html = re.sub(r"<dialog\b", "<dialog open", html)
    html = re.sub(r" autofocus(?=[\s>])", "", html)  # a specimen never takes the page's focus
    return re.sub(r"<h([1-6])\b", r'<h\1 role="presentation"', html)


def badge(comp, s):
    js = s.get("js", behaviour.needs_js(comp["slug"]))
    return f'<span class="card__js{" card__js--needs" if js else ""}">{"Needs JS" if js else "CSS only"}</span>'



def card(comp, s, open_href=""):
    """One style card. open_href makes the card open a detail view (the name is the link; the preview is its hit area)."""
    root = f'{comp["prefix"]}-{s["id"]}'
    wide = (" card--wide" if s.get("wide") else "") + (" card--open" if open_href else "")
    name = (f'<a class="card__open" href="{esc(open_href)}" data-open-look="{esc(s["id"])}">{esc(s["name"])}</a>' if open_href else esc(s["name"]))
    tags = " ".join(s.get("tags", []))
    return f'''<li class="card{wide}" data-id="{esc(s["id"])}" data-family="{esc(s["family"])}" data-search="{esc((s["name"] + " " + s["family"] + " " + tags).lower())}">
  <div class="canvas"><div class="specimen">{demo(s["html"])}</div></div>
  <div class="card__foot">
    <div class="card__id"><h3 class="card__name">{name}</h3><span class="card__meta"><span class="card__fam">{esc(s["family"])}</span>{badge(comp, s)}</span></div>
    <div class="card__act">
      <button class="act" type="button" data-copy="html" data-for="{esc(s["id"])}" aria-label="Copy HTML of {esc(s["name"])}">{ico("copy")}<span>HTML</span></button>
      <button class="act" type="button" data-copy="css" data-for="{esc(s["id"])}" aria-label="Copy CSS of {esc(s["name"])}">{ico("copy")}<span>CSS</span></button>
      <button class="act act--figma" type="button" data-figma="{esc(s["id"])}" aria-label="Copy {esc(s["name"])} as Figma layers" title="Copy as layers, then paste in Figma">{ico("figma")}<span>Figma</span></button>
      <button class="act act--code" type="button" data-code="{esc(s["id"])}" aria-label="View code of {esc(s["name"])}">{ico("code")}<span>Code</span></button>
    </div>
  </div>
</li>'''


def component_css(comp):
    lines = [f"/* {SITE['name']} · {comp['name']} · {len(comp['styles'])} styles · {SITE['url']}{comp['slug']}/",
             "   Plain CSS, MIT licensed. Each block is one independent style; copy only what you use.",
             "   Theme variables (--bg, --fg, --muted, --line, --accent…) are optional: every value has a fallback. */", ""]
    for s in comp["styles"]:
        lines.append(f"/* {s['name']} · .{comp['prefix']}-{s['id']} */")
        lines.append(s["css"].strip())
        lines.append("")
    return "\n".join(lines)


def code_dialog():
    return f'''<dialog class="code" aria-labelledby="codeTitle">
  <div class="code__head">
    <h2 class="code__title" id="codeTitle">Code</h2>
    <div class="code__tabs" role="tablist" aria-label="Language">
      <button class="code__tab" type="button" role="tab" aria-selected="true" data-lang="html">HTML</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="css">CSS</button>
    </div>
    <button class="act" type="button" data-copy-active>{ico("copy")}<span>Copy</span></button>
    <button class="side__btn" type="button" data-close aria-label="Close">{ico("x")}</button>
  </div>
  <p class="code__note" hidden></p>
  <pre class="code__pre" tabindex="0"><code></code></pre>
</dialog>'''


def component_page(comp, comps):
    if comp.get("model"):
        return complete.page(comp, comps, sys.modules[__name__])
    rel = "../"
    fams = []
    for s in comp["styles"]:
        if s["family"] not in fams:
            fams.append(s["family"])
    fams = [f for f in comp["families"] if f in fams] + [f for f in fams if f not in comp["families"]]
    counts = {f: sum(1 for s in comp["styles"] if s["family"] == f) for f in fams}
    chips = f'<button class="chip" type="button" data-family="" aria-pressed="true">All<span class="chip__n">{len(comp["styles"])}</span></button>' + "".join(
        f'<button class="chip" type="button" data-family="{esc(f)}" aria-pressed="false">{esc(f)}<span class="chip__n">{counts[f]}</span></button>' for f in fams)
    cards = "\n".join(card(comp, s) for s in comp["styles"])
    others = "".join(
        f'<a class="tile tile--sm" href="{rel}{c["slug"]}/"><span class="tile__name">{esc(c["name"])}</span><span class="tile__n">{len(c["styles"])}</span></a>'
        for c in comps if c["slug"] != comp["slug"])
    more = f'  <section class="more">\n    <h2 class="more__title">Other components</h2>\n    <div class="tiles tiles--sm">{others}</div>\n  </section>\n' if others else ""
    data = {s["id"]: dict(name=s["name"], html=s["html"].strip(), css=s["css"].strip(), note=s.get("note", "")) for s in comp["styles"]}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = f'{comp["name"]} · {len(comp["styles"])} styles · {SITE["name"]}'
    desc = f'{comp["blurb"]} {len(comp["styles"])} copy-paste {comp["name"].lower()} styles in plain HTML and CSS.'
    return head(title, desc, rel, f'<link rel="stylesheet" href="styles.css?v={VER}">\n', SITE["url"] + comp["slug"] + "/") + sidebar(rel, comps, comp["slug"]) + f'''<main id="main" class="page" data-component="{esc(comp["slug"])}">
  <section class="head">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{rel}">Gallery</a><span aria-hidden="true">/</span><span aria-current="page">{esc(comp["name"])}</span></nav>
    <h1 class="head__title">{esc(comp["name"])} <span class="head__n">{len(comp["styles"])}</span></h1>
    <p class="head__blurb">{esc(comp["blurb"])}</p>
{behaviour_note(comp)}  </section>
  <div class="bar" role="region" aria-label="Filter styles">
    <div class="bar__chips" role="group" aria-label="Family">{chips}</div>
    <div class="bar__right">
      <label class="search">{ico("search")}<input type="search" placeholder="Filter by name or tag" aria-label="Filter styles by name or tag" autocomplete="off"></label>
      <a class="act act--dl" href="styles.css" download="{esc(comp["slug"])}-styles.css">{ico("download")}<span>styles.css</span></a>{script_link(comp, rel)}
    </div>
  </div>
  <p class="count" aria-live="polite"><span data-shown>{len(comp["styles"])}</span> of {len(comp["styles"])} styles</p>
  <ul class="grid{" grid--wide" if sum(1 for x in comp["styles"] if x.get("wide")) >= 0.5 * len(comp["styles"]) else ""}" aria-label="{esc(comp["name"])} styles">
{cards}
  </ul>
  <p class="empty" hidden>No styles match. Clear the filter to see all {len(comp["styles"])}.</p>
{more}</main>
{footer(rel)}
</div></div>
{code_dialog()}
<script>window.UG = {{ component: "{esc(comp["slug"])}", styles: {payload} }};</script>
<script src="{rel}assets/js/figma.js?v={VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
{script_tag(comp, rel)}</body>
</html>
'''


def _js_file(comp):
    js = behaviour.BEHAVIOUR.get(comp["slug"], {}).get("js", "")
    return js if js.endswith(".js") else ""


def behaviour_note(comp):
    b = behaviour.BEHAVIOUR.get(comp["slug"], {})
    if not b:
        return ""
    if b.get("js"):
        what = (f'<strong>Needs JS.</strong> Add <code>{esc(b["js"])}</code> once per page (no dependencies).' if _js_file(comp)
                else "<strong>Needs JS.</strong>")
    else:
        what = "<strong>CSS only.</strong> Works without JavaScript."
    return f'    <p class="head__how">{what} {esc(b["keys"])}</p>\n'


def script_link(comp, rel):
    f = _js_file(comp)
    return f'<a class="act act--dl" href="{rel}assets/js/patterns/{f}" download="{f}">{ico("download")}<span>{f}</span></a>' if f else ""


def script_tag(comp, rel):
    f = _js_file(comp)
    return f'<script src="{rel}assets/js/patterns/{f}?v={VER}" defer></script>\n' if f else ""


# ---------------------------------------------------------------- home

def home_page(comps):
    rel = "./"
    total = sum(len(c["styles"]) for c in comps)
    tiles = []
    for c in comps:
        hero = next((s for s in c["styles"] if s.get("hero")), None) or next((s for s in c["styles"] if not s.get("wide")), c["styles"][0])
        fams = []
        for s in c["styles"]:
            if s["family"] not in fams:
                fams.append(s["family"])
        tiles.append(f'''<a class="tile" href="{rel}{c["slug"]}/">
  <div class="tile__canvas canvas"><div class="specimen specimen--tile">{demo(hero["html"])}</div></div>
  <div class="tile__foot"><span class="tile__name">{esc(c["name"])}</span><span class="tile__n">{len(c["styles"])} styles</span></div>
  <p class="tile__fams">{esc(" · ".join(fams[:5]))}</p>
</a>''')
    css_links = "".join(f'<link rel="stylesheet" href="{c["slug"]}/styles.css?v={VER}">\n' for c in comps)
    return head(f'{SITE["name"]} · {total} copy-paste UI styles', SITE["description"], rel, css_links, SITE["url"]) + sidebar(rel, comps) + f'''<main id="main" class="page page--home">
  <section class="hero">
    <p class="hero__kicker">{total} styles · {len(comps)} components · light and dark</p>
    <h1 class="hero__title">UI styles you can copy, paste and ship.</h1>
    <p class="hero__lead">Plain HTML and CSS. No framework, no build step, no sign-up. Every style has hover, focus and reduced-motion states. Most work with CSS alone; menus, tabs, tooltips and dialogs need a few lines of script for the keyboard, and every card says which.</p>
    <div class="hero__act"><a class="btn btn--primary" href="{rel}button/">Browse buttons{ico("arrow")}</a><a class="btn" href="#how">How to use</a></div>
  </section>
  <section class="tiles" aria-label="Components">
{"".join(tiles)}
  </section>
  <section class="how" id="how">
    <h2 class="how__title">How to use</h2>
    <ol class="how__steps">
      <li><strong>Pick a style.</strong> Flip the theme to see it on light and dark.</li>
      <li><strong>Copy HTML and CSS.</strong> Classes are scoped, so nothing collides with your code.</li>
      <li><strong>Or paste it into Figma.</strong> The Figma button copies the style in the theme you are viewing. Paste on the canvas for layers, or into the <a href="{rel}figma-plugin.zip" download>UI Gallery plugin</a> for auto layout frames: unzip, then in Figma desktop choose Plugins › Development › Import plugin from manifest.</li>
      <li><strong>Make it yours.</strong> Set <code>--accent</code>, <code>--fg</code>, <code>--bg</code> on any parent to retheme; every value has a fallback.</li>
    </ol>
  </section>
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- figma plugin

def plugin_zip():
    """docs/figma-plugin.zip: the UI Gallery Figma plugin, with fixed dates so rebuilds do not churn."""
    import zipfile
    src = ROOT / "figma-plugin"
    with zipfile.ZipFile(OUT / "figma-plugin.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.iterdir()):
            if f.is_file() and not f.name.startswith("."):
                info = zipfile.ZipInfo("ui-gallery-figma/" + f.name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, f.read_bytes())


# ---------------------------------------------------------------- main

def main(argv):
    only = set(argv) or None
    comps_all = load_components()
    comps = [c for c in comps_all if not only or c["slug"] in only]
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    if (OUT / "assets").exists():
        shutil.rmtree(OUT / "assets")
    shutil.copytree(SRC / "assets", OUT / "assets")
    plugin_zip()
    for c in comps:
        d = OUT / c["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(component_page(c, comps_all))
        (d / "styles.css").write_text(component_css(c))
        if c.get("model"):
            (d / "forced.css").write_text("/* Gallery only: hover and focus drawn on demand by the state switcher. Not part of the styles. */\n"
                                          + "\n".join(complete.forced_css(L["css"], getattr(c["model"], "FORCE_FIRST", None)) for L in c["styles"] if L.get("look")) + "\n")
    page, css = home.render(comps_all, SITE, demo, VER)
    (OUT / "index.html").write_text(page)
    (OUT / "assets/css/home-specimens.css").write_text(css)
    shutil.copyfile(SRC / "share.jpg", OUT / "share.jpg")
    total = sum(len(c["styles"]) for c in comps_all)
    print(f"docs/: home + {len(comps)} component page(s) built · {len(comps_all)} components · {total} styles")


if __name__ == "__main__":
    main(sys.argv[1:])
