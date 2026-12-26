"""Pricing cards, covered end to end. The anatomy, the six looks, the billing switch, every state and the edge cases
live in styles/_pricing_model.py; tools/build.py renders them into the complete component page. STYLES keeps each
look with a recommended plan (for counts, the home tile and styles.css) plus the one-job patterns below, which are
hand-built and copied as they are. CSS only: the billing switch is two native radios, and :has() shows the chosen
cycle's prices in every card; each card is a subgrid, so the buttons line up."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_pricing_model", _P(__file__).with_name("_pricing_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="pricing",
    name="Pricing cards",
    prefix="price",
    blurb="A row of plans with a Monthly / Yearly switch that changes every price, a recommended plan and the current one.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "pricing", "plans", "billing"],
         html=MODEL.render(L, dict(rec="team"), f"price-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_S = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
_YES = _S.replace("{p}", MODEL.ICONS["yes"])
_NO = _S.replace("{p}", MODEL.ICONS["no"])


def _cell(c, v):
    """A comparison cell: a word or number as it is, True / False as an icon with the words for screen readers."""
    if v is True:
        return f'<td class="{c}__yes">{_YES}<span class="{c}__sr">Included</span></td>'
    if v is False:
        return f'<td class="{c}__no">{_NO}<span class="{c}__sr">Not included</span></td>'
    return f"<td>{v}</td>"


_ROWS = [("Projects", "3", "Unlimited", "Unlimited"), ("Editors", "2", "Unlimited", "Unlimited"), ("Shared libraries", False, True, True),
         ("Version history", "7 days", "90 days", "Unlimited"), ("SAML single sign-on", False, False, True), ("Audit log", False, False, True),
         ("Support", "Community", "Email", "Priority")]

# ------------------------------------------------------------------ patterns
c = "price-compare"
PATTERNS = [dict(
    id="compare",
    name="Comparison table",
    family="Pattern",
    tags=["compare", "table", "features", "plans"],
    html=f'''<div class="{c}" role="region" aria-label="Compare plans" tabindex="0">
  <table class="{c}__table">
    <caption class="{c}__caption">Compare plans</caption>
    <thead><tr><th scope="col"><span class="{c}__sr">Feature</span></th><th scope="col">Free</th><th scope="col">Team</th><th scope="col">Business</th></tr></thead>
    <tbody>
''' + "\n".join(f'      <tr><th scope="row">{r[0]}</th>' + "".join(_cell(c, v) for v in r[1:]) + "</tr>" for r in _ROWS) + f'''
    </tbody>
  </table>
</div>''',
    css=f'''.{c} {{ position: relative; box-sizing: border-box; width: 560px; max-width: 100%; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{c}:focus-visible {{ {_RING} }}
.{c}__table {{ width: 100%; min-width: 440px; border-collapse: collapse; }}
.{c}__caption {{ padding: 14px 16px 6px; font-size: 15px; font-weight: 600; text-align: start; }}
.{c} th, .{c} td {{ padding: 10px 16px; border-block-start: 1px solid var(--line, #e5e7eb); text-align: center; vertical-align: middle; }}
.{c} thead th {{ border-block-start: 0; font-size: 14px; font-weight: 600; }}
.{c} tbody th {{ font-weight: 500; text-align: start; white-space: nowrap; }}
.{c} th:first-child {{ position: sticky; inset-inline-start: 0; z-index: 1; background: var(--bg, #ffffff); }}
.{c} td svg {{ display: inline-block; vertical-align: middle; }}
.{c}__yes {{ color: var(--accent, #2f62e8); }}
.{c}__no {{ color: var(--muted, #666e7b); }}
.{c}__sr {{ {_HIDE} }}
@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__yes, .{c}__no {{ color: CanvasText; }} }}''',
    note="Every feature against every plan, under the cards. A real table with a caption and row and column headers, so a screen reader says “Audit log, Team, Not included”. The feature column sticks while the table scrolls sideways on a phone; the scrolling box is a named, focusable region.",
)]

c = "price-summary"
PATTERNS.append(dict(
    id="summary",
    name="Plan summary",
    family="Pattern",
    tags=["billing", "settings", "current", "renewal"],
    html=f'''<div class="{c}">
  <p class="{c}__eyebrow">Your plan</p>
  <h3 class="{c}__title">Team, billed yearly</h3>
  <dl class="{c}__facts">
    <div><dt>Price</dt><dd>$20 per user per month</dd></div>
    <div><dt>Seats</dt><dd>8 of 10 used</dd></div>
    <div><dt>Next bill</dt><dd>$2,400 on 14 January 2027</dd></div>
  </dl>
  <div class="{c}__actions"><a class="{c}__btn {c}__btn--primary" href="#plans">Change plan</a><a class="{c}__btn" href="#seats">Manage seats</a></div>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 360px; max-width: 100%; padding: calc(18px * var(--_k)) calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__eyebrow {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }}
.{c}__title {{ margin: 2px 0 12px; font-size: 18px; font-weight: 600; line-height: 24px; }}
.{c}__facts {{ display: grid; gap: 8px; margin: 0 0 16px; }}
.{c}__facts > div {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px 16px; padding-block-end: 8px; border-block-end: 1px solid var(--line, #e5e7eb); }}
.{c}__facts dt {{ color: var(--muted, #666e7b); }}
.{c}__facts dd {{ margin: 0; font-weight: 500; font-variant-numeric: tabular-nums; }}
.{c}__actions {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.{c}__btn {{ display: inline-flex; align-items: center; min-height: calc(36px * var(--_k)); padding: 0 calc(14px * var(--_k)); box-sizing: border-box; border: 1px solid var(--muted, #666e7b); border-radius: 8px; color: var(--fg, #111318); font-weight: 600; text-decoration: none; transition: background-color .15s; }}
.{c}__btn:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__btn:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }}
.{c}__btn--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}
.{c}__btn--primary:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{c}__btn--primary:active {{ background: color-mix(in srgb, var(--accent, #2f62e8) 76%, var(--fg, #111318)); }}
.{c}__btn:focus-visible {{ {_RING} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__btn {{ border-color: ButtonText; }} }}''',
    note="The current plan on a billing settings page: plan and cycle, price, seats used and the next bill with its date and amount, so a renewal is never a surprise. Two links lead to the plan cards and to seat management.",
))

c = "price-tiers"
PATTERNS.append(dict(
    id="tiers",
    name="Usage tiers",
    family="Pattern",
    tags=["usage", "metered", "tiers", "volume"],
    html=f'''<div class="{c}">
  <h3 class="{c}__title">Build minutes</h3>
  <p class="{c}__lead">Each month, priced by how many you use. Each tier's price applies only to the minutes in that tier.</p>
  <dl class="{c}__list">
    <div class="{c}__row"><dt>First 2,000 minutes</dt><dd>Included</dd></div>
    <div class="{c}__row"><dt>2,001 to 10,000</dt><dd>$0.008 per minute</dd></div>
    <div class="{c}__row"><dt>Over 10,000</dt><dd>$0.006 per minute</dd></div>
  </dl>
  <a class="{c}__link" href="#estimate">Estimate your monthly bill</a>
</div>''',
    css=f'''.{c} {{ box-sizing: border-box; width: 380px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.{c}__lead {{ margin: 0 0 12px; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__list {{ margin: 0 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; overflow: hidden; }}
.{c}__row {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 2px 16px; padding: 10px 14px; }}
.{c}__row + .{c}__row {{ border-block-start: 1px solid var(--line, #e5e7eb); }}
.{c}__row:first-child {{ background: var(--bg-2, #f4f5f7); }}
.{c}__row dt {{ font-weight: 500; }}
.{c}__row dd {{ margin: 0; font-variant-numeric: tabular-nums; }}
.{c}__row:first-child dd {{ color: var(--success, #067647); font-weight: 600; }}
.{c}__link {{ display: inline-flex; align-items: center; min-height: 24px; color: var(--accent, #2f62e8); font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}
.{c}__link:hover {{ text-decoration-thickness: 2px; }}
.{c}__link:active {{ color: var(--fg, #111318); }}
.{c}__link:focus-visible {{ {_RING} border-radius: 2px; }}
@media (forced-colors: active) {{ .{c}__list {{ border-color: CanvasText; }} }}''',
    note="Usage-based pricing as a short list of tiers, each a term and its price, with the included amount first and named in words. Say whether a tier's price covers only the units in it (graduated, as here) or every unit once you pass it.",
))

c = "price-addons"
PATTERNS.append(dict(
    id="addons",
    name="Add-ons",
    family="Pattern",
    tags=["add-ons", "extras", "checkbox", "upsell"],
    html=f'''<fieldset class="{c}">
  <legend class="{c}__legend">Add-ons</legend>
  <p class="{c}__hint">Nothing is added unless you tick it. Billed monthly with your plan.</p>
  <label class="{c}__item"><input class="{c}__check" type="checkbox" name="addon" value="storage"><span class="{c}__name">Extra storage, 100 GB</span><span class="{c}__cost">$10 per month</span></label>
  <label class="{c}__item"><input class="{c}__check" type="checkbox" name="addon" value="support"><span class="{c}__name">Phone support</span><span class="{c}__cost">$8 per user per month</span></label>
  <label class="{c}__item"><input class="{c}__check" type="checkbox" name="addon" value="retention"><span class="{c}__name">Audit log kept for 1 year</span><span class="{c}__cost">$4 per user per month</span></label>
</fieldset>''',
    css=f'''.{c} {{ display: grid; gap: 8px; box-sizing: border-box; width: 400px; max-width: 100%; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__legend {{ float: inline-start; width: 100%; margin: 0; padding: 0; font-size: 15px; font-weight: 600; }}
.{c}__hint {{ margin: 0 0 4px; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__item {{ display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: 4px 12px; min-height: 48px; padding: 8px 14px; box-sizing: border-box; border: 1px solid var(--muted, #666e7b); border-radius: 10px; cursor: pointer; transition: background-color .15s, border-color .15s; }}
.{c}__item:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__item:active {{ background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #ffffff)); }}
.{c}__item:has(.{c}__check:checked) {{ border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #ffffff)); }}
.{c}__check {{ width: 18px; height: 18px; margin: 0; accent-color: var(--accent, #2f62e8); }}
.{c}__check:focus-visible {{ {_RING} }}
.{c}__name {{ font-weight: 500; }}
.{c}__cost {{ color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; text-align: end; }}
.{c}__item:has(.{c}__check:checked) .{c}__cost {{ color: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg, #ffffff)); }}
.{c}__item:has(.{c}__check:disabled) {{ cursor: not-allowed; opacity: .55; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__item {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__item {{ border-color: CanvasText; }} .{c}__item:has(.{c}__check:checked) {{ border: 3px solid Highlight; }} }}''',
    note="Optional extras as plain checkboxes, every one unticked: nothing costs money unless people choose it. Each row is one label, so the whole row is the target, and the price sits beside the name in the same words as the plan's.",
))
del c

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
