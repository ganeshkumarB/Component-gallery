"""Reduced motion for looks that bring no rule of their own.

A look that fades, slides or grows should stop when the reader asks for less motion. Applied to each style's CSS when it
is built, next to --rounding, depth, motion and forced colours, so the copied code carries it too. Only looks that move
and have no `prefers-reduced-motion` rule are touched (a hand-written block always wins): every selector that sets a
transition or an animation gets `transition: none` or `animation: none`, under the same selector, so nothing else on the
page is reached. The end state is the same; it just arrives at once.

A look whose movement carries meaning (a ring or fill that shows how long to hold) writes its own rule and keeps it."""
import re

from forced import _split

RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
SETS = {p: re.compile(rf"(?<![\w-]){p}(?:-[a-z]+)?\s*:\s*(?!none\b)[^;}}]") for p in ("transition", "animation")}


def apply(css):
    if not css or "prefers-reduced-motion" in css:
        return css
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    plain = re.sub(r"@(?:-webkit-)?keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*\s*\}", "", plain)
    out = []
    for prop, sets in SETS.items():
        sels = []
        for sel, body in RULE.findall(plain):
            if sets.search(body):
                sels += [s for s in _split(sel.strip()) if s not in sels and not s.startswith("@")]
        if sels:
            out.append(f"{', '.join(sels)} {{ {prop}: none; }}")
    return css.rstrip() + "\n@media (prefers-reduced-motion: reduce) { " + " ".join(out) + " }" if out else css
