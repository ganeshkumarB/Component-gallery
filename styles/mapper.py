"""Import mappers, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_mapper_model.py; tools/build.py renders them into the complete component page. STYLES keeps one import per look
(for counts and styles.css) plus the patterns below: the steps around it, each with its own drawing."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_mapper_model", _P(__file__).with_name("_mapper_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="mapper",
    name="Import mappers",
    short="Import mapper",
    prefix="mapper",
    blurb="Match the columns of a file to your fields, fix the bad rows, and bring in the rest.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "import", "csv", "spreadsheet", "columns", "mapping", "upload"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
_BOX = "box-sizing: border-box; width: 100%; padding: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); color: var(--fg, #111318); font-size: 14px; line-height: 20px;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_EDGE = "color-mix(in srgb, var(--muted, #666e7b) 70%, var(--bg, #ffffff))"
_PICK = ("appearance: none; box-sizing: border-box; min-height: 40px; margin: 0; padding: 0 30px 0 12px; border: 1px solid " + _EDGE + "; border-radius: 10px; background: linear-gradient(45deg, transparent 50%, var(--muted, #666e7b) 50%) calc(100% - 17px) 52% / 5px 5px no-repeat, linear-gradient(135deg, var(--muted, #666e7b) 50%, transparent 50%) calc(100% - 12px) 52% / 5px 5px no-repeat, var(--bg, #ffffff); "
         "color: inherit; font: inherit; cursor: pointer; transition: border-color .15s;")

# 1. The match made on the table itself: a list on top of each column
c = "mapper-preview"
_HEADS = [("Full name", 1), ("Mail", 2), ("Department", 3), ("Shoe size", 0)]
_TO = ["Don’t import", "Name", "Email", "Team"]
_ROWS = [("Aiko Tanaka", "aiko@studio.example", "Design", "38"), ("Mateo Ruiz", "mateo@studio.example", "Sales", "43"), ("Priya Nair", "priya@studio.example", "Design", "37")]
_id = lambda n: f"{c}-" + n.split()[0].lower()
_sel = lambda n, i: f'<select class="{c}__in" aria-labelledby="{_id(n)}">' + "".join(f'<option{" selected" if j == i else ""}>{t}</option>' for j, t in enumerate(_TO)) + "</select>"
PATTERNS = [dict(
    id="preview", name="Match on the table", family="Pattern", wide=True, tags=["pattern", "preview", "table", "columns"],
    html=f'''<div class="{c}" role="region" aria-label="First rows of team.csv" tabindex="0">
  <table class="{c}__table">
    <thead>
      <tr>{"".join(f'<td class="{c}__to{f" {c}__off" if not i else ""}">{_sel(n, i)}</td>' for n, i in _HEADS)}</tr>
      <tr>{"".join(f'<th class="{c}__th{f" {c}__off" if not i else ""}" id="{_id(n)}" scope="col">{n}</th>' for n, i in _HEADS)}</tr>
    </thead>
    <tbody>
''' + "\n".join("      <tr>" + "".join(f'<td class="{c}__td{f" {c}__off" if not _HEADS[j][1] else ""}">{v}</td>' for j, v in enumerate(r)) + "</tr>" for r in _ROWS) + f'''
    </tbody>
  </table>
</div>''',
    css="\n".join([
        f".{c} {{ {_BOX} padding: 0; overflow-x: auto; }}  .{c}:focus-visible {{ {_RING} }}",
        f".{c}__table {{ width: 100%; min-width: 520px; border-collapse: collapse; }}  .{c}__to {{ padding: 16px 8px 8px; }}  .{c}__th, .{c}__td {{ padding: 10px 16px; border-block-start: 1px solid var(--line, #e5e7eb); text-align: start; white-space: nowrap; }}  .{c}__to:first-child {{ padding-inline-start: 16px; }}  .{c}__to:last-child {{ padding-inline-end: 16px; }}",
        f".{c}__th {{ border: 0; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}  .{c}__td:first-child, .{c}__th:first-child {{ padding-inline-start: 26px; }}",
        # a column left out fades, all the way down
        f".{c}__td.{c}__off {{ color: var(--muted, #666e7b); text-decoration: line-through; }}  .{c}__off {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__in {{ {_PICK} width: 100%; min-width: 124px; font-weight: 600; }}  .{c}__off .{c}__in {{ border-style: dashed; color: var(--muted, #666e7b); font-weight: 400; }}",
        f".{c}__in:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__in:focus-visible {{ {_RING} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__in {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__in {{ border: 1px solid ButtonText; }} .{c}__off .{c}__in {{ border-style: dashed; }} }}",
    ]),
    note="The first rows of the file, with a list above each column. A column left out is struck through to the bottom.")]

# 2. Someone who is already there: two versions, chosen line by line
c = "mapper-merge"
_BOTH = [("Team", "Design", "Product design", 1), ("City", "Porto", "Lisbon", 1), ("Role", "Designer", "Lead designer", 0)]
def _merge(k, a, b, on):
    pick = lambda v, src, yes: f'<label class="{c}__opt"><input class="{c}__radio" type="radio" name="{k.lower()}" aria-label="{k}: {v}, {src}"{" checked" if yes else ""}><span class="{c}__val">{v}</span></label>'
    return f'    <div class="{c}__row" role="radiogroup" aria-label="{k}"><span class="{c}__key">{k}</span>{pick(a, "here now", not on)}{pick(b, "from the file", on)}</div>'
PATTERNS.append(dict(
    id="merge", name="Already here", family="Pattern", wide=True, tags=["pattern", "duplicate", "merge", "conflict", "compare"],
    html=f'''<form class="{c}" aria-label="Aiko Tanaka is already here">
  <h3 class="{c}__title">Aiko Tanaka is already here</h3>
  <div class="{c}__rows">
    <div class="{c}__row {c}__heads" aria-hidden="true"><span></span><span>Here now</span><span>In the file</span></div>
''' + "\n".join(_merge(*x) for x in _BOTH) + f'''
  </div>
  <div class="{c}__foot"><button class="{c}__btn" type="button">Skip</button><button class="{c}__btn {c}__go" type="submit">Merge</button></div>
</form>''',
    css="\n".join([
        f".{c} {{ {_BOX} max-width: 520px; margin-inline: auto; }}  .{c}__title {{ margin: 0 0 18px; font-size: 18px; font-weight: 650; line-height: 26px; letter-spacing: -.015em; }}  .{c}__rows {{ display: grid; gap: 8px; }}",
        f".{c}__row {{ display: grid; grid-template-columns: 52px minmax(0, 1fr) minmax(0, 1fr); align-items: center; gap: 6px; }}  .{c}__heads {{ padding-inline-start: 12px; color: var(--muted, #666e7b); font-size: 13px; }}  .{c}__key {{ color: var(--muted, #666e7b); }}",
        # the version kept is the one filled in
        f".{c}__opt {{ position: relative; display: flex; align-items: center; min-height: 44px; box-sizing: border-box; padding: 8px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, border-color .15s; }}  .{c}__radio {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}",
        f".{c}__opt:hover {{ border-color: {_EDGE}; }}",
        f".{c}__opt:has(:checked) {{ border-color: var(--fg, #111318); box-shadow: inset 0 0 0 1px var(--fg, #111318); color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__opt:has(:focus-visible) {{ {_RING} }}",
        f".{c}__foot {{ display: flex; justify-content: end; gap: 8px; margin-block-start: 18px; }}  .{c}__btn {{ min-height: 40px; padding: 0 18px; border: 0; border-radius: 10px; background: none; color: inherit; font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s; }}  .{c}__go {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }}  .{c}__go:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}",
        f".{c}__btn:focus-visible {{ {_RING} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__opt, .{c}__btn {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__opt:has(:checked) {{ outline: 2px solid Highlight; }} .{c}__btn {{ border: 1px solid ButtonText; }} }}",
    ]),
    note="Two versions of one person, chosen line by line. Nothing is overwritten without being seen."))

# 3. Afterwards: what came in, in one bar
c = "mapper-result"
_SUM = [("Added", 208, "a"), ("Updated", 35, "b"), ("Skipped", 5, "c")]
PATTERNS.append(dict(
    id="result", name="What came in", family="Pattern", wide=True, tags=["pattern", "summary", "result", "report", "done"],
    html=f'''<section class="{c}" aria-labelledby="{c}-title">
  <h3 class="{c}__title" id="{c}-title">243 people came in</h3>
  <div class="{c}__bar" aria-hidden="true">{"".join(f'<span class="{c}__part {c}__part--{k}" style="flex: {n}"></span>' for _, n, k in _SUM)}</div>
  <dl class="{c}__list">{"".join(f'<div class="{c}__item"><dt class="{c}__key"><i class="{c}__dot {c}__part--{k}"></i>{t}</dt><dd class="{c}__num">{n}</dd></div>' for t, n, k in _SUM)}</dl>
  <a class="{c}__link" href="#">Download the 5 skipped rows</a>
</section>''',
    css="\n".join([
        f".{c} {{ {_BOX} max-width: 480px; margin-inline: auto; }}  .{c}__title {{ margin: 0; font-size: 28px; font-weight: 650; line-height: 34px; letter-spacing: -.025em; }}",
        f".{c}__bar {{ display: flex; gap: 3px; height: 14px; margin-block: 20px; }}  .{c}__part {{ min-width: 8px; border-radius: 4px; }}  .{c}__part--a {{ background: var(--accent, #2f62e8); }}  .{c}__part--b {{ background: color-mix(in srgb, var(--accent, #2f62e8) 42%, var(--bg, #ffffff)); }}  .{c}__part--c {{ background: {_EDGE}; }}",
        f".{c}__list {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 0; }}  .{c}__item {{ display: grid; gap: 2px; }}  .{c}__key {{ display: flex; align-items: center; gap: 7px; color: var(--muted, #666e7b); font-size: 13px; }}  .{c}__dot {{ width: 8px; height: 8px; border-radius: 50%; }}  .{c}__num {{ margin: 0; font-size: 22px; font-weight: 650; line-height: 30px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}",
        f".{c}__link {{ display: inline-flex; align-items: center; min-height: 36px; margin-block-start: 14px; border-radius: 6px; color: inherit; font-weight: 500; text-underline-offset: 3px; }}",
        f".{c}__link:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__link:focus-visible {{ {_RING} }}",
        f"@media (forced-colors: active) {{ .{c}__part, .{c}__dot {{ forced-color-adjust: none; }} .{c}__part--a {{ background: Highlight; }} .{c}__part--b, .{c}__part--c {{ background: CanvasText; }} }}",
    ]),
    note="What was added, updated and skipped in one bar. The skipped rows can be taken away as a file and tried again."))
STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
