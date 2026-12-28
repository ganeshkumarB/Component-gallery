"""Rule builders, covered end to end: one anatomy, six looks, three sizes, every state a rule goes through and the edge
cases real automation settings hit. Rendered by render() here and, in the browser, by src/assets/js/render-rules.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <form class="rules-{look}[ --s|--l]" aria-label="Large expenses" data-ug="rules" data-ops-number="over:is over|…" [dir]>
            <h3 __title>Large expenses</h3>
            <div __part --if role="group" aria-label="When">
              <p __word>When <label __pick --join><span __sr>Match</span><select __in>all|any</select></label> …</p>
              <ul __list>
                <li __row><span __and>and</span>
                  <label __pick><span __sr>When</span><select __in __field><option value="amount" data-type="number" data-pre="£">Amount</option>…</select></label>
                  <label __pick><span __sr>How</span><select __in __op>…</select></label>
                  <span __val [data-pre]><input __in></span> <button __remove></button></li>
                [<li __row --nest><div __group role="group">…the same, one level down…</div></li>]
              </ul>
              <div __adds><button __add data-add="row">Condition</button> <button __add data-add="group">Group</button></div>
            </div>
            <div __part --then>…the same rows: what happens, and to whom…</div>
            <div __foot><p __count role="status">Matches 12 of 40 expenses</p> [<button __undo>Undo</button>]</div>
          </form>
Which operators and which control a field gets is read from its own <option>: data-type, data-options, data-pre. Every
choice is a real select or input, so without rules.js the rule can still be changed and posted; adding, removing and the
operators that follow the field need the script.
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
        ".{c}__part--then { margin-block-start: calc(22px * var(--_k)); padding-block-start: calc(20px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }"],
     note="The reference builder: one condition a line, When above, Then below. For any settings page."),
    dict(id="sentence", name="Sentence", family="Editorial", rules=[
        ".{c} { --_h: calc(36px * var(--_k)); font-size: calc(19px * var(--_fk)); line-height: 28px; }  .{c}__title { margin-block-end: calc(10px * var(--_k)); color: var(--_muted); font-size: calc(14px * var(--_fk)); font-weight: 500; }",
        # the controls are words of the sentence: underlined where they can be changed
        ".{c}__word { font-size: inherit; font-weight: 600; }  .{c}__row { display: flex; flex-wrap: wrap; gap: 0 8px; }  .{c}__and { min-width: 0; }  .{c}__and:empty { display: none; }",
        ".{c}__in { width: auto; max-width: 100%; padding-inline: 1px; border: 0; border-block-end: 2px solid color-mix(in srgb, var(--accent, #2f62e8) 45%, transparent); border-radius: 0; background: none; color: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); font-weight: 500; field-sizing: content; }  .{c}__in:hover { border-block-end-color: var(--accent, #2f62e8); }",
        ".{c}__pick .{c}__in { padding-inline-end: 18px; }  .{c}__pick::after { inset-inline-end: 4px; }  .{c}__val input.{c}__in { min-width: 3ch; }  .{c}__val[data-pre]::before { position: static; }  .{c}__val[data-pre] .{c}__in { padding-inline-start: 1px; }",
        ".{c}__part--then { margin-block-start: calc(12px * var(--_k)); }  .{c}__foot, .{c}__adds { font-size: calc(14px * var(--_fk)); line-height: 20px; }"],
     note="Reads like a sentence; every word that can change is underlined. The clearest for people who don’t think in fields."),
    dict(id="joined", name="Joined", family="Soft", rules=[
        ".{c}__group { --_muted: color-mix(in srgb, var(--muted, #666e7b) 65%, var(--_fg)); }",
        ".{c} { padding: calc(22px * var(--_k)); border-radius: 24px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__row:not(.{c}__row--nest) { gap: 0; padding: 3px; border-radius: 14px; background: var(--bg, #ffffff); }  .{c}__in { border-color: transparent; border-radius: 11px; background: none; }  .{c}__in:hover { border-color: transparent; background: var(--bg-2, #f4f5f7); }  .{c}__and { padding-inline-start: 10px; }",
        ".{c}__field { font-weight: 600; }  .{c}__group { background: color-mix(in srgb, var(--fg, #111318) 5%, transparent); border-radius: 16px; }  .{c}__part--join .{c}__in, .{c}__pick--join .{c}__in { background: var(--bg, #ffffff); }"],
     note="Each condition is one white bar, so field, operator and value read as one thing. Friendly and touchable."),
    dict(id="night", name="Night", family="Dark", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a9abb4; --_line: #3a3d47; --_edge: #7d8190; --_paper: #17181c; --_field: #22242b; --_run: #8fb0ff; --_bad: #fda29b; color-scheme: dark; padding: calc(24px * var(--_k)); border-radius: 20px; background: #17181c; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08); }",
        ".{c}__in { border-color: var(--_line); }  .{c}__part--then { margin-block-start: calc(16px * var(--_k)); }  .{c}__group { background: #1e2026; }"],
     note="Always dark. For consoles, monitoring and alert rules."),
    dict(id="branch", name="Branch", family="Line", rules=[
        # a line down the side holds what belongs together; its word sits on the line
        ".{c}__list { position: relative; padding-inline-start: 22px; }  .{c}__list::before { content: \"\"; position: absolute; inset-block: calc(var(--_h) / 2) calc(var(--_h) / 2); inset-inline-start: 7px; width: 12px; border: 1.5px solid var(--_edge); border-inline-end: 0; border-start-start-radius: 8px; border-end-start-radius: 8px; }",
        ".{c}__list:not(:has(> :nth-child(2)))::before { display: none; }  .{c}__row { grid-template-columns: minmax(0, 1fr) minmax(0, .8fr) minmax(0, 1fr) auto; }  .{c}__row--do { grid-template-columns: minmax(0, 1.8fr) minmax(0, 1fr) auto; }  .{c}__row--nest { grid-template-columns: minmax(0, 1fr); }  .{c} .{c}__row--do:not(:has(.{c}__remove)) { grid-template-columns: minmax(0, 1.8fr) minmax(0, 1fr); }  .{c}__in { border-color: transparent transparent var(--_edge); border-radius: 0; background: none; }  .{c}__in:hover { border-block-end-color: var(--fg, #111318); }",
        ".{c}__group { padding: 0; background: none; }  .{c}__and { display: none; }  .{c}__adds { padding-inline-start: 22px; }  .{c}__part--then { margin-block-start: calc(16px * var(--_k)); }"],
     note="No boxes: a bracket holds the conditions that belong together. The one to pick when groups go inside groups."),
    dict(id="blocks", name="Blocks", family="Bold", rules=[
        ".{c}__group { --_muted: color-mix(in srgb, var(--muted, #666e7b) 65%, var(--_fg)); }",
        ".{c}__part { padding: calc(20px * var(--_k)); border-radius: 20px; background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--bg, #ffffff)); }  .{c}__part--then { position: relative; margin-block-start: 28px; background: color-mix(in srgb, var(--success, #067647) 11%, var(--bg, #ffffff)); }",
        ".{c}__part--then::before { content: \"\"; position: absolute; inset-block-start: -28px; inset-inline-start: 34px; width: 3px; height: 28px; background: var(--_edge); }",
        ".{c}__word { font-size: calc(17px * var(--_fk)); font-weight: 700; }  .{c}__in { border-color: transparent; }  .{c}__in:hover { border-color: var(--_edge); }  .{c}__group { background: color-mix(in srgb, var(--accent, #2f62e8) 9%, transparent); }"],
     note="Two coloured blocks joined by a line: blue asks, green does. For a page where people build their first rule."),
]
FAMILIES = ["Classic", "Editorial", "Soft", "Dark", "Line", "Bold"]


def look_css(L):
    c = f"rules-{L['id']}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_edge: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--bg, #ffffff)); --_paper: var(--bg, #ffffff); --_field: var(--bg, #ffffff); --_run: var(--accent, #2f62e8); --_bad: var(--danger, #b42318); --_h: calc(40px * var(--_k)); "
        f"container-type: inline-size; box-sizing: border-box; width: 100%; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; text-align: start; }}",
        f".{c}__title {{ margin: 0 0 calc(18px * var(--_k)); font-size: calc(17px * var(--_fk)); font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__word {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-height: var(--_h); margin: 0 0 4px; font-weight: 600; }}  .{c}__rest {{ color: var(--_muted); font-weight: 400; }}",
        f".{c}__list {{ display: grid; gap: calc(8px * var(--_k)); margin: 0; padding: 0; list-style: none; }}  .{c}__list:empty {{ display: none; }}",
        f".{c}__row {{ display: grid; grid-template-columns: auto minmax(0, 1fr) minmax(0, .8fr) minmax(0, 1fr) auto; align-items: center; gap: 8px; }}  .{c}__row--do {{ grid-template-columns: auto minmax(0, 1.8fr) minmax(0, 1fr) auto; }}  .{c}__row--nest {{ grid-template-columns: auto minmax(0, 1fr); align-items: start; }}  .{c} .{c}__row--do:not(:has(.{c}__remove)) {{ grid-template-columns: auto minmax(0, 1.8fr) minmax(0, 1fr); }}",
        f".{c}__and {{ min-width: 26px; color: var(--_muted); }}  .{c}__row--nest > .{c}__and {{ padding-block-start: 22px; }}  .{c}__group {{ min-width: 0; padding: 8px 14px 14px; border-radius: 14px; background: color-mix(in srgb, var(--_fg) 4%, transparent); }}",
        f".{c}__pick, .{c}__val {{ position: relative; display: block; min-width: 0; }}  .{c}__val:empty {{ visibility: hidden; }}",
        f".{c}__in {{ box-sizing: border-box; display: block; width: 100%; min-width: 0; height: var(--_h); margin: 0; padding: 0 12px; border: 1px solid var(--_edge); border-radius: 10px; background: var(--_field); color: var(--_fg); font: inherit; text-overflow: ellipsis; transition: border-color .15s, background-color .15s; }}",
        f".{c}__in:hover {{ border-color: var(--_fg); }}",
        f".{c}__in:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 1px; }}",
        f".{c}__in[aria-invalid=\"true\"] {{ border-color: var(--_bad); background: color-mix(in srgb, var(--_bad) 7%, var(--_field)); }}  .{c}__in option {{ background: var(--_paper); color: var(--_fg); }}",
        f".{c}__pick .{c}__in {{ padding-inline-end: 28px; appearance: none; cursor: pointer; }}  .{c}__pick::after {{ content: \"\"; position: absolute; inset-block-start: calc(50% - 5px); inset-inline-end: 13px; width: 6px; height: 6px; border: solid var(--_muted); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); pointer-events: none; }}  .{c}__pick--join {{ flex: none; }}  .{c}__pick--join .{c}__in {{ width: auto; }}",
        # the unit stands in the field, in front of what is typed
        f".{c}__val[data-pre]::before {{ content: attr(data-pre); position: absolute; inset-block-start: calc(50% - 10px); inset-inline-start: 12px; color: var(--_muted); }}  .{c}__val[data-pre] .{c}__in {{ padding-inline-start: 26px; }}  .{c}__val[data-pre] {{ display: flex; align-items: center; }}",
        f".{c}__remove {{ position: relative; box-sizing: border-box; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 9px; background: none; color: var(--_muted); cursor: pointer; transition: background-color .15s, color .15s; }}  .{c}__remove::before, .{c}__remove::after {{ content: \"\"; position: absolute; inset-block-start: 17px; inset-inline-start: 11px; width: 14px; height: 1.5px; background: currentColor; transform: rotate(45deg); }}  .{c}__remove::after {{ transform: rotate(-45deg); }}",
        f".{c}__remove:hover {{ background: color-mix(in srgb, var(--_fg) 8%, transparent); color: var(--_fg); }}",
        f".{c}__adds {{ display: flex; flex-wrap: wrap; gap: 4px; margin-block-start: 6px; margin-inline-start: -6px; }}  .{c}__add, .{c}__undo {{ display: inline-flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 10px; border: 0; border-radius: 9px; background: none; color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__add:hover, .{c}__undo:hover {{ background: color-mix(in srgb, var(--_fg) 7%, transparent); }}",
        f".{c}__add::before {{ content: \"\"; width: 11px; height: 11px; background: linear-gradient(currentColor, currentColor) 50% / 100% 1.5px no-repeat, linear-gradient(currentColor, currentColor) 50% / 1.5px 100% no-repeat; }}",
        f".{c}__remove:focus-visible, .{c}__add:focus-visible, .{c}__undo:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 0; }}",
        f".{c}__remove:active, .{c}__add:active, .{c}__undo:active {{ transform: translateY(1px); }}",
        f".{c}__undo[hidden] {{ display: none; }}",
        f".{c}__why {{ grid-column: 2 / -1; flex-basis: 100%; margin: 0; color: var(--_bad); font-size: calc(13px * var(--_fk)); line-height: 18px; }}",
        f".{c}__foot {{ display: flex; align-items: center; gap: 12px; min-height: 36px; margin-block-start: calc(18px * var(--_k)); }}  .{c}__count {{ margin: 0; color: var(--_muted); font-variant-numeric: tabular-nums; }}  .{c}__count--bad {{ color: var(--_bad); font-weight: 500; }}",
        f".{c}--s {{ --_k: calc(.86 * var(--density, 1)); --_fk: .93; }}  .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    small = "" if L["id"] == "sentence" else (
        # a phone: the field and the cross on one line, how and what under it
        f".{c}__row:not(.{c}__row--nest) {{ grid-template-columns: minmax(0, .8fr) minmax(0, 1fr) auto; }} .{c} .{c}__row--do:not(:has(.{c}__remove)) {{ grid-template-columns: minmax(0, .8fr) minmax(0, 1fr); }} .{c}__row > .{c}__and {{ grid-column: 1 / -1; }} .{c}__row > .{c}__and:empty {{ display: none; }} .{c}__row:not(.{c}__row--nest) > .{c}__pick:nth-of-type(1) {{ grid-column: 1 / 3; }} .{c}__row .{c}__remove {{ grid-column: 3; grid-row: 1; }} "
        f"{f".{c}__row:has(> .{c}__and:not(:empty)) > .{c}__remove {{ grid-row: 2; }} " if L["id"] != "branch" else ""}.{c}__row--do .{c}__pick {{ grid-column: 1 / 3; }} .{c}__row--do .{c}__val {{ grid-column: 1 / 3; }} .{c}__row--nest {{ grid-template-columns: minmax(0, 1fr); }} .{c}__row--nest > .{c}__and {{ padding: 0; }} .{c}__why {{ grid-column: 1 / -1; }} ")
    lines += [
        f"@container (max-width: 479px) {{ {small}.{c}__in, .{c}__remove, .{c}__add {{ min-height: 44px; }} .{c}__remove {{ width: 44px; }} .{c}__remove::before, .{c}__remove::after {{ inset-block-start: 21px; inset-inline-start: 15px; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__in, .{c}__remove, .{c}__add, .{c}__undo {{ transition: none; transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__in {{ border: 1px solid ButtonText; }} .{c}__add, .{c}__remove, .{c}__undo {{ border: 1px solid ButtonText; }} .{c}__remove::before, .{c}__remove::after, .{c}__add::before {{ background: ButtonText; forced-color-adjust: none; }} .{c}__group {{ border: 1px solid CanvasText; }} .{c}__in[aria-invalid=\"true\"] {{ outline: 2px dashed CanvasText; }} .{c}__in:focus-visible {{ outline: 2px solid Highlight; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
_f = lambda k, t, type, options="", pre="": dict(k=k, t=t, type=type, options=options, pre=pre)
_FIELDS = [_f("amount", "Amount", "number", pre="£"), _f("team", "Team", "choice", "Design|Sales|Support"), _f("category", "Category", "choice", "Travel|Software|Meals"), _f("note", "Note", "text"), _f("date", "Date", "date")]
_OPS = dict(number="over:is over|under:is under|is:is", choice="is:is|not:is not", text="has:contains|hasnt:excludes|none!:is empty", date="after:is after|before:is before")
_DO = [_f("ask", "Ask for approval from", "choice", "Mateo Ruiz|Priya Nair|Jonas Weber"), _f("tell", "Send a note to", "choice", "Finance|Team lead"), _f("label", "Add the label", "text"), _f("pass", "Approve it", "")]
_r = lambda f, o, v: dict(f=f, o=o, v=v)
_A, _B = _r("amount", "over", "500"), _r("team", "is", "Design")

BASE = dict(
    title="Large expenses", join="all", rows=[_A, _B], do=[_r("ask", "", "Mateo Ruiz")], fields=_FIELDS, acts=_DO, ops=_OPS,
    w_when="When", w_then="Then", w_all="all", w_any="any", w_rest="of these are true", w_and="and", w_or="or", w_empty="Every expense.", add="Condition", add_group="Group", add_do="Action", remove="Remove", undo="Undo", w_match="Match", w_op="How", w_value="Value",
    count="Matches 5 of 40 expenses", bad="", why="", undo_on=False, title_on=True, group_on=True, count_on=True, deep=[],
)


def _ops(text):
    out = []
    for x in text.split("|"):
        k, t = x.split(":", 1)
        out.append((k.rstrip("!"), t, k.endswith("!")))
    return out


def render(look, m, uid="rules"):
    """HTML for one rule in one state. m is BASE updated with the size, the rows, the words, the state and the parts."""
    m = {**BASE, **m}
    e = _h.escape
    c = f"rules-{look['id']}"
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', f'aria-label="{e(m["title"])}"', 'data-ug="rules"'] + [f'data-ops-{e(k)}="{e(v)}"' for k, v in m["ops"].items()]
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')

    def opts(fields, now):
        out = ""
        for x in fields:
            more = (f' data-type="{e(x["type"])}"' if x["type"] else "") + (f' data-options="{e(x["options"])}"' if x["options"] else "") + (f' data-pre="{e(x["pre"])}"' if x["pre"] else "")
            out += f'<option value="{e(x["k"])}"{more}{" selected" if x["k"] == now else ""}>{e(x["t"])}</option>'
        return out

    def value(x, r, bad, noval=False):
        """The control for a value: a list, a number, a date or words."""
        if noval or not x["type"]:
            return f'<span class="{c}__val"></span>'
        name = f' aria-label="{e(m["w_value"])}: {e(x["t"])}"'
        wrong = f' aria-invalid="true" aria-describedby="{uid}-why"' if bad else ""
        if x["type"] == "choice":
            o = "".join(f'<option{" selected" if y == r["v"] else ""}>{e(y)}</option>' for y in x["options"].split("|"))
            return f'<span class="{c}__val"><label class="{c}__pick"><span class="{c}__sr">{e(m["w_value"])}: {e(x["t"])}</span><select class="{c}__in"{wrong}>{o}</select></label></span>'
        kind = ' type="date"' if x["type"] == "date" else ' type="text" inputmode="decimal"' if x["type"] == "number" else ' type="text"'
        pre = f' data-pre="{e(x["pre"])}"' if x["pre"] else ""
        return f'<span class="{c}__val"{pre}><input class="{c}__in"{kind} value="{e(r["v"])}" autocomplete="off"{name}{wrong}></span>'

    def cross(what):
        return f'<button class="{c}__remove" type="button" aria-label="{e(m["remove"])}: {e(what)}"></button>'

    def row(r, i, join, pad):
        word = "" if i == 0 else m["w_and"] if join == "all" else m["w_or"]
        x = next(y for y in m["fields"] if y["k"] == r["f"])
        bad = bool(r.get("bad"))
        o = _ops(m["ops"][x["type"]])
        ops = "".join(f'<option value="{e(k)}"{" selected" if k == r["o"] else ""}>{e(t)}</option>' for k, t, n in o)
        noval = any(n for k, t, n in o if k == r["o"])
        why = f'\n{pad}  <p class="{c}__why" id="{uid}-why">{e(m["why"])}</p>' if bad else ""
        return (f'{pad}<li class="{c}__row">\n{pad}  <span class="{c}__and">{e(word)}</span>\n'
                f'{pad}  <label class="{c}__pick"><span class="{c}__sr">{e(m["w_when"])}</span><select class="{c}__in {c}__field">{opts(m["fields"], r["f"])}</select></label>\n'
                f'{pad}  <label class="{c}__pick"><span class="{c}__sr">{e(m["w_op"])}</span><select class="{c}__in {c}__op">{ops}</select></label>\n'
                f'{pad}  {value(x, r, bad, noval)}\n{pad}  {cross(x["t"])}{why}\n{pad}</li>')

    def group(rows, join, pad, deep=False):
        """The word line, the conditions and what can be added; a group is the same thing inside a row."""
        out = []
        pick = (f'<label class="{c}__pick {c}__pick--join"><span class="{c}__sr">{e(m["w_match"])}</span><select class="{c}__in {c}__join"><option value="all"{" selected" if join == "all" else ""}>{e(m["w_all"])}</option>'
                f'<option value="any"{" selected" if join == "any" else ""}>{e(m["w_any"])}</option></select></label> <span class="{c}__rest">{e(m["w_rest"])}</span>')
        lead = "" if deep else e(m["w_when"]) + " "
        out.append(f'{pad}<p class="{c}__word">{lead}{pick}</p>' if rows else f'{pad}<p class="{c}__word">{lead}<span class="{c}__rest">{e(m["w_empty"])}</span></p>')
        out.append(f'{pad}<ul class="{c}__list">' + ("" if rows else "</ul>"))
        for i, r in enumerate(rows):
            if "rows" in r:
                word = "" if i == 0 else m["w_and"] if join == "all" else m["w_or"]
                out.append(f'{pad}  <li class="{c}__row {c}__row--nest">\n{pad}    <span class="{c}__and">{e(word)}</span>\n{pad}    <div class="{c}__group" role="group" aria-label="{e(m["add_group"])}">')
                out += group(r["rows"], r["join"], pad + "      ", True)
                out.append(f"{pad}    </div>\n{pad}  </li>")
            else:
                out.append(row(r, i, join, pad + "  "))
        if rows:
            out.append(f"{pad}</ul>")
        more = "" if deep or not m["group_on"] else f' <button class="{c}__add" type="button" data-add="group">{e(m["add_group"])}</button>'
        out.append(f'{pad}<div class="{c}__adds"><button class="{c}__add" type="button" data-add="row">{e(m["add"])}</button>{more}</div>')
        return out

    out = [f'<form {" ".join(attrs)}>']
    if m["title_on"]:
        out.append(f'  <h3 class="{c}__title">{e(m["title"])}</h3>')
    out.append(f'  <div class="{c}__part {c}__part--if" role="group" aria-label="{e(m["w_when"])}">')
    out += group(m["rows"], m["join"], "    ")
    out += ["  </div>", f'  <div class="{c}__part {c}__part--then" role="group" aria-label="{e(m["w_then"])}">', f'    <p class="{c}__word">{e(m["w_then"])}</p>', f'    <ul class="{c}__list">']
    for i, r in enumerate(m["do"]):
        x = next(y for y in m["acts"] if y["k"] == r["f"])
        gone = f' {cross(x["t"])}' if len(m["do"]) > 1 else ""
        out.append(f'      <li class="{c}__row {c}__row--do"><span class="{c}__and">{e(m["w_and"]) if i else ""}</span> <label class="{c}__pick"><span class="{c}__sr">{e(m["w_then"])}</span><select class="{c}__in {c}__field">{opts(m["acts"], r["f"])}</select></label> {value(x, r, False)}{gone}</li>')
    out += ["    </ul>", f'    <div class="{c}__adds"><button class="{c}__add" type="button" data-add="do">{e(m["add_do"])}</button></div>', "  </div>"]
    if m["count_on"] or m["bad"] or m["undo_on"]:
        cls = f" {c}__count--bad" if m["bad"] else ""
        undo = f' <button class="{c}__undo" type="button">{e(m["undo"])}</button>' if m["undo_on"] else ""
        out.append(f'  <div class="{c}__foot"><p class="{c}__count{cls}" role="status">{e(m["bad"] or m["count"])}</p>{undo}</div>')
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The rule has a name, every control says what it is for, and every button says what it does."""
    controls = _re.findall(r"<input [^>]*>", html)
    buttons = _re.findall(r"<button ([^>]*)>(.*?)</button>", html)
    return (_re.search(r'<form [^>]*aria-label="[^"]+"', html) is not None and all('aria-label="' in x for x in controls)
            and html.count("<select") == len(_re.findall(r'<label [^>]*><span class="[^"]*__sr">[^<]+</span><select', html))
            and all(t.strip() or 'aria-label="' in a for a, t in buttons))


REQUIRED_CSS = ("__in", "__pick", "__val", "__row", "__row--nest", "__group", "__and", "__add", "__remove", "__why", "__count", "__undo", ":hover", "focus-visible", ":active", 'aria-invalid="true"',
                "--s ", "--l ", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
_NEST = [_A, dict(join="any", rows=[_B, _r("category", "is", "Travel")])]
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="group", name="With a group", m=dict(rows=_NEST, count="Matches 9 of 40 expenses")),
    dict(id="empty", name="No conditions", m=dict(rows=[], count="Matches all 40 expenses")),
    dict(id="missing", name="Value missing", m=dict(rows=[{**_r("amount", "over", ""), "bad": True}, _B], why="Enter an amount.", bad="1 value is missing")),
    dict(id="removed", name="Removed", m=dict(rows=[_A], count="Condition removed", undo_on=True)),
    dict(id="checking", name="Checking", m=dict(count="Checking…")),
    dict(id="none", name="Matches nothing", m=dict(rows=[_r("amount", "over", "50000"), _B], count="Matches none of 40 expenses")),
]
PARITY_STATES = ("default", "group", "empty", "missing", "removed")

CONTENT = [
    dict(id="long", name="Many conditions", m=dict(title="Travel and software over the team’s monthly limit, except refunds", rows=[_A, dict(join="any", rows=[_r("category", "is", "Travel"), _r("category", "is", "Software"), _r("note", "has", "conference in Porto with the whole design team")]), _r("note", "hasnt", "refund")],
         do=[_r("ask", "", "Mateo Ruiz"), _r("label", "", "Over the limit")], count="Matches 7 of 40 expenses")),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Hohe Ausgaben", w_when="Wenn", w_then="Dann", w_all="alle", w_any="eine", w_rest="der Bedingungen zutreffen", w_and="und", w_or="oder", w_empty="Jede Ausgabe.", add="Bedingung hinzufügen", add_group="Gruppe hinzufügen", add_do="Aktion hinzufügen", remove="Entfernen", undo="Rückgängig", w_match="Übereinstimmung", w_op="Vergleich", w_value="Wert", count="Trifft auf 5 von 40 Ausgaben zu",
         fields=[{**_FIELDS[0], "t": "Betrag"}, {**_FIELDS[1], "t": "Abteilung", "options": "Gestaltung|Vertrieb"}, {**_FIELDS[2], "t": "Kategorie", "options": "Reisen|Software|Verpflegung"}, {**_FIELDS[3], "t": "Notiz"}, {**_FIELDS[4], "t": "Datum"}], rows=[_A, _r("team", "is", "Gestaltung")], ops=dict(number="over:ist höher als|under:ist niedriger als", choice="is:ist|not:ist nicht", text="has:enthält|hasnt:enthält nicht|none!:ist leer", date="after:ist nach|before:ist vor"), acts=[{**_DO[0], "t": "Genehmigung anfordern von"}])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="مصروفات كبيرة", w_when="عندما", w_then="إذن", w_all="كل", w_any="أي", w_rest="من هذه الشروط صحيحة", w_and="و", w_or="أو", w_empty="كل المصروفات.", add="شرط", add_group="مجموعة", add_do="إجراء", remove="إزالة", undo="تراجع", w_match="تطابق", w_op="كيف", w_value="قيمة", count="يطابق 5 من 40",
         fields=[{**_FIELDS[0], "t": "المبلغ"}, {**_FIELDS[1], "t": "الفريق", "options": "التصميم|المبيعات"}, {**_FIELDS[2], "t": "الفئة", "options": "السفر|البرامج|الوجبات"}, {**_FIELDS[3], "t": "ملاحظة"}, {**_FIELDS[4], "t": "التاريخ"}], rows=[_A, _r("team", "is", "التصميم")], ops=dict(number="over:أكبر من|under:أقل من", choice="is:هو|not:ليس", text="has:يحتوي على|hasnt:لا يحتوي على|none!:فارغ", date="after:بعد|before:قبل"), acts=[{**_DO[0], "t": "اطلب موافقة من", "options": "ماتيو رويز|بريا ناير"}], do=[_r("ask", "", "ماتيو رويز")])),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]
PARTS = [
    dict(id="title", name="Title", m=dict(title_on=True), off=dict(title_on=False), on=True),
    dict(id="groups", name="Groups", m=dict(group_on=True), off=dict(group_on=False), on=True),
    dict(id="count", name="What it matches", m=dict(count_on=True), off=dict(count_on=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="rules.js", parts=["*"], required=True,
          note="Without the script every choice is a real select or input and can still be changed. Adding, removing, groups, and the operators that follow the field need",
          facts="adds and removes conditions and groups, gives each field its own operators and control, checks the values, offers Undo, and fires a ug:rules event with the whole rule as data")
LOCKED = ("When and Then", "what is asked, and what happens")
WIDTH_LABEL = "Form width"
ANATOMY_DEMO = dict(rows=_NEST)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__join": "top", "__field": "left", "__val": "right", "__group": "right", "__add": "left", "__count": "left"}
ANATOMY_PICK = {"__join": 0, "__field": 0, "__val": 3, "__add": 1}
FORCE_FIRST = ("__pick", "__in", ":nth-child(2):where([data-ug] > :nth-child(2) li:first-child > *)")   # hover and focus are shown on the first field


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-rules.js composes the same way; tools/check.py compares the two."""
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
    """What render-rules.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ST = {s["id"]: s["m"] for s in STATES}
_E = lambda id, title, why, rule, *ms, **kw: dict(id=id, title=title, why=why, rule=rule, ms=list(ms), **{"wide": True, **kw})
EDGES = [
    _E("all-any", "All, or any?", "“And” and “or” mixed in one list can be read two ways.", "One word for the whole list: all or any. Mixing them needs a group.", {}, dict(join="any", count="Matches 21 of 40 expenses")),
    _E("groups", "A group inside", "Over £500, and either Design or Travel.", "One level is enough for nearly everyone. A group has its own all or any.", _ST["group"]),
    _E("field-change", "The field changes", "“Amount is over Design” makes no sense.", "Operators and value follow the field. Keep the value only if it still fits.", dict(rows=[_r("category", "is", "Travel"), _B], count="Matches 6 of 40 expenses")),
    _E("no-value", "Nothing to compare with", "“Is empty” needs no value, and an empty box looks like a mistake.", "Take the value away. Its place stays, so the row doesn’t jump.", dict(rows=[_r("note", "none", ""), _B], count="Matches 4 of 40 expenses")),
    _E("missing", "A value is missing", "The rule is saved half done and quietly never runs.", "Mark the field, say what goes in it, and count what is missing.", _ST["missing"]),
    _E("empty", "No conditions at all", "Take away the last one and the rule suddenly applies to everything.", "Say so in words: “Every expense”.", _ST["empty"]),
    _E("nothing", "It matches nothing", "£50,000 was typed for £500.", "Test it on real records while it is built, and show how many it catches.", _ST["none"]),
    _E("impossible", "Two that can’t both be true", "Over £500 and under £100.", "The count says none. Name the pair if your code can find it.", dict(rows=[_A, _r("amount", "under", "100")], count="Matches none: over £500 and under £100")),
    _E("removed", "Removed by mistake", "The cross sits beside the value.", "Remove at once and offer Undo. Focus goes to the next condition.", _ST["removed"]),
    _E("last-action", "The last action", "A rule that does nothing.", "The only action has no cross. It can be changed, not removed.", {}),
    _E("two-actions", "Two things happen", "Ask for approval, and also add a label.", "They happen from top to bottom.", dict(do=[_r("ask", "", "Mateo Ruiz"), _r("label", "", "Large")])),
    _E("gone", "Someone has left", "The rule asks a person who no longer works here.", "Keep the name, say what is wrong, and don’t switch to someone else silently.", dict(acts=[{**_DO[0], "options": "Hana Mori (left)|Mateo Ruiz|Priya Nair"}] + _DO[1:], do=[_r("ask", "", "Hana Mori (left)")], bad="Hana Mori has left. Choose someone else.")),
    _E("many", "Many conditions", "Long rules are hard to read.", "Every condition keeps one line. Split a rule when it no longer fits a screen.", dict(CONTENT[0]["m"])),
    _E("keyboard", "Keyboard", "A new condition appears and the focus stays on the button.", "Focus moves into the new row. The cross is a normal Tab stop.", {}),
    _E("announce", "Said out loud", "“Amount, is over, 500” are three controls in a row with no names.", "Each control has a name. The count is read when it settles, not on every key.", {}),
    _E("translation", "30% longer when translated", "Words stand in another order in other languages.", "Keep fields, operators and joining words as whole phrases, never glued together.", dict(CONTENT[1]["m"])),
    _E("rtl", "Right to left", "The condition is read from the right.", "Set dir. The order, the bracket and the cross follow.", dict(CONTENT[2]["m"])),
    _E("narrow", "On a phone", "Four controls don’t fit on a line at 320px.", "The field comes first, how and what under it. Everything is 44px tall.", dict(width="narrow"), wide=False),
    _E("forced-colors", "High contrast", "Tints that hold a group together disappear.", "Groups, fields and buttons get a real border.", _ST["group"]),
]

SPEC = dict(
    use=["Automation: when this is true, do that.",
         "Routing requests, tickets or approvals to the right people.",
         "Building an audience or an alert from several conditions."],
    avoid=[("Narrowing a list right now", "a filter bar"),
           ("One switch", "a toggle"),
           ("Who may do what", "a permission table"),
           ("Many steps with branches", "a flow chart")],
    anatomy=[("All or any", "__join", "Required", "How the conditions in this list belong together."),
             ("Field", "__field", "Required", "What is looked at. It decides the operators and the value."),
             ("Value", "__val", "Optional", "A list, a number, a date or words. Gone when there is nothing to compare."),
             ("Group", "__group", "Optional", "Conditions with an all or any of their own."),
             ("Add", "__add", "Required", "A new condition, with the focus in it."),
             ("Count", "__count", "Optional", "What the rule catches now. A status line.")],
    keys=[("Tab", "Field, how, value, remove, then the next condition."),
          ("↑ ↓", "Change the focused list."),
          ("Enter", "In a value: adds the next condition."),
          ("Ctrl+Z / ⌘Z", "On Undo’s row: brings the removed condition back.")],
    sr=[("A field", "“When, Amount, pop-up button.”"),
        ("A value", "“Value: Amount, 500, edit text.”"),
        ("After Remove", "“Condition removed.”"),
        ("A value is missing", "“Enter an amount”, with the field announced as invalid.")],
    responsive=[("Wide", "One line for each condition."),
                ("Under 480px", "The field on the first line, how and what under it."),
                ("Sentence", "Wraps like text at any width."),
                ("Touch", "Every control is 44px tall on a phone."),
                ("Zoom 200%", "Rows stack. Nothing is cut.")],
    dos=[(dict(rows=[_A, _B], w_rest="(AND)", w_all="amount_gbp &gt; 500".replace("&gt;", ">")), "Don’t show the query.",
          {}, "Do say it in words."),
         (dict(_ST["missing"], why="Required", bad="Invalid rule"), "Don’t only say it is invalid.",
          dict(_ST["missing"]), "Do say what goes in the field."),
         (dict(count_on=False), "Don’t let people save blind.",
          {}, "Do show what it catches.")],
)
