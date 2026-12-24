"""Feature comparison tables, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_compare_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: a real <table> with a caption, column and row headers; the highlighted column and the phone's plan switcher
are :has(). Every plan, product and price in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_compare_model", _P(__file__).with_name("_compare_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="compare",
    name="Comparison tables",
    short="Comparison",
    prefix="cmp",
    blurb="Plans or products compared feature by feature in a real table: a recommended column, the plan you're on, feature groups, footnotes, and one plan at a time on a phone.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "compare", "comparison", "table", "plans", "features"],
         html=MODEL.render(L, dict(rec="team"), f"cmp-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_YES, _NO = MODEL.svg("yes"), MODEL.svg("no")


def _td(c, v):
    """A value cell: text as it is, or an icon with the words a screen reader gets."""
    if v is True:
        return f'<td class="{c}__yes">{_YES}<span class="{c}__sr">Included</span></td>'
    if v is False:
        return f'<td class="{c}__no">{_NO}<span class="{c}__sr">Not included</span></td>'
    return f"<td>{v}</td>"


def _tr(c, name, vals, cls=""):
    return f'<tr{cls}><th scope="row">{name}</th>' + "".join(_td(c, v) for v in vals) + "</tr>"


def _head(c, names):
    return (f'<thead><tr><th scope="col"><span class="{c}__sr">Feature</span></th>'
            + "".join(f'<th scope="col">{n}</th>' for n in names) + "</tr></thead>")


# ------------------------------------------------------------------ 1. Differences only
c = "cmp-diff"
_DIFF = [("Projects", ["3", "Unlimited", "Unlimited"], False),
         ("Storage", ["5 GB", "100 GB", "1 TB"], False),
         ("Two-step sign-in", [True, True, True], True),
         ("Guests", [False, "Up to 5", "Unlimited"], False),
         ("Mobile apps", [True, True, True], True),
         ("Audit log", [False, False, True], False)]
DIFF = dict(
    id="diff", name="Differences only", family="Pattern", wide=True,
    tags=["differences", "filter", "checkbox", "plans", "table"],
    html=f'''<div class="{c}">
  <div class="{c}__bar">
    <label class="{c}__only"><input class="{c}__box" type="checkbox"><span>Only show differences</span></label>
    <p class="{c}__said" role="status"><span class="{c}__all">Showing all 6 features.</span><span class="{c}__some">Showing the 4 features that differ.</span></p>
  </div>
  <div class="{c}__scroll" role="region" aria-label="Compare plans" tabindex="0">
    <table class="{c}__table">
      <caption class="{c}__sr">Compare plans</caption>
      {_head(c, ["Starter", "Team", "Business"])}
      <tbody>
''' + "\n".join("        " + _tr(c, n, v, f' class="{c}__same"' if same else "") for n, v, same in _DIFF) + '''
      </tbody>
    </table>
  </div>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); box-sizing: border-box; width: 640px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}
.{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0 16px; }}
.{c}__only {{ display: inline-flex; align-items: center; gap: 8px; min-height: 36px; font-weight: 500; cursor: pointer; }}
.{c}__box {{ flex: none; width: 18px; height: 18px; margin: 0; accent-color: var(--accent, #2f62e8); }}
.{c}__box:focus-visible {{ {_RING} }}
.{c}__said {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
/* the rows every plan shares are marked once in the markup; the checkbox hides them and swaps the sentence */
.{c}__some, .{c}:has(.{c}__box:checked) .{c}__all, .{c}:has(.{c}__box:checked) .{c}__same {{ display: none; }}
.{c}:has(.{c}__box:checked) .{c}__some {{ display: inline; }}
.{c}__scroll {{ position: relative; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); }}
.{c}__scroll:focus-visible {{ {_RING} }}
.{c}__table {{ table-layout: fixed; width: 100%; min-width: 440px; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }}
.{c} th, .{c} td {{ padding: calc(12px * var(--_k)) calc(16px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: center; overflow-wrap: break-word; }}
.{c} th:first-child {{ position: sticky; inset-inline-start: 0; width: 34%; background: var(--bg, #ffffff); font-weight: 500; text-align: start; }}
.{c} thead th {{ font-weight: 600; }}
.{c} tbody tr:last-child > * {{ border-block-end: 0; }}
.{c}__yes > svg {{ color: var(--accent, #2f62e8); vertical-align: middle; }}
.{c}__no {{ color: var(--muted, #666e7b); }}
.{c}__no > svg {{ vertical-align: middle; }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__only {{ min-height: 44px; }} }}
@media (forced-colors: active) {{ .{c}__scroll {{ border-color: CanvasText; }} .{c}__yes > svg {{ color: CanvasText; }} .{c}__box:focus-visible, .{c}__scroll:focus-visible {{ outline-color: Highlight; }} }}''',
    note="A checkbox hides the rows where every plan is the same, so only what separates the plans is left. No script: the shared rows are marked in the markup, :has() hides them, and a status line says how many features are showing. The last row should be one that differs, so the table keeps its closing edge.",
)

# ------------------------------------------------------------------ 2. Head to head
c = "cmp-versus"
_VS = [("Hosting", "We run it for you", "You run it on your own servers"),
       ("Updates", "Automatic, every week", "Manual, when you choose"),
       ("Data location", "EU or US region", "Wherever you host it"),
       ("Single sign-on", "Included", "Included"),
       ("Support", "Email, next working day", "Email and phone")]
VERSUS = dict(
    id="versus", name="Head to head", family="Pattern", wide=True,
    tags=["versus", "two products", "editions", "text", "table"],
    html=f'''<div class="{c}">
  <table class="{c}__table">
    <caption class="{c}__caption">Cloud or Self-hosted</caption>
    <thead><tr><th scope="col"><span class="{c}__sr">Feature</span></th>
      <th scope="col"><span class="{c}__name">Cloud</span> <span class="{c}__for">For teams with no one to run servers</span></th>
      <th scope="col"><span class="{c}__name">Self-hosted</span> <span class="{c}__for">For teams that must keep data in-house</span></th></tr></thead>
    <tbody>
''' + "\n".join(f'      <tr><th scope="row">{n}</th><td>{a}</td><td>{b}</td></tr>' for n, a, b in _VS) + f'''
    </tbody>
    <tfoot><tr><th scope="row"><span class="{c}__sr">Next step</span></th>
      <td><a class="{c}__cta" href="#cloud">Start with Cloud</a></td><td><a class="{c}__cta" href="#self-hosted">Get Self-hosted</a></td></tr></tfoot>
  </table>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; box-sizing: border-box; width: 640px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}
.{c}__table {{ table-layout: fixed; width: 100%; border-collapse: separate; border-spacing: 0; }}
.{c}__caption {{ padding-block-end: calc(12px * var(--_k)); font-size: 18px; font-weight: 600; line-height: 26px; text-align: start; }}
.{c} th, .{c} td {{ padding: calc(12px * var(--_k)) calc(16px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: start; vertical-align: top; overflow-wrap: break-word; }}
.{c} th:first-child {{ width: 24%; padding-inline-start: 0; color: var(--muted, #666e7b); font-weight: 500; }}
/* one rule between the two products, heavier under their names */
.{c} th:last-child, .{c} td:last-child {{ border-inline-start: 1px solid var(--line, #e5e7eb); }}
.{c} thead th {{ border-block-end: 2px solid var(--fg, #111318); }}
.{c} tfoot > tr > * {{ border-block-end: 0; }}
.{c}__name {{ display: block; font-size: 17px; font-weight: 700; line-height: 24px; }}
.{c}__for {{ display: block; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__cta {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; padding: 4px 14px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; color: inherit; font-weight: 600; text-align: center; text-decoration: none; transition: background-color .15s; }}
.{c}__cta:hover {{ background: color-mix(in srgb, var(--fg, #111318) 7%, transparent); }}
.{c}__cta:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@container (max-width: 460px) {{ .{c} th, .{c} td {{ padding-inline: 10px; font-size: 13px; }} .{c} th:first-child {{ width: 28%; }} }}
@media (pointer: coarse) {{ .{c}__cta {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__cta {{ transition: none; }} }}
@media (forced-colors: active) {{ .{c}__cta {{ border-color: ButtonText; }} .{c}__cta:focus-visible {{ outline-color: Highlight; }} }}''',
    note="Two editions of one product, compared in sentences, not ticks: the values sit at the start edge so they read down each column, with one rule between the two. Neither side is recommended. For a choice that depends on the buyer's setup, where a tick would hide the difference.",
)

# ------------------------------------------------------------------ 3. Long matrix, sticky header
c = "cmp-matrix"
_MX = [("Workspace", [("Projects", ["3", "Unlimited", "Unlimited", "Unlimited"]), ("Storage", ["5 GB", "100 GB", "1 TB", "5 TB"]),
                      ("Version history", ["7 days", "90 days", "1 year", "Unlimited"]), ("Templates", [True, True, True, True])]),
       ("Collaboration", [("Guests", [False, "Up to 5", "Unlimited", "Unlimited"]), ("Comments", [True, True, True, True]),
                          ("Shared libraries", [False, True, True, True]), ("Approvals", [False, False, True, True])]),
       ("Security", [("Two-step sign-in", [True, True, True, True]), ("Single sign-on", [False, False, True, True]),
                     ("Audit log", [False, False, True, True]), ("Data region", [False, False, False, True])])]
MATRIX = dict(
    id="matrix", name="Long matrix, sticky header", family="Pattern", wide=True,
    tags=["matrix", "sticky header", "sticky column", "groups", "long"],
    html=f'''<div class="{c}" role="region" aria-label="All features by plan" tabindex="0">
  <table class="{c}__table">
    <caption class="{c}__sr">All features by plan</caption>
    {_head(c, ["Starter", "Team", "Business", "Scale"])}
''' + "\n".join(f'    <tbody>\n      <tr class="{c}__band"><th scope="rowgroup">{g}</th></tr>\n'
                + "\n".join("      " + _tr(c, n, v) for n, v in rows) + "\n    </tbody>" for g, rows in _MX) + '''
  </table>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; width: 760px; max-width: 100%; max-block-size: 320px; overflow: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; text-align: start; }}
.{c}:focus-visible {{ {_RING} }}
.{c}__table {{ table-layout: fixed; width: 100%; min-width: 600px; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }}
.{c} th, .{c} td {{ padding: calc(9px * var(--_k)) calc(12px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: center; overflow-wrap: break-word; }}
/* the plan names stick to the top of the region and the feature names to its start edge; the corner does both */
.{c} thead th {{ position: sticky; inset-block-start: 0; z-index: 2; background: var(--bg, #ffffff); font-weight: 600; }}
.{c} th:first-child {{ position: sticky; inset-inline-start: 0; z-index: 1; width: 30%; background: var(--bg, #ffffff); font-weight: 500; text-align: start; }}
.{c} thead th:first-child {{ z-index: 3; }}
.{c}__band, .{c} .{c}__band > th {{ background: var(--bg-2, #f4f5f7); }}
.{c} .{c}__band > th {{ color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; }}
.{c} tbody:last-child > tr:last-child > * {{ border-block-end: 0; }}
.{c}__yes > svg {{ color: var(--accent, #2f62e8); vertical-align: middle; }}
.{c}__no {{ color: var(--muted, #666e7b); }}
.{c}__no > svg {{ vertical-align: middle; }}
.{c}__sr {{ {_HIDE} }}
@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__yes > svg {{ color: CanvasText; }} .{c}:focus-visible {{ outline-color: Highlight; }} }}''',
    note="Twelve features in three groups across four plans, in a region 320px tall. The plan names stay at the top and the feature names at the start edge, so any cell can be read wherever you have scrolled to. The region is focusable, so the arrow keys scroll it. A reference table: no prices, no buttons.",
)

# ------------------------------------------------------------------ 4. Upgrade comparison
c = "cmp-upgrade"
_UP = [("Projects", "3", "Unlimited"), ("Storage", "5 GB", "100 GB"), ("Guests", "Not included", "Up to 5"), ("Version history", "7 days", "90 days")]
UPGRADE = dict(
    id="upgrade", name="Upgrade comparison", family="Pattern",
    tags=["upgrade", "in-app", "compact", "current plan", "card"],
    html=f'''<div class="{c}">
  <table class="{c}__table">
    <caption class="{c}__caption">What changes on Team</caption>
    <thead><tr><th scope="col"><span class="{c}__sr">Feature</span></th><th scope="col">Starter <span class="{c}__tag">Current plan</span></th><th scope="col">Team <span class="{c}__tag">After upgrade</span></th></tr></thead>
    <tbody>
''' + "\n".join(f'      <tr><th scope="row">{n}</th><td>{a}</td><td>{b}</td></tr>' for n, a, b in _UP) + f'''
    </tbody>
  </table>
  <p class="{c}__cost">Team is $12 per user per month. With your 4 users, that's $48 per month.</p>
  <div class="{c}__actions"><button class="{c}__go" type="button">Upgrade to Team</button> <a class="{c}__all" href="#plans">Compare all plans</a></div>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(14px * var(--_k)); box-sizing: border-box; width: 400px; max-width: 100%; padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)); }}
.{c}__table {{ table-layout: fixed; width: 100%; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }}
.{c}__caption {{ padding-block-end: calc(6px * var(--_k)); font-size: 16px; font-weight: 600; line-height: 22px; text-align: start; }}
.{c} th, .{c} td {{ padding: calc(8px * var(--_k)) 0; padding-inline-end: 8px; border-block-end: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-weight: 400; text-align: start; vertical-align: top; overflow-wrap: break-word; }}
.{c} th:first-child {{ width: 38%; }}
/* the plan they would move to is the column in full ink; what they have now stays quiet */
.{c} th:last-child, .{c} td:last-child {{ padding-inline-end: 0; color: var(--fg, #111318); font-weight: 600; }}
.{c} thead th {{ font-weight: 600; }}
.{c} tbody tr:last-child > * {{ border-block-end: 0; }}
.{c}__tag {{ display: block; font-size: 12px; font-weight: 400; line-height: 16px; }}
.{c}__cost {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 16px; }}
.{c}__go {{ box-sizing: border-box; min-height: 36px; padding: 4px 16px; border: 1px solid var(--accent, #2f62e8); border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font-family: inherit; font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.{c}__go:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{c}__go:active {{ translate: 0 1px; }}
.{c}__all {{ display: inline-flex; align-items: center; min-height: 36px; border-radius: 2px; color: var(--fg, #111318); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}
.{c}__go:focus-visible, .{c}__all:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__go, .{c}__all {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__go {{ transition: none; }} .{c}__go:active {{ translate: none; }} }}
@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__go {{ border-color: ButtonText; }} .{c}__go:focus-visible, .{c}__all:focus-visible {{ outline-color: Highlight; }} }}''',
    note="A small card for inside a product: the plan they have beside the one on offer, with only the rows that change and the cost worked out for their team. One filled button, and a link to the full comparison for everything else. It fits a dialog or a settings panel at 320px.",
)

PATTERNS = [DIFF, VERSUS, MATRIX, UPGRADE]
STYLES = LOOK_STYLES + PATTERNS
