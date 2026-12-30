"""Stat cards (KPI tiles), covered end to end: one anatomy, six looks, static or link tiles, three sizes, the
direction of change and which direction is better, every state and the edge cases real dashboards hit. Rendered by
render() here and, in the browser, by src/assets/js/render-stat.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <article class="stat-{look}[ --link][ --s|--l][ --loading|--error|--empty|--locked|--stale]" aria-labelledby [aria-busy] [dir]>
            <h3 __label id>[<a __link aria-describedby="value delta">]Label[</a>]</h3>
            <p __value id><span __num>$48,210</span>[<span __unit>]</p>   (abbreviated: __num aria-hidden + __sr full figure)
            [<p __delta __delta--good|bad|flat|neutral id><span __change>arrow + word + amount</span> <span __period> [<span __sr>, better]</p>]
            [<svg __spark role="img" aria-label>]
            [<p __foot>Updated 5 min ago</p> | <p __foot __foot--stale>]
            [<a __more>View report<span __sr> for label</span></a>]
          </article>
A row is <ul __row aria-label> of tiles. A whole-tile link is the label's <a>, stretched over the tile with ::after;
Retry and View report sit above it. Loading, failed, empty and hidden tiles keep the label and drop the link. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
         "down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
         "flat": '<path d="M6 12h12"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
         "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'}
# sparkline shapes, drawn in a 120 x 28 box (y grows downwards)
SPARKS = {"up": "0,22 11,20 22,21 33,17 44,18 55,14 66,15 77,11 88,12 99,8 110,7 120,4",
          "down": "0,5 11,7 22,6 33,10 44,9 55,13 66,12 77,16 88,15 99,19 110,20 120,23",
          "flat": "0,14 11,13 22,15 33,14 44,12 55,14 66,15 77,13 88,14 99,15 110,13 120,14"}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: block padding, inline padding, radius (px). vs: the figure's size (px). rules: the look's own CSS, {c} = its class.
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", geo=(20, 20, 16), vs=32, rules=[
        ".{c} { border: 1px solid var(--_line); background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s, background-color .15s; }",
        ".{c}--link:hover { border-color: color-mix(in srgb, var(--_fg) 32%, var(--_line)); }",
        ".{c}--link:active { background: var(--_soft); }"],
     note="The reference tile: a hairline border on the page. Start here for most dashboards; hover darkens the border and nothing moves."),
    dict(id="soft", name="Soft", family="Surface", geo=(20, 20, 16), vs=32, rules=[
        ".{c} { --_soft: var(--bg, #ffffff); background: var(--bg-2, #f4f5f7); transition: box-shadow .15s; }",
        ".{c}__btn { background: var(--bg, #ffffff); }",
        ".{c}__btn:hover:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg, #ffffff)); }",
        ".{c}--link:hover { box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--fg, #111318) 26%, transparent); }",
        ".{c}--link:active { box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--fg, #111318) 26%, transparent); }"],
     note="No border: the tint alone separates tiles. For dense dashboards where a grid of outlines turns into a cage of lines."),
    dict(id="divided", name="Divided", family="Minimal", geo=(4, 20, 0), vs=26, rules=[
        ".{c} { border-inline-start: 1px solid var(--_line); transition: background-color .15s; }",
        ".{c}__label { font-size: calc(12px * var(--_fk)); }",
        ".{c}__row { gap: calc(16px * var(--density, 1)) 0; }",
        ".{c}--link:hover { background: var(--_soft); }",
        ".{c}--link:active { background: color-mix(in srgb, var(--_fg) 8%, var(--_soft)); }"],
     note="No box: a hairline on the start side and a smaller figure. For the key facts in a record page header, where boxes would outweigh the content below."),
    dict(id="editorial", name="Big number", family="Minimal", geo=(14, 0, 0), vs=44, rules=[
        ".{c} { border-top: 2px solid var(--_fg); }",
        ".{c}__value { order: -1; font-weight: 500; letter-spacing: -.03em; }",
        ".{c}__skel--value { order: -1; }",
        ".{c}__label { color: var(--_fg); font-weight: 600; }",
        ".{c}__unit { font-size: calc(16px * var(--_fk)); }",
        ".{c}--link:hover .{c}__value { color: var(--_link); }",
        ".{c}--link:active { scale: .985; }"],  # FG-34: fading to show the press took the text under 4.5:1
     note="The figure leads at 40px with the label under it and a 2px rule on top. For executive summaries and reports where two or three numbers carry the page."),
    dict(id="dark", name="Wallboard", family="Surface", geo=(20, 20, 16), vs=36, rules=[
        ".{c} { --_fg: #eef1f6; --_muted: #a7afbc; --_line: rgba(255, 255, 255, .16); --_soft: rgba(255, 255, 255, .08); --_link: #9db4ff; --_good: #5fd897; --_bad: #ff8b7b; --_warn: #fdb022; background: #11151d; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 12px 32px -14px rgba(0, 0, 0, .5); transition: box-shadow .15s, background-color .15s; }",
        ".{c}__value { font-weight: 500; }",
        ".{c}--link:hover { background: #171c27; box-shadow: 0 0 0 1px rgba(255, 255, 255, .2), 0 16px 36px -14px rgba(0, 0, 0, .6); }",
        ".{c}--link:active { background: #0c0f15; }"],
     note="Its own dark surface and a 34px figure, the same on light and dark pages. For operations wallboards and dark analytics canvases."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(18, 18, 0), vs=32, rules=[
        '.{c} { --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 63%, #807c74); --_line: var(--fg, #111318); --_soft: color-mix(in srgb, var(--bg, #ffffff) 83%, #ad890e); --_link: var(--fg, #111318); --_good: var(--fg, #111318); --_bad: var(--fg, #111318); --_warn: color-mix(in srgb, var(--fg, #111318) 50%, #e35300); border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; transition: transform .1s, box-shadow .1s; }',
        ".{c}__change { border: 1.5px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__delta--good .{c}__change { background: #b9f2c8; color: #111111; }",
        ".{c}__delta--bad .{c}__change { background: #ffc6ba; color: #111111; }",
        ".{c}__delta:is(.{c}__delta--flat, .{c}__delta--neutral) .{c}__change { background: #ebe5d2; color: #111111; }",
        ".{c}--error .{c}__note { color: color-mix(in srgb, var(--fg, #111318) 39%, #fd1101); }",
        ".{c}__more { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); border-radius: 0; background: #ffd23f; color: #111111; }",
        ".{c}__btn:hover:not(:disabled) { background: #ffe07a; color: #111111; }",
        ".{c}--link:hover { transform: translate(-2px, -2px); box-shadow: 7px 7px 0 var(--fg, #111318); }",
        ".{c}--link:active { transform: translate(3px, 3px); box-shadow: 2px 2px 0 var(--fg, #111318); }"],
     note="Cream panel, 2px frame, hard shadow and black-on-pastel change chips that hold up in any theme. For internal tools and brands with a playful voice."),
]
FAMILIES = ["Outline", "Surface", "Minimal", "Playful"]


def look_css(L):
    c = f"stat-{L['id']}"
    py, px, r = L["geo"]
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_vs: {L['vs']}px; --_r: {r}px; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_soft: var(--bg-2, #f4f5f7); --_link: var(--accent, #2f62e8); --_good: var(--success, #067647); --_bad: var(--danger, #b42318); --_warn: var(--warning, #b54708); position: relative; display: flex; flex-direction: column; gap: calc(8px * var(--_k)); box-sizing: border-box; width: 100%; max-width: 320px; min-width: 0; margin: 0; padding: calc({py}px * var(--_k)) calc({px}px * var(--_k)); border-radius: var(--_r); color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; overflow-wrap: break-word; }}",
        # FG-34: muted and good/bad/warning text on a pressed card stays at 4.5:1 (each moved toward the look's text ink)
        f".{c} {{ --_mutedon: color-mix(in srgb, var(--_muted) 70%, var(--_fg)); --_goodon: color-mix(in srgb, var(--_good) 80%, var(--_fg)); --_badon: color-mix(in srgb, var(--_bad) 80%, var(--_fg)); --_warnon: color-mix(in srgb, var(--_warn) 80%, var(--_fg)); }}",
        f".{c}--link:active {{ --_muted: var(--_mutedon); --_good: var(--_goodon); --_bad: var(--_badon); --_warn: var(--_warnon); }}",
        f".{c}__label {{ margin: 0; color: var(--_muted); font-size: calc(13px * var(--_fk)); font-weight: 500; line-height: 1.4; }}",
        # one link per tile, on the label, stretched over the tile: the whole tile is the target
        f".{c}__link {{ color: inherit; text-decoration: none; }}",
        f'.{c}__link::after {{ content: ""; position: absolute; inset: 0; border-radius: var(--_r); }}',
        f".{c}--link {{ cursor: pointer; }}",
        f".{c}--link:hover .{c}__label {{ color: var(--_fg); text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }}",
        f".{c}__link:focus-visible {{ outline: none; }}",
        f".{c}__link:focus-visible::after {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__value {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 4px; margin: 0; color: var(--_fg); font-size: calc(var(--_vs) * var(--_fk)); font-weight: 650; line-height: 1.1; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }}",
        # the figure is isolated left to right so a sign or unit can't jump ends in right-to-left text
        f".{c}__num {{ unicode-bidi: isolate; direction: ltr; white-space: nowrap; }}",
        f".{c}__unit {{ color: var(--_muted); font-size: calc(14px * var(--_fk)); font-weight: 500; letter-spacing: 0; }}",
        f".{c}__mask {{ color: var(--_muted); letter-spacing: .08em; }}",
        f".{c}__delta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 6px; margin: 0; color: var(--_muted); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}__change {{ display: inline-flex; align-items: center; gap: 3px; padding: 2px 7px 2px 5px; border-radius: 999px; background: color-mix(in srgb, currentColor 12%, transparent); font-weight: 600; white-space: nowrap; font-variant-numeric: tabular-nums; }}",
        f".{c}__change svg {{ flex: none; }}",
        f".{c}__delta--good .{c}__change {{ color: var(--_good); }}",
        f".{c}__delta--bad .{c}__change {{ color: var(--_bad); }}",
        f".{c}__delta:is(.{c}__delta--flat, .{c}__delta--neutral) .{c}__change {{ color: var(--_fg); }}",
        f".{c}__spark {{ display: block; width: 100%; height: calc(32px * var(--_k)); margin: calc(2px * var(--_k)) 0; color: var(--_link); overflow: visible; }}",
        f".{c}__foot {{ display: flex; align-items: flex-start; gap: 6px; margin: auto 0 0; padding-top: calc(2px * var(--_k)); color: var(--_muted); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}__foot svg, .{c}__note svg {{ flex: none; margin-top: 1px; }}",
        f".{c}__foot--stale {{ color: var(--_warn); font-weight: 500; }}",
        f".{c}__note {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; color: var(--_muted); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}--error .{c}__note {{ color: var(--_bad); }}",
        f".{c}--empty .{c}__value, .{c}--locked .{c}__value {{ font-weight: 500; }}",
        f".{c}__more {{ position: relative; z-index: 1; display: inline-flex; align-items: center; align-self: flex-start; min-height: 24px; color: var(--_link); font-size: calc(13px * var(--_fk)); font-weight: 500; text-decoration: none; }}",
        f".{c}__more:hover {{ text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__more:active {{ opacity: .75; }}",
        f".{c}__more:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }}",
        f".{c}__btn {{ position: relative; z-index: 1; align-self: flex-start; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding: 0 calc(10px * var(--_k)); border: 1px solid var(--_line); border-radius: 6px; background: transparent; color: var(--_fg); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--_soft); }}",
        f".{c}__btn:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__btn:disabled {{ opacity: .55; cursor: not-allowed; }}",
        f".{c}__skel {{ display: block; height: 12px; border-radius: 4px; background: var(--_soft) linear-gradient(90deg, transparent, color-mix(in srgb, var(--_fg) 7%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f".{c}__skel--value {{ width: 58%; height: calc(var(--_vs) * var(--_fk) * 1.15); }}",
        f".{c}__skel--delta {{ width: 42%; height: 18px; border-radius: 999px; }}",
        f".{c}__skel--foot {{ box-sizing: content-box; width: 50%; height: 12px; margin-top: auto; border-top: 6px solid transparent; background-clip: padding-box; }}",
        f".{c}--loading {{ cursor: progress; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); --_fk: .86; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.15; }}",
        f".{c}--l :is(.{c}__btn, .{c}__more) {{ min-height: 44px; }}",
        # a row of tiles: wraps to fit, every tile as tall as the tallest in its row
        f".{c}__row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr)); gap: calc(12px * var(--density, 1)); width: 100%; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__row > li {{ display: flex; min-width: 0; }}",
        f".{c}__row .{c} {{ flex: 1; max-width: none; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}, .{c}__btn {{ transition: none; }} .{c}--link:hover, .{c}--link:active, .{c}__btn:active:not(:disabled) {{ transform: none; }} .{c}__skel {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__link:focus-visible::after, .{c}__btn:focus-visible, .{c}__more:focus-visible {{ outline-color: Highlight; }} .{c}__change {{ border: 1px solid CanvasText; }} .{c}__skel {{ background: GrayText; }} .{c}__foot--stale, .{c}--error .{c}__note {{ color: CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
ROW = [
    dict(label="Revenue this month", value="$48,210", trend="up", better="up", change_up="Up 12.4%", period="vs last month",
         foot="Updated 5 min ago", href="#revenue"),
    dict(label="Open work orders", value="318", trend="down", better="down", change_down="Down 9.0%", period="vs last week",
         foot="Updated 1 min ago", href="#work-orders"),
    dict(label="Avg. first response", value="42", unit="min", trend="up", better="down", change_up="Up 6 min", period="vs last week",
         foot="Updated 1 min ago", href="#response-time"),
    dict(label="Net cash flow", value="−$18,400", trend="down", better="up", change_down="Down $6,200", period="vs last month",
         foot="Updated today, 06:00", href="#cash-flow"),
]
BASE = dict(label="Monthly recurring revenue", value="$48,210", unit="", full="", trend="up", better="up",
            change_up="Up 12.4%", change_down="Down 3.1%", change_flat="No change", period="vs last month",
            better_word=", better", worse_word=", worse",
            spark_up="Last 12 months: rising, from $31,400 to $48,210", spark_down="Last 12 months: falling, from $52,900 to $48,210",
            spark_flat="Last 12 months: steady, around $48,000",
            foot="Updated 5 min ago", stale_text="Not updated since 06:00. Figures may be behind.",
            href="#mrr", more_text="View report", more_sr=" for {t}",
            loading_text="Loading…", empty_value="No data yet", empty_text="Shows after the first invoice is paid.",
            error_text="Couldn't load. The billing service didn't respond.", retry="Retry", retry_sr=" {t}",
            locked_value="Hidden", locked_text="Only finance admins can see revenue. Ask Priya Nair for access.",
            row_label="Key metrics, Field Operations", row_items=ROW, delta_on=True, foot_on=True)


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid="mrr"):
    """HTML for one look in one state: one tile, or a row of tiles when m has row. m is BASE updated with the
    interaction, size, direction, state, content and parts."""
    m = {**BASE, **m}
    c = f"stat-{look['id']}"
    if m.get("row"):
        out = [f'<ul class="{c}__row" aria-label="{_h.escape(m["row_label"])}">']
        for i, it in enumerate(m["row_items"]):
            out += ["  <li>", tile(c, {**m, **it}, f"{uid}-{i + 1}"), "  </li>"]
        out.append("</ul>")
        return "\n".join(out)
    return tile(c, m, uid)


def tile(c, m, uid):
    e = _h.escape
    busy, err, empty, locked = bool(m.get("loading")), bool(m.get("error")), bool(m.get("empty")), bool(m.get("locked"))
    hold = busy or err or empty or locked  # no figure to show, so nothing to link to
    stale = bool(m.get("stale")) and not hold
    link = m.get("interaction") == "link" and not hold
    trend, better = m.get("trend") or "up", m.get("better") or "up"
    tone = "flat" if trend == "flat" else "neutral" if better == "either" else "good" if trend == better else "bad"
    delta = bool(m.get("delta_on"))
    mods = ""
    if link:
        mods += f" {c}--link"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    for name, on in (("loading", busy), ("error", err), ("empty", empty), ("locked", locked), ("stale", stale)):
        if on:
            mods += f" {c}--{name}"
    attrs = [f'class="{c}{mods}"', f'aria-labelledby="{uid}-label"']
    if busy:
        attrs.append('aria-busy="true"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<article {" ".join(attrs)}>']
    label = e(m["label"])
    if link:
        desc = f"{uid}-value" + (f" {uid}-delta" if delta else "")
        label = f'<a class="{c}__link" href="{e(m["href"])}" aria-describedby="{desc}">{label}</a>'
    out.append(f'  <h3 class="{c}__label" id="{uid}-label">{label}</h3>')
    if busy:
        out += [f'  <span class="{c}__skel {c}__skel--value" aria-hidden="true"></span>',
                f'  <span class="{c}__skel {c}__skel--delta" aria-hidden="true"></span>']
        if m.get("foot_on"):
            out.append(f'  <span class="{c}__skel {c}__skel--foot" aria-hidden="true"></span>')
        out += [f'  <span class="{c}__sr">{e(m["loading_text"])}</span>', "</article>"]
        return "\n".join(out)
    if err:
        out += [f'  <p class="{c}__note">{icon("alert", 14)}<span>{e(m["error_text"])}</span></p>',
                f'  <button class="{c}__btn" type="button">{e(m["retry"])}<span class="{c}__sr">{e(fill(m["retry_sr"], t=m["label"]))}</span></button>',
                "</article>"]
        return "\n".join(out)
    if locked or empty:
        mask, said, note = ("••••••", m["locked_value"], m["locked_text"]) if locked else ("—", m["empty_value"], m["empty_text"])
        out.append(f'  <p class="{c}__value"><span class="{c}__mask" aria-hidden="true">{mask}</span><span class="{c}__sr">{e(said)}</span></p>')
        if note:
            out.append(f'  <p class="{c}__note">{icon("lock", 14) if locked else ""}<span>{e(note)}</span></p>')
        out.append("</article>")
        return "\n".join(out)
    if m.get("full"):
        num = (f'<span class="{c}__num" aria-hidden="true" title="{e(m["full"])}">{e(m["value"])}</span>'
               f'<span class="{c}__sr">{e(m["full"])}</span>')
    else:
        num = f'<span class="{c}__num">{e(m["value"])}</span>'
    unit = f'<span class="{c}__unit">{e(m["unit"])}</span>' if m.get("unit") else ""
    out.append(f'  <p class="{c}__value" id="{uid}-value">{num}{unit}</p>')
    if delta:
        word = m["better_word"] if tone == "good" else m["worse_word"] if tone == "bad" else ""
        period = f' <span class="{c}__period">{e(m["period"])}</span>' if m.get("period") else ""
        said = f'<span class="{c}__sr">{e(word)}</span>' if word else ""
        out.append(f'  <p class="{c}__delta {c}__delta--{tone}" id="{uid}-delta"><span class="{c}__change">{icon(trend, 14)}'
                   f'{e(m["change_" + trend])}</span>{period}{said}</p>')
    if m.get("spark"):
        out.append(f'  <svg class="{c}__spark" role="img" aria-label="{e(m["spark_" + trend])}" viewBox="0 0 120 28" preserveAspectRatio="none">'
                   f'<polyline points="{SPARKS[trend]}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')
    if stale:
        out.append(f'  <p class="{c}__foot {c}__foot--stale">{icon("clock", 14)}<span>{e(m["stale_text"])}</span></p>')
    elif m.get("foot_on") and m.get("foot"):
        out.append(f'  <p class="{c}__foot">{e(m["foot"])}</p>')
    if m.get("more") and not link:
        out.append(f'  <a class="{c}__more" href="{e(m["href"])}">{e(m["more_text"])}<span class="{c}__sr">{e(fill(m["more_sr"], t=m["label"]))}</span></a>')
    out.append("</article>")
    return "\n".join(out)


def named(html):
    """Every tile is named by its label; every button and link has words; every sparkline says its trend."""
    labels = _re.findall(r'<h3 class="[^"]*__label" id="[^"]+">(?:<a [^>]*>)?([^<]*)', html)
    if not labels or not all(x.strip() for x in labels):
        return False
    for tag in _re.findall(r"<(?:button|a) [^>]*>.*?</(?:button|a)>", html):
        if not _re.sub(r"<[^>]+>", "", tag).strip():
            return False
    return all(_re.search(r'aria-label="[^"]+"', s) for s in _re.findall(r"<svg [^>]*role=\"img\"[^>]*>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("--link", "--loading", "--error", "--empty", "--locked", "__foot--stale", "__delta--good", "__delta--bad",
                "__spark", "__row", "__skel", "__btn:disabled", ":hover", "focus-visible", ":active", "--s ", "--l ",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m=dict(interaction="link"), force="hover"),
    dict(id="focus", name="Focus", m=dict(interaction="link"), force="focus"),
    dict(id="pressed", name="Pressed", m=dict(interaction="link"), force="active"),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="empty", name="No data", m=dict(empty=True)),
    dict(id="error", name="Error", m=dict(error=True)),
    dict(id="stale", name="Stale", m=dict(stale=True)),
    dict(id="permission", name="No access", m=dict(locked=True)),
]
PARITY_STATES = ("default", "stale", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        label="Contract revenue recognised this quarter, Northwind Traders and Acme Logistics accounts", value="$9,480,315",
        change_up="Up 1,204.6%", change_down="Down 64.2%", period="vs the same quarter last year, excluding cancelled contracts",
        foot="Updated 5 min ago from the Acme Logistics billing export",
        stale_text="Not updated since 06:00 because the nightly billing export from the finance warehouse has not finished. Figures may be behind.",
        empty_text="Shows after the first invoice on a Northwind Traders or Acme Logistics contract is paid and reconciled.",
        error_text="Couldn't load. The billing service didn't respond within 30 seconds; the other figures on this page are unaffected.",
        locked_text="Only finance admins in the Field Operations workspace can see contract revenue. Ask Priya Nair or Marcus Lee for access.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        label="Monatlich wiederkehrender Umsatz", value="48.210 €", change_up="Anstieg um 12,4 %", change_down="Rückgang um 3,1 %",
        change_flat="Keine Veränderung", period="im Vergleich zum Vormonat", better_word=", besser", worse_word=", schlechter",
        spark_up="Letzte 12 Monate: steigend, von 31.400 € auf 48.210 €", spark_down="Letzte 12 Monate: fallend, von 52.900 € auf 48.210 €",
        spark_flat="Letzte 12 Monate: gleichbleibend, um 48.000 €", foot="Vor 5 Minuten aktualisiert",
        stale_text="Seit 06:00 Uhr nicht aktualisiert. Die Zahlen sind möglicherweise veraltet.", more_text="Bericht anzeigen", more_sr=": {t}",
        loading_text="Wird geladen…", empty_value="Noch keine Daten", empty_text="Erscheint, sobald die erste Rechnung bezahlt ist.",
        error_text="Konnte nicht geladen werden. Der Abrechnungsdienst hat nicht geantwortet.", retry="Erneut versuchen", retry_sr=": {t}",
        locked_value="Verborgen", locked_text="Nur Finanz-Admins sehen den Umsatz. Bitten Sie Priya Nair um Zugriff.",
        row_label="Kennzahlen, Field Operations")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", label="הכנסה חוזרת חודשית", value="48,210 ₪", change_up="עלייה של 12.4%", change_down="ירידה של 3.1%",
        change_flat="ללא שינוי", period="לעומת החודש הקודם", better_word=", שיפור", worse_word=", הרעה",
        spark_up="12 החודשים האחרונים: עלייה, מ־31,400 ₪ ל־48,210 ₪", spark_down="12 החודשים האחרונים: ירידה, מ־52,900 ₪ ל־48,210 ₪",
        spark_flat="12 החודשים האחרונים: יציב, סביב 48,000 ₪", foot="עודכן לפני 5 דקות",
        stale_text="לא עודכן מאז 06:00. ייתכן שהנתונים אינם עדכניים.", more_text="לדוח המלא", more_sr=": {t}",
        loading_text="טוען…", empty_value="אין עדיין נתונים", empty_text="יוצג לאחר תשלום החשבונית הראשונה.",
        error_text="הטעינה נכשלה. שירות החיוב לא הגיב.", retry="ניסיון חוזר", retry_sr=": {t}",
        locked_value="מוסתר", locked_text="רק מנהלי כספים רואים הכנסות. בקשו גישה מפריה נאיר.", row_label="מדדים עיקריים")),
    dict(id="large", name="Large number", m=dict(
        label="Annual contract value", value="$1.2M", full="$1,234,567", change_up="Up 8.2%", change_down="Down 2.5%", period="vs last year",
        spark_up="Last 12 months: rising, from $1,041,000 to $1,234,567", spark_down="Last 12 months: falling, from $1,302,000 to $1,234,567",
        spark_flat="Last 12 months: steady, around $1.23 million", foot="Updated 1 h ago")),
    dict(id="negative", name="Negative value", m=dict(
        label="Net cash flow", value="−$18,400", change_up="Up $4,100", change_down="Down $6,200",
        spark_up="Last 12 months: rising, from −$41,000 to −$18,400", spark_down="Last 12 months: falling, from −$2,300 to −$18,400",
        spark_flat="Last 12 months: steady, around −$18,000", foot="Updated today, 06:00")),
]

CONTROLS = [
    dict(id="interaction", name="Interaction", default="static", options=[
        dict(id="static", name="Static", m={}),
        dict(id="link", name="Link", m=dict(interaction="link"))]),
    dict(id="trend", name="Change", default="up", options=[
        dict(id="up", name="Up", m={}),
        dict(id="down", name="Down", m=dict(trend="down")),
        dict(id="flat", name="None", m=dict(trend="flat"))]),
    dict(id="better", name="Better when", default="up", options=[
        dict(id="up", name="Higher", m={}),
        dict(id="down", name="Lower", m=dict(better="down")),
        dict(id="either", name="Neither", m=dict(better="either"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="delta", name="Change", m={}, off=dict(delta_on=False), on=True),
    dict(id="spark", name="Sparkline", m=dict(spark=True)),
    dict(id="foot", name="Updated line", m={}, off=dict(foot_on=False), on=True),
    dict(id="more", name="Detail link", m=dict(more=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label and value", "name the tile")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(spark=True, more=True)
ANATOMY_BOX = ""  # pins measure against the tile itself
ANATOMY_SIDES = {"__label": "left", "__value": "left", "__delta": "right", "__spark": "right", "__foot": "left", "__more": "left"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-stat.js composes the same way; tools/check.py compares the two."""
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
    """What render-stat.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, sparks=SPARKS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels and figures",
         why="Metric names come from finance and operations teams, not designers; a tile sized for “Revenue” clips “Contract revenue recognised this quarter” or pushes its figure out of line with the tiles beside it.",
         rule="Let the label and the period wrap to as many lines as they need and never truncate them. Keep the figure on one line, and abbreviate it past about seven characters rather than letting it wrap.",
         ms=[dict(CONTENT[0]["m"], spark=True)]),
    dict(id="translation", title="30% longer when translated",
         why="German labels and periods run 30–40% longer, and the figures change shape too: 48.210 € and 12,4 % instead of $48,210 and 12.4%.",
         rule="Size tiles to the grid, not to the English text: the change chip stays whole and the period drops onto its own line beneath it.",
         ms=[dict(CONTENT[1]["m"], more=True)]),
    dict(id="rtl", title="Right-to-left",
         why="In Hebrew and Arabic the tile mirrors, but a figure with a sign or a unit that starts a right-to-left line can come out reversed, so −12.4% reads as 12.4%−.",
         rule="Lay the tile out with logical properties so it mirrors, and isolate each figure (unicode-bidi: isolate; direction: ltr) so its sign and unit stay where the locale's format put them.",
         ms=[dict(CONTENT[2]["m"], more=True)]),
    dict(id="not-colour", title="Not colour alone",
         why="A red or green number means nothing to colour-blind people, on a greyscale printout or in high contrast, and “12.4%” on its own doesn't even say which way it moved.",
         rule="Say the direction in a word and an arrow (“Up 12.4%”) and name the period. Colour adds better or worse, and screen reader text says it in words; the label names the measure, so the direction can be read without the colour.",
         ms=[dict(), dict(trend="down")]),
    dict(id="polarity", title="When up is bad",
         why="Costs, churn, errors and response times are better when they fall; a tile that paints every rise green celebrates a 20% jump in cloud spend.",
         rule="Every metric says which direction is better (higher, lower or neither), and the tone follows that, not the arrow. Metrics with no better direction, such as headcount, stay neutral.",
         ms=[dict(label="Cloud spend", value="$9,870", better="down", change_up="Up 20.3%", foot="Updated 1 h ago"),
             dict(label="Open work orders", value="318", trend="down", better="down", change_down="Down 9.0%", period="vs last week", foot="Updated 1 min ago"),
             dict(label="Field technicians", value="42", better="either", change_up="Up 3", period="vs last quarter", foot="Updated today, 06:00")]),
    dict(id="large", title="Large numbers",
         why="“$1,234,567.89” doesn't fit a tile at dashboard size, and cutting it to “$1,234,5…” misstates it.",
         rule="Abbreviate past about seven characters (Intl.NumberFormat with notation: \"compact\"). Keep the exact figure in screen reader text and a title tooltip, and show it in full on the detail page.",
         ms=[dict(CONTENT[3]["m"], spark=True)]),
    dict(id="negative-zero", title="Negative, zero and no data",
         why="−$18,400, 0 and “no data yet” mean three different things, yet dashboards routinely show all three as a dash, or paint every negative figure red.",
         rule="Write a negative with a real minus sign (−) and keep it. Show zero as 0: it's data. Show a dash only when there is no data, with the reason. Red means worse, never just negative.",
         ms=[dict(CONTENT[4]["m"], trend="down"),
             dict(label="Overdue invoices", value="0", trend="flat", better="down", period="vs last month", foot="Updated 5 min ago"),
             dict(empty=True)]),
    dict(id="locale", title="Locale number formats",
         why="The same figure is $48,210 in the US, 48.210 € in Germany and 48 210 € in France; strings built by hand with commas mislead half your customers.",
         rule="Format every figure, currency and percent with Intl.NumberFormat in the viewer's locale and the record's currency; never glue digits and symbols together by hand.",
         ms=[dict(label="Revenue", period="vs last month"),
             dict(label="Umsatz", value="48.210 €", change_up="Anstieg um 12,4 %", period="ggü. Vormonat", foot="Vor 5 Min. aktualisiert", better_word=", besser"),
             dict(label="Chiffre d'affaires", value="48 210 €", change_up="En hausse de 12,4 %", period="par rapport au mois dernier", foot="Mis à jour il y a 5 min", better_word=", mieux")]),
    dict(id="period", title="Against what?",
         why="“Up 12.4%” could be against yesterday, last month or last year, and month to date against the whole of last month looks like a fall until the last day.",
         rule="Always name the comparison next to the change, and compare like with like: month to date against the same days last month.",
         ms=[dict(label="Revenue, month to date", value="$21,940", change_up="Up 4.8%", period="vs 1–13 November", foot="Updated 5 min ago")]),
    dict(id="sparkline", title="Sparklines",
         why="A sparkline is a picture: read as “image” or skipped, it hides the trend that made someone add it.",
         rule="Give the SVG role=\"img\" and an aria-label that says the shape and the end points (“Last 12 months: rising, from $31,400 to $48,210”). Its colour stays neutral; the change says better or worse.",
         ms=[dict(spark=True), dict(spark=True, trend="down")]),
    dict(id="row", title="A row of tiles",
         why="Four tiles fixed at 25% each squeeze into slivers on a split-screen laptop, and tiles with different content end up different heights.",
         rule="Put tiles in a grid that wraps (repeat(auto-fit, minmax(200px, 1fr))), stretch each to the row's height with the footnote pinned to the bottom, and name the group: a list with an aria-label.",
         ms=[dict(row=True)], wide=True),
    dict(id="one-link", title="The whole tile as a link",
         why="A tile that links its label, its figure and a “View report” gives keyboard and screen reader users three stops to the same page, and a button inside a link is invalid HTML.",
         rule="Make the label the one link and stretch it over the tile; describe the link with the figure and the change (aria-describedby), and drop the separate View report link.",
         ms=[dict(interaction="link", spark=True)]),
    dict(id="stale", title="Stale data",
         why="A pipeline that stopped at 06:00 keeps showing a confident figure, and people decide on yesterday's numbers.",
         rule="Show when the data is from on every tile. When it's older than its usual refresh, swap the footnote for a warning with an icon and the time, and keep the figure visible.",
         ms=[dict(stale=True)]),
    dict(id="error", title="Failed to load",
         why="One failed query blanks a tile or, worse, shows 0, and 0 is a believable number.",
         rule="Keep the tile's place and label, say in words that it couldn't load and why, and offer Retry named with the metric. The other tiles keep working.",
         ms=[dict(error=True)]),
    dict(id="permission", title="No permission",
         why="A dispatcher shouldn't see revenue, but removing the tile reflows the dashboard and leaves people unsure whether the metric exists.",
         rule="Keep the tile and its label, mask the figure (screen readers hear “Hidden”), drop the change and sparkline that would leak it, and say who can see it and how to ask. Remove the tile entirely only when the metric's existence is itself confidential.",
         ms=[dict(locked=True)]),
]

SPEC = dict(
    use=["The few figures a role checks first, at the top of a dashboard: revenue, open work orders, SLA breaches.",
         "The key facts in a record page's header: an account's contract value, open tickets and renewal date.",
         "A figure that needs its change, its trend and how fresh it is, not just its value."],
    avoid=[("Comparing many items across the same measures", "a table"),
           ("A trend people need to read in detail", "a chart"),
           ("A figure with no comparison and nothing to act on", "a description list"),
           ("More than about eight tiles on one screen", "a table or report; keep the tiles that drive decisions")],
    anatomy=[("Label", "__label", "Required", "An <h3> that names the metric; the tile is labelled by it. In a link tile it holds the one link."),
             ("Value", "__value", "Required", "The figure in tabular numbers, formatted for the locale. An abbreviated figure carries the exact one for screen readers."),
             ("Change", "__delta", "Optional", "An arrow, a word and the amount, then the period. Its tone follows whether that direction is better."),
             ("Sparkline", "__spark", "Optional", "Inline SVG with role=\"img\" and a label that says the trend in words."),
             ("Updated line", "__foot", "Optional", "When the data is from. Turns into a warning when it's stale."),
             ("Detail link", "__more", "Optional", "“View report”, named with the metric for screen readers. Left out when the whole tile is a link.")],
    keys=[("Tab", "Moves to the tile's link (or View report, or Retry), then to the next tile. Static tiles aren't Tab stops."),
          ("Enter", "Follows the link."),
          ("Enter or Space", "On Retry, loads the figure again.")],
    sr=[("A tile", "“Monthly recurring revenue, heading level 3. $48,210. Up 12.4% vs last month, better. Updated 5 min ago.”"),
        ("A link tile", "“Monthly recurring revenue, link”, then the figure and the change as its description."),
        ("Abbreviated figure", "“$1,234,567”, not “1.2M”."),
        ("Sparkline", "“Last 12 months: rising, from $31,400 to $48,210, image.”"),
        ("No permission", "“Hidden. Only finance admins can see revenue. Ask Priya Nair for access.”"),
        ("Loading", "The label, then “Loading…”. Announce loading once for the whole dashboard, not per tile.")],
    responsive=[("Grids", "repeat(auto-fit, minmax(200px, 1fr)): four across on a desktop, two on a tablet, one on a phone."),
                ("Narrow tiles", "The label and period wrap; the figure stays on one line. Abbreviate long figures."),
                ("Equal heights", "Tiles stretch to the row; the updated line sits at the bottom."),
                ("Touch", "A link tile is one large target; Retry and View report are at least 24px tall, 44px at size L."),
                ("High contrast", "Every tile keeps a CanvasText border and the change chip an outline; focus shows in Highlight.")],
    dos=[(dict(period=""), "Don't show a change without saying against what.",
          dict(), "Do name the period next to the change."),
         (dict(label="Cloud spend", value="$9,870", change_up="Up 20.3%"), "Don't colour a rising cost as good.",
          dict(label="Cloud spend", value="$9,870", change_up="Up 20.3%", better="down"), "Do say which direction is better, per metric."),
         (dict(empty=True, empty_text=""), "Don't show a bare dash when there's no data.",
          dict(empty=True), "Do say why there's no figure yet."),
         (dict(size="s", spark=True, more=True), "Don't crowd a small tile with every part.",
          dict(size="s"), "Do keep small tiles to the figure and its change.")],
)
