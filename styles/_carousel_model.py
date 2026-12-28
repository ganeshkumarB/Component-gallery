"""Carousels, covered end to end: one anatomy, six looks, one to three slides per view, arrows, dots, a counter,
autoplay with a pause button, loading, every state and the edge cases of content that moves sideways. Rendered by
render() here and, in the browser, by src/assets/js/render-carousel.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <section class="car-{look}[ --1|--2|--3]" aria-roledescription="carousel" aria-label | aria-labelledby [data-autoplay]>
            [<h3 __title id>]
            <ul __track id>                                scroll-snap: swipe, trackpad and Shift+wheel work with no script
              <li __slide role="group" aria-roledescription="slide" aria-label="1 of 5">
                <article __card> <div __media aria-hidden> <div __body> <a __name href> <p __text> </div> </article>
              </li> …
            </ul>
            <div __controls>
              [<button __rotate>]  Pause / Play, first, so it's reached before the slides move again
              <button __arrow __prev aria-controls aria-disabled>  <div __dots> <button __dot aria-current [hidden]> … </div>  [<span __count>]
              <button __arrow __next aria-controls>
            </div>
          </section>
There is a dot for every slide; the ones past the last stop are hidden (three per view over five slides: three stops).
carousel.js moves the track from the arrows and dots, keeps them and the counter in step with scrolling, says the new
position in a polite status after an arrow or dot, and runs autoplay.
"""
import html as _h

SVG = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
       'stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"prev": '<path d="m15 18-6-6 6-6"/>', "next": '<path d="m9 18 6-6-6-6"/>',
         "pause": '<path d="M9 5v14M15 5v14"/>', "play": '<path d="M7 4v16l13-8Z"/>'}


def icon(name):
    return SVG.replace("{p}", ICONS[name])


_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_ART = ["linear-gradient(135deg, #4f46e5, #a855f7)", "linear-gradient(135deg, #0284c7, #16a34a)", "linear-gradient(135deg, #ea580c, #dc2626)",
        "linear-gradient(135deg, #0d9488, #0284c7)", "linear-gradient(135deg, #ca8a04, #ea580c)"]

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# n: slides per view. peek: the next slide shows at the edge. card: a slide's card. radius: card corners.
# arrow / arrow_hover: the arrow buttons. dot / dot_on: a dot and the current one (drawn by ::before).
# layout: "end" (dots at the start, arrows at the end), "center" (prev, dots, next in the middle) or "overlay".
LOOKS = [
    dict(id="classic", name="Classic", family="Cards", n=3, radius="14px", layout="end",
         card="border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         arrow="border: 1px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); color: var(--fg, #111318);",
         arrow_hover="background: var(--bg-2, #f4f5f7);",
         dot="width: 8px; height: 8px; border-radius: 50%; background: var(--muted, #666e7b);",
         dot_on="width: 20px; border-radius: 4px; background: var(--fg, #111318);",
         note="Three cards in a row with the arrows and dots at the end: the shelf of templates, products or articles most apps need."),
    dict(id="peek", name="Peek", family="Cards", n=1, peek=True, radius="16px", layout="center",
         card="border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         arrow="border: 1px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); color: var(--fg, #111318);",
         arrow_hover="background: var(--bg-2, #f4f5f7);",
         dot="width: 8px; height: 8px; border-radius: 50%; background: var(--muted, #666e7b);",
         dot_on="background: var(--accent, #2f62e8); scale: 1.25;",
         note="One slide with the next one peeking in at the edge, so it's plain there's more. Made for phones and narrow panels."),
    dict(id="overlay", name="Overlay", family="Hero", n=1, radius="16px", layout="overlay",
         card="background: #111318; color: #ffffff;",
         arrow="border: 0; border-radius: 50%; background: rgba(255, 255, 255, .92); color: #111318; box-shadow: 0 2px 8px rgba(0, 0, 0, .3);",
         arrow_hover="background: #ffffff;",
         dot="width: 8px; height: 8px; border-radius: 50%; background: rgba(255, 255, 255, .6); box-shadow: 0 0 0 1px rgba(0, 0, 0, .35);",
         dot_on="width: 20px; border-radius: 4px; background: #ffffff;",
         note="One wide slide with its words over the picture, arrows on the sides and dots on the slide: a home-page hero. Keep the words on a dark scrim."),
    dict(id="minimal", name="Minimal", family="Plain", n=2, radius="12px", layout="end", extra=[".{c}__body { padding: 14px 0 4px; }", ".{c}__media { border-radius: 12px; }"],
         card="",
         arrow="border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318);",
         arrow_hover="background: var(--bg-2, #f4f5f7);",
         dot="width: 8px; height: 8px; border-radius: 50%; background: var(--muted, #666e7b);",
         dot_on="background: var(--fg, #111318); scale: 1.25;",
         note="No card edges: pictures and words in two columns, quiet arrows. For editorial pages where the content does the talking."),
    dict(id="soft", name="Soft", family="Plain", n=3, radius="14px", layout="end",
         card="background: var(--bg-2, #f4f5f7);",
         arrow="border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318);",
         arrow_hover="background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7));",
         dot="width: 24px; height: 4px; border-radius: 2px; background: var(--muted, #666e7b);",
         dot_on="width: 36px; background: var(--accent, #2f62e8);",
         note="Tinted cards and segment dots that read as a progress line. Calm enough for a dashboard's “What's new”."),
    dict(id="brutalist", name="Brutalist", family="Playful", n=2, radius="0", layout="end",
         card="border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 4px 4px 0 var(--fg, #111318);",
         arrow="border: 2px solid #111318; border-radius: 0; background: #ffd60a; color: #111111; box-shadow: 3px 3px 0 var(--fg, #111318);",
         arrow_hover="background: #ffe14d;",
         dot="width: 10px; height: 10px; border: 2px solid var(--fg, #111318); box-sizing: border-box; background: transparent;",
         dot_on="background: var(--fg, #111318);",
         note="Hard edges, hard shadows and yellow arrows. Loud on purpose: playful products, one per screen."),
]
FAMILIES = ["Cards", "Hero", "Plain", "Playful"]


def look_css(L):
    c = f"car-{L['id']}"
    A = f".{c}__arrow"
    lines = [
        f".{c} {{ --_n: {L['n']}; --_gap: 16px; position: relative; width: 640px; max-width: 100%; container-type: inline-size; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--1 {{ --_n: 1; }}",
        f".{c}--2 {{ --_n: 2; }}",
        f".{c}--3 {{ --_n: 3; }}",
        f".{c}__title {{ margin: 0 0 16px; font-size: 16px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; }}",
        f".{c}__track {{ display: grid; grid-auto-flow: column; grid-auto-columns: calc((100% - (var(--_n) - 1) * var(--_gap)) / var(--_n)); gap: var(--_gap); margin: -6px; padding: 6px; scroll-padding-inline: 6px; list-style: none; overflow-x: auto; overscroll-behavior-x: contain; scroll-snap-type: x mandatory; scroll-behavior: smooth; scrollbar-width: none; }}",
        f".{c}__track::-webkit-scrollbar {{ display: none; }}",
        f".{c}__slide {{ min-width: 0; scroll-snap-align: start; }}",
        f".{c}__card {{ position: relative; display: flex; flex-direction: column; height: 100%; box-sizing: border-box; border-radius: {L['radius']}; overflow: hidden; {L['card']} transition: box-shadow .15s, translate .15s; }}",
        f".{c}__media {{ aspect-ratio: 16 / 10; background: {_ART[0]}; }}",
    ]
    lines += [f".{c}__slide:nth-child(5n+{i + 1}) .{c}__media {{ background: {g}; }}" for i, g in enumerate(_ART[1:], 1)]
    lines += [
        f".{c}__body {{ display: grid; gap: 4px; padding: 16px 20px 20px; }}",
        f".{c}__name {{ color: inherit; font-weight: 600; line-height: 22px; letter-spacing: -.01em; text-decoration: none; }}",
        f".{c}__name::after {{ content: \"\"; position: absolute; inset: 0; }}",
        f".{c}__card:hover .{c}__name {{ text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__name:focus-visible {{ outline: none; }}",
        f".{c}__card:has(.{c}__name:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__text {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__bar {{ display: block; height: 10px; border-radius: 4px; background: var(--bg-2, #f4f5f7); animation: {c}-pulse 1.4s ease-in-out infinite; }}",
        f".{c}__bar + .{c}__bar {{ width: 70%; margin-top: 6px; }}",
        f".{c}__card--loading .{c}__media {{ background: var(--bg-2, #f4f5f7); animation: {c}-pulse 1.4s ease-in-out infinite; }}",
        f"@keyframes {c}-pulse {{ 50% {{ opacity: .55; }} }}",
        # controls
        f".{c}__controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 16px; }}",
        f".{c}__dots {{ display: flex; flex-wrap: wrap; align-items: center; }}",
        f".{c}__dot {{ display: grid; place-items: center; min-width: 24px; height: 24px; margin: 0; padding: 0 2px; border: 0; background: transparent; cursor: pointer; }}",
        f".{c}__dot::before {{ content: \"\"; display: block; {L['dot']} transition: width .2s, background-color .2s, scale .2s; }}",
        f'.{c}__dot[aria-current="true"]::before {{ {L["dot_on"]} }}',
        f".{c}__dot:hover::before {{ scale: 1.2; }}",
        f".{c}__dot[hidden] {{ display: none; }}",
        f".{c}__count {{ color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f"{A} {{ display: grid; place-items: center; flex: none; width: 36px; height: 36px; margin: 0; padding: 0; cursor: pointer; {L['arrow']} transition: background-color .15s, opacity .15s, scale .1s; }}",
        f"{A}:hover:not([aria-disabled=\"true\"]) {{ {L['arrow_hover']} }}",
        f"{A}:active:not([aria-disabled=\"true\"]) {{ scale: .94; }}",
        f'{A}[aria-disabled="true"] {{ opacity: .4; cursor: not-allowed; }}',
        f".{c}:dir(rtl) {A} svg {{ scale: -1 1; }}",
        f".{c}__rotate {{ display: inline-flex; align-items: center; gap: 6px; min-height: 36px; margin: 0; padding: 0 12px 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; }}",
        f".{c}__rotate:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f"{A}:focus-visible, .{c}__dot:focus-visible, .{c}__rotate:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
    ]
    if L["layout"] == "end":
        lines.append(f".{c}__controls {{ justify-content: flex-end; }} .{c}__rotate {{ margin-inline-end: auto; }}")
    elif L["layout"] == "center":
        lines.append(f".{c}__controls {{ justify-content: center; }}")
    else:  # overlay: arrows on the sides, dots on the slide, words over the picture
        lines += [
            f".{c}__controls {{ position: absolute; inset-inline: 0; inset-block-end: 0; height: 0; margin: 0; }}",
            f".{c}__card {{ justify-content: flex-end; min-height: 260px; }}",
            f".{c}__media {{ position: absolute; inset: 0; aspect-ratio: auto; }}",
            f".{c}__body {{ position: relative; padding: 48px 20px 44px; background: linear-gradient(transparent, rgba(0, 0, 0, .78) 45%); }}",
            f".{c}__name {{ font-size: 18px; line-height: 24px; }}",
            f".{c}__text {{ color: rgba(255, 255, 255, .88); }}",
            f".{c}__prev, .{c}__next {{ position: absolute; inset-block-end: 130px; }}",
            f".{c}__prev {{ inset-inline-start: 12px; }}",
            f".{c}__next {{ inset-inline-end: 12px; }}",
            f".{c}__dots {{ position: absolute; inset-inline: 0; inset-block-end: 10px; justify-content: center; }}",
            f".{c}__count, .{c}__rotate {{ position: absolute; inset-block-end: 12px; inset-inline-end: 14px; color: #ffffff; }}",
            f".{c}__rotate {{ inset-inline-end: auto; inset-inline-start: 14px; border-color: rgba(255, 255, 255, .7); background: rgba(0, 0, 0, .6); }}",
            f".{c}__rotate:hover {{ background: rgba(0, 0, 0, .75); }}",
        ]
    if L.get("peek"):
        lines.append(f".{c}:not(.{c}--2):not(.{c}--3) .{c}__track {{ grid-auto-columns: 84%; }}")
    lines.append(f"@container (max-width: 480px) {{ .{c}__track {{ grid-auto-columns: 84%; }} }}")
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__track {{ scroll-behavior: auto; }} .{c}__card, {A}, .{c}__dot::before {{ transition: none; }} {A}:active:not([aria-disabled=\"true\"]) {{ scale: none; }} .{c}__bar, .{c}__card--loading .{c}__media {{ animation: none; }} }}",
        f'@media (forced-colors: active) {{ .{c}__card {{ border: 1px solid CanvasText; }} {A} {{ border: 1px solid ButtonText; }} .{c}__dot::before {{ forced-color-adjust: none; background: CanvasText; }} .{c}__dot[aria-current="true"]::before {{ background: Highlight; }} .{c}__card:has(.{c}__name:focus-visible) {{ outline-color: Highlight; }} }}',
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Featured templates", slide_label="{i} of {n}", prev_label="Previous slide", next_label="Next slide",
    dots_label="Choose slide", dot_label="Slide {i}", count="{a} of {n}", count_range="{a}–{b} of {n}",
    pause="Pause", play="Play", delay=6000, href="#",
    slides=[dict(name="Sprint planning", text="Plan two weeks of work in an hour."),
            dict(name="Customer journey", text="Map every step from first visit to renewal."),
            dict(name="Weekly report", text="Wins, risks and numbers on one page."),
            dict(name="OKR tracker", text="Goals, key results and who owns them."),
            dict(name="Retrospective", text="What went well, what didn't, what's next.")],
)


def _fmt(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


def render(look, m, uid="carousel"):
    """HTML for one look in one state. m is BASE updated with the view, state, content and parts."""
    m = {**BASE, **m}
    c = f"car-{look['id']}"
    n = int(m.get("view") or look["n"])
    total = len(m["slides"])
    stops = max(1, total - n + 1)
    mods = f" {c}--{m['view']}" if m.get("view") else ""
    attrs = [f'class="{c}{mods}"', 'aria-roledescription="carousel"']
    attrs.append(f'aria-labelledby="{uid}-title"' if m.get("title_on") else f'aria-label="{_h.escape(m["label"])}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("autoplay"):
        attrs.append(f'data-autoplay="{m["delay"]}"')
        if m.get("paused"):
            attrs.append("data-paused")
    out = [f'<section {" ".join(attrs)}>']
    if m.get("title_on"):
        out.append(f'  <h3 class="{c}__title" id="{uid}-title">{_h.escape(m["label"])}</h3>')
    busy = ' aria-busy="true"' if m.get("loading") else ""
    out.append(f'  <ul class="{c}__track" id="{uid}-track"{busy}>')
    for i, s in enumerate(m["slides"], 1):
        lab = _h.escape(_fmt(m["slide_label"], i=i, n=total))
        if m.get("loading"):
            body = f'<div class="{c}__body"><span class="{c}__bar"></span><span class="{c}__bar"></span></div>'
            card = f'<article class="{c}__card {c}__card--loading"><div class="{c}__media" aria-hidden="true"></div>{body}</article>'
        else:
            body = (f'<div class="{c}__body"><a class="{c}__name" href="{m["href"]}">{_h.escape(s["name"])}</a>'
                    f'<p class="{c}__text">{_h.escape(s["text"])}</p></div>')
            card = f'<article class="{c}__card"><div class="{c}__media" aria-hidden="true"></div>{body}</article>'
        out.append(f'    <li class="{c}__slide" role="group" aria-roledescription="slide" aria-label="{lab}">{card}</li>')
    out.append("  </ul>")
    out.append(f'  <div class="{c}__controls">')
    if m.get("autoplay"):
        word, ico = (m["play"], "play") if m.get("paused") else (m["pause"], "pause")
        words = f'data-pause="{_h.escape(m["pause"])}" data-play="{_h.escape(m["play"])}"'
        out.append(f'    <button class="{c}__rotate" type="button" aria-controls="{uid}-track" {words}>{icon(ico)}<span>{_h.escape(word)}</span></button>')
    ctl = f'aria-controls="{uid}-track"'
    out.append(f'    <button class="{c}__arrow {c}__prev" type="button" {ctl} aria-label="{_h.escape(m["prev_label"])}" aria-disabled="true">{icon("prev")}</button>')
    if not m.get("dots_off"):
        out.append(f'    <div class="{c}__dots" role="group" aria-label="{_h.escape(m["dots_label"])}">')
        for i in range(1, total + 1):
            cur = ' aria-current="true"' if i == 1 else ""
            hid = " hidden" if i > stops else ""
            out.append(f'      <button class="{c}__dot" type="button" {ctl} aria-label="{_h.escape(_fmt(m["dot_label"], i=i))}"{cur}{hid}></button>')
        out.append("    </div>")
    if m.get("count_on"):
        t = _fmt(m["count"], a=1, n=total) if n == 1 else _fmt(m["count_range"], a=1, b=n, n=total)
        out.append(f'    <span class="{c}__count">{_h.escape(t)}</span>')
    dis = ' aria-disabled="true"' if stops == 1 else ""
    out.append(f'    <button class="{c}__arrow {c}__next" type="button" {ctl} aria-label="{_h.escape(m["next_label"])}"{dis}>{icon("next")}</button>')
    out.append("  </div>")
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The carousel has a name, every slide says where it is, and both arrows have names."""
    first = html.split("\n", 1)[0]
    region = 'aria-label="' in first or 'aria-labelledby="' in first
    slides = html.count('role="group" aria-roledescription="slide" aria-label="') == html.count("<li ")
    arrows = html.count('aria-label="', html.find("__controls")) >= 2
    return region and slides and arrows


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-visible", "aria-current", "aria-disabled", "scroll-snap", "--1 ", "--2 ", "--3 ",
                "__rotate", "__card--loading", ":dir(rtl)", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="playing", name="Playing", m=dict(autoplay=True)),
    dict(id="paused", name="Paused", m=dict(autoplay=True, paused=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "playing", "loading")

CONTENT = [
    dict(id="long", name="Long titles", m=dict(slides=[
        dict(name="Quarterly business review for enterprise customers", text="Usage, outcomes, renewal risk and the plan for the next quarter, ready for the account team."),
        dict(name="Customer journey across onboarding and renewal", text="Every step from the first visit to the second-year renewal, with owners."),
        dict(name="Weekly report", text="Wins, risks and numbers on one page."),
        dict(name="OKR tracker", text="Goals, key results and who owns them."),
        dict(name="Retrospective", text="What went well, what didn't, what's next.")])),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Empfohlene Vorlagen", slide_label="{i} von {n}", prev_label="Vorherige Folie",
         next_label="Nächste Folie", dots_label="Folie wählen", dot_label="Folie {i}", count="{a} von {n}", count_range="{a}–{b} von {n}",
         pause="Pausieren", play="Abspielen", slides=[
             dict(name="Sprintplanung", text="Zwei Wochen Arbeit in einer Stunde planen."),
             dict(name="Customer Journey", text="Jeden Schritt vom ersten Besuch bis zur Verlängerung abbilden."),
             dict(name="Wochenbericht", text="Erfolge, Risiken und Zahlen auf einer Seite."),
             dict(name="OKR-Tracker", text="Ziele, Schlüsselergebnisse und Verantwortliche."),
             dict(name="Retrospektive", text="Was lief gut, was nicht, was kommt als Nächstes.")])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="قوالب مميزة", slide_label="{i} من {n}", prev_label="الشريحة السابقة",
         next_label="الشريحة التالية", dots_label="اختر شريحة", dot_label="الشريحة {i}", count="{a} من {n}", count_range="{a}–{b} من {n}",
         pause="إيقاف مؤقت", play="تشغيل", slides=[
             dict(name="تخطيط السبرنت", text="خطط لأسبوعين من العمل في ساعة."),
             dict(name="رحلة العميل", text="كل خطوة من أول زيارة حتى التجديد."),
             dict(name="التقرير الأسبوعي", text="الإنجازات والمخاطر والأرقام في صفحة واحدة."),
             dict(name="متتبع الأهداف", text="الأهداف والنتائج الرئيسية ومن يملكها."),
             dict(name="الاستعادة", text="ما نجح وما لم ينجح وما التالي.")])),
]

CONTROLS = [
    dict(id="view", name="Per view", default="auto", options=[
        dict(id="auto", name="Look", m={}),
        dict(id="1", name="1", m=dict(view="1")),
        dict(id="2", name="2", m=dict(view="2")),
        dict(id="3", name="3", m=dict(view="3"))]),
]

PARTS = [
    dict(id="title", name="Visible title", m=dict(title_on=True)),
    dict(id="dots", name="Dots", on=True, m={}, off=dict(dots_off=True)),
    dict(id="count", name="Counter", m=dict(count_on=True)),
    dict(id="autoplay", name="Autoplay", js=True, m=dict(autoplay=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Arrows", "named Previous and Next")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__next", "__next", "")   # hover, focus and press land on the Next arrow
JS = dict(file="carousel.js", parts=["*"], required=True, note="The arrows, dots, counter and autoplay need",
          facts="moves the arrows and dots, keeps them in step with swiping, and runs autoplay with a pause")
ANATOMY_DEMO = dict(title_on=True, count_on=True, autoplay=True, view="2")
ANATOMY_BOX = "__track"
ANATOMY_SIDES = {"__title": "top", "__slide": "top", "__media": "left", "__name": "right", "__rotate": "bottom",
                 "__prev": "bottom", "__dots": "bottom", "__count": "bottom", "__next": "right"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-carousel.js composes the same way; tools/check.py compares the two."""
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
    """What render-carousel.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], n=L["n"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_MANY = [dict(name=f"Template {i}", text="A starting point for your team.") for i in range(1, 13)]
EDGES = [
    dict(id="long-title", title="Long titles", why="Cards in a row get one long title that wraps to three lines while its neighbours take one.",
         rule="Keep titles short; let cards stretch to the tallest one in the row so the edges line up.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German labels push the controls and wrap the slide text.",
         rule="Let the controls wrap under each other on narrow widths, and size slides by the container, not the text.",
         ms=[dict(CONTENT[1]["m"], count_on=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first slide is on the right, Next points left and the track scrolls the other way.",
         rule="Build the track on a grid that follows dir=\"rtl\", flip the arrow icons with :dir(rtl), and scroll with logical directions.",
         ms=[dict(CONTENT[2]["m"], view="2")]),
    dict(id="autoplay", title="Autoplay needs a pause", why="Slides that move by themselves fail WCAG 2.2.2 without a way to stop them, and they take reading time away.",
         rule="Prefer no autoplay. If you must, put a Pause button first, pause on hover and focus, and never start under reduced motion.",
         ms=[dict(autoplay=True), dict(autoplay=True, paused=True)]),
    dict(id="keyboard", title="Keyboard", why="A track only the mouse can move strands keyboard users on the first slide.",
         rule="Arrows and dots are real buttons; Tab moves through each visible slide's link, and focusing one scrolls it into view.",
         ms=[{}]),
    dict(id="screen-reader", title="What a screen reader hears", why="A list of cards with no context says nothing about where you are or that it moves.",
         rule="Name the region with aria-roledescription=\"carousel\", label each slide “2 of 5”, and point the arrows at the track with aria-controls.",
         ms=[dict(title_on=True)]),
    dict(id="announce", title="Announcing the slide", why="Scrolling a track changes nothing in the page, so a live region on the track says nothing when an arrow moves it.",
         rule="After an arrow or a dot, say the new position (“2 of 5: Customer journey”) in a polite status. Say nothing during autoplay.",
         ms=[dict(count_on=True), dict(autoplay=True)]),
    dict(id="swipe", title="Swipe and scroll", why="A carousel that ignores touch and trackpads feels broken on every phone.",
         rule="Use scroll-snap on the track: swiping, trackpads and Shift+wheel move it with no script, and the controls follow along.",
         ms=[dict(view="1")]),
    dict(id="ends", title="The ends", why="A Next button that does nothing at the last slide looks broken; one that wraps silently loses people.",
         rule="Stop at the ends and mark the arrow aria-disabled=\"true\" (it stays focusable). Wrap only while autoplay runs.",
         ms=[{}]),
    dict(id="many-slides", title="Many slides", why="Twelve dots are too small to hit and say nothing about position.",
         rule="Past about seven, drop the dots for a counter (“4 of 12”), or show the slides as a grid instead.",
         ms=[dict(slides=_MANY, dots_off=True, count_on=True, view="3")]),
    dict(id="hidden-content", title="Content people miss", why="Few people go past the first slide, so anything important on slide four is rarely seen.",
         rule="Put the most important item first, never hide something people must act on in a later slide, and link to the full list.",
         ms=[dict(title_on=True, count_on=True)]),
    dict(id="loading", title="While it loads", why="An empty strip that jumps when slides arrive pushes the page around.",
         rule="Render skeleton cards at the final size with aria-busy=\"true\" on the track, then swap in the content.",
         ms=[dict(loading=True)]),
    dict(id="narrow", title="On a phone", why="Three cards squeezed into 320px are unreadable, and arrows are small targets beside a thumb.",
         rule="Show one slide with the next one peeking at the edge; swiping does the work and the arrows can stay small.",
         ms=[dict(view="1", count_on=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop backgrounds, so dots drawn with them vanish and cards lose their edges.",
         rule="Under forced-colors: active, give cards a CanvasText border, draw dots with forced-color-adjust: none and the current one in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Smooth scrolling between slides and autoplay can make people with vestibular disorders feel sick.",
         rule="Under prefers-reduced-motion, slides jump instead of gliding, skeletons hold still, and autoplay doesn't start.",
         ms=[dict(autoplay=True, paused=True)]),
]

SPEC = dict(
    use=["A shelf of similar items people browse: templates, products, articles.",
         "A few highlights on a home page, where the first one carries the message.",
         "Pictures of one thing, such as product photos, on a phone."],
    avoid=[("Content everyone must see", "a list or a grid"),
           ("Comparing items side by side", "a table or cards in a grid"),
           ("Steps of a process", "a stepper"),
           ("Many items to search or filter", "a list with search")],
    anatomy=[("Carousel", "", "Required", "A <section> with aria-roledescription=\"carousel\" and a name."),
             ("Title", "__title", "Optional", "A visible heading; the section is labelled by it. Without it, aria-label names the section."),
             ("Track", "__track", "Required", "A scroll-snap list of slides: swipe, trackpad and Shift+wheel move it with no script."),
             ("Slide", "__slide", "Required", "role=\"group\" with aria-roledescription=\"slide\", named “2 of 5”."),
             ("Card", "__card", "Required", "The slide's content; its title is the one link and covers the card."),
             ("Pause", "__rotate", "Optional", "With autoplay only: first among the controls, Pause and Play in words."),
             ("Arrows", "__arrow", "Required", "Previous and Next buttons with names, aria-controls the track, aria-disabled at the ends."),
             ("Dots", "__dots", "Optional", "One button per stop; the current one is aria-current."),
             ("Counter", "__count", "Optional", "“2 of 5” in words; use it instead of dots past about seven slides.")],
    keys=[("Tab", "Moves through Pause, Previous, the dots and Next, then each slide's link in order."),
          ("Enter or Space", "On an arrow or a dot: moves the carousel. On Pause: stops or restarts autoplay."),
          ("Focus on a slide link", "Scrolls that slide into view."),
          ("Shift+wheel or trackpad", "Scrolls the track; the dots and counter follow.")],
    sr=[("Carousel", "“Featured templates, carousel.”"),
        ("Slide", "“2 of 5, slide.” Then the card's link and text."),
        ("Arrow", "“Next slide, button.” At the end: “Next slide, button, dimmed.”"),
        ("Dot", "“Slide 2, button, current.”"),
        ("Pause", "“Pause, button.” Then “Play, button.” once stopped.")],
    responsive=[("Touch", "Swipe moves the track with scroll-snap; arrows are 36px and dots 24px targets."),
                ("Under 480px", "A container query shows one slide with the next one peeking at the edge, wherever the carousel sits."),
                ("Slides per view", "One, two or three, set with --1, --2 or --3; the slide width follows the container."),
                ("Zoom 200%", "Slides keep their share of the width; text wraps inside each card."),
                ("High contrast", "Cards get CanvasText edges and the current dot draws in Highlight.")],
    dos=[(dict(autoplay=True), "Don't autoplay without a way to stop it…",
          dict(autoplay=True, paused=True), "…do give it a Pause button, and start paused under reduced motion."),
         (dict(slides=_MANY, view="3"), "Don't show a dot for each of twelve slides.",
          dict(slides=_MANY, view="3", dots_off=True, count_on=True), "Do use a counter instead."),
         (dict(dots_off=True), "Don't drop the dots without a counter: nothing says where you are.",
          dict(dots_off=True, count_on=True), "Do keep a counter.")],
)
