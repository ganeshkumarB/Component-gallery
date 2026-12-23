"""Cards, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_card_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_card_model", _P(__file__).with_name("_card_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="card",
    name='Cards',
    short='Cards',
    prefix="card",
    blurb='Cards covered end to end: seven looks, static, link or selectable, vertical or horizontal, unavailable, loading and failed cards, and the edge cases real data hits.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)




LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "card"],
         html=(MODEL.render(L, {}, L["id"]) if "uid" in MODEL.render.__code__.co_varnames else MODEL.render(L, {})), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="empty-state",
        name="Empty state",
        family="Pattern",
        tags=["empty", "dashed", "cta"],
        html='''<div class="card-empty-state">
  <span class="card-empty-state__icon"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg></span>
  <h3 class="card-empty-state__title">No reports yet</h3>
  <p class="card-empty-state__text">Create one and it will show up here.</p>
  <button class="card-empty-state__button" type="button">New report</button>
</div>''',
        css='''.card-empty-state { box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 256px; padding: 14px 16px; border: 1px dashed var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); text-align: center; }
.card-empty-state__icon { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }
.card-empty-state__title { margin: 8px 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-empty-state__text { margin: 0 0 10px; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }
.card-empty-state__button { height: 30px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.card-empty-state__button:hover { background: var(--bg-2, #f4f5f7); }
.card-empty-state__button:active { background: var(--line, #e5e7eb); }
.card-empty-state__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Dashed border signals 'nothing here yet'. One action only; a second would compete with the message.",
    ),
    dict(
        id="pricing-plan",
        name="Pricing plan",
        family="Pattern",
        tags=["pricing", "features", "cta"],
        html='''<div class="card-pricing-plan">
  <p class="card-pricing-plan__plan">Team</p>
  <p class="card-pricing-plan__price"><strong>$24</strong> <span>per seat / month</span></p>
  <ul class="card-pricing-plan__list">
    <li><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>Unlimited projects</li>
    <li><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>Shared libraries</li>
    <li><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>90-day version history</li>
  </ul>
  <button class="card-pricing-plan__button" type="button">Start free trial</button>
</div>''',
        css='''.card-pricing-plan { box-sizing: border-box; width: 248px; padding: 14px 16px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 8px 24px -8px rgba(16, 24, 40, .18); }
.card-pricing-plan__plan { margin: 0; font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; color: var(--muted, #666e7b); }
.card-pricing-plan__price { display: flex; align-items: baseline; gap: 6px; margin: 2px 0 8px; }
.card-pricing-plan__price strong { font-size: 26px; font-weight: 600; line-height: 30px; letter-spacing: -.02em; }
.card-pricing-plan__price span { font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }
.card-pricing-plan__list { margin: 0 0 10px; padding: 0; list-style: none; font-size: 13px; line-height: 20px; }
.card-pricing-plan__list li { display: flex; align-items: center; gap: 8px; }
.card-pricing-plan__list svg { flex: none; color: var(--accent, #2f62e8); }
.card-pricing-plan__button { width: 100%; height: 30px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 13px; font-weight: 600; cursor: pointer; transition: filter .15s; }
.card-pricing-plan__button:hover { filter: brightness(.94); }
.card-pricing-plan__button:active { transform: translateY(1px); }
.card-pricing-plan__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Taller than the others by design (about 185px). Trim to two features if the grid is tight. For a full plan row with a billing switch, use Pricing cards.",
    ),
    dict(
        id="glass-on-gradient",
        name="Glass on gradient",
        family="Pattern",
        tags=["glass", "blur", "gradient"],
        html='''<div class="card-glass-on-gradient">
  <div class="card-glass-on-gradient__panel">
    <p class="card-glass-on-gradient__label">Workspace</p>
    <h3 class="card-glass-on-gradient__title">Northwind Studio</h3>
    <p class="card-glass-on-gradient__text">12 members · Pro · Renews 14 Jan</p>
  </div>
</div>''',
        css='''.card-glass-on-gradient { box-sizing: border-box; width: 280px; padding: 20px; border-radius: 16px; background: linear-gradient(135deg, #7c3aed 0%, #db2777 55%, #f59e0b 100%); }
.card-glass-on-gradient__panel { padding: 14px 16px; border: 1px solid rgba(255, 255, 255, .28); border-radius: 12px; background: rgba(15, 17, 21, .5); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); color: #fff; box-shadow: 0 8px 24px -8px rgba(0, 0, 0, .35); }
.card-glass-on-gradient__label { margin: 0 0 2px; font-size: 11px; font-weight: 600; line-height: 16px; letter-spacing: .06em; text-transform: uppercase; color: rgba(255, 255, 255, .8); }
.card-glass-on-gradient__title { margin: 0 0 4px; font-size: 15px; font-weight: 600; line-height: 20px; }
.card-glass-on-gradient__text { margin: 0; font-size: 12px; line-height: 16px; color: rgba(255, 255, 255, .85); }''',
        note="Smoked glass, not frosted white: white text stays above 7:1 wherever the gradient sits behind it. The gradient backdrop ships with the card so it is self-contained.",
    ),
    dict(
        id="profile-initials",
        name="Profile initials",
        family="Pattern",
        tags=["profile", "person", "actions"],
        html='''<div class="card-profile-initials">
  <div class="card-profile-initials__row">
    <span class="card-profile-initials__avatar" role="img" aria-label="Priya Nair">PN</span>
    <div class="card-profile-initials__who">
      <h3 class="card-profile-initials__name">Priya Nair</h3>
      <p class="card-profile-initials__role">Staff product designer</p>
    </div>
  </div>
  <div class="card-profile-initials__actions">
    <button class="card-profile-initials__button" type="button">Message</button>
    <button class="card-profile-initials__button card-profile-initials__button--primary" type="button">Follow</button>
  </div>
</div>''',
        css='''.card-profile-initials { box-sizing: border-box; width: 256px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-profile-initials__row { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.card-profile-initials__avatar { display: grid; flex: none; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 14px; font-weight: 600; }
.card-profile-initials__who { min-width: 0; }
.card-profile-initials__name { margin: 0; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-profile-initials__role { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-profile-initials__actions { display: flex; gap: 8px; }
.card-profile-initials__button { flex: 1; height: 30px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.card-profile-initials__button:hover { background: var(--bg-2, #f4f5f7); }
.card-profile-initials__button--primary { border-color: transparent; background: var(--fg, #111318); color: var(--bg, #fff); }
.card-profile-initials__button--primary:hover { background: var(--fg-hover, #2a2d36); }
.card-profile-initials__button:active { transform: translateY(1px); }
.card-profile-initials__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
    ),
    dict(
        id="file-tile",
        name="File tile",
        family="Pattern",
        tags=["file", "document", "size"],
        html='''<div class="card-file-tile">
  <span class="card-file-tile__type" aria-hidden="true">PDF</span>
  <div class="card-file-tile__body">
    <h3 class="card-file-tile__name">Q3-board-deck.pdf</h3>
    <p class="card-file-tile__meta">2.4 MB · Edited yesterday</p>
  </div>
</div>''',
        css='''.card-file-tile { box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 256px; padding: 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-file-tile__type { position: relative; display: grid; flex: none; place-items: center; width: 40px; height: 48px; border-radius: 6px 10px 6px 6px; background: #fee2e2; color: #991b1b; font-size: 10px; font-weight: 700; letter-spacing: .04em; overflow: hidden; }
.card-file-tile__type::before { content: ""; position: absolute; top: 0; right: 0; width: 12px; height: 12px; background: linear-gradient(225deg, var(--bg, #fff) 50%, #fca5a5 50%); }
.card-file-tile__body { min-width: 0; }
.card-file-tile__name { margin: 0; font-size: 14px; font-weight: 600; line-height: 20px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-file-tile__meta { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }''',
        note="The folded corner is a gradient on a pseudo-element; the file-type label is decorative because the extension is already in the name.",
    ),
    dict(
        id="testimonial-quote",
        name="Testimonial quote",
        family="Pattern",
        tags=["quote", "testimonial", "person"],
        html='''<figure class="card-testimonial-quote">
  <blockquote class="card-testimonial-quote__text">We replaced four spreadsheets with one board. Handoffs stopped slipping.</blockquote>
  <figcaption class="card-testimonial-quote__author">
    <span class="card-testimonial-quote__avatar" aria-hidden="true">LM</span>
    <span class="card-testimonial-quote__who"><strong>Luca Moretti</strong><span>Head of Operations</span></span>
  </figcaption>
</figure>''',
        css='''.card-testimonial-quote { position: relative; box-sizing: border-box; width: 272px; margin: 0; padding: 16px 16px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-testimonial-quote::before { content: "\\201C"; position: absolute; top: 4px; right: 14px; font-size: 48px; line-height: 1; font-weight: 600; color: var(--accent, #2f62e8); opacity: .35; }
.card-testimonial-quote__text { margin: 0 0 12px; padding-right: 24px; font-size: 14px; line-height: 20px; }
.card-testimonial-quote__author { display: flex; align-items: center; gap: 10px; }
.card-testimonial-quote__avatar { display: grid; flex: none; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 11px; font-weight: 600; }
.card-testimonial-quote__who { display: flex; flex-direction: column; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }
.card-testimonial-quote__who strong { font-weight: 600; color: var(--fg, #111318); }''',
    ),
    dict(
        id="stat-delta",
        name="Stat delta",
        family="Pattern",
        tags=["kpi", "number", "trend"],
        html='''<div class="card-stat-delta">
  <p class="card-stat-delta__label">Active users</p>
  <p class="card-stat-delta__value">24,318</p>
  <p class="card-stat-delta__delta"><span class="card-stat-delta__chip"><svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M7 7h10v10"/></svg><span class="card-stat-delta__sr">Up </span>12.4%</span> vs last 30 days</p>
</div>''',
        css='''.card-stat-delta { box-sizing: border-box; width: 240px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-stat-delta__label { margin: 0 0 6px; font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #666e7b); }
.card-stat-delta__value { margin: 0 0 8px; font-size: 28px; font-weight: 600; line-height: 32px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.card-stat-delta__delta { display: flex; align-items: center; gap: 6px; margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }
.card-stat-delta__chip { display: inline-flex; align-items: center; gap: 2px; padding: 1px 6px 1px 4px; border-radius: 999px; background: #dcfce7; color: #166534; font-weight: 600; }
.card-stat-delta__sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }''',
        note="The delta sits in a tinted chip so the green keeps 4.5:1 on both canvases; a bare green number fails on dark. The arrow is decoration, so hidden text says the direction: “Up 12.4%”.",
    ),
    dict(
        id="progress-bar",
        name="Progress bar",
        family="Pattern",
        tags=["progress", "storage", "meter"],
        html='''<div class="card-progress-bar">
  <div class="card-progress-bar__head">
    <h3 class="card-progress-bar__title">Storage used</h3>
    <span class="card-progress-bar__pct">68%</span>
  </div>
  <div class="card-progress-bar__track" role="progressbar" aria-label="Storage used" aria-valuenow="68" aria-valuemin="0" aria-valuemax="100"><span class="card-progress-bar__fill"></span></div>
  <p class="card-progress-bar__meta">34 GB of 50 GB · Upgrade for more</p>
</div>''',
        css='''.card-progress-bar { box-sizing: border-box; width: 256px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-progress-bar__head { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 10px; }
.card-progress-bar__title { margin: 0; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-progress-bar__pct { font-size: 13px; font-weight: 600; line-height: 20px; font-variant-numeric: tabular-nums; }
.card-progress-bar__track { height: 6px; border-radius: 3px; background: var(--bg-2, #f4f5f7); overflow: hidden; }
.card-progress-bar__fill { display: block; width: 68%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); }
.card-progress-bar__meta { margin: 8px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }''',
        note="Set the fill width and aria-valuenow together; the percentage text is the visible value, the role carries it for assistive tech.",
    ),
    dict(
        id="list-row",
        name="List row",
        family="Pattern",
        tags=["horizontal", "row", "chevron"],
        wide=True,
        html='''<div class="card-list-row">
  <span class="card-list-row__icon"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/></svg></span>
  <div class="card-list-row__body">
    <h3 class="card-list-row__title">Automations</h3>
    <p class="card-list-row__text">Trigger actions when a record changes. 3 rules running, last run 4 min ago.</p>
  </div>
  <svg class="card-list-row__chevron" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>
</div>''',
        css='''.card-list-row { box-sizing: border-box; display: flex; align-items: center; gap: 14px; width: 520px; max-width: 100%; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-list-row__icon { display: grid; flex: none; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); }
.card-list-row__body { flex: 1; min-width: 0; }
.card-list-row__title { margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-list-row__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-list-row__chevron { flex: none; color: var(--muted, #666e7b); }''',
        note="Description truncates to one line so rows stay the same height in a list. Wrap the row in a link or button when it navigates.",
    ),
    dict(
        id="notification",
        name="Notification",
        family="Pattern",
        tags=["toast", "dismiss", "comment"],
        html='''<div class="card-notification" role="status">
  <span class="card-notification__icon"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg></span>
  <div class="card-notification__body">
    <p class="card-notification__text"><strong>Amara Okafor</strong> commented on <strong>Billing redesign</strong></p>
    <p class="card-notification__time">12 minutes ago</p>
  </div>
  <button class="card-notification__dismiss" type="button" aria-label="Dismiss"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
</div>''',
        css='''.card-notification { box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 272px; padding: 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 4px 12px -4px rgba(16, 24, 40, .12); }
.card-notification__icon { display: grid; flex: none; place-items: center; width: 32px; height: 32px; border-radius: 8px; background: #e0e7ff; color: #3730a3; }
.card-notification__body { flex: 1; min-width: 0; }
.card-notification__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #666e7b); }
.card-notification__text strong { font-weight: 600; color: var(--fg, #111318); }
.card-notification__time { margin: 2px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }
.card-notification__dismiss { display: grid; flex: none; place-items: center; width: 24px; height: 24px; margin: -4px -4px 0 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }
.card-notification__dismiss:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.card-notification__dismiss:active { background: var(--line, #e5e7eb); }
.card-notification__dismiss:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Names and object are emphasised, the verb is muted: scanning a stack of these, the eye lands on who and what.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("card"):
    STYLES = list(STYLES) + _creative.CREATIVE["card"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("card"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["card"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
