COMPONENT = dict(
    slug="tooltip",
    name="Tooltips & popovers",
    prefix="tip",
    blurb="Hover and focus hints in dark, light, rich and inline flavours, positioned with pure CSS.",
    families=["Dark", "Light", "Arrow", "Rich", "Placement", "Inline"],
)


def _trigger(base, extra=""):
    """Shared trigger button: 36px, hairline, hover fill, visible focus ring."""
    return (
        f".{base}__trigger {{ height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; "
        f"background: var(--bg, #fff); color: var(--fg, #111318); font: 500 14px/1 inherit; white-space: nowrap; "
        f"cursor: pointer; transition: background-color .15s; {extra}}}\n"
        f".{base}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}\n"
        f".{base}__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}"
    )


def _show(base, part="__bubble", extra=""):
    """Hover, focus-within and the --open preview modifier all reveal the bubble."""
    return (
        f".{base}:hover .{base}{part}, .{base}:focus-within .{base}{part}, .{base}--open .{base}{part} "
        f"{{ opacity: 1; visibility: visible; {extra}}}"
    )


def _note(base):
    return f"Remove {base}--open: the tooltip shows on hover and focus."


HIDDEN = "opacity: 0; visibility: hidden; pointer-events: none; transition: opacity .15s, visibility .15s;"

STYLES = [
    # ------------------------------------------------------------------- Dark
    dict(
        id="dark-compact",
        name="Dark compact",
        family="Dark",
        tags=["dark", "arrow", "above"],
        html='''<span class="tip-dark-compact tip-dark-compact--open">
  <button class="tip-dark-compact__trigger" type="button">Share</button>
  <span class="tip-dark-compact__bubble" role="tooltip">Copy a link anyone can open</span>
</span>''',
        css=f'''.tip-dark-compact {{ position: relative; display: inline-flex; }}
{_trigger("tip-dark-compact")}
.tip-dark-compact__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-dark-compact__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-dark-compact")}''',
        note=_note("tip-dark-compact"),
    ),
    dict(
        id="pill",
        name="Rounded pill",
        family="Dark",
        tags=["dark", "no-arrow", "soft"],
        html='''<span class="tip-pill tip-pill--open">
  <button class="tip-pill__trigger" type="button">Archive</button>
  <span class="tip-pill__bubble" role="tooltip">Hide from the list, keep the data</span>
</span>''',
        css=f'''.tip-pill {{ position: relative; display: inline-flex; }}
{_trigger("tip-pill", "border-radius: 999px; ")}
.tip-pill__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 6px); transform: translateX(-50%); padding: 6px 12px; border-radius: 999px; background: var(--fg, #111318); color: var(--bg, #fff); font: 500 12px/1.4 inherit; white-space: nowrap; box-shadow: 0 2px 8px rgba(0, 0, 0, .18); {HIDDEN} }}
{_show("tip-pill")}''',
        note=_note("tip-pill"),
    ),
    dict(
        id="shortcut",
        name="Shortcut hint",
        family="Dark",
        tags=["dark", "keyboard", "kbd"],
        html='''<span class="tip-shortcut tip-shortcut--open">
  <button class="tip-shortcut__trigger" type="button">Save</button>
  <span class="tip-shortcut__bubble" role="tooltip">Save changes <kbd class="tip-shortcut__key">⌘S</kbd></span>
</span>''',
        css=f'''.tip-shortcut {{ position: relative; display: inline-flex; }}
{_trigger("tip-shortcut")}
.tip-shortcut__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: inline-flex; align-items: center; gap: 8px; padding: 6px 8px 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-shortcut__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.tip-shortcut__key {{ padding: 2px 5px; border-radius: 4px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: 500 11px/1 ui-monospace, SFMono-Regular, Menlo, monospace; }}
{_show("tip-shortcut")}''',
        note=_note("tip-shortcut"),
    ),
    dict(
        id="icon-trigger",
        name="Icon trigger",
        family="Dark",
        tags=["dark", "icon-button", "aria-label"],
        html='''<span class="tip-icon-trigger tip-icon-trigger--open">
  <button class="tip-icon-trigger__trigger" type="button" aria-label="Copy link">
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.5 1.5"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7L12 19"/></svg>
  </button>
  <span class="tip-icon-trigger__bubble" role="tooltip">Copy link</span>
</span>''',
        css=f'''.tip-icon-trigger {{ position: relative; display: inline-flex; }}
.tip-icon-trigger__trigger {{ display: inline-grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }}
.tip-icon-trigger__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}
.tip-icon-trigger__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-icon-trigger__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 500 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-icon-trigger__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-icon-trigger")}''',
        note=_note("tip-icon-trigger") + " The aria-label on the button is the accessible name; the tooltip repeats it for sighted users.",
    ),
    dict(
        id="brutalist",
        name="Brutalist block",
        family="Dark",
        tags=["brutalist", "hard-shadow", "yellow"],
        html='''<span class="tip-brutalist tip-brutalist--open">
  <button class="tip-brutalist__trigger" type="button">Publish</button>
  <span class="tip-brutalist__bubble" role="tooltip">Live right away</span>
</span>''',
        css=f'''.tip-brutalist {{ position: relative; display: inline-flex; }}
.tip-brutalist__trigger {{ height: 36px; padding: 0 14px; border: 2px solid #111; border-radius: 0; background: #fff; color: #111; font: 700 13px/1 inherit; text-transform: uppercase; letter-spacing: .04em; white-space: nowrap; box-shadow: 3px 3px 0 #111; cursor: pointer; transition: transform .1s, box-shadow .1s; }}
.tip-brutalist__trigger:hover {{ transform: translate(1px, 1px); box-shadow: 2px 2px 0 #111; }}
.tip-brutalist__trigger:active {{ transform: translate(3px, 3px); box-shadow: 0 0 0 #111; }}
.tip-brutalist__trigger:focus-visible {{ outline: 2px solid #2f62e8; outline-offset: 2px; }}
.tip-brutalist__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 10px); transform: translateX(-50%); padding: 6px 10px; border: 2px solid #111; background: #ffe14d; color: #111; font: 700 11px/1.4 inherit; text-transform: uppercase; letter-spacing: .04em; white-space: nowrap; box-shadow: 4px 4px 0 #111; {HIDDEN} }}
{_show("tip-brutalist")}''',
        note=_note("tip-brutalist") + " Own palette (black, white, yellow): it does not follow the theme.",
    ),
    # ------------------------------------------------------------------ Light
    dict(
        id="hairline",
        name="Hairline light",
        family="Light",
        tags=["light", "border", "shadow"],
        html='''<span class="tip-hairline tip-hairline--open">
  <button class="tip-hairline__trigger" type="button">Duplicate</button>
  <span class="tip-hairline__bubble" role="tooltip">Creates a copy in this folder</span>
</span>''',
        css=f'''.tip-hairline {{ position: relative; display: inline-flex; }}
{_trigger("tip-hairline")}
.tip-hairline__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 9px); transform: translateX(-50%); padding: 6px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: 400 12px/1.4 inherit; white-space: nowrap; box-shadow: 0 4px 12px -4px rgba(0, 0, 0, .18); {HIDDEN} }}
.tip-hairline__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; width: 8px; height: 8px; margin: -4px 0 0 -4px; background: inherit; border-right: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); transform: rotate(45deg); }}
{_show("tip-hairline")}''',
        note=_note("tip-hairline") + " The arrow is a rotated square that inherits the border, so the outline stays continuous.",
    ),
    dict(
        id="success",
        name="Success tint",
        family="Light",
        tags=["success", "green", "feedback"],
        html='''<span class="tip-success tip-success--open">
  <button class="tip-success__trigger" type="button">Copy</button>
  <span class="tip-success__bubble" role="tooltip"><svg class="tip-success__icon" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7"/></svg>Copied!</span>
</span>''',
        css=f'''.tip-success {{ position: relative; display: inline-flex; }}
{_trigger("tip-success")}
.tip-success__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px 6px 8px; border-radius: 6px; background: #166534; color: #fff; font: 500 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-success__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: #166534; }}
.tip-success__icon {{ flex: none; }}
{_show("tip-success")}''',
        note=_note("tip-success") + " In a product, swap the bubble text to this state after the action succeeds.",
    ),
    dict(
        id="gradient-edge",
        name="Gradient edge",
        family="Light",
        tags=["gradient", "border", "accent"],
        html='''<span class="tip-gradient-edge tip-gradient-edge--open">
  <button class="tip-gradient-edge__trigger" type="button">Upgrade</button>
  <span class="tip-gradient-edge__bubble" role="tooltip">Unlock unlimited seats</span>
</span>''',
        css=f'''.tip-gradient-edge {{ position: relative; display: inline-flex; }}
{_trigger("tip-gradient-edge")}
.tip-gradient-edge__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border: 1px solid transparent; border-radius: 8px; background: linear-gradient(var(--bg, #fff), var(--bg, #fff)) padding-box, linear-gradient(135deg, #2f62e8, #a855f7) border-box; color: var(--fg, #111318); font: 500 12px/1.4 inherit; white-space: nowrap; box-shadow: 0 6px 16px -8px rgba(47, 98, 232, .45); {HIDDEN} }}
{_show("tip-gradient-edge")}''',
        note=_note("tip-gradient-edge") + " Two backgrounds: a flat fill on the padding box and the gradient on the border box.",
    ),
    dict(
        id="glass",
        name="Frosted glass",
        family="Light",
        tags=["glass", "blur", "translucent"],
        html='''<span class="tip-glass tip-glass--open">
  <button class="tip-glass__trigger" type="button">Preview</button>
  <span class="tip-glass__bubble" role="tooltip">Opens in a side panel</span>
</span>''',
        css=f'''.tip-glass {{ position: relative; display: inline-flex; }}
{_trigger("tip-glass")}
.tip-glass__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border: 1px solid color-mix(in srgb, var(--fg, #111318) 14%, transparent); border-radius: 8px; background: color-mix(in srgb, var(--bg, #fff) 72%, transparent); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); color: var(--fg, #111318); font: 500 12px/1.4 inherit; white-space: nowrap; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, .35), inset 0 1px 0 color-mix(in srgb, var(--bg, #fff) 60%, transparent); {HIDDEN} }}
{_show("tip-glass")}''',
        note=_note("tip-glass") + " The blur only shows over content; on a plain canvas it reads as a soft light tooltip.",
    ),
    # ------------------------------------------------------------------ Arrow
    dict(
        id="delayed",
        name="Delayed fade",
        family="Arrow",
        tags=["delay", "fade", "dark"],
        html='''<span class="tip-delayed tip-delayed--open">
  <button class="tip-delayed__trigger" type="button">Filters</button>
  <span class="tip-delayed__bubble" role="tooltip">Narrow the list by owner or date</span>
</span>''',
        css=f'''.tip-delayed {{ position: relative; display: inline-flex; }}
{_trigger("tip-delayed")}
.tip-delayed__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; opacity: 0; visibility: hidden; pointer-events: none; transition: opacity .12s, visibility 0s .12s; }}
.tip-delayed__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-delayed", extra="transition: opacity .12s .15s, visibility 0s .15s; ")}''',
        note=_note("tip-delayed") + " A 150ms show delay stops tooltips flashing as the pointer crosses a toolbar; hiding is immediate.",
    ),
    dict(
        id="scale-in",
        name="Scale from arrow",
        family="Arrow",
        tags=["scale", "origin", "dark"],
        html='''<span class="tip-scale-in tip-scale-in--open">
  <button class="tip-scale-in__trigger" type="button">Pin</button>
  <span class="tip-scale-in__bubble" role="tooltip">Keep this at the top</span>
</span>''',
        css=f'''.tip-scale-in {{ position: relative; display: inline-flex; }}
{_trigger("tip-scale-in")}
.tip-scale-in__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%) scale(.85); transform-origin: 50% calc(100% + 5px); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; opacity: 0; visibility: hidden; pointer-events: none; transition: opacity .15s, visibility .15s, transform .15s cubic-bezier(.2, .8, .2, 1); }}
.tip-scale-in__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-scale-in", extra="transform: translateX(-50%) scale(1); ")}
@media (prefers-reduced-motion: reduce) {{ .tip-scale-in__bubble {{ transform: translateX(-50%); transition: opacity .15s, visibility .15s; }} }}''',
        note=_note("tip-scale-in") + " The origin sits at the arrow tip, so the bubble grows out of the trigger.",
    ),
    dict(
        id="anchored",
        name="Anchored arrow",
        family="Arrow",
        tags=["left-aligned", "offset", "dark"],
        html='''<span class="tip-anchored tip-anchored--open">
  <button class="tip-anchored__trigger" type="button">Export CSV</button>
  <span class="tip-anchored__bubble" role="tooltip">Filtered rows only</span>
</span>''',
        css=f'''.tip-anchored {{ position: relative; display: inline-flex; }}
{_trigger("tip-anchored")}
.tip-anchored__bubble {{ position: absolute; left: 0; bottom: calc(100% + 8px); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-anchored__bubble::after {{ content: ""; position: absolute; top: 100%; left: 14px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-anchored")}''',
        note=_note("tip-anchored") + " Left-aligned with the trigger, for the first item in a toolbar where a centred bubble would clip.",
    ),
    # ------------------------------------------------------------------- Rich
    dict(
        id="rich",
        name="Title and body",
        family="Rich",
        tags=["rich", "two-line", "below"],
        html='''<span class="tip-rich tip-rich--open">
  <button class="tip-rich__trigger" type="button">Auto-assign</button>
  <span class="tip-rich__bubble" role="tooltip"><strong class="tip-rich__title">Round-robin assignment</strong><span class="tip-rich__text">Goes to the least busy agent.</span></span>
</span>''',
        css=f'''.tip-rich {{ position: relative; display: inline-flex; }}
{_trigger("tip-rich")}
.tip-rich__bubble {{ position: absolute; left: 50%; top: calc(100% + 9px); transform: translateX(-50%); display: flex; flex-direction: column; gap: 2px; width: max-content; max-width: 250px; padding: 8px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: 400 12px/1.4 inherit; text-align: left; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, .3); {HIDDEN} }}
.tip-rich__bubble::after {{ content: ""; position: absolute; bottom: 100%; left: 50%; width: 8px; height: 8px; margin: 0 0 -4px -4px; background: inherit; border-left: 1px solid var(--line, #e5e7eb); border-top: 1px solid var(--line, #e5e7eb); transform: rotate(45deg); }}
.tip-rich__title {{ font-weight: 600; }}
.tip-rich__text {{ color: var(--muted, #6b7280); }}
{_show("tip-rich")}''',
        note=_note("tip-rich") + " Title plus one short line, max-width 250px; anything longer belongs in a popover or the docs.",
    ),
    dict(
        id="hover-card",
        name="Hover card",
        family="Rich",
        tags=["avatar", "person", "below"],
        html='''<span class="tip-hover-card tip-hover-card--open">
  <button class="tip-hover-card__trigger" type="button">Priya Natarajan</button>
  <span class="tip-hover-card__bubble" role="tooltip">
    <span class="tip-hover-card__avatar" aria-hidden="true">PN</span>
    <span class="tip-hover-card__meta"><strong class="tip-hover-card__name">Priya Natarajan</strong><span class="tip-hover-card__role">Support lead · Online</span></span>
  </span>
</span>''',
        css=f'''.tip-hover-card {{ position: relative; display: inline-flex; }}
.tip-hover-card__trigger {{ padding: 4px 2px; border: 0; border-radius: 4px; background: none; color: var(--accent, #2f62e8); font: 500 14px/1.2 inherit; text-decoration: underline; text-decoration-color: transparent; text-underline-offset: 3px; white-space: nowrap; cursor: pointer; transition: text-decoration-color .15s; }}
.tip-hover-card__trigger:hover {{ text-decoration-color: currentColor; }}
.tip-hover-card__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-hover-card__bubble {{ position: absolute; left: 50%; top: calc(100% + 8px); transform: translateX(-50%); display: flex; align-items: center; gap: 10px; width: max-content; padding: 8px 12px 8px 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: 400 12px/1.4 inherit; text-align: left; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, .3); {HIDDEN} }}
.tip-hover-card__avatar {{ display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: 600 12px/1 inherit; }}
.tip-hover-card__meta {{ display: flex; flex-direction: column; gap: 1px; }}
.tip-hover-card__name {{ font: 600 13px/1.3 inherit; }}
.tip-hover-card__role {{ color: var(--muted, #6b7280); }}
{_show("tip-hover-card")}''',
        note=_note("tip-hover-card") + " A name as the trigger, the card below it; in a product the card often holds a Message action too.",
    ),
    dict(
        id="popover",
        name="Popover close",
        family="Rich",
        tags=["popover", "header", "dismiss"],
        html='''<span class="tip-popover tip-popover--open">
  <button class="tip-popover__trigger" type="button">Seats: 8 of 10</button>
  <span class="tip-popover__bubble" role="dialog" aria-label="About seats">
    <span class="tip-popover__head"><strong class="tip-popover__title">Seats</strong><button class="tip-popover__close" type="button" aria-label="Close">×</button></span>
    <span class="tip-popover__text">Two seats are still free.</span>
  </span>
</span>''',
        css=f'''.tip-popover {{ position: relative; display: inline-flex; }}
{_trigger("tip-popover")}
.tip-popover__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: flex; flex-direction: column; gap: 2px; width: 220px; padding: 6px 6px 8px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: 400 12px/1.4 inherit; text-align: left; box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .3); opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s; }}
.tip-popover__head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.tip-popover__title {{ font: 600 13px/1.3 inherit; }}
.tip-popover__close {{ display: inline-grid; place-items: center; width: 22px; height: 22px; border: 0; border-radius: 6px; background: none; color: var(--muted, #6b7280); font: 400 18px/1 inherit; cursor: pointer; transition: background-color .15s, color .15s; }}
.tip-popover__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.tip-popover__close:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}
.tip-popover__text {{ color: var(--muted, #6b7280); padding-right: 4px; }}
{_show("tip-popover")}''',
        note=_note("tip-popover") + " Uses role=dialog, not tooltip, because it holds a button; wire the close to remove the open state.",
    ),
    dict(
        id="coachmark",
        name="Coachmark",
        family="Rich",
        tags=["onboarding", "accent", "cta"],
        html='''<span class="tip-coachmark tip-coachmark--open">
  <button class="tip-coachmark__trigger" type="button">Columns</button>
  <span class="tip-coachmark__bubble" role="dialog" aria-label="Tip">
    <span class="tip-coachmark__text">New: drag to reorder columns</span>
    <button class="tip-coachmark__cta" type="button">Got it</button>
  </span>
</span>''',
        css=f'''.tip-coachmark {{ position: relative; display: inline-flex; }}
{_trigger("tip-coachmark")}
.tip-coachmark__bubble {{ position: absolute; left: 50%; top: calc(100% + 10px); transform: translateX(-50%); display: flex; align-items: center; gap: 10px; padding: 8px 8px 8px 12px; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: 500 12px/1.4 inherit; white-space: nowrap; box-shadow: 0 8px 20px -10px rgba(47, 98, 232, .6); opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s; }}
.tip-coachmark__bubble::after {{ content: ""; position: absolute; bottom: 100%; left: 50%; margin-left: -6px; border: 6px solid transparent; border-bottom-color: var(--accent, #2f62e8); }}
.tip-coachmark__cta {{ height: 26px; padding: 0 10px; border: 0; border-radius: 6px; background: var(--on-accent, #fff); color: var(--accent, #2f62e8); font: 600 12px/1 inherit; cursor: pointer; transition: opacity .15s; }}
.tip-coachmark__cta:hover {{ opacity: .9; }}
.tip-coachmark__cta:focus-visible {{ outline: 2px solid var(--on-accent, #fff); outline-offset: 2px; }}
{_show("tip-coachmark")}''',
        note=_note("tip-coachmark") + " Show once per user; the button dismisses it and should record that.",
    ),
    dict(
        id="step-counter",
        name="Step counter",
        family="Rich",
        tags=["progress", "steps", "dark"],
        html='''<span class="tip-step-counter tip-step-counter--open">
  <button class="tip-step-counter__trigger" type="button">Next</button>
  <span class="tip-step-counter__bubble" role="tooltip"><span class="tip-step-counter__count">3 of 5</span>Invite your team</span>
</span>''',
        css=f'''.tip-step-counter {{ position: relative; display: inline-flex; }}
{_trigger("tip-step-counter")}
.tip-step-counter__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: inline-flex; align-items: center; gap: 8px; padding: 5px 10px 5px 5px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-step-counter__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.tip-step-counter__count {{ padding: 3px 6px; border-radius: 4px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: 600 11px/1 inherit; font-variant-numeric: tabular-nums; }}
{_show("tip-step-counter")}''',
        note=_note("tip-step-counter") + " For guided tours: the count tells people how much is left before they commit.",
    ),
    # -------------------------------------------------------------- Placement
    dict(
        id="below",
        name="Below arrow",
        family="Placement",
        tags=["below", "dark", "arrow"],
        html='''<span class="tip-below tip-below--open">
  <button class="tip-below__trigger" type="button">Settings</button>
  <span class="tip-below__bubble" role="tooltip">Workspace, billing and members</span>
</span>''',
        css=f'''.tip-below {{ position: relative; display: inline-flex; }}
{_trigger("tip-below")}
.tip-below__bubble {{ position: absolute; left: 50%; top: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-below__bubble::after {{ content: ""; position: absolute; bottom: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-bottom-color: var(--fg, #111318); }}
{_show("tip-below")}''',
        note=_note("tip-below") + " Use below for triggers in a top bar, where an upward bubble would leave the viewport.",
    ),
    dict(
        id="side",
        name="Right side",
        family="Placement",
        tags=["right", "sidebar", "arrow"],
        html='''<span class="tip-side tip-side--open">
  <button class="tip-side__trigger" type="button" aria-label="Inbox">
    <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 13l2.5-8h13L21 13v6H3z"/><path d="M3 13h5l1.5 3h5L16 13h5"/></svg>
  </button>
  <span class="tip-side__bubble" role="tooltip">Inbox (12)</span>
</span>''',
        css=f'''.tip-side {{ position: relative; display: inline-flex; }}
.tip-side__trigger {{ display: inline-grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }}
.tip-side__trigger:hover {{ background: var(--line, #e5e7eb); }}
.tip-side__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-side__bubble {{ position: absolute; left: calc(100% + 10px); top: 50%; transform: translateY(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 500 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-side__bubble::after {{ content: ""; position: absolute; right: 100%; top: 50%; margin-top: -5px; border: 5px solid transparent; border-right-color: var(--fg, #111318); }}
{_show("tip-side")}''',
        note=_note("tip-side") + " The collapsed-sidebar pattern: icon buttons get their label to the right.",
    ),
    # ----------------------------------------------------------------- Inline
    dict(
        id="definition",
        name="Inline definition",
        family="Inline",
        tags=["inline", "term", "dotted"],
        html='''<p class="tip-definition">Fees use <span class="tip-definition__term tip-definition--open"><button class="tip-definition__trigger" type="button">proration</button><span class="tip-definition__bubble" role="tooltip">Only the days left in the cycle</span></span> mid-cycle.</p>''',
        css=f'''.tip-definition {{ margin: 0; font: 400 14px/1.5 inherit; color: var(--fg, #111318); }}
.tip-definition__term {{ position: relative; display: inline-block; }}
.tip-definition__trigger {{ padding: 0; border: 0; border-radius: 2px; background: none; color: inherit; font: inherit; text-decoration: underline dotted; text-decoration-color: var(--accent, #2f62e8); text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: help; transition: text-decoration-color .15s; }}
.tip-definition__trigger:hover {{ text-decoration-style: solid; }}
.tip-definition__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-definition__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: 400 12px/1.4 inherit; white-space: nowrap; {HIDDEN} }}
.tip-definition__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.tip-definition__term:hover .tip-definition__bubble, .tip-definition__term:focus-within .tip-definition__bubble, .tip-definition--open .tip-definition__bubble {{ opacity: 1; visibility: visible; }}''',
        note=_note("tip-definition") + " The term is a button, not an abbr, so keyboard users can reach it.",
    ),
]
