"""docs/sunny.json: what Sunny (the portfolio's mascot) knows about UI Gallery.

Written by every full build, from the same data the site is built from (the style modules, changelog.json, the
icon set and the templates), so the numbers Sunny says are the numbers the site shows. Sunny reads this file live
on both sites (https://gallery.ganeshuxcraft.in/sunny.json, CORS open on GitHub Pages); the portfolio also keeps a
snapshot of it in assets/sunny/knowledge.js (portfolio-motion tools/sync_gallery.py) for when the fetch fails.

Counts are computed. Feature lines are written here, from the README and the footer, and each names the page or
file it lives at: the build fails if that path is missing, so a removed feature cannot stay in Sunny's answers.
Bump SCHEMA only when a field changes meaning or goes away (sunny-ai.js checks it).
"""
import json
from collections import Counter

SCHEMA = 1

# What each set is, in one line. A family missing here is still counted, just not described.
SETS = {
    "Creative": "expressive, one-off styles that move once when they arrive",
    "Spotlight": "dark, lit looks with a warm ember accent",
    "Pattern": "single-purpose patterns for a component's real jobs, each with its own markup",
}

# (name, what it is, where it lives in docs/). {icons}, {icon_styles} and {templates} are filled from the build.
FEATURES = [
    ("Copy code", "Every look copies as HTML and CSS, or as React, Vue, Svelte, Angular or a web component, from its card or the Inspector, where you can change its state, parts and text first.", "button/index.html"),
    ("Figma", "Copy a look into Figma as an interactive component, or with every state as a component set wired for prototypes. The Figma plugin builds auto layout frames and adds the tokens as variables.", "figma-plugin.zip"),
    ("Design tokens", "tokens.css (light and dark), tokens.json, and Tailwind v4 and v3 files set the colours every style reads.", "tokens/tokens.css"),
    ("Theme panel", "Preview every style with your own accent, density, corners, font, direction and motion, see it under colour-blindness simulations, then export the tokens.", "index.html"),
    ("Icons", "{icons} Phosphor icons in {icon_styles} styles, as an icon font or SVG, PNG and WebP downloads in any colour.", "icons/index.html"),
    ("Page templates", "{templates} page templates (a dashboard, a chat app, settings, a records list and sign in), one HTML file each, built from the looks, in the theme you pick.", "templates/index.html"),
    ("Describe it", "Say what you need in a sentence and get the gallery styles closest to it.", "describe/index.html"),
    ("The kit", "Tokens, every style's CSS, the scripts, page templates and the Figma plugin in one zip.", "ui-gallery-kit.zip"),
    ("Your collection", "Star looks from any component, see them together, and share them as a link. Kept in your browser.", "collection/index.html"),
    ("Which component fits?", "A short quiz on choosing the right component.", "quiz/index.html"),
    ("Mascots", "Sunny and Puppy, live: every emotion and action, and how they answer a tap.", "mascots/index.html"),
    ("Changelog", "Every release, with what was added, changed and fixed.", "changelog/index.html"),
]

FRAMEWORKS = ["HTML and CSS", "React", "Vue", "Svelte", "Angular", "Web component"]


def build(site, groups, comps, changes, icon_count, icon_styles, template_names):
    by = {c["slug"]: c for c in comps}
    grouped = {s for _, sl in groups for s in sl}
    fam = Counter(s.get("family") for c in comps for s in c["styles"])
    looks = sum(1 for c in comps for s in c["styles"] if s.get("look"))
    total = sum(len(c["styles"]) for c in comps)
    latest = changes[0]
    fill = dict(icons=f"{icon_count:,}", icon_styles=len(icon_styles), templates=len(template_names))
    return {
        "schema": SCHEMA,
        "name": site["name"],
        "url": site["url"],
        "tagline": site["tagline"],
        "description": site["description"],
        "author": site["author"],
        "authorUrl": site["author_url"],
        "repo": site["repo"],
        "licence": "MIT",
        "version": latest["version"],
        "released": latest.get("date"),
        "releaseTitle": latest["title"],
        "latest": [{"type": e["type"], "text": e["text"]} for e in latest["entries"]],
        "releases": [{"version": r["version"], "date": r.get("date"), "title": r["title"]} for r in changes[:6]],
        "counts": {
            "components": len(comps), "styles": total, "looks": looks,
            "creative": fam.get("Creative", 0), "spotlight": fam.get("Spotlight", 0), "patterns": fam.get("Pattern", 0),
            "groups": sum(1 for _, sl in groups if any(s in by for s in sl)),
            "icons": icon_count, "iconStyles": len(icon_styles), "templates": len(template_names),
        },
        "groups": [{"name": label, "components": [by[s]["name"] for s in sl if s in by]} for label, sl in groups if any(s in by for s in sl)]
                  + ([{"name": "Other", "components": [c["name"] for c in comps if c["slug"] not in grouped]}] if any(c["slug"] not in grouped for c in comps) else []),
        "components": [{"slug": c["slug"], "name": c["name"], "styles": len(c["styles"]), "path": c["slug"] + "/"} for c in comps],
        "sets": [{"name": n, "count": fam[n], "what": w} for n, w in SETS.items() if fam.get(n)],
        "frameworks": FRAMEWORKS,
        "templates": list(template_names),
        "features": [{"name": n, "what": w.format(**fill), "path": p.replace("index.html", "")} for n, w, p in FEATURES],
    }


def inject(knowledge, facts):
    """The gallery's copy of Sunny's knowledge.js gets this build's facts, between the markers the portfolio's
    tools/sync_gallery.py writes to, so Sunny on the gallery never needs to fetch them."""
    if not knowledge.exists():
        return
    src = knowledge.read_text()
    start, end = "/* gallery:start", "/* gallery:end */"
    a, b = src.find(start), src.find(end)
    if a < 0 or b < a:
        raise SystemExit(f"{knowledge}: gallery markers not found; run tools/sync_sunny.py")
    line_end = src.index("\n", a) + 1
    block = "  var gallery = " + json.dumps(facts, ensure_ascii=False, separators=(",", ":")) + ";\n  "
    knowledge.write_text(src[:line_end] + block + src[b:])


def write(out, facts):
    missing = [f["name"] + " → " + p for f, p in ((f, n[2]) for f, n in zip(facts["features"], FEATURES)) if not (out / p).exists()]
    if missing:
        raise SystemExit("sunny.json: a feature names a page or file the build did not make: " + ", ".join(missing))
    (out / "sunny.json").write_text(json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
