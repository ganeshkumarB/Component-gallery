"""Command palettes, covered end to end: one anatomy on the native <dialog>, six looks, two platforms for the
shortcuts, three sizes, every state and the edge cases real products hit. Rendered by render() here and, in the
browser, by src/assets/js/render-palette.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <dialog class="palette-{look}[ --s|--l][ --busy]" aria-label data-ug="palette" [dir]>
            <div __search><svg __glass>[<span __scope aria-hidden data-label>Projects<svg __chev></span>]
              <input __input role="combobox" aria-label aria-expanded [aria-controls aria-activedescendant] aria-autocomplete="list">
              [<kbd __esc aria-hidden>Esc</kbd>]</div>
            [<div __list role="listbox" id aria-label[ aria-busy]>
               <div __group role="group" aria-labelledby><div __glabel role="presentation" id>Recent</div>
                 <div __option role="option" id [aria-selected="true"] [aria-keyshortcuts]>
                   [<span __icon><svg __glyph></span>]<span __text><span __label>…[<mark __mark>]</span>[<span __desc>]</span>
                   [<span __keys aria-hidden><kbd __kbd>⌘</kbd>…</span>]</div>…</div>…</div>]
            [<div __empty><p __etitle><p __ehelp></div>] [<div __loading><span __spin>Searching…</div>]
            [<div __foot><span __hint><kbd __kbd>↑</kbd>… to move</span>…</div>]
            <p __status role="status" data-results data-one data-none>4 results</p>
          </dialog>
Open it with dialog.showModal() on ⌘K or Ctrl K. Focus stays in the search field; aria-activedescendant points at
the active result, so the arrow keys move the highlight while people keep typing. patterns/palette.js filters,
moves, opens and clears; the native dialog traps focus, closes on Esc and returns focus to where it was.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
         "chev": '<path d="m9 6 6 6-6 6"/>',
         "file": '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4"/>',
         "folder": '<path d="M3 6h6l2 2h10v11H3z"/>',
         "home": '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>',
         "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
         "plus": '<path d="M12 5v14M5 12h14"/>',
         "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'}
# platform: key -> (what is shown, the aria-keyshortcuts name)
KEYMAP = {"mac": {"Mod": ["⌘", "Meta"], "Shift": ["⇧", "Shift"], "Alt": ["⌥", "Alt"]},
          "win": {"Mod": ["Ctrl", "Control"], "Shift": ["Shift", "Shift"], "Alt": ["Alt", "Alt"]}}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
A = "var(--accent, #2f62e8)"
LOOKS = [
    dict(id="classic", name="Classic", family="Standard", rules=[
        ".{c} { box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); }"],
     note="The reference palette: a 16px panel, a large search field, results in labelled groups with the description under the label."),
    dict(id="compact", name="Compact", family="Standard", rules=[
        ".{c} { --_r: 12px; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 12px 32px -12px rgba(16, 24, 40, .28); }",
        ".{c}__input { height: calc(44px * var(--_k)); font-size: calc(14px * var(--_fk)); }",
        ".{c}__option { min-height: calc(32px * var(--_k)); border-radius: 6px; }",
        ".{c}__icon { width: 20px; height: 20px; background: none; }",
        ".{c}__text { flex-direction: row; align-items: baseline; gap: 8px; }"],
     note="Single-line rows with the description beside the label: twice as many results on screen, for people who use it all day."),
    dict(id="accent", name="Accent", family="Bold", rules=[
        ".{c} { box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 24px 48px -16px rgba(16, 24, 40, .3); }",
        ".{c}__option[aria-selected=\"true\"] { background: " + A + "; color: var(--on-accent, #fff); }",
        ".{c}__option[aria-selected=\"true\"] :is(.{c}__desc, .{c}__icon) { background: transparent; color: inherit; }",
        ".{c}__option[aria-selected=\"true\"] .{c}__kbd { border-color: currentColor; background: transparent; color: inherit; }",
        ".{c}__option[aria-selected=\"true\"] .{c}__mark { text-decoration-color: currentColor; }",
        ".{c}:focus-within .{c}__option[aria-selected=\"true\"] { box-shadow: inset 0 0 0 2px " + A + ", inset 0 0 0 4px var(--on-accent, #fff); }"],
     note="The active result filled with the accent: the highlight is unmissable while people type fast and press Enter."),
    dict(id="spotlight", name="Spotlight", family="Spotlight", rules=[
        ".{c} { --_r: 18px; --_w: 600px; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 32px 64px -24px rgba(16, 24, 40, .35); }",
        ".{c}__search { padding-inline: calc(20px * var(--_k)); }",
        ".{c}__input { height: calc(64px * var(--_k)); font-size: calc(20px * var(--_fk)); }",
        ".{c}__option { min-height: calc(48px * var(--_k)); border-radius: 10px; }",
        ".{c}__icon { width: 36px; height: 36px; border-radius: 10px; background: color-mix(in srgb, " + A + " 12%, var(--bg, #fff)); color: " + A + "; }"],
     note="A large search field and roomy rows: for products where the palette is the front door, not a power-user extra."),
    dict(id="minimal", name="Minimal", family="Minimal", rules=[
        ".{c} { --_r: 10px; box-shadow: 0 0 0 1px var(--line, #e5e7eb); }",
        ".{c}__icon { width: 20px; background: none; }",
        ".{c}__glabel { font-size: calc(11px * var(--_fk)); font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }",
        ".{c}__option { border-radius: 6px; }"],
     note="A hairline and no shadow, plain icons, small caps group labels: sits quietly inside a panel or a docked sidebar."),
    dict(id="terminal", name="Terminal", family="Terminal", rules=[
        '.{c} { --bg: #0d1117; --bg-2: #161b22; --fg: #e6edf3; --muted: #9da7b3; --line: #30363d; --accent: #7ee787; --on-accent: #0d1117; box-shadow: 0 0 0 1px #30363d, 0 24px 48px -16px rgba(0, 0, 0, .5); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__glass { color: var(--accent, #2f62e8); }",
        '.{c}__glabel::before { content: "# " / ""; }',
        ".{c}__icon { background: none; }"],
     note="Fixed dark colours and a monospace face for developer tools; it sets its own colour variables, so it reads the same on any page."),
]
FAMILIES = ["Standard", "Bold", "Spotlight", "Minimal", "Terminal"]


def look_css(L):
    c = f"palette-{L['id']}"
    hi = "color-mix(in srgb, var(--fg, #111318) 7%, var(--bg, #fff))"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_w: 560px; --_r: 16px; position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: var(--_w); max-width: 100%; max-height: 100%; margin: 0; padding: 0; overflow: hidden; border: 0; border-radius: var(--_r); background: var(--bg, #fff); color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 1.4; text-align: start; }}",
        f".{c}:not([open]) {{ display: none; }}",
        f".{c} [hidden] {{ display: none; }}",
        f".{c}:modal {{ position: fixed; max-width: calc(100vw - 32px); max-height: min(560px, calc(100dvh - 32px)); margin: 12vh auto auto; animation: {c}-in .14s ease-out; }}",
        f".{c}::backdrop {{ background: rgba(15, 17, 21, .45); }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: scale(.98); }} }}",
        f".{c}__search {{ display: flex; flex: none; align-items: center; gap: 12px; padding: 0 calc(20px * var(--_k)); border-bottom: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__search:focus-within {{ box-shadow: inset 0 -2px 0 {A}; }}",
        f".{c}__glass {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__scope {{ display: inline-flex; flex: none; align-items: center; gap: 2px; height: 24px; padding: 0; padding-inline: 8px 4px; border-radius: 6px; background: var(--bg-2, #f4f5f7); font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; }}",
        f".{c}:dir(rtl) .{c}__chev {{ transform: scaleX(-1); }}",
        f".{c}__input {{ flex: 1; min-width: 0; height: calc(52px * var(--_k)); padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-size: calc(16px * var(--_fk)); }}",
        f".{c}__input::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__input:focus-visible {{ outline: 2px solid transparent; }}",
        f".{c}__list {{ flex: 1 1 auto; min-height: 0; max-height: calc(340px * var(--_k)); padding: 8px; overflow-y: auto; overscroll-behavior: contain; scroll-padding-block: 8px; }}",
        f".{c}__group + .{c}__group {{ margin-top: 4px; }}",
        f".{c}__glabel {{ padding: calc(12px * var(--_k)) 12px calc(4px * var(--_k)); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 600; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: 12px; min-height: calc(44px * var(--_k)); padding: 4px 12px; box-sizing: border-box; border-radius: 10px; cursor: pointer; }}",
        f".{c}__option:hover {{ background: color-mix(in srgb, var(--fg, #111318) 4%, var(--bg, #fff)); }}",
        f".{c}__option[aria-selected=\"true\"] {{ background: {hi}; }}",
        f".{c}:focus-within .{c}__option[aria-selected=\"true\"] {{ box-shadow: inset 0 0 0 2px {A}; }}",
        f".{c}__option:active {{ background: color-mix(in srgb, var(--fg, #111318) 11%, var(--bg, #fff)); }}",
        f".{c}__icon {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}",
        f".{c}__text {{ display: flex; flex: 1; flex-direction: column; min-width: 0; }}",
        f".{c}__label {{ overflow: hidden; font-weight: 500; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__desc {{ flex: 0 10 auto; min-width: 0; overflow: hidden; color: color-mix(in srgb, var(--muted, #666e7b) 78%, var(--fg, #111318)); font-size: calc(12.5px * var(--_fk)); text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__mark {{ background: none; color: inherit; font-weight: 700; text-decoration: underline 2px {A}; text-underline-offset: 3px; }}",
        f".{c}__keys {{ display: flex; flex: none; gap: 4px; margin-inline-start: auto; }}",
        f".{c}__kbd, .{c}__esc {{ display: inline-grid; place-items: center; box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 5px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; background: var(--bg, #fff); color: var(--muted, #666e7b); font: 500 11px/1 ui-monospace, \"SF Mono\", Menlo, monospace; }}",
        f".{c}__esc {{ flex: none; }}",
        f".{c}__empty {{ display: grid; gap: 4px; padding: calc(32px * var(--_k)) 24px; text-align: center; }}",
        f".{c}__etitle {{ margin: 0; font-weight: 600; overflow-wrap: anywhere; }}",
        f".{c}__ehelp {{ margin: 0; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); }}",
        f".{c}__loading {{ display: flex; align-items: center; justify-content: center; gap: 10px; padding: calc(28px * var(--_k)) 24px; color: var(--muted, #666e7b); }}",
        f".{c}__spin {{ flex: none; width: 16px; height: 16px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__foot {{ display: flex; flex: none; flex-wrap: wrap; gap: 4px 16px; padding: 12px calc(20px * var(--_k)); border-top: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); }}",
        f".{c}__hint {{ display: inline-flex; align-items: center; gap: 4px; }}",
        f".{c}__status {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--s {{ --_k: calc(.86 * var(--density, 1)); --_fk: .93; --_w: 480px; }}",
        f".{c}--l {{ --_k: calc(1.12 * var(--density, 1)); --_fk: 1.07; --_w: 640px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (max-width: 600px) {{ .{c}:modal {{ width: 100vw; max-width: none; height: 100dvh; max-height: none; margin: 0; border-radius: 0; }} .{c}:modal .{c}__list {{ max-height: none; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}:modal {{ animation: none; }} .{c}__spin {{ animation: none; border-inline-end-color: currentColor; opacity: .5; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__option[aria-selected=\"true\"] {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__search:focus-within {{ outline: 2px solid Highlight; outline-offset: -2px; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _g(name, *items):
    return dict(g=name, items=list(items))


def _i(icon, label, desc="", keys=None):
    it = dict(i=icon, l=label)
    if desc:
        it["d"] = desc
    if keys:
        it["k"] = keys
    return it


BASE = dict(
    title="Command palette", label="Search commands", placeholder="Search or jump to…", list_label="Results", esc="Esc",
    groups=[_g("Recent", _i("file", "Q3 invoice run", "Billing › Invoices"), _i("folder", "Onboarding revamp", "Project · 12 open tasks")),
            _g("Pages", _i("home", "Dashboard"), _i("gear", "Workspace settings", "", ["Mod", "Shift", "S"])),
            _g("Actions", _i("plus", "Create invoice", "", ["Mod", "Shift", "I"]), _i("user", "Invite people", "Send an invite by email", ["Mod", "Shift", "P"])),
            _g("People", _i("user", "Dana Whitfield", "Finance lead"))],
    typed_q="inv",
    typed=[_g("Pages", _i("file", "Invoices", "Billing"), _i("gear", "Invoice settings", "Workspace settings › Billing")),
           _g("Actions", _i("plus", "Create invoice", "", ["Mod", "Shift", "I"]), _i("user", "Invite people", "Send an invite by email", ["Mod", "Shift", "P"]))],
    scope_name="Projects", scope_label="Search projects",
    scoped=[_g("Projects", _i("folder", "Onboarding revamp", "12 open tasks", ["Alt", "1"]), _i("folder", "Billing redesign", "Archived", ["Alt", "2"]),
               _i("folder", "Mobile app 2.0", "4 open tasks"))],
    empty_q="refund polcy", empty_title="No results for “{q}”", empty_help="Check the spelling, or search all of Help Center.",
    loading="Searching…", results="{n} results", result_one="1 result",
    hints=[dict(k=["↑", "↓"], t="to move"), dict(k=["↵"], t="to open"), dict(k=["Esc"], t="to close")],
)


def _esc(s):
    return _h.escape(str(s))


def _svg(cls, s, name):
    return SVG.format(cls=cls, s=s, p=ICONS[name])


def _keys(m, k):
    km = KEYMAP["win" if m.get("platform") == "win" else "mac"]
    shown = [km[x][0] if x in km else x for x in k]
    aria = "+".join(km[x][1] if x in km else x for x in k)
    return shown, aria


def _mark(c, text, q):
    i = text.lower().find(q.lower()) if q else -1
    if i < 0:
        return _esc(text)
    return _esc(text[:i]) + f'<mark class="{c}__mark">' + _esc(text[i:i + len(q)]) + "</mark>" + _esc(text[i + len(q):])


def _option(c, uid, k, it, m, q, active):
    a = [f'class="{c}__option"', 'role="option"', f'id="{uid}-o{k}"']
    if k == active:
        a.append('aria-selected="true"')
    keys_on = bool(it.get("k")) and not m.get("no_keys")
    shown = []
    if keys_on:
        shown, aria = _keys(m, it["k"])
        a.append(f'aria-keyshortcuts="{_esc(aria)}"')
    s = ""
    if not m.get("no_icons"):
        s += f'<span class="{c}__icon">{_svg(c + "__glyph", 16, it["i"])}</span>'
    text = f'<span class="{c}__label">{_mark(c, it["l"], "" if m.get("no_mark") else q)}</span>'
    if it.get("d") and not m.get("no_desc"):
        text += f'<span class="{c}__desc">{_esc(it["d"])}</span>'
    s += f'<span class="{c}__text">{text}</span>'
    if keys_on:
        s += f'<span class="{c}__keys" aria-hidden="true">' + "".join(f'<kbd class="{c}__kbd">{_esc(x)}</kbd>' for x in shown) + "</span>"
    return f'<div {" ".join(a)}>{s}</div>'


def render(look, m, uid="cmd"):
    """HTML for one look in one state. m is BASE updated with the platform, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"palette-{look['id']}"
    mode = m.get("mode") or ""
    q = m["typed_q"] if mode in ("typed", "loading") else (m["empty_q"] if mode == "empty" else "")
    if mode == "typed":
        groups = m["typed"]
    elif mode == "scoped":
        groups = m["scoped"]
    elif mode in ("empty", "loading"):
        groups = []
    else:
        groups = m["groups"]
    n = sum(len(g["items"]) for g in groups)
    active = min(int(m.get("active") or 1), n)
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if mode == "loading":
        mods += f" {c}--busy"
    attrs = [f'class="{c}{mods}"', f'aria-label="{_esc(m["title"])}"', 'data-ug="palette"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<dialog {" ".join(attrs)}>']
    row = _svg(c + "__glass", 18, "search")
    label = m["label"]
    if mode == "scoped":
        row += f'<span class="{c}__scope" aria-hidden="true" data-label="{_esc(m["label"])}">{_esc(m["scope_name"])}{_svg(c + "__chev", 14, "chev")}</span>'
        label = m["scope_label"]
    ia = [f'class="{c}__input"', 'type="text"', 'role="combobox"', f'aria-label="{_esc(label)}"', f'aria-expanded="{"true" if n else "false"}"']
    if n:
        ia += [f'aria-controls="{uid}-list"', f'aria-activedescendant="{uid}-o{active}"']
    ia += ['aria-autocomplete="list"', 'autocomplete="off"', 'spellcheck="false"', f'placeholder="{_esc(m["placeholder"])}"']
    if q:
        ia.append(f'value="{_esc(q)}"')
    ia.append("autofocus")
    row += f'<input {" ".join(ia)}>'
    if not m.get("no_esc"):
        row += f'<kbd class="{c}__esc" aria-hidden="true">{_esc(m["esc"])}</kbd>'
    out.append(f'  <div class="{c}__search">{row}</div>')
    if n:
        flat = bool(m.get("flat"))
        out.append(f'  <div class="{c}__list" role="listbox" id="{uid}-list" aria-label="{_esc(m["list_label"])}"' + (' aria-busy="true"' if mode == "loading" else "") + '>')
        k = 0
        for gi, g in enumerate(groups, 1):
            if not flat:
                out.append(f'    <div class="{c}__group" role="group" aria-labelledby="{uid}-g{gi}"><div class="{c}__glabel" role="presentation" id="{uid}-g{gi}">{_esc(g["g"])}</div>')
            for it in g["items"]:
                k += 1
                out.append("      " + _option(c, uid, k, it, m, q, active))
            if not flat:
                out.append("    </div>")
        out.append("  </div>")
    if mode == "empty" and not m.get("empty_blank"):
        out.append(f'  <div class="{c}__empty"><p class="{c}__etitle">{_esc(m["empty_title"].replace("{q}", q))}</p><p class="{c}__ehelp">{_esc(m["empty_help"])}</p></div>')
    if mode == "loading":
        out.append(f'  <div class="{c}__loading"><span class="{c}__spin" aria-hidden="true"></span>{_esc(m["loading"])}</div>')
    if not m.get("no_foot"):
        hints = "".join(f'<span class="{c}__hint">' + "".join(f'<kbd class="{c}__kbd">{_esc(x)}</kbd>' for x in h["k"]) + f' {_esc(h["t"])}</span>' for h in m["hints"])
        out.append(f'  <div class="{c}__foot">{hints}</div>')
    if mode == "typed":
        st = m["result_one"] if n == 1 else m["results"].replace("{n}", str(n))
    elif mode == "empty":
        st = m["empty_title"].replace("{q}", q)
    elif mode == "loading":
        st = m["loading"]
    else:
        st = ""
    out.append(f'  <p class="{c}__status" role="status" data-results="{_esc(m["results"])}" data-one="{_esc(m["result_one"])}" data-none="{_esc(m["empty_title"])}">{_esc(st)}</p>')
    out.append("</dialog>")
    return "\n".join(out)


def named(html):
    """The dialog and its search field are labelled, and every result has text."""
    top = _re.search(r"<dialog [^>]*>", html)
    field = _re.search(r"<input [^>]*>", html)
    if not top or 'aria-label="' not in top.group(0) or not field or 'aria-label="' not in field.group(0):
        return False
    return all(_re.sub(r"<[^>]+>", "", o).strip() for o in _re.findall(r'role="option"[^>]*>(.*?)</div>', html, _re.S))


REQUIRED_CSS = (":not([open])", " [hidden]", "__option:hover", '__option[aria-selected="true"]', ":focus-within", "__option:active", "focus-visible", "__mark", "__kbd",
                "__glabel", "__scope", "__empty", "__loading", "__spin", "__status", ":modal", "::backdrop", "--s ", "--l ",
                "max-width: 600px", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="active", name="Active result", m=dict(active=4)),
    dict(id="typed", name="Typed", m=dict(mode="typed")),
    dict(id="scoped", name="Scoped", m=dict(mode="scoped")),
    dict(id="empty", name="No results", m=dict(mode="empty")),
    dict(id="loading", name="Loading", m=dict(mode="loading")),
]
PARITY_STATES = ("default", "typed", "scoped", "empty", "loading")

_LONG_GROUPS = [
    _g("Recent", _i("file", "Q3 invoice run for EMEA enterprise customers, with credit notes and late fees", "Billing › Invoices › Scheduled runs › Europe, Middle East and Africa"),
       _i("folder", "Onboarding revamp: self-serve setup for multi-entity workspaces", "Project · 12 open tasks · due 30 September")),
    _g("Pages", _i("home", "Dashboard"), _i("gear", "Workspace settings, members, roles and permissions", "", ["Mod", "Shift", "S"])),
    _g("Actions", _i("plus", "Create invoice from an approved quote and send it for signature", "", ["Mod", "Shift", "I"]),
       _i("user", "Invite people", "Send an invite by email to people outside your organisation", ["Mod", "Shift", "P"])),
    _g("People", _i("user", "Dana Whitfield-Okonkwo", "Finance lead, revenue operations and billing systems"))]
CONTENT = [
    dict(id="long", name="Long text", m=dict(groups=_LONG_GROUPS,
         typed=[_g("Pages", _i("file", "Invoices awaiting approval from the finance team before the month-end close", "Billing › Approvals"),
                   _i("gear", "Invoice settings: numbering, tax rates, payment terms and reminders", "Workspace settings › Billing › Invoices")),
                _g("Actions", _i("plus", "Create invoice from an approved quote", "", ["Mod", "Shift", "I"]),
                   _i("user", "Invite people", "Send an invite by email to people outside your organisation", ["Mod", "Shift", "P"]))],
         empty_q="refund policy for annual plans cancelled in the first 30 days")),
    dict(id="translated", name="Translated (+30%)", m=dict(
         title="Befehlspalette", label="Befehle durchsuchen", placeholder="Suchen oder springen zu…", list_label="Ergebnisse",
         groups=[_g("Zuletzt", _i("file", "Rechnungslauf Q3", "Abrechnung › Rechnungen"), _i("folder", "Onboarding-Überarbeitung", "Projekt · 12 offene Aufgaben")),
                 _g("Seiten", _i("home", "Übersicht"), _i("gear", "Arbeitsbereich-Einstellungen", "", ["Mod", "Shift", "S"])),
                 _g("Aktionen", _i("plus", "Rechnung erstellen", "", ["Mod", "Shift", "I"]), _i("user", "Personen einladen", "Einladung per E-Mail senden", ["Mod", "Shift", "P"])),
                 _g("Personen", _i("user", "Dana Whitfield", "Leitung Finanzen"))],
         typed_q="rech",
         typed=[_g("Seiten", _i("file", "Rechnungen", "Abrechnung"), _i("gear", "Rechnungseinstellungen", "Arbeitsbereich › Abrechnung")),
                _g("Aktionen", _i("plus", "Rechnung erstellen", "", ["Mod", "Shift", "I"]), _i("file", "Rechnung als PDF exportieren"))],
         scope_name="Projekte", scope_label="Projekte durchsuchen",
         scoped=[_g("Projekte", _i("folder", "Onboarding-Überarbeitung", "12 offene Aufgaben", ["Alt", "1"]), _i("folder", "Abrechnung neu", "Archiviert", ["Alt", "2"]),
                    _i("folder", "Mobile App 2.0", "4 offene Aufgaben"))],
         empty_q="Erstatungsrichtlinie", empty_title="Keine Ergebnisse für „{q}“", empty_help="Prüfen Sie die Schreibweise oder durchsuchen Sie das gesamte Hilfe-Center.",
         loading="Wird gesucht…", results="{n} Ergebnisse", result_one="1 Ergebnis",
         hints=[dict(k=["↑", "↓"], t="zum Bewegen"), dict(k=["↵"], t="zum Öffnen"), dict(k=["Esc"], t="zum Schließen")])),
    dict(id="rtl", name="Right to left", m=dict(
         dir="rtl", title="لوحة الأوامر", label="البحث في الأوامر", placeholder="ابحث أو انتقل إلى…", list_label="النتائج",
         groups=[_g("الأخيرة", _i("file", "دفعة فواتير الربع الثالث", "الفوترة › الفواتير"), _i("folder", "تجديد الإعداد", "مشروع · 12 مهمة مفتوحة")),
                 _g("الصفحات", _i("home", "لوحة المعلومات"), _i("gear", "إعدادات مساحة العمل", "", ["Mod", "Shift", "S"])),
                 _g("الإجراءات", _i("plus", "إنشاء فاتورة", "", ["Mod", "Shift", "I"]), _i("user", "دعوة أشخاص", "إرسال دعوة بالبريد الإلكتروني", ["Mod", "Shift", "P"])),
                 _g("الأشخاص", _i("user", "دانة الخطيب", "مسؤولة المالية"))],
         typed_q="فاتور",
         typed=[_g("الصفحات", _i("file", "قوالب الفاتورة", "الفوترة"), _i("gear", "إعدادات الفاتورة", "مساحة العمل › الفوترة")),
                _g("الإجراءات", _i("plus", "إنشاء فاتورة", "", ["Mod", "Shift", "I"]), _i("file", "تصدير الفاتورة PDF"))],
         scope_name="المشاريع", scope_label="البحث في المشاريع",
         scoped=[_g("المشاريع", _i("folder", "تجديد الإعداد", "12 مهمة مفتوحة", ["Alt", "1"]), _i("folder", "إعادة تصميم الفوترة", "مؤرشف", ["Alt", "2"]),
                    _i("folder", "تطبيق الجوال 2.0", "4 مهام مفتوحة"))],
         empty_q="سياسة الاسترداد", empty_title="لا توجد نتائج لـ «{q}»", empty_help="تحقق من الإملاء أو ابحث في مركز المساعدة بالكامل.",
         loading="جارٍ البحث…", results="{n} نتائج", result_one="نتيجة واحدة",
         hints=[dict(k=["↑", "↓"], t="للتنقل"), dict(k=["↵"], t="للفتح"), dict(k=["Esc"], t="للإغلاق")])),
]

CONTROLS = [
    dict(id="platform", name="Shortcuts", default="mac", options=[
        dict(id="mac", name="Mac", m={}),
        dict(id="win", name="Windows", m=dict(platform="win"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m={}, off=dict(no_icons=True), on=True),
    dict(id="desc", name="Descriptions", m={}, off=dict(no_desc=True), on=True),
    dict(id="keys", name="Shortcuts", m={}, off=dict(no_keys=True), on=True),
    dict(id="hints", name="Key hints", m={}, off=dict(no_foot=True, no_esc=True), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Search field", "names the palette and filters it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(mode="scoped")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__input": "top", "__scope": "left", "__glabel": "left", "__option": "left", "__desc": "bottom", "__keys": "right", "__foot": "bottom"}
ANATOMY_PICK = {}
JS = dict(file="palette.js", parts=["*"], required=True, note="Filtering, the arrow keys and Esc need", facts="filters, moves through the results and clears or closes on Esc")
# hover and pressed show on the second result; focus shows on the active one (where aria-activedescendant points)
FORCE_FIRST = ("__option", "__option", {"hover": '[id$="-o2"]', "active": '[id$="-o2"]', "focus": ""})


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-palette.js composes the same way; tools/check.py compares the two."""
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
    """What render-palette.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, keymap=KEYMAP,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long names", why="Records are named by people: invoice runs, projects and pages with whole sentences for names, and a row that wraps doubles the list.",
         rule="Keep every result to one line. The description truncates first, then the label; the full text stays in the accessible name.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German labels and hints run 30–40% longer, and a footer sized for “to move” wraps or clips.",
         rule="Let the footer hints wrap, size the palette by its width rather than its text, and translate the group labels and the result count.",
         ms=[CONTENT[1]["m"]]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the search icon, the scope chip, the shortcuts and the highlight all move to the other side.",
         rule="Lay it out with flex and logical properties, and mirror the scope chevron, so the palette mirrors itself.",
         ms=[CONTENT[2]["m"], dict(CONTENT[2]["m"], mode="scoped")]),
    dict(id="scroll", title="Many results", why="With hundreds of matches the active result moves below the fold, and people press ↓ into nothing they can see.",
         rule="Scroll the list inside the dialog and keep the active result in view (scrollIntoView with block: nearest). Show the best 20–50 and let typing narrow the rest.",
         ms=[dict(active=7)]),
    dict(id="grouping", title="Grouped results", why="Pages, actions and people in one flat list read as noise, and nobody knows whether Enter opens or does something.",
         rule="Group results under labels: Recent first, then Pages, Actions and People. role=\"group\" with aria-labelledby names each group for screen readers.",
         ms=[dict()]),
    dict(id="matching", title="Show what matched", why="Fuzzy search surfaces results that look unrelated, and people can't tell why “Invite people” answers “inv”.",
         rule="Highlight the matched characters with <mark>, in bold and underlined, never by colour alone.",
         ms=[dict(mode="typed")]),
    dict(id="shortcuts", title="Shortcuts per platform", why="⌘ means nothing on Windows, and Ctrl means something else on a Mac; a palette that shows the wrong one teaches the wrong habit.",
         rule="Show ⌘ ⇧ ⌥ on Mac and Ctrl, Shift, Alt elsewhere, and give the option aria-keyshortcuts so screen readers announce it.",
         ms=[dict(platform="win"), dict()]),
    dict(id="escape", title="Esc clears, then closes", why="People press Esc to start a new search, and a palette that closes loses their place.",
         rule="The first Esc clears the query; the next closes the palette. Stop the first one from reaching the dialog.",
         ms=[dict(mode="typed")]),
    dict(id="focus-return", title="Focus comes back", why="After the palette closes, keyboard users land at the top of the page and have to find their place again.",
         rule="Open it with showModal(): the browser returns focus to where it was on close. Opening a result moves focus to that page's main heading.",
         ms=[dict()]),
    dict(id="discoverability", title="Easy to find", why="A palette only reachable by ⌘K is invisible to everyone who doesn't already know it exists.",
         rule="Put a visible “Search… ⌘K” button in the header, and keep every command reachable from the normal navigation too.",
         ms=[dict()]),
    dict(id="mobile", title="On phones", why="A centred 560px dialog on a phone sits under the keyboard, with two results visible.",
         rule="Under 600px open it full screen, the search field at the top, so the list gets everything above the keyboard.",
         ms=[dict(width="narrow")]),
    dict(id="announce", title="Announce the count", why="Screen reader users type and hear nothing: they can't tell whether the list changed, or whether anything matched.",
         rule="Say the number of results in a polite status region once typing pauses, and “No results for …” when nothing matches.",
         ms=[dict(mode="typed")]),
    dict(id="empty", title="No results", why="A blank list after typing looks broken, and leaves people guessing whether to retype or give up.",
         rule="Say what was searched and what to try next: fewer words, the spelling, or a wider search.",
         ms=[dict(mode="empty")]),
    dict(id="loading", title="Slow results", why="Server-side search takes a moment, and results that pop in under the pointer get opened by mistake.",
         rule="Show “Searching…” in the status line with aria-busy on the results list (never on the dialog, which holds the status), keep the active result still until the new results settle, and debounce requests by about 150ms.",
         ms=[dict(mode="loading")]),
    dict(id="scope", title="Scoped search", why="Searching everything for “billing” returns pages, invoices and people; people often know they want a project.",
         rule="Offer scopes as a chip before the query (type “>” or pick one). Backspace in an empty field leaves the scope, and the field's label names it.",
         ms=[dict(mode="scoped")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the tinted highlight, so the active result disappears.",
         rule="Under forced-colors: active give the dialog a CanvasText border and the active result a Highlight outline.",
         ms=[dict()]),
    dict(id="reduced-motion", title="Reduced motion", why="The zoom-in on open and a spinning loader bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion open without the animation and show a still loader.",
         ms=[dict(mode="loading")]),
]

SPEC = dict(
    use=["Jumping to any page, record or setting by name in a large product.",
         "Running actions without hunting through menus: create, invite, export.",
         "People who live in the product and keep their hands on the keyboard."],
    avoid=[("The only way to reach a feature", "visible navigation; the palette is a shortcut"),
           ("Searching records by fields and filters", "a search page with filters"),
           ("Choosing one value in a form", "a select or combobox"),
           ("A few actions on one object", "a menu")],
    anatomy=[("Search field", "__input", "Required", "A combobox: typing filters the results and focus stays here."),
             ("Scope", "__scope", "Optional", "Narrows the search to one kind of thing; Backspace leaves it."),
             ("Group label", "__glabel", "Optional", "Recent, Pages, Actions, People; it names the group for screen readers too."),
             ("Result", "__option", "Required", "An option with an icon and a label; the active one is highlighted."),
             ("Description", "__desc", "Optional", "Where it lives or what it does; it truncates first."),
             ("Shortcut", "__keys", "Optional", "Shown per platform and announced through aria-keyshortcuts."),
             ("Key hints", "__foot", "Optional", "How to move, open and close.")],
    keys=[("⌘K / Ctrl K", "Opens the palette from anywhere except a text field or editor, where the shortcut stays with the field (often “insert link”); add data-keys=\"anywhere\" to take it there too. Focus lands in the search field."),
          ("↑ ↓", "Move the active result; the list scrolls to keep it in view."),
          ("Home / End", "Jump to the first or last result."),
          ("Enter", "Opens the active result and closes the palette."),
          ("Esc", "Clears the query; pressed again, closes the palette and returns focus."),
          ("Backspace", "In an empty field, leaves the scope.")],
    sr=[("Opening", "“Command palette, dialog. Search commands, combo box, expanded.”"),
        ("Moving", "Each result as it becomes active: “Create invoice, Command Shift I”."),
        ("Typing", "“4 results”, once typing pauses."),
        ("No results", "“No results for refund polcy”."),
        ("Loading", "“Searching…”.")],
    responsive=[("Width", "560px, never wider than the screen less 32px."),
                ("Phones", "Full screen under 600px; the list takes the space above the keyboard."),
                ("Long results", "One line each: the description truncates first, then the label."),
                ("Zoom 200%", "Rows grow with the text and the list scrolls inside the dialog."),
                ("High contrast", "A CanvasText border and a Highlight outline on the active result.")],
    dos=[(dict(no_foot=True, no_esc=True), "Don't leave the keys to guesswork.",
          dict(), "Do show how to move, open and close."),
         (dict(mode="empty", empty_blank=True), "Don't show an empty box.",
          dict(mode="empty"), "Do say nothing matched and what to try."),
         (dict(flat=True), "Don't mix pages, actions and people in one list.",
          dict(), "Do group them under labels."),
         (dict(mode="typed", no_mark=True), "Don't make people guess why a result matched.",
          dict(mode="typed"), "Do highlight what matched.")],
)
