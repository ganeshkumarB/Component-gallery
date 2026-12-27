"""Permission matrices, covered end to end: roles as columns, permissions as rows grouped by area, one labelled
checkbox per cell. One anatomy, seven looks, three densities, a sticky header and first column, one role at a time
on narrow containers, every state (unsaved, saving, saved, failed, read-only, loading) and the edge cases real
role settings hit. Rendered by render() here and, in the browser, by src/assets/js/render-permissions.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <form class="perm-{look}[ --s|--l][ --sticky][ --one]" aria-labelledby aria-describedby data-ug="permissions" novalidate data-… [data-state] [dir]>
            <div __head><h2 __title id>…</h2><p __desc id>…</p></div>
            [<div __pick><label __picklabel for>Show role</label><span __selbox><select __select id>…</select><svg></span></div>]   one role at a time when narrow
            <div __scroll role="region" aria-labelledby tabindex="0">
              <table __table[ aria-busy]><caption __caption id>…</caption>
                <thead><tr><th __corner scope="col">Permission</th><th __role scope="col"><span __rolename>Owner</span>[<span __rolenote id>Locked</span>]</th>…</tr></thead>
                <tbody __area>
                  <tr __grow><th __gh scope="rowgroup">Invoices</th>[<td __cell __cell--all><label __hit><input __check data-ug="perm-all" [data-mixed]></label></td>…]</tr>
                  <tr __row><th __perm scope="row"><span __name>Approve</span>[<span __risk>High risk</span>][<span __pdesc>…</span>]<span __needs>Needs View</span></th>
                    <td __cell[ __cell--locked| __cell--inherited] [data-changed]><label __hit><input __check aria-label="Admin can approve invoices" data-role data-perm [data-needs] [data-by] [aria-describedby]></label>[<span __note id>…</span>]</td>…</tr>
                </tbody>…
              </table>
            </div>
            [<div __bar><div __sum><p __status role="status">…</p><ul __changes><li __chg>…</li></ul></div><div __actions><button __btn--discard type="reset"><button __btn--primary type="submit"></div></div>]
          </form>
Read-only (not an admin): a <section __--ro> with the same table, each cell a tick or a dash with the word for screen
readers, a notice that says who can change it, and no checkboxes or save bar.
The checkboxes, Save and the narrow role picker work without a script (the picker is CSS: :has() on the chosen
option). permissions.js adds Select all per area and its mixed state, the dependency ticks, and the unsaved count
and summary.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>', "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
         "alert": '<path d="M12 3 2 21h20L12 3Z"/><path d="M12 10v4M12 17h.01"/>',
         "check": '<path d="M20 6 9 17l-5-5"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Every rule reads private colours (--_fg, --_accent …) and surfaces (--_head, --_col, --_band, --_cell) that the
# root sets from the tokens; a look with its own palette (Dark, Brutalist) overrides them instead of restating rules.
LOOKS = [
    dict(id="ruled", name="Ruled", family="Classic", rules=[],
         note="The reference: one hairline per row, role names centred over their column, each area a bold sub-heading. The default for a roles page in settings."),
    dict(id="grid", name="Grid", family="Classic", rules=[
        ".{c} { --_head: var(--_bg2); --_col: var(--_bg2); --_band: color-mix(in srgb, var(--_fg) 7%, var(--_bg)); }",
        ".{c}__scroll { border: 1px solid var(--_line); border-radius: var(--_r); }",
        ".{c} :is(.{c}__role, .{c}__cell) { border-inline-start: 1px solid var(--_line); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }"],
     note="Every cell ruled, with a tinted header row and first column, like a spreadsheet: admins comparing many roles across many permissions, cell by cell."),
    dict(id="banded", name="Banded", family="Grouped", rules=[
        ".{c} { --_band: color-mix(in srgb, var(--_accent) 10%, var(--_bg)); }",
        ".{c}__gh { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; }",
        ".{c} :is(.{c}__perm, .{c}__cell, .{c}__gh) { border-bottom-color: transparent; }",
        ".{c}__area + .{c}__area .{c}__grow > * { border-top: calc(10px * var(--_k)) solid var(--_cell); }"],
     note="Each area is a tinted band carrying its own Select all, and rows drop their rules: long matrices with many areas, where people work through one area at a time."),
    dict(id="card", name="Card", family="Contained", rules=[
        ".{c} { --_head: var(--_bg2); gap: 0; border: 1px solid var(--_line); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__head { padding: calc(20px * var(--_k)) calc(20px * var(--_k)) calc(16px * var(--_k)); }",
        ".{c} :is(.{c}__notice, .{c}__pick) { margin: 0 calc(20px * var(--_k)) calc(16px * var(--_k)); }",
        ".{c}__scroll { border-top: 1px solid var(--_line); }",
        ".{c} :is(.{c}__corner, .{c}__perm, .{c}__gh) { padding-inline-start: calc(20px * var(--_k)); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }",
        ".{c}__bar { padding: calc(14px * var(--_k)) calc(20px * var(--_k)); border-radius: 0 0 15px 15px; background: var(--_bg2); }"],
     note="A bordered panel with a tinted header row and the save bar as its footer: the matrix shares a settings page with other sections that save on their own."),
    dict(id="heatmap", name="Heatmap", family="Visual", rules=[
        ".{c} { --_cell: color-mix(in srgb, var(--_fg) 3%, var(--_bg)); }",
        ".{c}__table { border-spacing: 3px; }",
        ".{c} :is(.{c}__perm, .{c}__cell, .{c}__gh, .{c}__corner, .{c}__role) { border-bottom-color: transparent; }",
        ".{c}__cell { border-radius: 6px; }",
        ".{c} .{c}__row > .{c}__cell:has(.{c}__check:checked), .{c} .{c}__row > .{c}__cell:has(.{c}__val--on) { background-color: color-mix(in srgb, var(--_accent) 16%, var(--_bg)); }",
        ".{c} .{c}__row > .{c}__cell--locked, .{c} .{c}__row > .{c}__cell--inherited { background-image: repeating-linear-gradient(135deg, transparent 0 5px, color-mix(in srgb, var(--_accent) 22%, transparent) 5px 6px); }",
        ".{c}__note { color: var(--_fg); }"],
     note="Granted cells fill with a tint and inherited or locked ones are hatched, so the shape of access shows at a glance: audits and access reviews, read before anything changes."),
    dict(id="dark", name="Dark", family="Contained", rules=[
        ".{c} { --_bg: #14161c; --_bg2: #1d2029; --_fg: #e6e8ee; --_muted: #a2a9b5; --_line: #2c303b; --_accent: #8fb0ff; --_on: #0b1020; --_danger: #ff8a80; --_success: #6ce9a6; --_warn: #fdb022; --_ring: #8fb0ff; --_head: #1d2029; color-scheme: dark; padding: calc(20px * var(--_k)); border-radius: 16px; background: var(--_bg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .08); }",
        ".{c}__scroll { border-radius: 10px; }"],
     note="Its own dark panel and palette, so it reads the same on light and dark pages: security settings and admin consoles in a dark product."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bg2: color-mix(in srgb, var(--bg, #ffffff) 82%, #b18a05); --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 56%, #999077); --_line: var(--fg, #111318); --_accent: var(--fg, #111318); --_on: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: var(--fg, #111318); --_ring: #2f62e8; --_head: #111111; --_band: #ffd60a; --_r: 0; padding: calc(20px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--_bg); box-shadow: 6px 6px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__title { font-size: 17px; letter-spacing: .03em; text-transform: uppercase; }",
        ".{c} .{c}__grow > * { color: #111111; }",
        ".{c} .{c}__grow .{c}__check { --_accent: #111318; --_edge: #111318; --_fg: #111318; --_on: #fffdf5; --_bg: #fffdf5; --_muted: #4d4a42; }",
        ".{c} :is(.{c}__corner, .{c}__role, .{c}__rolename, .{c}__rolenote) { color: #fffdf5; }",
        ".{c} :is(.{c}__perm, .{c}__cell, .{c}__gh) { border-bottom: 2px solid var(--fg, #111318); }",
        ".{c}__scroll { border: 2px solid var(--fg, #111318); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }",
        ".{c}__check { border-width: 2px; border-radius: 0; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__btn--primary { background: #ffd60a; color: #111111; }",
        ".{c}__btn--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) { background: #ffe34d; color: #111111; }"],
     note="A cream panel, 2px rules, an inverted header and yellow area bands, in its own colours in light mode and the page's in dark mode. Loud on purpose: one playful product, not a dense console."),
]
FAMILIES = ["Classic", "Grouped", "Contained", "Visual", "Playful"]
PICK_MAX = 6   # the narrow picker's CSS covers up to six roles


def look_css(L):
    c = f"perm-{L['id']}"
    pick = ", ".join(f".{c}--one:has(.{c}__select > option:nth-child({i}):checked) .{c}__table tr > :nth-child({i + 1})" for i in range(1, PICK_MAX + 1))
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_bg2: var(--bg-2, #f4f5f7); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_accent: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_danger: var(--danger, #b42318); --_success: var(--success, #067647); --_warn: var(--warning, #b54708); --_edge: color-mix(in srgb, var(--_muted) 85%, var(--_bg)); --_ring: var(--_accent); --_cell: var(--_bg); --_head: var(--_bg); --_col: var(--_bg); --_band: var(--_bg); --_hover: color-mix(in srgb, var(--_fg) 5%, var(--_bg)); --_r: 10px; box-sizing: border-box; display: grid; gap: calc(16px * var(--_k)); width: 100%; min-width: 0; margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; }} .{c}__head {{ display: grid; gap: 4px; min-width: 0; }} .{c}__title {{ margin: 0; color: var(--_fg); font-size: 17px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: break-word; }} .{c}__desc {{ max-width: 72ch; margin: 0; color: var(--_muted); overflow-wrap: break-word; }}",
        f".{c}__notice {{ display: flex; gap: 8px; margin: 0; padding: calc(12px * var(--_k)) calc(14px * var(--_k)); border-radius: var(--_r); background: var(--_bg2); color: var(--_fg); font-size: 13px; line-height: 18px; }} .{c}__notice svg {{ flex: none; margin-top: 1px; color: var(--_muted); }}",
        # the narrow role picker: hidden until the container is narrow (see --one below)
        f".{c}__pick {{ display: none; flex-wrap: wrap; align-items: center; gap: 6px calc(12px * var(--_k)); }} .{c}__picklabel {{ font-weight: 500; }} .{c}__selbox {{ position: relative; display: grid; flex: 1 1 140px; min-width: 0; }} .{c}__selbox > svg {{ position: absolute; inset-inline-end: calc(10px * var(--_k)); top: 50%; translate: 0 -50%; color: var(--_muted); pointer-events: none; }} .{c}__select {{ appearance: none; box-sizing: border-box; width: 100%; min-width: 0; min-height: calc(36px * var(--_k)); padding-block: 0; padding-inline: calc(10px * var(--_k)) calc(32px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; cursor: pointer; }}",
        f".{c}__select:hover {{ border-color: var(--_fg); }}",
        f".{c}__select:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        # the scrolling region: a named, focusable box, so keyboards can scroll a wide matrix
        f".{c}__scroll {{ position: relative; max-width: 100%; overflow: auto; }}",
        f".{c}__scroll:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__table {{ width: 100%; border-collapse: separate; border-spacing: 0; }} .{c}__caption, .{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }} .{c} :is(.{c}__corner, .{c}__role, .{c}__gh, .{c}__perm, .{c}__cell) {{ padding: calc(10px * var(--_k)) calc(12px * var(--_k)); border-bottom: 1px solid var(--_line); background-color: var(--_cell); vertical-align: middle; overflow-wrap: break-word; transition: background-color .12s; }} .{c} :is(.{c}__corner, .{c}__perm, .{c}__gh) {{ position: sticky; inset-inline-start: 0; z-index: 1; min-width: 10em; border-inline-end: 1px solid var(--_line); background-color: var(--_col); text-align: start; }}",
        f".{c} :is(.{c}__corner, .{c}__role) {{ background-color: var(--_head); color: var(--_muted); font-size: 12px; font-weight: 600; line-height: 16px; vertical-align: bottom; }} .{c}__corner {{ z-index: 3; }} .{c}__role {{ width: calc(92px * var(--_k)); text-align: center; }} .{c}__rolename {{ display: block; color: var(--_fg); font-size: 13px; font-weight: 600; line-height: 18px; }}",
        f".{c}__rolenote {{ display: flex; align-items: center; justify-content: center; gap: 4px; margin-top: 2px; font-size: 11px; line-height: 14px; }} .{c}__rolenote svg {{ flex: none; width: 12px; height: 12px; }} .{c} .{c}__grow > * {{ background-color: var(--_band); }} .{c}__gh {{ padding-top: calc(14px * var(--_k)); color: var(--_fg); font-size: 13px; font-weight: 600; }}",
        f".{c}__perm {{ font-weight: 400; }} .{c}__name {{ font-weight: 500; }} .{c}__risk {{ display: inline-flex; align-items: center; gap: 4px; margin-inline-start: 6px; padding: 1px 8px 1px 6px; border: 1px solid transparent; border-radius: 999px; background: color-mix(in srgb, var(--_danger) 12%, var(--_bg)); color: color-mix(in srgb, var(--_danger) 80%, var(--_fg)); font-size: 11px; font-weight: 600; line-height: 16px; white-space: nowrap; vertical-align: 1px; }} .{c}__risk svg {{ flex: none; width: 12px; height: 12px; }}",
        f".{c} :is(.{c}__pdesc, .{c}__needs) {{ display: block; margin-top: 2px; color: var(--_muted); font-size: 12px; line-height: 16px; }} .{c}__pdesc {{ max-width: 56ch; }}",
        # the cell: a 32px hit area around an 18px box, a lock for the locked role, a note when inherited or changed
        f".{c} .{c}__cell {{ padding-inline: calc(6px * var(--_k)); }} .{c}__cell {{ text-align: center; }} .{c}__hit {{ display: inline-grid; place-items: center; min-width: calc(32px * var(--_k)); min-height: calc(32px * var(--_k)); margin-block: calc(-4px * var(--_k)); vertical-align: middle; cursor: pointer; }} .{c}__check {{ --_tick: var(--_on); -webkit-appearance: none; appearance: none; box-sizing: border-box; display: grid; place-content: center; width: 18px; height: 18px; margin: 0; border: 1.5px solid var(--_edge); border-radius: 4px; background: var(--_bg); cursor: inherit; transition: background-color .12s, border-color .12s, transform .12s; }} .{c}__check::before {{ content: \"\"; box-sizing: border-box; width: 6px; height: 10px; margin-top: -2px; border: solid var(--_tick); border-width: 0 2px 2px 0; transform: rotate(45deg) scale(0); }}",
        f".{c}__check:checked {{ border-color: var(--_accent); background: var(--_accent); }} .{c}__check:checked::before {{ transform: rotate(45deg) scale(1); }}",
        # mixed: set by permissions.js (input.indeterminate, announced as mixed); data-mixed is the same look before it runs
        f".{c}__check:indeterminate, .{c}__check[data-mixed] {{ border-color: var(--_accent); background: var(--_accent); }} .{c}__check:indeterminate::before, .{c}__check[data-mixed]::before {{ width: 8px; height: 0; margin: 0; border-width: 0 0 2px; transform: none; }}",
        f".{c}__hit:hover .{c}__check:not(:disabled):not(:checked), .{c}__check:hover:not(:disabled):not(:checked) {{ border-color: var(--_fg); }}",
        f".{c}__check:active:not(:disabled) {{ transform: scale(.9); }}",
        f".{c}__check:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__check:disabled {{ border-color: color-mix(in srgb, var(--_muted) 55%, transparent); background: var(--_bg2); }} .{c}__check:disabled:checked {{ --_tick: var(--_bg); border-color: var(--_muted); background: var(--_muted); }} .{c}__check[aria-invalid=\"true\"] {{ border-color: var(--_danger); box-shadow: 0 0 0 1px var(--_danger); }} .{c} :is(.{c}__cell--locked, .{c}__cell--inherited) .{c}__hit {{ cursor: not-allowed; }}",
        f".{c}__lock {{ display: inline-block; margin-inline-start: 2px; color: var(--_muted); vertical-align: middle; }} .{c}__lock svg {{ display: block; width: 14px; height: 14px; }} .{c}__note {{ display: block; max-width: 12em; margin: 2px auto 0; color: var(--_muted); font-size: 11px; line-height: 14px; }}",
        # read-only values: a tick or a dash, with the word for screen readers
        f".{c}--ro .{c}__cell {{ padding-block: calc(10px * var(--_k)); }} .{c}__val {{ display: inline-flex; align-items: center; justify-content: center; min-height: calc(20px * var(--_k)); vertical-align: middle; }} .{c}__val--on {{ color: var(--_success); }} .{c}__val--off {{ color: var(--_muted); }}",
        # hover: the row under the pointer, so the eye keeps its place across columns
        f".{c} .{c}__row:hover > *, .{c} .{c}__row:has(.{c}__check:hover) > * {{ background-color: var(--_hover); }}",
        # loading
        f".{c}__skel {{ display: block; width: 70%; height: 10px; margin-block: 5px; border-radius: 4px; background: var(--_bg2) linear-gradient(90deg, transparent, color-mix(in srgb, var(--_fg) 7%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }} .{c}__skel--box {{ width: 18px; height: 18px; margin: 0 auto; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        # the save bar: the count, what changed in words, Discard and Save
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(8px * var(--_k)) calc(16px * var(--_k)); padding-top: calc(14px * var(--_k)); border-top: 1px solid var(--_line); }} .{c}__sum {{ display: grid; flex: 1 1 260px; gap: 6px; min-width: 0; }} .{c}__status {{ display: flex; align-items: center; gap: 8px; min-height: calc(36px * var(--_k)); margin: 0; color: var(--_muted); font-size: 13px; line-height: 18px; }} .{c}__changes {{ display: grid; gap: 4px; margin: 0; padding: 0; list-style: none; font-size: 13px; line-height: 18px; overflow-wrap: break-word; }}",
        f".{c}__changes:empty {{ display: none; }} .{c}__chgword {{ margin-inline-end: 4px; font-weight: 600; }} .{c}__chg--add .{c}__chgword {{ color: var(--_success); }} .{c}__chg--remove .{c}__chgword {{ color: var(--_danger); }}",
        f".{c}__why {{ color: var(--_muted); }} .{c}__actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-inline-start: auto; }} .{c}[data-state=\"dirty\"] .{c}__status {{ color: var(--_fg); font-weight: 500; }} .{c}[data-state=\"dirty\"] .{c}__status::before {{ content: \"\"; flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--_warn); }}",
        f".{c}[data-state=\"saving\"] .{c}__status::before {{ content: \"\"; flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}[data-state=\"saved\"] .{c}__status {{ color: var(--_success); }} .{c}[data-state=\"saved\"] .{c}__status::before {{ content: \"\"; flex: none; width: 5px; height: 10px; margin: -3px 3px 0; border: solid currentColor; border-width: 0 2px 2px 0; transform: rotate(45deg); }} .{c}[data-state=\"error\"] .{c}__status {{ color: var(--_danger); font-weight: 500; }} .{c}[data-state=\"error\"] .{c}__status::before {{ content: \"\"; flex: none; width: 8px; height: 8px; border-radius: 50%; background: currentColor; }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 calc(16px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .1s; }}",
        f".{c}__btn:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: var(--_bg2); }}",
        f".{c}__btn:active:not(:disabled):not([aria-disabled=\"true\"]) {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__btn--primary {{ border-color: var(--_accent); background: var(--_accent); color: var(--_on); }}",
        f".{c}__btn--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: color-mix(in srgb, var(--_accent) 86%, var(--_fg)); }}",
        f".{c}__btn:disabled {{ opacity: .55; cursor: not-allowed; }} .{c}__btn[aria-disabled=\"true\"] {{ cursor: progress; }}",
        # Discard only while there is something to discard (permissions.js sets data-state="dirty")
        f".{c}:not([data-state=\"dirty\"]):not([data-state=\"error\"]) .{c}__btn--discard {{ display: none; }}",
        # densities
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); }} .{c}--l {{ --_k: calc(1.2 * var(--density, 1)); }} .{c}--l .{c}__hit {{ min-width: 44px; min-height: 44px; }} .{c}--l .{c}__check {{ width: 22px; height: 22px; }}",
        f".{c}--l :is(.{c}__btn, .{c}__select) {{ min-height: 44px; }}",
        f"@media (pointer: coarse) {{ .{c}__hit {{ min-width: 44px; min-height: 44px; }} .{c}__btn, .{c}__select {{ min-height: 44px; }} }}",
        # sticky header: the region scrolls both ways inside a set height, the role names stay on top
        f".{c}--sticky .{c}__scroll {{ max-height: calc(340px * var(--_k)); overscroll-behavior: contain; }} .{c}--sticky :is(.{c}__corner, .{c}__role) {{ position: sticky; top: 0; z-index: 2; }} .{c}--sticky .{c}__corner {{ z-index: 3; }}",
        # one role at a time when the container is narrow: the picker shows, the other role columns hide (no script)
        f".{c}--one {{ container-type: inline-size; }}",
        f"@container (max-width: 560px) {{ .{c}--one .{c}__pick {{ display: flex; }} .{c}--one .{c}__table tr > :not(:first-child) {{ display: none; }} {pick} {{ display: table-cell; }} .{c}--one :is(.{c}__corner, .{c}__perm, .{c}__gh) {{ width: 56%; min-width: 0; }} .{c}--one .{c}__role {{ width: 44%; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # changed cells win over hover and the heatmap tint: a bar under the cell and its word
        f".{c} .{c}__row > .{c}__cell[data-changed] {{ background-color: color-mix(in srgb, var(--_warn) 12%, var(--_bg)); box-shadow: inset 0 -3px 0 var(--_warn); }}",
        f".{c}__cell[data-changed] .{c}__note {{ color: var(--_fg); font-weight: 500; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c} :is(.{c}__corner, .{c}__role, .{c}__gh, .{c}__perm, .{c}__cell), .{c}__check, .{c}__btn {{ transition: none; }} .{c}__skel {{ animation: none; }} .{c}[data-state=\"saving\"] .{c}__status::before {{ animation: none; }} .{c}__check:active:not(:disabled) {{ transform: none; }} .{c}__btn:active:not(:disabled):not([aria-disabled=\"true\"]) {{ transform: none; }} }}",
        # forced colours drop fills and shadows: draw the boxes, the changed cells and the tags in system colours
        f"@media (forced-colors: active) {{ .{c} :is(.{c}__corner, .{c}__role, .{c}__gh, .{c}__perm, .{c}__cell) {{ border-color: CanvasText; }} .{c}__check {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; --_tick: Canvas; }} .{c}__check:checked {{ border-color: Highlight; background: Highlight; --_tick: HighlightText; }} .{c}__check:indeterminate {{ border-color: Highlight; background: Highlight; --_tick: HighlightText; }} .{c}__check[data-mixed] {{ border-color: Highlight; background: Highlight; --_tick: HighlightText; }} .{c}__check:disabled {{ border-color: GrayText; }} .{c}__check:disabled:checked {{ background: GrayText; --_tick: Canvas; }} .{c} .{c}__row > .{c}__cell[data-changed] {{ outline: 2px dashed CanvasText; outline-offset: -4px; }} .{c}__risk, .{c}__notice, .{c}__select, .{c}__btn {{ border: 1px solid CanvasText; }} .{c}__scroll:focus-visible, .{c}__check:focus-visible, .{c}__select:focus-visible, .{c}__btn:focus-visible {{ outline-color: Highlight; }} .{c}[data-state=\"dirty\"] .{c}__status::before, .{c}[data-state=\"error\"] .{c}__status::before {{ forced-color-adjust: none; background: CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
ROLES = [dict(id="owner", name="Owner", locked=True), dict(id="admin", name="Admin"), dict(id="member", name="Member"),
         dict(id="guest", name="Guest"), dict(id="clerk", name="Billing clerk", base="member")]
AREAS = [dict(id="inv", name="Invoices", perms=[
            dict(id="inv-view", name="View", phrase="view invoices", desc="See every invoice and its PDF, with amounts and customer details."),
            dict(id="inv-create", name="Create", phrase="create invoices", desc="Draft invoices and send them to customers.", needs="inv-view"),
            dict(id="inv-approve", name="Approve", phrase="approve invoices", desc="Approve invoices over the review limit before they are sent.", needs="inv-view"),
            dict(id="inv-delete", name="Delete", phrase="delete invoices", desc="Delete draft and sent invoices. Deleted invoices can't be restored.", needs="inv-view", risk=True)]),
         dict(id="cus", name="Customers", perms=[
            dict(id="cus-view", name="View", phrase="view customers", desc="See customer records, contacts and payment terms."),
            dict(id="cus-edit", name="Edit", phrase="edit customers", desc="Change customer details, contacts and payment terms.", needs="cus-view"),
            dict(id="cus-export", name="Export", phrase="export customers", desc="Download every customer record, with contacts, as a CSV file.", needs="cus-view", risk=True)])]
GRANTS = dict(admin=["inv-view", "inv-create", "inv-approve", "inv-delete", "cus-view", "cus-edit", "cus-export"],
              member=["inv-view", "inv-create", "cus-view", "cus-edit"], guest=["cus-view"], clerk=["inv-approve"])
# unsaved changes: [role, permission, add | remove | dep, the permission that needed it]
CHANGES = [["guest", "inv-approve", "add", ""], ["guest", "inv-view", "dep", "inv-approve"], ["member", "cus-export", "add", ""]]

BASE = dict(
    title="Roles and permissions",
    desc="What each role in Field Operations can do. Owners always have every permission. Changes apply to everyone with the role when you save.",
    caption="Permissions by role", corner="Permission", roles=ROLES, areas=AREAS, grants=GRANTS, changes=CHANGES,
    label="{role} can {phrase}", all_label="All permissions in {area} for {role}",
    locked_text="Locked", custom_text="Based on {base}", inherited_text="Inherited from {base}", needs_text="Needs {perm}",
    risk_text="High risk", added="Added", removed="Removed", dep_why="{perm} needs it",
    allowed="Allowed", denied="Not allowed", pick_label="Show role", pick=2,
    one_change="1 unsaved change", many_changes="{n} unsaved changes", saving_text="Saving…",
    saved_text="Permissions saved. People get them the next time they load a page.",
    failed_text="Couldn't save. Check your connection and try again; your changes are kept.",
    save="Save changes", discard="Discard", loading_text="Loading permissions…",
    ro_note="You can view these permissions. Only workspace admins can change them; ask Priya Nair.",
    desc_on=False, all_on=True, risk_on=True, bar=True,
)
esc = _h.escape
BUSY = ' aria-busy="true"'


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid="roles"):
    """HTML for one look in one state. m is BASE updated with the density, header, narrow mode, state, content and parts."""
    m = {**BASE, **m}
    c = f"perm-{look['id']}"
    ro, busy = bool(m.get("readonly")), bool(m.get("loading"))
    st = "" if (ro or busy) else (m.get("state") or "")
    roles, areas, grants = m["roles"], m["areas"], m["grants"]
    perms = {}
    for a in areas:
        for p in a["perms"]:
            perms[p["id"]] = p
    names = {}
    for r in roles:
        names[r["id"]] = r["name"]
    changes = (m.get("changes") or []) if st in ("dirty", "saving", "error") else []
    changed = {}
    for x in changes:
        changed[x[0] + " " + x[1]] = x

    def kind(r, pid):
        """locked, inherited, own or '' (not granted), with the unsaved changes applied."""
        if r.get("locked"):
            return "locked"
        if r.get("base") and pid in (grants.get(r["base"]) or []):
            return "inherited"
        on = pid in (grants.get(r["id"]) or [])
        x = changed.get(r["id"] + " " + pid)
        if x:
            on = x[2] != "remove"
        return "own" if on else ""

    def label(r, p):
        return fill(m["label"], role=r["name"], phrase=p["phrase"])

    tag = "section" if ro else "form"
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("sticky"):
        mods += f" {c}--sticky"
    if m.get("one"):
        mods += f" {c}--one"
    if ro:
        mods += f" {c}--ro"
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-title"', f'aria-describedby="{uid}-desc"', 'data-ug="permissions"']
    if not ro:
        attrs += ["novalidate", f'data-one="{esc(m["one_change"])}"', f'data-many="{esc(m["many_changes"])}"', f'data-added="{esc(m["added"])}"',
                  f'data-removed="{esc(m["removed"])}"', f'data-why="{esc(m["dep_why"])}"', f'data-risk="{esc(m["risk_text"])}"']
        if st:
            attrs.append(f'data-state="{st}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<{tag} {" ".join(attrs)}>', f'  <div class="{c}__head">',
           f'    <h2 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h2>',
           f'    <p class="{c}__desc" id="{uid}-desc">{esc(m["desc"])}</p>', "  </div>"]
    if ro and m["ro_note"]:
        out.append(f'  <p class="{c}__notice">{icon("lock")}{esc(m["ro_note"])}</p>')
    if m.get("one"):
        opts = ""
        for i, r in enumerate(roles):
            opts += f'<option value="{r["id"]}"{" selected" if i == m["pick"] else ""}>{esc(r["name"])}</option>'
        out.append(f'  <div class="{c}__pick"><label class="{c}__picklabel" for="{uid}-role">{esc(m["pick_label"])}</label><span class="{c}__selbox"><select class="{c}__select" id="{uid}-role">{opts}</select>{icon("chev", 14)}</span></div>')
    out.append(f'  <div class="{c}__scroll" role="region" aria-labelledby="{uid}-caption" tabindex="0">')
    if busy:
        out.append(f'    <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>')
    out.append(f'    <table class="{c}__table"{BUSY if busy else ""}>')
    out.append(f'      <caption class="{c}__caption" id="{uid}-caption">{esc(m["caption"])}</caption>')
    head = f'<th class="{c}__corner" scope="col">{esc(m["corner"])}</th>'
    for r in roles:
        note = ""
        if r.get("locked"):
            note = f'<span class="{c}__rolenote" id="{uid}-{r["id"]}-note">{icon("lock", 12)}{esc(m["locked_text"])}</span>'
        elif r.get("base"):
            note = f'<span class="{c}__rolenote">{esc(fill(m["custom_text"], base=names.get(r["base"], "")))}</span>'
        head += f'<th class="{c}__role" scope="col"><span class="{c}__rolename">{esc(r["name"])}</span>{note}</th>'
    out.append(f"      <thead><tr>{head}</tr></thead>")
    span = len(roles) + 1
    if busy:
        out.append(f'      <tbody class="{c}__area">')
        for _ in range(5):
            cells = f'<th class="{c}__perm" scope="row"><span class="{c}__skel" aria-hidden="true"></span></th>'
            for r in roles:
                cells += f'<td class="{c}__cell"><span class="{c}__skel {c}__skel--box" aria-hidden="true"></span></td>'
            out.append(f'        <tr class="{c}__row">{cells}</tr>')
        out.append("      </tbody>")
    else:
        edit = not ro
        for a in areas:
            out.append(f'      <tbody class="{c}__area">')
            if m.get("all_on") and edit:
                cells = f'<th class="{c}__gh" scope="rowgroup">{esc(a["name"])}</th>'
                for r in roles:
                    ks = [kind(r, p["id"]) for p in a["perms"]]
                    free = [k for k in ks if k in ("own", "")]
                    n = len([k for k in free if k == "own"])
                    extra = ""
                    if r.get("locked"):
                        extra = f' checked disabled aria-describedby="{uid}-{r["id"]}-note"'
                    elif not free:
                        extra = " checked disabled"
                    elif n == len(free):
                        extra = " checked"
                    elif n:
                        extra = " data-mixed"
                    cells += (f'<td class="{c}__cell {c}__cell--all"><label class="{c}__hit"><input class="{c}__check" type="checkbox" '
                              f'aria-label="{esc(fill(m["all_label"], area=a["name"], role=r["name"]))}" data-ug="perm-all" data-role="{r["id"]}"{extra}></label></td>')
                out.append(f'        <tr class="{c}__grow">{cells}</tr>')
            else:
                out.append(f'        <tr class="{c}__grow"><th class="{c}__gh" scope="rowgroup" colspan="{span}">{esc(a["name"])}</th></tr>')
            for p in a["perms"]:
                th = f'<span class="{c}__name">{esc(p["name"])}</span>'
                if p.get("risk") and m.get("risk_on"):
                    th += f'<span class="{c}__risk">{icon("alert", 12)}{esc(m["risk_text"])}</span>'
                if m.get("desc_on") and p.get("desc"):
                    th += f'<span class="{c}__pdesc">{esc(p["desc"])}</span>'
                if p.get("needs"):
                    th += f'<span class="{c}__needs">{esc(fill(m["needs_text"], perm=perms[p["needs"]]["name"]))}</span>'
                cells = f'<th class="{c}__perm" scope="row">{th}</th>'
                for r in roles:
                    k = kind(r, p["id"])
                    x = changed.get(r["id"] + " " + p["id"]) if k in ("own", "") else None
                    cls = f"{c}__cell" + (f" {c}__cell--{k}" if k in ("locked", "inherited") else "")
                    ch = (' data-changed="' + ("remove" if x[2] == "remove" else "add") + '"') if (x and edit) else ""
                    nid = f'{uid}-{r["id"]}-{p["id"]}'
                    note = ""
                    if k == "inherited":
                        note = fill(m["inherited_text"], base=names.get(r["base"], ""))
                    elif x and edit:
                        note = m["removed"] if x[2] == "remove" else m["added"] if x[2] == "add" else m["added"] + ": " + fill(m["dep_why"], perm=perms[x[3]]["name"])
                    if ro:
                        if k:
                            inner = f'<span class="{c}__val {c}__val--on">{icon("check")}<span class="{c}__sr">{esc(m["allowed"])}</span></span>'
                        else:
                            inner = f'<span class="{c}__val {c}__val--off"><span aria-hidden="true">—</span><span class="{c}__sr">{esc(m["denied"])}</span></span>'
                        if note:
                            inner += f'<span class="{c}__note">{esc(note)}</span>'
                    else:
                        a2 = [f'class="{c}__check"', 'type="checkbox"', f'aria-label="{esc(label(r, p))}"', f'data-role="{r["id"]}"', f'data-perm="{p["id"]}"']
                        if p.get("needs"):
                            a2.append(f'data-needs="{p["needs"]}"')
                        if p.get("risk") and m.get("risk_on"):
                            a2.append("data-risk")
                        if x and x[2] == "dep":
                            a2.append(f'data-by="{x[3]}"')
                        if k:
                            a2.append("checked")
                        if k in ("locked", "inherited"):
                            a2.append("disabled")
                        if k == "locked":
                            a2.append(f'aria-describedby="{uid}-{r["id"]}-note"')
                        elif note:
                            a2.append(f'aria-describedby="{nid}"')
                        lock = f'<span class="{c}__lock">{icon("lock", 14)}</span>' if k == "locked" else ""
                        inner = f'<label class="{c}__hit"><input {" ".join(a2)}></label>{lock}'
                        if note:
                            inner += f'<span class="{c}__note" id="{nid}">{esc(note)}</span>'
                    cells += f'<td class="{cls}"{ch}>{inner}</td>'
                out.append(f'        <tr class="{c}__row">{cells}</tr>')
            out.append("      </tbody>")
    out += ["    </table>", "  </div>"]
    if m.get("bar") and not ro and not busy:
        n = len(changes)
        count = m["one_change"] if n == 1 else m["many_changes"].replace("{n}", str(n))
        text = {"dirty": count, "saving": m["saving_text"], "saved": m["saved_text"], "error": m["failed_text"]}.get(st, "")
        items = ""
        for x in changes:
            r = [y for y in roles if y["id"] == x[0]][0]
            p = perms[x[1]]
            gone = x[2] == "remove"
            why = f' <span class="{c}__why">({esc(fill(m["dep_why"], perm=perms[x[3]]["name"]))})</span>' if x[2] == "dep" else ""
            risk = f' <span class="{c}__risk">{icon("alert", 12)}{esc(m["risk_text"])}</span>' if (p.get("risk") and m.get("risk_on") and not gone) else ""
            items += (f'<li class="{c}__chg {c}__chg--{"remove" if gone else "add"}"><span class="{c}__chgword">{esc(m["removed"] if gone else m["added"])}</span> '
                      f'{esc(label(r, p))}{why}{risk}</li>')
        dis = ' aria-disabled="true"' if st == "saving" else ""
        out += [f'  <div class="{c}__bar">',
                f'    <div class="{c}__sum"><p class="{c}__status" role="status">{esc(text)}</p><ul class="{c}__changes">{items}</ul></div>',
                f'    <div class="{c}__actions"><button class="{c}__btn {c}__btn--discard" type="reset"{dis}>{esc(m["discard"])}</button>'
                f'<button class="{c}__btn {c}__btn--primary" type="submit"{dis}>{esc(m["save"])}</button></div>',
                "  </div>"]
    out.append(f"</{tag}>")
    return "\n".join(out)


def named(html):
    """The section is named by its heading, the region by its caption, every checkbox and button has a name."""
    top = _re.match(r"<(?:form|section) [^>]*>", html)
    if not top:
        return False
    ref = _re.search(r'aria-labelledby="([^"]+)"', top.group(0))
    if not ref or f'id="{ref.group(1)}"' not in html:
        return False
    region = _re.search(r'<div [^>]*role="region"[^>]*>', html)
    if not region or 'aria-labelledby="' not in region.group(0) or "<caption" not in html:
        return False
    if not all('aria-label="' in x for x in _re.findall(r'<input [^>]*type="checkbox"[^>]*>', html)):
        return False
    for tag in _re.findall(r"<select\b[^>]*>", html):
        sid = _re.search(r'\sid="([^"]+)"', tag)
        if not sid or f'for="{sid.group(1)}"' not in html:
            return False
    return all(_re.sub(r"<[^>]+>", "", b).strip() for b in _re.findall(r"<button [^>]*>.*?</button>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":focus-visible", ":active", ":disabled", ":checked", ":indeterminate", "[data-mixed]", 'aria-invalid="true"',
                'aria-disabled="true"', "[data-changed]", '[data-state="dirty"]', '[data-state="saving"]', '[data-state="saved"]',
                '[data-state="error"]', "__cell--locked", "__cell--inherited", "__risk", "__val--on", "__notice", "__skel", "--ro ",
                "--s ", "--l ", "--sticky", "--one", "@container", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="dirty", name="Unsaved", m=dict(state="dirty")),
    dict(id="saving", name="Saving", m=dict(state="saving")),
    dict(id="saved", name="Saved", m=dict(state="saved")),
    dict(id="error", name="Save failed", m=dict(state="error")),
    dict(id="readonly", name="Read-only", m=dict(readonly=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "dirty", "saving", "error", "readonly", "loading")

LONG_ROLES = [dict(id="owner", name="Workspace owner", locked=True), dict(id="admin", name="Workspace administrator"),
              dict(id="member", name="Member"), dict(id="guest", name="External guest (auditors and accountants)"),
              dict(id="clerk", name="Accounts payable approver, EMEA", base="member")]
LONG_AREAS = [dict(id="inv", name="Invoices, credit notes and payment reminders", perms=[
                 dict(id="inv-view", name="View invoices and credit notes", phrase="view invoices and credit notes",
                      desc="See every invoice, credit note and PDF in Field Operations, with amounts, tax lines and the customer's billing contact, including archived ones."),
                 dict(id="inv-create", name="Create and send", phrase="create and send invoices", desc="Draft invoices from orders or by hand, and send them to customers such as Northwind Traders.", needs="inv-view"),
                 dict(id="inv-approve", name="Approve above the review limit", phrase="approve invoices above the review limit",
                      desc="Approve invoices over €10,000 before they are sent; approvals are recorded in the audit log with the approver's name.", needs="inv-view"),
                 dict(id="inv-delete", name="Delete permanently", phrase="delete invoices permanently",
                      desc="Delete draft and sent invoices, with their payment history. Deleted invoices can't be restored, even by support.", needs="inv-view", risk=True)]),
              dict(id="cus", name="Customers and contacts", perms=[
                 dict(id="cus-view", name="View customers", phrase="view customers", desc="See customer records, contacts, payment terms and credit limits."),
                 dict(id="cus-edit", name="Edit customer details", phrase="edit customer details", desc="Change billing addresses, contacts, payment terms and credit limits.", needs="cus-view"),
                 dict(id="cus-export", name="Export all customers", phrase="export all customers",
                      desc="Download every customer record in the workspace, with names, emails and phone numbers of contacts, as one CSV file.", needs="cus-view", risk=True)])]

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Roles and permissions for invoicing, customer records and exports in Field Operations",
        desc="What each role in Field Operations can see and do. Workspace owners always have every permission. Changes apply to everyone with the role, including the 214 people at Northwind Traders and Acme Logistics, the next time they load a page.",
        roles=LONG_ROLES, areas=LONG_AREAS, desc_on=True,
        ro_note="You can view these permissions because you're a member of Field Operations. Only workspace administrators can change them; ask Priya Nair or Marcus Lee.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        title="Rollen und Berechtigungen",
        desc="Was jede Rolle in Field Operations tun darf. Inhaber haben immer alle Berechtigungen. Änderungen gelten nach dem Speichern für alle mit dieser Rolle.",
        caption="Berechtigungen nach Rolle", corner="Berechtigung",
        roles=[dict(id="owner", name="Inhaber", locked=True), dict(id="admin", name="Administrator"), dict(id="member", name="Mitglied"),
               dict(id="guest", name="Gast"), dict(id="clerk", name="Buchhaltung", base="member")],
        areas=[dict(id="inv", name="Rechnungen", perms=[
                   dict(id="inv-view", name="Ansehen", phrase="Rechnungen ansehen", desc="Alle Rechnungen und ihre PDFs mit Beträgen und Kundendaten sehen."),
                   dict(id="inv-create", name="Erstellen", phrase="Rechnungen erstellen", desc="Rechnungen entwerfen und an Kunden senden.", needs="inv-view"),
                   dict(id="inv-approve", name="Freigeben", phrase="Rechnungen freigeben", desc="Rechnungen über dem Prüflimit freigeben, bevor sie versendet werden.", needs="inv-view"),
                   dict(id="inv-delete", name="Löschen", phrase="Rechnungen löschen", desc="Entwürfe und versendete Rechnungen löschen. Gelöschte Rechnungen lassen sich nicht wiederherstellen.", needs="inv-view", risk=True)]),
               dict(id="cus", name="Kunden", perms=[
                   dict(id="cus-view", name="Ansehen", phrase="Kunden ansehen", desc="Kundendatensätze, Kontakte und Zahlungsbedingungen sehen."),
                   dict(id="cus-edit", name="Bearbeiten", phrase="Kunden bearbeiten", desc="Kundendaten, Kontakte und Zahlungsbedingungen ändern.", needs="cus-view"),
                   dict(id="cus-export", name="Exportieren", phrase="Kunden exportieren", desc="Alle Kundendatensätze mit Kontakten als CSV-Datei herunterladen.", needs="cus-view", risk=True)])],
        label="{role} darf {phrase}", all_label="Alle Berechtigungen für {area} für {role}",
        locked_text="Gesperrt", custom_text="Basiert auf {base}", inherited_text="Geerbt von {base}", needs_text="Erfordert {perm}",
        risk_text="Hohes Risiko", added="Hinzugefügt", removed="Entfernt", dep_why="{perm} erfordert es",
        allowed="Erlaubt", denied="Nicht erlaubt", pick_label="Rolle anzeigen",
        one_change="1 ungespeicherte Änderung", many_changes="{n} ungespeicherte Änderungen", saving_text="Wird gespeichert…",
        saved_text="Berechtigungen gespeichert. Sie gelten, sobald die Personen eine Seite neu laden.",
        failed_text="Speichern fehlgeschlagen. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut; Ihre Änderungen bleiben erhalten.",
        save="Änderungen speichern", discard="Verwerfen", loading_text="Berechtigungen werden geladen…",
        ro_note="Sie können diese Berechtigungen ansehen. Nur Admins des Arbeitsbereichs können sie ändern; wenden Sie sich an Priya Nair.")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", title="الأدوار والصلاحيات",
        desc="ما يمكن لكل دور فعله في Field Operations. يملك المالك كل الصلاحيات دائمًا. تسري التغييرات على كل من لديه الدور عند الحفظ.",
        caption="الصلاحيات حسب الدور", corner="الصلاحية",
        roles=[dict(id="owner", name="المالك", locked=True), dict(id="admin", name="المسؤول"), dict(id="member", name="العضو"),
               dict(id="guest", name="الضيف"), dict(id="clerk", name="محاسب الفواتير", base="member")],
        areas=[dict(id="inv", name="الفواتير", perms=[
                   dict(id="inv-view", name="عرض", phrase="عرض الفواتير", desc="رؤية كل الفواتير وملفات PDF الخاصة بها مع المبالغ وبيانات العملاء."),
                   dict(id="inv-create", name="إنشاء", phrase="إنشاء الفواتير", desc="إعداد الفواتير وإرسالها إلى العملاء.", needs="inv-view"),
                   dict(id="inv-approve", name="اعتماد", phrase="اعتماد الفواتير", desc="اعتماد الفواتير التي تتجاوز حد المراجعة قبل إرسالها.", needs="inv-view"),
                   dict(id="inv-delete", name="حذف", phrase="حذف الفواتير", desc="حذف المسودات والفواتير المرسلة. لا يمكن استعادة الفواتير المحذوفة.", needs="inv-view", risk=True)]),
               dict(id="cus", name="العملاء", perms=[
                   dict(id="cus-view", name="عرض", phrase="عرض العملاء", desc="رؤية سجلات العملاء وجهات الاتصال وشروط الدفع."),
                   dict(id="cus-edit", name="تعديل", phrase="تعديل العملاء", desc="تغيير بيانات العملاء وجهات الاتصال وشروط الدفع.", needs="cus-view"),
                   dict(id="cus-export", name="تصدير", phrase="تصدير العملاء", desc="تنزيل كل سجلات العملاء مع جهات الاتصال في ملف CSV.", needs="cus-view", risk=True)])],
        label="{role}: {phrase}", all_label="كل صلاحيات {area} لدور {role}",
        locked_text="مقفل", custom_text="مبني على {base}", inherited_text="موروث من {base}", needs_text="يتطلب {perm}",
        risk_text="خطورة عالية", added="أُضيف", removed="أُزيل", dep_why="مطلوب من أجل {perm}",
        allowed="مسموح", denied="غير مسموح", pick_label="عرض الدور",
        one_change="تغيير واحد غير محفوظ", many_changes="{n} تغييرات غير محفوظة", saving_text="جارٍ الحفظ…",
        saved_text="تم حفظ الصلاحيات. تسري عند تحميل الصفحة التالية.",
        failed_text="تعذّر الحفظ. تحقق من اتصالك وحاول مرة أخرى؛ تغييراتك محفوظة هنا.",
        save="حفظ التغييرات", discard="تجاهل", loading_text="جارٍ تحميل الصلاحيات…",
        ro_note="يمكنك عرض هذه الصلاحيات. يستطيع مسؤولو مساحة العمل فقط تغييرها؛ تواصل مع Priya Nair.")),
]

CONTROLS = [
    dict(id="size", name="Density", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="header", name="Header", default="static", options=[
        dict(id="static", name="Static", m={}),
        dict(id="sticky", name="Sticky", m=dict(sticky=True))]),
    dict(id="narrow", name="When narrow", default="scroll", options=[
        dict(id="scroll", name="Scroll", m={}),
        dict(id="one", name="One role", m=dict(one=True))]),
]

PARTS = [
    dict(id="desc", name="Descriptions", m=dict(desc_on=True), off=dict(desc_on=False)),
    dict(id="all", name="Select all per area", m=dict(all_on=True), off=dict(all_on=False), on=True, js=True),
    dict(id="risk", name="Risk labels", m=dict(risk_on=True), off=dict(risk_on=False), on=True),
    dict(id="bar", name="Save bar", m=dict(bar=True), off=dict(bar=False), on=True, js=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Headers", "th with scope")
WIDTH_LABEL = "Container width"
JS = dict(file="permissions.js", parts=["*"], note="Select all per area, the dependency ticks and the unsaved summary need",
          facts="adds Select all per area, ticks what a permission needs and lists unsaved changes")
FORCE_FIRST = ("__check", "__check", '[data-role="member"][data-perm="inv-approve"]')   # hover and focus on one cell
ANATOMY_DEMO = dict(state="dirty", desc_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "left", "__role": "top", "__rolenote": "top", "__gh": "left", "__perm": "left", "__risk": "right",
                 "__needs": "left", "__check": "right", "__cell--inherited": "right", "__note": "right", "__bar": "left", "__changes": "left",
                 "__btn--primary": "top"}
ANATOMY_PICK = {"__role": 1, "__rolenote": 0, "__gh": 0, "__perm": 2, "__risk": 0, "__needs": 1, "__check": 9, "__cell--inherited": 0,
                "__note": 4, "__changes": 0, "__btn--primary": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-permissions.js composes the same way; tools/check.py compares the two."""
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
    """What render-permissions.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
NARROW = dict(one=True, width="narrow")
EDGES = [
    dict(id="long-text", title="Long role and permission names", why="Custom roles get named after teams and regions, and permissions carry a sentence of legal or billing detail; columns sized for “Admin” and “View” push the matrix off the page.",
         rule="Role names and permission text wrap inside their cells; the first column keeps a minimum width and the region scrolls sideways instead of crushing the checkbox columns.",
         ms=[CONTENT[0]["m"]], wide=True),
    dict(id="translation", title="30% longer when translated", why="German role names and permission phrases run 30–40% longer, and the change summary repeats them in full sentences.",
         rule="Headers wrap rather than truncate, the change list wraps per line, and Discard and Save stay together when the bar wraps.",
         ms=[dict(CONTENT[1]["m"], state="dirty")], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the permission column moves to the right, the sticky column has to stick on that side, and the change marks must not point the wrong way.",
         rule="Lay out with logical properties: the first column sticks to inset-inline-start, its rule is border-inline-end, and the changed-cell mark is a bar under the cell rather than on one side.",
         ms=[dict(CONTENT[2]["m"], state="dirty")], wide=True),
    dict(id="headers", title="Every box says who and what", why="Thirty-five identical checkboxes read as “checkbox, not checked” thirty-five times; a screen reader user can't tell which role or permission one changes.",
         rule="Use a real table (th scope=\"col\" for roles, scope=\"row\" for permissions, scope=\"rowgroup\" for areas) and name each box in full: “Admin can approve invoices”.",
         ms=[{}]),
    dict(id="keyboard", title="Many tab stops", why="Five roles and seven permissions are 35 checkboxes plus 10 Select alls; tabbing through them to reach Save is slow, and a custom grid that drops native checkboxes loses Space and form submission.",
         rule="Keep native checkboxes in reading order (Tab, Space), let Select all per area do the bulk work, and put Save last. Only switch to role=\"grid\" with arrow keys if you build and test its whole keyboard model.",
         ms=[dict(size="l")]),
    dict(id="group-select", title="Select all in an area", why="Granting a new role a whole area box by box is tedious, and a parent box shown as off when some of its permissions are on misleads.",
         rule="Each area row has a Select all per role. When some of its permissions are on it shows a dash and reads “mixed” (input.indeterminate, set by permissions.js; data-mixed draws it before the script runs). It skips locked and inherited boxes.",
         ms=[dict(state="dirty")]),
    dict(id="locked", title="Locked, said in words", why="A greyed-out column with no reason looks like a bug, and disabled checkboxes alone don't say that Owners can't lose access by design.",
         rule="The locked role's header says “Locked” with a lock, every box in it shows a lock and is checked and disabled, and each box is described by the header's word.",
         ms=[dict(NARROW, pick=0)]),
    dict(id="inherited", title="Inherited, with the source", why="A custom role built on Member shows ticks that can't be cleared here; without the source, admins untick and re-tick in vain or file a bug.",
         rule="Inherited boxes are checked and disabled and say “Inherited from Member” under the box and to screen readers. To remove one, change the role it comes from.",
         ms=[dict(NARROW, pick=4)]),
    dict(id="dependencies", title="Approve needs View", why="A role that can approve invoices it can't see fails at the first invoice, and silently adding View leaves admins unsure what they granted.",
         rule="Each dependent row says what it needs. Ticking Approve ticks View in the same column, marks the cell “Added: Approve needs it” and announces it; clearing View clears Approve and says so.",
         ms=[dict(NARROW, state="dirty", pick=3)]),
    dict(id="risk", title="Dangerous permissions, in words", why="Delete and Export look like any other box, so they get granted in bulk with the rest of an area, and a red cell alone means nothing to colour-blind admins.",
         rule="Flag them “High risk” with an icon in the row header, say what makes them risky in the description, and repeat the flag in the change summary before Save.",
         ms=[dict(desc_on=True)]),
    dict(id="unsaved", title="Unsaved changes and what changed", why="Admins tick a dozen boxes across two areas and five roles, then can't remember what they changed before they press Save, or leave without saving.",
         rule="Mark each changed cell with a bar and a word, count the changes in a status line, and list each one as a sentence (“Added: Guest can approve invoices”) above Discard and Save. When saving fails, say so there and keep every change.",
         ms=[dict(state="dirty"), dict(state="error", bar=True)]),
    dict(id="sticky", title="Long matrices", why="Thirty rows down, nobody remembers which column is Member and which is Guest; scrolled sideways, nobody remembers which row is Approve.",
         rule="Inside a scrolling region, the role names stick to the top and the permission column to the start, each with an opaque background so cells don't show through.",
         ms=[dict(sticky=True, desc_on=True)]),
    dict(id="narrow", title="One role at a time on narrow screens", why="On a phone, in a drawer or a split view, five role columns become a sideways scroll where the permission names are out of sight.",
         rule="Below about 560px of container, show the permissions and one role, with a Show role picker above. It's CSS only (:has() on the chosen option); the scrolling matrix stays available for comparing roles.",
         ms=[dict(NARROW), dict(width="narrow")]),
    dict(id="readonly", title="Read-only for non-admins", why="People who can't edit still need to see what their role allows, but a matrix of disabled checkboxes is low-contrast, skipped by Tab and gives no reason.",
         rule="Show a tick or a dash with the word for screen readers (“Allowed”, “Not allowed”), say why it's read-only and who can change it, and leave out Select all and Save.",
         ms=[dict(readonly=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the tints, the heatmap fills, the changed-cell bar and the custom box fill.",
         rule="Boxes are drawn in ButtonText and Highlight, changed cells get a dashed outline, tags and the notice get borders, and focus rings use Highlight. The words (Locked, Inherited, Added, High risk) carry the meaning.",
         ms=[dict(state="dirty")]),
]

SPEC = dict(
    use=["Setting what each role can do, when roles are few (up to about seven) and permissions are grouped by area.",
         "Reviewing who can do what across roles before an audit or a new hire.",
         "Building a custom role from an existing one and adjusting a few permissions."],
    avoid=[("One person's access, or a handful of exceptions", "a per-user access list"),
           ("Dozens of roles, or roles per project", "a role list with a details page per role"),
           ("A single on/off setting that applies at once", "a toggle"),
           ("Choosing one role for a person", "a select or radio group")],
    anatomy=[("Heading", "__title", "Required", "An <h2> that names the form; the description says who it affects."),
             ("Role header", "__role", "Required", "A th with scope=\"col\" per role; centred over its column."),
             ("Role note", "__rolenote", "Optional", "“Locked” with a lock for the owner role, “Based on Member” for a custom role."),
             ("Area", "__gh", "Required", "A th with scope=\"rowgroup\" heading each tbody, with Select all per role."),
             ("Permission", "__perm", "Required", "A th with scope=\"row\": the name, a risk flag, a description and what it needs."),
             ("Risk flag", "__risk", "Optional", "“High risk” in words and an icon, on Delete and Export."),
             ("Needs", "__needs", "Optional", "The permission this one depends on, such as “Needs View”."),
             ("Checkbox", "__check", "Required", "A native checkbox named in full: “Admin can approve invoices”."),
             ("Inherited cell", "__cell--inherited", "Optional", "Checked and disabled, with its source in words."),
             ("Cell note", "__note", "Optional", "Inherited from, Added, Removed or why it was added; describes the box."),
             ("Save bar", "__bar", "Optional", "The role=\"status\" count, the list of changes, Discard and Save."),
             ("Change list", "__changes", "Optional", "Each unsaved change as a sentence, with risk flags repeated."),
             ("Save", "__btn--primary", "Required", "A submit button; aria-disabled while saving so focus stays.")],
    keys=[("Tab / Shift+Tab", "Move to the scrolling region, then through Select all and each checkbox row by row, then Discard and Save."),
          ("← → ↑ ↓", "Scroll the region sideways and down when it has focus."),
          ("Space", "Toggles the focused checkbox; on Select all, toggles every editable box of that role in the area."),
          ("Enter", "Submits the form: the same as Save. On the narrow picker, the browser's own select keys choose a role.")],
    sr=[("Entering", "“Roles and permissions, form.” Then “Permissions by role, region. Table, 6 columns.”"),
        ("A box", "“Admin can approve invoices, checkbox, checked”; table navigation also reads the row and column headers."),
        ("Select all", "“All permissions in Invoices for Member, checkbox, mixed”, once permissions.js has set the mixed state."),
        ("Locked", "“Owner can delete invoices, checkbox, checked, dimmed. Locked.”"),
        ("Inherited", "“Billing clerk can view invoices, checkbox, checked, dimmed. Inherited from Member.”"),
        ("Dependency", "After ticking Guest’s Approve, the status line says “2 unsaved changes. Guest can view invoices (Approve needs it)”; the added box is described as “Added: Approve needs it”."),
        ("Read-only", "Each cell reads “Allowed” or “Not allowed” with its row and column headers.")],
    responsive=[("Wide matrices", "The region scrolls; the permission column sticks to the start and, with a sticky header, the role names to the top."),
                ("Narrow containers", "With One role on, below about 560px the picker shows and one role column at a time; it follows the container, so it works in drawers."),
                ("Touch", "Density L and coarse pointers give 44px hit areas around each box; S keeps at least 25px."),
                ("Zoom 200%", "Role names and permission text wrap; the region scrolls rather than squeezing the boxes."),
                ("High contrast", "Boxes, changed cells, tags and focus rings keep system colours; the words carry the meaning.")],
    dos=[(dict(state="dirty", risk_on=False), "Don't let Delete and Export look like any other box.",
          dict(state="dirty"), "Do flag risky permissions in words, in the row and in the change list."),
         (dict(state="dirty", bar=False), "Don't make people remember what they changed.",
          dict(state="dirty"), "Do list every change in a sentence before Save."),
         (dict(readonly=True, ro_note=""), "Don't show read-only access with no reason.",
          dict(readonly=True), "Do say why it's read-only and who can change it."),
         (dict(size="s"), "Don't use the small density where people tap.",
          dict(size="l"), "Do use L on touch screens: 44px around every box.")],
)
