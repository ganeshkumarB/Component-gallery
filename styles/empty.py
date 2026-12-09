"""Empty states: 20 copy-paste styles. Plain HTML + CSS, every class scoped under empty-{id}.

An empty state is a small graphic or icon, an <h3> at 15px, one line of help and an optional
action. Graphics are CSS shapes or inline SVG with at most three paths; the richer ones combine both.
Most specimens are wide compositions; the single-column ones stay at or under 252px.
"""

COMPONENT = dict(
    slug="empty",
    name="Empty states",
    prefix="empty",
    blurb="What people see before there is data: a graphic, a heading, one line of help, one action.",
    families=["Illustrated", "Minimal", "Action", "Error", "Search"],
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
# Shared button recipes, inlined per style so each copies out complete.
_BTN = "display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 14px; border-radius: 8px; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s;"
_PRIMARY = f"{_BTN} border: 0; background: var(--fg, #111318); color: var(--bg, #fff);"
_PRIMARY_HOVER = "background: var(--fg-hover, #2a2d36);"
_SECONDARY = f"{_BTN} border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318);"
_SECONDARY_HOVER = "background: var(--bg-2, #f4f5f7);"
_H3 = "margin: 0; font-size: 15px; font-weight: 600; line-height: 20px;"
_HELP = "margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280);"

STYLES = [
    # ---------------------------------------------------------- Illustrated
    dict(
        id="inbox-tray",
        name="Inbox tray",
        family="Illustrated",
        tags=["inbox", "done", "icon", "calm"],
        hero=True,
        html=f'''<div class="empty-inbox-tray">
  <span class="empty-inbox-tray__art">{_ico("inbox", s=28)}</span>
  <h3 class="empty-inbox-tray__title">You are all caught up</h3>
  <p class="empty-inbox-tray__help">New requests land here as your team sends them.</p>
</div>''',
        css=f'''.empty-inbox-tray {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-inbox-tray__art {{ display: grid; place-items: center; width: 56px; height: 56px; margin-bottom: 14px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); box-shadow: 0 0 0 8px color-mix(in srgb, var(--bg-2, #f4f5f7) 55%, transparent); }}
.empty-inbox-tray__title {{ {_H3} }}
.empty-inbox-tray__help {{ {_HELP} margin-top: 4px; }}''',
        note="The 'done' empty state: no button, because there is nothing to do. The halo ring softens the icon tile without adding a second colour.",
    ),
    dict(
        id="folder-shape",
        name="Folder shape",
        family="Illustrated",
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
        family="Illustrated",
        tags=["upload", "dashed", "drag", "files"],
        wide=True,
        html=f'''<div class="empty-drop-zone">
  {_ico("upload", c="empty-drop-zone__icon", s=28)}
  <h3 class="empty-drop-zone__title">Drag files here to upload</h3>
  <p class="empty-drop-zone__help">PDF, PNG or CSV up to 25 MB each.</p>
  <button class="empty-drop-zone__button" type="button">Browse files</button>
</div>''',
        css=f'''.empty-drop-zone {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; padding: 24px; border: 2px dashed var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; text-align: center; transition: border-color .2s, background-color .2s; }}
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
        family="Illustrated",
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
        css=f'''.empty-ghost-rows {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 460px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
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
        id="window-frame",
        name="Window frame",
        family="Illustrated",
        tags=["dashboard", "browser", "css-art", "horizontal"],
        wide=True,
        html='''<div class="empty-window-frame">
  <span class="empty-window-frame__art"><span class="empty-window-frame__bar"></span><span class="empty-window-frame__bar empty-window-frame__bar--short"></span></span>
  <div class="empty-window-frame__body">
    <h3 class="empty-window-frame__title">No dashboards yet</h3>
    <p class="empty-window-frame__help">Pin charts from any report and they appear here as one page.</p>
    <button class="empty-window-frame__button" type="button">Create dashboard</button>
  </div>
</div>''',
        css=f'''.empty-window-frame {{ box-sizing: border-box; display: flex; align-items: center; gap: 24px; width: 520px; padding: 20px 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}
.empty-window-frame__art {{ position: relative; flex: none; display: flex; flex-direction: column; gap: 8px; width: 128px; height: 88px; padding: 28px 12px 0; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg-2, #f4f5f7); }}
.empty-window-frame__art::before {{ content: ""; position: absolute; top: 0; left: 0; right: 0; height: 18px; border-bottom: 1px solid var(--line, #e5e7eb); border-radius: 8px 8px 0 0; background: radial-gradient(circle at 11px 9px, var(--line, #e5e7eb) 3px, transparent 3.5px), radial-gradient(circle at 21px 9px, var(--line, #e5e7eb) 3px, transparent 3.5px), radial-gradient(circle at 31px 9px, var(--line, #e5e7eb) 3px, transparent 3.5px), var(--bg, #fff); }}
.empty-window-frame__bar {{ display: block; height: 10px; border-radius: 5px; border: 1px dashed var(--muted, #6b7280); opacity: .5; }}
.empty-window-frame__bar--short {{ width: 60%; }}
.empty-window-frame__body {{ flex: 1; min-width: 0; }}
.empty-window-frame__title {{ {_H3} }}
.empty-window-frame__help {{ {_HELP} margin: 4px 0 12px; }}
.empty-window-frame__button {{ {_PRIMARY} }}
.empty-window-frame__button:hover {{ {_PRIMARY_HOVER} }}
.empty-window-frame__button:active {{ transform: translateY(1px); }}
.empty-window-frame__button:focus-visible {{ {_FOCUS} }}''',
        note="A browser window drawn with one border and three radial-gradient dots; the dashed bars are the charts that do not exist yet. Horizontal layout for wide panels.",
    ),
    # ---------------------------------------------------------- Minimal
    dict(
        id="plain-text",
        name="Plain text",
        family="Minimal",
        tags=["text-only", "calendar", "quiet", "no-action"],
        html='''<div class="empty-plain-text">
  <h3 class="empty-plain-text__title">Nothing scheduled today</h3>
  <p class="empty-plain-text__help">Your next meeting is tomorrow at 09:30.</p>
</div>''',
        css=f'''.empty-plain-text {{ box-sizing: border-box; width: 240px; padding: 14px 0 0; border-top: 2px solid var(--line, #e5e7eb); color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-plain-text__title {{ {_H3} }}
.empty-plain-text__help {{ {_HELP} margin-top: 4px; }}''',
        note="No graphic, no button: a single rule and two lines. For states that recur daily, decoration becomes noise; the useful part is the next thing that will happen.",
    ),
    dict(
        id="icon-mono",
        name="Icon mono",
        family="Minimal",
        tags=["icon", "left-aligned", "activity", "no-action"],
        html=f'''<div class="empty-icon-mono">
  <span class="empty-icon-mono__icon">{_ico("activity", s=18)}</span>
  <div class="empty-icon-mono__body">
    <h3 class="empty-icon-mono__title">No activity yet</h3>
    <p class="empty-icon-mono__help">Edits, comments and shares from the last 30 days show up here.</p>
  </div>
</div>''',
        css=f'''.empty-icon-mono {{ box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 252px; padding: 4px 0; color: var(--fg, #111318); font: inherit; }}
.empty-icon-mono__icon {{ display: grid; flex: none; place-items: center; width: 36px; height: 36px; border: 1px solid var(--line, #e5e7eb); border-radius: 9px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }}
.empty-icon-mono__body {{ min-width: 0; }}
.empty-icon-mono__title {{ {_H3} }}
.empty-icon-mono__help {{ {_HELP} margin-top: 2px; }}''',
        note="Left-aligned so it matches the list it replaces; centred empty states look odd inside a sidebar or panel column.",
    ),
    dict(
        id="dashed-tile",
        name="Dashed tile",
        family="Minimal",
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
.empty-dashed-tile__help {{ margin-top: 4px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}''',
        note="The whole tile is the button, so it drops into a card grid as the 'add' cell. Because a button only holds phrasing content, the title is a styled span rather than an h3.",
    ),
    dict(
        id="table-body",
        name="Table body",
        family="Minimal",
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
        css=f'''.empty-table-body {{ box-sizing: border-box; width: 520px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; overflow: hidden; }}
.empty-table-body__head {{ display: grid; grid-template-columns: 1fr 1.4fr .8fr; gap: 12px; padding: 0 14px; height: 36px; align-items: center; border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 600; line-height: 16px; color: var(--muted, #6b7280); }}
.empty-table-body__cell {{ display: flex; flex-direction: column; align-items: center; padding: 22px 16px 24px; text-align: center; }}
.empty-table-body__icon {{ margin-bottom: 8px; color: var(--muted, #6b7280); }}
.empty-table-body__title {{ {_H3} }}
.empty-table-body__help {{ {_HELP} margin: 2px 0 12px; }}
.empty-table-body__button {{ {_SECONDARY} height: 36px; }}
.empty-table-body__button:hover {{ {_SECONDARY_HOVER} }}
.empty-table-body__button:active {{ transform: translateY(1px); }}
.empty-table-body__button:focus-visible {{ {_FOCUS} }}''',
        note="Keep the header row when a table is empty: the column names tell people what the data will look like, and the layout does not jump when rows arrive.",
    ),
    # ---------------------------------------------------------- Action
    dict(
        id="first-run-steps",
        name="First-run steps",
        family="Action",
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
        css=f'''.empty-first-run-steps {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 540px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-first-run-steps__title {{ {_H3} font-size: 16px; }}
.empty-first-run-steps__help {{ {_HELP} margin: 4px 0 16px; }}
.empty-first-run-steps__steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; width: 100%; margin: 0 0 16px; padding: 0; list-style: none; }}
.empty-first-run-steps__step {{ display: flex; align-items: center; gap: 10px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); font-size: 13px; font-weight: 500; line-height: 18px; text-align: left; color: var(--muted, #6b7280); }}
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
        id="two-actions",
        name="Two actions",
        family="Action",
        tags=["contacts", "import", "primary", "secondary"],
        html=f'''<div class="empty-two-actions">
  <span class="empty-two-actions__icon">{_ico("users", s=20)}</span>
  <h3 class="empty-two-actions__title">No contacts yet</h3>
  <p class="empty-two-actions__help">Import a list or add people one at a time.</p>
  <div class="empty-two-actions__row">
    <button class="empty-two-actions__button empty-two-actions__button--primary" type="button">Import CSV</button>
    <button class="empty-two-actions__button" type="button">Add manually</button>
  </div>
</div>''',
        css=f'''.empty-two-actions {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 252px; padding: 8px 12px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-two-actions__icon {{ display: grid; place-items: center; width: 44px; height: 44px; margin-bottom: 12px; border-radius: 12px; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--accent, #2f62e8); }}
.empty-two-actions__title {{ {_H3} }}
.empty-two-actions__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-two-actions__row {{ display: flex; gap: 8px; }}
.empty-two-actions__button {{ {_SECONDARY} padding: 0 12px; }}
.empty-two-actions__button:hover {{ {_SECONDARY_HOVER} }}
.empty-two-actions__button--primary {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.empty-two-actions__button--primary:hover {{ {_PRIMARY_HOVER} }}
.empty-two-actions__button:active {{ transform: translateY(1px); }}
.empty-two-actions__button:focus-visible {{ {_FOCUS} }}''',
        note="Two actions only when both are real first steps for different people. The primary gets the fill; never two filled buttons side by side.",
    ),
    dict(
        id="invite-team",
        name="Invite team",
        family="Action",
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
        css=f'''.empty-invite-team {{ box-sizing: border-box; display: flex; align-items: center; gap: 20px; width: 520px; padding: 16px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }}
.empty-invite-team__avatars {{ display: flex; flex: none; }}
.empty-invite-team__avatar {{ display: grid; place-items: center; width: 36px; height: 36px; margin-left: -10px; border: 2px dashed var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); }}
.empty-invite-team__avatar--you {{ margin-left: 0; border: 2px solid var(--bg, #fff); background: var(--fg, #111318); color: var(--bg, #fff); font-size: 11px; font-weight: 600; z-index: 1; }}
.empty-invite-team__body {{ flex: 1; min-width: 0; }}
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
        family="Action",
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
        css=f'''.empty-integrations {{ box-sizing: border-box; display: flex; align-items: center; gap: 20px; width: 540px; padding: 16px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}
.empty-integrations__art {{ display: flex; flex: none; align-items: center; }}
.empty-integrations__node {{ display: grid; place-items: center; width: 40px; height: 40px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }}
.empty-integrations__node--accent {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); color: var(--accent, #2f62e8); }}
.empty-integrations__wire {{ width: 28px; border-top: 2px dashed var(--muted, #6b7280); opacity: .6; }}
.empty-integrations__body {{ flex: 1; min-width: 0; }}
.empty-integrations__title {{ {_H3} }}
.empty-integrations__help {{ {_HELP} margin-top: 2px; }}
.empty-integrations__button {{ {_SECONDARY} flex: none; }}
.empty-integrations__button:hover {{ {_SECONDARY_HOVER} }}
.empty-integrations__button:active {{ transform: translateY(1px); }}
.empty-integrations__button:focus-visible {{ {_FOCUS} }}''',
        note="Two tiles and a dashed wire: the connection that is not made yet. The accent tile is the thing to plug in, which is also what the button does.",
    ),
    # ---------------------------------------------------------- Error
    dict(
        id="offline-cloud",
        name="Offline cloud",
        family="Error",
        tags=["offline", "network", "retry", "cloud"],
        wide=True,
        html=f'''<div class="empty-offline-cloud">
  <span class="empty-offline-cloud__icon">{_ico("cloudoff", s=26)}</span>
  <h3 class="empty-offline-cloud__title">You are offline</h3>
  <p class="empty-offline-cloud__help">Showing the version saved at 14:02. We will reconnect automatically.</p>
  <button class="empty-offline-cloud__button" type="button">Retry now</button>
</div>''',
        css=f'''.empty-offline-cloud {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; padding: 22px 24px 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-offline-cloud__icon {{ display: grid; place-items: center; width: 52px; height: 52px; margin-bottom: 12px; border-radius: 50%; border: 1px dashed var(--muted, #6b7280); color: var(--muted, #6b7280); }}
.empty-offline-cloud__title {{ {_H3} }}
.empty-offline-cloud__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-offline-cloud__button {{ {_SECONDARY} }}
.empty-offline-cloud__button:hover {{ {_SECONDARY_HOVER} }}
.empty-offline-cloud__button:active {{ transform: translateY(1px); }}
.empty-offline-cloud__button:focus-visible {{ {_FOCUS} }}''',
        note="Says what is shown (the last saved version) and what happens next, so people know whether to wait. No red: being offline is a condition, not a failure.",
    ),
    dict(
        id="no-access",
        name="No access",
        family="Error",
        tags=["permission", "lock", "request", "403"],
        html=f'''<div class="empty-no-access">
  <span class="empty-no-access__icon">{_ico("lock", s=20)}</span>
  <h3 class="empty-no-access__title">You do not have access</h3>
  <p class="empty-no-access__help">Ask an owner of the Finance workspace to add you.</p>
  <button class="empty-no-access__button" type="button">Request access</button>
</div>''',
        css=f'''.empty-no-access {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-no-access__icon {{ display: grid; place-items: center; width: 44px; height: 44px; margin-bottom: 12px; border-radius: 50%; background: #fef3c7; color: #92400e; }}
.empty-no-access__title {{ {_H3} }}
.empty-no-access__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-no-access__button {{ {_PRIMARY} }}
.empty-no-access__button:hover {{ {_PRIMARY_HOVER} }}
.empty-no-access__button:active {{ transform: translateY(1px); }}
.empty-no-access__button:focus-visible {{ {_FOCUS} }}''',
        note="Names who can fix it and offers the request in one click. The amber tile is a fixed pastel so it reads the same on both canvases.",
    ),
    dict(
        id="not-found",
        name="Not found 404",
        family="Error",
        tags=["404", "mono", "page", "horizontal"],
        wide=True,
        html='''<div class="empty-not-found">
  <span class="empty-not-found__code">404</span>
  <div class="empty-not-found__body">
    <h3 class="empty-not-found__title">This page does not exist</h3>
    <p class="empty-not-found__help">It may have been moved or deleted, or the link has a typo.</p>
    <button class="empty-not-found__button" type="button">Go to dashboard</button>
  </div>
</div>''',
        css=f'''.empty-not-found {{ box-sizing: border-box; display: flex; align-items: center; gap: 24px; width: 520px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; }}
.empty-not-found__code {{ flex: none; padding-right: 24px; border-right: 1px solid var(--line, #e5e7eb); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 56px; font-weight: 600; line-height: 1; letter-spacing: -.04em; color: var(--muted, #6b7280); }}
.empty-not-found__body {{ flex: 1; min-width: 0; }}
.empty-not-found__title {{ {_H3} font-size: 16px; }}
.empty-not-found__help {{ {_HELP} margin: 4px 0 12px; }}
.empty-not-found__button {{ {_SECONDARY} }}
.empty-not-found__button:hover {{ {_SECONDARY_HOVER} }}
.empty-not-found__button:active {{ transform: translateY(1px); }}
.empty-not-found__button:focus-visible {{ {_FOCUS} }}''',
        note="The code is set large in mono and muted, so it reads as a label rather than a shout. The way out goes to a place that always exists.",
    ),
    dict(
        id="chart-failed",
        name="Chart failed",
        family="Error",
        tags=["error", "chart", "retry", "css-art"],
        html='''<div class="empty-chart-failed">
  <span class="empty-chart-failed__bars"><span class="empty-chart-failed__bar"></span><span class="empty-chart-failed__bar"></span><span class="empty-chart-failed__bar"></span><span class="empty-chart-failed__bar empty-chart-failed__bar--missing"></span></span>
  <h3 class="empty-chart-failed__title">Could not load this chart</h3>
  <p class="empty-chart-failed__help">Error 502. Request id 8f3a-21c0.</p>
  <button class="empty-chart-failed__button" type="button">Try again</button>
</div>''',
        css=f'''.empty-chart-failed {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 240px; padding: 8px 16px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-chart-failed__bars {{ display: flex; align-items: flex-end; gap: 6px; height: 40px; margin-bottom: 14px; padding-bottom: 2px; border-bottom: 2px solid var(--line, #e5e7eb); }}
.empty-chart-failed__bar {{ display: block; width: 12px; border-radius: 3px 3px 0 0; background: var(--line, #e5e7eb); }}
.empty-chart-failed__bar:nth-child(1) {{ height: 16px; }}
.empty-chart-failed__bar:nth-child(2) {{ height: 28px; }}
.empty-chart-failed__bar:nth-child(3) {{ height: 22px; }}
.empty-chart-failed__bar--missing {{ height: 36px; border: 2px dashed #dc2626; border-bottom: 0; background: transparent; }}
.empty-chart-failed__title {{ {_H3} }}
.empty-chart-failed__help {{ {_HELP} margin: 4px 0 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }}
.empty-chart-failed__button {{ {_SECONDARY} }}
.empty-chart-failed__button:hover {{ {_SECONDARY_HOVER} }}
.empty-chart-failed__button:active {{ transform: translateY(1px); }}
.empty-chart-failed__button:focus-visible {{ {_FOCUS} }}''',
        note="Three grey bars and one dashed red outline: the data that did not arrive. The request id is in mono so support can copy it exactly.",
    ),
    # ---------------------------------------------------------- Search
    dict(
        id="no-results",
        name="No results",
        family="Search",
        tags=["search", "magnifier", "results", "query"],
        wide=True,
        html=f'''<div class="empty-no-results">
  <span class="empty-no-results__icon">{_ico("search", s=24)}</span>
  <h3 class="empty-no-results__title">No results for "quarterly roadmap"</h3>
  <p class="empty-no-results__help">Check the spelling, or try a shorter term like "roadmap".</p>
  <button class="empty-no-results__button" type="button">Clear search</button>
</div>''',
        css=f'''.empty-no-results {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; padding: 16px 24px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-no-results__icon {{ position: relative; display: grid; place-items: center; width: 48px; height: 48px; margin-bottom: 12px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }}
.empty-no-results__icon::after {{ content: ""; position: absolute; inset: -6px; border: 1px dashed var(--line, #e5e7eb); border-radius: 50%; }}
.empty-no-results__title {{ {_H3} }}
.empty-no-results__help {{ {_HELP} margin: 4px 0 14px; }}
.empty-no-results__button {{ {_SECONDARY} }}
.empty-no-results__button:hover {{ {_SECONDARY_HOVER} }}
.empty-no-results__button:active {{ transform: translateY(1px); }}
.empty-no-results__button:focus-visible {{ {_FOCUS} }}''',
        note="Echo the query in the heading so people see what was actually searched. The help gives one concrete alternative, not a list of tips.",
    ),
    dict(
        id="clear-filters",
        name="Clear filters",
        family="Search",
        tags=["filters", "chips", "none-match", "reset"],
        wide=True,
        html=f'''<div class="empty-clear-filters">
  <span class="empty-clear-filters__chips"><span class="empty-clear-filters__chip">Status: Archived</span><span class="empty-clear-filters__chip">Owner: Me</span><span class="empty-clear-filters__chip">Updated: Last 7 days</span></span>
  <h3 class="empty-clear-filters__title">No projects match these filters</h3>
  <p class="empty-clear-filters__help">You have 24 projects in total. Widen a filter or start over.</p>
  <button class="empty-clear-filters__button" type="button">{_ico("filter", s=14)}Clear filters</button>
</div>''',
        css=f'''.empty-clear-filters {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 520px; padding: 16px 24px; border: 1px dashed var(--line, #e5e7eb); border-radius: 12px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-clear-filters__chips {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin-bottom: 14px; }}
.empty-clear-filters__chip {{ padding: 3px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg-2, #f4f5f7); font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #6b7280); text-decoration: line-through; text-decoration-color: color-mix(in srgb, var(--muted, #6b7280) 60%, transparent); }}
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
        family="Search",
        tags=["search", "typo", "suggestion", "field"],
        html=f'''<div class="empty-did-you-mean">
  <span class="empty-did-you-mean__field">{_ico("search", s=16)}<span class="empty-did-you-mean__query">invoce</span></span>
  <h3 class="empty-did-you-mean__title">No matches for "invoce"</h3>
  <p class="empty-did-you-mean__help">Did you mean <button class="empty-did-you-mean__link" type="button">invoice</button>?</p>
</div>''',
        css=f'''.empty-did-you-mean {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 252px; padding: 4px 8px; color: var(--fg, #111318); font: inherit; text-align: center; }}
.empty-did-you-mean__field {{ display: flex; align-items: center; gap: 8px; width: 100%; height: 36px; margin-bottom: 14px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--muted, #6b7280); font-size: 13px; }}
.empty-did-you-mean__query {{ color: var(--fg, #111318); text-decoration: underline wavy #dc2626; text-underline-offset: 3px; }}
.empty-did-you-mean__title {{ {_H3} }}
.empty-did-you-mean__help {{ {_HELP} margin-top: 4px; }}
.empty-did-you-mean__link {{ display: inline-flex; align-items: center; min-height: 36px; margin: -9px 0; padding: 0 2px; border: 0; border-radius: 4px; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
.empty-did-you-mean__link:hover {{ text-decoration-thickness: 2px; color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }}
.empty-did-you-mean__link:focus-visible {{ {_FOCUS} }}''',
        note="The suggestion is a button inside the sentence, 36px tall through negative margins so the line height stays normal. The wavy underline marks the typo in the echoed field.",
    ),
]
