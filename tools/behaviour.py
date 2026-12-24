"""Behaviour layer: hooks and states that every style of a component gets.

tools/build.py and tools/check.py both run apply() on each style module after loading it, so the
modules in styles/ stay readable and nobody has to hand-write the same hooks twenty times.

  button   a disabled state for every <button> class
  menu     data-ug="menu" on role="menu" (menu.js wires the keys); disabled items
  tabs     a wrapper with data-ug="tabs" and one role="tabpanel" per tab (tabs.js links them); disabled tabs
  tooltip  data-ug="tip" on every bubble (tooltip.js adds aria-describedby and Esc)
  modal    native <dialog>: a UA reset, ::backdrop, display only while open, docking for sheets
  table    IDs like INV-2041 never break; numeric cells stay on one line

BEHAVIOUR says, per component, whether a style works with CSS alone or needs a script, and how the
keyboard works. The build shows it on every card and at the top of every page.
"""
import re

BEHAVIOUR = {
    "button": dict(keys="Native <button>: Tab to reach, Enter or Space to press. Disabled styles cover :disabled and aria-disabled."),
    "input": dict(keys="Native form fields: the browser handles typing, focus and validation states."),
    "select": dict(js="select.js", keys="↓, Enter or Space opens the list; ↑ ↓ move, Home and End jump, typing jumps to a name or filters a searchable list; Enter chooses (toggles in multiple mode), Esc closes and keeps focus on the field. Chips and Clear are real buttons."),
    "checkbox": dict(keys="Native checkboxes and radios: Space toggles, arrow keys move between radios."),
    "radio": dict(keys="Native radios sharing one name: the group is one tab stop, the arrow keys move and choose, Space chooses the focused one."),
    "segmented": dict(keys="A native radio group under the segments: one tab stop, ← → move and choose, Space chooses the focused one."),
    "chips": dict(keys="Filter chips are native checkboxes (Space ticks), choice chips one radio group (one tab stop, arrow keys), action chips buttons. Input chips have a Remove button each; chips.js removes on Enter, Backspace or Delete and moves focus to the next."),
    "searchbar": dict(js="searchbar.js", keys="A labelled type=\"search\" field in a role=\"search\" form: Enter submits. searchbar.js adds Clear (focus returns to the field), Esc to close suggestions and then clear, and ↓ ↑ to move the highlighted suggestion while focus stays in the field; Enter picks it."),
    "carousel": dict(js="carousel.js", keys="Real buttons, in order: Pause (with autoplay), Previous, the dots, Next, then each slide's link. Enter or Space on an arrow moves a slide, on a dot jumps to it, and carousel.js says the new position (“2 of 5”) in a polite status. Previous and Next stay focusable at the ends, marked aria-disabled. Focus or the pointer inside pauses autoplay; under reduced motion it starts paused."),
    "rating": dict(keys="Five native radios sharing one name: the rating is one tab stop, the arrow keys move and choose, Space chooses the focused point. A score is one named image, not a stop."),
    "toggle": dict(keys="Built on a native checkbox: Space toggles it."),
    "tabs": dict(js="tabs.js", keys="← → move between tabs (↑ ↓ on vertical ones), Home and End jump, Tab moves into the panel."),
    "menu": dict(js="menu.js", keys="The button opens it; ↑ ↓ move, Home and End jump, typing jumps to an item, → and ← open and close submenus, Esc closes and returns focus to the button."),
    "pagination": dict(keys="Plain links: Tab and Enter. The current page carries aria-current, and ends that can't be followed have no href."),
    "stepper": dict(keys="Read in order. Done steps can be links back (Tab, Enter); current and future steps are not stops."),
    "accordion": dict(keys="Built on <details> and <summary>: Enter or Space opens and closes a section."),
    "card": dict(keys="One link or one checkbox per card, stretched over it: Tab reaches it, then the card's buttons. Enter follows the link, Space selects."),
    "table": dict(keys="Real <table> markup, so screen readers announce rows and columns. Tab reaches the scrolling region, then each sort button, checkbox and row action."),
    "pricing": dict(keys="Plain links, radios and buttons, no script. The billing switch is two native radios sharing one name: one tab stop, the arrow keys choose Monthly or Yearly, and every price changes at once; a hidden role=\"status\" line says the new prices once, never card by card. Tab then reaches each plan's button and its See all features link. The current plan's button is disabled with the reason in text beside it, linked by aria-describedby."),
    "lightbox": dict(js="lightbox.js", keys="Each thumbnail is a link to its photo: Tab reaches it, Enter follows it. lightbox.js opens the viewer instead, a modal <dialog> named Photo viewer, with focus on Close: Tab moves through Download, Close, Previous and Next and stays inside; ← → move a photo (swapped in right-to-left), Home and End jump to the first and the last, and at the ends Previous and Next stay focusable, marked aria-disabled. Each move is read once from a role=\"status\" line (“4 of 8: caption”). Esc, Close or a press beside the photo closes it, and focus returns to the thumbnail that opened it."),
    "popover": dict(keys="Built on the popover attribute: Enter or Space on the button opens and closes the panel, and the browser reports the button expanded or collapsed. Tab moves from the button into the open panel; Esc, a click outside or Close shuts it and returns focus to the button when it was inside. Nothing is announced on open, and a popover opened from inside another keeps the first open."),
    "coachmark": dict(js="coachmark.js", keys="A non-modal <dialog> named by the step's heading: it never traps focus. Tab goes Don't show again, Skip tour, Back, Next; Skip tour, Done and Got it are submit buttons of its method=\"dialog\" form, so they close it without a script. coachmark.js moves focus to each new step's heading, which reads the counter and title once (no live region), closes on Esc while focus is in the tip and returns focus to the beacon or button that opened it."),
    "modal": dict(js="showModal()", keys="Built on <dialog>: open it with dialog.showModal(). The browser traps focus, closes on Esc and returns focus to the button that opened it; the form's method=\"dialog\" closes it from any button, and autofocus marks where focus starts."),
    "alert": dict(keys="Static messages. Add role=\"status\" (or role=\"alert\" for a failure) only when you insert one after the page loads; Tab reaches its action, link and Dismiss."),
    "filter": dict(keys="Real inputs, selects and buttons: Tab goes search, saved view, Add filter, sort, each chip's Remove, then Clear all. Your script applies the filters, moves focus to the next chip after a remove and updates the role=\"status\" count, which is announced."),
    "bulk": dict(keys="Real buttons: Tab reaches Select all, each action, More, Delete, then Clear selection. The count is a role=\"status\" line, so selection changes are announced; your table script shows the bar, runs the actions and returns focus to the table on clear."),
    "sidenav": dict(keys="Plain links and <details> sections: Tab moves in reading order, Enter follows a link, Enter or Space opens a section. The current page carries aria-current=\"page\"; in the rail the names stay in the markup for screen readers."),
    "breadcrumb": dict(keys="Plain links in an ordered list: Tab and Enter. Separators are hidden from screen readers, the current page is text with aria-current=\"page\", and the folded middle is a <summary> (Enter or Space opens it)."),
    "palette": dict(js="palette.js", keys="⌘K or Ctrl K opens it with showModal() (not from inside a text field or editor unless the dialog has data-keys=\"anywhere\"); focus stays in the search field while ↑ ↓ move the active result (aria-activedescendant), Home and End jump, Enter opens it. Esc clears the query, then closes and returns focus; Backspace in an empty field leaves the scope."),
    "richtext": dict(js="toolbar.js", keys="One Tab stop for the whole bar · ← → move between tools, following the reading direction and wrapping at the ends · Home / End jump to the first or last tool · Enter or Space turns a format on or off, runs Undo or Redo, or opens Link and More · ↑ ↓ stay with the text-style select · ↓ on More opens its menu (↑ ↓ move, Enter ticks a format, Esc closes it and returns focus) · Link opens a labelled field in a popover: Esc closes it and returns focus to Link · Esc hides a tooltip · tools that are off inside a code block stay focusable and say why · the bar formats nothing: Ctrl+B and the other shortcuts belong to your editor"),
    "compare": dict(keys="A real <table> with a <caption>, a column header per plan and a row header per feature, no script: a screen reader reads every cell with its plan and its feature, and ticks carry the words Included or Not included. Headers and cells are not Tab stops. Tab reaches the plan switcher when the container is under 520px (native radios, one stop: ← → or ↑ ↓ choose the plan and show its column, and a status line says which plan is shown), then the scrolling region (the arrow keys scroll it when the table is wider than its frame), then each plan's button in column order (Enter follows it). The current plan has text in place of a button, so there is nothing disabled to land on."),
    "cropper": dict(js="cropper.js", keys='Without cropper.js the picture shows whole, the crop box is hidden, every control is disabled and the hint says that cropping needs JavaScript. The script shows the box and enables the controls, in this Tab order: the crop box, the ratios (native radios, one stop: arrow keys choose; a native select in Darkroom), zoom (a native range: ← → ↑ ↓ step 10%, Home and End go to 100% and 300%), Rotate left, Rotate right, the number fields where a look has them, Reset and Apply. The crop box is one role="slider" named Crop area: ← → ↑ ↓ move it by 1% of the picture, Shift with an arrow key resizes it from its top left corner (with a ratio locked the other side follows), and Esc during a drag puts it back. Nothing needs a drag: a click on the picture centres the box there. The result is said once when a change stops: as the box\'s value (“1280 by 960 at 160, 120”) while it has focus, otherwise by a role="status" line (“Crop 1280 by 720, 16:9”); Reset and Apply say what they did. The script exports no pixels: it fires ug:crop with the crop as numbers.'),
    "cart": dict(js="cart.js", keys='Without cart.js it is a working form: each quantity is a native number field named with its product (type a number or use ↑ ↓), Enter in a quantity presses Update cart, and Remove, Apply and Checkout are submit buttons of their own forms. The script shows a minus and a plus button around each field, in this Tab order per line: Decrease, the quantity, Increase, Remove; then Add a promo code (a native <details>: Enter or Space opens it), the code field, Apply and Checkout. Enter or Space presses a button; Enter in a quantity sets it without posting the form. At 1 the minus button is disabled; at a limit the plus button is disabled, the reason appears under the line and is read with the field, and focus moves to the field. Remove takes the line out and moves focus to Undo, which puts it back and returns focus to its Remove button. A role="status" line says the new subtotal once per change, when the changes stop; it never reads every line.'),
    "invoice": dict(keys="A real <table> of line items with a <caption>, a header per column and a row header per line, and the totals as a <dl> under it, no script: a screen reader reads every amount with its line and its column, every date is a <time> and the status is a word. The invoice is an <article> named by its title and number; the table, the totals and the status are not Tab stops. Tab reaches the first button (Pay invoice, Send invoice or Download receipt, by status), then Download PDF; Enter or Space presses it. In the Statement pattern the table's scroll region is one more Tab stop, so ← and → scroll it from the keyboard. Printing drops the buttons."),
    "ticket": dict(keys='An <article> named by its title, with the date in a <time> and the facts in a <dl>, no script. The ticket, its drawn code and its reference are not Tab stops. Tab reaches Add to wallet, then Download (real buttons: Enter or Space presses them); each is named with the event, or with the holder when several tickets sit in a list. The bars and dots are hidden from screen readers; the booking reference beside them is text, selectable in one click and never translated. Used, Expired and Cancelled are words with what happened and when, and a ticket that is no longer valid has no buttons.'),
    "consent": dict(js="consent.js", keys='A named region, not a dialog: it never takes focus when the page loads and never traps it, and the page behind stays usable. Put it first in the <body> and Tab reaches Reject all, Accept all and Choose cookies before anything else. Without consent.js the two buttons post their form and Choose cookies is a native <details> that opens the categories in place: Space flips a switch (a checkbox with role="switch", off to start) and Save choices posts them. The script opens the categories as a modal <dialog> named Cookie preferences instead, with focus on the first switch: Tab stays inside, and Esc, Cancel or a press outside closes it without saving, puts the switches back and returns focus to Choose cookies. Any choice is said once from a role="status" line (“Saved: only necessary cookies”) and focus moves to Cookie settings, which opens the preferences again. The script sets no cookie and stores nothing: it fires ug:consent with the categories.'),
    "settings": dict(js="settings.js", keys='Without settings.js it is a <form> named by its title, with native controls and a Save changes button. Tab moves through the controls in reading order, one stop per row: Space flips a switch (a checkbox with role="switch"), ↑ ↓ or typing choose in a native select, Enter or Space presses a button. Each control is named by its row\'s label and described by the row\'s explanation. The script hides Save changes and saves each change as it is made: focus stays on the control, the row shows Saving then Saved, and a role="status" line says it once (“Weekly digest turned on. Saved.”). A failed save puts the old value back and shows the reason with Retry, which is described by that sentence and returns focus to the control. A locked or unavailable control is disabled, so Tab skips it; who decides, or why, is text in the row and part of the control\'s description. Destructive actions are buttons that open a confirmation, never switches. settings.js sends nothing itself: it fires a ug:setting event for your code to answer.'),
    "audio": dict(js="audio.js", keys="Without audio.js it is a native <audio controls> element named with the title, then the transcript (a native <details>: Enter or Space opens it). The script swaps in real controls, in this Tab order: Play (its name carries the track and becomes Pause, then Play again), the scrubber, Back 15 seconds, Forward 30 seconds, Mute (a toggle button), volume, speed and Transcript. Enter or Space presses a button. The scrubber and volume are native range inputs: ← → ↑ ↓ step (5 seconds, or 1 in recordings under 5 minutes; 5% for volume), Page Up and Page Down jump, Home and End go to the ends; the scrubber reads the time in words (“2 minutes 10 seconds of 18 minutes”) and Space on it plays or pauses. Speed is a native select. A role=\"status\" line says Playing, Paused, Buffering, Ended or the error, never the time; on an error focus moves to Retry. Starting one player pauses the others, and nothing plays by itself."),
    "video": dict(js="video.js", keys="Without the script it is a native <video controls> with its title. video.js takes the browser's controls off and shows real ones, in this order: Play, the scrubber, Mute, Volume, Captions, Speed, Full screen. Space or K plays and pauses from anywhere in the player (Space on a button presses that button), M mutes, F goes full screen and Esc leaves it. The scrubber and Volume are native ranges: ← → move them, Home and End jump to the ends, and the scrubber's value is spoken in words (“1 minute 24 seconds of 4 minutes 5 seconds”). Speed is a native select. Keys typed in a text field or in the speed list are left alone. A role=\"status\" line says Playing, Paused, Buffering, Ended, Captions on or off, Muted and the error text once each, never the time. Nothing plays until asked."),
    "onboarding": dict(js="onboarding.js", keys="A named region holding an ordered list. Without onboarding.js each step is text with its status in words and its action as a link: Tab goes from link to link. The script makes each step a disclosure button (name, Optional, status): Tab reaches Hide steps, every step in order, the open step's action and Skip step, then Dismiss; Enter or Space opens a step and closes the one that was open. A locked step stays focusable with aria-disabled, opens nothing and says why. Steps are finished in the product, not ticked here: each one is said once from a role=\"status\" line (“Invite your team: done. 3 of 5 done.”) and the next unfinished step opens. Dismiss moves focus to Show checklist, which undoes it."),
    "testimonial": dict(keys="A <figure> with a <blockquote> and a <figcaption>, no script: screen readers read the quote, then who said it. The card is not a link and not a Tab stop. Tab reaches Read more when the quote is long (a native <details>: Enter or Space opens the rest in place and the browser reports it expanded or collapsed), then the source link (Enter follows it), which is named with the company. The stars, the initials and the company mark are hidden from screen readers; the rating is said from hidden text (“Rated 5 out of 5”), and a quote in another language carries lang."),
    "password": dict(js="password.js", keys="One native password field (autocomplete=\"new-password\", no length cap, paste allowed) with its hint and rules as its description: without the script that is the whole component. password.js adds Show, a real button after the field in the Tab order: Enter or Space reveals the password, the button renames itself Hide password, “Password shown.” is said and focus stays on it. Each rule carries hidden text (“, met” or “, not met yet”), the meter is hidden from screen readers, and the level with what is still needed is said once, politely, a second after typing stops, never per key. Enter in the field with rules unmet marks it invalid, names the unmet rules and returns focus to it."),
    "countdown": dict(js="countdown.js", keys="The time left is text in role=\"timer\" with aria-live=\"off\": it is silent while it ticks and can be read at any time, next to the date in a <time> element. Tab reaches one control, the Pause button; Enter or Space holds the digits and the button becomes Resume, which shows the real time left (the deadline never moves). A separate role=\"status\" line speaks only at milestones (1 hour, 10 minutes, 1 minute) and once when it ends. Without countdown.js the markup shows the date in words."),
    "colorpicker": dict(js="colorpicker.js", keys="Tab reaches the swatch button, which opens the panel (so does Alt+↓ in the value field next to it), with focus on the colour area: one role=\"slider\" where ← → change saturation and ↑ ↓ brightness (Shift: 10 at a time). Then the native hue and opacity sliders, the HEX, RGB and HSL toggle buttons, and one stop per swatch group (arrow keys move, Enter or Space chooses). Esc closes and returns focus. Each swatch is named in words and value (“Ocean blue, #1E6FD9”), and the colour is said once, politely, when it settles."),
    "datepicker": dict(js="datepicker.js", keys="Type the date, or open the calendar with its button (or Alt+↓). One day holds the tab stop: ← → move a day, ↑ ↓ a week, Home and End to the ends of the week, Page Up and Page Down a month (Shift: a year). Enter picks and closes, Esc closes and returns focus to the button."),
    "upload": dict(keys="A native file input under the whole zone: Tab reaches it, Enter or Space opens the picker, and dropped files land in it. Then Tab reaches each file's Retry, Cancel or Remove, each named with the file."),
    "slider": dict(js="slider.js", keys="Native range input: ← → step, Page Up and Page Down jump, Home and End go to the ends; a range's thumbs are separate stops. slider.js keeps the fill, the value text and the number fields in step."),
    "drawer": dict(js="showModal()", keys="Built on <dialog>: open it with dialog.showModal() for a task that blocks the page, or dialog.show() inside a grid column to keep the table usable. A modal drawer keeps focus inside, closes on Esc and returns focus to the row that opened it; method=\"dialog\" closes it from Cancel and Close."),
    "toast": dict(keys="Your code adds toasts to a region that's in the page from the start (aria-live=\"polite\"), so they're announced without moving focus. Tab reaches each action and Dismiss; pause the timeout on hover and focus, and dismiss on Esc. Errors don't time out."),
    "tree": dict(js="tree.js", keys="One tab stop. ↑ ↓ move, → opens a folder or enters it, ← closes it or goes to the parent (mirrored in right-to-left), Home and End jump, * opens every sibling, typing jumps to a name, Enter and Space select."),
    "description": dict(keys="Terms and values are read in pairs and aren't Tab stops; Tab reaches each Copy, Show and Edit button, named with its term."),
    "badge": dict(keys="Static labels, skipped by Tab. Chips that remove or filter are real buttons."),
    "avatar": dict(keys="Images, skipped by Tab: one role=\"img\" with the name, presence and count in aria-label. Wrap one in a button to make it interactive."),
    "tooltip": dict(js="tooltip.js", keys="Shows after a short delay on hover and at once on focus, and stays while the pointer is over it. tooltip.js hides it on Esc and links it to its trigger when the markup doesn't."),
    "loader": dict(keys="Not focusable; Tab reaches Cancel when there is one. The status line announces slow, done and failed once. Set aria-busy on the region while it loads; animations stop under reduced motion."),
    "empty": dict(keys="Tab reaches the action, then the link. No results is a status, so it's announced when it appears; a working action keeps focus with aria-disabled."),
    "time": dict(js="time.js", keys="Type a time (9:30, 930pm, 21:30), or open the list with ↓ or Alt+↓. Focus stays in the field: ↑ ↓ move the highlight, Page Up and Page Down an hour, Enter picks, Esc closes and keeps the text. A range's end list shows durations; moving the start keeps the length."),
    "tags": dict(js="tags.js", keys="A native text input: Enter, comma or semicolon adds what's typed, and pasting a list adds every value. Backspace in the empty field moves to the last tag's Remove button; Backspace or Delete there removes it; ← → move between Remove buttons and the field, Esc returns to it. Each Remove is a real button named with its value; changes are announced in a role=\"status\" region."),
    "phone": dict(js="phone.js", keys="The country is a select-only combobox: ↓, Enter or Space opens the list, ↑ ↓ move, Home and End jump, typing filters by name, ISO code or dialling code, Enter chooses, Esc closes and focus stays on it. Then Tab reaches the number (type=\"tel\") and the extension. A number pasted or typed with + or 00 sets the country; the length is checked when you leave the field."),
    "number": dict(js="number.js", keys="One tab stop per field: a text input with role=\"spinbutton\". ↑ ↓ step, Page Up and Page Down step by ten, Home and End go to the minimum and maximum. The − and + buttons are real buttons kept out of the tab order. number.js checks and formats the value when focus leaves, in the field's language."),
    "code": dict(js="code.js", keys="One native text field in every look, boxes included: Tab reaches it; typing, paste and SMS or email autofill (autocomplete=\"one-time-code\") work as in any field, and Enter submits the form. code.js cleans pasted codes and runs the Resend countdown: Tab reaches Resend, which stays focusable while it counts down (aria-disabled), then the other way in."),
    "form": dict(keys="Native fields, a fieldset and real buttons: Tab moves in reading order, Enter in a text field submits (Save), arrow keys move between the radios, and Discard is a reset button. form.js tracks unsaved changes, moves focus to the error summary after a failed Save, and its links put focus in their field."),
    "meter": dict(keys="Not focusable: a meter is read, not operated. Tab reaches the Manage or Upgrade link, then Try again after a failed load. Screen readers hear the label, then the value and any threshold word from aria-valuetext; usage changes aren't announced."),
    "stat": dict(keys="Static tiles aren't Tab stops. A link tile is one link on its label, stretched over the tile: Tab reaches it, Enter follows it, and the figure and change are read as its description. View report and Retry are real links and buttons, named with the metric."),
    "list": dict(keys="Real links, checkboxes and buttons in a <ul>: Tab moves row by row to each row's checkbox, its link (stretched over the row), then its More actions button, then Load more. Enter follows the link, Space toggles the checkbox. Each checkbox and button is named with its row."),
    "timeline": dict(keys="Days are an ordered list, each with an h3 and an ordered list of events. Tab reaches the type filter (native radios: one stop, arrow keys choose), then each attachment and time link (the event's permalink; focus shows the exact time), each Show more (native <details>: Enter or Space), then Load earlier. Your code reloads the list for the chosen type, fetches the earlier page, moves focus to the first new event and writes the result into the role=\"status\" line, which is announced."),
    "calendar": dict(js="calendar.js", keys="One day holds the tab stop: ← → move a day (swapped in right-to-left), ↑ ↓ a week in the month grid, Home and End to the ends of the week; in the narrow agenda the arrows move to the previous and next day shown. Tab then reaches that day's events and +more, then leaves the grid. Enter or Space on a day opens it (aria-selected and a calendar:day event); +more shows the day's other events in place and Esc hides them, returning focus to it. Events are real buttons."),
    "split": dict(js="menu.js", keys="Two real buttons, two Tab stops: the main action, then the arrow, a menu button named after the action (More save options). Enter or Space on the main action runs it. On the arrow, Enter, Space or ↓ opens the menu on the first option (↑ on the last); ↑ ↓ move, Home and End jump, typing jumps to an option, Enter runs it, Esc closes and returns focus to the arrow. A disabled arrow is skipped."),
    "bottomnav": dict(keys="Plain links in a labelled nav: Tab moves through the destinations in order, Enter follows one, and the current page carries aria-current=\"page\" (aria-current=\"true\" on a detail page inside it). The centre New is a real button (Enter or Space); while unavailable it stays focusable with aria-disabled and its reason. A bar that hides on scroll comes back when focus enters it."),
    "appbar": dict(js="appbar.js", keys="Tab goes skip link, workspace, menu button (narrow bars only), each link, then search, notifications, help and account. Enter on the skip link moves to the main content; Enter or Space presses a button. The menu button flips aria-expanded and shows the links under the bar; Esc closes it and returns focus to it. The current area carries aria-current=\"page\"; Ctrl K or ⌘K belongs to your command palette."),
    "toolbar": dict(js="toolbar.js", keys="One Tab stop for the whole bar · ← → move (↑ ↓ when vertical), following the reading direction and wrapping at the ends · Home / End jump to the first or last control · Enter or Space press a button, toggle it or choose an option · ↓ opens Columns or More · a select keeps ↑ ↓ · a text field keeps ← → until the caret is at its start or end · Esc hides the tooltip or closes the menu · unavailable controls stay focusable"),
    "inline": dict(js="inline.js", keys="Tab reaches the Edit button after the value; Enter or Space opens the editor with focus in the field (a one-line value selected). Enter saves (Ctrl+Enter or ⌘+Enter in a multi-line note, where Enter adds a line), Esc cancels and returns focus to Edit; Tab then reaches Save and Cancel. While saving, the buttons keep focus with aria-disabled; Saved is announced from a role=\"status\" line and focus returns to Edit. In a conflict, Enter keeps mine and Esc uses theirs. Read-only values have no button, so Tab skips them."),
    "permissions": dict(js="permissions.js", keys="Native checkboxes in a real table: Tab reaches the scrolling region, then Select all and each checkbox row by row, then Discard and Save; Space toggles, Enter submits. Select all per area toggles every editable box of its role and shows mixed; ticking a permission also ticks the one it needs (and clearing it clears the ones that need it), announced in the role=\"status\" line. The narrow role picker is a native select and needs no script."),
    "notifications": dict(keys="Real links, radios and buttons: Tab reaches Mark all as read, Notification settings, the filter (one stop; arrow keys choose All, Unread or Mentions), Undo or Show when the status line has one, then each notification's link (stretched over the row), its Approve, Decline or Retry, Mark as read and More actions, then View all. New arrivals and results are written into a role=\"status\" line that's in the panel from the start, so they're announced without moving focus. Opened from the bell, your code closes the panel on Esc and returns focus to the bell."),
    "chat": dict(keys="Real buttons and links in reading order: Tab reaches each message's links, file, Show more (a native <details>) and reactions, then its React, Reply and More actions, which appear as soon as anything in the message has focus; Retry follows a message that wasn't sent. Enter or Space presses them; a reaction is a toggle button (aria-pressed). A code block that scrolls is a tab stop, so ← → scroll it. The list is a role=\"log\" (aria-live=\"polite\"): a screen reader reads each message added to its end once, without moving focus, and never re-reads the old ones; the typing indicator sits outside it."),
    "composer": dict(js="composer.js", keys="A labelled <textarea> in a native <form>, with Send as its submit button: Tab reaches Cancel reply and each file's Remove, then the field, Attach files, Add emoji and Send. composer.js makes Enter send and Shift+Enter add a line (not while an input method is composing, an @ list is open or the screen is touch-only), keeps Send aria-disabled while the text is blank, over the limit, sending or uploading, and speaks the count from a role=\"status\" line only in the last 20 characters; ← → move through a formatting toolbar. Without it Enter adds a line, Send sends, and required stops an empty send."),
    "comments": dict(js="comments.js", keys="Real buttons, links and a native form. Tab reaches each comment's time link (its permalink; focus shows the exact time) and More actions, the mentions and links in its text, then the thread's Reply and Resolve; a resolved thread is a native <details> (Enter or Space). More actions is a disclosure: Enter or Space opens it, Tab moves through Edit, Copy link and Delete, Esc closes it and returns focus to the button. In the composer, arrow keys choose Internal note or Visible to customer (native radios), Ctrl+Enter or ⌘+Enter sends, Cancel clears. comments.js opens More actions, keeps the character count live and stops an over-limit send; new and failed comments are announced by the role=\"status\" line without moving focus."),
    "kanban": dict(js="kanban.js", keys="Tab moves through each card's handle and Move button, column by column. On a card's handle, Space or Enter picks the card up; ↑ ↓ move it within its column, ← → move it to the previous or next open column (swapped in right-to-left), Space or Enter drops it, and Esc or leaving the handle puts it back where it was. Move opens a panel inside the card with a column select, a position select, Move and Cancel; Esc closes it and returns focus to Move. A column's fold button collapses or expands it (aria-expanded), and the Board and List buttons switch the layout (aria-pressed). Every pick-up, step, drop, cancel and over-limit move is announced in the board's live region. A locked card's handle and Move button stay focusable (aria-disabled) and announce why the card can't be moved."),
}


def needs_js(slug):
    return bool(BEHAVIOUR.get(slug, {}).get("js"))


def _classes(html, tag_re):
    """First class of every tag matching tag_re, in order, without repeats."""
    out = []
    for tag in re.findall(tag_re, html):
        m = re.search(r'class="([^"]*)"', tag)
        if m and m.group(1).split() and m.group(1).split()[0] not in out:
            out.append(m.group(1).split()[0])
    return out


def _disabled(css, classes, look="opacity: .45; pointer-events: none;"):
    todo = [c for c in classes if f".{c}:disabled" not in css and f'.{c}[aria-disabled' not in css]
    if not todo:
        return css
    sel = ", ".join(f'.{c}:disabled, .{c}[aria-disabled="true"]' for c in todo)
    return css.rstrip() + f"\n{sel} {{ {look} }}"


def _text(inner):
    words = re.sub(r"<[^>]+>", " ", inner).split()
    return " ".join(w for w in words if not w.isdigit() and w not in ("×", "·"))


def _tabs(base, html, css):
    if 'data-ug="tabs"' in html or 'role="tab"' not in html:  # complete looks carry their own panels; segmented radios have none
        return html, css
    tabs = re.findall(r'<(\w+)\b([^>]*\brole="tab"[^>]*)>(.*?)</\1>', html, flags=re.S)
    labels = []
    for _, attrs, inner in tabs:
        label = _text(inner)
        if not label:
            m = re.search(r'aria-label="([^"]*)"', attrs)
            label = m.group(1) if m else "this tab"
        labels.append(label)
    sel = next((i for i, (_, a, _) in enumerate(tabs) if 'aria-selected="true"' in a), 0)
    panels = "\n".join(
        f'<div class="{base}__panel" role="tabpanel" tabindex="0"{"" if i == sel else " hidden"}>The {label} panel.</div>'
        for i, label in enumerate(labels))
    vertical = 'aria-orientation="vertical"' in html
    wrap = f' class="{base}__layout"' if vertical else ""
    html = f'<div{wrap} data-ug="tabs">\n{html.strip()}\n{panels}\n</div>'
    css = css.rstrip() + (
        f"\n.{base}__panel {{ padding: 12px 4px 0; font-size: 13px; line-height: 20px; color: var(--muted, #666e7b); }}"
        f"\n.{base}__panel:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }}")
    if vertical:
        css += (f"\n.{base}__layout {{ display: flex; align-items: flex-start; gap: 16px; }}"
                f"\n.{base}__layout > .{base}__panel {{ padding-top: 6px; }}")
    return html, _disabled(css, _classes(html, r'<\w+\b[^>]*\brole="tab"[^>]*>'))


def _modal(base, html, css):
    dialogs = _classes(html, r"<dialog\b[^>]*>")
    # The UA gives <dialog> a border, padding, canvas colours and fit-content sizing; the reset comes
    # first so the style's own rules win wherever they set the same property.
    # Width and height stay fit-content (UA), so a modal never stretches to the viewport.
    reset = "\n".join(f".{c} {{ margin: auto; padding: 0; border: 0; background: transparent; color: inherit; }}" for c in dialogs)
    own = css
    css = reset + "\n" + css.strip()
    for c in dialogs:
        rule = re.search(rf"\.{re.escape(c)}\s*\{{([^}}]*)\}}", own)
        css += f"\n.{c}::backdrop {{ background: rgba(15, 17, 21, .5); }}"
        if not html.lstrip().startswith("<dialog"):
            # a panel inside a stand-in page: as wide as that page until it is opened as a modal
            css += f"\n.{c}:not(:modal) {{ width: 100%; }}"
        if rule and re.search(r"(^|[;\s])display\s*:", rule.group(1)):
            css += f"\n.{c}:is(dialog):not([open]) {{ display: none; }}"  # dialogs only: look tiles draw the classes on spans
    if base.endswith("side-drawer"):
        css += f"\n.{base}__panel:modal {{ width: min(320px, 100vw); height: 100%; max-height: none; margin: 0 0 0 auto; border-radius: 0; }}"
    if base.endswith("bottom-sheet"):
        css += f"\n.{base}__panel:modal {{ width: min(480px, 100vw); max-width: none; margin: auto auto 0; }}"
    return html, css


def _table(base, html, css):
    if f'class="{base}__id"' in html:
        return html, css  # complete looks wrap their own ids and numbers
    if re.search(r">INV-\d+<", html):
        html = re.sub(r">(INV-\d+)<", rf'><span class="{base}__id">\1</span><', html)
        css = css.rstrip() + f"\n.{base}__id {{ white-space: nowrap; font-variant-numeric: tabular-nums; }}"
    nums = sorted(set(re.findall(rf'\b({re.escape(base)}__[\w-]+--num)\b', html)))
    if nums:
        css = css.rstrip() + "\n" + ", ".join(f".{c}" for c in nums) + " { white-space: nowrap; font-variant-numeric: tabular-nums; }"
    return html, css


def apply(comp, styles):
    """Return the styles with this component's behaviour hooks and states added."""
    slug, prefix = comp["slug"], comp["prefix"]
    out = []
    for s in styles:
        s = dict(s)
        base = f'{prefix}-{s["id"]}'
        html, css = s["html"], s["css"]
        if slug == "button":
            css = _disabled(css, _classes(html, r"<button\b[^>]*>"), "opacity: .5; pointer-events: none; box-shadow: none; transform: none;")
        elif slug == "menu" and 'data-ug="menu"' in html:
            pass  # complete looks wire their own menu and disabled items
        elif slug == "menu":
            html = html.replace('role="menu"', 'role="menu" data-ug="menu"', 1)
            css = _disabled(css, _classes(html, r'<\w+\b[^>]*\brole="menuitem[^"]*"[^>]*>'))
        elif slug == "tabs":
            html, css = _tabs(base, html, css)
        elif slug == "tooltip":
            html = re.sub(r'(class="[\w-]+__bubble[^"]*" role="(?:tooltip|dialog)")', r'\1 data-ug="tip"', html)
        elif slug == "modal":
            html, css = _modal(base, html, css)
        elif slug == "table":
            html, css = _table(base, html, css)
        s["html"], s["css"] = html, css
        out.append(s)
    return out
