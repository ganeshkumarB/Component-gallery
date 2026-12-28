"""Usage meters, covered end to end: one anatomy for quota and capacity meters (seats, storage, API calls), six looks,
a plain bar or a breakdown by category, capped or unlimited plans, owner or member, three sizes, the thresholds
that change the treatment near and over the limit, and the edge cases billing and admin screens hit. Rendered by
render() here and, in the browser, by src/assets/js/render-meter.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <div class="meter-{look} --bar|--segmented[ --near|--full|--over][ --unlimited][ --loading|--error][ --s|--l]" [aria-busy] [dir]>
            <div __head><span __label id>API calls this month</span>
              <span __value aria-hidden="true"><span __used>41,200</span> of 50,000</span>[<span __pct>82%</span>][<span __flag>Almost full</span>]</div>
            <div __track role="meter" aria-labelledby aria-valuemin aria-valuemax aria-valuenow aria-valuetext style="--_v: 82[; --_l: 92]">
              <span __fill> | <span __seg style="--_s: 40"> x3 [<span __limit>]</div>
            [<ul __legend><li __key><span __swatch><span __name>Integrations</span> <span __amount>24,720</span></li> x3</ul>]
            [<div __foot>[<span __reset>Resets on 1 June</span>][<a __action>Upgrade plan</a> | <span __ask>Ask Priya Nair…</span>]</div>]
          </div>
A meter measures something within a known range; it is not the progress of a task (see Loaders and progress).
The visible value and threshold word are hidden from screen readers because aria-valuetext says the same.
Over the limit the bar scales to the usage, a line marks the limit and the excess is hatched; aria-valuenow stays
at the maximum (ARIA keeps it in range) and aria-valuetext gives the real figure. An unlimited plan has no meter.
No JavaScript: set --_v, aria-valuenow and aria-valuetext together.
"""
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="accent", name="Accent", family="Line", rules=[],
     note="The reference meter: label and value on one line, an accent bar on a hairline track, amber near the limit and red over it."),
    dict(id="card", name="Card", family="Panel", rules=[
        ".{c} { gap: calc(12px * var(--_k)); padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__label { color: var(--_muted); font-size: 12px; }",
        ".{c}__value { flex-basis: 100%; order: 1; font-size: 15px; }",
        ".{c}__used { font-size: 24px; font-weight: 650; letter-spacing: -.03em; }",
        ".{c}__foot { padding-top: calc(12px * var(--_k)); border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}--full, .{c}--over { border-color: color-mix(in srgb, var(--_over) 45%, var(--line, #e5e7eb)); }"],
     note="Each quota in its own framed panel with the action under a divider: for billing pages that list seats, storage and API calls side by side."),
    dict(id="stat", name="Big number", family="Panel", rules=[
        ".{c} { --_h: 4px; gap: calc(10px * var(--_k)); }",
        ".{c}__value { flex-basis: 100%; order: -1; }",
        ".{c}__used { font-size: 32px; font-weight: 650; line-height: 1.1; letter-spacing: -.03em; }",
        ".{c}__label { color: var(--_muted); }",
        ".{c}--s .{c}__used { font-size: 24px; }",
        ".{c}--l .{c}__used { font-size: 40px; }"],
     note="The figure first, large, with a thin bar under it: for admin dashboards where the number is the news and the bar is context."),
    dict(id="compact", name="Compact row", family="Line", rules=[
        ".{c} { --_h: 6px; flex-direction: row; flex-wrap: wrap; align-items: center; gap: calc(4px * var(--_k)) calc(12px * var(--_k)); max-width: 560px; }",
        ".{c}__head { display: contents; }",
        ".{c}__label { flex: 1 1 10em; }",
        ".{c}__track { flex: 1 1 6em; order: 1; }",
        ".{c}__value, .{c}__msg { order: 2; }",
        ".{c}__pct { order: 3; }",
        ".{c}__flag { order: 4; }",
        ".{c}--error .{c}__msg { flex: 1 1 12em; }",
        ".{c}__legend, .{c}__foot { flex-basis: 100%; order: 5; }"],
     note="Label, bar and value on one row that wraps when narrow: for settings lists and table rows where many quotas sit together."),
    dict(id="ticks", name="Ticks", family="Line", rules=[
        ".{c} { --_h: 14px; --_r: 3px; }",
        ".{c}__track { -webkit-mask: repeating-linear-gradient(90deg, black 0 calc(10% - 3px), transparent 0 10%); mask: repeating-linear-gradient(90deg, black 0 calc(10% - 3px), transparent 0 10%); }"],
     note="The track cut into ten cells, so tenths can be counted at a glance: for seats and licences that people think of in units."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_ink: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 61%, #827f77); --_track: #ffe14d; --_fill: #111111; --_near: var(--warning, #b54708); --_over: var(--danger, #b42318); --_s1: var(--fg, #111318); --_s2: #2f62e8; --_s3: repeating-linear-gradient(45deg, var(--fg, #111318) 0 2px, var(--bg, #ffffff) 2px 5px); --_hatch: var(--bg, #ffffff); --_btn: var(--bg, #ffffff); --_edge: var(--fg, #111318); --_ring: var(--fg, #111318); --_link: var(--fg, #111318); --_hover: #ffe14d; --_h: 14px; --_r: 0px; padding: calc(14px * var(--_k)); background: var(--bg, #ffffff); box-shadow: inset 0 0 0 2px var(--fg, #111318), 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__track { border: 2px solid var(--fg, #111318); }",
        # the fill sits on the fixed yellow track, so its colours are fixed too (the light values); text keeps the tokens
        ".{c}.{c}--near { --_fill: #b54708; }",
        ".{c}:is(.{c}--full, .{c}--over) { --_fill: #b42318; }",
        ".{c}__flag { border-radius: 0; background: var(--_tone); color: var(--bg, #ffffff); }",
        ".{c}--unlimited .{c}__flag { background: #111111; color: #ffe14d; box-shadow: none; }",
        ".{c}__action, .{c}__retry { border-radius: 0; }",
        ".{c}__retry { border-width: 2px; }",
        ".{c}--near .{c}__action, .{c}--full .{c}__action, .{c}--over .{c}__action { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__action:hover, .{c}__retry:hover { color: #111318; }",
        ".{c}--near .{c}__action:hover, .{c}--full .{c}__action:hover, .{c}--over .{c}__action:hover { background: color-mix(in srgb, var(--fg, #111318) 70%, #a49f93); color: var(--bg, #ffffff); }"],
     note="A black bar on a yellow track in a framed white panel, in mono; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Line", "Panel", "Playful"]


def look_css(L):
    c = f"meter-{L['id']}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_ink: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_track: var(--line, #e5e7eb); --_fill: var(--accent, #2f62e8); --_near: var(--warning, #b54708); --_over: var(--danger, #b42318); --_tone: var(--_muted); --_s1: var(--accent, #2f62e8); --_s2: color-mix(in srgb, var(--accent, #2f62e8) 50%, var(--fg, #111318)); --_s3: var(--muted, #666e7b); --_hatch: var(--bg, #ffffff); --_btn: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); --_ring: var(--accent, #2f62e8); --_link: var(--accent, #2f62e8); --_hover: var(--bg-2, #f4f5f7); --_h: 8px; --_r: 999px; display: flex; flex-direction: column; gap: calc(8px * var(--_k)); box-sizing: border-box; width: 100%; max-width: 440px; color: var(--_ink); font-size: 13px; line-height: 1.4; }}",
        # the head: label, then the value, the percentage and the threshold word, wrapping under the label when narrow
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px calc(8px * var(--_k)); min-width: 0; }}",
        f".{c}__label {{ flex: 1 1 auto; min-width: 0; font-weight: 500; overflow-wrap: anywhere; }}",
        f".{c}__value {{ color: var(--_muted); font-variant-numeric: tabular-nums; }}",
        f".{c}__used {{ color: var(--_ink); font-weight: 600; white-space: nowrap; }}",
        f".{c}__pct {{ color: var(--_muted); font-variant-numeric: tabular-nums; }}",
        f".{c}__flag {{ display: inline-flex; align-items: center; min-height: calc(20px * var(--_k)); padding: 0 calc(8px * var(--_k)); border-radius: 999px; background: color-mix(in srgb, var(--_tone) 10%, transparent); color: color-mix(in srgb, var(--_tone) 80%, var(--_ink)); font-size: 12px; font-weight: 600; white-space: nowrap; }}",
        f".{c}__msg {{ margin: 0; color: var(--_muted); }}",
        # the track: a fill, or one segment per category; over the limit a line marks it and the excess is hatched
        f".{c}__track {{ position: relative; display: flex; flex: none; height: calc(var(--_h) * var(--_k)); overflow: hidden; border-radius: var(--_r); background: var(--_track); }}",
        f".{c}__fill {{ flex: none; width: calc(var(--_v, 0) * 1%); border-radius: inherit; background: var(--_fill); transition: width .3s ease; }}",
        f".{c}--segmented .{c}__track {{ gap: 2px; }}",
        f".{c}__seg {{ flex: 0 1 auto; width: calc(var(--_s, 0) * 1%); background: var(--_s1); transition: width .3s ease; }}",
        f".{c}__seg:nth-child(2) {{ background: var(--_s2); }}",
        f".{c}__seg:nth-child(3) {{ background: var(--_s3); }}",
        f".{c}__limit {{ position: absolute; inset-block: 0; inset-inline-start: calc(var(--_l, 100) * 1%); inset-inline-end: 0; border-inline-start: 2px solid var(--_ink); background: repeating-linear-gradient(135deg, transparent 0 3px, color-mix(in srgb, var(--_hatch) 55%, transparent) 3px 6px); }}",
        f".{c}--full .{c}__used, .{c}--over .{c}__used {{ color: color-mix(in srgb, var(--_over) 80%, var(--_ink)); }}",
        f".{c}--unlimited .{c}__flag {{ background: transparent; box-shadow: inset 0 0 0 1px var(--_edge); color: var(--_muted); }}",
        # the breakdown legend: names and amounts in text, swatches in the segments' order
        f".{c}__legend {{ display: flex; flex-wrap: wrap; gap: calc(4px * var(--_k)) calc(14px * var(--_k)); margin: 0; padding: 0; list-style: none; font-size: 12px; }}",
        f".{c}__key {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; }}",
        f".{c}__swatch {{ flex: none; width: 10px; height: 10px; border-radius: 3px; background: var(--_s1); }}",
        f".{c}__key:nth-child(2) .{c}__swatch {{ background: var(--_s2); }}",
        f".{c}__key:nth-child(3) .{c}__swatch {{ background: var(--_s3); }}",
        f".{c}__name {{ overflow-wrap: anywhere; }}",
        f".{c}__amount {{ color: var(--_muted); font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        # the foot: when it resets, and the action (a quiet link until the limit is near, then a filled one)
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(6px * var(--_k)) calc(12px * var(--_k)); }}",
        f".{c}__reset, .{c}__ask {{ color: var(--_muted); font-size: 12px; }}",
        f".{c}__action {{ display: inline-flex; align-items: center; min-height: 28px; margin-inline-start: auto; padding: 0 calc(10px * var(--_k)); border-radius: 6px; color: var(--_link); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; transition: background-color .15s; }}",
        f".{c}__action:hover {{ background: var(--_hover); }}",
        f".{c}__action:active {{ transform: translateY(1px); }}",
        f".{c}__action:focus-visible, .{c}__retry:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}--near .{c}__action, .{c}--full .{c}__action, .{c}--over .{c}__action {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); text-decoration: none; }}",
        f".{c}--near .{c}__action:hover, .{c}--full .{c}__action:hover, .{c}--over .{c}__action:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 85%, var(--fg, #111318)); }}",
        # loading and failed: no numbers and no bar to misread
        f".{c}--loading .{c}__track {{ animation: {c}-pulse 1.4s ease-in-out infinite; }}",
        f"@keyframes {c}-pulse {{ 50% {{ opacity: .45; }} }}",
        f".{c}--error .{c}__msg {{ color: color-mix(in srgb, var(--_over) 80%, var(--_ink)); }}",
        f".{c}__retry {{ min-height: 28px; margin-inline-start: 4px; padding: 0 calc(10px * var(--_k)); border: 1px solid var(--_edge); border-radius: 6px; background: var(--_btn); color: var(--_ink); font: inherit; font-weight: 500; cursor: pointer; }}",
        f".{c}__retry:hover {{ background: var(--_hover); }}",
        f".{c}__retry:active {{ transform: translateY(1px); }}",
        f".{c}--s {{ --_k: calc(.75 * var(--density, 1)); font-size: 12px; }}",
        f".{c}--l {{ --_k: calc(1.3 * var(--density, 1)); font-size: 14px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # thresholds, after the look so they win over its fill: amber near the limit, red at and over it; the words say it too
        f".{c}--near {{ --_fill: var(--_near); --_tone: var(--_near); }}",
        f".{c}--full, .{c}--over {{ --_fill: var(--_over); --_tone: var(--_over); }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__fill, .{c}__seg {{ transition: none; }} .{c}--loading .{c}__track {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__track {{ forced-color-adjust: none; background: Canvas; outline: 1px solid CanvasText; }} .{c}__fill, .{c}__seg, .{c}__swatch {{ forced-color-adjust: none; background: Highlight; }} .{c}__limit {{ forced-color-adjust: none; border-color: CanvasText; background: none; }} .{c}__flag {{ border: 1px solid CanvasText; }} .{c}__action {{ border: 1px solid LinkText; }} .{c}__action:focus-visible, .{c}__retry:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _q(label, unit, mx, levels, cats, reset, manage, upgrade, ask):
    """One quota: its label, how a number is written ({n} plus the unit), the limit, the usage at each level,
    the categories of the breakdown as (name, percent of the usage), and the words around it."""
    return dict(label=label, unit=unit, max=mx, levels=dict(zip(("ok", "near", "full", "over", "zero"), levels)),
                cats=[list(x) for x in cats], reset=reset, manage=manage, upgrade=upgrade, ask=ask)


QUOTAS = dict(
    api=_q("API calls this month", "{n}", 50000, (41200, 46800, 50000, 53400, 0),
           (("Integrations", 60), ("Webhooks", 28), ("Exports", 12)),
           "Resets on 1 June", "View usage", "Upgrade plan", "Ask Priya Nair, a workspace owner, to upgrade the plan."),
    seats=_q("Seats", "{n}", 10, (8, 9, 10, 12, 0),
             (("Admins", 25), ("Members", 63), ("Guests", 12)),
             "Renews on 1 June", "Manage seats", "Add seats", "Ask Priya Nair, a workspace owner, to add seats."),
    storage=_q("Storage", "{n} GB", 100, (72, 94, 100, 108, 0),
               (("Files", 53), ("Backups", 31), ("Email", 16)),
               "Doesn't reset. Delete files to free space.", "Manage storage", "Get more storage",
               "Ask Priya Nair, a workspace owner, to get more storage."),
)

BASE = dict(quotas=QUOTAS, warn=90, sep=",", of="{used} of {limit}", used="{used} used", join=", ",
            near="Almost full", full="Limit reached", over="Over limit", unlimited="Unlimited",
            loading="Loading usage…", error="Couldn't load usage.", retry="Try again")


def _quotas(**over):
    """BASE's quotas with some fields replaced: _quotas(api=dict(label="API calls"))."""
    return {k: {**q, **over.get(k, {})} for k, q in QUOTAS.items()}


def _t(t, **kv):
    """An escaped template with its {placeholders} filled by HTML that is already escaped."""
    s = _h.escape(t)
    for k, v in kv.items():
        s = s.replace("{" + k + "}", v)
    return s


def render(look, m, uid="usage"):
    """HTML for one meter. m is BASE updated with the quota, kind, plan, role, size, level, state, content and parts."""
    m = {**BASE, **m}
    c = f"meter-{look['id']}"
    q = m["quotas"][m.get("quota") or "api"]
    status = m.get("status") or ""
    kind = m.get("kind") or "bar"
    unl = m.get("plan") == "unlimited"
    mx = m.get("max") or q["max"]
    v = m["value"] if m.get("value") is not None else q["levels"][m.get("level") or "ok"]

    def num(n):
        return q["unit"].replace("{n}", f"{n:,}".replace(",", m["sep"]))

    tone = ""
    if not unl and not status:
        tone = "over" if v > mx else ("full" if v == mx else ("near" if v * 100 >= m["warn"] * mx else ""))
    word = m["unlimited"] if unl else (m[tone] if tone else "")
    meter = not unl and not status
    hide = ' aria-hidden="true"' if meter else ""
    mods = f" {c}--{kind}"
    if tone:
        mods += f" {c}--{tone}"
    if unl:
        mods += f" {c}--unlimited"
    if status:
        mods += f" {c}--{status}"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if status == "loading":
        attrs.append('aria-busy="true"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')

    head = f'<span class="{c}__label" id="{uid}-label">{_h.escape(q["label"])}</span>'
    if status == "loading":
        head += f'<span class="{c}__msg">{_h.escape(m["loading"])}</span>'
    elif not status:
        used = f'<span class="{c}__used">{_h.escape(num(v))}</span>'
        val = _t(m["used"], used=used) if unl else _t(m["of"], used=used, limit=_h.escape(num(mx)))
        head += f'<span class="{c}__value"{hide}>{val}</span>'
        if m.get("percent_on") and not unl:
            share = v * 100 // mx
            head += f'<span class="{c}__pct"{hide}>{"&lt;1" if v > 0 and share == 0 else share}%</span>'
        if word:
            head += f'<span class="{c}__flag"{hide}>{_h.escape(word)}</span>'
    out = [f'  <div class="{c}__head">{head}</div>']

    # the breakdown: every category but the last takes its share, the last takes the rest
    scale = max(v, 1) if unl else max(v, mx)

    def pc(x):
        p = x * 100 // scale
        return 1 if x > 0 and p == 0 else p

    parts, rest = [], v
    for i, (name, w) in enumerate(q["cats"]):
        x = rest if i == len(q["cats"]) - 1 else v * w // 100
        rest -= x
        parts.append((name, x))
    segs = "".join(f'<span class="{c}__seg" style="--_s: {pc(x)}"></span>' for _, x in parts)

    if status == "loading":
        out.append(f'  <div class="{c}__track" aria-hidden="true"></div>')
    elif meter:
        inner = segs if kind == "segmented" else f'<span class="{c}__fill"></span>'
        style = f"--_v: {pc(v)}"
        if v > mx:
            inner += f'<span class="{c}__limit"></span>'
            style += f"; --_l: {mx * 100 // v}"
        vt = m["of"].replace("{used}", num(v)).replace("{limit}", num(mx)) + (m["join"] + word if word else "")
        out.append(f'  <div class="{c}__track" role="meter" aria-labelledby="{uid}-label" aria-valuemin="0" aria-valuemax="{mx}" '
                   f'aria-valuenow="{min(v, mx)}" aria-valuetext="{_h.escape(vt)}" style="{style}">{inner}</div>')
    elif unl and kind == "segmented" and not status:
        out.append(f'  <div class="{c}__track" aria-hidden="true">{segs}</div>')
    if status == "error":
        out.append(f'  <p class="{c}__msg">{_h.escape(m["error"])} <button class="{c}__retry" type="button">{_h.escape(m["retry"])}</button></p>')
    if kind == "segmented" and not status:
        keys = "".join(f'<li class="{c}__key"><span class="{c}__swatch" aria-hidden="true"></span><span class="{c}__name">{_h.escape(n)}</span> '
                       f'<span class="{c}__amount">{_h.escape(num(x))}</span></li>' for n, x in parts)
        out.append(f'  <ul class="{c}__legend">{keys}</ul>')
    if not status:
        foot = ""
        if m.get("reset_on") and q["reset"]:
            foot += f'<span class="{c}__reset">{_h.escape(q["reset"])}</span>'
        if m.get("action_on"):
            urgent = tone in ("near", "full", "over")
            if m.get("member"):
                if urgent:
                    foot += f'<span class="{c}__ask">{_h.escape(q["ask"])}</span>'
            else:
                foot += f'<a class="{c}__action" href="/settings/billing">{_h.escape(q["upgrade"] if urgent else q["manage"])}</a>'
        if foot:
            out.append(f'  <div class="{c}__foot">{foot}</div>')
    return f'<div {" ".join(attrs)}>\n' + "\n".join(out) + "\n</div>"


def named(html):
    """The quota has a label with words, and the meter, when there is one, is named by it."""
    lab = _re.search(r'__label" id="([^"]+)">[^<]+', html)
    if lab is None:
        return False
    ref = _re.search(r'role="meter" aria-labelledby="([^"]+)"', html)
    return ref is None or ref.group(1) == lab.group(1)


REQUIRED_CSS = ("--segmented", "__fill", "__seg", "__limit", "__legend", "__flag", "--near", "--full", "--over", "--unlimited",
                "--loading", "--error", "__retry", "__action:hover", "__action:active", "__action:focus-visible", "--s ", "--l ",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Within limit", m={}),
    dict(id="near", name="Almost full", m=dict(level="near")),
    dict(id="over", name="Over limit", m=dict(level="over")),
    dict(id="zero", name="Zero", m=dict(level="zero")),
    dict(id="hover", name="Hover", force="hover", m=dict(level="near", action_on=True)),
    dict(id="focus", name="Focus", force="focus", m=dict(level="near", action_on=True)),
    dict(id="pressed", name="Pressed", force="active", m=dict(level="near", action_on=True)),
    dict(id="loading", name="Loading", m=dict(status="loading")),
    dict(id="error", name="Failed", m=dict(status="error")),
]
PARITY_STATES = ("default", "near", "over", "error")
FORCE_FIRST = ("__action", "__action", "")

CONTENT = [
    dict(id="long", name="Long text", m=dict(quotas=_quotas(
        api=dict(label="API calls from the Northwind Traders and Acme Logistics integrations this billing month",
                 cats=[["Northwind Traders order sync", 60], ["Acme Logistics shipment webhooks", 28], ["Scheduled CSV exports", 12]],
                 reset="Resets on 1 June at 00:00 UTC, the start of the next billing month", manage="View usage by integration",
                 upgrade="Upgrade to the Enterprise plan for more API calls",
                 ask="Ask Priya Nair or Marcus Lee, the owners of the Field Operations workspace, to upgrade the plan."),
        seats=dict(label="Seats in the Field Operations workspace, including guests from partner companies",
                   cats=[["Workspace admins", 25], ["Members with full access", 63], ["Guests from Acme Logistics", 12]],
                   reset="Renews on 1 June with the annual subscription", manage="Manage seats and invitations",
                   upgrade="Add seats to the Field Operations workspace",
                   ask="Ask Priya Nair or Marcus Lee, the owners of the Field Operations workspace, to add seats."),
        storage=dict(label="Storage for files, backups and email archives in Field Operations",
                     cats=[["Shared files and attachments", 53], ["Nightly backups", 31], ["Archived email", 16]],
                     reset="Doesn't reset. Delete old files or backups to free space, or buy more.", manage="Manage storage and retention",
                     upgrade="Get more storage for Field Operations",
                     ask="Ask Priya Nair or Marcus Lee, the owners of the Field Operations workspace, to get more storage.")))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        sep=".", of="{used} von {limit}", used="{used} genutzt", near="Fast voll", full="Limit erreicht", over="Über dem Limit",
        unlimited="Unbegrenzt", loading="Nutzung wird geladen…", error="Nutzung konnte nicht geladen werden.", retry="Erneut versuchen",
        quotas=_quotas(
            api=dict(label="API-Aufrufe in diesem Monat", cats=[["Integrationen", 60], ["Webhooks", 28], ["Exporte", 12]],
                     reset="Wird am 1. Juni zurückgesetzt", manage="Nutzung ansehen", upgrade="Tarif upgraden",
                     ask="Bitten Sie Priya Nair, Inhaberin des Arbeitsbereichs, den Tarif zu erweitern."),
            seats=dict(label="Lizenzen", cats=[["Admins", 25], ["Mitglieder", 63], ["Gäste", 12]],
                       reset="Verlängert sich am 1. Juni", manage="Lizenzen verwalten", upgrade="Lizenzen hinzufügen",
                       ask="Bitten Sie Priya Nair, Inhaberin des Arbeitsbereichs, Lizenzen hinzuzufügen."),
            storage=dict(label="Speicherplatz", cats=[["Dateien", 53], ["Sicherungen", 31], ["E-Mail", 16]],
                         reset="Wird nicht zurückgesetzt. Löschen Sie Dateien, um Platz zu schaffen.", manage="Speicher verwalten",
                         upgrade="Mehr Speicher kaufen", ask="Bitten Sie Priya Nair, Inhaberin des Arbeitsbereichs, mehr Speicher zu kaufen.")))),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", of="{used} من {limit}", used="تم استخدام {used}", join="، ", near="على وشك الامتلاء", full="تم بلوغ الحد",
        over="تجاوز الحد", unlimited="غير محدود", loading="جارٍ تحميل الاستخدام…", error="تعذّر تحميل الاستخدام.", retry="إعادة المحاولة",
        quotas=_quotas(
            api=dict(label="استدعاءات API هذا الشهر", cats=[["التكاملات", 60], ["خطافات الويب", 28], ["عمليات التصدير", 12]],
                     reset="يُعاد التعيين في 1 يونيو", manage="عرض الاستخدام", upgrade="ترقية الخطة",
                     ask="اطلب من بريا ناير، مالكة مساحة العمل، ترقية الخطة."),
            seats=dict(label="المقاعد", cats=[["المسؤولون", 25], ["الأعضاء", 63], ["الضيوف", 12]],
                       reset="يتجدد في 1 يونيو", manage="إدارة المقاعد", upgrade="إضافة مقاعد",
                       ask="اطلب من بريا ناير، مالكة مساحة العمل، إضافة مقاعد."),
            storage=dict(label="التخزين", unit="{n} غيغابايت", cats=[["الملفات", 53], ["النسخ الاحتياطية", 31], ["البريد", 16]],
                         reset="لا يُعاد التعيين. احذف ملفات لتحرير مساحة.", manage="إدارة التخزين", upgrade="شراء مساحة إضافية",
                         ask="اطلب من بريا ناير، مالكة مساحة العمل، شراء مساحة إضافية.")))),
    dict(id="large", name="Large numbers", m=dict(quotas=_quotas(
        api=dict(max=5000000, levels=dict(ok=4120000, near=4812300, full=5000000, over=5340000, zero=0)),
        seats=dict(max=2500, levels=dict(ok=1984, near=2310, full=2500, over=2614, zero=0)),
        storage=dict(unit="{n} TB", max=20, levels=dict(ok=14, near=19, full=20, over=23, zero=0))))),
]

CONTROLS = [
    dict(id="quota", name="Quota", default="api", options=[
        dict(id="api", name="API calls", m={}),
        dict(id="seats", name="Seats", m=dict(quota="seats")),
        dict(id="storage", name="Storage", m=dict(quota="storage"))]),
    dict(id="kind", name="Kind", default="bar", options=[
        dict(id="bar", name="Bar", m={}),
        dict(id="segmented", name="Breakdown", m=dict(kind="segmented"))]),
    dict(id="plan", name="Plan", default="capped", options=[
        dict(id="capped", name="Limited", m={}),
        dict(id="unlimited", name="Unlimited", m=dict(plan="unlimited"))]),
    dict(id="role", name="Viewer", default="owner", options=[
        dict(id="owner", name="Owner", m={}),
        dict(id="member", name="Member", m=dict(member=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="percent", name="Percentage", m=dict(percent_on=True)),
    dict(id="reset", name="Reset date", m=dict(reset_on=True), on=True),
    dict(id="action", name="Action", m=dict(action_on=True), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label and value", "name the meter and say the figure")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(quota="storage", kind="segmented", level="over", percent_on=True, reset_on=True, action_on=True, size="l")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__label": "left", "__value": "right", "__pct": "right", "__flag": "right", "__track": "left", "__limit": "right",
                 "__legend": "left", "__reset": "left", "__action": "right"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-meter.js composes the same way; tools/check.py compares the two."""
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
    """What render-meter.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def pair(L):
    """A plain quota and a breakdown near its limit in the same look: what the look cards show."""
    return (render(L, dict(reset_on=True, action_on=True), f"api-{L['id']}") + "\n"
            + render(L, dict(quota="storage", kind="segmented", level="near", action_on=True), f"storage-{L['id']}"))


ON = dict(reset_on=True, action_on=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long names, narrow columns",
         why="Quota names like “API calls from the Northwind Traders integrations this billing month” and a value beside them don't fit one line in a sidebar or a settings column.",
         rule="Let the label wrap and move the value under it; never truncate either, and never break inside a number.",
         ms=[dict(CONTENT[0]["m"], level="near", width="narrow", **ON)]),
    dict(id="translation", title="Translated, with local numbers",
         why="German runs 30% longer, and “41,200” reads as forty-one point two to a German admin.",
         rule="Format numbers with the locale (Intl.NumberFormat) and translate the whole “{used} of {limit}” template, not just the words.",
         ms=[dict(CONTENT[1]["m"], level="near", **ON)]),
    dict(id="rtl", title="Right-to-left",
         why="In Arabic and Hebrew a meter fills from the right, and a hard-coded left edge reads as nearly empty when it's nearly full.",
         rule="Lay the track out with flex and anchor the limit line with inset-inline-start, so the fill, the segments and the line all mirror.",
         ms=[dict(CONTENT[2]["m"], kind="segmented", quota="storage", action_on=True), dict(CONTENT[2]["m"], level="over")]),
    dict(id="not-colour", title="Thresholds in words",
         why="Blue at 70% and amber at 92% look the same to a colour-blind admin, in greyscale print and in high contrast mode.",
         rule="From 90% say “Almost full”, at the limit “Limit reached”, over it “Over limit”, on screen and in aria-valuetext; the colour only supports the words.",
         ms=[dict(level="near", percent_on=True), dict(level="full", percent_on=True), dict(level="over", percent_on=True)]),
    dict(id="over", title="Over the limit",
         why="Soft limits let usage pass 100%: seats added through SSO, overage billing for API calls. A bar capped at full hides by how much.",
         rule="Scale the bar to the usage, mark the limit with a line and hatch the excess. aria-valuenow stays at the maximum (ARIA requires it in range) and aria-valuetext gives the real figure.",
         ms=[dict(level="over", percent_on=True, action_on=True), dict(level="over", quota="storage", kind="segmented")]),
    dict(id="unlimited", title="Unlimited plans",
         why="A bar with no maximum is invented: drawn empty it says nothing is used, drawn full it says the limit is hit.",
         rule="Show the count and the word Unlimited, with no meter role and no track; a breakdown can still show each category's share.",
         ms=[dict(plan="unlimited", **ON), dict(plan="unlimited", quota="storage", kind="segmented")]),
    dict(id="zero", title="Zero and almost zero",
         why="A new workspace has used nothing, and 3 calls of 50,000 round to an empty bar that looks broken.",
         rule="Show “0 of 50,000” on an empty track, never a dash or a hidden meter; any use above zero draws at least a sliver and reads “<1%”, not 0%.",
         ms=[dict(level="zero", **ON), dict(value=3, percent_on=True)]),
    dict(id="large-numbers", title="Large numbers and units",
         why="4812300 can't be read at a glance, and “72 of 100” says nothing about whether that's GB, files or mailboxes.",
         rule="Group digits, put the unit on both numbers in the unit billing uses, and keep each number on one line.",
         ms=[dict(CONTENT[3]["m"], level="near"), dict(CONTENT[3]["m"], quota="storage", kind="segmented")]),
    dict(id="breakdown", title="Breaking usage down",
         why="“94 GB used” doesn't tell an admin what to delete, and matching three blues to a legend is guesswork.",
         rule="Draw the categories in a fixed order with a gap between segments, and list each one with its name and amount in text, in the same order.",
         ms=[dict(quota="storage", kind="segmented", level="near"), dict(quota="seats", kind="segmented")]),
    dict(id="reset", title="When it resets",
         why="“41,200 of 50,000” doesn't say whether that's today, this month or for ever, so admins can't tell if waiting will fix it.",
         rule="Put the period in the label (“this month”) and the date beside it (“Resets on 1 June”); for quotas that never reset, say how to free space.",
         ms=[dict(reset_on=True), dict(quota="storage", level="near", reset_on=True)]),
    dict(id="permission", title="Who can raise the limit",
         why="An Upgrade button that leads members to “Only owners can change the plan” wastes a click and feels like a trap.",
         rule="Owners get Upgrade; members get the name of someone who can, and nothing at all while usage is within the limit.",
         ms=[dict(level="near", action_on=True), dict(level="near", action_on=True, member=True)]),
    dict(id="meter-or-progress", title="Meter, not progress",
         why="Quota bars built as progressbar are announced like a task under way, and some get a moving stripe that suggests something is happening.",
         rule="Use role=\"meter\" (or the native <meter>): a measurement in a known range, with no live region and no animation. For a task, use Loaders and progress.",
         ms=[dict(percent_on=True)]),
    dict(id="loading", title="While it loads",
         why="A placeholder 0 while usage loads tells an admin nothing is used, and they may remove seats or buy storage on that.",
         rule="Show the label and “Loading usage…” over a still skeleton track, with aria-busy on the meter; no numbers until they're real.",
         ms=[dict(status="loading"), dict(status="loading", kind="segmented")]),
    dict(id="error", title="When it fails to load",
         why="Falling back to 0 or hiding the meter makes a failed request look like an empty quota.",
         rule="Say usage couldn't load and offer Try again; no numbers, no bar.",
         ms=[dict(status="error"), dict(CONTENT[1]["m"], status="error")]),
    dict(id="forced-colors", title="Windows high contrast",
         why="Forced colours drop backgrounds, so the fill vanishes and the bar looks empty at any value.",
         rule="Under forced-colors: active draw the fill and segments in Highlight, the track's edge and the limit line in CanvasText; the words carry the threshold.",
         ms=[dict(level="near", action_on=True), dict(level="over", quota="storage", kind="segmented")]),
]

SPEC = dict(
    use=["Quotas and plan limits: seats, storage, API calls, credits.",
         "The capacity of a resource: a mailbox, a disk, a licence pool.",
         "Any measurement in a known range that people check rather than wait for."],
    avoid=[("The progress of a task", "Loaders and progress"),
           ("Usage with no limit", "the count and the word Unlimited"),
           ("Comparing customers or months", "a table or a chart"),
           ("A single status or score", "a badge or the number itself")],
    anatomy=[("Label", "__label", "Required", "Names the meter; say the period in it (this month)."),
             ("Value", "__value", "Required", "“41,200 of 50,000” with units; hidden from screen readers, who hear aria-valuetext."),
             ("Track", "__track", "Required", "role=\"meter\" with aria-valuenow, min, max and valuetext; segments for a breakdown."),
             ("Threshold word", "__flag", "Optional", "Almost full, Limit reached, Over limit or Unlimited; shown whenever it applies."),
             ("Percentage", "__pct", "Optional", "The share of the limit: over 100% when over it, “<1%” rather than 0% for a little use."),
             ("Limit line", "__limit", "Optional", "Marks the limit when usage passes it; the excess is hatched."),
             ("Legend", "__legend", "Optional", "Each category's name and amount, in the segments' order."),
             ("Reset date", "__reset", "Optional", "When the quota resets or renews, or how to free space."),
             ("Action", "__action", "Optional", "A link to manage or upgrade; for members, who to ask.")],
    keys=[("Tab", "Skips the meter, which is read, not operated; reaches the Manage or Upgrade link, and Try again after a failed load."),
          ("Enter", "Follows the link, or presses Try again.")],
    sr=[("Within limit", "“API calls this month, meter, 41,200 of 50,000”."),
        ("Almost full", "“API calls this month, meter, 46,800 of 50,000, Almost full”."),
        ("Over limit", "“53,400 of 50,000, Over limit” from aria-valuetext; aria-valuenow stays at 50,000."),
        ("Unlimited", "The label, then “41,200 used” and “Unlimited” as plain text; there is no meter."),
        ("Loading", "The label and “Loading usage…” as text, on a region marked aria-busy."),
        ("Support", "Screen readers that don't know role=\"meter\" may call it something else, but still read the label and aria-valuetext.")],
    responsive=[("Width", "Fills its container up to 440px (Compact row 560px); the value moves under the label when they don't fit."),
                ("Sizes", "S in tables and lists, M by default, L for the main quota of a billing page."),
                ("Reduced motion", "No fill transition and no loading pulse."),
                ("High contrast", "Highlight fill and segments, CanvasText track edge and limit line; the words carry the threshold.")],
    dos=[(dict(level="near", near=""), "Don't rely on amber to say it's almost full.",
          dict(level="near"), "Do say “Almost full” in words."),
         (dict(level="zero"), "Don't show 0 when usage couldn't load.",
          dict(status="error"), "Do say it couldn't load and offer Try again."),
         (dict(quotas=_quotas(api=dict(label="API calls"))), "Don't leave out the period.",
          dict(reset_on=True), "Do say the period and when it resets."),
         (dict(CONTENT[1]["m"], sep=","), "Don't format numbers the English way in every language.",
          dict(CONTENT[1]["m"]), "Do group digits the way the locale does.")],
)
