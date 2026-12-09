"""Avatars: twenty ways to show a person, team or system without a photo. See styles/SCHEMA.md."""

COMPONENT = dict(
    slug="avatar",
    name="Avatars",
    prefix="avatar",
    blurb="Initials, shapes, status and stacks for people, teams and bots. No photos needed.",
    families=["Initials", "Shape", "Status", "Group", "Placeholder", "Decorated"],
)

STYLES = [
    # ---------------------------------------------------------------- Initials
    dict(
        id="soft-tint",
        name="Soft tint",
        family="Initials",
        tags=["initials", "tint", "default"],
        html='<span class="avatar-soft-tint" role="img" aria-label="Priya Nair">PN</span>',
        css='''.avatar-soft-tint { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }''',
        note="Indigo-100 on indigo-800 reads at 8:1 on both canvases. Hash the name to pick from a handful of such pairs so one person keeps one colour.",
    ),
    dict(
        id="solid-accent",
        name="Solid accent",
        family="Initials",
        tags=["initials", "solid", "accent"],
        html='<span class="avatar-solid-accent" role="img" aria-label="Jonas Weber">JW</span>',
        css='''.avatar-solid-accent { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }''',
    ),
    dict(
        id="gradient-initials",
        name="Gradient initials",
        family="Initials",
        tags=["initials", "gradient", "brand"],
        html='<span class="avatar-gradient-initials" role="img" aria-label="Amara Okafor">AO</span>',
        css='''.avatar-gradient-initials { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #4f46e5 0%, #0e7490 100%); color: #fff; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; text-shadow: 0 1px 1px rgba(0, 0, 0, .15); }''',
        note="Both gradient stops are dark enough for white text (over 5:1 at either end), so the letters never fall into a light patch.",
    ),
    dict(
        id="team-monogram",
        name="Team monogram",
        family="Initials",
        tags=["team", "org", "square"],
        html='<span class="avatar-team-monogram" role="img" aria-label="Northwind Studio">N</span>',
        css='''.avatar-team-monogram { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 18px; font-weight: 600; line-height: 1; }''',
        note="Teams and workspaces get a rounded square with a single letter; people keep circles. The shape alone tells them apart in a list.",
    ),
    # ---------------------------------------------------------------- Shape
    dict(
        id="rounded-square",
        name="Rounded square",
        family="Shape",
        tags=["square", "initials", "compact"],
        html='<span class="avatar-rounded-square" role="img" aria-label="Mei Tanaka">MT</span>',
        css='''.avatar-rounded-square { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: #fce7f3; color: #9d174d; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }''',
    ),
    dict(
        id="hexagon-clip",
        name="Hexagon clip",
        family="Shape",
        tags=["hexagon", "clip-path", "initials"],
        html='<span class="avatar-hexagon-clip" role="img" aria-label="Sofia Alvarez">SA</span>',
        css='''.avatar-hexagon-clip { display: inline-grid; place-items: center; width: 44px; height: 44px; background: #ccfbf1; color: #115e59; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; clip-path: polygon(50% 0, 95% 25%, 95% 75%, 50% 100%, 5% 75%, 5% 25%); }''',
        note="clip-path removes the box, so outline-based focus rings vanish; if this becomes interactive, put the ring on a wrapper.",
    ),
    dict(
        id="size-scale",
        name="Size scale",
        family="Shape",
        tags=["sizes", "scale", "initials"],
        html='''<div class="avatar-size-scale">
  <span class="avatar-size-scale__item avatar-size-scale__item--xs" role="img" aria-label="Priya Nair, 24 pixels">PN</span>
  <span class="avatar-size-scale__item avatar-size-scale__item--sm" role="img" aria-label="Priya Nair, 32 pixels">PN</span>
  <span class="avatar-size-scale__item avatar-size-scale__item--md" role="img" aria-label="Priya Nair, 48 pixels">PN</span>
  <span class="avatar-size-scale__item avatar-size-scale__item--lg" role="img" aria-label="Priya Nair, 64 pixels">PN</span>
</div>''',
        css='''.avatar-size-scale { display: inline-flex; align-items: center; gap: 12px; }
.avatar-size-scale__item { display: inline-grid; place-items: center; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-size-scale__item--xs { width: 24px; height: 24px; font-size: 10px; }
.avatar-size-scale__item--sm { width: 32px; height: 32px; font-size: 12px; }
.avatar-size-scale__item--md { width: 48px; height: 48px; font-size: 16px; }
.avatar-size-scale__item--lg { width: 64px; height: 64px; font-size: 22px; }''',
        note="Letters sit at roughly 36% of the diameter. The 24px step is for dense tables and inline mentions; 64px for profile headers.",
    ),
    # ---------------------------------------------------------------- Status
    dict(
        id="online-dot",
        name="Online dot",
        family="Status",
        tags=["status", "online", "presence"],
        html='''<span class="avatar-online-dot">
  <span class="avatar-online-dot__face" role="img" aria-label="Jonas Weber">JW</span>
  <span class="avatar-online-dot__dot" role="img" aria-label="Online"></span>
</span>''',
        css='''.avatar-online-dot { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-online-dot__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-online-dot__dot { position: absolute; right: 0; bottom: 0; width: 11px; height: 11px; border-radius: 50%; background: #16a34a; box-shadow: 0 0 0 2px var(--bg, #fff); }''',
        note="The 2px ring is the canvas colour (--bg), so the dot looks punched out of the avatar on light and dark alike.",
    ),
    dict(
        id="presence-set",
        name="Presence set",
        family="Status",
        tags=["status", "away", "busy", "offline"],
        html='''<div class="avatar-presence-set">
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Priya Nair">PN</span><span class="avatar-presence-set__dot avatar-presence-set__dot--online" role="img" aria-label="Online"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Jonas Weber">JW</span><span class="avatar-presence-set__dot avatar-presence-set__dot--away" role="img" aria-label="Away"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Amara Okafor">AO</span><span class="avatar-presence-set__dot avatar-presence-set__dot--busy" role="img" aria-label="Busy"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Luca Moretti">LM</span><span class="avatar-presence-set__dot avatar-presence-set__dot--offline" role="img" aria-label="Offline"></span></span>
</div>''',
        css='''.avatar-presence-set { display: inline-flex; gap: 16px; }
.avatar-presence-set__item { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-presence-set__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.avatar-presence-set__dot { position: absolute; right: 0; bottom: 0; box-sizing: border-box; width: 11px; height: 11px; border-radius: 50%; box-shadow: 0 0 0 2px var(--bg, #fff); }
.avatar-presence-set__dot--online { background: #16a34a; }
.avatar-presence-set__dot--away { background: #f59e0b; }
.avatar-presence-set__dot--busy { background: #dc2626; }
.avatar-presence-set__dot--busy::after { content: ""; position: absolute; left: 2px; right: 2px; top: 4.5px; height: 2px; border-radius: 1px; background: #fff; }
.avatar-presence-set__dot--offline { background: var(--bg, #fff); border: 2px solid var(--muted, #6b7280); }''',
        note="Busy carries a bar and offline is hollow, so the four states are not colour-only. Each dot has its own accessible name.",
    ),
    dict(
        id="selected-check",
        name="Selected check",
        family="Status",
        tags=["selected", "check", "overlay"],
        html='''<span class="avatar-selected-check" role="img" aria-label="Mei Tanaka, selected">
  <span class="avatar-selected-check__face" aria-hidden="true">MT</span>
  <span class="avatar-selected-check__overlay"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg></span>
</span>''',
        css='''.avatar-selected-check { position: relative; display: inline-block; width: 40px; height: 40px; border-radius: 50%; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.avatar-selected-check__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: #fce7f3; color: #9d174d; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-selected-check__overlay { position: absolute; inset: 0; display: grid; place-items: center; border-radius: 50%; background: rgba(47, 98, 232, .78); color: #fff; }''',
        note="Ring plus a tinted overlay with a check: the selection survives at a glance and the check is readable over any underlying tint.",
    ),
    # ---------------------------------------------------------------- Group
    dict(
        id="stack-overflow",
        name="Stack overflow",
        family="Group",
        tags=["group", "stack", "counter"],
        html='''<div class="avatar-stack-overflow" role="group" aria-label="Assigned to 6 people">
  <span class="avatar-stack-overflow__item" role="img" aria-label="Priya Nair">PN</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--b" role="img" aria-label="Jonas Weber">JW</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--c" role="img" aria-label="Amara Okafor">AO</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--more" aria-label="3 more people">+3</span>
</div>''',
        css='''.avatar-stack-overflow { display: inline-flex; padding-left: 8px; }
.avatar-stack-overflow__item { display: inline-grid; place-items: center; box-sizing: border-box; width: 36px; height: 36px; margin-left: -8px; border: 2px solid var(--bg, #fff); border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 12px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-stack-overflow__item--b { background: #fce7f3; color: #9d174d; }
.avatar-stack-overflow__item--c { background: #ccfbf1; color: #115e59; }
.avatar-stack-overflow__item--more { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; }''',
        note="Overlap is a quarter of the size and the 2px border is the canvas colour, so the stack reads as separate coins. Show at most three before the counter.",
    ),
    dict(
        id="name-row",
        name="Name row",
        family="Group",
        tags=["list", "name", "role"],
        html='''<div class="avatar-name-row">
  <span class="avatar-name-row__face" aria-hidden="true">LM</span>
  <span class="avatar-name-row__text">
    <span class="avatar-name-row__name">Luca Moretti</span>
    <span class="avatar-name-row__role">Head of Operations</span>
  </span>
</div>''',
        css='''.avatar-name-row { display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); }
.avatar-name-row__face { display: inline-grid; flex: none; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: #ffedd5; color: #9a3412; font-size: 13px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-name-row__text { display: flex; flex-direction: column; min-width: 0; }
.avatar-name-row__name { font-size: 14px; font-weight: 600; line-height: 18px; }
.avatar-name-row__role { font-size: 12px; line-height: 16px; color: var(--muted, #6b7280); }''',
        note="The initials are aria-hidden here because the visible name already carries the accessible label.",
    ),
    # ---------------------------------------------------------------- Placeholder
    dict(
        id="silhouette",
        name="Silhouette",
        family="Placeholder",
        tags=["placeholder", "unknown", "grey"],
        html='''<span class="avatar-silhouette" role="img" aria-label="Unknown user">
  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
</span>''',
        css='''.avatar-silhouette { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }''',
        note="For users with no name yet (pending invites, deleted accounts). The inset hairline keeps it visible on a matching surface.",
    ),
    dict(
        id="bot-mark",
        name="Bot mark",
        family="Placeholder",
        tags=["bot", "system", "geometric"],
        html='''<span class="avatar-bot-mark" role="img" aria-label="Assistant bot">
  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 14h.01M15 14h.01"/></svg>
</span>''',
        css='''.avatar-bot-mark { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #fff); }''',
        note="Square plus a line-drawn mark says 'system' next to round human avatars. Give automations a consistent mark across the product.",
    ),
    dict(
        id="pixel-face",
        name="Pixel face",
        family="Placeholder",
        tags=["pixel", "retro", "fun"],
        html='''<span class="avatar-pixel-face" role="img" aria-label="Pixel avatar">
  <span class="avatar-pixel-face__px" aria-hidden="true"></span>
</span>''',
        css='''.avatar-pixel-face { position: relative; display: inline-block; width: 40px; height: 40px; padding: 4px; box-sizing: border-box; background: #fcd9b6; image-rendering: pixelated; overflow: hidden; }
.avatar-pixel-face__px { position: absolute; left: 4px; top: 4px; width: 4px; height: 4px; background: #3b2a1e; box-shadow: 4px 0 0 #3b2a1e, 8px 0 0 #3b2a1e, 12px 0 0 #3b2a1e, 16px 0 0 #3b2a1e, 20px 0 0 #3b2a1e, 24px 0 0 #3b2a1e, 28px 0 0 #3b2a1e, 0 4px 0 #3b2a1e, 28px 4px 0 #3b2a1e, 8px 12px 0 #1f2937, 20px 12px 0 #1f2937, 12px 20px 0 #b4463e, 16px 20px 0 #b4463e, 0 24px 0 #2563eb, 4px 24px 0 #2563eb, 24px 24px 0 #2563eb, 28px 24px 0 #2563eb, 0 28px 0 #2563eb, 4px 28px 0 #2563eb, 8px 28px 0 #2563eb, 20px 28px 0 #2563eb, 24px 28px 0 #2563eb, 28px 28px 0 #2563eb; }''',
        note="An 8x8 grid of 4px squares drawn with one element and a box-shadow list: hair, eyes, mouth and shirt. Change the shirt colour per user for cheap variety.",
    ),
    # ---------------------------------------------------------------- Decorated
    dict(
        id="story-ring",
        name="Story ring",
        family="Decorated",
        tags=["ring", "gradient", "unread"],
        html='''<span class="avatar-story-ring">
  <span class="avatar-story-ring__face" role="img" aria-label="Sofia Alvarez, new update">SA</span>
</span>''',
        css='''.avatar-story-ring { display: inline-grid; place-items: center; width: 44px; height: 44px; padding: 2px; box-sizing: border-box; border-radius: 50%; background: conic-gradient(from 210deg, #f59e0b, #db2777, #7c3aed, #f59e0b); }
.avatar-story-ring__face { display: grid; place-items: center; width: 100%; height: 100%; border: 2px solid var(--bg, #fff); border-radius: 50%; background: #ccfbf1; color: #115e59; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-sizing: border-box; }''',
        note="The gap between ring and face is a 2px border in the canvas colour, so it works on dark without a second variable.",
    ),
    dict(
        id="badge-count",
        name="Badge count",
        family="Decorated",
        tags=["badge", "count", "unread"],
        html='''<span class="avatar-badge-count">
  <span class="avatar-badge-count__face" role="img" aria-label="Amara Okafor">AO</span>
  <span class="avatar-badge-count__badge" aria-label="4 unread messages">4</span>
</span>''',
        css='''.avatar-badge-count { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-badge-count__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: #ffedd5; color: #9a3412; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-badge-count__badge { position: absolute; top: -4px; right: -6px; display: grid; place-items: center; box-sizing: border-box; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #dc2626; color: #fff; font-size: 11px; font-weight: 600; line-height: 1; box-shadow: 0 0 0 2px var(--bg, #fff); }''',
        note="Top-right for counts, bottom-right for presence: keep the two corners for the two meanings so they can coexist.",
    ),
    dict(
        id="verified-tick",
        name="Verified tick",
        family="Decorated",
        tags=["verified", "badge", "check"],
        html='''<span class="avatar-verified-tick">
  <span class="avatar-verified-tick__face" role="img" aria-label="Jonas Weber">JW</span>
  <span class="avatar-verified-tick__badge" role="img" aria-label="Verified"><svg aria-hidden="true" width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg></span>
</span>''',
        css='''.avatar-verified-tick { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-verified-tick__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.avatar-verified-tick__badge { position: absolute; right: -2px; bottom: -2px; display: grid; place-items: center; width: 16px; height: 16px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); box-shadow: 0 0 0 2px var(--bg, #fff); }''',
    ),
    dict(
        id="pressable",
        name="Pressable",
        family="Decorated",
        tags=["button", "interactive", "hover"],
        html='<button class="avatar-pressable" type="button" aria-label="Open profile: Priya Nair">PN</button>',
        css='''.avatar-pressable { display: inline-grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; cursor: pointer; transition: transform .15s ease, box-shadow .15s ease; }
.avatar-pressable:hover { transform: translateY(-2px); box-shadow: 0 6px 14px -6px rgba(16, 24, 40, .35); }
.avatar-pressable:active { transform: translateY(0); box-shadow: none; }
.avatar-pressable:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .avatar-pressable { transition: none; } .avatar-pressable:hover { transform: none; } }''',
        note="A real button, so it gets keyboard focus and a ring. Say what pressing it does in the label, not just the name.",
    ),
    dict(
        id="soft-shadow-border",
        name="Soft shadow border",
        family="Decorated",
        tags=["border", "shadow", "lifted"],
        html='<span class="avatar-soft-shadow-border" role="img" aria-label="Mei Tanaka">MT</span>',
        css='''.avatar-soft-shadow-border { display: inline-grid; place-items: center; box-sizing: border-box; width: 44px; height: 44px; border: 2px solid var(--bg, #fff); border-radius: 50%; background: #fce7f3; color: #9d174d; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 4px 10px -2px rgba(16, 24, 40, .2); }''',
        note="For avatars that sit on top of imagery or a cover: the canvas-coloured border and soft shadow separate them from anything behind.",
    ),
]
