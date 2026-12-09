"""Text inputs: 20 copy-paste styles. Plain HTML + CSS, no JS.

Conventions in this module
- The root is a <label> wrapping the control wherever possible (no id/for). Styles that need a
  button next to the field use a <div> root with a <label> inside, because a <label> may contain
  only one labelable element and <button> is labelable.
- Helper and error text sit inside the <label>, so they become part of the accessible name
  (the id-free substitute for aria-describedby).
- Error / success colours mix a fixed hue with --fg through color-mix() so the text keeps
  >= 4.5:1 on both the light and the dark canvas; a single hard-coded red cannot do that.
"""

COMPONENT = dict(
    slug="input",
    name="Text inputs",
    prefix="input",
    blurb="Labelled text fields: outlines, underlines, floating labels, icons, states, codes and a textarea.",
    families=["Classic", "Underline", "Floating", "Filled", "Icon"],
)

_SEARCH = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
_CLOSE = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>'
_EYE = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>'
_CHECK = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4 4L19 7"/></svg>'
_ALERT = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>'
_PENCIL = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>'

STYLES = [
    # ---------------------------------------------------------------- Classic
    dict(
        id="label-above",
        name="Label above",
        family="Classic",
        tags=["default", "outline", "form"],
        html='''<label class="input-label-above">
  <span class="input-label-above__text">Work email</span>
  <input class="input-label-above__field" type="email" placeholder="name@company.com" autocomplete="email">
</label>''',
        css='''.input-label-above { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-label-above__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-label-above__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s, box-shadow .15s; }
.input-label-above__field::placeholder { color: var(--muted, #6b7280); }
.input-label-above__field:hover { border-color: var(--muted, #6b7280); }
.input-label-above__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }''',
        note="The baseline every other style deviates from: 40px tall, 13px label six pixels above, 14px value.",
    ),
    dict(
        id="addon-prefix",
        name="Addon prefix",
        family="Classic",
        tags=["addon", "url", "group"],
        html='''<label class="input-addon-prefix">
  <span class="input-addon-prefix__text">Workspace address</span>
  <span class="input-addon-prefix__group">
    <span class="input-addon-prefix__addon">acme.app/</span>
    <input class="input-addon-prefix__field" type="text" placeholder="your-team" autocomplete="off" spellcheck="false">
    <span class="input-addon-prefix__addon">.io</span>
  </span>
</label>''',
        css='''.input-addon-prefix { display: grid; gap: 6px; width: 240px; color: var(--fg, #111318); }
.input-addon-prefix__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-addon-prefix__group { display: flex; height: 40px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); overflow: hidden; transition: border-color .15s, box-shadow .15s; }
.input-addon-prefix__group:hover { border-color: var(--muted, #6b7280); }
.input-addon-prefix__group:focus-within { border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8); }
.input-addon-prefix__addon { display: flex; align-items: center; padding: 0 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-size: 13px; white-space: nowrap; }
.input-addon-prefix__addon:first-child { border-right: 1px solid var(--line, #e5e7eb); }
.input-addon-prefix__addon:last-child { border-left: 1px solid var(--line, #e5e7eb); }
.input-addon-prefix__field { flex: 1; min-width: 0; padding: 0 10px; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 14px; }
.input-addon-prefix__field::placeholder { color: var(--muted, #6b7280); }
.input-addon-prefix__field:focus-visible { outline: none; }''',
        note="The ring sits on the group, not the field, so prefix and suffix read as one control.",
    ),
    dict(
        id="helper-text",
        name="Helper text",
        family="Classic",
        tags=["hint", "guidance", "form"],
        html='''<label class="input-helper-text">
  <span class="input-helper-text__text">Username</span>
  <input class="input-helper-text__field" type="text" placeholder="e.g. priya-n" autocomplete="username">
  <span class="input-helper-text__hint">Letters, numbers and dashes. You can change it later.</span>
</label>''',
        css='''.input-helper-text { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-helper-text__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-helper-text__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s; }
.input-helper-text__field::placeholder { color: var(--muted, #6b7280); }
.input-helper-text__field:hover { border-color: var(--muted, #6b7280); }
.input-helper-text__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-helper-text__hint { font-size: 12px; line-height: 1.4; color: var(--muted, #6b7280); }''',
        note="Helper text goes below the field, before any error: the rule is shown up front, not after a failure.",
    ),
    dict(
        id="error-shown",
        name="Error shown",
        family="Classic",
        tags=["error", "validation", "state"],
        html='''<label class="input-error-shown">
  <span class="input-error-shown__text">Work email</span>
  <input class="input-error-shown__field" type="email" value="sam@acme" aria-invalid="true" autocomplete="email">
  <span class="input-error-shown__msg">''' + _ALERT + '''Enter a full address, like name@company.com</span>
</label>''',
        css='''.input-error-shown { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-error-shown__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-error-shown__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s, box-shadow .15s; }
.input-error-shown__field:hover { border-color: var(--muted, #6b7280); }
.input-error-shown__field[aria-invalid="true"] { border-color: #e5484d; box-shadow: inset 0 0 0 1px #e5484d; }
.input-error-shown__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.input-error-shown__field[aria-invalid="true"]:focus-visible { outline-color: #e5484d; }
.input-error-shown__msg { display: flex; gap: 6px; align-items: flex-start; font-size: 12px; line-height: 1.4; font-weight: 500; color: color-mix(in srgb, #e5484d 70%, var(--fg, #111318)); }
.input-error-shown__msg svg { flex: none; margin-top: 1px; color: #e5484d; }''',
        note="Message text mixes the red with --fg so it keeps 4.5:1 on both canvases; the ring is a 2px red edge (1px border + 1px inset).",
    ),
    dict(
        id="hero-capture",
        name="Hero capture",
        family="Classic",
        tags=["email", "cta", "large", "marketing"],
        wide=True,
        html='''<div class="input-hero-capture">
  <label class="input-hero-capture__label">
    <span class="input-hero-capture__text">Work email</span>
    <input class="input-hero-capture__field" type="email" placeholder="name@company.com" autocomplete="email">
  </label>
  <button class="input-hero-capture__btn" type="button">Get early access</button>
</div>''',
        css='''.input-hero-capture { display: flex; align-items: flex-end; gap: 8px; width: 440px; color: var(--fg, #111318); }
.input-hero-capture__label { display: grid; gap: 6px; flex: 1; min-width: 0; }
.input-hero-capture__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-hero-capture__field { box-sizing: border-box; width: 100%; height: 48px; padding: 0 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 16px; transition: border-color .15s; }
.input-hero-capture__field::placeholder { color: var(--muted, #6b7280); }
.input-hero-capture__field:hover { border-color: var(--muted, #6b7280); }
.input-hero-capture__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-hero-capture__btn { flex: none; height: 48px; padding: 0 18px; border: 0; border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 15px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }
.input-hero-capture__btn:hover { background: var(--fg-hover, #2a2d36); }
.input-hero-capture__btn:active { transform: translateY(1px); }
.input-hero-capture__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="48px tall on purpose: a landing-page capture is a primary action, and 16px text stops iOS zooming on focus.",
    ),
    # -------------------------------------------------------------- Underline
    dict(
        id="underline-focus",
        name="Underline focus",
        family="Underline",
        tags=["minimal", "line", "motion"],
        html='''<label class="input-underline-focus">
  <span class="input-underline-focus__text">Full name</span>
  <input class="input-underline-focus__field" type="text" placeholder="Priya Natarajan" autocomplete="name">
</label>''',
        css='''.input-underline-focus { position: relative; display: grid; gap: 4px; width: 220px; color: var(--fg, #111318); }
.input-underline-focus__text { font-size: 13px; font-weight: 500; line-height: 1.2; transition: color .15s; }
.input-underline-focus__field { box-sizing: border-box; width: 100%; height: 38px; padding: 0 0 2px; border: 0; border-bottom: 1px solid var(--line, #e5e7eb); border-radius: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 15px; transition: border-color .15s; }
.input-underline-focus__field::placeholder { color: var(--muted, #6b7280); }
.input-underline-focus__field:hover { border-bottom-color: var(--muted, #6b7280); }
.input-underline-focus__field:focus-visible { outline: none; }
.input-underline-focus::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2px; background: var(--accent, #2f62e8); transform: scaleX(0); transform-origin: left; transition: transform .2s ease-out; }
.input-underline-focus:focus-within::after { transform: scaleX(1); }
.input-underline-focus:focus-within .input-underline-focus__text { color: var(--accent, #2f62e8); }
@media (prefers-reduced-motion: reduce) { .input-underline-focus::after { transition: none; } }''',
        note="Focus is the 2px accent bar growing from the left plus the label turning accent; the native outline is replaced, not removed.",
    ),
    dict(
        id="inline-edit",
        name="Inline edit",
        family="Underline",
        tags=["inline", "title", "borderless"],
        html='''<label class="input-inline-edit">
  <span class="input-inline-edit__text">Page title</span>
  <input class="input-inline-edit__field" type="text" value="Q3 roadmap review">
  ''' + _PENCIL + '''
</label>''',
        css='''.input-inline-edit { position: relative; display: grid; gap: 2px; width: 240px; color: var(--fg, #111318); }
.input-inline-edit__text { font-size: 11px; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--muted, #6b7280); }
.input-inline-edit__field { box-sizing: border-box; width: 100%; height: 36px; margin-left: -8px; padding: 0 32px 0 8px; border: 1px solid transparent; border-radius: 6px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 17px; font-weight: 600; text-overflow: ellipsis; transition: background-color .15s, border-color .15s; }
.input-inline-edit__field:hover { background: var(--bg-2, #f4f5f7); }
.input-inline-edit__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; background: var(--bg, #fff); }
.input-inline-edit svg { position: absolute; right: 8px; bottom: 10px; color: var(--muted, #6b7280); opacity: 0; pointer-events: none; transition: opacity .15s; }
.input-inline-edit:hover svg { opacity: 1; }
.input-inline-edit:focus-within svg { opacity: 0; }''',
        note="Looks like a heading until hovered; the pencil only hints at editability and hides once editing starts.",
    ),
    dict(
        id="table-cell",
        name="Table cell",
        family="Underline",
        tags=["dense", "table", "numeric", "compact"],
        html='''<label class="input-table-cell">
  <span class="input-table-cell__text">Qty</span>
  <input class="input-table-cell__field" type="number" value="12" min="0" step="1">
</label>''',
        css='''.input-table-cell { display: grid; grid-template-columns: 1fr 84px; align-items: center; gap: 8px; width: 220px; height: 40px; padding: 0 8px 0 12px; box-sizing: border-box; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; }
.input-table-cell:hover { background: var(--bg-2, #f4f5f7); }
.input-table-cell__field { box-sizing: border-box; width: 100%; height: 30px; padding: 0 8px; border: 1px solid transparent; border-radius: 4px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-variant-numeric: tabular-nums; text-align: right; transition: border-color .15s, background-color .15s; }
.input-table-cell__field:hover { border-color: var(--line, #e5e7eb); background: var(--bg, #fff); }
.input-table-cell__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -1px; border-color: transparent; background: var(--bg, #fff); }''',
        note="Dense on purpose: the 30px field sits in a 40px row and the whole row is the hit area, so pointer targets stay >= 40px while the grid stays tight.",
    ),
    # --------------------------------------------------------------- Floating
    dict(
        id="floating-outline",
        name="Floating label",
        family="Floating",
        tags=["floating", "outline", "css-only"],
        html='''<label class="input-floating-outline">
  <input class="input-floating-outline__field" type="text" placeholder=" " autocomplete="name">
  <span class="input-floating-outline__text">Full name</span>
</label>''',
        css='''.input-floating-outline { position: relative; display: block; width: 220px; color: var(--fg, #111318); }
.input-floating-outline__field { box-sizing: border-box; width: 100%; height: 44px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s; }
.input-floating-outline__field::placeholder { color: transparent; }
.input-floating-outline__field:hover { border-color: var(--muted, #6b7280); }
.input-floating-outline__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-floating-outline__text { position: absolute; left: 9px; top: 50%; padding: 0 4px; background: var(--bg, #fff); color: var(--muted, #6b7280); font-size: 14px; line-height: 1; pointer-events: none; transform: translateY(-50%); transform-origin: left center; transition: transform .15s ease-out, color .15s; }
.input-floating-outline__field:focus + .input-floating-outline__text,
.input-floating-outline__field:not(:placeholder-shown) + .input-floating-outline__text { transform: translateY(-22px) scale(.86); color: var(--fg, #111318); }
.input-floating-outline__field:focus + .input-floating-outline__text { color: var(--accent, #2f62e8); }
@media (prefers-reduced-motion: reduce) { .input-floating-outline__text { transition: none; } }''',
        note="CSS-only: the input comes first in the markup so :placeholder-shown and :focus can reach the label with the sibling combinator. The placeholder is a single space.",
    ),
    dict(
        id="floating-filled",
        name="Floating filled",
        family="Floating",
        tags=["floating", "filled", "material"],
        html='''<label class="input-floating-filled">
  <span class="input-floating-filled__text">Job title</span>
  <input class="input-floating-filled__field" type="text" placeholder=" " value="Product designer" autocomplete="organization-title">
</label>''',
        css='''.input-floating-filled { position: relative; display: block; width: 220px; color: var(--fg, #111318); }
.input-floating-filled__field { box-sizing: border-box; width: 100%; height: 52px; padding: 20px 12px 6px; border: 0; border-bottom: 1px solid var(--muted, #6b7280); border-radius: 8px 8px 0 0; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 15px; transition: border-color .15s, box-shadow .15s, background-color .15s; }
.input-floating-filled__field::placeholder { color: transparent; }
.input-floating-filled__field:hover { background: color-mix(in srgb, var(--bg-2, #f4f5f7) 85%, var(--fg, #111318)); }
.input-floating-filled__field:focus-visible { outline: none; border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }
.input-floating-filled__text { position: absolute; left: 12px; top: 16px; color: var(--muted, #6b7280); font-size: 15px; line-height: 1.2; pointer-events: none; transform-origin: left top; transition: transform .15s ease-out, color .15s; }
.input-floating-filled:has(.input-floating-filled__field:focus) .input-floating-filled__text,
.input-floating-filled:has(.input-floating-filled__field:not(:placeholder-shown)) .input-floating-filled__text { transform: translateY(-10px) scale(.8); }
.input-floating-filled:has(.input-floating-filled__field:focus) .input-floating-filled__text { color: var(--accent, #2f62e8); }
@media (prefers-reduced-motion: reduce) { .input-floating-filled__text { transition: none; } }''',
        note="Uses :has() so the label can stay first in the markup. Focus is the 2px accent base edge; 52px tall because the label lives inside the field.",
    ),
    # ----------------------------------------------------------------- Filled
    dict(
        id="soft-filled",
        name="Soft filled",
        family="Filled",
        tags=["filled", "soft", "borderless"],
        html='''<label class="input-soft-filled">
  <span class="input-soft-filled__text">Company</span>
  <input class="input-soft-filled__field" type="text" placeholder="Acme Inc." autocomplete="organization">
</label>''',
        css='''.input-soft-filled { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-soft-filled__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-soft-filled__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid transparent; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: background-color .15s, border-color .15s; }
.input-soft-filled__field::placeholder { color: var(--muted, #6b7280); }
.input-soft-filled__field:hover { border-color: var(--line, #e5e7eb); }
.input-soft-filled__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; background: var(--bg, #fff); }''',
        note="The fill drops to the page colour on focus, so the active field is the brightest thing in the form.",
    ),
    dict(
        id="disabled-filled",
        name="Disabled",
        family="Filled",
        tags=["disabled", "state", "read-only"],
        html='''<label class="input-disabled-filled">
  <span class="input-disabled-filled__text">Billing region</span>
  <input class="input-disabled-filled__field" type="text" value="Europe (Frankfurt)" disabled>
  <span class="input-disabled-filled__hint">Set by your workspace admin.</span>
</label>''',
        css='''.input-disabled-filled { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-disabled-filled__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-disabled-filled__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px dashed var(--line, #e5e7eb); border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font: inherit; font-size: 14px; }
.input-disabled-filled__field:disabled { cursor: not-allowed; -webkit-text-fill-color: var(--muted, #6b7280); opacity: 1; }
.input-disabled-filled__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.input-disabled-filled__hint { font-size: 12px; line-height: 1.4; color: var(--muted, #6b7280); }''',
        note="Dashed edge plus muted value says 'not yours to edit'; the hint says why. opacity: 1 overrides Safari's extra fade so the value keeps 4.5:1.",
    ),
    dict(
        id="mono-token",
        name="Mono token",
        family="Filled",
        tags=["code", "monospace", "api-key"],
        html='''<label class="input-mono-token">
  <span class="input-mono-token__text">API key</span>
  <input class="input-mono-token__field" type="text" value="ugk_7f3a29kd_x1pqz84mt0vn" spellcheck="false" autocomplete="off">
</label>''',
        css='''.input-mono-token { display: grid; gap: 6px; width: 240px; color: var(--fg, #111318); }
.input-mono-token__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-mono-token__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 13px; letter-spacing: .01em; text-overflow: ellipsis; transition: border-color .15s, background-color .15s; }
.input-mono-token__field::placeholder { color: var(--muted, #6b7280); }
.input-mono-token__field:hover { border-color: var(--muted, #6b7280); }
.input-mono-token__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); background: var(--bg, #fff); }
.input-mono-token__field::selection { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }''',
        note="Monospace keeps every character the same width so keys and hashes can be compared by eye; spellcheck is off so nothing gets red-underlined.",
    ),
    dict(
        id="code-boxes",
        name="Code boxes",
        family="Filled",
        tags=["otp", "verification", "numeric"],
        wide=True,
        html='''<div class="input-code-boxes" role="group" aria-label="Verification code">
  <span class="input-code-boxes__text">Enter the 6-digit code we sent to your phone</span>
  <span class="input-code-boxes__row">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="4" aria-label="Digit 1" autocomplete="one-time-code">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="8" aria-label="Digit 2">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" value="2" aria-label="Digit 3">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 4">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 5">
    <input class="input-code-boxes__cell" type="text" inputmode="numeric" maxlength="1" aria-label="Digit 6">
  </span>
</div>''',
        css='''.input-code-boxes { display: grid; gap: 10px; color: var(--fg, #111318); }
.input-code-boxes__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-code-boxes__row { display: flex; gap: 8px; }
.input-code-boxes__cell { box-sizing: border-box; width: 44px; height: 48px; padding: 0; border: 1px solid transparent; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 20px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: center; caret-color: var(--accent, #2f62e8); transition: border-color .15s, background-color .15s; }
.input-code-boxes__cell:nth-child(3) { margin-right: 8px; }
.input-code-boxes__cell:hover { border-color: var(--line, #e5e7eb); }
.input-code-boxes__cell:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; background: var(--bg, #fff); }''',
        note="Six single-character cells in a labelled group, split 3 + 3. Moving focus to the next cell on input needs a few lines of JS; the look does not.",
    ),
    # ------------------------------------------------------------------- Icon
    dict(
        id="leading-search",
        name="Leading search",
        family="Icon",
        tags=["search", "icon", "leading"],
        html='''<label class="input-leading-search">
  <span class="input-leading-search__text">Search projects</span>
  <span class="input-leading-search__box">
    ''' + _SEARCH + '''
    <input class="input-leading-search__field" type="search" placeholder="Name, owner or tag…" autocomplete="off">
  </span>
</label>''',
        css='''.input-leading-search { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-leading-search__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-leading-search__box { position: relative; display: block; }
.input-leading-search__box svg { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: var(--muted, #6b7280); pointer-events: none; transition: color .15s; }
.input-leading-search__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 12px 0 36px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; -webkit-appearance: none; appearance: none; transition: border-color .15s; }
.input-leading-search__field::placeholder { color: var(--muted, #6b7280); }
.input-leading-search__field::-webkit-search-decoration, .input-leading-search__field::-webkit-search-cancel-button { -webkit-appearance: none; }
.input-leading-search__field:hover { border-color: var(--muted, #6b7280); }
.input-leading-search__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-leading-search__box:focus-within svg { color: var(--fg, #111318); }''',
        note="type=search gives the right mobile keyboard; the native cancel button is hidden so the look is the same in every browser.",
    ),
    dict(
        id="pill-search",
        name="Pill search",
        family="Icon",
        tags=["search", "pill", "shortcut"],
        html='''<label class="input-pill-search">
  ''' + _SEARCH + '''
  <input class="input-pill-search__field" type="search" placeholder="Search anything…" aria-label="Search" autocomplete="off">
  <kbd class="input-pill-search__kbd">⌘K</kbd>
</label>''',
        css='''.input-pill-search { position: relative; display: flex; align-items: center; width: 240px; height: 40px; padding: 0 8px 0 14px; box-sizing: border-box; border: 1px solid transparent; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); transition: border-color .15s, background-color .15s, box-shadow .15s; }
.input-pill-search:hover { border-color: var(--line, #e5e7eb); }
.input-pill-search:focus-within { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8); }
.input-pill-search svg { flex: none; }
.input-pill-search__field { flex: 1; min-width: 0; height: 100%; margin: 0 8px; padding: 0; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 14px; -webkit-appearance: none; appearance: none; }
.input-pill-search__field::placeholder { color: var(--muted, #6b7280); }
.input-pill-search__field::-webkit-search-decoration, .input-pill-search__field::-webkit-search-cancel-button { -webkit-appearance: none; }
.input-pill-search__field:focus-visible { outline: none; }
.input-pill-search__kbd { flex: none; padding: 2px 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--muted, #6b7280); font: inherit; font-size: 11px; font-weight: 500; line-height: 1.2; }
.input-pill-search:focus-within .input-pill-search__kbd { visibility: hidden; }''',
        note="Global search for a nav bar: the name comes from aria-label, the shortcut badge hides once the field is active.",
    ),
    dict(
        id="clear-button",
        name="Clear button",
        family="Icon",
        tags=["action", "clear", "trailing"],
        html='''<div class="input-clear-button">
  <label class="input-clear-button__label">
    <span class="input-clear-button__text">Filter by owner</span>
    <input class="input-clear-button__field" type="text" value="Priya N." autocomplete="off">
  </label>
  <button class="input-clear-button__clear" type="button" aria-label="Clear owner filter">''' + _CLOSE + '''</button>
</div>''',
        css='''.input-clear-button { position: relative; width: 220px; color: var(--fg, #111318); }
.input-clear-button__label { display: grid; gap: 6px; }
.input-clear-button__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-clear-button__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 40px 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s; }
.input-clear-button__field::placeholder { color: var(--muted, #6b7280); }
.input-clear-button__field:hover { border-color: var(--muted, #6b7280); }
.input-clear-button__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-clear-button__clear { position: absolute; right: 6px; bottom: 6px; display: grid; place-items: center; width: 28px; height: 28px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.input-clear-button__clear:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.input-clear-button__clear:active { transform: translateY(1px); }
.input-clear-button__clear:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }''',
        note="The button lives outside the <label> (a label may hold only one labelable element) and is positioned over the field's trailing edge.",
    ),
    dict(
        id="password-eye",
        name="Password eye",
        family="Icon",
        tags=["password", "reveal", "trailing"],
        html='''<div class="input-password-eye">
  <label class="input-password-eye__label">
    <span class="input-password-eye__text">Password</span>
    <input class="input-password-eye__field" type="password" value="correct-horse-battery" autocomplete="current-password">
  </label>
  <button class="input-password-eye__toggle" type="button" aria-label="Show password" aria-pressed="false">''' + _EYE + '''</button>
</div>''',
        css='''.input-password-eye { position: relative; width: 220px; color: var(--fg, #111318); }
.input-password-eye__label { display: grid; gap: 6px; }
.input-password-eye__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-password-eye__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 44px 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; letter-spacing: .08em; transition: border-color .15s; }
.input-password-eye__field:hover { border-color: var(--muted, #6b7280); }
.input-password-eye__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }
.input-password-eye__toggle { position: absolute; right: 4px; bottom: 4px; display: grid; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.input-password-eye__toggle:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.input-password-eye__toggle:active { transform: translateY(1px); }
.input-password-eye__toggle[aria-pressed="true"] { color: var(--accent, #2f62e8); }
.input-password-eye__toggle:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }''',
        note="Static here: flipping type to text and aria-pressed to true is a two-line script. The wider letter-spacing makes the dots countable.",
    ),
    dict(
        id="success-check",
        name="Success check",
        family="Icon",
        tags=["success", "validation", "state"],
        html='''<label class="input-success-check">
  <span class="input-success-check__text">Workspace name</span>
  <span class="input-success-check__box">
    <input class="input-success-check__field" type="text" value="northwind-design" autocomplete="off">
    ''' + _CHECK + '''
  </span>
  <span class="input-success-check__msg">Available</span>
</label>''',
        css='''.input-success-check { display: grid; gap: 6px; width: 220px; color: var(--fg, #111318); }
.input-success-check__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-success-check__box { position: relative; display: block; }
.input-success-check__field { box-sizing: border-box; width: 100%; height: 40px; padding: 0 36px 0 12px; border: 1px solid #22a06b; border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; transition: border-color .15s; }
.input-success-check__field:hover { border-color: color-mix(in srgb, #22a06b 80%, var(--fg, #111318)); }
.input-success-check__field:focus-visible { outline: 2px solid #22a06b; outline-offset: 2px; }
.input-success-check__box svg { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); color: #22a06b; pointer-events: none; }
.input-success-check__msg { font-size: 12px; line-height: 1.4; font-weight: 500; color: color-mix(in srgb, #22a06b 70%, var(--fg, #111318)); }''',
        note="Green edge, trailing check and a one-word confirmation. Use it only for checks the user is waiting on (availability, verification), not every valid field.",
    ),
    # --------------------------------------------------------- Classic (wide)
    dict(
        id="character-count",
        name="Character count",
        family="Classic",
        tags=["textarea", "counter", "limit"],
        wide=True,
        html='''<label class="input-character-count">
  <span class="input-character-count__head">
    <span class="input-character-count__text">Description</span>
    <span class="input-character-count__count">124 / 280</span>
  </span>
  <textarea class="input-character-count__field" rows="3" maxlength="280" placeholder="What is this project about?">Redesign of the billing settings area, starting with the invoice history table and the payment-method cards.</textarea>
</label>''',
        css='''.input-character-count { display: grid; gap: 6px; width: 400px; color: var(--fg, #111318); }
.input-character-count__head { display: flex; justify-content: space-between; align-items: baseline; }
.input-character-count__text { font-size: 13px; font-weight: 500; line-height: 1.2; }
.input-character-count__count { font-size: 12px; color: var(--muted, #6b7280); font-variant-numeric: tabular-nums; }
.input-character-count__field { box-sizing: border-box; width: 100%; min-height: 88px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1.5; resize: vertical; transition: border-color .15s; }
.input-character-count__field::placeholder { color: var(--muted, #6b7280); }
.input-character-count__field:hover { border-color: var(--muted, #6b7280); }
.input-character-count__field:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }''',
        note="The count sits in the header so it never collides with the resize handle; updating it needs one input listener.",
    ),
]
