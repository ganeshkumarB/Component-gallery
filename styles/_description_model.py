"""Description lists, covered end to end: one anatomy (a <dl> of term and value pairs), six looks, three layouts, three
sizes, every state and the edge cases real detail pages hit. Rendered by render() here and, in the browser, by
src/assets/js/render-description.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="desc-{look} --{layout}[ --s|--l]" aria-labelledby [dir]>      (a <div> without a title)
            [<div __head><h3 __title id>Account details</h3></div>]
            <dl __list [aria-busy]>
              <div __pair> <dt __term>Plan</dt> <dd __value> <span __text>…</span> [<button __copy>] [<button __edit>] </dd> </div>
              …
            </dl>
            <span __status role="status"> (announces “Copied” and loading) </span>
          </section>
Values are text, never blank: an unset value says “Not set”. Copy, Show and Edit are real buttons named with their
term (“Copy Account ID”). Columns fall back to a stacked list when the container is narrow (a container query).
No JavaScript: the copy button only needs your own click handler and a line in the status region.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
         "done": '<path d="m5 12.5 4.5 4.5L19 7.5"/>'}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
INK = "color-mix(in srgb, var(--muted, #666e7b) 82%, var(--fg, #111318))"   # 4.5:1 on --bg and on --bg-2, light and dark
LOOKS = [
    dict(id="plain", name="Plain", family="Minimal", rules=[
        ".{c}__pair + .{c}__pair { border-top: 1px solid var(--line, #e5e7eb); }"],
     note="The reference list: hairlines between rows and nothing else. For detail panes beside a table or a form."),
    dict(id="card", name="Card", family="Card", rules=[
        ".{c} { padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__pair + .{c}__pair { border-top: 1px solid var(--line, #e5e7eb); }"],
     note="A bordered card with a title row: the summary panel at the top of a record page."),
    dict(id="striped", name="Striped", family="Striped", rules=[
        ".{c}__pair { padding-inline: calc(12px * var(--_k)); border-radius: 8px; }",
        ".{c}__pair:nth-child(odd) { background: var(--bg-2, #f4f5f7); }"],
     note="Alternate rows tinted so the eye can follow a short term to a value far across a wide panel."),
    dict(id="panel", name="Panel", family="Panel", rules=[
        ".{c} { padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border-radius: 14px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__pair + .{c}__pair { border-top: 1px solid var(--line, #e5e7eb); }"],
     note="A tinted surface with no border, for a secondary panel that sits quieter than the content around it."),
    dict(id="ledger", name="Ledger", family="Mono", rules=[
        ".{c}__term { font-family: ui-monospace, \"SF Mono\", Menlo, monospace; font-size: .8em; letter-spacing: .04em; text-transform: uppercase; }",
        ".{c}__text { font-family: ui-monospace, \"SF Mono\", Menlo, monospace; font-size: .93em; }",
        ".{c}__pair + .{c}__pair { border-top: 1px dashed var(--line, #e5e7eb); }"],
     note="Small uppercase terms and monospaced values, like a printed statement: for IDs, keys and figures people compare character by character."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} {  --bg-2: color-mix(in srgb, var(--bg, #ffffff) 89%, #6e6e6e); --muted: color-mix(in srgb, var(--fg, #111318) 56%, #93908a); --line: var(--fg, #111318); --accent: #2f62e8; padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 4px 4px 0 var(--fg, #111318); color: var(--fg, #111318); }',
        ".{c}__pair + .{c}__pair { border-top: 1.5px solid var(--fg, #111318); }",
        '.{c}__title { font-family: ui-monospace, "SF Mono", Menlo, monospace; text-transform: uppercase; letter-spacing: .04em; }'],
     note="A framed panel with a hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Minimal", "Card", "Striped", "Panel", "Mono", "Playful"]

BTN = ".{c}__copy, .{c}__edit, .{c}__reveal"


def look_css(L):
    c = f"desc-{L['id']}"
    sr = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
    b = BTN.replace("{c}", c)
    hov = ", ".join(f"{x.strip()}:hover" for x in b.split(","))
    act = ", ".join(f"{x.strip()}:active" for x in b.split(","))
    foc = ", ".join(f"{x.strip()}:focus-visible" for x in b.split(","))
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fs: 14px; container-type: inline-size; position: relative; box-sizing: border-box; width: 100%; max-width: 560px; color: var(--fg, #111318); font-size: var(--_fs); line-height: 1.45; }}",
        f".{c}__head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: calc(8px * var(--_k)); }}",
        f".{c}__title {{ margin: 0; font-size: 1.14em; font-weight: 650; line-height: 1.3; letter-spacing: -.01em; }}",
        f".{c}__list {{ margin: 0; }}",
        f".{c}__pair {{ display: grid; gap: 2px 16px; padding-block: calc(12px * var(--_k)); }}",
        f".{c}--columns .{c}__pair {{ grid-template-columns: minmax(0, 10em) minmax(0, 1fr); align-items: baseline; }}",
        f".{c}--stacked .{c}__pair {{ grid-template-columns: minmax(0, 1fr); }}",
        f".{c}--grid .{c}__list {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 24px; }}",
        f".{c}__term {{ margin: 0; color: {INK}; font-size: .93em; font-weight: 500; overflow-wrap: anywhere; }}",
        f".{c}__value {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-width: 0; min-height: calc(24px * var(--_k)); margin: 0; }}",
        f".{c}__text {{ min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__text--mono {{ font-family: ui-monospace, \"SF Mono\", Menlo, monospace; font-size: .93em; }}",
        f".{c}__text--num {{ font-variant-numeric: tabular-nums; }}",
        f".{c}__text--empty {{ color: {INK}; font-style: italic; }}",
        f".{c}__badge {{ display: inline-flex; align-items: center; gap: 6px; height: 24px; padding: 0 10px 0 8px; border-radius: 999px; background: color-mix(in srgb, #067647 12%, var(--bg, #fff)); color: color-mix(in srgb, #067647 58%, var(--fg, #111318)); font-size: .86em; font-weight: 600; white-space: nowrap; }}",
        f".{c}__dot {{ width: 6px; height: 6px; border-radius: 50%; background: #067647; }}",
        f"{b} {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: max(24px, calc(28px * var(--_k))); height: max(24px, calc(28px * var(--_k))); padding: 0 6px; border: 0; border-radius: 6px; background: transparent; color: {INK}; font: inherit; font-size: .86em; font-weight: 500; cursor: pointer; }}",
        f"{hov} {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f"{act} {{ background: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg, #fff)); }}",
        f"{foc} {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__edit {{ margin-inline-start: auto; }}",
        f".{c}__copy--done {{ color: color-mix(in srgb, #067647 58%, var(--fg, #111318)); }}",
        f".{c}__skeleton {{ display: block; width: 60%; height: .9em; border-radius: 4px; background: var(--bg-2, #f4f5f7) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 8%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr, .{c}__status {{ {sr} }}",
        f"@container (max-width: 400px) {{ .{c}--columns .{c}__pair {{ grid-template-columns: minmax(0, 1fr); }} .{c}--grid .{c}__list {{ grid-template-columns: minmax(0, 1fr); }} }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); --_fs: 13px; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fs: 15px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__skeleton {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__badge {{ border: 1px solid CanvasText; }} .{c}__dot {{ background: CanvasText; forced-color-adjust: none; }} {b} {{ border: 1px solid ButtonText; }} .{c}__skeleton {{ background: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
ROWS = [("account", "id"), ("status", "status"), ("plan", "text"), ("owner", "text"), ("created", "date"), ("seats", "number"), ("tax", "text")]
TERMS = dict(account="Account ID", status="Status", plan="Plan", owner="Owner", created="Created", seats="Seats", tax="Tax ID", key="API key")
VALUES = dict(account="ACC-20418", status="Active", plan="Business, billed annually", owner="Dana Okafor", created="12 Mar 2025", seats="48 of 50",
              tax="", key="7f3a")
BASE = dict(title="Account details", terms=TERMS, values=VALUES, date="2025-03-12", editable=["plan", "owner", "seats", "tax"],
            unset=["tax"], not_set="Not set", copy="Copy {}", copied_msg="{} copied", edit="Edit", edit_label="Edit {}", show="Show",
            show_label="Show {}", masked="•••• •••• ••••", masked_sr="Hidden, ends in {}", loading_label="Loading account details",
            layout="columns", title_on=True, copy_on=True)


def _value(c, rid, kind, m, unset):
    """The inside of one <dd>."""
    term, val = m["terms"][rid], m["values"][rid]
    if m.get("loading"):
        return f'<span class="{c}__skeleton" aria-hidden="true"></span>'
    if unset:
        out = f'<span class="{c}__text {c}__text--empty">{_h.escape(m["not_set"])}</span>'
    elif kind == "id":
        out = f'<span class="{c}__text {c}__text--mono">{_h.escape(val)}</span>'
        if m["copy_on"]:
            done = bool(m.get("copied"))
            out += (f'<button class="{c}__copy{" " + c + "__copy--done" if done else ""}" type="button" aria-label="{_h.escape(m["copy"].replace("{}", term))}">'
                    + SVG.format(s=16, p=ICONS["done" if done else "copy"]) + "</button>")
    elif kind == "status":
        out = f'<span class="{c}__badge"><span class="{c}__dot" aria-hidden="true"></span>{_h.escape(val)}</span>'
    elif kind == "date":
        out = f'<time class="{c}__text" datetime="{m["date"]}">{_h.escape(val)}</time>'
    elif kind == "number":
        out = f'<span class="{c}__text {c}__text--num">{_h.escape(val)}</span>'
    elif kind == "secret":
        out = (f'<span class="{c}__text {c}__text--mono"><span aria-hidden="true">{_h.escape(m["masked"])} {_h.escape(val)}</span>'
               f'<span class="{c}__sr">{_h.escape(m["masked_sr"].replace("{}", val))}</span></span>'
               f'<button class="{c}__reveal" type="button" aria-pressed="false" aria-label="{_h.escape(m["show_label"].replace("{}", term))}">{_h.escape(m["show"])}</button>')
    else:
        out = f'<span class="{c}__text">{_h.escape(val)}</span>'
    if m.get("edit_on") and rid in m["editable"]:
        out += f'<button class="{c}__edit" type="button" aria-label="{_h.escape(m["edit_label"].replace("{}", term))}">{_h.escape(m["edit"])}</button>'
    return out


def render(look, m, uid="account"):
    """HTML for one description list in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"desc-{look['id']}"
    mods = f" {c}--{m['layout']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    dir_ = f' dir="{m["dir"]}"' if m.get("dir") else ""
    rows = ROWS + ([("key", "secret")] if m.get("secret_on") else [])
    if m["title_on"]:
        out = [f'<section class="{c}{mods}" aria-labelledby="{uid}-title"{dir_}>',
               f'  <div class="{c}__head"><h3 class="{c}__title" id="{uid}-title">{_h.escape(m["title"])}</h3></div>']
    else:
        out = [f'<div class="{c}{mods}"{dir_}>']
    out.append(f'  <dl class="{c}__list"' + (' aria-busy="true"' if m.get("loading") else "") + ">")
    for rid, kind in rows:
        unset = rid in m["unset"] or not m["values"][rid]
        out += [f'    <div class="{c}__pair">',
                f'      <dt class="{c}__term">{_h.escape(m["terms"][rid])}</dt>',
                f'      <dd class="{c}__value">{_value(c, rid, kind, m, unset)}</dd>',
                "    </div>"]
    out.append("  </dl>")
    status = m["loading_label"] if m.get("loading") else (m["copied_msg"].replace("{}", m["terms"]["account"]) if m.get("copied") and m["copy_on"] else "")
    out.append(f'  <span class="{c}__status" role="status">{_h.escape(status)}</span>')
    out.append("</section>" if m["title_on"] else "</div>")
    return "\n".join(out)


def named(html):
    """Every term says what its value is, and every button has a name that includes its term."""
    terms = _re.findall(r'__term">([^<]*)<', html)
    buttons = _re.findall(r"<button[^>]*>", html)
    return bool(terms) and all(t.strip() for t in terms) and all('aria-label="' in b for b in buttons)


REQUIRED_CSS = ("--columns", "--stacked", "--grid", "__copy", "__edit", "__reveal", "__skeleton", "__text--empty", "--s ", "--l ",
                "focus-visible", ":hover", ":active", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="copied", name="Copied", m=dict(copied=True)),
    dict(id="empty", name="Values not set", m=dict(unset=["plan", "owner", "seats", "tax"])),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "copied", "empty", "loading")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        terms=dict(TERMS, account="Account identifier used on invoices", owner="Account owner and billing contact", created="Created on"),
        values=dict(VALUES, account="ACC-20418-EU-WEST-PRIMARY-BILLING-0007", plan="Business plan, billed annually, renews automatically on 12 March 2026 unless cancelled",
                    owner="Dana Okafor-Whitfield, Finance operations lead"))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        title="Kontodetails", terms=dict(account="Konto-ID", status="Status", plan="Tarif", owner="Verantwortlich", created="Erstellt am",
                                        seats="Lizenzen", tax="Steuernummer", key="API-Schlüssel"),
        values=dict(VALUES, status="Aktiv", plan="Business, jährliche Abrechnung", created="12. März 2025", seats="48 von 50"),
        not_set="Nicht festgelegt", copy="{} kopieren", copied_msg="{} kopiert", edit="Bearbeiten", edit_label="{} bearbeiten", show="Anzeigen",
        show_label="{} anzeigen", masked_sr="Verborgen, endet auf {}", loading_label="Kontodetails werden geladen")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", title="تفاصيل الحساب", terms=dict(account="معرّف الحساب", status="الحالة", plan="الخطة", owner="المالك", created="تاريخ الإنشاء",
                                                    seats="المقاعد", tax="الرقم الضريبي", key="مفتاح API"),
        values=dict(VALUES, status="نشط", plan="الأعمال، فوترة سنوية", owner="دانة أوكافور", created="12 مارس 2025", seats="48 من 50"),
        not_set="غير محدد", copy="نسخ {}", copied_msg="تم نسخ {}", edit="تعديل", edit_label="تعديل {}", show="إظهار", show_label="إظهار {}",
        masked_sr="مخفي، ينتهي بـ {}", loading_label="جارٍ تحميل تفاصيل الحساب")),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="columns", options=[
        dict(id="columns", name="Columns", m={}),
        dict(id="stacked", name="Stacked", m=dict(layout="stacked")),
        dict(id="grid", name="Grid", m=dict(layout="grid"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="title", name="Title", m=dict(title_on=True), off=dict(title_on=False), on=True),
    dict(id="copy", name="Copy button", m=dict(copy_on=True), off=dict(copy_on=False), on=True),
    dict(id="edit", name="Edit buttons", m=dict(edit_on=True)),
    dict(id="secret", name="Masked value", m=dict(secret_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Terms", "say what each value is")
WIDTH_LABEL = "Panel width"
FORCE_FIRST = ("__copy", "__copy", "")   # hover, focus and pressed show on the copy button
ANATOMY_DEMO = dict(edit_on=True, secret_on=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__title": "top", "__term": "left", "__value": "right", "__copy": "right", "__edit": "right", "__badge": "right", "__text--empty": "right"}
ANATOMY_PICK = {"__title": 0, "__term": 2, "__value": 2, "__copy": 0, "__edit": 0, "__badge": 0, "__text--empty": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-description.js composes the same way; tools/check.py compares the two."""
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
    """What render-description.js needs to render exactly as render() does."""
    return dict(base=BASE, rows=ROWS, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long terms", why="A term like “Account identifier used on invoices” pushes every value out of line when the column sizes to it.",
         rule="Give the term column a fixed width (10em here) and let long terms wrap inside it; keep terms short in the first place.",
         ms=[CONTENT[0]["m"]]),
    dict(id="long-value", title="Long values, IDs and URLs", why="An ID or URL with no spaces runs straight out of the panel.",
         rule="Wrap values with overflow-wrap: anywhere, so unbroken strings break instead of overflowing; the copy button stays beside them.",
         ms=[dict(CONTENT[0]["m"], width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="German terms run 30–40% longer, and a term column sized for English wraps every row.",
         rule="Size the term column to translated terms, or switch to the stacked layout.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the term sits on the right and the buttons move to the left.",
         rule="Lay it out with grid and logical properties so it mirrors itself; keep IDs and numbers left-to-right inside.",
         ms=[CONTENT[2]["m"]]),
    dict(id="empty-values", title="Values that aren't set", why="A blank space after “Tax ID” looks like a loading bug, and a screen reader reads the term and then nothing.",
         rule="Never leave a value blank: say “Not set” in dimmed italics, and offer Edit when people can fill it in.",
         ms=[dict(unset=["plan", "owner", "seats", "tax"], edit_on=True)]),
    dict(id="numbers", title="Numbers", why="Proportional figures make 11 and 48 different widths, so counts and amounts don't line up from row to row.",
         rule="Use tabular figures for counts, amounts and IDs; write units in words (“48 of 50”), not as a bare fraction.",
         ms=[dict(layout="stacked")]),
    dict(id="dates", title="Dates", why="“3 days ago” goes stale in a tab left open, and a date only in a tooltip never reaches touch or screen reader users.",
         rule="Show the full date as text in a <time> element with a machine-readable datetime; add relative time beside it, never instead of it.",
         ms=[{}]),
    dict(id="narrow", title="Narrow panels", why="Two columns in a 320px side panel squeeze the values to a few characters per line.",
         rule="Columns and grid fall back to a stacked list below 400px of panel width, by a container query rather than the viewport.",
         ms=[dict(width="narrow"), dict(layout="grid", width="narrow")]),
    dict(id="copy", title="Copy buttons", why="An icon button named “Copy” is ambiguous on a page with six of them, and copying silently leaves people unsure it worked.",
         rule="Name it with its term (“Copy Account ID”), swap the icon to a check for a moment and announce “Account ID copied” in the status region.",
         ms=[dict(copied=True)]),
    dict(id="sensitive", title="Sensitive values", why="API keys and bank numbers shown in full end up in screenshots and screen shares.",
         rule="Mask all but the last four characters, say “Hidden, ends in 7f3a” to screen readers, and reveal with a Show button named with its term; its aria-pressed says whether the value is showing.",
         ms=[dict(secret_on=True)]),
    dict(id="status", title="Status values", why="A green word alone doesn't tell colour-blind people it's a status, and a coloured cell with no word tells nobody.",
         rule="Show the status as a badge with a dot and the word; the term gives the context.",
         ms=[{}]),
    dict(id="edit", title="Editing a value", why="Ten pencil icons named “Edit” are indistinguishable for screen reader users moving by button.",
         rule="Put one Edit button at the end of each editable row, named with its term (“Edit Plan”); read-only rows have none.",
         ms=[dict(edit_on=True)]),
    dict(id="headings", title="A title that's a heading", why="Detail pages stack several lists (Account, Billing, Security); without headings people can't jump between them.",
         rule="Title each list with a real heading at the right level and label the section with it (aria-labelledby).",
         ms=[{}, dict(title="Billing", values=dict(VALUES, plan="Invoice, net 30"))]),
    dict(id="list-or-table", title="List or table", why="Twenty records shown as twenty description lists can't be scanned or compared.",
         rule="Use a description list for one record's properties. For many records with the same properties, use a table.",
         ms=[dict(layout="grid")]),
    dict(id="loading", title="Loading", why="Values that pop in move every row below them, and a screen reader hears an empty list.",
         rule="Keep the terms, hold each value's place with a skeleton, mark the list aria-busy and announce loading once.",
         ms=[dict(loading=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the badge fill and the button backgrounds, so actions lose their edges.",
         rule="Under forced-colors: active give badges and buttons a border, and draw skeletons in GrayText.",
         ms=[dict(edit_on=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Shimmering skeletons can trigger discomfort for people with vestibular disorders.",
         rule="Under prefers-reduced-motion the skeletons hold still; the status region still says it's loading.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["The properties of one record: an account, an invoice, a user.",
         "A summary panel at the top of a detail page, or beside a selected row.",
         "Read-only settings with an Edit action per value."],
    avoid=[("Many records with the same properties", "a table"),
           ("Values people change in place, all at once", "a form"),
           ("A single headline number", "a stat"),
           ("Steps or instructions", "an ordered list")],
    anatomy=[("Title", "__title", "Optional", "A heading that names the list and labels the section."),
             ("Term", "__term", "Required", "What the value is, in a few words (<dt>)."),
             ("Value", "__value", "Required", "The value (<dd>): text, a date, a badge, or “Not set”."),
             ("Copy", "__copy", "Optional", "A button named “Copy <term>”; the status region confirms."),
             ("Edit", "__edit", "Optional", "A button named “Edit <term>” at the end of editable rows."),
             ("Status", "__badge", "Optional", "A badge with a dot and a word, for status values.")],
    keys=[("Tab", "Moves through the Copy, Show and Edit buttons in reading order; terms and values aren't stops."),
          ("Enter Space", "Press the focused button.")],
    sr=[("Entering the list", "“Account details, region; description list, 7 items”."),
        ("A pair", "“Account ID, ACC-20418” (term, then value)."),
        ("Not set", "“Tax ID, Not set”."),
        ("Copied", "“Account ID copied”, from the status region.")],
    responsive=[("Width", "Up to 560px; columns stack below 400px of panel width (container query)."),
                ("Long values", "Wrap anywhere, so IDs and URLs never overflow."),
                ("Zoom 200%", "Terms and values wrap; buttons keep a 28px target."),
                ("High contrast", "Badges and buttons keep a border; skeletons turn GrayText.")],
    dos=[(dict(unset=["tax"], not_set=""), "Don't leave a value blank.",
          dict(unset=["tax"]), "Do say “Not set”."),
         (dict(copy="Copy"), "Don't name every copy button “Copy”.",
          {}, "Do name it with its term."),
         (dict(values=dict(VALUES, created="3 days ago")), "Don't show only a relative date.",
          {}, "Do show the full date.")],
)
