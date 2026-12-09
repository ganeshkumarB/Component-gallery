"""Cards: twenty small, realistic product cards. See styles/SCHEMA.md for the rules."""

COMPONENT = dict(
    slug="card",
    name="Cards",
    prefix="card",
    blurb="Surfaces that group one thing: a stat, a task, a file, a person, a plan.",
    families=["Surface", "Outline", "Elevated", "Media", "Stat", "List", "Interactive"],
)

STYLES = [
    # ---------------------------------------------------------------- Surface
    dict(
        id="soft-surface",
        name="Soft surface",
        family="Surface",
        tags=["plain", "minimal", "tinted"],
        html='''<div class="card-soft-surface">
  <h3 class="card-soft-surface__title">Weekly digest</h3>
  <p class="card-soft-surface__text">Sent every Monday at 9:00 to 14 people.</p>
</div>''',
        css='''.card-soft-surface { box-sizing: border-box; width: 256px; padding: 16px; border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.card-soft-surface__title { margin: 0 0 4px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-soft-surface__text { margin: 0; font-size: 13px; line-height: 18px; color: color-mix(in srgb, var(--muted, #6b7280) 80%, var(--fg, #111318)); }''',
        note="No border or shadow: the tint alone separates it. Muted text is darkened slightly because grey-on-grey drops below 4.5:1.",
    ),
    dict(
        id="status-bar",
        name="Status bar",
        family="Surface",
        tags=["accent", "status", "incident"],
        html='''<div class="card-status-bar">
  <div class="card-status-bar__head">
    <h3 class="card-status-bar__title">Incident #4821</h3>
    <span class="card-status-bar__chip">Monitoring</span>
  </div>
  <p class="card-status-bar__text">Checkout latency back to normal. Watching for 30 min before closing.</p>
</div>''',
        css='''.card-status-bar { position: relative; box-sizing: border-box; width: 272px; padding: 14px 16px 14px 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-status-bar::before { content: ""; position: absolute; left: 8px; top: 12px; bottom: 12px; width: 4px; border-radius: 2px; background: var(--accent, #2f62e8); }
.card-status-bar__head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
.card-status-bar__title { margin: 0; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-status-bar__chip { flex: none; padding: 2px 8px; border-radius: 999px; background: #fef3c7; color: #92400e; font-size: 11px; font-weight: 600; line-height: 16px; }
.card-status-bar__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }''',
        note="The accent bar is a pseudo-element inset from the edge so it keeps the card's radius; swap its colour per status.",
    ),
    dict(
        id="skeleton-loading",
        name="Skeleton loading",
        family="Surface",
        tags=["loading", "placeholder", "motion"],
        html='''<div class="card-skeleton-loading" role="status" aria-busy="true" aria-label="Loading card">
  <div class="card-skeleton-loading__row">
    <span class="card-skeleton-loading__block card-skeleton-loading__block--avatar"></span>
    <span class="card-skeleton-loading__block card-skeleton-loading__block--title"></span>
  </div>
  <span class="card-skeleton-loading__block card-skeleton-loading__block--line"></span>
  <span class="card-skeleton-loading__block card-skeleton-loading__block--line card-skeleton-loading__block--short"></span>
</div>''',
        css='''.card-skeleton-loading { box-sizing: border-box; width: 256px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }
.card-skeleton-loading__row { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.card-skeleton-loading__block { display: block; border-radius: 6px; background: linear-gradient(90deg, var(--bg-2, #f4f5f7) 25%, var(--line, #e5e7eb) 50%, var(--bg-2, #f4f5f7) 75%); background-size: 200% 100%; animation: card-skeleton-loading-shimmer 1.4s ease-in-out infinite; }
.card-skeleton-loading__block--avatar { flex: none; width: 32px; height: 32px; border-radius: 50%; }
.card-skeleton-loading__block--title { width: 60%; height: 14px; }
.card-skeleton-loading__block--line { height: 10px; margin-top: 8px; }
.card-skeleton-loading__block--short { width: 70%; }
@keyframes card-skeleton-loading-shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
@media (prefers-reduced-motion: reduce) { .card-skeleton-loading__block { animation: none; background: var(--bg-2, #f4f5f7); } }''',
        note="role=status with aria-busy announces loading once; the shimmer becomes a still grey under reduced motion.",
    ),
    dict(
        id="empty-state",
        name="Empty state",
        family="Surface",
        tags=["empty", "dashed", "cta"],
        html='''<div class="card-empty-state">
  <span class="card-empty-state__icon"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg></span>
  <h3 class="card-empty-state__title">No reports yet</h3>
  <p class="card-empty-state__text">Create one and it will show up here.</p>
  <button class="card-empty-state__button" type="button">New report</button>
</div>''',
        css='''.card-empty-state { box-sizing: border-box; display: flex; flex-direction: column; align-items: center; width: 256px; padding: 14px 16px; border: 1px dashed var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); text-align: center; }
.card-empty-state__icon { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }
.card-empty-state__title { margin: 8px 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-empty-state__text { margin: 0 0 10px; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-empty-state__button { height: 30px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.card-empty-state__button:hover { background: var(--bg-2, #f4f5f7); }
.card-empty-state__button:active { background: var(--line, #e5e7eb); }
.card-empty-state__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Dashed border signals 'nothing here yet'. One action only; a second would compete with the message.",
    ),
    # ---------------------------------------------------------------- Outline
    dict(
        id="hairline-outline",
        name="Hairline outline",
        family="Outline",
        tags=["outline", "minimal", "meta"],
        html='''<div class="card-hairline-outline">
  <h3 class="card-hairline-outline__title">Billing redesign</h3>
  <p class="card-hairline-outline__text">Invoice list, payment methods and the new receipts page.</p>
  <p class="card-hairline-outline__meta"><span>Draft</span><span>Updated 2h ago</span><span>6 screens</span></p>
</div>''',
        css='''.card-hairline-outline { box-sizing: border-box; width: 256px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-hairline-outline__title { margin: 0 0 4px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-hairline-outline__text { margin: 0 0 10px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.card-hairline-outline__meta { display: flex; flex-wrap: wrap; gap: 4px 0; margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-hairline-outline__meta span + span::before { content: "·"; margin: 0 6px; }''',
    ),
    dict(
        id="brutalist-offset",
        name="Brutalist offset",
        family="Outline",
        tags=["brutalist", "bold", "mono"],
        html='''<div class="card-brutalist-offset">
  <span class="card-brutalist-offset__tag">New</span>
  <h3 class="card-brutalist-offset__title">Design tokens v2</h3>
  <p class="card-brutalist-offset__text">Semantic colour, spacing and type scales. Breaking change.</p>
</div>''',
        css='''.card-brutalist-offset { box-sizing: border-box; width: 248px; padding: 16px; border: 2px solid var(--fg, #111318); background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 6px 6px 0 var(--fg, #111318); }
.card-brutalist-offset__tag { display: inline-block; margin-bottom: 10px; padding: 1px 6px; border: 2px solid var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 600; line-height: 16px; text-transform: uppercase; letter-spacing: .06em; }
.card-brutalist-offset__title { margin: 0 0 4px; font-size: 16px; font-weight: 700; line-height: 20px; letter-spacing: -.01em; }
.card-brutalist-offset__text { margin: 0; font-size: 13px; line-height: 18px; }''',
        note="Hard offset shadow, no radius, body text in full ink. Leave 8px of room on the right and bottom for the shadow.",
    ),
    dict(
        id="footer-actions",
        name="Footer actions",
        family="Outline",
        tags=["actions", "footer", "approve"],
        html='''<div class="card-footer-actions">
  <div class="card-footer-actions__body">
    <h3 class="card-footer-actions__title">Access request</h3>
    <p class="card-footer-actions__text">Jonas Weber asked for edit access to the Q3 workspace.</p>
  </div>
  <div class="card-footer-actions__footer">
    <button class="card-footer-actions__button" type="button">Decline</button>
    <button class="card-footer-actions__button card-footer-actions__button--primary" type="button">Approve</button>
  </div>
</div>''',
        css='''.card-footer-actions { box-sizing: border-box; width: 272px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }
.card-footer-actions__body { padding: 14px 16px; }
.card-footer-actions__title { margin: 0 0 4px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-footer-actions__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.card-footer-actions__footer { display: flex; justify-content: flex-end; gap: 8px; padding: 10px 12px; border-top: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); }
.card-footer-actions__button { height: 30px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.card-footer-actions__button:hover { background: var(--bg-2, #f4f5f7); }
.card-footer-actions__button--primary { border-color: transparent; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.card-footer-actions__button--primary:hover { filter: brightness(.94); background: var(--accent, #2f62e8); }
.card-footer-actions__button:active { transform: translateY(1px); }
.card-footer-actions__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The tinted footer separates the decision from the content. Primary action sits last, reading order matches the usual confirm position.",
    ),
    # ---------------------------------------------------------------- Elevated
    dict(
        id="layered-shadow",
        name="Layered shadow",
        family="Elevated",
        tags=["shadow", "depth", "release"],
        html='''<div class="card-layered-shadow">
  <span class="card-layered-shadow__icon"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="M12 22V12M3.3 7l8.7 5 8.7-5"/></svg></span>
  <h3 class="card-layered-shadow__title">Release 4.2 shipped</h3>
  <p class="card-layered-shadow__text">Rolled out to 100% of workspaces. No regressions in the first hour.</p>
</div>''',
        css='''.card-layered-shadow { box-sizing: border-box; width: 256px; padding: 16px; border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 1px 2px rgba(16, 24, 40, .06), 0 4px 12px rgba(16, 24, 40, .08), 0 16px 32px -12px rgba(16, 24, 40, .16); }
.card-layered-shadow__icon { display: grid; place-items: center; width: 32px; height: 32px; margin-bottom: 12px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); }
.card-layered-shadow__title { margin: 0 0 4px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-layered-shadow__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }''',
        note="Three shadows at increasing blur read as one soft lift; the 1px ring keeps the edge visible on dark canvases where shadows disappear.",
    ),
    dict(
        id="pricing-plan",
        name="Pricing plan",
        family="Elevated",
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
.card-pricing-plan__plan { margin: 0; font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; color: var(--muted, #6b7280); }
.card-pricing-plan__price { display: flex; align-items: baseline; gap: 6px; margin: 2px 0 8px; }
.card-pricing-plan__price strong { font-size: 26px; font-weight: 600; line-height: 30px; letter-spacing: -.02em; }
.card-pricing-plan__price span { font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-pricing-plan__list { margin: 0 0 10px; padding: 0; list-style: none; font-size: 13px; line-height: 20px; }
.card-pricing-plan__list li { display: flex; align-items: center; gap: 8px; }
.card-pricing-plan__list svg { flex: none; color: var(--accent, #2f62e8); }
.card-pricing-plan__button { width: 100%; height: 30px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 13px; font-weight: 600; cursor: pointer; transition: filter .15s; }
.card-pricing-plan__button:hover { filter: brightness(.94); }
.card-pricing-plan__button:active { transform: translateY(1px); }
.card-pricing-plan__button:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Taller than the others by design (about 185px). Trim to two features if the grid is tight.",
    ),
    dict(
        id="glass-on-gradient",
        name="Glass on gradient",
        family="Elevated",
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
    # ---------------------------------------------------------------- Media
    dict(
        id="gradient-cover",
        name="Gradient cover",
        family="Media",
        tags=["cover", "gradient", "project"],
        html='''<div class="card-gradient-cover">
  <div class="card-gradient-cover__cover"><span class="card-gradient-cover__chip">Prototype</span></div>
  <div class="card-gradient-cover__body">
    <h3 class="card-gradient-cover__title">Onboarding flow v3</h3>
    <p class="card-gradient-cover__meta">Edited yesterday · 8 frames</p>
  </div>
</div>''',
        css='''.card-gradient-cover { box-sizing: border-box; width: 256px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }
.card-gradient-cover__cover { position: relative; height: 72px; background: linear-gradient(135deg, #0f766e 0%, #1d4ed8 100%); }
.card-gradient-cover__cover::after { content: ""; position: absolute; inset: 0; background: repeating-linear-gradient(135deg, rgba(255, 255, 255, .08) 0 2px, transparent 2px 12px); }
.card-gradient-cover__chip { position: absolute; left: 10px; bottom: 10px; z-index: 1; padding: 2px 8px; border-radius: 999px; background: rgba(15, 17, 21, .55); color: #fff; font-size: 11px; font-weight: 600; line-height: 16px; }
.card-gradient-cover__body { padding: 12px 14px 14px; }
.card-gradient-cover__title { margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-gradient-cover__meta { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }''',
        note="The cover is pure CSS: a two-stop gradient plus a faint diagonal stripe so it reads as a thumbnail, not a colour block.",
    ),
    dict(
        id="profile-initials",
        name="Profile initials",
        family="Media",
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
.card-profile-initials__role { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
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
        family="Media",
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
.card-file-tile__meta { margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }''',
        note="The folded corner is a gradient on a pseudo-element; the file-type label is decorative because the extension is already in the name.",
    ),
    dict(
        id="testimonial-quote",
        name="Testimonial quote",
        family="Media",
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
.card-testimonial-quote__who { display: flex; flex-direction: column; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-testimonial-quote__who strong { font-weight: 600; color: var(--fg, #111318); }''',
    ),
    # ---------------------------------------------------------------- Stat
    dict(
        id="stat-delta",
        name="Stat delta",
        family="Stat",
        tags=["kpi", "number", "trend"],
        html='''<div class="card-stat-delta">
  <p class="card-stat-delta__label">Active users</p>
  <p class="card-stat-delta__value">24,318</p>
  <p class="card-stat-delta__delta"><span class="card-stat-delta__chip"><svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M7 7h10v10"/></svg>12.4%</span> vs last 30 days</p>
</div>''',
        css='''.card-stat-delta { box-sizing: border-box; width: 240px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-stat-delta__label { margin: 0 0 6px; font-size: 12px; font-weight: 500; line-height: 16px; color: var(--muted, #6b7280); }
.card-stat-delta__value { margin: 0 0 8px; font-size: 28px; font-weight: 600; line-height: 32px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.card-stat-delta__delta { display: flex; align-items: center; gap: 6px; margin: 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-stat-delta__chip { display: inline-flex; align-items: center; gap: 2px; padding: 1px 6px 1px 4px; border-radius: 999px; background: #dcfce7; color: #166534; font-weight: 600; }''',
        note="The delta sits in a tinted chip so the green keeps 4.5:1 on both canvases; a bare green number fails on dark.",
    ),
    dict(
        id="progress-bar",
        name="Progress bar",
        family="Stat",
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
.card-progress-bar__meta { margin: 8px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }''',
        note="Set the fill width and aria-valuenow together; the percentage text is the visible value, the role carries it for assistive tech.",
    ),
    # ---------------------------------------------------------------- List
    dict(
        id="list-row",
        name="List row",
        family="List",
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
        css='''.card-list-row { box-sizing: border-box; display: flex; align-items: center; gap: 14px; width: 520px; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); }
.card-list-row__icon { display: grid; flex: none; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); }
.card-list-row__body { flex: 1; min-width: 0; }
.card-list-row__title { margin: 0 0 2px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-list-row__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-list-row__chevron { flex: none; color: var(--muted, #6b7280); }''',
        note="Description truncates to one line so rows stay the same height in a list. Wrap the row in a link or button when it navigates.",
    ),
    dict(
        id="notification",
        name="Notification",
        family="List",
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
.card-notification__text { margin: 0; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.card-notification__text strong { font-weight: 600; color: var(--fg, #111318); }
.card-notification__time { margin: 2px 0 0; font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }
.card-notification__dismiss { display: grid; flex: none; place-items: center; width: 24px; height: 24px; margin: -4px -4px 0 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.card-notification__dismiss:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.card-notification__dismiss:active { background: var(--line, #e5e7eb); }
.card-notification__dismiss:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Names and object are emphasised, the verb is muted: scanning a stack of these, the eye lands on who and what.",
    ),
    # ---------------------------------------------------------------- Interactive
    dict(
        id="task-checkbox",
        name="Task checkbox",
        family="Interactive",
        tags=["task", "checkbox", "todo"],
        html='''<label class="card-task-checkbox">
  <input class="card-task-checkbox__input" type="checkbox">
  <span class="card-task-checkbox__box"><svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg></span>
  <span class="card-task-checkbox__body">
    <span class="card-task-checkbox__title">Review Q3 roadmap draft</span>
    <span class="card-task-checkbox__meta">Due Friday · Design</span>
  </span>
</label>''',
        css='''.card-task-checkbox { box-sizing: border-box; display: flex; align-items: flex-start; gap: 12px; width: 256px; padding: 14px 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); cursor: pointer; transition: background-color .15s, border-color .15s; }
.card-task-checkbox:hover { background: var(--bg-2, #f4f5f7); }
.card-task-checkbox__input { position: absolute; width: 1px; height: 1px; margin: 0; opacity: 0; pointer-events: none; }
.card-task-checkbox__box { display: grid; flex: none; place-items: center; width: 18px; height: 18px; margin-top: 1px; border: 2px solid var(--muted, #6b7280); border-radius: 5px; color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.card-task-checkbox__box svg { opacity: 0; }
.card-task-checkbox__input:checked + .card-task-checkbox__box { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.card-task-checkbox__input:checked + .card-task-checkbox__box svg { opacity: 1; }
.card-task-checkbox__input:focus-visible + .card-task-checkbox__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.card-task-checkbox__body { display: flex; flex-direction: column; min-width: 0; }
.card-task-checkbox__title { font-size: 14px; font-weight: 600; line-height: 20px; transition: color .15s; }
.card-task-checkbox__meta { font-size: 12px; line-height: 16px; color: color-mix(in srgb, var(--muted, #6b7280) 80%, var(--fg, #111318)); }
.card-task-checkbox:has(.card-task-checkbox__input:checked) { border-color: var(--line, #e5e7eb); }
.card-task-checkbox:has(.card-task-checkbox__input:checked) .card-task-checkbox__title { color: var(--muted, #6b7280); text-decoration: line-through; }''',
        note="The whole card is the label, so the click target is the card. The real input stays in the DOM (visually hidden) for keyboard and screen readers.",
    ),
    dict(
        id="hover-lift",
        name="Hover lift",
        family="Interactive",
        tags=["link", "hover", "lift"],
        html='''<a class="card-hover-lift" href="#">
  <h3 class="card-hover-lift__title">Component library</h3>
  <p class="card-hover-lift__text">142 components, 18 updated this week.</p>
  <span class="card-hover-lift__cta">Open library <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
</a>''',
        css='''.card-hover-lift { box-sizing: border-box; display: block; width: 256px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); text-decoration: none; transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }
.card-hover-lift:hover { transform: translateY(-2px); border-color: transparent; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 12px 24px -10px rgba(16, 24, 40, .25); }
.card-hover-lift:active { transform: translateY(0); }
.card-hover-lift:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.card-hover-lift__title { margin: 0 0 4px; font-size: 14px; font-weight: 600; line-height: 20px; }
.card-hover-lift__text { margin: 0 0 12px; font-size: 13px; line-height: 18px; color: var(--muted, #6b7280); }
.card-hover-lift__cta { display: inline-flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 600; line-height: 16px; color: var(--accent, #2f62e8); }
.card-hover-lift__cta svg { transition: transform .18s ease; }
.card-hover-lift:hover .card-hover-lift__cta svg { transform: translateX(2px); }
@media (prefers-reduced-motion: reduce) { .card-hover-lift, .card-hover-lift__cta svg { transition: none; } .card-hover-lift:hover { transform: none; } }''',
        note="One link wraps the card, so the whole surface is the target and the focus ring follows the card edge. The arrow nudges 2px on hover to confirm it is live.",
    ),
]
