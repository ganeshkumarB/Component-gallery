"""List rows, covered end to end: one anatomy, seven looks, link or static rows, three leading slots, dividers or
spacing, three densities, every state and the edge cases real records hit. Rendered by render() here and, in the
browser, by src/assets/js/render-list.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="list-{look}[ --compact|--comfortable][ --spacing]" data-ug="list" [dir]>
            [<div __head><h3 __title id>Inbox</h3><p __total>4 conversations</p></div>]
            <ul __list role="list" aria-labelledby|aria-label>
              <li __row[ __row--unread][ __row--off]>
                [<label __box><input __check type="checkbox" aria-label|id></label>]
                [<span __lead aria-hidden>PN</span> | <span __lead __lead--icon><svg></span>]
                <div __main>
                  <p __primary>[<span __dot>]<a __link href aria-describedby> | <label __pick for> | text</p>
                  [<p __secondary id>] | [<p __reason id>]
                </div>
                [<div __meta><time __time datetime><span __flags><span __status>…</span><span __count>…</span></span></div>]
                [<button __menu aria-label>]
              </li>
            </ul>
            [<div __foot><p __shown id role="status"></p><button __btn aria-describedby>Load more</button></div>]
          </div>
One link per row, in the primary line, stretched over the row with ::after; the checkbox and the menu button sit
above the stretched area, so nothing interactive is nested. Selection is a real checkbox. Lines cut to one with an
ellipsis; the full text stays in the markup, and list.js adds it as a tooltip where a line is cut.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"dots": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
         "msg": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
         "file": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>',
         "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
         "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Each look mostly re-points the private variables the base rules read (--_line, --_hover, --_sel ...).
LOOKS = [
    dict(id="hairline", name="Hairline", family="Classic", rules=[
        ".{c}__head { border-bottom: 1px solid var(--_line); }",
        ".{c}__foot { border-top: 1px solid var(--_line); }"],
     note="The reference list: full-width hairlines between rows and no box, so it sits on any surface. The default for inboxes and member lists."),
    dict(id="boxed", name="Boxed", family="Contained", rules=[
        ".{c} { --_bg: var(--bg, #ffffff); border: 1px solid var(--_line); border-radius: 14px; overflow: hidden; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__head { border-bottom: 1px solid var(--_line); background: var(--bg-2, #f4f5f7); }",
        ".{c}__foot { border-top: 1px solid var(--_line); }",
        ".{c}--spacing { --_bg: transparent; border: 0; border-radius: 0; overflow: visible; box-shadow: none; }",
        ".{c}--spacing .{c}__head { border-bottom: 0; background: none; }",
        ".{c}--spacing .{c}__foot { border-top: 0; }"],
     note="A bordered box with a tinted header strip: the usual SaaS panel, at home beside forms and other content on a settings page."),
    dict(id="inset", name="Inset dividers", family="Grouped", rules=[
        ".{c} { --_bg: var(--bg-2, #f4f5f7); --_hover: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); --_press: color-mix(in srgb, var(--fg, #111318) 11%, var(--bg-2, #f4f5f7)); --_sel: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg-2, #f4f5f7)); --_selhover: color-mix(in srgb, var(--accent, #2f62e8) 18%, var(--bg-2, #f4f5f7)); padding-block: 6px; border-radius: 16px; }",
        ".{c}__row { --_i1: 0px; --_i2: 0px; }",
        ".{c}__row:has(.{c}__box) { --_i1: calc((var(--_box) + 16px) / 2 + var(--_gap)); }",
        ".{c}__row:has(.{c}__lead) { --_i2: calc(var(--_av) + var(--_gap)); }",
        ".{c}:not(.{c}--spacing) .{c}__row + .{c}__row { border-top: 0; }",
        '.{c}:not(.{c}--spacing) .{c}__row + .{c}__row::before { content: ""; position: absolute; top: 0; inset-inline: calc(var(--_px) + var(--_i1) + var(--_i2)) 0; border-top: 1px solid var(--_line); }',
        ".{c}__title { color: var(--_muted); font-size: 12px; letter-spacing: .04em; text-transform: uppercase; }",
        ".{c}--spacing { padding: 8px; }"],
     note="Grouped like a settings screen: a tinted panel whose dividers start at the text, so avatars read as one column. For settings, side panels and short lists."),
    dict(id="rail", name="Accent rail", family="Surface", rules=[
        '.{c}__row::before { content: ""; position: absolute; inset-block: 0; inset-inline-start: 0; width: 3px; border-start-start-radius: var(--_rowr); border-end-start-radius: var(--_rowr); background: transparent; transition: background-color .12s; }',
        ".{c}__row--unread { background: color-mix(in srgb, var(--accent, #2f62e8) 5%, transparent); }",
        ".{c}__row:has(.{c}__link, .{c}__pick):hover:not(.{c}__row--unread)::before { background: color-mix(in srgb, var(--accent, #2f62e8) 40%, transparent); }",
        ".{c}__row--unread::before, .{c}__row:has(.{c}__check:checked)::before { background: var(--accent, #2f62e8); }"],
     note="A 3px accent rail on the start edge marks unread and selected rows, so a triage queue (support, approvals) shows what's new and what's picked at a glance."),
    dict(id="ledger", name="Ledger", family="Minimal", rules=[
        ".{c} { --_rr: 0px; font-variant-numeric: tabular-nums; }",
        ".{c}:not(.{c}--spacing) .{c}__row + .{c}__row { border-top-style: dashed; }",
        ".{c}--spacing .{c}__row { border-style: dashed; }",
        ".{c}__head { border-bottom: 2px solid var(--fg, #111318); }",
        ".{c}__title { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; }",
        '.{c} :is(.{c}__time, .{c}__count, .{c}__total, .{c}__shown) { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__status { border-radius: 3px; font-size: 11px; letter-spacing: .05em; text-transform: uppercase; }",
        ".{c}__lead { border: 1px solid var(--_line); border-radius: 4px; background: none; color: var(--_fg); }",
        ".{c}__count { border-radius: 3px; background: var(--fg, #111318); color: var(--bg, #ffffff); }"],
     note="Monospaced times and counts, dashed rules and uppercase statuses: activity feeds, audit logs and integration lists that people read like a record."),
    dict(id="dark", name="Dark", family="Contained", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .1); --_bg: #14161c; --_cardbg: #1b1e26; --_hover: rgba(255, 255, 255, .05); --_press: rgba(255, 255, 255, .09); --_sel: rgba(143, 176, 255, .14); --_selhover: rgba(143, 176, 255, .2); --_ring: #8fb0ff; padding-block: 6px; border-radius: 14px; box-shadow: 0 0 0 1px rgba(255, 255, 255, .07); }",
        ".{c}__lead { background: rgba(143, 176, 255, .16); color: #c9d7ff; }",
        ".{c}__lead--icon { background: rgba(255, 255, 255, .08); color: var(--_muted); }",
        ".{c} :is(.{c}__dot, .{c}__count, .{c}__status--open .{c}__sd) { background: #8fb0ff; }",
        ".{c}__count { color: #0b1020; }",
        ".{c}__status--waiting .{c}__sd { background: #fdb022; } .{c}__status--done .{c}__sd { background: #47cd89; }",
        ".{c}__status--open { --_t: #8fb0ff; } .{c}__status--waiting { --_t: #fdb022; } .{c}__status--done { --_t: #47cd89; }",
        ".{c}__check { accent-color: #8fb0ff; color-scheme: dark; }",
        ".{c}__btn--primary { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__btn--primary:hover:not(:disabled) { background: #a9c1ff; }",
        ".{c} :is(.{c}__shown--error, .{c}__empty svg) { color: #ff9c8f; }",
        ".{c}__skel { background-color: rgba(255, 255, 255, .08); background-image: linear-gradient(90deg, transparent, rgba(255, 255, 255, .08), transparent); }"],
     note="Its own dark panel and palette, so it reads the same on light and dark pages: consoles, monitoring and media tools."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 66%, #757167); --_line: var(--fg, #111318); --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_cardbg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_hover: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); --_press: #ffe68a; --_sel: #ffd23f; --_selhover: #ffc61a; --_ring: var(--fg, #111318); --_r: 0px; border: 2px solid var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}:not(.{c}--spacing) .{c}__row + .{c}__row { border-top-width: 2px; }",
        ".{c}--spacing { padding: 8px; }",
        ".{c}--spacing .{c}__row { border-width: 2px; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__head { border-bottom: 2px solid var(--fg, #111318); background: #111111; color: #fffdf5; }",
        ".{c}__head :is(.{c}__title, .{c}__total) { color: #fffdf5; }",
        ".{c}__foot { border-top: 2px solid var(--fg, #111318); }",
        ".{c}__lead { border: 2px solid var(--fg, #111318); border-radius: 0; background: #ffd23f; color: #111; }",
        ".{c}__lead--icon { background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c} :is(.{c}__dot, .{c}__sd, .{c}__status) { border-radius: 0; } .{c}__status { background: color-mix(in srgb, var(--_fg) 9%, transparent); color: var(--_fg); }",
        ".{c}__dot { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__status--open .{c}__sd { background: #1d4ed8; } .{c}__status--waiting .{c}__sd { background: #b54708; } .{c}__status--done .{c}__sd { background: #067647; }",
        ".{c}__count { border-radius: 0; background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__check { accent-color: var(--fg, #111318); }",
        ".{c}__link:focus-visible::after { outline-width: 3px; outline-offset: -6px; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__btn--primary { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c} :is(.{c}__shown--error, .{c}__empty svg) { color: var(--danger, #b42318); }",
        # yellow rows keep a dark ink in every theme (the light values, so light mode is unchanged)
        ".{c}__row:has(:is(.{c}__link, .{c}__pick):active), .{c}__row:has(.{c}__check:checked) { --_fg: #111318; --_muted: #333333; --_ring: #111318; }",
        ".{c}__row:has(.{c}__check:checked) .{c}__check { accent-color: #111318; }",
        ".{c}__row:has(:is(.{c}__link, .{c}__pick):active, .{c}__check:checked) .{c}__dot { background: #111318; }",
        ".{c}__btn:active:not(:disabled) { color: #111318; }"],
     note="Its own cream panel, 2px frame and hard shadow, with a yellow selection: for playful products and internal tools with a voice."),
]
FAMILIES = ["Classic", "Contained", "Grouped", "Surface", "Minimal", "Playful"]


def look_css(L):
    c = f"list-{L['id']}"
    A = "var(--accent, #2f62e8)"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_bg: transparent; --_cardbg: var(--bg, #ffffff); "
        f"--_hover: var(--bg-2, #f4f5f7); --_press: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); --_sel: color-mix(in srgb, {A} 10%, var(--bg, #ffffff)); "
        f"--_selhover: color-mix(in srgb, {A} 16%, var(--bg, #ffffff)); --_ring: {A}; --_r: 10px; --_rowr: 0px; --_px: calc(12px * var(--_k)); --_py: calc(10px * var(--_k)); "
        f"--_gap: calc(12px * var(--_k)); --_av: calc(32px * var(--_k)); --_btn: max(24px, calc(28px * var(--_k))); --_box: max(24px, calc(28px * var(--_k))); --_fs: 14px; --_fs2: 13px; "
        f"position: relative; box-sizing: border-box; width: 100%; max-width: 560px; container-type: inline-size; background: var(--_bg); color: var(--_fg); font-size: var(--_fs); line-height: 20px; }}",
        f".{c}__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; padding: calc(12px * var(--_k)) var(--_px); }} "
        f".{c}__title {{ min-width: 0; margin: 0; color: var(--_fg); font-size: 14px; font-weight: 650; letter-spacing: -.01em; line-height: 20px; }} .{c}__total {{ flex: none; margin: 0; color: var(--_muted); font-size: 12px; line-height: 16px; }}",
        f".{c}__list {{ margin: 0; padding: 0; list-style: none; }}",
        f".{c}__row {{ position: relative; display: flex; align-items: center; gap: var(--_gap); min-width: 0; padding: var(--_py) var(--_px); border-radius: var(--_rowr); transition: background-color .12s; }}",
        # dividers by default, spacing as an option; never both
        f".{c}:not(.{c}--spacing) .{c}__row + .{c}__row {{ border-top: 1px solid var(--_line); }}",
        f".{c}--spacing {{ --_rowr: var(--_r); }} .{c}--spacing .{c}__list {{ display: flex; flex-direction: column; gap: calc(8px * var(--_k)); }} .{c}--spacing .{c}__row {{ border: 1px solid var(--_line); background: var(--_cardbg); }}",
        # one link per row, stretched over it; the checkbox and the menu sit above it
        f'.{c}__link, .{c}__pick {{ color: inherit; text-decoration: none; cursor: pointer; }} .{c}__link::after, .{c}__pick::after {{ content: ""; position: absolute; inset: 0; border-radius: var(--_rowr); }}',
        f".{c}__link:focus-visible {{ outline: none; }}",
        f".{c}__link:focus-visible::after {{ outline: 2px solid var(--_ring); outline-offset: -2px; }}",
        f".{c}__row:has(.{c}__link, .{c}__pick):hover {{ background: var(--_hover); }}",
        f".{c}__row:has(:is(.{c}__link, .{c}__pick):active) {{ background: var(--_press); }}",
        f".{c}__row:has(.{c}__check:checked) {{ background: var(--_sel); }}",
        # FG-34: muted text on the hover, pressed and selected tints stays at 4.5:1 (the look's own muted ink, 30% toward its text)
        f".{c} {{ --_mutedon: color-mix(in srgb, var(--_muted) 70%, var(--_fg)); }}",
        f".{c}__row:has(.{c}__link, .{c}__pick):hover, .{c}__row:has(:is(.{c}__link, .{c}__pick):active), .{c}__row:has(.{c}__check:checked) {{ --_muted: var(--_mutedon); }}",
        f".{c}__row:has(.{c}__check:checked):hover {{ background: var(--_selhover); }}",
        f".{c}__box {{ position: relative; z-index: 1; display: grid; flex: none; place-items: center; width: var(--_box); height: var(--_box); margin-inline-start: calc((16px - var(--_box)) / 2); cursor: pointer; }}",
        f".{c}__check {{ width: 16px; height: 16px; margin: 0; accent-color: {A}; cursor: pointer; }} .{c}__check:disabled {{ opacity: .5; cursor: not-allowed; }} .{c}__box:has(.{c}__check:disabled) {{ cursor: not-allowed; }}",
        f".{c}__check:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__lead {{ display: grid; flex: none; place-items: center; width: var(--_av); height: var(--_av); border-radius: 50%; background: color-mix(in srgb, {A} 14%, var(--bg, #ffffff)); color: color-mix(in srgb, {A} 70%, var(--fg, #111318)); font-size: 12px; font-weight: 600; line-height: 1; }}",
        f".{c}__lead--icon {{ border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--_muted); }}",
        # one line each, cut with an ellipsis; the full text stays in the markup
        f".{c}__main {{ flex: 1; min-width: 0; }} .{c} :is(.{c}__primary, .{c}__secondary) {{ margin: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__primary {{ color: var(--_fg); font-weight: 500; }} .{c}__secondary {{ color: var(--_muted); font-size: var(--_fs2); line-height: 18px; }}",
        # FG-11: on a selected row's tint the muted line drops to 4.47:1 in light; pull it toward the ink
        f".{c}__row:has(.{c}__check:checked) .{c}__secondary {{ color: color-mix(in srgb, var(--_muted) 85%, var(--_fg)); }}",
        f".{c}__row--unread .{c}__primary {{ font-weight: 700; }} .{c}__dot {{ display: inline-block; width: 8px; height: 8px; margin-inline-end: 6px; border-radius: 50%; background: {A}; vertical-align: 1px; }}",
        f".{c}__reason {{ margin: 2px 0 0; color: var(--_muted); font-size: var(--_fs2); line-height: 18px; }} .{c}__reason svg {{ margin-inline-end: 6px; vertical-align: -2px; }}",
        f".{c}__row--off .{c}__primary {{ color: var(--_muted); }} .{c}__row--off .{c}__lead {{ opacity: .5; }}",
        f".{c}__meta {{ display: flex; flex: none; flex-direction: column; align-items: flex-end; gap: 4px; }} .{c}__flags {{ display: flex; align-items: center; gap: 6px; }}",
        f".{c}__time {{ color: var(--_muted); font-size: 12px; line-height: 16px; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__status {{ --_t: var(--_muted); display: inline-flex; align-items: center; gap: 5px; padding: 1px 8px 1px 7px; border-radius: 999px; background: color-mix(in srgb, var(--_t) 12%, transparent); color: color-mix(in srgb, var(--_t) 75%, var(--_fg)); font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }} .{c}__status--open {{ --_t: {A}; }} .{c}__status--waiting {{ --_t: var(--warning, #b54708); }} .{c}__status--done {{ --_t: var(--success, #067647); }}",
        f".{c}__sd {{ flex: none; width: 6px; height: 6px; border-radius: 50%; background: var(--_muted); }} .{c}__status--open .{c}__sd {{ background: {A}; }} "
        f".{c}__status--waiting .{c}__sd {{ background: var(--warning, #b54708); }} .{c}__status--done .{c}__sd {{ background: var(--success, #067647); }}",
        f".{c}__count {{ box-sizing: border-box; min-width: 18px; height: 18px; padding: 0 6px; border-radius: 999px; background: {A}; color: var(--on-accent, #ffffff); font-size: 11px; font-weight: 600; line-height: 18px; text-align: center; font-variant-numeric: tabular-nums; }}",
        f".{c}__menu {{ position: relative; z-index: 1; display: grid; flex: none; place-items: center; width: var(--_btn); height: var(--_btn); margin-inline-end: -4px; border: 0; border-radius: 8px; background: none; color: var(--_muted); cursor: pointer; }}",
        f".{c}__menu:hover:not(:disabled) {{ background: color-mix(in srgb, var(--_fg) 9%, transparent); color: var(--_fg); }} .{c}__menu:active:not(:disabled) {{ background: color-mix(in srgb, var(--_fg) 15%, transparent); }}",
        f".{c}__menu:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 0; }} .{c}__menu:disabled {{ opacity: .45; cursor: not-allowed; }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px 12px; padding: calc(12px * var(--_k)) var(--_px); }}",
        f".{c}__shown {{ margin: 0; color: var(--_muted); font-size: 12px; line-height: 16px; }} .{c}__shown--error {{ display: flex; align-items: center; gap: 6px; color: var(--danger, #b42318); }} .{c}__shown--error svg {{ flex: none; }}",
        f".{c}__btn {{ box-sizing: border-box; height: max(32px, calc(32px * var(--_k))); padding: 0 calc(14px * var(--_k)); border: 1px solid var(--_line); border-radius: 8px; background: var(--_cardbg); color: var(--_fg); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .12s; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--_hover); }} .{c}__btn:active:not(:disabled) {{ background: var(--_press); }} .{c}__btn:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__btn--primary {{ border-color: {A}; background: {A}; color: var(--on-accent, #ffffff); }} .{c}__btn--primary:hover:not(:disabled) {{ background: color-mix(in srgb, {A} 88%, #000); }}",
        f".{c}__empty {{ padding: calc(32px * var(--_k)) var(--_px); text-align: center; }} .{c}__empty svg {{ display: block; margin: 0 auto 8px; color: var(--danger, #b42318); }}",
        f".{c}__empty-title {{ margin: 0 0 4px; color: var(--_fg); font-weight: 600; }} .{c}__empty-text {{ max-width: 40ch; margin: 0 auto 12px; color: var(--_muted); font-size: 13px; line-height: 18px; }}",
        # skeleton rows at the final row height: 20px + 18px of text (the bars' margins collapse to 8px)
        f".{c}__skel {{ display: block; flex: none; height: 10px; margin: 4px 0; border-radius: 4px; background: var(--_hover) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 6%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f".{c}__skel--a {{ width: 45%; height: 12px; }} .{c}__skel--b {{ width: 75%; margin: 8px 0 4px; }} .{c}__skel--meta {{ width: 36px; }} .{c}__skel--lead {{ width: var(--_av); height: var(--_av); margin: 0; border-radius: 50%; }} "
        f".{c}__skel--box {{ width: 16px; height: 16px; margin: 0; margin-inline-end: calc((var(--_box) - 16px) / 2); }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # densities: padding, gaps and heights follow --_k; 44px targets when comfortable
        f".{c}--compact {{ --_k: calc(.7 * var(--density, 1)); --_fs: 13px; --_fs2: 12px; }}",
        f".{c}--comfortable {{ --_k: calc(1.3 * var(--density, 1)); --_btn: 44px; --_box: 44px; }} .{c}--comfortable .{c}__btn {{ min-height: 44px; }}",
        f"@container (max-width: 360px) {{ .{c} :is(.{c}__lead, .{c}__skel--lead) {{ display: none; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c} :is(.{c}__row, .{c}__btn), .{c}__row::before {{ transition: none; }} .{c}__skel {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}:not(.{c}--spacing) .{c}__row + .{c}__row, .{c}--spacing .{c}__row {{ border-color: CanvasText; }} "
        f".{c}__link:focus-visible::after, .{c} :is(.{c}__check, .{c}__menu, .{c}__btn):focus-visible {{ outline-color: Highlight; }} "
        f".{c}__row:has(.{c}__check:checked) {{ outline: 2px solid Highlight; outline-offset: -2px; }} "
        f".{c} :is(.{c}__dot, .{c}__sd) {{ forced-color-adjust: none; background: CanvasText; }} .{c} :is(.{c}__count, .{c}__status) {{ border: 1px solid CanvasText; }} .{c}__btn {{ border-color: ButtonText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
ROWS = [
    dict(name="Priya Nair", text="Northwind Traders: delivery window moved to Thursday", time="9:42", dt="2026-12-13T09:42",
         status="open", count="3", initials="PN", icon="msg", href="#conversation-2041"),
    dict(name="Marcus Lee", text="Acme Logistics invoice INV-2042 approved", time="8:15", dt="2026-12-13T08:15",
         status="done", count="", initials="ML", icon="file", href="#conversation-2042"),
    dict(name="Field Operations", text="Weekly route report for 30 Nov – 6 Dec is ready", time="Yesterday", dt="2026-12-12",
         status="waiting", count="", initials="FO", icon="chart", href="#conversation-2043"),
    dict(name="Dana Whitfield", text="Site access request for the Leeds depot", time="Mon", dt="2026-12-07",
         status="open", count="12", initials="DW", icon="key", href="#conversation-2044"),
]
BASE = dict(interaction="link", lead="avatar", secondary=True, meta=True, menu=True,
            title="Inbox", total="4 conversations", rows=ROWS,
            status_labels=dict(open="Open", waiting="Waiting", done="Resolved"), count_label=" new", unread_label="Unread: ",
            select_label="Select {t}", menu_label="More actions for {t}",
            reason="Only the Security team can open this. Ask Marcus Lee for access.",
            loading_text="Loading conversations…", empty_title="No conversations yet",
            empty_text="When a customer or teammate writes to Field Operations, it lands here.", empty_action="New conversation",
            error_title="Couldn't load conversations", error_text="Check your connection and try again.", retry="Try again",
            shown="Showing 4 of 86", more_label="Load more", more_error_text="Couldn't load more. The conversations above are still here.")


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid="inbox"):
    """HTML for one look in one state. m is BASE updated with the controls, state, content and parts."""
    m = {**BASE, **m}
    e = _h.escape
    c = f"list-{look['id']}"
    busy, empty, err = bool(m.get("loading")), bool(m.get("empty")), bool(m.get("error"))
    link = m["interaction"] == "link"
    sel_on = bool(m.get("select"))
    picked, unread, off = m.get("selected", []), m.get("unread", []), m.get("disabled", [])
    mods = ""
    if m.get("size") in ("compact", "comfortable"):
        mods += f" {c}--{m['size']}"
    if m.get("sep") == "spacing":
        mods += f" {c}--spacing"
    attrs = [f'class="{c}{mods}"', 'data-ug="list"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("header"):
        out.append(f'  <div class="{c}__head"><h3 class="{c}__title" id="{uid}-title">{e(m["title"])}</h3><p class="{c}__total">{e(m["total"])}</p></div>')
    if busy:
        out.append(f'  <p class="{c}__sr" role="status">{e(m["loading_text"])}</p>')
        out.append(f'  <ul class="{c}__list" aria-hidden="true" aria-busy="true">')
        box = f'<span class="{c}__skel {c}__skel--box"></span>' if sel_on else ""
        lead = f'<span class="{c}__skel {c}__skel--lead"></span>' if m["lead"] != "none" else ""
        sec = f'<span class="{c}__skel {c}__skel--b"></span>' if m["secondary"] else ""
        meta = f'<span class="{c}__skel {c}__skel--meta"></span>' if m["meta"] else ""
        for _ in range(4):
            out.append(f'    <li class="{c}__row">{box}{lead}<div class="{c}__main"><span class="{c}__skel {c}__skel--a"></span>{sec}</div>{meta}</li>')
        out += ["  </ul>", "</div>"]
        return "\n".join(out)
    if empty or err:
        if err:
            body = (f'{icon("alert", 20)}<p class="{c}__empty-title">{e(m["error_title"])}</p><p class="{c}__empty-text">{e(m["error_text"])}</p>'
                    f'<button class="{c}__btn" type="button">{e(m["retry"])}</button>')
        else:
            body = (f'<p class="{c}__empty-title">{e(m["empty_title"])}</p><p class="{c}__empty-text">{e(m["empty_text"])}</p>'
                    f'<button class="{c}__btn {c}__btn--primary" type="button">{e(m["empty_action"])}</button>')
        out.append(f'  <div class="{c}__empty{" " + c + "__empty--error" if err else ""}">{body}</div>')
        out.append("</div>")
        return "\n".join(out)
    name = f'aria-labelledby="{uid}-title"' if m.get("header") else f'aria-label="{e(m["title"])}"'
    out.append(f'  <ul class="{c}__list" role="list" {name}>')
    for i, r in enumerate(m["rows"]):
        dis, new = i in off, i in unread and i not in off
        rid = f"{uid}-{i}"
        pick = sel_on and not link and not dis
        has_text = bool(m["secondary"] and r["text"])
        desc_id = f"{rid}-text" if (dis or has_text) else ""
        cls = f"{c}__row" + (f" {c}__row--unread" if new else "") + (f" {c}__row--off" if dis else "")
        bits = []
        if sel_on:
            lab = f' id="{rid}-check"' if pick else f' aria-label="{e(fill(m["select_label"], t=r["name"]))}"'
            desc = f' aria-describedby="{desc_id}"' if (desc_id and (dis or pick)) else ""
            bits.append(f'<label class="{c}__box"><input class="{c}__check" type="checkbox"{lab}{desc}'
                        f'{" checked" if i in picked else ""}{" disabled" if dis else ""}></label>')
        if m["lead"] == "avatar":
            bits.append(f'<span class="{c}__lead" aria-hidden="true">{e(r["initials"])}</span>')
        elif m["lead"] == "icon":
            bits.append(f'<span class="{c}__lead {c}__lead--icon">{icon(r["icon"], 16)}</span>')
        dot = f'<span class="{c}__dot" aria-hidden="true"></span>' if new else ""
        sr = f'<span class="{c}__sr">{e(m["unread_label"])}</span>' if new else ""
        if link and not dis:
            d = f' aria-describedby="{desc_id}"' if desc_id else ""
            prim = f'<a class="{c}__link" href="{e(r["href"])}"{d}>{sr}{e(r["name"])}</a>'
        elif pick:
            prim = f'<label class="{c}__pick" for="{rid}-check">{sr}{e(r["name"])}</label>'
        else:
            prim = sr + e(r["name"])
        main = f'<p class="{c}__primary">{dot}{prim}</p>'
        if dis:
            main += f'<p class="{c}__reason" id="{rid}-text">{icon("lock", 14)}{e(m["reason"])}</p>'
        elif has_text:
            main += f'<p class="{c}__secondary" id="{rid}-text">{e(r["text"])}</p>'
        bits.append(f'<div class="{c}__main">{main}</div>')
        if m["meta"]:
            mt = ""
            if r["time"]:
                mt += f'<time class="{c}__time" datetime="{e(r["dt"])}">{e(r["time"])}</time>'
            fl = ""
            if r["status"]:
                fl += (f'<span class="{c}__status {c}__status--{r["status"]}"><span class="{c}__sd" aria-hidden="true"></span>'
                       f'{e(m["status_labels"][r["status"]])}</span>')
            if r["count"]:
                fl += f'<span class="{c}__count">{e(r["count"])}<span class="{c}__sr">{e(m["count_label"])}</span></span>'
            if fl:
                mt += f'<span class="{c}__flags">{fl}</span>'
            if mt:
                bits.append(f'<div class="{c}__meta">{mt}</div>')
        if m["menu"]:
            bits.append(f'<button class="{c}__menu" type="button" aria-label="{e(fill(m["menu_label"], t=r["name"]))}">{icon("dots", 16)}</button>')
        out.append(f'    <li class="{cls}">{"".join(bits)}</li>')
    out.append("  </ul>")
    if m.get("more"):
        if m.get("more_error"):
            out.append(f'  <div class="{c}__foot"><p class="{c}__shown {c}__shown--error" id="{uid}-shown" role="status">{icon("alert", 14)}{e(m["more_error_text"])}</p>'
                       f'<button class="{c}__btn" type="button" aria-describedby="{uid}-shown">{e(m["retry"])}</button></div>')
        else:
            out.append(f'  <div class="{c}__foot"><p class="{c}__shown" id="{uid}-shown" role="status">{e(m["shown"])}</p>'
                       f'<button class="{c}__btn" type="button" aria-describedby="{uid}-shown">{e(m["more_label"])}</button></div>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The list is named (or the state says what's happening), every checkbox and every button has a name."""
    if 'aria-busy="true"' in html:
        return 'role="status">' in html
    if _re.search(r'class="[^"]*__empty[ "]', html):
        return _re.search(r'__empty-title">[^<]+', html) is not None
    ul = _re.search(r'<ul class="[^"]*__list" role="list" ([^>]*)>', html)
    if not ul or not ('aria-label="' in ul.group(1) or ('aria-labelledby="' in ul.group(1) and "<h3" in html)):
        return False
    checks = _re.findall(r'<input [^>]*>', html)
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return (all('aria-label="' in x or ' id="' in x for x in checks)
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__row", ":checked", "__check", "--unread", "__dot", "--off", "__reason", "__meta", "__menu", "__head", "__foot",
                "__empty", "__skel", "--compact", "--comfortable", "--spacing", ":hover", "focus-visible", ":active", ":disabled",
                "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Row hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="selected", name="Selected", m=dict(select=True, selected=[0, 2])),
    dict(id="unread", name="Unread", m=dict(unread=[0, 2])),
    dict(id="disabled", name="Unavailable row", m=dict(disabled=[3])),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "selected", "unread", "disabled")

CONTENT = [
    dict(id="long", name="Long text", m=dict(title="Inbox: Field Operations escalations and customer requests", total="1,284 conversations",
         rows=[dict(ROWS[0], name="Priya Nair, Operations Lead, Northwind Traders International Holdings (EMEA)",
                    text="Northwind Traders: the delivery window for the Rotterdam, Antwerp and Hamburg depots moved to Thursday between 06:00 and 14:00, please confirm the drivers", count="128"),
               dict(ROWS[1], name="Marcus Lee", text="Acme Logistics and Freight Forwarding Services invoice INV-2042 for November approved by Finance",
                    time="Yesterday"),
               dict(ROWS[2], name="Field Operations: route planning and dispatch for the northern and central regions",
                    text="Weekly route report for 30 Nov – 6 Dec is ready, with 14 late deliveries flagged for review"),
               dict(ROWS[3], text="Site access request for the Leeds depot loading bay, gate 4, for three contractors from 15 to 19 December", count="1,024")],
         reason="Only the Security team can open this conversation, because it contains site access codes. Ask Marcus Lee for access.",
         shown="Showing 4 of 1,284")),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Posteingang", total="4 Unterhaltungen",
         rows=[dict(ROWS[0], text="Northwind Traders: Lieferfenster auf Donnerstag verschoben"),
               dict(ROWS[1], text="Rechnung INV-2042 von Acme Logistics freigegeben"),
               dict(ROWS[2], name="Außendienstbetrieb", text="Wöchentlicher Tourenbericht für 30.11.–6.12. ist fertig", time="Gestern", initials="AB"),
               dict(ROWS[3], text="Zutrittsanfrage für das Depot in Leeds", time="Mo.")],
         status_labels=dict(open="Offen", waiting="Wartet", done="Erledigt"), count_label=" neu", unread_label="Ungelesen: ",
         select_label="{t} auswählen", menu_label="Weitere Aktionen für {t}",
         reason="Nur das Sicherheitsteam kann dies öffnen. Bitten Sie Marcus Lee um Zugriff.",
         loading_text="Unterhaltungen werden geladen…", empty_title="Noch keine Unterhaltungen",
         empty_text="Wenn Kunden oder Kolleginnen an den Außendienstbetrieb schreiben, landet es hier.", empty_action="Neue Unterhaltung",
         error_title="Unterhaltungen konnten nicht geladen werden", error_text="Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
         retry="Erneut versuchen", shown="4 von 86 angezeigt", more_label="Weitere laden",
         more_error_text="Weitere konnten nicht geladen werden. Die Unterhaltungen oben bleiben erhalten.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="البريد الوارد", total="4 محادثات",
         rows=[dict(ROWS[0], name="بريا ناير", text="نورثويند للتجارة: نُقلت نافذة التسليم إلى الخميس", initials="ب ن"),
               dict(ROWS[1], name="ماركوس لي", text="تمت الموافقة على فاتورة أكمي للخدمات اللوجستية INV-2042", initials="م ل"),
               dict(ROWS[2], name="العمليات الميدانية", text="تقرير المسارات الأسبوعي جاهز", time="أمس", initials="ع م"),
               dict(ROWS[3], name="دانا ويتفيلد", text="طلب دخول إلى مستودع ليدز", time="الاثنين", initials="د و")],
         status_labels=dict(open="مفتوحة", waiting="بانتظار الرد", done="تم الحل"), count_label=" جديدة", unread_label="غير مقروءة: ",
         select_label="تحديد {t}", menu_label="إجراءات أخرى لـ {t}",
         reason="لا يفتح هذه المحادثة إلا فريق الأمن. اطلب الوصول من ماركوس لي.",
         loading_text="جارٍ تحميل المحادثات…", empty_title="لا توجد محادثات بعد",
         empty_text="عندما يراسل عميل أو زميل فريق العمليات الميدانية، تظهر الرسالة هنا.", empty_action="محادثة جديدة",
         error_title="تعذر تحميل المحادثات", error_text="تحقق من اتصالك وحاول مرة أخرى.", retry="حاول مرة أخرى",
         shown="عرض 4 من 86", more_label="تحميل المزيد", more_error_text="تعذر تحميل المزيد. المحادثات أعلاه باقية.")),
    dict(id="sparse", name="Missing data", m=dict(
         rows=[dict(ROWS[0], count=""), dict(ROWS[1], text="", status=""), dict(ROWS[2], time="", status="", text=""),
               dict(ROWS[3], text="", time="", status="", count="")])),
]

CONTROLS = [
    dict(id="interaction", name="Rows", default="link", options=[
        dict(id="link", name="Links", m={}),
        dict(id="static", name="Static", m=dict(interaction="static"))]),
    dict(id="lead", name="Leading", default="avatar", options=[
        dict(id="avatar", name="Avatar", m={}),
        dict(id="icon", name="Icon", m=dict(lead="icon")),
        dict(id="none", name="None", m=dict(lead="none"))]),
    dict(id="sep", name="Separation", default="dividers", options=[
        dict(id="dividers", name="Dividers", m={}),
        dict(id="spacing", name="Spacing", m=dict(sep="spacing"))]),
    dict(id="size", name="Density", default="default", options=[
        dict(id="compact", name="Compact", m=dict(size="compact")),
        dict(id="default", name="Default", m={}),
        dict(id="comfortable", name="Comfortable", m=dict(size="comfortable"))]),
]

PARTS = [
    dict(id="header", name="Header", m=dict(header=True)),
    dict(id="select", name="Checkboxes", m=dict(select=True)),
    dict(id="secondary", name="Secondary line", m=dict(secondary=True), off=dict(secondary=False), on=True),
    dict(id="meta", name="Time and status", m=dict(meta=True), off=dict(meta=False), on=True),
    dict(id="menu", name="Row menu", m=dict(menu=True), off=dict(menu=False), on=True),
    dict(id="more", name="Load more", m=dict(more=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Primary line", "names each row")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(header=True, select=True, unread=[0], more=True)
ANATOMY_BOX = ""  # pins measure against the list itself
ANATOMY_SIDES = {"__head": "top", "__check": "left", "__lead": "left", "__primary": "top", "__dot": "left", "__secondary": "bottom",
                 "__meta": "right", "__menu": "right", "__foot": "left"}
ANATOMY_PICK = {"__check": 0, "__lead": 0, "__primary": 0, "__dot": 0, "__secondary": 1, "__meta": 1, "__menu": 2}
FORCE_FIRST = ("__row", "__link")   # hover, focus and pressed show on the first row only
JS = dict(file="list.js", parts=["*"], note="A tooltip with the full text of a cut-off line needs",
          facts="adds the full text as a tooltip where a name or preview is cut off")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-list.js composes the same way; tools/check.py compares the two."""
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
    """What render-list.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
TWO = ROWS[:2]
EDGES = [
    dict(id="long-text", title="Long names and previews", why="Names, subjects and previews come from people and integrations; a row sized for “Priya Nair” wraps into three lines on real data and the list loses its rhythm.",
         rule="Keep the name and the preview to one line each and cut them with an ellipsis. The full text stays in the markup, so screen readers read it all; list.js adds it as a tooltip where a line is cut, and the record it opens shows it.",
         ms=[dict(CONTENT[0]["m"], header=True)], wide=True),
    dict(id="translation", title="30% longer when translated", why="German names, statuses and buttons run 30–40% longer, and a trailing status sized for “Open” pushes the name out of the row.",
         rule="The name and preview shrink and cut; the time, status and count never do. Keep statuses to one word, and let the footer wrap its text and button.",
         ms=[dict(CONTENT[1]["m"], header=True, more=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the avatar, the meta column, the unread dot, the rail and the menu all move to the other side.",
         rule="Place everything with logical properties (inset-inline, margin-inline, flex-end) and set dir on the list, so the rows mirror themselves.",
         ms=[dict(CONTENT[2]["m"], header=True, select=True, selected=[1], unread=[0])], wide=True),
    dict(id="one-link", title="The whole row is one link", why="A row with a link on the avatar, the name and the preview gives screen reader users three links to the same record, and a click between them does nothing.",
         rule="Put one link on the name and stretch it over the row with ::after. Its name is the name; the preview is its description (aria-describedby), read after it.",
         ms=[dict()]),
    dict(id="nested-actions", title="Actions inside a clickable row", why="A button inside a link is invalid HTML, and a click on the row menu opens the record too.",
         rule="Keep the checkbox and the ⋯ button outside the link and lift them above the stretched area with position: relative and z-index. Each is its own Tab stop, named after the row.",
         ms=[dict(select=True)]),
    dict(id="selection", title="Selecting rows", why="A selected row shown only by a tint is lost on colour-blind people and in high contrast, and a checkbox labelled “Select” says nothing out of context.",
         rule="Use a real checkbox named after its row (“Select Priya Nair”) in a 28px hit area, tint the row and keep the tick. Show the count and bulk actions in a bulk bar above the list.",
         ms=[dict(select=True, selected=[0, 2], header=True)]),
    dict(id="unread", title="Unread rows", why="Unread shown by colour alone vanishes for colour-blind people, in high contrast and for screen readers.",
         rule="Mark unread three ways: a bold name, a dot, and “Unread:” in the link's name for screen readers. Keep the dot in high contrast with CanvasText.",
         ms=[dict(unread=[0, 2])]),
    dict(id="disabled", title="Rows people can't open", why="A greyed row with no reason looks broken; people click it again and again, or file a ticket.",
         rule="Drop its link, mute the name, disable its checkbox, and replace the preview with why and who to ask. Keep the row menu: that's where Request access lives.",
         ms=[dict(disabled=[3], select=True)]),
    dict(id="density", title="Compact and comfortable", why="Power users triaging hundreds of rows want more on screen; people on touch screens need bigger targets. One density can't serve both.",
         rule="Offer compact (smaller padding and avatar, 24px targets) for desk work and comfortable (44px checkbox and menu) for touch. Text size barely changes; spacing does.",
         ms=[dict(size="compact", select=True), dict(size="comfortable", select=True)]),
    dict(id="separation", title="Dividers or spacing", why="Spacing every row like a card halves how many fit on screen; dividers on two or three rich rows look like a table with nothing to compare.",
         rule="Use dividers for long lists of similar records; use spacing for a few rows that each stand alone. Never both on one list.",
         ms=[dict(rows=TWO), dict(rows=TWO, sep="spacing")]),
    dict(id="narrow", title="Narrow containers", why="In a side panel or on a phone, the avatar, checkbox, meta and menu leave the name a few characters wide.",
         rule="Below 360px of container the avatar steps aside (a container query), the meta keeps time stacked over status, and the name keeps the room.",
         ms=[dict(width="narrow", header=True, select=True)]),
    dict(id="empty", title="An empty list", why="An empty list with a header and nothing under it looks broken, and gives no next step.",
         rule="Keep the header, say why it's empty in words, and offer the one action that fills it. A filter with no matches says so and offers to clear the filter instead.",
         ms=[dict(empty=True, header=True)]),
    dict(id="loading", title="Loading", why="Rows that pop in one by one move everything below the list, and a screen reader hears nothing.",
         rule="Show skeleton rows at the final row height, hide them from screen readers, set aria-busy on them and announce loading once in a status line outside them. Skeletons hold still under reduced motion.",
         ms=[dict(loading=True, header=True)]),
    dict(id="load-more", title="Load more at the end", why="Infinite scroll hides the footer, loses people's place, and a failed fetch at the bottom fails silently.",
         rule="End with a Load more button and a status line (“Showing 4 of 86”) it's described by. Move focus to the first new row after it loads. If it fails, keep the rows, say so and offer Try again.",
         ms=[dict(more=True, rows=TWO), dict(more=True, more_error=True, rows=TWO)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove tints, the unread dot's fill and the selected background, so selection and unread disappear.",
         rule="Under forced-colors: active, dividers and borders use CanvasText, focus and selected rows get a Highlight outline, and the dots keep CanvasText. Bold names and ticks carry the rest.",
         ms=[dict(select=True, selected=[1], unread=[0])]),
]

SPEC = dict(
    use=["Records people scan and open one at a time: conversations, workspace members, integrations, files.",
         "Feeds where each row is one thing with a name, a detail and a time.",
         "Queues people triage: read, select several, act from a row menu."],
    avoid=[("Records people compare across several fields", "a table"),
           ("A few items with rich content or images each", "cards"),
           ("Moving between pages of the app", "a side navigation"),
           ("Picking one value in a form", "a select or radio group"),
           ("A message list people move through with arrow keys", "a grid (role=\"grid\") with roving focus")],
    anatomy=[("Header", "__head", "Optional", "An <h3> that names the list, and the total. The list is labelled by it; without it, the list carries an aria-label."),
             ("Checkbox", "__check", "Optional", "A real checkbox named after its row, in a hit area of 28px or more."),
             ("Avatar or icon", "__lead", "Optional", "Decorative: the name is already in the row, so it's hidden from screen readers."),
             ("Primary line", "__primary", "Required", "The record's name. It holds the row's one link, stretched over the row."),
             ("Unread dot", "__dot", "Optional", "With a bold name and “Unread:” for screen readers; never colour alone."),
             ("Secondary line", "__secondary", "Optional", "A preview or detail on one line; the link's description."),
             ("Meta", "__meta", "Optional", "Time, status word and count at the end; they never shrink."),
             ("More actions", "__menu", "Optional", "A ⋯ button named “More actions for <name>”, above the stretched link. It opens your row menu: the copy ships the button only, so add aria-haspopup=\"menu\", aria-expanded and aria-controls when you attach one (menu.js wires it)."),
             ("Load more", "__foot", "Optional", "A status line and a button at the end of the list.")],
    keys=[("Tab", "Moves through the rows in order: each row's checkbox, its link, then its More actions button; then Load more."),
          ("Enter", "Follows the row's link, or presses the focused button."),
          ("Space", "Toggles the focused checkbox.")],
    sr=[("The list", "“Inbox, list, 4 items.”"),
        ("A row's link", "“Priya Nair, link”, then its preview as the description."),
        ("Unread", "“Unread: Priya Nair, link.”"),
        ("Checkbox", "“Select Priya Nair, checkbox, not checked.”"),
        ("More actions", "“More actions for Priya Nair, button.”"),
        ("Count", "“3 new.”"),
        ("Loading", "“Loading conversations…”, once."),
        ("Load more", "“Load more, button, Showing 4 of 86.”")],
    responsive=[("Narrow containers", "Below 360px the avatar steps aside; names and previews keep one line each."),
                ("Touch", "Comfortable density gives 44px checkboxes and menu buttons; the whole row is the link."),
                ("Zoom 200%", "Lines still cut to one; the full text stays in the link's name and on the record."),
                ("Right to left", "Logical properties mirror the rows, the meta, the rail and the menu."),
                ("High contrast", "Dividers and borders in CanvasText, focus and selection in Highlight; bold names and dots mark unread.")],
    dos=[(dict(size="compact", select=True), "Don't use the compact density where people tap.",
          dict(size="comfortable", select=True), "Do use comfortable on touch screens: 44px targets."),
         (dict(disabled=[3], reason="Unavailable."), "Don't grey out a row without saying why.",
          dict(disabled=[3]), "Do say why, and who can give access."),
         (dict(empty=True, empty_title="No data", empty_text="", empty_action="Refresh"), "Don't show “No data”.",
          dict(empty=True), "Do say why it's empty and how to fill it."),
         (dict(sep="spacing", size="comfortable"), "Don't space out a long list of similar rows.",
          dict(), "Do use dividers, so twice as many rows fit.")],
)
