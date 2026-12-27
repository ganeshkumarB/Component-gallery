# Kalai Kit

*Called UI Gallery until release 0.52.0. Kalai is Tamil for art.*

Copy-paste UI component styles in plain HTML and CSS. No framework, no build step for the visitor, no sign-up. 89 components and 900 styles, each component covered end to end: several looks, every state, the edge cases real products hit, and guidelines. Light and dark through a small set of design tokens with fallbacks, and scoped classes that never collide with your code.

Live: https://gallery.ganeshuxcraft.in/

## What you can take

- **A look**: HTML, CSS, React, Vue, Svelte, Angular or a web component from any card or the Inspector, where you can also change its state, parts and text first.
- **Figma**: a look as an interactive component (hover, press, focus), or with every state as a component set wired for prototypes; the plugin also adds the tokens as variables.
- **Tokens**: `tokens.css` (light and dark), `tokens.json`, Tailwind v4 and v3 files. The theme panel (sliders in the sidebar) previews your accent, density and font, and exports them.
- **Page templates**: twelve modules that work from start to end (dashboard, records, planning, files, messages, team, approvals, sign in, getting started, settings, billing, booking), each with its edge cases and two layouts, one HTML file each, in the theme you pick.
- **Describe it**: say what you need and get the closest styles. With its server running ([ai/](ai/README.md): cost, limits, setup), Claude fills them in too and can match a screenshot.
- **The kit**: all of it in one zip, linked in the footer. `package/` is the same set as an npm package (not published yet).
- **Your collection**: star looks from any component, see them together, share them as a link.

## Layout

```
styles/         one model per component (_<slug>_model.py: looks, states, parts, edge cases, guidelines) and its entry (<slug>.py)
tokens/         design tokens in W3C format: primitives, light, dark
src/            the gallery: assets/css, assets/js (patterns/ holds the scripts some components need)
tools/          build.py (→ docs/ and package/), check.py, tokens.py, templates.py, complete.py (component pages)
figma-plugin/   the Figma plugin; the build zips it with the tokens inside
docs/           the built site, served by GitHub Pages (main branch, /docs)
ai/             the server behind Describe it (Cloudflare Worker), not deployed by this repo
package/        the npm package folder, rebuilt by every full build
changelog.json  releases; the build turns it into /changelog/ and the "Updated in" notes
```

## Work on it

```bash
python3 tools/check.py                 # validate every component
python3 tools/build.py                 # build docs/ and package/ (or: tools/build.py button, for one page)
python3 -m http.server 8795 -d docs    # preview at http://localhost:8795/
```

How to add a look, and what every look must do: [CONTRIBUTING.md](CONTRIBUTING.md). Pull requests run the checker and the build.

## Sunny

Sunny, the mascot from [the portfolio](https://ganeshuxcraft.in/), sits in the corner of every page and answers questions about the gallery (click it or press A). Its engine is the portfolio's own, copied unchanged into `src/assets/sunny/` by `tools/sync_sunny.py`; `sunny-site.js` and `sunny-gallery.css` beside it are the gallery's part (lines, dock, the Mascot setting in the theme panel). Never edit the copied files here: change them in `portfolio-motion/assets/sunny/` and sync.

What Sunny knows about the gallery comes from the build, not from hand-written text: every full build writes `docs/sunny.json` (counts, groups, sets, the latest release, features; `tools/sunny_facts.py`) and puts the same facts into the gallery's copy of `knowledge.js`. The portfolio's Sunny reads the live `sunny.json` when its chat opens, so a release here reaches it without a portfolio deploy.

On every release:

1. `python3 tools/build.py` as usual. It refreshes `docs/sunny.json`, and says so if Sunny's engine copies are behind the portfolio's (then run `python3 tools/sync_sunny.py` and build again).
2. A new feature or page that Sunny should mention: add a line to `FEATURES` in `tools/sunny_facts.py` with the path it lives at (the build fails if that path is missing). New components, styles, sets and releases need nothing.
3. Push. Sunny on the portfolio picks up the new facts on its next chat. The portfolio's fallback copy refreshes on its next release (`tools/s/release.py` runs `tools/sync_gallery.py`).

## Licence

MIT for the code and the styles. The gallery's own type is Geist and Geist Mono, loaded from Google Fonts, and Space Grotesk, shipped in `src/assets/fonts/` (all three under the SIL Open Font License); the styles themselves use your page's font. Icons, fonts and scripts by others are listed with their licences in `THIRD-PARTY-NOTICES.md`. Company and product names and logos in the examples belong to their owners and are not covered by this licence.
