"""Colour pickers, covered end to end. The anatomy, the six looks, the formats, every state and the edge cases live in
styles/_colorpicker_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are. colorpicker.js swaps the browser's own colour input for the swatch button and the panel, reads
typed and pasted values, moves the area and sliders, keeps recent colours and announces the colour once it settles.
Without it the field is a native <input type="color"> next to a text field."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_colorpicker_model", _P(__file__).with_name("_colorpicker_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="colorpicker",
    name="Colour pickers",
    short="Colour pickers",
    prefix="color",
    blurb="Colour pickers covered end to end: a field you can type or paste into, a panel with real sliders and named swatches, three formats, and a contrast hint in words.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
_SHOW = {"studio": dict(fmt="hsl"), "brutalist": dict(color="f5b800"), "pill": dict(color="0e9384")}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "colour", "color", "picker"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), "open": True, **_SHOW.get(L["id"], {})}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_EDGE = "color-mix(in srgb, var(--fg, #111318) 32%, transparent)"
_INFO, _CON = MODEL.INFO, MODEL.contrast


def _ratio(hx, tpl="{r}:1 on white, {g}"):
    k = _CON(hx, 100)
    return tpl.replace("{r}", k["w"]).replace("{g}", MODEL.BASE["grades"][k["wg"]])


PATTERNS = []

# ------------------------------------------------------------------ an issue label's colour: eight named swatches, CSS only
c = "color-labels"
_LAB = MODEL.PRESETS
_CHIPS = "\n".join(
    f'      <label class="{c}__chip" style="--_c: #{hx}; --_on: {_INFO[hx]["on"]}"><input class="{c}__input" type="radio" name="{c}" value="#{hx}" '
    f'aria-label="{nm}, {_INFO[hx]["hex"]}"{" checked" if i == 0 else ""}></label>' for i, (hx, nm) in enumerate(_LAB))
PATTERNS.append(dict(
    id="labels",
    name="Label colours",
    family="Pattern",
    tags=["labels", "tags", "swatches", "radio"],
    js=False,
    html=f"""<div class="{c}">
  <fieldset class="{c}__set">
    <legend class="{c}__legend">Label colour</legend>
    <div class="{c}__grid">
{_CHIPS}
    </div>
  </fieldset>
  <p class="{c}__preview"><span class="{c}__tag"><span class="{c}__dot" aria-hidden="true"></span>Bug</span><span class="{c}__hint">How it shows in the issue list</span></p>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); --_pick: #1e6fd9; box-sizing: border-box; display: grid; gap: calc(12px * var(--_k)); width: 300px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__set {{ min-inline-size: 0; margin: 0; padding: 0; border: 0; }}",
        f".{c}__legend {{ margin-block-end: 8px; padding: 0; font-size: 13px; font-weight: 500; }}",
        f".{c}__grid {{ display: flex; flex-wrap: wrap; gap: 10px; }}",
        f".{c}__chip {{ position: relative; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--_c); box-shadow: inset 0 0 0 1px {_EDGE}; cursor: pointer; transition: scale .12s, box-shadow .12s; }}",
        f".{c}__chip:hover {{ scale: 1.1; }}",
        f".{c}__chip:active {{ scale: .94; }}",
        f".{c}__input {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}",
        f".{c}__chip:has(.{c}__input:checked) {{ box-shadow: inset 0 0 0 1px {_EDGE}, 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--fg, #111318); }}",
        f'.{c}__chip:has(.{c}__input:checked)::after {{ content: ""; box-sizing: border-box; width: 11px; height: 6px; margin-top: -3px; border: solid var(--_on); border-width: 0 0 2px 2px; rotate: -45deg; pointer-events: none; }}',
        f".{c}__chip:has(.{c}__input:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 6px; }}",
        f".{c}__chip:has(.{c}__input:disabled) {{ opacity: .45; cursor: not-allowed; }}",
        *[f'.{c}:has(.{c}__input[value="#{hx}"]:checked) {{ --_pick: #{hx}; }}' for hx, _ in _LAB],
        f".{c}__preview {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; }}",
        f".{c}__tag {{ display: inline-flex; align-items: center; gap: 6px; min-height: 24px; padding: 0 10px; border: 1px solid color-mix(in srgb, var(--_pick) 60%, var(--bg, #fff)); border-radius: 999px; background: color-mix(in srgb, var(--_pick) 14%, var(--bg, #fff)); font-size: 13px; font-weight: 500; }}",
        f".{c}__dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--_pick); }}",
        f".{c}__hint {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__chip {{ transition: none; }} .{c}__chip:hover, .{c}__chip:active {{ scale: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__chip, .{c}__dot {{ forced-color-adjust: none; }} .{c}__chip {{ box-shadow: none; border: 1px solid CanvasText; }} .{c}__chip:has(.{c}__input:checked) {{ outline: 2px solid Highlight; outline-offset: 2px; }} .{c}__chip:has(.{c}__input:focus-visible) {{ outline: 2px dashed CanvasText; outline-offset: 5px; }} .{c}__tag {{ border-color: CanvasText; }} }}",
    ]),
    note="Eight named swatches as one radio group: one tab stop, the arrow keys choose, a ring and a tick mark the choice, and the preview shows the label as it will look. No script.",
))

# ------------------------------------------------------------------ a theme accent: the picker, a live preview and the contrast in words
c = "color-accent"
PATTERNS.append(dict(
    id="accent",
    name="Theme accent",
    family="Pattern",
    tags=["theme", "accent", "preview", "contrast"],
    html=f"""<div class="{c}" data-ug="colorpicker" style="--_c: #1e6fd9; --_o: #1e6fd9; --_on: #ffffff">
  <div class="{c}__control">
    <input class="{c}__native" type="color" value="#1e6fd9" aria-label="Pick the accent colour">
    <label class="{c}__label"><span class="{c}__name" id="color-accent-name">Accent colour</span>
      <input class="{c}__field" type="text" dir="ltr" value="#1E6FD9" aria-labelledby="color-accent-name" aria-describedby="color-accent-msg" spellcheck="false" autocomplete="off" autocapitalize="off" data-invalid="{{v}} isn't a colour. Try #1E6FD9 or rgb(30 111 217).">
      <span class="{c}__msg" id="color-accent-msg"></span></label>
  </div>
  <div class="{c}__preview" role="group" aria-label="Preview">
    <span class="{c}__btn">Save changes</span><span class="{c}__link">View all invoices</span><span class="{c}__badge">3 new</span>
  </div>
  <p class="{c}__contrast" data-grades="AAA|AA|AA large text|Fails"><span data-text="Text and links on white: {{r}}:1, {{g}}">{_ratio("1e6fd9", "Text and links on white: {r}:1, {g}")}</span><span data-text="On a dark theme: {{r}}:1, {{g}}">On a dark theme: 4.3:1, AA large text</span></p>
  <p class="{c}__live" role="status" data-text="Accent: {{name}}, {{value}}"></p>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; position: relative; display: grid; gap: calc(12px * var(--_k)); width: 300px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__control {{ display: flex; align-items: flex-start; gap: 8px; }}",
        f".{c}__native {{ flex: none; box-sizing: border-box; width: 44px; height: 40px; margin-top: 22px; padding: 3px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); cursor: pointer; }}",
        f".{c}__native::-webkit-color-swatch-wrapper {{ padding: 0; }}",
        f".{c}__native::-webkit-color-swatch {{ border: 0; border-radius: 5px; }}",
        f".{c}__native::-moz-color-swatch {{ border: 0; border-radius: 5px; }}",
        f".{c}__label {{ flex: 1; display: grid; gap: 4px; min-width: 0; }}",
        f".{c}__name {{ font-size: 13px; font-weight: 500; line-height: 18px; }}",
        f".{c}__field {{ box-sizing: border-box; width: 100%; height: 40px; margin: 0; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: inherit; font: inherit; font-variant-numeric: tabular-nums; }}",
        f".{c}__native:hover, .{c}__field:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__native:focus-visible, .{c}__field:focus-visible {{ border-color: var(--accent, #2f62e8); {_FOCUS} }}",
        f'.{c}__field[aria-invalid="true"] {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
        f".{c}__native:disabled, .{c}__field:disabled {{ opacity: .6; cursor: not-allowed; }}",
        f".{c}__msg {{ color: color-mix(in srgb, var(--danger, #b42318) 72%, var(--fg, #111318)); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}__msg:empty {{ display: none; }}",
        # the preview is a light page, so it matches the hint's "on white"
        f".{c}__preview {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: calc(14px * var(--_k)); border: 1px solid #dfe2e6; border-radius: 10px; background: #ffffff; color: #111318; }}",
        f".{c}__btn {{ display: inline-flex; align-items: center; min-height: 32px; padding: 0 12px; border-radius: 6px; background: var(--_o); color: var(--_on); font-size: 13px; font-weight: 600; }}",
        f".{c}__link {{ color: var(--_o); font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__badge {{ padding: 0 8px; border: 1px solid var(--_o); border-radius: 999px; background: color-mix(in srgb, var(--_o) 12%, #ffffff); color: #111318; font-size: 12px; font-weight: 600; line-height: 20px; }}",
        f".{c}__contrast {{ display: grid; gap: 2px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__live {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__native, .{c}__field {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__preview {{ border-color: CanvasText; }} .{c}__btn, .{c}__badge, .{c}__native {{ forced-color-adjust: none; border: 1px solid CanvasText; }} .{c}__native:focus-visible, .{c}__field:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="The accent for a workspace theme: pick or paste it, see it on a button, a link and a badge, and read its contrast in words. colorpicker.js keeps the two inputs, the preview and the ratios in step.",
))

# ------------------------------------------------------------------ chart series: a colour and a marker shape per series, CSS only
c = "color-series"
_SER = [("Revenue", "1e6fd9", "circle"), ("Costs", "f26b1d", "square"), ("Refunds", "c8332b", "triangle"), ("Trials", "0e9384", "diamond"), ("Churn", "475467", "bar")]
_ROWS = "\n".join(f'      <li class="{c}__row"><span class="{c}__mark {c}__mark--{k}" aria-hidden="true"></span><span class="{c}__name">{n}</span>'
                  f'<input class="{c}__pick" type="color" value="#{hx}" aria-label="{n} colour" aria-describedby="color-series-note"></li>' for n, hx, k in _SER)
PATTERNS.append(dict(
    id="series",
    name="Chart series",
    family="Pattern",
    tags=["chart", "series", "palette", "legend"],
    js=False,
    html=f"""<form class="{c}">
  <fieldset class="{c}__set">
    <legend class="{c}__title">Series colours</legend>
    <ul class="{c}__list">
{_ROWS}
    </ul>
  </fieldset>
  <div class="{c}__foot"><p class="{c}__note" id="color-series-note">Each series keeps its own marker shape, so the chart still reads without colour.</p><button class="{c}__reset" type="reset">Reset palette</button></div>
</form>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; display: grid; gap: calc(10px * var(--_k)); width: 320px; max-width: 100%; margin: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__set {{ min-inline-size: 0; margin: 0; padding: 0; border: 0; }}",
        f".{c}__title {{ margin-block-end: 6px; padding: 0; font-size: 13px; font-weight: 500; }}",
        f".{c}__list {{ display: grid; margin: 0; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; list-style: none; }}",
        f".{c}__row {{ display: flex; align-items: center; gap: 10px; min-height: calc(44px * var(--_k)); padding-inline: 12px 6px; }}",
        f".{c}__row + .{c}__row {{ border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__mark {{ flex: none; width: 12px; height: 12px; background: var(--fg, #111318); }}",
        f".{c}__mark--circle {{ border-radius: 50%; }}",
        f".{c}__mark--triangle {{ clip-path: polygon(50% 0, 100% 100%, 0 100%); }}",
        f".{c}__mark--diamond {{ scale: .8; rotate: 45deg; }}",
        f".{c}__mark--bar {{ height: 4px; border-radius: 2px; }}",
        f".{c}__name {{ flex: 1; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__pick {{ flex: none; box-sizing: border-box; width: 52px; height: 32px; margin: 0; padding: 3px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); cursor: pointer; }}",
        f".{c}__pick::-webkit-color-swatch-wrapper {{ padding: 0; }}",
        f".{c}__pick::-webkit-color-swatch {{ border: 0; border-radius: 3px; }}",
        f".{c}__pick::-moz-color-swatch {{ border: 0; border-radius: 3px; }}",
        f".{c}__pick:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; }}",
        f".{c}__note {{ flex: 1 1 160px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__reset {{ min-height: 32px; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); color: inherit; font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; }}",
        f".{c}__reset:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__reset:active {{ translate: 0 1px; }}",
        f".{c}__pick:focus-visible, .{c}__reset:focus-visible {{ {_FOCUS} }}",
        f".{c}__pick:disabled, .{c}__reset:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__reset:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__mark {{ background: CanvasText; }} .{c}__pick {{ forced-color-adjust: none; border-color: CanvasText; }} .{c}__pick:focus-visible {{ outline-color: Highlight; }} }}",
    ]),
    note="One native colour input per series, each with a marker shape that stays when colour can't be told apart, and a reset button that puts the palette back with no script.",
))

# ------------------------------------------------------------------ design tokens: a row per token, opening an editor; colorpicker.js on each row
c = "color-tokens"
t = f"{c}__token"
_TOK = [("--color-primary", "1e6fd9"), ("--color-success", "2e7d32"), ("--color-warning", "f5b800"), ("--color-danger", "c8332b")]


def _token(name, hx):
    I = _INFO[hx] if hx in _INFO else MODEL.info(hx)
    tid = "color-tokens-" + name.lstrip("-")
    return f"""    <li class="{t}" data-ug="colorpicker" style="--_c: #{hx}; --_o: #{hx}">
      <details class="{t}__fold">
        <summary class="{t}__row"><span class="{t}__swatch" aria-hidden="true"></span><span class="{t}__text"><code class="{t}__name">{name}</code><span class="{t}__contrast" data-grades="AAA|AA|AA large|Fails"><span data-text="{{r}}:1 on white, {{g}}">{_ratio(hx, "{r}:1 on white, {g}").replace("AA large text", "AA large")}</span></span></span><span class="{t}__edit">Edit</span></summary>
        <div class="{t}__editor"><input class="{t}__native" type="color" value="#{hx}" aria-label="Pick {name}"><label class="{t}__label"><span id="{tid}-name">Value of {name}</span><input class="{t}__field" type="text" dir="ltr" value="{I["hex"]}" aria-labelledby="{tid}-name" aria-describedby="{tid}-msg" spellcheck="false" autocomplete="off" autocapitalize="off" data-invalid="{{v}} isn't a colour."><span class="{t}__msg" id="{tid}-msg"></span></label></div>
      </details>
    </li>"""


PATTERNS.append(dict(
    id="tokens",
    name="Colour tokens",
    family="Pattern",
    tags=["tokens", "design-system", "theme", "edit"],
    html=f"""<div class="{c}">
  <p class="{c}__title">Colour tokens</p>
  <ul class="{c}__list" aria-label="Colour tokens">
{chr(10).join(_token(n, hx) for n, hx in _TOK)}
  </ul>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; display: grid; gap: 8px; width: 360px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__title {{ margin: 0; font-size: 13px; font-weight: 600; }}",
        f".{c}__list {{ margin: 0; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; list-style: none; }}",
        f".{t} + .{t} {{ border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{t}__row {{ display: flex; align-items: center; gap: 10px; min-height: calc(44px * var(--_k)); padding: 6px 12px; list-style: none; cursor: pointer; }}",
        f".{t}__row::-webkit-details-marker {{ display: none; }}",
        f".{t}__row:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{t}__row:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 8px; }}",
        f".{t}__swatch {{ flex: none; width: 20px; height: 20px; border-radius: 5px; background: var(--_c); box-shadow: inset 0 0 0 1px {_EDGE}; }}",
        f".{t}__text {{ flex: 1; display: grid; min-width: 0; }}",
        f".{t}__name {{ min-width: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; overflow-wrap: anywhere; }}",
        f".{t}__contrast {{ color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}",
        f".{t}__edit {{ color: var(--accent, #2f62e8); font-size: 13px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }}",
        f".{t}__fold[open] .{t}__row {{ background: var(--bg-2, #f4f5f7); }}",
        f".{t}__editor {{ display: flex; align-items: flex-end; gap: 8px; padding: 10px 12px 12px; }}",
        f".{t}__native {{ flex: none; box-sizing: border-box; width: 44px; height: 36px; margin: 0; padding: 3px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); cursor: pointer; }}",
        f".{t}__native::-webkit-color-swatch-wrapper {{ padding: 0; }}",
        f".{t}__native::-webkit-color-swatch {{ border: 0; border-radius: 3px; }}",
        f".{t}__native::-moz-color-swatch {{ border: 0; border-radius: 3px; }}",
        f".{t}__label {{ flex: 1; display: grid; gap: 4px; min-width: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{t}__field {{ box-sizing: border-box; width: 100%; height: 36px; margin: 0; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }}",
        f".{t}__native:hover, .{t}__field:hover {{ border-color: var(--fg, #111318); }}",
        f".{t}__native:focus-visible, .{t}__field:focus-visible {{ border-color: var(--accent, #2f62e8); {_FOCUS} }}",
        f'.{t}__field[aria-invalid="true"] {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
        f".{t}__field:disabled, .{t}__native:disabled {{ opacity: .6; cursor: not-allowed; }}",
        f".{t}__msg {{ color: color-mix(in srgb, var(--danger, #b42318) 72%, var(--fg, #111318)); font-weight: 500; }}",
        f".{t}__msg:empty {{ display: none; }}",
        f"@media (forced-colors: active) {{ .{t}__swatch, .{t}__native {{ forced-color-adjust: none; border: 1px solid CanvasText; }} .{t}__row:focus-visible, .{t}__field:focus-visible {{ outline-color: Highlight; }} .{t}__fold[open] .{t}__row {{ border-block-end: 1px solid CanvasText; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{t}__row {{ transition: none; }} }}",
    ]),
    note="A design system's colour tokens, each a row with its swatch, name and contrast in words, opening an editor. Each row is its own colorpicker.js root, so the swatch and ratio follow the edit.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
