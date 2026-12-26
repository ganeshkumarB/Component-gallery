"""Dialogs & modals, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_modal_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_modal_model", _P(__file__).with_name("_modal_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="modal",
    name='Dialogs & modals',
    short='Dialogs',
    prefix="modal",
    blurb='Dialogs covered end to end on the native <dialog>: seven looks, neutral or destructive, three sizes, a confirm field, working and failed states, and the edge cases real products hit.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
PATHS = dict(
    x='<path d="M18 6 6 18M6 6l12 12"/>',
    check='<path d="M20 6 9 17l-5-5"/>',
    warn='<path d="m10.3 3.9-8.5 14.2A2 2 0 0 0 3.5 21h17a2 2 0 0 0 1.7-2.9L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
    copy='<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    arrow='<path d="M5 12h14M13 6l6 6-6 6"/>',
    lock='<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
)

def ico(name, size=16):
    return SVG.format(s=size, p=PATHS[name])

def footer_css(sid, radius=8, primary="var(--fg, #111318)", primary_hover="var(--fg-hover, #2a2d36)", on_primary="var(--bg, #fff)"):
    """Secondary + primary footer buttons with hover, active and the focus ring."""
    b = f".modal-{sid}__btn"
    return f'''{b} {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: {radius}px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }}
{b}:hover {{ background: var(--bg-2, #f4f5f7); }}
{b}:active {{ background: var(--line, #e5e7eb); }}
{b}--primary {{ border-color: transparent; background: {primary}; color: {on_primary}; }}
{b}--primary:hover, {b}--primary:active {{ background: {primary_hover}; }}
{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}'''

def close_css(sid):
    b = f".modal-{sid}__close"
    return f'''{b} {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; margin: -4px -6px 0 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}
{b}:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}'''

def field_css(sid):
    b = f".modal-{sid}"
    return f'''{b}__field {{ display: block; }}
{b}__label {{ display: block; margin-bottom: 6px; font-size: 13px; font-weight: 500; line-height: 16px; color: var(--fg, #111318); }}
{b}__input {{ box-sizing: border-box; width: 100%; height: 36px; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s, box-shadow .15s; }}
{b}__input::placeholder {{ color: var(--muted, #666e7b); }}
{b}__input:hover {{ border-color: var(--fg, #111318); }}
{b}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-color: transparent; }}'''
SHADOW = "box-shadow: 0 20px 48px -16px rgba(16, 24, 40, .32), 0 0 0 1px var(--line, #e5e7eb);"


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "modal"],
         html=(MODEL.render(L, {}, L["id"]) if "uid" in MODEL.render.__code__.co_varnames else MODEL.render(L, {})), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="consent-choice",
        name="Consent choice",
        family="Pattern",
        tags=["cookies", "privacy", "two-actions"],
        wide=True,
        html='''<dialog class="modal-consent-choice" aria-label="Cookie preferences"><form class="modal-consent-choice__form" method="dialog">
  <h2 class="modal-consent-choice__title">Cookies on this site</h2>
  <p class="modal-consent-choice__text">We use necessary cookies to keep you signed in. Analytics cookies are optional and help us see which pages are useful.</p>
  <div class="modal-consent-choice__footer">
    <button class="modal-consent-choice__btn" type="submit" value="necessary">Only necessary</button>
    <button class="modal-consent-choice__btn modal-consent-choice__btn--primary" type="submit" value="all">Accept all</button>
  </div>
</form></dialog>''',
        css=f'''.modal-consent-choice__form {{ display: contents; }}
.modal-consent-choice {{ box-sizing: border-box; width: 400px; max-width: 100%; padding: 18px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 12px 32px -12px rgba(16, 24, 40, .25); }}
.modal-consent-choice__title {{ margin: 0 0 4px; font-size: 15px; font-weight: 600; line-height: 20px; }}
.modal-consent-choice__text {{ margin: 0 0 14px; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }}
.modal-consent-choice__footer {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
{footer_css("consent-choice", radius=10)}''',
        note="Both choices have the same size and weight class except fill; refusing is one click, not buried behind a link. That is the line between consent and a dark pattern.",
    ),
    dict(
        id="share-link",
        name="Share link",
        family="Pattern",
        tags=["share", "copy", "readonly"],
        wide=True,
        html=f'''<dialog class="modal-share-link" aria-label="Share Roadmap 2026"><form class="modal-share-link__form" method="dialog">
  <div class="modal-share-link__head"><h2 class="modal-share-link__title">Share “Roadmap 2026”</h2><button class="modal-share-link__close" type="submit" value="close" aria-label="Close">{ico("x", 16)}</button></div>
  <p class="modal-share-link__text">Anyone with the link can view. Editing stays with the 6 members.</p>
  <div class="modal-share-link__row">
    <label class="modal-share-link__field"><span class="modal-share-link__label">Link</span><input class="modal-share-link__input" type="text" value="example.app/s/8f2k1qz" readonly></label>
    <button class="modal-share-link__btn modal-share-link__btn--primary" type="button">{ico("copy", 14)}Copy</button>
  </div>
  <p class="modal-share-link__meta">Link expires in 7 days.</p>
</form></dialog>''',
        css=f'''.modal-share-link__form {{ display: contents; }}
.modal-share-link {{ box-sizing: border-box; width: 400px; max-width: 100%; padding: 18px 20px 16px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-share-link__head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }}
.modal-share-link__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
{close_css("share-link")}
.modal-share-link__text {{ margin: 0 0 12px; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }}
.modal-share-link__row {{ display: flex; align-items: flex-end; gap: 8px; }}
{field_css("share-link")}
.modal-share-link__field {{ flex: 1; min-width: 0; }}
.modal-share-link__input {{ background: var(--bg-2, #f4f5f7); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }}
.modal-share-link__meta {{ margin: 10px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }}
{footer_css("share-link", primary="var(--accent, #2f62e8)", primary_hover="color-mix(in srgb, var(--accent, #2f62e8) 85%, #000)", on_primary="var(--on-accent, #fff)")}''',
        note="The link is a real read-only input so keyboard users can select it even if Copy fails. Swap the button label to “Copied” for two seconds after the click.",
    ),
    dict(
        id="wizard-step",
        name="Wizard step",
        family="Pattern",
        tags=["stepper", "multi-step", "progress"],
        wide=True,
        html='''<dialog class="modal-wizard-step" aria-label="Set up workspace, step 2 of 3">
  <p class="modal-wizard-step__kicker">Step 2 of 3</p>
  <div class="modal-wizard-step__track" aria-hidden="true"><span class="modal-wizard-step__seg modal-wizard-step__seg--done"></span><span class="modal-wizard-step__seg modal-wizard-step__seg--done"></span><span class="modal-wizard-step__seg"></span></div>
  <h2 class="modal-wizard-step__title">Choose a plan</h2>
  <p class="modal-wizard-step__text">Start on Team for 14 days free. You can switch plans any time from Billing.</p>
  <div class="modal-wizard-step__footer">
    <button class="modal-wizard-step__btn" type="button">Back</button>
    <button class="modal-wizard-step__btn modal-wizard-step__btn--primary" type="button">Next</button>
  </div>
</dialog>''',
        css=f'''.modal-wizard-step {{ box-sizing: border-box; width: 400px; max-width: 100%; padding: 18px 20px 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-wizard-step__kicker {{ margin: 0 0 8px; font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #666e7b); }}
.modal-wizard-step__track {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; margin-bottom: 16px; }}
.modal-wizard-step__seg {{ height: 4px; border-radius: 2px; background: var(--line, #e5e7eb); }}
.modal-wizard-step__seg--done {{ background: var(--accent, #2f62e8); }}
.modal-wizard-step__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-wizard-step__text {{ margin: 0 0 18px; font-size: 14px; line-height: 20px; color: var(--muted, #666e7b); }}
.modal-wizard-step__footer {{ display: flex; justify-content: space-between; gap: 8px; }}
{footer_css("wizard-step")}''',
        note="Back is pushed to the far left so it never gets hit by a hand aiming for Next. The step count is in the text and in the dialog label, the bar is decoration.",
    ),
    dict(
        id="bottom-sheet",
        name="Bottom sheet",
        family="Pattern",
        tags=["mobile", "handle", "options"],
        wide=True,
        html=f'''<div class="modal-bottom-sheet">
  <dialog class="modal-bottom-sheet__panel" aria-label="Sort by"><form class="modal-bottom-sheet__form" method="dialog">
    <span class="modal-bottom-sheet__handle" aria-hidden="true"></span>
    <h2 class="modal-bottom-sheet__title">Sort by</h2>
    <button class="modal-bottom-sheet__option" type="submit" value="edited" aria-pressed="true">Last edited{ico("check", 16)}</button>
    <button class="modal-bottom-sheet__option" type="submit" value="created" aria-pressed="false">Date created</button>
    <button class="modal-bottom-sheet__option" type="submit" value="name" aria-pressed="false">Name</button>
  </form></dialog>
</div>''',
        css='''.modal-bottom-sheet__form { display: contents; }
.modal-bottom-sheet { box-sizing: border-box; width: 400px; max-width: 100%; padding: 32px 10px 0; border-radius: 16px; background: rgba(16, 24, 40, .45); }
.modal-bottom-sheet__panel { box-sizing: border-box; padding: 8px 8px 12px; border-radius: 16px 16px 0 0; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 -8px 24px -12px rgba(16, 24, 40, .4); }
.modal-bottom-sheet__handle { display: block; width: 36px; height: 4px; margin: 0 auto 10px; border-radius: 2px; background: var(--line, #e5e7eb); }
.modal-bottom-sheet__title { margin: 0 12px 6px; font-size: 13px; font-weight: 600; line-height: 16px; color: var(--muted, #666e7b); }
.modal-bottom-sheet__option { display: flex; align-items: center; justify-content: space-between; width: 100%; min-height: 44px; padding: 0 12px; border: 0; border-radius: 10px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 15px; text-align: left; cursor: pointer; transition: background-color .15s; }
.modal-bottom-sheet__option:hover { background: var(--bg-2, #f4f5f7); }
.modal-bottom-sheet__option:active { background: var(--line, #e5e7eb); }
.modal-bottom-sheet__option[aria-pressed="true"] { font-weight: 600; color: var(--accent, #2f62e8); }
.modal-bottom-sheet__option[aria-pressed="true"]:active { color: color-mix(in srgb, var(--accent, #2f62e8) 72%, var(--fg, #111318)); }
.modal-bottom-sheet__option:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The outer box stands in for the scrim and shows the sheet docked to the bottom edge. Options are 44px tall for thumbs; the chosen one carries aria-pressed.",
    ),
    dict(
        id="side-drawer",
        name="Side drawer",
        family="Pattern",
        tags=["panel", "filters", "right"],
        wide=True,
        html=f'''<div class="modal-side-drawer">
  <dialog class="modal-side-drawer__panel" aria-label="Filters"><form class="modal-side-drawer__form" method="dialog">
    <div class="modal-side-drawer__head"><h2 class="modal-side-drawer__title">Filters</h2><button class="modal-side-drawer__close" type="submit" value="close" aria-label="Close">{ico("x", 16)}</button></div>
    <dl class="modal-side-drawer__list">
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Status</dt><dd class="modal-side-drawer__val">Open, In review</dd></div>
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Assignee</dt><dd class="modal-side-drawer__val">Anyone</dd></div>
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Updated</dt><dd class="modal-side-drawer__val">Last 7 days</dd></div>
    </dl>
    <button class="modal-side-drawer__apply" type="submit" value="apply">Show 128 results</button>
  </form></dialog>
</div>''',
        css='''.modal-side-drawer__form { display: contents; }
.modal-side-drawer { box-sizing: border-box; display: flex; justify-content: flex-end; width: 400px; max-width: 100%; padding: 10px 0 10px 110px; border-radius: 14px; background: rgba(16, 24, 40, .45); }
.modal-side-drawer__panel { box-sizing: border-box; display: flex; flex-direction: column; width: 100%; padding: 14px 16px 16px; border-radius: 12px 0 0 12px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: -8px 0 24px -12px rgba(16, 24, 40, .4); }
.modal-side-drawer__head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 10px; border-bottom: 1px solid var(--line, #e5e7eb); }
.modal-side-drawer__title { margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; }
.modal-side-drawer__close { display: grid; place-items: center; width: 28px; height: 28px; margin-right: -6px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }
.modal-side-drawer__close:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.modal-side-drawer__list { margin: 0 0 14px; }
.modal-side-drawer__row { display: flex; justify-content: space-between; gap: 12px; padding: 9px 0; border-bottom: 1px solid var(--line, #e5e7eb); font-size: 13px; line-height: 18px; }
.modal-side-drawer__key { color: var(--muted, #666e7b); }
.modal-side-drawer__val { margin: 0; font-weight: 500; }
.modal-side-drawer__apply { height: 36px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.modal-side-drawer__apply:hover { background: var(--fg-hover, #2a2d36); }
.modal-side-drawer__close:focus-visible, .modal-side-drawer__apply:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The panel hugs the right edge of the scrim box, which is how it reads at full height in a product. The apply button states the result count so the user knows what they will get.",
    ),
    dict(
        id="loading-wait",
        name="Loading wait",
        family="Pattern",
        tags=["progress", "spinner", "busy"],
        wide=True,
        html='''<dialog class="modal-loading-wait" aria-label="Exporting rows" aria-busy="true"><form class="modal-loading-wait__form" method="dialog">
  <span class="modal-loading-wait__spinner" aria-hidden="true"></span>
  <div class="modal-loading-wait__body">
    <h2 class="modal-loading-wait__title">Exporting 1,284 rows…</h2>
    <p class="modal-loading-wait__text">Usually under a minute. You can keep working; we’ll notify you.</p>
  </div>
  <button class="modal-loading-wait__btn" type="submit" value="cancel">Cancel</button>
</form></dialog>''',
        css=f'''.modal-loading-wait__form {{ display: contents; }}
.modal-loading-wait {{ box-sizing: border-box; display: flex; align-items: center; gap: 14px; width: 400px; max-width: 100%; padding: 16px 16px 16px 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-loading-wait__spinner {{ flex: none; width: 24px; height: 24px; border: 3px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: modal-loading-wait-spin .8s linear infinite; }}
@keyframes modal-loading-wait-spin {{ to {{ transform: rotate(360deg); }} }}
.modal-loading-wait__body {{ flex: 1; min-width: 0; }}
.modal-loading-wait__title {{ margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }}
.modal-loading-wait__text {{ margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }}
{footer_css("loading-wait")}
@media (prefers-reduced-motion: reduce) {{ .modal-loading-wait__spinner {{ animation: none; }} }}''',
        note="Cancel is the only control, so it is also the focus target. With reduced motion the ring stays still but the accent arc still signals activity.",
    ),
    dict(
        id="text-only",
        name="Text only",
        family="Pattern",
        tags=["plain", "discard", "ghost"],
        hero=True,
        html='''<dialog class="modal-text-only" aria-label="Discard unsaved changes"><form class="modal-text-only__form" method="dialog">
  <p class="modal-text-only__text">Discard unsaved changes to this page?</p>
  <div class="modal-text-only__footer">
    <button class="modal-text-only__btn" type="submit" value="keep">Keep editing</button>
    <button class="modal-text-only__btn modal-text-only__btn--danger" type="submit" value="discard">Discard</button>
  </div>
</form></dialog>''',
        css='''.modal-text-only__form { display: contents; }
.modal-text-only { box-sizing: border-box; width: 252px; padding: 16px 16px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 8px 24px -10px rgba(16, 24, 40, .25); }
.modal-text-only__text { margin: 0 0 10px; font-size: 14px; font-weight: 500; line-height: 20px; }
.modal-text-only__footer { display: flex; justify-content: flex-end; gap: 4px; margin-right: -8px; }
.modal-text-only__btn { height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.modal-text-only__btn:hover { background: var(--bg-2, #f4f5f7); }
.modal-text-only__btn:active { background: var(--line, #e5e7eb); }
.modal-text-only__btn--danger { color: color-mix(in srgb, #dc2626 75%, var(--fg, #111318)); }
.modal-text-only__btn--danger:active { color: color-mix(in srgb, var(--danger, #b42318) 72%, var(--fg, #111318)); }
.modal-text-only__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="No heading, no fills: the question is the whole dialog. The danger red is mixed toward --fg so it darkens on light and lightens on dark, keeping 4.5:1 either way.",
    ),
    dict(
        id="image-band",
        name="Image band",
        family="Pattern",
        tags=["gradient", "upgrade", "header"],
        wide=True,
        html=f'''<dialog class="modal-image-band" aria-label="Welcome to Team"><form class="modal-image-band__form" method="dialog">
  <div class="modal-image-band__band"><h2 class="modal-image-band__title">You’re on Team</h2></div>
  <div class="modal-image-band__body">
    <p class="modal-image-band__text">Your workspace now has unlimited projects, 90-day version history and shared libraries.</p>
    <div class="modal-image-band__footer">
      <button class="modal-image-band__btn" type="submit" value="later">Later</button>
      <button class="modal-image-band__btn modal-image-band__btn--primary" type="submit" value="explore">Explore features{ico("arrow", 14)}</button>
    </div>
  </div>
</form></dialog>''',
        css=f'''.modal-image-band__form {{ display: contents; }}
.modal-image-band {{ box-sizing: border-box; width: 360px; max-width: 100%; border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; {SHADOW} }}
.modal-image-band__band {{ display: flex; align-items: flex-end; height: 84px; padding: 16px 20px; background: linear-gradient(135deg, #1e3a8a 0%, #4338ca 55%, #6d28d9 100%); }}
.modal-image-band__title {{ margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; color: #fff; }}
.modal-image-band__body {{ padding: 16px 20px 20px; }}
.modal-image-band__text {{ margin: 0 0 16px; font-size: 14px; line-height: 20px; color: var(--muted, #666e7b); }}
.modal-image-band__footer {{ display: flex; justify-content: flex-end; gap: 8px; }}
{footer_css("image-band", radius=10, primary="#4338ca", primary_hover="#3730a3", on_primary="#fff")}''',
        note="The band is a CSS gradient standing in for artwork; replace it with an image and keep the title on a darkened bottom edge. The primary picks up the band’s mid-tone.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("modal"):
    STYLES = list(STYLES) + _creative.CREATIVE["modal"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
