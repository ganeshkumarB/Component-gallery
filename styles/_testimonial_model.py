"""Testimonial cards, covered end to end: one anatomy for a customer quote on a card (the quote, who said it, an
avatar of initials, and optionally their own star rating, a company mark and a link to the source), six looks, every
state and the edge cases of quoting real people honestly. Rendered by render() here and, in the browser, by
src/assets/js/render-testimonial.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <figure class="tst-{look}[ --featured][ --loading]" [lang] [dir]>
            [<div __top>
               [<p __rating> <span __stars aria-hidden> <svg __star[ __star--on]> ×5 </span> <span __sr>Rated 5 out of 5</span> </p>]
               [<span __logo aria-hidden> <svg> <span __logo-name> </span>] </div>]
            <blockquote __quote [lang]>
              <p __text>
              [<details __more [open]> <summary __toggle> <span __closed>Read more</span> <span __opened>Show less</span>
                 <span __sr>: quote from Ines Carvalho</span> </summary> <p __text> </details>]
            </blockquote>
            <figcaption __by>
              [<span __avatar aria-hidden>IC</span>]
              <span __who> <span __name> [<span __meta> <span __role>[, <span __company>] </span>] </span>
              [<a __source href> Read the case study <span __sr>: Fernhill Logistics</span> </a>]
            </figcaption>
          </figure>
Loading: <figure --loading> <div __bones aria-busy="true"> <span __bone aria-hidden> ×4 </div> <p __sr role="status"> </figure>
A row (the equal-height edge): <ul __grid> <li __cell> <figure …> </li> … </ul>
No script: "Read more" is a native <details>, so the browser reports it expanded or collapsed and opens it for find
in page. The card itself is not a link: only Read more and the source link take focus.
"""
import html as _h
import re as _re

STAR = '<path d="M12 3.2l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.6l-5.3 2.9 1.1-5.9-4.4-4.1 6-.8z"/>'
MARK = '<path d="M3 18 12 4l9 14z"/><path d="M8 18l4-6 4 6"/>'
SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linejoin="round">{p}</svg>'
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"


def svg(path, size, width, cls=""):
    return (SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{w}", width).replace("{p}", path))


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg card fill, --_fg ink, --_mut muted ink, --_bd edge,
# --_bw edge width, --_r corner, --_sh shadow, --_pad padding, --_qs / --_ql / --_qw the quote's size, line height and
# weight, --_star filled stars, --_ring focus, --_ar / --_avbg / --_avfg the avatar's corner, fill and ink).
# feat: the same variables, re-set on the featured card. extra: further rules, {c} = the look. forced: more rules
# inside the forced-colors block.
_QUOTE_MARK = ('.{c}__quote::before { content: "\\201C"; content: "\\201C" / ""; display: block; height: %s; color: var(--accent, #2f62e8); '
               'font-family: Georgia, "Times New Roman", serif; font-size: %s; font-weight: 700; line-height: 1; }')
LOOKS = [
    dict(id="classic", name="Classic", family="Classic",
         vars="--_sh: 0 1px 2px rgba(16, 24, 40, .04);",
         feat="--_bd: var(--accent, #2f62e8); --_bw: 2px; --_sh: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)); --_qs: 18px; --_ql: 27px; --_qw: 500;",
         extra=[_QUOTE_MARK % ("22px", "44px")],
         note="A white card with a quiet edge, a small accent quote mark and the person at the bottom. The featured card gets a 2px accent edge and larger type. The reference card for a customers page or a grid of quotes."),
    dict(id="rule", name="Side rule", family="Minimal",
         vars="--_bg: transparent; --_bd: var(--accent, #2f62e8); --_r: 0; --_qs: 18px; --_ql: 28px; --_qw: 500; --_avbg: var(--bg-2, #f4f5f7); --_avfg: var(--fg, #111318);",
         feat="--_qs: 22px; --_ql: 32px;",
         extra=[".{c} { border-width: 0; border-inline-start-width: 3px; padding-block: calc(4px * var(--_k)); padding-inline-end: 0; }",
                ".{c}--featured { border-inline-start-width: 6px; }"],
         note="No box: an accent rule at the start edge and the quote in larger type, like a pull quote in an article. For docs, blog posts and long pages where a card would interrupt the text."),
    dict(id="bubble", name="Speech bubble", family="Bubble",
         vars="--_bg: transparent; --_bd: transparent; --_bw: 0px; --_pad: 0px; --_bub: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #ffffff)); --_bubfg: var(--fg, #111318);",
         feat="--_bub: var(--accent, #2f62e8); --_bubfg: var(--on-accent, #ffffff); --_qs: 17px; --_ql: 26px; --_qw: 500;",
         extra=[".{c}__quote { padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border: 1px solid transparent; border-radius: 16px; border-end-start-radius: 4px; background: var(--_bub); color: var(--_bubfg); }",
                '.{c}__quote::after { content: ""; position: absolute; inset-block-start: 100%; inset-inline-start: 16px; border: 8px solid transparent; border-block-start-color: var(--_bub); }',
                ".{c}__toggle:focus-visible { outline-color: currentColor; }"],
         forced=".{c}__quote { border-color: CanvasText; } .{c}--featured .{c}__quote { border: 3px solid Highlight; } .{c}__quote::after { display: none; }",
         note="The quote sits in a tinted bubble whose tail points at the person below it, so it reads as speech. The featured bubble is filled with the accent. For sign-up pages, chats and community pages."),
    dict(id="editorial", name="Editorial", family="Serif",
         vars="--_bg: transparent; --_bd: transparent; --_bw: 0px; --_pad: 8px; --_qs: 20px; --_ql: 30px;",
         feat="--_qs: 26px; --_ql: 36px;",
         extra=[".{c} { align-items: center; text-align: center; }",
                '.{c}__quote { justify-items: center; font-family: Georgia, "Times New Roman", serif; }',
                _QUOTE_MARK % ("34px", "72px"),
                ".{c}__top { justify-content: center; } .{c}__logo { margin-inline-start: 0; }",
                ".{c}__by { grid-template-columns: minmax(0, 1fr); justify-items: center; }",
                ".{c}__source, .{c}__toggle { justify-self: center; align-self: center; }",
                ".{c}--featured { border-block: 1px solid var(--line, #e5e7eb); padding-block: calc(24px * var(--_k)); }"],
         note="A centred serif quote under a large quote mark, with the person centred below. The featured one is larger and set between two hairlines. One per section, on a landing page or a case study."),
    dict(id="inverted", name="Inverted", family="Inverted",
         vars=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_bd: transparent; --_r: 16px; "
               "--_ring: var(--bg, #ffffff); --_avbg: color-mix(in srgb, var(--bg, #ffffff) 18%, var(--fg, #111318)); --_avfg: var(--bg, #ffffff); --_sh: var(--shadow-lg, 0 12px 32px rgba(16, 24, 40, 0.14));"),
         feat=("--_bg: var(--accent, #2f62e8); --_fg: var(--on-accent, #ffffff); --_mut: var(--on-accent, #ffffff); --_ring: var(--on-accent, #ffffff); "
               "--_avbg: var(--on-accent, #ffffff); --_avfg: var(--accent, #2f62e8); --_qs: 18px; --_ql: 27px; --_qw: 500;"),
         extra=[".{c}__source:focus-visible, .{c}__toggle:focus-visible { outline-offset: 3px; }"],
         note="The page's colours swapped: a dark card on a light page, a light one on a dark page. Fill and ink both come from the tokens, so they always flip together. The featured card is filled with the accent."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_sh: 4px 4px 0 var(--fg, #111318); --_ar: 0; "
               "--_avbg: var(--fg, #111318); --_avfg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_qs: 15px; --_ql: 24px;"),
         feat="--_bg: #ffd23f; --_fg: #111318; --_mut: #3d4048; --_bd: #111318; --_sh: 6px 6px 0 #111318; --_ring: #111318; --_avbg: #111318; --_avfg: #ffd23f; --_qw: 700;",
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }'],
         note="Monospace on a cream card in a 2px frame with a hard shadow; the featured card is yellow with dark ink in both themes. Loud on purpose: a product with a personality."),
]
FAMILIES = ["Classic", "Minimal", "Bubble", "Serif", "Inverted", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 16px; --_sh: none; --_pad: 24px; "
        "--_qs: 16px; --_ql: 24px; --_qw: 400; --_star: var(--_fg); --_ring: var(--accent, #2f62e8); --_ar: 50%; "
        "--_avbg: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); --_avfg: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318));")


def look_css(L):
    c = f"tst-{L['id']}"
    ring = "outline: 2px solid var(--_ring); outline-offset: 2px;"
    link = ("display: inline-flex; align-items: center; min-height: 24px; border-radius: 2px; color: inherit; font-family: inherit; font-size: 13px; font-weight: 600; "
            "line-height: 20px; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; transition: color .15s;")
    lines = [
        f".{c} {{ --_k: var(--density, 1); {_DEF} {L['vars']} position: relative; display: flex; flex-direction: column; gap: calc(16px * var(--_k)); "
        f"box-sizing: border-box; width: 100%; max-width: 360px; margin: 0; padding: calc(var(--_pad) * var(--_k)); border: var(--_bw) solid var(--_bd); border-radius: var(--_r); "
        f"background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}--featured {{ {L['feat']} }}",
        # the person's own rating and their company's mark, above the quote
        f".{c}__top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; }}",
        f".{c}__rating {{ display: inline-flex; margin: 0; }} .{c}__stars {{ display: inline-flex; gap: 2px; }}",
        f".{c}__star {{ color: var(--_mut); }} .{c}__star--on {{ color: var(--_star); fill: currentColor; }}",
        f".{c}__logo {{ display: inline-flex; align-items: center; gap: 6px; margin-inline-start: auto; color: var(--_mut); font-size: 13px; font-weight: 700; line-height: 20px; }}",
        # the quote: only the person's words, and Read more for the rest of a long one
        f".{c}__quote {{ position: relative; display: grid; gap: calc(8px * var(--_k)); min-width: 0; margin: 0; padding: 0; border: 0; font-size: var(--_qs); font-weight: var(--_qw); line-height: var(--_ql); overflow-wrap: break-word; }}",
        f".{c}__text {{ margin: 0; }}",
        f".{c}__more {{ display: flex; flex-direction: column; gap: calc(8px * var(--_k)); }}",
        f".{c}__more[open] > .{c}__toggle {{ order: 1; }}",
        f".{c}__toggle {{ align-self: flex-start; list-style: none; {link} }}",
        f".{c}__toggle::-webkit-details-marker {{ display: none; }}",
        f".{c}__opened {{ display: none; }} .{c}__more[open] .{c}__opened {{ display: inline; }} .{c}__more[open] .{c}__closed {{ display: none; }}",
        # who said it: pinned to the bottom, so captions line up across a row of cards
        f".{c}__by {{ display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: calc(8px * var(--_k)) calc(12px * var(--_k)); margin-block-start: auto; }}",
        f".{c}__avatar {{ display: grid; place-items: center; box-sizing: border-box; width: calc(40px * var(--_k)); height: calc(40px * var(--_k)); border-radius: var(--_ar); background: var(--_avbg); color: var(--_avfg); font-size: 14px; font-weight: 600; line-height: 1; }}",
        f".{c}__who {{ display: grid; min-width: 0; }} .{c}__who:first-child {{ grid-column: 1 / -1; }}",
        f".{c}__name {{ font-weight: 600; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__meta {{ color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__source {{ grid-column: 1 / -1; justify-self: start; {link} }}",
        f".{c}__source:hover, .{c}__toggle:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__source:active, .{c}__toggle:active {{ color: var(--_mut); text-decoration-thickness: 2px; }}",
        f".{c}__source:focus-visible, .{c}__toggle:focus-visible {{ {ring} }}",
        f".{c}__sr {{ {_HIDE} }}",
        # loading: bones at the card's size, hidden from screen readers, with one sentence said instead
        f".{c}__bones {{ display: grid; gap: calc(10px * var(--_k)); }}",
        f".{c}__bone {{ display: block; height: 12px; overflow: hidden; border-radius: 6px; background: color-mix(in srgb, var(--_fg) 16%, transparent); animation: {c}-wait 1.4s ease-in-out infinite alternate; }}",
        # an empty card has no words to give it a width where its container shrinks to fit: two invisible, widely spaced blanks do
        f'.{c}__bone:first-child::before {{ content: "\\00a0 \\00a0"; word-spacing: 360px; }}',
        f".{c}__bone--short {{ width: 62%; }} .{c}__bone--by {{ width: 44%; height: calc(40px * var(--_k)); margin-block-start: calc(10px * var(--_k)); border-radius: 8px; }}",
        f"@keyframes {c}-wait {{ to {{ opacity: .45; }} }}",
        # a row of cards: equal heights, and each card fills its cell
        f".{c}__grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr)); gap: calc(16px * var(--density, 1)); box-sizing: border-box; width: 880px; max-width: 100%; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__cell {{ display: flex; min-width: 0; }} .{c}__cell > .{c} {{ flex: 1 1 auto; max-width: none; }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    lines += [
        # phones: large quote type steps down; on touch screens the two links are 44px tall
        f"@media (max-width: 480px) {{ .{c}__quote {{ font-size: min(var(--_qs), 18px); line-height: min(var(--_ql), 27px); }} }}",
        f"@media (pointer: coarse) {{ .{c}__source, .{c}__toggle {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bone {{ animation: none; }} .{c}__source, .{c}__toggle {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}--featured {{ border-color: Highlight; }} .{c}__avatar {{ border: 1px solid CanvasText; }} "
        f".{c}__star {{ color: CanvasText; }} .{c}__bone {{ background: GrayText; }} .{c}__source:focus-visible, .{c}__toggle:focus-visible {{ outline-color: Highlight; }} "
        f"{L.get('forced', '').replace('{c}', c)} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every person and company here is invented. In a product, use real, attributable quotes with the person's permission.
BASE = dict(
    quote="Month-end used to take us nine working days. With approvals and the audit trail in one place, we close in four.",
    more="The part I didn't expect was the handover. When a colleague went on leave, her open items, notes and receipts were all there, and nobody had to ask what was waiting on whom.",
    name="Ines Carvalho", initials="IC", role="Finance Operations Lead", company="Fernhill Logistics", sep=", ", logo_text="Fernhill",
    rating=0, rating_text="Rated {n} out of 5",
    more_label="Read more", less_label="Show less", toggle_sr=": quote from {name}",
    source_text="Read the case study", source_sr=": {who}", source_href="#case-study",
    loading_text="Loading customer quote…",
    avatar_on=True, company_on=True, logo_on=False, source_on=True, long=False, open=False, featured=False, loading=False, quote_lang="",
)


def esc(s):
    return _h.escape(str(s))


def _card(c, m, ind=""):
    """One card as lines, indented by ind."""
    mods = (f" {c}--featured" if m.get("featured") else "") + (f" {c}--loading" if m.get("loading") else "")
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'{ind}<figure {" ".join(attrs)}>']
    if m.get("loading"):
        out.append(f'{ind}  <div class="{c}__bones" aria-busy="true">')
        for mod in ("", "", f" {c}__bone--short", f" {c}__bone--by"):
            out.append(f'{ind}    <span class="{c}__bone{mod}" aria-hidden="true"></span>')
        out += [f"{ind}  </div>", f'{ind}  <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>', f"{ind}</figure>"]
        return out
    company = m["company"] if m.get("company_on") else ""
    n = max(0, min(5, int(m.get("rating") or 0)))
    logo = bool(m.get("logo_on")) and bool(company)
    if n or logo:
        out.append(f'{ind}  <div class="{c}__top">')
        if n:
            stars = "".join(svg(STAR, 16, "1.5", f"{c}__star" + (f" {c}__star--on" if i < n else "")) for i in range(5))
            out.append(f'{ind}    <p class="{c}__rating"><span class="{c}__stars" aria-hidden="true">{stars}</span>'
                       f'<span class="{c}__sr">{esc(m["rating_text"].replace("{n}", str(n)))}</span></p>')
        if logo:
            out.append(f'{ind}    <span class="{c}__logo" aria-hidden="true">{svg(MARK, 20, "2")}<span class="{c}__logo-name">{esc(m["logo_text"])}</span></span>')
        out.append(f"{ind}  </div>")
    ql = f' lang="{m["quote_lang"]}"' if m.get("quote_lang") else ""
    out.append(f'{ind}  <blockquote class="{c}__quote"{ql}>')
    out.append(f'{ind}    <p class="{c}__text">{esc(m["quote"])}</p>')
    if m.get("long") and m["more"]:
        out.append(f'{ind}    <details class="{c}__more"{" open" if m.get("open") else ""}>')
        out.append(f'{ind}      <summary class="{c}__toggle"><span class="{c}__closed">{esc(m["more_label"])}</span><span class="{c}__opened">{esc(m["less_label"])}</span>'
                   f'<span class="{c}__sr">{esc(m["toggle_sr"].replace("{name}", m["name"]))}</span></summary>')
        out.append(f'{ind}      <p class="{c}__text">{esc(m["more"])}</p>')
        out.append(f"{ind}    </details>")
    out.append(f"{ind}  </blockquote>")
    out.append(f'{ind}  <figcaption class="{c}__by">')
    if m.get("avatar_on") and m["initials"]:
        out.append(f'{ind}    <span class="{c}__avatar" aria-hidden="true">{esc(m["initials"])}</span>')
    meta = []
    if m["role"]:
        meta.append(f'<span class="{c}__role">{esc(m["role"])}</span>')
    if company:
        meta.append(f'<span class="{c}__company">{esc(company)}</span>')
    meta = f'<span class="{c}__meta">{esc(m["sep"]).join(meta)}</span>' if meta else ""
    out.append(f'{ind}    <span class="{c}__who"><span class="{c}__name">{esc(m["name"])}</span>{meta}</span>')
    if m.get("source_on"):
        out.append(f'{ind}    <a class="{c}__source" href="{esc(m["source_href"])}">{esc(m["source_text"])}'
                   f'<span class="{c}__sr">{esc(m["source_sr"].replace("{who}", company or m["name"]))}</span></a>')
    out += [f"{ind}  </figcaption>", f"{ind}</figure>"]
    return out


def render(look, m, uid="quote"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts. m["cards"] (a
    list of models) draws a row of cards instead of one. uid is unused (the markup needs no ids) and kept for the
    page's calling convention."""
    m = {**BASE, **m}
    c = f"tst-{look['id']}"
    if not m.get("cards"):
        return "\n".join(_card(c, m))
    outer = {k: v for k, v in m.items() if k != "cards"}
    out = [f'<ul class="{c}__grid">']
    for x in m["cards"]:
        out += [f'  <li class="{c}__cell">'] + _card(c, {**outer, **x}, "    ") + ["  </li>"]
    out.append("</ul>")
    return "\n".join(out)


def named(html):
    """Every card is a figure whose blockquote holds words and whose caption names the person (or says it's
    loading); a rating says its number in text, and Read more and the source link have text."""
    figs = _re.findall(r"<figure .*?</figure>", html, flags=_re.S)
    for f in figs:
        if "--loading" in f.split(">")[0]:
            if not _re.search(r'role="status">[^<\s]', f):
                return False
            continue
        if not _re.search(r'<blockquote [^>]*>\s*<p class="[^"]*__text">[^<\s]', f):
            return False
        if not _re.search(r'<figcaption .*__name">[^<\s]', f, flags=_re.S):
            return False
        if "__stars" in f and not _re.search(r'__sr">[^<]*\d[^<]*</span></p>', f):
            return False
        if "<summary" in f and not _re.search(r'__closed">[^<\s]', f):
            return False
        if "<a " in f and not _re.search(r'<a class="[^"]*__source" href="[^"]+">[^<\s]', f):
            return False
    return bool(figs)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("--featured", "__star--on", "[open]", "__toggle", "__source", ":hover", ":active", "focus-visible", "__bone", "__grid",
                "margin-block-start: auto", "max-width: 480px", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="expanded", name="Expanded", m=dict(long=True, open=True)),
    dict(id="featured", name="Featured", m=dict(featured=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "expanded", "featured", "loading")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        long=True,
        quote="Before this we ran month-end across four spreadsheets, a shared inbox and a lot of goodwill, and it took nine working days on a good month and twelve on a bad one.",
        more="Now approvals, receipts and the audit trail sit in one place, we close in four days, and the auditors asked for half as many documents as last year.",
        name="Ines Carvalho-Montenegro", role="Finance Operations Lead, Europe and Middle East", company="Fernhill Logistics and Warehousing Group")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de",
        quote="Der Monatsabschluss hat uns früher neun Arbeitstage gekostet. Seit Freigaben und Prüfprotokoll an einem Ort liegen, schaffen wir ihn in vier.",
        more="Womit ich nicht gerechnet hatte, war die Übergabe. Als eine Kollegin im Urlaub war, lagen ihre offenen Posten, Notizen und Belege bereit, und niemand musste nachfragen.",
        name="Jonas Weber", initials="JW", role="Leiter Finanzbuchhaltung", company="Fernhill Logistik", rating_text="Bewertet mit {n} von 5",
        more_label="Weiterlesen", less_label="Weniger anzeigen", toggle_sr=": Zitat von {name}",
        source_text="Fallstudie lesen", loading_text="Kundenstimme wird geladen…")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl",
        quote="كان إقفال الشهر يستغرق منا تسعة أيام عمل. الآن بعد أن صارت الموافقات وسجل التدقيق في مكان واحد، ننتهي في أربعة أيام.",
        more="ما لم أتوقعه هو سهولة التسليم. عندما ذهبت زميلتي في إجازة، كانت بنودها المفتوحة وملاحظاتها وإيصالاتها كلها موجودة، ولم يضطر أحد إلى السؤال.",
        name="ليلى حداد", initials="ل ح", role="مديرة العمليات المالية", company="فيرنهيل للخدمات اللوجستية", sep="، ", logo_text="فيرنهيل",
        rating_text="التقييم {n} من 5", more_label="اقرأ المزيد", less_label="عرض أقل", toggle_sr=": اقتباس {name}",
        source_text="اقرأ دراسة الحالة", loading_text="جارٍ تحميل رأي العميل…")),
]

CONTROLS = [
    dict(id="rating", name="Their rating", default="none", options=[
        dict(id="none", name="None", m={}),
        dict(id="five", name="5 stars", m=dict(rating=5)),
        dict(id="four", name="4 stars", m=dict(rating=4))]),
]

PARTS = [
    dict(id="avatar", name="Avatar", on=True, m=dict(avatar_on=True), off=dict(avatar_on=False)),
    dict(id="company", name="Company", on=True, m=dict(company_on=True), off=dict(company_on=False)),
    dict(id="logo", name="Company mark", m=dict(logo_on=True)),
    dict(id="source", name="Source link", on=True, m=dict(source_on=True), off=dict(source_on=False)),
    dict(id="more", name="Read more (long quote)", m=dict(long=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Quote and name", "the words and who said them")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(rating=5, logo_on=True, long=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__rating": "left", "__logo": "right", "__quote": "left", "__toggle": "right", "__avatar": "left", "__name": "right", "__meta": "right", "__source": "left"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the rating control, then state, then the parts switched on.
    The page's render-testimonial.js composes the same way; tools/check.py compares the two."""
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
    """What render-testimonial.js needs to render exactly as render() does."""
    return dict(base=BASE, star=STAR, mark=MARK, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
SHORT = dict(quote="Setup took one afternoon.", name="Daniel Okoye", initials="DO", role="IT Manager", company="Copperline Studio", logo_text="Copperline")
SOLO = dict(quote="I send invoices from my phone between jobs, and I'm paid about a week sooner than before.",
            name="Mei-Ling Tan", initials="MT", role="Freelance bookkeeper", company_on=False)
FRENCH = dict(quote_lang="fr", quote="La clôture mensuelle nous prenait neuf jours ouvrés. Aujourd'hui, quatre suffisent.",
              name="Camille Besson", initials="CB", role="Finance Director", company="Atelier Brume", logo_text="Brume")
EDGES = [
    dict(id="quote-semantics", title="A quote and who said it", why="A quote set as a styled paragraph is just text to a screen reader: nothing says where the person's words end and the page's begin, or whose they are.",
         rule="Each card is a <figure>. The <blockquote> holds only the person's words (and Read more for the rest of them); the name, role and company are its <figcaption>. The quote mark is drawn with CSS and has an empty text alternative, so it is never read out.",
         ms=[{}]),
    dict(id="long-quote", title="Long quotes", why="Real quotes run to a paragraph, and a card that cuts them with an ellipsis hides the person's words, sometimes the part that changes the meaning.",
         rule="Show the first sentences as they were said and put the rest in a native <details>: Read more opens it in place, the browser reports it expanded or collapsed, and find in page opens it too. Split between sentences; never trim or reword.",
         ms=[dict(long=True), dict(long=True, open=True)]),
    dict(id="short-quote", title="Short quotes", why="Three words in a card built for three lines leave a hole, and stretching the type to fill it makes one card shout.",
         rule="The card hugs a short quote at the same type size. In a row the caption stays pinned to the bottom, so short and long cards still line up.",
         ms=[SHORT]),
    dict(id="no-avatar", title="No photo, or no avatar", why="Many customers won't give a photo, and a stock photo beside a real name is a small lie.",
         rule="The avatar is the person's initials, hidden from screen readers because the name is beside it; never an invented face. With no avatar the name and role move to the start edge and nothing else shifts.",
         ms=[{}, dict(avatar_on=False)]),
    dict(id="no-company", title="No company", why="Freelancers and private customers have no company, and an empty slot or a dangling comma looks broken.",
         rule="Without a company the caption is the name and what they do, with no separator after it and no company mark; the source link is then named with the person.",
         ms=[SOLO]),
    dict(id="rating", title="Their own rating", why="Five yellow stars mean nothing to a screen reader, and stars that are an average from elsewhere, shown as if this person gave them, mislead.",
         rule="Stars are the rating this person gave, hidden from screen readers, followed by hidden text: “Rated 4 out of 5”. Filled and empty stars differ in shape, not only colour. Show a rating below five as it is.",
         ms=[dict(rating=5), dict(rating=4)]),
    dict(id="logo", title="A company mark", why="A logo repeats the company's name; announced as well as the caption, it is read twice, and a logo with no name beside it is a picture nobody can check.",
         rule="The mark sits at the end of the top row, hidden from screen readers because the caption names the company in text. It never stands in for the name, and it isn't shown when there is no company.",
         ms=[dict(logo_on=True, rating=5)]),
    dict(id="source-link", title="Where it was said", why="A quote with no source can't be checked, and readers have learned to distrust praise that leads nowhere.",
         rule="Link to where the quote comes from: a case study, a public review, a recorded talk. The link says what it opens and is named with the company for screen readers (“Read the case study: Fernhill Logistics”). The card is not one big link, so the quote can still be selected and copied.",
         ms=[{}]),
    dict(id="quote-language", title="A quote in another language", why="French read with an English voice is hard to follow, and a translation shown as the person's own words puts words in their mouth.",
         rule="Keep the quote as it was said and set lang on the <blockquote> (lang=\"fr\"), so screen readers switch voice and hyphenation follows the language. If you translate it, say so in the caption.",
         ms=[FRENCH]),
    dict(id="invented-people", title="Invented people, real rules", why="Sample testimonials get shipped. A made-up person with a made-up “Verified” badge on a live site is a fake review.",
         rule="Every name and company in these demos is invented. In a product, use real quotes from people who agreed to be named, keep their words and meaning, and add no “verified” badge unless something real stands behind it.",
         ms=[SHORT, SOLO]),
    dict(id="equal-height", title="A row of cards", why="Quotes differ in length, so cards in a row end at different heights and the names sit on a ragged line.",
         rule="In a grid each card fills its cell (the row is as tall as its longest quote) and the caption is pushed to the bottom with margin-block-start: auto, so names line up. Columns are auto-fit: three, two or one as space allows, in the same order.",
         ms=[dict(cards=[SHORT, dict(rating=5), dict(SOLO, source_on=False)])]),
    dict(id="translation", title="30% longer when translated", why="German runs 30–40% longer, role titles become compounds, and “Read more” doubles in length.",
         rule="The quote, name, role and links wrap; nothing has a fixed height. The star rating's hidden text and both link names are translated with the rest; set lang on the figure.",
         ms=[dict(_DE, long=True, rating=5)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the avatar sits on the right, text aligns right and a rule or a bubble's tail drawn with left and right ends up on the wrong side.",
         rule="The card uses logical properties (inline-start, margin-inline-start), so dir=\"rtl\" mirrors the avatar, the side rule, the bubble's tail and the company mark with nothing else to change.",
         ms=[dict(_AR, long=True, rating=5, logo_on=True)]),
    dict(id="narrow", title="Narrow columns", why="In a 240px sidebar or on a small phone, large quote type breaks into two-word lines and the avatar crowds the name.",
         rule="The card fills the width it gets, up to 360px, and has no fixed height: the quote, the name and the role wrap, the stars and the mark share a row that wraps, and nothing is cut off. On screens under 480px large quote type steps down to 18px; on touch screens Read more and the source link are 44px tall.",
         ms=[dict(width="narrow", rating=5, logo_on=True, long=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a card drawn with a tint loses its edge and a featured card looks like the rest.",
         rule="Under forced-colors: active the card's edge is CanvasText and the featured card's is Highlight (it also keeps its larger type); the avatar gets an edge, stars use CanvasText, and focus rings use Highlight.",
         ms=[dict(featured=True, rating=4)]),
]
EDGES[10]["wide"] = True   # the row needs the full width of the page's edge grid

SPEC = dict(
    use=["A real customer's words about your product, beside the thing they are evidence for: a feature, a plan, a sign-up form.",
         "A customers or case-studies page, as a grid of quotes that link to the full stories.",
         "One featured quote on a landing page, with the person's name, role and company."],
    avoid=[("Praise you wrote yourself, or a quote with no one to attribute it to", "no testimonial: describe the product in your own voice"),
           ("An average score from many reviews", "a rating summary"),
           ("A long customer story", "a case study page, linked from the card"),
           ("A comment the reader can reply to", "a comment thread"),
           ("A person's profile with actions", "a card")],
    anatomy=[("Card", "", "Required", "A <figure>: the quote and its caption are one unit. It fills its column up to 360px."),
             ("Rating", "__rating", "Optional", "The stars this person gave, hidden from screen readers, with the number in hidden text."),
             ("Company mark", "__logo", "Optional", "A drawn mark at the end of the top row; decorative, because the caption names the company."),
             ("Quote", "__quote", "Required", "A <blockquote> with the person's words, unedited. Its quote mark is CSS."),
             ("Read more", "__toggle", "Optional", "The <summary> of a native <details> holding the rest of a long quote; it reads Show less when open."),
             ("Avatar", "__avatar", "Optional", "The person's initials, hidden from screen readers."),
             ("Name", "__name", "Required", "Who said it, in the <figcaption>."),
             ("Role and company", "__meta", "Optional", "What they do and where; the company can be left out."),
             ("Source link", "__source", "Optional", "Where the quote comes from, named with the company for screen readers.")],
    keys=[("Tab / Shift+Tab", "Moves to Read more when the quote is long, then to the source link. The card itself is not a stop."),
          ("Enter or Space", "On Read more: opens the rest of the quote in place, or closes it again. Focus stays on it."),
          ("Enter", "On the source link: follows it.")],
    sr=[("Card", "“Figure. Block quote: Month-end used to take us nine working days… End of block quote. Ines Carvalho, Finance Operations Lead, Fernhill Logistics.”"),
        ("Rating", "“Rated 5 out of 5.” The stars themselves are not read."),
        ("Read more", "“Read more: quote from Ines Carvalho, collapsed.” After Enter: “Show less: quote from Ines Carvalho, expanded”, then the rest of the quote."),
        ("Source link", "“Read the case study: Fernhill Logistics, link.”"),
        ("Loading", "“Loading customer quote…” in place of the card.")],
    responsive=[("Width", "The card fills its container up to 360px; in a grid it fills its cell."),
                ("Phones", "Under 480px of screen width the quote is 18px at most; the top row and the caption wrap."),
                ("Equal height", "Cards in a row stretch to the tallest, and each caption sits at the bottom."),
                ("Zoom 200%", "Text wraps and the card grows; no part has a fixed height."),
                ("Touch", "Read more and the source link are at least 24px tall, 44px where the pointer is coarse."),
                ("High contrast", "The card's edge uses CanvasText, the featured card's Highlight, and focus rings Highlight.")],
    dos=[(dict(name="A happy customer", role="", avatar_on=False, company_on=False, source_on=False), "Don't publish praise that no one can be asked about.",
          {}, "Do name the person, their role and company, with their permission, and link to the source."),
         (dict(rating=5, role="Verified customer", company_on=False, source_on=False), "Don't add a “Verified” label or stars that nothing real stands behind.",
          dict(rating=4), "Do show the rating the person gave, as it is, and where the quote comes from."),
         (dict(quote="Month-end used to take us nine working days… we close in four… the auditors asked for half as many documents!", source_on=False),
          "Don't stitch a quote together from fragments or polish its wording.",
          dict(long=True), "Do quote whole sentences as they were said, and let Read more open the rest.")],
)
