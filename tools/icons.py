"""docs/icons/: the font CSS, the fonts, the data the Icons page reads, and two zips (the font kit, every SVG).
The set is vendored in icons/ by tools/icon_set.py: Phosphor Icons, MIT licence. This module needs nothing installed."""
import json
import shutil
import zipfile
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "icons"
STYLES = ["thin", "light", "regular", "bold", "fill", "duotone"]
STYLE_NAMES = {s: s.title() for s in STYLES}
BACK = 0xF0000 - 0xE000  # duotone's tinted layer: this far above the icon's codepoint (see tools/icon_set.py)
CAT_NAMES = {"arrows": "Arrows", "brands": "Brands", "commerce": "Commerce", "communications": "Communication", "design": "Design",
             "editor": "Editor", "finances": "Finance", "games": "Games", "health & wellness": "Health", "maps & travel": "Maps & travel",
             "media": "Media", "nature": "Nature", "objects": "Objects", "office": "Office", "people": "People", "system": "System",
             "technology & development": "Development", "weather": "Weather"}
FORMATS = ("woff2", "woff", "ttf")
CREDIT = "Icons by Phosphor Icons (https://phosphoricons.com), MIT licence. Font and CSS built by Kalai Kit."


@lru_cache(None)
def meta():
    return json.loads((DIR / "meta.json").read_text())


@lru_cache(None)
def paths(style):
    return json.loads((DIR / "paths" / f"{style}.json").read_text())


def style_class(s):
    return "ugi" if s == "regular" else f"ugi-{s}"


def family(s):
    return "UG Icons" + ("" if s == "regular" else " " + STYLE_NAMES[s])


def icons():
    return meta()["icons"]


def css():
    """ug-icons.css: one @font-face per style, the style classes, then one rule per icon that every style shares."""
    tint = paths("duotone")
    out = [f"/* UG Icons: {len(icons())} icons in six styles. {CREDIT}",
           "   Use: <i class=\"ugi ugi-house\" aria-hidden=\"true\"></i>. The first class picks the style (ugi, ugi-thin, ugi-light,",
           "   ugi-bold, ugi-fill, ugi-duotone), the second the icon. Colour follows color; size follows font-size. */"]
    for s in STYLES:
        src = ",".join(f'url("fonts/ug-icons-{s}.{f}") format("{"truetype" if f == "ttf" else f}")' for f in FORMATS)
        out.append(f'@font-face{{font-family:"{family(s)}";src:{src};font-weight:normal;font-style:normal;font-display:block}}')
    base = ",".join("." + style_class(s) for s in STYLES)
    out.append(f"{base}{{display:inline-block;font-style:normal;font-weight:normal;font-variant:normal;line-height:1;text-transform:none;"
               "letter-spacing:normal;white-space:nowrap;direction:ltr;speak:never;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}")
    for s in STYLES:
        out.append(f'.{style_class(s)}{{font-family:"{family(s)}"}}')
    out.append(".ugi-duotone{position:relative}.ugi-duotone::after{position:absolute;left:0;top:0;opacity:.2}")
    for i in icons():
        out.append(f'.ugi-{i["n"]}::before{{content:"\\{i["u"]:x}"}}')
    for i in icons():
        if tint[i["n"]][0]:
            out.append(f'.ugi-duotone.ugi-{i["n"]}::after{{content:"\\{i["u"] + BACK:x}"}}')
    return "\n".join(out) + "\n"


def svg(name, style, color="currentColor"):
    p = paths(style)[name]
    if style == "duotone":
        body = "".join(f'<path d="{d}" opacity="0.2"/>' for d in p[0]) + "".join(f'<path d="{d}"/>' for d in p[1])
    else:
        body = "".join(f'<path d="{d}"/>' for d in p)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="{color}">{body}</svg>\n'


def page_data():
    """What the page's script needs for search and the panel: names, codepoints, categories and tags, kept short."""
    cats = list(CAT_NAMES)
    return {"cats": [CAT_NAMES[c] for c in cats], "styles": STYLES,
            "i": [[i["n"], i["u"], [cats.index(c) for c in i["c"]], "|".join(i["t"])] for i in icons()]}


def _put(z, arc, data):
    info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))  # fixed dates, so a rebuild does not churn the zip
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, data)


def readme(kind):
    n = len(icons())
    if kind == "font":
        rows = "\n".join(f"| {STYLE_NAMES[s]} | `{style_class(s)}` | `fonts/ug-icons-{s}.woff2` |" for s in STYLES)
        return f"""# UG Icons, font kit

{n} icons in six styles, as an icon font. {CREDIT}

```html
<link rel="stylesheet" href="ug-icons.css">
<i class="ugi ugi-house" aria-hidden="true"></i>
<i class="ugi-bold ugi-house" aria-hidden="true"></i>
```

The first class picks the style, the second the icon. Colour follows `color`, size follows `font-size`.
Give an icon that stands alone (no visible text) a name: `<i class="ugi ugi-trash" role="img" aria-label="Delete"></i>`.

| Style | Class | File |
|---|---|---|
{rows}

Each style comes as WOFF2, WOFF and TTF in `fonts/`. Browse the set: https://gallery.ganeshuxcraft.in/icons/
"""
    return f"""# UG Icons, SVG

{n} icons in six styles: one folder per style ({", ".join(STYLES)}), one SVG per icon, drawn on a 256 box.
Every file uses `fill="currentColor"`, so it takes the colour of the text around it. {CREDIT}

Browse the set: https://gallery.ganeshuxcraft.in/icons/
"""


def write(out, ver):
    """Everything under docs/icons/ except the page itself, which tools/build.py writes."""
    d = out / "icons"
    if (d / "fonts").exists():
        shutil.rmtree(d / "fonts")
    shutil.copytree(DIR / "fonts", d / "fonts")
    (d / "data").mkdir(parents=True, exist_ok=True)
    (d / "data" / "icons.json").write_text(json.dumps(page_data(), ensure_ascii=False, separators=(",", ":")))
    for s in STYLES:
        shutil.copyfile(DIR / "paths" / f"{s}.json", d / "data" / f"{s}.json")
    the_css = css()
    (d / "ug-icons.css").write_text(the_css)
    lic = (DIR / "LICENSE").read_text()
    (d / "LICENSE").write_text(lic)   # the licence sits beside the served fonts too, not only inside the zips
    with zipfile.ZipFile(d / "ug-icons-font.zip", "w", zipfile.ZIP_DEFLATED) as z:
        _put(z, "ug-icons/README.md", readme("font"))
        _put(z, "ug-icons/LICENSE", lic)
        _put(z, "ug-icons/ug-icons.css", the_css)
        for f in sorted((DIR / "fonts").iterdir()):
            _put(z, f"ug-icons/fonts/{f.name}", f.read_bytes())
    with zipfile.ZipFile(d / "ug-icons-svg.zip", "w", zipfile.ZIP_DEFLATED) as z:
        _put(z, "ug-icons-svg/README.md", readme("svg"))
        _put(z, "ug-icons-svg/LICENSE", lic)
        for s in STYLES:
            for i in icons():
                _put(z, f"ug-icons-svg/{s}/{i['n']}.svg", svg(i["n"], s))


def sizes(out):
    """File sizes for the page's download links, in KB or MB."""
    def h(p):
        n = p.stat().st_size
        return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{round(n / 1024)} KB"
    d = out / "icons"
    return {"font": h(d / "ug-icons-font.zip"), "svg": h(d / "ug-icons-svg.zip"),
            "files": {(s, f): h(d / "fonts" / f"ug-icons-{s}.{f}") for s in STYLES for f in FORMATS}}
