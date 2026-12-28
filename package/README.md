# ui-gallery-css

The looks from [Kalai Kit](https://gallery.ganeshuxcraft.in/) as plain CSS files. Version 0.67.0; see the [changelog](https://gallery.ganeshuxcraft.in/changelog/).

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
| Split buttons | `css/split.css` | 13 | `js/menu.js` |
| Toolbars | `css/toolbar.css` | 12 | `js/toolbar.js` |
| Rich text toolbars | `css/richtext.css` | 10 | `js/toolbar.js` |
| Text inputs | `css/input.css` | 11 | `js/input.js` |
| Search bar | `css/searchbar.css` | 8 | `js/searchbar.js` |
| Number inputs | `css/number.css` | 8 | `js/number.js` |
| Selects & comboboxes | `css/select.css` | 9 | `js/select.js` |
| Tag inputs | `css/tags.css` | 7 | `js/tags.js` |
| Phone inputs | `css/phone.css` | 7 | `js/phone.js` |
| Code inputs | `css/code.css` | 8 | `js/code.js` |
| Date pickers | `css/datepicker.css` | 9 | `js/datepicker.js` |
| Time pickers | `css/time.css` | 9 | `js/time.js` |
| Colour pickers | `css/colorpicker.css` | 8 | `js/colorpicker.js` |
| Password strength | `css/password.css` | 8 | `js/password.js` |
| Checkboxes & radios | `css/checkbox.css` | 19 | `js/checkbox.js` |
| Radio buttons | `css/radio.css` | 7 | – |
| Toggles & switches | `css/toggle.css` | 10 | – |
| Segmented control | `css/segmented.css` | 7 | – |
| Chips | `css/chips.css` | 8 | `js/chips.js` |
| Rating | `css/rating.css` | 8 | – |
| Seat pickers | `css/seats.css` | 10 | `js/seats.js` |
| Sliders | `css/slider.css` | 9 | `js/slider.js` |
| File uploads | `css/upload.css` | 9 | – |
| Signature pads | `css/signature.css` | 10 | `js/signature.js` |
| Form sections | `css/form.css` | 9 | `js/form.js` |
| Tabs & segmented controls | `css/tabs.css` | 13 | `js/tabs.js` |
| Dropdown menus | `css/menu.css` | 12 | `js/menu.js` |
| Pagination | `css/pagination.css` | 13 | – |
| Steppers & progress steps | `css/stepper.css` | 12 | – |
| Accordions | `css/accordion.css` | 13 | – |
| Side navigation | `css/sidenav.css` | 9 | – |
| Breadcrumbs | `css/breadcrumb.css` | 7 | – |
| Bottom navigation | `css/bottomnav.css` | 8 | `js/bottomnav.js` |
| Command palettes | `css/palette.css` | 7 | `js/palette.js` |
| Cards | `css/card.css` | 16 | – |
| Pricing cards | `css/pricing.css` | 9 | – |
| Testimonial cards | `css/testimonial.css` | 10 | – |
| Ticket cards | `css/ticket.css` | 10 | – |
| Carousel | `css/carousel.css` | 8 | `js/carousel.js` |
| Lightboxes | `css/lightbox.css` | 8 | `js/lightbox.js` |
| Video players | `css/video.css` | 10 | `js/video.js` |
| Audio players | `css/audio.css` | 10 | `js/audio.js` |
| Image croppers | `css/cropper.css` | 10 | `js/cropper.js` |
| Tables | `css/table.css` | 13 | – |
| Data grids | `css/datagrid.css` | 10 | `js/datagrid.js` |
| Dialogs & modals | `css/modal.css` | 14 | – |
| Drawers & side sheets | `css/drawer.css` | 8 | – |
| Popovers | `css/popover.css` | 10 | – |
| Alerts & toasts | `css/alert.css` | 14 | – |
| Toasts | `css/toast.css` | 7 | – |
| Cookie consent | `css/consent.css` | 10 | `js/consent.js` |
| Badges & chips | `css/badge.css` | 16 | – |
| Avatars | `css/avatar.css` | 13 | – |
| Stat cards | `css/stat.css` | 9 | – |
| Charts | `css/chart.css` | 12 | `js/charts.js` |
| Tooltips | `css/tooltip.css` | 12 | `js/tooltip.js` |
| Coachmarks | `css/coachmark.css` | 10 | `js/coachmark.js` |
| Loaders & progress | `css/loader.css` | 13 | – |
| Usage meters | `css/meter.css` | 8 | – |
| Countdown timers | `css/countdown.css` | 9 | `js/countdown.js` |
| Weather widgets | `css/weather.css` | 10 | – |
| Empty states | `css/empty.css` | 15 | – |
| Filter bars | `css/filter.css` | 8 | – |
| Bulk action bars | `css/bulk.css` | 8 | – |
| Tree views | `css/tree.css` | 7 | `js/tree.js` |
| File managers | `css/files.css` | 10 | `js/files.js` |
| Description lists | `css/description.css` | 8 | – |
| Comparison tables | `css/compare.css` | 10 | – |
| Version compare | `css/diff.css` | 10 | `js/diff.js` |
| List rows | `css/list.css` | 10 | `js/list.js` |
| Activity timelines | `css/timeline.css` | 10 | – |
| Gantt charts | `css/gantt.css` | 10 | – |
| Calendars | `css/calendar.css` | 7 | `js/calendar.js` |
| Org charts | `css/orgchart.css` | 10 | `js/orgchart.js` |
| Mind maps | `css/mindmap.css` | 10 | `js/mindmap.js` |
| Map pins | `css/mappins.css` | 10 | `js/mappins.js` |
| Top app bars | `css/appbar.css` | 7 | `js/appbar.js` |
| Mega menus | `css/megamenu.css` | 10 | `js/megamenu.js` |
| Inline edit | `css/inline.css` | 8 | `js/inline.js` |
| Save bars | `css/savebar.css` | 10 | `js/savebar.js` |
| Approval chains | `css/approval.css` | 9 | `js/approval.js` |
| Rule builders | `css/rules.css` | 9 | `js/rules.js` |
| Import mappers | `css/mapper.css` | 9 | `js/mapper.js` |
| Permission matrices | `css/permissions.css` | 8 | `js/permissions.js` |
| Settings panels | `css/settings.css` | 10 | `js/settings.js` |
| Notification centres | `css/notifications.css` | 8 | – |
| Chat bubbles | `css/chat.css` | 8 | – |
| Message composer | `css/composer.css` | 9 | `js/composer.js` |
| Comment threads | `css/comments.css` | 10 | `js/comments.js` |
| Onboarding checklists | `css/onboarding.css` | 10 | `js/onboarding.js` |
| Kanban boards | `css/kanban.css` | 8 | `js/kanban.js` |
| Workflow builder | `css/flow.css` | 10 | `js/flow.js` |
| Shopping carts | `css/cart.css` | 10 | `js/cart.js` |
| Invoices | `css/invoice.css` | 10 | – |

MIT licensed.
