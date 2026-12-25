"""Reduced motion for looks that bring no rule of their own.

A look that fades, slides or grows should stop when the reader asks for less motion. Applied to each style's CSS when it
is built, next to --rounding, depth, motion and forced colours, so the copied code carries it too. In a look that moves
and has no `prefers-reduced-motion` rule, every selector that sets a
transition or an animation gets `transition: none` or `animation: none`, under the same selector, so nothing else on the
page is reached. The end state is the same; it just arrives at once.

A look with a rule of its own decides what stops, and a movement that carries meaning (a ring or fill that shows how long
to hold) is left out of it and stays. Only a part it does stop is stopped in its other states too (see apply)."""
import re

from forced import _split

RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
SETS = {p: re.compile(rf"(?<![\w-]){p}(?:-[a-z]+)?\s*:\s*(?!none\b)[^;}}]") for p in ("transition", "animation")}


def _what(sel):
    """What a selector draws: its last compound without states, so `.x__input:checked + .x__box .x__path` is `.x__path`."""
    last = re.split(r"(?:\s*[>~+]\s*|\s+)(?![^()]*\))", sel.strip())[-1]
    return re.sub(r"(?<!:):(?!:)[\w-]+(\([^()]*(?:\([^()]*\)[^()]*)*\))?", "", last)


def _movers(plain, prop):
    out = []
    for sel, body in RULE.findall(plain):
        if SETS[prop].search(body):
            out += [s for s in _split(sel.strip()) if s not in out and not s.startswith("@")]
    return out


def apply(css):
    if not css:
        return css
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    plain = re.sub(r"@(?:-webkit-)?keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*\s*\}", "", plain)
    if "prefers-reduced-motion" not in css:
        rules = {prop: _movers(plain, prop) for prop in SETS}
    else:
        # The look says what must stop; the same part's transition in another state (`:checked + .x__box`) can be more
        # specific and win. Those selectors are stopped too, and nothing the look left out.
        own = " ".join(re.findall(r"@media[^{]*prefers-reduced-motion:\s*reduce[^{]*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", plain))
        stopped = [s for sel, body in RULE.findall(own) if re.search(r"(?<![\w-])transition\s*:\s*none", body) for s in _split(sel.strip())]
        parts = {_what(s) for s in stopped} - {""}  # "" is an :is() list: the look names its parts there itself
        rules = {"transition": [s for s in _movers(plain, "transition") if s not in stopped and _what(s) in parts and s != _what(s)]}
    out = []
    for prop, sels in rules.items():
        # a browser drops a whole list that holds another browser's ::-webkit- or ::-moz- part, so those stand alone
        lists = [", ".join(s for s in sels if "::-" not in s), *(s for s in sels if "::-" in s)]
        out += [f"{one} {{ {prop}: none; }}" for one in lists if one]
    return css.rstrip() + "\n@media (prefers-reduced-motion: reduce) { " + " ".join(out) + " }" if out else css
