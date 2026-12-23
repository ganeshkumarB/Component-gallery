"""Alerts & toasts, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_alert_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_alert_model", _P(__file__).with_name("_alert_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="alert",
    name='Alerts & toasts',
    short='Alerts',
    prefix="alert",
    blurb='Alerts covered end to end: seven looks, four tones that never rest on colour alone, stacked or one line, announced or not, and the edge cases real products hit.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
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


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "alert"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="success-check",
        name="Success check",
        family="Pattern",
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
        id="banner-maintenance",
        name="Maintenance banner",
        family="Pattern",
        tags=["banner", "maintenance", "warning", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-maintenance" role="status">
  <span class="alert-banner-maintenance__icon">{_ico("wrench", s=16)}</span>
  <p class="alert-banner-maintenance__text"><strong>Scheduled maintenance</strong> Saturday 14 Dec, 02:00 to 04:00 UTC. Reports and exports will be unavailable. <button class="alert-banner-maintenance__link" type="button">See what is affected</button></p>
</div>''',
        css=f'''.alert-banner-maintenance {{ box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 560px; max-width: 100%; padding: 12px 16px; border-top: 1px solid #fcd34d; border-bottom: 1px solid #fcd34d; background: #fef3c7; color: #78350f; font: inherit; }}
.alert-banner-maintenance__icon {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 8px; background: #fde68a; color: #78350f; }}
.alert-banner-maintenance__text {{ margin: 0; padding-top: 4px; font-size: 13px; line-height: 20px; }}
.alert-banner-maintenance__text strong {{ font-weight: 600; }}
.alert-banner-maintenance__link {{ display: inline; padding: 0; border: 0; background: none; color: inherit; font: inherit; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
.alert-banner-maintenance__link:hover {{ text-decoration-thickness: 2px; color: #92400e; }}
.alert-banner-maintenance__link:focus-visible {{ {_FOCUS} border-radius: 2px; outline-color: #2f62e8; }}''',
        note="Full-width strip with top and bottom hairlines only, so it docks under an app header. The link is a real button styled as text: it opens a panel, it does not navigate.",
    ),
    dict(
        id="banner-offline",
        name="Offline banner",
        family="Pattern",
        tags=["banner", "offline", "danger", "wide"],
        wide=True,
        html=f'''<div class="alert-banner-offline" role="alert">
  {_ico("wifioff", c="alert-banner-offline__icon", s=18)}
  <p class="alert-banner-offline__text"><strong>You are offline.</strong> Edits are saved on this device and will sync when the connection returns.</p>
  <span class="alert-banner-offline__state"><span class="alert-banner-offline__dot"></span>Reconnecting</span>
</div>''',
        css='''.alert-banner-offline { box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 560px; max-width: 100%; min-height: 48px; padding: 10px 16px; border-bottom: 2px solid #fca5a5; background: #fee2e2; color: #7f1d1d; font: inherit; }
.alert-banner-offline__icon { flex: none; color: #b91c1c; }
.alert-banner-offline__text { flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }
.alert-banner-offline__text strong { font-weight: 600; }
.alert-banner-offline__state { display: inline-flex; flex: none; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; line-height: 16px; white-space: nowrap; }
.alert-banner-offline__dot { width: 8px; height: 8px; border-radius: 50%; background: #b91c1c; animation: alert-banner-offline-pulse 1.4s ease-in-out infinite; }
@keyframes alert-banner-offline-pulse { 0%, 100% { opacity: 1; } 50% { opacity: .3; } }
@media (prefers-reduced-motion: reduce) { .alert-banner-offline__dot { animation: none; } }''',
        note="role=alert because the state changes what people can do. The pulsing dot shows the app is still trying; under reduced motion it becomes a still dot and the word carries the meaning.",
    ),
    dict(
        id="toast-progress",
        name="Countdown toast",
        family="Pattern",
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
.alert-toast-progress__text {{ margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.alert-toast-progress__action {{ flex: none; height: 32px; padding: 0 10px; border: 0; border-radius: 7px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}
.alert-toast-progress__action:hover {{ background: var(--bg-2, #f4f5f7); }}
.alert-toast-progress__action:focus-visible {{ {_FOCUS} outline-offset: -2px; }}
.alert-toast-progress__bar {{ display: block; height: 3px; background: var(--accent, #2f62e8); transform-origin: left; animation: alert-toast-progress-drain 6s linear forwards; }}
.alert-toast-progress:hover .alert-toast-progress__bar, .alert-toast-progress:focus-within .alert-toast-progress__bar {{ animation-play-state: paused; }}
@keyframes alert-toast-progress-drain {{ to {{ transform: scaleX(0); }} }}
@media (prefers-reduced-motion: reduce) {{ .alert-toast-progress__bar {{ animation: none; }} }}''',
        note="The bar drains over 6 seconds and stops while the pointer or focus is on the toast, so there's time to reach View (WCAG 2.2.1). Remove the toast on the bar's animationend rather than a separate timer, and the pause comes for free. Under reduced motion the bar stays full and never ends: keep the toast until it's closed, or use a longer timeout.",
    ),
    dict(
        id="toast-stack",
        name="Stacked toasts",
        family="Pattern",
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
.alert-toast-stack__icon { flex: none; color: var(--muted, #666e7b); }
.alert-toast-stack__text { flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }
.alert-toast-stack__text strong { font-weight: 600; color: var(--fg, #111318); }
.alert-toast-stack__count { flex: none; padding: 1px 7px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 11px; font-weight: 600; line-height: 16px; }''',
        note="Two ghost cards peek out above the live one, so people know more are waiting without reading them all. Only the front toast is a live region.",
    ),
    dict(
        id="toast-medallion",
        name="Icon medallion",
        family="Pattern",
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
.alert-toast-medallion__text { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }''',
        note="The medallion hangs half outside the card, ringed in the canvas colour so it reads as a seal rather than a stuck-on icon. Leave 16px of room on the left for it.",
    ),
    dict(
        id="compact-pill",
        name="Pill toast",
        family="Pattern",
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
        family="Pattern",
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

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("alert"):
    STYLES = list(STYLES) + _creative.CREATIVE["alert"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
