"""Design tokens: one source (tokens/*.json, W3C design-tokens format) for every shared colour.

    tokens/primitives.json   raw values (color.gray.900 ...); never used by components directly
    tokens/light.json        semantic names (bg, fg, accent ...) pointing at primitives, light mode
    tokens/dark.json         the same names, dark mode

The build turns them into CSS variables (--bg, --fg, --accent ...). Components read those variables
with the light value as the fallback, so a copied style still works on a page without the tokens;
check.py holds every fallback to the light value here.

    python3 tools/tokens.py           print the resolved table
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "tokens"
MODES = ("light", "dark")
REF = re.compile(r"^\{([^{}]+)\}$")
HEX = re.compile(r"^#(?:[0-9a-f]{3}|[0-9a-f]{6})$")


def _flat(node, path=(), inherited=None, out=None):
    """Flatten a token tree to {"a.b.c": {"value", "type", "description"}} (keys starting with $ are metadata)."""
    out = {} if out is None else out
    kind = node.get("$type", inherited)
    if "$value" in node:
        out[".".join(path)] = dict(value=node["$value"], type=kind, description=node.get("$description", ""))
        return out
    for k, v in node.items():
        if not k.startswith("$") and isinstance(v, dict):
            _flat(v, path + (k,), kind, out)
    return out


def _resolve(name, table, seen=()):
    if name not in table:
        raise ValueError(f"token '{seen[-1] if seen else name}' points at '{name}', which does not exist")
    if name in seen:
        raise ValueError("alias loop: " + " -> ".join(seen + (name,)))
    v = table[name]["value"]
    m = REF.match(v) if isinstance(v, str) else None
    return _resolve(m.group(1), table, seen + (name,)) if m else v


def norm(hex_):
    h = hex_.lower()
    return "#" + "".join(c * 2 for c in h[1:]) if len(h) == 4 else h


def load():
    """Return {"names": [...], "light": {name: "#rrggbb"}, "dark": {...}, "alias": {mode: {name: "color.x.y"}},
    "description": {name: text}, "primitives": {"color.x.y": "#rrggbb"}}. Raises ValueError on a broken set."""
    prim = _flat(json.loads((DIR / "primitives.json").read_text()))
    data = dict(primitives={k: norm(v["value"]) for k, v in prim.items()}, alias={}, description={})
    names = None
    for mode in MODES:
        sem = _flat(json.loads((DIR / f"{mode}.json").read_text()))
        if names is None:
            names = list(sem)
        elif set(sem) != set(names):
            raise ValueError(f"{mode}.json names differ from {MODES[0]}.json: {sorted(set(sem) ^ set(names))}")
        table = {**prim, **sem}
        data[mode], data["alias"][mode] = {}, {}
        for n in names:
            kind = sem[n]["type"]
            v = _resolve(n, table)
            if kind == "color":
                if not (isinstance(v, str) and HEX.match(v.lower())):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a #hex colour")
                v = norm(v)
            elif kind == "number":
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a number")
            elif kind == "dimension":
                if not (isinstance(v, str) and re.match(r"^\d+(\.\d+)?(px|rem)$", v)):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a px or rem size")
            elif kind == "shadow":
                if not (isinstance(v, str) and v.strip() and ";" not in v):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a box-shadow value")
            elif kind == "duration":
                if not (isinstance(v, str) and re.match(r"^\d+ms$", v)):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a duration in ms")
            elif kind == "easing":
                if not (isinstance(v, str) and re.match(r"^cubic-bezier\(\s*-?[\d.]+(\s*,\s*-?[\d.]+){3}\s*\)$", v)):
                    raise ValueError(f"{mode}.{n}: '{v}' is not a cubic-bezier() easing")
            else:
                raise ValueError(f"{mode}.{n}: type {kind!r} is not supported (color, number, dimension, shadow, duration, easing)")
            data[mode][n] = v
            data.setdefault("type", {})[n] = kind
            m = REF.match(sem[n]["value"]) if isinstance(sem[n]["value"], str) else None
            data["alias"][mode][n] = m.group(1) if m else None
            data["description"].setdefault(n, sem[n]["description"])
    data["names"] = names
    return data


def colours(t, mode):
    return {n: v for n, v in t[mode].items() if t["type"][n] == "color"}


def declarations(values, indent="  "):
    return "\n".join(f"{indent}--{n}: {v};" for n, v in values.items())


def tailwind_preset(t):
    """Tailwind v3 preset: the colour tokens as utilities (bg-accent, text-muted, border-line…), read from tokens.css."""
    rows = [f'      {json.dumps(n)}: "var(--{n}, {t["light"][n]})",' for n in t["names"] if t["type"].get(n, "color") == "color"]
    def group(prefix, key):
        r = [f'        {json.dumps(n[len(prefix):])}: "var(--{n}, {t["light"][n]})",' for n in t["names"] if n.startswith(prefix) and t["type"][n] in ("dimension", "shadow")]
        return f"      {key}: {{\n" + "\n".join(r) + "\n      },\n" if r else ""
    return ("/* UI Gallery tokens for Tailwind v3. Load tokens.css too: the variables carry light and dark.\n"
            "   module.exports = { presets: [require(\"ui-gallery-css/tailwind.preset.js\")] } */\n"
            "module.exports = {\n  theme: {\n    extend: {\n      colors: {\n" + "\n".join(rows) + "\n      },\n"
            + group("radius-", "borderRadius") + group("text-", "fontSize") + group("shadow-", "boxShadow") + "    },\n  },\n};\n")


def tailwind_theme(t):
    """Tailwind v4: the same tokens as @theme colours. @import it after tailwindcss and tokens.css."""
    rows = [f"  --color-{n}: var(--{n}, {t['light'][n]});" for n in t["names"] if t["type"].get(n, "color") == "color"]
    return ("/* UI Gallery tokens for Tailwind v4: @import \"tailwindcss\"; @import \"./tokens.css\"; @import \"./tailwind.css\";\n"
            "   Gives bg-accent, text-muted, border-line and the rest; dark mode follows tokens.css. */\n"
            "@theme inline {\n" + "\n".join(rows) + "\n}\n"
            "/* Corners, type sizes and shadows use Tailwind's own names (rounded-md, text-sm, shadow-lg). tokens.css sets the\n"
            "   same variables at run time, so its values, and its dark shadows, win over these defaults. */\n"
            "@theme {\n" + "\n".join(f"  --{n}: {t['light'][n]};" for n in t["names"] if t["type"][n] in ("dimension", "shadow") and n.startswith(("radius-", "text-", "shadow-"))) + "\n}\n")


def public_css(t):
    """tokens.css for people who copy the styles: light by default, dark from the OS or data-theme."""
    return f"""/* UI Gallery tokens. Generated from tokens/*.json by tools/tokens.py; edit those, not this.
   Light by default; dark follows the system, or set data-theme="light" | "dark" on <html>. */
:root {{
{declarations(t["light"])}
  color-scheme: light;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
{declarations(t["dark"], "    ")}
    color-scheme: dark;
  }}
}}
:root[data-theme="dark"] {{
{declarations(t["dark"])}
  color-scheme: dark;
}}
"""


def gallery_css(t):
    """The gallery's own theme: the page follows its theme switch, the Inspector canvas its preview switch."""
    one = lambda vals: " ".join(f"--{n}: {v};" for n, v in vals.items())
    return f"""/* Generated from tokens/*.json by tools/tokens.py; edit those, not this. */
:root {{ {one(t["light"])} }}
:root[data-theme="dark"] {{ {one(t["dark"])} }}
.insp__canvas[data-preview="light"] {{ {one(t["light"])} }}
.insp__canvas[data-preview="dark"] {{ {one(t["dark"])} }}
"""


def resolved_json(t):
    return json.dumps({mode: t[mode] for mode in MODES}, indent=2) + "\n"


def _contrast(a, b):
    def lum(h):
        def ch(x):
            x = int(x, 16) / 255
            return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
        r, g, b_ = (ch(h[i:i + 2]) for i in (1, 3, 5))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# text token -> the backgrounds it must read on (4.5:1)
PAIRS = {"fg": ("bg", "bg-2"), "muted": ("bg", "bg-2"), "accent": ("bg",), "danger": ("bg", "bg-2"),
         "on-accent": ("accent",), "on-danger": ("danger",),
         "success": ("bg", "bg-2"), "warning": ("bg", "bg-2")}


def contrast_problems(t):
    out = []
    for mode in MODES:
        for fg, bgs in PAIRS.items():
            for bg in bgs:
                if fg in t[mode] and bg in t[mode] and t["type"][fg] == t["type"][bg] == "color":
                    r = _contrast(t[mode][fg], t[mode][bg])
                    if r < 4.5:
                        out.append(f"{mode}: --{fg} on --{bg} is {r:.2f}:1 (needs 4.5)")
    return out


if __name__ == "__main__":
    t = load()
    for n in t["names"]:
        print(f"--{n:<10} {str(t['light'][n]):<8} {str(t['dark'][n]):<8} {t['description'][n]}")
    for p in contrast_problems(t) or ["contrast: every text pair reaches 4.5:1 in both modes"]:
        print(p)
