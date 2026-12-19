"""Filter bars, covered end to end: one anatomy, six looks, two layouts, three sizes, the states a filtered table
goes through and the edge cases real data hits. Rendered by render() here and, in the browser, by
src/assets/js/render-filter.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="filter-{look}[ --compact][ --s|--l][ --empty]" role="search" aria-label="Filter invoices" [dir]>
            <div __row>
              <label __search><span __sr>Search invoices</span><svg __icon><input __input type="search"></label>
              [<label __view><span __sr>Saved view</span><select __select>…</select></label>]
              <button __add>Add filter</button>   (compact: Filters <span __n>3</span>)
              [<label __sort><span __sr>Sort by</span><select __select>…</select></label>]
            </div>
            [<ul __chips aria-label="Active filters">
               <li __chip><span __field>Status</span> <span __op>is</span> <span __value>Paid</span><button __remove aria-label="Remove filter Status is Paid"></li>
               [<li><button __more>+3 more</button></li>] <li><button __clear>Clear all</button></li>
             </ul>]
            [<p __count role="status">248 invoices</p>]
          </div>
The markup is plain HTML and CSS: the product's own script applies the filters, opens the field menu from Add filter
(which says so with aria-haspopup="menu" and keeps aria-expanded in step),
moves focus after a chip is removed and updates the count, which the status role announces.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
         "chev": '<path d="m6 9 6 6 6-6"/>',
         "plus": '<path d="M12 5v14M5 12h14"/>',
         "funnel": '<path d="M3 5h18l-7 8.5V19l-4 2v-7.5Z"/>',
         "x": '<path d="M17 7 7 17M7 7l10 10"/>'}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
ACCENT_INK = "color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318))"
LOOKS = [
    dict(id="plain", name="Plain", family="Neutral", rules=[
        ".{c}__chip { --_chip: var(--bg-2, #f4f5f7); --_chipline: var(--line, #e5e7eb); }"],
     note="The reference bar: the controls sit straight on the page above the table, and the chips are quiet grey."),
    dict(id="toolbar", name="Toolbar", family="Bar", rules=[
        ".{c} { --_muted: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--fg, #111318)); padding: calc(10px * var(--_k)) calc(12px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__chip { --_chip: var(--bg, #fff); --_chipline: var(--line, #e5e7eb); }"],
     note="A framed strip in the raised surface: it groups the controls with the table it sits on, like a table's own header."),
    dict(id="soft", name="Soft", family="Tinted", rules=[
        ".{c}__add { border-color: transparent; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); color: " + ACCENT_INK + "; }",
        ".{c}__add:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 16%, var(--bg, #fff)); }"],
     note="Chips and Add filter in a light tint of the accent: what's filtered stands out from the data under it."),
    dict(id="pill", name="Pill", family="Rounded", rules=[
        ".{c} { --_r: 999px; }",
        ".{c}__chip { --_chip: var(--accent, #2f62e8); --_chipline: var(--accent, #2f62e8); --_chipfg: var(--on-accent, #fff); }",
        ".{c}__select { padding-inline: 14px 32px; }"],
     note="Round controls and solid accent chips: for consumer-friendly admin tools where filters are the main way in."),
    dict(id="underline", name="Underline", family="Minimal", rules=[
        ".{c} { --_r: 0px; --_cr: 4px; }",
        ".{c}__search { border-width: 0 0 1px; background: transparent; padding-inline: 0 4px; }",
        ".{c}__add { border-color: transparent; background: transparent; padding-inline: 6px; color: " + ACCENT_INK + "; }",
        ".{c}__add:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); }",
        ".{c}__chip { --_chip: transparent; --_chipline: color-mix(in srgb, var(--fg, #111318) 28%, transparent); }"],
     note="An underlined search, a text button and square outlined tags: the lightest bar, for dense data screens."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_r: 0px; --_cr: 0px; --_field: var(--bg, #ffffff); --_ctl: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 60%, #84818b); padding: 12px; border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__search, .{c}__add, .{c}__select) { border-width: 2px; color: var(--fg, #111318); }",
        ".{c}__input { color: var(--fg, #111318); }",
        ".{c}__add:hover { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__chip { --_chip: #fde68a; --_chipline: var(--fg, #111318); --_chipfg: #111111; border-width: 2px; }",
        ".{c} :is(.{c}__clear, .{c}__more) { color: var(--fg, #111318); text-decoration: underline; }"],
     note="A cream panel with 2px frames, a hard shadow and yellow chips; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Neutral", "Bar", "Tinted", "Rounded", "Minimal", "Playful"]


def look_css(L):
    c = f"filter-{L['id']}"
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_r: 8px; --_cr: 999px; --_field: var(--bg, #fff); --_ctl: var(--muted, #666e7b); --_muted: var(--muted, #666e7b); display: flex; flex-wrap: wrap; align-items: center; gap: calc(10px * var(--_k)) 16px; box-sizing: border-box; width: 100%; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 1.4; }}",
        f".{c}__row {{ display: flex; flex: 1 1 420px; flex-wrap: wrap; align-items: center; gap: 8px; min-width: 0; }}",
        f".{c}__search {{ display: flex; flex: 1 1 200px; align-items: center; gap: 8px; box-sizing: border-box; min-width: 0; max-width: 360px; height: calc(36px * var(--_k)); padding: 0 10px; border: 1px solid var(--_ctl); border-radius: var(--_r); background: var(--_field); color: var(--_muted); cursor: text; }}",
        f".{c}__search:hover {{ border-color: color-mix(in srgb, var(--_ctl) 50%, var(--fg, #111318)); }}",
        f".{c}__search:focus-within {{ {ring} }}",
        f".{c}__icon {{ flex: none; width: 16px; height: 16px; }}",
        f".{c}__input {{ flex: 1; min-width: 0; height: 100%; padding: 0; border: 0; background: none; color: var(--fg, #111318); font: inherit; outline: none; }}",
        f".{c}__input::placeholder {{ color: var(--_muted); opacity: 1; }}",
        f".{c}__view, .{c}__sort {{ position: relative; display: inline-flex; max-width: 100%; }}",
        f".{c}__caret {{ position: absolute; inset-inline-end: 10px; top: 50%; translate: 0 -50%; color: var(--_muted); pointer-events: none; }}",
        f".{c}__select {{ appearance: none; box-sizing: border-box; max-width: 100%; height: calc(36px * var(--_k)); padding-block: 0; padding-inline: 10px 30px; border: 1px solid var(--_ctl); border-radius: var(--_r); background: var(--_field); color: var(--fg, #111318); font: inherit; cursor: pointer; }}",
        f".{c}__select:hover {{ border-color: color-mix(in srgb, var(--_ctl) 50%, var(--fg, #111318)); }}",
        f".{c}__select:focus-visible {{ {ring} }}",
        f".{c}__add {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; height: calc(36px * var(--_k)); padding: 0 calc(12px * var(--_k)); border: 1px solid var(--_ctl); border-radius: var(--_r); background: var(--_field); color: var(--fg, #111318); font: inherit; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }}",
        f".{c}__add:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__add:active {{ transform: translateY(1px); }}",
        f".{c}__add:focus-visible {{ {ring} }}",
        f".{c}__n {{ display: inline-grid; place-items: center; box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 6px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; }}",
        f".{c}__chips {{ display: flex; flex: 1 1 100%; flex-wrap: wrap; align-items: center; gap: 6px; order: 3; min-width: 0; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__chip {{ --_chip: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); --_chipline: color-mix(in srgb, var(--accent, #2f62e8) 32%, var(--line, #e5e7eb)); --_chipfg: var(--fg, #111318); display: inline-flex; align-items: center; gap: 4px; box-sizing: border-box; max-width: 100%; min-width: 0; height: calc(28px * var(--_k)); padding-inline: calc(10px * var(--_k)) 2px; border: 1px solid var(--_chipline); border-radius: var(--_cr); background: var(--_chip); color: var(--_chipfg); font-size: calc(13px * var(--_fk)); white-space: nowrap; }}",
        f".{c}__field {{ font-weight: 500; }}",
        f".{c}__value {{ min-width: 0; max-width: 28ch; overflow: hidden; font-weight: 600; text-overflow: ellipsis; }}",
        f".{c}__remove {{ display: grid; flex: none; place-items: center; width: 24px; height: 24px; padding: 0; border: 0; border-radius: var(--_cr); background: none; color: inherit; cursor: pointer; }}",
        f".{c}__remove:hover {{ background: color-mix(in srgb, currentColor 14%, transparent); }}",
        f".{c} :is(.{c}__more, .{c}__clear) {{ box-sizing: border-box; height: calc(28px * var(--_k)); padding: 0 8px; border: 0; border-radius: 6px; background: none; color: {ACCENT_INK}; font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; cursor: pointer; }}",
        f".{c} :is(.{c}__more, .{c}__clear):hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); }}",
        f".{c} :is(.{c}__remove, .{c}__more, .{c}__clear):focus-visible {{ {ring} }}",
        f".{c}__count {{ display: flex; align-items: center; gap: 8px; margin: 0 0 0 auto; margin-inline: auto 0; color: var(--_muted); font-size: calc(13px * var(--_fk)); font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}--empty .{c}__count {{ color: var(--fg, #111318); font-weight: 500; white-space: normal; }}",
        f".{c}__spin {{ width: 12px; height: 12px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--compact .{c}__search {{ max-width: none; }}",
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.22 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l .{c}__remove {{ width: 32px; height: 32px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__add {{ transition: none; }} .{c}__add:active {{ transform: none; }} .{c}__spin {{ animation-duration: 2.4s; }} }}",
        f"@media (forced-colors: active) {{ .{c} :is(.{c}__search, .{c}__select, .{c}__add, .{c}__chip) {{ border: 1px solid CanvasText; }} .{c}__n {{ border: 1px solid CanvasText; }} .{c} :is(.{c}__search:focus-within, .{c}__add:focus-visible, .{c}__remove:focus-visible, .{c}__clear:focus-visible) {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Filter invoices", search_label="Search invoices", placeholder="Search invoices", query="",
    add="Add filter", toggle="Filters", applied_sr=" applied", clear="Clear all", chips_label="Active filters",
    remove="Remove filter {f}", more="+{n} more", more_label="Show {n} more filters",
    filters=[["Status", "is", "Paid"], ["Region", "is any of", "EMEA, APAC"], ["Amount", "is over", "$5,000"]],
    extra=[["Customer", "contains", "North"], ["Due date", "is before", "31 Mar 2026"], ["Owner", "is", "Me"]],
    count="1,284 invoices", count_filtered="248 invoices", count_none="No invoices match these filters", updating="Updating results…",
    views_label="Saved view", views=["All invoices", "Overdue this quarter", "My customers"],
    sort_label="Sort by", sorts=["Newest first", "Oldest first", "Amount, high to low"],
)


def _select(c, cls, label, items):
    opts = "".join(f"<option>{_h.escape(x)}</option>" for x in items)
    return f'<label class="{c}__{cls}"><span class="{c}__sr">{_h.escape(label)}</span><select class="{c}__select">{opts}</select>{SVG.format(cls=c + "__caret", s=14, p=ICONS["chev"])}</label>'


def render(look, m, uid="filters"):
    """HTML for one filter bar in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"filter-{look['id']}"
    applied = bool(m.get("applied"))
    shown = m["filters"] + (m["extra"] if m.get("many") else [])
    mods = ""
    if m.get("compact"):
        mods += f" {c}--compact"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("empty"):
        mods += f" {c}--empty"
    attrs = [f'class="{c}{mods}"', 'role="search"', f'aria-label="{_h.escape(m["label"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__row">']
    out.append(f'    <label class="{c}__search"><span class="{c}__sr">{_h.escape(m["search_label"])}</span>{SVG.format(cls=c + "__icon", s=16, p=ICONS["search"])}'
               f'<input class="{c}__input" type="search" placeholder="{_h.escape(m["placeholder"])}" value="{_h.escape(m["query"])}"></label>')
    if m.get("views_on"):
        out.append("    " + _select(c, "view", m["views_label"], m["views"]))
    if m.get("compact"):
        n = f' <span class="{c}__n">{len(shown)}<span class="{c}__sr">{_h.escape(m["applied_sr"])}</span></span>' if applied else ""
        out.append(f'    <button class="{c}__add" type="button" aria-expanded="false">{SVG.format(cls=c + "__icon", s=16, p=ICONS["funnel"])}{_h.escape(m["toggle"])}{n}</button>')
    else:
        out.append(f'    <button class="{c}__add" type="button" aria-haspopup="menu" aria-expanded="false">{SVG.format(cls=c + "__icon", s=16, p=ICONS["plus"])}{_h.escape(m["add"])}</button>')
    if m.get("sort_on"):
        out.append("    " + _select(c, "sort", m["sort_label"], m["sorts"]))
    out.append("  </div>")
    if applied and not m.get("compact"):
        out.append(f'  <ul class="{c}__chips" aria-label="{_h.escape(m["chips_label"])}">')
        cap = 3 if m.get("many") and not m.get("expanded") else len(shown)
        for f in shown[:cap]:
            name = m["remove"].replace("{f}", f"{f[0]} {f[1]} {f[2]}")
            out.append(f'    <li class="{c}__chip"><span class="{c}__field">{_h.escape(f[0])}</span> <span class="{c}__op">{_h.escape(f[1])}</span> '
                       f'<span class="{c}__value">{_h.escape(f[2])}</span><button class="{c}__remove" type="button" aria-label="{_h.escape(name)}">{SVG.format(cls="", s=14, p=ICONS["x"])}</button></li>')
        if cap < len(shown):
            k = str(len(shown) - cap)
            out.append(f'    <li><button class="{c}__more" type="button" aria-label="{_h.escape(m["more_label"].replace("{n}", k))}">{_h.escape(m["more"].replace("{n}", k))}</button></li>')
        out.append(f'    <li><button class="{c}__clear" type="button">{_h.escape(m["clear"])}</button></li>')
        out.append("  </ul>")
    if m.get("count_on"):
        if m.get("loading"):
            text = f'<span class="{c}__spin" aria-hidden="true"></span>{_h.escape(m["updating"])}'
        elif m.get("empty"):
            text = _h.escape(m["count_none"])
        else:
            text = _h.escape(m["count_filtered"] if applied else m["count"])
        out.append(f'  <p class="{c}__count" role="status">{text}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The bar is a named search region, every field has a label and every button says what it does."""
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    fields = html.count("<input") + html.count("<select")
    return ('role="search" aria-label="' in html and html.count("<label") >= fields
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


REQUIRED_CSS = ("__search", "__add", "__chip", "__remove", "__clear", "__more", "__count", "__n ", ":hover", "focus-visible", ":active",
                "--compact", "--empty", "--s ", "--l ", "__spin", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="applied", name="Filtered", m=dict(applied=True)),
    dict(id="empty", name="No results", m=dict(applied=True, empty=True)),
    dict(id="loading", name="Updating", m=dict(applied=True, loading=True)),
]
PARITY_STATES = ("default", "applied", "empty", "loading")

CONTENT = [
    dict(id="long", name="Long values", m=dict(query="overdue enterprise renewals",
         filters=[["Customer", "is any of", "Northwind Traders International Holdings, Contoso Pharmaceuticals Europe"],
                  ["Billing region", "is any of", "Europe, Middle East and Africa (EMEA)"],
                  ["Amount due", "is between", "$5,000.00 and $250,000.00"]],
         count="1,284,903 invoices", count_filtered="24,817 invoices")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        label="Rechnungen filtern", search_label="Rechnungen durchsuchen", placeholder="Rechnungen durchsuchen",
        add="Filter hinzufügen", toggle="Filter", applied_sr=" aktiv", clear="Alle entfernen", chips_label="Aktive Filter",
        remove="Filter entfernen: {f}", more="+{n} weitere", more_label="{n} weitere Filter anzeigen",
        filters=[["Status", "ist", "Bezahlt"], ["Region", "ist eine von", "EMEA, APAC"], ["Betrag", "ist über", "5.000 $"]],
        extra=[["Kunde", "enthält", "Nord"], ["Fälligkeitsdatum", "ist vor", "31. März 2026"], ["Verantwortlich", "ist", "Ich"]],
        count="1.284 Rechnungen", count_filtered="248 Rechnungen", count_none="Keine Rechnungen passen zu diesen Filtern",
        updating="Ergebnisse werden aktualisiert…", views_label="Gespeicherte Ansicht",
        views=["Alle Rechnungen", "Überfällig in diesem Quartal", "Meine Kunden"],
        sort_label="Sortieren nach", sorts=["Neueste zuerst", "Älteste zuerst", "Betrag, absteigend"])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl",
        label="تصفية الفواتير", search_label="البحث في الفواتير", placeholder="البحث في الفواتير",
        add="إضافة عامل تصفية", toggle="عوامل التصفية", applied_sr=" نشطة", clear="مسح الكل", chips_label="عوامل التصفية النشطة",
        remove="إزالة عامل التصفية {f}", more="+{n} أخرى", more_label="عرض {n} عوامل تصفية أخرى",
        filters=[["الحالة", "هي", "مدفوعة"], ["المنطقة", "أي من", "EMEA، APAC"], ["المبلغ", "أكثر من", "5,000 $"]],
        extra=[["العميل", "يحتوي على", "نورث"], ["تاريخ الاستحقاق", "قبل", "31 مارس 2026"], ["المالك", "هو", "أنا"]],
        count="1,284 فاتورة", count_filtered="248 فاتورة", count_none="لا توجد فواتير تطابق عوامل التصفية هذه",
        updating="جارٍ تحديث النتائج…", views_label="العرض المحفوظ", views=["كل الفواتير", "المتأخرة هذا الربع", "عملائي"],
        sort_label="الترتيب حسب", sorts=["الأحدث أولاً", "الأقدم أولاً", "المبلغ، من الأعلى"])),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="bar", options=[
        dict(id="bar", name="Bar", m={}),
        dict(id="compact", name="Filters button", m=dict(compact=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="count", name="Result count", m=dict(count_on=True), on=True),
    dict(id="views", name="Saved view", m=dict(views_on=True)),
    dict(id="sort", name="Sort", m=dict(sort_on=True)),
    dict(id="many", name="Six filters", m=dict(many=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Search and Add filter", "always there")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(applied=True, views_on=True, sort_on=True, count_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__search": "top", "__view": "top", "__add": "top", "__sort": "top", "__chip": "bottom", "__remove": "bottom",
                 "__clear": "bottom", "__count": "right"}
ANATOMY_PICK = {}
FORCE_FIRST = ("__add", "__add", "")   # hover, focus and pressed are shown on Add filter


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-filter.js composes the same way; tools/check.py compares the two."""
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
    """What render-filter.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ON = dict(applied=True, count_on=True)
EDGES = [
    dict(id="long-values", title="Long values", why="Filters on customers and regions carry whole company names; one chip can push the rest off the screen.",
         rule="Keep the field and operator whole and end the value in an ellipsis at about 28 characters. The remove button's name carries the full filter.",
         ms=[dict(CONTENT[0]["m"], **_ON)], wide=True),
    dict(id="translation", title="30% longer when translated", why="German operators and actions run 30–40% longer, and a bar sized for English pushes Add filter onto its own line.",
         rule="Let the row and the chips wrap; never truncate a field name, an operator or a button.",
         ms=[dict(CONTENT[1]["m"], views_on=True, **_ON)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the search, the buttons, the chips and the count all mirror.",
         rule="Lay it out with flex and logical properties so it mirrors itself; the count moves to the left edge.",
         ms=[dict(CONTENT[2]["m"], **_ON)], wide=True),
    dict(id="many-filters", title="Many filters", why="Six or eight chips wrap onto three lines and push the table below the fold.",
         rule="Show the first three and a “+3 more” button that expands the rest in place; Clear all stays visible.",
         ms=[dict(many=True, **_ON)], wide=True),
    dict(id="remove-focus", title="Removing a chip", why="When the focused chip disappears, focus falls back to the top of the page and keyboard users lose their place.",
         rule="After a remove, move focus to the next chip's remove button, then the previous one, then Add filter when none are left.",
         ms=[dict(_ON)]),
    dict(id="announce", title="Announcing the result", why="Filters change the table silently; screen reader users can't tell whether anything happened.",
         rule="Put the result count in a role=\"status\" line and update it after every change: “248 invoices”.",
         ms=[dict(_ON)]),
    dict(id="no-results", title="No results", why="An empty table under three filters looks broken, and people don't know which filter to drop.",
         rule="Say no results match the filters, keep the chips visible with Clear all, and show the table's own empty state below.",
         ms=[dict(empty=True, **_ON)]),
    dict(id="url-state", title="Shareable filters", why="Filters that live only in memory are lost on reload and can't be sent to a colleague.",
         rule="Keep the search, the filters, the sort and the view in the URL; Back undoes the last change.",
         ms=[dict(views_on=True, sort_on=True, **_ON)], wide=True),
    dict(id="narrow", title="Narrow screens", why="A search, four controls and a row of chips don't fit a phone; the chips take more room than the results.",
         rule="Collapse to the search and a Filters button that shows how many are on and opens the filters in a sheet.",
         ms=[dict(compact=True, width="narrow", **_ON)]),
    dict(id="keyboard", title="Keyboard order", why="A bar where Tab jumps from the search to the table skips the chips, and a stray click target can't be reached at all.",
         rule="Tab follows the reading order: search, saved view, Add filter, sort, each remove button, Clear all. Every control is a real input, select or button.",
         ms=[dict(views_on=True, sort_on=True, **_ON)], wide=True),
    dict(id="saved-views", title="Saved views", why="People rebuild the same five filters every Monday, and each rebuild is a chance to get one wrong.",
         rule="Offer a saved view picker before the filters; changing a filter makes the view “Unsaved” instead of silently editing it.",
         ms=[dict(views_on=True, count_on=True)]),
    dict(id="search-and-filters", title="Search inside the filters", why="When search clears the filters (or ignores them), people get results that don't match what the chips say.",
         rule="Search narrows within the active filters, and the count reflects both.",
         ms=[dict(_ON, query="renewal")]),
    dict(id="loading", title="While results update", why="A table that blanks out on every keystroke flickers, and a count that says “0” while loading looks like no results.",
         rule="Keep the old rows until the new ones arrive and say “Updating results…” in the count, with a small spinner.",
         ms=[dict(loading=True, **_ON)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the chip fills and the field backgrounds, so chips become loose words.",
         rule="Under forced-colors: active give the search, the selects, Add filter and every chip a CanvasText border.",
         ms=[dict(_ON)]),
    dict(id="reduced-motion", title="Reduced motion", why="A spinning loader and buttons that shift on press are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion drop the press shift and slow the spinner right down.",
         ms=[dict(loading=True, **_ON)]),
]

SPEC = dict(
    use=["Narrowing a long table or list by a few fields: status, region, amount.",
         "Combining free-text search with structured filters.",
         "Showing which filters are on, so the result count makes sense."],
    avoid=[("Two or three fixed choices", "tabs or a segmented control"),
           ("Search across the whole product", "a command palette"),
           ("A one-off sort", "the table's column headers"),
           ("Dozens of conditions combined with and/or", "an advanced query builder")],
    anatomy=[("Search", "__search", "Required", "A labelled type=search field; it narrows within the filters."),
             ("Saved view", "__view", "Optional", "A select of named filter sets."),
             ("Add filter", "__add", "Required", "Opens the list of fields; on narrow screens it becomes Filters with a count."),
             ("Sort", "__sort", "Optional", "A select, when the table's headers can't sort."),
             ("Chip", "__chip", "Optional", "One active filter as a phrase: field, operator, value."),
             ("Remove", "__remove", "Optional", "A 24px button named “Remove filter Status is Paid”."),
             ("Clear all", "__clear", "Optional", "Removes every filter at once."),
             ("Result count", "__count", "Optional", "A role=\"status\" line that announces the new total.")],
    keys=[("Tab", "Search, saved view, Add filter, sort, then each chip's remove button and Clear all."),
          ("Enter / Space", "Press the focused button; Add filter opens the list of fields."),
          ("Esc", "Clears the search field (type=\"search\" does this natively)."),
          ("After a remove", "Focus moves to the next chip, or to Add filter when none are left.")],
    sr=[("The bar", "“Filter invoices, search landmark.”"),
        ("A remove button", "“Remove filter Status is Paid, button.”"),
        ("The count", "Announced politely after each change: “248 invoices.”"),
        ("Filters button", "“Filters 3 applied, button, collapsed.”")],
    responsive=[("Width", "The search grows to 360px; buttons and selects keep their size."),
                ("Narrow screens", "Filters button layout: the search plus a button with the count; the chips move into the sheet it opens."),
                ("Many filters", "Chips wrap; past three, “+3 more” keeps the bar to two lines."),
                ("Zoom 200%", "Everything wraps; values end in an ellipsis, never the field name."),
                ("High contrast", "Fields, buttons and chips keep CanvasText borders.")],
    dos=[(dict(compact=True, **_ON), "Don't hide which filters are on when there's room.",
          dict(_ON), "Do show each one as a chip."),
         (dict(_ON, filters=[["status", "=", "PAID"], ["region", "IN", "(EMEA,APAC)"], ["amount", ">", "5000"]]), "Don't show query syntax.",
          dict(_ON), "Do write each filter as a phrase."),
         (dict(_ON, count_filtered="Results updated"), "Don't announce a vague update.",
          dict(_ON), "Do say the new count."),
         (dict(views_on=True, sort_on=True, many=True, expanded=True, **_ON), "Don't let the chips push the table away.",
          dict(many=True, **_ON), "Do collapse past three.")],
)
