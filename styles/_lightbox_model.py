"""Lightboxes, covered end to end: one anatomy, six looks, a grid of thumbnails that opens a viewer (a modal <dialog>)
with the photo, its caption, a counter, Previous and Next, every state and the edge cases of paging through photos.
Rendered by render() here and, in the browser, by src/assets/js/render-lightbox.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="lb-{look}[ --single][ --compact]" data-ug="lightbox" data-lb-count="{n} of {total}" [data-lb-wrap]>
            <ul __grid aria-label>                                   the thumbnails
              <li __cell> <a __thumb href="photos/x.jpg" data-lb-caption [aria-current]>   a link to the full photo:
                  <svg __pic role="img" aria-label="alt"> [<span __label>]           without the script it opens the file
              </a> </li> …
            </ul>
            <dialog __view aria-label hidden|open>                   showModal() from lightbox.js
              <form __form method="dialog">                          Close closes it with no script
                <div __bar> [<p __count>3 of 8</p>] [<a __dl download>] <button __close type="submit"> </div>
                <figure __fig>
                  <div __stage [aria-busy]> <svg __img role="img" aria-label> <p __wait hidden> <p __fail hidden> </div>
                  [<figcaption __cap>]
                </figure>
                [<button __prev data-lb="prev"> <button __next data-lb="next">]   aria-disabled at the ends
                <p __live role="status">                              lightbox.js writes "4 of 8: caption" here
              </form>
            </dialog>
          </div>
The photos are scenes drawn in inline SVG (no image URLs in the gallery). In your product use <img alt src="thumb.jpg">
in the thumbnail and link it to the large file: lightbox.js shows the link's file in the viewer.
"""
import html as _h
import re as _re

SVG = ('<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
       'stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"x": '<path d="M18 6 6 18M6 6l12 12"/>', "prev": '<path d="m15 18-6-6 6-6"/>', "next": '<path d="m9 18 6-6-6-6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'}


def icon(name):
    return SVG.replace("{p}", ICONS[name])


# Scenes made of shapes, 160 × 120 (4:3). Fixed colours: they're photographs, so they look the same in either theme.
SCENES = {
    "living": '<rect width="160" height="120" fill="#e9e2d6"/><rect y="94" width="160" height="26" fill="#b98f66"/><path d="M22 16h30v46H22zM108 16h30v46h-30z" fill="#bfdcf0"/><rect x="34" y="56" width="92" height="18" rx="5" fill="#8f99a6"/><rect x="28" y="70" width="104" height="22" rx="4" fill="#7d8794"/><ellipse cx="80" cy="107" rx="46" ry="6" fill="#c9705a"/>',
    "kitchen": '<rect width="160" height="120" fill="#f1ede6"/><rect x="8" y="10" width="62" height="30" fill="#d8b98c"/><rect x="92" y="12" width="46" height="36" fill="#bfdcf0"/><rect y="64" width="160" height="8" fill="#8c8f94"/><rect y="72" width="160" height="48" fill="#d8b98c"/><rect x="62" y="80" width="36" height="32" rx="2" fill="#3c4048"/><path d="M40 72v48M120 72v48" stroke="#a88a60" stroke-width="2"/>',
    "bedroom": '<rect width="160" height="120" fill="#dfe6ee"/><rect y="96" width="160" height="24" fill="#a57c55"/><rect x="104" y="16" width="38" height="42" fill="#f3d9a0"/><rect x="14" y="48" width="12" height="48" fill="#6b4e3d"/><rect x="26" y="66" width="74" height="30" rx="3" fill="#f7f7f5"/><rect x="52" y="66" width="48" height="30" fill="#5b7fa6"/><rect x="30" y="58" width="20" height="10" rx="3" fill="#ffffff"/><circle cx="122" cy="74" r="8" fill="#f6c94b"/><path d="M122 82v14" stroke="#3c4048" stroke-width="2"/>',
    "bathroom": '<rect width="160" height="120" fill="#d7ebe8"/><path d="M0 30h160M0 60h160M40 0v100M80 0v100M120 0v100" stroke="#bcd8d4"/><rect y="100" width="160" height="20" fill="#9aa5a8"/><rect x="98" y="18" width="50" height="82" fill="#ffffff" fill-opacity=".5" stroke="#8fb0ab"/><circle cx="44" cy="34" r="15" fill="#eef6f8" stroke="#8a9aa0" stroke-width="2"/><path d="M22 62h44l-5 14H27z" fill="#ffffff" stroke="#8a9aa0"/>',
    "balcony": '<rect width="160" height="120" fill="#bfe0f5"/><path d="M0 60l30-14 26 10 34-18 30 12 40-8v18z" fill="#7aa17f"/><rect y="60" width="160" height="26" fill="#4f8fbf"/><rect y="110" width="160" height="10" fill="#9b8f84"/><rect x="124" y="92" width="18" height="18" fill="#b5653f"/><circle cx="133" cy="80" r="14" fill="#3f8a4e"/><path d="M0 86h160M12 86v24M36 86v24M60 86v24M84 86v24M108 86v24" stroke="#3c4048" stroke-width="3"/>',
    "study": '<rect width="160" height="120" fill="#ece8f0"/><rect y="98" width="160" height="22" fill="#8b6b4e"/><rect x="112" y="30" width="40" height="4" fill="#6b4e3d"/><path d="M118 29V15M125 29V17M132 29V13M139 29V18" stroke="#c9705a" stroke-width="5"/><rect x="44" y="38" width="36" height="24" rx="2" fill="#2b2f36"/><rect x="20" y="62" width="92" height="6" fill="#6b4e3d"/><path d="M26 68v30M106 68v30" stroke="#6b4e3d" stroke-width="4"/><rect x="66" y="70" width="24" height="28" rx="4" fill="#4a5566"/>',
    "hall": '<rect width="160" height="120" fill="#efe9df"/><path d="M0 120l46-28h68l46 28z" fill="#a57c55"/><rect x="62" y="28" width="36" height="64" fill="#5b7fa6"/><circle cx="91" cy="62" r="2.5" fill="#f6c94b"/><path d="M14 36h30" stroke="#3c4048" stroke-width="3"/><path d="M20 38h12l3 34H17z" fill="#c9705a"/><rect x="118" y="34" width="26" height="40" rx="13" fill="#dfe6ee" stroke="#8a9aa0" stroke-width="2"/>',
    "building": '<rect width="160" height="120" fill="#cde7f7"/><rect x="36" y="16" width="88" height="92" fill="#b5653f"/><path d="M48 28h14v12H48zM73 28h14v12H73zM98 28h14v12H98zM48 50h14v12H48zM73 50h14v12H73zM98 50h14v12H98zM48 72h14v12H48zM98 72h14v12H98z" fill="#dcecf7"/><rect x="74" y="84" width="12" height="24" fill="#3c4048"/><rect y="108" width="160" height="12" fill="#9aa5a8"/><circle cx="142" cy="80" r="16" fill="#3f8a4e"/><path d="M142 96v12" stroke="#6b4e3d" stroke-width="4"/>',
}


def pic(c, part, scene, alt, fit):
    """One photo: a thumbnail (__pic, cropped to fill) or the large one (__img, whole)."""
    return (f'<svg class="{c}__{part}" role="img" aria-label="{esc(alt)}" viewBox="0 0 160 120" preserveAspectRatio="xMidYMid {fit}">'
            f'{SCENES[scene]}</svg>')


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# view: the viewer's surface, with --_sub (counter), --_fc (focus ring) and --_well (loading and error box) for what
# sits on it. backdrop: behind a modal viewer. thumb / thumb_hover / pic_hover: the thumbnails. btn / btn_hover: Close,
# Previous and Next. img: the large photo's frame. extra: further rules, {c} = the look.
LOOKS = [
    dict(id="dark", name="Dark", family="Dark",
         view="--_sub: #b4b9c2; --_fc: #ffffff; --_well: #1d2026; border-radius: 16px; background: #0b0c0f; color: #ffffff;",
         backdrop="rgba(11, 12, 15, .92)",
         thumb="border-radius: 10px;", thumb_hover="", pic_hover="scale: 1.06;",
         btn="border: 0; border-radius: 999px; background: rgba(255, 255, 255, .12); color: #ffffff;",
         btn_hover="background: rgba(255, 255, 255, .24);",
         img="border-radius: 8px;",
         note="The classic: near-black around the photo so its colours read true, round buttons that stay out of the way. Right for photos in any product."),
    dict(id="paper", name="Paper", family="Light",
         view="--_sub: var(--muted, #666e7b); --_fc: var(--accent, #2f62e8); --_well: var(--bg-2, #f4f5f7); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         backdrop="color-mix(in srgb, var(--fg, #111318) 40%, transparent)",
         thumb="padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff);",
         thumb_hover="border-color: var(--muted, #666e7b);", pic_hover="",
         btn="border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318);",
         btn_hover="background: var(--bg-2, #f4f5f7);",
         img="border: 1px solid var(--line, #e5e7eb); border-radius: 8px;",
         extra=[".{c}__pic { border-radius: 6px; }"],
         note="The page's own colours, a framed photo and outlined buttons: for inspection reports, tickets and documents, where the viewer is part of the work."),
    dict(id="frosted", name="Frosted", family="Glass",
         view="--_sub: #d5d8de; --_fc: #ffffff; --_well: rgba(255, 255, 255, .1); border-radius: 16px; background: rgba(17, 19, 24, .72); -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); color: #ffffff;",
         backdrop="rgba(17, 19, 24, .3)",
         thumb="border-radius: 14px;", thumb_hover="translate: 0 -2px; box-shadow: 0 8px 18px -8px rgba(17, 19, 24, .5);", pic_hover="",
         btn="border: 1px solid rgba(255, 255, 255, .4); border-radius: 999px; background: rgba(255, 255, 255, .14); color: #ffffff;",
         btn_hover="background: rgba(255, 255, 255, .26);",
         img="border-radius: 12px; box-shadow: 0 20px 40px -12px rgba(0, 0, 0, .6);",
         note="A dark, blurred glass over the page, so people keep their place behind the photo. The glass is dark enough for white text on any page."),
    dict(id="overlay", name="Caption overlay", family="Immersive",
         view="--_sub: #c8ccd2; --_fc: #ffffff; --_well: #1d2026; border-radius: 0; background: #000000; color: #ffffff;",
         backdrop="#000000",
         thumb="border-radius: 0;", thumb_hover="", pic_hover="",
         btn="border: 1px solid rgba(255, 255, 255, .35); border-radius: 999px; background: rgba(0, 0, 0, .55); color: #ffffff;",
         btn_hover="background: rgba(0, 0, 0, .8);",
         img="border-radius: 0;",
         extra=[".{c}__grid { gap: 2px; }",
                ".{c}__thumb::after { content: \"\"; position: absolute; inset: 0; box-shadow: inset 0 0 0 3px transparent; transition: box-shadow .15s; }",
                ".{c}__thumb:hover::after { box-shadow: inset 0 0 0 3px var(--fg, #111318); }",
                ".{c}__form { column-gap: 0; padding: 0 0 calc(8px * var(--_k)); }",
                ".{c}__bar { padding: calc(8px * var(--_k)) calc(8px * var(--_k)) 0; }",
                ".{c}__fig { position: relative; }",
                ".{c}__cap { position: absolute; inset-inline: 0; inset-block-end: 0; max-width: none; padding: 28px 16px 12px; background: linear-gradient(rgba(0, 0, 0, 0), rgba(0, 0, 0, .8) 40%); color: #ffffff; text-align: start; }",
                ".{c}__prev, .{c}__next { z-index: 1; grid-area: fig; align-self: center; }",
                ".{c}__prev { justify-self: start; margin-inline-start: 8px; }",
                ".{c}__next { justify-self: end; margin-inline-end: 8px; }"],
         note="The photo edge to edge with its caption over the bottom on a dark scrim, and the arrows on the photo: an immersive viewer for listings and portfolios."),
    dict(id="polaroid", name="Polaroid", family="Framed",
         view="--_sub: #4a505c; --_fc: #2f62e8; --_well: #eef0f3; border: 1px solid #dfe2e6; border-radius: 4px; background: #ffffff; color: #111318; box-shadow: 0 1px 3px rgba(17, 19, 24, .2), 0 24px 48px -12px rgba(17, 19, 24, .45);",
         backdrop="rgba(17, 19, 24, .75)",
         thumb="padding: 5px 5px 16px; background: #ffffff; color: #111318; box-shadow: 0 1px 2px rgba(17, 19, 24, .2), 0 4px 10px -2px rgba(17, 19, 24, .25); rotate: -1.5deg;",
         thumb_hover="z-index: 1; rotate: 0deg; scale: 1.04;", pic_hover="",
         btn="border: 1px solid #666e7b; border-radius: 999px; background: #ffffff; color: #111318;",
         btn_hover="background: #eef0f3;",
         img="border-radius: 0;",
         extra=[".{c}__grid { gap: 12px; padding: 4px; }",
                ".{c}__cell:nth-child(even) .{c}__thumb { rotate: 1.5deg; }",
                ".{c}__label { padding-block-end: 0; color: #4a505c; font-family: Georgia, \"Times New Roman\", serif; }",
                ".{c}__form { padding: calc(14px * var(--_k)) calc(14px * var(--_k)) calc(22px * var(--_k)); }",
                ".{c}__cap { font-family: Georgia, \"Times New Roman\", serif; font-size: 16px; font-style: italic; line-height: 22px; }",
                ".{c} .{c}__view:modal { width: min(720px, calc(100% - 32px)); height: fit-content; max-height: calc(100% - 32px); margin: auto; border-radius: 4px; }",
                "@media (max-width: 480px) { .{c} .{c}__view:modal { width: 100%; height: 100%; max-height: none; margin: 0; border-radius: 0; } }"],
         note="Prints tilted on a table, opening as a white print over a dimmed page with a handwritten-style caption. For people, places and events; too playful for evidence."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         view="--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_sub: var(--fg, #111318); --_fc: var(--fg, #111318); --_well: var(--bg, #ffffff); border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--_bg); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, \"SF Mono\", Menlo, monospace;",
         backdrop="color-mix(in srgb, var(--fg, #111318) 60%, transparent)",
         thumb="border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 3px 3px 0 var(--fg, #111318);",
         thumb_hover="translate: -2px -2px; box-shadow: 5px 5px 0 var(--fg, #111318);", pic_hover="",
         btn="border: 2px solid #111318; border-radius: 0; background: #ffd23f; color: #111318;",
         btn_hover="background: #ffe07a;",
         img="border: 2px solid var(--fg, #111318);",
         extra=[".{c}__grid { padding-inline-end: 5px; }"],
         note="Monospace, hard edges and shadows, yellow buttons with dark ink in both themes. For internal tools with a personality."),
]
FAMILIES = ["Dark", "Light", "Glass", "Immersive", "Framed", "Playful"]

# The small-screen layout: the photo edge to edge, Previous and Next under it. Drawn under 480px, or by --compact.
_COMPACT = [("__form", "grid-template-columns: 1fr 1fr; grid-template-rows: auto minmax(0, 1fr) auto; grid-template-areas: \"bar bar\" \"fig fig\" \"prev next\"; padding-inline: 0;"),
            ("__bar", "padding-inline: calc(12px * var(--_k));"),
            ("__cap", "padding-inline: calc(12px * var(--_k));"),
            ("__img", "border-radius: 0;"),
            ("__prev", "justify-self: start; margin-inline-start: calc(12px * var(--_k));"),
            ("__next", "justify-self: end; margin-inline-end: calc(12px * var(--_k));")]


def look_css(L):
    c = f"lb-{L['id']}"
    B = f".{c}__prev, .{c}__next, .{c}__close"
    on = ':not([aria-disabled="true"])'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_dx: 16px; box-sizing: border-box; width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}:dir(rtl) {{ --_dx: -16px; }}",
        # the thumbnails: links to the full photos
        f".{c}__grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: calc(8px * var(--_k)); box-sizing: border-box; margin: 0; padding: 0; list-style: none; }}",
        f".{c}--single .{c}__grid {{ grid-template-columns: minmax(0, 220px); }}",
        f".{c}__cell {{ min-width: 0; }}",
        f".{c}__thumb {{ position: relative; display: block; overflow: hidden; color: inherit; text-decoration: none; cursor: zoom-in; transition: translate .15s, box-shadow .15s, rotate .15s, scale .15s, border-color .15s; {L['thumb']} }}",
        f".{c}__pic {{ display: block; width: 100%; height: auto; aspect-ratio: 1; object-fit: cover; transition: scale .2s; }}",
        f".{c}__thumb:active {{ scale: .97; }}",
        f".{c}__thumb[aria-current=\"true\"] {{ outline: 2px solid var(--fg, #111318); outline-offset: 2px; }}",
        f".{c}__thumb:focus-visible {{ z-index: 1; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__label {{ display: block; overflow: hidden; padding: 4px 2px 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; text-overflow: ellipsis; white-space: nowrap; }}",
        # the viewer: a modal <dialog> (shown in place, non-modal, in previews)
        f".{c}__view {{ position: static; box-sizing: border-box; width: 100%; max-width: none; margin: calc(12px * var(--_k)) 0 0; padding: 0; border: 0; color: inherit; {L['view']} }}",
        f".{c} .{c}__view:modal {{ position: fixed; inset: 0; width: 100%; height: 100%; max-height: none; margin: 0; overflow: auto; overscroll-behavior: contain; border: 0; border-radius: 0; box-shadow: none; }}",
        f".{c}__view:not([open]) {{ display: none; }}",
        f".{c}__view[hidden] {{ display: none; }}",
        f".{c}__view::backdrop {{ background: {L['backdrop']}; }}",
        f".{c}__form {{ display: grid; grid-template-columns: auto minmax(0, 1fr) auto; grid-template-rows: auto minmax(0, 1fr); grid-template-areas: \"bar bar bar\" \"prev fig next\"; align-items: center; gap: calc(12px * var(--_k)) calc(8px * var(--_k)); box-sizing: border-box; min-height: 100%; margin: 0; padding: calc(16px * var(--_k)); }}",
        f".{c}__bar {{ grid-area: bar; display: flex; align-items: center; justify-content: flex-end; gap: 8px; min-width: 0; }}",
        f".{c}__count {{ margin: 0; margin-inline-end: auto; color: var(--_sub); font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__dl {{ display: inline-flex; align-items: center; min-height: 44px; padding: 0 10px; border-radius: 8px; color: inherit; font-size: 13px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__dl:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__fig {{ grid-area: fig; display: grid; justify-items: center; gap: calc(10px * var(--_k)); min-width: 0; margin: 0; }}",
        f".{c}__stage {{ display: grid; place-items: center; width: 100%; touch-action: pan-y pinch-zoom; }}",
        f".{c}__img {{ display: block; width: 100%; height: auto; aspect-ratio: auto 4 / 3; object-fit: contain; animation: {c}-in .22s ease-out; {L['img']} }}",
        f".{c}__view:modal .{c}__img {{ width: min(100%, calc((100dvh - 190px) * 4 / 3)); }}",
        f".{c}__stage[data-lb-dir=\"prev\"] .{c}__img {{ animation-name: {c}-back; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; translate: var(--_dx) 0; }} }}",
        f"@keyframes {c}-back {{ from {{ opacity: 0; translate: calc(-1 * var(--_dx)) 0; }} }}",
        f".{c}__wait, .{c}__fail {{ display: flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; width: 100%; aspect-ratio: 4 / 3; margin: 0; padding: 16px; border-radius: 10px; background: var(--_well); font-size: 14px; font-weight: 500; text-align: center; }}",
        f".{c}__wait[hidden], .{c}__fail[hidden], .{c}__img[hidden] {{ display: none; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 16px; height: 16px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        f".{c}__fail svg {{ flex: none; }}",
        f".{c}__cap {{ max-width: 60ch; max-height: calc(4 * 20px); margin: 0; overflow-y: auto; overflow-wrap: anywhere; text-align: center; }}",
        # Close, Previous and Next: 44px targets
        f".{c}__prev {{ grid-area: prev; }}",
        f".{c}__next {{ grid-area: next; }}",
        f"{B} {{ display: grid; place-items: center; flex: none; width: 44px; height: 44px; margin: 0; padding: 0; font: inherit; cursor: pointer; transition: background-color .15s, opacity .15s, scale .1s; {L['btn']} }}",
        f".{c}__prev:hover{on}, .{c}__next:hover{on}, .{c}__close:hover {{ {L['btn_hover']} }}",
        f".{c}__prev:active{on}, .{c}__next:active{on}, .{c}__close:active {{ scale: .94; }}",
        f'.{c}__prev[aria-disabled="true"], .{c}__next[aria-disabled="true"] {{ opacity: .4; cursor: not-allowed; }}',
        f".{c}:dir(rtl) .{c}__prev svg, .{c}:dir(rtl) .{c}__next svg {{ scale: -1 1; }}",
        f"{B.replace(', ', ':focus-visible, ')}:focus-visible, .{c}__dl:focus-visible, .{c}__cap:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: 2px; }}",
        f".{c}__live {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
    ]
    if L.get("thumb_hover"):
        lines.append(f".{c}__thumb:hover {{ {L['thumb_hover']} }}")
    if L.get("pic_hover"):
        lines.append(f".{c}__thumb:hover .{c}__pic {{ {L['pic_hover']} }}")
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    lines += [f".{c}--compact .{c}{p} {{ {b} }}" for p, b in _COMPACT]
    lines += [
        f"@media (max-width: 480px) {{ " + " ".join(f".{c} .{c}{p} {{ {b} }}" for p, b in _COMPACT) + " }",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__img, .{c}__spin {{ animation: none; }} .{c}__thumb, .{c}__pic, {B} {{ transition: none; }} .{c}__thumb:hover .{c}__pic {{ scale: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__view {{ border: 1px solid CanvasText; }} .{c}__pic, .{c}__img {{ forced-color-adjust: none; }} .{c}__thumb[aria-current=\"true\"] {{ outline-color: CanvasText; }} .{c}__thumb:focus-visible {{ outline-color: Highlight; }} {B} {{ border: 1px solid ButtonText; }} .{c}__wait, .{c}__fail {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
PHOTOS = [
    dict(scene="living", file="living-room.jpg", label="Living room",
         alt="Living room with a grey sofa under two tall windows", cap="Living room, 24 m², with two south-facing windows"),
    dict(scene="kitchen", file="kitchen.jpg", label="Kitchen",
         alt="Kitchen with pale wooden cupboards, an oven and a window over the worktop", cap="Kitchen, refitted in 2023"),
    dict(scene="bedroom", file="bedroom.jpg", label="Bedroom",
         alt="Bedroom with a double bed, a blue blanket and a lamp by the window", cap="Main bedroom with fitted wardrobes"),
    dict(scene="bathroom", file="bathroom.jpg", label="Bathroom",
         alt="Tiled bathroom with a glass shower screen and a round mirror over the basin", cap="Bathroom with a walk-in shower"),
    dict(scene="balcony", file="balcony.jpg", label="Balcony",
         alt="Balcony with a metal railing and a potted tree, the harbour behind", cap="Balcony, 6 m², facing the harbour"),
    dict(scene="study", file="study.jpg", label="Study",
         alt="Small room with a desk, a monitor, an office chair and a shelf of books", cap="Second bedroom, set up as a study"),
    dict(scene="hall", file="hallway.jpg", label="Hallway",
         alt="Hallway with a blue front door and a red coat on a hook", cap="Entrance hall with a storage cupboard"),
    dict(scene="building", file="building.jpg", label="Building",
         alt="Brick block of flats with a tree beside the front door", cap="The building from Harbour Road; the flat is on the third floor"),
]
BASE = dict(
    photos=PHOTOS, at=3, title="Photos of Flat 3, 14 Harbour Road", view_label="Photo viewer", count_text="{n} of {total}",
    close_label="Close", prev_label="Previous photo", next_label="Next photo", wait_text="Loading photo…",
    fail_text="This photo couldn't be loaded.", download_label="Download", nav=True, caption=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="lb"):
    """HTML for one look in one state. m is BASE updated with the look's own, the state, content and parts.
    No ids: lightbox.js finds the viewer inside the root, so twenty copies on a page never collide."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"lb-{look['id']}"
    photos = m["photos"][:1] if m.get("single") else m["photos"]
    n = len(photos)
    at = min(max(m["at"], 1), n) - 1
    opened = bool(m.get("open"))
    many = n > 1 or bool(m.get("dead"))
    wrap = bool(m.get("wrap")) and n > 1
    mods = "".join(f" {c}--{k}" for k in ("single", "compact") if m.get(k))
    attrs = [f'class="{c}{mods}"', 'data-ug="lightbox"', f'data-lb-count="{esc(m["count_text"])}"']
    if wrap:
        attrs.append("data-lb-wrap")
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>', f'  <ul class="{c}__grid" aria-label="{esc(m["title"])}">']
    for i, p in enumerate(photos):
        cur = ' aria-current="true"' if opened and i == at else ""
        label = f'<span class="{c}__label">{esc(p["label"])}</span>' if m.get("labels") else ""
        out.append(f'    <li class="{c}__cell"><a class="{c}__thumb" href="photos/{esc(p["file"])}" data-lb-caption="{esc(p["cap"])}"{cur}>'
                   f'{pic(c, "pic", p["scene"], p["alt"], "slice")}{label}</a></li>')
    out.append("  </ul>")
    p = photos[at]
    load = m.get("load") or ""
    out.append(f'  <dialog class="{c}__view" aria-label="{esc(m["view_label"])}" {"open" if opened else "hidden"}>')
    out.append(f'    <form class="{c}__form" method="dialog">')
    out.append(f'      <div class="{c}__bar">')
    if many:
        count = m["count_text"].replace("{n}", str(at + 1)).replace("{total}", str(n))
        out.append(f'        <p class="{c}__count">{esc(count)}</p>')
    if m.get("download"):
        out.append(f'        <a class="{c}__dl" href="photos/{esc(p["file"])}" download>{esc(m["download_label"])}</a>')
    out.append(f'        <button class="{c}__close" type="submit" value="close" data-lb="close" aria-label="{esc(m["close_label"])}">{icon("x")}</button>')
    out.append("      </div>")
    out.append(f'      <figure class="{c}__fig">')
    busy = ' aria-busy="true"' if load == "loading" else ""
    out.append(f'        <div class="{c}__stage"{busy}>')
    if not load:
        out.append("          " + pic(c, "img", p["scene"], p["alt"], "meet"))
    out.append(f'          <p class="{c}__wait"{"" if load == "loading" else " hidden"}><span class="{c}__spin" aria-hidden="true"></span>{esc(m["wait_text"])}</p>')
    out.append(f'          <p class="{c}__fail"{"" if load == "error" else " hidden"}>{icon("alert")}{esc(m["fail_text"])}</p>')
    out.append("        </div>")
    if m.get("caption"):
        out.append(f'        <figcaption class="{c}__cap">{esc(p["cap"])}</figcaption>')
    out.append("      </figure>")
    if many and m.get("nav"):
        first = ' aria-disabled="true"' if at == 0 and not wrap else ""
        last = ' aria-disabled="true"' if at == n - 1 and not wrap else ""
        out.append(f'      <button class="{c}__prev" type="button" data-lb="prev" aria-label="{esc(m["prev_label"])}"{first}>{icon("prev")}</button>')
        out.append(f'      <button class="{c}__next" type="button" data-lb="next" aria-label="{esc(m["next_label"])}"{last}>{icon("next")}</button>')
    out.append(f'      <p class="{c}__live" role="status"></p>')
    out += ["    </form>", "  </dialog>", "</div>"]
    return "\n".join(out)


def named(html):
    """The viewer, every thumbnail (by its photo's alt text), the large photo, Close, Previous and Next have names."""
    ok = bool(_re.search(r'<dialog class="[^"]+__view" aria-label="[^"]+"', html))
    thumbs = _re.findall(r'<a class="[^"]+__thumb" href="[^"]+"[^>]*><svg class="[^"]+__pic" role="img" aria-label="([^"]*)"', html)
    ok = ok and bool(thumbs) and all(thumbs) and len(thumbs) == html.count("__thumb\"")
    ok = ok and bool(_re.search(r'__close" type="submit" value="close" data-lb="close" aria-label="[^"]+"', html))
    for part in ("prev", "next"):
        if f'__{part}"' in html:
            ok = ok and bool(_re.search(rf'__{part}" type="button" data-lb="{part}" aria-label="[^"]+"', html))
    if '__img"' in html:
        ok = ok and bool(_re.search(r'__img" role="img" aria-label="[^"]+"', html))
    return ok


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", ":focus-visible", ":modal", "::backdrop", ":not([open])", "[hidden]", '[aria-disabled="true"]',
                "touch-action", ":dir(rtl)", "max-width: 480px", "--compact", "--single", "overflow-y: auto",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="open", name="Open, 3 of 8", m=dict(open=True)),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="loading", name="Loading", m=dict(open=True, load="loading")),
    dict(id="error", name="Failed to load", m=dict(open=True, load="error")),
]
PARITY_STATES = ("default", "open", "loading", "error")

_LONG = [dict(p) for p in PHOTOS]
_LONG[2] = dict(PHOTOS[2], label="Main bedroom with fitted wardrobes",
                cap="Main bedroom with fitted wardrobes along the whole north wall, a ceiling light and a dimmable lamp by the window. "
                    "The carpet was replaced in March 2024; the wardrobes stay with the flat, the bed and the lamp don't. "
                    "Measured at 3.9 × 3.4 m, not counting the window bay.")


def _tr(labels, alts, caps):
    return [dict(p, label=a, alt=b, cap=c) for p, a, b, c in zip(PHOTOS, labels, alts, caps)]


CONTENT = [
    dict(id="long", name="Long caption", m=dict(photos=_LONG)),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Fotos: Wohnung 3, Harbour Road 14", view_label="Fotoansicht", count_text="{n} von {total}",
        close_label="Schließen", prev_label="Vorheriges Foto", next_label="Nächstes Foto", wait_text="Foto wird geladen …",
        fail_text="Dieses Foto konnte nicht geladen werden.", download_label="Herunterladen",
        photos=_tr(["Wohnzimmer", "Küche", "Schlafzimmer", "Badezimmer", "Balkon", "Arbeitszimmer", "Flur", "Gebäude"],
                   ["Wohnzimmer mit grauem Sofa unter zwei hohen Fenstern",
                    "Küche mit hellen Holzschränken, Backofen und einem Fenster über der Arbeitsplatte",
                    "Schlafzimmer mit Doppelbett, blauer Decke und einer Lampe am Fenster",
                    "Gefliestes Bad mit Glas-Duschwand und rundem Spiegel über dem Waschbecken",
                    "Balkon mit Metallgeländer und Kübelbaum, dahinter der Hafen",
                    "Kleines Zimmer mit Schreibtisch, Monitor, Bürostuhl und Bücherregal",
                    "Flur mit blauer Wohnungstür und rotem Mantel am Haken",
                    "Backstein-Mehrfamilienhaus mit einem Baum neben der Haustür"],
                   ["Wohnzimmer, 24 m², mit zwei Fenstern nach Süden", "Küche, 2023 neu eingebaut",
                    "Hauptschlafzimmer mit Einbauschränken", "Badezimmer mit bodengleicher Dusche",
                    "Balkon, 6 m², mit Blick auf den Hafen", "Zweites Schlafzimmer, als Arbeitszimmer eingerichtet",
                    "Eingangsflur mit Abstellschrank", "Das Haus von der Harbour Road aus; die Wohnung liegt im dritten Stock"]))),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="صور: الشقة 3، 14 شارع الميناء", view_label="عارض الصور", count_text="{n} من {total}",
        close_label="إغلاق", prev_label="الصورة السابقة", next_label="الصورة التالية", wait_text="جارٍ تحميل الصورة…",
        fail_text="تعذّر تحميل هذه الصورة.", download_label="تنزيل",
        photos=_tr(["غرفة المعيشة", "المطبخ", "غرفة النوم", "الحمّام", "الشرفة", "المكتب", "المدخل", "المبنى"],
                   ["غرفة معيشة فيها أريكة رمادية تحت نافذتين طويلتين",
                    "مطبخ بخزائن خشبية فاتحة وفرن ونافذة فوق سطح العمل",
                    "غرفة نوم فيها سرير مزدوج وبطانية زرقاء ومصباح قرب النافذة",
                    "حمّام مبلّط بحاجز دُش زجاجي ومرآة مستديرة فوق المغسلة",
                    "شرفة بدرابزين معدني وشجرة في أصيص، والميناء خلفها",
                    "غرفة صغيرة فيها مكتب وشاشة وكرسي مكتب ورف كتب",
                    "ممر فيه باب أمامي أزرق ومعطف أحمر على علّاقة",
                    "مبنى سكني من الطوب وشجرة بجانب الباب الأمامي"],
                   ["غرفة المعيشة، 24 م²، بنافذتين نحو الجنوب", "المطبخ، جُدِّد عام 2023",
                    "غرفة النوم الرئيسية مع خزائن مدمجة", "حمّام مع دُش مفتوح",
                    "الشرفة، 6 م²، مطلّة على الميناء", "غرفة النوم الثانية، مجهّزة كمكتب",
                    "ممر المدخل مع خزانة تخزين", "المبنى من شارع الميناء؛ الشقة في الطابق الثالث"]))),
]

CONTROLS = [
    dict(id="ends", name="At the last photo", default="stop", options=[
        dict(id="stop", name="Stop", m={}),
        dict(id="wrap", name="Wrap to the first", m=dict(wrap=True))]),
]

PARTS = [
    dict(id="caption", name="Caption", on=True, m=dict(caption=True), off=dict(caption=False)),
    dict(id="labels", name="Thumbnail labels", m=dict(labels=True)),
    dict(id="download", name="Download link", m=dict(download=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Photo, counter and Close", "always in the viewer")
WIDTH_LABEL = "Gallery width"
FORCE_FIRST = ("__cell", "__thumb")   # hover, focus and press land on the first thumbnail
JS = dict(file="lightbox.js", parts=["*"], required=True, note="Opening the viewer, Previous and Next, the arrow keys, swipe and focus return need",
          facts="opens the viewer on the photo pressed, moves with the buttons, arrow keys and swipe, announces each photo and returns focus when it closes")
ANATOMY_DEMO = dict(open=True, labels=True, download=True)
ANATOMY_BOX = "__view"
ANATOMY_PICK = {"__thumb": 2, "__label": 2}
ANATOMY_SIDES = {"__thumb": "top", "__label": "left", "__count": "top", "__dl": "top", "__close": "right", "__img": "left",
                 "__cap": "bottom", "__prev": "left", "__next": "right"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-lightbox.js composes the same way; tools/check.py compares the two."""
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
    """What render-lightbox.js needs to render exactly as render() does."""
    return dict(base=BASE, scenes=SCENES, icons={k: icon(k) for k in ICONS},
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], m=L.get("m", {})) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-caption", title="Long captions", why="A caption that grows with its text pushes the photo, or the buttons, off a laptop screen.",
         rule="The caption wraps and stops at four lines, then scrolls in its own area (a scrolling region people can Tab to), so the photo keeps its size and the buttons stay put. The live region still reads all of it.",
         ms=[dict(open=True, photos=_LONG)]),
    dict(id="translation", title="30% longer when translated", why="German captions and button names run 30–40% longer; the counter's word order changes too.",
         rule="Captions wrap, the buttons are icons with translated names, and the counter's words come from data-lb-count (“{n} von {total}”), so the script writes them in the page's language.",
         ms=[dict(CONTENT[1]["m"], open=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew, “next” is to the left: the arrows, the keys and the swipe all have to turn round.",
         rule="Logical grid areas put Previous on the right; the chevrons flip with :dir(rtl), ← moves to the next photo, swiping right does too, and the photo slides in from the left.",
         ms=[dict(CONTENT[2]["m"], open=True)]),
    dict(id="single-image", title="One photo", why="“1 of 1” and two arrows that do nothing make people hunt for photos that aren't there.",
         rule="With one photo there is no counter and no Previous or Next; the viewer is the photo, its caption and Close. The thumbnail grows to fill a wider cell.",
         ms=[dict(single=True), dict(single=True, open=True)]),
    dict(id="wrap", title="The last photo", why="Jumping from 8 back to 1 without warning feels like a glitch, and a screen reader user can circle for ever without knowing they've seen them all.",
         rule="Stop at the ends: Next is aria-disabled on the last photo (still focusable, read as dimmed) and → does nothing. If your photos are a loop, data-lb-wrap on the root makes 8 go to 1; the counter still says where you are.",
         ms=[dict(open=True, at=8)]),
    dict(id="keyboard", title="Keyboard", why="A viewer built for the mouse strands keyboard users on the first photo, or behind the backdrop.",
         rule="Each thumbnail is a link, so Tab reaches it and Enter opens the viewer with focus on Close. Inside, ← → move, Home and End jump to the ends, Tab moves between the buttons and stays in the viewer while it's open.",
         ms=[dict(open=True)]),
    dict(id="swipe", title="Swipe", why="On a phone people swipe a photo away to see the next one; a viewer that only scrolls the page instead feels broken.",
         rule="lightbox.js listens for a sideways touch or pen swipe of 40px or more on the photo (pointer events, no library) and moves one photo; touch-action: pan-y pinch-zoom keeps scrolling and zoom. The buttons stay, so swiping is never the only way.",
         ms=[dict(open=True, compact=True)]),
    dict(id="focus-return", title="Focus goes back", why="When the viewer closes and focus drops to the top of the page, keyboard and screen reader users lose their place in the gallery.",
         rule="lightbox.js remembers the thumbnail that opened the viewer and puts focus back on it when it closes, by Close, Esc or the backdrop. Open a photo here and close it.",
         ms=[{}]),
    dict(id="esc", title="Esc", why="Esc is how people leave anything that covers the page; a viewer that ignores it traps them.",
         rule="The viewer is a modal <dialog>, so the browser closes it on Esc. Shown in place in a page (non-modal), lightbox.js closes it on Esc while focus is inside.",
         ms=[dict(open=True)]),
    dict(id="backdrop-dismiss", title="Pressing outside the photo", why="People expect a tap on the dark area around a photo to close it; but a tap that misses an arrow shouldn't throw them out.",
         rule="A press on the empty area of the viewer (or its backdrop) closes it; a press on the photo, the caption or the bar doesn't, and neither does the tap that ends a swipe.",
         ms=[{}]),
    dict(id="alt-text", title="Alt text and caption", why="When the caption repeats the alt text, screen readers read the same words twice; when the alt text is missing, the thumbnail is just “link”.",
         rule="The alt text says what the photo shows (“Bedroom with a double bed…”) and names the thumbnail link; the caption adds what the photo can't show (“fitted wardrobes”, sizes, dates). Never copy one into the other.",
         ms=[dict(open=True, labels=True)]),
    dict(id="announce", title="Read once, as it changes", why="A counter or caption that's a live region talks over everything; one that isn't leaves screen reader users guessing which photo they're on.",
         rule="One visually hidden role=\"status\" line in the viewer: lightbox.js writes “4 of 8: Bathroom with a walk-in shower” there after each move and on open. The visible counter and caption aren't live.",
         ms=[dict(open=True)]),
    dict(id="small-screen", title="Small screens", why="On a phone the side arrows eat a fifth of the width and are hard to reach with a thumb.",
         rule="Under 480px the photo runs edge to edge and Previous and Next move under it, at the two ends of the row; every control is 44px.",
         ms=[dict(open=True, compact=True, width=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a dark viewer loses its edge and round buttons lose their shape.",
         rule="Under forced-colors: active the viewer draws a CanvasText border and the buttons a ButtonText one; the photos keep their colours (forced-color-adjust: none) and focus shows in Highlight.",
         ms=[dict(open=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="A photo that slides or zooms in on every move can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the photo changes without sliding, the viewer opens without zooming, the thumbnails don't grow on hover and the loading ring stands still.",
         ms=[dict(open=True, load="loading")]),
]

SPEC = dict(
    use=["Photos people want to see bigger: a listing, a property inspection, product shots, image attachments.",
         "A set people page through one at a time, with captions that add what a thumbnail can't show."],
    avoid=[("Slides everyone should see without asking, such as featured content", "a carousel"),
           ("One image in an article", "a figure that enlarges in place (Inline zoom, below)"),
           ("PDFs and other documents", "a file preview, or a link to the file"),
           ("Asking for a decision", "a modal dialog")],
    anatomy=[("Root", "", "Required", "data-ug=\"lightbox\", with data-lb-count holding the counter's words (“{n} of {total}”)."),
             ("Grid", "__grid", "Required", "A list named for the set (“Photos of Flat 3, 14 Harbour Road”)."),
             ("Thumbnail", "__thumb", "Required", "A link to the full photo, named by its alt text; without the script it opens the file."),
             ("Thumbnail label", "__label", "Optional", "A short name under the photo; it joins the link's name."),
             ("Viewer", "__view", "Required", "A <dialog> opened with showModal(), named “Photo viewer”."),
             ("Counter", "__count", "Required", "“3 of 8”. Left out with one photo."),
             ("Download", "__dl", "Optional", "A link to the file with the download attribute."),
             ("Close", "__close", "Required", "A 44px submit button of the viewer's method=\"dialog\" form: closes it with no script."),
             ("Photo", "__img", "Required", "The large photo, whole (object-fit: contain), with the same alt text as its thumbnail."),
             ("Caption", "__cap", "Optional", "What the photo can't show; scrolls after four lines."),
             ("Previous", "__prev", "Required", "aria-disabled on the first photo unless the set wraps."),
             ("Next", "__next", "Required", "aria-disabled on the last photo unless the set wraps."),
             ("Status", "__live", "Required", "A visually hidden role=\"status\" line; the script writes the counter and caption there.")],
    keys=[("Tab", "Moves through the thumbnails, one link each. In the viewer: Download, Close, Previous, Next, and back; focus stays in the viewer while it's open."),
          ("Enter", "On a thumbnail: opens the viewer on that photo with focus on Close (lightbox.js). On a button: presses it."),
          ("← →", "The previous and the next photo, mirrored in right-to-left. At the first and the last photo they stop."),
          ("Home and End", "The first and the last photo."),
          ("Esc", "Closes the viewer, and focus goes back to the thumbnail that opened it.")],
    sr=[("Thumbnail", "“Bedroom with a double bed, a blue blanket and a lamp by the window, link”, in “Photos of Flat 3, 14 Harbour Road, list, 8 items”."),
        ("Opening", "“Photo viewer, dialog. Close, button.” Then, politely: “3 of 8: Main bedroom with fitted wardrobes.”"),
        ("Next", "“Next photo, button.” Pressing it reads “4 of 8: Bathroom with a walk-in shower” once, from the status line."),
        ("The photo", "Its alt text, then the caption, read as one figure."),
        ("Last photo", "“Next photo, button, dimmed”: it's aria-disabled, so it stays in the tab order and nothing moves."),
        ("Failed photo", "“This photo couldn't be loaded”, then the caption, which is still shown.")],
    responsive=[("Grid", "Four columns that share the width; thumbnails are square, cropped to the middle, and never under 44px."),
                ("Viewer", "Full screen when open: the photo as large as fits under the bar and over its caption, Previous and Next at its sides."),
                ("Phones", "Under 480px the photo runs edge to edge and Previous and Next move under it, at the two ends of the row; every control is 44px."),
                ("Touch", "Swipe the photo sideways for the next or previous one; touch-action: pan-y pinch-zoom keeps scrolling and zoom."),
                ("Zoom 200%", "The caption scrolls in its own area after four lines and the viewer scrolls, so the buttons stay reachable."),
                ("High contrast", "The viewer and buttons keep a CanvasText or ButtonText edge, focus shows in Highlight and the photos keep their colours.")],
    dos=[(dict(open=True, nav=False), "Don't make swiping the only way to the next photo.",
          dict(open=True), "Do give every viewer Previous and Next buttons and the arrow keys; swiping is extra."),
         (dict(open=True, single=True, dead=True), "Don't show “1 of 1” and arrows that go nowhere.",
          dict(open=True, single=True), "Do drop the counter and the arrows when there's only one photo."),
         (dict(open=True, caption=False), "Don't leave the photo to explain itself: which room, how big, when.",
          dict(open=True), "Do add a caption with what the photo can't show; the alt text says what it does show."),
         ],
)
