"""Pricing cards, covered end to end: one anatomy for a row of SaaS plans, six looks, a Monthly / Yearly switch that
changes every price at once with CSS, a recommended plan, the visitor's current plan, every state and the edge cases
of an honest pricing page. Rendered by render() here and, in the browser, by src/assets/js/render-pricing.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="price-{look}" [lang] [dir]>
            [<fieldset __billing> <legend __legend>
               <label __cycle> <input __bill type="radio" name value="month"> <span> </label>
               <label __cycle> <input __bill type="radio" name value="year"> <span> <span __save> </label> </fieldset>
             <p __said role="status"> <span __monthly> <span __yearly> </p>]        the new prices, said once
            [<p __locked id> <svg> <span> </p>]                                     why no plan can be chosen
            <ul __plans>
              <li __plan[ __plan--rec][ __plan--current]>
                <div __head> <h3 __name> [<p __badge>] </div>
                [<p __for>]
                <div __price> <p __amount[ __monthly|__yearly]> <span __num> <span __per> </p> <p __note[ …]> ×1–2 </div>
                <div __action> <a __cta[ __cta--primary] href> | <button __cta disabled aria-describedby> [<p __why id>] </div>
                <ul __feats> <li __feat[ __feat--no]> <svg> <span __sr>Included: </span> text </li> … </ul>
                [<a __all href> See all 12 features <span __sr> of Business</span> </a>]
              </li> …
            </ul>
            [<p __tax>]
          </div>
The switch is two native radios: one tab stop, arrow keys, and :has() shows the chosen cycle's amounts and notes in
every card. Each card is a subgrid of up to six rows, so names, prices, buttons and lists line up across the row.
"""
import html as _h
import re as _re

SVG = ('<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"yes": '<path d="m5 12 5 5 9-10"/>',
         "no": '<path d="M6 12h12"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'}
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
MAX_FEATS = 5


def svg(name, size=16):
    return SVG.replace("{c}", "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg card fill, --_fg ink, --_mut muted ink, --_bd edge,
# --_bw edge width, --_r corner, --_sh shadow, --_acc / --_on / --_acch the primary button and ticks, --_cta the other
# buttons' edge, --_ring focus, --_track / --_seg / --_segfg / --_segbd the billing switch and its chosen segment,
# --_save the savings note, --_badge / --_badgefg the Recommended badge, --_br the buttons' corner).
# rec: the same variables, re-set on the recommended card. extra: further rules, {c} = the look.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic",
         vars="--_sh: 0 1px 2px rgba(16, 24, 40, .04);",
         rec="--_bd: var(--accent, #2f62e8); --_bw: 2px; --_sh: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10));",
         note="White cards with a quiet edge; the recommended plan gets a 2px accent edge, a Recommended badge in words and the one filled button. The reference pricing row for a public site."),
    dict(id="columns", name="Columns", family="Minimal",
         vars="--_bd: transparent; --_r: 0; --_badge: transparent; --_br: 6px; --_acc: var(--fg, #111318); --_on: var(--bg, #ffffff); --_acch: var(--fg-hover, #2a2d36);",
         rec="--_sh: inset 0 3px 0 var(--accent, #2f62e8);",
         extra=[".{c}__plans { gap: 0; } .{c}__plan { padding-block: calc(20px * var(--_k)) calc(4px * var(--_k)); border-inline-start: 1px solid var(--line, #e5e7eb); } .{c}__plan:first-child { border-inline-start-color: transparent; }",
                ".{c}__badge { padding: 0; text-transform: uppercase; letter-spacing: .06em; }",
                ".{c}__billing { padding: 0; border: 0; border-radius: 0; background: transparent; gap: 16px; } .{c}__cycle { padding: 0 2px; border-radius: 0; border-block-end: 2px solid transparent; } .{c}__cycle:has(.{c}__bill:checked) { box-shadow: none; border-block-end-color: var(--fg, #111318); background: transparent; }",
                "@container (max-width: 520px) { .{c}__plan { border-inline-start: 0; border-block-start: 1px solid var(--line, #e5e7eb); } .{c}__plan:first-child { border-block-start-color: transparent; } }"],
         note="No boxes: plans stand in columns split by hairlines, in black and white. The recommended column gets an accent bar on top and its name in caps. Dense comparison pages and docs, where cards would be noise."),
    dict(id="inverted", name="Inverted", family="Inverted",
         vars="--_bg: var(--bg-2, #f4f5f7); --_bd: transparent; --_r: 16px; --_seg: var(--fg, #111318); --_segfg: var(--bg, #ffffff); --_segbd: var(--fg, #111318); --_save: currentColor;",
         rec=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 74%, var(--fg, #111318)); "
              "--_acc: var(--bg, #ffffff); --_on: var(--fg, #111318); --_acch: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318)); --_cta: var(--bg, #ffffff); --_ring: var(--bg, #ffffff); "
              "--_badge: transparent; --_badgefg: var(--bg, #ffffff); --_sh: var(--shadow-lg, 0 12px 32px rgba(16, 24, 40, 0.14));"),
         extra=[".{c}__plan--rec .{c}__badge { box-shadow: inset 0 0 0 1px currentColor; } .{c}__plan--rec .{c}__cta:focus-visible { outline-offset: 3px; }"],
         note="Soft grey cards with the recommended plan in the page's colours swapped: dark on a light page, light on a dark one. Fill and ink both come from the tokens, so they always flip together; the chosen billing cycle is inverted too."),
    dict(id="soft", name="Soft", family="Soft",
         vars=("--_bg: var(--bg-2, #f4f5f7); --_bd: transparent; --_r: 20px; --_br: 999px; --_track: var(--bg-2, #f4f5f7); "
               "--_seg: var(--accent, #2f62e8); --_segfg: var(--on-accent, #ffffff); --_segbd: var(--accent, #2f62e8); --_save: currentColor;"),
         rec=("--_bg: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #ffffff)); --_mut: color-mix(in srgb, var(--fg, #111318) 76%, var(--bg, #ffffff)); "
              "--_badge: var(--accent, #2f62e8); --_badgefg: var(--on-accent, #ffffff);"),
         extra=[".{c}__billing { border-color: transparent; }"],
         note="Rounded grey cards, pill buttons and an accent pill for the chosen billing cycle. The recommended plan is tinted with the accent and its badge is solid; its muted text is mixed darker so it keeps 4.5:1 on the tint."),
    dict(id="rows", name="Rows", family="Rows",
         vars="--_bd: transparent; --_r: 0;",
         rec="--_bg: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #ffffff)); --_mut: color-mix(in srgb, var(--fg, #111318) 78%, var(--bg, #ffffff));",
         extra=[".{c}__billing { justify-self: end; }",
                ".{c}__plans { grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr) auto; gap: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); overflow: hidden; }",
                ".{c}__plan { grid-column: 1 / -1; grid-row: auto; grid-template-columns: subgrid; grid-template-rows: none; gap: calc(6px * var(--_k)) calc(24px * var(--_k)); padding: calc(20px * var(--_k)) calc(24px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }",
                ".{c}__plan:first-child { border-block-start-color: transparent; } .{c}__plan--rec { border-inline-start: 3px solid var(--accent, #2f62e8); }",
                ".{c}__head, .{c}__for { grid-column: 1; } .{c}__price { grid-column: 2; grid-row: 1 / span 2; } .{c}__action { grid-column: 3; grid-row: 1 / span 2; align-self: center; }",
                ".{c}__feats, .{c}__all { grid-column: 1 / -1; } .{c}__feats { display: flex; flex-wrap: wrap; gap: 4px 18px; } .{c}__num { font-size: 26px; line-height: 32px; } .{c}__tax { text-align: start; }",
                "@container (max-width: 520px) { .{c}__plans { grid-template-columns: minmax(0, 1fr); } .{c}__head, .{c}__for, .{c}__price, .{c}__action, .{c}__feats, .{c}__all { grid-column: 1; grid-row: auto; } .{c}__billing { justify-self: stretch; } }"],
         note="One plan per row in a single frame: name and who it's for, the price, the button, then the features in a line. Buttons stand in one column. Billing settings inside a product, where the plans sit in a narrow page."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_br: 0; --_sh: 4px 4px 0 var(--fg, #111318); "
               "--_cta: var(--fg, #111318); --_acc: var(--fg, #111318); --_on: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_acch: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #ffffff)); "
               "--_track: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_seg: #ffd23f; --_segfg: #111318; --_segbd: #111318; --_save: currentColor; --_badge: var(--fg, #111318); --_badgefg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05);"),
         rec="--_bg: #ffd23f; --_fg: #111318; --_mut: #3d4048; --_bd: #111318; --_cta: #111318; --_acc: #111318; --_on: #ffd23f; --_acch: #2a2d36; --_ring: #111318; --_badge: #111318; --_badgefg: #ffd23f; --_sh: 4px 4px 0 #111318;",
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
                ".{c}__billing { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 3px 3px 0 var(--fg, #111318); } .{c}__cycle { border-radius: 0; } .{c}__cta { border-width: 2px; } .{c}__badge { border-radius: 0; }"],
         note="Monospace, cream cards in a 2px frame with a hard shadow, and the recommended plan in yellow with dark ink in both themes. Loud on purpose: a product with a personality, one pricing row per page."),
]
FAMILIES = ["Classic", "Minimal", "Inverted", "Soft", "Rows", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 16px; --_sh: none; --_br: 10px; "
        "--_acc: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_acch: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); "
        "--_cta: var(--muted, #666e7b); --_ring: var(--accent, #2f62e8); --_track: var(--bg-2, #f4f5f7); --_seg: var(--bg, #ffffff); --_segfg: var(--fg, #111318); "
        "--_segbd: var(--muted, #666e7b); --_save: var(--success, #067647); "
        "--_badge: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); --_badgefg: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318));")


def look_css(L):
    c = f"price-{L['id']}"
    Y = f'.{c}__bill[value="year"]:checked'
    ring = "outline: 2px solid var(--_ring); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); {_DEF} {L['vars']} container-type: inline-size; display: grid; gap: calc(16px * var(--_k)); box-sizing: border-box; width: 960px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        # the billing switch: two radios in a fieldset, drawn as a segmented pill
        f".{c}__billing {{ justify-self: center; display: inline-flex; flex-wrap: wrap; gap: 2px; min-width: 0; max-width: 100%; margin: 0; padding: 3px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--_track); }}",
        f".{c}__legend {{ {_HIDE} }}",
        f".{c}__cycle {{ position: relative; display: inline-flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0 6px; min-height: calc(36px * var(--_k)); padding: 0 calc(14px * var(--_k)); border-radius: 999px; color: var(--muted, #666e7b); font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__cycle:hover {{ color: var(--fg, #111318); }}",
        f".{c}__cycle:has(.{c}__bill:checked) {{ background: var(--_seg); color: var(--_segfg); font-weight: 600; box-shadow: 0 0 0 1px var(--_segbd); }}",
        f".{c}__cycle:has(.{c}__bill:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__bill {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}",
        f".{c}__save {{ color: var(--_save); font-size: 12px; font-weight: 600; }}",
        f".{c}__said, .{c}__sr {{ {_HIDE} }}",
        # the chosen cycle's amounts and notes, in every card at once
        f".{c}:not(:has({Y})) .{c}__yearly, .{c}:has({Y}) .{c}__monthly {{ display: none; }}",
        f".{c}__locked {{ display: flex; align-items: flex-start; gap: 8px; margin: 0; padding: calc(12px * var(--_k)) calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; }} .{c}__locked > svg {{ flex: none; margin-block-start: 2px; }}",
        # the plans: a grid of cards; each card is a subgrid of the row's tracks (4 to 6, by the parts shown), so every part lines up
        f".{c}__plans {{ --_rows: 4; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 184px), 1fr)); gap: calc(16px * var(--_k)); margin: 0; padding: 0; list-style: none; }}",
        f".{c}__plans:has(.{c}__for) {{ --_rows: 5; }} .{c}__plans:has(.{c}__all) {{ --_rows: 5; }} .{c}__plans:has(.{c}__for):has(.{c}__all) {{ --_rows: 6; }}",
        f".{c}__plan {{ display: grid; grid-row: span var(--_rows); grid-template-rows: subgrid; row-gap: calc(16px * var(--_k)); align-content: start; min-width: 0; padding: calc(24px * var(--_k)); border: var(--_bw) solid var(--_bd); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); }}",
        f"@supports not (grid-template-rows: subgrid) {{ .{c}__plan {{ display: flex; flex-direction: column; }} }}",
        f".{c}__plan--rec {{ {L['rec']} }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 8px; }}",
        f".{c}__name {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__badge {{ margin: 0; padding: 2px 10px; border-radius: 999px; background: var(--_badge); color: var(--_badgefg); font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }}",
        f".{c}__for {{ margin: 0; color: var(--_mut); font-size: 13px; overflow-wrap: break-word; }}",
        f".{c}__price {{ display: grid; align-content: start; gap: 2px; }}",
        f".{c}__amount {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 6px; margin: 0; }}",
        f".{c}__num {{ font-size: 32px; font-weight: 650; line-height: 38px; letter-spacing: -.03em; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__per, .{c}__note, .{c}__why {{ margin: 0; color: var(--_mut); font-size: 13px; }} .{c}__why {{ font-size: 12px; line-height: 16px; }}",
        f".{c}__action {{ display: grid; align-content: start; gap: 6px; }}",
        f".{c}__cta {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(40px * var(--_k)); margin: 0; padding: 0 calc(16px * var(--_k)); border: 1px solid var(--_cta); border-radius: var(--_br); background: transparent; color: var(--_fg); font: inherit; font-weight: 600; text-align: center; text-decoration: none; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__cta:not(:disabled):hover {{ background: color-mix(in srgb, var(--_fg) 8%, transparent); }}",
        f".{c}__cta:not(:disabled):active {{ background: color-mix(in srgb, var(--_fg) 15%, transparent); }}",
        f".{c}__cta--primary {{ border-color: var(--_acc); background: var(--_acc); color: var(--_on); }}",
        f".{c}__cta--primary:not(:disabled):hover {{ border-color: var(--_acch); background: var(--_acch); }}",
        f".{c}__cta--primary:not(:disabled):active {{ border-color: var(--_acch); background: var(--_acch); translate: 0 1px; }}",
        f".{c}__cta:focus-visible {{ {ring} }}",
        f".{c}__cta:disabled {{ border-style: dashed; border-color: var(--_mut); background: transparent; color: var(--_mut); cursor: not-allowed; }}",
        # features: a tick or a dash, and the words Included / Not included for screen readers
        f".{c}__feats {{ display: grid; align-content: start; gap: 10px; margin: 0; padding: 0; list-style: none; font-size: 13px; }}",
        f".{c}__feat {{ display: flex; align-items: flex-start; gap: 8px; overflow-wrap: anywhere; }} .{c}__feat > svg {{ flex: none; margin-block-start: 2px; color: var(--_acc); }}",
        f".{c}__feat--no, .{c}__feat--no > svg {{ color: var(--_mut); }}",
        f".{c}__all {{ justify-self: start; display: inline-flex; align-items: center; min-height: 24px; color: var(--_fg); font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__all:hover {{ text-decoration-thickness: 2px; }} .{c}__all:focus-visible {{ {ring} border-radius: 2px; }}",
        f".{c}__tax {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; text-align: center; }}",
        # narrow: the cards stack (auto-fit), the switch fills the width, and buttons grow to 44px for thumbs
        f"@container (max-width: 520px) {{ .{c}__billing {{ justify-self: stretch; }} .{c}__cycle {{ flex: 1 1 auto; }} .{c}__cta {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__cta, .{c}__cycle {{ transition: none; }} .{c}__cta--primary:not(:disabled):active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__plan {{ border: 1px solid CanvasText; }} .{c}__plan--rec {{ border: 3px solid Highlight; }} .{c}__cycle:has(.{c}__bill:checked) {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{c}__cycle:has(.{c}__bill:checked) .{c}__save {{ color: HighlightText; }} "
        f".{c}__cta {{ border: 1px solid ButtonText; }} .{c}__cta:disabled {{ border: 1px dashed GrayText; color: GrayText; }} .{c}__badge {{ border: 1px solid CanvasText; }} .{c}__cta:focus-visible, .{c}__all:focus-visible, .{c}__cycle:has(.{c}__bill:focus-visible) {{ outline-color: Highlight; }} }}",
    ]
    forced = lines.pop()  # high contrast last, so it wins over a look's extra rules
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    lines.append(forced)
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _plan(pid, name, who, month, year, per, bill_m, bill_y, cta, feats, miss):
    return dict(id=pid, name=name, who=who, month=month, year=year, per=per, bill_m=bill_m, bill_y=bill_y, cta=cta, feats=feats, miss=miss)


PLANS = [
    _plan("free", "Free", "For one person trying it out.", "$0", "$0", "per month", "No card needed", "No card needed", "Start for free",
          ["3 projects", "2 editors", "7-day version history", "Community support"], ["Shared libraries", "SAML single sign-on"]),
    _plan("team", "Team", "For teams that share work every day.", "$24", "$20", "per user per month", "Billed monthly", "$240 per user, billed yearly", "Choose Team",
          ["Unlimited projects", "Unlimited editors", "Shared libraries", "90-day version history", "Email support"], ["SAML single sign-on", "Audit log"]),
    _plan("business", "Business", "For companies with security and admin needs.", "$48", "$40", "per user per month", "Billed monthly", "$480 per user, billed yearly", "Choose Business",
          ["Everything in Team", "SAML single sign-on", "Audit log", "Admin roles", "Priority support"], []),
    _plan("enterprise", "Enterprise", "For large organisations on a contract.", "Custom", "Custom", "", "Annual contract, invoiced", "Annual contract, invoiced", "Contact sales",
          ["Everything in Business", "Dedicated success manager", "Custom data retention", "Pay by invoice"], []),
]

BASE = dict(
    plans=PLANS, show=["free", "team", "business"], cycle="month", billing_on=True, for_on=True,
    legend="Billing period", month_label="Monthly", year_label="Yearly", save="2 months free",
    said_month="Monthly billing: Team $24 and Business $48 per user per month.",
    said_year="Yearly billing, 2 months free: Team $20 and Business $40 per user per month, billed once a year.",
    rec_label="Recommended", current_label="Current plan", current_why="You're on this plan.",
    locked_why="Only workspace owners can change the plan. Ask an owner to upgrade.",
    all_text="See all {n} features", all_of=" of {plan}", inc="Included: ", exc="Not included: ",
    tax_text="Prices exclude VAT and sales tax, which are added at checkout for your billing address.",
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="pricing"):
    """HTML for one look in one state. m is BASE updated with the controls, state, content and parts."""
    m = {**BASE, **m}
    c = f"price-{look['id']}"
    switch = bool(m.get("billing_on"))
    year = m.get("cycle") == "year"
    locked = bool(m.get("locked"))
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if switch:
        out += [f'  <fieldset class="{c}__billing">',
                f'    <legend class="{c}__legend">{esc(m["legend"])}</legend>',
                f'    <label class="{c}__cycle"><input class="{c}__bill" type="radio" name="{uid}-billing" value="month"{"" if year else " checked"}><span>{esc(m["month_label"])}</span></label>',
                f'    <label class="{c}__cycle"><input class="{c}__bill" type="radio" name="{uid}-billing" value="year"{" checked" if year else ""}><span>{esc(m["year_label"])}</span> <span class="{c}__save">{esc(m["save"])}</span></label>',
                "  </fieldset>",
                f'  <p class="{c}__said" role="status"><span class="{c}__monthly">{esc(m["said_month"])}</span><span class="{c}__yearly">{esc(m["said_year"])}</span></p>']
    if locked and m["locked_why"]:
        out.append(f'  <p class="{c}__locked" id="{uid}-locked">{svg("lock")}<span>{esc(m["locked_why"])}</span></p>')
    out.append(f'  <ul class="{c}__plans">')
    for p in m["plans"]:
        if p["id"] not in m["show"]:
            continue
        rec = p["id"] == m.get("rec")
        cur = p["id"] == m.get("current")
        cls = f"{c}__plan" + (f" {c}__plan--rec" if rec else "") + (f" {c}__plan--current" if cur else "")
        out.append(f'    <li class="{cls}">')
        out.append(f'      <div class="{c}__head"><h3 class="{c}__name">{esc(p["name"])}</h3>'
                   + (f'<p class="{c}__badge">{esc(m["rec_label"])}</p>' if rec else "") + "</div>")
        if m.get("for_on"):
            out.append(f'      <p class="{c}__for">{esc(p["who"])}</p>')
        out.append(f'      <div class="{c}__price">')
        split = switch and (p["month"] != p["year"] or p["bill_m"] != p["bill_y"])
        cycles = [("monthly", p["month"], p["bill_m"]), ("yearly", p["year"], p["bill_y"])] if split else \
                 [("", p["year"], p["bill_y"]) if year else ("", p["month"], p["bill_m"])]
        for k, num, note in cycles:
            kc = f" {c}__{k}" if k else ""
            per = f' <span class="{c}__per">{esc(p["per"])}</span>' if p["per"] else ""
            out.append(f'        <p class="{c}__amount{kc}"><span class="{c}__num">{esc(num)}</span>{per}</p>')
            out.append(f'        <p class="{c}__note{kc}">{esc(note)}</p>')
        out.append("      </div>")
        out.append(f'      <div class="{c}__action">')
        prim = f" {c}__cta--primary" if rec else ""
        if cur:
            d = f' aria-describedby="{uid}-why"' if m["current_why"] else ""
            out.append(f'        <button class="{c}__cta" type="button" disabled{d}>{esc(m["current_label"])}</button>')
            if m["current_why"]:
                out.append(f'        <p class="{c}__why" id="{uid}-why">{esc(m["current_why"])}</p>')
        elif locked:
            d = f' aria-describedby="{uid}-locked"' if m["locked_why"] else ""
            out.append(f'        <button class="{c}__cta{prim}" type="button" disabled{d}>{esc(p["cta"])}</button>')
        else:
            out.append(f'        <a class="{c}__cta{prim}" href="#{p["id"]}">{esc(p["cta"])}</a>')
        out.append("      </div>")
        out.append(f'      <ul class="{c}__feats">')
        for f in p["feats"][:MAX_FEATS]:
            out.append(f'        <li class="{c}__feat">{svg("yes")}<span class="{c}__sr">{esc(m["inc"])}</span>{esc(f)}</li>')
        if m.get("missing_on"):
            for f in p["miss"]:
                out.append(f'        <li class="{c}__feat {c}__feat--no">{svg("no")}<span class="{c}__sr">{esc(m["exc"])}</span>{esc(f)}</li>')
        out.append("      </ul>")
        if len(p["feats"]) > MAX_FEATS:
            out.append(f'      <a class="{c}__all" href="#compare">{esc(m["all_text"].replace("{n}", str(len(p["feats"]))))}'
                       f'<span class="{c}__sr">{esc(m["all_of"].replace("{plan}", p["name"]))}</span></a>')
        out.append("    </li>")
    out.append("  </ul>")
    if m.get("tax_on"):
        out.append(f'  <p class="{c}__tax">{esc(m["tax_text"])}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every plan has a heading, the switch a legend, and every feature says in words whether it's included."""
    plans = len(_re.findall(r'<li class="[^"]*__plan[ "]', html))
    feats = _re.findall(r'<li class="[^"]*__feat[ "][^>]*>(.*?)</li>', html)
    ok = plans > 0 and plans == html.count("<h3 ")
    ok = ok and all(_re.search(r'__sr">[^<]+</span>[^<]+$', f) for f in feats)
    return ok and ("__billing" not in html or "<legend" in html)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-visible", ":disabled", ":checked", ":has(", '[value="year"]', "__plan--rec", "__cta--primary",
                "__feat--no", "__locked", "__tax", "subgrid", "container-type", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="recommended", name="Recommended", m=dict(rec="team")),
    dict(id="current", name="Current plan", m=dict(current="free")),
    dict(id="disabled", name="Disabled", m=dict(locked=True)),
]
PARITY_STATES = ("default", "recommended", "current", "disabled")


def _with(plans, pid, **kw):
    """A copy of a plan list with one plan's fields changed."""
    return [dict(p, **kw) if p["id"] == pid else p for p in plans]


NB = " "
DE_PLANS = [
    _plan("free", "Kostenlos", "Für eine Person zum Ausprobieren.", f"0{NB}€", f"0{NB}€", "pro Monat", "Keine Karte nötig", "Keine Karte nötig", "Kostenlos starten",
          ["3 Projekte", "2 Bearbeiter", "Versionsverlauf für 7 Tage", "Community-Support"], ["Gemeinsame Bibliotheken", "SAML-Single-Sign-on"]),
    _plan("team", "Team", "Für Teams, die täglich gemeinsam arbeiten.", f"24{NB}€", f"20{NB}€", "pro Nutzer und Monat", "Monatliche Abrechnung", f"240{NB}€ pro Nutzer, jährliche Abrechnung", "Team wählen",
          ["Unbegrenzte Projekte", "Unbegrenzte Bearbeiter", "Gemeinsame Bibliotheken", "Versionsverlauf für 90 Tage", "Support per E-Mail"], ["SAML-Single-Sign-on", "Audit-Protokoll"]),
    _plan("business", "Business", "Für Unternehmen mit Sicherheits- und Verwaltungsanforderungen.", f"48{NB}€", f"40{NB}€", "pro Nutzer und Monat", "Monatliche Abrechnung", f"480{NB}€ pro Nutzer, jährliche Abrechnung", "Business wählen",
          ["Alles aus Team", "SAML-Single-Sign-on", "Audit-Protokoll", "Administratorrollen", "Bevorzugter Support"], []),
    _plan("enterprise", "Enterprise", "Für große Organisationen mit Rahmenvertrag.", "Individuell", "Individuell", "", "Jahresvertrag, auf Rechnung", "Jahresvertrag, auf Rechnung", "Vertrieb kontaktieren",
          ["Alles aus Business", "Persönliche Kundenbetreuung", "Individuelle Datenaufbewahrung", "Zahlung auf Rechnung"], []),
]
AR_PLANS = [
    _plan("free", "مجاني", "لشخص واحد يجرّب المنتج.", "$0", "$0", "شهريًا", "لا حاجة إلى بطاقة", "لا حاجة إلى بطاقة", "ابدأ مجانًا",
          ["3 مشاريع", "محرران", "سجل الإصدارات لمدة 7 أيام", "دعم المجتمع"], ["مكتبات مشتركة", "تسجيل الدخول الموحد SAML"]),
    _plan("team", "الفريق", "للفرق التي تتشارك العمل كل يوم.", "$24", "$20", "لكل مستخدم شهريًا", "فوترة شهرية", "$240 لكل مستخدم، فوترة سنوية", "اختر الفريق",
          ["مشاريع غير محدودة", "محررون بلا حد", "مكتبات مشتركة", "سجل الإصدارات لمدة 90 يومًا", "دعم عبر البريد الإلكتروني"], ["تسجيل الدخول الموحد SAML", "سجل التدقيق"]),
    _plan("business", "الأعمال", "للشركات ذات احتياجات الأمان والإدارة.", "$48", "$40", "لكل مستخدم شهريًا", "فوترة شهرية", "$480 لكل مستخدم، فوترة سنوية", "اختر الأعمال",
          ["كل ما في الفريق", "تسجيل الدخول الموحد SAML", "سجل التدقيق", "أدوار المشرفين", "دعم ذو أولوية"], []),
    _plan("enterprise", "المؤسسات", "للمؤسسات الكبيرة بعقد سنوي.", "مخصص", "مخصص", "", "عقد سنوي بفاتورة", "عقد سنوي بفاتورة", "تواصل مع المبيعات",
          ["كل ما في الأعمال", "مدير نجاح مخصص", "مدة احتفاظ مخصصة بالبيانات", "الدفع بالفاتورة"], []),
]
LONG_PLANS = [
    _plan("free", "Free for individuals and personal projects", "For one person trying it out on their own work, before they bring in the rest of the team.", "$0", "$0", "per month",
          "No card needed, and no time limit on the free plan", "No card needed, and no time limit on the free plan", "Start for free with your work email",
          ["3 projects with unlimited files in each", "2 editors and unlimited people who can view and comment", "7-day version history", "Community support"],
          ["Shared libraries across projects", "SAML single sign-on"]),
    _plan("team", "Team (annual commitment available, up to 250 seats)", "For teams that share designs, documents and reviews every day across several projects.", "$24", "$20", "per user per month",
          "Billed monthly; add or remove seats any time", "$240 per user, billed yearly; seats added mid-year are prorated", "Choose Team and invite colleagues",
          ["Unlimited projects and editors", "Shared libraries published across every project", "90-day version history with restore", "Email support, answered within one working day",
           "Guests who can comment without a seat"], ["SAML single sign-on", "Audit log"]),
    _plan("business", "Business with advanced security and administration", "For companies with security reviews, admin roles and compliance needs.", "$48", "$40", "per user per month",
          "Billed monthly", "$480 per user, billed yearly", "Choose Business",
          ["Everything in Team", "SAML single sign-on with your identity provider", "Audit log of every sign-in and permission change", "Admin roles and per-project permissions",
           "Priority support with a four-hour response"], []),
    PLANS[3],
]
SEK_PLANS = [
    dict(PLANS[0], month=f"0{NB}kr", year=f"0{NB}kr"),
    dict(PLANS[1], month=f"240{NB}kr", year=f"200{NB}kr", bill_y=f"2,400{NB}kr per user, billed yearly"),
    dict(PLANS[2], month=f"480{NB}kr", year=f"400{NB}kr", bill_y=f"4,800{NB}kr per user, billed yearly"),
    PLANS[3],
]
MANY_PLANS = _with(PLANS, "business", feats=["Everything in Team", "SAML single sign-on", "Audit log", "Admin roles", "Priority support", "SCIM user provisioning",
                                             "Data residency in the EU or US", "Custom roles", "Guest access controls", "Unlimited version history",
                                             "99.9% uptime agreement", "Export to your own storage"])
EQUAL_PLANS = _with(_with(PLANS, "free", feats=["3 projects", "Community support"]),
                    "team", who="For teams that share work every day, with shared libraries, longer history and email support.")

CONTENT = [
    dict(id="long", name="Long text", m=dict(plans=LONG_PLANS)),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", plans=DE_PLANS, legend="Abrechnungszeitraum", month_label="Monatlich", year_label="Jährlich", save="2 Monate gratis",
        said_month=f"Monatliche Abrechnung: Team 24{NB}€ und Business 48{NB}€ pro Nutzer und Monat.",
        said_year=f"Jährliche Abrechnung, 2 Monate gratis: Team 20{NB}€ und Business 40{NB}€ pro Nutzer und Monat, einmal im Jahr abgerechnet.",
        rec_label="Empfohlen", current_label="Aktueller Tarif", current_why="Sie nutzen diesen Tarif bereits.",
        locked_why="Nur Inhaber des Arbeitsbereichs können den Tarif ändern. Bitten Sie einen Inhaber um das Upgrade.",
        all_text="Alle {n} Funktionen ansehen", all_of=" von {plan}", inc="Enthalten: ", exc="Nicht enthalten: ",
        tax_text="Preise zzgl. MwSt., die an der Kasse für Ihre Rechnungsadresse berechnet wird.")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", plans=AR_PLANS, legend="فترة الفوترة", month_label="شهريًا", year_label="سنويًا", save="شهران مجانًا",
        said_month="الفوترة الشهرية: الفريق $24 والأعمال $48 لكل مستخدم شهريًا.",
        said_year="الفوترة السنوية، شهران مجانًا: الفريق $20 والأعمال $40 لكل مستخدم شهريًا، تُدفع مرة في السنة.",
        rec_label="موصى به", current_label="خطتك الحالية", current_why="أنت مشترك في هذه الخطة بالفعل.",
        locked_why="يمكن لمالكي مساحة العمل فقط تغيير الخطة. اطلب من أحد المالكين الترقية.",
        all_text="عرض كل الميزات ({n})", all_of=" في {plan}", inc="متضمن: ", exc="غير متضمن: ",
        tax_text="الأسعار لا تشمل ضريبة القيمة المضافة، وتُضاف عند الدفع حسب عنوان الفوترة.")),
]

CONTROLS = [
    dict(id="plans", name="Plans", default="three", options=[
        dict(id="two", name="Two", m=dict(show=["team", "business"])),
        dict(id="three", name="Three", m={}),
        dict(id="four", name="Four", m=dict(show=["free", "team", "business", "enterprise"]))]),
    dict(id="cycle", name="Billing shown", default="month", options=[
        dict(id="month", name="Monthly", m={}),
        dict(id="year", name="Yearly", m=dict(cycle="year"))]),
]

PARTS = [
    dict(id="billing", name="Billing switch", on=True, m=dict(billing_on=True), off=dict(billing_on=False)),
    dict(id="for", name="Who it's for", on=True, m=dict(for_on=True), off=dict(for_on=False)),
    dict(id="missing", name="What's not included", m=dict(missing_on=True)),
    dict(id="tax", name="Tax note", m=dict(tax_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Plans", "name, price, button and features")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__plan", "__cta", ":nth-child(2)")   # hover, focus and press on the middle plan's button
ANATOMY_DEMO = dict(rec="team", missing_on=True, tax_on=True, plans=MANY_PLANS)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__billing": "top", "__name": "left", "__badge": "top", "__price": "left", "__cta": "right", "__feats": "left", "__all": "bottom", "__tax": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-pricing.js composes the same way; tools/check.py compares the two."""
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
    """What render-pricing.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, maxFeats=MAX_FEATS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_REC = dict(rec="team")
EDGES = [
    dict(id="billing-toggle", title="Monthly or yearly changes every price", why="A switch that changes one card, or a page that reloads to show yearly prices, makes people compare numbers that don't belong together.",
         rule="Two native radios sharing one name, above the cards. :has() shows the chosen cycle's amount and note in every card at once, with no script and no reload. The yearly label says the saving in words.",
         ms=[dict(rec="team", cycle="year")]),
    dict(id="announce", title="The new prices are said once", why="If every card's price were a live region, a screen reader would read three or four prices on every switch; if nothing were, people who can't see the cards wouldn't know they changed.",
         rule="One role=\"status\" line under the switch, visually hidden, holds a sentence for each cycle; CSS shows the chosen one, so the change is spoken once (“Yearly billing, 2 months free: Team $20 and Business $40…”). The cards themselves are never live.",
         ms=[dict(rec="team", cycle="year")]),
    dict(id="long-name", title="Long plan names and features", why="Plan names, lines of who it's for and features grow in real products, and a card that clips them hides what people are paying for.",
         rule="Names, lines and features wrap (overflow-wrap: anywhere); the subgrid rows grow together, so the buttons stay in one line across the row.",
         ms=[dict(CONTENT[0]["m"], rec="team")]),
    dict(id="translation", title="30% longer when translated", why="German labels and buttons run 30–40% longer, so a switch and buttons sized to English overflow.",
         rule="The switch's segments wrap their savings note under the label, buttons wrap their text, and cards drop to fewer columns before anything is cut.",
         ms=[dict(CONTENT[1]["m"], rec="team")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first plan sits on the right and the ticks sit at the start of each line, on the right.",
         rule="The grid, flex rows and logical properties (inline-start, margin-block-start) mirror with dir=\"rtl\" and nothing else; prices keep their own direction inside the text.",
         ms=[dict(CONTENT[2]["m"], rec="team")]),
    dict(id="currency", title="Other currencies", why="Many currencies put the symbol after the number (240 kr, 24 €), and a layout built around “$24” breaks the number from its symbol across lines.",
         rule="The amount is one string from your price formatter (Intl.NumberFormat), never a symbol and a number styled separately; it keeps a non-breaking space and doesn't wrap.",
         ms=[dict(rec="team", plans=SEK_PLANS, said_month=f"Monthly billing: Team 240{NB}kr and Business 480{NB}kr per user per month.",
                  said_year=f"Yearly billing, 2 months free: Team 200{NB}kr and Business 400{NB}kr per user per month, billed once a year.")]),
    dict(id="tax-note", title="Tax isn't in the price", why="A price that grows by 20% at checkout feels like a trick, even when it's only VAT.",
         rule="Say under the cards whether prices include tax, and that it's added at checkout for the billing address. Show the total with tax before payment.",
         ms=[dict(rec="team", tax_on=True)]),
    dict(id="many-features", title="Many features", why="A plan with twelve features makes its card twice as tall as the others, and the list buries the few that tell plans apart.",
         rule="Show the first five, the ones that differ from the plan below, and link “See all 12 features” to the full comparison. The link names its plan for screen readers.",
         ms=[dict(rec="team", plans=MANY_PLANS)]),
    dict(id="not-included", title="What a plan doesn't include", why="A tick and a cross alone mean nothing to a screen reader, and a red cross alone is lost on people who can't tell red from green.",
         rule="Missing features follow the included ones in muted text with a dash, and each line starts with hidden words: “Included:” or “Not included:”. No colour carries the meaning alone.",
         ms=[dict(rec="team", missing_on=True)]),
    dict(id="contact-sales", title="No price: Contact sales", why="A made-up “from” price on a contract plan misleads, and an empty price slot looks like a bug.",
         rule="The Enterprise card says Custom where the number goes, says how it's billed, and its button reads Contact sales. The billing switch leaves it alone.",
         ms=[dict(rec="business", show=["team", "business", "enterprise"])]),
    dict(id="free-plan", title="A free plan", why="“Free” in big type with no amount can read as a trial that turns into a charge.",
         rule="Show $0 with what it costs per month and “No card needed”. Free plans don't change with the billing switch and never carry a savings note.",
         ms=[dict(rec="team", show=["free", "team"], cycle="year")]),
    dict(id="narrow", title="Narrow screens", why="Three cards side by side on a phone are 100px wide each, and on a stacked page the recommended plan can scroll out of sight.",
         rule="Cards stack below about 400px (auto-fit, no breakpoint to maintain), in the same order as on desktop so focus order matches; the recommended card keeps its badge and edge. The switch fills the width and buttons grow to 44px.",
         ms=[dict(rec="team", width=320)]),
    dict(id="equal-height", title="Buttons line up", why="Cards of different heights put their buttons at different heights, and people compare the button positions instead of the plans.",
         rule="Each card is a subgrid of the row's six tracks (grid-template-rows: subgrid), so names, prices, buttons and lists start on the same lines however long each part is.",
         ms=[dict(rec="team", plans=EQUAL_PLANS)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a recommended card drawn with a tint or a shadow looks like the others and the chosen cycle disappears.",
         rule="Under forced-colors: active every card draws a CanvasText edge and the recommended one a 3px Highlight edge; the chosen cycle fills with Highlight, buttons draw ButtonText edges and disabled ones GrayText.",
         ms=[dict(rec="team", current="free")]),
    dict(id="reduced-motion", title="Reduced motion", why="Prices that slide or count up on every switch bother people with vestibular disorders and slow down comparing.",
         rule="Prices swap at once in every mode; the only motion is a 150ms colour change on buttons and segments, and under prefers-reduced-motion it and the button's press nudge are off.",
         ms=[dict(rec="team")]),
]
for _e in EDGES:
    _e["wide"] = True   # a pricing row needs the full width of the page's edge grid

SPEC = dict(
    use=["A pricing page that compares two to four plans side by side.",
         "Billing settings in a product, where people upgrade or change plans.",
         "Any plan list with a monthly and a yearly price."],
    avoid=[("One plan with a price", "a card"),
           ("Comparing more than about 8 features across plans", "a comparison table"),
           ("Pay-as-you-go pricing by usage", "a tier list"),
           ("Choosing a plan inside a checkout form", "radio cards")],
    anatomy=[("Wrapper", "", "Required", "Holds the switch, the plans and the tax note; a container, so the plans respond to the space they get."),
             ("Billing switch", "__billing", "Optional", "A <fieldset> with a hidden legend and two native radios, Monthly and Yearly; the yearly label states the saving."),
             ("Status line", "__said", "Optional", "role=\"status\", visually hidden: one sentence with the new prices, said once when the cycle changes."),
             ("Plan", "__plan", "Required", "A list item; a subgrid of six rows so every part lines up across the row."),
             ("Name", "__name", "Required", "The plan's name as a heading."),
             ("Badge", "__badge", "Optional", "Recommended, in words, on one plan."),
             ("Who it's for", "__for", "Optional", "One line that says who should pick it."),
             ("Price", "__price", "Required", "The amount, its period and how it's billed; one pair per cycle, the other hidden by CSS."),
             ("Button", "__cta", "Required", "A link to sign-up or checkout. The current plan's is a disabled button with the reason beside it."),
             ("Features", "__feats", "Required", "Up to five, each starting with hidden “Included:” or “Not included:”."),
             ("See all", "__all", "Optional", "Links to the full comparison when a plan has more than five."),
             ("Tax note", "__tax", "Optional", "Whether prices include tax.")],
    keys=[("Tab / Shift+Tab", "Moves into the billing switch (one stop: the chosen cycle), then through each plan's button and See all link, in reading order."),
          ("← →", "In the switch: chooses Monthly or Yearly, and every price changes at once. Swapped in right-to-left."),
          ("↑ ↓", "The same as ← and →, as in any radio group."),
          ("Enter", "On a plan's button: follows it to sign-up or checkout. A disabled button is skipped.")],
    sr=[("Switch", "“Billing period, group. Monthly, radio button, checked, 1 of 2.”"),
        ("Change", "“Yearly 2 months free, radio button, checked.” Then, once: “Yearly billing, 2 months free: Team $20 and Business $40 per user per month, billed once a year.”"),
        ("Plan", "“Team, heading level 3. Recommended. $24 per user per month. Billed monthly. Choose Team, link.”"),
        ("Feature", "“Included: Shared libraries.” or “Not included: Audit log.”"),
        ("Current plan", "“Current plan, button, dimmed. You're on this plan.”")],
    responsive=[("Width", "Plans take at least 184px each and as many columns as fit (auto-fit); below that they stack in their source order."),
                ("Phones", "Under 520px the switch fills the width and buttons grow to 44px; Rows stacks each plan's parts."),
                ("Equal height", "Cards in a row share subgrid tracks, so buttons line up; without subgrid support they fall back to a plain column."),
                ("Zoom 200%", "Text and cards grow; the row drops to fewer columns before anything overflows."),
                ("Touch", "Tap Monthly or Yearly to switch every price; buttons are 40px, 44px when stacked."),
                ("High contrast", "Cards draw CanvasText edges, the recommended one a Highlight edge, and the chosen cycle a Highlight fill.")],
    dos=[({}, "Don't leave every plan looking the same when most teams need one of them.",
          dict(rec="team"), "Do recommend one plan, in words, not only with colour."),
         (dict(locked=True, locked_why=""), "Don't switch the buttons off without saying why.",
          dict(locked=True), "Do say who can change the plan, once, above the cards."),
         (dict(for_on=False), "Don't make people guess who each plan is for from its name.",
          {}, "Do say it in one line under the name.")],
)
