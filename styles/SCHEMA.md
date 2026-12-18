# Style modules

One Python module per component in `styles/`. The build reads `COMPONENT` and `STYLES`; `tools/check.py` enforces the rules below. Every style is plain HTML + CSS that a visitor copies and pastes: no JavaScript in the snippet, no external assets, no framework. Patterns whose ARIA role promises keyboard behaviour (menu, tabs, tooltip) get a hook from `tools/behaviour.py` and a small shared script in `src/assets/js/patterns/`; dialogs use the native `<dialog>`.

```python
COMPONENT = dict(
    slug="button",            # folder name: docs/button/
    name="Buttons",           # page title (plural)
    prefix="btn",             # class prefix, lowercase, short
    blurb="One line, under 90 characters, said plainly.",
    families=["Solid", "Outline", "Soft", "Gradient", "Glass", "Neumorphic", "Brutalist", "Retro", "3D", "Motion", "Icon", "Loading"],
)

STYLES = [
    dict(
        id="solid-ink",              # kebab-case, unique in this module; the root class is {prefix}-{id}
        name="Solid ink",            # 1–3 words, title case first word only
        family="Solid",              # one of COMPONENT.families
        tags=["primary", "dark", "minimal"],   # 2–4 lowercase words for filtering
        html='<button class="btn-solid-ink" type="button">Save changes</button>',
        css='''.btn-solid-ink { display: inline-flex; align-items: center; gap: 8px; height: 40px; padding: 0 16px; border: 0; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; cursor: pointer; transition: background-color .15s, transform .15s; }
.btn-solid-ink:hover { background: var(--fg-hover, #2a2d36); }
.btn-solid-ink:active { transform: translateY(1px); }
.btn-solid-ink:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Optional: one sentence a designer would want to know (when to use it, a trade-off).",
        # show="...",                # optional: what the gallery draws instead of html, when the copied code starts
                                     # closed (a date picker's calendar). Same classes; never copied.
    ),
]
```

## Rules the checker enforces

1. **Scope.** Every class in `html` and every selector in `css` is under the root class `{prefix}-{id}`. Sub-elements use `{prefix}-{id}__part`, modifiers `{prefix}-{id}--mod`. Selectors start with the scoped class (`.btn-x:hover`, `.btn-x .btn-x__icon`, `.btn-x:has(input:checked)`); no bare element selectors, no `*`, no `body`. `@keyframes` names start with the root class too.
2. **No ids, no `for`.** Twenty copies of a style sit in one page. Wrap inputs in `<label>` instead of `for`/`id`.
3. **No script, no URLs, no `<style>` in html.** Icons are inline SVG with `aria-hidden="true"`, `fill="none" stroke="currentColor" stroke-width="2"`, at most three paths, ≤ 20px.
4. **Interactive components** (button, input, checkbox, toggle, tabs, menu, pagination, accordion, modal) have `:hover`, `:active` where it makes sense, and a visible `:focus-visible` ring (2px, offset 2px). Don't remove the outline without replacing it.
5. **Continuous animation** (`animation:`) comes with `@media (prefers-reduced-motion: reduce) { .root { animation: none; } }` or a still fallback. Hover transitions ≤ 250ms.
6. **Form controls** carry a label: a `<label>` wrapping the control or `aria-label`.

7. **Behaviour comes with the role** (`tools/behaviour.py`, run by build and check): don't hand-write these, the layer adds them.
   - Buttons, menu items and tabs get a disabled state (`:disabled`, `[aria-disabled="true"]`).
   - `role="menu"` gets `data-ug="menu"` (menu.js: arrow keys, Home/End, type-ahead, Esc).
   - Each tablist is wrapped with one `role="tabpanel"` per tab in a `data-ug="tabs"` element (tabs.js links them and adds arrow keys).
   - Tooltip bubbles get `data-ug="tip"` (tooltip.js: aria-describedby, Esc).
   - Modals are a `<dialog>` with an `aria-label` and no `aria-modal`; the layer adds the UA reset and `::backdrop`. The gallery shows them with `open` (non-modal); products call `showModal()`.
   - Table IDs like `INV-2041` and `--num` cells never wrap.
   `BEHAVIOUR` in the same file says per component whether it is CSS only or needs JS; every card shows it.

## Design tokens (theme awareness)

The shared colours are design tokens with one source: `tokens/primitives.json` (raw values), `tokens/light.json` and `tokens/dark.json` (semantic names in the W3C design-tokens format). The build turns them into CSS variables: the gallery's theme (`assets/css/theme.css`) and a public `tokens/tokens.css` people can link. Run `python3 tools/tokens.py` for the current table and a contrast check of every text pair.

Names: `--bg`, `--bg-2`, `--fg`, `--fg-hover`, `--muted`, `--line`, `--accent`, `--on-accent`, `--danger`, `--on-danger`, `--success`, `--warning`. And one number, `--density` (default 1): a look's spacing scale is `--_k: var(--density, 1)`, and a size modifier multiplies it, e.g. `--_k: calc(.85 * var(--density, 1))`. Scale padding, gaps and heights with `--_k`, never text size.

Styles (the theme panel's Crisp and Soft depth) work through two more: `tools/depth.py` rewrites every `border: 1px solid var(--line, #e5e7eb)` to read `--edge` and adds `--lift` as its first shadow layer; 1px and 1.5px `--muted` edges (fields, checkboxes) only gain the lift, so they keep 3:1. Write the plain border; the build adds the rest. Filled looks can add `var(--raise, 0 0 #0000)` to their shadow.

Styles that should follow the theme read these **with the light value as fallback**, e.g. `var(--fg, #111318)`, so copied CSS works anywhere. `check.py` enforces it: an unknown shared variable, a missing fallback or a fallback that differs from the token is an error. Variables private to one style start with `--_`. Styles with their own colour identity (gradients, brand colours, retro palettes, neumorphic) may hard-code colours; then they must still read well on both canvases (give them their own background or a soft shadow/border so they don't vanish on dark).

**Pair each fill with its ink from one mechanism** (R1 in `tools/rules.py`, an error). Many products switch dark mode with a class and never set `color-scheme`, so `light-dark()` keeps its light value while `var(--fg)` turns light: the two must never meet. Either
- the fill follows the tokens, like the ink: a tinted surface is a mix of a token, `color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05)` (the Brutalist cream: exactly `#fffdf5` with the light tokens, a warm near-black with dark ones); a muted ink is a mix of `--fg`; or
- the fill is fixed (a bright yellow, a pinned blue, a white thumb), and every ink, tick or thumb on it is fixed too, written as the light value (`#111318`, `#666e7b`) so light mode doesn't move. A look variable such as `--_sel: #ffd23f` needs that ink wherever it's painted (`.row:has(:checked) { --_fg: #111318; }`); or
- both sides are a `light-dark()` pair (`background: light-dark(#ffe066, …); color: light-dark(#111318, var(--fg, #111318))`): they resolve together, whichever way.

## Quality bar

- **Distinct.** Twenty styles are twenty different ideas, not one button in twenty colours. Vary shape, fill, border, depth, motion, typography, and composition (icon placement, counters, split buttons, loading states).
- **Real.** Each would ship in a product: readable text (contrast ≥ 4.5:1 on its own fill, 3:1 for large text and UI edges), touch-friendly sizes (≥ 36px tall for controls, 44px for mobile-first ones), text that fits (`white-space: nowrap` on buttons).
- **Compact.** CSS ≤ 60 lines (80 absolute max), html ≤ 12 lines. One style, one job; no utility classes.
- **Named well.** The name says the idea (“Soft indigo”, “Brutalist shadow”, “Split action”, “Skeleton row”), never “Style 7”.
- **Copy-ready text.** Realistic microcopy: “Save changes”, “Invite people”, “Export CSV”, not “Button”/“Lorem”.
- **Sample content** is neutral and product-like (names, counts, dates). No real brands or people.

## Complete components (the completeness standard)

A component can be covered end to end instead of as a list of styles. Text inputs are the first (`styles/input.py` with `styles/_input_model.py`). Such a module exposes `MODEL`, a module with:

- `LOOKS`: the visual skins. Every look renders from **one** anatomy template, `render(look, model, uid)`, and gets its CSS from `look_css(look)`. A look is a skin, never a new structure.
- `STATES`: default, hover, focus, filled, disabled, read-only, error, success, loading. Hover and focus carry `force` so the gallery can draw them (build writes `<slug>/forced.css`, gallery only, never copied).
- `CONTENT`: harder content any look must survive (long text, translation, RTL, affixes, icons, multi-line).
- `EDGES`: content, data and environment extremes, each with `title`, `why` (the real problem), `rule` (what the component does) and `ms` (the models to demo).
- `SPEC`: `use`, `avoid` (each with the alternative), `anatomy`, `keys`, `sr` (what a screen reader says), `responsive`, `dos` (don't / do pairs).
- `FAMILIES`.

Hand-built specialised styles stay in `STYLES` as patterns (no `look` key) and are checked like any other style.

`tools/check.py` holds the manifest (`COMPLETE`): the states and edge cases each complete component must have. It fails when one is missing, when any look × state × content × edge render breaks label pairing or ARIA references, or when a look's CSS has no rule for disabled, read-only, invalid, success, loading, focus-visible, hover, reduced motion or forced colours. Templated looks may use ids; `pairing()` validates them. The gallery page (`tools/complete.py`) gives each rendered instance a unique id; copied code uses the readable default.

Model files start with `_` so the checker and builder don't load them as components; `.gitignore` keeps `styles/_*.py` tracked.

**Open and close motion (tools/motion.py).** At build time each style's CSS gains, inside `prefers-reduced-motion: no-preference`, a fade-and-settle for positioned parts hidden by `X[hidden] { display: none; }` (popups), the same plus a backdrop fade for dialogs hidden by `X:not([open]) { display: none; }`, and a height grow for `<details>` parts styled by `[open]` whose class ends in `__item`, `__fold`, `__section` or `__run`. Write the hide rules in those forms and the motion follows.

**Creative set (styles/_creative.py).** Playful, hand-built styles with family "Creative", in three motifs shared across components: Water drop, Jelly and Burst. Groups of components keep theirs in `styles/_creative_<group>.py` (each defines its own `CREATIVE` dict, merged by `_creative.py`); every component file ends with a block that appends `CREATIVE[slug]` to STYLES and adds `"Creative"` to its families when there are any; tools/complete.py shows them in their own Creative section after Patterns. Same rules as patterns: CSS only, base class `{prefix}-{id}` on the root, a :focus-visible ring, a disabled state, and a prefers-reduced-motion block that keeps the end state and drops the motion.

**Spotlight set (styles/_spotlight.py).** Dark looks lit from above, hand-built, with family "Spotlight": each brings its own dark surface (so it reads the same on a light or a dark page), a one-pixel edge that is brightest at the top, one soft glow in the top corner of larger surfaces, and one accent set by `--_a` on the root rule (solid for what is on, a tint with coloured text for what is picked; the text on the solid accent is dark, so keep `--_a` bright). The module builds `SPOTLIGHT[slug]` from shared fragments (`PLATE`, `RAISED`, `SOLID`, `WELL`, `TAG`); a component file ends with a block that appends it to STYLES and adds `"Spotlight"` to its families; tools/complete.py shows them in their own Spotlight section after Creative. Same rules as patterns. Parts that sit on the page outside the dark surface (a switch's label, a focus ring around a button) read the theme tokens; parts inside it use fixed light colours. No grain: it would need an image.

