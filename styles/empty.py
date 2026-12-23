"""Empty states, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_empty_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_empty_model", _P(__file__).with_name("_empty_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="empty",
    name='Empty states',
    short='Empty states',
    prefix="empty",
    blurb="Empty states covered end to end: seven looks, five situations each with its own words and way forward, centred or start-aligned, sized for panels, sections and pages, and actions that show they're working.",
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

_PATHS = dict(
    inbox='<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    upload='<path d="M4 14.9A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.5 8.2"/><path d="M12 12v9"/><path d="m16 16-4-4-4 4"/>',
    activity='<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    plus='<path d="M12 5v14"/><path d="M5 12h14"/>',
    receipt='<path d="M4 2v20l3-2 3 2 3-2 3 2 3-2V2l-3 2-3-2-3 2-3-2z"/><path d="M8 9h8"/><path d="M8 13h6"/>',
    users='<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    plug='<path d="M12 22v-5"/><path d="M9 8V2M15 8V2"/><path d="M18 8v5a6 6 0 0 1-12 0V8z"/>',
    grid='<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><path d="M3 14h7v7H3zM14 14h7v7h-7z"/>',
    cloudoff='<path d="M17.5 19H9a7 7 0 1 1 6.7-9h1.8a4.5 4.5 0 0 1 0 9z"/><path d="m3 3 18 18"/>',
    lock='<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    search='<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    filter='<path d="M22 3H2l8 9.5V19l4 2v-8.5z"/>',
)

def _ico(name, c="", s=20):
    """Inline SVG icon (at most three paths, aria-hidden). An empty class omits the attribute."""
    cls = f' class="{c}"' if c else ""
    return (f'<svg{cls} width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_PATHS[name]}</svg>')
_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_BTN = "display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 14px; border-radius: 8px; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s;"
_PRIMARY = f"{_BTN} border: 0; background: var(--fg, #111318); color: var(--bg, #fff);"
_PRIMARY_HOVER = "background: var(--fg-hover, #2a2d36);"
_SECONDARY = f"{_BTN} border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318);"
_SECONDARY_HOVER = "background: var(--bg-2, #f4f5f7);"
_H3 = "margin: 0; font-size: 15px; font-weight: 600; line-height: 20px;"
_HELP = "margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b);"


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "empty"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="inbox-tray",
        name="Inbox tray",
        family="Pattern",
        tags=["inbox", "done", "icon", "calm"],
        hero=True,
        html=f'''<div class="empty-inbox-tray">
  <span class="empty-inbox-tray__art">{_ico("inbox", s=28)}</span>
  <h3 class="empty-inbox-tray__title">You are all caught up</h3>
  <p class="empty-inbox-tray__help">New requests land here as your team sends them.</p>
</div>''',
        css=f'''.empty-inbox-tray {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-inbox-tray__art {{ display: grid; place-items: center; width: 56px; height: 56px; margin-bottom: 14px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); box-shadow: 0 0 0 8px color-mix(in srgb, var(--bg-2, #f4f5f7) 55%, transparent); }}
.empty-inbox-tray__title {{ {_H3} }}
.empty-inbox-tray__help {{ {_HELP} margin-top: 4px; }}''',
        note="The 'done' empty state: no button, because there is nothing to do. The halo ring softens the icon tile without adding a second colour.",
    ),
    dict(
        id="folder-shape",
        name="Folder shape",
        family="Pattern",
        tags=["folder", "files", "upload", "css-art"],
        html='''<div class="empty-folder-shape">
  <span class="empty-folder-shape__folder"></span>
  <h3 class="empty-folder-shape__title">This folder is empty</h3>
  <p class="empty-folder-shape__help">Drop files here or upload from your computer.</p>
  <button class="empty-folder-shape__button" type="button">Upload files</button>
</div>''',
        css=f'''.empty-folder-shape {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-folder-shape__folder {{ position: relative; display: block; width: 60px; height: 42px; margin: 10px 0 14px; border-radius: 4px 8px 8px 8px; background: var(--line, #e5e7eb); }}
.empty-folder-shape__folder::before {{ content: ""; position: absolute; top: -8px; left: 0; width: 24px; height: 12px; border-radius: 5px 8px 0 0; background: var(--line, #e5e7eb); }}
.empty-folder-shape__folder::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 32px; border-radius: 4px 8px 8px 8px; background: var(--bg-2, #f4f5f7); border-top: 2px solid var(--bg, #fff); }}
.empty-folder-shape__title {{ {_H3} }}
.empty-folder-shape__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-folder-shape__button {{ {_SECONDARY} }}
.empty-folder-shape__button:hover {{ {_SECONDARY_HOVER} }}
.empty-folder-shape__button:active {{ transform: translateY(1px); }}
.empty-folder-shape__button:focus-visible {{ {_FOCUS} }}''',
        note="The folder is three CSS boxes: back, tab and front flap, all in canvas greys, so it recolours with the theme and needs no image.",
    ),
    dict(
        id="drop-zone",
        name="Drop zone",
        family="Pattern",
        tags=["upload", "dashed", "drag", "files"],
        wide=True,
        html=f'''<div class="empty-drop-zone">
  {_ico("upload", c="empty-drop-zone__icon", s=28)}
  <h3 class="empty-drop-zone__title">Drag files here to upload</h3>
  <p class="empty-drop-zone__help">PDF, PNG or CSV up to 25 MB each.</p>
  <button class="empty-drop-zone__button" type="button">Browse files</button>
</div>''',
        css=f'''.empty-drop-zone {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; max-width: 100%; padding: 24px; border: 2px dashed var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; text-align: center; transition: border-color .2s, background-color .2s; }}
.empty-drop-zone:hover {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 4%, var(--bg, #fff)); }}
.empty-drop-zone__icon {{ margin-bottom: 10px; color: var(--accent, #2f62e8); }}
.empty-drop-zone__title {{ {_H3} }}
.empty-drop-zone__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-drop-zone__button {{ {_SECONDARY} }}
.empty-drop-zone__button:hover {{ {_SECONDARY_HOVER} }}
.empty-drop-zone__button:active {{ transform: translateY(1px); }}
.empty-drop-zone__button:focus-visible {{ {_FOCUS} }}''',
        note="The dashed border is the affordance for dragging; the button is the keyboard and mobile path. Reuse the hover state as your drag-over state.",
    ),
    dict(
        id="ghost-rows",
        name="Ghost rows",
        family="Pattern",
        tags=["placeholder", "list", "tasks", "skeleton"],
        wide=True,
        html='''<div class="empty-ghost-rows">
  <span class="empty-ghost-rows__row"></span>
  <span class="empty-ghost-rows__row"></span>
  <span class="empty-ghost-rows__row"></span>
  <h3 class="empty-ghost-rows__title">No tasks yet</h3>
  <p class="empty-ghost-rows__help">Tasks you create or get assigned will line up here.</p>
  <button class="empty-ghost-rows__button" type="button">Add a task</button>
</div>''',
        css=f'''.empty-ghost-rows {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 460px; max-width: 100%; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-ghost-rows__row {{ display: block; width: 240px; height: 28px; margin-bottom: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: linear-gradient(var(--line, #e5e7eb), var(--line, #e5e7eb)) 10px 50% / 10px 10px no-repeat, linear-gradient(var(--line, #e5e7eb), var(--line, #e5e7eb)) 30px 50% / 90px 6px no-repeat, var(--bg, #fff); }}
.empty-ghost-rows__row:nth-child(1) {{ opacity: .95; }}
.empty-ghost-rows__row:nth-child(2) {{ opacity: .6; }}
.empty-ghost-rows__row:nth-child(3) {{ opacity: .3; }}
.empty-ghost-rows__title {{ {_H3} margin-top: 10px; }}
.empty-ghost-rows__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-ghost-rows__button {{ {_PRIMARY} }}
.empty-ghost-rows__button:hover {{ {_PRIMARY_HOVER} }}
.empty-ghost-rows__button:active {{ transform: translateY(1px); }}
.empty-ghost-rows__button:focus-visible {{ {_FOCUS} }}''',
        note="Three fading placeholder rows preview the shape of the list that will exist. Unlike a skeleton, nothing moves: this is not loading, it is empty.",
    ),
    dict(
        id="dashed-tile",
        name="Dashed tile",
        family="Pattern",
        tags=["create", "dashed", "tile", "first"],
        html=f'''<button class="empty-dashed-tile" type="button">
  <span class="empty-dashed-tile__plus">{_ico("plus", s=18)}</span>
  <span class="empty-dashed-tile__title">Create your first project</span>
  <span class="empty-dashed-tile__help">Projects keep files, tasks and people in one place.</span>
</button>''',
        css=f'''.empty-dashed-tile {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 20px 16px; border: 2px dashed var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; text-align: center; cursor: pointer; transition: border-color .15s, background-color .15s; }}
.empty-dashed-tile:hover {{ border-color: var(--accent, #2f62e8); background: var(--bg-2, #f4f5f7); }}
.empty-dashed-tile:active {{ transform: translateY(1px); }}
.empty-dashed-tile:focus-visible {{ {_FOCUS} }}
.empty-dashed-tile__plus {{ display: grid; place-items: center; width: 36px; height: 36px; margin-bottom: 10px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); transition: background-color .15s, color .15s; }}
.empty-dashed-tile:hover .empty-dashed-tile__plus {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.empty-dashed-tile__title {{ font-size: 15px; font-weight: 600; line-height: 20px; }}
.empty-dashed-tile__help {{ margin-top: 4px; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }}''',
        note="The whole tile is the button, so it drops into a card grid as the 'add' cell. Because a button only holds phrasing content, the title is a styled span rather than an h3.",
    ),
    dict(
        id="table-body",
        name="Table body",
        family="Pattern",
        tags=["table", "inline", "invoices", "columns"],
        wide=True,
        html=f'''<div class="empty-table-body">
  <div class="empty-table-body__head"><span>Invoice</span><span>Customer</span><span>Amount</span></div>
  <div class="empty-table-body__cell">
    {_ico("receipt", c="empty-table-body__icon", s=20)}
    <h3 class="empty-table-body__title">No invoices yet</h3>
    <p class="empty-table-body__help">Create one and it will appear in this list.</p>
    <button class="empty-table-body__button" type="button">Create invoice</button>
  </div>
</div>''',
        css=f'''.empty-table-body {{ box-sizing: border-box; width: 520px; max-width: 100%; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; overflow: hidden; }}
.empty-table-body__head {{ display: grid; grid-template-columns: 1fr 1.4fr .8fr; gap: 12px; padding: 0 14px; height: 36px; align-items: center; border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 600; line-height: 16px; color: var(--muted, #666e7b); }}
.empty-table-body__cell {{ display: flex; flex-direction: column; align-items: center; padding: 22px 16px 24px; text-align: center; }}
.empty-table-body__icon {{ margin-bottom: 8px; color: var(--muted, #666e7b); }}
.empty-table-body__title {{ {_H3} }}
.empty-table-body__help {{ {_HELP} margin: 2px 0 12px; }}
.empty-table-body__button {{ {_SECONDARY} height: 36px; }}
.empty-table-body__button:hover {{ {_SECONDARY_HOVER} }}
.empty-table-body__button:active {{ transform: translateY(1px); }}
.empty-table-body__button:focus-visible {{ {_FOCUS} }}''',
        note="Keep the header row when a table is empty: the column names tell people what the data will look like, and the layout does not jump when rows arrive.",
    ),
    dict(
        id="first-run-steps",
        name="First-run steps",
        family="Pattern",
        tags=["onboarding", "steps", "numbered", "setup"],
        wide=True,
        html='''<div class="empty-first-run-steps">
  <h3 class="empty-first-run-steps__title">Set up your workspace</h3>
  <p class="empty-first-run-steps__help">Three short steps and your first report is live.</p>
  <ol class="empty-first-run-steps__steps">
    <li class="empty-first-run-steps__step empty-first-run-steps__step--current"><span class="empty-first-run-steps__num">1</span>Invite your team</li>
    <li class="empty-first-run-steps__step"><span class="empty-first-run-steps__num">2</span>Connect a data source</li>
    <li class="empty-first-run-steps__step"><span class="empty-first-run-steps__num">3</span>Create a report</li>
  </ol>
  <button class="empty-first-run-steps__button" type="button">Invite your team</button>
</div>''',
        css=f'''.empty-first-run-steps {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 540px; max-width: 100%; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-first-run-steps__title {{ {_H3} font-size: 16px; }}
.empty-first-run-steps__help {{ {_HELP} margin: 4px 0 16px; }}
.empty-first-run-steps__steps {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(150px, 100%), 1fr)); gap: 8px; width: 100%; margin: 0 0 16px; padding: 0; list-style: none; }}
.empty-first-run-steps__step {{ display: flex; align-items: center; gap: 10px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); font-size: 13px; font-weight: 500; line-height: 18px; text-align: left; color: var(--muted, #666e7b); }}
.empty-first-run-steps__step--current {{ border-color: var(--accent, #2f62e8); color: var(--fg, #111318); }}
.empty-first-run-steps__num {{ display: grid; flex: none; place-items: center; width: 22px; height: 22px; border-radius: 50%; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 600; }}
.empty-first-run-steps__step--current .empty-first-run-steps__num {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.empty-first-run-steps__button {{ {_PRIMARY} }}
.empty-first-run-steps__button:hover {{ {_PRIMARY_HOVER} }}
.empty-first-run-steps__button:active {{ transform: translateY(1px); }}
.empty-first-run-steps__button:focus-visible {{ {_FOCUS} }}''',
        note="The button repeats step one's label, so the next click is never a guess. Move the --current modifier as steps complete rather than hiding finished ones.",
    ),
    dict(
        id="invite-team",
        name="Invite team",
        family="Pattern",
        tags=["team", "avatars", "invite", "horizontal"],
        wide=True,
        html='''<div class="empty-invite-team">
  <span class="empty-invite-team__avatars"><span class="empty-invite-team__avatar empty-invite-team__avatar--you">You</span><span class="empty-invite-team__avatar"></span><span class="empty-invite-team__avatar"></span></span>
  <div class="empty-invite-team__body">
    <h3 class="empty-invite-team__title">It is just you here</h3>
    <p class="empty-invite-team__help">Invite teammates to share boards, assign work and comment.</p>
  </div>
  <button class="empty-invite-team__button" type="button">Invite people</button>
</div>''',
        css=f'''.empty-invite-team {{ box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: 20px; width: 520px; max-width: 100%; padding: 16px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }}
.empty-invite-team__avatars {{ display: flex; flex: none; }}
.empty-invite-team__avatar {{ display: grid; place-items: center; width: 36px; height: 36px; margin-left: -10px; border: 2px dashed var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); }}
.empty-invite-team__avatar--you {{ margin-left: 0; border: 2px solid var(--bg, #fff); background: var(--fg, #111318); color: var(--bg, #fff); font-size: 11px; font-weight: 600; z-index: 1; }}
.empty-invite-team__body {{ flex: 1 1 200px; min-width: 0; }}
.empty-invite-team__title {{ {_H3} }}
.empty-invite-team__help {{ {_HELP} margin-top: 2px; }}
.empty-invite-team__button {{ {_PRIMARY} flex: none; }}
.empty-invite-team__button:hover {{ {_PRIMARY_HOVER} }}
.empty-invite-team__button:active {{ transform: translateY(1px); }}
.empty-invite-team__button:focus-visible {{ {_FOCUS} }}''',
        note="One solid avatar and two dashed ones say 'seats waiting' faster than any sentence. A banner-shaped empty state like this sits above content that already exists.",
    ),
    dict(
        id="integrations",
        name="Connect apps",
        family="Pattern",
        tags=["integrations", "connect", "plug", "horizontal"],
        wide=True,
        html=f'''<div class="empty-integrations">
  <span class="empty-integrations__art"><span class="empty-integrations__node">{_ico("grid", s=20)}</span><span class="empty-integrations__wire"></span><span class="empty-integrations__node empty-integrations__node--accent">{_ico("plug", s=20)}</span></span>
  <div class="empty-integrations__body">
    <h3 class="empty-integrations__title">No apps connected</h3>
    <p class="empty-integrations__help">Connect your calendar, chat or storage to sync work automatically.</p>
  </div>
  <button class="empty-integrations__button" type="button">Browse apps</button>
</div>''',
        css=f'''.empty-integrations {{ box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: 20px; width: 540px; max-width: 100%; padding: 16px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}
.empty-integrations__art {{ display: flex; flex: none; align-items: center; }}
.empty-integrations__node {{ display: grid; place-items: center; width: 40px; height: 40px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}
.empty-integrations__node--accent {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); color: var(--accent, #2f62e8); }}
.empty-integrations__wire {{ width: 28px; border-top: 2px dashed var(--muted, #666e7b); opacity: .6; }}
.empty-integrations__body {{ flex: 1 1 200px; min-width: 0; }}
.empty-integrations__title {{ {_H3} }}
.empty-integrations__help {{ {_HELP} margin-top: 2px; }}
.empty-integrations__button {{ {_SECONDARY} flex: none; }}
.empty-integrations__button:hover {{ {_SECONDARY_HOVER} }}
.empty-integrations__button:active {{ transform: translateY(1px); }}
.empty-integrations__button:focus-visible {{ {_FOCUS} }}''',
        note="Two tiles and a dashed wire: the connection that is not made yet. The accent tile is the thing to plug in, which is also what the button does.",
    ),
    dict(
        id="clear-filters",
        name="Clear filters",
        family="Pattern",
        tags=["filters", "chips", "none-match", "reset"],
        wide=True,
        html=f'''<div class="empty-clear-filters">
  <span class="empty-clear-filters__chips"><span class="empty-clear-filters__chip">Status: Archived</span><span class="empty-clear-filters__chip">Owner: Me</span><span class="empty-clear-filters__chip">Updated: Last 7 days</span></span>
  <h3 class="empty-clear-filters__title">No projects match these filters</h3>
  <p class="empty-clear-filters__help">You have 24 projects in total. Widen a filter or start over.</p>
  <button class="empty-clear-filters__button" type="button">{_ico("filter", s=14)}Clear filters</button>
</div>''',
        css=f'''.empty-clear-filters {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; max-width: 100%; padding: 16px 24px; border: 1px dashed var(--line, #e5e7eb); border-radius: 12px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-clear-filters__chips {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin-bottom: 14px; }}
.empty-clear-filters__chip {{ padding: 3px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #666e7b); text-decoration: line-through; text-decoration-color: color-mix(in srgb, var(--muted, #666e7b) 60%, transparent); }}
.empty-clear-filters__title {{ {_H3} }}
.empty-clear-filters__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-clear-filters__button {{ {_PRIMARY} gap: 6px; }}
.empty-clear-filters__button:hover {{ {_PRIMARY_HOVER} }}
.empty-clear-filters__button:active {{ transform: translateY(1px); }}
.empty-clear-filters__button:focus-visible {{ {_FOCUS} }}''',
        note="Shows the filters that hide everything and the total that exists, so the fix is obvious. Struck-through chips preview what Clear filters will do.",
    ),
    dict(
        id="did-you-mean",
        name="Did you mean",
        family="Pattern",
        tags=["search", "typo", "suggestion", "field"],
        html=f'''<div class="empty-did-you-mean">
  <span class="empty-did-you-mean__field">{_ico("search", s=16)}<span class="empty-did-you-mean__query">invoce</span></span>
  <h3 class="empty-did-you-mean__title">No matches for "invoce"</h3>
  <p class="empty-did-you-mean__help">Did you mean <button class="empty-did-you-mean__link" type="button">invoice</button>?</p>
</div>''',
        css=f'''.empty-did-you-mean {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 252px; padding: 4px 8px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-did-you-mean__field {{ display: flex; align-items: center; gap: 8px; width: 100%; height: 36px; margin-bottom: 14px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--muted, #666e7b); font-size: 13px; }}
.empty-did-you-mean__query {{ color: var(--fg, #111318); text-decoration: underline wavy #dc2626; text-underline-offset: 3px; }}
.empty-did-you-mean__title {{ {_H3} }}
.empty-did-you-mean__help {{ {_HELP} margin-top: 4px; }}
.empty-did-you-mean__link {{ display: inline-flex; align-items: center; min-height: 36px; margin: -9px 0; padding: 0 2px; border: 0; border-radius: 4px; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
.empty-did-you-mean__link:hover {{ text-decoration-thickness: 2px; color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }}
.empty-did-you-mean__link:focus-visible {{ {_FOCUS} }}''',
        note="The suggestion is a button inside the sentence, 36px tall through negative margins so the line height stays normal. The wavy underline marks the typo in the echoed field.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("empty"):
    STYLES = list(STYLES) + _creative.CREATIVE["empty"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
