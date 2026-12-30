"""Popovers, covered end to end: one anatomy on the native popover API, six looks, three bodies (text, a short form,
a list of actions), four placements, an optional arrow, header and footer, every state and the edge cases of a small
panel anchored to a button. Rendered by render() here and, in the browser, by src/assets/js/render-popover.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="pop-{look}[ --top|--start|--end][ --sheet][ --scroll][ --open]" [lang] [dir]>
            [<p __ctx> …]                                   rows around the button, in a scrolling box (--scroll)
            <button __trigger popovertarget aria-controls [aria-expanded] [disabled aria-describedby]>
              <span __label> <svg __chev> </button>
            [<p __why id> <svg> <span> </p>]                 why the button is off, next to it
            <div __panel id popover role="dialog" aria-labelledby | aria-label>
              [<span __arrow>]
              [<div __header> <p __title id> <button __close popovertarget popovertargetaction="hide"> </div>]
              <div __body>  <p __text> | <div __form> <label __field> <label __check> </div>
                          | <ul __list> <li> <button __action> … [<div __panel __panel--sub popover>] </li> </ul>
                          | <p __status role="status"> <span __spin> </p> <span __skel> <span __bar> ×3 </span> </div>
              [<div __footer> <button __btn> <button __btn __btn--primary> </div>]
            </div>
          </div>
The browser does the behaviour: popovertarget opens and closes the panel, keeps the button's expanded state for
screen readers, closes it on Esc or a click outside (popover="auto"), puts it in the top layer so no overflow clips
it, and returns focus to the button when focus was inside. CSS anchor positioning places it next to the button and
flips it near an edge; where that isn't supported it opens centred. Under 480px it becomes a bottom sheet.
--open draws the panel in place under the button (the gallery's pictures, docs and tests): no top layer, nothing
stolen from the page. A product opens it with the button instead.
"""
import html as _h
import re as _re

SVG = ('<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>',
         "next": '<path d="m9 6 6 6-6 6"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
         "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
         "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
         "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'}
ACTION_ICONS = ["link", "download", "bell"]


def svg(cls, name, size=16):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the panel's private colours and shape, set on the root (--_bg fill, --_fg ink, --_mut muted ink, --_bd edge,
# --_bw edge width, --_r corner, --_sh shadow, --_acc / --_on / --_acch the primary button, --_ring focus inside the
# panel, --_gap between button and panel). trigger / t_hover / t_active / t_open: the button at rest, under the
# pointer, pressed, and while its panel is open. m: what the look always shows. extra: further rules, {c} = the look.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic", m=dict(arrow=True),
         vars="--_r: 14px; --_sh: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)), 0 16px 32px -16px rgba(16, 24, 40, .25);",
         trigger="border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318);",
         t_hover="background: var(--bg-2, #f4f5f7);",
         t_active="background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff));",
         t_open="border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7);",
         note="The reference popover: a white panel with a soft shadow and an arrow that points at its button. Details, a quick fact or a few actions next to where you clicked."),
    dict(id="minimal", name="Minimal", family="Minimal",
         vars="--_bd: var(--muted, #666e7b); --_r: 8px; --_sh: none; --_gap: 6px;",
         trigger="border: 1px solid transparent; border-radius: 6px; background: transparent; color: var(--fg, #111318); text-decoration: underline 1px dotted; text-underline-offset: 4px;",
         t_hover="background: var(--bg-2, #f4f5f7);",
         t_active="background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff));",
         t_open="background: var(--bg-2, #f4f5f7); text-decoration-style: solid;",
         note="No arrow and no shadow, just a 1px edge in the muted ink (it holds 3:1 where a shadow can't) and a dotted underline on a quiet button. Dense tables and toolbars, where a lifted card is too loud."),
    dict(id="card", name="Card", family="Card", m=dict(header=True, footer=True),
         vars="--_r: 16px; --_sh: var(--shadow-lg, 0 12px 32px rgba(16, 24, 40, 0.14));",
         trigger="border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318);",
         t_hover="background: var(--bg-2, #f4f5f7);",
         t_active="background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff));",
         t_open="border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8);",
         extra=[".{c}__header { padding-block-end: calc(12px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); } .{c}__header + .{c}__body { padding-block-start: calc(16px * var(--_k)); }",
                ".{c}__footer { padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); border-end-start-radius: inherit; border-end-end-radius: inherit; background: var(--bg-2, #f4f5f7); }"],
         note="A titled card with Close, a ruled header and a tinted footer of actions: a small task done in place, such as checking an invoice and sending a reminder, without leaving the list."),
    dict(id="glass", name="Glass", family="Glass",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 78%, transparent); --_bd: color-mix(in srgb, var(--fg, #111318) 16%, transparent); "
               "--_mut: color-mix(in srgb, var(--fg, #111318) 78%, var(--bg, #ffffff)); --_r: 16px; --_sh: 0 18px 40px -14px rgba(16, 24, 40, .4);"),
         trigger="border: 1px solid color-mix(in srgb, var(--fg, #111318) 22%, transparent); border-radius: 999px; background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); color: var(--fg, #111318);",
         t_hover="background: color-mix(in srgb, var(--fg, #111318) 11%, transparent);",
         t_active="background: color-mix(in srgb, var(--fg, #111318) 16%, transparent);",
         t_open="background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); border-color: color-mix(in srgb, var(--fg, #111318) 45%, transparent);",
         panel="-webkit-backdrop-filter: blur(16px) saturate(1.6); backdrop-filter: blur(16px) saturate(1.6);",
         extra=["@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) { .{c} { --_bg: var(--bg, #ffffff); } }",
                "@media (prefers-reduced-transparency: reduce) { .{c} { --_bg: var(--bg, #ffffff); } }"],
         note="Frosted: 78% of the page colour with a blur, a faint edge and a pill button. Over maps, media or dashboards. Its muted text is mixed darker so it keeps 4.5:1 over any backdrop; without backdrop-filter, or with reduced transparency, the panel turns solid."),
    dict(id="inverted", name="Inverted", family="Inverted", m=dict(arrow=True),
         vars=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 72%, var(--fg, #111318)); "
               "--_bd: var(--fg, #111318); --_r: 12px; --_sh: 0 14px 30px -12px rgba(16, 24, 40, .5); --_acc: var(--bg, #ffffff); --_on: var(--fg, #111318); "
               "--_acch: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318)); --_ring: var(--bg, #ffffff);"),
         trigger="border: 1px solid var(--fg, #111318); border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff);",
         t_hover="background: var(--fg-hover, #2a2d36);",
         t_active="background: color-mix(in srgb, var(--fg, #111318) 78%, var(--bg, #ffffff));",
         t_open="background: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #ffffff)); box-shadow: 0 0 0 2px var(--bg, #ffffff), 0 0 0 3px var(--fg, #111318);",
         note="The page's colours swapped: a dark panel on a light page, a light one on a dark page. Fill and ink both come from the tokens, so they always flip together; focus inside the panel is drawn in its ink."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_mut: color-mix(in srgb, var(--fg, #111318) 75%, var(--bg, #ffffff)); "
               "--_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_sh: 4px 4px 0 var(--fg, #111318); --_acc: var(--fg, #111318); "
               "--_on: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_acch: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #ffffff));"),
         trigger="border: 2px solid #111318; border-radius: 0; background: #ffd23f; color: #111318; box-shadow: 3px 3px 0 #111318;",
         t_hover="background: #ffe07a;",
         t_active="translate: 2px 2px; box-shadow: 1px 1px 0 #111318;",
         t_open="translate: 2px 2px; background: #ffe07a; box-shadow: 1px 1px 0 #111318;",
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
                ".{c}__btn, .{c}__close, .{c}__action, .{c}__input { border-radius: 0; } .{c}__btn { border-width: 2px; border-color: var(--fg, #111318); }"],
         note="Monospace, a cream panel with a 2px frame and a hard shadow, and a yellow button with dark ink in both themes. Internal tools with a personality, one per screen."),
]
FAMILIES = ["Classic", "Minimal", "Card", "Glass", "Inverted", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; "
        "--_acc: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_acch: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); "
        "--_ring: var(--accent, #2f62e8); --_gap: 10px;")


def look_css(L):
    c = f"pop-{L['id']}"
    P = f".{c}__panel"
    A = f".{c}__arrow"
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); {_DEF} {L['vars']} anchor-scope: all; position: relative; display: inline-flex; flex-direction: column; align-items: flex-start; gap: var(--_gap); max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        # the button: visible text, popovertarget; the browser keeps its expanded state
        f".{c}__trigger {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; max-width: 100%; min-height: calc(36px * var(--_k)); margin: 0; padding-block: 0; padding-inline: calc(12px * var(--_k)) calc(10px * var(--_k)); font: inherit; font-weight: 500; white-space: nowrap; cursor: pointer; anchor-name: --pop; {L['trigger']} transition: background-color .15s, border-color .15s, box-shadow .15s; }}",
        f".{c}__label {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; }} .{c}__chev {{ flex: none; transition: rotate .15s; }}",
        f".{c}__trigger:hover:not(:disabled) {{ {L['t_hover']} }}",
        f".{c}__trigger:active:not(:disabled) {{ {L['t_active']} }}",
        f'.{c}__trigger[aria-expanded="true"] {{ {L["t_open"]} }}',
        f".{c}:has(> {P}:popover-open) > .{c}__trigger {{ {L['t_open']} }}",
        f'.{c}__trigger[aria-expanded="true"] .{c}__chev, .{c}:has(> {P}:popover-open) .{c}__trigger .{c}__chev {{ rotate: 180deg; }}',
        f".{c}__trigger:focus-visible {{ {ring} }}",
        f".{c}__trigger:disabled {{ opacity: .55; box-shadow: none; cursor: not-allowed; }}",
        f".{c}__why {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; margin-block-start: -4px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }} .{c}__why > svg {{ flex: none; margin-block-start: 1px; }}",
        # the panel: the UA's [popover] box reset, a max size, and the look's skin
        f"{P} {{ box-sizing: border-box; width: max-content; min-inline-size: 180px; max-inline-size: min(var(--_mw, 320px), calc(100vw - 16px)); max-block-size: min(360px, calc(100dvh - 16px)); padding: 0; overflow: visible; border: var(--_bw) solid var(--_bd); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); font: inherit; text-align: start; container-type: anchored; {L.get('panel', '')} }}",
        f"{P}:popover-open {{ display: flex; flex-direction: column; }}",
        # next to the button where anchor positioning works (flipping near an edge); centred by the browser elsewhere
        f"@supports (position-area: block-end) {{ {P} {{ inset: auto; margin: 0; margin-block-start: var(--_gap); position-anchor: --pop; position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline; }} "
        f".{c}--top > {P} {{ margin: 0; margin-block-end: var(--_gap); position-area: block-start span-inline-end; }} .{c}--start > {P} {{ margin: 0; margin-inline-end: var(--_gap); position-area: inline-start span-block-end; }} "
        f".{c}--end > {P} {{ margin: 0; margin-inline-start: var(--_gap); position-area: inline-end span-block-end; }} {P}--sub {{ margin: 0; margin-inline-start: 4px; position-anchor: --pop-sub; position-area: inline-end span-block-end; }} }}",
        f".{c}__action[popovertarget] {{ anchor-name: --pop-sub; }}",
        # the arrow: a clipped square on the edge that faces the button; hidden when the panel had to flip
        f"{A} {{ position: absolute; inset-block-start: -6px; inset-inline-start: 18px; box-sizing: border-box; width: 11px; height: 11px; border: var(--_bw) solid var(--_bd); background: var(--_bg); clip-path: polygon(0 0, 100% 0, 0 100%); rotate: 45deg; }}",
        f".{c}--top > {P} > {A} {{ inset-block: auto -6px; rotate: 225deg; }} .{c}--start > {P} > {A} {{ inset-block-start: 12px; inset-inline: auto -6px; rotate: 135deg; }} .{c}--end > {P} > {A} {{ inset-block-start: 12px; inset-inline: -6px auto; rotate: -45deg; }}",
        f".{c}--start:dir(rtl) > {P} > {A} {{ rotate: -45deg; }} .{c}--end:dir(rtl) > {P} > {A} {{ rotate: 135deg; }}",
        f"@container anchored(fallback: flip-block) {{ {A} {{ display: none; }} }} @container anchored(fallback: flip-inline) {{ {A} {{ display: none; }} }} @container anchored(fallback: flip-block flip-inline) {{ {A} {{ display: none; }} }}",
        # header, body, footer
        f".{c}__header {{ display: flex; align-items: flex-start; gap: 8px; padding-block: calc(12px * var(--_k)) 0; padding-inline: calc(16px * var(--_k)) calc(8px * var(--_k)); }}",
        f".{c}__title {{ flex: 1 1 auto; min-width: 0; margin: 0; padding-block-start: 4px; font-weight: 600; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__close {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--_mut); cursor: pointer; }}",
        f".{c}__close:hover {{ background: color-mix(in srgb, var(--_fg) 10%, transparent); color: var(--_fg); }}",
        f".{c}__body {{ flex: 1 1 auto; min-block-size: 0; overflow-y: auto; overscroll-behavior: contain; padding: calc(14px * var(--_k)) calc(16px * var(--_k)); }} .{c}__header + .{c}__body {{ padding-block-start: calc(8px * var(--_k)); }}",
        f".{c}__text {{ margin: 0; overflow-wrap: break-word; }} .{c}__header ~ .{c}__body .{c}__text {{ color: var(--_mut); }}",
        f".{c}__body:has(> .{c}__list) {{ padding: 4px; }} .{c}__list {{ margin: 0; padding: 0; list-style: none; }}",
        f".{c}__action {{ display: flex; align-items: center; gap: 10px; box-sizing: border-box; width: 100%; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 calc(10px * var(--_k)); border: 0; border-radius: 8px; background: transparent; color: var(--_fg); font: inherit; text-align: start; cursor: pointer; }}",
        f".{c}__action:hover {{ background: color-mix(in srgb, var(--_fg) 9%, transparent); }}",
        f'.{c}__action[aria-expanded="true"], .{c}__action:has(+ {P}--sub:popover-open) {{ background: color-mix(in srgb, var(--_fg) 9%, transparent); }}',
        f".{c}__action > svg {{ flex: none; color: var(--_mut); }} .{c}__action > .{c}__next {{ margin-inline-start: auto; }} .{c}:dir(rtl) .{c}__next {{ scale: -1 1; }}",
        f".{c}__form {{ display: grid; gap: calc(12px * var(--_k)); }} .{c}__field {{ display: grid; gap: 6px; }} .{c}__flabel {{ font-size: 13px; font-weight: 500; }}",
        f".{c}__input {{ box-sizing: border-box; width: 100%; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 10px; border: 1px solid var(--_mut); border-radius: 8px; background: transparent; color: inherit; font: inherit; }} .{c}__input::placeholder {{ color: var(--_mut); opacity: 1; }}",
        f".{c}__check {{ display: flex; align-items: flex-start; gap: 8px; font-size: 13px; cursor: pointer; }} .{c}__tick {{ flex: none; width: 16px; height: 16px; margin: 2px 0 0; accent-color: var(--_acc); }}",
        f".{c}__footer {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; padding-block: 0 calc(14px * var(--_k)); padding-inline: calc(16px * var(--_k)); }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(32px * var(--_k)); margin: 0; padding: 0 calc(12px * var(--_k)); border: 1px solid var(--_mut); border-radius: 8px; background: transparent; color: var(--_fg); font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--_fg) 9%, transparent); }}",
        f".{c}__btn--primary {{ border-color: var(--_acc); background: var(--_acc); color: var(--_on); }}",
        f".{c}__btn--primary:hover {{ background: var(--_acch); }}",
        f".{c}__close:focus-visible, .{c}__btn:focus-visible, .{c}__input:focus-visible, .{c}__tick:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__action:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: -2px; }}",
        f".{c}__btn:disabled, .{c}__action:disabled {{ opacity: .5; cursor: not-allowed; }}",
        # loading: a status line that says so, and a skeleton
        f".{c}__status {{ display: flex; align-items: center; gap: 8px; margin: 0 0 10px; color: var(--_mut); font-size: 13px; }} .{c}__skel {{ display: grid; gap: 8px; width: 240px; max-width: 100%; }}",
        f".{c}__bar {{ display: block; height: 10px; border-radius: 4px; background: color-mix(in srgb, var(--_fg) 12%, transparent); }} .{c}__bar:nth-child(2) {{ width: 85%; }} .{c}__bar:nth-child(3) {{ width: 60%; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        # a trigger in a scrolling box: the panel is in the top layer, so the box doesn't clip it
        f".{c}--scroll {{ display: block; box-sizing: border-box; width: 260px; max-width: 100%; max-block-size: 112px; overflow: auto; padding: 8px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; }} .{c}__ctx {{ margin: 0 0 6px; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}--scroll:focus-visible {{ {ring} }}",
        # drawn in place for pictures and docs (--open), in four placements; a sheet on phones
        f".{c}--open .{c}__panel:not(:popover-open) {{ display: flex; flex-direction: column; position: relative; inset: auto; width: auto; margin: 0; max-inline-size: var(--_mw, 320px); }} .{c}--open {P}--sub:not(:popover-open) {{ margin-block: 4px; margin-inline-start: 16px; }}",
        f".{c}--open.{c}--start > {P}:not(:popover-open), .{c}--open.{c}--end > {P}:not(:popover-open) {{ --_mw: 220px; }}",
        f".{c}--open.{c}--top {{ flex-direction: column-reverse; }} .{c}--open.{c}--start {{ flex-direction: row-reverse; }} .{c}--open.{c}--end {{ flex-direction: row; }}",
        f".{c}--sheet {{ --_mw: none; display: flex; }} .{c}--sheet.{c}--open {{ width: 320px; max-width: 100%; }} .{c}--sheet > {P} {{ align-self: stretch; border-end-start-radius: 0; border-end-end-radius: 0; padding-block-end: env(safe-area-inset-bottom, 0px); }} .{c}--sheet > {P} > {A} {{ display: none; }}",
        f".{c}--sheet > {P}:popover-open {{ position: fixed; inset: auto 0 0; width: auto; margin: 0; position-area: none; max-inline-size: none; max-block-size: 85dvh; }}",
        f"@media (max-width: 480px) {{ {P}:popover-open {{ position: fixed; inset: auto 0 0; width: auto; max-inline-size: none; max-block-size: 85dvh; margin: 0; position-area: none; border-end-start-radius: 0; border-end-end-radius: 0; padding-block-end: env(safe-area-inset-bottom, 0px); }} {P}:popover-open::backdrop {{ background: rgba(15, 17, 21, .4); }} {P}:popover-open > {A} {{ display: none; }} }}",
        f"@media (prefers-reduced-motion: no-preference) {{ {P}:popover-open {{ transition: opacity .15s, scale .15s; }} @starting-style {{ {P}:popover-open {{ opacity: 0; scale: .97; }} }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__trigger, .{c}__chev {{ transition: none; }} .{c}__spin {{ animation-duration: 2s; }} }}",
        f'@media (forced-colors: active) {{ {P}, {A} {{ border: 1px solid CanvasText; }} .{c}__trigger, .{c}__btn {{ border: 1px solid ButtonText; }} .{c}__trigger[aria-expanded="true"] {{ outline: 2px solid Highlight; }} .{c}__trigger:disabled {{ border-color: GrayText; color: GrayText; }} .{c}__bar {{ background: GrayText; }} .{c}__action:focus-visible, .{c}__close:focus-visible, .{c}__btn:focus-visible {{ outline-color: Highlight; }} }}',
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
LONG_TEXT = ("€4,280.00, due 14 January 2027 (Net 30). Sent to accounts-payable.rotterdam-cold-store@example.com on 4 December "
             "and opened twice. Line 3 was corrected after the recount at dock 3: 40 pallets were signed for, not 48, so credit "
             "note CN-0412 covers the difference. The customer asked for the original quantity, the missing pallets and the credit "
             "as three separate lines, so their team can match it to PO NWT-55120 without calling us. A reminder goes out three "
             "days before it's due unless it's paid first, and the account manager is copied on every reminder after the due date.")
BASE = dict(
    trigger="Invoice details", title="Invoice INV-2041", close_label="Close",
    text="€4,280.00, due 14 January 2027 (Net 30). Sent to Dana Okafor on 4 December and opened twice.",
    field_label="Note to Dana", field_placeholder="Optional", check_label="Remind 3 days before it's due",
    actions=["Copy link", "Download PDF", "Send reminder"], sub_label="Move to", folders=["Disputed", "Paid", "Archive"],
    secondary="Copy link", primary="Open invoice", form_secondary="Cancel", form_primary="Save reminder",
    loading_text="Loading details", reason="Available once the invoice is sent",
    scroll_label="Invoices", ctx=["INV-2039 · Paid 2 Dec", "INV-2040 · Paid 9 Dec", "INV-2041 · Sent 4 Dec"],
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="popover"):
    """HTML for one look in one state. m is BASE updated with the look's own, the controls, state, content and parts."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"pop-{look['id']}"
    place = m.get("place") or "bottom"
    off = bool(m.get("disabled"))
    op = bool(m.get("open")) and not off
    busy = bool(m.get("loading"))
    body = m.get("body") or "text"
    pid = f"{uid}-panel"
    mods = ""
    if place != "bottom":
        mods += f" {c}--{place}"
    if m.get("sheet"):
        mods += f" {c}--sheet"
    if m.get("scroll"):
        mods += f" {c}--scroll"
    if op:
        mods += f" {c}--open"
    attrs = [f'class="{c}{mods}"']
    if m.get("scroll"):
        attrs += ['tabindex="0"', 'role="region"', f'aria-label="{esc(m["scroll_label"])}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("scroll"):
        out += [f'  <p class="{c}__ctx">{esc(x)}</p>' for x in m["ctx"]]
    why = off and bool(m["reason"])
    t = [f'class="{c}__trigger"', 'type="button"', f'popovertarget="{pid}"', f'aria-controls="{pid}"']
    if op:
        t.append('aria-expanded="true"')
    if off:
        t.append("disabled")
    if why:
        t.append(f'aria-describedby="{uid}-why"')
    out.append(f'  <button {" ".join(t)}><span class="{c}__label">{esc(m["trigger"])}</span>{svg(c + "__chev", "chev", 16)}</button>')
    if why:
        out.append(f'  <p class="{c}__why" id="{uid}-why">{svg("", "lock", 14)}<span>{esc(m["reason"])}</span></p>')
    p = [f'class="{c}__panel"', f'id="{pid}"', "popover", 'role="dialog"']
    p.append(f'aria-labelledby="{uid}-title"' if m.get("header") else f'aria-label="{esc(m["title"])}"')
    out.append(f'  <div {" ".join(p)}>')
    if m.get("arrow"):
        out.append(f'    <span class="{c}__arrow" aria-hidden="true"></span>')
    if m.get("header"):
        out += [f'    <div class="{c}__header">',
                f'      <p class="{c}__title" id="{uid}-title">{esc(m["title"])}</p>',
                f'      <button class="{c}__close" type="button" popovertarget="{pid}" popovertargetaction="hide" aria-label="{esc(m["close_label"])}">{svg("", "x", 16)}</button>',
                "    </div>"]
    out.append(f'    <div class="{c}__body">')
    if busy:
        out.append(f'      <p class="{c}__status" role="status"><span class="{c}__spin" aria-hidden="true"></span>{esc(m["loading_text"])}</p>')
        out.append(f'      <span class="{c}__skel" aria-hidden="true">' + f'<span class="{c}__bar"></span>' * 3 + "</span>")
    elif body == "form":
        out += [f'      <div class="{c}__form">',
                f'        <label class="{c}__field"><span class="{c}__flabel">{esc(m["field_label"])}</span><input class="{c}__input" type="text" name="note" placeholder="{esc(m["field_placeholder"])}"></label>',
                f'        <label class="{c}__check"><input class="{c}__tick" type="checkbox" name="remind" checked><span>{esc(m["check_label"])}</span></label>',
                "      </div>"]
    elif body == "actions":
        out.append(f'      <ul class="{c}__list">')
        for i, a in enumerate(m["actions"]):
            out.append(f'        <li><button class="{c}__action" type="button">{svg("", ACTION_ICONS[i % 3], 16)}<span>{esc(a)}</span></button></li>')
        if m.get("nested"):
            sid = f"{uid}-sub"
            s = [f'class="{c}__action"', 'type="button"', f'popovertarget="{sid}"', f'aria-controls="{sid}"']
            if op:
                s.append('aria-expanded="true"')
            out.append(f'        <li><button {" ".join(s)}>{svg("", "folder", 16)}<span>{esc(m["sub_label"])}</span>{svg(c + "__next", "next", 16)}</button>')
            out.append(f'          <div class="{c}__panel {c}__panel--sub" id="{sid}" popover role="dialog" aria-label="{esc(m["sub_label"])}"><ul class="{c}__list">'
                       + "".join(f'<li><button class="{c}__action" type="button"><span>{esc(f)}</span></button></li>' for f in m["folders"])
                       + "</ul></div></li>")
        out.append("      </ul>")
    else:
        out.append(f'      <p class="{c}__text">{esc(m["text"])}</p>')
    out.append("    </div>")
    if m.get("footer") and body != "actions" and not busy:
        sec, pri = (m["form_secondary"], m["form_primary"]) if body == "form" else (m["secondary"], m["primary"])
        hide = f' popovertarget="{pid}" popovertargetaction="hide"' if body == "form" else ""
        out += [f'    <div class="{c}__footer">',
                f'      <button class="{c}__btn" type="button"{hide}>{esc(sec)}</button>',
                f'      <button class="{c}__btn {c}__btn--primary" type="button">{esc(pri)}</button>',
                "    </div>"]
    out.append("  </div>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The button says its text, every panel is a named dialog, and Close has a name."""
    ok = bool(_re.search(r'__trigger"[^>]*><span class="[^"]*__label">[^<]+</span>', html))
    panels = _re.findall(r'<div class="[^"]*__panel[^"]*"[^>]*>', html)
    ok = ok and bool(panels) and all(_re.search(r'role="dialog" aria-(?:label="[^"]+"|labelledby="[^"]+")', p) for p in panels)
    return ok and ("__close" not in html or bool(_re.search(r'__close"[^>]*aria-label="[^"]+"', html)))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-visible", ":disabled", 'aria-expanded="true"', ":popover-open", "anchor-scope",
                "position-area", "position-try-fallbacks", "max-block-size", "overflow-y: auto", "--open", "--sheet", "--scroll",
                "safe-area-inset-bottom", "max-width: 480px", "__spin", "__arrow", ":dir(rtl)", "@starting-style",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Closed", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="open", name="Open", m=dict(open=True)),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="loading", name="Loading", m=dict(open=True, loading=True)),
]
PARITY_STATES = ("default", "open", "loading")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        trigger="Invoice details for INV-2041 (corrected)", title="Invoice INV-2041 · Rotterdam cold store, dock 3 and dock 7 deliveries",
        text=LONG_TEXT, field_label="Note to the accounts payable team at the Rotterdam cold store",
        check_label="Remind them 3 days before it's due, and again on the due date if it's still open",
        actions=["Copy a link to this invoice", "Download PDF with the credit note attached", "Send a payment reminder now"],
        reason="Available once the invoice is approved by finance and sent to the customer")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", trigger="Rechnungsdetails", title="Rechnung INV-2041", close_label="Schließen",
        text="4.280,00 €, fällig am 14. Januar 2027 (30 Tage netto). Am 4. Dezember an Dana Okafor gesendet und zweimal geöffnet.",
        field_label="Notiz an Dana", field_placeholder="Optional", check_label="3 Tage vor Fälligkeit erinnern",
        actions=["Link kopieren", "PDF herunterladen", "Zahlungserinnerung senden"], sub_label="Verschieben nach",
        folders=["Strittig", "Bezahlt", "Archiv"], secondary="Link kopieren", primary="Rechnung öffnen",
        form_secondary="Abbrechen", form_primary="Erinnerung speichern", loading_text="Details werden geladen",
        reason="Verfügbar, sobald die Rechnung gesendet ist", scroll_label="Rechnungen",
        ctx=["INV-2039 · Bezahlt 2. Dez.", "INV-2040 · Bezahlt 9. Dez.", "INV-2041 · Gesendet 4. Dez."])),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", trigger="تفاصيل الفاتورة", title="الفاتورة INV-2041", close_label="إغلاق",
        text="‏4,280.00 €، مستحقة في 14 يناير 2027 (صافي 30 يومًا). أُرسلت إلى دانا أوكافور في 4 ديسمبر وفُتحت مرتين.",
        field_label="ملاحظة إلى دانا", field_placeholder="اختياري", check_label="ذكّرني قبل الاستحقاق بثلاثة أيام",
        actions=["نسخ الرابط", "تنزيل PDF", "إرسال تذكير"], sub_label="نقل إلى", folders=["متنازع عليها", "مدفوعة", "الأرشيف"],
        secondary="نسخ الرابط", primary="فتح الفاتورة", form_secondary="إلغاء", form_primary="حفظ التذكير",
        loading_text="جارٍ تحميل التفاصيل", reason="متاحة بعد إرسال الفاتورة", scroll_label="الفواتير",
        ctx=["INV-2039 · مدفوعة 2 ديسمبر", "INV-2040 · مدفوعة 9 ديسمبر", "INV-2041 · أُرسلت 4 ديسمبر"])),
]

CONTROLS = [
    dict(id="body", name="Body", default="text", options=[
        dict(id="text", name="Text", m={}),
        dict(id="form", name="Form", m=dict(body="form")),
        dict(id="actions", name="Actions", m=dict(body="actions"))]),
    dict(id="place", name="Placement", default="bottom", options=[
        dict(id="bottom", name="Below", m={}),
        dict(id="top", name="Above", m=dict(place="top")),
        dict(id="start", name="Start", m=dict(place="start")),
        dict(id="end", name="End", m=dict(place="end"))]),
]

PARTS = [
    dict(id="arrow", name="Arrow", m=dict(arrow=True)),
    dict(id="header", name="Title and Close", m=dict(header=True)),
    dict(id="footer", name="Footer actions", m=dict(footer=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Button", "opens the panel, popovertarget")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(open=True, arrow=True, header=True, footer=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__trigger": "top", "__arrow": "left", "__title": "top", "__close": "right", "__body": "left", "__footer": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-popover.js composes the same way; tools/check.py compares the two."""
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
    """What render-popover.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, actionIcons=ACTION_ICONS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], m=L.get("m", {})) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_OPEN = dict(open=True)
EDGES = [
    dict(id="long-content", title="Long content scrolls inside", why="A panel that grows with its text runs off the bottom of the window, and the Close button and actions scroll away with it.",
         rule="Cap the panel at 320px wide and min(360px, 100dvh − 16px) tall; past that the body scrolls inside it (overscroll-behavior: contain) while the title, Close and footer stay put.",
         ms=[dict(CONTENT[0]["m"], open=True, header=True, footer=True)]),
    dict(id="translation", title="30% longer when translated", why="German titles and buttons run 30–40% longer, so a footer sized to English overflows the panel.",
         rule="The panel grows to its 320px cap, then the title wraps and the footer buttons wrap onto a second row; nothing is cut.",
         ms=[dict(CONTENT[1]["m"], open=True, header=True, footer=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the panel belongs under the button's right edge, and an arrow on the left points at nothing.",
         rule="Placement is written in logical terms (position-area: block-end span-inline-end, inset-inline-start), so dir=\"rtl\" mirrors the panel, the arrow and the Close button with no extra rules.",
         ms=[dict(CONTENT[2]["m"], open=True, arrow=True, header=True, footer=True)]),
    dict(id="placement", title="Above, below, start or end", why="A popover that covers the thing it explains, or opens away from where people are looking, makes them hunt for it.",
         rule="Below is the default (position-area: block-end). --top, --start and --end move it above or to either side, and the arrow follows. Pick the side with room; the browser flips it when there isn't.",
         ms=[dict(open=True, arrow=True, place="top"), dict(open=True, arrow=True), dict(open=True, arrow=True, place="end")]),
    dict(id="flip", title="It flips near an edge", why="A button near the bottom of the window opens a panel half off the screen, and people can't reach its actions.",
         rule="position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline: when below doesn't fit the browser opens it above (shown), when the end doesn't fit it lines up with the other edge, and in a corner it does both. The arrow hides when it flips, where the browser supports anchored container queries.",
         ms=[dict(open=True, place="top", header=True)]),
    dict(id="scroll-container", title="Inside a scrolling box", why="A popup drawn inside a table or a card with overflow: auto is cut off by the box, and the half you need is hidden.",
         rule="The panel opens in the top layer, above everything, so no overflow clips it. Press the button in the box: the panel lays over the box's edge, still anchored to the button.",
         ms=[dict(scroll=True)]),
    dict(id="nested", title="A popover from inside a popover", why="Opening a second panel from the first, such as Move to…, often closes the first, and people lose their place.",
         rule="Both are popover=\"auto\" and the second's button sits inside the first, so the browser keeps the first open beneath it; Esc closes the top one, then the next. Keep it to one level.",
         ms=[dict(open=True, body="actions", nested=True)]),
    dict(id="focus-return", title="Focus comes back to the button", why="When a panel closes and focus is dropped on the page, keyboard and screen-reader users start again from the top.",
         rule="If focus was inside, Esc, Close and Cancel (popovertargetaction=\"hide\") return it to the button; the browser does it. With a form inside, add autofocus to the first field so focus moves in on open, and after Save call hidePopover() and focus the button yourself.",
         ms=[dict(open=True, header=True, footer=True, body="form")]),
    dict(id="light-dismiss", title="A click outside closes it", why="A panel that stays open after people move on covers the page; one that closes while they type loses their work.",
         rule="popover=\"auto\" closes on a click or tap outside, and opening another auto popover closes it. For a form with unsaved input use popover=\"manual\" and close it from Cancel and Save only.",
         ms=[_OPEN]),
    dict(id="esc", title="Esc closes it", why="Keyboard users expect Esc to close whatever just opened, without hunting for the Close button.",
         rule="Esc closes the top popover; the browser does it, and focus returns to the button when it was inside. No script, no keydown handler.",
         ms=[dict(open=True, header=True)]),
    dict(id="mobile-sheet", title="A bottom sheet on phones", why="On a phone a 320px panel anchored to a small button lands under a thumb or off the screen, and its targets are tiny.",
         rule="Under 480px the open panel docks to the bottom edge at full width, with a dimmed ::backdrop and padding for the home indicator (env(safe-area-inset-bottom), with viewport-fit=cover). --sheet makes it a sheet at any width.",
         ms=[dict(open=True, sheet=True, header=True, footer=True)]),
    dict(id="narrow", title="Narrow containers", why="In a 200px side panel a 320px popover spills past the screen edge.",
         rule="max-inline-size: min(320px, 100vw − 16px): the panel never gets wider than the window, the text wraps and the footer stacks.",
         ms=[dict(open=True, header=True, footer=True, width=200)]),
    dict(id="announce", title="What a screen reader hears", why="A panel that opens silently, or announces itself on every change, either loses people or drowns them.",
         rule="The button says “Invoice details, button, collapsed”, then “expanded” once pressed; the browser keeps that state. Nothing else is announced: Tab moves into the panel, named by its title. No live region. Use a modal dialog instead when the page must wait for an answer.",
         ms=[dict(open=True, header=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove shadows and tinted fills, so a panel without an edge melts into the page and the open state disappears.",
         rule="Under forced-colors: active the panel and arrow draw a CanvasText edge, the buttons a ButtonText edge, the open button a Highlight outline and the skeleton GrayText.",
         ms=[dict(open=True, arrow=True, header=True, footer=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Panels that scale and fade in on every click bother people with vestibular disorders and slow down frequent users.",
         rule="The 150ms fade and settle (@starting-style) runs only under prefers-reduced-motion: no-preference; otherwise the panel just appears. The loading spinner turns slowly.",
         ms=[dict(open=True, loading=True, header=True)]),
]

SPEC = dict(
    use=["Details about one thing on the screen, shown next to it on request: an invoice, a user, a status.",
         "A few quick settings or actions that belong to one button, such as view options or a share link.",
         "A short form of one or two fields, done in place without leaving the list."],
    avoid=[("A label for an icon, shown on hover", "a tooltip"),
           ("A decision the page must wait for, or a long form", "a modal dialog"),
           ("A list of commands only, chosen with the arrow keys", "a menu"),
           ("Choosing one value for a form field", "a select")],
    anatomy=[("Wrapper", "", "Required", "Holds the button and its panel; anchor-scope keeps each copy's anchor to itself."),
             ("Button", "__trigger", "Required", "A <button> with visible text and popovertarget: the browser opens and closes the panel and reports it expanded."),
             ("Panel", "__panel", "Required", "A <div popover role=\"dialog\"> in the top layer: light dismiss, Esc and stacking come with it. Named by its title."),
             ("Arrow", "__arrow", "Optional", "Points at the button; follows the placement and hides if the panel flips."),
             ("Title", "__title", "Optional", "Names the panel through aria-labelledby; without it, aria-label does."),
             ("Close", "__close", "Optional", "A button with popovertargetaction=\"hide\" named Close: focus returns to the button."),
             ("Body", "__body", "Required", "Text, a short form or a list of actions; scrolls inside the panel past its max height."),
             ("Footer", "__footer", "Optional", "One or two actions, the main one last.")],
    keys=[("Enter", "On the button: opens the panel, or closes it if it's open. Focus stays on the button."),
          ("Space", "Same as Enter."),
          ("Tab", "From the button, moves into the open panel: Close, then the body's controls, then the footer. Past the end it leaves the panel, which stays open."),
          ("Shift + Tab", "Moves back through the panel to the button."),
          ("Esc", "Closes the panel; focus returns to the button if it was inside.")],
    sr=[("Button", "“Invoice details, button, collapsed.” The browser reports the state from popovertarget."),
        ("Open", "“Expanded.” Focus stays on the button; nothing else is announced."),
        ("Into the panel", "“Invoice INV-2041, dialog. Close, button.” Then the text or fields in order."),
        ("Loading", "“Loading details.” From the panel's role=\"status\" line, once."),
        ("Disabled", "“Invoice details, button, dimmed. Available once the invoice is sent.”")],
    responsive=[("Width", "As wide as its content up to 320px, never wider than the window less 16px; the text wraps."),
                ("Height", "Up to 360px, never taller than the window; the body scrolls inside."),
                ("Phones", "Under 480px it opens as a bottom sheet at full width, with a dimmed backdrop and safe-area padding."),
                ("Near an edge", "position-try-fallbacks flips it above or to the other side so it stays on screen."),
                ("No anchor positioning", "Browsers without it open the panel centred in the window, still in the top layer."),
                ("Touch", "Tap the button to open it, tap outside or Close to close it. Its targets are 36px; the button and Close are at least 28px."),
                ("High contrast", "The panel and arrow draw in CanvasText, the open button gets a Highlight outline.")],
    dos=[(dict(disabled=True, reason=""), "Don't switch the button off without saying why.",
          dict(disabled=True), "Do say what it needs, right next to it."),
         (dict(open=True, trigger="More"), "Don't call the button More: nobody knows what opens.",
          dict(open=True), "Do name what it shows."),
         (dict(open=True, body="form"), "Don't leave a form without a way to save or cancel.",
          dict(open=True, body="form", header=True, footer=True), "Do give it a title, Close, and Cancel and Save."),
         ],
)
