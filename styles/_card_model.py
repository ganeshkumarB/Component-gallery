"""Cards, covered end to end: one anatomy, seven looks, three interactions, two layouts, three densities, every
state and the edge cases real product screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-card.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <article class="card-{look}[ --link|--select][ --horizontal][ --s|--l][ --disabled|--loading|--error]" aria-labelledby [dir]>
            [<div __media aria-hidden="true"></div>]
            <div __body>
              <div __header>[<input __check type="checkbox">]<h3 __title id><a __link> | <label __pick> | text</h3>[<button __menu>]</div>
              [<p __meta>]  [<p __text>]  [<p __reason>]  [<ul __tags>]
            </div>
            [<div __footer><button __btn>…</button><button __btn __btn--primary>…</button></div>]
          </article>
A whole-card link is one <a> in the title, stretched over the card with ::after; a selectable card is one
checkbox whose label, the title, is stretched the same way. Buttons inside sit above the stretched area, so
nothing interactive is nested in a link. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"dots": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: padding, radius (px). rules: the look's own CSS, with {c} for its class.
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", geo=(20, 16), rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s, background-color .15s; }",
        ".{c}--link:hover, .{c}--select:hover { border-color: color-mix(in srgb, var(--fg, #111318) 32%, var(--line, #e5e7eb)); }",
        ".{c}--link:active, .{c}--select:active { background: var(--bg-2, #f4f5f7); }"],
     note="The reference card: a hairline border and 20px of padding. Hover darkens the border; nothing moves."),
    dict(id="elevated", name="Elevated", family="Elevated", geo=(20, 16), rules=[
        ".{c} { background: var(--bg, #fff); box-shadow: 0 0 0 1px rgba(0, 0, 0, .05), 0 1px 2px rgba(0, 0, 0, .06), 0 8px 24px -10px rgba(0, 0, 0, .16); transition: box-shadow .18s, transform .18s; }",
        ".{c}--link:hover, .{c}--select:hover { box-shadow: 0 0 0 1px rgba(0, 0, 0, .06), 0 2px 4px rgba(0, 0, 0, .06), 0 18px 36px -12px rgba(0, 0, 0, .22); transform: translateY(-2px); }",
        ".{c}--link:active, .{c}--select:active { transform: none; box-shadow: 0 0 0 1px rgba(0, 0, 0, .06), 0 1px 2px rgba(0, 0, 0, .08); }"],
     note="Three layered shadows read as one soft lift, with a 1px ring so the edge holds on any background. Hover lifts it 2px."),
    dict(id="soft", name="Soft", family="Surface", geo=(20, 16), rules=[
        ".{c} { background: var(--bg-2, #f4f5f7); transition: background-color .15s; }",
        ".{c}__footer { border-top-color: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }",
        ".{c}__tag { background: var(--bg, #fff); }",
        ".{c}--link:hover, .{c}--select:hover { background: color-mix(in srgb, var(--fg, #111318) 7%, var(--bg, #fff)); }",
        ".{c}--link:active, .{c}--select:active { background: color-mix(in srgb, var(--fg, #111318) 11%, var(--bg, #fff)); }"],
     note="No border or shadow: the tint alone separates it. For dashboards where dozens of cards sit together."),
    dict(id="accent", name="Accent edge", family="Surface", geo=(20, 14), rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); border-inline-start: 3px solid var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s; }",
        ".{c}--link:hover, .{c}--select:hover { border-color: color-mix(in srgb, var(--fg, #111318) 30%, var(--line, #e5e7eb)); border-inline-start-color: var(--accent, #2f62e8); }",
        ".{c}--link:active, .{c}--select:active { background: var(--bg-2, #f4f5f7); }"],
     note="A 3px accent edge on the start side: set it per status or category so a column of cards reads at a glance."),
    dict(id="editorial", name="Editorial", family="Minimal", geo=(20, 0), rules=[
        ".{c} { border-top: 2px solid var(--fg, #111318); }",
        ".{c}__body { padding-inline: 0; }",
        ".{c}__footer { padding-inline: 0; }",
        '.{c}__title { font-family: ui-serif, Georgia, serif; font-size: calc(18px * var(--_fk)); font-weight: 600; letter-spacing: -.01em; }',
        ".{c}__tag { padding: 0; background: none; text-transform: uppercase; letter-spacing: .06em; font-size: 11px; }",
        ".{c}--link:hover .{c}__title, .{c}--select:hover .{c}__title { color: var(--accent, #2f62e8); }",
        ".{c}--link:active, .{c}--select:active { scale: .985; }"],  # FG-34: no fade on press (text stays at 4.5:1)
     note="No box at all: a 2px rule on top and a serif title. For articles, reports and resource libraries."),
    dict(id="dark", name="Dark", family="Elevated", geo=(20, 16), rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .1); background: #14161c; color: var(--_fg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .07), 0 12px 32px -12px rgba(0, 0, 0, .5); transition: box-shadow .15s; }",
        ".{c} :is(.{c}__title, .{c}__menu:hover) { color: var(--_fg); }",
        ".{c} :is(.{c}__meta, .{c}__text, .{c}__reason, .{c}__menu) { color: var(--_muted); }",
        ".{c}__tag { background: rgba(255, 255, 255, .08); color: var(--_muted); }",
        ".{c}__footer { border-top-color: var(--_line); }",
        ".{c}__btn { border-color: rgba(255, 255, 255, .16); background: transparent; color: var(--_fg); }",
        ".{c}__btn:hover:not(:disabled) { background: rgba(255, 255, 255, .08); }",
        ".{c}__btn--primary { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__btn--primary:hover:not(:disabled) { background: #a9c1ff; }",
        ".{c}__menu:hover { background: rgba(255, 255, 255, .08); }",
        ".{c}__skel { background-color: rgba(255, 255, 255, .08); background-image: linear-gradient(90deg, transparent, rgba(255, 255, 255, .08), transparent); }",
        ".{c}--link:hover, .{c}--select:hover { box-shadow: 0 0 0 1px rgba(255, 255, 255, .16), 0 16px 36px -12px rgba(0, 0, 0, .6); }",
        ".{c}--link:active, .{c}--select:active { background: #1b1e26; }"],
     note="Its own dark surface and palette, so it reads the same on light and dark pages: media, analytics and canvases."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(20, 0), rules=[
        '.{c} { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; transition: transform .1s, box-shadow .1s; }',
        ".{c} :is(.{c}__title, .{c}__menu) { color: var(--fg, #111318); }",
        ".{c} :is(.{c}__meta, .{c}__text, .{c}__reason) { color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__media { border-bottom: 2px solid var(--fg, #111318); background: repeating-linear-gradient(45deg, #ffd23f 0 12px, var(--fg, #111318) 12px 14px); color: #111111; }",
        ".{c}--horizontal .{c}__media { border-bottom: 0; border-inline-end: 2px solid var(--fg, #111318); }",
        ".{c}__tag { border: 1.5px solid var(--fg, #111318); background: #ffd23f; color: #111; }",
        ".{c}__footer { border-top: 2px solid var(--fg, #111318); }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); }",
        ".{c}__btn--primary { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}--link:hover, .{c}--select:hover { transform: translate(-2px, -2px); box-shadow: 7px 7px 0 var(--fg, #111318); }",
        ".{c}--link:active, .{c}--select:active { transform: translate(3px, 3px); box-shadow: 2px 2px 0 var(--fg, #111318); }"],
     note="Its own cream panel, 2px frame and hard shadow that lifts on hover and presses in on click."),
]
FAMILIES = ["Outline", "Elevated", "Surface", "Minimal", "Playful"]


def look_css(L):
    c = f"card-{L['id']}"
    pad, r = L["geo"]
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_r: {r}px; position: relative; display: flex; flex-direction: column; box-sizing: border-box; width: 100%; max-width: 320px; border-radius: var(--_r); color: var(--fg, #111318); font-size: 14px; line-height: 20px; overflow-wrap: break-word; }}",
        f".{c}__media {{ aspect-ratio: 2 / 1; border-start-start-radius: inherit; border-start-end-radius: inherit; background: linear-gradient(135deg, color-mix(in srgb, var(--accent, #2f62e8) 80%, #000), color-mix(in srgb, var(--accent, #2f62e8) 30%, #fff)); }}",
        f".{c}__body {{ display: flex; flex: 1; flex-direction: column; gap: 8px; min-width: 0; padding: calc({pad}px * var(--_k)); }}",
        f".{c}__header {{ display: flex; align-items: flex-start; gap: 12px; }}",
        f".{c}__title {{ flex: 1; min-width: 0; margin: 0; color: var(--fg, #111318); font-size: calc(15px * var(--_fk)); font-weight: 600; line-height: 1.35; letter-spacing: -.01em; }}",
        # one link or one label per card, stretched over it: the whole card is the target
        f".{c}__link, .{c}__pick {{ color: inherit; text-decoration: none; cursor: pointer; }}",
        f'.{c}__link::after, .{c}__pick::after {{ content: ""; position: absolute; inset: 0; border-radius: var(--_r); }}',
        f".{c}--link:hover .{c}__title {{ text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }}",
        f".{c}__link:focus-visible {{ outline: none; }}",
        f".{c}__link:focus-visible::after {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__check {{ flex: none; width: 18px; height: 18px; margin: 1px 0 0; accent-color: var(--accent, #2f62e8); cursor: pointer; }}",
        f".{c}__check:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}--select:has(.{c}__check:checked) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -1px; }}",
        f".{c}__menu {{ position: relative; z-index: 1; display: grid; flex: none; place-items: center; width: 28px; height: 28px; margin: -4px -6px 0 0; margin-inline: 0 -6px; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; }}",
        f".{c}__menu:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__menu:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}",
        f".{c}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}__text {{ display: -webkit-box; margin: 0; overflow: hidden; color: color-mix(in srgb, var(--muted, #666e7b) 85%, var(--fg, #111318)); font-size: calc(13px * var(--_fk)); line-height: 1.5; -webkit-line-clamp: 3; -webkit-box-orient: vertical; }}",
        f".{c}__tags {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0 0; padding: 0; list-style: none; }}",
        f".{c}__tag {{ padding: 2px 10px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 18px; }}",
        f".{c}__footer {{ position: relative; z-index: 1; display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-top: auto; padding: calc(14px * var(--_k)) calc({pad}px * var(--_k)); border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__btn {{ box-sizing: border-box; height: calc(32px * var(--_k)); padding: 0 calc(12px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 600; cursor: pointer; }}",
        f".{c}__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__btn:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__btn:disabled, .{c}__menu:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__btn--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}",
        f".{c}__btn--primary:hover:not(:disabled) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, #000); }}",
        f".{c}__reason {{ display: flex; align-items: center; gap: 6px; margin: 2px 0 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}__reason svg {{ flex: none; }}",
        f".{c}--disabled :is(.{c}__title, .{c}__text, .{c}__meta, .{c}__media, .{c}__tags) {{ opacity: .55; }}",
        f".{c}__alert {{ flex: none; margin-top: 1px; color: var(--danger, #b42318); }}",
        f".{c}--error .{c}__footer {{ justify-content: flex-start; border-top: 0; padding-top: 0; }}",
        f".{c}__skel {{ display: block; height: 10px; border-radius: 4px; background: var(--bg-2, #f4f5f7) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 6%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f".{c}__skel--title {{ width: 60%; height: 14px; margin-bottom: 4px; }}",
        f".{c}__skel--short {{ width: 40%; }}",
        f".{c}__media--skel {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}--loading .{c}__body {{ gap: 10px; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # horizontal: the media on the start side, body and footer beside it
        f".{c}--horizontal {{ display: grid; grid-template-columns: auto minmax(0, 1fr); max-width: 520px; }}",
        f".{c}--horizontal .{c}__media {{ grid-row: span 2; width: calc(120px * var(--_k)); aspect-ratio: auto; border-start-end-radius: 0; border-end-start-radius: inherit; }}",
        f".{c}--horizontal :is(.{c}__body, .{c}__footer) {{ grid-column: -2; }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.25 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l .{c}__btn {{ min-height: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c} {{ transition: none; }} .{c}--link:hover, .{c}--select:hover, .{c}--link:active, .{c}--select:active {{ transform: none; }} .{c}__skel {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__link:focus-visible::after {{ outline-color: Highlight; }} .{c}--select:has(.{c}__check:checked) {{ outline-color: Highlight; }} .{c}__btn--primary {{ border-color: ButtonText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(title="Q3 planning", meta="Updated 2 hours ago · 12 files", text="Roadmap, budget and hiring plans for the third quarter, shared with the leadership team.",
            tags=["Planning", "Finance"], tags_label="Tags", secondary="Share", primary="Open", href="#q3-planning",
            menu_label="More actions for {t}", reason="Archived by Priya on 12 March. Restore it to edit.",
            loading_text="Loading project…", error_title="Couldn't load this project", error_text="Check your connection and try again.", retry="Try again")


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid="project"):
    """HTML for one look in one state. m is BASE updated with the interaction, layout, density, state, content and parts."""
    m = {**BASE, **m}
    c = f"card-{look['id']}"
    off, inter = bool(m.get("disabled")), m.get("interaction")
    busy, err = bool(m.get("loading")), bool(m.get("error"))
    link = inter == "link" and not off and not busy and not err
    pick = inter == "select" and not busy and not err
    mods = ""
    if link:
        mods += f" {c}--link"
    if pick and not off:
        mods += f" {c}--select"
    if m.get("layout") == "horizontal":
        mods += f" {c}--horizontal"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if off:
        mods += f" {c}--disabled"
    if busy:
        mods += f" {c}--loading"
    if err:
        mods += f" {c}--error"
    attrs = [f'class="{c}{mods}"']
    if not busy:
        attrs.append(f'aria-labelledby="{uid}-title"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<article {" ".join(attrs)}>']
    if m.get("media"):
        out.append(f'  <div class="{c}__media{" " + c + "__media--skel" if busy else ""}" aria-hidden="true"></div>')
    out.append(f'  <div class="{c}__body" aria-busy="true">' if busy else f'  <div class="{c}__body">')
    if busy:
        out += [f'    <span class="{c}__skel {c}__skel--title" aria-hidden="true"></span>',
                f'    <span class="{c}__skel" aria-hidden="true"></span>',
                f'    <span class="{c}__skel {c}__skel--short" aria-hidden="true"></span>',
                "  </div>",
                f'  <span class="{c}__sr" role="status">{_h.escape(m["loading_text"])}</span>', "</article>"]
        return "\n".join(out)
    if err:
        out += [f'    <div class="{c}__header">{icon("alert", 18, c + "__alert")}<h3 class="{c}__title" id="{uid}-title">{_h.escape(m["error_title"])}</h3></div>',
                f'    <p class="{c}__text">{_h.escape(m["error_text"])}</p>',
                "  </div>",
                f'  <div class="{c}__footer"><button class="{c}__btn" type="button">{_h.escape(m["retry"])}</button></div>',
                "</article>"]
        return "\n".join(out)
    check = ""
    if pick:
        check = f'<input class="{c}__check" type="checkbox" id="{uid}-check"{" checked" if m.get("selected") else ""}{" disabled" if off else ""}>'
    if link:
        title = f'<a class="{c}__link" href="{m["href"]}">{_h.escape(m["title"])}</a>'
    elif pick:
        title = f'<label class="{c}__pick" for="{uid}-check">{_h.escape(m["title"])}</label>'
    else:
        title = _h.escape(m["title"])
    menu = ""
    if m.get("menu"):
        menu = (f'<button class="{c}__menu" type="button" aria-label="{_h.escape(fill(m["menu_label"], t=m["title"]))}"{" disabled" if off else ""}>'
                f'{icon("dots", 16)}</button>')
    out.append(f'    <div class="{c}__header">{check}<h3 class="{c}__title" id="{uid}-title">{title}</h3>{menu}</div>')
    if m.get("meta_on"):
        out.append(f'    <p class="{c}__meta">{_h.escape(m["meta"])}</p>')
    if m["text"]:
        out.append(f'    <p class="{c}__text">{_h.escape(m["text"])}</p>')
    if off:
        out.append(f'    <p class="{c}__reason">{icon("lock", 14)}{_h.escape(m["reason"])}</p>')
    if m.get("tags_on") and m["tags"]:
        tags = "".join(f'<li class="{c}__tag">{_h.escape(t)}</li>' for t in m["tags"])
        out.append(f'    <ul class="{c}__tags" aria-label="{_h.escape(m["tags_label"])}">{tags}</ul>')
    out.append("  </div>")
    if m.get("footer"):
        dis = " disabled" if off else ""
        out.append(f'  <div class="{c}__footer"><button class="{c}__btn" type="button"{dis}>{_h.escape(m["secondary"])}</button>'
                   f'<button class="{c}__btn {c}__btn--primary" type="button"{dis}>{_h.escape(m["primary"])}</button></div>')
    out.append("</article>")
    return "\n".join(out)


def named(html):
    """The card is named by its title (or announces that it's loading), and every button has a name."""
    if 'aria-busy="true"' in html:
        return 'role="status">' in html
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return (_re.search(r'<h3 class="[^"]*__title" id="[^"]+">(?:<[^>]+>)?[^<]+', html) is not None
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("--link", "--select", ":checked", "--horizontal", "--disabled", "--loading", "--error", "__media", "__tags", "__footer",
                "__menu", "__skel", ":hover", "focus-visible", ":active", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m=dict(interaction="link"), force="hover"),
    dict(id="focus", name="Focus", m=dict(interaction="link"), force="focus"),
    dict(id="pressed", name="Pressed", m=dict(interaction="link"), force="active"),
    dict(id="selected", name="Selected", m=dict(interaction="select", selected=True)),
    dict(id="disabled", name="Unavailable", m=dict(disabled=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "selected", "disabled")

CONTENT = [
    dict(id="long", name="Long text", m=dict(title="Q3 planning: roadmap, budget and hiring for the platform and growth teams",
         meta="Updated 2 hours ago by Priya Raman · 128 files · Shared with 24 people",
         text="Everything the leadership team needs for the third quarter: the product roadmap with dates and owners, the budget by team, the hiring plan, and the risks we're tracking, with notes from the last two reviews.",
         tags=["Planning", "Finance", "Hiring", "Leadership", "Q3"])),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Planung für das dritte Quartal", meta="Vor 2 Stunden aktualisiert · 12 Dateien",
         text="Roadmap, Budget und Einstellungspläne für das dritte Quartal, geteilt mit der Geschäftsleitung.", tags=["Planung", "Finanzen"],
         tags_label="Schlagwörter", secondary="Teilen", primary="Öffnen", menu_label="Weitere Aktionen für {t}",
         reason="Am 12. März von Priya archiviert. Stellen Sie es wieder her, um es zu bearbeiten.", loading_text="Projekt wird geladen…",
         error_title="Dieses Projekt konnte nicht geladen werden", error_text="Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.", retry="Erneut versuchen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="تخطيط الربع الثالث", meta="آخر تحديث قبل ساعتين · 12 ملفًا",
         text="خطط خارطة الطريق والميزانية والتوظيف للربع الثالث، مشتركة مع فريق القيادة.", tags=["التخطيط", "المالية"],
         tags_label="الوسوم", secondary="مشاركة", primary="فتح", menu_label="إجراءات أخرى لـ {t}",
         reason="أرشفته بريا في 12 مارس. استعده لتعديله.", loading_text="جارٍ تحميل المشروع…",
         error_title="تعذر تحميل هذا المشروع", error_text="تحقق من اتصالك وحاول مرة أخرى.", retry="حاول مرة أخرى")),
]

CONTROLS = [
    dict(id="interaction", name="Interaction", default="static", options=[
        dict(id="static", name="Static", m={}),
        dict(id="link", name="Link", m=dict(interaction="link")),
        dict(id="select", name="Select", m=dict(interaction="select"))]),
    dict(id="layout", name="Layout", default="vertical", options=[
        dict(id="vertical", name="Vertical", m={}),
        dict(id="horizontal", name="Horizontal", m=dict(layout="horizontal"))]),
    dict(id="size", name="Density", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="media", name="Media", m=dict(media=True)),
    dict(id="meta", name="Meta line", m=dict(meta_on=True)),
    dict(id="tags", name="Tags", m=dict(tags_on=True)),
    dict(id="menu", name="More actions", m=dict(menu=True)),
    dict(id="footer", name="Footer actions", m=dict(footer=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title", "names the card")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(media=True, meta_on=True, tags_on=True, menu=True, footer=True)
ANATOMY_BOX = ""  # pins measure against the card itself
ANATOMY_SIDES = {"__media": "left", "__title": "left", "__menu": "right", "__meta": "left", "__text": "right", "__tags": "left", "__footer": "right"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-card.js composes the same way; tools/check.py compares the two."""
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
    """What render-card.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-title", title="Long titles and text", why="Titles and descriptions come from people, not designers; a card sized for “Q3 planning” breaks on real names.",
         rule="Let titles wrap; never truncate a title to one line. Clamp the description at three lines and keep the full text on the page it opens.",
         ms=[dict(CONTENT[0]["m"], meta_on=True, tags_on=True)]),
    dict(id="translation", title="30% longer when translated", why="German titles and button labels run 30–40% longer, and footer buttons sized for English overflow.",
         rule="Let the footer wrap its buttons onto a second row, and size buttons to their label.",
         ms=[dict(CONTENT[1]["m"], meta_on=True, footer=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the media, the accent edge and the menu button all move to the other side.",
         rule="Place everything with logical properties (inset-inline, margin-inline, border-inline-start) so the card mirrors itself.",
         ms=[dict(CONTENT[2]["m"], menu=True, layout="horizontal", media=True)], wide=True),
    dict(id="missing-data", title="Missing data", why="Real records have no description or tags; a card that reserves space for them shows holes.",
         rule="Leave out parts with no content rather than showing empty space or “No description”. Keep the title and footer where they are.",
         ms=[dict(text="", footer=True)]),
    dict(id="one-link", title="One link per card", why="A card with a link on the title, the image and a “Read more” gives screen reader users three links to the same place.",
         rule="Put one link on the title and stretch it over the card with ::after. The whole card is the target; the link's name is the title.",
         ms=[dict(interaction="link", media=True)]),
    dict(id="nested-actions", title="Buttons inside a clickable card", why="A button inside a link is invalid HTML, and a click on it opens the card too.",
         rule="Keep buttons outside the link and lift them above the stretched area with position: relative and z-index.",
         ms=[dict(interaction="link", menu=True, footer=True)]),
    dict(id="selectable", title="Selectable cards", why="A selected card shown only by a coloured border is lost on colour-blind people and in high contrast.",
         rule="Use a real checkbox labelled by the title, stretch the label over the card, and show selection with the check and a ring.",
         ms=[dict(interaction="select", selected=True)]),
    dict(id="disabled", title="Unavailable cards", why="A dimmed card with no reason looks broken, and people try it again and again.",
         rule="Dim it, drop its link, disable its buttons and say why, with what to do next.",
         ms=[dict(disabled=True, footer=True, interaction="link")]),
    dict(id="loading", title="Loading", why="Cards that pop in one by one move the whole grid as they arrive.",
         rule="Show skeletons at the card's final size, set aria-busy on them and announce loading once in a status region outside them, not per card.",
         ms=[dict(loading=True, media=True)]),
    dict(id="error", title="A card that failed to load", why="A blank gap in a grid gives no clue that something went wrong, or what to do.",
         rule="Keep the card's place, say what failed in words with an icon, and offer Try again.",
         ms=[dict(error=True)]),
    dict(id="equal-height", title="Cards in a grid", why="Cards with different amounts of text in one row end up with footers at different heights.",
         rule="Stretch cards to the row height and push the footer to the bottom with margin-top: auto.",
         ms=[dict(footer=True, meta_on=True)]),
    dict(id="media-alt", title="Images on cards", why="A screen reader reading “image, image, image” down a grid of covers adds nothing.",
         rule="Decorative covers: aria-hidden or alt=\"\". An image that carries information (a chart, a product): alt text that says what it shows.",
         ms=[dict(media=True)]),
    dict(id="narrow", title="Narrow screens", why="A horizontal card squeezes its text into a sliver beside the image on a phone.",
         rule="Below about 400px use the vertical layout, or drop the media.",
         ms=[dict(media=True, width="narrow", meta_on=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove shadows and fills, so a borderless card has no edge at all.",
         rule="Under forced-colors: active, give every card a CanvasText border and show focus and selection in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Lifting cards and shimmering skeletons are constant motion across a grid.",
         rule="Under prefers-reduced-motion cards change colour without moving, and skeletons hold still.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["One thing among many, with a few facts about it: a project, a file, a person, a plan.",
         "Grids people scan and choose from, where each item opens its own page.",
         "Dashboards where each card holds one figure or one list."],
    avoid=[("Rows people compare across columns", "a table"),
           ("A single block of content", "a section, not a card"),
           ("Many actions on each item", "a list with a row menu"),
           ("Long text", "a page: cards are for scanning")],
    anatomy=[("Media", "__media", "Optional", "A cover or thumbnail. Decorative ones are hidden from screen readers."),
             ("Title", "__title", "Required", "An <h3> that names the card; the card is labelled by it. In a link card, it holds the one link."),
             ("More actions", "__menu", "Optional", "A ⋯ button named “More actions for <title>”, above the stretched link."),
             ("Meta line", "__meta", "Optional", "When it changed, who owns it, how big it is."),
             ("Description", "__text", "Optional", "Clamped at three lines."),
             ("Tags", "__tags", "Optional", "A list with an aria-label."),
             ("Footer", "__footer", "Optional", "One or two actions; the primary one last.")],
    keys=[("Tab", "Moves to the card's link (or checkbox), then to its buttons, then to the next card."),
          ("Enter", "Follows the link."),
          ("Space", "Selects a selectable card.")],
    sr=[("A card", "“Q3 planning, article.”"),
        ("Its link", "“Q3 planning, link.” The rest of the card is read as text, once."),
        ("Selectable", "“Q3 planning, checkbox, not checked.”"),
        ("More actions", "“More actions for Q3 planning, button.”"),
        ("Loading", "“Loading project…”, once.")],
    responsive=[("Grids", "repeat(auto-fill, minmax(260px, 1fr)): cards wrap to fit the screen."),
                ("Narrow screens", "Use the vertical layout below about 400px."),
                ("Touch", "Density L gives 44px buttons; the whole card is the target in link and select cards."),
                ("Zoom 200%", "Text wraps inside the card; the description stays clamped."),
                ("High contrast", "Every card keeps a CanvasText border.")],
    dos=[(dict(interaction="link", footer=True, secondary="Read more", primary="Open"), "Don't add several links to the same place.",
          dict(interaction="link"), "Do make the whole card one link, named by its title."),
         (dict(text="", meta="", meta_on=True, tags=[], tags_on=True), "Don't leave empty space for missing parts.",
          dict(text=""), "Do leave the part out."),
         (dict(disabled=True, reason="Unavailable."), "Don't dim a card without saying why.",
          dict(disabled=True), "Do say why, and what to do next."),
         (dict(size="s", media=True, meta_on=True, tags_on=True, menu=True, footer=True), "Don't crowd a small card with every part.",
          dict(meta_on=True), "Do add only what people scan for.")],
)
