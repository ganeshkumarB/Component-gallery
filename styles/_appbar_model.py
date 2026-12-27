"""Top app bars, covered end to end: one anatomy, six looks, three sizes, static or sticky, every state and the edge
cases a real app header hits. Rendered by render() here and, in the browser, by src/assets/js/render-appbar.js
(a line-for-line port; tools/check.py compares the two).

Anatomy:  <header class="bar-{look}[ --sticky][ --s|--l]" data-ug="appbar" [dir]>
            <a __skip href="#main">Skip to main content</a>
            [<p __env><span __envname>(icon) Staging</span><span>Changes here don't reach customers.</span></p>]
            <div __row>
              <button __ws title="Field Operations"><span __mark aria-hidden>FO</span><span __wsname>Field Operations</span><span __sr>, switch workspace</span> __chev</button>
              [<button __toggle aria-expanded aria-controls="{uid}-nav">(icon)<span __sr>Menu</span></button>
               <nav __nav id="{uid}-nav" aria-label="Main"><ul __links role="list"><li __item><a __link href [aria-current="page"]><span __text>…</span></a></li> …</ul></nav>]
              <div __tools>
                [<button __tool __tool--search aria-keyshortcuts="Control+K">(icon)<span __label>Search</span><kbd __kbd aria-hidden>Ctrl K</kbd></button>]
                [<button __tool __tool--bell aria-label="Notifications, 3 unread">(icon)<span __count aria-hidden>3</span></button>]
                [<button __tool __tool--help aria-label="Help">(icon)</button>]
                <button __tool __tool--account aria-label="Priya Nair, account"><span __avatar aria-hidden>PN</span></button>  (or <a __signin>)
              </div>
            </div>
          </header>
The bar answers to its own width (a container query), not the window's: below 880px search folds to its icon, below
720px the links fold behind the menu button (appbar.js flips aria-expanded; CSS shows the list as a second row), below
340px the workspace keeps only its mark and Help leaves the bar. Everything else is plain buttons and links.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "chev": '<path d="m7 10 5 5 5-5"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.7"/><path d="M12 17h.01"/>',
    "env": '<path d="M10 3h4M10.5 3v6L5 19a1.3 1.3 0 0 0 1.2 2h11.6a1.3 1.3 0 0 0 1.2-2l-5.5-10V3"/><path d="M7.5 15h9"/>',
}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Each look sets the private colours the anatomy reads (--_bg, --_fg, --_muted, --_hover, --_press, --_field, --_ring,
# --_cur, --_curbg, --_bar for the current-area underline, --_mark, --_av, --_badge …) and adds what is its own.
LOOKS = [
    dict(id="quiet", name="Quiet", family="Minimal", rules=[],
         note="The reference bar: the page colour, a hairline below, and the current area underlined at the bar's edge and set bold, so it isn't told by colour alone. Start here."),
    dict(id="surface", name="Soft surface", family="Minimal", rules=[
        ".{c} { --_bg: var(--bg-2, #f4f5f7); --_muted: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318)); --_hover: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); --_press: color-mix(in srgb, var(--fg, #111318) 11%, var(--bg-2, #f4f5f7)); --_curbg: var(--bg, #ffffff); --_bar: transparent; }",
        ".{c}__link[aria-current] { box-shadow: 0 1px 2px rgb(16 24 40 / .08), 0 0 0 1px var(--line, #e5e7eb); }"],
     note="A grey bar with the current area lifted onto the page colour like a tab of paper. Calm above white content; its grey text is darkened to keep 4.5:1 on the grey."),
    dict(id="accent", name="Brand accent", family="Brand", rules=[
        ".{c} { --_bg: var(--accent, #2f62e8); --_fg: var(--on-accent, #ffffff); --_muted: var(--on-accent, #ffffff); --_edge: transparent; --_hover: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); --_press: color-mix(in srgb, var(--accent, #2f62e8) 70%, var(--fg, #111318)); --_field: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); --_fline: color-mix(in srgb, var(--on-accent, #ffffff) 40%, transparent); --_ring: var(--on-accent, #ffffff); --_cur: var(--on-accent, #ffffff); --_bar: var(--on-accent, #ffffff); --_mark: var(--on-accent, #ffffff); --_onmark: var(--accent, #2f62e8); --_av: var(--on-accent, #ffffff); --_onav: var(--accent, #2f62e8); --_badge: var(--on-accent, #ffffff); --_onbadge: var(--accent, #2f62e8); }"],
     note="The bar in your brand colour, the way suites mark which product you're in. Everything on it is drawn in the on-accent colour, and hover darkens (lightens in dark mode) so text keeps 4.5:1."),
    dict(id="ink", name="Ink", family="Brand", rules=[
        ".{c} { --_bg: #101828; --_fg: #f2f4f7; --_muted: #a4adbd; --_edge: #101828; --_hover: #1d2939; --_press: #283548; --_field: #1d2939; --_fline: #344054; --_ring: #84a5ff; --_cur: #ffffff; --_curbg: #344054; --_bar: transparent; --_mark: #ffffff; --_onmark: #101828; --_av: #344054; --_onav: #ffffff; --_badge: #f97066; --_onbadge: #101828; }"],
     note="A dark bar with its own fixed colours: the chrome reads the same on light and dark pages and stays apart from the content. The current area is a filled tile; every text colour holds 4.5:1."),
    dict(id="island", name="Island", family="Panel", rules=[
        ".{c} { --_r: 999px; --_cur: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); --_curbg: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #ffffff)); --_bar: transparent; --_mark: var(--accent, #2f62e8); --_onmark: var(--on-accent, #ffffff); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; box-shadow: 0 1px 2px rgb(16 24 40 / .06), 0 8px 24px rgb(16 24 40 / .08); }",
        ".{c}__env { border-start-start-radius: 15px; border-start-end-radius: 15px; }"],
     note="A floating bar with round ends and a soft shadow, set in from the window: for map, board and canvas views where the content runs underneath. Put it in a container with 8–12px of padding."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_r: 0; --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); --_edge: var(--fg, #111318); --_hover: color-mix(in srgb, var(--bg, #ffffff) 85%, #a28002); --_press: color-mix(in srgb, var(--bg, #ffffff) 76%, #977a09); --_field: var(--bg, #ffffff); --_fline: var(--fg, #111318); --_ring: var(--fg, #111318); --_cur: #111111; --_curbg: #ffd23f; --_bar: transparent; --_mark: var(--fg, #111318); --_onmark: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_av: #ffd23f; --_onav: #111111; --_badge: var(--fg, #111318); --_onbadge: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); border-bottom-width: 3px; font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__link[aria-current] { box-shadow: inset 0 0 0 2px var(--fg, #111318); }",
        ".{c}__tool--search { border-width: 2px; }",
        ".{c} :is(.{c}__mark, .{c}__count, .{c}__kbd) { border-radius: 0; }",
        ".{c}__avatar { box-sizing: border-box; border: 2px solid var(--fg, #111318); border-radius: 0; }"],
     note="Cream, monospace, a heavy rule below and the current area in a yellow box. Its own colours in light mode and the page's in dark mode, for internal tools and playful products that want character."),
]
FAMILIES = ["Minimal", "Brand", "Panel", "Playful"]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"bar-{L['id']}"
    k = "var(--_k)"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_h: calc(56px * {k}); --_t: calc(36px * {k}); --_r: 10px; --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_edge: var(--line, #e5e7eb); --_hover: var(--bg-2, #f4f5f7); --_press: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); --_field: var(--bg, #ffffff); --_fline: var(--line, #e5e7eb); --_ring: var(--accent, #2f62e8); --_cur: var(--fg, #111318); --_curbg: transparent; --_bar: currentColor; --_mark: var(--fg, #111318); --_onmark: var(--bg, #ffffff); --_av: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #ffffff)); --_onav: color-mix(in srgb, var(--accent, #2f62e8) 70%, var(--fg, #111318)); --_badge: var(--danger, #b42318); --_onbadge: var(--on-danger, #ffffff); container-type: inline-size; position: relative; box-sizing: border-box; width: 100%; border-bottom: 1px solid var(--_edge); background: var(--_bg); color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}--sticky {{ position: sticky; inset-block-start: 0; z-index: 20; }}",
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.22 * var(--density, 1)); }}",
        f".{c}__skip {{ position: absolute; z-index: 30; inset-block-start: 8px; inset-inline-start: 8px; padding: 8px 12px; border-radius: 6px; background: var(--_fg); color: var(--_bg); font-weight: 600; text-decoration: none; {SR} }}",
        f".{c}__skip:focus, .{c}__skip--show {{ width: auto; height: auto; overflow: visible; clip-path: none; outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__env {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 10px; margin: 0; padding: calc(6px * {k}) calc(16px * {k}); border-bottom: 1px solid color-mix(in srgb, var(--warning, #b54708) 45%, transparent); background: color-mix(in srgb, var(--warning, #b54708) 14%, var(--bg, #ffffff)); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}",
        f".{c}__envname {{ display: inline-flex; align-items: center; gap: 6px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }}",
        f".{c}__env .{c}__icon {{ width: 16px; height: 16px; color: var(--warning, #b54708); }}",
        f".{c}__row {{ display: flex; align-items: center; gap: calc(4px * {k}); box-sizing: border-box; min-height: var(--_h); padding: calc(8px * {k}) calc(16px * {k}); }}",
        f".{c}__ws {{ flex: 0 1 auto; display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; min-width: 0; max-width: 240px; height: var(--_t); margin: 0; margin-inline-end: calc(8px * {k}); padding-block: 0; padding-inline: calc(4px * {k}) calc(8px * {k}); border: 0; border-radius: var(--_r); background: transparent; color: inherit; font: inherit; font-weight: 650; letter-spacing: -.01em; cursor: pointer; transition: background-color .12s; }}",
        f".{c}__ws--static {{ cursor: default; }}",
        f".{c}__mark {{ flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 8px; background: var(--_mark); color: var(--_onmark); font-size: 11px; font-weight: 700; letter-spacing: .02em; }}",
        f".{c}__wsname {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__chev {{ flex: none; width: 16px; height: 16px; color: var(--_muted); }}",
        f".{c}__toggle {{ display: none; flex: none; place-items: center; box-sizing: border-box; width: var(--_t); height: var(--_t); padding: 0; border: 0; border-radius: var(--_r); background: transparent; color: var(--_fg); cursor: pointer; transition: background-color .12s; }}",
        f".{c}__nav {{ flex: 0 1 auto; min-width: 0; }}",
        f".{c}__links {{ display: flex; align-items: center; gap: calc(2px * {k}); margin: 0; padding: 0; list-style: none; }}",
        f".{c}__item {{ display: flex; min-width: 0; }}",
        f".{c}__link {{ position: relative; display: flex; align-items: center; box-sizing: border-box; min-width: 0; height: var(--_t); padding: 0 calc(10px * {k}); border-radius: var(--_r); color: var(--_muted); font-weight: 500; text-decoration: none; white-space: nowrap; transition: background-color .12s, color .12s; }}",
        f".{c}__text {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; }}",
        f".{c}__link[aria-current] {{ background: var(--_curbg); color: var(--_cur); font-weight: 600; }}",
        f'.{c}__link[aria-current]::after {{ content: ""; position: absolute; inset-inline: calc(10px * {k}); inset-block-end: calc((var(--_t) - var(--_h)) / 2); height: 2px; border-radius: 2px; background: var(--_bar); }}',
        f".{c}__tools {{ flex: none; display: flex; align-items: center; gap: calc(4px * {k}); margin-inline-start: auto; }}",
        f".{c}__tool {{ position: relative; flex: none; display: inline-grid; place-items: center; box-sizing: border-box; width: var(--_t); height: var(--_t); padding: 0; border: 0; border-radius: var(--_r); background: transparent; color: var(--_muted); font: inherit; cursor: pointer; transition: background-color .12s, color .12s; }}",
        f".{c}__tool--search {{ display: inline-flex; gap: 8px; width: 200px; padding-inline: calc(10px * {k}) calc(6px * {k}); border: 1px solid var(--_fline); background: var(--_field); }}",
        f".{c}__label {{ flex: 1; overflow: hidden; text-align: start; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__kbd {{ flex: none; padding: 0 6px; border: 1px solid var(--_fline); border-radius: 6px; background: var(--_bg); color: var(--_muted); font: 500 11px/18px ui-monospace, \"SF Mono\", Menlo, monospace; white-space: nowrap; direction: ltr; unicode-bidi: isolate; }}",
        f".{c}__icon {{ flex: none; width: 20px; height: 20px; }}",
        f".{c}__count {{ position: absolute; inset-block-start: 1px; inset-inline-end: -2px; min-width: 18px; box-sizing: border-box; padding: 0 4px; border-radius: 999px; background: var(--_badge); box-shadow: 0 0 0 2px var(--_bg); color: var(--_onbadge); font-size: 11px; font-weight: 700; line-height: 16px; text-align: center; font-variant-numeric: tabular-nums; direction: ltr; unicode-bidi: isolate; }}",
        f".{c}__avatar {{ display: grid; place-items: center; width: calc(28px * {k}); height: calc(28px * {k}); border-radius: 50%; background: var(--_av); color: var(--_onav); font-size: 11px; font-weight: 700; letter-spacing: .02em; }}",
        f".{c}__avatar--loading {{ background: var(--_press); animation: {c}-pulse 1.1s ease-in-out infinite alternate; }}",
        f"@keyframes {c}-pulse {{ to {{ opacity: .4; }} }}",
        f".{c}__signin {{ display: inline-flex; align-items: center; box-sizing: border-box; height: var(--_t); padding: 0 calc(14px * {k}); border-radius: var(--_r); background: var(--_fg); color: var(--_bg); font-weight: 600; text-decoration: none; white-space: nowrap; }}",
        f".{c}__sr {{ {SR} }}",
        # states
        f".{c}__ws:is(button):hover {{ background: var(--_hover); }}",
        f".{c}__ws:is(button):active {{ background: var(--_press); }}",
        f".{c}__toggle:hover {{ background: var(--_hover); }}",
        f".{c}__toggle:active {{ background: var(--_press); }}",
        f".{c}__toggle[aria-expanded=\"true\"] {{ background: var(--_press); }}",
        f".{c}__link:hover:not([aria-current]) {{ background: var(--_hover); color: var(--_fg); }}",
        f".{c}__link:active:not([aria-current]) {{ background: var(--_press); color: var(--_fg); }}",
        f".{c}__tool:hover:not([aria-disabled=\"true\"]) {{ background: var(--_hover); color: var(--_fg); }}",
        f".{c}__tool:active:not([aria-disabled=\"true\"]) {{ background: var(--_press); color: var(--_fg); }}",
        f".{c}__tool[aria-disabled=\"true\"] {{ cursor: default; }}",
        f".{c}__signin:hover {{ text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__signin:active {{ transform: translateY(1px); }}",
        f":is(.{c}__ws, .{c}__toggle, .{c}__link, .{c}__signin):focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__tool:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # the bar answers to its own width, not the window's
        f"@container (max-width: 880px) {{ .{c}__tool--search {{ justify-content: center; width: var(--_t); padding: 0; border-color: transparent; background: transparent; }} .{c}__tool--search :is(.{c}__label, .{c}__kbd) {{ {SR} }} }}",
        f"@container (max-width: 720px) {{ .{c}__row {{ display: grid; grid-template-columns: minmax(0, max-content) auto minmax(0, 1fr) auto; grid-template-rows: minmax(calc(var(--_h) - 12px * {k}), auto); }} .{c}__ws {{ margin-inline-end: 0; }} .{c}__toggle {{ display: inline-grid; }} .{c}__nav {{ grid-column: 1 / -1; grid-row: 2; padding-block: 4px; }} .{c}__tools {{ grid-column: 4; grid-row: 1; }} .{c}__toggle[aria-expanded=\"false\"] + .{c}__nav {{ display: none; }} .{c}__links {{ flex-direction: column; align-items: stretch; }} .{c}__link {{ height: calc(40px * {k}); }} .{c}__link[aria-current]::after {{ inset-block: 8px; inset-inline: 0 auto; width: 3px; height: auto; }} }}",
        f"@container (max-width: 340px) {{ .{c}__ws .{c}__wsname {{ {SR} }} .{c}__tool--help {{ display: none; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ :is(.{c}__ws, .{c}__toggle, .{c}__link, .{c}__tool) {{ transition: none; }} .{c}__avatar--loading {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border-bottom: 1px solid CanvasText; }} .{c}__link[aria-current] {{ text-decoration: underline 2px; text-underline-offset: 6px; }} :is(.{c}__ws, .{c}__toggle, .{c}__link, .{c}__tool):hover {{ outline: 1px solid Highlight; outline-offset: -1px; }} :is(.{c}__skip, .{c}__ws, .{c}__toggle, .{c}__link, .{c}__tool, .{c}__signin):focus-visible {{ outline: 2px solid Highlight; }} :is(.{c}__tool--search, .{c}__kbd, .{c}__count, .{c}__avatar, .{c}__env, .{c}__signin) {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _links(*names):
    hrefs = ("/dispatch", "/work-orders", "/customers", "/reports")
    return [dict(text=t, href=h) for t, h in zip(names, hrefs)]


BASE = dict(skip="Skip to main content", target="#main",
            ws="Field Operations", mark="FO", ws_hint=", switch workspace",
            menu="Menu", aria="Main", current="/work-orders",
            links=_links("Dispatch", "Work orders", "Customers", "Reports"),
            search="Search", kbd="Ctrl K", keys="Control+K",
            notif="Notifications", notif_n="Notifications, {n} unread", notif_more="Notifications, more than 99 unread", n=3,
            help="Help", person="Priya Nair", initials="PN", account="{name}, account", account_loading="Account, loading",
            env="Staging", env_note="Changes here don't reach customers.", signin="Sign in",
            links_on=True, search_on=True, kbd_on=True, notif_on=True, help_on=True)


def esc(s):
    return _h.escape(str(s))


def _icon(c, name, cls="__icon"):
    return SVG.format(cls=f"{c}{cls}", p=ICONS[name])


def _bell(c, m):
    n = 0 if m.get("loading") else m["n"]
    if n > 99:
        return f'<button class="{c}__tool {c}__tool--bell" type="button" aria-label="{esc(m["notif_more"])}">{_icon(c, "bell")}<span class="{c}__count" aria-hidden="true">99+</span></button>'
    if n > 0:
        label = m["notif_n"].replace("{n}", str(n))
        return f'<button class="{c}__tool {c}__tool--bell" type="button" aria-label="{esc(label)}">{_icon(c, "bell")}<span class="{c}__count" aria-hidden="true">{n}</span></button>'
    return f'<button class="{c}__tool {c}__tool--bell" type="button" aria-label="{esc(m["notif"])}">{_icon(c, "bell")}</button>'


def _account(c, m):
    if m.get("loading"):
        return (f'<button class="{c}__tool {c}__tool--account" type="button" aria-label="{esc(m["account_loading"])}" aria-disabled="true">'
                f'<span class="{c}__avatar {c}__avatar--loading" aria-hidden="true"></span></button>')
    label = m["account"].replace("{name}", m["person"])
    return (f'<button class="{c}__tool {c}__tool--account" type="button" aria-label="{esc(label)}">'
            f'<span class="{c}__avatar" aria-hidden="true">{esc(m["initials"])}</span></button>')


def render(look, m, uid="appbar"):
    """HTML for one app bar in one state. m is BASE updated with the size, state, content and parts."""
    m = {**BASE, **m}
    c = f"bar-{look['id']}"
    out_ = m.get("signed_out")
    mods = ""
    if m.get("sticky"):
        mods += f" {c}--sticky"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"', 'data-ug="appbar"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<header {" ".join(attrs)}>']
    skip = f"{c}__skip {c}__skip--show" if m.get("skip_on") else f"{c}__skip"
    out.append(f'  <a class="{skip}" href="{esc(m["target"])}">{esc(m["skip"])}</a>')
    if m.get("env_on"):
        out.append(f'  <p class="{c}__env"><span class="{c}__envname">{_icon(c, "env")}{esc(m["env"])}</span><span>{esc(m["env_note"])}</span></p>')
    out.append(f'  <div class="{c}__row">')
    mark = f'<span class="{c}__mark" aria-hidden="true">{esc(m["mark"])}</span>'
    name = f'<span class="{c}__wsname">{esc(m["ws"])}</span>'
    if out_:
        out.append(f'    <span class="{c}__ws {c}__ws--static" title="{esc(m["ws"])}">{mark}{name}</span>')
    else:
        out.append(f'    <button class="{c}__ws" type="button" title="{esc(m["ws"])}">{mark}{name}'
                   f'<span class="{c}__sr">{esc(m["ws_hint"])}</span>{_icon(c, "chev", "__chev")}</button>')
    if m.get("links_on") and not out_:
        nid = f"{uid}-nav"
        out.append(f'    <button class="{c}__toggle" type="button" aria-expanded="{"true" if m.get("open") else "false"}" aria-controls="{nid}">'
                   f'{_icon(c, "menu")}<span class="{c}__sr">{esc(m["menu"])}</span></button>')
        out.append(f'    <nav class="{c}__nav" id="{nid}" aria-label="{esc(m["aria"])}">')
        out.append(f'      <ul class="{c}__links" role="list">')
        for it in m["links"]:
            a = ' aria-current="page"' if it["href"] == m["current"] else ""
            out.append(f'        <li class="{c}__item"><a class="{c}__link" href="{esc(it["href"])}"{a}><span class="{c}__text">{esc(it["text"])}</span></a></li>')
        out.append("      </ul>")
        out.append("    </nav>")
    out.append(f'    <div class="{c}__tools">')
    if m.get("search_on") and not out_:
        keys = f' aria-keyshortcuts="{esc(m["keys"])}"' if m.get("kbd_on") else ""
        kbd = f'<kbd class="{c}__kbd" aria-hidden="true">{esc(m["kbd"])}</kbd>' if m.get("kbd_on") else ""
        out.append(f'      <button class="{c}__tool {c}__tool--search" type="button"{keys}>{_icon(c, "search")}<span class="{c}__label">{esc(m["search"])}</span>{kbd}</button>')
    if m.get("notif_on") and not out_:
        out.append("      " + _bell(c, m))
    if m.get("help_on"):
        out.append(f'      <button class="{c}__tool {c}__tool--help" type="button" aria-label="{esc(m["help"])}">{_icon(c, "help")}</button>')
    if out_:
        out.append(f'      <a class="{c}__signin" href="/sign-in">{esc(m["signin"])}</a>')
    else:
        out.append("      " + _account(c, m))
    out.append("    </div>")
    out.append("  </div>")
    out.append("</header>")
    return "\n".join(out)


def named(html):
    """The bar is a <header>, its nav is labelled, and every button and link has a name: its text or an aria-label."""
    if _re.match(r'<header class="bar-', html) is None:
        return False
    if "<nav" in html and _re.search(r'<nav [^>]*aria-label="[^"]+"', html) is None:
        return False
    for tag, attrs, inner in _re.findall(r"<(button|a)\b([^>]*)>(.*?)</\1>", html, flags=_re.S):
        if _re.search(r'aria-label="[^"]+"', attrs):
            continue
        text = _re.sub(r"<svg\b.*?</svg>", "", inner, flags=_re.S)
        text = _re.sub(r'<(\w+)[^>]*aria-hidden="true"[^>]*>[^<]*</\1>', "", text)
        if not _re.sub(r"<[^>]+>", "", text).strip():
            return False
    return True


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("aria-current", "focus-visible", ":hover", ":active", 'aria-expanded="false"', 'aria-disabled="true"', "--sticky", "--s ", "--l ",
                "__skip:focus", "__env", "__count", "__avatar--loading", "__signin", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="open", name="Menu open", m=dict(open=True)),
    dict(id="loading", name="Account loading", m=dict(loading=True)),
    dict(id="signed-out", name="Signed out", m=dict(signed_out=True)),
]
PARITY_STATES = ("default", "open", "loading", "signed-out")

CONTENT = [
    dict(id="long", name="Long names", m=dict(
        ws="Field Operations, North America and Canada", mark="FO",
        links=_links("Dispatch board", "Work orders and inspections", "Customers and sites", "Reports and dashboards"),
        search="Search work orders, customers and sites", person="Priya Nair-Venkataraman",
        env_note="Data resets every Sunday at 02:00 UTC. Changes here don't reach customers.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        skip="Zum Hauptinhalt springen", ws="Außendienst", mark="AD", ws_hint=", Arbeitsbereich wechseln",
        menu="Menü", aria="Hauptnavigation",
        links=_links("Disposition", "Arbeitsaufträge", "Kundinnen und Kunden", "Berichte"),
        search="Suchen", kbd="Strg K",
        notif="Benachrichtigungen", notif_n="Benachrichtigungen, {n} ungelesen", notif_more="Benachrichtigungen, mehr als 99 ungelesen",
        help="Hilfe", account="{name}, Konto", account_loading="Konto wird geladen",
        env="Staging", env_note="Änderungen hier erreichen keine Kundschaft.", signin="Anmelden")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", skip="انتقل إلى المحتوى الرئيسي", ws="العمليات الميدانية", mark="ع", ws_hint="، تبديل مساحة العمل",
        menu="القائمة", aria="التنقل الرئيسي",
        links=_links("التوزيع", "أوامر العمل", "العملاء", "التقارير"),
        search="بحث", notif="الإشعارات", notif_n="الإشعارات، {n} غير مقروءة", notif_more="الإشعارات، أكثر من 99 غير مقروءة",
        help="المساعدة", person="بريا ناير", initials="ب ن", account="{name}، الحساب", account_loading="جارٍ تحميل الحساب",
        env="بيئة الاختبار", env_note="التغييرات هنا لا تصل إلى العملاء.", signin="تسجيل الدخول")),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="position", name="Position", default="static", options=[
        dict(id="static", name="Static", m={}),
        dict(id="sticky", name="Sticky", m=dict(sticky=True))]),
]

PARTS = [
    dict(id="links", name="Navigation links", m=dict(links_on=True), off=dict(links_on=False), on=True, js=True),
    dict(id="search", name="Search", m=dict(search_on=True), off=dict(search_on=False), on=True),
    dict(id="kbd", name="Shortcut hint", m=dict(kbd_on=True), off=dict(kbd_on=False), on=True),
    dict(id="notifications", name="Notifications", m=dict(notif_on=True), off=dict(notif_on=False), on=True),
    dict(id="help", name="Help", m=dict(help_on=True), off=dict(help_on=False), on=True),
    dict(id="env", name="Environment banner", m=dict(env_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Skip link, workspace, account", "always on")
WIDTH_LABEL = "Bar width"
JS = dict(file="appbar.js", parts=["links"], required=True, note="The narrow menu button needs",
          facts="opens and closes the links on narrow bars and shows ⌘K on Apple devices")
# hover, focus and pressed show on the first tool (search, or the next tool when search is off)
FORCE_FIRST = ("__tool", "__tool")
ANATOMY_DEMO = dict(links_on=True, search_on=True, kbd_on=True, notif_on=True, help_on=True, env_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__skip": "left", "__toggle": "top"}
ANATOMY_PICK = {"__link": 1}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-appbar.js composes the same way; tools/check.py compares the two."""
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
    """What render-appbar.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(links_on=True, search_on=True, kbd_on=True, notif_on=True, help_on=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-name", title="Long workspace names",
         why="Workspace and customer names are typed by admins and run long; a switcher that grows with them pushes the links and the account off the bar.",
         rule="Cap the switcher at 240px and end the name in an ellipsis. The full name stays in the button for screen readers, in its title for a pointer, and in the switcher's menu.",
         ms=[dict(CONTENT[0]["m"], **ON)], wide=True),
    dict(id="translation", title="30% longer when translated",
         why="“Customers” becomes “Kundinnen und Kunden” and Ctrl becomes Strg; a bar sized for English runs out of room in German.",
         rule="Set the width where the links fold for your longest language. Until then link names shrink with an ellipsis rather than wrap, and the shortcut hint shows the key as the keyboard labels it.",
         ms=[dict(CONTENT[1]["m"], **ON)], wide=True),
    dict(id="rtl", title="Right-to-left",
         why="In Arabic and Hebrew the workspace sits on the right and the account on the left; a bar built with left and right margins keeps them in the wrong corners, and “99+” can come out as “+99”.",
         rule="Use logical properties (margin-inline-start, inset-inline-end) so the whole bar mirrors, and isolate the count and the shortcut as left-to-right text.",
         ms=[dict(CONTENT[2]["m"], **ON)], wide=True),
    dict(id="narrow", title="Narrow bars",
         why="Four links, search, notifications, help and an avatar need about 900px; on a phone or a split screen they overflow or wrap into a second ragged row.",
         rule="The bar answers to its own width. Below 880px search keeps only its icon; below 720px the links fold behind a menu button (aria-expanded, aria-controls) that shows them as a list under the bar. On touch screens use size L for 44px targets.",
         ms=[dict(ON), dict(ON, open=True), dict(ON, size="l")]),
    dict(id="skip-link", title="Skip link first",
         why="The bar repeats on every page; keyboard and switch users tab through a dozen controls before reaching the content each time.",
         rule="Make “Skip to main content” the first focusable element, hidden until it has focus, and point it at the id of <main>.",
         ms=[dict(ON, skip_on=True)]),
    dict(id="landmarks", title="Header and nav landmarks",
         why="Screen reader users jump between landmarks; a bar built from divs, or a <header> inside <main>, gives them no banner to jump to, and two unnamed navs sound identical.",
         rule="Use one <header> as a direct child of <body> (that makes it the banner) and put the links in a <nav> with an aria-label; give a side navigation a different label.",
         ms=[dict(ON)]),
    dict(id="current-page", title="The current area",
         why="A current area shown only by colour is lost on colour-blind people and in high contrast, and screen readers don't announce it at all.",
         rule="Put aria-current=\"page\" on the link for the area people are in, sub-pages included, and show it with weight and an underline, a tile or a box, never hue alone.",
         ms=[dict(ON)], wide=True),
    dict(id="counts", title="Unread counts",
         why="A red “3” on a bell is silent to screen readers unless it's in the name, and “1,284” overflows the badge.",
         rule="Put the count in the button's name (“Notifications, 3 unread”), hide the badge text from screen readers, cap it at 99+ and drop the badge at zero.",
         ms=[dict(ON), dict(ON, n=128), dict(ON, n=0)]),
    dict(id="shortcut", title="The search shortcut",
         why="“Ctrl K” is wrong on a Mac and “Strg K” on a German keyboard; and inside a rich-text field Ctrl K often means insert link.",
         rule="Show the key as the platform names it and say it in aria-keyshortcuts (appbar.js swaps the hint on Apple devices). Let your command palette own the shortcut and open the same palette from the button; ignore it while focus is in a text field.",
         ms=[dict(ON), dict(ON, kbd="⌘ K", keys="Meta+K")], wide=True),
    dict(id="environment", title="Staging looks like production",
         why="People change real customer data in the wrong tab, or test in production, because the two environments look identical; a coloured stripe alone doesn't tell them apart for everyone.",
         rule="Name the environment in words above the bar, with an icon and a line on what it means. Show it on every page outside production and never in production.",
         ms=[dict(ON, env_on=True)]),
    dict(id="signed-out", title="Signed out",
         why="Before sign-in there is no workspace, no notifications and no account; a bar that shows them empty or broken invites clicks that bounce to a login page.",
         rule="Show the product, Help and a Sign in link, and nothing that needs an account. Keep the skip link and the header landmark.",
         ms=[dict(ON, signed_out=True)]),
    dict(id="loading", title="Account still loading",
         why="The session loads after the page; an avatar that pops in shifts the bar, and a button with no name yet reads as just “button”.",
         rule="Hold the avatar's place with a placeholder the same size, name the button “Account, loading” with aria-disabled, and leave the count out until it's known.",
         ms=[dict(ON, loading=True)]),
    dict(id="sticky", title="Sticky or static",
         why="A sticky bar keeps search and notifications in reach on long pages, but it covers anchors and focused fields as the page scrolls under it.",
         rule="Use sticky for long pages and tables and static for short ones. With sticky, set scroll-padding-top on the page to the bar's height so jump links and focused fields land below it.",
         ms=[dict(ON, sticky=True)]),
    dict(id="icon-names", title="Icon buttons need names",
         why="Bell, question mark and avatar are clear to most sighted users and meaningless to a screen reader without a name, and the avatar's initials alone don't say what it does.",
         rule="Name every icon-only button with aria-label (“Notifications”, “Help”, “Priya Nair, account”) and hide the icons and initials from screen readers.",
         ms=[dict(ON)]),
    dict(id="forced-colors", title="Windows high contrast",
         why="Forced colours remove fills, so the filled current area, the badge and the search field melt into the bar.",
         rule="Under forced-colors: active, underline the current link, outline the search field, badge and avatar in CanvasText, and draw focus in Highlight.",
         ms=[dict(ON)]),
]

SPEC = dict(
    use=["The bar across the top of every page of an app: where people are, search, notifications, help and their account.",
         "Two to six top-level areas people move between, such as Dispatch, Work orders, Customers and Reports.",
         "Alongside a side navigation: the bar keeps the global tools and the sidebar the pages (switch the links off)."],
    avoid=[("More than about six top-level areas", "side navigation"),
           ("Switching views of the same data", "tabs"),
           ("Actions on the current page (Save, Export)", "a page header or toolbar inside <main>"),
           ("Messages that come and go", "an alert or toast below the bar")],
    anatomy=[("Skip link", "__skip", "Required", "The first focusable element: hidden until focused, it jumps to <main>."),
             ("Environment", "__env", "Optional", "Names a non-production environment in words, above everything else."),
             ("Workspace switcher", "__ws", "Required", "Where people are. A button that opens the switcher (a Menu: add aria-haspopup and aria-controls)."),
             ("Menu button", "__toggle", "Optional", "Shown only on narrow bars; aria-expanded and aria-controls point at the nav."),
             ("Navigation", "__nav", "Optional", "A labelled <nav> of links; the current one carries aria-current=\"page\"."),
             ("Search", "__tool--search", "Optional", "Opens your command palette; shows its shortcut and folds to an icon when narrow."),
             ("Notifications", "__tool--bell", "Optional", "Its name carries the count; the badge caps at 99+."),
             ("Help", "__tool--help", "Optional", "Docs, shortcuts and support; a Menu or a link."),
             ("Account", "__tool--account", "Required", "Initials in a circle, named with the person; opens the account Menu.")],
    keys=[("Tab", "Skip link, workspace, menu button (narrow), each link, then search, notifications, help and account."),
          ("Enter", "On the skip link, moves focus to the main content. On a link, follows it."),
          ("Enter or Space", "Presses the focused button: opens the switcher, the narrow menu, search or the account menu."),
          ("Esc", "Closes the narrow menu and returns focus to the menu button (appbar.js)."),
          ("Ctrl K or ⌘K", "Opens your command palette, the same as pressing Search. The palette listens for it (palette.js), not the bar.")],
    sr=[("The bar", "“Banner” landmark, then “Main, navigation” for the links."),
        ("The workspace", "“Field Operations, switch workspace, button.”"),
        ("The menu button", "“Menu, collapsed, button”, then “expanded” once open."),
        ("The current area", "“Work orders, current page, link.”"),
        ("Notifications", "“Notifications, 3 unread, button.” At zero: “Notifications, button.”"),
        ("Search", "“Search, button.” Some screen readers also read the shortcut from aria-keyshortcuts."),
        ("While loading", "“Account, loading, dimmed button” (wording varies by screen reader).")],
    responsive=[("Wide (880px and up)", "Everything in one row; search shows its label and shortcut."),
                ("Medium (720–880px)", "Search keeps only its icon; the links stay in the row and shrink with an ellipsis."),
                ("Narrow (below 720px)", "The links fold behind the menu button and open as a list under the bar."),
                ("Very narrow (below 340px)", "The workspace keeps only its mark (its name stays in the button for screen readers), and Help leaves the bar: put it in the account menu."),
                ("Zoom 200%", "The bar measures itself, so zoom folds it the same way as a narrow window."),
                ("High contrast", "The current link is underlined; badge, avatar and search keep a CanvasText edge.")],
    dos=[(dict(ON), "Don't let staging look like production.",
          dict(ON, env_on=True), "Do name the environment in words above the bar."),
         (dict(ON, size="s"), "Don't shrink the targets on touch screens.",
          dict(ON, size="l"), "Do use size L for 44px targets."),
         (dict(ON), "Don't repeat the side navigation's pages in the bar.",
          dict(ON, links_on=False), "Do keep the bar for global tools when there's a side navigation."),
         ],
)
