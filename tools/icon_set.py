"""The icon set: Phosphor Icons (MIT), vendored into icons/ and turned into one icon font per style.

    python3 tools/icon_set.py vendor <path to an unpacked @phosphor-icons/core package>
        writes icons/meta.json (names, categories, tags, codepoints) and icons/paths/<style>.json (SVG path data).
        Needs node, to read the package's icon list.
    python3 tools/icon_set.py fonts
        writes icons/fonts/ug-icons-<style>.ttf, .woff and .woff2 from icons/paths. Needs fonttools and brotli
        (pip install fonttools brotli). Run it after vendor; the fonts are committed, so tools/build.py needs neither.

Every style draws the same icon at the same codepoint, so one class (ugi-house) works in every style and only the
style class (ugi, ugi-bold, ugi-duotone ...) changes the font. Duotone has a second glyph per icon, the tinted
layer, at the same offset in plane 15 (U+F0000 + codepoint - U+E000), drawn by ::after at 20% opacity."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "icons"
STYLES = ["thin", "light", "regular", "bold", "fill", "duotone"]
BACK = 0xF0000 - 0xE000  # duotone's tinted layer sits this far above the icon's own codepoint
UPM, SCALE, ASC = 2048, 8, 1792  # the 256-unit SVG box becomes the 2048-unit em; 7/8 above the baseline, 1/8 below


def vendor(pkg):
    pkg = Path(pkg)
    js = "import(process.argv[1]).then(m => process.stdout.write(JSON.stringify({icons: m.icons, version: process.argv[2]})))"
    version = json.loads((pkg / "package.json").read_text())["version"]
    data = json.loads(subprocess.run(["node", "-e", js, (pkg / "dist" / "index.mjs").as_uri(), version],
                                     capture_output=True, text=True, check=True).stdout)
    icons = sorted(data["icons"], key=lambda i: i["name"])
    used, late, out = set(), [], []
    for i in icons:  # Phosphor's own codepoints, except the few it shares between icons: those get new ones at the end
        if i["codepoint"] in used:
            late.append(i)
        else:
            used.add(i["codepoint"])
        out.append(dict(n=i["name"], c=sorted(i["categories"]), t=[t for t in i["tags"] if not t.startswith("*")], u=i["codepoint"]))
    nxt = max(used) + 1
    for i in late:
        next(o for o in out if o["n"] == i["name"])["u"] = nxt
        nxt += 1
    cats = sorted({c for o in out for c in o["c"]})
    (DIR / "paths").mkdir(parents=True, exist_ok=True)
    meta = {"$source": f"Phosphor Icons, @phosphor-icons/core {version}, MIT licence (icons/LICENSE). Vendored by tools/icon_set.py.",
            "styles": STYLES, "categories": cats, "icons": out}
    (DIR / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n")
    path_re = re.compile(r'<path d="([^"]+)"( opacity="([^"]+)")?\s*/>')
    for s in STYLES:
        paths = {}
        for o in out:
            f = pkg / "assets" / s / (o["n"] + ("" if s == "regular" else "-" + s) + ".svg")
            found = path_re.findall(f.read_text())
            if s == "duotone":  # [tinted layer paths, line paths]
                paths[o["n"]] = [[d for d, _, op in found if op], [d for d, _, op in found if not op]]
            else:
                paths[o["n"]] = [d for d, _, _ in found]
        (DIR / "paths" / f"{s}.json").write_text(json.dumps(paths, separators=(",", ":")) + "\n")
    (DIR / "LICENSE").write_text((pkg / "LICENSE").read_text())
    print(f"icons/: {len(out)} icons x {len(STYLES)} styles from Phosphor {version}; {len(late)} codepoints reassigned")


def fonts():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.svgLib.path import parse_path
    from fontTools.ttLib import TTFont

    meta = json.loads((DIR / "meta.json").read_text())
    out = DIR / "fonts"
    out.mkdir(exist_ok=True)

    def glyph(ds):
        pen = TTGlyphPen(None)
        tp = TransformPen(Cu2QuPen(pen, max_err=1.0, reverse_direction=True), (SCALE, 0, 0, -SCALE, 0, ASC))
        for d in ds:
            parse_path(d, tp)
        return pen.glyph()

    for s in STYLES:
        paths = json.loads((DIR / "paths" / f"{s}.json").read_text())
        order, cmap, glyphs = [".notdef"], {}, {".notdef": TTGlyphPen(None).glyph()}
        for o in meta["icons"]:
            g = o["n"].replace("-", "_")
            p = paths[o["n"]]
            order.append(g)
            cmap[o["u"]] = g
            glyphs[g] = glyph(p[1] if s == "duotone" else p)
            if s == "duotone" and p[0]:
                order.append(g + ".tint")
                cmap[o["u"] + BACK] = g + ".tint"
                glyphs[g + ".tint"] = glyph(p[0])
        fam = "UG Icons" + ("" if s == "regular" else " " + s.title())
        fb = FontBuilder(UPM, isTTF=True)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(glyphs)
        glyf = fb.font["glyf"]
        fb.setupHorizontalMetrics({g: (UPM, getattr(glyf[g], "xMin", 0)) for g in order})
        fb.setupHorizontalHeader(ascent=ASC, descent=ASC - UPM)
        fb.setupNameTable({"familyName": fam, "styleName": "Regular", "uniqueFontIdentifier": f"{fam} {meta['$source'].split(',')[1].strip()}",
                           "fullName": fam, "psName": fam.replace(" ", ""), "version": "Version 1.000",
                           "copyright": "Icons by Phosphor Icons, MIT licence. Font built by UI Gallery.",
                           "licenseDescription": "MIT", "licenseInfoURL": "https://opensource.org/license/mit"})
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=ASC - UPM, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=UPM - ASC,
                    achVendID="UGAL", fsType=0)
        fb.setupPost()
        base = out / f"ug-icons-{s}"
        fb.save(f"{base}.ttf")
        for flavor in ("woff", "woff2"):
            f = TTFont(f"{base}.ttf")
            f.flavor = flavor
            f.save(f"{base}.{flavor}")
        sizes = ", ".join(f"{ext} {(Path(f'{base}.{ext}').stat().st_size) // 1024} KB" for ext in ("ttf", "woff", "woff2"))
        print(f"{s}: {len(order) - 1} glyphs ({sizes})")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "vendor" and len(sys.argv) == 3:
        vendor(sys.argv[2])
    elif sys.argv[1:] == ["fonts"]:
        fonts()
    else:
        raise SystemExit(__doc__)
