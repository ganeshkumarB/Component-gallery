# ui-gallery-css

The looks from [UI Gallery](https://gallery.ganeshuxcraft.in/) as plain CSS files. Version 0.39.0; see the [changelog](https://gallery.ganeshuxcraft.in/changelog/).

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
| Buttons | `css/button.css` | 47 | – |
| Split buttons | `css/split.css` | 10 | `js/menu.js` |
| Toolbars | `css/toolbar.css` | 10 | `js/toolbar.js` |
| Text inputs | `css/input.css` | 16 | `js/input.js` |
| Search bar | `css/searchbar.css` | 10 | `js/searchbar.js` |
| Number inputs | `css/number.css` | 10 | `js/number.js` |
| Selects & comboboxes | `css/select.css` | 9 | `js/select.js` |
| Tag inputs | `css/tags.css` | 10 | `js/tags.js` |
| Phone inputs | `css/phone.css` | 9 | `js/phone.js` |
| Code inputs | `css/code.css` | 11 | `js/code.js` |
| Date pickers | `css/datepicker.css` | 9 | `js/datepicker.js` |
| Time pickers | `css/time.css` | 9 | `js/time.js` |
| Colour pickers | `css/colorpicker.css` | 10 | `js/colorpicker.js` |
| Password strength | `css/password.css` | 10 | `js/password.js` |
| Checkboxes & radios | `css/checkbox.css` | 28 | `js/checkbox.js` |
| Radio buttons | `css/radio.css` | 11 | – |
| Toggles & switches | `css/toggle.css` | 16 | – |
| Segmented control | `css/segmented.css` | 10 | – |
| Chips | `css/chips.css` | 10 | `js/chips.js` |
| Rating | `css/rating.css` | 10 | – |
| Sliders | `css/slider.css` | 9 | `js/slider.js` |
| File uploads | `css/upload.css` | 9 | – |
| Form sections | `css/form.css` | 10 | `js/form.js` |
| Tabs & segmented controls | `css/tabs.css` | 19 | `js/tabs.js` |
| Dropdown menus | `css/menu.css` | 16 | `js/menu.js` |
| Pagination | `css/pagination.css` | 19 | – |
| Steppers & progress steps | `css/stepper.css` | 20 | – |
| Accordions | `css/accordion.css` | 18 | – |
| Side navigation | `css/sidenav.css` | 11 | – |
| Breadcrumbs | `css/breadcrumb.css` | 9 | – |
| Bottom navigation | `css/bottomnav.css` | 9 | `js/bottomnav.js` |
| Command palettes | `css/palette.css` | 9 | `js/palette.js` |
| Cards | `css/card.css` | 23 | – |
| Pricing cards | `css/pricing.css` | 10 | – |
| Testimonial cards | `css/testimonial.css` | 10 | – |
| Carousel | `css/carousel.css` | 10 | `js/carousel.js` |
| Lightboxes | `css/lightbox.css` | 10 | `js/lightbox.js` |
| Tables | `css/table.css` | 16 | – |
| Dialogs & modals | `css/modal.css` | 18 | – |
| Drawers & side sheets | `css/drawer.css` | 9 | – |
| Popovers | `css/popover.css` | 10 | – |
| Alerts & toasts | `css/alert.css` | 18 | – |
| Toasts | `css/toast.css` | 9 | – |
| Badges & chips | `css/badge.css` | 22 | – |
| Avatars | `css/avatar.css` | 20 | – |
| Stat cards | `css/stat.css` | 12 | – |
| Tooltips | `css/tooltip.css` | 19 | `js/tooltip.js` |
| Coachmarks | `css/coachmark.css` | 10 | `js/coachmark.js` |
| Loaders & progress | `css/loader.css` | 21 | – |
| Usage meters | `css/meter.css` | 12 | – |
| Countdown timers | `css/countdown.css` | 10 | `js/countdown.js` |
| Empty states | `css/empty.css` | 21 | – |
| Filter bars | `css/filter.css` | 10 | – |
| Bulk action bars | `css/bulk.css` | 9 | – |
| Tree views | `css/tree.css` | 9 | `js/tree.js` |
| Description lists | `css/description.css` | 9 | – |
| List rows | `css/list.css` | 12 | `js/list.js` |
| Activity timelines | `css/timeline.css` | 12 | – |
| Calendars | `css/calendar.css` | 9 | `js/calendar.js` |
| Top app bars | `css/appbar.css` | 9 | `js/appbar.js` |
| Inline edit | `css/inline.css` | 9 | `js/inline.js` |
| Permission matrices | `css/permissions.css` | 10 | `js/permissions.js` |
| Notification centres | `css/notifications.css` | 10 | – |
| Chat bubbles | `css/chat.css` | 10 | – |
| Message composer | `css/composer.css` | 10 | `js/composer.js` |
| Comment threads | `css/comments.css` | 11 | `js/comments.js` |
| Onboarding checklists | `css/onboarding.css` | 10 | `js/onboarding.js` |
| Kanban boards | `css/kanban.css` | 9 | `js/kanban.js` |

MIT licensed.
