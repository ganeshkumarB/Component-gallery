"""Import mappers, covered end to end: one anatomy, six looks, three sizes, every step from a read file to imported rows
and the edge cases real files hit. Rendered by render() here and, in the browser, by src/assets/js/render-mapper.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="mapper-{look}[ --s|--l]" data-ug="mapper" data-csv="Full name,Mail,…" aria-labelledby [dir] [data-state]>
            <h3 __title id>Import people</h3>
            <div __map>
              <div __heads aria-hidden="true"><span>In team.csv</span><span>Goes into</span></div>
              <ul __list>
                <li __row data-is="ok|none|bad"><span __col><b __name>Mail</b> <span __sample>aiko@studio.co</span></span>
                  <span __line aria-hidden="true"></span>
                  <label __pick><span __sr>Mail goes into</span><select __in><option value="">Don’t import</option>
                    <option value="email" data-type="email" data-need data-like="mail|e-mail">Email</option>…</select></label>
                  <span __is>2 to fix</span></li>
              </ul>
            </div>
            [<div __bad role="group" aria-label="Rows to fix"><ul __fixes>
               <li __fix data-row="4" data-field="email"><span __where>Row 4</span> <input __in aria-invalid="true" …>
                 <button __skip>Skip row</button><p __why id>Not a full address.</p></li></ul></div>]
            [<div __end><b>8 people added</b>…</div>]
            <div __foot><p __count role="status">6 ready, 2 to fix</p> [<progress __bar>] [<button __undo>] <button __go>Import 6 people</button></div>
          </section>
What a field accepts is on its own <option>: data-type (email, date, number, choice), data-options, data-need for one that
must be there, data-like for the other names it goes by. The words come from the page, so nothing is in the script.
"""
import importlib.util as _fu
from pathlib import Path as _FP

_fs = _fu.spec_from_file_location("_flat", _FP(__file__).with_name("_flat.py"))
_flat = _fu.module_from_spec(_fs)
_fs.loader.exec_module(_flat)
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="plain", name="Plain", family="Classic", rules=[
        ".{c} { padding: calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 18px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__bad { margin-block-start: calc(16px * var(--_k)); padding: calc(14px * var(--_k)); border-radius: 12px; background: color-mix(in srgb, var(--_wrong) 7%, var(--bg, #ffffff)); }"],
     note="The reference mapper: a column and an example on the left, its field on the right, the problems below."),
    dict(id="lines", name="Lines", family="Editorial", rules=[
        ".{c}__title { font-size: calc(26px * var(--_fk)); line-height: 32px; letter-spacing: -.02em; }  .{c}__list { gap: 0; border-block-start: 1px solid var(--fg, #111318); }  .{c}__row { padding-block: calc(11px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); }",
        ".{c}__line { display: none; }  .{c}__row, .{c}__heads { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) 76px; }  .{c}__pick .{c}__in { border-color: transparent; background: none; }",
        ".{c}__pick .{c}__in:hover { border-color: var(--_edge); }",
        ".{c}__bad { margin-block-start: calc(20px * var(--_k)); padding-inline-start: 16px; border-inline-start: 2px solid var(--_wrong); }"],
     note="Thin rules and a large title, no boxes. For a page of its own, where the file is the whole task."),
    dict(id="pairs", name="Pairs", family="Soft", rules=[
        ".{c} { padding: calc(18px * var(--_k)); border-radius: 24px; background: var(--bg-2, #f4f5f7); }  .{c}__heads { padding-inline: 16px 12px; }",
        ".{c}__row { padding: calc(9px * var(--_k)) 12px calc(9px * var(--_k)) 16px; border-radius: 16px; background: var(--bg, #ffffff); }  .{c}__pick .{c}__in { border-color: transparent; background: var(--bg-2, #f4f5f7); }",
        ".{c}__pick .{c}__in:hover { background: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); }",
        ".{c}__row[data-is=\"none\"] { background: none; }  .{c}__bad { margin-block-start: 8px; padding: calc(14px * var(--_k)); border-radius: 14px; background: var(--bg, #ffffff); }"],
     note="Each pair is one white card; a column left out sinks into the ground. Friendly, for a first import."),
    dict(id="night", name="Night", family="Dark", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a9abb4; --_edge: #7d8190; --_paper: #17181c; --_field: #22242b; --_run: #8fb0ff; --_good: #75e0a7; --_wrong: #fda29b; --_go: #f4f4f5; --_goink: #17181c; color-scheme: dark; padding: calc(24px * var(--_k)); border-radius: 20px; background: #17181c; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08); }",
        ".{c}__in { border-color: #3a3d47; }  .{c}__bad { margin-block-start: calc(16px * var(--_k)); padding: calc(14px * var(--_k)); border-radius: 12px; background: #22242b; }  .{c}__bad .{c}__in { background: #17181c; }"],
     note="Always dark. For developer tools and consoles."),
    dict(id="wires", name="Wires", family="Line", rules=[
        # a wire runs from the column to its field: solid when joined, dashed and loose when it is left out
        ".{c}__row { grid-template-columns: minmax(0, 1fr) minmax(28px, .5fr) minmax(0, 1fr) 88px; gap: 0 10px; }  .{c}__heads { grid-template-columns: minmax(0, 1fr) minmax(28px, .5fr) minmax(0, 1fr) 88px; gap: 0 10px; }  .{c}__heads span:last-child { grid-column: 3; }",
        ".{c}__line { width: 100%; height: 9px; border: 0; transform: none; background: radial-gradient(circle at 4.5px 50%, var(--_run) 4px, transparent 4.5px), radial-gradient(circle at calc(100% - 4.5px) 50%, var(--_run) 4px, transparent 4.5px), linear-gradient(var(--_run), var(--_run)) 50% / 100% 2px no-repeat; }",
        ".{c}__row[data-is=\"none\"] .{c}__line { background: radial-gradient(circle at 4.5px 50%, var(--_edge) 4px, transparent 4.5px), repeating-linear-gradient(90deg, var(--_edge) 0 4px, transparent 4px 9px) 0 50% / 55% 1.5px no-repeat; }  .{c}__row[data-is=\"bad\"] .{c}__line { --_run: var(--_wrong); }",
        ".{c}__pick .{c}__in { border-radius: 999px; }  .{c}__bad { margin-block-start: calc(18px * var(--_k)); padding-block-start: calc(16px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }"],
     note="A wire joins each column to its field and hangs loose when it is left out. The match is seen before it is read."),
    dict(id="sheet", name="Sheet", family="Tabular", rules=[
        ".{c} { --_h: calc(40px * var(--_k)); }  .{c}__map, .{c}__fixes { border: 1px solid var(--line, #e5e7eb); border-radius: 14px; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); overflow: hidden; }  .{c}__heads { margin: 0; padding: 10px 14px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__heads, .{c}__row { grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr) 108px; gap: 0; }  .{c}__line { display: none; }  .{c}__list { gap: 0; }  .{c}__row { border-block-start: 1px solid var(--line, #e5e7eb); }  .{c}__col { display: flex; gap: 10px; align-items: baseline; padding-inline: 14px; }  .{c}__name { flex: none; max-width: 60%; }  .{c}__sample { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: calc(12px * var(--_fk)); }",
        ".{c}__pick { border-inline: 1px solid var(--line, #e5e7eb); }  .{c}__pick .{c}__in { border-color: transparent; border-radius: 0; background: none; }  .{c}__pick .{c}__in:focus-visible { outline-offset: -2px; }  .{c}__is { padding-inline: 12px; }",
        ".{c}__pick .{c}__in:hover { border-color: transparent; background: var(--bg-2, #f4f5f7); }",
        ".{c}__bad { margin-block-start: 12px; }  .{c}__fix { padding: 8px 12px; }  .{c}__fix + .{c}__fix { border-block-start: 1px solid var(--line, #e5e7eb); }"],
     note="Dense, with the lines of a table. For files with thirty columns and people who import every week."),
]
FAMILIES = ["Classic", "Editorial", "Soft", "Dark", "Line", "Tabular"]


def look_css(L):
    c = f"mapper-{L['id']}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_edge: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--bg, #ffffff)); --_paper: var(--bg, #ffffff); --_field: var(--bg, #ffffff); --_run: var(--accent, #2f62e8); --_good: var(--success, #067647); --_wrong: var(--danger, #b42318); --_go: var(--accent, #2f62e8); --_goink: var(--on-accent, #ffffff); --_h: calc(40px * var(--_k)); "
        f"container-type: inline-size; box-sizing: border-box; width: 100%; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; text-align: start; }}",
        f".{c}__title {{ margin: 0 0 calc(18px * var(--_k)); font-size: calc(18px * var(--_fk)); font-weight: 650; line-height: 26px; letter-spacing: -.015em; overflow-wrap: anywhere; }}",
        f".{c}__heads, .{c}__row {{ display: grid; grid-template-columns: minmax(0, 1fr) 20px minmax(0, 1fr) 88px; align-items: center; gap: 0 12px; }}  .{c}__heads {{ margin-block-end: 8px; color: var(--_muted); font-size: calc(13px * var(--_fk)); font-weight: 500; }}  .{c}__heads span:last-child {{ grid-column: -3; }}",
        f".{c}__list, .{c}__fixes {{ display: grid; gap: calc(10px * var(--_k)); margin: 0; padding: 0; list-style: none; }}",
        f".{c}__col {{ display: grid; min-width: 0; }}  .{c}__name, .{c}__sample {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}  .{c}__name {{ font-weight: 600; }}  .{c}__sample {{ color: var(--_muted); font-size: calc(13px * var(--_fk)); line-height: 18px; }}",
        f".{c}__line {{ box-sizing: border-box; justify-self: center; width: 7px; height: 7px; border: solid var(--_muted); border-width: 1.5px 1.5px 0 0; transform: rotate(45deg); }}  .{c}[dir=\"rtl\"] .{c}__line {{ transform: rotate(-135deg); }}  .{c}__row[data-is=\"none\"] .{c}__line {{ opacity: .35; }}",
        f".{c}__pick {{ position: relative; display: block; min-width: 0; }}  .{c}__pick::after {{ content: \"\"; position: absolute; inset-block-start: calc(50% - 5px); inset-inline-end: 14px; width: 6px; height: 6px; border: solid var(--_muted); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); pointer-events: none; }}",
        f".{c}__in {{ box-sizing: border-box; display: block; width: 100%; min-width: 0; height: var(--_h); margin: 0; padding: 0 12px; border: 1px solid var(--_edge); border-radius: 10px; background: var(--_field); color: var(--_fg); font: inherit; text-overflow: ellipsis; transition: border-color .15s, background-color .15s; }}  .{c}__pick .{c}__in {{ padding-inline-end: 30px; appearance: none; cursor: pointer; }}  .{c}__in option {{ background: var(--_paper); color: var(--_fg); }}",
        f".{c}__in:hover {{ border-color: var(--_fg); }}",
        f".{c}__in:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 1px; }}",
        f".{c}__in[aria-invalid=\"true\"] {{ border-color: var(--_wrong); }}  .{c}__row[data-is=\"none\"] .{c}__in {{ color: var(--_muted); }}",
        f".{c}__is {{ color: var(--_muted); font-size: calc(13px * var(--_fk)); line-height: 18px; }}  .{c}__row[data-is=\"ok\"] .{c}__is {{ color: var(--_good); }}  .{c}__row[data-is=\"bad\"] .{c}__is {{ color: var(--_wrong); font-weight: 500; }}",
        # the match reads as a soft pill; Lines keeps its plain words
        *([] if L["id"] == "lines" else [f".{c}__row:is([data-is=\"ok\"], [data-is=\"bad\"]) .{c}__is {{ --_st: var(--_good); justify-self: start; padding: 2px 10px; border-radius: 999px; background: color-mix(in srgb, var(--_st) 12%, var(--_paper)); color: color-mix(in srgb, var(--_st) 80%, var(--_fg)); font-size: calc(12.5px * var(--_fk)); font-weight: 600; white-space: nowrap; }}  .{c} .{c}__row[data-is=\"bad\"] .{c}__is {{ --_st: var(--_wrong); }}"]),
        f".{c}__fix {{ display: grid; grid-template-columns: 56px minmax(0, 1fr) auto; align-items: center; gap: 4px 12px; }}  .{c}__where {{ font-variant-numeric: tabular-nums; }}  .{c}__why {{ grid-column: 2 / -1; margin: 0; color: var(--_wrong); font-size: calc(13px * var(--_fk)); line-height: 18px; }}  .{c}__more {{ margin: 8px 0 0; color: var(--_muted); }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-block-start: calc(22px * var(--_k)); }}  .{c}__count {{ flex: 1 1 140px; margin: 0; color: var(--_muted); font-variant-numeric: tabular-nums; }}  .{c}__count--bad {{ color: var(--_wrong); font-weight: 500; }}",
        f".{c}__btn {{ box-sizing: border-box; min-height: var(--_h); padding: 0 16px; border: 1px solid transparent; border-radius: 10px; background: none; color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s, transform .15s; }}  .{c}__btn[hidden] {{ display: none; }}  .{c}__skip, .{c}__undo {{ padding-inline: 12px; }}  .{c}__go {{ background: var(--_go); color: var(--_goink); font-variant-numeric: tabular-nums; }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--_fg) 8%, transparent); }}",
        f".{c}__go:hover {{ background: color-mix(in srgb, var(--_go) 88%, var(--_fg)); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 2px; }}",
        f".{c}__btn:active {{ transform: translateY(1px); }}",
        # native progress, drawn the same everywhere
        f".{c}__bar {{ flex: 1 0 100%; order: -1; appearance: none; width: 100%; height: 6px; border: 0; border-radius: 3px; overflow: hidden; background: color-mix(in srgb, var(--_fg) 12%, transparent); }}  .{c}__bar::-webkit-progress-bar {{ background: none; }}  .{c}__bar::-webkit-progress-value {{ border-radius: 3px; background: var(--_run); transition: inline-size .25s; }}  .{c}__bar::-moz-progress-bar {{ border-radius: 3px; background: var(--_run); }}",
        f".{c}__end {{ display: grid; gap: 4px; padding-block: calc(20px * var(--_k)); }}  .{c}__end b {{ font-size: calc(24px * var(--_fk)); font-weight: 650; line-height: 30px; letter-spacing: -.02em; }}  .{c}__end span {{ color: var(--_muted); }}",
        f".{c}__bone {{ display: block; height: 12px; border-radius: 6px; background: color-mix(in srgb, var(--_fg) 9%, transparent); }}  .{c}[data-state=\"importing\"] .{c}__in {{ border-color: transparent; background: none; color: var(--_muted); opacity: 1; pointer-events: none; }}  .{c}[data-state=\"importing\"] .{c}__pick::after {{ display: none; }}",
        f".{c}--s {{ --_k: calc(.86 * var(--density, 1)); --_fk: .93; }}  .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # a phone: the column and its state on one line, the field under them
        f"@container (max-width: 459px) {{ .{c} .{c}__heads {{ display: none; }} .{c} .{c}__row {{ grid-template-columns: minmax(0, 1fr) auto; gap: 6px 12px; padding-block: 8px; }} .{c}__line {{ display: none; }} .{c} .{c}__pick {{ grid-column: 1 / -1; grid-row: 2; border: 0; }} .{c}__pick .{c}__in, .{c}__fix .{c}__in, .{c}__btn {{ min-height: 44px; }} "
        f".{c}__fix {{ grid-template-columns: minmax(0, 1fr) auto; }} .{c}__where {{ grid-column: 1; }} .{c}__skip {{ grid-column: 2; grid-row: 1; }} .{c}__fix .{c}__in {{ grid-column: 1 / -1; }} .{c}__why {{ grid-column: 1 / -1; }} .{c}__go {{ flex: 1 0 100%; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__in, .{c}__btn {{ transition: none; transform: none; }} .{c}__bar::-webkit-progress-value {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__in, .{c}__btn {{ border: 1px solid ButtonText; }} .{c}__is {{ border: 1px solid CanvasText; }} .{c}__in[aria-invalid=\"true\"] {{ outline: 2px dashed CanvasText; }} .{c}__in:focus-visible, .{c}__btn:focus-visible {{ outline: 2px solid Highlight; }} .{c}__bad {{ border: 1px solid CanvasText; }} .{c}__bar {{ border: 1px solid CanvasText; }} .{c}__bar::-webkit-progress-value {{ background: Highlight; forced-color-adjust: none; }} .{c}__line {{ border-color: CanvasText; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
_f = lambda k, t, type="", need=False, like="", options="": dict(k=k, t=t, type=type, need=need, like=like, options=options)
_FIELDS = [_f("name", "Name", need=True, like="full name|person"), _f("email", "Email", "email", True, "mail|e-mail"), _f("team", "Team", "choice", like="department|group", options="Design|Sales|Support"), _f("start", "Start date", "date", like="joined|started")]
_CSV = "\n".join(["Full name,Mail,Department,Joined,Shoe size", "Aiko Tanaka,aiko@studio.example,Design,2024-03-04,38", "Mateo Ruiz,mateo@studio.example,Sales,2023-11-20,43", "Priya Nair,priya@studio.example,Design,2022-06-01,37", "Jonas Weber,jonas@studio.example,Support,2025-01-13,44",
                  "Amara Okafor,amara@studio.example,Sales,2021-09-06,39", "Hana Mori,hana@studio.example,Support,2024-08-19,36"])
_BADCSV = _CSV.replace("mateo@studio.example", "mateo@studio").replace("2025-01-13", "13 Janury")
_c = lambda n, sample, f, is_="ok", said="": dict(n=n, sample=sample, f=f, is_=is_, said=said)
_COLS = [_c("Full name", "Aiko Tanaka", "name", said="Matched"), _c("Mail", "aiko@studio.example", "email", said="Matched"), _c("Department", "Design", "team", said="Matched"), _c("Joined", "2024-03-04", "start", said="Matched"), _c("Shoe size", "38", "", "none", "Left out")]

BASE = dict(
    title="Import people", csv=_CSV, cols=_COLS, fields=_FIELDS, bad=[], more="", state="",
    w_file="In team.csv", w_to="Goes into", w_none="Don’t import", w_into="{} goes into", w_fix="Rows to fix", w_row="Row {}", w_skip="Skip row", w_undo="Undo", w_value="{}, row {}",
    count="6 people are ready", count_bad=False, go="Import 6 people", undo_on=False, progress=0, end_title="", end_text="", title_on=True, heads_on=True, sample_on=True,
)


def render(look, m, uid="mapper"):
    """HTML for one import in one state. m is BASE updated with the size, the columns, the bad rows, the words and the parts."""
    m = {**BASE, **m}
    e = lambda s: _h.escape(str(s)).replace("\n", "&#10;")
    c = f"mapper-{look['id']}"
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', 'data-ug="mapper"', f'data-csv="{e(m["csv"])}"', f'aria-labelledby="{uid}-title"' if m["title_on"] else f'aria-label="{e(m["title"])}"']
    if m["state"]:
        attrs.append(f'data-state="{m["state"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<section {" ".join(attrs)}>']
    if m["title_on"]:
        out.append(f'  <h3 class="{c}__title" id="{uid}-title">{e(m["title"])}</h3>')
    if m["end_title"]:
        out.append(f'  <div class="{c}__end"><b>{e(m["end_title"])}</b>' + (f' <span>{e(m["end_text"])}</span>' if m["end_text"] else "") + "</div>")
    else:
        out.append(f'  <div class="{c}__map">')
        if m["heads_on"]:
            out.append(f'    <div class="{c}__heads" aria-hidden="true"><span>{e(m["w_file"])}</span><span>{e(m["w_to"])}</span></div>')
        out.append(f'    <ul class="{c}__list">')
        for x in m["cols"]:
            if m["state"] == "reading":
                out.append(f'      <li class="{c}__row" aria-hidden="true"><span class="{c}__col"><span class="{c}__bone" style="width: 55%; margin-block: 14px"></span></span> <span class="{c}__line"></span> <span class="{c}__bone"></span></li>')
                continue
            opts = f'<option value="">{e(m["w_none"])}</option>'
            for f in m["fields"]:
                more = (f' data-type="{f["type"]}"' if f["type"] else "") + (" data-need" if f["need"] else "") + (f' data-like="{e(f["like"])}"' if f["like"] else "") + (f' data-options="{e(f["options"])}"' if f["options"] else "")
                opts += f'<option value="{f["k"]}"{more}{" selected" if f["k"] == x["f"] else ""}>{e(f["t"])}</option>'
            sample = f' <span class="{c}__sample">{e(x["sample"])}</span>' if m["sample_on"] else ""
            out += [f'      <li class="{c}__row" data-is="{x["is_"]}">',
                    f'        <span class="{c}__col"><b class="{c}__name">{e(x["n"])}</b>{sample}</span>',
                    f'        <span class="{c}__line" aria-hidden="true"></span>',
                    f'        <label class="{c}__pick"><span class="{c}__sr">{e(m["w_into"].replace("{}", x["n"]))}</span><select class="{c}__in">{opts}</select></label>',
                    f'        <span class="{c}__is">{e(x["said"])}</span>', "      </li>"]
        out += ["    </ul>", "  </div>"]
        if m["bad"]:
            out += [f'  <div class="{c}__bad" role="group" aria-label="{e(m["w_fix"])}">', f'    <ul class="{c}__fixes">']
            for i, b in enumerate(m["bad"]):
                f = next(y for y in m["fields"] if y["k"] == b["f"])
                name = m["w_value"].replace("{}", f["t"], 1).replace("{}", str(b["row"]), 1)
                skip = m["w_skip"] + ", " + str(b["row"])
                out += [f'      <li class="{c}__fix" data-row="{b["row"]}" data-field="{b["f"]}"><span class="{c}__where">{e(m["w_row"].replace("{}", str(b["row"])))}</span>',
                        f'        <input class="{c}__in" type="text" value="{e(b["v"])}" autocomplete="off" aria-label="{e(name)}" aria-invalid="true" aria-describedby="{uid}-why{i}">',
                        f'        <button class="{c}__btn {c}__skip" type="button" aria-label="{e(skip)}">{e(m["w_skip"])}</button>',
                        f'        <p class="{c}__why" id="{uid}-why{i}">{e(b["why"])}</p></li>']
            out.append("    </ul>")
            if m["more"]:
                out.append(f'    <p class="{c}__more">{e(m["more"])}</p>')
            out.append("  </div>")
    bar = f'<progress class="{c}__bar" value="{m["progress"]}" max="100" aria-label="{e(m["title"])}"></progress>' if m["progress"] else ""
    undo = f' <button class="{c}__btn {c}__undo" type="button">{e(m["w_undo"])}</button>' if m["undo_on"] else ""
    go = f' <button class="{c}__btn {c}__go" type="button">{e(m["go"])}</button>' if m["go"] else ""
    out += [f'  <div class="{c}__foot">{bar}<p class="{c}__count{f" {c}__count--bad" if m["count_bad"] else ""}" role="status">{e(m["count"])}</p>{undo}{go}</div>', "</section>"]
    return "\n".join(out)


def named(html):
    """The import has a name, every list and field says what it is for, and every button says what it does."""
    controls = _re.findall(r"<(?:input|progress) [^>]*>", html)
    buttons = _re.findall(r"<button ([^>]*)>(.*?)</button>", html)
    return (_re.search(r'<section [^>]*aria-label(?:ledby)?="[^"]+"', html) is not None and all('aria-label="' in x for x in controls)
            and html.count("<select") == len(_re.findall(r'<label [^>]*><span class="[^"]*__sr">[^<]+</span><select', html))
            and all(t.strip() or 'aria-label="' in a for a, t in buttons))


REQUIRED_CSS = ("__in", "__pick", "__row", '__row[data-is="none"]', '__row[data-is="bad"]', "__sample", "__fix", "__why", "__count", "__bar", "__end", "__bone", "__go", ":hover", "focus-visible", ":active", 'aria-invalid="true"',
                "--s ", "--l ", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
_two = lambda: [{**x, **y} for x, y in zip(_COLS, ({}, dict(is_="bad", said="1 to fix"), {}, dict(is_="bad", said="1 to fix"), {}))]
_BAD = [dict(row=3, f="email", v="mateo@studio", why="Not a full address."), dict(row=5, f="start", v="13 Janury", why="Write it as 2025-01-31.")]
_NEED = [_COLS[0], {**_COLS[1], "n": "Contact", "f": "", "is_": "none", "said": "Left out"}] + _COLS[2:]
_NEEDCSV = _CSV.replace("Mail,", "Contact,", 1)
_FIX = dict(csv=_BADCSV, cols=_two(), bad=_BAD, count="4 ready, 2 to fix", go="Import 4 people")
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="reading", name="Reading", m=dict(state="reading", count="Reading team.csv…", go="")),
    dict(id="fix", name="Rows to fix", m=dict(_FIX)),
    dict(id="need", name="A field is missing", m=dict(csv=_NEEDCSV, cols=_NEED, count="Choose the column for Email", count_bad=True, go="Import")),
    dict(id="skipped", name="Row skipped", m=dict(_FIX, cols=[_COLS[0], _COLS[1], _COLS[2], _two()[3], _COLS[4]], bad=_BAD[1:], count="4 ready, 1 to fix, 1 skipped", undo_on=True)),
    dict(id="importing", name="Importing", m=dict(state="importing", progress=50, count="3 of 6 people", go="")),
    dict(id="done", name="Done", m=dict(end_title="6 people added", end_text="They can sign in from today.", count="", go="View people", undo_on=True)),
    dict(id="failed", name="Failed", m=dict(count="Stopped after 3. The rest are still here.", count_bad=True, go="Import the other 3")),
]
PARITY_STATES = ("default", "reading", "fix", "need", "importing", "done")

CONTENT = [
    dict(id="long", name="Long column names", m=dict(title="Import people from the old system, September to December", w_file="In people_export_final_v3.csv", csv="Primary contact e-mail address (work)\naiko.tanaka-watanabe@northern-harbour.example",
         cols=[_c("Primary contact e-mail address (work)", "aiko.tanaka-watanabe@northern-harbour.example", "email", said="Matched"), _c("Employee full legal name", "Aiko Tanaka-Watanabe", "name", said="Matched"), _c("Department / cost centre / region", "Design", "team", said="Matched"), _c("(no name)", "", "", "none", "Empty")], count="1,204 people are ready", go="Import 1,204 people")),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Personen importieren", w_file="In team.csv", w_to="Wird importiert als", w_none="Nicht importieren", w_into="{} importieren als", w_fix="Fehlerhafte Zeilen", w_row="Zeile {}", w_skip="Zeile überspringen", w_undo="Rückgängig", count="6 Personen können importiert werden", go="6 Personen importieren",
         fields=[{**_FIELDS[0], "t": "Vollständiger Name"}, {**_FIELDS[1], "t": "E-Mail-Adresse"}, {**_FIELDS[2], "t": "Abteilung", "options": "Gestaltung|Vertrieb|Support"}, {**_FIELDS[3], "t": "Startdatum"}], csv="Name,Mail\nAiko Tanaka,aiko@studio.example", cols=[_c("Name", "Aiko Tanaka", "name", said="Zugeordnet"), _c("Mail", "aiko@studio.example", "email", said="Zugeordnet")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="استيراد الأشخاص", w_file="في الملف", w_to="ينتقل إلى", w_none="لا تستورد", w_into="{} ينتقل إلى", w_fix="صفوف للتصحيح", w_row="الصف {}", w_skip="تخطي الصف", w_undo="تراجع", count="6 أشخاص جاهزون", go="استيراد 6 أشخاص",
         fields=[{**_FIELDS[0], "t": "الاسم"}, {**_FIELDS[1], "t": "البريد"}, {**_FIELDS[2], "t": "الفريق", "options": "التصميم|المبيعات|الدعم"}, {**_FIELDS[3], "t": "تاريخ البدء"}], csv="الاسم,البريد\nأيكو تاناكا,aiko@studio.example", cols=[_c("الاسم", "أيكو تاناكا", "name", said="مطابق"), _c("البريد", "aiko@studio.example", "email", said="مطابق")])),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]
PARTS = [
    dict(id="title", name="Title", m=dict(title_on=True), off=dict(title_on=False), on=True),
    dict(id="heads", name="Column heads", m=dict(heads_on=True), off=dict(heads_on=False), on=True),
    dict(id="sample", name="Example values", m=dict(sample_on=True), off=dict(sample_on=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="mapper.js", parts=["*"], required=True,
          note="Without the script every column has a real select and the button is a button. Reading the file, checking the rows and counting them need",
          facts="reads a CSV file, matches its columns to your fields by name, checks every row, lets people fix or skip the bad ones, and fires a ug:import event with clean rows")
LOCKED = ("The match", "each column beside its field, with one real value from the file")
WIDTH_LABEL = "Panel width"
ANATOMY_DEMO = dict(_FIX)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__name": "left", "__sample": "left", "__pick": "top", "__is": "right", "__fix": "left", "__go": "right"}
ANATOMY_PICK = {"__name": 0, "__sample": 1, "__pick": 0, "__is": 1, "__fix": 0}
FORCE_FIRST = ("__row", "__in", ":first-child")   # hover and focus are shown on the first column


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-mapper.js composes the same way; tools/check.py compares the two."""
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
    """What render-mapper.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ST = {s["id"]: s["m"] for s in STATES}
_E = lambda id, title, why, rule, *ms, **kw: dict(id=id, title=title, why=why, rule=rule, ms=list(ms), **{"wide": True, **kw})
EDGES = [
    _E("guess", "Matched by name", "“Mail” and “Department” aren’t your words.", "Match on the names people use, and show the guess so it can be changed.", {}),
    _E("unknown", "A column you don’t need", "Shoe size has no place to go.", "Leave it out and say so. Never drop it silently.", {}),
    _E("need", "A field you must have", "Nothing in the file is called Email.", "Name the field that is missing. The button stays on and takes people to it.", _ST["need"]),
    _E("twice", "Two columns, one field", "Work mail and home mail both look like Email.", "One column for each field. Choosing it again moves it, and the other is left out.", dict(csv="Work mail,Home mail,Full name\naiko@studio.example,aiko@home.example,Aiko Tanaka", cols=[_COLS[1] | dict(n="Work mail"), _c("Home mail", "aiko@home.example", "", "none", "Left out"), _COLS[0]], count="1 person is ready", go="Import 1 person")),
    _E("fix", "A few bad rows", "Two mistakes send people back to the spreadsheet.", "Fix them here. The good rows don’t wait.", _ST["fix"]),
    _E("many-bad", "Hundreds of bad rows", "Nobody fixes 240 rows by hand.", "Show the first few and offer the rest as a file.", dict(_FIX, more="and 238 more", count="964 ready, 240 to fix", go="Import 964 people")),
    _E("skip", "Skip a row", "One row isn’t worth fixing.", "Leave it out, keep count of it, and offer Undo.", _ST["skipped"]),
    _E("dates", "Which date is it?", "04/03 is March in one country and April in another.", "Accept one clear order. Ask when it can be read two ways.", dict(csv=_CSV.replace("2024-03-04", "04/03/2024", 1), cols=_COLS[:3] + [{**_COLS[3], "sample": "04/03/2024", "is_": "bad", "said": "1 to fix"}], bad=[dict(row=2, f="start", v="04/03/2024", why="March or April? Write it as 2024-03-04.")], count="5 ready, 1 to fix", go="Import 5 people")),
    _E("choice", "A value you don’t have", "“Desgin” isn’t one of your teams.", "Say which ones there are.", dict(csv=_CSV.replace("example,Design,", "example,Desgin,", 1), cols=_COLS[:2] + [{**_COLS[2], "sample": "Desgin", "is_": "bad", "said": "1 to fix"}] + _COLS[3:], bad=[dict(row=2, f="team", v="Desgin", why="Choose Design, Sales or Support.")], count="5 ready, 1 to fix", go="Import 5 people")),
    _E("empty-file", "An empty file", "The right name, and nothing inside.", "Say what is wrong with the file and what to do.", dict(csv="", cols=[], count="team.csv has no rows. Choose another file.", count_bad=True, go="")),
    _E("reading", "Reading a big file", "Two seconds of nothing looks broken.", "Hold the places of the columns and name the file.", _ST["reading"]),
    _E("importing", "While it runs", "People close the tab, or press again.", "Show how far it is. The button goes, so it can’t run twice.", _ST["importing"]),
    _E("failed", "It stops halfway", "Did it add three, none or all of them?", "Say how many are in. Carry on from there, never from the start.", _ST["failed"]),
    _E("undo", "The wrong file", "Six people from the wrong company.", "One Undo takes out exactly what came in.", _ST["done"]),
    _E("keyboard", "Keyboard", "Thirty columns, one after another.", "Each column is one Tab stop. A fixed row hands the focus to the next one.", {}),
    _E("announce", "Said out loud", "Rows turn red without a sound.", "The count is a status line. It is read once, after each change.", _ST["fix"]),
    _E("long-text", "Long names and values", "Exports have headings like sentences.", "One line each, cut at the end. The example is under the name.", dict(CONTENT[0]["m"])),
    _E("translation", "30% longer when translated", "“Don’t import” becomes “Nicht importieren”.", "The list is as wide as its half and cuts at the end.", dict(CONTENT[1]["m"])),
    _E("rtl", "Right to left", "The file is on the right, your fields on the left.", "Set dir. The arrow turns with it.", dict(CONTENT[2]["m"])),
    _E("narrow", "On a phone", "Two halves don’t fit at 320px.", "The column first, its field under it. Everything is 44px tall.", dict(_FIX, width="narrow"), wide=False),
    _E("forced-colors", "High contrast", "Red and green disappear.", "The words say it: Matched, Left out, 1 to fix.", _ST["fix"]),
]

SPEC = dict(
    use=["Bringing in people, products or contacts from a spreadsheet.",
         "Moving from another tool, where the columns have other names.",
         "Any upload where some of the rows may be wrong."],
    avoid=[("Only sending a file", "an upload"),
           ("A few rows typed by hand", "a data grid"),
           ("A file that always has the same columns", "an upload, then a check"),
           ("Keeping two systems in step", "a connection in settings")],
    anatomy=[("Column", "__name", "Required", "Its name, as it is in the file."),
             ("Example", "__sample", "Optional", "One real value, so a strange name can be understood."),
             ("Field", "__pick", "Required", "Where it goes, or Don’t import."),
             ("Match", "__is", "Required", "Matched, left out, or how many rows to fix."),
             ("Row to fix", "__fix", "Optional", "The value, what is wrong with it, and Skip."),
             ("Import", "__go", "Required", "Says how many rows come in.")],
    keys=[("Tab", "Each column’s field, then the rows to fix, then Import."),
          ("↑ ↓", "Change the field."),
          ("Enter", "In a row to fix: checks it and moves to the next."),
          ("Enter / Space", "Import, Skip row, Undo.")],
    sr=[("A column", "“Mail goes into, Email, pop-up button.”"),
        ("A row to fix", "“Email, row 3, invalid. Not a full address.”"),
        ("After a fix", "“5 ready, 1 to fix.”"),
        ("While it runs", "The number of rows, not every percent.")],
    responsive=[("Wide", "The file on one side, your fields on the other."),
                ("Under 460px", "Each column stands above its field."),
                ("Touch", "Fields and buttons are 44px tall on a phone."),
                ("Many columns", "The list grows with the page. Nothing scrolls inside."),
                ("Zoom 200%", "Stacks. Nothing is cut.")],
    dos=[(dict(sample_on=False), "Don’t show only the names.",
          {}, "Do show a real value from the file."),
         (dict(_FIX, bad=[], count="Import failed: 2 errors", count_bad=True, go="Import"), "Don’t refuse the whole file.",
          dict(_FIX), "Do take the good rows and fix the rest."),
         (dict(go="Submit", count=""), "Don’t leave people guessing.",
          {}, "Do say how many will come in.")],
)
