# UI Gallery for Figma: Community listing

Everything the Figma Community publish form asks for. Publishing needs the owner's Figma account, so this folder is
ready, but nothing has been published.

## Files

| Field | File |
|---|---|
| Icon (128 × 128) | `icon.png` |
| Cover art (1920 × 1080) | `cover.png` |

Both are drawn from `icon.html` and `cover.html`. The cover uses the real Solid button from the built site. To render
them again, serve `docs/` on port 8811, then run Chrome headless on each file:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --window-size=1920,1080 --virtual-time-budget=4000 --screenshot="$PWD/cover.png" "file://$PWD/cover.html"
```

## Name

UI Gallery

## Tagline (under 100 characters)

Paste any UI Gallery style as auto layout, or a look with every state as an interactive component set.

## Description

UI Gallery is a free library of copy-paste interface styles: 51 components, nearly 500 looks, each with every state
and the edge cases real products hit. This plugin brings them into Figma as proper design work, not flat pictures.

- **Auto layout, not a screenshot.** Click Figma on any card in UI Gallery, paste here, and get nested auto layout
  frames with real text, fills, strokes, radii and shadows.
- **Every state as a component set.** From the Inspector, copy a look as a component: one variant per state
  (Default, Hover, Focus, Pressed, Disabled, Loading and more), with text properties and an icon toggle.
- **Plays like the real thing.** Every set is wired for prototypes: hover, press and Tab show their states, a click
  flips, opens, selects or starts the work (Saving, Uploading), which finishes on its own, and errors retry. A single
  look copied from a card comes as a small interactive component with its hover, press and focus.
- **Tokens as variables.** One click adds the UI Gallery colours as variables, with Light and Dark modes, and
  colours that match a token are bound to it.

Works offline: the plugin reads only what you paste and makes no network requests.

Gallery: https://ganeshkumarb.github.io/Component-gallery/

## Tags (up to 12)

design system, components, auto layout, variants, interactive components, prototype, tokens, variables, dark mode,
ui kit, accessibility, enterprise

## Category

Design tools

## Support contact

The GitHub issues page: https://github.com/ganeshkumarB/Component-gallery/issues

## Network access

None (`"allowedDomains": ["none"]` in the manifest). The tokens are built into `code.js` when the site builds the zip.

## Publishing steps (owner only)

1. Build the site (`python3 tools/build.py`), then unzip `docs/figma-plugin.zip`. Use the unzipped copy, because its
   `code.js` has the tokens inside; the copy in `figma-plugin/` does not.
2. In Figma desktop, choose Plugins › Development › Import plugin from manifest, and pick the unzipped `manifest.json`.
3. Choose Plugins › Development › Manage plugins in development, then Publish on UI Gallery.
4. Figma gives the plugin its real id. Copy it into `figma-plugin/manifest.json` (replacing `ui-gallery-paste`) and
   commit, so later versions publish as updates to the same plugin.
5. Fill in the form from this file: icon, cover, name, tagline, description, tags, category, support contact.
6. Figma reviews new plugins before they go live, usually within a few working days.

## Checked before publishing

Run in real Figma on 2026-12-13 (a draft file in a free team), with the plugin's own build code and payloads
taken from the site's Figma copy buttons:

- Variables: 43 added (19 primitives, 24 theme). The free plan allows one mode, so only Light was added and the
  plugin says so. Dark mode needs a paid plan; not tested there.
- Buttons/Solid: 6 variants, a Label text property, 4 interactions (Default: hover → Hover, press → Pressed,
  Tab → Focus; Hover: press → Pressed). Fills bound to theme variables.
- Toggles & switches/Pill: 8 variants, a Label property, 6 interactions, including click On ↔ Off. Disabled,
  Saving and Couldn't save get none. 17 fills bound to variables.
- Found and fixed: one-line labels wrapped because Figma measures text a fraction wider than the browser.
  They now get at least their natural width.
- Not tested: running the plugin from its own window (ui.html paste flow), Figma's review, dark mode on a
  paid plan, FigJam and Slides (the manifest allows Figma design files only).
