# Contributing to UI Gallery

Thanks for helping. The most useful contributions, in order:

1. **A bug in a look**: something that breaks in a state, a browser, dark mode, high contrast, RTL or at 200% zoom. [Report a bug](https://github.com/ganeshkumarB/Component-gallery/issues/new?template=bug.yml).
2. **A new look** for a component that's already here. [Suggest a look](https://github.com/ganeshkumarB/Component-gallery/issues/new?template=new-look.yml) first, with the HTML and CSS, so we can agree it earns a place before you build it in.
3. **A new component.** Open an issue to talk about it first: a complete component is a lot of work (looks, states, edge cases, guidelines, a render script that matches the model).

## What every look must do

The checker enforces most of this; the rest is reviewed by hand.

- **Plain HTML and CSS.** No framework, no external assets. A script only for behaviour HTML can't do (opening a list, arrow keys), shared by the whole component in `src/assets/js/patterns/`.
- **Scoped classes**: `{prefix}-{look}`, parts as `__part`, modifiers as `--mod`. No ids in the CSS.
- **Tokens with fallbacks**: colours come from `--bg --bg-2 --fg --fg-hover --muted --line --accent --on-accent --danger --on-danger --success --warning`, always written as `var(--accent, #2f62e8)` with the light value as the fallback. Spacing scales with `--_k: var(--density, 1)`.
- **Every state**: hover, focus-visible (a ring you can see on light and dark), pressed, disabled and the component's own states (loading, invalid, selected…).
- **Accessibility**: real elements first (button, input, dialog), labelled controls, text contrast of at least 4.5:1 on light and dark, nothing that relies on colour alone, `prefers-reduced-motion` respected, and a visible edge and focus ring in forced colours (Windows high contrast).
- **Real content**: long labels, translated text and RTL don't break it.

## How the code is laid out

```
styles/_<slug>_model.py   the component: looks (LOOKS), states, parts, controls, edge cases, guidelines, render()
styles/<slug>.py          the component's entry: COMPONENT, plus hand-built patterns
src/assets/js/            gallery scripts; patterns/ holds the component scripts people copy
tokens/                   the design tokens (W3C format): primitives, light, dark
tools/build.py            styles + src + tokens → docs/ (the site) and package/ (the npm folder)
tools/check.py            validates every component; CI runs it on each pull request
tools/templates.py        the page templates
figma-plugin/             the Figma plugin; the build zips it with the tokens inside
docs/                     the built site, served by GitHub Pages
```

`styles/SCHEMA.md` has the full rules, including the completeness standard for components.

## Add a look

1. Open `styles/_<slug>_model.py` and add an entry to `LOOKS`: an `id`, a `name`, a `family`, its CSS `rules` (`{c}` stands for the look's class) and a one-line `note` that says when to choose it.
2. Run the checks and build:

   ```bash
   python3 tools/check.py
   python3 tools/build.py
   python3 -m http.server 8795 -d docs   # http://localhost:8795/
   ```

3. Open the component page, open your look in the Inspector, and go through every state, light and dark, Narrow and Wide, and the edge cases tab.
4. Add a line to `changelog.json` under the release that has no date yet.
5. Commit `styles/`, `docs/`, `package/` and `changelog.json` together and open a pull request.

## Pull requests

CI runs the checker and the build. Fill in the checklist in the pull request; screenshots of light and dark help a lot. Keep a pull request to one look or one fix.

By contributing you agree that your work is released under the MIT licence, like the rest of the gallery.
