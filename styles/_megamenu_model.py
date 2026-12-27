"""Mega menus, covered end to end: one anatomy (a labelled <nav> holding a list of top items; a top item is either a
plain link or a disclosure that opens a panel of headed groups of links, with an optional featured card and a link to
everything), six looks, every state and the edge cases of a site's main navigation. Rendered by render() here and, in
the browser, by src/assets/js/render-megamenu.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <nav class="mega-{look}[ --stacked][ --float]" [lang] [dir] data-ug="megamenu" aria-label="Main">
            <ul __bar role="list">
              <li __top>
                <details __drop name="{uid}" [open]>
                  <summary __trigger [aria-current="true"]>Products <svg __chev></summary>
                  <div __panel[ __panel--feature]>
                    <div __groups>
                      <div __group> [<h3 __heading>Platform</h3>]
                        <ul __links role="list"> <li><a __link[ __link--ico] href [aria-current="page"]> [<svg __ico>] <span __text>Analytics</span> [<span __desc>Dashboards and reports</span>] </a></li> … </ul>
                      </div> …
                    </div>
                    [<div __feature> <p __kicker>New</p> <p __ftitle> <p __ftext> <a __cta href>See what's new <svg __arrow></a> </div>]
                    [<p __foot><a __all href>All products <svg __arrow></a></p>]
                  </div>
                </details>
              </li>
              <li __top><a __trigger href="/pricing" [aria-current="page"]>Pricing</a></li>
            </ul>
          </nav>
This is the disclosure navigation pattern, not a menu: no role="menu", no menuitem, no arrow-key roving. Tab moves
through every top item and every link of an open panel in reading order. The markup alone works: each top item is a
native <details>, so it opens and closes without a script, and the shared name attribute keeps one open at a time.
megamenu.js turns each <details> into a <button aria-expanded aria-controls> and a region, closes the open panel on
Escape (focus back on its button), on a click outside and when focus leaves the nav, and writes the open panel's
height into --_open on the nav so the page can make room for it. The layout answers to the nav's own width (a
container query): under 400px, or with --stacked, the same markup is an accordion. Every company, product and page
here is invented.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>',
         "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
         "dot": '<circle cx="12" cy="12" r="3"/>',
         "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
         "bolt": '<path d="M13 3 5 13h6l-1 8 8-10h-6z"/>',
         "inbox": '<path d="M4 13 6 5h12l2 8v6H4z"/><path d="M4 13h5a3 3 0 0 0 6 0h5"/>',
         "plug": '<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>',
         "phone": '<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 17h2"/>',
         "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13 6l-2 12"/>',
         "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5a3 3 0 0 1 0 6M18 20a6 6 0 0 0-2-4.5"/>',
         "book": '<path d="M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6z"/><path d="M6 3v18M10 8h4"/>',
         "file": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 13h5M10 17h5"/>',
         "folder": '<path d="M3 7a1 1 0 0 1 1-1h5l2 2h9a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>',
         "task": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
         "board": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16M15 4v10"/>',
         "form": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h4"/>'}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_h the bar's height, --_px its inline padding,
# --_lx a link's inline padding, --_hover / --_press a top item's fills, --_lhover a link's, --_on / --_onfg the open
# top item's fill and ink). rules: its own CSS; {c} = the look, {w} = the look while it is not forced to stack, for
# rules that belong to the wide layout (always inside @container).
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
OPEN = '.{c}__drop[open] > .{c}__trigger, .{c}__trigger[aria-expanded="true"]'
WOPEN = '{w} .{c}__drop[open] > .{c}__trigger, {w} .{c}__trigger[aria-expanded="true"]'
UNDERLINE = ".{c}__link:hover .{c}__text { text-decoration: underline; text-underline-offset: 4px; }"
LOOKS = [
    dict(id="columns", name="Hairline columns", family="Minimal",
         root="--_hover: transparent; --_press: transparent; --_on: transparent; --_lhover: transparent;",
         rules=[
             ".{c}__trigger { color: var(--_mut); }",
             ".{c}__trigger:hover { color: var(--_fg); }",
             OPEN + ", .{c}__trigger[aria-current] { color: var(--_fg); }",
             UNDERLINE,
             ".{c}__feature { margin-inline: var(--_lx); padding: calc(14px * var(--_k)) 0 0; border-radius: 0; border-block-start-color: var(--_rule); background: transparent; }",
             "@container (min-width: 400px) { {w} .{c}__bar, {w} .{c}__panel { border-block-end: 1px solid var(--_rule); } {w} .{c}__panel { margin-block-start: 1px; } {w} .{c}__trigger { position: relative; } "
             + WOPEN.replace(", ", "::after, ") + '::after { content: ""; position: absolute; inset-inline: calc(8px * var(--_k)); inset-block-end: calc(-1 * max((var(--_h) - var(--_t)) / 2, 6px * var(--_k)) - 1px); height: 2px; background: currentColor; } }',
             "@container (min-width: 680px) { {w} .{c}__feature { padding-block: 0; padding-inline-start: calc(24px * var(--_k)); border-block-start-color: transparent; border-inline-start-color: var(--_rule); } }"],
         note="The reference: a bar on a hairline and, under it, plain columns of links with quiet headings. Nothing is boxed. The open item turns to the page's ink and gets a short rule on the bar's edge; links underline on hover. For sites where the content should carry the page."),
    dict(id="card", name="Floating card", family="Floating",
         root="--_r: 10px; --_on: var(--_soft);",
         rules=[
             "@container (min-width: 400px) { {w} .{c}__trigger { border-radius: 999px; } "
             "{w} .{c}__panel { inset-inline: var(--_px); margin-block-end: 14px; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); box-shadow: 0 12px 32px rgb(16 24 40 / .12); } "
             "{w} .{c}__feature { margin-inline: 0; } }",
             "@container (min-width: 680px) { {w} .{c}__panel--feature { grid-template-columns: minmax(0, 1fr) minmax(0, 264px); align-items: stretch; column-gap: calc(12px * var(--_k)); } {w} .{c}__feature { padding: calc(20px * var(--_k)); } }"],
         note="Pill-shaped top items and a panel that is one raised card, set in from the bar's ends, with the featured card as a tinted tile inside it. Links are soft rows with a description each. For product sites with a handful of things to explain."),
    dict(id="rows", name="Index rows", family="Rows",
         root="--_px: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         rules=[
             ".{c}__heading { color: var(--_fg); font-size: 13px; line-height: 20px; }",
             "@container (min-width: 400px) { {w} .{c}__panel { grid-template-columns: minmax(0, 1fr); gap: 0; padding-block: 0; border-block-start: 1px solid var(--_rule); } {w} .{c}__groups { grid-template-columns: minmax(0, 1fr); gap: 0; } "
             "{w} .{c}__group { grid-template-columns: minmax(84px, 132px) minmax(0, 1fr); column-gap: 12px; padding-block: calc(10px * var(--_k)); border-block-end: 1px solid var(--_rule); } {w} .{c}__group:last-child { border-block-end: 0; } "
             "{w} .{c}__heading { padding-block-start: calc((var(--_t) - 20px) / 2); } {w} .{c}__links { grid-column: 2; grid-template-columns: repeat(auto-fill, minmax(min(100%, 150px), 1fr)); column-gap: 4px; } "
             "{w} .{c}__feature { grid-template-columns: minmax(84px, 132px) minmax(0, 1fr) auto; column-gap: 12px; margin: 0; padding: calc(12px * var(--_k)) var(--_lx); border-radius: 0; border-block-start-color: var(--_rule); background: transparent; } "
             "{w} .{c}__kicker { grid-row: 1 / span 2; align-self: start; margin: 0; } {w} .{c}__ftitle, {w} .{c}__ftext { grid-column: 2; } {w} .{c}__cta { grid-column: 3; grid-row: 1 / span 2; align-self: center; } "
             "{w} .{c}__foot { padding-block: calc(4px * var(--_k)); border-block-start: 1px solid var(--_rule); } }"],
         note="One framed sheet. Each group is a ruled row with its heading at the start and its links running across, so a long list reads like an index; the featured card is one more row. For documentation, directories and sites with many links per group."),
    dict(id="band", name="Tinted band", family="Tinted",
         root=("--_bg: var(--bg-2, #f4f5f7); --_soft: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318)); --_on: var(--bg, #ffffff); "
               "--_lhover: transparent; --_h: calc(56px * var(--_k)); --_px: calc(16px * var(--_k));"),
         rules=[
             ".{c}__text { font-size: 16px; font-weight: 600; line-height: 22px; }",
             UNDERLINE,
             "@container (min-width: 400px) { {w} .{c}__panel { padding-block: calc(20px * var(--_k)) calc(28px * var(--_k)); border-block-start: 1px solid color-mix(in srgb, var(--_fg) 14%, transparent); } "
             "{w} .{c}__groups { row-gap: calc(24px * var(--_k)); } }"],
         note="The bar and the open panel are one band of the page's second surface, edge to edge, with larger link names and the featured card as the only light tile. The open item is a light tile too. For a few big destinations, the way a shop or a product family is laid out."),
    dict(id="tiles", name="Tile grid", family="Outlined",
         root="--_r: 10px; --_on: transparent; --_lhover: transparent;",
         rules=[
             ".{c}__links { gap: calc(8px * var(--_k)); } .{c}__heading { padding-inline: 2px; padding-block-end: calc(4px * var(--_k)); }",
             ".{c}__link { padding: calc(12px * var(--_k)) 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; transition: border-color .15s, background-color .15s; }",
             ".{c}__link:hover { border-color: var(--_fg); }",
             ".{c}__link[aria-current] { border-color: var(--_fg); box-shadow: inset 0 0 0 1px var(--_fg); }",
             OPEN + " { box-shadow: inset 0 0 0 1px var(--_fg); }",
             ".{c}__feature { margin-inline: 0; } .{c}__foot { padding-inline: 2px; }",
             "@container (min-width: 400px) { {w} .{c}__panel { padding-inline: calc(var(--_px) + 8px * var(--_k)); } }"],
         note="Every link is its own outlined tile, name over description, in a grid under each heading; the open item and the current page take a full ink outline. Nothing floats and nothing is filled except the featured card. For launchers and product menus where each entry deserves a box."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_rule: var(--fg, #111318); --_ring: var(--fg, #111318); --_r: 0; "
               "--_hover: color-mix(in srgb, var(--_fg) 12%, transparent); --_press: color-mix(in srgb, var(--_fg) 22%, transparent); --_on: var(--_fg); --_onfg: var(--_bg); --_lhover: transparent; "
               "border: 2px solid var(--_fg); box-shadow: 4px 4px 0 var(--_fg); " + MONO),
         rules=[
             ".{c}__trigger, .{c}__heading { font-weight: 700; text-transform: uppercase; } .{c}__trigger { font-size: 12px; } .{c}__top { border-block-start-width: 2px; } "
             + OPEN.replace(", ", " .{c}__chev, ") + " .{c}__chev { color: inherit; }",
             ".{c}__link:hover { box-shadow: inset 0 0 0 2px var(--_fg); }",
             ".{c}__feature { --_fg: #111111; --_mut: #111111; --_ring: #111111; border: 2px solid #111111; border-radius: 0; background: #ffd23f; color: #111111; }",
             ".{c}__kicker { border-width: 2px; border-radius: 0; text-transform: uppercase; }",
             "@container (min-width: 400px) { {w} .{c}__panel { border-block-start: 2px solid var(--_fg); } }",
             "@media (forced-colors: active) { .{c}__feature { --_fg: CanvasText; --_mut: CanvasText; --_ring: Highlight; } }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace capitals. The open item inverts to the page's ink, links get a boxed hover and the featured card is a fixed yellow block with dark text. For internal tools and sites with a personality."),
]
FAMILIES = ["Minimal", "Floating", "Rows", "Tinted", "Outlined", "Playful"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations.
# The base is the stacked layout (an accordion); the wide layout is added from 400px of the nav's own width.
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: var(--line, #e5e7eb); --_soft: var(--bg-2, #f4f5f7); --_ring: var(--accent, #2f62e8); "
    "--_hover: color-mix(in srgb, var(--_fg) 7%, transparent); --_press: color-mix(in srgb, var(--_fg) 13%, transparent); --_h: calc(52px * var(--_k)); --_t: max(36px, calc(36px * var(--_k))); --_px: calc(12px * var(--_k)); --_lx: 10px; --_r: 10px; "
    "container-type: inline-size; position: relative; box-sizing: border-box; width: 100%; margin: 0; padding-block-end: var(--_open, 0px); background: var(--_bg); color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    # --float: the open panel lies over the page instead of making room for itself (so does the panel of a <details>
    # megamenu.js has not turned into a button: nothing has measured it)
    ".{c}--float { padding-block-end: 0; }",
    ".{c}__bar { position: relative; display: flex; flex-direction: column; box-sizing: border-box; margin: 0; padding: 0; list-style: none; } .{c}__top { min-width: 0; border-block-start: 1px solid var(--_rule); } .{c}__top:first-child { border-block-start-color: transparent; }",
    # a top item: a <summary> (a <button> once megamenu.js has run) or a plain link
    ".{c}__trigger { display: flex; align-items: center; justify-content: space-between; gap: 6px; box-sizing: border-box; width: 100%; min-height: 44px; margin: 0; padding: 0 var(--_px); border: 0; border-radius: var(--_r); background: transparent; color: inherit; "
    "font: inherit; font-weight: 500; text-align: start; text-decoration: none; cursor: pointer; list-style: none; transition: background-color .15s, color .15s; } .{c}__trigger::-webkit-details-marker { display: none; }",
    ".{c}__trigger:hover { background: var(--_hover); }",
    ".{c}__trigger:active { background: var(--_press); }",
    OPEN + " { background: var(--_on, var(--_hover)); color: var(--_onfg, inherit); }",
    ".{c}__chev { flex: none; color: var(--_mut); transition: rotate .15s; } " + OPEN.replace(", ", " .{c}__chev, ") + " .{c}__chev { rotate: 180deg; }",
    # where you are: weight and an underline, never colour alone
    ".{c}__trigger[aria-current] { font-weight: 700; text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px; } .{c}__link[aria-current] .{c}__text { font-weight: 700; text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 4px; }",
    # the panel: headed groups of links. Stacked, it sits under its top item; megamenu.js hides a closed one with [hidden]
    ".{c}__panel { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); box-sizing: border-box; padding: calc(4px * var(--_k)) calc(var(--_px) - var(--_lx)) calc(16px * var(--_k)); } .{c}__panel[hidden] { display: none; }",
    ".{c}__groups { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); min-width: 0; } .{c}__group { display: grid; grid-template-columns: minmax(0, 1fr); align-content: start; gap: calc(4px * var(--_k)); min-width: 0; }",
    ".{c}__heading { margin: 0; padding-inline: var(--_lx); color: var(--_mut); font-size: 12px; font-weight: 600; line-height: 16px; overflow-wrap: anywhere; } .{c}__links { display: grid; grid-template-columns: minmax(0, 1fr); margin: 0; padding: 0; list-style: none; }",
    ".{c}__link { display: grid; grid-template-columns: minmax(0, 1fr); align-content: center; column-gap: 10px; box-sizing: border-box; min-height: 44px; padding: calc(6px * var(--_k)) var(--_lx); border-radius: var(--_r); color: inherit; text-decoration: none; transition: background-color .15s; }",
    ".{c}__link--ico { grid-template-columns: auto minmax(0, 1fr); } .{c}__ico { grid-row: 1 / span 2; align-self: start; margin-block-start: 1px; color: var(--_mut); }",
    ".{c}__link:hover { background: var(--_lhover, var(--_hover)); }",
    ".{c}__link:active { background: var(--_press); }",
    ".{c}__text { font-weight: 500; overflow-wrap: anywhere; } .{c}__desc { color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    # the featured card: one promoted link, said in words, and the way to everything in the section
    ".{c}__feature { display: grid; grid-template-columns: minmax(0, 1fr); justify-items: start; align-content: start; gap: 2px; box-sizing: border-box; min-width: 0; margin-inline: var(--_lx); padding: calc(20px * var(--_k)); border: 1px solid transparent; border-radius: 14px; background: var(--_soft); }",
    ".{c}__kicker { margin: 0 0 6px; padding: 1px 8px; border: 1px solid var(--_mut); border-radius: 6px; font-size: 12px; font-weight: 600; line-height: 16px; } .{c}__ftitle { margin: 0; font-size: 15px; font-weight: 650; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__ftext { margin: 0; color: color-mix(in srgb, var(--_mut) 75%, var(--_fg)); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__cta, .{c}__all { display: inline-flex; align-items: center; gap: 6px; min-height: var(--_t); border-radius: 8px; color: inherit; font-weight: 600; text-decoration: underline transparent; text-underline-offset: 4px; transition: text-decoration-color .15s; }",
    ".{c}__cta:hover, .{c}__all:hover { text-decoration-color: currentColor; }",
    ".{c}__cta:active, .{c}__all:active { translate: 0 1px; }",
    ".{c}__foot { margin: 0; padding-inline: var(--_lx); } .{c}__arrow { flex: none; } .{c}:dir(rtl) .{c}__arrow { scale: -1 1; }",
    ".{c}__trigger:focus-visible, .{c}__link:focus-visible, .{c}__cta:focus-visible, .{c}__all:focus-visible { " + FOCUS + " }",
    # wide: the top items in a row, the open panel placed under the bar across its whole width
    "@container (min-width: 400px) { {w} .{c}__bar { flex-direction: row; flex-wrap: wrap; align-items: center; gap: 0 calc(2px * var(--_k)); min-height: var(--_h); padding: calc(6px * var(--_k)) var(--_px); } {w} .{c}__top { border: 0; } "
    "{w} .{c}__trigger { width: auto; gap: 4px; min-height: var(--_t); padding-inline: calc(8px * var(--_k)); white-space: nowrap; } "
    "{w} .{c}__panel { position: absolute; z-index: 10; inset-inline: 0; inset-block-start: 100%; padding: calc(20px * var(--_k)) calc(var(--_px) + 8px * var(--_k) - var(--_lx)) calc(24px * var(--_k)); } {w} .{c}__panel[hidden] { display: none; } "
    "{w} .{c}__groups { grid-template-columns: repeat(auto-fit, minmax(min(100%, 168px), 1fr)); gap: calc(20px * var(--_k)) calc(12px * var(--_k)); } {w} .{c}__link { min-height: var(--_t); } "
    ".{c}--float:not(.{c}--stacked) .{c}__panel, {w} .{c}__drop[open] > .{c}__panel { z-index: 30; max-height: calc(100dvh - var(--_h) - 16px); overflow-y: auto; overscroll-behavior: contain; background: var(--_bg); box-shadow: 0 12px 32px rgb(16 24 40 / .14); } }",
    "@container (min-width: 680px) { {w} .{c}__panel--feature { grid-template-columns: minmax(0, 1fr) minmax(0, 248px); align-items: start; column-gap: calc(24px * var(--_k)); } {w} .{c}__feature { margin-inline: 0; } {w} .{c}__foot { grid-column: 1 / -1; } }",
]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c} { --_t: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__trigger, .{c}__chev, .{c}__link, .{c}__cta, .{c}__all { transition: none; } .{c}__cta:active, .{c}__all:active { translate: none; } }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_rule: CanvasText; --_soft: Canvas; --_ring: Highlight; --_hover: transparent; --_press: transparent; --_lhover: transparent; --_on: transparent; --_onfg: CanvasText; } "
    ".{c}__panel, .{c}__feature { border: 1px solid CanvasText; } .{c}__trigger:hover, .{c}__link:hover { outline: 1px solid Highlight; outline-offset: -1px; } " + OPEN + " { outline: 2px solid CanvasText; outline-offset: -2px; } "
    ".{c}__trigger:focus-visible, .{c}__link:focus-visible { outline: 2px solid Highlight; outline-offset: 2px; } }",
]


def look_css(L):
    c = f"mega-{L['id']}"
    lines = BASE_CSS + L["rules"] + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{w}", ".{c}:not(.{c}--stacked)").replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
def link(text, href, desc="", icon=""):
    d = dict(text=text, href=href)
    if desc:
        d["desc"] = desc
    if icon:
        d["icon"] = icon
    return d


def group(title, *links):
    return dict(title=title, links=list(links))


def site(w):
    """The sample site's navigation from its words, always in the order of EN below, so a translation is one list."""
    it = iter(w)
    n = lambda: next(it)
    label = n()
    products = dict(id="products", text=n(), groups=[
        group(n(), link(n(), "/products/analytics", n(), "chart"), link(n(), "/products/automations", n(), "bolt"), link(n(), "/products/inbox", n(), "inbox")),
        group(n(), link(n(), "/products/integrations", n(), "plug"), link(n(), "/products/mobile", n(), "phone"), link(n(), "/products/api", n(), "code"))])
    products["feature"] = dict(kicker=n(), title=n(), text=n(), cta=n(), href="/changelog/workflow-builder")
    products["all"] = dict(text=n(), href="/products")
    solutions = dict(id="solutions", text=n(), groups=[
        group(n(), link(n(), "/solutions/support", "", "users"), link(n(), "/solutions/sales", "", "chart"), link(n(), "/solutions/operations", "", "board")),
        group(n(), link(n(), "/solutions/start-ups", "", "bolt"), link(n(), "/solutions/mid-size", "", "users"), link(n(), "/solutions/enterprise", "", "folder"))])
    solutions["all"] = dict(text=n(), href="/solutions")
    resources = dict(id="resources", text=n(), groups=[
        group(n(), link(n(), "/guides", "", "book"), link(n(), "/docs", "", "file"), link(n(), "/templates", "", "form")),
        group(n(), link(n(), "/about", "", "users"), link(n(), "/careers", "", "task"), link(n(), "/contact", "", "inbox"))])
    resources["all"] = dict(text=n(), href="/resources")
    return dict(label=label, items=[products, solutions, resources, dict(text=n(), href="/pricing")])


EN = ["Main",
      "Products", "Platform", "Analytics", "Dashboards and reports", "Automations", "Rules for routine work", "Inbox", "One queue for every channel",
      "Add-ons", "Integrations", "Connect the tools you use", "Mobile app", "Approve and reply on the go", "API", "Build on your own data",
      "New", "Workflow builder", "Map a process once and reuse it in every team.", "See what's new", "All products",
      "Solutions", "By team", "Support", "Sales", "Operations", "By size", "Start-ups", "Mid-size", "Enterprise", "All solutions",
      "Resources", "Learn", "Guides", "Documentation", "Templates", "Company", "About", "Careers", "Contact", "All resources",
      "Pricing"]
BASE = dict(site(EN), current="/products/analytics", open="", stacked=False, float=False, nojs=False,
            desc_on=True, feature_on=True, icons_on=False, foot_on=False)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="megamenu"):
    """HTML for one look in one state. m is BASE updated with the content, the state and the parts. uid names the
    <details> group (the name attribute keeps one open at a time without the script): two navs on a page need two."""
    m = {**BASE, **m}
    c = f"mega-{look['id']}"
    cur = m["current"]
    attrs = [f'class="{c}{" " + c + "--stacked" if m["stacked"] else ""}{" " + c + "--float" if m["float"] else ""}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="megamenu"')
    attrs.append(f'aria-label="{esc(m["label"])}"')
    out = [f'<nav {" ".join(attrs)}>']
    out.append(f'  <ul class="{c}__bar" role="list">')
    for it in m["items"]:
        if not it.get("groups"):
            here = ' aria-current="page"' if cur and it["href"] == cur else ""
            out.append(f'    <li class="{c}__top"><a class="{c}__trigger" href="{esc(it["href"])}"{here}>{esc(it["text"])}</a></li>')
            continue
        feat = it.get("feature") if m["feature_on"] else None
        every = it.get("all")
        inside = [x["href"] for g in it["groups"] for x in g["links"]] + ([every["href"]] if every else [])
        here = ' aria-current="true"' if cur and cur in inside else ""
        out.append(f'    <li class="{c}__top">')
        out.append(f'      <details class="{c}__drop" name="{esc(uid)}"{" open" if m["open"] == it["id"] else ""}>')
        out.append(f'        <summary class="{c}__trigger"{here}>{esc(it["text"])}{icon("chev", c + "__chev", 16)}</summary>')
        out.append(f'        <div class="{c}__panel{" " + c + "__panel--feature" if feat else ""}">')
        out.append(f'          <div class="{c}__groups">')
        for g in it["groups"]:
            out.append(f'            <div class="{c}__group">')
            if g.get("title"):
                out.append(f'              <h3 class="{c}__heading">{esc(g["title"])}</h3>')
            out.append(f'              <ul class="{c}__links" role="list">')
            for x in g["links"]:
                ico = icon(x.get("icon") or "dot", c + "__ico", 18) if m["icons_on"] else ""
                desc = f'<span class="{c}__desc">{esc(x["desc"])}</span>' if m["desc_on"] and x.get("desc") else ""
                at = ' aria-current="page"' if cur and x["href"] == cur else ""
                out.append(f'                <li><a class="{c}__link{" " + c + "__link--ico" if ico else ""}" href="{esc(x["href"])}"{at}>{ico}<span class="{c}__text">{esc(x["text"])}</span>{desc}</a></li>')
            out.append("              </ul>")
            out.append("            </div>")
        out.append("          </div>")
        if feat:
            out.append(f'          <div class="{c}__feature">')
            if feat.get("kicker"):
                out.append(f'            <p class="{c}__kicker">{esc(feat["kicker"])}</p>')
            out.append(f'            <p class="{c}__ftitle">{esc(feat["title"])}</p>')
            if feat.get("text"):
                out.append(f'            <p class="{c}__ftext">{esc(feat["text"])}</p>')
            out.append(f'            <a class="{c}__cta" href="{esc(feat["href"])}">{esc(feat["cta"])}{icon("arrow", c + "__arrow", 16)}</a>')
            out.append("          </div>")
        if every and m["foot_on"]:
            at = ' aria-current="page"' if cur and every["href"] == cur else ""
            out.append(f'          <p class="{c}__foot"><a class="{c}__all" href="{esc(every["href"])}"{at}>{esc(every["text"])}{icon("arrow", c + "__arrow", 16)}</a></p>')
        out.append("        </div>")
        out.append("      </details>")
        out.append("    </li>")
    out.append("  </ul>")
    out.append("</nav>")
    return "\n".join(out)


def named(html):
    """The nav is labelled; it is a disclosure navigation, so there is no menu role anywhere; every top item, link and
    button has text; every <details> has its <summary> and a group name; and one page at most is the current one."""
    if not _re.match(r'<nav class="mega-[^"]*"[^>]* aria-label="[^"]*[^"\s][^"]*"', html):
        return False
    if 'role="menu' in html or "aria-haspopup" in html:
        return False
    for _, inner in _re.findall(r"<(summary|a|button)\b[^>]*>(.*?)</\1>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", _re.sub(r"<svg\b.*?</svg>", "", inner, flags=_re.S)).strip():
            return False
    if html.count("<details ") != html.count("<summary ") or html.count("<details ") != len(_re.findall(r'<details [^>]*name="[^"]+"', html)):
        return False
    return html.count('aria-current="page"') <= 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__drop[open]", 'aria-expanded="true"', "[hidden]", "aria-current", "--stacked", "--float", "@container", "container-type", ":dir(rtl)",
                ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="open", name="Open", m=dict(open="products", current="")),
    dict(id="current", name="Current page", m=dict(open="products")),
    dict(id="stacked", name="Stacked", m=dict(stacked=True)),   # closed here: the edge cases show it open
]
PARITY_STATES = ("default", "open", "current", "stacked")
# Hover and Focus are drawn on one control: the first top item
FORCE_FIRST = ("__top", "__trigger")

DE = ["Hauptnavigation",
      "Produkte", "Plattform", "Analysen", "Dashboards und Berichte", "Automatisierungen", "Regeln für wiederkehrende Aufgaben", "Posteingang", "Eine Warteschlange für alle Kanäle",
      "Erweiterungen", "Integrationen", "Verbinden Sie Ihre vorhandenen Tools", "Mobile App", "Unterwegs freigeben und antworten", "API", "Mit den eigenen Daten entwickeln",
      "Neu", "Workflow-Editor", "Einen Ablauf einmal anlegen und in jedem Team wiederverwenden.", "Neuerungen ansehen", "Alle Produkte",
      "Lösungen", "Nach Team", "Kundenservice", "Vertrieb", "Betrieb", "Nach Größe", "Start-ups", "Mittelstand", "Großunternehmen", "Alle Lösungen",
      "Ressourcen", "Lernen", "Leitfäden", "Dokumentation", "Vorlagen", "Unternehmen", "Über uns", "Karriere", "Kontakt", "Alle Ressourcen",
      "Preise"]
AR = ["التنقل الرئيسي",
      "المنتجات", "المنصة", "التحليلات", "لوحات معلومات وتقارير", "الأتمتة", "قواعد تنجز المهام المتكررة", "صندوق الوارد", "قائمة واحدة لكل القنوات",
      "الإضافات", "التكاملات", "اربط الأدوات التي تستخدمها", "تطبيق الجوال", "وافق وردّ أثناء التنقل", "واجهة البرمجة", "ابنِ على بياناتك",
      "جديد", "منشئ سير العمل", "ارسم الإجراء مرة واحدة وأعد استخدامه في كل فريق.", "اطّلع على الجديد", "كل المنتجات",
      "الحلول", "حسب الفريق", "الدعم", "المبيعات", "العمليات", "حسب الحجم", "الشركات الناشئة", "الشركات المتوسطة", "المؤسسات الكبرى", "كل الحلول",
      "الموارد", "تعلّم", "الأدلة", "التوثيق", "القوالب", "الشركة", "من نحن", "الوظائف", "اتصل بنا", "كل الموارد",
      "الأسعار"]
LONG = ["Main navigation",
        "Products and platform", "Platform for customer operations", "Analytics, dashboards and scheduled reports", "Dashboards and reports for every team, shared on a schedule you set",
        "Automations and approval rules", "Rules that take over the routine work between two teams", "Shared inbox and assignments", "One queue for email, chat and forms, with an owner on every item",
        "Add-ons and extensions", "Integrations and connectors", "Connect the calendar, storage and billing tools you already use", "Mobile app for field teams", "Approve, reply and check a queue while away from a desk",
        "API and webhooks", "Read and write your own data, with a sandbox for testing",
        "New this quarter", "Workflow builder for cross-team processes", "Map a process once, with its approvals and hand-offs, and reuse it in every team that needs it.", "See everything that's new", "All products and add-ons",
        "Solutions by team and size", "By team", "Customer support", "Sales and account management", "Operations and logistics", "By company size", "Start-ups", "Mid-size companies", "Enterprise and public sector", "All solutions",
        "Resources and company", "Learn", "Guides and tutorials", "Documentation", "Templates and examples", "Company", "About the company", "Careers", "Contact and offices", "All resources",
        "Plans and pricing"]

CONTENT = [
    dict(id="long", name="Long text", m=site(LONG)),
    dict(id="translated", name="Translated (German)", m=dict(site(DE), lang="de")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(site(AR), lang="ar", dir="rtl")),
]

PARTS = [
    dict(id="desc", name="Descriptions", on=True, m=dict(desc_on=True), off=dict(desc_on=False)),
    dict(id="feature", name="Featured card", on=True, m=dict(feature_on=True), off=dict(feature_on=False)),
    dict(id="icons", name="Link icons", m=dict(icons_on=True), off=dict(icons_on=False)),
    dict(id="foot", name="Link to everything", m=dict(foot_on=True), off=dict(foot_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Top items and panels", "the navigation itself")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(open="products", icons_on=True, foot_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__bar": "top", "__trigger": "top", "__panel": "left", "__heading": "left", "__link": "left", "__ico": "left", "__desc": "right", "__feature": "right", "__all": "left"}
ANATOMY_PICK = {"__trigger": 0, "__heading": 0, "__link": 1, "__ico": 2, "__desc": 1}
JS = dict(file="megamenu.js", parts=["*"], required=True,
          note="Without the script each top item is a native <details> that opens and closes, one at a time. Escape, closing on a click or on focus outside, and the room made for the open panel need",
          facts="turns each <details> into a button with aria-expanded and aria-controls, keeps one panel open, closes it on Escape with focus back on its button, on a click outside and when focus leaves the nav, and makes room under the bar for the open panel")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-megamenu.js composes the same way; tools/check.py compares the two."""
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
    """What render-megamenu.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ITEMS = BASE["items"]
_OPEN = dict(open="products")
_MINI = dict(feature_on=False, desc_on=False, items=[
    dict(id="products", text="Products", groups=[group("Platform", link("Analytics", "/products/analytics"), link("Automations", "/products/automations")),
                                                 group("Add-ons", link("Integrations", "/products/integrations"), link("API", "/products/api"))]),
    dict(id="solutions", text="Solutions", groups=[group("By team", link("Support", "/solutions/support"), link("Sales", "/solutions/sales")),
                                                   group("By size", link("Start-ups", "/solutions/start-ups"), link("Enterprise", "/solutions/enterprise"))]),
    dict(text="Pricing", href="/pricing")])
_MINI_OPEN = dict(_MINI, open="products")
MANY = dict(open="products", items=[dict(_ITEMS[0], groups=[
    group("Platform", link("Analytics", "/products/analytics"), link("Automations", "/products/automations"), link("Inbox", "/products/inbox"),
          link("Forms", "/products/forms"), link("Knowledge base", "/products/knowledge-base"), link("Reports", "/products/reports")),
    group("Add-ons", link("Integrations", "/products/integrations"), link("Mobile app", "/products/mobile"), link("API", "/products/api"),
          link("Webhooks", "/products/webhooks"), link("Single sign-on", "/products/sso"), link("Audit log", "/products/audit-log")),
    group("For teams", link("Support", "/solutions/support"), link("Sales", "/solutions/sales"), link("Operations", "/solutions/operations"),
          link("Finance", "/solutions/finance"), link("People", "/solutions/people"), link("Legal", "/solutions/legal")),
    group("Get started", link("Quick start", "/guides/quick-start"), link("Import your data", "/guides/import"), link("Invite your team", "/guides/invite"),
          link("Roles and access", "/guides/roles"), link("Security", "/security"), link("System status", "/status"))])] + _ITEMS[1:])
EDGES = [
    dict(id="disclosure-not-menu", title="A disclosure, not a menu", why="role=\"menu\" tells a screen reader to expect an application menu: arrow keys, one Tab stop, no headings. Site links built that way lose their headings and their link list, and Tab skips them all.",
         rule="Each top item is a button that says expanded or collapsed (a <summary> before the script runs) and names its panel with aria-controls. The panel is plain content: headings and lists of links. No role=\"menu\", no menuitem, no arrow-key roving; Tab reaches every link in reading order.",
         ms=[_OPEN], wide=True),
    dict(id="escape-closes", title="Escape closes the panel", why="A panel that only closes by clicking its button again leaves keyboard users to Tab back through every link to get out.",
         rule="Escape closes the open panel from the button or from any link inside it. It closes nothing else: megamenu.js consumes the key press, so a drawer around the nav that listens for Escape does not close with it.",
         ms=[_MINI_OPEN]),
    dict(id="focus-return", title="Focus goes back to the button", why="If the panel closes and focus is dropped, the next Tab starts from the top of the page and the place in the navigation is lost.",
         rule="After Escape, focus is on the button that opened the panel, which now says collapsed. megamenu.js never moves focus on open: the first Tab from the button goes to the panel's first link, because the panel follows its button in the markup.",
         ms=[_MINI_OPEN]),
    dict(id="click-not-hover", title="Opens on a press, never on hover alone", why="Panels that open on hover open by accident on the way to something else, close when the pointer cuts a corner, and don't exist on touch screens or for keyboard users.",
         rule="A panel opens on a click, a tap, Enter or Space, and stays open until it is closed. Hover only tints the top item. There is no timer and no hover zone to stay inside.",
         ms=[_MINI]),
    dict(id="one-open", title="One panel at a time", why="Two open panels cover each other when they float, and push the page twice as far when they don't.",
         rule="Opening a panel closes the one that was open. Without the script the <details> elements share a name attribute, so the browser does the same.",
         ms=[dict(_MINI, open="solutions")]),
    dict(id="outside-click", title="A click or focus outside closes it", why="An open panel that stays when people click the page, or Tab past the navigation, is left covering or pushing the content they went to read.",
         rule="A click anywhere outside the nav closes the panel, and so does focus moving out of the nav. Moving focus between top items inside the nav does not. A panel that was open in the HTML when the page loaded is left alone until someone uses the nav.",
         ms=[_MINI]),
    dict(id="current-page", title="Where you are", why="A current page shown only by colour is lost on colour-blind people and in high contrast, and a closed panel hides it completely.",
         rule="The link for the current page carries aria-current=\"page\" and is bold and underlined. The top item that holds it carries aria-current=\"true\" and is bold and underlined too, so the section shows while its panel is closed.",
         ms=[{}, _OPEN], wide=True),
    dict(id="many-links", title="Many links", why="A section with two dozen links turns into a wall, or into a panel taller than the screen whose last rows can't be reached.",
         rule="Groups take the columns that fit and wrap onto more rows; each column is at least 168px, so names stay on one line where they can. Every group keeps its heading. A panel that floats (--float) stops at the height of the screen and scrolls inside itself.",
         ms=[MANY], wide=True),
    dict(id="long-label", title="Long labels", why="Top items named by a marketing team run to four words, and link names to a sentence; a bar that can't wrap pushes the last item off the screen.",
         rule="Top items stay on one line each and the bar wraps onto a second row when they don't fit; the panel then starts under the second row. Link names, descriptions and headings wrap inside their column. Nothing is cut with an ellipsis.",
         ms=[dict(CONTENT[0]["m"], **_OPEN)], wide=True),
    dict(id="featured-card", title="One featured card", why="A panel with a promotion in every corner stops being navigation, and a card that is only a picture says nothing to a screen reader.",
         rule="A section has one featured card at most, after its links in the markup and in the Tab order. It is text: a short label, a title, one sentence and one link whose words say where it goes. Beside the groups from 680px, under them below that.",
         ms=[_OPEN, dict(_OPEN, feature_on=False)], wide=True),
    dict(id="no-script", title="Without the script", why="If megamenu.js is blocked or fails, buttons that do nothing leave people with a navigation they can't open.",
         rule="The markup alone is a working navigation: every top item is a native <details> with a <summary>, so a click, Enter or Space opens and closes it, and the shared name keeps one open at a time. What is missing is Escape, closing on a click outside, and the room made under the bar: wide, an open panel lies over the page with a fill and a shadow of its own. Shown narrow here, where the panel is in the flow.",
         ms=[dict(_MINI, nojs=True, width="narrow")]),
    dict(id="touch-size", title="Touch targets", why="Top items sit side by side and links sit in tight columns; at 28px tall a thumb opens the wrong section.",
         rule="Top items and links are at least 36px tall, and 44px where the pointer is coarse. Stacked, every row is 44px tall and as wide as the nav in every case.",
         ms=[dict(_MINI, stacked=True, open="solutions")]),
    dict(id="translation", title="30% longer when translated", why="“Products” becomes “Produkte”, but “Add-ons” becomes “Erweiterungen” and descriptions grow by a third; columns sized for English overlap.",
         rule="Columns share the panel's width and text wraps inside them. Set lang on the nav so hyphenation and the screen reader's voice follow the language. Every word is in the markup; megamenu.js writes none.",
         ms=[dict(CONTENT[1]["m"], **_OPEN)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first top item is on the right and arrows point the other way; anything placed with left and right ends up mirrored wrongly.",
         rule="The layout uses logical properties throughout, so the bar, the columns and the featured card mirror by themselves. The arrow after a link flips; the chevron doesn't need to.",
         ms=[dict(CONTENT[2]["m"], **_OPEN)], wide=True),
    dict(id="narrow", title="Narrow screens", why="Four top items and a panel of columns don't fit a 320px screen, and a panel that floats there covers the whole page.",
         rule="Under 400px of its own width the nav is an accordion: each top item is a full-width row, 44px tall, and its panel opens under it in the page's flow, groups one under the other. Add --stacked to get the same inside a wide drawer. Nothing scrolls sideways.",
         ms=[dict(_MINI_OPEN, width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so the open item's tint, the featured card's fill and the panel's edge all disappear.",
         rule="The open top item gets a CanvasText outline, the panel and the featured card CanvasText borders, hover a Highlight outline and focus a Highlight ring. The current page keeps its weight and underline, which are text and need no colour.",
         ms=[_OPEN], wide=True),
]

_SMALL = dict(open="products", items=[dict(id="products", text="Products", groups=[group("", link("Analytics", "/products/analytics"), link("Inbox", "/products/inbox"))])] + _ITEMS[1:])
_FLAT = dict(open="products", items=[dict(text="Analytics", href="/products/analytics"), dict(text="Inbox", href="/products/inbox")] + _ITEMS[1:])
_HEAP = dict(open="products", feature_on=False, items=[dict(id="products", text="Products", groups=[
    group("", link("Analytics", "/products/analytics"), link("Automations", "/products/automations"), link("Inbox", "/products/inbox"), link("Forms", "/products/forms")),
    group("", link("Integrations", "/products/integrations"), link("Mobile app", "/products/mobile"), link("API", "/products/api"), link("Webhooks", "/products/webhooks")),
    group("", link("Reports", "/products/reports"), link("Single sign-on", "/products/sso"), link("Audit log", "/products/audit-log"), link("Knowledge base", "/products/knowledge-base"))])] + _ITEMS[1:])
_ECHO = dict(open="products", feature_on=False, items=[dict(_ITEMS[0], groups=[
    group("Platform", link("Analytics", "/products/analytics", "Our analytics product"), link("Automations", "/products/automations", "Automate with automations"), link("Inbox", "/products/inbox", "The inbox for your team")),
    group("Add-ons", link("Integrations", "/products/integrations", "All of our integrations"), link("Mobile app", "/products/mobile", "Our app for mobile"), link("API", "/products/api", "The API"))])] + _ITEMS[1:])

SPEC = dict(
    use=["The main navigation of a site with more pages than a row of links can hold: three to six top items, each opening grouped links.",
         "Sections people need to scan before they choose, such as products with a line on what each one does.",
         "A documentation or shop header where each section has its own groups, and the same markup has to fold into an accordion on a phone."],
    avoid=[("Five links or fewer in a section", "a plain row of links, or a small dropdown menu"),
           ("Actions on the current screen (Rename, Duplicate, Delete)", "a menu: role=\"menu\" with arrow keys"),
           ("The pages of an app with a sidebar", "side navigation"),
           ("Switching views of the same content", "tabs"),
           ("Search results or commands", "a command palette")],
    anatomy=[("Bar", "__bar", "Required", "A list inside a labelled <nav>. Top items are its only children, so a screen reader says how many there are."),
             ("Top item", "__trigger", "Required", "A <summary> that megamenu.js turns into a button with aria-expanded and aria-controls, or a plain link when the section has no panel."),
             ("Panel", "__panel", "Required", "Plain content after its button in the markup, so Tab goes straight into it. Never a menu."),
             ("Group heading", "__heading", "Optional", "Text that names a group of links. Use the heading level that fits your page."),
             ("Link", "__link", "Required", "A real link. The one for the current page carries aria-current=\"page\"."),
             ("Link icon", "__ico", "Optional", "Decorative and hidden from screen readers: the name beside it says what it is."),
             ("Description", "__desc", "Optional", "A few words on what is behind the link, part of the link's name."),
             ("Featured card", "__feature", "Optional", "One promoted link per section, as text: a label, a title, a sentence and a link."),
             ("Link to everything", "__all", "Optional", "The section's own page, for people who didn't find what they wanted in the panel.")],
    keys=[("Tab / Shift+Tab", "Moves through the top items and, when a panel is open, through its links in reading order before the next top item."),
          ("Enter or Space", "On a top item with a panel: opens it, or closes it if it is open, and closes any other. Focus stays on the button."),
          ("Enter", "On a link: follows it."),
          ("Esc", "Closes the open panel and returns focus to its button. With no panel open it does nothing."),
          ("↑ ↓ ← →", "Not used: this is not a menu. The arrow keys scroll the page as usual.")],
    sr=[("The nav", "“Main, navigation”, then “list, 4 items”."),
        ("A top item", "“Products, collapsed, button.” After a press: “expanded”."),
        ("The section you are in", "“Products, current, collapsed, button.”"),
        ("Inside the panel", "“Platform, heading level 3. List, 3 items. Analytics, Dashboards and reports, current page, link.”"),
        ("The featured card", "“New. Workflow builder. Map a process once and reuse it in every team. See what's new, link.”"),
        ("After Escape", "Focus is on the button: “Products, collapsed, button.” Nothing else is announced.")],
    responsive=[("Wide (400px and up)", "Top items in a row; the open panel sits under the bar across its whole width and the nav grows to make room for it."),
                ("From 680px", "The featured card moves beside the groups."),
                ("Narrow (under 400px)", "An accordion: full-width rows 44px tall, each panel under its row, groups one under the other."),
                ("In a drawer", "Add --stacked for the accordion at any width. Add --float for a panel that lies over the page and scrolls inside the screen's height."),
                ("Zoom 200%", "The nav measures itself, so zoom folds it the same way as a narrow window."),
                ("High contrast", "Outlines and borders in system colours; the current page stays bold and underlined.")],
    dos=[(_HEAP, "Don't pour a section's links into the panel without groups.",
          dict(MANY), "Do name each group, so people scan headings before links."),
         (_SMALL, "Don't open a panel for two links.",
          _FLAT, "Do put them in the bar as plain links."),
         (_ECHO, "Don't write descriptions that repeat the name.",
          dict(open="products", feature_on=False), "Do say what is behind the link in a few words, or leave the description out.")],
)
