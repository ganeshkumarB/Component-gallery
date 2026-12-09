"""Alerts & toasts: 20 copy-paste styles. Plain HTML + CSS, every class scoped under alert-{id}.

Every specimen carries role="status" (polite) or role="alert" (assertive, for failures that need
attention now). Docs callouts, which are static content rather than live messages, use role="note".
Status colours are either fixed pastel fills with dark text (read the same on both canvases) or
color-mix() of a status hue with --fg so the text passes 4.5:1 in light and dark.
"""

COMPONENT = dict(
    slug="alert",
    name="Alerts & toasts",
    short="Alerts",
    prefix="alert",
    blurb="Inline messages, banners, toasts and callouts that tell people what just happened.",
    families=["Inline", "Banner", "Toast", "Callout", "Compact"],
)

_PATHS = dict(
    info='<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    check='<path d="M5 12l5 5L20 7"/>',
    warn='<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    xcircle='<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    x='<path d="M18 6L6 18"/><path d="M6 6l12 12"/>',
    wrench='<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    wifioff='<path d="m1 1 22 22"/><path d="M5 12.55a11 11 0 0 1 14.08-.03"/><path d="M12 20h.01"/>',
    bulb='<path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/>',
    upload='<path d="M4 14.9A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.5 8.2"/><path d="M12 12v9"/><path d="m16 16-4-4-4 4"/>',
    card='<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    comment='<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    link='<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    spark='<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    arrow='<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
)


def _ico(name, c="", s=16):
    """Inline SVG icon (at most three paths, aria-hidden). An empty class omits the attribute."""
    cls = f' class="{c}"' if c else ""
    return (f'<svg{cls} width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_PATHS[name]}</svg>')


_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"

STYLES = [
    # --------------------------------------------------------------- Inline
    dict(
        id="info-plain",
        name="Info plain",
        family="Inline",
        tags=["info", "neutral", "icon", "inline"],
        html=f'''<div class="alert-info-plain" role="status">
  {_ico("info", c="alert-info-plain__icon", s=18)}
  <div class="alert-info-plain__body">
    <p class="alert-info-plain__title">Your export is being prepared</p>
    <p class="alert-info-plain__text">We will email you a download link in a few minutes.</p>
  </div>
</div>''',
        css=f'''.alert-info-plain {{ box-sizing: border-box; display: flex; align-items: flex-start; gap: 10px; width: 252px; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }}
.alert-info-plain__icon {{ flex: none; margin-top: 1px; color: var(--accent, #2f62e8); }}
.alert-info-plain__body {{ min-width: 0; }}
.alert-info-plain__title {{ margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }}
.alert-info-plain__text {{ margin: 0; font-size: 13px; line-height: 18px; color: color-mix(in srgb, var(--muted, #6b7280) 80%, var(--fg, #111318)); }}''',
        note="The quiet default: no tinted fill, only the icon carries colour. Use it for progress and FYI messages that need no action.",
    ),
    dict(
        id="success-check",
        name="Success check",
        family="Inline",
        tags=["success", "pastel", "undo", "inline"],
        html=f'''<div class="alert-success-check" role="status">
  <span class="alert-success-check__icon">{_ico("check", s=12)}</span>
  <p class="alert-success-check__text">Changes saved</p>
  <button class="alert-success-check__undo" type="button">Undo</button>
</div>''',
        css=f'''.alert-success-check {{ box-sizing: border-box; display: flex; align-items: center; gap: 10px; width: 252px; height: 44px; padding: 0 8px 0 12px; border-radius: 10px; background: #dcfce7; color: #166534; font: inherit; }}
.alert-success-check__icon {{ display: grid; flex: none; place-items: center; width: 20px; height: 20px; border-radius: 50%; background: #166534; color: #dcfce7; }}
.alert-success-check__icon svg {{ stroke-width: 3; }}
.alert-success-check__text {{ flex: 1; margin: 0; font-size: 14px; font-weight: 500; line-height: 20px; }}
.alert-success-check__undo {{ height: 32px; padding: 0 10px; border: 0; border-radius: 7px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-success-check__undo:hover {{ background: #bbf7d0; }}
.alert-success-check__undo:active {{ background: #86efac; }}
.alert-success-check__undo:focus-visible {{ {_FOCUS} }}''',
        note="Fixed pastel fill with dark green text (7:1) so it reads the same in light and dark UI. The Undo action is the only extra element: a saved state rarely needs more.",
    ),
    dict(
        id="warning-outline",
        name="Warning outline",
        family="Inline",
        tags=["warning", "outline", "actions", "inline"],
        html=f'''<div class="alert-warning-outline" role="status">
  <div class="alert-warning-outline__head">
    {_ico("warn", c="alert-warning-outline__icon", s=18)}
    <p class="alert-warning-outline__title">Your card expires this month</p>
  </div>
  <p class="alert-warning-outline__text">Update the payment method before 31 Dec to avoid an interrupted subscription.</p>
  <div class="alert-warning-outline__actions">
    <button class="alert-warning-outline__button alert-warning-outline__button--primary" type="button">Update card</button>
    <button class="alert-warning-outline__button" type="button">Remind me later</button>
  </div>
</div>''',
        css=f'''.alert-warning-outline {{ box-sizing: border-box; width: 252px; padding: 12px 14px; border: 1px solid #f59e0b; border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }}
.alert-warning-outline__head {{ display: flex; align-items: center; gap: 8px; }}
.alert-warning-outline__icon {{ flex: none; color: #d97706; }}
.alert-warning-outline__title {{ margin: 0; font-size: 14px; font-weight: 600; line-height: 20px; }}
.alert-warning-outline__text {{ margin: 4px 0 10px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }}
.alert-warning-outline__actions {{ display: flex; gap: 8px; }}
.alert-warning-outline__button {{ height: 32px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 7px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }}
.alert-warning-outline__button:hover {{ background: var(--bg-2, #f4f5f7); }}
.alert-warning-outline__button--primary {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.alert-warning-outline__button--primary:hover {{ background: var(--fg-hover, #2a2d36); }}
.alert-warning-outline__button:active {{ transform: translateY(1px); }}
.alert-warning-outline__button:focus-visible {{ {_FOCUS} }}''',
        note="Only the border and icon are amber; text stays in the canvas colours, so the warning never becomes a wall of yellow. Primary action first, snooze second.",
    ),
    dict(
        id="danger-filled",
        name="Danger filled",
        family="Inline",
        tags=["danger", "error", "retry", "inline"],
        html=f'''<div class="alert-danger-filled" role="alert">
  {_ico("xcircle", c="alert-danger-filled__icon", s=18)}
  <div class="alert-danger-filled__body">
    <p class="alert-danger-filled__title">Your invoice could not be sent</p>
    <p class="alert-danger-filled__text">The recipient address bounced. Check it and try again.</p>
    <button class="alert-danger-filled__button" type="button">Retry sending</button>
  </div>
</div>''',
        css=f'''.alert-danger-filled {{ box-sizing: border-box; display: flex; align-items: flex-start; gap: 10px; width: 252px; padding: 12px 14px; border-radius: 10px; background: #fee2e2; color: #7f1d1d; font: inherit; }}
.alert-danger-filled__icon {{ flex: none; margin-top: 1px; color: #b91c1c; }}
.alert-danger-filled__body {{ min-width: 0; }}
.alert-danger-filled__title {{ margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }}
.alert-danger-filled__text {{ margin: 0 0 10px; font-size: 13px; line-height: 18px; color: #991b1b; }}
.alert-danger-filled__button {{ height: 32px; padding: 0 12px; border: 0; border-radius: 7px; background: #991b1b; color: #fff; font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-danger-filled__button:hover {{ background: #7f1d1d; }}
.alert-danger-filled__button:active {{ transform: translateY(1px); }}
.alert-danger-filled__button:focus-visible {{ {_FOCUS} }}''',
        note="role=alert interrupts the screen reader, so reserve this for failures that stop the task. Say what failed and what to do, never just 'Error'.",
    ),
    dict(
        id="status-rail",
        name="Status rail",
        family="Inline",
        tags=["rail", "accent", "deploy", "inline"],
        html='''<div class="alert-status-rail" role="status">
  <div class="alert-status-rail__body">
    <p class="alert-status-rail__title">Deploy in progress</p>
    <p class="alert-status-rail__text">Build 4.12.0 is rolling out to 3 of 8 regions.</p>
  </div>
  <span class="alert-status-rail__time">14:02</span>
</div>''',
        css='''.alert-status-rail { box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 252px; padding: 12px 14px 12px 16px; border: 1px solid var(--line, #e5e7eb); border-left: 4px solid var(--accent, #2f62e8); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }
.alert-status-rail__body { flex: 1; min-width: 0; }
.alert-status-rail__title { margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.alert-status-rail__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.alert-status-rail__time { flex: none; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; line-height: 20px; color: var(--muted, #6b7280); }''',
        note="The left rail is the status colour; swap it for amber or red per state and leave the text alone. The timestamp helps when several of these stack in a log.",
    ),
    # --------------------------------------------------------------- Banner
    dict(
        id="banner-accent",
        name="Banner accent",
        family="Banner",
        tags=["banner", "accent", "dismiss", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-accent" role="status">
  {_ico("spark", c="alert-banner-accent__icon", s=18)}
  <p class="alert-banner-accent__text"><strong>Workflows are now in beta.</strong> Automate approvals and hand-offs across your workspace.</p>
  <button class="alert-banner-accent__link" type="button">Try it{_ico("arrow", s=14)}</button>
  <button class="alert-banner-accent__close" type="button" aria-label="Dismiss">{_ico("x", s=14)}</button>
</div>''',
        css=f'''.alert-banner-accent {{ box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 560px; min-height: 48px; padding: 8px 8px 8px 16px; border-radius: 10px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; }}
.alert-banner-accent__icon {{ flex: none; }}
.alert-banner-accent__text {{ flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }}
.alert-banner-accent__text strong {{ font-weight: 600; }}
.alert-banner-accent__link {{ display: inline-flex; flex: none; align-items: center; gap: 4px; height: 32px; padding: 0 10px; border: 1px solid color-mix(in srgb, currentColor 40%, transparent); border-radius: 7px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.alert-banner-accent__link:hover {{ background: color-mix(in srgb, currentColor 14%, transparent); }}
.alert-banner-accent__close {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; border: 0; border-radius: 7px; background: transparent; color: inherit; cursor: pointer; transition: background-color .15s; }}
.alert-banner-accent__close:hover {{ background: color-mix(in srgb, currentColor 14%, transparent); }}
.alert-banner-accent__link:focus-visible, .alert-banner-accent__close:focus-visible {{ outline: 2px solid var(--on-accent, #fff); outline-offset: 2px; }}''',
        note="On the accent fill the focus ring switches to --on-accent, since the accent ring would vanish. One announcement per banner; stacking banners trains people to ignore them.",
    ),
    dict(
        id="banner-maintenance",
        name="Maintenance banner",
        family="Banner",
        tags=["banner", "maintenance", "warning", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-maintenance" role="status">
  <span class="alert-banner-maintenance__icon">{_ico("wrench", s=16)}</span>
  <p class="alert-banner-maintenance__text"><strong>Scheduled maintenance</strong> Saturday 14 Dec, 02:00 to 04:00 UTC. Reports and exports will be unavailable. <button class="alert-banner-maintenance__link" type="button">See what is affected</button></p>
</div>''',
        css=f'''.alert-banner-maintenance {{ box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 560px; padding: 12px 16px; border-top: 1px solid #fcd34d; border-bottom: 1px solid #fcd34d; background: #fef3c7; color: #78350f; font: inherit; }}
.alert-banner-maintenance__icon {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 8px; background: #fde68a; color: #78350f; }}
.alert-banner-maintenance__text {{ margin: 0; padding-top: 4px; font-size: 13px; line-height: 20px; }}
.alert-banner-maintenance__text strong {{ font-weight: 600; }}
.alert-banner-maintenance__link {{ display: inline; padding: 0; border: 0; background: none; color: inherit; font: inherit; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
.alert-banner-maintenance__link:hover {{ text-decoration-thickness: 2px; color: #92400e; }}
.alert-banner-maintenance__link:focus-visible {{ {_FOCUS} border-radius: 2px; }}''',
        note="Full-width strip with top and bottom hairlines only, so it docks under an app header. The link is a real button styled as text: it opens a panel, it does not navigate.",
    ),
    dict(
        id="banner-strip",
        name="Release strip",
        family="Banner",
        tags=["banner", "slim", "new", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-strip" role="status">
  <span class="alert-banner-strip__pill">New</span>
  <p class="alert-banner-strip__text">Version 4.12 adds saved views and a faster search.</p>
  <button class="alert-banner-strip__link" type="button">Release notes</button>
  <button class="alert-banner-strip__close" type="button" aria-label="Dismiss">{_ico("x", s=12)}</button>
</div>''',
        css=f'''.alert-banner-strip {{ box-sizing: border-box; display: flex; align-items: center; gap: 10px; width: 560px; height: 40px; padding: 0 6px 0 10px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; }}
.alert-banner-strip__pill {{ flex: none; padding: 2px 7px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 11px; font-weight: 600; line-height: 14px; letter-spacing: .02em; }}
.alert-banner-strip__text {{ flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.alert-banner-strip__link {{ flex: none; height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; transition: background-color .15s; }}
.alert-banner-strip__link:hover {{ background: color-mix(in srgb, currentColor 16%, transparent); }}
.alert-banner-strip__close {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border: 0; border-radius: 6px; background: transparent; color: inherit; opacity: .8; cursor: pointer; transition: background-color .15s, opacity .15s; }}
.alert-banner-strip__close:hover {{ background: color-mix(in srgb, currentColor 16%, transparent); opacity: 1; }}
.alert-banner-strip__link:focus-visible, .alert-banner-strip__close:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -3px; }}''',
        note="A 40px strip in the inverted canvas colour: dark on light, light on dark. Square corners because it sits flush at the top of the viewport. The focus ring is drawn inside the strip so it is never clipped.",
    ),
    dict(
        id="banner-offline",
        name="Offline banner",
        family="Banner",
        tags=["banner", "offline", "danger", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-offline" role="alert">
  {_ico("wifioff", c="alert-banner-offline__icon", s=18)}
  <p class="alert-banner-offline__text"><strong>You are offline.</strong> Edits are saved on this device and will sync when the connection returns.</p>
  <span class="alert-banner-offline__state"><span class="alert-banner-offline__dot"></span>Reconnecting</span>
</div>''',
        css='''.alert-banner-offline { box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 560px; min-height: 48px; padding: 10px 16px; border-bottom: 2px solid #fca5a5; background: #fee2e2; color: #7f1d1d; font: inherit; }
.alert-banner-offline__icon { flex: none; color: #b91c1c; }
.alert-banner-offline__text { flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }
.alert-banner-offline__text strong { font-weight: 600; }
.alert-banner-offline__state { display: inline-flex; flex: none; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }
.alert-banner-offline__dot { width: 8px; height: 8px; border-radius: 50%; background: #b91c1c; animation: alert-banner-offline-pulse 1.4s ease-in-out infinite; }
@keyframes alert-banner-offline-pulse { 0%, 100% { opacity: 1; } 50% { opacity: .3; } }
@media (prefers-reduced-motion: reduce) { .alert-banner-offline__dot { animation: none; } }''',
        note="role=alert because the state changes what people can do. The pulsing dot shows the app is still trying; under reduced motion it becomes a still dot and the word carries the meaning.",
    ),
    # --------------------------------------------------------------- Toast
    dict(
        id="toast-dark",
        name="Dark toast",
        family="Toast",
        tags=["toast", "dark", "undo", "dismiss"],
        html=f'''<div class="alert-toast-dark" role="status">
  <p class="alert-toast-dark__text">Conversation archived</p>
  <button class="alert-toast-dark__action" type="button">Undo</button>
  <button class="alert-toast-dark__close" type="button" aria-label="Dismiss">{_ico("x", s=14)}</button>
</div>''',
        css=f'''.alert-toast-dark {{ box-sizing: border-box; display: flex; align-items: center; gap: 6px; width: 252px; height: 48px; padding: 0 6px 0 14px; border: 1px solid #2a2f3a; border-radius: 10px; background: #111318; color: #f3f4f6; font: inherit; box-shadow: 0 8px 24px -8px rgba(0, 0, 0, .45); }}
.alert-toast-dark__text {{ flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.alert-toast-dark__action {{ flex: none; height: 32px; padding: 0 10px; border: 0; border-radius: 7px; background: transparent; color: #9db8ff; font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-toast-dark__action:hover {{ background: #1f232c; }}
.alert-toast-dark__close {{ display: grid; flex: none; place-items: center; width: 32px; height: 32px; border: 0; border-radius: 7px; background: transparent; color: #9aa3b2; cursor: pointer; transition: background-color .15s, color .15s; }}
.alert-toast-dark__close:hover {{ background: #1f232c; color: #f3f4f6; }}
.alert-toast-dark__action:focus-visible, .alert-toast-dark__close:focus-visible {{ outline: 2px solid #9db8ff; outline-offset: 2px; }}''',
        note="Always dark, so it floats over any page. Own border and shadow keep it visible on a dark canvas. One verb of text plus Undo is the whole toast.",
    ),
    dict(
        id="toast-progress",
        name="Countdown toast",
        family="Toast",
        tags=["toast", "progress", "timer", "motion"],
        html=f'''<div class="alert-toast-progress" role="status">
  <div class="alert-toast-progress__row">
    {_ico("upload", c="alert-toast-progress__icon", s=18)}
    <div class="alert-toast-progress__body">
      <p class="alert-toast-progress__title">Upload complete</p>
      <p class="alert-toast-progress__text">quarterly-report.pdf, 2.4 MB</p>
    </div>
    <button class="alert-toast-progress__action" type="button">View</button>
  </div>
  <span class="alert-toast-progress__bar"></span>
</div>''',
        css=f'''.alert-toast-progress {{ position: relative; box-sizing: border-box; width: 252px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; box-shadow: 0 8px 24px -10px rgba(16, 24, 40, .25); overflow: hidden; }}
.alert-toast-progress__row {{ display: flex; align-items: center; gap: 10px; padding: 10px 8px 12px 12px; }}
.alert-toast-progress__icon {{ flex: none; color: var(--accent, #2f62e8); }}
.alert-toast-progress__body {{ flex: 1; min-width: 0; }}
.alert-toast-progress__title {{ margin: 0; font-size: 13px; font-weight: 600; line-height: 18px; }}
.alert-toast-progress__text {{ margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.alert-toast-progress__action {{ flex: none; height: 32px; padding: 0 10px; border: 0; border-radius: 7px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-toast-progress__action:hover {{ background: var(--bg-2, #f4f5f7); }}
.alert-toast-progress__action:focus-visible {{ {_FOCUS} outline-offset: -2px; }}
.alert-toast-progress__bar {{ display: block; height: 3px; background: var(--accent, #2f62e8); transform-origin: left; animation: alert-toast-progress-drain 6s linear forwards; }}
@keyframes alert-toast-progress-drain {{ to {{ transform: scaleX(0); }} }}
@media (prefers-reduced-motion: reduce) {{ .alert-toast-progress__bar {{ animation: none; }} }}''',
        note="The bar drains over the same 6 seconds your code waits before removing the toast. Under reduced motion it stays full, so pair auto-dismiss with a visible close or a longer timeout.",
    ),
    dict(
        id="toast-stack",
        name="Stacked toasts",
        family="Toast",
        tags=["toast", "stack", "count", "composition"],
        html=f'''<div class="alert-toast-stack">
  <span class="alert-toast-stack__ghost alert-toast-stack__ghost--back"></span>
  <span class="alert-toast-stack__ghost"></span>
  <div class="alert-toast-stack__card" role="status">
    {_ico("comment", c="alert-toast-stack__icon", s=16)}
    <p class="alert-toast-stack__text"><strong>3 new comments</strong> on Billing redesign</p>
    <span class="alert-toast-stack__count">+2</span>
  </div>
</div>''',
        css='''.alert-toast-stack { position: relative; box-sizing: border-box; width: 252px; padding-top: 12px; font: inherit; }
.alert-toast-stack__ghost { position: absolute; left: 8px; right: 8px; top: 6px; bottom: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }
.alert-toast-stack__ghost--back { left: 16px; right: 16px; top: 0; bottom: 12px; opacity: .6; }
.alert-toast-stack__card { position: relative; display: flex; align-items: center; gap: 10px; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 6px 18px -8px rgba(16, 24, 40, .25); }
.alert-toast-stack__icon { flex: none; color: var(--muted, #6b7280); }
.alert-toast-stack__text { flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.alert-toast-stack__text strong { font-weight: 600; color: var(--fg, #111318); }
.alert-toast-stack__count { flex: none; padding: 1px 7px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 11px; font-weight: 600; line-height: 16px; }''',
        note="Two ghost cards peek out above the live one, so people know more are waiting without reading them all. Only the front toast is a live region.",
    ),
    dict(
        id="toast-medallion",
        name="Icon medallion",
        family="Toast",
        tags=["toast", "success", "medallion", "payment"],
        hero=True,
        html=f'''<div class="alert-toast-medallion" role="status">
  <span class="alert-toast-medallion__medal">{_ico("card", s=16)}</span>
  <div class="alert-toast-medallion__body">
    <p class="alert-toast-medallion__title">Payment received</p>
    <p class="alert-toast-medallion__text">Invoice #2041 was paid by Harbor Studio.</p>
  </div>
</div>''',
        css='''.alert-toast-medallion { box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 236px; margin-left: 16px; padding: 12px 14px 12px 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; position: relative; box-shadow: 0 8px 24px -10px rgba(16, 24, 40, .2); }
.alert-toast-medallion__medal { position: absolute; left: -16px; top: 50%; display: grid; place-items: center; width: 36px; height: 36px; margin-top: -18px; border-radius: 50%; background: #dcfce7; color: #166534; box-shadow: 0 0 0 3px var(--bg, #fff), 0 2px 6px rgba(16, 24, 40, .18); }
.alert-toast-medallion__body { min-width: 0; }
.alert-toast-medallion__title { margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.alert-toast-medallion__text { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }''',
        note="The medallion hangs half outside the card, ringed in the canvas colour so it reads as a seal rather than a stuck-on icon. Leave 16px of room on the left for it.",
    ),
    dict(
        id="toast-glass",
        name="Glass toast",
        family="Toast",
        tags=["toast", "glass", "blur", "link"],
        html=f'''<div class="alert-toast-glass" role="status">
  {_ico("link", c="alert-toast-glass__icon", s=16)}
  <p class="alert-toast-glass__text">Share link created. Anyone with the link can view.</p>
  <button class="alert-toast-glass__action" type="button">Copy</button>
</div>''',
        css=f'''.alert-toast-glass {{ box-sizing: border-box; display: flex; align-items: center; gap: 10px; width: 252px; padding: 10px 6px 10px 14px; border: 1px solid color-mix(in srgb, var(--fg, #111318) 14%, transparent); border-radius: 12px; background: color-mix(in srgb, var(--bg, #fff) 78%, transparent); -webkit-backdrop-filter: blur(12px) saturate(1.4); backdrop-filter: blur(12px) saturate(1.4); color: var(--fg, #111318); font: inherit; box-shadow: 0 10px 30px -12px rgba(16, 24, 40, .3); }}
.alert-toast-glass__icon {{ flex: none; color: var(--muted, #6b7280); }}
.alert-toast-glass__text {{ flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }}
.alert-toast-glass__action {{ flex: none; height: 32px; padding: 0 10px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-toast-glass__action:hover {{ background: var(--fg-hover, #2a2d36); }}
.alert-toast-glass__action:active {{ transform: translateY(1px); }}
.alert-toast-glass__action:focus-visible {{ {_FOCUS} }}''',
        note="Translucent surface over blurred content. Keep the fill at 75% or more of the canvas colour so body text stays above 4.5:1 over busy backgrounds.",
    ),
    # --------------------------------------------------------------- Callout
    dict(
        id="callout-note",
        name="Docs note",
        family="Callout",
        tags=["callout", "note", "docs", "accent"],
        html='''<div class="alert-callout-note" role="note">
  <p class="alert-callout-note__label">Note</p>
  <p class="alert-callout-note__text">Webhooks are retried for 24 hours with exponential back-off. After that the event is dropped.</p>
</div>''',
        css='''.alert-callout-note { box-sizing: border-box; width: 252px; padding: 10px 14px 12px; border-left: 3px solid var(--accent, #2f62e8); border-radius: 0 8px 8px 0; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }
.alert-callout-note__label { margin: 0 0 4px; font-size: 11px; font-weight: 700; line-height: 16px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent, #2f62e8); }
.alert-callout-note__text { margin: 0; font-size: 13px; line-height: 19px; }''',
        note="role=note, not status: documentation callouts are part of the content, not a message that just arrived. Uppercase label, body text in full ink for long reading.",
    ),
    dict(
        id="callout-tip",
        name="Tip callout",
        family="Callout",
        tags=["callout", "tip", "success", "docs"],
        html=f'''<div class="alert-callout-tip" role="note">
  <p class="alert-callout-tip__label">{_ico("bulb", s=14)}Tip</p>
  <p class="alert-callout-tip__text">Press <kbd class="alert-callout-tip__kbd">?</kbd> anywhere to open the shortcut list.</p>
</div>''',
        css='''.alert-callout-tip { box-sizing: border-box; width: 252px; padding: 10px 14px 12px; border: 1px solid #86efac; border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; }
.alert-callout-tip__label { display: inline-flex; align-items: center; gap: 6px; margin: 0 0 4px; padding: 2px 8px 2px 6px; border-radius: 999px; background: #dcfce7; color: #166534; font-size: 12px; font-weight: 600; line-height: 16px; }
.alert-callout-tip__text { margin: 0; font-size: 13px; line-height: 19px; }
.alert-callout-tip__kbd { display: inline-block; min-width: 18px; padding: 0 5px; border: 1px solid var(--line, #e5e7eb); border-bottom-width: 2px; border-radius: 5px; background: var(--bg-2, #f4f5f7); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; line-height: 16px; text-align: center; }''',
        note="Green border and a chip label, no tinted body. The kbd styling shows how inline code or keys sit inside a callout without a second colour.",
    ),
    dict(
        id="callout-caution",
        name="Caution callout",
        family="Callout",
        tags=["callout", "caution", "warning", "code"],
        html=f'''<div class="alert-callout-caution" role="note">
  {_ico("warn", c="alert-callout-caution__icon", s=16)}
  <p class="alert-callout-caution__text"><strong>Caution.</strong> Running <code class="alert-callout-caution__code">migrate --force</code> drops rows that fail validation. Back up the table first.</p>
</div>''',
        css='''.alert-callout-caution { box-sizing: border-box; display: flex; align-items: flex-start; gap: 10px; width: 252px; padding: 12px 14px; border-radius: 10px; background: #fef3c7; color: #78350f; font: inherit; }
.alert-callout-caution__icon { flex: none; margin-top: 2px; color: #b45309; }
.alert-callout-caution__text { margin: 0; font-size: 13px; line-height: 19px; }
.alert-callout-caution__text strong { font-weight: 700; }
.alert-callout-caution__code { padding: 1px 5px; border-radius: 4px; background: #fde68a; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }''',
        note="Pastel amber fill with dark brown text (8:1 or better). The bold lead word replaces a heading so the callout stays one paragraph in a docs column.",
    ),
    # --------------------------------------------------------------- Compact
    dict(
        id="compact-line",
        name="Compact line",
        family="Compact",
        tags=["compact", "one-line", "fix", "warning"],
        html='''<div class="alert-compact-line" role="status">
  <span class="alert-compact-line__dot"></span>
  <p class="alert-compact-line__text">2 fields need attention before you publish</p>
  <button class="alert-compact-line__link" type="button">Show</button>
</div>''',
        css=f'''.alert-compact-line {{ box-sizing: border-box; display: flex; align-items: center; gap: 10px; width: 252px; height: 36px; padding: 0 4px 0 12px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }}
.alert-compact-line__dot {{ flex: none; width: 8px; height: 8px; border-radius: 50%; background: #d97706; }}
.alert-compact-line__text {{ flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.alert-compact-line__link {{ flex: none; height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-compact-line__link:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 12%, transparent); }}
.alert-compact-line__link:focus-visible {{ {_FOCUS} outline-offset: -2px; }}''',
        note="A 36px bar that sits above a form or table. The dot is the only status colour; the text truncates rather than wrapping so the bar never grows.",
    ),
    dict(
        id="compact-pill",
        name="Pill toast",
        family="Compact",
        tags=["compact", "pill", "copied", "dark"],
        html=f'''<div class="alert-compact-pill" role="status">
  {_ico("check", c="alert-compact-pill__icon", s=14)}
  <span class="alert-compact-pill__text">Link copied</span>
</div>''',
        css='''.alert-compact-pill { display: inline-flex; align-items: center; gap: 8px; height: 36px; padding: 0 14px 0 12px; border-radius: 999px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; box-shadow: 0 6px 16px -6px rgba(16, 24, 40, .35); }
.alert-compact-pill__icon { flex: none; stroke-width: 2.5; }
.alert-compact-pill__text { line-height: 1; }''',
        note="Two words and a check, centred at the bottom of the screen for a second or two. Nothing to click: if an action is needed, use a toast with a button instead.",
    ),
    dict(
        id="compact-field",
        name="Field error",
        family="Compact",
        tags=["compact", "field", "error", "inline"],
        html=f'''<p class="alert-compact-field" role="alert">
  {_ico("xcircle", c="alert-compact-field__icon", s=14)}
  <span class="alert-compact-field__text">Enter a valid email address, like name@company.com</span>
</p>''',
        css='''.alert-compact-field { display: flex; align-items: flex-start; gap: 6px; width: 252px; margin: 0; color: color-mix(in srgb, #dc2626 70%, var(--fg, #111318)); font: inherit; font-size: 12px; line-height: 16px; }
.alert-compact-field__icon { flex: none; margin-top: 1px; }
.alert-compact-field__text { min-width: 0; }''',
        note="Sits directly under the field it describes; point at it with aria-describedby from the input. The red is mixed 70/30 with the text colour, so it darkens on light and lightens on dark and stays above 4.5:1 on both.",
    ),
]
