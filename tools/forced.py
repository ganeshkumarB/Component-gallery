"""Forced colours (Windows high contrast) for looks that bring no rule of their own.

Forced colours drop box-shadows and repaint backgrounds and text in system colours, so a look that shows its selected
tab with a tinted fill, or its focus with a box-shadow ring, shows nothing in high contrast. Applied to each style's CSS
when it is built, next to --rounding, depth and motion, so the copied code carries it too. Only looks with no
`forced-colors` rule of their own are touched (a hand-written block always wins); the block added is scoped to the
look's BEM block, so it never reaches the page or another look:

  @media (forced-colors: active) {
    <block> :is(checked input, aria-selected / pressed / checked / mixed / current item)  ->  outline: 2px solid Highlight
    <block> input:checked + *       (the span or label that draws a hidden input)          ->  outline: 2px solid Highlight
    X:has(:checked) the look already styles (a chip around its radio)                      ->  outline: 2px solid Highlight
    <block> :focus-visible, input:focus-visible + *                                       ->  outline: 2px solid Highlight
  }

A switch (input + __track, thumb as __thumb or __track::after) is drawn in system colours like the toggle model's.
Borders need nothing: forced colours already paint them CanvasText. A look whose state needs more (a colour swatch, a
dot on a pseudo-element) adds its own forced-colors rule: marked /* + forced.py */ it is added to, otherwise it
replaces this transform for that look."""
import re

FIRST = re.compile(r"\.([a-zA-Z][\w-]*)")
STATE = ('input:checked, [aria-selected="true"], [aria-pressed="true"], [aria-checked="true"], [aria-checked="mixed"], '
         '[aria-current]:not([aria-current="false"])')


HAS_CHECKED = re.compile(r":has\(\s*>?\s*[^\s(),>+~]*:checked\s*\)")


def _split(sel):
    out, depth, cur = [], 0, ""
    for ch in sel:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and not depth:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def drawn_on_parent(css, b=None):
    """Selectors where the look draws a checked state on the element around the input (label.chip:has(:checked)):
    the last compound carries the :has(), so the same element gets the outline. Not the look's own root, and not a
    pseudo-element."""
    found = []
    for sel in re.findall(r"([^{}@]+)\{", css):
        for one in _split(sel):
            last = re.split(r"(?:\s*[>~+]\s*|\s+)(?![^()]*\))", one.strip())[-1]
            # the :has() must hold one checked control (label:has(:checked), .chip:has(> .x__input:checked)), not a
            # descendant path that only positions something, never inside :not(), and no hover / active / focus
            if (HAS_CHECKED.search(last) and ":not(:has(" not in last and not re.search(r":(hover|active|focus)|::", last)
                    and not (b and last.startswith(f".{b}:")) and one not in found):
                found.append(one)
    return found


def block(css):
    m = FIRST.search(css or "")
    return m.group(1).split("__")[0] if m else None


def switch(css, b):
    """A switch drawn as input + track (+ thumb): forced colours drop its fills, so on or off the whole control can
    vanish. Draw it the way the toggle model does: ButtonText track edge and thumb; Highlight track and HighlightText
    thumb when on. A track pseudo-element that isn't the thumb (a sliding fill) is hidden."""
    on = f".{b}__input:checked + .{b}__track"
    if on not in css:
        return ""
    el = f".{b}__thumb" in css
    thumb, on_thumb = (f".{b}__thumb", f"{on} .{b}__thumb") if el else (f".{b}__track::after", f"{on}::after")
    hide = f".{b}__track::before, .{b}__track::after" if el else f".{b}__track::before"
    return (f" .{b}__track {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; box-shadow: inset 0 0 0 1px ButtonText; }}"
            f" {thumb} {{ forced-color-adjust: none; background: ButtonText; box-shadow: none; }}"
            f" {on} {{ border-color: Highlight; background: Highlight; box-shadow: inset 0 0 0 1px Highlight; }}"
            f" {on_thumb} {{ background: HighlightText; box-shadow: none; }}"
            f" .{b}__input:disabled + .{b}__track {{ border-color: GrayText; box-shadow: inset 0 0 0 1px GrayText; }}"
            f" {hide} {{ display: none; }}")


def apply(css):
    # a hand-written block wins; one marked /* + forced.py */ only adds to what this transform writes
    if not css or ("forced-colors" in css and "+ forced.py" not in css):
        return css
    b = block(css)
    if not b:
        return css
    scope = f':is(.{b}, [class*="{b}__"])'
    within = f"{scope}:is({STATE}), {scope} :is({STATE})"
    drawn = ", ".join([f"{scope} input:checked + *"] + drawn_on_parent(css, b))
    focus = f"{scope}:focus-visible, {scope} :focus-visible, {scope} input:focus-visible + *"
    return (css.rstrip() + f"\n@media (forced-colors: active) {{ {within}, {drawn} {{ outline: 2px solid Highlight; outline-offset: -2px; }}"
            f" {focus} {{ outline: 2px solid Highlight; outline-offset: 2px; }}{switch(css, b)} }}\n")


if __name__ == "__main__":
    print(apply(".tabs-x { display: flex; } .tabs-x__tab[aria-selected=\"true\"] { background: #eef; }"))
    print(apply(".f { display: flex; } .f__chip:has(:checked) { background: #000; } .f:has(.f__in[value=a]:checked) .f__row { display: none; }"
                " .f:has(.f__d:nth-of-type(2) .f__in:checked) { --x: 1; } .f__d:not(:has(:checked)):hover { color: red; } .f__c:has(> .f__in:checked) { color: blue; }"))
    print(apply(".t { display: flex; } .t__input:checked + .t__track .t__thumb { translate: 20px 0; }"))
    print(apply(".a { color: red; } @media (forced-colors: active) { /* + forced.py */ .a__dot { background: Highlight; } }"))
    print(apply(".a { color: red; } @media (forced-colors: active) { .a { border: 1px solid } }"))
