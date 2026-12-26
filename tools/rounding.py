"""--rounding: one token for how round every look's corners are (0 sharp, 1 as drawn, 1.5 round).

Applied to each style's CSS when it is built, so the copied code carries it too:
  border-radius: 8px          ->  border-radius: calc(8px * var(--rounding, 1))
  --_r: 6px  (radius helpers) ->  --_r: calc(6px * var(--rounding, 1))
Pills (100px and up), circles (%), 0 and values already using var() or calc() are left alone,
so a pill stays a pill and an avatar stays a circle at any setting."""
import re

import calm
import depth
import forced
import motion

DECL = re.compile(r"(?P<prop>(?<![\w-])(?:[a-z-]*radius|--_(?:r|fr|tr|rowr|rc|cr)))(?P<sep>\s*:\s*)(?P<val>[^;{}]+)(?=;|})")
PX = re.compile(r"(?<![\w.(-])(\d*\.?\d+)px\b")


def _val(v):
    if "var(" in v or "calc(" in v or "{" in v:
        return v
    def one(m):
        n = float(m.group(1))
        return m.group(0) if n < 1 or n >= 100 else f"calc({m.group(0)} * var(--rounding, 1))"
    return PX.sub(one, v)


def apply(css):
    """Corners, then the theme's edge and lift (tools/depth.py), smooth popups (tools/motion.py) and forced colours
    and reduced motion for looks without a rule of their own (tools/forced.py, tools/calm.py): every place that builds a style's CSS calls this."""
    if css and "--rounding" not in css:
        css = DECL.sub(lambda m: m.group("prop") + m.group("sep") + _val(m.group("val")), css)
    return calm.apply(forced.apply(motion.apply(depth.apply(css))))


if __name__ == "__main__":
    for s in ["a{border-radius: 8px}", "a { border-radius: 8px 8px 0 0; }", "a{border-radius:999px;border-top-left-radius: 4px !important}",
              "a{--_r: 6px; border-radius: var(--_r)}", "a{border-radius: 50%}", "a{--_r: 999px}", "a{border-radius:calc(4px + 2px)}"]:
        print(apply(s))
