"""Tree views, covered end to end: one anatomy (the WAI-ARIA tree pattern), six looks, single or multiple
selection, three sizes, every state and the edge cases real file and folder screens hit. Rendered by render() here
and, in the browser, by src/assets/js/render-tree.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="tree-{look}[ --s|--l][ --lines]" [dir]>
            <ul __tree role="tree" aria-label data-ug="tree">
              <li __item role="treeitem" aria-level aria-setsize aria-posinset [aria-expanded] aria-selected|aria-checked
                  [aria-disabled] aria-labelledby tabindex style="--_d: level-1">
                <span __row> <span __toggle> [<span __check>] [<svg __icon>] <span __label id> [<span __count id>] </span>
                [<ul __group role="group" [hidden] [aria-busy]> ...items... </ul>]
              </li>
            </ul>
            <span __status role="status"> (announces loading) </span>
          </div>
One item is in the tab order (roving tabindex). tree.js adds the keys: ↑ ↓ move, → opens or enters a folder, ← closes
or goes to the parent (mirrored in right-to-left), Home and End jump, * opens every sibling, typing jumps to a name,
Enter and Space select. Each item is named by aria-labelledby so the name never swallows its children.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m9 6 6 6-6 6"/>',
         "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
         "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
         "true": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
         "mixed": '<path d="M6 12h12"/>'}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
SEL = '.{c}__item[aria-selected="true"] > .{c}__row'
LOOKS = [
    dict(id="classic", name="Classic", family="Soft", rules=[
        SEL + " { background: color-mix(in srgb, var(--accent, #2f62e8) 13%, var(--bg, #fff)); }"],
     note="The reference tree: rounded rows, a tint of the accent for the selected item and a weight change, so selection never rests on colour alone."),
    dict(id="bar", name="Accent bar", family="Accent", rules=[
        ".{c} { --_r: 0px; }",
        SEL + " { background: var(--bg-2, #f4f5f7); box-shadow: inset 3px 0 0 var(--accent, #2f62e8); }",
        '.{c}__item[aria-selected="true"]:dir(rtl) > .{c}__row { box-shadow: inset -3px 0 0 var(--accent, #2f62e8); }'],
     note="Square rows and a bar on the leading edge: the IDE and admin-console convention. The bar moves to the right in right-to-left."),
    dict(id="filled", name="Filled", family="Bold", rules=[
        SEL + " { background: var(--fg, #111318); color: var(--bg, #fff); }",
        SEL + " :is(.{c}__toggle, .{c}__icon, .{c}__count) { color: inherit; }"],
     note="The selected row in solid ink: the strongest marker, for a tree that drives the whole page beside it."),
    dict(id="outline", name="Outline", family="Outline", rules=[
        SEL + " { box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }"],
     note="A hairline frame instead of a fill: quiet on surfaces that are already tinted, such as a grey sidebar."),
    dict(id="minimal", name="Minimal", family="Minimal", rules=[
        ".{c} { --_r: 0px; }",
        SEL + " { color: var(--accent, #2f62e8); }",
        SEL + " .{c}__icon { color: inherit; }"],
     note="No fills at rest: the selected name turns accent and bold. For dense navigation trees where boxes would be noise."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} {  --bg-2: color-mix(in srgb, var(--bg, #ffffff) 89%, #6e6e6e); --muted: color-mix(in srgb, var(--fg, #111318) 56%, #93908a); --line: var(--fg, #111318); --accent: #2f62e8; --_r: 0px; padding: 8px; border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 4px 4px 0 var(--fg, #111318); color: var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        SEL + " { background: #ffe066; box-shadow: inset 0 0 0 1.5px var(--fg, #111318); color: #111111; }",
        SEL + " .{c}__count { color: #575e69; }"],
     note="A framed panel with a hard shadow and a yellow selection; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Soft", "Accent", "Bold", "Outline", "Minimal", "Playful"]


def look_css(L):
    c = f"tree-{L['id']}"
    sr = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fs: 14px; --_r: 8px; --_ind: calc(16px * var(--_k)); position: relative; box-sizing: border-box; width: min(100%, 320px); color: var(--fg, #111318); font-size: var(--_fs); line-height: 1.3; }}",
        f".{c}__tree, .{c}__group {{ margin: 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ display: block; }}",
        f".{c}__item:focus-visible {{ outline: none; }}",
        f".{c}__item:focus-visible > .{c}__row {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f".{c}__row {{ display: flex; align-items: center; gap: calc(6px * var(--_k)); box-sizing: border-box; min-height: calc(32px * var(--_k)); padding-block: 2px; padding-inline: calc(min(var(--_d, 0), 6) * var(--_ind) + 6px) 10px; border-radius: var(--_r); cursor: default; user-select: none; }}",
        f'.{c}__item:not([aria-disabled="true"]) > .{c}__row:hover {{ background: var(--bg-2, #f4f5f7); }}',
        f'.{c}__item:not([aria-disabled="true"]) > .{c}__row:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }}',
        f".{c}__toggle {{ display: inline-grid; flex: none; place-items: center; width: max(24px, calc(18px * var(--_k))); height: max(24px, calc(18px * var(--_k))); margin: min(0px, calc((18px * var(--_k) - 24px) / 2)); color: var(--muted, #666e7b); }}",  # FG-16: a 24px target, same footprint
        f".{c}__toggle svg {{ transition: transform .15s ease; }}",
        f".{c}__toggle:dir(rtl) svg {{ transform: scaleX(-1); }}",
        f'.{c}__item[aria-expanded="true"] > .{c}__row .{c}__toggle svg {{ transform: rotate(90deg); }}',
        f".{c}__icon {{ flex: none; width: calc(16px * var(--_k)); height: calc(16px * var(--_k)); color: var(--muted, #666e7b); }}",
        f".{c}__label {{ flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__count {{ flex: none; color: color-mix(in srgb, var(--muted, #666e7b) 82%, var(--fg, #111318)); font-size: .86em; font-weight: 500; font-variant-numeric: tabular-nums; }}",
        f".{c}__sr, .{c}__status {{ {sr} }}",
        f'.{c}__item[aria-selected="true"] > .{c}__row {{ font-weight: 600; }}',
        f'.{c}__item[aria-disabled="true"] > .{c}__row {{ color: var(--muted, #666e7b); cursor: not-allowed; }}',
        f".{c}__item--note > .{c}__row {{ font-style: italic; }}",
        f".{c}__check {{ display: inline-grid; flex: none; place-items: center; box-sizing: border-box; width: calc(16px * var(--_k)); height: calc(16px * var(--_k)); border: 1.5px solid var(--muted, #666e7b); border-radius: 5px; background: var(--bg, #fff); color: var(--on-accent, #fff); }}",
        f'.{c}__item[aria-checked]:not([aria-checked="false"]) > .{c}__row .{c}__check {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}',
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: calc(14px * var(--_k)); height: calc(14px * var(--_k)); border: 2px solid color-mix(in srgb, currentColor 25%, transparent); border-top-color: currentColor; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}--lines .{c}__group {{ background: linear-gradient(var(--line, #e5e7eb), var(--line, #e5e7eb)) no-repeat; background-size: 1px 100%; background-position: calc(min(var(--_d, 0), 6) * var(--_ind) + 6px + 9px * var(--_k)) 0; }}",
        f".{c}--lines .{c}__group:dir(rtl) {{ background-position: right calc(min(var(--_d, 0), 6) * var(--_ind) + 6px + 9px * var(--_k)) top 0; }}",
        f".{c}--s {{ --_k: calc(.875 * var(--density, 1)); --_fs: 13px; }}",
        f".{c}--l {{ --_k: calc(1.125 * var(--density, 1)); --_fs: 15px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__toggle svg {{ transition: none; }} .{c}__spin {{ animation: none; }} }}",
        f'@media (forced-colors: active) {{ .{c}__item[aria-selected="true"] > .{c}__row {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__item:focus-visible > .{c}__row {{ outline: 2px dashed CanvasText; }} .{c}__check {{ border-color: CanvasText; forced-color-adjust: none; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
NODES = [
    dict(id="finance", kids=[
        dict(id="invoices", kids=[dict(id="inv2041"), dict(id="inv2042"), dict(id="inv2043")]),
        dict(id="receipts", kids=[dict(id="mar"), dict(id="travel")]),
        dict(id="budget")]),
    dict(id="legal", kids=[dict(id="msa"), dict(id="nda")]),
    dict(id="shared", lazy=True),
]
LABELS = dict(finance="Finance", invoices="Invoices", inv2041="INV-2041.pdf", inv2042="INV-2042.pdf", inv2043="INV-2043.pdf",
              receipts="Receipts", mar="March receipts.zip", travel="Travel, April.pdf", budget="Budget 2025.xlsx",
              legal="Legal", msa="Master services agreement.pdf", nda="NDA template.docx", shared="Shared with me")
DEEP = [dict(id="clients", kids=[dict(id="emea", kids=[dict(id="de", kids=[dict(id="berlin", kids=[dict(id="acct", kids=[
    dict(id="y2025", kids=[dict(id="q1", kids=[dict(id="audit", kids=[dict(id="memo")])])])])])])])])]
DEEP_LABELS = dict(clients="Clients", emea="EMEA", de="Germany", berlin="Berlin office", acct="Accounts", y2025="2025", q1="Q1",
                   audit="Audit", memo="Auditor memo.pdf")
BASE = dict(name="Project files", nodes=NODES, labels=LABELS, expanded=["finance", "invoices"], selected="inv2041", mode="single",
            checked=["inv2041", "inv2042"], disabled=[], loading=False, empty=False, empty_in="receipts", icons=True, counts=True,
            items=" items", loading_label="Loading…", empty_label="No files yet", status_loading="Loading Shared with me",
            more=0, more_in="invoices", more_label="Show {} more")


def _kids(nd, m):
    """The children shown for a node: a list, or None for a folder whose children aren't loaded."""
    if m["empty"] and nd["id"] == m["empty_in"]:
        return []
    if nd.get("lazy"):
        return None
    return nd.get("kids")


def _state(nd, m):
    """aria-checked of a node in multiple selection: a folder is mixed when some of its files are checked."""
    kids = nd.get("kids") or []
    if not kids:
        return "true" if nd["id"] in m["checked"] else "false"
    got = [_state(k, m) for k in kids]
    if all(g == "true" for g in got):
        return "true"
    if all(g == "false" for g in got):
        return "false"
    return "mixed"


def _visible(nodes, m, out):
    for nd in nodes:
        out.append(nd["id"])
        kids = _kids(nd, m)
        if nd["id"] in m["expanded"] and kids:
            _visible(kids, m, out)
    return out


def _note(c, level, text, spin, pad):
    s = f'<span class="{c}__spin" aria-hidden="true"></span>' if spin else ""
    return (f'{pad}<li class="{c}__item {c}__item--note" role="treeitem" aria-level="{level}" aria-setsize="1" aria-posinset="1" aria-disabled="true" tabindex="-1" style="--_d: {level - 1}">'
            f'<span class="{c}__row"><span class="{c}__toggle" aria-hidden="true"></span>{s}<span class="{c}__label">{_h.escape(text)}</span></span></li>')


def _items(c, uid, nodes, level, m, stop, pad):
    out = []
    more = m["more"] if level > 1 and m["more_in"] == m["_parent"] else 0
    size = len(nodes) + more
    for pos, nd in enumerate(nodes, 1):
        out += _item(c, uid, nd, level, pos, size, m, stop, pad)
    if more:
        out.append(f'{pad}<li class="{c}__item {c}__item--more" role="treeitem" aria-level="{level}" aria-setsize="{size}" aria-posinset="{len(nodes) + 1}" tabindex="-1" style="--_d: {level - 1}">'
                   f'<span class="{c}__row"><span class="{c}__toggle" aria-hidden="true"></span><span class="{c}__label">{_h.escape(m["more_label"].replace("{}", str(more)))}</span></span></li>')
    return out


def _item(c, uid, nd, level, pos, size, m, stop, pad):
    nid = nd["id"]
    folder = "kids" in nd or bool(nd.get("lazy"))
    kids = _kids(nd, m)
    exp = folder and nid in m["expanded"]
    multi = m["mode"] == "multi"
    n = len(kids) if (folder and m["counts"] and kids) else 0
    a = [f'class="{c}__item"', 'role="treeitem"', f'aria-level="{level}"', f'aria-setsize="{size}"', f'aria-posinset="{pos}"']
    if folder:
        a.append(f'aria-expanded="{"true" if exp else "false"}"')
    if multi:
        a.append(f'aria-checked="{_state(nd, m)}"')
    else:
        a.append(f'aria-selected="{"true" if nid == m["selected"] else "false"}"')
    if nid in m["disabled"]:
        a.append('aria-disabled="true"')
    a.append(f'aria-labelledby="{uid}-{nid}' + (f" {uid}-{nid}-n" if n else "") + '"')
    a.append(f'tabindex="{"0" if nid == stop else "-1"}"')
    a.append(f'style="--_d: {level - 1}"')
    row = f'<span class="{c}__toggle" aria-hidden="true">' + (SVG.format(cls="", s=14, p=ICONS["chev"]).replace(' class=""', "") if folder else "") + "</span>"
    if multi:
        st = _state(nd, m)
        row += f'<span class="{c}__check" aria-hidden="true">' + (SVG.format(cls="", s=12, p=ICONS[st]).replace(' class=""', "") if st != "false" else "") + "</span>"
    if m["icons"]:
        row += SVG.format(cls=f"{c}__icon", s=16, p=ICONS["folder" if folder else "file"])
    row += f'<span class="{c}__label" id="{uid}-{nid}">{_h.escape(m["labels"][nid])}</span>'
    if n:
        row += f'<span class="{c}__count" id="{uid}-{nid}-n">{n}<span class="{c}__sr">{_h.escape(m["items"])}</span></span>'
    out = [f'{pad}<li {" ".join(a)}>', f'{pad}  <span class="{c}__row">{row}</span>']
    if exp and not kids:
        busy = kids is None and m["loading"]
        out.append(f'{pad}  <ul class="{c}__group" role="group"' + (' aria-busy="true"' if busy else "") + ">")
        out.append(_note(c, level + 1, m["loading_label"] if busy else m["empty_label"], busy, pad + "    "))
        out.append(f"{pad}  </ul>")
    elif kids:
        out.append(f'{pad}  <ul class="{c}__group" role="group"' + ("" if exp else " hidden") + ">")
        out += _items(c, uid, kids, level + 1, dict(m, _parent=nid), stop, pad + "    ")
        out.append(f"{pad}  </ul>")
    out.append(f"{pad}</li>")
    return out


def render(look, m, uid="files"):
    """HTML for one tree in one state. m is BASE updated with the selection mode, size, state, content and parts."""
    m = {**BASE, **m, "_parent": ""}
    c = f"tree-{look['id']}"
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("lines"):
        mods += f" {c}--lines"
    vis = _visible(m["nodes"], m, [])
    stop = m["selected"] if (m["mode"] != "multi" and m["selected"] in vis) else vis[0]
    attrs = f'class="{c}{mods}"' + (f' dir="{m["dir"]}"' if m.get("dir") else "")
    status = m["status_loading"] if m["loading"] else ""
    multi_attr = ' aria-multiselectable="true"' if m["mode"] == "multi" else ""
    out = [f"<div {attrs}>", f'  <ul class="{c}__tree" role="tree" aria-label="{_h.escape(m["name"])}"{multi_attr} data-loading="{_h.escape(m["loading_label"])}" data-ug="tree">']
    out += _items(c, uid, m["nodes"], 1, m, stop, "    ")
    out += ["  </ul>", f'  <span class="{c}__status" role="status">{_h.escape(status)}</span>', "</div>"]
    return "\n".join(out)


def named(html):
    """The tree has a name, and every item is named by its label (or its own text for notes)."""
    return 'role="tree" aria-label="' in html and _re.search(r'__label"[^>]*>[^<]+', html) is not None


REQUIRED_CSS = ("focus-visible", ":hover", ":active", 'aria-selected="true"', 'aria-disabled="true"', 'aria-expanded="true"', "aria-checked",
                "__check", "__count", "__spin", "--lines", "--s ", "--l ", ":dir(rtl)", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Expanded", m={}),
    dict(id="collapsed", name="Collapsed", m=dict(expanded=[], selected="")),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled item", m=dict(disabled=["legal"], expanded=["finance"])),
    dict(id="loading", name="Loading", m=dict(expanded=["shared"], loading=True, selected="")),
    dict(id="empty", name="Empty folder", m=dict(expanded=["finance", "receipts"], empty=True)),
]
PARITY_STATES = ("default", "collapsed", "disabled", "loading", "empty")

_LONG = dict(LABELS, finance="Finance and accounting, shared drive", invoices="Invoices awaiting approval from the finance team",
             inv2041="INV-2041 Consulting retainer, March 2025, revised and countersigned.pdf", budget="Budget 2025, working draft v14 (do not circulate).xlsx")
_DE = dict(finance="Finanzen", invoices="Rechnungen", inv2041="RE-2041.pdf", inv2042="RE-2042.pdf", inv2043="RE-2043.pdf",
           receipts="Belege", mar="Belege März.zip", travel="Reisekosten April.pdf", budget="Haushaltsplanung 2025.xlsx",
           legal="Rechtsabteilung", msa="Rahmenvertrag über Dienstleistungen.pdf", nda="Vorlage Geheimhaltungsvereinbarung.docx", shared="Für mich freigegeben")
_AR = dict(finance="المالية", invoices="الفواتير", inv2041="INV-2041.pdf", inv2042="INV-2042.pdf", inv2043="INV-2043.pdf",
           receipts="الإيصالات", mar="إيصالات مارس.zip", travel="سفر، أبريل.pdf", budget="ميزانية 2025.xlsx",
           legal="الشؤون القانونية", msa="اتفاقية الخدمات الرئيسية.pdf", nda="نموذج اتفاقية عدم الإفصاح.docx", shared="تمت مشاركتها معي")
CONTENT = [
    dict(id="long", name="Long names", m=dict(labels=_LONG)),
    dict(id="translated", name="Translated (+30%)", m=dict(labels=_DE, name="Projektdateien", items=" Elemente", loading_label="Wird geladen…",
         empty_label="Noch keine Dateien", status_loading="Für mich freigegeben wird geladen", more_label="{} weitere anzeigen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", labels=_AR, name="ملفات المشروع", items=" عناصر", loading_label="جارٍ التحميل…",
         empty_label="لا توجد ملفات بعد", status_loading="جارٍ تحميل تمت مشاركتها معي", more_label="عرض {} أخرى")),
]

CONTROLS = [
    dict(id="selection", name="Selection", default="single", options=[
        dict(id="single", name="Single", m={}),
        dict(id="multi", name="Multiple", m=dict(mode="multi"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m=dict(icons=True), off=dict(icons=False), on=True),
    dict(id="counts", name="Counts", m=dict(counts=True), off=dict(counts=False), on=True),
    dict(id="lines", name="Guide lines", m=dict(lines=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names each item")
WIDTH_LABEL = "Panel width"
JS = dict(file="tree.js", parts=["*"], required=True, note="Opening folders, selecting and the arrow keys need", facts="opens folders, selects and adds the arrow keys")
# hover, focus and pressed show on one file row (Budget 2025.xlsx: level 2, third of its siblings)
FORCE_FIRST = ("__item", "__row", '[aria-level="2"][aria-posinset="3"]')
ANATOMY_DEMO = dict(lines=True)
ANATOMY_BOX = "__tree"
ANATOMY_SIDES = {"__row": "right", "__toggle": "left", "__icon": "left", "__label": "top", "__count": "right", "__group": "left"}
ANATOMY_PICK = {"__row": 1, "__toggle": 0, "__icon": 1, "__label": 2, "__count": 0, "__group": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-tree.js composes the same way; tools/check.py compares the two."""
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
    """What render-tree.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
SMALL = dict(nodes=[dict(id="legal", kids=[dict(id="msa"), dict(id="nda")]), dict(id="budget")], expanded=["legal"], selected="msa")
EDGES = [
    dict(id="long-name", title="Long names", why="File names run to whole sentences, and a row that wraps breaks the rhythm people scan by.",
         rule="Keep every row on one line: the name ends in an ellipsis, the count stays visible, and the full name stays in the markup for screen readers and in the detail pane.",
         ms=[CONTENT[0]["m"], dict(CONTENT[0]["m"], width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="German folder names run 30–40% longer, and a sidebar sized for English cuts them.",
         rule="Let the panel be resized, and size its default to translated names, not English ones.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the tree indents from the right, the chevrons point left and ← opens a folder.",
         rule="Indent with logical padding, mirror the chevron with :dir(rtl), and flip the arrow keys when the direction is right-to-left.",
         ms=[CONTENT[2]["m"]]),
    dict(id="deep", title="Deep nesting", why="Nine levels of 16px indentation leave no room for the name in a 280px sidebar.",
         rule="Stop indenting after six levels, and show the full path in a breadcrumb above the content.",
         ms=[dict(nodes=DEEP, labels=DEEP_LABELS, expanded=["clients", "emea", "de", "berlin", "acct", "y2025", "q1", "audit"], selected="memo")]),
    dict(id="many-children", title="Thousands of children", why="A folder with 2,000 files freezes the page and buries everything below it.",
         rule="Render the first 50 and end with a “Show 240 more” item; aria-setsize keeps the real total so screen readers say “3 of 243”.",
         ms=[dict(more=240)]),
    dict(id="keyboard", title="The keyboard", why="A tree without its keys traps keyboard users on the first row, because only one item is in the tab order.",
         rule="↑ ↓ move, → opens or enters a folder, ← closes or goes to the parent, Home and End jump, * opens every sibling, Enter and Space select.",
         ms=[{}]),
    dict(id="type-ahead", title="Type to jump", why="Arrowing through 200 files to reach “Tax” is slow.",
         rule="Typing jumps to the next visible item whose name starts with what was typed; a pause of half a second starts a new search.",
         ms=[dict(expanded=["finance", "invoices", "legal"])]),
    dict(id="lazy", title="Loading children", why="A folder that opens to nothing while its files load looks empty, and a screen reader hears nothing.",
         rule="Show a “Loading…” row inside the open folder, mark the group aria-busy and announce it once in a status region.",
         ms=[dict(expanded=["shared"], loading=True, selected="")]),
    dict(id="empty-folder", title="Empty folders", why="An open folder with nothing under it looks like a loading bug.",
         rule="Show “No files yet” as a dimmed row, and keep the chevron so people know it is a folder.",
         ms=[dict(expanded=["finance", "receipts"], empty=True)]),
    dict(id="multi", title="Selecting many", why="Picking files across folders with Ctrl-click is invisible and impossible on touch.",
         rule="Use checkboxes: a folder shows mixed when some of its files are picked, and checking it picks everything inside.",
         ms=[dict(mode="multi")]),
    dict(id="disabled", title="No access", why="Hiding folders people can't open makes them think the folder is gone.",
         rule="Keep it visible and focusable with aria-disabled, dimmed, so people can find out why.",
         ms=[dict(disabled=["legal"], expanded=["legal"], selected="")]),
    dict(id="selection-focus", title="Focus is not selection", why="When moving focus also opens each file, arrowing through a folder loads every file on the way.",
         rule="Arrows move focus only; Enter or Space selects. Selection keeps its own look, distinct from the focus ring.",
         ms=[{}]),
    dict(id="tree-or-nav", title="Tree or navigation", why="A two-level site menu built as a tree gets tree keys people don't expect from links.",
         rule="Use a tree for user data people browse and pick from (files, folders, categories). For site navigation use a nav with lists of links.",
         ms=[SMALL]),
    dict(id="drag-drop", title="Moving items", why="Drag and drop is the only way to move a file in many trees, which shuts out keyboard and switch users.",
         rule="Offer “Move to…” in the item's menu as well, and announce where the item landed.",
         ms=[SMALL]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds, so a selection shown as a fill disappears.",
         rule="Under forced-colors: active draw the selected row with a Highlight outline and keep the checkboxes visible.",
         ms=[{}, dict(mode="multi")]),
    dict(id="reduced-motion", title="Reduced motion", why="Spinning loaders and rotating chevrons can trigger nausea for people with vestibular disorders.",
         rule="Under prefers-reduced-motion the chevron snaps and the spinner holds still; the “Loading…” text still says what is happening.",
         ms=[dict(expanded=["shared"], loading=True, selected="")]),
]

SPEC = dict(
    use=["Browsing nested user data: files and folders, categories, regions and sites.",
         "Picking one or many items out of a hierarchy.",
         "A navigator beside a detail view, where the tree drives the page."],
    avoid=[("Site navigation made of links", "a nav with nested lists"),
           ("Two levels you can show at once", "grouped lists or an accordion"),
           ("Flat records with columns", "a table"),
           ("Choosing one value in a form", "a select or combobox")],
    anatomy=[("Row", "__row", "Required", "One line per item: indented by its level, never wrapping."),
             ("Toggle", "__toggle", "Optional", "A chevron on folders; hidden from screen readers, which hear expanded or collapsed."),
             ("Icon", "__icon", "Optional", "Folder or file, so the kind never rests on indentation alone."),
             ("Label", "__label", "Required", "The item's name; aria-labelledby points at it."),
             ("Count", "__count", "Optional", "How many items are inside, read with the name."),
             ("Group", "__group", "Required", "role=\"group\" holding the children of an open folder.")],
    keys=[("Tab", "Moves into the tree, to the selected item (or the first), and out again: one tab stop."),
          ("↑ ↓", "Move to the previous or next visible item."),
          ("→", "Opens a closed folder; on an open one, moves to its first child. ← in right-to-left."),
          ("←", "Closes an open folder; otherwise moves to the parent. → in right-to-left."),
          ("Home End", "Jump to the first or last visible item."),
          ("*", "Opens every folder at the same level."),
          ("a–z", "Jumps to the next item whose name starts with the typed letters."),
          ("Enter Space", "Select the item (toggle its checkbox in multiple selection).")],
    sr=[("A folder", "“Invoices 3 items, expanded, 1 of 3, level 2”."),
        ("A file", "“INV-2041.pdf, selected, 1 of 3, level 3”."),
        ("Multiple selection", "“Finance, half checked”."),
        ("Loading", "“Loading Shared with me”, once, from the status region.")],
    responsive=[("Width", "Fills its panel up to 320px; names end in an ellipsis, never wrap."),
                ("Depth", "Indentation stops after six levels; show the path elsewhere."),
                ("Touch", "Rows are at least 28px (size S) and 32px by default; the whole row is the target."),
                ("High contrast", "The selected row keeps a Highlight outline and checkboxes keep their borders.")],
    dos=[(dict(icons=False, counts=False), "Don't show folders by indentation alone.",
          {}, "Do mark folders with an icon and a count."),
         (dict(expanded=[], selected="inv2041"), "Don't hide the selected item in a closed folder.",
          {}, "Do keep the path to the selection open."),
         (dict(mode="multi"), "Don't add checkboxes when only one item can be picked.",
          {}, "Do use single selection for a single choice.")],
)
