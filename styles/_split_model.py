"""Split buttons, covered end to end: one anatomy (a main action, a menu button beside it and the menu it opens),
thirteen looks, three tones, three sizes, every state and the edge cases real product screens hit. Rendered by
render() here and, in the browser, by src/assets/js/render-split.js (a line-for-line port; tools/check.py compares
the two).

Anatomy:  <div class="split-{look}[ --tone][ --size][ --block]" [dir]>
            <div __bar>                                   (the menu is placed against this box)
              <div __group>
                <button __main[ __main--loading] [aria-disabled] [aria-describedby]> [__icon] <span __label> [__spin] </button>
                <button __toggle id aria-haspopup="menu" aria-expanded aria-controls aria-label="More save options" [disabled]> __caret </button>
              </div>
              <div __menu role="menu" aria-labelledby="<toggle>" data-ug="menu" [hidden]>
                <button __item role="menuitem" tabindex="-1"> <span __text> __label [__desc] </span> </button>
                [<div __sep role="separator"> <button __item __item--danger>]
              </div>
            </div>
            [<p __note> why the main action or the options are unavailable]  [<p __note __note--last> the last choice]
          </div>
Two real buttons, two Tab stops. menu.js (the dropdown menu's script, unchanged) opens and closes the menu from
the arrow, moves focus with the arrow keys and type-ahead, and returns focus to the arrow. The menu is absolutely
placed under the arrow; the gallery shows it in the flow so the page can measure it.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"save": '<path d="M5 3h11l3 3v13a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2z"/><path d="M8 3v5h7V3"/><path d="M8 21v-7h8v7"/>',
         "download": '<path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/>',
         "caret": '<path d="m6 9 6 6 6-6"/>'}


def icon(name, size=14, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: height, main side padding, outer radius, inner radius (where the halves meet), gap between the halves,
#      arrow width, option row height, menu radius (px). A gap of 0 joins the halves with a 1px seam.
# primary / secondary / quiet: the look's own tone variables, added after the shared ones.
# rules: the look's own CSS, with {c} for its class and {L} / {N} for the guards that keep hover off unavailable parts.
LIVE = ':not([aria-disabled="true"])'
NOT = ':not(:disabled):not([aria-disabled="true"])'
TONES = dict(
    primary="--_bg: var(--accent, #2f62e8); --_fg: var(--on-accent, #fff); --_bd: var(--accent, #2f62e8); "
            "--_seam: color-mix(in srgb, var(--on-accent, #fff) 45%, var(--accent, #2f62e8)); "
            "--_hov: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); --_act: color-mix(in srgb, var(--accent, #2f62e8) 74%, var(--fg, #111318));",
    secondary="--_bg: var(--bg, #fff); --_fg: var(--fg, #111318); --_bd: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); --_seam: var(--_bd); "
              "--_hov: var(--bg-2, #f4f5f7); --_act: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff));",
    quiet="--_bg: transparent; --_fg: var(--fg, #111318); --_bd: transparent; --_seam: color-mix(in srgb, var(--muted, #666e7b) 60%, transparent); "
          "--_hov: color-mix(in srgb, var(--fg, #111318) 7%, transparent); --_act: color-mix(in srgb, var(--fg, #111318) 13%, transparent);")

LOOKS = [
    dict(id="classic", name="Classic", family="Joined", geo=(36, 16, 10, 0, 0, 36, 32, 12), rules=[],
         note="The reference: one 36px button split by a 1px seam, with the menu under the arrow. Start here; primary only for the page's main action."),
    dict(id="dense", name="Dense", family="Joined", geo=(28, 12, 8, 0, 0, 28, 28, 10), rules=[
        ".{c} { --_fs: 13px; }",
        ".{c}__menu { padding: 3px; box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }",
        ".{c}__sep { margin: 3px -3px; }"],
     note="28px with 13px text, for table toolbars and bulk-action bars where several controls share a row. Switch to size L on touch screens."),
    dict(id="pill", name="Pill", family="Joined", geo=(36, 18, 999, 0, 0, 40, 32, 14), rules=[
        ".{c}__toggle { padding-inline-end: 4px; }",
        ".{c}__menu { box-shadow: 0 16px 36px -14px rgba(0, 0, 0, .28), 0 2px 6px -2px rgba(0, 0, 0, .08); }"],
     note="Rounded ends with a seam, for products whose buttons are already pills. The arrow half is 4px wider so the curve doesn't crowd the caret."),
    dict(id="two-tone", name="Two-tone", family="Joined", geo=(36, 16, 10, 0, 0, 36, 32, 12),
         primary="--_bg2: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); --_seam: transparent;",
         secondary="--_bg2: var(--bg-2, #f4f5f7); --_seam: var(--_bd);",
         quiet="--_bg2: color-mix(in srgb, var(--fg, #111318) 6%, transparent); --_seam: transparent;",
         rules=[
             ".{c}__toggle { background: var(--_bg2); }",
             ".{c}__toggle:hover{N} { background: color-mix(in srgb, var(--_bg2) 84%, var(--fg, #111318)); }",
             ".{c}__toggle:active{N}, .{c}__toggle[aria-expanded=\"true\"] { background: color-mix(in srgb, var(--_bg2) 72%, var(--fg, #111318)); }"],
     note="The arrow half takes a second shade instead of a seam line, so the split stays visible at small sizes, in screenshots and on busy backgrounds."),
    dict(id="gapped", name="Gapped", family="Separated", geo=(40, 16, 20, 4, 2, 40, 36, 14), rules=[
        ".{c}__menu { box-shadow: 0 12px 32px -12px rgba(0, 0, 0, .3); }"],
     note="Two shapes 2px apart with tight inner corners, as in Material-style systems: each half reads as its own button, so people don't miss the arrow."),
    dict(id="ink", name="Ink", family="Separated", geo=(36, 14, 4, 4, 4, 36, 32, 4),
         primary="--_bg: var(--fg, #111318); --_fg: var(--bg, #fff); --_bd: var(--fg, #111318); --_hov: var(--fg-hover, #2a2d36); "
                 "--_act: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg, #fff));",
         secondary="--_bd: var(--fg, #111318);",
         rules=[
             ".{c}__main, .{c}__toggle { font-weight: 600; }",
             ".{c}__menu { border-color: var(--fg, #111318); box-shadow: none; }",
             ".{c}__item:active{L} { background: var(--line, #e5e7eb); }"],
     note="Monochrome and flat: an ink fill for primary, ink outlines otherwise, 4px apart. For admin tools that keep the accent for links and selection."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(40, 16, 0, 0, 0, 40, 34, 0),
         primary="--_bg: #ffd23f; --_fg: #111111; --_bd: var(--fg, #111318); --_seam: var(--fg, #111318); --_hov: #ffe17a; --_act: #f5c400;",
         secondary="--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_fg: var(--fg, #111318); --_bd: var(--fg, #111318); --_seam: var(--fg, #111318); --_hov: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); --_act: #ffe17a;",
         quiet="--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_fg: var(--fg, #111318); --_bd: var(--fg, #111318); --_seam: var(--fg, #111318); --_hov: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); --_act: #ffe17a;",
         rules=[
             '.{c} { --_fs: 12px; --_bw: 2px; font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
             ".{c}__main, .{c}__toggle { font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }",
             ".{c}__group { box-shadow: 4px 4px 0 var(--fg, #111318); }",
             ".{c}--quiet .{c}__group { box-shadow: none; }",
             ".{c}__menu { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); }",
             ".{c}__menu .{c}__item { color: var(--fg, #111318); font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }",
             ".{c}__menu .{c}__desc { color: color-mix(in srgb, var(--fg, #111318) 56%, #93908a); letter-spacing: 0; text-transform: none; }",
             ".{c}__menu .{c}__sep { height: 2px; background: var(--fg, #111318); color: var(--bg, #ffffff); }",
             ".{c}__menu .{c}__item--danger { color: color-mix(in srgb, var(--fg, #111318) 31%, #fc2f21); }",
             ".{c}__item:hover{L} { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
             ".{c}__item:hover{L} .{c}__desc { color: inherit; }",
             ".{c}__item:active{L} { background: #ffd23f; color: #111; }"],
     note="Its own yellow and cream, 2px rules and a hard shadow, so it reads on light and dark pages. Loud on purpose: one per screen."),
    # ---- 0.65.0: six more looks, each a different idea (same anatomy, states, tones, sizes and edge cases)
    dict(id="segmented", name="Segmented", family="Inset", geo=(36, 14, 8, 8, 2, 36, 32, 12),
         primary="--_trk: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); --_tfg: var(--fg, #111318); "
                 "--_ts: 0 1px 2px rgba(0, 0, 0, .16), 0 3px 8px -3px color-mix(in srgb, var(--accent, #2f62e8) 55%, transparent);",
         secondary="--_trk: var(--bg-2, #f4f5f7); --_ts: 0 1px 2px rgba(0, 0, 0, .1), 0 0 0 1px var(--line, #e5e7eb);",
         quiet="--_trk: transparent; --_bg: color-mix(in srgb, var(--fg, #111318) 8%, transparent); --_ts: none;",
         rules=[
             ".{c} { --_tww: max(24px, calc(var(--_tw) * var(--_k))); }",
             ".{c}--l { --_tww: max(44px, calc(var(--_tw) * var(--_k))); }",
             ".{c}__group { position: relative; padding: 2px; border-radius: calc(var(--_r) + 2px); background: var(--_trk); }",
             # the thumb: under the main action, it slides to the arrow while the menu is open
             '.{c}__group::before { content: ""; position: absolute; inset-block: 2px; inset-inline-start: 2px; inset-inline-end: calc(4px + var(--_tww)); border-radius: var(--_r); '
             "background: var(--_bg); box-shadow: var(--_ts); transition: inset-inline-start .24s cubic-bezier(.2, .8, .2, 1), inset-inline-end .24s cubic-bezier(.2, .8, .2, 1), opacity .12s; }",
             '.{c}__group:has(> [aria-expanded="true"])::before { inset-inline-start: calc(100% - 2px - var(--_tww)); inset-inline-end: 2px; }',
             '.{c}__group:has(> .{c}__main[aria-disabled="true"]:not(.{c}__main--loading))::before { opacity: .45; }',
             # the half that holds the thumb carries its fill too, so contrast is measured on the real colours; the
             # fills swap around the slide: the one leaving goes at once, the one arriving lands when the thumb does
             ".{c}__main { --_fill: var(--_bg); }",
             ".{c}__toggle { --_fill: transparent; color: var(--fg, #111318); }",
             ".{c}__main, .{c}__toggle { z-index: 1; --_bd: transparent; --_hov: var(--_fill); --_act: var(--_fill); background: var(--_fill); font-weight: 600; "
             "transition: background-color 0s .2s, color .2s, box-shadow .12s; }",
             '.{c}__group:has(> [aria-expanded="true"]) > .{c}__main { --_fill: transparent; color: var(--fg, #111318); transition-delay: 0s; }',
             '.{c}__group > .{c}__toggle[aria-expanded="true"] { --_fill: var(--_bg); color: var(--_fg); }',
             ".{c}__group > .{c}__toggle:not([aria-expanded=\"true\"]) { transition-delay: 0s; }",
             ".{c}__main:hover{N}, .{c}__toggle:hover{N} { box-shadow: inset 0 0 0 99px color-mix(in srgb, var(--fg, #111318) 8%, transparent); }",
             ".{c}__main:active{N}, .{c}__toggle:active{N} { box-shadow: inset 0 0 0 99px color-mix(in srgb, var(--fg, #111318) 14%, transparent); }",
             "@media (prefers-reduced-motion: reduce) { .{c}__group::before { transition: none; } }",
             "@media (forced-colors: active) { .{c}__group::before { display: none; } }"],
     note="A track holding both halves, with a raised thumb under the main action that slides to the arrow while the menu is open, so the open state is plain to see."),
    dict(id="nested", name="Nested", family="Inset", geo=(36, 14, 999, 999, 2, 36, 32, 14),
         primary="--_chip: color-mix(in srgb, var(--on-accent, #fff) 20%, var(--accent, #2f62e8)); --_chiph: color-mix(in srgb, var(--on-accent, #fff) 32%, var(--accent, #2f62e8));",
         secondary="--_chip: var(--bg-2, #f4f5f7); --_chiph: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg-2, #f4f5f7));",
         quiet="--_chip: color-mix(in srgb, var(--fg, #111318) 7%, transparent); --_chiph: color-mix(in srgb, var(--fg, #111318) 13%, transparent);",
         rules=[
             ".{c}__group { padding: 3px; padding-inline-start: 0; border: var(--_bw) solid var(--_bd); border-radius: 999px; background: var(--_bg); transition: background-color .12s; }",
             ".{c}__main { --_bd: transparent; --_hov: transparent; --_act: transparent; background: transparent; padding-inline: calc(18px * var(--_k)) calc(10px * var(--_k)); font-weight: 600; }",
             ".{c}__group:has(> .{c}__main:hover{N}) { background: var(--_hov); }",
             ".{c}__group:has(> .{c}__main:active{N}) { background: var(--_act); }",
             ".{c}__group:has(> .{c}__main:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
             ".{c}__main:focus-visible { outline: 2px solid var(--_fg); outline-offset: -4px; }",
             ".{c}__toggle { --_bg: var(--_chip); --_hov: var(--_chiph); --_act: var(--_chiph); --_bd: transparent; }",
             ".{c}__toggle:focus-visible { outline: 2px solid var(--_fg); outline-offset: 1px; }"],
     note="The arrow is a round chip inside the pill, the way compose and deploy buttons are drawn now: one shape on the page, with the options one tap away at its end."),
    dict(id="tactile", name="Tactile", family="Depth", geo=(38, 16, 10, 0, 0, 38, 34, 12),
         primary="--_bd: color-mix(in srgb, var(--accent, #2f62e8) 78%, #000); --_seam: color-mix(in srgb, var(--accent, #2f62e8) 66%, #000); --_shine: rgba(255, 255, 255, .24); "
                 "--_lift: 0 1px 2px rgba(0, 0, 0, .18), 0 4px 10px -4px color-mix(in srgb, var(--accent, #2f62e8) 60%, transparent);",
         secondary="--_bd: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); --_seam: var(--_bd); --_shine: rgba(255, 255, 255, .1); "
                   "--_lift: 0 1px 2px rgba(0, 0, 0, .08), 0 3px 8px -4px rgba(0, 0, 0, .14);",
         quiet="--_shine: transparent; --_lift: 0 0 #0000;",
         rules=[
             ".{c}__group { border-radius: var(--_r); box-shadow: var(--_lift); transition: box-shadow .12s; }",
             ".{c}__main, .{c}__toggle { font-weight: 600; box-shadow: inset 0 1px 0 var(--_shine), inset 0 -1px 0 rgba(0, 0, 0, .1); transition: background-color .12s, box-shadow .12s, translate .12s; }",
             # pressed, the arrow while its menu is open, and the main action while it works: the key stays down
             '.{c}__main:active{N}, .{c}__toggle:active{N}, .{c}__toggle[aria-expanded="true"], .{c}__main--loading { translate: 0 1px; box-shadow: inset 0 2px 4px rgba(0, 0, 0, .24); }',
             ".{c}__group:has(> :active{N}) { box-shadow: 0 1px 1px rgba(0, 0, 0, .1); }",
             ".{c}--quiet .{c}__main:hover{N}, .{c}--quiet .{c}__toggle:hover{N} { box-shadow: 0 1px 2px rgba(0, 0, 0, .14), inset 0 0 0 1px var(--line, #e5e7eb); }",
             ".{c}__menu { border-radius: 12px; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .06), 0 1px 2px rgba(0, 0, 0, .08), 0 14px 34px -12px rgba(0, 0, 0, .32); }"],
     note="A physical key: light along the top edge, a soft drop shadow, and a press that sinks it. The arrow stays pressed while its menu is open, and the main action while it works."),
    dict(id="docked", name="Docked", family="Joined", geo=(36, 16, 10, 0, 0, 36, 34, 12),
         secondary="--_bd: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff));",
         rules=[
             ".{c}__bar { justify-items: end; }",
             ".{c}__main, .{c}__toggle { font-weight: 600; }",
             # the arrow is drawn in the menu's own surface, closed too: the menu is already there, folded away
             ".{c}:not(.{c}--quiet) .{c}__toggle { --_seam: var(--_bd); --_bg: var(--bg, #fff); --_fg: var(--fg, #111318); --_hov: var(--bg-2, #f4f5f7); --_act: var(--bg-2, #f4f5f7); }",
             # open: the arrow turns into a tab of the menu, the menu hangs from it
             '.{c}__toggle[aria-expanded="true"] { z-index: 21; border-color: var(--line, #e5e7eb); border-bottom-color: transparent; border-end-start-radius: 0; border-end-end-radius: 0; background: var(--bg, #fff); color: var(--fg, #111318); }',
             '.{c}__toggle[aria-expanded="true"]:hover{N} { background: var(--bg, #fff); }',
             '.{c}__toggle[aria-expanded="true"]::after { content: ""; position: absolute; inset-inline: -1px; top: 100%; height: 6px; border-inline: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }',
             ".{c}__menu { border-start-end-radius: 0; animation: {c}-unroll .2s cubic-bezier(.2, .8, .2, 1); }",
             "@keyframes {c}-unroll { from { clip-path: inset(0 0 100% 0); } }"],
     note="The arrow is cut from the menu's own surface; opening it turns the arrow into a tab and the options hang from it, so it's clear which control opened them."),
    dict(id="spotlight", name="Spotlight", family="Depth", geo=(36, 16, 10, 0, 0, 36, 34, 12),
         primary="--_a: #8ab4ff; --_bg: #16181d; --_fg: #f4f5f7; --_bd: #646a76; --_seam: #2c3039; --_hov: #1f2229; --_act: #272b34; "
                 "--_top: rgba(138, 180, 255, .45); --_glow: 0 10px 28px -12px rgba(138, 180, 255, .6), 0 1px 2px rgba(0, 0, 0, .3);",
         secondary="--_bg: #16181d; --_fg: #f4f5f7; --_bd: #646a76; --_seam: #2c3039; --_hov: #1f2229; --_act: #272b34; --_top: rgba(255, 255, 255, .14); --_glow: 0 1px 2px rgba(0, 0, 0, .3);",
         quiet="--_top: transparent; --_glow: none;",
         rules=[
             ".{c}__group { border-radius: var(--_r); box-shadow: var(--_glow); }",
             ".{c}__main, .{c}__toggle { font-weight: 600; box-shadow: inset 0 1px 0 var(--_top); }",
             ".{c}:not(.{c}--secondary):not(.{c}--quiet) .{c}__caret { color: var(--_a); }",
             ".{c}__menu { border-color: #646a76; background: #16181d; color: #f4f5f7; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .08), 0 18px 40px -12px rgba(0, 0, 0, .6); }",
             ".{c}__menu .{c}__item { color: #f4f5f7; }",
             ".{c}__menu .{c}__desc { color: #a3a9b5; }",
             ".{c}__menu .{c}__item:hover{L} { background: rgba(255, 255, 255, .07); }",
             ".{c}__menu .{c}__item:active{L} { background: rgba(255, 255, 255, .12); }",
             ".{c}__menu .{c}__item:focus-visible { outline-color: #8ab4ff; }",
             ".{c}__menu .{c}__item--danger { color: #ff9b91; }",
             ".{c}__menu .{c}__item--danger:hover{L} { background: rgba(255, 155, 145, .12); }",
             ".{c}__menu .{c}__sep { background: #2c3039; }"],
     note="Its own dark surface, lit along the top edge, so it looks the same on light and dark pages; primary adds a blue glow and a blue arrow. For launch and deploy actions."),
    dict(id="stack", name="Stack", family="Playful", geo=(36, 16, 10, 0, 0, 36, 32, 12),
         primary="--_s1: color-mix(in srgb, var(--accent, #2f62e8) 55%, var(--bg, #fff)); --_s2: color-mix(in srgb, var(--accent, #2f62e8) 26%, var(--bg, #fff)); --_se: transparent;",
         secondary="--_s1: var(--bg, #fff); --_s2: var(--bg, #fff); --_se: var(--_bd);",
         quiet="--_s1: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg, #fff)); --_s2: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg, #fff)); --_se: transparent;",
         rules=[
             ".{c} { --_o: 3px; --_d: 1; }",
             ".{c}:dir(rtl) { --_d: -1; }",
             ".{c}__group { margin-inline-end: 6px; margin-block-end: 6px; }",
             ".{c}__main, .{c}__toggle { font-weight: 600; }",
             # two cards peek out behind the arrow: the options it holds; they fan out on hover and slide in when it opens
             ".{c}__toggle { box-shadow: calc(var(--_o) * var(--_d)) var(--_o) 0 -1px var(--_s1), calc(var(--_o) * var(--_d)) var(--_o) 0 0 var(--_se), "
             "calc(var(--_o) * 2 * var(--_d)) calc(var(--_o) * 2) 0 -1px var(--_s2), calc(var(--_o) * 2 * var(--_d)) calc(var(--_o) * 2) 0 0 var(--_se); "
             "transition: box-shadow .22s cubic-bezier(.2, .8, .2, 1), background-color .12s; }",
             ".{c}--quiet { --_o: 0px; }",
             ".{c}__toggle:hover{N} { --_o: 4px; }",
             '.{c}__toggle[aria-expanded="true"], .{c}__toggle:disabled { --_o: 0px; }'],
     note="Two cards peek out behind the arrow, a hint that it holds more; they fan out on hover and slide back in as the menu opens."),
]
FAMILIES = ["Joined", "Separated", "Inset", "Depth", "Playful"]


def look_css(L):
    c = f"split-{L['id']}"
    h, px, r, ir, gap, tw, rh, mr = L["geo"]
    M, T, I = f".{c}__main", f".{c}__toggle", f".{c}__item"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fs: 14px; --_bw: 1px; --_h: {h}px; --_px: {px}px; --_r: {r}px; --_ir: {ir}px; --_tw: {tw}px; --_rh: {rh}px; "
        f"{TONES['primary']} {L.get('primary', '')} position: relative; display: inline-grid; grid-template-columns: minmax(0, auto); justify-items: start; gap: 6px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--secondary {{ {TONES['secondary']} {L.get('secondary', '')} }}",
        f".{c}--quiet {{ {TONES['quiet']} {L.get('quiet', '')} }}",
        # the box the menu is placed against, and the two halves
        f".{c}__bar {{ position: relative; display: grid; grid-template-columns: minmax(0, auto); justify-items: start; max-width: 100%; }}",
        f".{c}__group {{ display: inline-flex; align-items: stretch; gap: {gap}px; max-width: 100%; }}",
        f"{M}, {T} {{ position: relative; box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; min-height: max(24px, calc(var(--_h) * var(--_k))); margin: 0; "
        f"border: var(--_bw) solid var(--_bd); background: var(--_bg); color: var(--_fg); font: inherit; font-size: calc(var(--_fs) * var(--_fk)); font-weight: 600; line-height: 1.25; cursor: pointer; "
        f"-webkit-tap-highlight-color: transparent; transition: background-color .12s, border-color .12s, color .12s; }}",
        # logical corners: the rounded ends stay on the outside in right-to-left
        f"{M} {{ gap: 8px; min-width: 0; padding: calc(6px * var(--_k)) calc(var(--_px) * var(--_k)); border-start-start-radius: var(--_r); border-end-start-radius: var(--_r); "
        f"border-start-end-radius: var(--_ir); border-end-end-radius: var(--_ir); text-align: center; overflow-wrap: anywhere; }}",
        f"{T} {{ flex: none; width: max(24px, calc(var(--_tw) * var(--_k))); padding: 0; border-start-start-radius: var(--_ir); border-end-start-radius: var(--_ir); "
        f"border-start-end-radius: var(--_r); border-end-end-radius: var(--_r); }}",
    ]
    if gap == 0:  # joined: one shared edge, drawn as the seam
        lines += [f"{M} {{ border-inline-end-width: 0; }}", f"{T} {{ border-inline-start-color: var(--_seam); }}"]
    lines += [
        f"{M}:hover{NOT}, {T}:hover{NOT} {{ background: var(--_hov); }}",
        f'{M}:active{NOT}, {T}:active{NOT}, {T}[aria-expanded="true"] {{ background: var(--_act); }}',
        f"{M}:focus-visible, {T}:focus-visible {{ z-index: 1; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        # unavailable: the main half keeps focus (aria-disabled), the arrow is natively disabled so menu.js never opens it
        f'{M}[aria-disabled="true"]:not(.{c}__main--loading), {T}:disabled, {T}[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}',
        # loading: same width, the label hidden but still read, a spinner on top
        f".{c}__main--loading {{ cursor: progress; }}",
        f".{c}__main--loading > :not(.{c}__spin) {{ opacity: 0; }}",
        f".{c}__spin {{ position: absolute; inset: 0; box-sizing: border-box; width: 16px; height: 16px; margin: auto; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}__icon {{ flex: none; }}",
        f".{c}__caret {{ flex: none; transition: transform .15s; }}",
        f'{T}[aria-expanded="true"] .{c}__caret {{ transform: rotate(180deg); }}',
        f".{c}__note {{ margin: 0; max-width: 36ch; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        # the menu: under the arrow, growing towards the start, never wider than the screen
        f".{c}__menu {{ position: absolute; top: calc(100% + 4px); inset-inline-end: 0; z-index: 20; box-sizing: border-box; display: grid; gap: 1px; justify-self: end; width: max-content; min-width: 200px; "
        f"max-width: min(320px, 100vw - 16px); padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: {mr}px; background: var(--bg, #fff); color: var(--fg, #111318); "
        f"box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25), 0 2px 6px -2px rgba(0, 0, 0, .08); animation: {c}-in .12s ease-out; }}",
        f".{c}__menu[hidden] {{ display: none; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(-4px); }} }}",
        f"{I} {{ display: flex; align-items: center; box-sizing: border-box; width: 100%; min-height: calc(var(--_rh) * var(--_k)); margin: 0; padding: 0 calc(10px * var(--_k)); border: 0; "
        f"border-radius: {max(0, mr - 6)}px; background: none; color: var(--fg, #111318); font: inherit; font-size: calc(var(--_fs) * var(--_fk)); font-weight: 500; line-height: 1.25; text-align: start; cursor: pointer; transition: background-color .1s; }}",
        f"{I}:hover{LIVE} {{ background: var(--bg-2, #f4f5f7); }}",
        f"{I}:active{LIVE} {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }}",
        f"{I}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f'{I}[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}',
        f"{I}--danger {{ color: var(--danger, #b42318); }}",
        f"{I}--danger:hover{LIVE} {{ background: color-mix(in srgb, var(--danger, #b42318) 10%, transparent); }}",
        f".{c}__text {{ display: grid; flex: 1; gap: 1px; min-width: 0; padding-block: 5px; }}",
        f".{c}__desc {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__sep {{ height: 1px; margin: 4px -6px; background: var(--line, #e5e7eb); }}",
        # sizes: M is the default; L clears the 44px touch target on both halves and every option
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l {M}, .{c}--l {T} {{ min-height: max(44px, calc(var(--_h) * var(--_k))); }}",
        f".{c}--l {T} {{ width: max(44px, calc(var(--_tw) * var(--_k))); }}",
        f".{c}--l {I} {{ min-height: max(44px, calc(var(--_rh) * var(--_k))); }}",
        # full width: a drawer or sheet footer; the main half takes the room
        f".{c}--block {{ display: grid; justify-items: stretch; width: 100%; }}",
        f".{c}--block .{c}__bar {{ justify-items: stretch; }}",
        f".{c}--block .{c}__group {{ display: flex; }}",
        f".{c}--block {M} {{ flex: 1; }}",
    ]
    lines += [x.replace("{c}", c).replace("{L}", LIVE).replace("{N}", NOT) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__menu, .{c}__spin {{ animation: none; }} .{c}__spin {{ border-right-color: currentColor; opacity: .6; }} {M}, {T}, .{c}__caret, {I} {{ transition: none; }} }}",
        # forced colours drop fills and shadows: an edge on each half, the menu and the pointed option outlined
        f"@media (forced-colors: active) {{ {M}, {T} {{ border: 1px solid ButtonText; }} {M}:focus-visible, {T}:focus-visible, {I}:focus-visible {{ outline: 2px solid Highlight; }} "
        f'{M}[aria-disabled="true"], {T}:disabled, {T}[aria-disabled="true"], {I}[aria-disabled="true"] {{ color: GrayText; border-color: GrayText; opacity: 1; }} '
        f".{c}__menu {{ border: 1px solid CanvasText; }} {I}:hover{LIVE} {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__sep {{ background: CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _content(main, main_desc, more, glyph, items, danger, reason, offline, last, last_note):
    """items: (id, label, description, strict). Strict options need a valid record, like the main action."""
    return dict(main=main, main_desc=main_desc, more=more, glyph=glyph,
                items=[dict(id=i, label=a, desc=d, strict=s) for i, a, d, s in items],
                danger=dict(id=danger[0], label=danger[1], desc=danger[2], danger=True),
                reason=reason, offline=offline, last=last, last_note=last_note)


BASE = _content(
    "Save", "Save and stay on this work order.", "More save options", "save",
    [("draft", "Save as draft", "Only you can see it until you save it for the team.", False),
     ("close", "Save and close", "Save, then go back to the work order list.", True),
     ("template", "Save as template", "Reuse these fields for new work orders.", True)],
    ("discard", "Discard changes", "Go back to the last saved version. This can't be undone."),
    "Fill in 2 required fields to save. Save as draft still works.",
    "You're offline. Save keeps a copy on this device; the other options return when you reconnect.",
    "close", "Your last choice. Save on its own is in the menu.")

EXPORT = _content(
    "Export CSV", "All 1,240 rows, comma-separated.", "More export options", "download",
    [("xlsx", "Export XLSX", "Keeps column types and widths.", False),
     ("pdf", "Export PDF", "A printable summary of this view.", False)],
    ("history", "Clear export history", "Removes past exports for everyone in Field Operations."),
    "CSV stops at 50,000 rows and this view has 62,410. Export XLSX or PDF instead.",
    "You're offline. CSV uses the rows on this device; the other formats return when you reconnect.",
    "xlsx", "Your last choice. Export CSV is in the menu.")


def _item(c, uid, it, m, why):
    off = m.get("disabled") and it.get("strict")
    desc = it["desc"] if m.get("descs") else ""
    cls = f"{c}__item" + (f" {c}__item--danger" if it.get("danger") else "")
    a = [f'class="{cls}"', 'role="menuitem"', 'type="button"', 'tabindex="-1"']
    refs = []
    if desc:
        refs.append(f'{uid}-{it["id"]}-desc')
    if off:
        a.append('aria-disabled="true"')
        if why:
            refs.append(f"{uid}-why")
    if refs:
        a.append(f'aria-describedby="{" ".join(refs)}"')
    text = f'<span class="{c}__label">{_h.escape(it["label"])}</span>'
    if desc:
        text += f'<span class="{c}__desc" id="{uid}-{it["id"]}-desc">{_h.escape(desc)}</span>'
    return f'      <button {" ".join(a)}><span class="{c}__text">{text}</span></button>'


def render(look, m, uid="save"):
    """HTML for one look in one state. m is BASE updated with the tone, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"split-{look['id']}"
    mods = ""
    if m.get("tone"):
        mods += f" {c}--{m['tone']}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("block"):
        mods += f" {c}--block"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    # the remembered last choice becomes the main action; the usual one moves to the top of the menu
    main = dict(id="main", label=m["main"], desc=m["main_desc"], strict=True)
    items = m["items"]
    last = [it for it in items if it["id"] == m["last"]] if m.get("remember") else []
    if last:
        items = [main] + [it for it in items if it["id"] != m["last"]]
        main = last[0]
    loading = m.get("loading")
    locked = m.get("options_off") or loading
    shown = m.get("open") and not locked
    why = m["reason"] if m.get("disabled") else (m["offline"] if m.get("options_off") else "")
    told = m["last_note"] if last else ""
    refs = ([f"{uid}-why"] if why else []) + ([f"{uid}-last"] if told else [])
    ma = [f'class="{c}__main' + (f" {c}__main--loading" if loading else "") + '"', 'type="button"']
    if loading or (m.get("disabled") and main.get("strict")):
        ma.append('aria-disabled="true"')
    if refs:
        ma.append(f'aria-describedby="{" ".join(refs)}"')
    inner = icon(m["glyph"], 16, f"{c}__icon") if m.get("icon") else ""
    inner += f'<span class="{c}__label">{_h.escape(main["label"])}</span>'
    if loading:
        inner += f'<span class="{c}__spin" aria-hidden="true"></span>'
    ta = [f'class="{c}__toggle"', 'type="button"', f'id="{uid}-toggle"', 'aria-haspopup="menu"', f'aria-expanded="{"true" if shown else "false"}"',
          f'aria-controls="{uid}-menu"', f'aria-label="{_h.escape(m["more"])}"']
    if loading:
        ta.append('aria-disabled="true"')  # keeps focus if the request started from the menu
    elif locked:
        ta.append("disabled")
    out = [f'<div {" ".join(attrs)}>',
           f'  <div class="{c}__bar">',
           f'    <div class="{c}__group">',
           f'      <button {" ".join(ma)}>{inner}</button>',
           f'      <button {" ".join(ta)}>{icon("caret", 16, c + "__caret")}</button>',
           "    </div>",
           f'    <div class="{c}__menu" role="menu" id="{uid}-menu" aria-labelledby="{uid}-toggle" data-ug="menu"{"" if shown else " hidden"}>']
    for it in items:
        out.append(_item(c, uid, it, m, why))
    if m.get("danger_zone"):
        out.append(f'      <div class="{c}__sep" role="separator"></div>')
        out.append(_item(c, uid, m["danger"], m, why))
    out += ["    </div>", "  </div>"]
    if why:
        out.append(f'  <p class="{c}__note" id="{uid}-why">{_h.escape(why)}</p>')
    if told:
        out.append(f'  <p class="{c}__note {c}__note--last" id="{uid}-last">{_h.escape(told)}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The main action has a visible label, the arrow an aria-label, and every option a visible label."""
    items = len(_re.findall(r'role="menuitem"', html))
    return bool('aria-haspopup="menu"' in html and _re.search(r'__toggle"[^>]*aria-label="[^"]+"', html)
                and len(_re.findall(r'__label">[^<]+<', html)) == items + 1)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-expanded="true"', 'aria-disabled="true"', ":disabled", "[hidden]", "focus-visible", ":hover", ":active",
                "--secondary", "--quiet", "--s ", "--l ", "--block", "__main--loading", "__spin", "__item--danger", "__sep", "__desc",
                "__note", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="open", name="Open", m=dict(open=True)),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Main unavailable", m=dict(disabled=True)),
    dict(id="options-off", name="Options unavailable", m=dict(options_off=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "open", "disabled")

CONTENT = [
    dict(id="long", name="Long labels", m=_content(
        "Save and notify assigned technicians", "Save, then send the update to Priya Nair and Marcus Lee.", "More save options", "save",
        [("draft", "Save as a draft without notifying anyone", "Only you and workspace admins can see drafts in Field Operations.", False),
         ("close", "Save and return to the work order list", "Save, notify the technicians, then go back to all open work orders.", True),
         ("template", "Save as a template for Northwind Traders work orders", "Reuse these fields, checklists and contacts for new work orders.", True)],
        ("discard", "Discard every unsaved change on this work order", "Go back to the version Priya Nair saved at 09:40. This can't be undone."),
        "Fill in Site contact and Access instructions to save. Saving as a draft still works.",
        "You're offline. Save keeps a copy on this device and notifies the technicians when you reconnect; the other options return then too.",
        "close", "Save and return to the work order list was your last choice. Save and notify assigned technicians is in the menu.")),
    dict(id="translated", name="Translated (+30%)", m=_content(
        "Speichern", "Speichern und in diesem Auftrag bleiben.", "Weitere Speicheroptionen", "save",
        [("draft", "Als Entwurf speichern", "Nur Sie sehen ihn, bis Sie ihn für das Team speichern.", False),
         ("close", "Speichern und schließen", "Speichern und zurück zur Auftragsliste.", True),
         ("template", "Als Vorlage speichern", "Diese Felder für neue Aufträge wiederverwenden.", True)],
        ("discard", "Änderungen verwerfen", "Zur zuletzt gespeicherten Version zurückkehren. Das lässt sich nicht rückgängig machen."),
        "Füllen Sie 2 Pflichtfelder aus, um zu speichern. Als Entwurf speichern geht trotzdem.",
        "Sie sind offline. Speichern sichert eine Kopie auf diesem Gerät; die anderen Optionen kehren zurück, sobald Sie wieder verbunden sind.",
        "close", "Ihre letzte Wahl. „Speichern“ allein finden Sie im Menü.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", **_content(
        "حفظ", "الحفظ والبقاء في أمر العمل هذا.", "خيارات حفظ إضافية", "save",
        [("draft", "حفظ كمسودة", "لن يراها أحد غيرك حتى تحفظها للفريق.", False),
         ("close", "حفظ وإغلاق", "الحفظ ثم العودة إلى قائمة أوامر العمل.", True),
         ("template", "حفظ كقالب", "إعادة استخدام هذه الحقول في أوامر عمل جديدة.", True)],
        ("discard", "تجاهل التغييرات", "العودة إلى آخر نسخة محفوظة. لا يمكن التراجع عن ذلك."),
        "أكمل حقلين مطلوبين للحفظ. لا يزال الحفظ كمسودة متاحًا.",
        "أنت غير متصل. يحفظ «حفظ» نسخة على هذا الجهاز، وتعود الخيارات الأخرى عند الاتصال.",
        "close", "اختيارك الأخير. «حفظ» وحده موجود في القائمة."))),
    dict(id="export", name="Export", m=EXPORT),
]

CONTROLS = [
    dict(id="tone", name="Tone", default="primary", options=[
        dict(id="primary", name="Primary", m={}),
        dict(id="secondary", name="Secondary", m=dict(tone="secondary")),
        dict(id="quiet", name="Quiet", m=dict(tone="quiet"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icon", name="Icon", m=dict(icon=True)),
    dict(id="descs", name="Descriptions", m=dict(descs=True)),
    dict(id="danger", name="Destructive option", m=dict(danger_zone=True)),
    dict(id="remember", name="Last choice", m=dict(remember=True)),
    dict(id="block", name="Full width", m=dict(block=True)),
]

# Page settings read by tools/complete.py and tools/build.py
INLINE = True  # the button sizes to its content: centre it on the canvas, don't stretch it
LOCKED = ("Both halves", "the arrow is named after the action")
WIDTH_LABEL = "Container width"
JS = dict(file="menu.js", parts=["*"], required=True, note="Opening the menu and its arrow keys need", facts="opens the menu and adds the arrow keys")
# hover, focus and pressed show on the main half
FORCE_FIRST = ("__main", "__main", "")
ANATOMY_DEMO = dict(open=True, icon=True, descs=True, danger_zone=True, remember=True)
ANATOMY_BOX = "__group"
ANATOMY_SIDES = {"__main": "top", "__toggle": "top", "__icon": "left", "__menu": "left", "__item": "left", "__desc": "left", "__sep": "left", "__note": "left"}
ANATOMY_PICK = {"__item": 1, "__desc": 3, "__sep": 0, "__note": 0}  # Save as draft, and the destructive option's description


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-split.js composes the same way; tools/check.py compares the two."""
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
    """What render-split.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Action names grow once legal and product have reviewed them, and split buttons often sit in narrow drawers and side panels.",
         rule="The main label wraps onto a second line and the arrow stretches to match its height; options wrap inside a menu capped at 320px. Never truncate either half: people can't choose what they can't read.",
         ms=[dict(CONTENT[0]["m"], width=200)]),
    dict(id="translation", title="30% longer when translated", why="German labels run 30–40% longer than English, so a split button sized for “Save” pushes the arrow off the end of its toolbar.",
         rule="Size both halves to their content, never to the English label, and give the toolbar room to wrap. Translate the arrow's accessible name with the labels.",
         ms=[dict(CONTENT[1]["m"], open=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the main action is read first, on the right, so the arrow belongs on the left and the menu opens under it.",
         rule="dir=\"rtl\" reverses the row; corners use logical radii (border-start-start-radius) so the rounded ends stay outside, and the menu aligns under the arrow with inset-inline-end.",
         ms=[dict(CONTENT[2]["m"], open=True)]),
    dict(id="hierarchy", title="Primary, secondary, quiet", why="A primary split button next to a primary Submit gives the page two main actions, and people hesitate between them.",
         rule="Primary only when the main half is the page's main action, one per view. Secondary in toolbars and record headers, quiet in table rows and dense bars. Both halves always share one tone.",
         ms=[{}, dict(tone="secondary"), dict(tone="quiet")]),
    dict(id="toggle-name", title="Name the arrow after the action", why="An arrow named “More” or “Open menu” gives screen-reader users a page of identical buttons with no clue which action each belongs to.",
         rule="Give the arrow an aria-label built from the main action's verb (More save options), so it makes sense on its own in a list of buttons. The menu is labelled by the arrow.",
         ms=[dict(open=True)]),
    dict(id="keyboard", title="Keyboard", why="When the arrow is a span inside the main button, keyboard and switch users can run the main action but never reach the alternatives.",
         rule="Two real buttons, two Tab stops. Enter, Space or ↓ on the arrow opens the menu on the first option; ↑ ↓, Home, End and typing move; Enter runs it; Esc closes and returns focus to the arrow.",
         ms=[dict(open=True)]),
    dict(id="main-off", title="Main action unavailable", why="A work order with errors can't be saved, but disabling the whole control also blocks Save as draft, the one option that keeps the work.",
         rule="Mark only the main half aria-disabled=\"true\" so it stays focusable, say why underneath with aria-describedby, and keep the options that still work enabled.",
         ms=[dict(disabled=True, open=True)]),
    dict(id="options-off", title="Options unavailable", why="Offline or without permission, the alternatives can't run but the main action can; a fully dimmed control hides that Save still works.",
         rule="Disable the arrow natively, so it can't open the menu, and keep the main half live. Link the reason to the main half, because a disabled arrow can't take focus.",
         ms=[dict(options_off=True)]),
    dict(id="loading-width", title="Loading keeps its width", why="A main half that shrinks to a spinner pulls the arrow sideways, and the next click lands on the wrong half.",
         rule="Keep the label in place but invisible, draw the spinner over it and mark the main half aria-disabled. Disable the arrow until the request ends; if an option started it, move focus to the main half first.",
         ms=[{}, dict(loading=True)]),
    dict(id="destructive", title="Destructive options", why="“Discard changes” one row below “Save as draft” is one slip of the pointer away from losing an afternoon's work.",
         rule="Never make a destructive action the main half. Put it last in the menu, after a separator, in the danger colour, and confirm it or offer Undo afterwards.",
         ms=[dict(open=True, danger_zone=True)]),
    dict(id="remembered", title="Remembering the last choice", why="When someone picks Save and close every time, the arrow costs them a click per save; but a main action that changes silently surprises everyone else.",
         rule="Promote the last option to the main half for that person only, move the usual action to the top of the menu, and say so in a note linked with aria-describedby. Never remember a destructive option.",
         ms=[dict(remember=True), dict(remember=True, open=True)]),
    dict(id="touch", title="Touch target for the arrow", why="The arrow is a narrow, icon-only button beside a much larger one; on touch screens thumbs land on the main action instead.",
         rule="The arrow is never narrower than 24px, and size L gives both halves and every option 44px. Use size L on touch-first screens.",
         ms=[dict(size="l"), dict(size="s")]),
    dict(id="split-or-menu", title="Split button or menu button", why="When the main half isn't clearly the usual action, people stop and read both halves every time, and some run the wrong one.",
         rule="Use a split button only when one action wins most of the time and the rest are variants of it. When no option dominates, use a single menu button (see Dropdown menus).",
         ms=[{}]),
    dict(id="split-or-buttons", title="Split button or two buttons", why="Hiding an option people choose half the time behind an arrow costs them a click each time and makes it harder to find.",
         rule="Two or three options used about as often are separate buttons. Keep the split for one usual action plus less frequent variants, like Export CSV with XLSX and PDF.",
         ms=[dict(EXPORT, open=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so the seam between the halves, the pressed arrow and the menu's edge disappear.",
         rule="Under forced-colors: active, each half gets its own ButtonText border, focus and the pointed option get a Highlight outline, and unavailable parts turn GrayText.",
         ms=[dict(open=True)]),
]

SPEC = dict(
    use=["One action people take most of the time, plus a few variants of it: Save, with Save as draft and Save as template.",
         "Record headers and toolbars where the variants matter but don't earn buttons of their own.",
         "Exports and sends with a usual format: Export CSV, with XLSX and PDF one click away."],
    avoid=[("No option is clearly the usual one", "a menu button"),
           ("Two or three options used about as often", "separate buttons"),
           ("A destructive main action", "a danger button with a confirmation"),
           ("Picking a value that's kept, like a default format", "a select or a segmented control")],
    anatomy=[("Main action", "__main", "Required", "A <button> that runs the usual action. Its label is a verb and, where needed, an object."),
             ("Menu button", "__toggle", "Required", "A second <button> with aria-haspopup=\"menu\", aria-expanded, aria-controls and an aria-label named after the action."),
             ("Icon", "__icon", "Optional", "16px, on the main action only, hidden from screen readers."),
             ("Menu", "__menu", "Required", "role=\"menu\", labelled by the menu button, hidden until opened and aligned under it."),
             ("Option", "__item", "Required", "A <button> with role=\"menuitem\" and tabindex=\"-1\"; menu.js moves focus between options."),
             ("Description", "__desc", "Optional", "One line under an option, linked with aria-describedby."),
             ("Separator", "__sep", "Optional", "role=\"separator\" before destructive options."),
             ("Note", "__note", "Optional", "Why a half is unavailable, or that the main action is your last choice; linked to the main action with aria-describedby.")],
    keys=[("Tab", "Moves to the main action, then to the arrow. A disabled arrow is skipped."),
          ("Enter / Space", "On the main action: run it. On the arrow: open the menu and focus the first option."),
          ("↓ / ↑", "On the arrow: open the menu on the first or the last option. In the menu: move between options."),
          ("Home / End", "Jump to the first or the last option."),
          ("A letter", "Jump to the next option that starts with it; type quickly to match more letters."),
          ("Enter", "Run the option; the menu closes and focus returns to the arrow."),
          ("Esc / Tab", "Close the menu. Esc returns focus to the arrow.")],
    sr=[("Main action", "“Save, button.”"),
        ("Arrow", "“More save options, menu button, collapsed.” Opening it says “expanded”."),
        ("Option", "“Save as draft, menu item, 1 of 3.”"),
        ("Main unavailable", "“Save, button, dimmed. Fill in 2 required fields to save. Save as draft still works.”"),
        ("Last choice", "“Save and close, button. Your last choice. Save on its own is in the menu.”"),
        ("Loading", "“Save, button, dimmed.” Announce the result in a separate status message.")],
    responsive=[("Narrow screens", "The main label wraps and the arrow keeps its width. Full width fills a drawer or sheet footer."),
                ("Touch", "Size L gives both halves and every option 44px; the arrow is never narrower than 24px."),
                ("Near the edge", "The menu aligns under the arrow and grows towards the start, so a split button at the end of a toolbar opens inwards."),
                ("Zoom 200%", "Both halves grow with the text; options wrap inside the 320px menu."),
                ("High contrast", "Each half gets its own ButtonText border; focus and the pointed option a Highlight outline.")],
    dos=[(dict(open=True, items=[dict(BASE["items"][0]), dict(BASE["danger"]), dict(BASE["items"][1])]), "Don't mix a destructive option in with safe ones.",
          dict(open=True, danger_zone=True), "Do put it last, after a separator, in the danger colour."),
         (dict(disabled=True, reason=""), "Don't dim the main action without saying why.",
          dict(disabled=True), "Do say what's missing, and keep the options that still work."),
         (dict(main="Saving…", disabled=True, reason=""), "Don't relabel while saving: the width jumps and the arrow moves.",
          dict(loading=True), "Do keep the label and the width, and show a spinner."),
         (dict(remember=True, last_note=""), "Don't change the main action without saying so.",
          dict(remember=True), "Do say it's the last choice and keep the usual action in the menu.")],
)
