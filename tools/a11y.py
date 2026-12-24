"""The three accessibility marks on a style's card: keyboard, forced colours, reduced motion.

A mark is drawn only when the check applies to the style and the style passes it. A style the check doesn't apply to
(a badge has nothing to focus, a still style has no motion to reduce) gets no mark, and neither does one that fails.
These are static checks on the HTML and CSS the gallery ships, the same text tools/rules.py reads. They don't replace
the rendered sweeps (tools/sweep/) or a test with a screen reader, and the Accessibility page says so.

  keyboard        the markup has something that takes focus, and the CSS draws focus (:focus-visible or :focus-within)
  forced colours  the CSS styles a state (checked, selected, pressed, current...) and has a forced-colors rule for it
  reduced motion  the CSS moves (a transition or an animation) and has a prefers-reduced-motion rule
"""
import re

FOCUSABLE = re.compile(r'<(?:button|select|textarea|summary|a\s[^>]*\bhref|input(?![^>]*type="hidden"))|tabindex="0"|contenteditable', re.I)
STATE = re.compile(r':checked|:indeterminate|\[aria-(?:selected|pressed|checked|current|expanded)|\[open\]|:user-invalid|:invalid', re.I)
MOTION = re.compile(r'(?<![-\w])(?:transition|animation)(?:-(?:name|duration|property))?\s*:\s*(?!\s*(?:none|0s)\s*[;}])', re.I)

MARKS = [  # (key, icon, short name, what the mark says)
    ("kb", "a-kb", "Keyboard", "Keyboard: every control takes focus and shows it"),
    ("hc", "a-hc", "Forced colours", "Forced colours: its states stay visible in Windows high contrast"),
    ("rm", "a-rm", "Reduced motion", "Reduced motion: it stops moving when the reader asks for less motion"),
]


def checks(html, css):
    """{"kb": True/False/None, "hc": ..., "rm": ...}: None when the check doesn't apply to this style."""
    out = dict(kb=None, hc=None, rm=None)
    if FOCUSABLE.search(html or ""):
        out["kb"] = ":focus-visible" in css or ":focus-within" in css
    if STATE.search(css or ""):
        out["hc"] = "forced-colors" in css
    if MOTION.search(css or ""):
        out["rm"] = "prefers-reduced-motion" in css
    return out


def passed(html, css):
    """The marks to draw, in MARKS order."""
    c = checks(html, css)
    return [m for m in MARKS if c[m[0]]]


def totals(comps):
    """For the Accessibility page: per mark, how many styles it applies to and how many pass."""
    t = {k: [0, 0] for k, *_ in MARKS}
    for c in comps:
        for s in c["styles"]:
            for k, v in checks(s["html"], s["css"]).items():
                if v is not None:
                    t[k][0] += 1
                    t[k][1] += bool(v)
    return t
