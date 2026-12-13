"""Popups, dialogs and folds open and close smoothly instead of snapping.

Applied to each style's CSS when it is built (next to --rounding and the theme's edge), so copied code carries it.
A part qualifies when the look hides it with `X[hidden] { display: none; }` and places it with position: absolute or
fixed, which is what a popup is; parts that swap in place (a view and its editor, a message) are left alone, since
fading those would show both at once. Each popup gets, only without reduced motion:
  X { transition: opacity, scale, display (allow-discrete) }      the close fades out before display: none lands
  X[hidden] { opacity: 0; scale: .97; }
  @starting-style { X:not([hidden]) { opacity: 0; scale: .97; } }  the open starts from there
Dialogs (a part hidden by `X:not([open]) { display: none; }` that has a ::backdrop) fade and settle the same way, their
backdrop fading with them; drawers slide in from the side instead of growing. Folds (a <details> part the look styles
by [open]) grow and shrink their content with ::details-content and interpolate-size.
Browsers without @starting-style, discrete transitions or ::details-content simply open and close at once, as before."""
import re

HIDE = re.compile(r"([^{}]+?)\{\s*display:\s*none;?\s*\}")
RULE = re.compile(r"([^{}@]+)\{([^{}]*)\}")
MARK = "/* popups open and close smoothly */"


def _popups(css):
    placed = set()
    for sel, body in RULE.findall(css):
        if re.search(r"position:\s*(absolute|fixed)", body):
            for s in sel.split(","):
                placed.add(s.strip())
    out = []
    for m in HIDE.finditer(css):
        for s in m.group(1).split(","):
            s = s.strip()
            if not s.endswith("[hidden]"):
                continue
            base = s[: -len("[hidden]")].strip()
            if base and base in placed and base not in out:
                out.append(base)
    return out


SHUT = re.compile(r"([^{}]+?):not\(\[open\]\)\s*\{\s*display:\s*none;?\s*\}")
OPEN = re.compile(r"(\.[a-z0-9_-]+)(?:\[open\]|:not\(\[open\]\))")
EASE = "cubic-bezier(.2, .8, .2, 1)"


def _dialogs(css):
    out = []
    for m in SHUT.finditer(css):
        x = m.group(1).strip()
        root = re.match(r"\.[a-z0-9_-]+", x)
        if root and root.group(0) + "::backdrop" in css and x not in out:
            out.append(x)
    return out


def _folds(css, dialogs):
    taken = {re.match(r"\.[a-z0-9_-]+", d).group(0) for d in dialogs}
    out = []
    for x in OPEN.findall(css):
        if x not in taken and x + "::backdrop" not in css and re.search(r"__(item|fold|section|run)$", x) and x not in out:
            out.append(x)
    return out


def apply(css):
    if not css or MARK in css or ("[hidden]" not in css and "[open]" not in css):
        return css
    pops, dlgs = _popups(css), _dialogs(css)
    folds = _folds(css, dlgs)
    if not (pops or dlgs or folds):
        return css
    rules = []
    for p in pops:
        rules.append(f"  {p} {{ transition: opacity .14s ease, scale .16s cubic-bezier(.2, .8, .2, 1), display .16s allow-discrete; transform-origin: top; }}")
        rules.append(f"  {p}[hidden] {{ opacity: 0; scale: .97; }}")
        rules.append(f"  @starting-style {{ {p}:not([hidden]) {{ opacity: 0; scale: .97; }} }}")
    for d in dlgs:
        away = "translate: 24px 0" if "drawer" in d else "scale: .97; translate: 0 6px"
        rules.append(f"  {d} {{ transition: opacity .18s ease, scale .22s {EASE}, translate .26s {EASE}, display .26s allow-discrete, overlay .26s allow-discrete; }}")
        rules.append(f"  {d}:not([open]) {{ opacity: 0; {away}; }}")
        rules.append(f"  @starting-style {{ {d}[open] {{ opacity: 0; {away}; }} }}")
        rules.append(f"  {d}::backdrop {{ transition: opacity .2s ease, display .26s allow-discrete, overlay .26s allow-discrete; }}")
        rules.append(f"  {d}:not([open])::backdrop {{ opacity: 0; }}")
        rules.append(f"  @starting-style {{ {d}[open]::backdrop {{ opacity: 0; }} }}")
    for f in folds:
        rules.append(f"  {f} {{ interpolate-size: allow-keywords; }}")
        rules.append(f"  {f}::details-content {{ block-size: 0; overflow: clip; transition: block-size .24s {EASE}, content-visibility .24s allow-discrete; }}")
        rules.append(f"  {f}[open]::details-content {{ block-size: auto; }}")
    return css.rstrip() + "\n" + MARK + "\n@media (prefers-reduced-motion: no-preference) {\n" + "\n".join(rules) + "\n}"


if __name__ == "__main__":
    print(apply(".m__menu { position: absolute; top: 100%; }\n.m__menu[hidden] { display: none; }\n.m__view[hidden] { display: none; }"))
