"""Kanban boards, covered end to end: columns with work-in-progress limits, cards with an ID, priority, assignee, due
date, labels and comments, and three ways to move a card (a Move panel, the keyboard and pointer drag), every state
and the edge cases real boards hit. Rendered by render() here and, in the browser, by src/assets/js/render-kanban.js
(a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="kb-{look}[ --list][ --s|--l]" aria-labelledby [dir] data-ug="kanban">
            <div __head> <h2 __title id> [<div __views role="group"> <button __view aria-pressed> ×2 </div>] <p __hint id> </div>
            <p __live role="status" data-picked data-moved data-dropped data-cancelled data-over></p>
            [<p __msg role="status">Loading…</p> | <div __msg --error role="alert"> … <button __btn>Try again</button> </div>]
            <div __cols[ aria-busy]>
              <section __col[ --over|--collapsed|--empty|--target] aria-labelledby data-col [data-limit style="--_fill"]>
                <div __colhead> <h3 __coltitle id> <span __name> <span __count aria-hidden> <span __sr> [<span __over>] </h3> [<button __fold aria-expanded aria-controls>] </div>
                <ol __list id> <li __item> <article __card --{priority}[ --blocked|--locked|--picked|--dragging] aria-labelledby>
                    <div __top> <span __id id>INV-2041</span> <span __prio> <button __grip aria-pressed aria-describedby> </div>
                    <h4 __ctitle id> [<ul __labels>] [<p __flag>] [<p __lock id>]
                    <div __meta> <span __who role="img"> [<span __due>] [<span __comments>] <button __move aria-expanded> </div>
                    [<div __panel role="group"> <label __field><span __pick><select __select><svg></span> ×2 <div __actions> <button __btn> ×2 </div>]
                </article> </li> … </ol>
                <p __empty[ hidden]>
              </section> ×4
            </div>
            [<div __panel hidden>]   (one Move panel per board; kanban.js moves it into the card being moved)
          </section>
One handle per card holds the keyboard pick-up (Space picks up, arrows move, Space drops, Esc cancels) and Move opens
a column and position picker, so nothing depends on dragging. Each step is written into the live region.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>', "grip": '<circle cx="9" cy="6" r="1"/><circle cx="15" cy="6" r="1"/><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><circle cx="9" cy="18" r="1"/><circle cx="15" cy="18" r="1"/>',
         "move": '<path d="m7 15-3-3 3-3M17 9l3 3-3 3M4 12h16"/>',
         "urgent": '<path d="m6 13 6-6 6 6M6 19l6-6 6 6"/>',
         "high": '<path d="m6 15 6-6 6 6"/>',
         "medium": '<path d="M5 9h14M5 15h14"/>',
         "low": '<path d="m6 9 6 6 6-6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
         "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "block": '<circle cx="12" cy="12" r="9"/><path d="m5.7 5.7 12.6 12.6"/>',
         "cal": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
         "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
         "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
         "user": '<circle cx="12" cy="8" r="4"/><path d="M5 20a7 7 0 0 1 14 0"/>',
         "fold": '<path d="m11 17-5-5 5-5M18 17l-5-5 5-5"/>',
         "board": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16M15 4v16"/>',
         "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's own sizes and colours, set on the root (a look with its own palette redefines the tokens there).
# rules: its own CSS, with {c} for its class.
LOOKS = [
    dict(id="lanes", name="Lanes", family="Classic", vars="", rules=[],
         note="The reference board: tinted lanes, white cards with a hairline edge and the count against the limit in each header. Sits well in most products."),
    dict(id="ruled", name="Ruled", family="Minimal", vars="--_lane: transparent; --_r: 0px; --_rc: 0px;", rules=[
        ".{c}__col { border-inline-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__col:first-child { border-inline-start: 0; }",
        ".{c}__colhead { margin: 0 calc(8px * var(--_k)); padding-inline: 0; border-bottom: 2px solid var(--fg, #111318); }",
        ".{c}__list { gap: 0; padding-top: 0; }",
        ".{c}__card { border-width: 0 0 1px; padding-inline: 4px; }",
        ".{c}__card:hover { background: var(--bg-2, #f4f5f7); }",
        ".{c}__card--blocked { border-inline-start-width: 3px; padding-inline-start: 8px; }",
        ".{c}__empty { margin-top: 8px; }"],
     note="No lanes and no boxes: columns split by rules and cards as rows with a divider, so about half again as many fit. For operations boards with dozens of items."),
    dict(id="elevated", name="Elevated", family="Elevated", vars="--_lane: transparent; --_edge: color-mix(in srgb, var(--fg, #111318) 8%, transparent); --_r: 14px; --_rc: 12px;", rules=[
        ".{c}__card { box-shadow: 0 1px 2px rgba(16, 24, 40, .06), 0 6px 16px -8px rgba(16, 24, 40, .2); }",
        ".{c}__card:hover { box-shadow: 0 2px 4px rgba(16, 24, 40, .08), 0 12px 24px -10px rgba(16, 24, 40, .28); }",
        ".{c}__colhead, .{c}__list { padding-inline: 4px; }",
        ".{c}__count { padding: 0 8px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c}__empty { margin-inline: 4px; }"],
     note="Floating cards with a soft shadow and no lanes: the familiar product-board feel, for customer-facing boards with a handful of cards per column."),
    dict(id="flow", name="Flow", family="Status", vars="", rules=[
        ".{c}__card { border-inline-start: 3px solid var(--_pc, var(--muted, #666e7b)); }",
        ".{c}__colhead { margin-bottom: 6px; padding-bottom: calc(10px * var(--_k)); }",
        ".{c}__col[data-limit] .{c}__colhead { background: linear-gradient(var(--accent, #2f62e8), var(--accent, #2f62e8)) 0 100% / var(--_fill, 0%) 3px no-repeat, linear-gradient(var(--line, #e5e7eb), var(--line, #e5e7eb)) 0 100% / 100% 3px no-repeat; }",
        ".{c}:dir(rtl) .{c}__col[data-limit] .{c}__colhead { background-position: 100% 100%; }",
        ".{c}__col--over[data-limit] .{c}__colhead { background-image: linear-gradient(var(--danger, #b42318), var(--danger, #b42318)), none; }",
        ".{c}__card--blocked { border-inline-start-color: var(--danger, #b42318); }",
        ".{c}__prio { font-weight: 600; }"],
     note="Each limited column draws its load as a meter that fills toward the limit and turns red past it, and each card carries its priority as an edge beside the word. For teams that manage flow."),
    dict(id="dark", name="Dark", family="Surface",
         vars="--bg: #14161c; --bg-2: #262a33; --fg: #e6e8ee; --fg-hover: #ffffff; --muted: #9ba3b0; --line: #3a404c; --accent: #8fb0ff; --on-accent: #0b1020; --danger: #ff8a80; --success: #5fd49a; --warning: #f5b94a; --_lane: #1a1d25; --_card: #22262f; --_edge: #323845; padding: calc(20px * var(--_k)); border-radius: 16px; background: #101218;",
         rules=[".{c}__card:hover { border-color: #5a6273; }",
                ".{c}__card { box-shadow: 0 1px 0 rgba(255, 255, 255, .03) inset; }"],
         note="Its own dark palette on a dark panel, so it reads the same on light and dark pages: wall displays in operations rooms and dark-first tools."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars="--_kbg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --bg-2: light-dark(#ffe066, color-mix(in srgb, #ffe066 18%, var(--bg, #ffffff))); --fg-hover: var(--fg, #111318); --muted: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); --line: var(--fg, #111318); --accent: color-mix(in srgb, var(--fg, #111318) 12%, #1f56f2); --on-accent: #ffffff; --danger: color-mix(in srgb, var(--fg, #111318) 29%, #fe201e); --success: color-mix(in srgb, var(--fg, #111318) 35%, #199143); --warning: color-mix(in srgb, var(--fg, #111318) 35%, #d75809); --_lane: color-mix(in srgb, var(--bg, #ffffff) 69%, #ffd800); --_card: var(--_kbg); --_edge: var(--fg, #111318); --_r: 0px; --_rc: 0px; padding: calc(18px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--_kbg); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, \"SF Mono\", Menlo, monospace;",
         rules=[".{c} > * { --bg: var(--_kbg); }",
                ".{c}__col { border: 2px solid var(--fg, #111318); }",
                ".{c}__card { border-width: 2px; box-shadow: 3px 3px 0 var(--fg, #111318); transition: transform .1s, box-shadow .1s; }",
                ".{c}__card:hover { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__card--picked { box-shadow: 0 0 0 2px var(--accent, #2f62e8), 6px 6px 0 var(--accent, #2f62e8); }",
                ".{c}__label { border: 1.5px solid var(--fg, #111318); border-radius: 0; background: #ffe066; color: #111111; }",
                # --bg-2 is a light-dark() pair (bright yellow / dark tint), so its ink is one too: both sides resolve together
                ".{c}__view:not([aria-pressed=\"true\"]):hover, .{c}__btn:hover, .{c}__move:hover, .{c}__panel { color: light-dark(#111318, var(--fg, #111318)); }",
                ".{c}__view, .{c}__btn, .{c}__move, .{c}__select { border-width: 2px; border-color: var(--fg, #111318); border-radius: 0; }"],
         note="A frame, hard shadows, yellow lanes, its own colours in light mode and the page's in dark mode: internal tools with a playful brand, where the board is the product."),
]
FAMILIES = ["Classic", "Minimal", "Elevated", "Status", "Surface", "Playful"]
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"kb-{L['id']}"
    btn = f".{c}__view, .{c}__btn, .{c}__move"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_colw: 280px; --_max: 560px; --_r: 14px; --_rc: 10px; --_lane: var(--bg-2, #f4f5f7); --_card: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); {L['vars']} container-type: inline-size; position: relative; box-sizing: border-box; display: grid; gap: calc(12px * var(--_k)); width: 100%; min-width: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); --_colw: 248px; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_colw: 304px; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; }}",
        f".{c}__title {{ flex: 1 1 12em; min-width: 0; margin: 0; font-size: 16px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__hint {{ flex: 1 1 100%; order: 2; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; }}",
        f".{c}__views {{ display: flex; gap: 4px; }}",
        f"{btn} {{ box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-height: max(24px, calc(32px * var(--_k))); padding: 0 calc(10px * var(--_k)); border: 1px solid var(--_edge); border-radius: 8px; background: var(--_card); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; line-height: 16px; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__view:hover, .{c}__btn:hover, .{c}__move:hover {{ border-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }}",
        f'.{c}__view[aria-pressed="true"] {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }}',
        f'.{c}__view[aria-pressed="true"]:hover {{ background: var(--fg-hover, #2a2d36); }}',
        f".{c}__btn--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        f".{c}__btn--primary:hover {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}",
        # the board: columns side by side, scrolling sideways inside the board when they don't fit
        # positioned, so the hidden screen reader text inside the columns scrolls and clips with them
        f".{c}__cols {{ position: relative; display: flex; align-items: stretch; gap: calc(12px * var(--_k)); padding: 2px 2px calc(8px * var(--_k)); overflow-x: auto; overscroll-behavior-x: contain; scroll-snap-type: x proximity; scroll-padding-inline: 2px; scrollbar-width: thin; }}",
        f".{c}__col {{ box-sizing: border-box; display: flex; flex: none; flex-direction: column; width: min(var(--_colw), 85cqi); max-height: var(--_max); border-radius: var(--_r); background: var(--_lane); scroll-snap-align: start; }}",
        f".{c}__colhead {{ display: flex; align-items: flex-start; gap: 8px; padding: calc(12px * var(--_k)) calc(14px * var(--_k)) calc(8px * var(--_k)); }}",
        f".{c}__coltitle {{ display: flex; flex: 1; flex-wrap: wrap; align-items: center; gap: 2px 8px; min-width: 0; margin: 0; font-size: 13px; font-weight: 600; line-height: 20px; }}",
        f".{c}__name {{ min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__count {{ color: var(--muted, #666e7b); font-weight: 500; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__over {{ display: inline-flex; align-items: center; gap: 4px; padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--danger, #b42318) 12%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--danger, #b42318) 80%, var(--fg, #111318)); font-size: 12px; font-weight: 600; white-space: nowrap; }}",
        f".{c}__over[hidden], .{c}__list[hidden], .{c}__empty[hidden], .{c}__panel[hidden] {{ display: none; }}",
        f".{c}__col--over {{ box-shadow: inset 0 3px 0 var(--danger, #b42318); }}",
        f".{c}__col--target {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}",
        f".{c}__col--over.{c}__col--target {{ box-shadow: inset 0 3px 0 var(--danger, #b42318), inset 0 0 0 2px var(--accent, #2f62e8); }}",
        f".{c}__fold {{ display: grid; flex: none; place-items: center; width: max(24px, calc(28px * var(--_k))); height: max(24px, calc(28px * var(--_k))); padding: 0; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); cursor: pointer; }}",
        f".{c}__fold:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}",
        f'.{c}__fold[aria-expanded="false"] svg, .{c}:dir(rtl) .{c}__fold svg {{ transform: scaleX(-1); }}',
        f'.{c}:dir(rtl) .{c}__fold[aria-expanded="false"] svg {{ transform: none; }}',
        # a collapsed column: a narrow strip that keeps its name and count
        f".{c}__col--collapsed {{ width: max(44px, calc(48px * var(--_k))); }}",
        f".{c}__col--collapsed .{c}__colhead {{ flex-direction: column-reverse; align-items: center; padding-inline: 4px; }}",
        f".{c}__col--collapsed .{c}__coltitle {{ flex: none; flex-wrap: nowrap; writing-mode: vertical-rl; }}",
        f".{c}__col--collapsed :is(.{c}__list, .{c}__empty) {{ display: none; }}",
        # the card list scrolls on its own; the column header stays
        f".{c}__list {{ display: grid; flex: 1; align-content: start; gap: calc(8px * var(--_k)); min-height: 0; margin: 0; padding: 2px calc(8px * var(--_k)) calc(8px * var(--_k)); overflow-y: auto; overscroll-behavior: contain; list-style: none; scrollbar-width: thin; }}",
        f".{c}__col--empty .{c}__list {{ flex: none; padding-block: 0; }}",
        f".{c}__item {{ min-width: 0; }}",
        f".{c}__empty {{ margin: 0 calc(8px * var(--_k)) calc(8px * var(--_k)); padding: calc(16px * var(--_k)) 12px; border: 1px dashed var(--muted, #666e7b); border-radius: var(--_rc); color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; text-align: center; overflow-wrap: anywhere; }}",
        f".{c}__drop {{ box-sizing: border-box; height: calc(56px * var(--_k)); border: 2px dashed var(--accent, #2f62e8); border-radius: var(--_rc); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, transparent); }}",
        # the card
        f".{c}__card {{ --_pc: var(--muted, #666e7b); position: relative; box-sizing: border-box; display: grid; gap: calc(8px * var(--_k)); padding: calc(12px * var(--_k)) calc(14px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_rc); background: var(--_card); transition: border-color .15s, box-shadow .15s, opacity .15s; }}",
        f".{c}__card--urgent {{ --_pc: var(--danger, #b42318); }}",
        f".{c}__card--high {{ --_pc: var(--warning, #b54708); }}",
        f".{c}__card--medium {{ --_pc: var(--accent, #2f62e8); }}",
        f".{c}__card:hover {{ border-color: color-mix(in srgb, var(--fg, #111318) 30%, var(--_edge)); }}",
        f".{c}__card:focus-within {{ border-color: var(--accent, #2f62e8); }}",
        f".{c}__card--blocked {{ border-inline-start: 3px solid var(--danger, #b42318); }}",
        f".{c}__card--locked {{ background: color-mix(in srgb, var(--fg, #111318) 3%, var(--_card)); }}",
        f".{c}__card--picked {{ border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 2px var(--accent, #2f62e8), 0 12px 24px -10px rgba(16, 24, 40, .35); }}",
        f".{c}__card--dragging {{ opacity: .45; }}",
        f".{c}__top {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; min-height: 24px; }}",
        f'.{c}__id {{ color: var(--muted, #666e7b); font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 12px; line-height: 16px; white-space: nowrap; unicode-bidi: isolate; }}',
        f".{c}__prio {{ display: inline-flex; align-items: center; gap: 3px; font-size: 12px; line-height: 16px; white-space: nowrap; }}",
        f".{c}__prio svg {{ flex: none; color: var(--_pc); }}",
        f".{c}__grip {{ display: grid; flex: none; place-items: center; width: max(24px, calc(28px * var(--_k))); height: max(24px, calc(28px * var(--_k))); margin-inline-start: auto; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); cursor: grab; }}",
        f".{c}__grip:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}",
        f'.{c}__grip[aria-pressed="true"] {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); cursor: grabbing; }}',
        f".{c}__ctitle {{ margin: 0; font-size: 14px; font-weight: 500; line-height: 20px; overflow-wrap: anywhere; }}",
        f".{c}__labels {{ display: flex; flex-wrap: wrap; gap: 4px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__label {{ max-width: 100%; padding: 2px 8px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; font-weight: 500; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__flag, .{c}__lock {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__flag {{ padding: 6px 10px; border-radius: 8px; background: color-mix(in srgb, var(--danger, #b42318) 10%, var(--_card)); color: var(--danger, #b42318); }}",
        f".{c}__lock {{ color: var(--muted, #666e7b); }}",
        f".{c}__flag svg, .{c}__lock svg {{ flex: none; margin-top: 1px; }}",
        f".{c}__meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__who {{ display: grid; flex: none; place-items: center; box-sizing: border-box; width: 24px; height: 24px; border-radius: 50%; background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--_card)); color: var(--fg, #111318); font-size: 11px; font-weight: 600; }}",
        f".{c}__who--none {{ border: 1px dashed var(--muted, #666e7b); background: none; color: var(--muted, #666e7b); }}",
        f".{c}__due, .{c}__comments {{ display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; font-variant-numeric: tabular-nums; }}",
        f".{c}__due--late {{ color: var(--danger, #b42318); font-weight: 600; }}",
        f".{c}__move {{ margin-inline-start: auto; min-height: max(24px, calc(28px * var(--_k))); padding: 0 calc(8px * var(--_k)); font-size: 12px; }}",
        # the Move panel: a column and a position, then Move or Cancel
        f".{c}__panel {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(11em, 1fr)); gap: 8px; padding: 12px; border-radius: 10px; background: var(--bg-2, #f4f5f7); }}",
        f".{c}__field {{ display: grid; gap: 4px; min-width: 0; font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}__pick {{ position: relative; display: grid; min-width: 0; }} .{c}__pick > svg {{ position: absolute; inset-inline-end: 8px; top: 50%; translate: 0 -50%; color: var(--muted, #666e7b); pointer-events: none; }}",
        f".{c}__select {{ appearance: none; box-sizing: border-box; width: 100%; min-width: 0; min-height: max(24px, calc(32px * var(--_k))); padding-block: 0; padding-inline: 8px 28px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; }}",
        f".{c}__select:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; grid-column: 1 / -1; gap: 8px; }}",
        # status lines: loading, and a board that failed to load
        f".{c}__msg {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__msg--error {{ box-sizing: border-box; justify-content: center; min-height: calc(160px * var(--_k)); padding: 24px; border: 1px dashed var(--danger, #b42318); border-radius: var(--_r); color: var(--danger, #b42318); text-align: center; }}",
        f".{c}__msgtext {{ margin: 0; font-weight: 500; overflow-wrap: anywhere; }}",
        f".{c}__skel {{ height: calc(72px * var(--_k)); border-radius: var(--_rc); background: color-mix(in srgb, var(--fg, #111318) 8%, var(--_card)); animation: {c}-pulse 1.2s ease-in-out infinite alternate; }}",
        f".{c}__skel + .{c}__skel {{ height: calc(48px * var(--_k)); }}",
        f"@keyframes {c}-pulse {{ to {{ opacity: .45; }} }}",
        f".{c}__sr, .{c}__live {{ {SR} }}",
        # focus, pressed and unavailable
        f".{c}__card .{c}__move:focus-visible {{ {FOCUS} }}",
        f".{c}__grip:focus-visible, .{c}__select:focus-visible {{ {FOCUS} }}",
        f":is(.{c}__view, .{c}__btn, .{c}__fold):focus-visible {{ {FOCUS} }}",
        f".{c}__card .{c}__move:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--_card)); color: var(--fg, #111318); transform: translateY(1px); }}",
        f":is(.{c}__view, .{c}__btn, .{c}__fold, .{c}__grip):active {{ transform: translateY(1px); }}",
        f'.{c}__move[aria-disabled="true"], .{c}__grip[aria-disabled="true"] {{ border-color: var(--_edge); background: none; opacity: .5; cursor: not-allowed; transform: none; }}',
        # List layout: the columns stacked, each one full width
        f".{c}--list .{c}__cols {{ flex-direction: column; overflow: visible; scroll-snap-type: none; }}",
        f".{c}--list .{c}__col {{ width: auto; max-height: none; }}",
        f".{c}--list .{c}__list {{ overflow: visible; }}",
        f".{c}--list .{c}__col--collapsed .{c}__colhead {{ flex-direction: row; padding-inline: calc(12px * var(--_k)); }}",
        f".{c}--list .{c}__col--collapsed .{c}__coltitle {{ flex: 1; writing-mode: horizontal-tb; }}",
        f".{c}--l :is(.{c}__grip, .{c}__fold) {{ width: 44px; height: 44px; }}",
        f".{c}--l :is(.{c}__view, .{c}__btn, .{c}__move, .{c}__select) {{ min-height: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # a phone-width board snaps column by column; the next one peeks in at the edge
        f"@container (max-width: 400px) {{ .{c}__cols {{ scroll-snap-type: x mandatory; }} .{c}__hint {{ font-size: 12px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__card, .{c}__view, .{c}__btn, .{c}__move {{ transition: none; }} .{c}__skel {{ animation: none; }} .{c}__card:hover, :is(.{c}__view, .{c}__btn, .{c}__move, .{c}__fold, .{c}__grip):active {{ transform: none; }} }}",
        # forced colours drop fills and shadows: columns and cards keep a border; picked, target and focus use Highlight
        f'@media (forced-colors: active) {{ .{c}__col, .{c}__card, .{c}__over, .{c}__flag, .{c}__who {{ border: 1px solid CanvasText; }} .{c}__col--over {{ border-top-width: 4px; }} .{c}__card--picked, .{c}__col--target {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__drop {{ border-color: Highlight; }} .{c}__card:focus-within {{ outline: 2px solid Highlight; }} :is(.{c}__view, .{c}__btn, .{c}__move, .{c}__grip, .{c}__fold, .{c}__select):focus-visible {{ outline-color: Highlight; }} :is(.{c}__grip, .{c}__view)[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} }}',
    ]
    return "\n".join(_pack(lines))


def _pack(lines):
    """Two plain rules to a line, to keep the copied CSS short. Rules with :hover, :focus or :active, and at-rules,
    keep a line each: the gallery's forced hover and focus states copy them line by line."""
    out, joined = [], False
    for x in lines:
        plain = not x.startswith("@") and not any(p in x for p in (":hover", ":focus", ":active"))
        if plain and out and not joined and out[-1].startswith(".") and not any(p in out[-1] for p in (":hover", ":focus", ":active")):
            out[-1] += " " + x
            joined = True
        else:
            out.append(x)
            joined = False
    return out


# ------------------------------------------------------------------ the content model and its renderer
COLS = [dict(id="todo"), dict(id="progress", limit=4), dict(id="review", limit=3), dict(id="done")]
# Cards in column order. who: a person's key or "" (unassigned); late: past its due date.
CARDS = [
    dict(id="2052", col="todo", prio="low", labels=["billing"], who="ml", comments=0),
    dict(id="2049", col="todo", prio="medium", labels=["collections"], who="", comments=2),
    dict(id="2041", col="progress", prio="high", labels=["billing", "customer"], who="pn", comments=3),
    dict(id="2044", col="progress", prio="medium", labels=["reconciliation"], who="ml", comments=5),
    dict(id="2038", col="progress", prio="urgent", labels=["credit"], who="pn", comments=1, late=True),
    dict(id="2036", col="review", prio="medium", labels=["payroll"], who="ml", comments=4),
    dict(id="2033", col="review", prio="low", labels=["writeoff"], who="pn", comments=0),
    dict(id="2025", col="done", prio="high", labels=["billing"], who="pn", comments=2),
]
# Extra cards: past the In progress limit, and a long backlog
OVER = [dict(id="2050", col="progress", prio="medium", labels=["tax"], who="ml", comments=0),
        dict(id="2051", col="progress", prio="low", labels=["collections"], who="pn", comments=1)]
MANY = [dict(id=str(n), col="todo", prio=p, labels=[lb], who=w, comments=k) for n, p, lb, w, k in [
    (2053, "low", "billing", "pn", 0), (2054, "medium", "tax", "ml", 1), (2055, "low", "collections", "", 0),
    (2056, "high", "customer", "pn", 2), (2057, "low", "reconciliation", "ml", 0), (2058, "medium", "billing", "pn", 3),
    (2059, "low", "payroll", "", 0), (2060, "medium", "credit", "ml", 1), (2061, "low", "tax", "pn", 0)]]
PICKED = ("2041", "review", 1)     # the card being moved, where it is now (column, index)
BLOCKED, LOCKED_CARD, FAILED, COLLAPSED = "2044", "2025", "2041", "done"

TITLES = {"2052": "Set up quarterly billing for Northwind Traders", "2049": "Collect missing PO numbers from Acme Logistics",
          "2041": "Reissue the March invoice for Northwind Traders", "2044": "Reconcile fuel surcharges with Acme Logistics",
          "2038": "Credit note for damaged pallets", "2036": "Approve April timesheets for field technicians",
          "2033": "Write off duplicate invoice INV-1987", "2025": "Close the May billing run",
          "2050": "Update VAT rates for the Dublin depot", "2051": "Chase overdue Acme Logistics invoices",
          "2053": "Archive 2023 billing exports", "2054": "Check reverse-charge VAT on EU invoices", "2055": "Merge duplicate customer records",
          "2056": "Agree payment terms with Northwind Traders", "2057": "Match bank fees to May statements", "2058": "Add cost centres to depot invoices",
          "2059": "Fix overtime codes for night shifts", "2060": "Refund the cancelled site survey", "2061": "Split tax lines on mixed-rate invoices"}
DUES = {"2052": "28 Jun", "2049": "21 Jun", "2041": "14 Jun", "2044": "18 Jun", "2038": "12 Jun", "2036": "17 Jun", "2033": "20 Jun",
        "2025": "3 Jun", "2050": "24 Jun", "2051": "26 Jun", "2053": "2 Jul", "2054": "3 Jul", "2055": "4 Jul", "2056": "5 Jul",
        "2057": "8 Jul", "2058": "9 Jul", "2059": "10 Jul", "2060": "11 Jul", "2061": "12 Jul"}
LABELS = dict(billing="Billing", customer="Customer", collections="Collections", reconciliation="Reconciliation", credit="Credit note",
              payroll="Payroll", writeoff="Write-off", tax="Tax")
BASE = dict(board="Field Operations · Billing",
            cols=dict(todo="To do", progress="In progress", review="In review", done="Done"),
            prompts=dict(todo="Nothing to pick up. New requests land here.", progress="Nothing in progress. Move a card here when you start it.",
                       review="Nothing waiting for review. Move a card here when it's ready to check.", done="Nothing finished yet this sprint."),
            titles=TITLES, dues=DUES, labels=LABELS, people=dict(pn="Priya Nair", ml="Marcus Lee"), initials=dict(pn="PN", ml="ML"),
            prio=dict(urgent="Urgent", high="High", medium="Medium", low="Low"),
            hint="To move a card, press Space on its handle, use the arrow keys, then Space to drop it or Esc to cancel. Or use its Move button.",
            count_fmt="{n}", limit_fmt="{n} of {max}", count_sr=", cards: {n}", limit_sr=", cards: {n}, limit {max}", over_word="Over limit",
            pick="Pick up {id}", move="Move", move_label="Move {id}", fold="{col} cards",
            assignee="Assignee: {name}", unassigned="Unassigned", due_sr="Due", late="Overdue", comments_sr="Comments: {n}", labels_sr="Labels",
            blocked_word="Blocked:", blocked_why="Waiting for Acme Logistics to confirm the May fuel rates.",
            locked_why="Only the Finance team can reopen a closed billing run.",
            failed_text="Couldn't save the move to In review, so the card is back in In progress. Try again.",
            views="Layout", view_board="Board", view_list="List",
            field_col="Column", field_pos="Position", current="{col} (current)", do_move="Move", cancel="Cancel",
            live=dict(picked="Picked up {id}. {col}, position {pos} of {n}. Arrow keys move it, Space drops it, Esc cancels.",
                      moved="Moved to {col}, position {pos} of {n}.", dropped="Dropped. {id} is in {col}, position {pos} of {n}.",
                      cancelled="Move cancelled. {id} is back in {col}, position {pos} of {n}.", over="{col} is over its limit: {n} of {max}."),
            loading_text="Loading the board…", error_text="Couldn't load the board. Your cards haven't changed.", retry="Try again",
            labels_on=True, details_on=True, limits_on=True)


def _fill(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


def _board(m):
    """The cards in each column, in order, after the model's changes (extra cards, an emptied column, a card picked up)."""
    cols = {}
    for k in COLS:
        cols[k["id"]] = [x for x in CARDS if x["col"] == k["id"]]
    if m.get("over"):
        cols["progress"] = cols["progress"] + OVER
    if m.get("many"):
        cols["todo"] = cols["todo"] + MANY
    if m.get("empty"):
        cols["review"] = []
    if m.get("picked"):
        card = [x for x in CARDS if x["id"] == PICKED[0]][0]
        for k in COLS:
            cols[k["id"]] = [x for x in cols[k["id"]] if x["id"] != PICKED[0]]
        lst = cols[PICKED[1]]
        i = min(PICKED[2], len(lst))
        cols[PICKED[1]] = lst[:i] + [card] + lst[i:]
    return cols


def _count(c, tpl, n, lim):
    return _h.escape(tpl).replace("{n}", f'<span class="{c}__n">{n}</span>').replace("{max}", str(lim))


def _card(c, m, x, uid, pos):
    """One card, in its <li>. pos: its index in the column."""
    esc = _h.escape
    cid, num = x["id"], "INV-" + x["id"]
    kid = f"{uid}-k{cid}"
    locked = bool(m.get("locked")) and cid == LOCKED_CARD
    picked = bool(m.get("picked")) and cid == PICKED[0]
    menu = bool(m.get("menu")) and cid == PICKED[0] and not locked
    why = locked and bool(m["locked_why"])
    mods = f" {c}__card--{x['prio']}"
    if m.get("blocked") and cid == BLOCKED:
        mods += f" {c}__card--blocked"
    if locked:
        mods += f" {c}__card--locked"
    if picked:
        mods += f" {c}__card--picked"
    if m.get("dragging") and cid == PICKED[0]:
        mods += f" {c}__card--dragging"
    off = ' aria-disabled="true"' if locked else ""
    desc = f"{kid}-why" if why else f"{uid}-hint"
    grip = (f'<button class="{c}__grip" type="button" aria-label="{esc(_fill(m["pick"], id=num))}" aria-pressed="{"true" if picked else "false"}"'
            f' aria-describedby="{desc}"{off}>{icon("grip", 16)}</button>')
    out = [f'      <li class="{c}__item">',
           f'        <article class="{c}__card{mods}" aria-labelledby="{kid}-id {kid}">',
           f'          <div class="{c}__top"><span class="{c}__id" id="{kid}-id">{num}</span><span class="{c}__prio">{icon(x["prio"], 14)}{esc(m["prio"][x["prio"]])}</span>{grip}</div>',
           f'          <h4 class="{c}__ctitle" id="{kid}">{esc(m["titles"][cid])}</h4>']
    if m.get("labels_on") and x["labels"]:
        out.append(f'          <ul class="{c}__labels" aria-label="{esc(m["labels_sr"])}">' + "".join(f'<li class="{c}__label">{esc(m["labels"][lb])}</li>' for lb in x["labels"]) + "</ul>")
    if m.get("blocked") and cid == BLOCKED:
        out.append(f'          <p class="{c}__flag">{icon("block", 14)}<span><strong>{esc(m["blocked_word"])}</strong> {esc(m["blocked_why"])}</span></p>')
    if m.get("failed") and cid == FAILED:
        out.append(f'          <p class="{c}__flag">{icon("alert", 14)}<span>{esc(m["failed_text"])}</span></p>')
    if why:
        out.append(f'          <p class="{c}__lock" id="{kid}-why">{icon("lock", 14)}<span>{esc(m["locked_why"])}</span></p>')
    if x["who"]:
        who = f'<span class="{c}__who" role="img" aria-label="{esc(_fill(m["assignee"], name=m["people"][x["who"]]))}">{esc(m["initials"][x["who"]])}</span>'
    else:
        who = f'<span class="{c}__who {c}__who--none" role="img" aria-label="{esc(m["unassigned"])}">{icon("user", 14)}</span>'
    meta = who
    if m.get("details_on"):
        due = m["dues"][cid]
        if x.get("late"):
            meta += f'<span class="{c}__due {c}__due--late">{icon("clock", 14)}{esc(m["late"])} · {esc(due)}</span>'
        else:
            meta += f'<span class="{c}__due">{icon("cal", 14)}<span class="{c}__sr">{esc(m["due_sr"])} </span>{esc(due)}</span>'
        if x["comments"]:
            meta += (f'<span class="{c}__comments">{icon("chat", 14)}<span aria-hidden="true">{x["comments"]}</span>'
                     f'<span class="{c}__sr">{esc(_fill(m["comments_sr"], n=x["comments"]))}</span></span>')
    if not m.get("no_move"):
        ctl = f' aria-expanded="true" aria-controls="{uid}-move"' if menu else ' aria-expanded="false"'
        if locked:
            ctl += off + (f' aria-describedby="{kid}-why"' if why else "")
        meta += f'<button class="{c}__move" type="button" aria-label="{esc(_fill(m["move_label"], id=num))}"{ctl}>{icon("move", 14)}{esc(m["move"])}</button>'
    out.append(f'          <div class="{c}__meta">{meta}</div>')
    if menu:
        out += _panel(c, m, uid, num, x, pos)
    out += ["        </article>", "      </li>"]
    return out


def _panel(c, m, uid, num, x, pos):
    """The Move panel: open inside the card being moved (x), or hidden at the end of the board (x is None)."""
    esc = _h.escape
    if x:
        here = len(_board(m)[x["col"]])
        cols = "".join(f'<option value="{k["id"]}"{" selected" if k["id"] == x["col"] else ""}>'
                       f'{esc(_fill(m["current"], col=m["cols"][k["id"]]) if k["id"] == x["col"] else m["cols"][k["id"]])}</option>' for k in COLS)
        spots = "".join(f'<option value="{i + 1}"{" selected" if i == pos else ""}>{i + 1}</option>' for i in range(here))
        head = f'<div class="{c}__panel" id="{uid}-move" role="group" aria-label="{esc(_fill(m["move_label"], id=num))}"'
        ind = "          "
    else:
        cols = "".join(f'<option value="{k["id"]}">{esc(m["cols"][k["id"]])}</option>' for k in COLS)
        spots = '<option value="1">1</option>'
        head = f'<div class="{c}__panel" id="{uid}-move" role="group" aria-label="{esc(m["move"])}"'
        ind = "  "
    head += f' data-label="{esc(m["move_label"])}" data-current="{esc(m["current"])}"' + ("" if x else " hidden") + ">"
    return [ind + head,
            f'{ind}  <label class="{c}__field">{esc(m["field_col"])}<span class="{c}__pick"><select class="{c}__select">{cols}</select>{icon("chev", 14)}</span></label>',
            f'{ind}  <label class="{c}__field">{esc(m["field_pos"])}<span class="{c}__pick"><select class="{c}__select">{spots}</select>{icon("chev", 14)}</span></label>',
            f'{ind}  <div class="{c}__actions"><button class="{c}__btn {c}__btn--primary" type="button">{esc(m["do_move"])}</button>'
            f'<button class="{c}__btn" type="button">{esc(m["cancel"])}</button></div>',
            ind + "</div>"]


def render(look, m, uid="board"):
    """HTML for one look in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"kb-{look['id']}"
    esc = _h.escape
    busy, err = bool(m.get("loading")), bool(m.get("error"))
    lst = m.get("view") == "list"
    mods = f" {c}--list" if lst else ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-title"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="kanban"')
    out = [f'<section {" ".join(attrs)}>', f'  <div class="{c}__head">', f'    <h2 class="{c}__title" id="{uid}-title">{esc(m["board"])}</h2>']
    if m.get("views_on"):
        out.append(f'    <div class="{c}__views" role="group" aria-label="{esc(m["views"])}">'
                   f'<button class="{c}__view" type="button" aria-pressed="{"false" if lst else "true"}">{icon("board", 16)}{esc(m["view_board"])}</button>'
                   f'<button class="{c}__view" type="button" aria-pressed="{"true" if lst else "false"}">{icon("list", 16)}{esc(m["view_list"])}</button></div>')
    hint = f"{c}__hint" + ("" if m.get("help_on") else f" {c}__sr")
    out += [f'    <p class="{hint}" id="{uid}-hint">{esc(m["hint"])}</p>', "  </div>"]
    cols = _board(m)
    lv = m["live"]
    said = ""
    if m.get("picked") and not busy and not err:
        here = cols[PICKED[1]]
        at = [x["id"] for x in here].index(PICKED[0])
        said = _fill(lv["moved"], col=m["cols"][PICKED[1]], pos=at + 1, n=len(here))
    out.append(f'  <p class="{c}__live" role="status" data-picked="{esc(lv["picked"])}" data-moved="{esc(lv["moved"])}" data-dropped="{esc(lv["dropped"])}"'
               f' data-cancelled="{esc(lv["cancelled"])}" data-over="{esc(lv["over"])}">{esc(said)}</p>')
    if err:
        out += [f'  <div class="{c}__msg {c}__msg--error" role="alert">{icon("alert", 18)}<p class="{c}__msgtext">{esc(m["error_text"])}</p>'
                f'<button class="{c}__btn" type="button">{esc(m["retry"])}</button></div>', "</section>"]
        return "\n".join(out)
    if busy:
        out.append(f'  <p class="{c}__msg" role="status">{esc(m["loading_text"])}</p>')
    out.append(f'  <div class="{c}__cols"' + (' aria-busy="true"' if busy else "") + ">")
    for i, k in enumerate(COLS):
        key, cards = k["id"], cols[k["id"]]
        n, name = len(cards), m["cols"][k["id"]]
        lim = k.get("limit") if m.get("limits_on") else None
        over = bool(lim) and n > lim and not busy
        folded = bool(m.get("collapsed")) and key == COLLAPSED
        target = (bool(m.get("picked")) or bool(m.get("dragging"))) and key == PICKED[1] and not busy
        cm = ""
        if over:
            cm += f" {c}__col--over"
        if folded:
            cm += f" {c}__col--collapsed"
        if n == 0 and not busy:
            cm += f" {c}__col--empty"
        if target:
            cm += f" {c}__col--target"
        extra = f' data-col="{key}"'
        if lim:
            extra += f' data-limit="{lim}" style="--_fill: {min(100, 100 * n // lim)}%"'
        out.append(f'    <section class="{c}__col{cm}" aria-labelledby="{uid}-c{i}"{extra}>')
        title = f'<span class="{c}__name">{esc(name)}</span>'
        if not busy:
            title += (f'<span class="{c}__count" aria-hidden="true">{_count(c, m["limit_fmt"] if lim else m["count_fmt"], n, lim)}</span>'
                      f'<span class="{c}__sr">{_count(c, m["limit_sr"] if lim else m["count_sr"], n, lim)}</span>')
            if lim:
                title += f'<span class="{c}__over"{"" if over else " hidden"}>{icon("alert", 14)}{esc(m["over_word"])}</span>'
        fold = ""
        if m.get("fold_on") or folded:
            fold = (f'<button class="{c}__fold" type="button" aria-expanded="{"false" if folded else "true"}" aria-controls="{uid}-l{i}"'
                    f' aria-label="{esc(_fill(m["fold"], col=name))}">{icon("fold", 16)}</button>')
        out.append(f'      <div class="{c}__colhead"><h3 class="{c}__coltitle" id="{uid}-c{i}">{title}</h3>{fold}</div>')
        out.append(f'      <ol class="{c}__list" id="{uid}-l{i}"' + (" hidden" if folded else "") + ">")
        if busy:
            out.append(f'        <li class="{c}__skel" aria-hidden="true"></li><li class="{c}__skel" aria-hidden="true"></li>')
        else:
            for j, x in enumerate(cards):
                if m.get("dragging") and key == PICKED[1] and j == PICKED[2]:
                    out.append(f'        <li class="{c}__drop" aria-hidden="true"></li>')
                out += _card(c, m, x, uid, j)
        out.append("      </ol>")
        if not busy and m["prompts"][key]:
            out.append(f'      <p class="{c}__empty"' + ("" if n == 0 else " hidden") + f'>{esc(m["prompts"][key])}</p>')
        out.append("    </section>")
    out.append("  </div>")
    if not busy and not m.get("menu") and not m.get("no_move"):
        out += _panel(c, m, uid, "", None, 0)
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The board is labelled by its title, every column and card by its heading, and every button has a name."""
    for b in _re.findall(r"<button [^>]*>.*?</button>", html, _re.S):
        if 'aria-label="' not in b.split(">")[0] and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    if not _re.match(r'<section [^>]*aria-labelledby="', html):
        return False
    return all("aria-labelledby=" in t for t in _re.findall(r"<(?:section|article) [^>]*>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("--list ", "--s ", "--l ", "__col--over", "__col--collapsed", "__col--empty", "__col--target", "__card--picked", "__card--dragging",
                "__card--locked", "__card--blocked", "__due--late", "__drop", "__skel", "__panel", "__msg--error", "__over[hidden]",
                'aria-pressed="true"', 'aria-disabled="true"', ":dir(rtl)", "@container", "focus-visible", ":focus-within", ":hover", ":active",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="picked", name="Picked up", m=dict(picked=True)),
    dict(id="menu", name="Move panel", m=dict(menu=True)),
    dict(id="empty", name="Empty column", m=dict(empty=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "picked", "menu", "loading")

DE = dict(board="Field Operations · Abrechnung",
          cols=dict(todo="Zu erledigen", progress="In Bearbeitung", review="In Prüfung", done="Erledigt"),
          prompts=dict(todo="Nichts zu tun. Neue Anfragen landen hier.", progress="Nichts in Bearbeitung. Verschieben Sie eine Karte hierher, wenn Sie beginnen.",
                     review="Nichts wartet auf Prüfung. Verschieben Sie eine Karte hierher, wenn sie bereit ist.", done="In diesem Sprint ist noch nichts erledigt."),
          titles=dict(TITLES, **{"2052": "Quartalsabrechnung für Northwind Traders einrichten", "2049": "Fehlende Bestellnummern bei Acme Logistics anfordern",
                                 "2041": "Märzrechnung für Northwind Traders neu ausstellen", "2044": "Treibstoffzuschläge mit Acme Logistics abgleichen",
                                 "2038": "Gutschrift für beschädigte Paletten", "2036": "Stundenzettel der Außendiensttechniker für April freigeben",
                                 "2033": "Doppelte Rechnung INV-1987 ausbuchen", "2025": "Abrechnungslauf für Mai abschließen"}),
          dues={k: v.replace(" Jun", ". Juni").replace(" Jul", ". Juli") for k, v in DUES.items()},
          labels=dict(billing="Abrechnung", customer="Kunde", collections="Mahnwesen", reconciliation="Abgleich", credit="Gutschrift",
                      payroll="Lohnabrechnung", writeoff="Ausbuchung", tax="Steuern"),
          prio=dict(urgent="Dringend", high="Hoch", medium="Mittel", low="Niedrig"),
          hint="Um eine Karte zu verschieben, drücken Sie auf ihrem Griff die Leertaste, bewegen Sie sie mit den Pfeiltasten und legen Sie sie mit der Leertaste ab oder brechen Sie mit Esc ab. Oder nutzen Sie „Verschieben“.",
          limit_fmt="{n} von {max}", count_sr=", Karten: {n}", limit_sr=", Karten: {n}, Limit {max}", over_word="Über dem Limit",
          pick="{id} aufnehmen", move="Verschieben", move_label="{id} verschieben", fold="Karten in {col}",
          assignee="Zuständig: {name}", unassigned="Nicht zugewiesen", due_sr="Fällig", late="Überfällig", comments_sr="Kommentare: {n}", labels_sr="Schlagwörter",
          blocked_word="Blockiert:", blocked_why="Wartet auf die Bestätigung der Treibstoffpreise für Mai durch Acme Logistics.",
          locked_why="Nur das Finanzteam kann einen abgeschlossenen Abrechnungslauf wieder öffnen.",
          failed_text="Das Verschieben nach „In Prüfung“ wurde nicht gespeichert, die Karte ist wieder in „In Bearbeitung“. Versuchen Sie es erneut.",
          views="Darstellung", view_board="Board", view_list="Liste",
          field_col="Spalte", field_pos="Position", current="{col} (aktuell)", do_move="Verschieben", cancel="Abbrechen",
          live=dict(picked="{id} aufgenommen. {col}, Position {pos} von {n}. Pfeiltasten verschieben, Leertaste legt ab, Esc bricht ab.",
                    moved="Verschoben nach {col}, Position {pos} von {n}.", dropped="Abgelegt. {id} ist in {col}, Position {pos} von {n}.",
                    cancelled="Verschieben abgebrochen. {id} ist wieder in {col}, Position {pos} von {n}.", over="{col} ist über dem Limit: {n} von {max}."),
          loading_text="Board wird geladen…", error_text="Das Board konnte nicht geladen werden. Ihre Karten sind unverändert.", retry="Erneut versuchen")
AR = dict(dir="rtl", board="Field Operations · الفوترة",
          cols=dict(todo="للتنفيذ", progress="قيد التنفيذ", review="قيد المراجعة", done="مكتمل"),
          prompts=dict(todo="لا شيء للبدء. تصل الطلبات الجديدة إلى هنا.", progress="لا شيء قيد التنفيذ. انقل بطاقة إلى هنا عند البدء.",
                     review="لا شيء بانتظار المراجعة. انقل بطاقة إلى هنا عندما تصبح جاهزة.", done="لم يكتمل شيء بعد في هذه الدورة."),
          titles=dict(TITLES, **{"2052": "إعداد الفوترة الربعية لـ Northwind Traders", "2049": "جمع أرقام أوامر الشراء الناقصة من Acme Logistics",
                                 "2041": "إعادة إصدار فاتورة مارس لـ Northwind Traders", "2044": "مطابقة رسوم الوقود الإضافية مع Acme Logistics",
                                 "2038": "إشعار دائن للمنصات التالفة", "2036": "اعتماد سجلات دوام الفنيين الميدانيين لشهر أبريل",
                                 "2033": "شطب الفاتورة المكررة INV-1987", "2025": "إقفال دورة فوترة مايو"}),
          dues={k: v.replace(" Jun", " يونيو").replace(" Jul", " يوليو") for k, v in DUES.items()},
          labels=dict(billing="الفوترة", customer="عميل", collections="التحصيل", reconciliation="المطابقة", credit="إشعار دائن",
                      payroll="الرواتب", writeoff="شطب", tax="الضرائب"),
          prio=dict(urgent="عاجلة", high="مرتفعة", medium="متوسطة", low="منخفضة"),
          hint="لنقل بطاقة، اضغط مفتاح المسافة على مقبضها، ثم انقلها بمفاتيح الأسهم، ثم المسافة لإفلاتها أو Esc للإلغاء. أو استخدم زر نقل.",
          limit_fmt="{n} من {max}", count_sr="، البطاقات: {n}", limit_sr="، البطاقات: {n}، الحد {max}", over_word="تجاوز الحد",
          pick="التقاط {id}", move="نقل", move_label="نقل {id}", fold="بطاقات {col}",
          assignee="المسؤول: {name}", unassigned="غير مُسندة", due_sr="الاستحقاق", late="متأخرة", comments_sr="التعليقات: {n}", labels_sr="التصنيفات",
          blocked_word="معلّقة:", blocked_why="بانتظار تأكيد Acme Logistics لأسعار الوقود لشهر مايو.",
          locked_why="لا يعيد فتح دورة فوترة مقفلة إلا فريق المالية.",
          failed_text="تعذّر حفظ النقل إلى قيد المراجعة، فأُعيدت البطاقة إلى قيد التنفيذ. حاول مرة أخرى.",
          views="التخطيط", view_board="لوحة", view_list="قائمة",
          field_col="العمود", field_pos="الموضع", current="{col} (الحالي)", do_move="نقل", cancel="إلغاء",
          live=dict(picked="تم التقاط {id}. {col}، الموضع {pos} من {n}. الأسهم للنقل، والمسافة للإفلات، وEsc للإلغاء.",
                    moved="نُقلت إلى {col}، الموضع {pos} من {n}.", dropped="تم الإفلات. {id} في {col}، الموضع {pos} من {n}.",
                    cancelled="أُلغي النقل. {id} عادت إلى {col}، الموضع {pos} من {n}.", over="{col} تجاوز الحد: {n} من {max}."),
          loading_text="جارٍ تحميل اللوحة…", error_text="تعذّر تحميل اللوحة. لم تتغير بطاقاتك.", retry="حاول مرة أخرى")
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        board="Field Operations · Billing and collections for the EMEA depots, sprint 14 (3–14 June)",
        cols=dict(todo="To do (requests from depots)", progress="In progress this sprint", review="Waiting for customer approval", done="Done"),
        titles=dict(TITLES, **{"2041": "Reissue the March invoice for Northwind Traders International with the corrected purchase order number and the revised VAT breakdown",
                               "2044": "Reconcile fuel surcharges with Acme Logistics for every depot in the Rhine-Ruhr region",
                               "2036": "Approve April timesheets for field technicians, including overtime and standby hours"}),
        labels=dict(LABELS, customer="Customer escalation (priority account)", reconciliation="Month-end reconciliation"),
        people=dict(pn="Priya Nair-Ramaswamy", ml="Marcus Lee"))),
    dict(id="translated", name="Translated (+30%)", m=DE),
    dict(id="rtl", name="Right to left", m=AR),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="board", options=[
        dict(id="board", name="Board", m={}),
        dict(id="list", name="List", m=dict(view="list"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="labels", name="Labels", on=True, m=dict(labels_on=True), off=dict(labels_on=False)),
    dict(id="details", name="Due date and comments", on=True, m=dict(details_on=True), off=dict(details_on=False)),
    dict(id="limits", name="Work-in-progress limits", on=True, m=dict(limits_on=True), off=dict(limits_on=False)),
    dict(id="fold", name="Fold buttons", m=dict(fold_on=True)),
    dict(id="views", name="Board and List switch", m=dict(views_on=True)),
    dict(id="help", name="Visible keyboard hint", m=dict(help_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Cards", "ID, title, priority, assignee, handle and Move")
WIDTH_LABEL = "Board width"
ANATOMY_DEMO = dict(views_on=True, help_on=True, fold_on=True, blocked=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "left", "__hint": "left", "__col": "top", "__coltitle": "top", "__fold": "top", "__card": "left", "__grip": "right",
                 "__prio": "top", "__labels": "left", "__meta": "left", "__move": "right", "__live": "left"}
ANATOMY_PICK = {"__col": 1, "__coltitle": 1, "__fold": 1, "__card": 2, "__grip": 2, "__prio": 2, "__labels": 2, "__meta": 2, "__move": 2}
# hover, focus and pressed show on the first card of the first column
FORCE_FIRST = ("__col", "__card", ":first-child li:first-child")
JS = dict(file="kanban.js", parts=["*"], required=True, note="Moving cards (the Move panel, the keyboard, pointer drag) and the announcements need",
          facts="moves cards with the Move panel, the keyboard and pointer drag, keeps counts and limits current, and announces each step")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-kanban.js composes the same way; tools/check.py compares the two."""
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
    """What render-kanban.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, cols=COLS, cards=CARDS, over=OVER, many=MANY, picked=list(PICKED),
                blocked=BLOCKED, locked=LOCKED_CARD, failed=FAILED, collapsed=COLLAPSED,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-title", title="Long titles and labels", why="Card titles are written in a hurry and customer names are long. Cut to one line, “Reissue the March invoice for…” hides which customer and which fix.",
         rule="Wrap titles, label chips and column names inside the column and break long words; never clip a title. Counts, IDs and dates stay on one line.",
         ms=[CONTENT[0]["m"]], wide=True),
    dict(id="translation", title="30% longer when translated", why="German column names, priorities and buttons run 30–40% longer, and a header sized for “In progress 3 of 4” pushes the count out of the column.",
         rule="Let headers and the card's detail row wrap, and translate the text nobody sees too: the hint, every button name and the live announcements.",
         ms=[DE], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew work flows from right to left: To do is the rightmost column. A board that keeps the English order reads backwards.",
         rule="Lay the columns out with flexbox and logical properties so dir=\"rtl\" mirrors their order, the handles and the edges. While a card is picked up, ← moves it to the next column and → to the previous one.",
         ms=[AR], wide=True),
    dict(id="no-drag", title="Moving without dragging", why="Dragging is impossible for keyboard, switch and voice users and unreliable on touch, and WCAG 2.5.7 asks for a single-pointer way to do anything that needs a drag.",
         rule="Give every card a Move button that opens a column and a position picker. Pointer drag is an extra on top: the card fades in place, the target column is outlined and a dashed slot shows where it will land.",
         ms=[dict(menu=True), dict(dragging=True)], wide=True),
    dict(id="keyboard", title="Moving with the keyboard", why="Without a pick-up mode, keyboard users can only reach Move, and a move nobody hears leaves screen reader users guessing where the card went.",
         rule="Space on a card's handle picks it up; ↑ ↓ move it in the column, ← → to the next column, Space drops it and Esc puts it back. Each step is said in a live region: “Picked up INV-2041”, “Moved to In review, position 2 of 3”, “Dropped”.",
         ms=[dict(picked=True, help_on=True)], wide=True),
    dict(id="wip-limit", title="Work-in-progress limits", why="A limit shown only as a red header is lost on colour-blind people, and a board that refuses the move blocks a real emergency fix.",
         rule="Show the count against the limit (“5 of 4”) and say “Over limit” in words with an icon. Say it in the live region when a move crosses the limit, but don't block the move: the team decides.",
         ms=[dict(over=True)], wide=True),
    dict(id="not-colour", title="Priority without colour", why="Red, orange and blue priority dots look the same to many colour-blind people, in grayscale printouts and in high contrast mode.",
         rule="Give each priority its own icon shape and its word (Urgent, High, Medium, Low), write “Overdue” beside a late date, and keep labels as text.",
         ms=[dict()], wide=True),
    dict(id="blocked", title="Blocked cards", why="A blocked card looks like any other card in progress, so it sits for days; a red border alone doesn't say why or who it waits for.",
         rule="Flag it inside the card in words, “Blocked:” and the reason, with an icon and an edge. A blocked card can still move.",
         ms=[dict(blocked=True)], wide=True),
    dict(id="permission", title="Cards you can't move", why="Some moves belong to one team, such as reopening a closed billing run. A handle that silently does nothing looks broken, and people try again and again.",
         rule="Keep the handle and Move focusable with aria-disabled, say why on the card and link the reason with aria-describedby. Space on the handle reads the reason instead of picking the card up.",
         ms=[dict(locked=True)], wide=True),
    dict(id="empty-column", title="Empty columns", why="A blank column reads as a failed load, and gives a pointer user nothing to aim at.",
         rule="Say what belongs in the column and how cards get there, in a dashed box the height of a card, and keep the column full height as a drop area.",
         ms=[dict(empty=True)], wide=True),
    dict(id="collapsed", title="Collapsed columns", why="Done grows all sprint and pushes the active columns off screen, but hiding it loses the count people check.",
         rule="Fold a column to a narrow strip that keeps its name and count. The fold button is named after the column's cards, carries aria-expanded and controls the card list.",
         ms=[dict(collapsed=True, fold_on=True)], wide=True),
    dict(id="many-cards", title="Many cards in one column", why="A backlog of 40 cards makes the column taller than the screen; the page scrolls and the column names scroll away with it.",
         rule="Cap the column's height and scroll its card list on its own, so the name, the count and the limit stay in view.",
         ms=[dict(many=True)], wide=True),
    dict(id="loading", title="Loading", why="Cards arrive after the columns. Columns that say 0 for a second look empty, and people start moving cards that aren't there yet.",
         rule="Draw the columns with placeholder cards, mark the board aria-busy, leave the counts out and say “Loading the board…” once in a status line.",
         ms=[dict(loading=True)], wide=True),
    dict(id="error", title="When loading or a move fails", why="A blank board after a failed load looks like lost work, and a move the server rejected leaves the card where the user put it, showing data that isn't true.",
         rule="If the board can't load, say so, say nothing has changed and offer Try again. If a move can't be saved, put the card back and say why on the card and in the live region.",
         ms=[dict(error=True), dict(failed=True)], wide=True),
    dict(id="narrow", title="Narrow screens", why="Four columns need about 1,200px. On a phone they squeeze into slivers, or the whole page scrolls sideways.",
         rule="Scroll the columns sideways inside the board, each about 85% of its width so the next one peeks in, snapping column by column. Offer a List layout that stacks the columns.",
         ms=[dict(width="narrow"), dict(width="narrow", view="list", fold_on=True, collapsed=True)]),
]

SPEC = dict(
    use=["Work that moves through a few fixed stages: requests, invoices, support tickets, field jobs.",
         "Teams that limit how much is in progress and need to see where work piles up.",
         "Up to a few hundred items that people reorder by hand, by priority."],
    avoid=[("Comparing many fields across items", "a table with a status column"),
           ("Hundreds of items in each stage", "a table or list filtered by status"),
           ("Stages that branch or loop back", "a status field and a workflow diagram"),
           ("One ordered list", "a list with Move up and Move down")],
    anatomy=[("Board title", "__title", "Required", "An h2 that names the board; the board's section is labelled by it."),
             ("Hint", "__hint", "Optional", "How to move a card. Visible or hidden, every handle is described by it."),
             ("Column", "__col", "Required", "A section labelled by its heading. Over limit, collapsed, empty and target are modifiers."),
             ("Column heading", "__coltitle", "Required", "The name, the count against the limit and “Over limit” in words."),
             ("Fold button", "__fold", "Optional", "Collapses the column to a strip: aria-expanded, named “Done cards”."),
             ("Card", "__card", "Required", "An article labelled by its ID and title."),
             ("Handle", "__grip", "Required", "“Pick up INV-2041”: Space picks it up, arrows move it, Space drops it, Esc cancels."),
             ("Priority", "__prio", "Required", "An icon shape and a word, never a colour alone."),
             ("Labels", "__labels", "Optional", "Text chips in a labelled list."),
             ("Details", "__meta", "Required", "Assignee, due date and comments, each named for screen readers."),
             ("Move", "__move", "Required", "Opens the column and position picker: the way to move a card without dragging."),
             ("Live region", "__live", "Required", "A role=\"status\" line, hidden from view, that says every pick-up, move and drop.")],
    keys=[("Tab", "The board's buttons, then card by card: its handle, then Move. A picked-up card keeps focus on its handle."),
          ("Space or Enter on a handle", "Picks the card up; pressed again, drops it where it is."),
          ("↑ ↓", "While a card is picked up: moves it up or down its column."),
          ("← →", "While a card is picked up: moves it to the previous or next column (swapped in right-to-left)."),
          ("Esc", "Puts a picked-up card back where it was. In the Move panel, closes it and returns to Move."),
          ("Enter or Space on Move", "Opens the panel: choose a column and a position, then Move."),
          ("Enter or Space on a fold button", "Collapses or expands the column.")],
    sr=[("The board", "“Field Operations · Billing, region”; each column: “In progress, cards: 3, limit 4, region”."),
        ("A card", "“INV-2041 Reissue the March invoice for Northwind Traders, article”."),
        ("Its handle", "“Pick up INV-2041, toggle button, not pressed”, then the hint."),
        ("Picking up", "“Picked up INV-2041. In progress, position 1 of 3. Arrow keys move it…”"),
        ("Moving", "“Moved to In review, position 2 of 3.” Past a limit it adds “In review is over its limit: 4 of 3.”"),
        ("Dropping", "“Dropped. INV-2041 is in In review, position 2 of 3.”"),
        ("A card you can't move", "“Pick up INV-2025, toggle button, dimmed”, then the reason; Space reads the reason."),
        ("Loading", "“Loading the board…”, once.")],
    responsive=[("Wide screens", "Columns sit side by side at 280px; the board scrolls sideways when they don't fit."),
                ("Narrow screens", "Each column takes about 85% of the board's width and snaps into place, so the next one peeks in. Or switch to the List layout."),
                ("Column height", "Columns stop at 560px and their card lists scroll; set --_max to the height your page has."),
                ("Touch", "Use the L size: 44px handles and buttons. On touch, Move is the way to move a card; pointer drag is a desktop extra."),
                ("Zoom 200%", "Titles, labels and headers wrap inside the column; IDs, counts and dates stay on one line."),
                ("High contrast", "Columns and cards keep a CanvasText border; the picked card, the target column and focus use Highlight."),
                ("Reduced motion", "Placeholders hold still and cards don't move on hover.")],
    dos=[(dict(no_move=True), "Don't make dragging the only way to move a card.",
          dict(menu=True), "Do give every card a Move button with a column and a position."),
         (dict(over=True, limits_on=False), "Don't leave people to count a column's load.",
          dict(over=True), "Do show the count, the limit and “Over limit” in words."),
         (dict(locked=True, locked_why=""), "Don't disable a card without saying why.",
          dict(locked=True), "Do say why on the card."),
         (dict(empty=True, prompts=dict(BASE["prompts"], review="")), "Don't leave an empty column blank.",
          dict(empty=True), "Do say what belongs there.")],
)
