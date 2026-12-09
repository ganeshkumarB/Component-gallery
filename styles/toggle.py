"""Toggles and switches: 20 copy-paste styles. Plain HTML + CSS, no JS.

Conventions in this module
- A real <input type="checkbox"> (or two radios for segmented switches) does the work. It is
  hidden visually but stays focusable: position absolute, opacity 0, 1x1px.
- The track is the next sibling, so state styles read `__input:checked + __track` and the
  focus ring is drawn on the track with `__input:focus-visible + __track`.
- The thumb is always white (#fff) rather than --bg: on the dark canvas a --bg thumb would sink
  into an off-state track. Off tracks use --muted (>= 3:1 edge on both canvases) or --line
  with a 1px --muted inset ring.
- Thumb movement is a transition <= 200ms; the styles that lean on motion also switch it off
  under prefers-reduced-motion.
"""

COMPONENT = dict(
    slug="toggle",
    name="Toggles & switches",
    prefix="toggle",
    blurb="On/off switches and two-option segments built on a real checkbox or radio pair.",
    families=["Pill", "Classic", "Labelled", "Icon", "Segmented", "Playful"],
)


def _svg(cls, body, size=14):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


_CHECK = '<path d="m5 12 4 4L19 7"/>'
_CROSS = '<path d="M18 6 6 18M6 6l12 12"/>'
_LIST = '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'
_GRID = '<path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/>'

# The hidden-but-focusable input rule, identical in every style.
def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


STYLES = [
    # ------------------------------------------------------------------- Pill
    dict(
        id="ios-pill",
        name="iOS pill",
        family="Pill",
        tags=["pill", "default", "accent"],
        html='''<label class="toggle-ios-pill">
  <input class="toggle-ios-pill__input" type="checkbox" checked>
  <span class="toggle-ios-pill__track"></span>
  <span class="toggle-ios-pill__text">Email notifications</span>
</label>''',
        css=f'''.toggle-ios-pill {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-ios-pill")}
.toggle-ios-pill__track {{ position: relative; flex: none; width: 44px; height: 26px; border-radius: 13px; background: var(--line, #e5e7eb); box-shadow: inset 0 0 0 1px var(--muted, #6b7280); transition: background-color .2s, box-shadow .2s; }}
.toggle-ios-pill__track::after {{ content: ""; position: absolute; top: 2px; left: 2px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, .3); transition: transform .2s, box-shadow .15s; }}
.toggle-ios-pill:hover .toggle-ios-pill__track::after {{ box-shadow: 0 2px 6px rgba(0, 0, 0, .35); }}
.toggle-ios-pill__input:checked + .toggle-ios-pill__track {{ background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }}
.toggle-ios-pill__input:checked + .toggle-ios-pill__track::after {{ transform: translateX(18px); }}
.toggle-ios-pill__input:focus-visible + .toggle-ios-pill__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-ios-pill__input:disabled + .toggle-ios-pill__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="The reference switch: 44 x 26, white thumb, accent when on. The 1px muted inset keeps the off track at 3:1 against the page.",
    ),
    dict(
        id="outlined-pill",
        name="Outlined pill",
        family="Pill",
        tags=["outline", "minimal", "light"],
        html='''<label class="toggle-outlined-pill">
  <input class="toggle-outlined-pill__input" type="checkbox">
  <span class="toggle-outlined-pill__track"></span>
  <span class="toggle-outlined-pill__text">Public profile</span>
</label>''',
        css=f'''.toggle-outlined-pill {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-outlined-pill")}
.toggle-outlined-pill__track {{ position: relative; flex: none; box-sizing: border-box; width: 44px; height: 26px; border: 2px solid var(--muted, #6b7280); border-radius: 13px; background: transparent; transition: border-color .2s, background-color .2s; }}
.toggle-outlined-pill__track::after {{ content: ""; position: absolute; top: 4px; left: 4px; width: 14px; height: 14px; border-radius: 50%; background: var(--muted, #6b7280); transition: transform .2s, background-color .2s; }}
.toggle-outlined-pill:hover .toggle-outlined-pill__track {{ border-color: var(--fg, #111318); }}
.toggle-outlined-pill:hover .toggle-outlined-pill__track::after {{ background: var(--fg, #111318); }}
.toggle-outlined-pill__input:checked + .toggle-outlined-pill__track {{ border-color: var(--accent, #2f62e8); }}
.toggle-outlined-pill__input:checked + .toggle-outlined-pill__track::after {{ transform: translateX(18px); background: var(--accent, #2f62e8); }}
.toggle-outlined-pill__input:focus-visible + .toggle-outlined-pill__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-outlined-pill__input:disabled + .toggle-outlined-pill__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="No fill, so it sits quietly inside dense settings lists; the small thumb and border both take the accent when on.",
    ),
    dict(
        id="tiny-inline",
        name="Tiny inline",
        family="Pill",
        tags=["small", "inline", "dense"],
        html='''<label class="toggle-tiny-inline">
  <input class="toggle-tiny-inline__input" type="checkbox" checked>
  <span class="toggle-tiny-inline__track"></span>
  <span class="toggle-tiny-inline__text">Show archived projects</span>
</label>''',
        css=f'''.toggle-tiny-inline {{ position: relative; display: inline-flex; align-items: center; gap: 8px; min-height: 36px; color: var(--fg, #111318); font-size: 13px; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-tiny-inline")}
.toggle-tiny-inline__track {{ position: relative; flex: none; width: 28px; height: 16px; border-radius: 8px; background: var(--muted, #6b7280); transition: background-color .15s; }}
.toggle-tiny-inline__track::after {{ content: ""; position: absolute; top: 2px; left: 2px; width: 12px; height: 12px; border-radius: 50%; background: #fff; transition: transform .15s; }}
.toggle-tiny-inline:hover .toggle-tiny-inline__text {{ text-decoration: underline; text-underline-offset: 3px; text-decoration-color: var(--line, #e5e7eb); }}
.toggle-tiny-inline__input:checked + .toggle-tiny-inline__track {{ background: var(--accent, #2f62e8); }}
.toggle-tiny-inline__input:checked + .toggle-tiny-inline__track::after {{ transform: translateX(12px); }}
.toggle-tiny-inline__input:focus-visible + .toggle-tiny-inline__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-tiny-inline__input:disabled + .toggle-tiny-inline__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="For filter bars and table headers. The label keeps a 36px min-height so the small track still has a full-size hit area.",
    ),
    dict(
        id="large-touch",
        name="Large touch",
        family="Pill",
        tags=["large", "mobile", "accessible"],
        html='''<label class="toggle-large-touch">
  <input class="toggle-large-touch__input" type="checkbox">
  <span class="toggle-large-touch__track"></span>
  <span class="toggle-large-touch__text">Location access</span>
</label>''',
        css=f'''.toggle-large-touch {{ position: relative; display: inline-flex; align-items: center; gap: 14px; min-height: 44px; color: var(--fg, #111318); font-size: 16px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-large-touch")}
.toggle-large-touch__track {{ position: relative; flex: none; width: 56px; height: 32px; border-radius: 16px; background: var(--muted, #6b7280); transition: background-color .2s, box-shadow .2s; }}
.toggle-large-touch__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 26px; height: 26px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-large-touch:hover .toggle-large-touch__track {{ box-shadow: 0 0 0 4px color-mix(in srgb, var(--muted, #6b7280) 25%, transparent); }}
.toggle-large-touch__input:checked + .toggle-large-touch__track {{ background: var(--accent, #2f62e8); }}
.toggle-large-touch:hover .toggle-large-touch__input:checked + .toggle-large-touch__track {{ box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 25%, transparent); }}
.toggle-large-touch__input:checked + .toggle-large-touch__track::after {{ transform: translateX(24px); }}
.toggle-large-touch__input:focus-visible + .toggle-large-touch__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-large-touch__input:disabled + .toggle-large-touch__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="32px tall track and 16px label for mobile-first settings. The hover halo doubles as a pointer affordance on desktop.",
    ),
    # ---------------------------------------------------------------- Classic
    dict(
        id="material-thumb",
        name="Material thumb",
        family="Classic",
        tags=["material", "overlap", "shadow"],
        html='''<label class="toggle-material-thumb">
  <input class="toggle-material-thumb__input" type="checkbox">
  <span class="toggle-material-thumb__track"></span>
  <span class="toggle-material-thumb__text">Sync over Wi-Fi only</span>
</label>''',
        css=f'''.toggle-material-thumb {{ position: relative; display: inline-flex; align-items: center; gap: 14px; min-height: 36px; color: var(--fg, #111318); font-size: 14px; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-material-thumb")}
.toggle-material-thumb__track {{ position: relative; flex: none; width: 34px; height: 14px; margin: 0 3px; border-radius: 7px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-material-thumb__track::after {{ content: ""; position: absolute; top: -3px; left: -3px; width: 20px; height: 20px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, .4); transition: transform .2s, background-color .2s, box-shadow .15s; }}
.toggle-material-thumb:hover .toggle-material-thumb__track::after {{ box-shadow: 0 1px 3px rgba(0, 0, 0, .4), 0 0 0 8px color-mix(in srgb, var(--muted, #6b7280) 18%, transparent); }}
.toggle-material-thumb__input:checked + .toggle-material-thumb__track {{ background: color-mix(in srgb, var(--accent, #2f62e8) 45%, var(--bg, #fff)); }}
.toggle-material-thumb__input:checked + .toggle-material-thumb__track::after {{ transform: translateX(20px); background: var(--accent, #2f62e8); }}
.toggle-material-thumb:hover .toggle-material-thumb__input:checked + .toggle-material-thumb__track::after {{ box-shadow: 0 1px 3px rgba(0, 0, 0, .4), 0 0 0 8px color-mix(in srgb, var(--accent, #2f62e8) 18%, transparent); }}
.toggle-material-thumb__input:focus-visible + .toggle-material-thumb__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 6px; }}
.toggle-material-thumb__input:disabled + .toggle-material-thumb__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Thin track, thumb bigger than the track, hover halo: the Material 2 switch. The focus ring is offset to clear the overhanging thumb.",
    ),
    dict(
        id="ink-square",
        name="Ink square",
        family="Classic",
        tags=["square", "monochrome", "sharp"],
        html='''<label class="toggle-ink-square">
  <input class="toggle-ink-square__input" type="checkbox" checked>
  <span class="toggle-ink-square__track"></span>
  <span class="toggle-ink-square__text">Compact rows</span>
</label>''',
        css=f'''.toggle-ink-square {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-ink-square")}
.toggle-ink-square__track {{ position: relative; flex: none; box-sizing: border-box; width: 44px; height: 24px; border: 1px solid var(--muted, #6b7280); border-radius: 4px; background: transparent; transition: background-color .15s, border-color .15s; }}
.toggle-ink-square__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 16px; height: 16px; border-radius: 2px; background: var(--muted, #6b7280); transition: transform .15s, background-color .15s; }}
.toggle-ink-square:hover .toggle-ink-square__track {{ border-color: var(--fg, #111318); }}
.toggle-ink-square:hover .toggle-ink-square__track::after {{ background: var(--fg, #111318); }}
.toggle-ink-square__input:checked + .toggle-ink-square__track {{ background: var(--fg, #111318); border-color: var(--fg, #111318); }}
.toggle-ink-square__input:checked + .toggle-ink-square__track::after {{ transform: translateX(20px); background: var(--bg, #fff); }}
.toggle-ink-square:hover .toggle-ink-square__input:checked + .toggle-ink-square__track {{ background: var(--fg-hover, #2a2d36); }}
.toggle-ink-square__input:focus-visible + .toggle-ink-square__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-ink-square__input:disabled + .toggle-ink-square__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="No accent at all: on is ink, off is an outline. Suits tools where the accent is reserved for primary actions.",
    ),
    dict(
        id="inset-well",
        name="Inset well",
        family="Classic",
        tags=["recessed", "depth", "tactile"],
        html='''<label class="toggle-inset-well">
  <input class="toggle-inset-well__input" type="checkbox">
  <span class="toggle-inset-well__track"></span>
  <span class="toggle-inset-well__text">Hardware acceleration</span>
</label>''',
        css=f'''.toggle-inset-well {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-inset-well")}
.toggle-inset-well__track {{ position: relative; flex: none; box-sizing: border-box; width: 46px; height: 26px; border: 1px solid var(--muted, #6b7280); border-radius: 13px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 2px 4px rgba(0, 0, 0, .18); transition: background-color .2s, border-color .2s; }}
.toggle-inset-well__track::after {{ content: ""; position: absolute; top: 2px; left: 2px; width: 20px; height: 20px; border-radius: 50%; background: linear-gradient(#fff, #e6e9ef); box-shadow: 0 1px 2px rgba(0, 0, 0, .35), inset 0 -1px 0 rgba(0, 0, 0, .08); transition: transform .2s; }}
.toggle-inset-well:hover .toggle-inset-well__track::after {{ background: #fff; }}
.toggle-inset-well:active .toggle-inset-well__track::after {{ box-shadow: 0 0 1px rgba(0, 0, 0, .35); }}
.toggle-inset-well__input:checked + .toggle-inset-well__track {{ background: var(--accent, #2f62e8); border-color: color-mix(in srgb, var(--accent, #2f62e8) 70%, #000); box-shadow: inset 0 2px 4px rgba(0, 0, 0, .3); }}
.toggle-inset-well__input:checked + .toggle-inset-well__track::after {{ transform: translateX(20px); }}
.toggle-inset-well__input:focus-visible + .toggle-inset-well__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-inset-well__input:disabled + .toggle-inset-well__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="A recessed track and a raised thumb: a little depth without going fully skeuomorphic. Pressing flattens the thumb shadow.",
    ),
    dict(
        id="hairline-dot",
        name="Hairline dot",
        family="Classic",
        tags=["thin", "dot", "quiet"],
        html='''<label class="toggle-hairline-dot">
  <input class="toggle-hairline-dot__input" type="checkbox" checked>
  <span class="toggle-hairline-dot__track"></span>
  <span class="toggle-hairline-dot__text">Show line numbers</span>
</label>''',
        css=f'''.toggle-hairline-dot {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-hairline-dot")}
.toggle-hairline-dot__track {{ position: relative; flex: none; box-sizing: border-box; width: 40px; height: 22px; border: 1px solid var(--muted, #6b7280); border-radius: 11px; background: transparent; transition: border-color .2s, background-color .2s; }}
.toggle-hairline-dot__track::after {{ content: ""; position: absolute; top: 6px; left: 6px; width: 8px; height: 8px; border-radius: 50%; background: var(--muted, #6b7280); transition: transform .2s, background-color .2s; }}
.toggle-hairline-dot:hover .toggle-hairline-dot__track {{ background: var(--bg-2, #f4f5f7); }}
.toggle-hairline-dot__input:checked + .toggle-hairline-dot__track {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, transparent); }}
.toggle-hairline-dot__input:checked + .toggle-hairline-dot__track::after {{ transform: translateX(18px); background: var(--accent, #2f62e8); }}
.toggle-hairline-dot__input:focus-visible + .toggle-hairline-dot__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-hairline-dot__input:disabled + .toggle-hairline-dot__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="A hairline and an 8px dot: the quietest switch here, for editor preferences and other low-stakes options.",
    ),
    # --------------------------------------------------------------- Labelled
    dict(
        id="on-off-text",
        name="ON / OFF text",
        family="Labelled",
        tags=["text", "explicit", "state"],
        html='''<label class="toggle-on-off-text">
  <input class="toggle-on-off-text__input" type="checkbox" checked>
  <span class="toggle-on-off-text__track"><span class="toggle-on-off-text__thumb"></span></span>
  <span class="toggle-on-off-text__text">Maintenance mode</span>
</label>''',
        css=f'''.toggle-on-off-text {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-on-off-text")}
.toggle-on-off-text__track {{ position: relative; flex: none; width: 60px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); color: var(--bg, #fff); font-size: 11px; font-weight: 600; letter-spacing: .04em; transition: background-color .2s; }}
.toggle-on-off-text__track::before, .toggle-on-off-text__track::after {{ position: absolute; top: 0; line-height: 28px; }}
.toggle-on-off-text__track::before {{ content: "ON"; left: 10px; opacity: 0; transition: opacity .15s; }}
.toggle-on-off-text__track::after {{ content: "OFF"; right: 8px; transition: opacity .15s; }}
.toggle-on-off-text__thumb {{ position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-on-off-text:hover .toggle-on-off-text__thumb {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track::before {{ opacity: 1; }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track::after {{ opacity: 0; }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track .toggle-on-off-text__thumb {{ transform: translateX(32px); }}
.toggle-on-off-text__input:focus-visible + .toggle-on-off-text__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-on-off-text__input:disabled + .toggle-on-off-text__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="State in words for settings where a colour alone is too subtle (maintenance, billing, kill switches). Off text is --bg on --muted so it reads on both canvases.",
    ),
    dict(
        id="setting-row",
        name="Setting row",
        family="Labelled",
        tags=["row", "description", "settings"],
        html='''<label class="toggle-setting-row">
  <span class="toggle-setting-row__body">
    <span class="toggle-setting-row__title">Weekly digest</span>
    <span class="toggle-setting-row__desc">A summary of activity every Monday morning.</span>
  </span>
  <input class="toggle-setting-row__input" type="checkbox">
  <span class="toggle-setting-row__track"></span>
</label>''',
        css=f'''.toggle-setting-row {{ position: relative; display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; width: 248px; padding: 12px 0; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); color: var(--fg, #111318); cursor: pointer; user-select: none; }}
.toggle-setting-row__body {{ display: grid; gap: 3px; }}
.toggle-setting-row__title {{ font-size: 14px; font-weight: 500; line-height: 1.3; }}
.toggle-setting-row__desc {{ font-size: 12px; line-height: 1.4; color: var(--muted, #6b7280); }}
{_hide("toggle-setting-row")}
.toggle-setting-row__track {{ position: relative; flex: none; width: 40px; height: 24px; margin-top: 1px; border-radius: 12px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-setting-row__track::after {{ content: ""; position: absolute; top: 2px; left: 2px; width: 20px; height: 20px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-setting-row:hover .toggle-setting-row__title {{ color: var(--accent, #2f62e8); }}
.toggle-setting-row__input:checked + .toggle-setting-row__track {{ background: var(--accent, #2f62e8); }}
.toggle-setting-row__input:checked + .toggle-setting-row__track::after {{ transform: translateX(16px); }}
.toggle-setting-row__input:focus-visible + .toggle-setting-row__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-setting-row__input:disabled + .toggle-setting-row__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="The whole row is the label, so clicking the description toggles too. The description is part of the accessible name, which is the id-free trade-off.",
    ),
    dict(
        id="status-word",
        name="Status word",
        family="Labelled",
        tags=["status", "text", "feedback"],
        html='''<label class="toggle-status-word">
  <input class="toggle-status-word__input" type="checkbox" checked>
  <span class="toggle-status-word__track"></span>
  <span class="toggle-status-word__text">Two-factor authentication <span class="toggle-status-word__on">Enabled</span><span class="toggle-status-word__off">Disabled</span></span>
</label>''',
        css=f'''.toggle-status-word {{ position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.3; cursor: pointer; user-select: none; }}
{_hide("toggle-status-word")}
.toggle-status-word__track {{ position: relative; flex: none; width: 40px; height: 24px; border-radius: 12px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-status-word__track::after {{ content: ""; position: absolute; top: 2px; left: 2px; width: 20px; height: 20px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-status-word__text {{ display: grid; }}
.toggle-status-word__on, .toggle-status-word__off {{ font-size: 12px; font-weight: 500; }}
.toggle-status-word__on {{ color: var(--accent, #2f62e8); }}
.toggle-status-word__off {{ color: var(--muted, #6b7280); }}
.toggle-status-word:hover .toggle-status-word__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-status-word__input:checked + .toggle-status-word__track {{ background: var(--accent, #2f62e8); }}
.toggle-status-word__input:checked + .toggle-status-word__track::after {{ transform: translateX(16px); }}
.toggle-status-word__input:not(:checked) ~ .toggle-status-word__text .toggle-status-word__on {{ display: none; }}
.toggle-status-word__input:checked ~ .toggle-status-word__text .toggle-status-word__off {{ display: none; }}
.toggle-status-word__input:focus-visible + .toggle-status-word__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-status-word__input:disabled + .toggle-status-word__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="CSS swaps 'Enabled' / 'Disabled' under the title with :checked and the general sibling combinator; the hidden word is display: none so screen readers hear only the current one.",
    ),
    # ------------------------------------------------------------------- Icon
    dict(
        id="check-cross",
        name="Check and cross",
        family="Icon",
        tags=["icon", "thumb", "explicit"],
        html='''<label class="toggle-check-cross">
  <input class="toggle-check-cross__input" type="checkbox" checked>
  <span class="toggle-check-cross__track"><span class="toggle-check-cross__thumb">''' + _svg("toggle-check-cross__on", _CHECK) + _svg("toggle-check-cross__off", _CROSS) + '''</span></span>
  <span class="toggle-check-cross__text">Auto-save drafts</span>
</label>''',
        css=f'''.toggle-check-cross {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-check-cross")}
.toggle-check-cross__track {{ position: relative; flex: none; width: 48px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-check-cross__thumb {{ position: absolute; top: 3px; left: 3px; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; background: #fff; color: var(--muted, #6b7280); box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s, color .2s; }}
.toggle-check-cross__thumb svg {{ stroke-width: 3; }}
.toggle-check-cross__on {{ display: none; }}
.toggle-check-cross:hover .toggle-check-cross__thumb {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-check-cross__input:checked + .toggle-check-cross__track {{ background: var(--accent, #2f62e8); }}
.toggle-check-cross__input:checked + .toggle-check-cross__track .toggle-check-cross__thumb {{ transform: translateX(20px); color: var(--accent, #2f62e8); }}
.toggle-check-cross__input:checked + .toggle-check-cross__track .toggle-check-cross__on {{ display: block; }}
.toggle-check-cross__input:checked + .toggle-check-cross__track .toggle-check-cross__off {{ display: none; }}
.toggle-check-cross__input:focus-visible + .toggle-check-cross__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-check-cross__input:disabled + .toggle-check-cross__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="The icon rides on the thumb, so state is readable without colour. Two inline SVGs, one shown per state.",
    ),
    dict(
        id="sun-moon",
        name="Sun and moon",
        family="Icon",
        tags=["theme", "dark-mode", "illustrative"],
        html='''<label class="toggle-sun-moon">
  <input class="toggle-sun-moon__input" type="checkbox">
  <span class="toggle-sun-moon__track"></span>
  <span class="toggle-sun-moon__text">Dark mode</span>
</label>''',
        css=f'''.toggle-sun-moon {{ position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-sun-moon")}
.toggle-sun-moon__track {{ position: relative; flex: none; box-sizing: border-box; width: 56px; height: 30px; overflow: hidden; border: 1px solid #7fa6d9; border-radius: 15px; background: #cfe3fb; transition: background-color .2s, border-color .2s; }}
.toggle-sun-moon__track::before {{ content: ""; position: absolute; top: 7px; left: 34px; width: 2px; height: 2px; border-radius: 50%; background: #fff; box-shadow: 8px 6px 0 0 #fff, 4px 14px 0 -0.5px #fff, 12px 1px 0 -0.5px #fff; opacity: 0; transition: opacity .2s; }}
.toggle-sun-moon__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #f6b73c; box-shadow: 0 0 0 4px rgba(246, 183, 60, .35); transition: transform .2s, background-color .2s, box-shadow .2s; }}
.toggle-sun-moon:hover .toggle-sun-moon__track::after {{ box-shadow: 0 0 0 6px rgba(246, 183, 60, .35); }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track {{ background: #1b2440; border-color: #3a4870; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::before {{ opacity: 1; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ transform: translateX(26px); background: #eef2fb; box-shadow: inset -6px 3px 0 0 #b9c4e0; }}
.toggle-sun-moon:hover .toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ box-shadow: inset -6px 3px 0 0 #b9c4e0, 0 0 0 4px rgba(238, 242, 251, .2); }}
.toggle-sun-moon__input:focus-visible + .toggle-sun-moon__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-sun-moon__input:disabled + .toggle-sun-moon__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-sun-moon__track, .toggle-sun-moon__track::before, .toggle-sun-moon__track::after {{ transition: none; }} }}''',
        note="Day sky with a sun, night sky with stars and a crescent (an inset shadow on the thumb). Own palette, bordered so it reads on both canvases; for theme switches only.",
    ),
    dict(
        id="track-icons",
        name="Icons in track",
        family="Icon",
        tags=["icon", "track", "explicit"],
        html='''<label class="toggle-track-icons">
  <input class="toggle-track-icons__input" type="checkbox" checked>
  <span class="toggle-track-icons__track">''' + _svg("toggle-track-icons__on", _CHECK, 12) + _svg("toggle-track-icons__off", _CROSS, 12) + '''</span>
  <span class="toggle-track-icons__text">Require approval</span>
</label>''',
        css=f'''.toggle-track-icons {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-track-icons")}
.toggle-track-icons__track {{ position: relative; flex: none; width: 50px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); color: var(--bg, #fff); transition: background-color .2s; }}
.toggle-track-icons__track svg {{ position: absolute; top: 8px; stroke-width: 3; }}
.toggle-track-icons__on {{ left: 8px; }}
.toggle-track-icons__off {{ right: 8px; }}
.toggle-track-icons__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-track-icons:hover .toggle-track-icons__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-track-icons__input:checked + .toggle-track-icons__track {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-track-icons__input:checked + .toggle-track-icons__track::after {{ transform: translateX(22px); }}
.toggle-track-icons__input:focus-visible + .toggle-track-icons__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-track-icons__input:disabled + .toggle-track-icons__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Check at the on end, cross at the off end; the thumb always covers the icon for the state you are not in.",
    ),
    # -------------------------------------------------------------- Segmented
    dict(
        id="slide-segment",
        name="Sliding segment",
        family="Segmented",
        tags=["segmented", "radio", "motion"],
        html='''<div class="toggle-slide-segment" role="radiogroup" aria-label="Billing period">
  <label class="toggle-slide-segment__opt"><input class="toggle-slide-segment__input" type="radio" name="toggle-slide-segment" checked><span class="toggle-slide-segment__text">Monthly</span></label>
  <label class="toggle-slide-segment__opt"><input class="toggle-slide-segment__input" type="radio" name="toggle-slide-segment"><span class="toggle-slide-segment__text">Yearly</span></label>
</div>''',
        css=f'''.toggle-slide-segment {{ position: relative; display: inline-grid; grid-template-columns: 1fr 1fr; padding: 3px; border-radius: 8px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; user-select: none; }}
.toggle-slide-segment::before {{ content: ""; position: absolute; top: 3px; left: 3px; width: calc(50% - 3px); height: calc(100% - 6px); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .15), 0 0 0 1px var(--line, #e5e7eb); transition: transform .2s ease-out; }}
.toggle-slide-segment:has(.toggle-slide-segment__opt:last-child .toggle-slide-segment__input:checked)::before {{ transform: translateX(100%); }}
.toggle-slide-segment__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("toggle-slide-segment")}
.toggle-slide-segment__text {{ position: relative; display: block; width: 88px; padding: 9px 0; border-radius: 6px; text-align: center; color: var(--muted, #6b7280); transition: color .15s; }}
.toggle-slide-segment__opt:hover .toggle-slide-segment__text {{ color: var(--fg, #111318); }}
.toggle-slide-segment__input:checked + .toggle-slide-segment__text {{ color: var(--fg, #111318); }}
.toggle-slide-segment__input:focus-visible + .toggle-slide-segment__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-slide-segment::before {{ transition: none; }} }}''',
        note="Two radios, one sliding card. The indicator is a pseudo-element on the group moved with :has(); the radios keep arrow-key switching for free.",
    ),
    dict(
        id="icon-segment",
        name="Icon segment",
        family="Segmented",
        tags=["segmented", "icon", "view"],
        html='''<div class="toggle-icon-segment" role="radiogroup" aria-label="View">
  <label class="toggle-icon-segment__opt"><input class="toggle-icon-segment__input" type="radio" name="toggle-icon-segment" aria-label="List view" checked><span class="toggle-icon-segment__btn">''' + _svg("toggle-icon-segment__icon", _LIST, 16) + '''</span></label>
  <label class="toggle-icon-segment__opt"><input class="toggle-icon-segment__input" type="radio" name="toggle-icon-segment" aria-label="Grid view"><span class="toggle-icon-segment__btn">''' + _svg("toggle-icon-segment__icon", _GRID, 16) + '''</span></label>
</div>''',
        css=f'''.toggle-icon-segment {{ display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }}
.toggle-icon-segment__opt {{ position: relative; display: block; cursor: pointer; }}
.toggle-icon-segment__opt + .toggle-icon-segment__opt {{ border-left: 1px solid var(--line, #e5e7eb); }}
{_hide("toggle-icon-segment")}
.toggle-icon-segment__btn {{ display: grid; place-items: center; width: 40px; height: 36px; color: var(--muted, #6b7280); transition: background-color .15s, color .15s; }}
.toggle-icon-segment__opt:hover .toggle-icon-segment__btn {{ color: var(--fg, #111318); }}
.toggle-icon-segment__opt:active .toggle-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); }}
.toggle-icon-segment__input:checked + .toggle-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }}
.toggle-icon-segment__input:focus-visible + .toggle-icon-segment__btn {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}''',
        note="Icon-only, so each radio carries an aria-label. The selected segment gets a fill and a 2px accent base line, not colour alone.",
    ),
    dict(
        id="pill-pair",
        name="Pill pair",
        family="Segmented",
        tags=["segmented", "pill", "accent"],
        html='''<div class="toggle-pill-pair" role="radiogroup" aria-label="Visibility">
  <label class="toggle-pill-pair__opt"><input class="toggle-pill-pair__input" type="radio" name="toggle-pill-pair"><span class="toggle-pill-pair__text">Public</span></label>
  <label class="toggle-pill-pair__opt"><input class="toggle-pill-pair__input" type="radio" name="toggle-pill-pair" checked><span class="toggle-pill-pair__text">Private</span></label>
</div>''',
        css=f'''.toggle-pill-pair {{ display: inline-flex; gap: 2px; padding: 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; }}
.toggle-pill-pair__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("toggle-pill-pair")}
.toggle-pill-pair__text {{ display: block; padding: 9px 16px; border-radius: 999px; color: var(--muted, #6b7280); transition: background-color .15s, color .15s; }}
.toggle-pill-pair__opt:hover .toggle-pill-pair__text {{ color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}
.toggle-pill-pair__input:checked + .toggle-pill-pair__text {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-pill-pair__opt:hover .toggle-pill-pair__input:checked + .toggle-pill-pair__text {{ background: var(--accent, #2f62e8); }}
.toggle-pill-pair__input:focus-visible + .toggle-pill-pair__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="A two-choice switch where both options are named, for decisions that are not on/off (Public / Private, Buyer / Seller).",
    ),
    # ---------------------------------------------------------------- Playful
    dict(
        id="stretch-thumb",
        name="Stretch thumb",
        family="Playful",
        tags=["motion", "press", "tactile"],
        html='''<label class="toggle-stretch-thumb">
  <input class="toggle-stretch-thumb__input" type="checkbox" checked>
  <span class="toggle-stretch-thumb__track"></span>
  <span class="toggle-stretch-thumb__text">Sound effects</span>
</label>''',
        css=f'''.toggle-stretch-thumb {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-stretch-thumb")}
.toggle-stretch-thumb__track {{ position: relative; flex: none; width: 48px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-stretch-thumb__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 11px; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s, width .15s; }}
.toggle-stretch-thumb:hover .toggle-stretch-thumb__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-stretch-thumb:active .toggle-stretch-thumb__track::after {{ width: 30px; }}
.toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track {{ background: var(--accent, #2f62e8); }}
.toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track::after {{ transform: translateX(20px); }}
.toggle-stretch-thumb:active .toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track::after {{ transform: translateX(12px); }}
.toggle-stretch-thumb__input:focus-visible + .toggle-stretch-thumb__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-stretch-thumb__input:disabled + .toggle-stretch-thumb__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-stretch-thumb__track::after {{ transition: none; }} }}''',
        note="The thumb widens while pressed, like iOS, then snaps to the other side on release. Pure CSS: :active on the label.",
    ),
    dict(
        id="bouncy-thumb",
        name="Bouncy thumb",
        family="Playful",
        tags=["motion", "overshoot", "spring"],
        html='''<label class="toggle-bouncy-thumb">
  <input class="toggle-bouncy-thumb__input" type="checkbox">
  <span class="toggle-bouncy-thumb__track"></span>
  <span class="toggle-bouncy-thumb__text">Confetti on launch</span>
</label>''',
        css=f'''.toggle-bouncy-thumb {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-bouncy-thumb")}
.toggle-bouncy-thumb__track {{ position: relative; flex: none; width: 48px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-bouncy-thumb__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s cubic-bezier(.34, 1.56, .64, 1); }}
.toggle-bouncy-thumb:hover .toggle-bouncy-thumb__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-bouncy-thumb:active .toggle-bouncy-thumb__track::after {{ transform: scale(.92); }}
.toggle-bouncy-thumb__input:checked + .toggle-bouncy-thumb__track {{ background: var(--accent, #2f62e8); }}
.toggle-bouncy-thumb__input:checked + .toggle-bouncy-thumb__track::after {{ transform: translateX(20px); }}
.toggle-bouncy-thumb:active .toggle-bouncy-thumb__input:checked + .toggle-bouncy-thumb__track::after {{ transform: translateX(20px) scale(.92); }}
.toggle-bouncy-thumb__input:focus-visible + .toggle-bouncy-thumb__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-bouncy-thumb__input:disabled + .toggle-bouncy-thumb__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-bouncy-thumb__track::after {{ transition: none; }} }}''',
        note="Same geometry as the pill, but the thumb overshoots and settles (cubic-bezier with a 1.56 peak) in 200ms. Off under reduced motion.",
    ),
    dict(
        id="neon-glow",
        name="Neon glow",
        family="Playful",
        tags=["glow", "dark", "brand"],
        html='''<label class="toggle-neon-glow">
  <input class="toggle-neon-glow__input" type="checkbox" checked>
  <span class="toggle-neon-glow__track"></span>
  <span class="toggle-neon-glow__text">Live preview</span>
</label>''',
        css=f'''.toggle-neon-glow {{ position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-neon-glow")}
.toggle-neon-glow__track {{ position: relative; flex: none; box-sizing: border-box; width: 50px; height: 28px; border: 1px solid #3b4566; border-radius: 14px; background: #0b1020; transition: border-color .2s, box-shadow .2s; }}
.toggle-neon-glow__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #8b93a7; transition: transform .2s, background-color .2s, box-shadow .2s; }}
.toggle-neon-glow:hover .toggle-neon-glow__track {{ border-color: #5a6690; }}
.toggle-neon-glow__input:checked + .toggle-neon-glow__track {{ border-color: #22d3ee; box-shadow: 0 0 10px rgba(34, 211, 238, .45), inset 0 0 8px rgba(34, 211, 238, .25); }}
.toggle-neon-glow__input:checked + .toggle-neon-glow__track::after {{ transform: translateX(22px); background: #67e8f9; box-shadow: 0 0 8px 2px rgba(34, 211, 238, .7); }}
.toggle-neon-glow:hover .toggle-neon-glow__input:checked + .toggle-neon-glow__track {{ box-shadow: 0 0 14px rgba(34, 211, 238, .6), inset 0 0 8px rgba(34, 211, 238, .25); }}
.toggle-neon-glow__input:focus-visible + .toggle-neon-glow__track {{ outline: 2px solid #22d3ee; outline-offset: 2px; }}
.toggle-neon-glow__input:disabled + .toggle-neon-glow__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Always-dark track with a cyan glow when on; its own palette, so it works on either canvas but belongs in dark, media or developer UIs.",
    ),
]
