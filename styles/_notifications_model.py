"""Notification centres, covered end to end: one anatomy, seven looks, three densities, every state and the edge
cases a real inbox of notifications hits. Rendered by render() here and, in the browser, by
src/assets/js/render-notifications.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="notif-{look}[ --compact|--comfortable]" aria-labelledby="{uid}-title" [lang] [dir]>
            <div __head><h2 __title id>Notifications</h2>
              <div __tools><button __read-all [aria-disabled]>Mark all as read</button><a __set href aria-label>svg</a></div></div>
            [<fieldset __filter><legend __sr>Show</legend><label __chip><input __radio type="radio">All</label>…</fieldset>]
            <div __bar[ __bar--sr]><p __live id role="status">…</p>[<button __btn aria-describedby>Undo | Show</button>]</div>
            <h3 __day>Today</h3>
            <ul __list role="list">
              <li __item[ __item--unread][ __item--system|failed]>
                [<span __lead aria-hidden>PN[<span __plus>+4</span>] | svg</span>]
                <div __body>
                  <p __text id>[<span __sr>Unread: </span>]<span __actor>Priya Nair</span> mentioned you on <a __link href aria-describedby>PO-20417</a></p>
                  [<p __detail>…</p>]
                  <p __meta><time __time datetime>12 min ago</time>[<span __tag>System</span>]</p>
                  [<div __do><button __btn--primary>Approve</button><button __btn>Decline</button></div> | <p __result tabindex="-1">]
                </div>
                [<span __dot aria-hidden>]
                [<div __acts><button __act aria-label="Mark as read" aria-describedby><button __act aria-label="More actions"></div>]
              </li>
            </ul>
            [<div __foot><a __view-all>View all notifications</a></div>]
          </section>
Each notification is one sentence from one translatable template per type; the object is the row's one link,
stretched over the row with ::after, and the buttons sit above it. The status line is in the panel from the start
and stays there, so whatever your code writes into it (a new arrival, Mark all as read, an approval) is announced
politely without moving focus. No JavaScript: your code marks, undoes, approves and fetches.
Opened from the bell, wrap the section's content in a non-modal <dialog> (dialog.show()) labelled by the same heading.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"dots": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "check": '<path d="M20 6 9 17l-5-5"/>',
         "done": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
         "sliders": '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
         "tool": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Each look mostly re-points the private variables the base rules read (--_bg, --_new, --_hover, --_acc ...).
LOOKS = [
    dict(id="panel", name="Popover panel", family="Panel", rules=[
        ".{c} { --_new: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #ffffff)); border: 1px solid var(--_line); border-radius: 16px; box-shadow: 0 16px 40px -16px rgba(16, 24, 40, .28), 0 2px 6px rgba(16, 24, 40, .06); overflow: hidden; }",
        ".{c}__filter { gap: calc(16px * var(--_k)); padding-bottom: 0; border-bottom: 1px solid var(--_line); }",
        ".{c}__chip { min-height: 36px; padding-inline: 2px; border: 0; border-radius: 4px 4px 0 0; box-shadow: inset 0 -2px 0 transparent; }",
        ".{c}__chip:hover { box-shadow: inset 0 -2px 0 var(--_line); }",
        ".{c}__chip:active { background: none; }",
        ".{c}__chip:has(:checked) { background: none; color: var(--_fg); box-shadow: inset 0 -2px 0 var(--_acc); }",
        ".{c}__chip:has(:focus-visible) { outline-offset: 0; }",
        ".{c}__filter + .{c}__bar { margin-block-start: calc(8px * var(--_k)); }",
        ".{c}__foot { background: var(--_hover); }"],
     note="The reference: a framed panel with a soft shadow and underline tabs, as it opens from the bell. Unread rows get a faint tint on top of the dot and bold text."),
    dict(id="page", name="Full page", family="Page", rules=[
        ".{c} { --_bg: transparent; --_av: calc(36px * var(--_k)); max-width: 680px; }",
        ".{c}__title { font-size: 20px; line-height: 28px; }",
        ".{c}__day { padding-block-start: calc(16px * var(--_k)); border-bottom: 1px solid var(--_line); color: var(--_fg); font-size: 13px; }",
        ".{c}__item + .{c}__item { border-top: 1px solid var(--_line); }",
        ".{c}__foot { border-top-color: var(--_line); }"],
     note="No frame and hairline rows, for the full notifications page or an inbox column, where a panel's border would be a box in a box."),
    dict(id="cards", name="Card feed", family="Feed", rules=[
        ".{c} { --_bg: var(--bg-2, #f4f5f7); --_hover: color-mix(in srgb, var(--fg, #111318) 4%, var(--bg, #ffffff)); --_rowr: 12px; padding-block-end: calc(8px * var(--_k)); border-radius: 16px; }",
        ".{c}__list { display: flex; flex-direction: column; gap: calc(8px * var(--_k)); padding-inline: calc(8px * var(--_k)); }",
        ".{c}__item { border: 1px solid var(--_line); background: var(--_card); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__item--unread { border-color: color-mix(in srgb, var(--accent, #2f62e8) 45%, var(--_line)); }",
        ".{c}__day { padding-inline: calc(12px * var(--_k)); }",
        ".{c}__bar:not(.{c}__bar--sr):has(.{c}__live:not(:empty)) { border: 1px solid var(--_line); background: var(--_card); }",
        ".{c}__foot { padding-block-end: 0; border-top: 0; }"],
     note="Each notification is its own card on a tinted tray, so rows with inline actions (Approve, Retry) stay easy to tell apart. For an activity hub or a dashboard column."),
    dict(id="rail", name="Accent rail", family="Surface", rules=[
        ".{c} { --_new: color-mix(in srgb, var(--accent, #2f62e8) 5%, var(--bg, #ffffff)); border-block: 1px solid var(--_line); }",
        '.{c}__item::before { content: ""; position: absolute; inset-block: 0; inset-inline-start: 0; width: 3px; background: transparent; transition: background-color .12s; }',
        ".{c}__item:has(.{c}__link):hover:not(.{c}__item--unread)::before { background: color-mix(in srgb, var(--accent, #2f62e8) 35%, transparent); }",
        ".{c}__item--unread::before { background: var(--_acc); }",
        ".{c}__item--failed::before { background: var(--_bad); }",
        ".{c}__item + .{c}__item { border-top: 1px solid var(--_line); }"],
     note="A 3px rail on the start edge of unread rows (red on failures), so a triage queue of approvals and assignments shows at a glance what still needs you."),
    dict(id="ledger", name="Ledger", family="Minimal", rules=[
        ".{c} { --_av: calc(28px * var(--_k)); border-top: 2px solid var(--_fg); font-variant-numeric: tabular-nums; }",
        ".{c}__title { font-size: 13px; letter-spacing: .06em; text-transform: uppercase; }",
        ".{c}__day { border-bottom: 1px solid var(--_fg); color: var(--_fg); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; }",
        ".{c}__item + .{c}__item { border-top: 1px dashed var(--_line); }",
        '.{c} :is(.{c}__time, .{c}__n, .{c}__tag) { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__lead { border: 1px solid currentColor; border-radius: 4px; background: none; }",
        ".{c}__tag { border: 1px solid var(--_line); border-radius: 0; background: none; letter-spacing: .05em; text-transform: uppercase; }",
        ".{c} :is(.{c}__dot, .{c}__plus) { border-radius: 2px; }",
        ".{c}__chip { border-radius: 4px; }"],
     note="Monospaced times, outlined square initials and dashed rules: for admin consoles where people read notifications like a log and scan by time."),
    dict(id="dark", name="Dark", family="Contained", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #a0a7b4; --_line: rgba(255, 255, 255, .12); --_bg: #14161c; --_card: #1b1e26; --_hover: rgba(255, 255, 255, .06); --_press: rgba(255, 255, 255, .1); --_new: rgba(143, 176, 255, .08); --_acc: #8fb0ff; --_onacc: #0b1020; --_ok: #47cd89; --_bad: #ff9c8f; --_ring: #8fb0ff; border-radius: 16px; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 16px 40px -16px rgba(0, 0, 0, .5); color-scheme: dark; }",
        ".{c}__chip:has(:checked) { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__chip:has(:checked) .{c}__n { background: #0b1020; color: #8fb0ff; }",
        ".{c}__lead { background: rgba(143, 176, 255, .16); color: #c9d7ff; }",
        ".{c}__lead--system { background: rgba(255, 255, 255, .08); color: var(--_muted); }",
        ".{c}__lead--failed { background: rgba(255, 156, 143, .14); color: #ff9c8f; }"],
     note="Its own dark panel and palette, so it reads the same on light and dark pages: operations consoles, monitoring and media tools."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); --_line: var(--fg, #111318); --_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_card: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_hover: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); --_press: #ffe68a; --_new: color-mix(in srgb, var(--bg, #ffffff) 86%, #ffcd05); --_acc: var(--fg, #111318); --_onacc: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_ok: var(--success, #067647); --_bad: var(--danger, #b42318); --_ring: var(--fg, #111318); --_r: 0px; border: 2px solid var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__head { border-bottom: 2px solid var(--fg, #111318); background: #111111; color: #fffdf5; }",
        ".{c}__head .{c}__title { color: #fffdf5; }",
        ".{c}__head :is(.{c}__read-all, .{c}__set) { color: #ffd23f; }",
        '.{c}__head .{c}__read-all[aria-disabled="true"] { color: #c4c4c4; }',
        '.{c}__head .{c}__read-all:hover:not([aria-disabled="true"]) { background: rgba(255, 253, 245, .16); }',
        ".{c}__head .{c}__set:hover { background: rgba(255, 253, 245, .16); color: #ffd23f; }",
        ".{c}__head :is(.{c}__read-all, .{c}__set):focus-visible { outline-color: #ffd23f; }",
        ".{c}__filter { padding-block-start: calc(10px * var(--_k)); }",
        ".{c}__chip { border: 2px solid var(--fg, #111318); border-radius: 0; color: var(--fg, #111318); }",
        ".{c}__chip:has(:checked) { border-color: var(--fg, #111318); background: #ffd23f; color: #111; }",
        ".{c}__n { border-radius: 0; background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__day { border-block: 2px solid var(--fg, #111318); background: #ffd23f; color: #111; text-transform: uppercase; }",
        ".{c}__item + .{c}__item { border-top: 2px solid var(--fg, #111318); }",
        ".{c}__lead { border: 2px solid var(--fg, #111318); border-radius: 0; background: #ffd23f; color: #111; }",
        ".{c}__lead--system { background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__lead--failed { background: #ffd8d3; color: #b42318; }",
        ".{c} :is(.{c}__dot, .{c}__plus) { border-radius: 0; }",
        ".{c}__dot { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__tag { border: 2px solid var(--fg, #111318); border-radius: 0; color: var(--fg, #111318); }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__btn:active:not(:disabled) { box-shadow: 1px 1px 0 var(--fg, #111318); transform: translate(2px, 2px); }",
        ".{c}__bar:not(.{c}__bar--sr):has(.{c}__live:not(:empty)) { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); }",
        ".{c}__foot { border-top: 2px solid var(--fg, #111318); }",
        # the yellow pressed row and button keep a dark ink in every theme
        ".{c}__item:has(.{c}__link:active) { --_fg: #111318; --_muted: #3d3d3d; }",
        ".{c}__item:has(.{c}__link:active) .{c}__dot { background: #111318; }",
        ".{c}__btn:not(.{c}__btn--primary):active:not(:disabled) { color: #111318; }",
        ".{c}__btn--primary:hover:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #ffffff)); }"],
     note="Its own cream panel, 2px frame, hard shadow and a black header bar, with yellow day strips: for playful products and internal tools with a voice."),
]
FAMILIES = ["Panel", "Page", "Feed", "Surface", "Minimal", "Contained", "Playful"]


def _pack(rules, n=3):
    """Up to n plain rules per line. A rule for the hover, focus or pressed state of a row or its link keeps a line of
    its own, because the gallery's forced-state copies (forced.css) are made line by line."""
    out, buf = [], []
    for r in rules:
        if r.startswith("@") or (any(p in r for p in (":hover", ":focus", ":active")) and ("__item" in r or "__link" in r)):
            out += [" ".join(buf)] if buf else []
            out.append(r)
            buf = []
            continue
        buf.append(r)
        if len(buf) == n:
            out.append(" ".join(buf))
            buf = []
    return out + ([" ".join(buf)] if buf else [])


def look_css(L):
    c = f"notif-{L['id']}"
    A = "var(--accent, #2f62e8)"
    # The row lists are the size containers, not the panel: a contained panel would have no width of its own and
    # collapse in a fit-content parent such as a <dialog>
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_bg: var(--bg, #ffffff); --_card: var(--bg, #ffffff); "
        f"--_hover: var(--bg-2, #f4f5f7); --_press: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); --_new: transparent; --_acc: {A}; --_onacc: var(--on-accent, #ffffff); "
        f"--_ok: var(--success, #067647); --_bad: var(--danger, #b42318); --_ring: {A}; --_r: 8px; --_rowr: 0px; --_px: calc(16px * var(--_k)); --_py: calc(14px * var(--_k)); "
        f"--_gap: calc(12px * var(--_k)); --_av: calc(32px * var(--_k)); --_btn: max(24px, calc(28px * var(--_k))); "
        f"position: relative; box-sizing: border-box; width: 100%; max-width: 440px; background: var(--_bg); color: var(--_fg); font-size: 14px; line-height: 20px; }}",
        # header: the title, Mark all as read and the settings link
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; padding: calc(16px * var(--_k)) var(--_px) calc(10px * var(--_k)); }}",
        f".{c}__title {{ margin: 0; color: var(--_fg); font-size: 16px; font-weight: 600; line-height: 24px; letter-spacing: -.01em; }}",
        f".{c}__tools {{ display: flex; align-items: center; gap: 4px; margin-inline-end: -6px; }}",
        f".{c}__read-all {{ box-sizing: border-box; min-height: var(--_btn); padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--_acc); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .12s; }}",
        f'.{c}__read-all:hover:not([aria-disabled="true"]) {{ background: color-mix(in srgb, var(--_acc) 10%, transparent); }}',
        f'.{c}__read-all:active:not([aria-disabled="true"]) {{ background: color-mix(in srgb, var(--_acc) 16%, transparent); }}',
        f'.{c}__read-all[aria-disabled="true"] {{ color: var(--_muted); cursor: not-allowed; }}',
        f".{c}__set {{ display: grid; flex: none; place-items: center; width: var(--_btn); height: var(--_btn); border-radius: 6px; color: var(--_muted); text-decoration: none; }}",
        f".{c}__set:hover {{ background: color-mix(in srgb, var(--_fg) 8%, transparent); color: var(--_fg); }}",
        f".{c}__set:active {{ background: color-mix(in srgb, var(--_fg) 14%, transparent); }}",
        f".{c} :is(.{c}__read-all, .{c}__set, .{c}__act, .{c}__btn, .{c}__view-all):focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        # the filter: native radios, one tab stop, arrow keys choose
        f".{c}__filter {{ display: flex; flex-wrap: wrap; gap: 6px; min-inline-size: 0; margin: 0; padding: 0 var(--_px) calc(10px * var(--_k)); border: 0; }}",
        f".{c}__chip {{ position: relative; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(10px * var(--_k)); border: 1px solid var(--_line); border-radius: 999px; color: var(--_muted); font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .12s, color .12s; }}",
        f".{c}__radio {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }}",
        f".{c}__chip:hover {{ border-color: var(--_muted); color: var(--_fg); }}",
        f".{c}__chip:active {{ background: var(--_hover); }}",
        f".{c}__chip:has(:checked) {{ border-color: var(--_fg); background: var(--_fg); color: var(--_card); }}",
        f".{c}__chip:has(:focus-visible) {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__n {{ box-sizing: border-box; min-width: 18px; padding: 0 5px; border-radius: 999px; background: var(--_acc); color: var(--_onacc); font-size: 11px; font-weight: 600; line-height: 18px; text-align: center; font-variant-numeric: tabular-nums; }}",
        # the status line: always in the panel (empty when there's nothing to say), so what's written into it is announced
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; margin: 0 var(--_px); }}",
        f".{c}__live {{ flex: 1 1 14em; margin: 0; color: var(--_fg); font-size: 13px; line-height: 18px; }}",
        f".{c}__bar:not(.{c}__bar--sr):has(.{c}__live:not(:empty)) {{ margin-block-end: calc(8px * var(--_k)); padding-block: calc(6px * var(--_k)); padding-inline: calc(12px * var(--_k)) calc(6px * var(--_k)); border-radius: var(--_r); background: var(--_hover); }}",
        # buttons: Approve, Decline, Retry, Undo, Show, Try again
        f".{c}__btn {{ box-sizing: border-box; min-height: max(28px, calc(32px * var(--_k))); padding: 0 calc(12px * var(--_k)); border: 1px solid var(--_line); border-radius: var(--_r); background: var(--_card); color: var(--_fg); font: inherit; font-size: 13px; font-weight: 600; line-height: 18px; white-space: nowrap; cursor: pointer; transition: background-color .12s; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--_hover); }}",
        f".{c}__btn:active:not(:disabled) {{ background: var(--_press); }}",
        f".{c}__btn:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__btn--primary {{ border-color: var(--_acc); background: var(--_acc); color: var(--_onacc); }}",
        f".{c}__btn--primary:hover:not(:disabled) {{ background: color-mix(in srgb, var(--_acc) 86%, var(--fg, #111318)); }}",
        f".{c}__btn--primary:active:not(:disabled) {{ background: color-mix(in srgb, var(--_acc) 76%, var(--fg, #111318)); }}",
        # day groups and rows; one link per row, stretched over it, the buttons above it
        f".{c}__day {{ margin: 0; padding: calc(12px * var(--_k)) var(--_px) calc(4px * var(--_k)); color: var(--_muted); font-size: 12px; font-weight: 600; line-height: 16px; }}",
        f".{c}__list {{ margin: 0; padding: 0; list-style: none; container-type: inline-size; }}",
        f".{c}__item {{ position: relative; display: flex; align-items: flex-start; gap: var(--_gap); padding: var(--_py) var(--_px); border-radius: var(--_rowr); background: var(--_rowbg, transparent); transition: background-color .12s; }}",
        f".{c}__item--unread {{ --_rowbg: var(--_new); }}",
        f".{c}__item:has(.{c}__link):hover {{ background: var(--_hover); }}",
        f".{c}__item:has(.{c}__link:active) {{ background: var(--_press); }}",
        # FG-34: muted text on the pressed tint stays at 4.5:1
        f".{c} {{ --_mutedon: color-mix(in srgb, var(--_muted) 70%, var(--_fg)); }}",
        f".{c}__item:has(.{c}__link:active) {{ --_muted: var(--_mutedon); }}",
        f".{c}__link {{ color: inherit; font-weight: 600; text-decoration: none; }}",
        f'.{c}__link::after {{ content: ""; position: absolute; inset: 0; border-radius: var(--_rowr); }}',
        f".{c}__link:focus-visible {{ outline: none; }}",
        f".{c}__link:focus-visible::after {{ outline: 2px solid var(--_ring); outline-offset: -2px; }}",
        f".{c}__item:hover .{c}__link {{ text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__lead {{ position: relative; display: grid; flex: none; place-items: center; width: var(--_av); height: var(--_av); border-radius: 50%; background: color-mix(in srgb, var(--_acc) 14%, var(--_card)); color: color-mix(in srgb, var(--_acc) 70%, var(--_fg)); font-size: 12px; font-weight: 600; line-height: 1; }}",
        f".{c}__lead--system {{ border-radius: 8px; background: var(--_hover); color: var(--_muted); }}",
        f".{c}__lead--failed {{ border-radius: 8px; background: color-mix(in srgb, var(--_bad) 12%, var(--_card)); color: var(--_bad); }}",
        f".{c}__plus {{ position: absolute; inset-inline-end: -6px; bottom: -4px; box-sizing: border-box; min-width: 20px; height: 16px; padding: 0 3px; border: 1.5px solid var(--_card); border-radius: 999px; background: var(--_fg); color: var(--_card); font-size: 11px; line-height: 13px; text-align: center; direction: ltr; }}",
        # the sentence wraps to three lines at most; the full text stays in the markup
        f".{c}__body {{ flex: 1; min-width: 0; }}",
        f".{c}__text {{ display: -webkit-box; margin: 0; overflow: hidden; color: var(--_fg); overflow-wrap: anywhere; -webkit-box-orient: vertical; -webkit-line-clamp: 3; line-clamp: 3; }}",
        f".{c}__actor {{ font-weight: 600; }}",
        f".{c}__item--unread .{c}__text {{ font-weight: 600; }}",
        f".{c}__item--unread :is(.{c}__actor, .{c}__link) {{ font-weight: 700; }}",
        f".{c}__detail {{ margin: 2px 0 0; overflow: hidden; color: var(--_muted); font-size: 13px; line-height: 18px; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 8px; margin: 4px 0 0; color: var(--_muted); font-size: 12px; line-height: 16px; }}",
        f".{c}__time {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__tag {{ padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--_muted) 12%, transparent); color: color-mix(in srgb, var(--_muted) 70%, var(--_fg)); font-size: 11px; font-weight: 600; line-height: 18px; white-space: nowrap; }}",
        f".{c}__item--failed .{c}__tag {{ background: color-mix(in srgb, var(--_bad) 12%, transparent); color: color-mix(in srgb, var(--_bad) 85%, var(--_fg)); }}",
        f".{c}__do {{ position: relative; z-index: 1; display: flex; flex-wrap: wrap; gap: 8px; margin-block-start: calc(8px * var(--_k)); }}",
        f".{c}__result {{ display: flex; align-items: center; gap: 6px; margin: calc(8px * var(--_k)) 0 0; color: var(--_ok); font-size: 13px; font-weight: 600; line-height: 18px; }}",
        f".{c}__result svg {{ flex: none; }}",
        f".{c}__result:focus-visible {{ border-radius: 4px; outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__dot {{ flex: none; width: 8px; height: 8px; margin-block-start: 6px; border-radius: 50%; background: var(--_acc); }}",
        f".{c}__acts {{ position: relative; z-index: 1; display: flex; flex: none; gap: 2px; margin-block: -4px; margin-inline-end: -6px; }}",
        f".{c}__act {{ display: grid; place-items: center; width: var(--_btn); height: var(--_btn); padding: 0; border: 0; border-radius: 6px; background: none; color: var(--_muted); cursor: pointer; }}",
        f".{c}__act:hover:not(:disabled) {{ background: color-mix(in srgb, var(--_fg) 9%, transparent); color: var(--_fg); }}",
        f".{c}__act:active:not(:disabled) {{ background: color-mix(in srgb, var(--_fg) 15%, transparent); }}",
        f".{c}__act:disabled {{ opacity: .45; cursor: not-allowed; }}",
        f".{c}__foot {{ display: flex; justify-content: center; padding: calc(12px * var(--_k)) var(--_px); border-top: 1px solid var(--_line); }}",
        f".{c}__view-all {{ display: inline-flex; align-items: center; min-height: 24px; border-radius: 4px; color: var(--_acc); font-size: 13px; font-weight: 500; text-decoration: none; }}",
        f".{c}__view-all:hover {{ text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__view-all:active {{ color: var(--_fg); }}",
        # caught up, nothing yet, failed to load
        f".{c}__state {{ display: grid; justify-items: center; gap: 4px; padding: calc(32px * var(--_k)) var(--_px); text-align: center; }}",
        f".{c}__state > svg {{ margin-block-end: 4px; color: var(--_ok); }}",
        f".{c}__state--error > svg {{ color: var(--_bad); }}",
        f".{c}__state-title {{ margin: 0; color: var(--_fg); font-weight: 600; }}",
        f".{c}__state-text {{ max-width: 36ch; margin: 0; color: var(--_muted); font-size: 13px; line-height: 18px; }}",
        f".{c}__state .{c}__btn {{ margin-block-start: 8px; }}",
        # skeleton rows, hidden from screen readers; the status line says Loading once
        f".{c}__skel {{ display: block; height: 10px; margin: 5px 0; border-radius: 4px; background: var(--_hover) linear-gradient(90deg, transparent, color-mix(in srgb, var(--_fg) 6%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f".{c}__skel--lead {{ flex: none; width: var(--_av); height: var(--_av); margin: 0; border-radius: 50%; }}",
        f".{c}__skel--a {{ width: 80%; }}",
        f".{c}__skel--b {{ width: 45%; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr, .{c}__bar--sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # densities: padding, gaps and heights follow --_k; 44px targets when comfortable
        f".{c}--compact {{ --_k: calc(.75 * var(--density, 1)); }}",
        f".{c}--comfortable {{ --_k: calc(1.25 * var(--density, 1)); --_btn: 44px; }}",
        f".{c}--comfortable :is(.{c}__btn, .{c}__chip) {{ min-height: 44px; }}",
        f"@container (max-width: 280px) {{ .{c} :is(.{c}__lead, .{c}__skel--lead) {{ display: none; }} }}",
    ]
    lines = lines[:1] + _pack(lines[1:]) + _pack([x.replace("{c}", c) for x in L["rules"]])  # the root rule keeps its own line
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c} :is(.{c}__item, .{c}__chip, .{c}__btn, .{c}__read-all), .{c}__item::before {{ transition: none; }} .{c}__skel {{ animation: none; }} .{c}__btn:active:not(:disabled) {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} :is(.{c}__chip, .{c}__btn, .{c}__tag, .{c}__n) {{ border: 1px solid CanvasText; }} .{c}__item + .{c}__item, .{c}__foot {{ border-color: CanvasText; }} "
        f".{c}__chip:has(:checked) {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} "
        f".{c}__link:focus-visible::after, .{c} :is(.{c}__read-all, .{c}__set, .{c}__act, .{c}__btn, .{c}__view-all, .{c}__result):focus-visible, .{c}__chip:has(:focus-visible) {{ outline-color: Highlight; }} "
        f".{c}__dot, .{c}__item--unread::before {{ forced-color-adjust: none; background: CanvasText; }} .{c}__bar:not(.{c}__bar--sr):has(.{c}__live:not(:empty)) {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model
def _items(L, run=4):
    """Six notifications for one person in one language, newest first: three today, two yesterday, one earlier."""
    P, M = L["people"]
    t = L["times"]
    return [
        dict(id="n1", type="mention", day=0, actor=P, initials=L["initials"][0], obj=L["po17"], href="#PO-20417", detail=L["quote"], time=t[0], iso="2026-12-13T09:42", unread=True),
        dict(id="n2", type="approve", day=0, actor=M, initials=L["initials"][1], obj="PO-20418", href="#PO-20418", detail=L["po18"], time=t[1], iso="2026-12-13T08:51", unread=True),
        dict(id="n3", type="assign", day=0, actor=M, initials=L["initials"][1], obj="INV-2041", href="#INV-2041", detail=L["inv"], time=t[2], iso="2026-12-13T07:05", unread=True),
        dict(id="n4", type="run", day=1, actor=P, initials=L["initials"][0], n=run, obj=L["plan"], href="#delivery-plan", detail=L["comment"], time=t[3], iso="2026-12-12T17:15", unread=False),
        dict(id="n5", type="failed", day=1, actor="", initials="", obj=L["export"], href="#exports", detail=L["why"], time=t[4], iso="2026-12-12T11:02", unread=True),
        dict(id="n6", type="system", day=2, actor="", initials="", obj=L["window"], href="#maintenance", detail=L["maint"], time=t[5], iso="2026-12-09T08:00", unread=False),
    ]


EN = dict(people=("Priya Nair", "Marcus Lee"), initials=("PN", "ML"), po17="PO-20417",
          quote="“Can you confirm the second dock with Northwind Traders before Thursday?”",
          po18="Acme Logistics · €12,480.00 · second truck for Northwind", inv="Northwind Traders · due 18 Dec",
          plan="Northwind delivery plan", comment="Dana Whitfield: “Dock 7 is free from 06:00.”",
          export="November invoices", why="The export timed out after 5 minutes. Your filters are kept.",
          window="Sunday 14 Dec, 02:00–04:00 CET", maint="Field Operations is read-only while it runs. Nothing saved is affected.",
          times=("12 min ago", "1 h ago", "3 h ago", "17:15", "11:02", "Tue 9 Dec"))
LONG = dict(EN, people=("Priya Nair-Venkataraman, Operations Lead EMEA", "Marcus Lee-Fitzgerald"), initials=("PN", "ML"),
            po17="PO-20417 · Northwind Traders International Holdings: Q1 2027 cold-store delivery schedule for docks 3 and 7",
            quote="“Can you confirm the second dock with Northwind Traders before Thursday? The cold-store dock is being refitted and Acme Logistics needs the slot by noon.”",
            po18="Acme Logistics and Freight Forwarding Services · €12,480.00 · second truck for the Northwind Traders two-dock split",
            plan="Northwind Traders International Holdings delivery plan for the Rotterdam, Antwerp and Hamburg depots (Q1 2027)",
            export="November 2026 invoices for Northwind Traders International Holdings and Acme Logistics and Freight Forwarding Services",
            window="Sunday 14 December 2026, 02:00–04:00 Central European Time, all EMEA workspaces")
DE = dict(people=("Priya Nair", "Marcus Lee"), initials=("PN", "ML"), po17="PO-20417",
          quote="„Können Sie die zweite Rampe mit Northwind Traders bis Donnerstag bestätigen?“",
          po18="Acme Logistics · 12.480,00 € · zweiter Lkw für Northwind", inv="Northwind Traders · fällig am 18.12.",
          plan="Northwind-Lieferplan", comment="Dana Whitfield: „Rampe 7 ist ab 06:00 frei.“",
          export="Novemberrechnungen", why="Der Export wurde nach 5 Minuten abgebrochen. Ihre Filter bleiben erhalten.",
          window="Sonntag, 14. Dez., 02:00–04:00 MEZ", maint="Field Operations ist währenddessen schreibgeschützt. Gespeichertes bleibt erhalten.",
          times=("vor 12 Min.", "vor 1 Std.", "vor 3 Std.", "17:15", "11:02", "Di., 9. Dez."))
AR = dict(people=("بريا ناير", "ماركوس لي"), initials=("ب ن", "م ل"), po17="PO-20417",
          quote="«هل يمكنك تأكيد الرصيف الثاني مع Northwind Traders قبل الخميس؟»",
          po18="Acme Logistics · ‏12,480.00 € · شاحنة ثانية لـ Northwind", inv="Northwind Traders · الاستحقاق 18 ديسمبر",
          plan="خطة تسليم Northwind", comment="دانا ويتفيلد: «الرصيف 7 متاح من الساعة 06:00.»",
          export="فواتير نوفمبر", why="انتهت مهلة التصدير بعد 5 دقائق. فلاترك محفوظة.",
          window="الأحد 14 ديسمبر، 02:00–04:00 بتوقيت وسط أوروبا", maint="يكون Field Operations للقراءة فقط أثناء الصيانة. لن يتأثر أي شيء محفوظ.",
          times=("قبل 12 دقيقة", "قبل ساعة", "قبل 3 ساعات", "17:15", "11:02", "الثلاثاء 9 ديسمبر"))

UI_EN = dict(
    title="Notifications", legend="Show", filters=[["all", "All"], ["unread", "Unread"], ["mentions", "Mentions"]],
    mark_all="Mark all as read", settings="Notification settings", unread="Unread: ", read="Mark as read", more="More actions",
    approve="Approve", decline="Decline", retry="Retry", approved="You approved this · just now",
    tags=dict(system="System", failed="Failed"), days=["Today", "Yesterday", "Earlier"],
    tpl=dict(mention="{actor} mentioned you on {obj}", approve="{actor} asked you to approve {obj}", assign="{actor} assigned you {obj}",
             run="{actor} and {n} others commented on {obj}", failed="Couldn't export {obj}", system="Scheduled maintenance: {obj}"),
    marked="{n} notifications marked as read.", marked_one="1 notification marked as read.", undo="Undo",
    arrived="1 new notification from Dana Whitfield.", show_new="Show",
    decided="PO-20418 approved. Marcus Lee will be told.",
    loading="Loading notifications…", error_title="Couldn't load notifications",
    error_text="Check your connection, then try again. Nothing you've read or approved is lost.", try_again="Try again",
    caught_title="You're all caught up", caught_text="No unread notifications. Everything you've read is still under All.", show_all="Show all",
    none_title="No notifications yet", none_text="When someone mentions you, assigns you work or asks for an approval, it shows up here.",
    mentions_title="No mentions", mentions_text="When someone @mentions you in a comment, it shows up here.",
    view_all="View all notifications",
)
UI_DE = dict(
    title="Benachrichtigungen", legend="Anzeigen", filters=[["all", "Alle"], ["unread", "Ungelesen"], ["mentions", "Erwähnungen"]],
    mark_all="Alle als gelesen markieren", settings="Benachrichtigungseinstellungen", unread="Ungelesen: ", read="Als gelesen markieren", more="Weitere Aktionen",
    approve="Freigeben", decline="Ablehnen", retry="Erneut versuchen", approved="Von Ihnen freigegeben · gerade eben",
    tags=dict(system="System", failed="Fehlgeschlagen"), days=["Heute", "Gestern", "Früher"],
    tpl=dict(mention="{actor} hat Sie in {obj} erwähnt", approve="{actor} bittet Sie, {obj} freizugeben", assign="{actor} hat Ihnen {obj} zugewiesen",
             run="{actor} und {n} weitere haben {obj} kommentiert", failed="{obj} konnten nicht exportiert werden", system="Geplante Wartung: {obj}"),
    marked="{n} Benachrichtigungen als gelesen markiert.", marked_one="1 Benachrichtigung als gelesen markiert.", undo="Rückgängig",
    arrived="1 neue Benachrichtigung von Dana Whitfield.", show_new="Anzeigen",
    decided="PO-20418 freigegeben. Marcus Lee wird benachrichtigt.",
    loading="Benachrichtigungen werden geladen…", error_title="Benachrichtigungen konnten nicht geladen werden",
    error_text="Prüfen Sie Ihre Verbindung und versuchen Sie es erneut. Gelesenes und Freigegebenes geht nicht verloren.", try_again="Erneut versuchen",
    caught_title="Sie sind auf dem neuesten Stand", caught_text="Keine ungelesenen Benachrichtigungen. Alles Gelesene finden Sie unter Alle.", show_all="Alle anzeigen",
    none_title="Noch keine Benachrichtigungen", none_text="Wenn Sie jemand erwähnt, Ihnen Arbeit zuweist oder um eine Freigabe bittet, erscheint es hier.",
    mentions_title="Keine Erwähnungen", mentions_text="Wenn Sie jemand in einem Kommentar mit @ erwähnt, erscheint es hier.",
    view_all="Alle Benachrichtigungen anzeigen",
)
UI_AR = dict(
    title="الإشعارات", legend="عرض", filters=[["all", "الكل"], ["unread", "غير المقروءة"], ["mentions", "الإشارات"]],
    mark_all="تعليم الكل كمقروء", settings="إعدادات الإشعارات", unread="غير مقروء: ", read="تعليم كمقروء", more="إجراءات أخرى",
    approve="اعتماد", decline="رفض", retry="إعادة المحاولة", approved="اعتمدتَ هذا الطلب · الآن",
    tags=dict(system="النظام", failed="فشل"), days=["اليوم", "أمس", "سابقًا"],
    tpl=dict(mention="أشار إليك {actor} في {obj}", approve="يطلب منك {actor} اعتماد {obj}", assign="أسند إليك {actor} {obj}",
             run="علّق {actor} و{n} آخرون على {obj}", failed="تعذّر تصدير {obj}", system="صيانة مجدولة: {obj}"),
    marked="تم تعليم {n} إشعارات كمقروءة.", marked_one="تم تعليم إشعار واحد كمقروء.", undo="تراجع",
    arrived="إشعار جديد من دانا ويتفيلد.", show_new="عرض",
    decided="تم اعتماد PO-20418. سيتم إبلاغ ماركوس لي.",
    loading="جارٍ تحميل الإشعارات…", error_title="تعذّر تحميل الإشعارات",
    error_text="تحقّق من اتصالك ثم حاول مرة أخرى. لن تفقد شيئًا قرأته أو اعتمدته.", try_again="حاول مرة أخرى",
    caught_title="لا جديد لديك", caught_text="لا توجد إشعارات غير مقروءة. كل ما قرأته موجود تحت الكل.", show_all="عرض الكل",
    none_title="لا توجد إشعارات بعد", none_text="عندما يشير إليك أحد أو يسند إليك عملًا أو يطلب اعتمادًا، يظهر ذلك هنا.",
    mentions_title="لا توجد إشارات", mentions_text="عندما يشير إليك أحد بـ @ في تعليق، يظهر ذلك هنا.",
    view_all="عرض كل الإشعارات",
)

ITEMS = _items(EN)
BASE = dict(items=ITEMS, ui=UI_EN, filter="all", lead="avatar",
            filter_ui=True, days=True, detail=True, acts=True, settings=True, foot=True)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="notifications"):
    """HTML for one look in one state. m is BASE updated with the controls, state, content and parts."""
    m = {**BASE, **m}
    e = esc
    c = f"notif-{look['id']}"
    T = m["ui"]
    busy, err = bool(m.get("loading")), bool(m.get("error"))
    read_all, decided = bool(m.get("read_all")), bool(m.get("decided"))
    items = m["items"]
    flt = m.get("filter") or "all"

    def unread(x):
        return bool(x.get("unread")) and not read_all and not (decided and x["type"] == "approve")

    raw = sum(1 for x in items if x.get("unread"))
    now_raw = sum(1 for x in items if unread(x))
    total = m.get("unread_total") or 0
    was = total or raw
    now = 0 if read_all else (total - raw + now_raw if total else now_raw)

    mods = f" {c}--{m['size']}" if m.get("size") in ("compact", "comfortable") else ""
    attrs = f'class="{c}{mods}" aria-labelledby="{uid}-title"'
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    out = [f"<section {attrs}>"]
    tools = ""
    if not busy and not err:
        dis = ' aria-disabled="true"' if now == 0 else ""
        tools += f'<button class="{c}__read-all" type="button"{dis}>{e(T["mark_all"])}</button>'
    if m.get("settings"):
        tools += f'<a class="{c}__set" href="#notification-settings" aria-label="{e(T["settings"])}">{icon("sliders", 16)}</a>'
    out.append(f'  <div class="{c}__head"><h2 class="{c}__title" id="{uid}-title">{e(T["title"])}</h2>'
               + (f'<div class="{c}__tools">{tools}</div>' if tools else "") + "</div>")
    if m.get("filter_ui"):
        out.append(f'  <fieldset class="{c}__filter"><legend class="{c}__sr">{e(T["legend"])}</legend>')
        for fid, name in T["filters"]:
            chk = " checked" if fid == flt else ""
            n = ""
            if fid == "unread" and now and not busy and not err:
                n = f'<span class="{c}__n">{"99+" if now > 99 else str(now)}</span>'
            out.append(f'    <label class="{c}__chip"><input class="{c}__radio" type="radio" name="{uid}-show" value="{fid}"{chk}>{e(name)}{n}</label>')
        out.append("  </fieldset>")
    # the status line: in the panel from the start, so what's written into it is announced without moving focus
    text, btn = "", ""
    if busy:
        text = T["loading"]
    elif err:
        text = T["error_title"]
    elif m.get("marked"):
        text, btn = (T["marked_one"] if was == 1 else T["marked"].replace("{n}", str(was))), T["undo"]
    elif decided:
        text = T["decided"]
    elif m.get("arrived"):
        text, btn = T["arrived"], T["show_new"]
    quiet = f" {c}__bar--sr" if busy or err else ""
    b = f'<button class="{c}__btn" type="button" aria-describedby="{uid}-live">{e(btn)}</button>' if btn else ""
    out.append(f'  <div class="{c}__bar{quiet}"><p class="{c}__live" id="{uid}-live" role="status">{e(text)}</p>{b}</div>')

    def state(mod, ic, title, body, action):
        s = f'  <div class="{c}__state{mod}">{ic}<p class="{c}__state-title">{e(title)}</p>'
        if body:
            s += f'<p class="{c}__state-text">{e(body)}</p>'
        if action:
            s += f'<button class="{c}__btn" type="button">{e(action)}</button>'
        return s + "</div>"

    def item(x):
        sid = f"{uid}-{x['id']}"
        new = unread(x)
        t = x["type"]
        flag = t in ("system", "failed")
        cls = f"{c}__item" + (f" {c}__item--unread" if new else "") + (f" {c}__item--{t}" if flag else "")
        lead = ""
        if m.get("lead") != "none":
            if flag:
                lead = f'<span class="{c}__lead {c}__lead--{t}" aria-hidden="true">{icon("tool" if t == "system" else "alert", 16)}</span>'
            elif t == "run":
                lead = f'<span class="{c}__lead" aria-hidden="true">{e(x["initials"])}<span class="{c}__plus">+{e(x["n"])}</span></span>'
            else:
                lead = f'<span class="{c}__lead" aria-hidden="true">{e(x["initials"])}</span>'
        sentence = ""
        for i, part in enumerate(_re.split(r"\{(\w+)\}", T["tpl"][t])):
            if i % 2 == 0:
                sentence += e(part)
            elif part == "actor":
                sentence += f'<span class="{c}__actor">{e(x["actor"])}</span>'
            elif part == "obj":
                sentence += f'<a class="{c}__link" href="{e(x["href"])}" aria-describedby="{sid}">{e(x["obj"])}</a>'
            else:
                sentence += e(x[part])
        sr = f'<span class="{c}__sr">{e(T["unread"])}</span>' if new else ""
        body = f'<p class="{c}__text" id="{sid}">{sr}{sentence}</p>'
        if m.get("detail") and x.get("detail"):
            body += f'<p class="{c}__detail">{e(x["detail"])}</p>'
        tag = f'<span class="{c}__tag">{e(T["tags"][t])}</span>' if flag else ""
        body += f'<p class="{c}__meta"><time class="{c}__time" datetime="{e(x["iso"])}">{e(x["time"])}</time>{tag}</p>'
        if t == "approve" and decided:
            body += f'<p class="{c}__result" tabindex="-1">{icon("check", 14)}{e(T["approved"])}</p>'
        elif t == "approve":
            body += (f'<div class="{c}__do"><button class="{c}__btn {c}__btn--primary" type="button" aria-describedby="{sid}">{e(T["approve"])}</button>'
                     f'<button class="{c}__btn" type="button" aria-describedby="{sid}">{e(T["decline"])}</button></div>')
        elif t == "failed":
            body += f'<div class="{c}__do"><button class="{c}__btn" type="button" aria-describedby="{sid}">{e(T["retry"])}</button></div>'
        dot = f'<span class="{c}__dot" aria-hidden="true"></span>' if new else ""
        acts = ""
        if m.get("acts"):
            rd = f'<button class="{c}__act" type="button" aria-label="{e(T["read"])}" aria-describedby="{sid}">{icon("check", 16)}</button>' if new else ""
            acts = (f'<div class="{c}__acts">{rd}<button class="{c}__act" type="button" aria-label="{e(T["more"])}" aria-describedby="{sid}">'
                    f'{icon("dots", 16)}</button></div>')
        return f'<li class="{cls}">{lead}<div class="{c}__body">{body}</div>{dot}{acts}</li>'

    if busy:
        lead = f'<span class="{c}__skel {c}__skel--lead"></span>' if m.get("lead") != "none" else ""
        out.append(f'  <ul class="{c}__list" aria-hidden="true" aria-busy="true">')
        for _ in range(3):
            out.append(f'    <li class="{c}__item">{lead}<div class="{c}__body"><span class="{c}__skel {c}__skel--a"></span><span class="{c}__skel {c}__skel--b"></span></div></li>')
        out.append("  </ul>")
    elif err:
        out.append(state(f" {c}__state--error", icon("alert", 20), T["error_title"], T["error_text"], T["try_again"]))
    else:
        vis = [x for x in items if flt == "all" or (flt == "unread" and unread(x)) or (flt == "mentions" and x["type"] == "mention")]
        if not vis and flt == "unread":
            out.append(state("", icon("done", 20), T["caught_title"], T["caught_text"], T["show_all"]))
        elif not vis and flt == "mentions":
            out.append(state("", "", T["mentions_title"], T["mentions_text"], T["show_all"]))
        elif not vis:
            out.append(state("", "", T["none_title"], T["none_text"], ""))
        else:
            if m.get("days"):
                groups = [(T["days"][d], [x for x in vis if x["day"] == d]) for d in range(len(T["days"]))]
            else:
                groups = [("", vis)]
            for label, xs in groups:
                if not xs:
                    continue
                if label:
                    out.append(f'  <h3 class="{c}__day">{e(label)}</h3>')
                out.append(f'  <ul class="{c}__list" role="list">')
                for x in xs:
                    out.append("    " + item(x))
                out.append("  </ul>")
    if m.get("foot") and not busy and not err:
        out.append(f'  <div class="{c}__foot"><a class="{c}__view-all" href="#notifications">{e(T["view_all"])}</a></div>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The panel is a region named by its heading; every button and link has a name."""
    if not ('aria-labelledby="' in html and '__title" id="' in html):
        return False
    tags = _re.findall(r"<button [^>]*>.*?</button>", html) + _re.findall(r"<a [^>]*>.*?</a>", html)
    return all('aria-label="' in t.split(">")[0] or _re.sub(r"<[^>]+>", "", t).strip() for t in tags)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__item", "--unread", "__dot", "__link", "__lead--system", "__lead--failed", "__tag", "__do", "__result", "__act", "__read-all",
                '[aria-disabled="true"]', "__chip:has(:checked)", "__bar", "__live", "__state", "__skel", "--compact", "--comfortable",
                ":hover", "focus-visible", ":active", ":disabled", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Row hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="unread", name="Unread only", m=dict(filter="unread")),
    dict(id="marked", name="All marked read", m=dict(read_all=True, marked=True)),
    dict(id="arrived", name="New arrival", m=dict(arrived=True)),
    dict(id="decided", name="Approved", m=dict(decided=True)),
    dict(id="caught-up", name="Caught up", m=dict(filter="unread", read_all=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="error", name="Failed to load", m=dict(error=True)),
]
PARITY_STATES = ("default", "unread", "marked", "decided")

CONTENT = [
    dict(id="long", name="Long names and titles", m=dict(items=_items(LONG))),
    dict(id="translated", name="Translated (German)", m=dict(lang="de", ui=UI_DE, items=_items(DE))),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(lang="ar", dir="rtl", ui=UI_AR, items=_items(AR))),
    dict(id="busy", name="Busy (128 unread)", m=dict(items=_items(EN, run=27), unread_total=128)),
]

CONTROLS = [
    dict(id="size", name="Density", default="default", options=[
        dict(id="compact", name="Compact", m=dict(size="compact")),
        dict(id="default", name="Default", m={}),
        dict(id="comfortable", name="Comfortable", m=dict(size="comfortable"))]),
    dict(id="lead", name="Leading", default="avatar", options=[
        dict(id="avatar", name="Avatar", m={}),
        dict(id="none", name="None", m=dict(lead="none"))]),
]

PARTS = [
    dict(id="filter", name="Filter", m=dict(filter_ui=True), off=dict(filter_ui=False), on=True),
    dict(id="days", name="Day headings", m=dict(days=True), off=dict(days=False), on=True),
    dict(id="detail", name="Detail line", m=dict(detail=True), off=dict(detail=False), on=True),
    dict(id="acts", name="Row actions", m=dict(acts=True), off=dict(acts=False), on=True),
    dict(id="settings", name="Settings link", m=dict(settings=True), off=dict(settings=False), on=True),
    dict(id="foot", name="View all", m=dict(foot=True), off=dict(foot=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Notifications", "who, what and when")
WIDTH_LABEL = "Panel width"
ANATOMY_DEMO = dict(arrived=True)
ANATOMY_BOX = ""  # pins measure against the panel itself
ANATOMY_SIDES = {"__title": "left", "__read-all": "right", "__set": "right", "__filter": "left", "__bar": "left", "__day": "left", "__lead": "left",
                 "__text": "top", "__meta": "right", "__dot": "top", "__acts": "right", "__do": "right", "__foot": "left"}
ANATOMY_PICK = {"__day": 0, "__lead": 0, "__text": 0, "__meta": 0, "__dot": 0, "__acts": 0, "__do": 0}
# hover, focus and pressed show on the first notification only (the first row of the first day)
FORCE_FIRST = ("__item", "__link", ":first-child:not([data-force] ul ~ ul *)")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-notifications.js composes the same way; tools/check.py compares the two."""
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
    """What render-notifications.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
I = ITEMS
LEAN = dict(filter_ui=False, foot=False)
EDGES = [
    dict(id="long-text", title="Long names and titles in a narrow panel", why="Actors, record names and export titles come from people and integrations; a row sized for “PO-20417” turns into six lines of one notification in a 360px panel, and the panel shows one item.",
         rule="The sentence wraps to three lines at most and is cut there; the detail line cuts to one with an ellipsis. The full text stays in the markup, so screen readers read all of it, and the object it opens shows it. Below 280px of panel the avatars step aside.",
         ms=[dict(CONTENT[0]["m"], width="narrow", filter_ui=False)]),
    dict(id="translation", title="30% longer when translated", why="German runs 30–40% longer: “Alle als gelesen markieren” no longer fits beside the title, and filter labels push past the panel's edge.",
         rule="The header wraps Mark all as read under the title rather than shrinking it, the filter wraps, and buttons keep their words on one line. Each notification is one template per type, so the word order can change per language.",
         ms=[dict(CONTENT[1]["m"])]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the avatar, the unread dot, the row actions, the rail and the +4 badge all belong on the other side.",
         rule="Place everything with logical properties (inset-inline, margin-inline, padding-inline) and set dir and lang on the panel, so rows mirror themselves. Record numbers like PO-20418 stay left to right inside the sentence.",
         ms=[dict(CONTENT[2]["m"])], wide=True),
    dict(id="unread", title="Unread, three ways", why="An unread state shown only by a blue dot disappears for colour-blind people, in high contrast and for screen readers, who can't tell what they've already seen.",
         rule="Mark unread three ways: a dot, bold text, and “Unread:” at the start of the sentence for screen readers. The dot keeps CanvasText in forced colours; a tint, a rail or a card border is a fourth cue, never the only one.",
         ms=[dict(LEAN, items=[I[0], I[3]])]),
    dict(id="mark-all", title="Mark all as read, with Undo", why="Mark all as read is one click from clearing a hundred items, including the approval someone was waiting for. Without a way back, people stop using it and the bell turns into noise.",
         rule="Say what happened in the status line (“4 notifications marked as read.”) and put Undo right beside it. Mark all as read stays in place, with aria-disabled, so focus isn't lost when there's nothing left to mark.",
         ms=[dict(LEAN, read_all=True, marked=True, items=I[:3])]),
    dict(id="needs-action", title="Notifications that need a decision", why="An approval buried behind a link costs a page load per decision, and a button that vanishes after a click leaves people unsure it worked and leaves keyboard users with focus on nothing.",
         rule="Put Approve and Decline in the row, described by the notification. After a decision, replace them with the result in words (“You approved this · just now”), move focus to it (it carries tabindex=\"-1\") and write the outcome into the status line.",
         ms=[dict(LEAN, items=[I[1]]), dict(LEAN, items=[I[1]], decided=True)]),
    dict(id="grouped", title="A run of similar notifications", why="Five comments on one document as five rows push everything else out of the panel, and five pings for one thread teach people to ignore the bell.",
         rule="Fold them into one row: “Priya Nair and 4 others commented on Northwind delivery plan”, with the latest comment as the detail and a +4 on the avatar. The count is in the sentence, so the badge can stay decorative.",
         ms=[dict(LEAN, items=[I[3]])]),
    dict(id="system", title="System notices and personal ones", why="A maintenance window drawn like a teammate's mention either gets lost among them or gets mistaken for something a person asked you to do.",
         rule="Give system notices a tool icon in a square tile instead of a person's initials, no actor in the sentence, and a “System” tag in words. Personal notifications keep the actor first.",
         ms=[dict(LEAN, items=[I[5], I[0]])]),
    dict(id="failed", title="A notification about a failure", why="An export that failed overnight, reported like any other update, gets marked as read and forgotten, and the report never reaches the customer.",
         rule="Show an alert icon, a “Failed” tag in words and danger text, say what happened and what's kept in the detail line, and offer Retry in the row, described by the notification.",
         ms=[dict(LEAN, items=[I[4]])]),
    dict(id="settings", title="Too many notifications", why="When the only control is the bell, people who get too much mute the whole product, including the approvals they need.",
         rule="Put a Notification settings link in the header, named in words (the icon is hidden), and a “Turn off notifications like this” item in each row's More menu, so people tune the source instead of ignoring everything.",
         ms=[dict(filter_ui=False, items=I[:2])]),
    dict(id="caught-up", title="Nothing unread", why="An empty Unread view that says “No data” looks broken, and people refresh or go looking for what they've missed.",
         rule="Say they're caught up, in words, with a calm check icon, and offer Show all to get back to what they've read. Mark all as read stays, disabled with aria-disabled, so the header doesn't shift.",
         ms=[dict(filter="unread", read_all=True)]),
    dict(id="loading", title="Loading", why="A panel that opens empty and fills in one row at a time jumps under the pointer, and a screen reader hears nothing at all.",
         rule="Show skeleton rows at the final row height, hidden from screen readers, set aria-busy on the skeleton list (not the panel, which holds the status line) and write “Loading notifications…” into the status line once. Skeletons hold still under reduced motion.",
         ms=[dict(loading=True)]),
    dict(id="load-error", title="Failed to load", why="A blank panel or a red “Error” gives no next step, and people wonder whether their approvals went through.",
         rule="Say what failed and that nothing is lost, offer Try again, and write the failure into the status line so it's announced. The filter stays, so a retry can keep the view.",
         ms=[dict(error=True)]),
    dict(id="live-region", title="New arrivals while the panel is open", why="A notification inserted at the top moves the row someone was about to click, and moving focus to it pulls a keyboard or screen reader user out of what they were reading.",
         rule="Don't insert new items above the reader. Announce them in the role=\"status\" line that's been in the panel from the start (“1 new notification from Dana Whitfield.”), politely and without moving focus, and add them when the person presses Show.",
         ms=[dict(LEAN, arrived=True, items=I[:2])]),
    dict(id="keyboard", title="Keyboard order", why="A panel where every row is a link, two buttons and a menu can take forty Tab presses to cross, and actions hidden until hover are invisible to keyboard users.",
         rule="Tab goes Mark all as read, settings, the filter (one stop; arrow keys choose), then per row: its link, Approve, Decline or Retry, Mark as read, More. Row actions are always visible. Opened from the bell, your code closes the panel on Esc and returns focus to the bell.",
         ms=[dict(foot=False, items=I[1:3])]),
]

SPEC = dict(
    use=["The panel that opens from the bell: what happened to you, your work and your workspace since you last looked.",
         "A notifications page where people triage mentions, assignments and approvals, and act on some in place.",
         "System notices that belong to one person's inbox, such as an export that failed or scheduled maintenance."],
    avoid=[("Confirming something the person just did", "a toast"),
           ("An outage or problem that affects everyone on the page right now", "a banner (alert)"),
           ("The history of one record", "an activity timeline"),
           ("A conversation people reply to", "a comments thread or a list of conversations"),
           ("Something that must be decided before work can continue", "a modal dialog")],
    anatomy=[("Title", "__title", "Required", "An <h2> that names the panel; the section is labelled by it."),
             ("Mark all as read", "__read-all", "Optional", "A text button. With nothing unread it stays focusable with aria-disabled."),
             ("Settings link", "__set", "Optional", "A link to notification settings, named in words; the icon is hidden."),
             ("Filter", "__filter", "Optional", "All, Unread and Mentions as native radios in a fieldset: one tab stop."),
             ("Status line", "__bar", "Required", "A role=\"status\" line, in the panel from the start, for arrivals and results, with Undo or Show beside it."),
             ("Day heading", "__day", "Optional", "An <h3>: Today, Yesterday, Earlier."),
             ("Avatar or icon", "__lead", "Optional", "Decorative: initials for people, a square tool or alert icon for system notices and failures."),
             ("Sentence", "__text", "Required", "Actor, what happened and the object as the row's one link, stretched over the row; three lines at most."),
             ("Time and tag", "__meta", "Required", "A <time> with its datetime, and System or Failed in words."),
             ("Unread dot", "__dot", "Optional", "With bold text and “Unread:” for screen readers; never colour alone."),
             ("Inline actions", "__do", "Optional", "Approve and Decline, or Retry, described by the notification; then the result in words."),
             ("Row actions", "__acts", "Optional", "Mark as read and More actions, always visible, above the stretched link. More actions opens your menu: the copy ships the button only, so add aria-haspopup=\"menu\", aria-expanded and aria-controls when you attach one (menu.js wires it)."),
             ("View all", "__foot", "Optional", "A link to the full notifications page.")],
    keys=[("Tab", "Moves in reading order: Mark all as read, settings, the filter (one stop), Undo or Show when the status line has one, then each notification's link, Approve, Decline or Retry, Mark as read and More actions; then View all."),
          ("Arrow keys", "Choose All, Unread or Mentions in the filter (native radios)."),
          ("Enter", "Follows the notification's link, or presses the focused button or link."),
          ("Space", "Presses the focused button."),
          ("Esc", "Opened from the bell: your code closes the panel and returns focus to the bell.")],
    sr=[("The panel", "“Notifications, region”, then the heading."),
        ("Filter", "“Show, group. All, radio button, checked, 1 of 3.”"),
        ("Day", "“Today, heading level 3.”"),
        ("A notification's link", "“PO-20417, link”, then its description: “Unread: Priya Nair mentioned you on PO-20417.”"),
        ("Mark as read", "“Mark as read, button”, then the notification as its description."),
        ("Approve", "“Approve, button”, described by the notification. After the decision your code moves focus to “You approved this · just now”."),
        ("New arrival", "“1 new notification from Dana Whitfield.”, once, politely; focus stays where it was."),
        ("Mark all as read", "“Mark all as read, button”; once your code marks them, “4 notifications marked as read.” is announced, with Undo beside it."),
        ("Loading", "“Loading notifications…”, once.")],
    responsive=[("Narrow panels", "Below 280px of panel the avatars step aside; the header and the filter wrap; sentences keep up to three lines."),
                ("Touch", "Comfortable density gives 44px buttons, filter chips and row actions; the whole row is the link."),
                ("Zoom 200%", "Rows grow taller instead of wider; the full sentence stays in the markup and on the record."),
                ("Right to left", "Logical properties mirror the avatar, dot, rail, badge and row actions."),
                ("High contrast", "Borders and dots in CanvasText, the chosen filter and focus in Highlight; bold text and words carry unread, System and Failed.")],
    dos=[(dict(size="compact"), "Don't use the compact density where people tap.",
          dict(size="comfortable"), "Do use comfortable on touch screens: 44px targets."),
         (dict(read_all=True), "Don't mark everything as read without a way back.",
          dict(read_all=True, marked=True), "Do say what happened and offer Undo beside it."),
         (dict(filter="unread", read_all=True, ui=dict(UI_EN, caught_title="No data", caught_text="", show_all="Refresh")), "Don't show “No data” when nothing is unread.",
          dict(filter="unread", read_all=True), "Do say they're caught up, and how to see older ones."),
         (dict(error=True, ui=dict(UI_EN, error_title="Error", error_text="Something went wrong.")), "Don't say only that something went wrong.",
          dict(error=True), "Do say what failed, that nothing is lost, and offer Try again.")],
)
