"""--edge and --lift: two theme tokens for how surfaces sit on the page (the Crisp and Soft depth themes).

Applied to each style's CSS when it is built, next to --rounding, so the copied code carries it too. Only the
standard quiet edge, a 1px --line border on every side, is touched:
  border: 1px solid var(--line, #e5e7eb)   ->  border: 1px solid var(--edge, var(--line, #e5e7eb))
and the same rule gets the lift as its first shadow layer:
  (no box-shadow)          ->  box-shadow: var(--lift, 0 0 #0000)
  box-shadow: 0 4px 12px … ->  box-shadow: var(--lift, 0 0 #0000), 0 4px 12px …
Both fall back to what the look draws today, so nothing changes until a theme sets them. Field and checkbox edges
drawn with a 1px or 1.5px --muted border keep their colour on purpose (the 3:1 a control's boundary needs, in
every theme) and only gain the lift. Quiet-edged surfaces also get backdrop-filter: var(--blur, none), for the
Glass theme. box-shadow: none becomes the lift alone. Dividers (one side only) and spinners (2px and up) are left alone."""
import re

EDGE = "border: 1px solid var(--line, #e5e7eb)"
NEW = "border: 1px solid var(--edge, var(--line, #e5e7eb))"
LIFT = "var(--lift, 0 0 #0000)"
BLUR = "var(--blur, none)"
BODY = re.compile(r"\{([^{}]*)\}")
SHADOW = re.compile(r"(?<![\w-])box-shadow(\s*:\s*)([^;}]+)")


# control edges: they keep their colour (the 3:1 boundary) and only gain the lift
KEEP = ("border: 1px solid var(--muted, #666e7b)", "border: 1.5px solid var(--muted, #666e7b)")


def _body(m):
    b = m.group(1)
    if "--lift" in b or not (EDGE in b or any(k in b for k in KEEP)):
        return m.group(0)
    b = b.replace(EDGE, NEW)
    if EDGE in m.group(1) and "backdrop-filter" not in b:  # Glass: surfaces blur what's behind them, none until a theme sets --blur
        t = b.rstrip(); b = t + ("" if t.endswith(";") else ";") + " backdrop-filter: " + BLUR + "; "
    s = SHADOW.search(b)
    if s:
        v = s.group(2).strip()
        if v.startswith("none"):  # "no shadow" becomes "only the lift", which is none until a theme sets it
            b = b[:s.start(2)] + s.group(2).replace("none", LIFT, 1) + b[s.end(2):]
        elif "var(--lift" not in v:
            b = b[:s.start(2)] + s.group(2).replace(v, LIFT + ", " + v, 1) + b[s.end(2):]
    else:
        t = b.rstrip()
        sep = "" if t.endswith(";") or not t.strip() else ";"
        b = t + sep + " box-shadow: " + LIFT + "; "
    return "{" + b + "}"


def apply(css):
    if not css or not (EDGE in css or any(k in css for k in KEEP)):
        return css
    return BODY.sub(_body, css)


if __name__ == "__main__":
    for s in [".a { border: 1px solid var(--line, #e5e7eb); background: #fff }",
              ".a{border: 1px solid var(--line, #e5e7eb); box-shadow: 0 4px 12px rgb(0 0 0 / .1);}",
              ".a { border: 1px solid var(--line, #e5e7eb); box-shadow: none; }",
              "@media (min-width: 1px) { .a { border: 1px solid var(--line, #e5e7eb) } }",
              ".a { border-bottom: 1px solid var(--line, #e5e7eb); }"]:
        print(apply(s))
