"""Pagination, covered end to end: one anatomy, seven looks, two layouts, three sizes, every state and the
edge cases real product screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-pagination.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <nav class="pager-{look}[ --s|--l]" aria-label [dir]>
            [<p __range><b>41–50</b> of 118</p>]
            <ul __list role="list">
              [<li __item><a __link __link--first></a></li>]
              <li __item><a __link __link--prev href rel="prev"> __icon [__text] </a></li>
              <li __item><a __link href="?page=1" aria-label="Page 1">1</a></li>
              <li __item __item--gap aria-hidden="true"><span __gap>…</span></li>
              <li __item><a __link href="?page=5" aria-label="Page 5" aria-current="page">5</a></li>   (or __status: Page 5 of 12)
              ...  next, [last]
            </ul>
            [<label __per>Rows per page <select __select></select> <svg __caret></label>]
            [<form __jump method="get"><label __field>Go to page <input __input name="page"></label></form>]
          </nav>
Pages are links, so they work without JavaScript, open in a new tab and keep their place in history. The first
and last links are always shown and the window keeps seven slots, so the pager never changes width as people
move through it. An end that can't be followed (Previous on page 1) stays in place with aria-disabled="true".
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>', "prev": '<path d="m15 6-6 6 6 6"/>', "next": '<path d="m9 6 6 6-6 6"/>',
         "first": '<path d="m11 6-6 6 6 6M18 6l-6 6 6 6"/>', "last": '<path d="m13 6 6 6-6 6M6 6l6 6-6 6"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: cell size, cell radius, font size, gap between cells (px).
# rules: the look's own CSS, with {c} for its class and {L} for the guard that keeps hover off the current page and
# off ends that can't be followed.
LIVE = ':not([aria-current="page"]):not([aria-disabled="true"])'
LOOKS = [
    dict(id="classic", name="Classic", family="Numbered", geo=(32, 8, 14, 4), rules=[
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        '.{c}__link[aria-current="page"] { background: var(--fg, #111318); color: var(--bg, #fff); }'],
     note="The reference pager: 32px cells, the current page inverted in ink and bold, so it isn't told by colour alone."),
    dict(id="bordered", name="Bordered", family="Numbered", geo=(34, 0, 14, 0), rules=[
        ".{c}__list { border: 1px solid var(--line, #e5e7eb); border-radius: 10px; overflow: hidden; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__item + .{c}__item { border-inline-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__link:focus-visible { outline-offset: -2px; }",
        ".{c}__link:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #fff)); }",
        '.{c}__link[aria-current="page"] { background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }'],
     note="One outer border and hairlines between cells, like a button group. The current page is tinted and underlined inside its cell."),
    dict(id="soft", name="Soft tiles", family="Numbered", geo=(32, 10, 14, 6), rules=[
        ".{c}__link { background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 16%, var(--bg, #fff)); }",
        '.{c}__link[aria-current="page"] { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }'],
     note="Every cell is a tile, so the row reads as a set of targets; the current page takes the accent."),
    dict(id="pill", name="Pill track", family="Pill", geo=(28, 999, 13, 2), rules=[
        ".{c}__list { padding: 4px; border-radius: 999px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }",
        ".{c}__link:active{L} { background: color-mix(in srgb, var(--fg, #111318) 14%, transparent); }",
        '.{c}__link[aria-current="page"] { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }'],
     note="Round cells on a soft track. The track groups the pager when it sits among other toolbar controls."),
    dict(id="outline", name="Outline", family="Pill", geo=(32, 999, 13, 8), rules=[
        ".{c}__link { box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }",
        ".{c}__link:hover{L} { box-shadow: inset 0 0 0 1px var(--fg, #111318); }",
        ".{c}__link:active{L} { background: var(--bg-2, #f4f5f7); }",
        '.{c}__link[aria-current="page"] { background: var(--fg, #111318); color: var(--bg, #fff); box-shadow: none; }'],
     note="Separate outlined rounds with room between them; the current page is simply filled in ink."),
    dict(id="underline", name="Underline", family="Minimal", geo=(32, 4, 14, 2), rules=[
        ".{c}__link { color: var(--muted, #666e7b); }",
        ".{c}__link--prev, .{c}__link--next, .{c}__link--first, .{c}__link--last { color: var(--fg, #111318); }",
        ".{c}__link:hover{L} { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }",
        ".{c}__link:active{L} { color: var(--fg, #111318); background: var(--line, #e5e7eb); }",  # FG-34: full ink on the pressed tint
        '.{c}__link[aria-current="page"] { color: var(--fg, #111318); font-weight: 700; background: linear-gradient(currentColor, currentColor) center bottom 3px / 14px 2px no-repeat; }'],
     note="No boxes: numbers in muted ink, the current one bold with a short rule under it. For editorial pages and search results."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(34, 0, 12, 6), rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__link { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); font-weight: 700; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__link:hover{L} { background: #ffd23f; color: #111111; }",
        ".{c}__link:active{L} { transform: translate(3px, 3px); box-shadow: none; }",
        '.{c}__link[aria-current="page"] { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }',
        '.{c}__link[aria-disabled="true"] { box-shadow: none; }',
        ".{c}__link:focus-visible { outline-offset: 4px; }",
        ".{c}__gap { color: inherit; }",
        ".{c} :is(.{c}__select, .{c}__input) { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); }"],
     note="Its own cream boxes, 2px rules and a hard shadow that presses in. Loud on purpose, for campaigns and playful products."),
]
FAMILIES = ["Numbered", "Pill", "Minimal", "Playful"]


def look_css(L):
    c = f"pager-{L['id']}"
    h, r, fs, gap = L["geo"]
    A = f".{c}__link"
    lines = [
        f".{c} {{ --_h: {h}px; --_k: var(--density, 1); --_fk: 1; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; font-variant-numeric: tabular-nums; }}",
        f".{c}__list {{ display: flex; flex-wrap: wrap; align-items: center; gap: {gap}px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ display: flex; }}",
        f"{A} {{ display: inline-flex; align-items: center; justify-content: center; gap: 4px; box-sizing: border-box; min-width: calc(var(--_h) * var(--_k)); height: calc(var(--_h) * var(--_k)); padding: 0 calc(8px * var(--_k)); border-radius: {r}px; color: var(--fg, #111318); font-size: calc({fs}px * var(--_fk)); font-weight: 500; line-height: 1; text-decoration: none; white-space: nowrap; cursor: pointer; transition: background-color .12s, color .12s, box-shadow .12s; }}",
        f"{A}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f'{A}[aria-current="page"] {{ font-weight: 600; cursor: default; }}',
        f'{A}[aria-disabled="true"] {{ opacity: .4; cursor: not-allowed; }}',
        f".{c}__icon {{ flex: none; }}",
        f".{c}:dir(rtl) .{c}__icon {{ transform: scaleX(-1); }}",
        f".{c}__text {{ padding-inline: 2px; }}",
        f".{c}__gap {{ display: inline-grid; place-items: center; min-width: calc(var(--_h) * var(--_k) * .75); height: calc(var(--_h) * var(--_k)); color: var(--muted, #666e7b); font-size: calc({fs}px * var(--_fk)); }}",
        f".{c}__status {{ display: inline-flex; align-items: center; height: calc(var(--_h) * var(--_k)); padding: 0 calc(10px * var(--_k)); font-size: calc({fs}px * var(--_fk)); font-weight: 500; white-space: nowrap; }}",
        f".{c}__range {{ margin: 0; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; }}",
        f".{c}__range b {{ color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__per, .{c}__field {{ display: inline-flex; align-items: center; gap: 8px; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); white-space: nowrap; }}",
        f".{c}__jump {{ margin: 0; }}",
        f".{c}__select, .{c}__input {{ box-sizing: border-box; height: calc(32px * var(--_k)); padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); }}",
        f".{c}__input {{ width: calc(60px * var(--_k)); text-align: center; }}",
        f".{c}__per {{ position: relative; }} .{c}__select {{ appearance: none; padding-inline: 10px 28px; cursor: pointer; }} .{c}__caret {{ position: absolute; inset-inline-end: 8px; top: 50%; translate: 0 -50%; color: var(--muted, #666e7b); pointer-events: none; }}",
        f".{c}__select:focus-visible, .{c}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}",
        f".{c}__spinner {{ box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l {A} {{ min-width: max(44px, calc(var(--_h) * var(--_k))); height: max(44px, calc(var(--_h) * var(--_k))); }}",
    ]
    lines += [x.replace("{c}", c).replace("{L}", LIVE) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {A} {{ transition: none; }} .{c}__spinner {{ animation-duration: 2s; }} }}",
        f'@media (forced-colors: active) {{ {A}[aria-current="page"] {{ outline: 2px solid CanvasText; outline-offset: -2px; }} {A}:hover{LIVE} {{ outline: 1px solid Highlight; outline-offset: -1px; }} {A}:focus-visible {{ outline: 2px solid Highlight; }} {A}[aria-disabled="true"] {{ color: GrayText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(page=5, count=118, per=10, sep=",", aria="Pagination", prev="Previous", next="Next",
            prev_aria="Previous page", next_aria="Next page", first="First page", last="Last page",
            page_label="Page {n}", status="Page {p} of {t}", range_tpl="{r} of {n}", per_label="Rows per page",
            jump_label="Go to page", loading_text="Loading page {n}…")


def num(n, sep=","):
    return f"{n:,}".replace(",", sep)


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def window(page, total):
    """Seven slots at most, always the first and last page, so the pager keeps its width."""
    if total <= 7:
        return list(range(1, total + 1))
    if page <= 4:
        lo, hi = 2, 5
    elif page >= total - 3:
        lo, hi = total - 4, total - 1
    else:
        lo, hi = page - 1, page + 1
    out = [1]
    if lo > 2:
        out.append(0)
    out += list(range(lo, hi + 1))
    if hi < total - 1:
        out.append(0)
    out.append(total)
    return out


def _end(c, kind, target, ok, m):
    """First, Previous, Next or Last: a link, or an inert one (aria-disabled, no href) at the end of the range."""
    labelled = m.get("labels") and kind in ("prev", "next")
    a = [f'class="{c}__link {c}__link--{kind}"']
    a.append(f'href="?page={target}"' if ok else 'role="link" aria-disabled="true"')
    if ok and kind in ("prev", "next"):
        a.append(f'rel="{kind}"')
    if not labelled:
        a.append(f'aria-label="{_h.escape(m[kind + "_aria"] if kind in ("prev", "next") else m[kind])}"')
    inner = icon(kind, 16, f"{c}__icon")
    if labelled:
        text = f'<span class="{c}__text">{_h.escape(m[kind])}</span>'
        inner = inner + text if kind == "prev" else text + inner
    return f'    <li class="{c}__item"><a {" ".join(a)}>{inner}</a></li>'


def render(look, m, uid="pages"):
    """HTML for one look in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"pager-{look['id']}"
    per, count, sep = m["per"], m["count"], m["sep"]
    total = -(-count // per)
    page = total if m.get("at_end") else 1 if m.get("at_start") else m["page"]
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', f'aria-label="{_h.escape(m["aria"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<nav {" ".join(attrs)}>']
    if m.get("range"):
        r = num((page - 1) * per + 1, sep) + "–" + num(min(page * per, count), sep)
        before, after = m["range_tpl"].split("{r}")
        n = num(count, sep)
        out.append(f'  <p class="{c}__range">{_h.escape(fill(before, n=n))}<b>{_h.escape(r)}</b>{_h.escape(fill(after, n=n))}</p>')
    out.append(f'  <ul class="{c}__list" role="list">')
    if m.get("first_last"):
        out.append(_end(c, "first", 1, page > 1, m))
    out.append(_end(c, "prev", page - 1, page > 1, m))
    if m.get("layout") == "compact":
        out.append(f'    <li class="{c}__item"><span class="{c}__status">{_h.escape(fill(m["status"], p=num(page, sep), t=num(total, sep)))}</span></li>')
    else:
        for n in window(page, total):
            if not n:
                out.append(f'    <li class="{c}__item {c}__item--gap" aria-hidden="true"><span class="{c}__gap">…</span></li>')
                continue
            cur = ' aria-current="page"' if n == page else ""
            inner = f'<span class="{c}__spinner" aria-hidden="true"></span>' if cur and m.get("loading") else _h.escape(num(n, sep))
            out.append(f'    <li class="{c}__item"><a class="{c}__link" href="?page={n}" aria-label="{_h.escape(fill(m["page_label"], n=num(n, sep)))}"{cur}>{inner}</a></li>')
    out.append(_end(c, "next", page + 1, page < total, m))
    if m.get("first_last"):
        out.append(_end(c, "last", total, page < total, m))
    out.append("  </ul>")
    if m.get("per_page"):
        opts = "".join(f'<option value="{v}"{" selected" if v == per else ""}>{v}</option>' for v in (10, 25, 50))
        out.append(f'  <label class="{c}__per">{_h.escape(m["per_label"])} <select class="{c}__select" name="per">{opts}</select>{icon("chev", 14, c + "__caret")}</label>')
    if m.get("jump"):
        out.append(f'  <form class="{c}__jump" method="get"><label class="{c}__field">{_h.escape(m["jump_label"])} '
                   f'<input class="{c}__input" name="page" inputmode="numeric" pattern="[0-9]*" autocomplete="off" placeholder="{_h.escape(num(page, sep))}"></label></form>')
    if m.get("loading"):
        out.append(f'  <span class="{c}__sr" role="status">{_h.escape(fill(m["loading_text"], n=num(page, sep)))}</span>')
    out.append("</nav>")
    return "\n".join(out)


def named(html):
    """The nav is labelled, and every link has a name: a visible label or an aria-label."""
    links = _re.findall(r"<a [^>]*>.*?</a>", html)
    return (_re.match(r'<nav [^>]*aria-label="[^"]+"', html) is not None and len(links) > 1
            and all('aria-label="' in a.split(">")[0] or "__text" in a for a in links))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-current="page"', 'aria-disabled="true"', "focus-visible", ":hover", ":active", ":dir(rtl)",
                "--s ", "--l ", "__gap", "__status", "__range", "__per", "__jump", "__input", "__spinner",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Middle", m={}),
    dict(id="first", name="First page", m=dict(at_start=True)),
    dict(id="last", name="Last page", m=dict(at_end=True)),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="loading", name="Loading", m=dict(loading=True, page=6)),
]
PARITY_STATES = ("default", "first", "loading")

CONTENT = [
    dict(id="large", name="Large numbers", m=dict(page=1284, count=124795)),
    dict(id="translated", name="Translated (+30%)", m=dict(
        sep=".", aria="Seitennavigation", prev="Zurück", next="Weiter", prev_aria="Vorherige Seite", next_aria="Nächste Seite",
        first="Erste Seite", last="Letzte Seite", page_label="Seite {n}", status="Seite {p} von {t}", range_tpl="{r} von {n}",
        per_label="Zeilen pro Seite", jump_label="Gehe zu Seite", loading_text="Seite {n} wird geladen…")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", aria="التنقل بين الصفحات", prev="السابق", next="التالي", prev_aria="الصفحة السابقة", next_aria="الصفحة التالية",
        first="الصفحة الأولى", last="الصفحة الأخيرة", page_label="الصفحة {n}", status="الصفحة {p} من {t}", range_tpl="{r} من {n}",
        per_label="صفوف لكل صفحة", jump_label="انتقل إلى الصفحة", loading_text="جارٍ تحميل الصفحة {n}…")),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="numbers", options=[
        dict(id="numbers", name="Numbers", m={}),
        dict(id="compact", name="Compact", m=dict(layout="compact"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="labels", name="Previous / Next labels", m=dict(labels=True)),
    dict(id="ends", name="First and last", m=dict(first_last=True)),
    dict(id="range", name="Range", m=dict(range=True)),
    dict(id="per", name="Rows per page", m=dict(per_page=True)),
    dict(id="jump", name="Go to page", m=dict(jump=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Page links", "always on")
WIDTH_LABEL = "Container width"
INLINE = True  # the nav sizes to its content: centre it on the canvas
# hover, focus and pressed show on the page after the current one
_NEXT = ':has(> [aria-current="page"]) + li'
FORCE_FIRST = ("__item", "__link", {"hover": _NEXT, "focus": _NEXT, "active": _NEXT})
ANATOMY_DEMO = dict(range=True, first_last=True, per_page=True, jump=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__range": "top", "__link": "bottom", "__gap": "top", "__per": "bottom", "__jump": "top", "__list": "left"}
ANATOMY_PICK = {"__link": 4, "__gap": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-pagination.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-pagination.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="large-numbers", title="Large page numbers", why="Page 1,284 is four digits plus a separator; fixed-width cells clip it, and changing widths make the row jump.",
         rule="Give cells a minimum width, not a fixed one, and use tabular figures so numbers line up as they change.",
         ms=[CONTENT[0]["m"]], wide=True),
    dict(id="translation", title="30% longer when translated", why="“Previous” becomes “Zurück” and “Rows per page” becomes “Zeilen pro Seite”; the bar has to wrap, not overflow.",
         rule="Let the range, list and controls wrap onto separate rows. Translate the number separator with the words.",
         ms=[dict(CONTENT[1]["m"], labels=True, range=True)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the pager reads from right to left, so Previous sits on the right and its arrow points right.",
         rule="Lay the row out with flex in the page's direction and mirror the arrows under :dir(rtl). Keep the numbers themselves as they are.",
         ms=[dict(CONTENT[2]["m"], labels=True)], wide=True),
    dict(id="links-or-buttons", title="Links or buttons", why="Pages with their own URL can be bookmarked, shared and opened in a new tab; buttons lose all of that.",
         rule="When each page has a URL (search results, lists), use links with ?page=N. Use buttons only when the page number lives in app state, like a table inside a dialog.",
         ms=[{}]),
    dict(id="not-colour", title="The current page", why="A current page shown only by a colour change is lost on colour-blind people and in high contrast.",
         rule="Mark it with aria-current=\"page\", and show it with a fill and bold weight, or a rule under it, not hue alone.",
         ms=[{}]),
    dict(id="ends", title="First and last page", why="Hiding Previous on page 1 makes the row shift under the pointer, and people click the wrong number.",
         rule="Keep Previous and Next in place on the first and last pages: aria-disabled=\"true\", no href, dimmed.",
         ms=[dict(at_start=True), dict(at_end=True)]),
    dict(id="ellipsis", title="The ellipsis", why="A “…” that looks like a cell but does nothing frustrates people who click it, and screen readers read it out as a page.",
         rule="Draw the gap as plain text hidden from screen readers. If people need to reach the hidden pages, add Go to page.",
         ms=[dict(jump=True)]),
    dict(id="narrow", title="Narrow screens", why="Nine 32px cells and two arrows need about 380px; on a phone they wrap onto two lines.",
         rule="Below about 400px, switch to the compact layout: Previous, “Page 5 of 12”, Next.",
         ms=[dict(layout="compact", width="narrow")]),
    dict(id="touch", title="Touch targets", why="32px cells 4px apart are easy to miss with a thumb, and a miss lands on the neighbouring page.",
         rule="Size L gives 44px cells. On touch screens pair it with the compact layout so the row still fits.",
         ms=[dict(size="l", layout="compact")]),
    dict(id="loading", title="Loading the next page", why="If nothing changes after a click, people click again, and a slow page loads twice.",
         rule="Mark the new page current at once, show a spinner in its cell and set aria-busy on the results it loads, not on the nav. Announce “Loading page 6” in a status region.",
         ms=[dict(loading=True, page=6)]),
    dict(id="focus-after", title="Where focus goes", why="After a client-side page change, focus left on the pager means a screen reader user hears nothing of the new results.",
         rule="Without a full page load, move focus to the results heading (tabindex=\"-1\") and update the range text. With a page load, the browser does this.",
         ms=[dict(range=True)]),
    dict(id="unknown-total", title="Unknown total", why="Feeds and keyset APIs don't know the page count, and inventing one breaks when the data changes.",
         rule="Without a total, drop the numbers: show the range so far and Previous and Next (or Newer and Older). See the cursor patterns.",
         ms=[dict(layout="compact", range=True)]),
    dict(id="page-size", title="Changing rows per page", why="Keeping page 5 when switching from 10 to 50 rows per page shows rows 201–250, which may not exist.",
         rule="When the page size changes, go back to page 1, or to the page that holds the first row people were looking at.",
         ms=[dict(per_page=True, range=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so the inverted current page looks like every other number.",
         rule="Under forced-colors: active, outline the current page in CanvasText and the hovered one in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="A spinning loader is constant motion for people with vestibular disorders.",
         rule="Under prefers-reduced-motion, colour changes are instant and the loading spinner turns slowly.",
         ms=[dict(loading=True, page=6)]),
]

SPEC = dict(
    use=["Long result lists and tables people move through in order: search results, records, history.",
         "Places where people need to come back to the same page, or share it.",
         "Data where the total is known and the size of the list matters."],
    avoid=[("A feed that never really ends", "load more, or infinite scroll with a manual fallback"),
           ("A handful of items", "show them all"),
           ("Steps in a task", "a stepper"),
           ("Slides in a carousel", "dots or a counter, with Previous and Next")],
    anatomy=[("Range", "__range", "Optional", "Which rows are on screen, in tabular figures. Update it after every page change."),
             ("List", "__list", "Required", "A <ul role=\"list\"> inside a labelled <nav>."),
             ("Page link", "__link", "Required", "A link to ?page=N with aria-label=\"Page N\". The current one carries aria-current=\"page\"."),
             ("Gap", "__gap", "Optional", "An ellipsis where pages are skipped; plain text hidden from screen readers."),
             ("Rows per page", "__per", "Optional", "A <select> wrapped in its label. Changing it goes back to page 1."),
             ("Go to page", "__jump", "Optional", "A small GET form with a numeric field; Enter loads that page.")],
    keys=[("Tab", "Moves through Previous, the page links and Next, then the controls."),
          ("Enter", "Follows the focused link."),
          ("Inert ends", "Previous on page 1 has no href, so Tab skips it; it stays visible for orientation.")],
    sr=[("The nav", "“Pagination, navigation.”"),
        ("A page", "“Page 4, link.”"),
        ("The current page", "“Page 5, current page, link.”"),
        ("Previous on page 1", "Not reached with Tab; read in browse mode as “Previous page, link, dimmed.”"),
        ("Loading", "“Loading page 6…” from the status region.")],
    responsive=[("Narrow screens", "Use the compact layout below about 400px: “Page 5 of 12” between two arrows."),
                ("Wrapping", "The range, the list and the controls wrap onto their own rows; the list itself never wraps."),
                ("Touch", "Size L gives 44px cells."),
                ("Zoom 200%", "Cells grow with the text; the row wraps instead of scrolling sideways."),
                ("High contrast", "The current page keeps a CanvasText outline.")],
    dos=[(dict(at_start=True, labels=True), "Don't hide Previous on the first page.",
          dict(at_start=True), "Do keep it in place, dimmed, so the row doesn't move."),
         (dict(size="s"), "Don't make touch targets small.",
          dict(size="l", layout="compact"), "Do use 44px cells, and the compact layout to make room."),
         (dict(first_last=True, labels=True, range=True, per_page=True, jump=True, size="s"), "Don't add every control to a short list.",
          dict(range=True), "Do add only what people use: the range is usually enough."),
         (dict(layout="compact", page=1284, count=124795), "Don't hide where people are in a long list.",
          dict(page=1284, count=124795, jump=True), "Do show the neighbours and offer Go to page.")],
)
