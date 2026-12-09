"""Dialogs & modals: twenty dialog panels drawn in place, statically open. Each root carries
role="dialog" aria-modal="true" and an aria-label (no ids, so twenty copies can share one page).
Backdrops are suggested with a soft shadow or a tinted padding box inside the specimen; nothing is fixed."""

COMPONENT = dict(
    slug="modal",
    name="Dialogs & modals",
    short="Dialogs",
    prefix="modal",
    blurb="Confirmations, forms, sheets and alerts with a focusable footer and no JavaScript.",
    families=["Confirm", "Form", "Sheet", "Alert", "Minimal", "Rich"],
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
    return f'''{b} {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; margin: -4px -6px 0 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }}
{b}:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}'''


def field_css(sid):
    b = f".modal-{sid}"
    return f'''{b}__field {{ display: block; }}
{b}__label {{ display: block; margin-bottom: 6px; font-size: 13px; font-weight: 500; line-height: 16px; color: var(--fg, #111318); }}
{b}__input {{ box-sizing: border-box; width: 100%; height: 36px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s, box-shadow .15s; }}
{b}__input::placeholder {{ color: var(--muted, #6b7280); }}
{b}__input:hover {{ border-color: var(--muted, #6b7280); }}
{b}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-color: transparent; }}'''


SHADOW = "box-shadow: 0 20px 48px -16px rgba(16, 24, 40, .32), 0 0 0 1px var(--line, #e5e7eb);"

STYLES = [
    # ---------------------------------------------------------------- Confirm
    dict(
        id="delete-confirm",
        name="Delete confirm",
        family="Confirm",
        tags=["destructive", "red", "default"],
        wide=True,
        html='''<div class="modal-delete-confirm" role="dialog" aria-modal="true" aria-label="Delete project">
  <h2 class="modal-delete-confirm__title">Delete “Billing redesign”?</h2>
  <p class="modal-delete-confirm__text">This removes the project and its 42 files for everyone on the team. This can’t be undone.</p>
  <div class="modal-delete-confirm__footer">
    <button class="modal-delete-confirm__btn" type="button">Cancel</button>
    <button class="modal-delete-confirm__btn modal-delete-confirm__btn--primary" type="button">Delete project</button>
  </div>
</div>''',
        css=f'''.modal-delete-confirm {{ box-sizing: border-box; width: 360px; padding: 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-delete-confirm__title {{ margin: 0 0 6px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-delete-confirm__text {{ margin: 0 0 18px; font-size: 14px; line-height: 20px; color: var(--muted, #6b7280); }}
.modal-delete-confirm__footer {{ display: flex; justify-content: flex-end; gap: 8px; }}
{footer_css("delete-confirm", primary="#b91c1c", primary_hover="#991b1b", on_primary="#fff")}''',
        note="Cancel sits left of the destructive action and the title names the object, so a mis-click is caught before it happens. Red is reserved for this button alone.",
    ),
    dict(
        id="icon-medallion",
        name="Icon medallion",
        family="Confirm",
        tags=["warning", "icon", "side-by-side"],
        wide=True,
        html=f'''<div class="modal-icon-medallion" role="dialog" aria-modal="true" aria-label="Unpublish page">
  <span class="modal-icon-medallion__medallion">{ico("warn", 20)}</span>
  <div class="modal-icon-medallion__body">
    <h2 class="modal-icon-medallion__title">Unpublish this page?</h2>
    <p class="modal-icon-medallion__text">Visitors will see a 404 until you publish again. Existing links keep working after that.</p>
    <div class="modal-icon-medallion__footer">
      <button class="modal-icon-medallion__btn" type="button">Cancel</button>
      <button class="modal-icon-medallion__btn modal-icon-medallion__btn--primary" type="button">Unpublish</button>
    </div>
  </div>
</div>''',
        css=f'''.modal-icon-medallion {{ box-sizing: border-box; display: flex; gap: 14px; width: 400px; padding: 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-icon-medallion__medallion {{ display: grid; flex: none; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: #fef3c7; color: #b45309; }}
.modal-icon-medallion__body {{ flex: 1; min-width: 0; }}
.modal-icon-medallion__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-icon-medallion__text {{ margin: 0 0 16px; font-size: 14px; line-height: 20px; color: var(--muted, #6b7280); }}
.modal-icon-medallion__footer {{ display: flex; justify-content: flex-end; gap: 8px; }}
{footer_css("icon-medallion")}''',
        note="The medallion carries the tone (amber = reversible warning) so the title can stay plain. The pair amber-on-cream is hard-coded and holds 4.5:1 on both canvases.",
    ),
    dict(
        id="type-to-confirm",
        name="Type to confirm",
        family="Confirm",
        tags=["destructive", "input", "danger"],
        wide=True,
        html='''<div class="modal-type-to-confirm" role="dialog" aria-modal="true" aria-label="Delete workspace">
  <h2 class="modal-type-to-confirm__title">Delete workspace</h2>
  <p class="modal-type-to-confirm__text">All 12 projects, members and billing history will be removed. Type <strong class="modal-type-to-confirm__name">acme-finance</strong> to confirm.</p>
  <label class="modal-type-to-confirm__field"><span class="modal-type-to-confirm__label">Workspace name</span><input class="modal-type-to-confirm__input" type="text" placeholder="acme-finance" autocomplete="off"></label>
  <div class="modal-type-to-confirm__footer">
    <button class="modal-type-to-confirm__btn" type="button">Cancel</button>
    <button class="modal-type-to-confirm__btn modal-type-to-confirm__btn--primary" type="button">Delete workspace</button>
  </div>
</div>''',
        css=f'''.modal-type-to-confirm {{ box-sizing: border-box; width: 380px; padding: 20px; border-top: 3px solid #b91c1c; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-type-to-confirm__title {{ margin: 0 0 6px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-type-to-confirm__text {{ margin: 0 0 14px; font-size: 14px; line-height: 20px; color: var(--muted, #6b7280); }}
.modal-type-to-confirm__name {{ padding: 1px 5px; border-radius: 4px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; font-weight: 500; }}
{field_css("type-to-confirm")}
.modal-type-to-confirm__footer {{ display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }}
{footer_css("type-to-confirm", primary="#b91c1c", primary_hover="#991b1b", on_primary="#fff")}''',
        note="In production, keep the delete button disabled until the typed value matches; the specimen shows it enabled so the hover and focus states can be seen.",
    ),
    dict(
        id="consent-choice",
        name="Consent choice",
        family="Confirm",
        tags=["cookies", "privacy", "two-actions"],
        wide=True,
        html='''<div class="modal-consent-choice" role="dialog" aria-modal="true" aria-label="Cookie preferences">
  <h2 class="modal-consent-choice__title">Cookies on this site</h2>
  <p class="modal-consent-choice__text">We use necessary cookies to keep you signed in. Analytics cookies are optional and help us see which pages are useful.</p>
  <div class="modal-consent-choice__footer">
    <button class="modal-consent-choice__btn" type="button">Only necessary</button>
    <button class="modal-consent-choice__btn modal-consent-choice__btn--primary" type="button">Accept all</button>
  </div>
</div>''',
        css=f'''.modal-consent-choice {{ box-sizing: border-box; width: 400px; padding: 18px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 12px 32px -12px rgba(16, 24, 40, .25); }}
.modal-consent-choice__title {{ margin: 0 0 4px; font-size: 15px; font-weight: 600; line-height: 20px; }}
.modal-consent-choice__text {{ margin: 0 0 14px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
.modal-consent-choice__footer {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
{footer_css("consent-choice", radius=10)}''',
        note="Both choices have the same size and weight class except fill; refusing is one click, not buried behind a link. That is the line between consent and a dark pattern.",
    ),
    # ---------------------------------------------------------------- Form
    dict(
        id="single-field",
        name="Single field",
        family="Form",
        tags=["input", "invite", "simple"],
        wide=True,
        html='''<div class="modal-single-field" role="dialog" aria-modal="true" aria-label="Invite a teammate">
  <h2 class="modal-single-field__title">Invite a teammate</h2>
  <p class="modal-single-field__text">They get editor access to this workspace.</p>
  <label class="modal-single-field__field"><span class="modal-single-field__label">Email address</span><input class="modal-single-field__input" type="email" placeholder="name@company.com"></label>
  <div class="modal-single-field__footer">
    <button class="modal-single-field__btn" type="button">Cancel</button>
    <button class="modal-single-field__btn modal-single-field__btn--primary" type="button">Send invite</button>
  </div>
</div>''',
        css=f'''.modal-single-field {{ box-sizing: border-box; width: 360px; padding: 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-single-field__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-single-field__text {{ margin: 0 0 14px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
{field_css("single-field")}
.modal-single-field__footer {{ display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }}
{footer_css("single-field", primary="var(--accent, #2f62e8)", primary_hover="color-mix(in srgb, var(--accent, #2f62e8) 85%, #000)", on_primary="var(--on-accent, #fff)")}''',
        note="One field, one job. The input is wrapped in its label so no ids are needed; the primary uses the accent because the action creates, not destroys.",
    ),
    dict(
        id="two-field",
        name="Two field",
        family="Form",
        tags=["input", "create", "grid"],
        wide=True,
        html='''<div class="modal-two-field" role="dialog" aria-modal="true" aria-label="New environment">
  <h2 class="modal-two-field__title">New environment</h2>
  <div class="modal-two-field__grid">
    <label class="modal-two-field__field"><span class="modal-two-field__label">Name</span><input class="modal-two-field__input" type="text" placeholder="staging"></label>
    <label class="modal-two-field__field"><span class="modal-two-field__label">Region</span><input class="modal-two-field__input" type="text" placeholder="eu-west-1"></label>
  </div>
  <p class="modal-two-field__hint">Regions can’t be changed after the environment is created.</p>
  <div class="modal-two-field__footer">
    <button class="modal-two-field__btn" type="button">Cancel</button>
    <button class="modal-two-field__btn modal-two-field__btn--primary" type="button">Create environment</button>
  </div>
</div>''',
        css=f'''.modal-two-field {{ box-sizing: border-box; width: 400px; padding: 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-two-field__title {{ margin: 0 0 14px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-two-field__grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
{field_css("two-field")}
.modal-two-field__hint {{ margin: 10px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }}
.modal-two-field__footer {{ display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }}
{footer_css("two-field")}''',
        note="Two short fields share a row; anything longer than a name goes on its own line. The irreversible fact (region) is stated before the button, not in an error after.",
    ),
    dict(
        id="rename-inline",
        name="Rename inline",
        family="Form",
        tags=["compact", "rename", "small"],
        wide=True,
        html='''<div class="modal-rename-inline" role="dialog" aria-modal="true" aria-label="Rename file">
  <label class="modal-rename-inline__field"><span class="modal-rename-inline__label">Rename file</span><input class="modal-rename-inline__input" type="text" value="Q3-report-final.pdf"></label>
  <div class="modal-rename-inline__footer">
    <button class="modal-rename-inline__btn" type="button">Cancel</button>
    <button class="modal-rename-inline__btn modal-rename-inline__btn--primary" type="button">Rename</button>
  </div>
</div>''',
        css=f'''.modal-rename-inline {{ box-sizing: border-box; width: 300px; padding: 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 8px 24px -8px rgba(16, 24, 40, .25); }}
{field_css("rename-inline")}
.modal-rename-inline__footer {{ display: flex; justify-content: flex-end; gap: 6px; margin-top: 12px; }}
{footer_css("rename-inline", radius=6)}
.modal-rename-inline__btn {{ height: 32px; padding: 0 12px; font-size: 13px; }}''',
        note="A popover-sized dialog for a one-field edit: the label doubles as the title, buttons shrink to 32px. Anchor it to the thing being renamed instead of centring it.",
    ),
    dict(
        id="share-link",
        name="Share link",
        family="Form",
        tags=["share", "copy", "readonly"],
        wide=True,
        html=f'''<div class="modal-share-link" role="dialog" aria-modal="true" aria-label="Share Roadmap 2026">
  <div class="modal-share-link__head"><h2 class="modal-share-link__title">Share “Roadmap 2026”</h2><button class="modal-share-link__close" type="button" aria-label="Close">{ico("x", 16)}</button></div>
  <p class="modal-share-link__text">Anyone with the link can view. Editing stays with the 6 members.</p>
  <div class="modal-share-link__row">
    <label class="modal-share-link__field"><span class="modal-share-link__label">Link</span><input class="modal-share-link__input" type="text" value="example.app/s/8f2k1qz" readonly></label>
    <button class="modal-share-link__btn modal-share-link__btn--primary" type="button">{ico("copy", 14)}Copy</button>
  </div>
  <p class="modal-share-link__meta">Link expires in 7 days.</p>
</div>''',
        css=f'''.modal-share-link {{ box-sizing: border-box; width: 400px; padding: 18px 20px 16px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-share-link__head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }}
.modal-share-link__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
{close_css("share-link")}
.modal-share-link__text {{ margin: 0 0 12px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
.modal-share-link__row {{ display: flex; align-items: flex-end; gap: 8px; }}
{field_css("share-link")}
.modal-share-link__field {{ flex: 1; min-width: 0; }}
.modal-share-link__input {{ background: var(--bg-2, #f4f5f7); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }}
.modal-share-link__meta {{ margin: 10px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }}
{footer_css("share-link", primary="var(--accent, #2f62e8)", primary_hover="color-mix(in srgb, var(--accent, #2f62e8) 85%, #000)", on_primary="var(--on-accent, #fff)")}''',
        note="The link is a real read-only input so keyboard users can select it even if Copy fails. Swap the button label to “Copied” for two seconds after the click.",
    ),
    dict(
        id="wizard-step",
        name="Wizard step",
        family="Form",
        tags=["stepper", "multi-step", "progress"],
        wide=True,
        html='''<div class="modal-wizard-step" role="dialog" aria-modal="true" aria-label="Set up workspace, step 2 of 3">
  <p class="modal-wizard-step__kicker">Step 2 of 3</p>
  <div class="modal-wizard-step__track" aria-hidden="true"><span class="modal-wizard-step__seg modal-wizard-step__seg--done"></span><span class="modal-wizard-step__seg modal-wizard-step__seg--done"></span><span class="modal-wizard-step__seg"></span></div>
  <h2 class="modal-wizard-step__title">Choose a plan</h2>
  <p class="modal-wizard-step__text">Start on Team for 14 days free. You can switch plans any time from Billing.</p>
  <div class="modal-wizard-step__footer">
    <button class="modal-wizard-step__btn" type="button">Back</button>
    <button class="modal-wizard-step__btn modal-wizard-step__btn--primary" type="button">Next</button>
  </div>
</div>''',
        css=f'''.modal-wizard-step {{ box-sizing: border-box; width: 400px; padding: 18px 20px 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-wizard-step__kicker {{ margin: 0 0 8px; font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #6b7280); }}
.modal-wizard-step__track {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; margin-bottom: 16px; }}
.modal-wizard-step__seg {{ height: 4px; border-radius: 2px; background: var(--line, #e5e7eb); }}
.modal-wizard-step__seg--done {{ background: var(--accent, #2f62e8); }}
.modal-wizard-step__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-wizard-step__text {{ margin: 0 0 18px; font-size: 14px; line-height: 20px; color: var(--muted, #6b7280); }}
.modal-wizard-step__footer {{ display: flex; justify-content: space-between; gap: 8px; }}
{footer_css("wizard-step")}''',
        note="Back is pushed to the far left so it never gets hit by a hand aiming for Next. The step count is in the text and in the dialog label, the bar is decoration.",
    ),
    # ---------------------------------------------------------------- Sheet
    dict(
        id="bottom-sheet",
        name="Bottom sheet",
        family="Sheet",
        tags=["mobile", "handle", "options"],
        wide=True,
        html=f'''<div class="modal-bottom-sheet">
  <div class="modal-bottom-sheet__panel" role="dialog" aria-modal="true" aria-label="Sort by">
    <span class="modal-bottom-sheet__handle" aria-hidden="true"></span>
    <h2 class="modal-bottom-sheet__title">Sort by</h2>
    <button class="modal-bottom-sheet__option" type="button" aria-pressed="true">Last edited{ico("check", 16)}</button>
    <button class="modal-bottom-sheet__option" type="button" aria-pressed="false">Date created</button>
    <button class="modal-bottom-sheet__option" type="button" aria-pressed="false">Name</button>
  </div>
</div>''',
        css='''.modal-bottom-sheet { box-sizing: border-box; width: 400px; padding: 32px 10px 0; border-radius: 16px; background: rgba(16, 24, 40, .45); }
.modal-bottom-sheet__panel { box-sizing: border-box; padding: 8px 8px 12px; border-radius: 16px 16px 0 0; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 -8px 24px -12px rgba(16, 24, 40, .4); }
.modal-bottom-sheet__handle { display: block; width: 36px; height: 4px; margin: 0 auto 10px; border-radius: 2px; background: var(--line, #e5e7eb); }
.modal-bottom-sheet__title { margin: 0 12px 6px; font-size: 13px; font-weight: 600; line-height: 16px; color: var(--muted, #6b7280); }
.modal-bottom-sheet__option { display: flex; align-items: center; justify-content: space-between; width: 100%; min-height: 44px; padding: 0 12px; border: 0; border-radius: 10px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 15px; text-align: left; cursor: pointer; transition: background-color .15s; }
.modal-bottom-sheet__option:hover { background: var(--bg-2, #f4f5f7); }
.modal-bottom-sheet__option:active { background: var(--line, #e5e7eb); }
.modal-bottom-sheet__option[aria-pressed="true"] { font-weight: 600; color: var(--accent, #2f62e8); }
.modal-bottom-sheet__option:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The outer box stands in for the scrim and shows the sheet docked to the bottom edge. Options are 44px tall for thumbs; the chosen one carries aria-pressed.",
    ),
    dict(
        id="side-drawer",
        name="Side drawer",
        family="Sheet",
        tags=["panel", "filters", "right"],
        wide=True,
        html=f'''<div class="modal-side-drawer">
  <div class="modal-side-drawer__panel" role="dialog" aria-modal="true" aria-label="Filters">
    <div class="modal-side-drawer__head"><h2 class="modal-side-drawer__title">Filters</h2><button class="modal-side-drawer__close" type="button" aria-label="Close">{ico("x", 16)}</button></div>
    <dl class="modal-side-drawer__list">
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Status</dt><dd class="modal-side-drawer__val">Open, In review</dd></div>
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Assignee</dt><dd class="modal-side-drawer__val">Anyone</dd></div>
      <div class="modal-side-drawer__row"><dt class="modal-side-drawer__key">Updated</dt><dd class="modal-side-drawer__val">Last 7 days</dd></div>
    </dl>
    <button class="modal-side-drawer__apply" type="button">Show 128 results</button>
  </div>
</div>''',
        css='''.modal-side-drawer { box-sizing: border-box; display: flex; justify-content: flex-end; width: 400px; padding: 10px 0 10px 110px; border-radius: 14px; background: rgba(16, 24, 40, .45); }
.modal-side-drawer__panel { box-sizing: border-box; display: flex; flex-direction: column; width: 100%; padding: 14px 16px 16px; border-radius: 12px 0 0 12px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: -8px 0 24px -12px rgba(16, 24, 40, .4); }
.modal-side-drawer__head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 10px; border-bottom: 1px solid var(--line, #e5e7eb); }
.modal-side-drawer__title { margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; }
.modal-side-drawer__close { display: grid; place-items: center; width: 28px; height: 28px; margin-right: -6px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.modal-side-drawer__close:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.modal-side-drawer__list { margin: 0 0 14px; }
.modal-side-drawer__row { display: flex; justify-content: space-between; gap: 12px; padding: 9px 0; border-bottom: 1px solid var(--line, #e5e7eb); font-size: 13px; line-height: 18px; }
.modal-side-drawer__key { color: var(--muted, #6b7280); }
.modal-side-drawer__val { margin: 0; font-weight: 500; }
.modal-side-drawer__apply { height: 36px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.modal-side-drawer__apply:hover { background: var(--fg-hover, #2a2d36); }
.modal-side-drawer__close:focus-visible, .modal-side-drawer__apply:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The panel hugs the right edge of the scrim box, which is how it reads at full height in a product. The apply button states the result count so the user knows what they will get.",
    ),
    # ---------------------------------------------------------------- Alert
    dict(
        id="single-ok",
        name="Single OK",
        family="Alert",
        tags=["info", "one-button", "small"],
        html='''<div class="modal-single-ok" role="dialog" aria-modal="true" aria-label="Export finished">
  <h2 class="modal-single-ok__title">Export finished</h2>
  <p class="modal-single-ok__text">report-q3.csv (1,284 rows) is in your downloads folder.</p>
  <button class="modal-single-ok__btn modal-single-ok__btn--primary" type="button">OK</button>
</div>''',
        css=f'''.modal-single-ok {{ box-sizing: border-box; display: flex; flex-direction: column; width: 252px; padding: 16px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-single-ok__title {{ margin: 0 0 4px; font-size: 15px; font-weight: 600; line-height: 20px; }}
.modal-single-ok__text {{ margin: 0 0 14px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
{footer_css("single-ok")}
.modal-single-ok__btn {{ align-self: flex-end; min-width: 72px; }}''',
        note="One button, so it is the primary and sits where the user’s eye ends. Use this only when there is genuinely nothing to decide; otherwise it is a confirm.",
    ),
    dict(
        id="success-check",
        name="Success check",
        family="Alert",
        tags=["success", "centered", "receipt"],
        wide=True,
        html=f'''<div class="modal-success-check" role="dialog" aria-modal="true" aria-label="Payment received">
  <span class="modal-success-check__medallion">{ico("check", 20)}</span>
  <h2 class="modal-success-check__title">Payment received</h2>
  <p class="modal-success-check__text">Invoice INV-2041 for $1,240.00 was paid by Northwind Traders. A receipt was sent to billing.</p>
  <div class="modal-success-check__footer">
    <button class="modal-success-check__btn" type="button">Close</button>
    <button class="modal-success-check__btn modal-success-check__btn--primary" type="button">View receipt</button>
  </div>
</div>''',
        css=f'''.modal-success-check {{ box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 340px; padding: 24px 20px 20px; border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); text-align: center; {SHADOW} }}
.modal-success-check__medallion {{ display: grid; place-items: center; width: 44px; height: 44px; margin-bottom: 12px; border-radius: 50%; background: #dcfce7; color: #15803d; }}
.modal-success-check__title {{ margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }}
.modal-success-check__text {{ margin: 0 0 18px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
.modal-success-check__footer {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; width: 100%; }}
{footer_css("success-check", radius=10)}''',
        note="Centred layout is fine for a moment of completion because there is nothing to scan. The amount and invoice number are in the text so the dialog is a receipt on its own.",
    ),
    dict(
        id="loading-wait",
        name="Loading wait",
        family="Alert",
        tags=["progress", "spinner", "busy"],
        wide=True,
        html='''<div class="modal-loading-wait" role="dialog" aria-modal="true" aria-label="Exporting rows" aria-busy="true">
  <span class="modal-loading-wait__spinner" aria-hidden="true"></span>
  <div class="modal-loading-wait__body">
    <h2 class="modal-loading-wait__title">Exporting 1,284 rows…</h2>
    <p class="modal-loading-wait__text">Usually under a minute. You can keep working; we’ll notify you.</p>
  </div>
  <button class="modal-loading-wait__btn" type="button">Cancel</button>
</div>''',
        css=f'''.modal-loading-wait {{ box-sizing: border-box; display: flex; align-items: center; gap: 14px; width: 400px; padding: 16px 16px 16px 20px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); {SHADOW} }}
.modal-loading-wait__spinner {{ flex: none; width: 24px; height: 24px; border: 3px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: modal-loading-wait-spin .8s linear infinite; }}
@keyframes modal-loading-wait-spin {{ to {{ transform: rotate(360deg); }} }}
.modal-loading-wait__body {{ flex: 1; min-width: 0; }}
.modal-loading-wait__title {{ margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }}
.modal-loading-wait__text {{ margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
{footer_css("loading-wait")}
@media (prefers-reduced-motion: reduce) {{ .modal-loading-wait__spinner {{ animation: none; }} }}''',
        note="Cancel is the only control, so it is also the focus target. With reduced motion the ring stays still but the accent arc still signals activity.",
    ),
    # ---------------------------------------------------------------- Minimal
    dict(
        id="text-only",
        name="Text only",
        family="Minimal",
        tags=["plain", "discard", "ghost"],
        hero=True,
        html='''<div class="modal-text-only" role="dialog" aria-modal="true" aria-label="Discard unsaved changes">
  <p class="modal-text-only__text">Discard unsaved changes to this page?</p>
  <div class="modal-text-only__footer">
    <button class="modal-text-only__btn" type="button">Keep editing</button>
    <button class="modal-text-only__btn modal-text-only__btn--danger" type="button">Discard</button>
  </div>
</div>''',
        css='''.modal-text-only { box-sizing: border-box; width: 252px; padding: 16px 16px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 8px 24px -10px rgba(16, 24, 40, .25); }
.modal-text-only__text { margin: 0 0 10px; font-size: 14px; font-weight: 500; line-height: 20px; }
.modal-text-only__footer { display: flex; justify-content: flex-end; gap: 4px; margin-right: -8px; }
.modal-text-only__btn { height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.modal-text-only__btn:hover { background: var(--bg-2, #f4f5f7); }
.modal-text-only__btn:active { background: var(--line, #e5e7eb); }
.modal-text-only__btn--danger { color: color-mix(in srgb, #dc2626 75%, var(--fg, #111318)); }
.modal-text-only__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="No heading, no fills: the question is the whole dialog. The danger red is mixed toward --fg so it darkens on light and lightens on dark, keeping 4.5:1 either way.",
    ),
    dict(
        id="toast-mini",
        name="Toast mini",
        family="Minimal",
        tags=["inverse", "undo", "compact"],
        html=f'''<div class="modal-toast-mini" role="dialog" aria-modal="true" aria-label="Message archived">
  <p class="modal-toast-mini__text">Message archived</p>
  <button class="modal-toast-mini__undo" type="button">Undo</button>
  <button class="modal-toast-mini__close" type="button" aria-label="Dismiss">{ico("x", 14)}</button>
</div>''',
        css='''.modal-toast-mini { box-sizing: border-box; display: flex; align-items: center; gap: 8px; width: 252px; padding: 8px 8px 8px 14px; border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #fff); box-shadow: 0 10px 24px -8px rgba(16, 24, 40, .4); }
.modal-toast-mini__text { flex: 1; margin: 0; font-size: 13px; font-weight: 500; line-height: 18px; }
.modal-toast-mini__undo { height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: transparent; color: color-mix(in srgb, var(--accent, #2f62e8) 55%, var(--bg, #fff)); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }
.modal-toast-mini__close { display: grid; place-items: center; width: 28px; height: 28px; border: 0; border-radius: 6px; background: transparent; color: var(--bg, #fff); opacity: .7; cursor: pointer; transition: background-color .15s, opacity .15s; }
.modal-toast-mini__undo:hover, .modal-toast-mini__close:hover { background: color-mix(in srgb, var(--bg, #fff) 12%, transparent); opacity: 1; }
.modal-toast-mini__undo:focus-visible, .modal-toast-mini__close:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Inverse colours so it floats over any page. The accent is mixed toward the panel’s text colour to keep 4.5:1 on the ink background.",
    ),
    dict(
        id="hairline-footer",
        name="Hairline footer",
        family="Minimal",
        tags=["divider", "ghost", "permission"],
        wide=True,
        html='''<div class="modal-hairline-footer" role="dialog" aria-modal="true" aria-label="Desktop notifications">
  <div class="modal-hairline-footer__body">
    <h2 class="modal-hairline-footer__title">Turn on desktop notifications?</h2>
    <p class="modal-hairline-footer__text">You’ll be told when someone mentions you or assigns you a task. Change this any time in Settings.</p>
  </div>
  <div class="modal-hairline-footer__footer">
    <button class="modal-hairline-footer__btn" type="button">Not now</button>
    <button class="modal-hairline-footer__btn modal-hairline-footer__btn--primary" type="button">Turn on</button>
  </div>
</div>''',
        css='''.modal-hairline-footer { box-sizing: border-box; width: 340px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }
.modal-hairline-footer__body { padding: 18px 20px; }
.modal-hairline-footer__title { margin: 0 0 4px; font-size: 15px; font-weight: 600; line-height: 20px; }
.modal-hairline-footer__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.modal-hairline-footer__footer { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--line, #e5e7eb); }
.modal-hairline-footer__btn { height: 44px; border: 0; background: transparent; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }
.modal-hairline-footer__btn:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.modal-hairline-footer__btn:active { background: var(--line, #e5e7eb); }
.modal-hairline-footer__btn--primary { border-left: 1px solid var(--line, #e5e7eb); color: var(--accent, #2f62e8); font-weight: 600; }
.modal-hairline-footer__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -3px; border-radius: 6px; }''',
        note="The native-alert pattern: two text buttons split by hairlines, full width so the tap targets are large. Inset focus ring because the buttons touch the panel edge.",
    ),
    # ---------------------------------------------------------------- Rich
    dict(
        id="image-band",
        name="Image band",
        family="Rich",
        tags=["gradient", "upgrade", "header"],
        wide=True,
        html=f'''<div class="modal-image-band" role="dialog" aria-modal="true" aria-label="Welcome to Team">
  <div class="modal-image-band__band"><h2 class="modal-image-band__title">You’re on Team</h2></div>
  <div class="modal-image-band__body">
    <p class="modal-image-band__text">Your workspace now has unlimited projects, 90-day version history and shared libraries.</p>
    <div class="modal-image-band__footer">
      <button class="modal-image-band__btn" type="button">Later</button>
      <button class="modal-image-band__btn modal-image-band__btn--primary" type="button">Explore features{ico("arrow", 14)}</button>
    </div>
  </div>
</div>''',
        css=f'''.modal-image-band {{ box-sizing: border-box; width: 360px; border-radius: 14px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; {SHADOW} }}
.modal-image-band__band {{ display: flex; align-items: flex-end; height: 84px; padding: 16px 20px; background: linear-gradient(135deg, #1e3a8a 0%, #4338ca 55%, #6d28d9 100%); }}
.modal-image-band__title {{ margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; color: #fff; }}
.modal-image-band__body {{ padding: 16px 20px 20px; }}
.modal-image-band__text {{ margin: 0 0 16px; font-size: 14px; line-height: 20px; color: var(--muted, #6b7280); }}
.modal-image-band__footer {{ display: flex; justify-content: flex-end; gap: 8px; }}
{footer_css("image-band", radius=10, primary="#4338ca", primary_hover="#3730a3", on_primary="#fff")}''',
        note="The band is a CSS gradient standing in for artwork; replace it with an image and keep the title on a darkened bottom edge. The primary picks up the band’s mid-tone.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Rich",
        tags=["dark", "glass", "blur"],
        wide=True,
        html=f'''<div class="modal-dark-glass" role="dialog" aria-modal="true" aria-label="Enable single sign-on">
  <span class="modal-dark-glass__icon">{ico("lock", 18)}</span>
  <h2 class="modal-dark-glass__title">Enable single sign-on?</h2>
  <p class="modal-dark-glass__text">Members will sign in through your identity provider. Password logins stop working after 24 hours.</p>
  <div class="modal-dark-glass__footer">
    <button class="modal-dark-glass__btn" type="button">Cancel</button>
    <button class="modal-dark-glass__btn modal-dark-glass__btn--primary" type="button">Enable SSO</button>
  </div>
</div>''',
        css='''.modal-dark-glass { box-sizing: border-box; width: 360px; padding: 20px; border: 1px solid rgba(255, 255, 255, .12); border-radius: 16px; background: rgba(21, 24, 31, .9); color: #f3f4f6; backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); box-shadow: 0 24px 60px -20px rgba(0, 0, 0, .6); }
.modal-dark-glass__icon { display: grid; place-items: center; width: 36px; height: 36px; margin-bottom: 12px; border-radius: 10px; background: rgba(255, 255, 255, .08); color: #a5b4fc; }
.modal-dark-glass__title { margin: 0 0 4px; font-size: 16px; font-weight: 600; line-height: 22px; }
.modal-dark-glass__text { margin: 0 0 18px; font-size: 14px; line-height: 20px; color: #aab1bf; }
.modal-dark-glass__footer { display: flex; justify-content: flex-end; gap: 8px; }
.modal-dark-glass__btn { display: inline-flex; align-items: center; height: 36px; padding: 0 14px; border: 1px solid rgba(255, 255, 255, .18); border-radius: 10px; background: transparent; color: #f3f4f6; font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.modal-dark-glass__btn:hover { background: rgba(255, 255, 255, .08); }
.modal-dark-glass__btn:active { background: rgba(255, 255, 255, .14); }
.modal-dark-glass__btn--primary { border-color: transparent; background: #f3f4f6; color: #15181f; }
.modal-dark-glass__btn--primary:hover, .modal-dark-glass__btn--primary:active { background: #fff; }
.modal-dark-glass__btn:focus-visible { outline: 2px solid #a5b4fc; outline-offset: 2px; }''',
        note="Own palette, so it ignores the theme and reads the same on both canvases. Blur only shows over content; the 90% fill does the work when backdrop-filter is unsupported.",
    ),
    dict(
        id="brutalist-shadow",
        name="Brutalist shadow",
        family="Rich",
        tags=["brutalist", "hard-shadow", "bold"],
        wide=True,
        html='''<div class="modal-brutalist-shadow" role="dialog" aria-modal="true" aria-label="Leave without saving">
  <h2 class="modal-brutalist-shadow__title">Leave without saving?</h2>
  <p class="modal-brutalist-shadow__text">Your draft from the last 12 minutes will be lost.</p>
  <div class="modal-brutalist-shadow__footer">
    <button class="modal-brutalist-shadow__btn" type="button">Stay</button>
    <button class="modal-brutalist-shadow__btn modal-brutalist-shadow__btn--primary" type="button">Leave</button>
  </div>
</div>''',
        css='''.modal-brutalist-shadow { box-sizing: border-box; width: 340px; padding: 20px; border: 3px solid #111; background: #ffe14d; color: #111; box-shadow: 8px 8px 0 var(--fg, #111318); }
.modal-brutalist-shadow__title { margin: 0 0 6px; font-size: 18px; font-weight: 800; line-height: 24px; letter-spacing: -.01em; text-transform: uppercase; }
.modal-brutalist-shadow__text { margin: 0 0 18px; font-size: 14px; font-weight: 500; line-height: 20px; }
.modal-brutalist-shadow__footer { display: flex; justify-content: flex-end; gap: 10px; }
.modal-brutalist-shadow__btn { height: 38px; padding: 0 16px; border: 3px solid #111; background: #ffe14d; color: #111; font: inherit; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: .02em; white-space: nowrap; cursor: pointer; transition: transform .12s, box-shadow .12s; box-shadow: 3px 3px 0 #111; }
.modal-brutalist-shadow__btn:hover { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 #111; }
.modal-brutalist-shadow__btn:active { transform: translate(2px, 2px); box-shadow: 1px 1px 0 #111; }
.modal-brutalist-shadow__btn--primary { background: #111; color: #ffe14d; }
.modal-brutalist-shadow__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .modal-brutalist-shadow__btn { transition: none; } }''',
        note="The panel shadow uses --fg so it stays visible on the dark canvas (black on near-black would vanish). Yellow on ink is 14:1; nothing here needs the theme.",
    ),
]
