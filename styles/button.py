"""Buttons: 21 copy-paste styles. Plain HTML + CSS, every class scoped under btn-{id}."""

COMPONENT = dict(
    slug="button",
    name="Buttons",
    prefix="btn",
    blurb="Twenty-one buttons that each do one job: solid, soft, outline, depth, motion and icon.",
    families=["Solid", "Soft", "Outline", "Gradient", "Depth", "Motion", "Icon"],
)

# Shared icon markup (inline SVG, aria-hidden, stroke currentColor, <= 3 paths).
_PLUS = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14"/><path d="M5 12h14"/></svg>'
_ARROW = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>'
_CHEVRON = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
_SEARCH = '<svg class="{c}" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'

STYLES = [
    # ---------------------------------------------------------------- Solid
    dict(
        id="solid-ink",
        name="Solid ink",
        family="Solid",
        tags=["primary", "neutral", "default"],
        html='<button class="btn-solid-ink" type="button">Save changes</button>',
        css='''.btn-solid-ink { display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }
.btn-solid-ink:hover { background: var(--fg-hover, #2a2d36); }
.btn-solid-ink:active { transform: translateY(1px); }
.btn-solid-ink:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The default primary: inverts the text colour, so it is the highest-contrast thing on the page in both themes.",
    ),
    dict(
        id="accent-pill",
        name="Accent pill",
        family="Solid",
        tags=["primary", "accent", "pill", "lift"],
        html='<button class="btn-accent-pill" type="button">Invite people</button>',
        css='''.btn-accent-pill { display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 20px; border: 0; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: transform .15s, box-shadow .15s, filter .15s; }
.btn-accent-pill:hover { transform: translateY(-1px); box-shadow: 0 8px 16px -8px color-mix(in srgb, var(--accent, #2f62e8) 70%, transparent); filter: brightness(1.05); }
.btn-accent-pill:active { transform: translateY(0); box-shadow: none; filter: brightness(.95); }
.btn-accent-pill:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-accent-pill:hover { transform: none; } }''',
        note="One accent button per view; the lift is a 1px nudge with a shadow in the accent colour, not a bounce.",
    ),
    dict(
        id="destructive",
        name="Destructive",
        family="Solid",
        tags=["danger", "delete", "red"],
        html='<button class="btn-destructive" type="button">Delete workspace</button>',
        css='''.btn-destructive { display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 0; border-radius: 6px; background: #b42318; color: #fff; font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-destructive:hover { background: #912018; }
.btn-destructive:active { background: #7a1b15; }
.btn-destructive:focus-visible { outline: 2px solid #b42318; outline-offset: 2px; }''',
        note="Reserve the red fill for the confirm step of an irreversible action; use a soft or outline style to open the dialog.",
    ),
    dict(
        id="full-width",
        name="Full width",
        family="Solid",
        tags=["block", "mobile", "primary", "form"],
        html='<button class="btn-full-width" type="button">Create account</button>',
        css='''.btn-full-width { display: flex; align-items: center; justify-content: center; width: 100%; min-width: 220px; max-width: 240px; height: 44px; padding: 0 16px; border: 0; border-radius: 10px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-size: 15px; font-weight: 600; line-height: 1; white-space: nowrap; cursor: pointer; transition: filter .15s, transform .15s; }
.btn-full-width:hover { filter: brightness(1.08); }
.btn-full-width:active { filter: brightness(.94); transform: scale(.995); }
.btn-full-width:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="44px tall for thumbs; drop the max-width when you paste it into a form column.",
    ),
    dict(
        id="mono-label",
        name="Mono label",
        family="Solid",
        tags=["monospace", "uppercase", "tracked", "developer"],
        html='<button class="btn-mono-label" type="button">Export CSV</button>',
        css='''.btn-mono-label { display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 14px; border: 0; border-radius: 2px; background: var(--fg, #111318); color: var(--bg, #fff); font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; font-weight: 500; line-height: 1; letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; cursor: pointer; transition: background-color .15s, letter-spacing .2s; }
.btn-mono-label:hover { background: var(--fg-hover, #2a2d36); letter-spacing: .1em; }
.btn-mono-label:active { transform: translateY(1px); }
.btn-mono-label:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Uppercase tracked mono reads as a command; keep labels to two words or it turns into shouting.",
    ),
    # ----------------------------------------------------------------- Soft
    dict(
        id="soft-indigo",
        name="Soft indigo",
        family="Soft",
        tags=["secondary", "accent", "tinted"],
        html='<button class="btn-soft-indigo" type="button">Duplicate</button>',
        css='''.btn-soft-indigo { display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 0; border-radius: 8px; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-soft-indigo:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 16%, transparent); }
.btn-soft-indigo:active { background: color-mix(in srgb, var(--accent, #2f62e8) 24%, transparent); }
.btn-soft-indigo:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The text is the accent darkened 20% toward the foreground so it clears 4.5:1 on the 10% tint in both themes.",
    ),
    dict(
        id="ghost",
        name="Ghost",
        family="Soft",
        tags=["tertiary", "quiet", "toolbar"],
        html='<button class="btn-ghost" type="button">Dismiss</button>',
        css='''.btn-ghost { display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 12px; border: 0; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-ghost:hover { background: var(--bg-2, #f4f5f7); }
.btn-ghost:active { background: var(--line, #e5e7eb); }
.btn-ghost:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Invisible until hovered, so only use it next to something that anchors the row: a primary button, a title, a toolbar.",
    ),
    dict(
        id="counter-inside",
        name="Counter inside",
        family="Soft",
        tags=["count", "badge", "secondary"],
        html='<button class="btn-counter-inside" type="button">Comments<span class="btn-counter-inside__count">12</span></button>',
        css='''.btn-counter-inside { display: inline-flex; align-items: center; gap: 8px; height: 38px; padding: 0 8px 0 14px; border: 0; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-counter-inside__count { display: inline-flex; align-items: center; justify-content: center; min-width: 22px; height: 22px; padding: 0 6px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; }
.btn-counter-inside:hover { background: var(--line, #e5e7eb); }
.btn-counter-inside:active { transform: translateY(1px); }
.btn-counter-inside:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Tabular numerals keep the counter the same width when it ticks from 9 to 10.",
    ),
    # -------------------------------------------------------------- Outline
    dict(
        id="hairline",
        name="Hairline",
        family="Outline",
        tags=["secondary", "border", "neutral"],
        html='<button class="btn-hairline" type="button">View details</button>',
        css='''.btn-hairline { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }
.btn-hairline:hover { background: var(--bg-2, #f4f5f7); border-color: var(--muted, #6b7280); }
.btn-hairline:active { background: var(--line, #e5e7eb); }
.btn-hairline:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The workhorse secondary; the border darkens on hover so the state change is visible without a fill.",
    ),
    dict(
        id="dashed-add",
        name="Dashed add",
        family="Outline",
        tags=["add", "placeholder", "dashed", "icon"],
        html='<button class="btn-dashed-add" type="button">' + _PLUS.format(c="btn-dashed-add__icon") + 'Add step</button>',
        css='''.btn-dashed-add { box-sizing: border-box; display: inline-flex; align-items: center; gap: 6px; height: 40px; padding: 0 16px 0 12px; border: 1px dashed var(--muted, #6b7280); border-radius: 8px; background: transparent; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, border-color .15s, background-color .15s; }
.btn-dashed-add__icon { flex: none; }
.btn-dashed-add:hover { color: var(--fg, #111318); border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.btn-dashed-add:active { background: var(--line, #e5e7eb); }
.btn-dashed-add:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Dashed means 'nothing here yet': use it where the new item will appear, at the end of a list or a pipeline.",
    ),
    # ------------------------------------------------------------- Gradient
    dict(
        id="shine-sweep",
        name="Shine sweep",
        family="Gradient",
        tags=["upgrade", "premium", "motion", "violet"],
        html='<button class="btn-shine-sweep" type="button">Upgrade plan</button>',
        css='''.btn-shine-sweep { position: relative; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 18px; border: 0; border-radius: 8px; background: linear-gradient(120deg, #4f46e5, #7c3aed); color: #fff; font: inherit; font-size: 14px; font-weight: 600; line-height: 1; white-space: nowrap; overflow: hidden; isolation: isolate; cursor: pointer; box-shadow: 0 1px 2px rgba(17, 19, 24, .2); transition: box-shadow .15s, transform .15s; }
.btn-shine-sweep::after { content: ""; position: absolute; inset: 0; background: linear-gradient(105deg, transparent 35%, rgba(255, 255, 255, .35) 50%, transparent 65%); transform: translateX(-100%); transition: transform .25s ease-out; }
.btn-shine-sweep:hover::after { transform: translateX(100%); }
.btn-shine-sweep:hover { box-shadow: 0 4px 12px -4px rgba(79, 70, 229, .6); }
.btn-shine-sweep:active { transform: translateY(1px); box-shadow: none; }
.btn-shine-sweep:focus-visible { outline: 2px solid #7c3aed; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-shine-sweep::after { display: none; } }''',
        note="White text clears 5.7:1 on the lighter end of the gradient; the sweep runs once per hover, not on a loop.",
    ),
    dict(
        id="gradient-border",
        name="Gradient border",
        family="Gradient",
        tags=["ai", "outline", "ring"],
        html='<button class="btn-gradient-border" type="button">Try AI assist</button>',
        css='''.btn-gradient-border { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 1.5px solid transparent; border-radius: 8px; background: linear-gradient(var(--bg, #fff), var(--bg, #fff)) padding-box, linear-gradient(135deg, #4f46e5, #db2777) border-box; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background .15s, box-shadow .15s; }
.btn-gradient-border:hover { background: linear-gradient(var(--bg-2, #f4f5f7), var(--bg-2, #f4f5f7)) padding-box, linear-gradient(135deg, #4f46e5, #db2777) border-box; box-shadow: 0 0 0 4px color-mix(in srgb, #7c3aed 12%, transparent); }
.btn-gradient-border:active { box-shadow: none; }
.btn-gradient-border:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Two backgrounds, one clipped to the padding box and one to the border box, give a gradient ring without an extra element.",
    ),
    # ---------------------------------------------------------------- Depth
    dict(
        id="brutalist-shadow",
        name="Brutalist shadow",
        family="Depth",
        tags=["brutalist", "hard-shadow", "bold", "yellow"],
        html='<button class="btn-brutalist-shadow" type="button">Publish</button>',
        css='''.btn-brutalist-shadow { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 42px; padding: 0 18px; border: 2px solid var(--fg, #111318); border-radius: 0; background: #ffd60a; color: #111318; font: inherit; font-size: 14px; font-weight: 700; line-height: 1; letter-spacing: .02em; text-transform: uppercase; white-space: nowrap; cursor: pointer; box-shadow: 4px 4px 0 var(--fg, #111318); transition: transform .12s, box-shadow .12s; }
.btn-brutalist-shadow:hover { transform: translate(2px, 2px); box-shadow: 2px 2px 0 var(--fg, #111318); }
.btn-brutalist-shadow:active { transform: translate(4px, 4px); box-shadow: 0 0 0 var(--fg, #111318); }
.btn-brutalist-shadow:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The hard shadow is the whole idea: hover and press move the button into it, so the motion is the depth.",
    ),
    dict(
        id="neumorphic",
        name="Neumorphic",
        family="Depth",
        tags=["soft-ui", "embossed", "light"],
        html='<button class="btn-neumorphic" type="button">Start timer</button>',
        css='''.btn-neumorphic { display: inline-flex; align-items: center; justify-content: center; height: 44px; padding: 0 22px; border: 0; border-radius: 14px; background: #e6e9ef; color: #3a3f4b; font: inherit; font-size: 14px; font-weight: 600; line-height: 1; white-space: nowrap; cursor: pointer; box-shadow: 6px 6px 12px #c4c8d0, -6px -6px 12px rgba(255, 255, 255, .7); transition: box-shadow .15s, color .15s; }
.btn-neumorphic:hover { color: #1f2430; box-shadow: 4px 4px 10px #c4c8d0, -4px -4px 10px rgba(255, 255, 255, .7); }
.btn-neumorphic:active { box-shadow: inset 4px 4px 8px #c4c8d0, inset -4px -4px 8px rgba(255, 255, 255, .8); }
.btn-neumorphic:focus-visible { outline: 2px solid #2f62e8; outline-offset: 2px; }''',
        note="Hard-coded for a light grey surface (#e6e9ef); on a dark canvas it reads as a lit plate, which is the honest limit of the style.",
    ),
    dict(
        id="retro-bevel",
        name="Retro bevel",
        family="Depth",
        tags=["retro", "bevel", "system", "pixel"],
        html='<button class="btn-retro-bevel" type="button">Apply settings</button>',
        css='''.btn-retro-bevel { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 16px; border: 2px solid; border-color: #fff #404040 #404040 #fff; border-radius: 0; background: #d4d0c8; color: #000; font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; box-shadow: inset -1px -1px 0 #808080, inset 1px 1px 0 #f4f2ee, 0 0 0 1px #000; }
.btn-retro-bevel:hover { background: #dcd8d0; }
.btn-retro-bevel:active { border-color: #404040 #fff #fff #404040; box-shadow: inset 1px 1px 0 #808080, inset -1px -1px 0 #f4f2ee, 0 0 0 1px #000; padding: 1px 15px 0 17px; }
.btn-retro-bevel:focus-visible { outline: 2px solid #2f62e8; outline-offset: 2px; }''',
        note="Two-tone borders fake the bevel; the press swaps them and shifts the label one pixel, exactly like the originals.",
    ),
    # --------------------------------------------------------------- Motion
    dict(
        id="slide-fill",
        name="Slide fill",
        family="Motion",
        tags=["outline", "fill", "accent", "hover"],
        html='<button class="btn-slide-fill" type="button">Connect account</button>',
        css='''.btn-slide-fill { box-sizing: border-box; position: relative; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 18px; border: 1.5px solid var(--accent, #2f62e8); border-radius: 8px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; overflow: hidden; isolation: isolate; cursor: pointer; transition: color .2s; }
.btn-slide-fill::before { content: ""; position: absolute; inset: 0; z-index: -1; background: var(--accent, #2f62e8); transform: translateX(-101%); transition: transform .2s ease-out; }
.btn-slide-fill:hover { color: var(--on-accent, #fff); }
.btn-slide-fill:hover::before { transform: translateX(0); }
.btn-slide-fill:active::before { filter: brightness(.9); }
.btn-slide-fill:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-slide-fill::before { transition: none; } }''',
        note="The fill slides in behind the label in 200ms; with reduced motion it simply appears.",
    ),
    dict(
        id="underline-grow",
        name="Underline grow",
        family="Motion",
        tags=["link", "text", "inline", "tertiary"],
        html='<button class="btn-underline-grow" type="button">View all projects</button>',
        css='''.btn-underline-grow { position: relative; display: inline-flex; align-items: center; height: 36px; padding: 0 2px; border: 0; border-radius: 4px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.btn-underline-grow::after { content: ""; position: absolute; left: 2px; right: 2px; bottom: 8px; height: 1.5px; background: currentColor; transform: scaleX(0); transform-origin: left; transition: transform .2s ease-out; }
.btn-underline-grow:hover::after { transform: scaleX(1); }
.btn-underline-grow:active { color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }
.btn-underline-grow:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-underline-grow::after { transition: none; } }''',
        note="A button that looks like a link for in-page actions; use a real <a> when it navigates.",
    ),
    dict(
        id="loading-spinner",
        name="Loading spinner",
        family="Motion",
        tags=["loading", "busy", "state", "spinner"],
        html='<button class="btn-loading-spinner" type="button" aria-busy="true" aria-disabled="true"><span class="btn-loading-spinner__ring" aria-hidden="true"></span>Saving…</button>',
        css='''.btn-loading-spinner { display: inline-flex; align-items: center; gap: 8px; height: 40px; padding: 0 16px 0 14px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: progress; opacity: .9; }
.btn-loading-spinner__ring { width: 16px; height: 16px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: btn-loading-spinner-spin .8s linear infinite; }
.btn-loading-spinner:hover { opacity: 1; }
.btn-loading-spinner:active { transform: none; }
.btn-loading-spinner:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@keyframes btn-loading-spinner-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .btn-loading-spinner__ring { animation: none; border-right-color: currentColor; opacity: .5; } }''',
        note="aria-disabled keeps the button focusable while it is busy; the ring stops and dims for reduced motion and the label still says what is happening.",
    ),
    # ----------------------------------------------------------------- Icon
    dict(
        id="arrow-nudge",
        name="Arrow nudge",
        family="Icon",
        tags=["icon-trailing", "next", "continue", "motion"],
        html='<button class="btn-arrow-nudge" type="button">Continue' + _ARROW.format(c="btn-arrow-nudge__icon") + '</button>',
        css='''.btn-arrow-nudge { display: inline-flex; align-items: center; gap: 8px; height: 40px; padding: 0 14px 0 18px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-arrow-nudge__icon { flex: none; transition: transform .2s ease-out; }
.btn-arrow-nudge:hover { background: var(--fg-hover, #2a2d36); }
.btn-arrow-nudge:hover .btn-arrow-nudge__icon { transform: translateX(3px); }
.btn-arrow-nudge:active .btn-arrow-nudge__icon { transform: translateX(5px); }
.btn-arrow-nudge:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-arrow-nudge__icon { transition: none; } }''',
        note="Trailing arrows mean 'forward'; a leading icon means 'this kind of action'. Do not put both on one button.",
    ),
    dict(
        id="icon-only",
        name="Icon only",
        family="Icon",
        tags=["icon", "square", "toolbar", "aria-label"],
        html='<button class="btn-icon-only" type="button" aria-label="Search">' + _SEARCH.format(c="btn-icon-only__icon") + '</button>',
        css='''.btn-icon-only { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); cursor: pointer; transition: background-color .15s, border-color .15s; }
.btn-icon-only__icon { flex: none; }
.btn-icon-only:hover { background: var(--bg-2, #f4f5f7); border-color: var(--muted, #6b7280); }
.btn-icon-only:active { background: var(--line, #e5e7eb); }
.btn-icon-only:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The aria-label is the label; without it this is an unnamed button for screen readers. Pair with a tooltip for everyone else.",
    ),
    dict(
        id="split-action",
        name="Split action",
        family="Icon",
        tags=["split", "dropdown", "group", "primary"],
        html='''<div class="btn-split-action" role="group" aria-label="Save">
  <button class="btn-split-action__main" type="button">Save</button>
  <button class="btn-split-action__more" type="button" aria-label="More save options">''' + _CHEVRON.format(c="btn-split-action__icon") + '''</button>
</div>''',
        css='''.btn-split-action { display: inline-flex; border-radius: 8px; isolation: isolate; }
.btn-split-action__main, .btn-split-action__more { display: inline-flex; align-items: center; justify-content: center; height: 40px; border: 0; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-split-action__main { padding: 0 16px; border-radius: 8px 0 0 8px; }
.btn-split-action__more { width: 36px; padding: 0; border-left: 1px solid color-mix(in srgb, var(--bg, #fff) 25%, transparent); border-radius: 0 8px 8px 0; }
.btn-split-action__icon { flex: none; }
.btn-split-action__main:hover, .btn-split-action__more:hover { background: var(--fg-hover, #2a2d36); }
.btn-split-action__main:active, .btn-split-action__more:active { background: var(--fg, #111318); }
.btn-split-action__main:focus-visible, .btn-split-action__more:focus-visible { position: relative; z-index: 1; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Two real buttons in a group: the main action and a labelled trigger for the rest. The divider is the page colour at 25%, so it works on both themes.",
    ),
]
