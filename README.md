# UI Gallery

Copy-paste UI component styles in plain HTML and CSS. No framework, no build step for the visitor, no sign-up. Every style has hover, focus and reduced-motion handled, follows light and dark through a handful of CSS variables with fallbacks, and is scoped so it never collides with your code.

Live: https://ganeshkumarb.github.io/Component-gallery/

## Layout

```
styles/      one Python module per component: COMPONENT + STYLES (see styles/SCHEMA.md)
src/         the frame: assets/css/gallery.css, assets/js/gallery.js, fonts, favicon
tools/       build.py (styles + src → docs/), check.py (validates style modules)
docs/        the built site, served by GitHub Pages (main branch, /docs)
```

## Work on it

```bash
python3 tools/check.py                 # validate every style module
python3 tools/build.py                 # build docs/ (or: tools/build.py button)
python3 -m http.server 8795 -d docs    # preview at http://localhost:8795/
```

Add a style: open the component's module in `styles/`, append a dict to `STYLES` following `styles/SCHEMA.md`, run the check, build, commit `styles/` and `docs/` together.

Add a component: create `styles/<slug>.py` with `COMPONENT` and 18–24 `STYLES`, add the slug to `ORDER` in `tools/build.py`, build.

## Rules in one breath

Scoped classes (`{prefix}-{id}`, `__part`, `--mod`), no ids, no script, no external assets, labelled controls, visible focus, reduced-motion fallback for animation, contrast ≥ 4.5:1, theme via `--bg --bg-2 --fg --fg-hover --muted --line --accent --on-accent` with fallbacks.

## Licence

MIT for the code and the styles. Fonts: Inter and JetBrains Mono under the SIL Open Font License.
