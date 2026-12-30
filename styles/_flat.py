"""flat(css): write out selector lists that stand inside brackets, so every selector in a copied style reads on its own
and starts with the style's class. ".c:is([a], [b]) .c__x" becomes ".c[a] .c__x, .c[b] .c__x"; ":not(a, b)" becomes
":not(a):not(b)". Lists of the style's own classes (":is(.c__a, .c__b)") stay as they are. Used by the models whose
rules are built from states; the browser sees the same rules either way."""
import re


def _split(s):
    """At the commas that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += (ch in "([") - (ch in ")]")
        if ch == "," and not depth:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()]


def _one(sel):
    for m in re.finditer(r":(is|not)\(", sel):
        depth, i = 1, m.end()
        while depth:
            depth += (sel[i] == "(") - (sel[i] == ")")
            i += 1
        args = _split(sel[m.end():i - 1])
        if len(args) < 2 or (m[1] == "is" and all(a.startswith(".") for a in args)):
            continue
        a, b = sel[:m.start()], sel[i:]
        if m[1] == "not":
            return _one(a + "".join(f":not({x})" for x in args) + b)
        return [y for x in args for y in _one((a + x if a.strip() else x) + b)]
    return [sel]


def flat(css):
    def fix(m):
        sel = m[2]
        if sel.lstrip().startswith("@") or "," not in sel:
            return m[0]
        return m[1] + ", ".join(y for x in _split(sel.strip()) for y in _one(x)) + " {"
    return re.sub(r"(^|[{}]\s*)([^{}@;]+?)\s*\{", fix, css, flags=re.M)
