"""Search bars, covered end to end: one anatomy, six looks, two widths, three sizes, a scope picker, a shortcut hint,
a submit button, suggestions and a result line, every state and the edge cases of finding something. Rendered by
render() here and, in the browser, by src/assets/js/render-searchbar.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <form class="search-{look}[ --fill][ --size]" role="search">
            <label __label[ __label--hidden] for>      always there; hidden when the page makes the purpose plain
            <div __box>
              [<span __scopebox> <select __scope> <svg __caret> </span>]
              <svg __icon> | <span __spin>              the spinner takes the icon's place while results load
              <input __input type="search" id>          a combobox when suggestions are on
              <button __clear data-ug="search-clear">   hidden while the field is empty (CSS :placeholder-shown)
              [<kbd __kbd>]                             hidden once the field has focus or text
              [<button __submit type="submit">]
            </div>
            [<ul __list role="listbox"> <li __option role="option"> <mark> … [<span __meta>] </li> … </ul>]
            [<p __status role="status">]                result count, Searching… or no results, announced
          </form>
"""
import html as _h
import re as _re

SVG = ('<svg class="{c}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "chevron": '<path d="m6 9 6 6 6-6"/>'}


def svg(cls, name, size=16):
    return SVG.replace("{c}", cls).replace("{s}", str(size)).replace("{p}", ICONS[name])


_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# h: field height at size M. radius: the box's corners. box: the field at rest. hover / focus: the box under the pointer
# and while anything in it has focus. submit / submit_hover: the Search button. extra: further rules, {c} = the look.
LOOKS = [
    dict(id="classic", name="Classic", family="Boxed", h=40, radius="10px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         submit="border-radius: 7px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff);",
         submit_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 85%, #000);",
         note="A bordered field with the icon inside: the search most products need. The edge is --muted, so the field is findable at 3:1."),
    dict(id="pill", name="Pill", family="Rounded", h=40, radius="999px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="background: var(--bg, #fff);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--accent, #2f62e8), 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 22%, transparent);",
         submit="border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff);",
         submit_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 85%, #000);",
         note="Fully rounded and tinted, brightening on focus. Friendly in an app header or a help centre."),
    dict(id="hero", name="Hero", family="Rounded", h=52, radius="16px", size=16,
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 10px 30px -14px rgba(0, 0, 0, .35);",
         hover="box-shadow: 0 14px 34px -14px rgba(0, 0, 0, .45);",
         focus="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8), 0 10px 30px -14px rgba(0, 0, 0, .35);",
         submit="border-radius: 11px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff);",
         submit_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 85%, #000);",
         note="Big, raised and centred: when search is the page, as on a docs home or a marketplace. Pair it with the Search button."),
    dict(id="filled", name="Filled", family="Filled", h=40, radius="10px 10px 0 0",
         box="border-bottom: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7));",
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -1px 0 var(--accent, #2f62e8);",
         submit="border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff);",
         submit_hover="background: var(--fg-hover, #2a2d36);",
         note="A tinted field with a line under it, as in Material's filled field. The line carries the 3:1 edge the fill alone can't."),
    dict(id="underline", name="Underline", family="Minimal", h=40, radius="0", pad="2px 4px",
         box="border-bottom: 1px solid var(--muted, #666e7b);",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: 0 1px 0 var(--accent, #2f62e8);",
         submit="border-radius: 8px; background: transparent; color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8);",
         submit_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent);",
         note="Just a line: for a search that sits in a page heading or a sidebar and shouldn't look like a form."),
    dict(id="brutalist", name="Brutalist", family="Playful", h=44, radius="0",
         box="border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 3px 3px 0 var(--fg, #111318);",
         hover="box-shadow: 4px 4px 0 var(--fg, #111318);",
         focus="outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px;",
         submit="border: 2px solid #111318; border-radius: 0; background: #ffd60a; color: #111111;",
         submit_hover="background: #ffe14d;",
         note="Hard edges, a hard shadow and a yellow button. Loud on purpose: playful products, one per screen."),
]
FAMILIES = ["Boxed", "Rounded", "Filled", "Minimal", "Playful"]


def look_css(L):
    c = f"search-{L['id']}"
    B = f".{c}__box"
    pad = L.get("pad", "14px 5px")
    fs = L.get("size", 14)
    lines = [
        f".{c} {{ --_h: {L['h']}px; position: relative; width: 320px; max-width: 100%; box-sizing: border-box; color: var(--fg, #111318); font-size: {fs}px; line-height: 20px; }}",
        f".{c}--fill {{ width: 100%; }}",
        f".{c}__label {{ display: block; margin: 0 0 6px; font-size: 13px; font-weight: 600; line-height: 18px; }}",
        f".{c}__label--hidden, .{c}__scopelabel {{ {_HIDE} }}",
        f"{B} {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-height: var(--_h); padding-inline: {pad}; border-radius: {L['radius']}; {L['box']} transition: border-color .15s, box-shadow .15s, background-color .15s; }}",
        f".{c}__icon {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__input {{ flex: 1 1 auto; min-width: 0; height: calc(var(--_h) - 4px); margin: 0; padding: 0; border: 0; border-radius: 0; background: transparent; color: inherit; font: inherit; outline: none; appearance: none; }}",
        f".{c}__input::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__input::-webkit-search-cancel-button {{ appearance: none; }}",
        f".{c}__clear {{ display: grid; place-items: center; flex: none; width: 28px; height: 28px; margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}",
        f".{c}__clear:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__input:placeholder-shown ~ .{c}__clear {{ display: none; }}",
        f".{c}__kbd {{ flex: none; min-width: 22px; padding: 0 5px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; color: var(--muted, #666e7b); font: 500 12px/18px ui-monospace, SFMono-Regular, Menlo, monospace; text-align: center; }}",
        f"{B}:focus-within .{c}__kbd {{ display: none; }}",
        f".{c}__input:not(:placeholder-shown) ~ .{c}__kbd {{ display: none; }}",
        f".{c}__scopebox {{ position: relative; display: flex; flex: none; align-self: stretch; align-items: center; margin-inline-start: -6px; border-inline-end: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__scope {{ height: 100%; margin: 0; padding-block: 0; padding-inline: 6px 26px; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-weight: 500; cursor: pointer; appearance: none; }}",
        f".{c}__caret {{ position: absolute; inset-inline-end: 6px; pointer-events: none; color: var(--muted, #666e7b); }}",
        f".{c}__submit {{ flex: none; height: calc(var(--_h) - 12px); margin: 0; padding: 0 14px; border: 0; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; {L['submit']} transition: background-color .15s, scale .1s; }}",
        f".{c}__submit:hover {{ {L['submit_hover']} }}",
        f".{c}__submit:active {{ scale: .97; }}",
        f".{c}__clear:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}",
        f".{c}__submit:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__scope:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }}",
        f"{B}:hover:not(:has(.{c}__input:disabled)) {{ {L['hover']} }}",
        f"{B}:focus-within {{ {L['focus']} }}",
        f"{B}:has(.{c}__input:disabled) {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__input:disabled {{ cursor: not-allowed; }}",
        f".{c}__spin {{ flex: none; width: 16px; height: 16px; box-sizing: border-box; border: 2px solid color-mix(in srgb, var(--muted, #666e7b) 40%, transparent); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        f".{c}__list {{ margin: 8px 0 0; padding: 6px; list-style: none; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 12px 32px -8px rgba(16, 24, 40, .18), 0 2px 6px rgba(16, 24, 40, .05); }}",
        f".{c}__list[hidden] {{ display: none; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: 10px; min-height: 36px; padding: 0 10px; border-radius: 8px; cursor: pointer; }}",
        f".{c}__option:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f'.{c}__option[aria-selected="true"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }}',
        f".{c}__option[hidden] {{ display: none; }}",
        f".{c}__option mark {{ background: transparent; color: inherit; font-weight: 700; }}",
        f".{c}__meta {{ margin-inline-start: auto; color: var(--muted, #666e7b); font-size: 12px; }}",
        f'.{c}__option[aria-selected="true"] .{c}__meta {{ color: color-mix(in srgb, var(--muted, #666e7b) 60%, var(--fg, #111318)); }}',
        f".{c}__status {{ margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        # sizes
        f".{c}--s {{ --_h: {L['h'] - 8}px; font-size: 13px; }}",
        f".{c}--s .{c}__submit {{ padding-inline: 10px; font-size: 13px; }}",
        f".{c}--l {{ --_h: {max(L['h'], 48) + 4}px; font-size: 16px; }}",
        f".{c}--l .{c}__submit {{ padding-inline: 18px; font-size: 15px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ {B}, .{c}__submit {{ transition: none; }} .{c}__submit:active {{ scale: none; }} .{c}__spin {{ animation-duration: 2s; }} }}",
        f'@media (forced-colors: active) {{ {B} {{ border: 1px solid CanvasText; }} {B}:focus-within {{ outline: 2px solid Highlight; outline-offset: 1px; }} .{c}__submit {{ border: 1px solid ButtonText; }} .{c}__option[aria-selected="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__option[aria-selected="true"] .{c}__meta {{ color: HighlightText; }} .{c}__spin {{ border-top-color: Highlight; }} }}',
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Search projects", placeholder="Search projects", value="", clear_label="Clear search",
    scope_label="Search in", scopes=["All", "Projects", "People", "Files"], scope="All",
    shortcut="⌘K", keys="Meta+K", button="Search",
    suggestions=[dict(label="Design review", meta="Project"), dict(label="Design system audit", meta="Project"),
                 dict(label="Desktop app launch", meta="Milestone")],
    list_label="Suggestions", count=24, results="{n} results", searching="Searching…",
    empty_text="No results for “{q}”. Check the spelling or search everything.",
)


def _mark(label, q):
    if q and label.lower().startswith(q.lower()):
        return f"<mark>{_h.escape(label[:len(q)])}</mark>{_h.escape(label[len(q):])}"
    return _h.escape(label)


def render(look, m, uid="search"):
    """HTML for one look in one state. m is BASE updated with the width, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"search-{look['id']}"
    mods = ""
    if m.get("fill"):
        mods += f" {c}--fill"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"', 'role="search"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    dis = " disabled" if m.get("disabled") else ""
    hidden = "" if m.get("show_label") else f" {c}__label--hidden"
    out = [f'<form {" ".join(attrs)}>', f'  <label class="{c}__label{hidden}" for="{uid}-q">{_h.escape(m["label"])}</label>', f'  <div class="{c}__box">']
    if m.get("scope_on"):
        opts = "".join(f'<option{" selected" if s == m["scope"] else ""}>{_h.escape(s)}</option>' for s in m["scopes"])
        out += [f'    <span class="{c}__scopebox">',
                f'      <label class="{c}__scopelabel" for="{uid}-scope">{_h.escape(m["scope_label"])}</label>',
                f'      <select class="{c}__scope" id="{uid}-scope"{dis}>{opts}</select>',
                f'      {svg(c + "__caret", "chevron", 14)}', "    </span>"]
    if m.get("loading"):
        out.append(f'    <span class="{c}__spin" aria-hidden="true"></span>')
    else:
        out.append(f'    {svg(c + "__icon", "search", 16 if m.get("size") != "l" else 20)}')
    a = [f'class="{c}__input"', f'id="{uid}-q"', 'type="search"', 'name="q"', f'placeholder="{_h.escape(m["placeholder"])}"', 'autocomplete="off"']
    if m.get("value"):
        a.append(f'value="{_h.escape(m["value"])}"')
    if m.get("suggest"):
        a += ['role="combobox"', 'aria-expanded="true"', f'aria-controls="{uid}-list"', 'aria-autocomplete="list"', f'aria-activedescendant="{uid}-opt-0"']
    if m.get("shortcut_on"):
        a.append(f'aria-keyshortcuts="{m["keys"]}"')
    if m.get("disabled"):
        a.append("disabled")
    out.append(f'    <input {" ".join(a)}>')
    out.append(f'    <button class="{c}__clear" type="button" aria-label="{_h.escape(m["clear_label"])}" data-ug="search-clear"{dis}>{svg("", "x", 16).replace(" class=\"\"", "")}</button>')
    if m.get("shortcut_on"):
        out.append(f'    <kbd class="{c}__kbd" aria-hidden="true">{_h.escape(m["shortcut"])}</kbd>')
    if m.get("button_on"):
        out.append(f'    <button class="{c}__submit" type="submit"{dis}>{_h.escape(m["button"])}</button>')
    out.append("  </div>")
    if m.get("suggest"):
        out.append(f'  <ul class="{c}__list" id="{uid}-list" role="listbox" aria-label="{_h.escape(m["list_label"])}">')
        for i, s in enumerate(m["suggestions"]):
            sel = "true" if i == 0 else "false"
            meta = f'<span class="{c}__meta">{_h.escape(s["meta"])}</span>' if s.get("meta") else ""
            out.append(f'    <li class="{c}__option" id="{uid}-opt-{i}" role="option" aria-selected="{sel}"><span>{_mark(s["label"], m.get("value") or "")}</span>{meta}</li>')
        out.append("  </ul>")
    text = ""
    if m.get("loading"):
        text = m["searching"]
    elif m.get("noresults"):
        text = m["empty_text"].replace("{q}", m.get("value") or "")
    elif m.get("count_on"):
        text = m["results"].replace("{n}", str(m["count"]))
    if text:
        out.append(f'  <p class="{c}__status" role="status">{_h.escape(text)}</p>')
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The field has a label with text, the clear button an aria-label, and a listbox its own name."""
    ok = bool(_re.search(r'__label[^"]*" for="[^"]+">[^<]+</label>', html)) and 'data-ug="search-clear"' in html
    return ok and ('role="listbox"' not in html or 'role="listbox" aria-label="' in html)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", "focus-within", "focus-visible", ":disabled", ":placeholder-shown", "aria-selected", "--fill", "--s ", "--l ",
                "__label--hidden", "__spin", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="filled", name="Filled", m=dict(value="design review")),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="loading", name="Loading", m=dict(value="design", loading=True)),
    dict(id="noresults", name="No results", m=dict(value="desgin", noresults=True)),
]
PARITY_STATES = ("default", "filled", "loading")

CONTENT = [
    dict(id="long", name="Long label", m=dict(label="Search tickets, customers, orders and help articles",
                                             placeholder="Search tickets, customers, orders and help articles")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Projekte durchsuchen", placeholder="Projekte durchsuchen", clear_label="Suche löschen",
         scope_label="Suchen in", scopes=["Alle", "Projekte", "Personen", "Dateien"], scope="Alle", button="Suchen", list_label="Vorschläge",
         results="{n} Ergebnisse", searching="Suche läuft…", empty_text="Keine Ergebnisse für „{q}“. Prüfen Sie die Schreibweise oder durchsuchen Sie alles.",
         suggestions=[dict(label="Designprüfung", meta="Projekt"), dict(label="Design-System-Audit", meta="Projekt"), dict(label="Desktop-App-Start", meta="Meilenstein")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="ابحث في المشاريع", placeholder="ابحث في المشاريع", clear_label="مسح البحث",
         scope_label="البحث في", scopes=["الكل", "المشاريع", "الأشخاص", "الملفات"], scope="الكل", button="بحث", list_label="اقتراحات",
         results="{n} نتيجة", searching="جارٍ البحث…", empty_text="لا توجد نتائج لـ «{q}».",
         suggestions=[dict(label="مراجعة التصميم", meta="مشروع"), dict(label="تدقيق نظام التصميم", meta="مشروع"), dict(label="إطلاق تطبيق سطح المكتب", meta="مرحلة")])),
]

CONTROLS = [
    dict(id="width", name="Width", default="fit", options=[
        dict(id="fit", name="Fit", m={}),
        dict(id="fill", name="Fill", m=dict(fill=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="label", name="Visible label", m=dict(show_label=True)),
    dict(id="scope", name="Scope", m=dict(scope_on=True)),
    dict(id="shortcut", name="Shortcut hint", m=dict(shortcut_on=True)),
    dict(id="button", name="Search button", m=dict(button_on=True)),
    dict(id="suggest", name="Suggestions", js=True, m=dict(suggest=True, value="des")),
    dict(id="count", name="Result count", m=dict(count_on=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Label", "always in the markup")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__box", "__input", "")   # hover and focus land on the field's box, never on a suggestion or a button
JS = dict(file="searchbar.js", parts=["suggest"], note="Clear, Esc and moving through suggestions use",
          facts="clears the field, moves through suggestions with the arrow keys and closes or clears on Esc")
ANATOMY_DEMO = dict(show_label=True, scope_on=True, button_on=True, suggest=True, value="des")
ANATOMY_BOX = "__box"
ANATOMY_SIDES = {"__label": "top", "__scopebox": "top", "__icon": "bottom", "__input": "top", "__clear": "bottom",
                 "__submit": "top", "__list": "bottom", "__option": "left"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-searchbar.js composes the same way; tools/check.py compares the two."""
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
    """What render-searchbar.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long placeholder", why="A placeholder that lists everything you can search gets cut off, and it vanishes the moment you type.",
         rule="Keep the placeholder to a few words. Say what's searchable in the label or the empty results, not in the field.",
         ms=[dict(CONTENT[0]["m"], fill=True)]),
    dict(id="translation", title="30% longer when translated", why="German runs 30–40% longer, so a field and button sized to English squeeze the text.",
         rule="Let the button grow with its word and the field take the rest. Test the longest language at your narrowest width.",
         ms=[dict(CONTENT[1]["m"], button_on=True, show_label=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the icon, clear button and Search button all swap sides.",
         rule="Lay the box out with flex and logical properties so dir=\"rtl\" mirrors it. The magnifier doesn't flip.",
         ms=[dict(CONTENT[2]["m"], button_on=True, value="مراجعة")]),
    dict(id="label", title="A real label", why="A placeholder isn't a name: it disappears on typing and many screen readers skip it.",
         rule="Always keep a <label>. Hide it visually when the page makes the purpose plain, and put role=\"search\" on the form.",
         ms=[dict(show_label=True), {}]),
    dict(id="clear", title="Clearing the field", why="Selecting and deleting text is slow on a phone, and the browser's own × looks different everywhere.",
         rule="Show a named Clear button only when there's text, return focus to the field after it, and let Esc clear too.",
         ms=[dict(value="design review")]),
    dict(id="submit", title="Search as you type, or on Enter", why="Live results feel fast but run a query on every key; a button alone hides that Enter works.",
         rule="Live when results are cheap and local, with a short debounce. Otherwise submit on Enter and show the Search button.",
         ms=[dict(button_on=True), dict(count_on=True, value="design")]),
    dict(id="suggestions", title="Suggestions", why="A list under the field that the keyboard can't reach, or that steals focus, locks people out.",
         rule="Make the field a combobox: focus stays in it while ↑ ↓ move the highlighted suggestion (aria-activedescendant) and Enter picks it.",
         ms=[dict(suggest=True, value="des")]),
    dict(id="highlight", title="Show the match", why="In a list of similar results it's hard to see why each one matched.",
         rule="Bold the part of each suggestion that matches what was typed. Bold, not colour alone, so it reads in grey-scale.",
         ms=[dict(suggest=True, value="desi")]),
    dict(id="announce", title="Announce results", why="A screen reader user can't see the list change while they type.",
         rule="Keep one role=\"status\" line under the field and update it: Searching…, then 24 results or no results.",
         ms=[dict(count_on=True, value="design"), dict(loading=True, value="design")]),
    dict(id="loading", title="While it searches", why="A slow search with no sign of progress looks broken, and people type again.",
         rule="Swap the magnifier for a spinner and say Searching… in the status line. Keep the old results until new ones arrive.",
         ms=[dict(loading=True, value="design")]),
    dict(id="no-results", title="No results", why="An empty list is a dead end, and often the cause is a typo or the wrong scope.",
         rule="Repeat the query, suggest a fix (spelling, wider scope) and keep the text in the field so it can be edited.",
         ms=[dict(noresults=True, value="desgin")]),
    dict(id="scope", title="Search scope", why="People don't know whether the search covers this page, this project or everything.",
         rule="Show the scope inside the field as a small select when it can change; default to the widest one that's fast.",
         ms=[dict(scope_on=True), dict(scope_on=True, scope="People")]),
    dict(id="shortcut", title="Keyboard shortcut", why="Power users want to jump to search from anywhere, but a single-key shortcut fights with typing and screen readers.",
         rule="Use a modified shortcut (⌘K or Ctrl K) or / outside text fields, show it in the field, and declare it with aria-keyshortcuts.",
         ms=[dict(shortcut_on=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a filled or shadowed field loses its outline.",
         rule="Under forced-colors: active, draw the box with a CanvasText border, the focus ring and highlighted suggestion in Highlight.",
         ms=[dict(suggest=True, value="des")]),
    dict(id="reduced-motion", title="Reduced motion", why="A spinning loader and pressing animations can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the spinner turns slowly, and buttons don't scale; the Searching… text still says it's working.",
         ms=[dict(loading=True, value="design")]),
]

SPEC = dict(
    use=["Finding one item in a large set: projects, people, tickets or help articles.",
         "Narrowing a long list or table that people know the name of something in.",
         "The main way in, when search is the page (docs, marketplace, help centre)."],
    avoid=[("Picking a value from a known, short list", "a select"),
           ("Jumping to commands and pages from anywhere", "a command palette"),
           ("Narrowing by fixed attributes such as status or owner", "filters or chips"),
           ("Fewer than about ten items", "showing them all")],
    anatomy=[("Search form", "", "Required", "A <form role=\"search\">, so it's a search landmark and Enter submits it."),
             ("Label", "__label", "Required", "Names the field. It can be visually hidden, never removed."),
             ("Box", "__box", "Required", "Draws the field; its edge and focus ring are on the box, not the bare input."),
             ("Scope", "__scope", "Optional", "A small select for where to search."),
             ("Icon / spinner", "__icon", "Required", "The magnifier, replaced by a spinner while results load."),
             ("Input", "__input", "Required", "type=\"search\" for the right phone keyboard; a combobox when it has suggestions."),
             ("Clear", "__clear", "Required", "A named button, shown only when there's text."),
             ("Shortcut", "__kbd", "Optional", "Shows the shortcut until the field has focus or text."),
             ("Search button", "__submit", "Optional", "Shown when results come on Enter rather than as you type."),
             ("Suggestions", "__list", "Optional", "A listbox of options; the highlighted one is aria-selected."),
             ("Status", "__status", "Optional", "role=\"status\": the result count, Searching… or no results.")],
    keys=[("Tab", "Moves into the field, then Clear, then the Search button."),
          ("Enter", "Submits the search, or picks the highlighted suggestion."),
          ("↓ ↑", "With suggestions: moves the highlight. Focus stays in the field."),
          ("Esc", "Closes the suggestions; pressed again, clears the field."),
          ("⌘K or Ctrl K", "If your app binds it: moves focus to the field from anywhere.")],
    sr=[("Field", "“Search projects, search, edit text.” Inside the search landmark."),
        ("With suggestions", "“Search projects, combo box, expanded, has auto complete.”"),
        ("Highlighted", "“Design review, 1 of 3.” Read as the highlight moves."),
        ("Result count", "“24 results.” Announced by the status line, without moving focus."),
        ("Clear", "“Clear search, button.”")],
    responsive=[("Touch", "Size L gives a 56px field and a 44px Search button; Clear is a 28px target with room around it."),
                ("Under 480px", "Fill the width; drop the scope into a filter sheet and the shortcut hint, which phones don't use."),
                ("Phone keyboard", "type=\"search\" shows a Search key; Enter submits the form."),
                ("Zoom 200%", "The box grows with the text; the button keeps its word."),
                ("High contrast", "The box draws in CanvasText and focus in Highlight under forced colours.")],
    dos=[(dict(label="Search", placeholder="Type to search tickets, customers, orders, invoices and articles…"), "Don't put a manual in the placeholder.",
          dict(label="Search tickets", placeholder="Search tickets", show_label=True), "Do keep it short and the label real."),
         (dict(noresults=True, value="desgin", count_on=False), "Don't leave a no-results dead end…",
          dict(noresults=True, value="desgin", scope_on=True), "…do keep the query and offer a wider scope."),
         (dict(suggest=True, value="des", suggestions=[dict(label="Design review"), dict(label="Design system audit"), dict(label="Desktop app launch"), dict(label="Design QA"), dict(label="Design tokens"), dict(label="Designer onboarding"), dict(label="Desk booking")]),
          "Don't flood the list with suggestions.",
          dict(suggest=True, value="des"), "Do show a few, with what each one is."),
         ],
)
