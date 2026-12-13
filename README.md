# UI Gallery

Copy-paste UI component styles in plain HTML and CSS. No framework, no build step for the visitor, no sign-up. 31 components, each covered end to end: several looks, every state, the edge cases real products hit, and guidelines. Light and dark through a small set of design tokens with fallbacks, and scoped classes that never collide with your code.

Live: https://ganeshkumarb.github.io/Component-gallery/

## What you can take

- **A look**: HTML, CSS, React, Vue, Svelte, Angular or a web component from any card or the Inspector, where you can also change its state, parts and text first.
- **Figma**: a look as an interactive component (hover, press, focus), or with every state as a component set wired for prototypes; the plugin also adds the tokens as variables.
- **Tokens**: `tokens.css` (light and dark), `tokens.json`, Tailwind v4 and v3 files. The theme panel (sliders in the sidebar) previews your accent, density and font, and exports them.
- **Page templates**: settings, sign in and a records list, one HTML file each.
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

## Licence

MIT for the code and the styles. The gallery's own type is Geist and Geist Mono (SIL Open Font License), loaded from Google Fonts; the styles themselves use your page's font.
