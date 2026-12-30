"""File managers, covered end to end: one anatomy (where you are, as a path; folders and files in a real table with a
checkbox, a name, a date and a size each; a bar that counts and acts on what is ticked; the same items as a grid of
tiles), six looks, every state and the edge cases of browsing files. Rendered by render() here and, in the browser,
by src/assets/js/render-files.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="fm-{look}[ --scroll]" [lang] [dir] data-ug="files" data-view="list|grid" [data-state] aria-labelledby>
            [<p __lead id>Choose files</p>]
            <div __top>
              <nav __path aria-label="Folder path"> <ol __crumbs> <li __crumb> <a __up href>Files</a> </li> …
                <li __crumb aria-current="page"> <h3 __title id>Spring launch</h3> </li> </ol> </nav>
              [<div __views role="group" aria-label="View" hidden> <button __view data-view="list" aria-pressed aria-label="List view"> <button __view data-view="grid" …> </div>]
            </div>
            [<p __fine>]
            <div __fail hidden> <svg __warn> <p __error id> <button __button __retry aria-describedby>Try again</button> </div>
            <form __form method="post">
              <div __list data-sortby="Sort by">
                list view:  <table __table> <caption __caption>Files in Spring launch</caption>
                              <thead> <tr> <td __col __col--pick> <label __check __check--all hidden> <input __all type="checkbox" aria-label="Select all"> </label> </td>
                                <th __col __col--name scope="col" aria-sort="ascending"> <span __label>Name</span> <button __order data-key="name" data-dir="ascending" hidden>Name</button> </th> … </tr> </thead>
                              <tbody __body> <tr __item data-kind="folder|file" data-modified="2026-05-02" data-size="12">
                                <td __pick> <label __check> <input __box type="checkbox" name="items" value aria-label="Select Contracts"> </label> </td>
                                <th __cell scope="row"> <div __entry> <span __icon aria-hidden> <svg> </span> <a __name href>Contracts</a>
                                  <span __meta> <span __kind>Folder</span> [<span __by>] [<time __date datetime>] [<span __weight>] </span> </div> </th>
                                [<td __owner>] [<td __modified> <time datetime>2 May 2026</time> </td>] [<td __size>12 items</td>] </tr> … </tbody> </table>
                grid view:  <div __gridhead hidden> <label __check __check--all> … </label> <div __sortby role="group" aria-label="Sort by"> <button __order aria-pressed> … </div> </div>
                            <ul __tiles role="list" aria-label="Files in Spring launch"> <li __item data-kind …> <label __check> … </label> <div __entry> … </div> </li> … </ul>
              </div>
              <div __bar> <p __selected role="status" data-count-one data-count-other data-picked-one data-picked-other>5 items</p>
                [<button __button __cancel formmethod="dialog">Cancel</button>]
                <div __actions> <button __act type="submit" name="action" value="download">Download</button> … <button __act __act--danger … value="delete">Delete…</button> </div> </div>
            </form>
            <div __empty hidden> <p __none>This folder is empty</p> <a __button __add href>Upload files</a> </div>
            <p __status role="status" data-sorted data-ascending data-descending>      files.js speaks here: the new sort order, the new view
          </section>
The markup alone is a working page: every name is a link, every checkbox posts with the form, and each action is a
submit button that says which action it is. What only a script can do ships with the hidden attribute: Select all, the
sort buttons in the headers and the view switch. files.js shows them, keeps Select all in step (mixed when only some
are ticked), counts what is ticked in the bar and hides the actions while nothing is, sorts the rows it has with
folders first, and rebuilds the same items as tiles and back. It fires events and leaves the work to your code:
nothing is stored, deleted or sent. Every folder, file and person here is invented.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
         "grid": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>',
         # file types: the icon is never the only sign, the word beside the name says the same
         "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
         "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
         "image": '<path d="M4 5h16v14H4z"/><path d="m4 16 5-5 4 4 2-2 5 5"/><path d="M15 9h.01"/>',
         "sheet": '<path d="M4 5h16v14H4z"/><path d="M4 10h16M4 15h16M10 5v14"/>',
         "video": '<path d="M4 5h16v14H4z"/><path d="m10 9 5 3-5 3z"/>',
         "archive": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M10 11h2M10 14h2M10 17h2"/>',
         "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13 5l-2 14"/>'}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# view: the view a look opens in ("grid" for the two looks built around tiles); the switch shows the other.
# narrow: the container width (px) under which the Modified and Size columns fold into a line under the name.
# root: the look's variables and surface, written into the root rule (--_w width, --_tile the icon's fill, --_tw the
# least width of a tile, --_card a tile's resting fill, --_hov / --_sel the hovered and the ticked row).
# rules: its own CSS, {c} = the look.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
LOOKS = [
    dict(id="hairline", name="Hairline", family="Minimal", root="--_w: 520px; --_tile: transparent;",
         rules=[
             ".{c}__top { align-items: flex-end; } .{c}__crumb:last-child { flex-basis: 100%; } .{c}__title { padding-block: 2px 4px; font-size: 20px; line-height: 28px; letter-spacing: -.01em; }",
             ".{c}__crumb:last-child::before { content: none; } .{c}__icon { width: 20px; margin-inline-end: 12px; }"],
         note="The reference file manager: the path above a large folder name, then a plain table between hairlines with two-line rows, bare icons and the count and actions underneath. For a files page where the names should carry the screen."),
    dict(id="cards", name="Cards", family="Cards", view="grid",
         root=("--_w: 520px; --_tw: 220px; --_tile: var(--bg, #ffffff); --_hov: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); "
               "--_sel: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #ffffff));"),
         rules=[
             ".{c}__title { font-size: 16px; } .{c}__gridhead { border: 0; } .{c}__tiles { --_card: var(--bg-2, #f4f5f7); padding-block-start: 0; } .{c}__icon { border-radius: 10px; }",
             ".{c}__tiles .{c}__item { padding-block: calc(16px * var(--_k)); padding-inline-start: 16px; border-color: transparent; border-radius: 16px; } .{c}__tiles .{c}__check { inset-block-start: calc(16px * var(--_k)); }",
             # while something is ticked the bar is one block in the page's ink: fill and ink both come from the tokens
             ".{c}__form:has(.{c}__box:checked) .{c}__bar { --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 92%, var(--fg, #111318)); --_edge: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); "
             "--_ring: var(--bg, #ffffff); --_bad: var(--bg, #ffffff); padding-block: 6px; padding-inline: 14px 6px; border-radius: 14px; background: var(--fg, #111318); }",
             "@media (forced-colors: active) { .{c}__form:has(.{c}__box:checked) .{c}__bar { --_fg: CanvasText; --_mut: CanvasText; --_edge: ButtonText; --_ring: Highlight; --_bad: CanvasText; border: 1px solid CanvasText; } }"],
         note="Opens as a grid: each folder and file is a soft card with its icon on a light tile, two to a row. Tick one and the bar under the grid turns into a single dark block with the count and the actions. For shared drives and project spaces with a few dozen items."),
    dict(id="rail", name="Folder rail", family="Rail", narrow=560,
         root="--_w: 640px; --_tile: transparent; display: flex; flex-wrap: wrap; align-items: stretch; column-gap: 16px;",
         rules=[
             ".{c} > * { flex: 999 1 300px; min-width: 0; } .{c}__icon { width: 20px; }",
             # from 440px the path stands beside the list as a rail: one step in for each level, the view switch at its foot
             "@container (min-width: 440px) { .{c}__top { flex: 1 1 124px; flex-flow: column nowrap; align-items: stretch; gap: 0; padding: 12px; border-radius: 14px; background: var(--bg-2, #f4f5f7); } "
             ".{c}__path { flex: none; } .{c}__crumbs { flex-direction: column; align-items: stretch; margin: 0; } .{c}__crumb + .{c}__crumb { padding-inline-start: 10px; } .{c}__crumb + .{c}__crumb + .{c}__crumb { padding-inline-start: 22px; } "
             '.{c}__crumb + .{c}__crumb::before { content: ""; flex: none; width: 6px; height: 6px; margin-inline: 2px 4px; border: solid currentColor; border-width: 0 0 1px 1px; translate: 0 -3px; } '
             ".{c}__title { padding-block: 6px; } .{c}__views { align-self: flex-start; margin: auto 0 0; padding-block-start: 12px; } }",
             ".{c}__crumb + .{c}__crumb:dir(rtl)::before { border-width: 0 1px 1px 0; }"],
         note="Two panes: the path stands down a tinted rail, one step in for each level, with the view switch at its foot; the list fills the rest. Under 440px the rail folds back into a path above the list. For a document library inside a larger app."),
    dict(id="mono", name="Mono", family="Mono",
         root="--_w: 560px; --_tile: transparent; gap: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); font-size: 13px; " + MONO,
         rules=[
             ".{c}__top, .{c}__bar { padding: 4px 12px; background: var(--bg-2, #f4f5f7); } .{c}__top { border-block-end: 1px solid var(--_rule); border-radius: 11px 11px 0 0; } .{c}__bar { border-radius: 0 0 11px 11px; }",
             ".{c}__form { gap: 0; } .{c}__col, .{c}__gridhead, .{c}__kind { font-size: 11px; letter-spacing: .06em; text-transform: uppercase; } .{c}__pick, .{c}__cell, .{c}__modified, .{c}__size, .{c}__owner { padding-block: 0; }",
             ".{c}__icon { width: 20px; height: 36px; margin-block: 0; margin-inline-end: 8px; } .{c}__gridhead { padding-inline: 4px; } .{c}__tiles { padding: 12px; border-block-end: 1px solid var(--_rule); } .{c}__fail, .{c}__empty, .{c}__bones { margin: 12px; }",
             # one line a row once there is room: icon, name, the type word at the end of the name cell
             "@container (min-width: 421px) { .{c}__table .{c}__entry { grid-template: auto / auto minmax(0, 1fr) auto; } .{c}__table .{c}__icon { grid-area: 1 / 1; } "
             ".{c}__table .{c}__name { grid-area: 1 / 2; display: flex; align-items: center; margin-block-end: 0; padding-block-end: 0; } .{c}__table .{c}__meta { grid-area: 1 / 3; align-self: center; margin-inline-start: 12px; } }"],
         note="A framed listing in monospace with a tinted head and foot: 36px rows on one line each, the type as a small word in capitals at the end of the name, sizes in tabular figures. For developer tools, build artefacts and storage consoles."),
    dict(id="tiles", name="Soft tiles", family="Soft", view="grid", root="--_w: 520px; --_tw: 132px;",
         rules=[
             ".{c}__gridhead { border: 0; } .{c}__tiles { gap: calc(16px * var(--_k)) 12px; padding-block-start: 0; } .{c}__tiles .{c}__item { --_row: transparent; padding: 0; border: 0; border-radius: 16px; box-shadow: none; backdrop-filter: none; }",
             # each tile is a large thumbnail drawn in CSS (a sheet of paper, or a folder with its tab), the name under it
             ".{c}__tiles .{c}__entry { grid-template-rows: auto 1fr auto; } .{c}__tiles .{c}__icon { position: relative; grid-area: 1 / 1 / auto / span 2; width: auto; height: auto; aspect-ratio: 4 / 3; margin: 0 0 8px; border-radius: 14px; transition: background-color .15s; }",
             ".{c}__tiles .{c}__name { grid-area: 2 / 1 / auto / span 2; } .{c}__tiles .{c}__meta { grid-area: 3 / 1 / auto / span 2; } .{c}__tiles .{c}__check { inset-block-start: 4px; inset-inline: 4px auto; }",
             '.{c}__tiles .{c}__icon::before { content: ""; position: absolute; width: 34%; aspect-ratio: 3 / 4; border-radius: 6px; background: var(--_bg); box-shadow: 0 1px 3px color-mix(in srgb, var(--_fg) 20%, transparent); } .{c}__tiles .{c}__icon > * { position: relative; }',
             '.{c}__tiles .{c}__item[data-kind="folder"] .{c}__icon::before { width: 46%; aspect-ratio: 4 / 3; border-block-start: 5px solid color-mix(in srgb, var(--_fg) 24%, var(--_bg)); border-radius: 4px 10px 10px 10px; }',
             ".{c}__tiles .{c}__item:hover .{c}__icon { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); }",
             ".{c}__tiles .{c}__item:has(.{c}__box:checked) { --_row: transparent; } .{c}__tiles .{c}__item:has(.{c}__box:checked) .{c}__icon { outline: 2px solid var(--_ring); outline-offset: 2px; }",
             "@media (prefers-reduced-motion: reduce) { .{c}__tiles .{c}__icon { transition: none; } }"],
         note="Opens as a grid of large thumbnails drawn in CSS: a sheet of paper for a file, a tabbed shape for a folder, the icon on it and the name and type underneath. A ticked tile gets a ring round its thumbnail. For media libraries and asset pickers; swap the drawing for your own preview."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root=("--_w: 520px; --_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_firm: var(--fg, #111318); --_rule: var(--fg, #111318); --_edge: var(--fg, #111318); "
               "--_ring: var(--fg, #111318); --_tile: var(--bg, #ffffff); --_hov: color-mix(in srgb, var(--bg, #ffffff) 78%, #ffcd05); --_sel: color-mix(in srgb, var(--bg, #ffffff) 62%, #ffcd05); "
               "gap: 0; border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); " + MONO),
         rules=[
             ".{c}__top { padding: 8px 12px; border-block-end: 2px solid var(--_fg); } .{c}__title, .{c}__col, .{c}__gridhead { letter-spacing: .05em; text-transform: uppercase; } .{c}__form { gap: 0; } .{c}__name { font-weight: 700; }",
             ".{c}__col, .{c}__pick, .{c}__cell, .{c}__modified, .{c}__size, .{c}__owner, .{c}__gridhead { border-block-end-width: 2px; } .{c}__gridhead { padding-inline: 4px; } .{c}__tiles { padding: 12px; border-block-end: 2px solid var(--_fg); }",
             ".{c}__icon, .{c}__view, .{c}__order, .{c}__up, .{c}__name, .{c}__button, .{c}__act, .{c}__fail, .{c}__bone { border-radius: 0; } .{c}__icon { box-sizing: border-box; border: 2px solid var(--_fg); } .{c}__fail { border-width: 2px; }",
             ".{c}__tiles .{c}__item { border: 2px solid var(--_fg); border-radius: 0; box-shadow: none; backdrop-filter: none; } .{c}__bar { padding: 8px 12px; } .{c}__fail, .{c}__empty, .{c}__bones { margin: 12px; }",
             ".{c}__button, .{c}__act { border-width: 2px; background: var(--bg, #ffffff); box-shadow: 2px 2px 0 var(--_fg); letter-spacing: .04em; text-transform: uppercase; transition: translate .12s, box-shadow .12s; }",
             ".{c}__button:hover, .{c}__act:hover { background: var(--bg, #ffffff); translate: -1px -1px; box-shadow: 3px 3px 0 var(--_fg); }",
             ".{c}__button:active, .{c}__act:active { translate: 2px 2px; box-shadow: 0 0 0 var(--_fg); }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: heavy rules between rows, square icons, a ticked row in a stronger tint and buttons that lift on hover and land when pressed. For internal tools with a personality."),
]
FAMILIES = ["Minimal", "Cards", "Rail", "Mono", "Soft", "Playful"]

_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: var(--line, #e5e7eb); --_edge: var(--muted, #666e7b); --_ring: var(--accent, #2f62e8); "
    "--_firm: color-mix(in srgb, var(--fg, #111318) 50%, var(--muted, #666e7b)); --_hov: color-mix(in srgb, var(--fg, #111318) 5%, transparent); --_sel: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); "
    "container-type: inline-size; position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); width: var(--_w, 520px); max-width: 100%; margin: 0; "
    "color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    # where you are: a breadcrumb whose last step is the heading that names the whole region
    ".{c}__top { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; min-width: 0; } .{c}__path { flex: 1 1 10em; min-width: 0; } "
    ".{c}__crumbs { display: flex; flex-wrap: wrap; align-items: center; margin: 0; margin-inline-start: -4px; padding: 0; list-style: none; } .{c}__crumb { display: flex; align-items: center; min-width: 0; color: var(--_mut); }",
    '.{c}__crumb + .{c}__crumb::before { content: "/"; content: "/" / ""; margin-inline: 2px 6px; }',
    ".{c}__up { display: inline-flex; align-items: center; min-height: 36px; padding-inline: 4px; border-radius: 6px; color: inherit; text-decoration: none; }",
    ".{c}__up:hover { color: var(--_fg); text-decoration: underline; text-underline-offset: 3px; }",
    ".{c}__title { margin: 0; padding-inline: 4px; color: var(--_fg); font-size: inherit; font-weight: 600; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } .{c}__fine { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; }",
    # list or grid: two buttons with aria-pressed, shipped hidden because only the script can switch
    ".{c}__views { flex: none; display: inline-flex; gap: 2px; margin-inline-start: auto; } "
    ".{c}__view { display: grid; place-items: center; width: 36px; min-height: 36px; margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--_mut); cursor: pointer; transition: background-color .15s, color .15s; }",
    ".{c}__view:hover { color: var(--_fg); }",
    '.{c}__view[aria-pressed="true"] { background: color-mix(in srgb, var(--_fg) 12%, transparent); box-shadow: inset 0 0 0 1.5px var(--_fg); color: var(--_fg); }',
    ".{c}__fail { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; padding: calc(12px * var(--_k)) 16px; border: 1px solid var(--danger, #b42318); border-radius: 12px; } .{c}__warn { flex: none; color: var(--danger, #b42318); } "
    ".{c}__error { flex: 1 1 12em; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }",
    ".{c}__button, .{c}__act { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; margin: 0; padding: 0 12px; border: 1px solid var(--_edge); border-radius: 8px; background: transparent; "
    "color: var(--_fg); font: inherit; font-size: 13px; font-weight: 600; text-decoration: none; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }",
    ".{c}__button:hover, .{c}__act:hover { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, transparent); }",
    ".{c}__button:active, .{c}__act:active { translate: 0 1px; }",
    ".{c}__act--danger { color: var(--_bad, var(--danger, #b42318)); }",
    # the list: a real table. A long one can scroll between the path and the bar (--scroll)
    ".{c}__form { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(8px * var(--_k)); margin: 0; } .{c}__list { position: relative; min-width: 0; } "
    ".{c}--scroll .{c}__list { max-height: 252px; overflow-y: auto; overscroll-behavior: contain; }",
    ".{c}__table { width: 100%; border-collapse: collapse; border-spacing: 0; } "
    ".{c}__col { height: 36px; padding: 0 8px; border-block-end: 1px solid var(--_rule); color: var(--_mut); font-size: 12px; font-weight: 600; text-align: start; white-space: nowrap; } .{c}__col--name { width: 100%; }",
    # sorting: a button in the header (shipped hidden beside a plain label); the arrow is drawn from aria-sort
    ".{c}__label, .{c}__order { display: inline-flex; align-items: center; gap: 6px; min-height: 36px; } "
    ".{c}__order { margin: 0 -6px; padding: 0 6px; border: 0; border-radius: 6px; background: transparent; color: inherit; font: inherit; letter-spacing: inherit; text-transform: inherit; cursor: pointer; }",
    ".{c}__order:hover { color: var(--_fg); }",
    # above the grid the chosen order is underlined too: an ink change alone is too little to tell it by
    '.{c}__order[aria-pressed="true"] { color: var(--_fg); text-decoration: underline 2px; text-underline-offset: 5px; }',
    '.{c}__col[aria-sort], .{c}__order[data-dir] { color: var(--_fg); } .{c}__col[aria-sort] .{c}__label::after, .{c}__order[data-dir]::after { content: ""; width: 5px; height: 5px; border: solid currentColor; border-width: 1.5px 0 0 1.5px; rotate: 45deg; translate: 0 2px; }',
    '.{c}__col[aria-sort="descending"] .{c}__label::after, .{c}__order[data-dir="descending"]::after { rotate: 225deg; translate: 0 -2px; }',
    # a row (and a tile): hovered and ticked through one variable, so a look only changes the two tints
    ".{c}__item { background: var(--_row, var(--_card, transparent)); transition: background-color .15s; } "
    ".{c}__pick, .{c}__cell, .{c}__modified, .{c}__size, .{c}__owner { padding: calc(8px * var(--_k)) 8px; border-block-end: 1px solid var(--_rule); font-weight: 400; text-align: start; vertical-align: middle; } "
    ".{c}__col--pick, .{c}__pick { width: 36px; padding-inline: 0; }",
    ".{c}__item:hover { --_mut: var(--_firm); --_row: var(--_hov); }",
    ".{c}__item:has(.{c}__box:checked) { --_mut: var(--_firm); --_row: var(--_sel); }",
    ".{c}__modified, .{c}__size, .{c}__owner { color: var(--_mut); font-size: 13px; font-variant-numeric: tabular-nums; white-space: nowrap; } .{c}__size, .{c}__col--size { text-align: end; }",
    # the checkbox: native, in a 36px label that is the target
    ".{c}__check { display: grid; place-items: center; width: 36px; min-height: 36px; cursor: pointer; } .{c}__box, .{c}__all { width: 16px; height: 16px; margin: 0; accent-color: var(--_ring); cursor: pointer; }",
    # the name cell: icon, name, then the type word. The link is 36px tall; the line under it lies over its lower padding
    ".{c}__entry { display: grid; grid-template: 1fr auto / auto minmax(0, 1fr); align-items: start; min-width: 0; } "
    ".{c}__icon { grid-area: 1 / 1 / span 2 / auto; display: grid; place-items: center; width: 32px; height: 32px; margin-block: 2px; margin-inline-end: 12px; border-radius: 10px; background: var(--_tile, var(--bg-2, #f4f5f7)); color: var(--_fg); }",
    # the name's target reaches 16px over the line under it, but takes only its own text's height in the grid: that line can wrap and never meets the name
    ".{c}__name { grid-area: 1 / 2; box-sizing: border-box; min-height: 36px; margin-block-end: -16px; padding-block-end: 16px; border-radius: 4px; color: var(--_fg); font-weight: 500; text-decoration: none; overflow-wrap: anywhere; }",
    ".{c}__name[href]:hover { text-decoration: underline; text-underline-offset: 3px; }",
    ".{c}__meta { grid-area: 2 / 2; display: flex; flex-wrap: wrap; column-gap: 10px; color: var(--_mut); font-size: 12px; line-height: 16px; pointer-events: none; } .{c}__date, .{c}__weight, .{c}__by { display: none; }",
    # a narrow container: the other columns fold into the line under the name, so nothing scrolls sideways and nothing is lost
    "@container (max-width: {narrow}px) { .{c}__col--owner, .{c}__col--modified, .{c}__col--size, .{c}__owner, .{c}__modified, .{c}__size { display: none; } .{c}__date, .{c}__weight, .{c}__by { display: inline; } }",
    # grid view: the same items as a list of tiles; Select all and the sort buttons move into a line above them
    ".{c}__gridhead { display: flex; flex-wrap: wrap; align-items: center; column-gap: 8px; border-block-end: 1px solid var(--_rule); color: var(--_mut); font-size: 12px; font-weight: 600; } "
    ".{c}__sortby { display: flex; flex-wrap: wrap; column-gap: 14px; padding-inline: 6px; }",
    ".{c}__tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(var(--_tw, 200px), 100%), 1fr)); gap: calc(8px * var(--_k)); margin: 0; padding: calc(12px * var(--_k)) 0 0; list-style: none; } "
    ".{c}__tiles .{c}__item { position: relative; padding: calc(12px * var(--_k)) 12px; padding-inline-end: 40px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; }",
    '.{c}__tiles .{c}__check { position: absolute; inset-block-start: calc(12px * var(--_k)); inset-inline-end: 2px; z-index: 1; } .{c}__tiles .{c}__name::after { content: ""; position: absolute; inset: 0; } '
    ".{c}__tiles .{c}__date, .{c}__tiles .{c}__weight, .{c}__tiles .{c}__by { display: inline; }",
    ".{c}__tiles .{c}__item:has(.{c}__box:checked) { border-color: var(--_ring); }",
    # the bar: how many items, or how many are ticked, and what can be done with them
    ".{c}__bar { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; min-height: 36px; } .{c}__selected { flex: 1 1 6em; min-width: 0; margin: 0; color: var(--_mut); font-size: 13px; } .{c}__actions { display: flex; flex-wrap: wrap; gap: 6px; }",
    ".{c}__empty { display: grid; justify-items: start; gap: calc(10px * var(--_k)); padding-block: calc(12px * var(--_k)); } .{c}__none { margin: 0; color: var(--_mut); } .{c}__bones { display: grid; gap: calc(16px * var(--_k)); padding-block: calc(12px * var(--_k)); } "
    ".{c}__bone { display: block; height: 12px; border-radius: 4px; background: color-mix(in srgb, var(--_fg) 14%, transparent); } .{c}__bone--short { width: 55%; }",
    ".{c}__box:focus-visible, .{c}__all:focus-visible, .{c}__name:focus-visible, .{c}__up:focus-visible, .{c}__order:focus-visible, .{c}__view:focus-visible, .{c}__button:focus-visible, .{c}__act:focus-visible { " + FOCUS + " }",
    ".{c}__views[hidden], .{c}__check[hidden], .{c}__order[hidden], .{c}__label[hidden], .{c}__gridhead[hidden], .{c}__actions[hidden], .{c}__fail[hidden], .{c}__empty[hidden] { display: none; }",
    ".{c}__status, .{c}__caption { " + _HIDE + " }",
]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c}__check, .{c}__view, .{c}__col--pick, .{c}__pick { width: 44px; } .{c}__check, .{c}__view, .{c}__order, .{c}__label, .{c}__up, .{c}__name, .{c}__button, .{c}__act { min-height: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__item, .{c}__view, .{c}__button, .{c}__act { transition: none; } .{c}__button:active, .{c}__act:active { translate: none; } }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_firm: CanvasText; --_rule: CanvasText; --_edge: ButtonText; --_ring: Highlight; --_bad: CanvasText; } .{c}__icon, .{c}__fail { border: 1px solid CanvasText; } "
    '.{c}__view[aria-pressed="true"] { background: Highlight; color: HighlightText; forced-color-adjust: none; } .{c}__item:has(.{c}__box:checked) { outline: 2px solid Highlight; outline-offset: -2px; } .{c}__bone { background: GrayText; } }',
]


def look_css(L):
    c = f"fm-{L['id']}"
    lines = BASE_CSS + L["rules"] + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{narrow}", str(L.get("narrow", 420))).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every folder, file and person here is invented. bytes is what a size sorts by: bytes for a file, the number of
# items for a folder (folders always come first, so the two are never compared).
BRAND = dict(id="brand-assets", name="Brand assets", kind="folder", icon="folder", type="Folder", modified="2026-04-28", date="28 Apr 2026", bytes=34, size="34 items", owner="Maya Lind")
CONTRACTS = dict(id="contracts", name="Contracts", kind="folder", icon="folder", type="Folder", modified="2026-05-02", date="2 May 2026", bytes=12, size="12 items", owner="Tom Okafor")
BUDGET = dict(id="budget", name="Budget.xlsx", kind="file", icon="sheet", type="XLSX", modified="2026-04-30", date="30 Apr 2026", bytes=86000, size="86 KB", owner="Ines Duarte")
HERO = dict(id="hero", name="Homepage hero.png", kind="file", icon="image", type="PNG", modified="2026-05-09", date="9 May 2026", bytes=1800000, size="1.8 MB", owner="Maya Lind")
BRIEF = dict(id="brief", name="Kickoff brief.pdf", kind="file", icon="doc", type="PDF", modified="2026-05-12", date="12 May 2026", bytes=248000, size="248 KB", owner="Tom Okafor")
NOTES = dict(id="notes", name="Meeting notes.docx", kind="file", icon="doc", type="DOCX", modified="2026-05-06", date="6 May 2026", bytes=41000, size="41 KB", owner="Ines Duarte")
DEMO = dict(id="demo", name="Product demo.mp4", kind="file", icon="video", type="MP4", modified="2026-05-11", date="11 May 2026", bytes=48200000, size="48.2 MB", owner="Maya Lind")
EXPORT = dict(id="export", name="Site export.zip", kind="file", icon="archive", type="ZIP", modified="2026-04-22", date="22 Apr 2026", bytes=12400000, size="12.4 MB", owner="Tom Okafor")
SNIPPET = dict(id="snippet", name="Tracking snippet.js", kind="file", icon="code", type="JS", modified="2026-05-04", date="4 May 2026", bytes=4000, size="4 KB", owner="Ines Duarte")
RESEARCH = dict(id="research", name="Research", kind="folder", icon="folder", type="Folder", modified="2026-03-19", date="19 Mar 2026", bytes=8, size="8 items", owner="Ines Duarte")
ITEMS = [BRAND, CONTRACTS, BUDGET, HERO, BRIEF]
BASE = dict(
    lead="", title="Spring launch", path=[["Files", "/files"], ["Projects", "/files/projects"]], path_label="Folder path",
    items=ITEMS, base="/files/projects/spring-launch/", open=True, caption="Files in {title}",
    name_label="Name", owner_label="Shared by", when="Modified", size_label="Size", sortby="Sort by",
    sort=dict(key="name", dir="ascending"), view="",
    select="Select {name}", select_all="Select all", views_label="View", list_view="List view", grid_view="Grid view",
    count=[["one", "{n} item"], ["other", "{n} items"]], picked=[["one", "{n} selected"], ["other", "{n} selected"]],
    actions=[dict(id="download", label="Download"), dict(id="move", label="Move…"), dict(id="delete", label="Delete…", danger=True)],
    cancel="", action="/files/actions", fine="",
    s_sorted="Sorted by {column}, {direction}", ascending="ascending", descending="descending", s_loading="Loading files",
    error="We couldn't load this folder.", retry="Try again",
    empty_title="This folder is empty", empty_link="Upload files", upload_href="/files/upload",
    state="", selected=[], scroll=False, nojs=False,
    views_on=True, icons_on=True, owner_on=False, when_on=True, size_on=True,
)


def esc(s):
    return _h.escape(str(s))


def plural(n, lang):
    """The plural category of n, as Intl.PluralRules names it (Arabic has six, most languages here two)."""
    if (lang or "")[:2] == "ar":
        if n == 0:
            return "zero"
        if n == 1:
            return "one"
        if n == 2:
            return "two"
        if 3 <= n % 100 <= 10:
            return "few"
        if 11 <= n % 100 <= 99:
            return "many"
        return "other"
    return "one" if n == 1 else "other"


def said(forms, n, lang):
    """The sentence for n from [[category, text], …]: its own plural form, or "other"."""
    want, text = plural(n, lang), ""
    for k, v in forms:
        if k == want or k == "other":
            text = v
            if k == want:
                break
    return text.replace("{n}", str(n))


def ordered(items, key="name", desc=False):
    """Items the way files.js sorts them: folders first, then by the key. Used to write the sorted edge cases."""
    val = {"name": lambda it: it["name"].lower(), "modified": lambda it: it["modified"], "size": lambda it: it["bytes"]}[key]
    return (sorted([it for it in items if it["kind"] == "folder"], key=val, reverse=desc) +
            sorted([it for it in items if it["kind"] != "folder"], key=val, reverse=desc))


def render(look, m, uid="files"):
    """HTML for one look in one state. m is BASE updated with the content, the state and the parts. uid starts every
    id the markup has (the title, the optional lead and the error text): two file managers on a page need two uids."""
    m = {**BASE, **m}
    c = f"fm-{look['id']}"
    state = m["state"] or ""
    view = m["view"] or look.get("view") or "list"
    lang = m.get("lang")
    cols = ["name"] + (["owner"] if m["owner_on"] else []) + (["modified"] if m["when_on"] else []) + (["size"] if m["size_on"] else [])
    labels = dict(name=m["name_label"], owner=m["owner_label"], modified=m["when"], size=m["size_label"])
    caption = esc(str(m["caption"]).replace("{title}", str(m["title"])))
    attrs = [f'class="{c}{" " + c + "--scroll" if m["scroll"] else ""}"']
    if lang:
        attrs.append(f'lang="{lang}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="files"')
    attrs.append(f'data-view="{view}"')
    if state:
        attrs.append(f'data-state="{state}"')
    attrs.append(f'aria-labelledby="{uid + "-lead " if m["lead"] else ""}{uid}-title"')
    out = [f'<section {" ".join(attrs)}>']
    if m["lead"]:
        out.append(f'  <p class="{c}__lead" id="{uid}-lead">{esc(m["lead"])}</p>')
    out.append(f'  <div class="{c}__top">')
    title = f'<h3 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h3>'
    if m["path"]:
        out.append(f'    <nav class="{c}__path" aria-label="{esc(m["path_label"])}">')
        out.append(f'      <ol class="{c}__crumbs">')
        for text, href in m["path"]:
            out.append(f'        <li class="{c}__crumb"><a class="{c}__up" href="{esc(href)}">{esc(text)}</a></li>')
        out.append(f'        <li class="{c}__crumb" aria-current="page">{title}</li>')
        out.append("      </ol>")
        out.append("    </nav>")
    else:
        out.append(f"    {title}")
    if m["views_on"] and not state:
        out.append(f'    <div class="{c}__views" role="group" aria-label="{esc(m["views_label"])}" hidden>'
                   f'<button class="{c}__view" type="button" data-view="list" aria-pressed="{"true" if view == "list" else "false"}" aria-label="{esc(m["list_view"])}">{icon("list")}</button>'
                   f'<button class="{c}__view" type="button" data-view="grid" aria-pressed="{"true" if view == "grid" else "false"}" aria-label="{esc(m["grid_view"])}">{icon("grid")}</button></div>')
    out.append("  </div>")
    if m["fine"]:
        out.append(f'  <p class="{c}__fine">{esc(m["fine"])}</p>')
    out.append(f'  <div class="{c}__fail"{"" if state == "error" else " hidden"}>{icon("alert", c + "__warn")}<p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
               f'<button class="{c}__button {c}__retry" type="button" aria-describedby="{uid}-error">{esc(m["retry"])}</button></div>')
    if state == "loading":
        out.append(f'  <div class="{c}__bones" aria-busy="true"><span class="{c}__bone"></span><span class="{c}__bone {c}__bone--short"></span>'
                   f'<span class="{c}__bone"></span><span class="{c}__bone {c}__bone--short"></span></div>')
    elif not state:
        all_box = f'<input class="{c}__all" type="checkbox" aria-label="{esc(m["select_all"])}">'

        def order(k, grid):
            on = m["sort"]["key"] == k
            return (f'<button class="{c}__order" type="button" data-key="{k}"{f" data-dir=\"{m["sort"]["dir"]}\"" if on else ""}'
                    f'{(" aria-pressed=\"true\"" if on else " aria-pressed=\"false\"") if grid else " hidden"}>{esc(labels[k])}</button>')

        def entry(it):
            pic = f'<span class="{c}__icon" aria-hidden="true">{icon(it.get("icon") or "doc", "", 20)}</span>' if m["icons_on"] else ""
            if m["open"]:
                name = f'<a class="{c}__name" href="{esc(m["base"] + it["id"])}">{esc(it["name"])}</a>'
            else:
                name = f'<span class="{c}__name">{esc(it["name"])}</span>'
            meta = f'<span class="{c}__kind">{esc(it["type"])}</span>'
            if m["owner_on"]:
                meta += f'<span class="{c}__by">{esc(it.get("owner", ""))}</span>'
            if m["when_on"]:
                meta += f'<time class="{c}__date" datetime="{it["modified"]}">{esc(it["date"])}</time>'
            if m["size_on"]:
                meta += f'<span class="{c}__weight">{esc(it["size"])}</span>'
            return f'<div class="{c}__entry">{pic}{name}<span class="{c}__meta">{meta}</span></div>'

        def check(it):
            return (f'<label class="{c}__check"><input class="{c}__box" type="checkbox" name="items" value="{esc(it["id"])}" '
                    f'aria-label="{esc(str(m["select"]).replace("{name}", str(it["name"])))}"{" checked" if it["id"] in m["selected"] else ""}></label>')

        def data(it):
            return f'class="{c}__item" data-kind="{"folder" if it["kind"] == "folder" else "file"}" data-modified="{it["modified"]}" data-size="{it["bytes"]}"'
        out.append(f'  <form class="{c}__form" action="{esc(m["action"])}" method="post">')
        out.append(f'    <div class="{c}__list" data-sortby="{esc(m["sortby"])}">')
        if view == "grid":
            out.append(f'      <div class="{c}__gridhead" hidden>')
            out.append(f'        <label class="{c}__check {c}__check--all">{all_box}</label>')
            out.append(f'        <div class="{c}__sortby" role="group" aria-label="{esc(m["sortby"])}">{"".join(order(k, True) for k in cols)}</div>')
            out.append("      </div>")
            out.append(f'      <ul class="{c}__tiles" role="list" aria-label="{caption}">')
            for it in m["items"]:
                out.append(f'        <li {data(it)}>')
                out.append(f"          {check(it)}")
                out.append(f"          {entry(it)}")
                out.append("        </li>")
            out.append("      </ul>")
        else:
            out.append(f'      <table class="{c}__table">')
            out.append(f'        <caption class="{c}__caption">{caption}</caption>')
            out.append("        <thead>")
            out.append("          <tr>")
            out.append(f'            <td class="{c}__col {c}__col--pick"><label class="{c}__check {c}__check--all" hidden>{all_box}</label></td>')
            for k in cols:
                sort = f' aria-sort="{m["sort"]["dir"]}"' if m["sort"]["key"] == k else ""
                out.append(f'            <th class="{c}__col {c}__col--{k}" scope="col"{sort}><span class="{c}__label">{esc(labels[k])}</span>{order(k, False)}</th>')
            out.append("          </tr>")
            out.append("        </thead>")
            out.append(f'        <tbody class="{c}__body">')
            for it in m["items"]:
                out.append(f'          <tr {data(it)}>')
                out.append(f'            <td class="{c}__pick">{check(it)}</td>')
                out.append(f'            <th class="{c}__cell" scope="row">{entry(it)}</th>')
                rest = ""
                if m["owner_on"]:
                    rest += f'<td class="{c}__owner">{esc(it.get("owner", ""))}</td>'
                if m["when_on"]:
                    rest += f'<td class="{c}__modified"><time datetime="{it["modified"]}">{esc(it["date"])}</time></td>'
                if m["size_on"]:
                    rest += f'<td class="{c}__size">{esc(it["size"])}</td>'
                if rest:
                    out.append(f"            {rest}")
                out.append("          </tr>")
            out.append("        </tbody>")
            out.append("      </table>")
        out.append("    </div>")
        n = len([it for it in m["items"] if it["id"] in m["selected"]])
        forms = "".join(f' data-count-{k}="{esc(v)}"' for k, v in m["count"]) + "".join(f' data-picked-{k}="{esc(v)}"' for k, v in m["picked"])
        out.append(f'    <div class="{c}__bar">')
        out.append(f'      <p class="{c}__selected" role="status"{forms}>{esc(said(m["picked"], n, lang) if n else said(m["count"], len(m["items"]), lang))}</p>')
        if m["cancel"]:
            out.append(f'      <button class="{c}__button {c}__cancel" type="submit" formmethod="dialog" value="cancel">{esc(m["cancel"])}</button>')
        acts = "".join(f'<button class="{c}__act{" " + c + "__act--danger" if a.get("danger") else ""}{" " + c + "__act--primary" if a.get("primary") else ""}" type="submit" name="action" value="{esc(a["id"])}">{esc(a["label"])}</button>'
                       for a in m["actions"])
        out.append(f'      <div class="{c}__actions">{acts}</div>')
        out.append("    </div>")
        out.append("  </form>")
    out.append(f'  <div class="{c}__empty"{"" if state == "empty" else " hidden"}><p class="{c}__none">{esc(m["empty_title"])}</p>'
               f'<a class="{c}__button {c}__add" href="{esc(m["upload_href"])}">{esc(m["empty_link"])}</a></div>')
    out.append(f'  <p class="{c}__status" role="status" data-sorted="{esc(m["s_sorted"])}" data-ascending="{esc(m["ascending"])}" data-descending="{esc(m["descending"])}">'
               f'{esc(m["s_loading"]) if state == "loading" else ""}</p>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The file manager is a region named by its title; every checkbox is named with its file ("Select Budget.xlsx")
    and posts with the form; there is one name for each checkbox; every button has a name or text; a table has a
    caption, a scope on every header and a row header for each row; a grid is a named list; every date is a <time>
    with a machine-readable datetime; and what the script says has a role="status" line to be said in."""
    if not _re.search(r'<section [^>]*aria-labelledby="[^"]+"', html):
        return False
    if not _re.search(r'__title" id="[^"]+"[^>]*>[^<\s]', html):
        return False
    boxes = _re.findall(r'<input class="[^"]*__box"[^>]*>', html)
    if any(not _re.search(r'aria-label="[^"]*[^"\s][^"]*"', b) or ' name="' not in b or ' value="' not in b for b in boxes):
        return False
    if len(boxes) != len(_re.findall(r'__name"[^>]*>[^<\s]', html)):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.search(r'aria-label="[^"]*[^"\s][^"]*"', b) and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    if "<table" in html:
        if not _re.search(r"<caption[^>]*>[^<\s]", html) or html.count('scope="row"') != len(boxes):
            return False
        if any("scope=" not in th for th in _re.findall(r"<th\b[^>]*>", html)):
            return False
    if "<ul" in html and not _re.search(r'<ul [^>]*role="list"[^>]*aria-label="[^"]*[^"\s]', html):
        return False
    if any(not _re.search(r'datetime="\d{4}-\d{2}-\d{2}"', t) for t in _re.findall(r"<time\b[^>]*>", html)):
        return False
    return 1 <= html.count('role="status"') <= 2


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", ":checked", "aria-sort", 'aria-pressed="true"', "accent-color", "__tiles", "__gridhead", "container-type", "@container", "tabular-nums", "text-align: end",
                ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(selected=["contracts", "hero"])),
    dict(id="list", name="List view", m=dict(view="list")),
    dict(id="grid", name="Grid view", m=dict(view="grid")),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
    dict(id="error", name="Error", m=dict(state="error")),
]
PARITY_STATES = ("default", "selected", "grid", "error")
# Hover and Focus are drawn on one row: the first, and the name in it
FORCE_FIRST = ("__item", "__name")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Spring launch campaign for the northern region, phase two",
        path=[["Files", "/files"], ["Projects and campaigns", "/files/projects"], ["Marketing 2026", "/files/projects/marketing-2026"]],
        items=[dict(BRAND, name="Brand assets and photography from the March studio session"),
               dict(CONTRACTS, name="Contracts, statements of work and signed approvals"),
               dict(BUDGET, name="Budget with the agreed scope, the forecast by month and the contingency (approved).xlsx"),
               dict(HERO, name="Homepage_hero_final_v12_retouched_colour-corrected_2400x1350.png"),
               dict(BRIEF, name="Kickoff brief with the timeline, the owners of each workstream and the sign-off notes.pdf")])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Frühjahrskampagne", path=[["Dateien", "/files"], ["Projekte", "/files/projects"]], path_label="Ordnerpfad",
        items=[dict(BRAND, name="Markenmaterial", type="Ordner", date="28. Apr. 2026", size="34 Elemente"),
               dict(CONTRACTS, name="Verträge", type="Ordner", date="2. Mai 2026", size="12 Elemente"),
               dict(BUDGET, name="Budget.xlsx", date="30. Apr. 2026"),
               dict(BRIEF, name="Kickoff-Briefing.pdf", date="12. Mai 2026"),
               dict(HERO, name="Startseite Titelbild.png", date="9. Mai 2026", size="1,8 MB")],
        caption="Dateien in {title}", name_label="Name", owner_label="Freigegeben von", when="Geändert", size_label="Größe", sortby="Sortieren nach",
        select="{name} auswählen", select_all="Alle auswählen", views_label="Ansicht", list_view="Listenansicht", grid_view="Rasteransicht",
        count=[["one", "{n} Element"], ["other", "{n} Elemente"]], picked=[["one", "{n} ausgewählt"], ["other", "{n} ausgewählt"]],
        actions=[dict(id="download", label="Herunterladen"), dict(id="move", label="Verschieben…"), dict(id="delete", label="Löschen…", danger=True)],
        s_sorted="Sortiert nach {column}, {direction}", ascending="aufsteigend", descending="absteigend", s_loading="Dateien werden geladen",
        error="Dieser Ordner konnte nicht geladen werden.", retry="Erneut versuchen",
        empty_title="Dieser Ordner ist leer", empty_link="Dateien hochladen")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="حملة الربيع", path=[["الملفات", "/files"], ["المشاريع", "/files/projects"]], path_label="مسار المجلد",
        items=[dict(BRAND, name="أصول العلامة", type="مجلد", date="28 أبريل 2026", size="34 عنصرًا"),
               dict(CONTRACTS, name="العقود", type="مجلد", date="2 مايو 2026", size="12 عنصرًا"),
               dict(BUDGET, name="الميزانية.xlsx", date="30 أبريل 2026", size="86 ك.ب"),
               dict(HERO, name="صورة الصفحة الرئيسية.png", date="9 مايو 2026", size="1.8 م.ب"),
               dict(BRIEF, name="ملخص الانطلاق.pdf", date="12 مايو 2026", size="248 ك.ب")],
        caption="الملفات في {title}", name_label="الاسم", owner_label="شاركه", when="آخر تعديل", size_label="الحجم", sortby="ترتيب حسب",
        select="تحديد {name}", select_all="تحديد الكل", views_label="طريقة العرض", list_view="عرض القائمة", grid_view="عرض الشبكة",
        count=[["zero", "لا توجد عناصر"], ["one", "عنصر واحد"], ["two", "عنصران"], ["few", "{n} عناصر"], ["many", "{n} عنصرًا"], ["other", "{n} عنصر"]],
        picked=[["one", "تم تحديد عنصر واحد"], ["two", "تم تحديد عنصرين"], ["few", "تم تحديد {n} عناصر"], ["many", "تم تحديد {n} عنصرًا"], ["other", "تم تحديد {n} عنصر"]],
        actions=[dict(id="download", label="تنزيل"), dict(id="move", label="نقل…"), dict(id="delete", label="حذف…", danger=True)],
        s_sorted="مرتبة حسب {column}، {direction}", ascending="تصاعديًا", descending="تنازليًا", s_loading="جارٍ تحميل الملفات",
        error="تعذّر تحميل هذا المجلد.", retry="إعادة المحاولة",
        empty_title="هذا المجلد فارغ", empty_link="رفع ملفات")),
]

PARTS = [
    dict(id="views", name="View switch", on=True, m=dict(views_on=True), off=dict(views_on=False)),
    dict(id="icons", name="Type icons", on=True, m=dict(icons_on=True), off=dict(icons_on=False)),
    dict(id="owner", name="Shared by", m=dict(owner_on=True), off=dict(owner_on=False)),
    dict(id="when", name="Modified", on=True, m=dict(when_on=True), off=dict(when_on=False)),
    dict(id="size", name="Size", on=True, m=dict(size_on=True), off=dict(size_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Path, names and checkboxes", "where you are and what is in it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(selected=["contracts"])   # one row ticked, so the count and the actions are on screen with every other part
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__path": "left", "__title": "top", "__views": "right", "__col": "right", "__check": "left", "__icon": "left", "__name": "middle", "__size": "right",
                 "__selected": "left", "__actions": "right"}
ANATOMY_PICK = {"__col": 3, "__check": 1, "__icon": 3, "__name": 2, "__size": 4}   # one of each (counted from 0): the Size header, then different rows
JS = dict(file="files.js", parts=["*"], required=True,
          note="Without the script this is already a working page: names are links, checkboxes post with the form and each action is a submit button. Select all, the count of what is ticked, sorting and the list and grid switch need",
          facts="shows Select all, the sort buttons and the view switch, keeps Select all in step (mixed when only some are ticked), counts what is ticked and hides the actions while nothing is, sorts the rows it has with folders first, rebuilds the same items as tiles and back, and fires ug:files-select, ug:files-open, ug:files-action, ug:files-sort and ug:files-view for your code to act on")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then state, then the parts switched on. The page's render-files.js
    composes the same way; tools/check.py compares the two."""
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
    """What render-files.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], view=L.get("view", "")) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
_MANY = [BRAND, CONTRACTS, RESEARCH, BUDGET, HERO, BRIEF, NOTES, DEMO, EXPORT, SNIPPET]
EDGES = [
    dict(id="row-semantics", title="A real table, a real list", why="Rows drawn from divs give a screen reader a pile of words: no columns, no way to ask which file a date belongs to.",
         rule="List view is a <table> with a caption, a header for each column and the name as the row header, so “Modified, 12 May 2026” is read with its file. Grid view is the same items as a named list. Each row has one link, the name; dates and sizes are text.",
         ms=[{}, dict(view="grid")]),
    dict(id="select-all", title="Select all, and its mixed state", why="A header checkbox that looks ticked while two of five rows are ticked says something untrue, and one that does nothing without a script is a dead control.",
         rule="The header checkbox ships with the hidden attribute and files.js shows it. It is ticked when every row is, clear when none is and mixed (indeterminate) in between; ticking it ticks every row. Each row's checkbox is native and named with its file: “Select Budget.xlsx”.",
         ms=[dict(selected=["contracts", "hero"])]),
    dict(id="bulk-actions", title="Actions for what is ticked", why="Buttons that sit ready while nothing is ticked invite a click that does nothing, and a bar that jumps in moves the list under the pointer.",
         rule="The bar under the list is always there, so nothing moves: it says “5 items”, or “2 selected” once rows are ticked, in a role=\"status\" line. The actions appear beside the count only while something is ticked. “Move…” and “Delete…” end with an ellipsis because your product asks a question next; here they only fire ug:files-action.",
         ms=[dict(selected=["budget", "brief"])]),
    dict(id="sort", title="Sorting says what it did", why="A header that sorts on click but shows nothing leaves people guessing which column and which way, and a screen reader hears no change at all.",
         rule="Each header holds a real button. The sorted column carries aria-sort on its <th> and a small arrow; pressing the same header again turns it round. The new order is said once (“Sorted by Modified, descending”) and ug:files-sort fires. The script sorts the rows it has and never fetches: with pages of results, sort on your server instead.",
         ms=[dict(sort=dict(key="modified", dir="descending"), items=ordered(ITEMS, "modified", True))]),
    dict(id="folders-first", title="Folders stay first", why="Sorting by size or date mixes folders in between files, and the place people go to move deeper keeps changing.",
         rule="Folders are always listed before files, in every sort order and both directions; the sort applies inside each group. Here the list is sorted by size, largest first: the two folders still lead, by how many items they hold.",
         ms=[dict(sort=dict(key="size", dir="descending"), items=ordered(ITEMS, "size", True))]),
    dict(id="type-not-colour", title="Type by icon and by word", why="A red icon for PDF and a green one for a sheet means nothing to someone who can't tell red from green, or on a monochrome theme.",
         rule="Every item shows its type twice: an icon in the page's ink, hidden from screen readers, and a word beside the name (Folder, PDF, XLSX). No colour carries the type. The file extension stays in the name.",
         ms=[dict(items=[RESEARCH, HERO, NOTES, DEMO, EXPORT, SNIPPET])]),
    dict(id="sizes-and-dates", title="Sizes and dates people and machines can read", why="“1843200” is not a size and “05/06/26” is May in one country and June in another.",
         rule="Sizes are text with a unit (86 KB, 1.8 MB; a folder says how many items), in tabular figures at the end edge. Dates are written with the month as a word inside <time datetime=\"2026-05-12\">. Sorting reads the row's data-size and data-modified, never the text.",
         ms=[{}]),
    dict(id="long-name", title="Long file names", why="File names run long and differ only at the end: “…_final_v12.png” cut with an ellipsis can't be told from “…_final_v11.png”.",
         rule="Names wrap onto as many lines as they need and break anywhere when they have no spaces; nothing is truncated, so the version and the extension stay visible. The date and size keep their own columns and never wrap.",
         ms=[CONTENT[0]["m"]]),
    dict(id="many-items", title="Many items", why="With forty rows the count and the actions drop below the screen, and people scroll back and forth between ticking and acting.",
         rule="In a panel or a dialog, add the --scroll class: the list scrolls by itself between the path and the bar, which stay in view. It holds real controls, so the keyboard scrolls it as focus moves. On a full page, leave the class off and let the page scroll. Past a few hundred items, page or load more on your server.",
         ms=[dict(scroll=True, items=_MANY)]),
    dict(id="open-with-keyboard", title="Open with the keyboard", why="Rows that open on a double click have no keyboard equivalent, and a row that is one big button swallows the checkbox inside it.",
         rule="The name is a link, so Enter opens it, it can be opened in a new tab and it has a visible focus ring. Tab moves checkbox, name, checkbox, name down the list; Space ticks. files.js fires ug:files-open with the name and whether it is a folder; call preventDefault() on the event to open it your own way.",
         ms=[{}]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a Select all that does nothing and headers that look sortable leave people pressing dead controls.",
         rule="The markup alone works: names are links, checkboxes post with the form and Download, Move… and Delete… are submit buttons that send the ticked items and the action to your server. Select all, the sort buttons and the view switch ship with the hidden attribute, so nothing dead is shown; the sorted column still shows its arrow.",
         ms=[dict(nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="A 16px checkbox next to a name that opens the file: a thumb aiming for one hits the other.",
         rule="Each checkbox sits in a 36px label that is the target, and names, header buttons, the view switch and the actions are at least 36px tall. Where the pointer is coarse they are all 44px, and the checkbox column is 44px wide.",
         ms=[{}]),
    dict(id="translation", title="30% longer when translated", why="German headers and buttons run long, and a script that writes English into the page breaks the translation.",
         rule="Headers, buttons and the bar grow with their text and wrap to a new row when they must. Every word the script uses comes from the markup: the count takes its plural forms from data-count-* and data-picked-*, the sort sentence from data-sorted.",
         ms=[_DE]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the checkbox moves to the right and sizes to the left; anything placed with left and right ends up on the wrong side.",
         rule="The layout uses logical properties throughout: the checkbox sits at the start, sizes align to the end and the path reads from the right. Latin file names keep their own direction inside the row.",
         ms=[_AR]),
    dict(id="narrow", title="Narrow columns", why="A checkbox, a name, a date and a size don't fit across a 240px panel, and a table that scrolls sideways hides the size of every file.",
         rule="Under 420px of container width (560px in Folder rail, where the rail takes part of it) the Modified and Size columns are taken out and the same date and size appear on the line under each name, next to the type. Nothing scrolls sideways and nothing is lost. Tiles go down to one column.",
         ms=[dict(width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a tinted row, a pressed view button and the icon tiles all lose their shape.",
         rule="A ticked row keeps its native checkbox and gets a Highlight outline; the pressed view button is filled with Highlight; icon tiles and the error panel get CanvasText borders and focus rings use Highlight. The type is a word in every case.",
         ms=[dict(selected=["contracts", "hero"])]),
]

SPEC = dict(
    use=["Browsing what is in one folder: where you are, the folders and files in it, when each changed and how big it is.",
         "Choosing a few items and acting on them together: download, move, delete, restore, attach."],
    avoid=[("A whole folder hierarchy to open and close", "a tree view; this shows one folder at a time"),
           ("Adding files from the person's device", "a file upload zone, linked from the empty state"),
           ("Rows of records with many columns to compare", "a data table with a bulk action bar"),
           ("Choosing one option from a short list", "radio buttons or a select")],
    anatomy=[("Path", "__path", "Required", "A <nav> named “Folder path”: a link for each level above, in order."),
             ("Current folder", "__title", "Required", "The last step of the path, marked aria-current=\"page\", and the heading that names the region."),
             ("View switch", "__views", "Optional", "Two buttons with aria-pressed, List view and Grid view. Shipped hidden: the script shows it."),
             ("Column header", "__col", "Required", "A <th> for each column, holding the button that sorts by it; the sorted one carries aria-sort and an arrow."),
             ("Checkbox", "__check", "Required", "A native checkbox in a 36px label, named with the file. The one in the header selects all."),
             ("Type icon", "__icon", "Optional", "Decorative and hidden from screen readers: the type word beside the name says the same."),
             ("Name", "__name", "Required", "A link, and the row's header. The type word and, when narrow, the date and size sit under it."),
             ("Date and size", "__size", "Optional", "Text with a unit, and a <time> with a machine-readable date, each in its own column."),
             ("Count", "__selected", "Required", "A role=\"status\" line: how many items, or how many are ticked."),
             ("Actions", "__actions", "Required", "Submit buttons for what is ticked. Shown only while something is ticked.")],
    keys=[("Tab / Shift+Tab", "Moves through the path, the view switch, Select all and the column headers, then each row's checkbox and name, then the actions."),
          ("Space", "On a checkbox: ticks or clears it. On Select all: ticks or clears every row."),
          ("Shift + click", "On a checkbox: ticks or clears every row between it and the one clicked before."),
          ("Enter", "On a name: opens the folder or the file. On a header: sorts by that column, and again to turn the order round."),
          ("Enter or Space", "Presses the focused button: a view, a column header, Download, Move…, Delete…, Try again.")],
    sr=[("The region", "“Spring launch, region.” The path before it: “Folder path, navigation. Files, link. Projects, link.”"),
        ("A row", "“Select Budget.xlsx, checkbox, not checked.” Then “Budget.xlsx, link, XLSX. Modified, 30 Apr 2026. Size, 86 KB.”"),
        ("Select all", "“Select all, checkbox, partially checked” while only some rows are ticked."),
        ("After ticking", "Politely, once: “2 selected”."),
        ("A sorted header", "“Modified, column header, sorted descending, button.” After pressing it: “Sorted by Modified, ascending”."),
        ("The view switch", "“Grid view, toggle button, not pressed.” After pressing it: “Grid view”.")],
    responsive=[("Width", "Each look has its own width, from 520 to 640px, and never exceeds its container."),
                ("Narrow", "Under 420px (560px in Folder rail) the date and size move under the name; tiles go to one column. Nothing scrolls sideways."),
                ("Long lists", "With --scroll the list scrolls between the path and the bar; without it the page scrolls."),
                ("Touch", "Checkbox labels, names and buttons are 36px tall, 44px where the pointer is coarse."),
                ("Zoom 200%", "Names wrap, dates and sizes stay whole, and the bar's buttons wrap under the count."),
                ("High contrast", "System colours for borders, the ticked row and focus; type is a word, never a colour.")],
    dos=[(dict(items=[dict(BUDGET, type=""), dict(HERO, type=""), dict(BRIEF, type="")]), "Don't leave the type to the icon alone.",
          dict(items=[BUDGET, HERO, BRIEF]), "Do say the type in a word beside the name."),
         (dict(items=ordered(ITEMS, "size", True)[2:] + ordered(ITEMS, "size", True)[:2], sort=dict(key="size", dir="descending")), "Don't let a sort push folders down between the files.",
          dict(items=ordered(ITEMS, "size", True), sort=dict(key="size", dir="descending")), "Do keep folders first in every order."),
         (dict(items=[dict(it, date=d) for it, d in zip(ITEMS, ("28/04/26", "02/05/26", "30/04/26", "09/05/26", "12/05/26"))]), "Don't write dates in numbers alone: 02/05 is May in one country, February in another.",
          {}, "Do write the month as a word, and keep the machine date in <time>.")],
)
