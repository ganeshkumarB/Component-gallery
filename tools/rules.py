"""Audit rules R1–R11: static checks on each style's *shipped* HTML and CSS (after behaviour, rounding, depth and motion).

Added by the 0.24.3 audit (Phase 2 plan, Step 0). Each rule starts as a warning and becomes an error in the commit that
fixes its last violation: flip its entry in LEVEL. The rules are heuristics, tuned so that every case the audit found
is caught; the rendered checks in tools/sweep/ are the acceptance test, these only stop the same mistake coming back.

  R1  a fixed fill (hex, rgb, a named colour, or light-dark() whose light value is a literal) under theme ink, in the
      same rule or through the look's --_fill / --_sel / --_bg-style custom properties next to --_fg: var(--fg).
      Theme ink is a token, or a look variable set from one (a look that sets --_fg to a literal has its own ink).
      A fill variable counts only where it is painted behind text, unless a rule for that element and state (or a
      less specific one) gives it a fixed ink
  R2  a look styles a state (:checked, aria-selected/pressed/checked/current) but has no forced-colors rule
  R3  focus drawn only with box-shadow, an invalid state that also sets box-shadow, and no rule for both at once
  R4  a CSS-wide keyword (inherit, initial, unset, revert) inside a shorthand: the browser drops the declaration
  R5  a tooltip or popover bubble with pointer-events: none (the pointer can't move onto it, WCAG 1.4.13)
  R6  a fixed width of 320px or more without a max-width in the same rule (reflow at 320px, WCAG 1.4.10)
  R7  physical left/right properties in a hand-built look (right-to-left)
  R8  a transition over 250ms on an element that has a :hover rule
  R9  shipped CSS over 80 non-blank lines (SCHEMA's absolute maximum)
  R10 a <form method="get"> around a password or one-time-code field (the secret ends up in the URL)
  R11 a dialog whose root sets position: relative and whose :modal rule does not set position: fixed again: it opens in
      the page, not on the screen, and a scrolled page jumps to the top
"""
import re

LEVEL = {f"R{i}": "warn" for i in range(1, 12)}
LEVEL["R11"] = "error"  # 0.54.0: every drawer, modal and palette is fixed
LEVEL["R10"] = "error"  # FG-01 fixed its one violation
LEVEL["R1"] = "error"  # FG-02 fixed the last fixed fill under theme ink
LEVEL["R4"] = "error"  # FG-12 rewrote the last font shorthand with inherit
LEVEL["R3"] = "error"  # FG-10: every invalid field keeps a visible focus ring
LEVEL["R2"] = "error"  # FG-09: tools/forced.py gives every look without a rule one; the forced-state behaviour case checks it shows
LEVEL["R5"] = "error"  # FG-13: every tooltip bubble is reachable (bridge, no pointer-events: none)
LEVEL["R9"] = "error"  # FG-25: the last 9 looks over 80 lines were trimmed by grouping identical base rules
LEVEL["R6"] = "error"  # FG-17: every fixed width of 320px or more gives way (max-width: 100%)

TITLE = {
    "R1": "fixed light fill under theme ink",
    "R2": "state styled without a forced-colors rule",
    "R3": "focus ring lost in the invalid state",
    "R4": "CSS-wide keyword inside a shorthand",
    "R5": "tooltip bubble the pointer can't reach",
    "R6": "fixed width of 320px or more without max-width",
    "R7": "physical left/right in a hand-built look",
    "R8": "hover transition over 250ms",
    "R9": "shipped CSS over 80 lines",
    "R10": "secret field in a GET form",
    "R11": "a modal dialog that is not fixed to the screen",
}

NAMED = r"(?:white|black|yellow|gold|ivory|cream|beige|linen|snow|wheat|khaki|orange|red|blue|navy|pink|lime|cyan|aqua|silver|gray|grey)"
LITERAL = rf"(?:#[0-9a-fA-F]{{3,8}}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|{NAMED}\b)"
INK = r"var\(\s*--(?:fg|muted|_fg|_ink|_text)\b"
SHORTHANDS = ("font", "background", "border", "margin", "padding", "transition", "animation", "inset", "outline",
              "border-top", "border-right", "border-bottom", "border-left", "grid", "flex", "gap", "list-style")
STATE = re.compile(r':checked|:indeterminate|aria-(?:selected|pressed)="true"|aria-checked="(?:true|mixed)"|aria-current')
INVALID = re.compile(r'aria-invalid="true"|:user-invalid|:invalid|--error\b|is-error|data-state="error"|--err\b')
PHYSICAL = re.compile(r"(?<![\w-])(?:margin-left|margin-right|padding-left|padding-right|border-left|border-right|left|right)\s*:"
                      r"|text-align:\s*(?:left|right)\b|float:\s*(?:left|right)\b")


def strip(css):
    return re.sub(r"/\*.*?\*/", "", css or "", flags=re.S)


def blocks(css):
    """[(selector, body)] for every innermost rule; at-rule wrappers are prefixed to the selector."""
    out, stack, buf = [], [], ""
    for ch in strip(css):
        if ch == "{":
            stack.append(" ".join(buf.split())); buf = ""
        elif ch == "}":
            if stack:
                sel = stack.pop()
                body = buf.strip()
                if body and ":" in body:
                    out.append((" ".join(stack + [sel]), body))
            buf = ""
        else:
            buf += ch
    return out


def decls(body):
    """{property: value} (last wins) for one rule body."""
    d = {}
    for part in re.split(r";(?![^(]*\))", body):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip().lower()] = v.strip()
    return d


def _fixed_fill(v):
    if not v or v.startswith("var("):
        return False
    m = re.match(r"light-dark\((.*)\)$", v)
    if m:  # without color-scheme: dark on the host, light-dark() resolves to its first (light) value
        args = re.split(r",(?![^(]*\))", m.group(1))
        return len(args) == 2 and bool(re.fullmatch(LITERAL, args[0].strip()))
    return bool(re.match(LITERAL, v)) and "gradient" not in v


def _ms(t):
    return float(t[:-2]) if t.endswith("ms") else float(t[:-1]) * 1000


def _split(sel):
    """Split a selector list on top-level commas (commas inside :has() and :is() stay)."""
    out, depth, cur = [], 0, ""
    for ch in sel:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def look(slug, sid, html, css, hand_built):
    """{rule: detail} for one shipped style."""
    found = {}
    bl = blocks(css)
    raw = strip(css)
    # R1
    defs, own = {}, {}
    for sel, body in bl:
        for k, v in decls(body).items():
            if k.startswith("--"):
                defs.setdefault(k, []).append(v)
                if re.fullmatch(r"\.[\w-]+", sel.strip()):  # set on the look's root: the last one wins
                    own[k] = v

    def theme(ink, seen=()):
        """The ink follows the page's tokens: a token, or a look variable set from one (a look that sets --_fg to a
        literal, like the Dark looks, has its own fixed ink)."""
        m = re.search(r"var\(\s*(--[\w-]+)", ink or "")
        if not m or not re.match(INK, m.group(0)):
            return False
        name = m.group(1)
        if name not in defs or name in seen:
            return name not in defs
        if name in own:
            return theme(own[name], seen + (name,))
        return any(theme(v, seen + (name,)) for v in defs[name])

    def has_text(u):
        """Some element with the selector's last class holds text in the look's HTML (unknown: assume it does)."""
        cls = re.findall(r"\.([\w-]+)", u)
        if not cls:
            return True
        tags = [m.end() for m in re.finditer(r'class="[^"]*(?<![\w-])' + re.escape(cls[-1]) + r'(?![\w-])[^"]*"[^>]*>', html)]
        return not tags or any(re.sub(r"<[^>]+>", "", html[e:html.find("</", e)]).strip() for e in tags)

    def fixed(v, seen=()):
        """A literal colour, or a look variable set to one on the root (--_cur: #111111)."""
        if re.match(LITERAL, v or ""):
            return True
        m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)", (v or "").strip())
        return bool(m) and m.group(1) in own and m.group(1) not in seen and fixed(own[m.group(1)], seen + (m.group(1),))

    STATEBITS = re.compile(r":(?:hover|active|checked|focus-visible|focus-within|focus|indeterminate)|\[[^\]]+\]")

    def inked(u):
        """A rule with a fixed ink covers this use of the fill: same element class and the same state bits."""
        cls = re.findall(r"\.([\w-]+)", u)
        bits = set(STATEBITS.findall(u))
        for sel, body in bl:
            d = decls(body)
            if not any(k in d and fixed(d[k]) for k in ("color", "--_fg", "--_ink", "--_text")):
                continue
            for v in _split(sel):
                if cls and cls[-1] in re.findall(r"\.([\w-]+)", v) and set(STATEBITS.findall(v)) <= bits:
                    return True
        return False

    for sel, body in bl:
        d = decls(body)
        bg = d.get("background-color") or d.get("background")
        ink = d.get("color", "")
        if _fixed_fill(bg) and theme(ink):
            found.setdefault("R1", f"{sel[:60]} {{ background: {bg[:40]}; color: {ink[:30]} }}")
        fills = {k: v for k, v in d.items() if re.fullmatch(r"--_\w*(?:bg|sel|selhover|hover|press|fill|paper|panel|surface|card|mark|hi)", k) and _fixed_fill(v)}
        if not fills or not (theme(d.get("--_fg", "")) or theme(d.get("--_ink", ""))):
            continue
        for k, v in fills.items():  # where the fill is painted, text on it must get a fixed ink
            for usel, ubody in bl:
                ud = decls(ubody)
                if not any(re.search(r"var\(\s*" + re.escape(k) + r"\b", ud.get(p, "")) for p in ("background", "background-color")):
                    continue
                for u in _split(usel):
                    if has_text(u) and not inked(u):
                        found.setdefault("R1", f"{u[:60]} {{ background: var({k}) = {v[:20]} under theme ink }}")
    # R2
    if STATE.search(raw) and "forced-colors" not in raw:
        found["R2"] = STATE.search(raw).group(0)
    # R3
    focus_shadow = any(":focus" in s and "box-shadow" in b and not re.search(r"outline:\s*(?!none|0\b)\S", b) for s, b in bl)
    invalid_shadow = any(INVALID.search(s) and "box-shadow" in b for s, b in bl)
    plain = {decls(b).get("box-shadow") for s, b in bl if INVALID.search(s) and ":focus" not in s}
    both = [decls(b) for s, b in bl if INVALID.search(s) and ":focus" in s]
    drawn = any(re.search(r"^(?!none|0\b)\S", d.get("outline", "")) or (d.get("box-shadow") and d["box-shadow"] not in plain) for d in both)
    if focus_shadow and invalid_shadow and not drawn:
        found["R3"] = "invalid + focus draws nothing beyond the invalid state" if both else "no rule for invalid + focus"
    # R4
    for sel, body in bl:
        for k, v in decls(body).items():
            if k in SHORTHANDS and len(v.split()) > 1 and re.search(r"(?<![\w-])(?:inherit|initial|unset|revert)(?![\w-])", v):
                found.setdefault("R4", f"{sel[:50]} {{ {k}: {v[:40]} }}")
    # R5
    tipish = slug == "tooltip" or 'role="tooltip"' in html
    if tipish:
        for sel, body in bl:
            if re.search(r"bubble|__tip\b|tooltip|popover", sel) and re.search(r"pointer-events:\s*none", body):
                found.setdefault("R5", sel[:60])
    # R6
    for sel, body in bl:
        d = decls(body)
        for k in ("width",):  # min-width is left alone: tables keep one inside their own scroll wrapper on purpose
            m = re.fullmatch(r"(\d+)px", d.get(k, ""))
            if m and int(m.group(1)) >= 320 and "max-width" not in d:
                found.setdefault("R6", f"{sel[:50]} {{ {k}: {d[k]} }}")
    # R7
    if hand_built:
        m = PHYSICAL.search(raw)
        if m:
            found["R7"] = m.group(0).rstrip(":").strip()
    # R8
    hovered = {s.split(":hover")[0].strip() for sel, _ in bl for s in sel.split(",") if ":hover" in s}
    for sel, body in bl:
        t = decls(body).get("transition", "")
        if not t:
            continue
        slow = [x for x in re.findall(r"(?<![\w.-])(\d*\.?\d+m?s)\b", t) if _ms(x) > 250]
        if slow and any(s.strip() in hovered for s in sel.split(",")):
            found.setdefault("R8", f"{sel[:50]} {slow[0]}")
    # R9
    n = len([ln for ln in (css or "").splitlines() if ln.strip()])
    if n > 80:
        found["R9"] = f"{n} lines"
    # R10
    for form in re.findall(r"<form\b[^>]*>.*?</form>", html or "", flags=re.S | re.I):
        if re.search(r'method="get"', form, re.I) and re.search(r'type="password"|one-time-code', form):
            found["R10"] = "form method=get"
    # R11
    for sel, body in bl:
        root = sel.strip()
        if decls(body).get("position") == "relative" and re.fullmatch(r"\.[\w-]+", root):
            own = [decls(b).get("position") for s, b in bl if s.strip() == root + ":modal"]
            if own and "fixed" not in own:
                found["R11"] = root
    return found


def report(slug, shipped, model_ids):
    """(errors, warnings): one line per rule with the looks it fires on."""
    hits = {}
    for s in shipped:
        for rule, detail in look(slug, s["id"], s.get("html", ""), s.get("css", ""), s["id"] not in model_ids).items():
            hits.setdefault(rule, []).append((s["id"], detail))
    errors, warnings = [], []
    for rule in sorted(hits, key=lambda r: int(r[1:])):
        items = hits[rule]
        names = ", ".join(i for i, _ in items[:8]) + (f" +{len(items) - 8}" if len(items) > 8 else "")
        line = f"{rule} {TITLE[rule]}: {len(items)} look(s): {names}"
        (errors if LEVEL[rule] == "error" else warnings).append(line)
    return errors, warnings, hits
