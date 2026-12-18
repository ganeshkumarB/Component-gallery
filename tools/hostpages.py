"""Host-context pages: every look as someone would paste it into their own product, outside the gallery.

    python3 tools/hostpages.py          writes docs/_host/<slug>.html for every component, and docs/_host/blank.html

Each page holds only what the Copy button gives (the look's HTML and CSS and its pattern script), the public token
values, and nothing of the gallery frame. ?mode= picks how the "product" is themed:

  light   the light tokens on :root (the default)
  dark    a typical product's dark mode: the dark token values on html.dark, and NO color-scheme anywhere. This is
          the case the gallery itself never shows (it sets color-scheme), where light-dark() keeps choosing its
          light value. Brutalist's cream panels under theme ink fail here (audit §4.1 b).
  bare    no tokens at all: every look falls back to the literals in its var(--x, fallback) pairs

docs/_host/ starts with "_", so .gitignore keeps it out of git and out of the published site. tools/sweep/ reads
these pages (sweep.mjs --host) and the behaviour checks inject looks into blank.html."""
import html as H
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "_host"


def token_blocks():
    """(light, dark) declaration lists from the gallery's theme.css; neither sets color-scheme."""
    css = (DOCS / "assets/css/theme.css").read_text()
    light = re.search(r":root\s*\{([^}]*)\}", css).group(1).strip()
    dark = re.search(r':root\[data-theme="dark"\]\s*\{([^}]*)\}', css).group(1).strip()
    assert "color-scheme" not in light + dark
    return light, dark


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>{title}</title>
<script>(function () {{ var m = new URLSearchParams(location.search).get("mode") || "light"; document.documentElement.className = m; }})();</script>
<style id="tokens">:root {{ {light} }}
html.dark {{ {dark} }}</style>
<script>if (document.documentElement.className === "bare") document.getElementById("tokens").remove();</script>
<style>body {{ margin: 0; background: var(--bg, #ffffff); color: var(--fg, #111318); font: 15px/1.5 system-ui, sans-serif; }}
main {{ padding: 16px; }}
.host {{ margin: 0 0 32px; }}</style>
"""


def page(slug, data, light, dark):
    styles = data["styles"]
    css = "\n".join(f"/* {sid} */\n{s.get('css', '')}" for sid, s in styles.items())
    body = "\n".join(f'<div class="host" data-id="{H.escape(sid)}">\n{s.get("html", "")}\n</div>' for sid, s in styles.items())
    script = f'<script src="../assets/js/patterns/{data["script"]}"></script>\n' if data.get("script") else ""
    return (HEAD.format(title=f"host · {H.escape(data.get('name', slug))}", light=light, dark=dark)
            + f"<style>\n{css}\n</style>\n</head>\n<body>\n<main>\n{body}\n</main>\n{script}</body>\n</html>\n")


def main():
    light, dark = token_blocks()
    OUT.mkdir(exist_ok=True)
    n = 0
    for f in sorted(DOCS.glob("*/styles.json")):
        if f.parent.name.startswith("_"):
            continue
        data = json.loads(f.read_text())
        (OUT / f"{f.parent.name}.html").write_text(page(f.parent.name, data, light, dark))
        n += len(data["styles"])
    (OUT / "blank.html").write_text(HEAD.format(title="host · blank", light=light, dark=dark)
                                    + "</head>\n<body>\n<main id=\"host\"></main>\n</body>\n</html>\n")
    print(f"docs/_host/: {n} looks on {len(list(OUT.glob('*.html'))) - 1} pages, plus blank.html")


if __name__ == "__main__":
    main()
