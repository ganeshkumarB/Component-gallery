"""Coachmarks, covered end to end: one anatomy, six looks, an anchored tip or a bottom sheet, an optional beacon, arrow,
progress dots, illustration and "Don't show tips again", every state and the edge cases of pointing at part of a
screen, one step at a time. Rendered by render() here and, in the browser, by src/assets/js/render-coachmark.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="coach-{look}[ --dim][ --sheet][ --scroll]" data-ug="coachmark" data-coach-count="{n} of {total}">
            <div __page>                                   stand-in for your page: the targets
              <button __item data-tour="export" data-coach-on>   the current target; CSS draws the ring on it
              [<button __beacon data-coach="open" aria-label="Show tip: …" aria-expanded> <span __pulse> </button>]
              …
            </div>
            <dialog __tip id open aria-labelledby>         non-modal: never traps focus
              [<span __arrow>]                             points at the target (CSS anchor positioning)
              <form __form method="dialog">                Skip tour, Done and Got it close it with no script
                [<span __dots aria-hidden>] [<svg __media>]
                <section __step data-coach-target="[data-tour=export]"[ hidden]>   one per step
                  <h2 __title id tabindex="-1"> <span __count>2 of 4</span> <span __name> </h2>
                  <p __body>
                </section> …
                [<label __again> <input __check type="checkbox"> </label>]
                <div __foot> <button __skip submit> <button __back> <button __next> <button __done submit> </div>
              </form>
            </dialog>
          </div>
coachmark.js (optional) steps through the sections, skips a step whose target is missing, moves the ring, the arrow
and focus, closes on Esc, returns focus and remembers "Don't show tips again".
"""
import html as _h
import re as _re

MEDIA = ('<svg class="{c}__media" aria-hidden="true" viewBox="0 0 240 80" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round"><rect x="20" y="12" width="128" height="56" rx="6"/>'
         '<path d="M20 31h128M20 50h128M64 12v56"/><path d="M164 40h24m-7-7 7 7-7 7"/><path d="M200 12h18l12 12v44h-30zM218 12v12h12"/></svg>')

_CB = "border: 1px solid var(--line, #e5e7eb);"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# w: the tip's width. tip: its surface, with --_bg (arrow fill), --_edge (arrow edge), --_sub (counter, Skip) and --_fc
# (focus ring and current dot) for what sits on it. ring: the target while its step shows. next / back: the buttons,
# with their hover. bw: the arrow's edge. extra: further rules, {c} = the look.
LOOKS = [
    dict(id="card", name="Card", family="Card", w=300, bw="1px",
         tip="--_bg: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); --_sub: var(--muted, #666e7b); --_well: var(--bg-2, #f4f5f7); "
             "border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 12px 32px -8px rgba(17, 19, 24, .3);",
         ring="outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px; box-shadow: 0 0 0 8px color-mix(in srgb, var(--accent, #2f62e8) 16%, transparent);",
         next="border: 0; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         next_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         back="border: 1px solid var(--muted, #666e7b); background: transparent; color: var(--fg, #111318);",
         back_hover="background: var(--bg-2, #f4f5f7);",
         note="A white card with an arrow and a ring around the target: the everyday tour step. Works on any screen without dimming it."),
    dict(id="beacon", name="Beacon", family="Beacon", w=260, bw="0", m=dict(beacon=True),
         tip="--_bg: var(--fg, #111318); --_edge: var(--fg, #111318); --_sub: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_fc: var(--bg, #ffffff); "
             "--_well: color-mix(in srgb, var(--bg, #ffffff) 12%, var(--fg, #111318)); border: 0; border-radius: 14px; background: var(--fg, #111318); color: var(--bg, #ffffff); box-shadow: 0 10px 24px -10px rgba(17, 19, 24, .5); font-size: 13px;",
         ring="outline: 2px dashed var(--accent, #2f62e8); outline-offset: 3px;",
         next="border: 0; background: var(--bg, #ffffff); color: var(--fg, #111318);",
         next_hover="background: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318));",
         back="border: 1px solid color-mix(in srgb, var(--bg, #ffffff) 55%, var(--fg, #111318)); background: transparent; color: var(--bg, #ffffff);",
         back_hover="background: color-mix(in srgb, var(--bg, #ffffff) 14%, transparent);",
         note="A pulsing dot on the target that opens a small dark tip: the hint waits until people want it. Under reduced motion the dot is a still ring."),
    dict(id="spotlight", name="Spotlight", family="Spotlight", w=320, bw="1px", m=dict(dim=True),
         tip="--_bg: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); --_sub: var(--muted, #666e7b); --_well: var(--bg-2, #f4f5f7); "
             "border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 18px 40px -12px rgba(0, 0, 0, .45);",
         ring="outline: 2px solid var(--accent, #2f62e8); outline-offset: 4px;",
         next="border: 0; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);",
         next_hover="background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));",
         back="border: 1px solid var(--muted, #666e7b); background: transparent; color: var(--fg, #111318);",
         back_hover="background: var(--bg-2, #f4f5f7);",
         extra=[".{c}__name { font-size: 16px; line-height: 22px; }"],
         note="Dims the page and lifts the target out of it: for the first run of a busy screen. The dim is a picture only, so the page stays readable and usable."),
    dict(id="minimal", name="Minimal", family="Minimal", w=280, bw="1px",
         tip="--_bg: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #ffffff)); --_edge: color-mix(in srgb, var(--accent, #2f62e8) 40%, var(--bg, #ffffff)); "
             "--_sub: color-mix(in srgb, var(--fg, #111318) 75%, var(--bg, #ffffff)); --_well: var(--bg, #ffffff); border: 1px solid var(--_edge); border-radius: 14px; background: var(--_bg); color: var(--fg, #111318); font-size: 13px;",
         ring="outline: 2px dashed var(--accent, #2f62e8); outline-offset: 3px;",
         next="border: 0; background: transparent; color: var(--accent, #2f62e8); text-decoration: underline; text-underline-offset: 3px;",
         next_hover="text-decoration-thickness: 2px;",
         back="border: 0; background: transparent; color: var(--fg, #111318);",
         back_hover="background: color-mix(in srgb, var(--fg, #111318) 8%, transparent);",
         note="A tinted hint bubble with no shadow and no dim, its buttons as words: quiet enough to sit inside a form or a settings page."),
    dict(id="accent", name="Accent", family="Filled", w=300, bw="0",
         tip="--_bg: var(--accent, #2f62e8); --_edge: var(--accent, #2f62e8); --_sub: var(--on-accent, #ffffff); --_fc: var(--on-accent, #ffffff); "
             "--_well: color-mix(in srgb, var(--on-accent, #ffffff) 14%, transparent); border: 0; border-radius: 16px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); "
             "box-shadow: 0 14px 30px -12px color-mix(in srgb, var(--accent, #2f62e8) 70%, transparent);",
         ring="outline: 2px solid color-mix(in srgb, var(--accent, #2f62e8) 45%, transparent); outline-offset: 8px; box-shadow: 0 0 0 3px var(--bg, #ffffff), 0 0 0 5px var(--accent, #2f62e8);",
         next="border: 0; background: var(--on-accent, #ffffff); color: var(--accent, #2f62e8);",
         next_hover="box-shadow: 0 0 0 3px color-mix(in srgb, var(--on-accent, #ffffff) 45%, transparent);",
         back="border: 1px solid var(--on-accent, #ffffff); background: transparent; color: var(--on-accent, #ffffff);",
         back_hover="background: color-mix(in srgb, var(--on-accent, #ffffff) 16%, transparent);",
         note="Filled with the brand colour, with a halo round the target: for announcing something new. Use it for one tip at a time, not a whole tour."),
    dict(id="brutalist", name="Brutalist", family="Playful", w=300, bw="2px",
         tip="--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_edge: var(--fg, #111318); --_sub: var(--fg, #111318); --_well: var(--bg, #ffffff); "
             "border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--_bg); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, \"SF Mono\", Menlo, monospace;",
         ring="outline: 3px solid var(--fg, #111318); outline-offset: 3px;",
         next="border: 2px solid #111318; border-radius: 0; background: #ffd23f; color: #111318;",
         next_hover="background: #ffe07a;",
         back="border: 2px solid var(--fg, #111318); border-radius: 0; background: transparent; color: var(--fg, #111318);",
         back_hover="background: color-mix(in srgb, var(--fg, #111318) 8%, transparent);",
         extra=[".{c}__media { border: 2px solid var(--fg, #111318); border-radius: 0; }"],
         note="Monospace, a hard edge and shadow, a yellow Next with dark ink in both themes. For internal tools with a personality."),
]
FAMILIES = ["Card", "Beacon", "Spotlight", "Minimal", "Filled", "Playful"]


def look_css(L):
    c = f"coach-{L['id']}"
    T = f".{c}__tip"
    btns = f".{c}__back, .{c}__next, .{c}__done"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fc: var(--accent, #2f62e8); position: relative; display: grid; justify-items: start; gap: calc(14px * var(--_k)); box-sizing: border-box; width: 100%; max-width: 440px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        # the stand-in page and its targets
        f".{c}__page {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; box-sizing: border-box; width: 100%; padding: calc(16px * var(--_k)); {_CB} border-radius: 14px; background: var(--bg, #ffffff); }}",
        f".{c}--scroll .{c}__page {{ flex-wrap: nowrap; overflow-x: auto; }}",
        f".{c}__item {{ flex: none; min-height: 32px; margin: 0; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; }}",
        f".{c}__item--primary {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }}",
        f".{c}__item:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__item--primary:hover {{ background: var(--fg-hover, #2a2d36); }}",
        f".{c} [data-coach-on] {{ anchor-name: --{c}-on; {L['ring']} }}",
        # the beacon: a 24px button whose centre sits on the target's top corner
        f".{c}__beacon {{ position: relative; z-index: 2; display: grid; flex: none; place-items: center; align-self: flex-start; width: 24px; height: 24px; margin: -12px -12px 0 -20px; padding: 0; border: 0; border-radius: 999px; background: transparent; cursor: pointer; }}",
        f".{c}__beacon[hidden] {{ display: none; }}",
        f".{c}__pulse {{ position: relative; width: 12px; height: 12px; border-radius: 999px; background: var(--accent, #2f62e8); box-shadow: 0 0 0 3px var(--bg, #ffffff); transition: scale .15s; }}",
        f".{c}__pulse::after {{ content: \"\"; position: absolute; inset: 0; border-radius: inherit; background: var(--accent, #2f62e8); animation: {c}-pulse 1.8s ease-out infinite; }}",
        f"@keyframes {c}-pulse {{ to {{ scale: 2.8; opacity: 0; }} }}",
        f".{c}__beacon:hover .{c}__pulse {{ scale: 1.25; }}",
        # the tip: a non-modal <dialog> in the flow, under the page; Skip tour, Done and Got it close it
        f"{T} {{ position: static; z-index: 3; box-sizing: border-box; width: {L['w']}px; max-width: 100%; margin: 0; padding: 0; {L['tip']} }}",
        f"{T}:not([open]) {{ display: none; }}",
        f"{T}[hidden] {{ display: none; }}",
        f".{c}__arrow {{ position: absolute; inset-inline-start: clamp(16px, calc(var(--_ax, 28px) - 6px), calc(min({L['w']}px, 100%) - 28px)); box-sizing: border-box; width: 12px; height: 12px; margin-block-start: -6px; border: {L['bw']} solid; border-color: var(--_edge) transparent transparent var(--_edge); background: var(--_bg); rotate: 45deg; }}",
        f"@supports (anchor-name: --a) {{ .{c}__arrow {{ inset-inline-start: clamp(16px, calc(anchor(--{c}-on center, var(--_ax, 28px)) - 6px), calc(min({L['w']}px, 100%) - 28px)); }} }}",
        f".{c}__form {{ position: relative; display: grid; gap: calc(12px * var(--_k)); margin: 0; padding: calc(20px * var(--_k)); }}",
        f".{c}__dots {{ position: absolute; inset-block-start: calc(20px * var(--_k) + 5px); inset-inline-end: calc(20px * var(--_k)); display: flex; gap: 4px; }}",
        f".{c}__dots > span {{ width: 6px; height: 6px; border-radius: 999px; background: currentColor; opacity: .3; }}",
        f".{c}__dots > [data-on] {{ width: 16px; background: var(--_fc); opacity: 1; }}",
        f".{c}__media {{ display: block; box-sizing: border-box; width: 100%; height: auto; padding: 8px; border-radius: 10px; background: var(--_well); color: var(--_fc); }}",
        f".{c}__step {{ display: grid; gap: 4px; }}",
        f".{c}__step[hidden] {{ display: none; }}",
        f".{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; letter-spacing: -.01em; }}",
        f".{c}__title:focus {{ outline: none; }}",
        f".{c}__title:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: 2px; border-radius: 2px; }}",
        f".{c}__count {{ display: block; margin-block-end: 2px; padding-inline-end: 64px; color: var(--_sub); font-size: 12px; font-weight: 500; line-height: 16px; font-variant-numeric: tabular-nums; }}",
        f".{c}__name {{ display: -webkit-box; overflow: hidden; overflow-wrap: anywhere; -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2; }}",
        f".{c}__body {{ max-height: calc(6 * 20px); margin: 0; overflow-y: auto; overflow-wrap: anywhere; }}",
        f".{c}__again {{ display: flex; align-items: center; gap: 8px; min-height: 24px; font-size: 13px; cursor: pointer; }}",
        f".{c}__check {{ flex: none; width: 18px; height: 18px; margin: 0; accent-color: var(--_fc); }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 8px; margin-block-start: 4px; }}",
        f".{c}__skip {{ min-height: 32px; margin: 0; margin-inline-end: auto; padding: 0 4px; border: 0; background: transparent; color: var(--_sub); font: inherit; font-size: 13px; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}",
        f".{c}__skip:hover {{ color: inherit; text-decoration-thickness: 2px; }}",
        f"{btns} {{ min-height: calc(32px * var(--_k)); margin: 0; padding: 0 calc(14px * var(--_k)); border-radius: 8px; font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s, scale .1s; }}",
        f".{c}__back {{ {L['back']} }}",
        f".{c}__back:hover {{ {L['back_hover']} }}",
        f".{c}__next, .{c}__done {{ {L['next']} }}",
        f".{c}__next:hover, .{c}__done:hover {{ {L['next_hover']} }}",
        f".{c}__back:active, .{c}__next:active, .{c}__done:active {{ scale: .97; }}",
        f".{c}__item:focus-visible, .{c}__beacon:focus-visible, .{c}__check:focus-visible, .{c}__skip:focus-visible, .{c}__back:focus-visible, .{c}__next:focus-visible, .{c}__done:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: 2px; }}",
        # the spotlight: a dim over the root, the target lifted above it; a picture only, so nothing is hidden
        f".{c}--dim:has({T}[open]:not([hidden]))::before {{ content: \"\"; position: absolute; inset: 0; z-index: 1; border-radius: 12px; background: rgba(17, 19, 24, .5); pointer-events: none; }}",
        f".{c}--dim [data-coach-on] {{ position: relative; z-index: 2; box-shadow: 0 0 0 4px var(--bg, #ffffff); }}",
        # docked as a bottom sheet on small screens; floating beside the target with data-coach-float
        f".{c}--sheet {T} {{ width: 100%; border-end-start-radius: 0; border-end-end-radius: 0; }}",
        f".{c}--sheet .{c}__form {{ padding-block-end: max(calc(20px * var(--_k)), env(safe-area-inset-bottom)); }}",
        f".{c}--sheet .{c}__arrow {{ display: none; }}",
        f".{c}[data-coach-float] {T} {{ position: absolute; inset-block-start: var(--_ty, auto); inset-inline-start: var(--_tx, auto); margin-block: 12px; position-anchor: --{c}-on; position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline; }}",
        f"@media (max-width: 480px) {{ .{c} {T} {{ width: 100%; border-end-start-radius: 0; border-end-end-radius: 0; }} .{c} .{c}__form {{ padding-block-end: max(calc(20px * var(--_k)), env(safe-area-inset-bottom)); }} .{c} .{c}__arrow {{ display: none; }} .{c}[data-coach-float] {T} {{ position: fixed; inset-inline: 0; inset-block: auto 0; margin: 0; }} }}",
        f".{c}:dir(rtl) .{c}__media {{ scale: -1 1; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__pulse::after {{ animation: none; inset: -5px; border: 2px solid var(--accent, #2f62e8); background: transparent; }} .{c}__pulse, {btns} {{ transition: none; }} .{c}__back:active, .{c}__next:active, .{c}__done:active {{ scale: none; }} }}",
        f"@media (forced-colors: active) {{ {T} {{ border: 1px solid CanvasText; }} .{c}__arrow {{ border: 1px solid; border-color: CanvasText transparent transparent CanvasText; }} .{c} [data-coach-on] {{ outline: 3px solid Highlight; outline-offset: 3px; }} .{c}--dim:has({T}[open]:not([hidden]))::before {{ display: none; }} .{c}__pulse, .{c}__pulse::after, .{c}__dots > span {{ forced-color-adjust: none; background: CanvasText; }} .{c}__pulse, .{c}__dots > [data-on] {{ background: Highlight; }} {btns} {{ border: 1px solid ButtonText; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
STEPS = [
    dict(tour="filters", label="Filters", title="Filter by status",
         body="Show only overdue, paid or draft invoices. Filters stay until you clear them."),
    dict(tour="export", label="Export", title="Export what you see",
         body="Download the filtered list as CSV or PDF, with the columns you chose."),
    dict(tour="reminders", label="Reminders", title="Send reminders in bulk",
         body="Pick overdue invoices and remind every customer at once, with your own message."),
    dict(tour="new", label="New invoice", title="Create an invoice",
         body="Start from a customer, or copy a past invoice and change the dates."),
]
BASE = dict(
    steps=STEPS, step=2, primary="new",
    single_tip=dict(tour="export", label="Export", title="New: export to CSV",
                    body="Download the invoices you've filtered, with the columns you chose."),
    count_text="{n} of {total}", skip_label="Skip tour", back_label="Back", next_label="Next", done_label="Done",
    got_label="Got it", again_label="Don't show tips again", show_text="Show tip: {title}", tour_id="invoices-tour",
    views=["All invoices", "Drafts", "Sent", "Paid", "Overdue"],
    arrow=True, dots=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="coach"):
    """HTML for one look in one state. m is BASE updated with the look's own, the state, content and parts."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"coach-{look['id']}"
    single = bool(m.get("single"))
    closed = bool(m.get("closed"))
    tips = [m["single_tip"]] if single else m["steps"]
    live = [s for s in tips if s["tour"] != m.get("missing")]
    n = len(live)
    cur = 0 if single else min(max(m["step"], 1), n) - 1
    on = live[cur]
    last = cur == n - 1
    mods = ""
    for k in ("dim", "sheet", "scroll"):
        if m.get(k):
            mods += f" {c}--{k}"
    attrs = [f'class="{c}{mods}"', 'data-ug="coachmark"']
    if not single:
        attrs.append(f'data-coach-count="{esc(m["count_text"])}"')
    if m.get("again"):
        attrs.append(f'data-coach-id="{esc(m["tour_id"])}"')
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__page">']
    beacon = closed or bool(m.get("beacon"))
    for i, s in enumerate(m["steps"]):
        if s["tour"] == m.get("missing"):
            continue
        cls = f"{c}__item" + (f" {c}__item--primary" if s["tour"] == m["primary"] else "")
        hit = s["tour"] == on["tour"]
        a = " data-coach-on" if hit and not closed else ""
        out.append(f'    <button class="{cls}" type="button" data-tour="{esc(s["tour"])}"{a}>{esc(s["label"])}</button>')
        if hit and beacon:
            name = m["show_text"].replace("{title}", on["title"])
            out.append(f'    <button class="{c}__beacon" type="button" data-coach="open" aria-label="{esc(name)}" aria-expanded="{"false" if closed else "true"}" '
                       f'aria-controls="{uid}-tip"><span class="{c}__pulse" aria-hidden="true"></span></button>')
        if m.get("scroll") and i == 0:
            for v in m["views"]:
                out.append(f'    <button class="{c}__item" type="button">{esc(v)}</button>')
    out.append("  </div>")
    ta = [f'class="{c}__tip"', f'id="{uid}-tip"', f'aria-labelledby="{uid}-t{tips.index(on) + 1}"', "hidden" if closed else "open"]
    out.append(f'  <dialog {" ".join(ta)}>')
    if m.get("arrow"):
        out.append(f'    <span class="{c}__arrow" aria-hidden="true"></span>')
    out.append(f'    <form class="{c}__form" method="dialog">')
    if m.get("dots") and not single:
        dots = "".join("<span data-on></span>" if i == cur else "<span></span>" for i in range(n))
        out.append(f'      <span class="{c}__dots" aria-hidden="true">{dots}</span>')
    if m.get("media"):
        out.append("      " + MEDIA.replace("{c}", c))
    pos = 0
    for k, s in enumerate(tips):
        ok = s["tour"] != m.get("missing")
        if ok:
            pos += 1
        hid = "" if s is on else " hidden"
        out.append(f'      <section class="{c}__step" data-coach-target="[data-tour={esc(s["tour"])}]"{hid}>')
        count = ""
        if not single:
            num = pos if ok else k + 1
            count = f'<span class="{c}__count">{esc(m["count_text"].replace("{n}", str(num)).replace("{total}", str(n)))}</span> '
        out.append(f'        <h2 class="{c}__title" id="{uid}-t{k + 1}" tabindex="-1">{count}<span class="{c}__name">{esc(s["title"])}</span></h2>')
        out.append(f'        <p class="{c}__body">{esc(s["body"])}</p>')
        out.append("      </section>")
    if m.get("again"):
        out.append(f'      <label class="{c}__again"><input class="{c}__check" type="checkbox" name="coach-off" value="1"><span>{esc(m["again_label"])}</span></label>')
    out.append(f'      <div class="{c}__foot">')
    if not single:
        out.append(f'        <button class="{c}__skip" type="submit" value="skip"{" hidden" if last else ""}>{esc(m["skip_label"])}</button>')
        out.append(f'        <button class="{c}__back" type="button" data-coach="back"{" hidden" if cur == 0 else ""}>{esc(m["back_label"])}</button>')
        out.append(f'        <button class="{c}__next" type="button" data-coach="next"{" hidden" if last else ""}>{esc(m["next_label"])}</button>')
    done = m["got_label"] if single else m["done_label"]
    out.append(f'        <button class="{c}__done" type="submit" value="done"{"" if last else " hidden"}>{esc(done)}</button>')
    out += ["      </div>", "    </form>", "  </dialog>", "</div>"]
    return "\n".join(out)


def named(html):
    """The tip is named by the visible step's heading, the beacon by its aria-label, Done (or Got it) by its words."""
    m = _re.search(r'<dialog class="[^"]+" id="[^"]+" aria-labelledby="([^"]+)"', html)
    ok = bool(m) and bool(_re.search(r'id="' + _re.escape(m.group(1)) + r'" tabindex="-1">(<span[^>]*>[^<]+</span> )?<span[^>]*>[^<]+</span></h2>', html))
    if "__beacon" in html:
        ok = ok and bool(_re.search(r'__beacon" type="button" data-coach="open" aria-label="[^"]+"', html))
    return ok and bool(_re.search(r'__done" type="submit" value="done"[^>]*>[^<]+</button>', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", ":focus-visible", "[data-coach-on]", "anchor-name", "anchor(", "[hidden]", ":not([open])",
                "__pulse", "--dim", "--sheet", "max-width: 480px", "safe-area-inset-bottom", "line-clamp", "data-coach-float",
                "position-try-fallbacks", ":dir(rtl)", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Step 2 of 4", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="first", name="First step", m=dict(step=1)),
    dict(id="last", name="Last step", m=dict(step=4)),
    dict(id="single", name="One tip", m=dict(single=True)),
    dict(id="beacon", name="Beacon only", m=dict(closed=True, single=True)),
]
PARITY_STATES = ("default", "last", "single", "beacon")

_LONG = [dict(STEPS[0]),
         dict(STEPS[1], label="Export to accounting", title="Export exactly what you see, with your filters, sort order and chosen columns, to CSV, PDF or your accounting software",
              body="The export follows the list as you've set it up: only the invoices your filters show, in your sort order, with the columns you picked, "
                   "including custom fields such as cost centre and purchase order number. Large exports of more than 5,000 invoices are prepared in the "
                   "background and emailed to you as a download link that works for seven days."),
         dict(STEPS[2]), dict(STEPS[3])]
CONTENT = [
    dict(id="long", name="Long title and text", m=dict(steps=_LONG)),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", steps=[
            dict(tour="filters", label="Filter", title="Nach Status filtern",
                 body="Zeigen Sie nur überfällige, bezahlte oder Entwurfsrechnungen. Filter bleiben, bis Sie sie zurücksetzen."),
            dict(tour="export", label="Exportieren", title="Exportieren, was Sie sehen",
                 body="Laden Sie die gefilterte Liste als CSV oder PDF herunter, mit den Spalten, die Sie gewählt haben."),
            dict(tour="reminders", label="Erinnerungen", title="Erinnerungen gesammelt senden",
                 body="Wählen Sie überfällige Rechnungen aus und erinnern Sie alle Kunden auf einmal, mit Ihrem eigenen Text."),
            dict(tour="new", label="Neue Rechnung", title="Rechnung erstellen",
                 body="Beginnen Sie bei einem Kunden, oder kopieren Sie eine frühere Rechnung und ändern Sie die Daten.")],
        single_tip=dict(tour="export", label="Exportieren", title="Neu: Export als CSV",
                        body="Laden Sie die gefilterten Rechnungen herunter, mit den Spalten, die Sie gewählt haben."),
        count_text="{n} von {total}", skip_label="Tour überspringen", back_label="Zurück", next_label="Weiter", done_label="Fertig",
        got_label="Verstanden", again_label="Tipps nicht mehr anzeigen", show_text="Tipp anzeigen: {title}")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", steps=[
            dict(tour="filters", label="التصفية", title="التصفية حسب الحالة",
                 body="اعرض الفواتير المتأخرة أو المدفوعة أو المسودات فقط. تبقى عوامل التصفية حتى تمسحها."),
            dict(tour="export", label="تصدير", title="صدّر ما تراه",
                 body="نزّل القائمة المصفّاة بصيغة CSV أو PDF، بالأعمدة التي اخترتها."),
            dict(tour="reminders", label="التذكيرات", title="أرسل التذكيرات دفعة واحدة",
                 body="اختر الفواتير المتأخرة وذكّر كل العملاء مرة واحدة، برسالتك الخاصة."),
            dict(tour="new", label="فاتورة جديدة", title="أنشئ فاتورة",
                 body="ابدأ من عميل، أو انسخ فاتورة سابقة وغيّر التواريخ.")],
        single_tip=dict(tour="export", label="تصدير", title="جديد: التصدير إلى CSV",
                        body="نزّل الفواتير التي صفّيتها، بالأعمدة التي اخترتها."),
        count_text="{n} من {total}", skip_label="تخطَّ الجولة", back_label="السابق", next_label="التالي", done_label="تم",
        got_label="فهمت", again_label="لا تعرض النصائح مجددًا", show_text="اعرض النصيحة: {title}")),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="anchored", options=[
        dict(id="anchored", name="Beside the target", m={}),
        dict(id="sheet", name="Bottom sheet", m=dict(sheet=True))]),
]

PARTS = [
    dict(id="arrow", name="Arrow", on=True, m=dict(arrow=True), off=dict(arrow=False)),
    dict(id="dots", name="Progress dots", on=True, m=dict(dots=True), off=dict(dots=False)),
    dict(id="media", name="Illustration", m=dict(media=True)),
    dict(id="again", name="Don't show again", js=True, m=dict(again=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Counter, title and Done", "always in the tip")
WIDTH_LABEL = "Page width"
FORCE_FIRST = ("__next", "__next", "")   # hover and focus land on Next, never on the stand-in page
JS = dict(file="coachmark.js", parts=["again"], note="Next, Back, Esc, focus return and Don't show again use",
          facts="steps through the tour, skips a step whose target is missing, moves the ring, the arrow and focus, closes on Esc and remembers Don't show again")
ANATOMY_DEMO = dict(beacon=True, media=True, again=True)
ANATOMY_BOX = "__tip"
ANATOMY_PICK = {"__item": 1}
ANATOMY_SIDES = {"__item": "top", "__beacon": "top", "__arrow": "left", "__dots": "right", "__media": "right", "__count": "left",
                 "__name": "left", "__body": "left", "__again": "left", "__skip": "bottom", "__back": "bottom", "__next": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-coachmark.js composes the same way; tools/check.py compares the two."""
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
    """What render-coachmark.js needs to render exactly as render() does."""
    return dict(base=BASE, media=MEDIA,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], m=L.get("m", {})) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="translation", title="30% longer when translated", why="German titles and buttons run 30–40% longer; a tip sized to English wraps its buttons into a jumble or cuts the title.",
         rule="The buttons wrap as a group and keep their order; the title takes two lines before it stops, and the counter text comes from data-coach-count, so it's translated too.",
         ms=[dict(CONTENT[1]["m"])]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the page, the arrow and the button order all run the other way.",
         rule="Logical properties and flex mirror it under dir=\"rtl\"; the arrow follows the target through CSS anchor positioning, and Skip tour moves to the start edge.",
         ms=[dict(CONTENT[2]["m"])]),
    dict(id="long-text", title="Long title and text", why="A tip that grows with its text covers what it points at and pushes its buttons off a small screen.",
         rule="The title stops at two lines (line-clamp; the heading still holds the whole title for screen readers) and the body scrolls inside the tip after six lines, so the buttons stay put.",
         ms=[dict(CONTENT[0]["m"])]),
    dict(id="progress", title="Where am I in the tour", why="People skip a tour they can't see the end of, and dots alone say nothing to a screen reader or to people who can't tell the shades apart.",
         rule="Say it in words, “3 of 4”, inside the heading so it's read with the title. The dots repeat it for the eye: the current one is longer, not only darker, and they're aria-hidden.",
         ms=[dict(step=3)]),
    dict(id="skip", title="A way out on every step", why="A tour you can only leave by clicking Next four times teaches people to dismiss every tip unread.",
         rule="Skip tour is on every step but the last (where Done ends it). It's a submit button in the tip's method=\"dialog\" form, so it closes the tip even without the script.",
         ms=[dict(step=1)]),
    dict(id="keyboard", title="Keyboard", why="A tip people can only reach with a mouse strands keyboard users mid-tour, and one that traps focus locks them out of the page.",
         rule="Tab moves through the tip in reading order: Don't show again, Skip tour, Back, Next. Nothing traps focus. Esc closes the tip while focus is in it; it isn't a page-wide shortcut.",
         ms=[dict(again=True)]),
    dict(id="focus-return", title="Focus goes back", why="When a tip closes and focus drops to the top of the page, keyboard and screen reader users lose their place.",
         rule="coachmark.js remembers the button that opened the tip (a beacon or Start tour) and puts focus back on it when the tip closes by Done, Skip tour, Got it or Esc.",
         ms=[dict(closed=True, single=True)]),
    dict(id="target-offscreen", title="Target out of view", why="A step whose target is scrolled away points at nothing, and the arrow points off the edge.",
         rule="Before a step shows, coachmark.js scrolls its target into view (block and inline: nearest, instantly under reduced motion), then moves the ring and the arrow. Press Next: Export is off to the side.",
         ms=[dict(scroll=True, step=1)]),
    dict(id="target-missing", title="Target missing", why="Features move, depend on permissions or sit behind a feature flag; a tour step for a button that isn't there points at nothing.",
         rule="Skip the step: coachmark.js checks each target before it shows, the counter and dots count only the steps left (“2 of 3” here: Reminders isn't on this page), and it never points at nothing.",
         ms=[dict(missing="reminders")]),
    dict(id="small-screen", title="Small screens", why="On a phone a tip beside its target covers half of what it explains, and its arrow has nowhere to go.",
         rule="Under 480px the tip docks as a bottom sheet across the screen, with padding-bottom: max(16px, env(safe-area-inset-bottom)) for the home indicator. The ring stays on the target; the arrow goes.",
         ms=[dict(sheet=True)]),
    dict(id="spotlight", title="Dimming the page", why="A dim that covers the target hides what the tip explains, and one made with aria-hidden or inert removes the page from screen readers.",
         rule="The dim is a ::before picture with pointer-events: none, the target sits above it with a halo, and nothing is hidden from assistive technology. Use it for the first run, not every tip.",
         ms=[dict(dim=True)]),
    dict(id="dont-show-again", title="Don't show tips again", why="A tour that comes back on every visit is noise; one that never comes back hides help people asked for.",
         rule="Offer the box, unticked. Only when it's ticked as the tip closes does coachmark.js keep the root's data-coach-id in localStorage; give people a way back, such as Help › Restart the tour.",
         ms=[dict(again=True, step=4)]),
    dict(id="announce", title="Read once, as it opens", why="A live region that reads every step talks over the screen reader, and a step that opens silently is missed.",
         rule="Each step moves focus to its heading (tabindex=\"-1\"), which also names the dialog: the counter and title are read once. No role=\"status\" or aria-live.",
         ms=[{}]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove shadows, backgrounds and the dim, so the tip loses its edge and the spotlight disappears.",
         rule="Under forced-colors: active the tip draws in CanvasText, the ring in a 3px Highlight outline in place of the dim, and the beacon and current dot in Highlight.",
         ms=[dict(dim=True), dict(closed=True, single=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="A beacon that pulses for ever and a page that scrolls smoothly to each target can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the beacon is a still ring and coachmark.js jumps to each target instead of scrolling smoothly; the buttons don't scale.",
         ms=[dict(closed=True, single=True)]),
]

SPEC = dict(
    use=["Pointing out something new on a screen people already know: a new Export, a moved setting.",
         "A short, optional tour of three to five steps the first time someone opens a busy screen.",
         "A hint people open when they're ready: a beacon on the target."],
    avoid=[("Explaining a control every time it's used", "helper text or a tooltip"),
           ("Asking for a decision, or anything that must block the page", "a modal dialog"),
           ("Details or a short form beside a button", "a popover"),
           ("A tour of more than five steps", "a getting-started checklist or a help article")],
    anatomy=[("Tour root", "", "Required", "data-ug=\"coachmark\" around the part of the page the tour covers, with data-coach-count for the counter's words."),
             ("Target", "__item", "Required", "Your own element. data-coach-on marks the current one and CSS draws the ring on it."),
             ("Beacon", "__beacon", "Optional", "A 24px button on the target, “Show tip: …”, with a pulsing dot that's a still ring under reduced motion."),
             ("Tip", "__tip", "Required", "A non-modal <dialog>, named by the step's heading. Never traps focus."),
             ("Arrow", "__arrow", "Optional", "Points at the target with CSS anchor positioning; hidden in the bottom sheet."),
             ("Progress dots", "__dots", "Optional", "aria-hidden; the current dot is longer."),
             ("Illustration", "__media", "Optional", "An inline SVG, aria-hidden. No images from URLs."),
             ("Step", "__step", "Required", "One per step, data-coach-target holding the target's selector. Only one shows."),
             ("Counter", "__count", "Required", "“2 of 4” inside the heading, so it's read with the title. Left out for a single tip."),
             ("Title", "__name", "Required", "An <h2> with tabindex=\"-1\" that takes focus when the step opens; two lines at most."),
             ("Body", "__body", "Required", "One or two sentences; scrolls after six lines."),
             ("Don't show again", "__again", "Optional", "A real checkbox, unticked."),
             ("Skip tour", "__skip", "Required", "A submit button: closes the tip, with or without the script."),
             ("Back", "__back", "Required", "Hidden on the first step."),
             ("Next, Done or Got it", "__next", "Required", "The primary action. Done (Got it for a single tip) is a submit button and closes the tip.")],
    keys=[("Tab", "Moves through the tip: Don't show again, Skip tour, Back, Next. The tip never traps focus; past the last button Tab goes on into the page."),
          ("Enter or Space", "On Next or Back: moves a step and puts focus on its heading (coachmark.js). On Skip tour, Done or Got it: closes the tip, with or without the script."),
          ("Esc", "Closes the tip while focus is in it, and focus goes back to the beacon or button that opened it (coachmark.js).")],
    sr=[("A step opens", "“2 of 4 Export what you see, heading level 2.” Focus lands on the heading, which also names the dialog, so each step is read once."),
        ("Beacon", "“Show tip: New: export to CSV, button, collapsed.”"),
        ("Next", "“Next, button.” Pressing it reads the next step's heading."),
        ("Done", "The tip closes and focus is back on what opened it, which is read again."),
        ("Missing target", "Nothing: the step is skipped and the counter says “2 of 3”."),
        ("Dimmed page", "Read as normal: the dim is a picture, and nothing is hidden with aria-hidden or inert.")],
    responsive=[("Width", "The tip is 300px and never wider than its container; the tour root covers the region its targets are in."),
                ("Phones", "Under 480px the tip docks as a bottom sheet across the screen, with padding-bottom: max(16px, env(safe-area-inset-bottom)); the arrow goes, the ring stays."),
                ("Floating", "data-coach-float on the root floats the tip beside its target: CSS anchor positioning where supported (it flips when there's no room), measured by coachmark.js elsewhere."),
                ("Scrolling", "coachmark.js scrolls an off-screen target into view before its step shows, instantly under reduced motion."),
                ("Zoom 200%", "The title stops at two lines and the body scrolls inside the tip, so the buttons stay on screen."),
                ("High contrast", "The tip draws in CanvasText, the ring and the beacon in Highlight; the dim gives way to a solid 3px ring.")],
    dos=[(dict(dim=True, single=True), "Don't dim the whole page to announce one small change.",
          dict(closed=True, single=True), "Do put a beacon on it, and show the tip when people open it."),
         (dict(steps=_LONG), "Don't write a manual in a tip.",
          {}, "Do say what it is and why it helps, in a title and one sentence."),
         (dict(arrow=False), "Don't leave the tip floating with nothing tying it to its target.",
          {}, "Do tie them together: an arrow on the tip and a ring around the target."),
         ],
)
