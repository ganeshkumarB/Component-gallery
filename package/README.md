# ui-gallery-css

The looks from [UI Gallery](https://ganeshkumarb.github.io/Component-gallery/) as plain CSS files. Version 0.13.2; see the [changelog](https://ganeshkumarb.github.io/Component-gallery/changelog/).

```sh
npm install ui-gallery-css
```

## Use

Load the tokens once, then only the looks you use. The markup for each look is on its page in the gallery (HTML, React, Vue, Svelte, Angular or Web component tab).

```js
import "ui-gallery-css/tokens.css";              // light and dark, optional: every look has fallbacks
import "ui-gallery-css/css/button/solid.css";    // one look
import "ui-gallery-css/css/input.css";           // or every look of a component
```

Dark mode follows the system, or set `data-theme="dark"` on `<html>`. `--density` (default 1) scales the spacing of most looks.

Some components need a small script for their behaviour (opening a list, arrow keys). Load it once per page:

```html
<script src="node_modules/ui-gallery-css/js/select.js" defer></script>
```

## Tailwind

v4: `@import "tailwindcss"; @import "ui-gallery-css/tokens.css"; @import "ui-gallery-css/tailwind.css";`

v3: `presets: [require("ui-gallery-css/tailwind.preset.js")]`, with tokens.css loaded.

Either gives `bg-accent`, `text-muted`, `border-line` and the other tokens as utilities.

## What's inside

| Component | All styles | Styles | Script |
|---|---|---|---|
| Buttons | `css/button.css` | 18 | – |
| Split buttons | `css/split.css` | 7 | `js/menu.js` |
| Toolbars | `css/toolbar.css` | 7 | `js/toolbar.js` |
| Text inputs | `css/input.css` | 12 | `js/input.js` |
| Number inputs | `css/number.css` | 7 | `js/number.js` |
| Selects & comboboxes | `css/select.css` | 6 | `js/select.js` |
| Tag inputs | `css/tags.css` | 7 | `js/tags.js` |
| Phone inputs | `css/phone.css` | 6 | `js/phone.js` |
| Code inputs | `css/code.css` | 8 | `js/code.js` |
| Date pickers | `css/datepicker.css` | 6 | `js/datepicker.js` |
| Time pickers | `css/time.css` | 6 | `js/time.js` |
| Checkboxes & radios | `css/checkbox.css` | 16 | `js/checkbox.js` |
| Toggles & switches | `css/toggle.css` | 15 | – |
| Sliders | `css/slider.css` | 6 | `js/slider.js` |
| File uploads | `css/upload.css` | 6 | – |
| Form sections | `css/form.css` | 7 | `js/form.js` |
| Tabs & segmented controls | `css/tabs.css` | 15 | `js/tabs.js` |
| Dropdown menus | `css/menu.css` | 12 | `js/menu.js` |
| Pagination | `css/pagination.css` | 16 | – |
| Steppers & progress steps | `css/stepper.css` | 17 | – |
| Accordions | `css/accordion.css` | 15 | – |
| Side navigation | `css/sidenav.css` | 7 | – |
| Breadcrumbs | `css/breadcrumb.css` | 6 | – |
| Bottom navigation | `css/bottomnav.css` | 6 | `js/bottomnav.js` |
| Command palettes | `css/palette.css` | 6 | `js/palette.js` |
| Cards | `css/card.css` | 17 | – |
| Tables | `css/table.css` | 13 | – |
| Dialogs & modals | `css/modal.css` | 15 | – |
| Drawers & side sheets | `css/drawer.css` | 6 | – |
| Alerts & toasts | `css/alert.css` | 15 | – |
| Toasts | `css/toast.css` | 6 | – |
| Badges & chips | `css/badge.css` | 18 | – |
| Avatars | `css/avatar.css` | 17 | – |
| Stat cards | `css/stat.css` | 8 | – |
| Tooltips & popovers | `css/tooltip.css` | 15 | `js/tooltip.js` |
| Loaders & progress | `css/loader.css` | 18 | – |
| Usage meters | `css/meter.css` | 8 | – |
| Empty states | `css/empty.css` | 18 | – |
| Filter bars | `css/filter.css` | 6 | – |
| Bulk action bars | `css/bulk.css` | 6 | – |
| Tree views | `css/tree.css` | 6 | `js/tree.js` |
| Description lists | `css/description.css` | 6 | – |
| List rows | `css/list.css` | 8 | `js/list.js` |
| Activity timelines | `css/timeline.css` | 9 | – |
| Calendars | `css/calendar.css` | 6 | `js/calendar.js` |
| Top app bars | `css/appbar.css` | 6 | `js/appbar.js` |
| Inline edit | `css/inline.css` | 6 | `js/inline.js` |
| Permission matrices | `css/permissions.css` | 7 | `js/permissions.js` |
| Notification centres | `css/notifications.css` | 7 | – |
| Comment threads | `css/comments.css` | 8 | `js/comments.js` |
| Kanban boards | `css/kanban.css` | 6 | `js/kanban.js` |

MIT licensed.
