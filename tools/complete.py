"""The complete component page: one component covered end to end (the completeness standard in
styles/SCHEMA.md). Used for modules that expose MODEL (see styles/_input_model.py, styles/_button_model.py).
The model may also set: CONTROLS (extra panel choices, such as tone and size), INSPECT_CONTENT, INLINE,
WIDTH_LABEL, LOCKED, ANATOMY_DEMO / _BOX / _SIDES and JS (a helper script some parts need).

Sections: overview, anatomy, styles (each card switches state and content), states matrix, edge cases
(shown in any look), keyboard and screen readers, responsive, do and don't, patterns.
build.py passes itself in as B for the shared shell (head, sidebar, footer, card, icons).
"""
import json
import rounding
import gzip
import re

FORCE = {"hover": (":hover",), "focus": (":focus-visible", ":focus-within", ":focus"), "active": (":active",)}


def _split(sel):
    """Split a selector list on top-level commas (commas inside :has() and :is() stay)."""
    out, depth, cur = [], 0, ""
    for ch in sel:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def forced_css(css, first=None):
    """Gallery-only copies of :hover / :focus rules, switched on by data-force on the specimen,
    so the state switcher and the matrix can show hover and focus without a pointer.
    first = (item, inner), such as ("__option", "__input"): in a group, show the state on the first item only.
    A third entry picks another item, for every state (":nth-child(2)") or per state ({"hover": ":nth-child(2)"})."""
    out = []
    for line in css.splitlines():
        m = re.match(r"^([^@{][^{]*)\{(.*)\}\s*$", line)
        if not m:
            continue
        sels, body = _split(m.group(1)), m.group(2)
        for state, pseudos in FORCE.items():
            hit = [s for s in sels if any(p in s for p in pseudos)]
            if not hit:
                continue
            new = []
            for s in hit:
                for p in pseudos:
                    s = s.replace(p, "")
                if first:
                    item, inner = first[:2]
                    at = first[2] if len(first) > 2 else ":first-child"
                    at = at.get(state, ":first-child") if isinstance(at, dict) else at
                    if re.search(re.escape(item) + r"(?![\w-])", s):
                        s = re.sub(re.escape(item) + r"(?![\w-])", item + at, s, count=1)
                    elif not re.search(re.escape(inner) + r"(?![\w-])", s):
                        continue  # a rule for another part (a tab panel's own focus ring): not this state's item
                    else:
                        s = re.sub(r"(\.[\w-]+?)" + re.escape(inner) + r"(?![\w-])", r"\1" + item + at + r" \1" + inner, s, count=1)
                new.append(f'[data-force="{state}"] {s}')
            if new:
                out.append(f"{', '.join(new)} {{{body}}}")
    return "\n".join(out)


FREE_STATES = [dict(id="default", name="Default"), dict(id="hover", name="Hover"), dict(id="focus", name="Focus"), dict(id="active", name="Pressed")]


def free_meta(comp, s, B):
    """What the Inspector needs for a style that is fixed HTML and CSS (a pattern, Creative or Spotlight style):
    the states its CSS draws, the theme variables it reads, and whether it moves or needs the script."""
    css = s["css"]
    forced = forced_css(css)
    own = set(re.findall(r"(?<![\w-])(--[\w-]+)\s*:", css))  # variables the style sets for itself
    seen = []
    for v in re.findall(r"var\(\s*(--[\w-]+)", css):
        if v not in own and v not in seen:
            seen.append(v)
    return dict(name=s["name"], family=s["family"],
                states=[k for k in FORCE if f'[data-force="{k}"]' in forced],
                vars=seen, replay=s.get("family") == "Creative",
                js=bool(s.get("js", B.behaviour.needs_js(comp["slug"]))))


class Ids:
    """Unique ids for the gallery page; copied code uses the readable default."""
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return f"f{self.n}"





ANIMATES = re.compile(r"(animation|transition)\s*:\s*(?!none)")
INTERACTIVE_TAG = re.compile(r"<(button|a\s[^>]*href|input|select|textarea|summary)\b|tabindex=\"0\"")
ELEMENTS = ("button", "input", "select", "textarea", "dialog", "details", "table", "nav", "progress", "dl")


# keyboard map: the keys each table row names, as KeyboardEvent.key values (letters as "letter")
KEYCAPS = [("Shift", "Shift", "Shift"), ("Ctrl", "Control", "Ctrl"), ("⌘", "Meta", "⌘"), ("Alt", "Alt", "Alt"), ("Tab", "Tab", "Tab"),
           ("Enter", "Enter", "Enter"), ("Space", " ", "Space"), ("Esc", "Escape", "Esc"), ("Backspace", "Backspace", "⌫"),
           ("Delete", "Delete", "Del"), ("Home", "Home", "Home"), ("End", "End", "End"), ("Page Up", "PageUp", "PgUp"),
           ("Page Down", "PageDown", "PgDn"), ("↑", "ArrowUp", "↑"), ("↓", "ArrowDown", "↓"), ("←", "ArrowLeft", "←"), ("→", "ArrowRight", "→")]
CODE = {k: c for k, c, _ in KEYCAPS}


def key_names(label):
    """The keys a row of the keyboard table is about, as data-keys tokens (Space is written "Space")."""
    out = []
    for word, code, _ in KEYCAPS:
        if re.search(r"(?<![\w])" + re.escape(word) + r"(?![\w])", label) or (word == "⌘" and "⌘" in label):
            out.append("Space" if code == " " else code)
    if "Arrow keys" in label:
        out += ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"]
    if re.search(r"a–z|A letter|Typing", label) or re.search(r"\bK\b", label):
        out.append("letter")
    return list(dict.fromkeys(out))


# Touch gestures each component answers to, as the gallery's own code and the native elements behave.
# kind: tap, drag, swipe, hold, or none (people may expect it, and it isn't built in: say so, and say what to use).
GESTURES = {
    "button": [("tap", "Tap", "Runs the action when your finger lifts. Slide off the button before lifting to cancel.")],
    "split": [("tap", "Tap", "The main part runs the default action; the arrow opens the other choices.")],
    "toggle": [("tap", "Tap", "Flips the switch. The label is part of the target, so it can be tapped too.")],
    "radio": [("tap", "Tap", "Chooses the option and clears the one chosen before. The whole row or card is the target.")],
    "segmented": [("tap", "Tap", "Chooses a segment. Swiping along the control is not built in: tap the one you want.")],
    "searchbar": [("tap", "Tap", "Puts the cursor in the field and brings up the keyboard with a Search key; tap × to clear or a suggestion to pick it.")],
    "chat": [("tap", "Tap a message", "Shows its React, Reply and More actions: the bubble takes focus (tabindex=\"-1\"). Tap a reaction to add or remove yours."),
             ("none", "Long-press or swipe to reply", "Not built in: use the Reply action. Add a long-press menu in your app if your users expect one.")],
    "composer": [("tap", "Tap", "Puts the cursor in the field and brings up the keyboard; tap Send to send. On a touch-only screen Enter adds a new line instead of sending."),
                 ("none", "Swipe a message to reply", "Not built in. Use the message's Reply action; the banner's Cancel reply undoes it.")],
    "pricing": [("tap", "Tap", "Tap Monthly or Yearly to change every price at once, or a plan's button to choose it. Buttons are 40px tall, 44px when the cards stack on a phone."),
                ("none", "Swipe between plans", "Not built in: on a phone the cards stack in one column in the same order, so scrolling the page shows each plan.")],
    "lightbox": [("tap", "Tap", "Tap a thumbnail to open its photo; tap Previous or Next (44px each) to move, and Close or the empty area around the photo to close."),
                 ("swipe", "Swipe sideways", "On the photo: swipe left for the next one and right for the previous, the other way round in right-to-left. Scrolling up and down and pinch zoom still work."),
                 ("none", "Swipe down to close", "Not built in: tap Close, or the empty area around the photo.")],
    "popover": [("tap", "Tap", "Opens the panel next to the button; tap the button again, tap outside or tap Close to close it. Under 480px wide it opens as a bottom sheet."),
                ("none", "Swipe the sheet down", "Not built in. Tap outside the sheet, or Close, to close it.")],
    "coachmark": [("tap", "Tap", "Tap a beacon to open its tip, Next or Back to move a step, and Skip tour, Done or Got it to close it. Buttons are 32px tall at the default density and the beacon is a 24px target."),
                  ("none", "Swipe between steps or tap outside to close", "Not built in: the tip stays until a button closes it, so a stray tap on the page never loses the tour. Use Next, Back and Skip tour.")],
    "carousel": [("swipe", "Swipe sideways", "Moves the track and it snaps to the next slide; the dots and counter follow. Tap an arrow or a dot to jump.")],
    "rating": [("tap", "Tap", "Chooses that point and fills the ones before it. Sliding a finger along the points is not built in: tap the one you mean.")],
    "chips": [("tap", "Tap", "Ticks a filter chip, chooses a choice chip, or runs an action. An input chip's × removes it."),
              ("swipe", "Swipe sideways", "A row set to Scroll moves sideways under your finger; rows that wrap don't scroll.")],
    "checkbox": [("tap", "Tap", "Ticks the box. Tapping the label works the same, which makes the target much bigger.")],
    "slider": [("drag", "Drag", "Drag the thumb and the value follows your finger. Tap the track to jump to a point.")],
    "tabs": [("tap", "Tap", "Selects a tab and shows its panel."),
             ("swipe", "Swipe sideways", "In the looks that scroll, a row of tabs too long for the screen scrolls sideways.")],
    "table": [("swipe", "Swipe sideways", "A wide table scrolls sideways inside its frame, so the page itself doesn't."),
              ("none", "Swipe a row", "Swipe actions on rows aren't built in: use the row's checkbox and the bulk bar.")],
    "kanban": [("tap", "Tap Move", "The Move button on each card is the way to move it on touch, and it works with a mouse or keys too."),
               ("none", "Drag on touch", "Not the path here: dragging a card is a desktop extra. Keep Move on every card.")],
    "menu": [("tap", "Tap", "Opens the menu. Tap outside it to close it again.")],
    "toolbar": [("tap", "Tap", "Runs a tool. The More menu closes when you tap outside it.")],
    "select": [("tap", "Tap", "Opens the list. Tap outside to close it without a change.")],
    "richtext": [("tap", "Tap", "Turns a format on or off, runs Undo or Redo, opens Link or More. More and the link field close when you tap outside them."),
                 ("none", "Swipe", "Not built in: the Mobile bar pattern scrolls sideways with the browser's own scrolling.")],
    "compare": [("tap", "Tap", "Tap a plan's button to choose it. On a phone, tap a plan's name in the switcher to show its column beside the feature names. Buttons and switcher options are at least 36px tall, 44px on touch screens."),
                ("swipe", "Swipe sideways", "With four or five plans, or with the switcher left out, the table scrolls sideways inside its frame and the feature names stay pinned, so the page itself doesn't scroll."),
                ("none", "Swipe between plans", "Not built in: on a phone the switcher changes the plan, so a sideways swipe never fights the page's scroll.")],
"ticket": [("tap", "Tap", "Tap Add to wallet or Download. Both are 40px tall, 44px on touch screens. The ticket itself does nothing when tapped, so nothing is opened by accident at the door."),
               ("hold", "Touch and hold", "On the booking reference: selects the whole code in one go, ready to copy. Nothing in the styles blocks selection."),
               ("none", "Swipe between tickets", "Not built in: several tickets are a list, one under the other. For a row that swipes, put the tickets in a carousel.")],
"invoice": [("tap", "Tap", "Tap Pay invoice or Download PDF. Both are at least 36px tall, 44px on touch screens. The invoice itself does nothing when tapped, so a number, an address or an amount can be selected and copied."),
                ("swipe", "Swipe sideways", "Only in the Statement pattern: its six columns scroll sideways inside their own frame with the invoice numbers pinned, so the page itself doesn't scroll. The six looks never scroll sideways: under 400px the Qty and Unit price columns fold under each description."),
                ("none", "Pinch to zoom the document", "Not built in and not blocked: the invoice is text, so the browser's own zoom and text size work, and rows grow instead of clipping.")],
"settings": [("tap", "Tap", "Tap a switch or its label to flip it: the change is saved at once and the row says Saved. Tap a select to open the system picker, or a button to open what it names. Switches, selects and buttons are 44px tall on touch screens, and always in the Large tiles look."),
                 ("none", "Drag the switch", "Not built in: the thumb doesn't follow your finger. A tap flips it."),
                 ("none", "Swipe a row", "Not built in: rows don't swipe to delete or to show actions. Destructive actions are buttons in the danger zone that open a confirmation.")],
"seats": [("tap", "Tap", "Tap a seat to choose it and again to let it go. The checkbox covers the whole cell, not only the drawn seat: 44px square on touch screens in the looks that scroll, 44px tall and as wide as the row allows in the looks that shrink. A taken seat does nothing; at the limit a free seat stays free and the limit is said again."),
          ("swipe", "Swipe the map", "In Theatre arc, Dark house, Brutalist and the Stadium block a map wider than its container scrolls sideways inside its own region. The page never scrolls sideways."),
          ("none", "Pinch to zoom", "Not built in: the map has no zoom of its own. The browser's pinch zoom works, and seats are 44px targets on touch screens."),
          ("none", "Drag across seats", "Not built in: dragging over a row selects nothing, so scrolling never picks a seat by accident. Tap each seat.")],
"signature": [('drag', 'Draw', 'Draw on the pad with a finger, a pen or a mouse: one set of Pointer Events serves all three. Only the pad holds still under your finger (touch-action: none); the page scrolls from anywhere else. A second finger or a resting palm is ignored.'),
    ('tap', 'Tap', 'A tap on the pad leaves a dot. Draw, Type, Undo, Clear and Adopt signature are 44px targets on touch screens; Type opens the on-screen keyboard with names capitalised.'),
    ('none', 'Shake to undo', 'Not built in: use Undo, which takes back the last stroke and puts back what Clear removed.'),
    ('none', 'Pressure and tilt', 'Not built in: every stroke is one width, so a signature looks the same from a pen, a finger and a mouse.')],
"megamenu": [('tap', 'Tap', 'Tap a top item to open its panel and tap it again to close it; tapping another top item switches, and a tap outside the navigation closes it. Top items and links are 44px tall on touch screens, and every row of the stacked layout is 44px.'),
    ('none', 'Hover to open', 'Not built in: a panel opens on a tap or a click only, so it never opens on the way past and works the same on a touch screen.'),
    ('none', 'Swipe to close', 'Not built in. Tap the top item again, or outside the navigation.')],
"gantt": [('swipe', 'Swipe sideways', 'Scrolls the chart inside its frame when the dates are wider than it; the task names stay pinned at the start.'),
    ('none', 'Drag a bar', "Not built in: bars are drawn from the dates and can't be moved or resized. Change a task's dates in a form, then redraw the chart."),
    ('none', 'Pinch', "Not built in: the scale doesn't zoom. Offer a control that switches between weeks and days, as the Inspector's Dates shown control does.")],
"files": [('tap', 'Tap', 'Tap a checkbox to tick a row, a name to open it, a column header to sort and a view button to switch between list and grid. Checkbox labels, names, headers, view buttons and actions are 44px tall on touch screens, and the checkbox column is 44px wide.'),
    ('none', 'Touch and hold to select', 'Not built in: every row has a checkbox that is always on screen, so nothing depends on a hidden gesture.'),
    ('none', 'Swipe a row to delete', 'Not built in: tick the row and use Delete…, which your product confirms first. A swipe is easy to trigger by accident while scrolling a long list.'),
    ('none', 'Drag to move or to select a range', 'Not built in: tick the rows and use Move…. With a mouse, Shift and a click tick a range.')],
"weather": [('tap', 'Tap', 'Tap °C or °F to change every temperature at once, or Refresh when the data is old. Units and buttons are at least 36px, 44px on touch screens. The rest of the widget does nothing when tapped.'),
    ('swipe', 'Swipe sideways', "Scrolls the hours inside their own frame when they don't fit. The page itself never scrolls sideways."),
    ('none', 'Pull to refresh', 'Not built in: use Refresh, which appears when the data is old.'),
    ('none', 'Swipe between places', 'Not built in: one widget is one place. For several, use the Trip forecast pattern or a list.')],
"diff": [('tap', 'Tap', 'Tap Side by side or One column to change the layout, or a run of unchanged lines to fold it and open it again. Layout options, fold buttons and Try again are 44px tall on touch screens. A line does nothing when tapped, so its text can be selected and copied.'),
    ('swipe', 'Swipe sideways', 'Only code scrolls sideways, inside its own frame. Text wraps, and under 560px the two versions become one column, so the page itself never scrolls sideways.'),
    ('none', 'Swipe a change to accept or reject it', 'Not built in: this compare is for reading. Put Accept and Reject buttons in your own review screen.'),
    ('none', 'Pinch to zoom', "Not built in: there is no zoom of its own. The browser's pinch zoom works, and the text wraps to fit.")],
"mindmap": [('tap', 'Tap', 'Tap a branch name to fold its ideas and tap it again to open them; tap an idea to follow its link. Branch buttons and idea links are 44px tall on touch screens.'),
    ('swipe', 'Swipe sideways', 'Only a map set to Wide scrolls sideways, inside its own frame. Every other map fits, and in a narrow column it turns into an indented list.'),
    ('none', 'Drag a branch or add an idea', 'Not built in: this map is for reading. Use a whiteboard or diagram tool to draw one.'),
    ('none', 'Pinch to zoom the map', "Not built in: the map has no zoom of its own. The browser's pinch zoom works, and folding branches makes a large map smaller.")],
"flow": [('tap', 'Tap', 'Tap a step to select it; Move up, Move down and Remove appear in its card. Tap a plus on the line to add a step there. The whole card is the target, add buttons get 44px of their own on touch screens, and Move and Remove are 44px.'),
    ('swipe', 'Swipe', 'A flow with three branches or a nested condition scrolls sideways inside its own frame, and a capped one scrolls up and down. The page itself never scrolls sideways. In a narrow column the branches stack and nothing scrolls sideways.'),
    ('none', 'Drag a step or draw a line', 'Not built in: a drag needs a pointer and a steady hand. Move up and Move down do the same job with a tap, and the lines follow from the order of the steps.'),
    ('none', 'Pinch to zoom the canvas', "Not built in: the canvas has no zoom of its own. The browser's pinch zoom works.")],
"orgchart": [('tap', 'Tap', 'Tap a person to open their page, or the count of reports to fold the team and open it again. They are two separate targets, each at least 36px tall, 44px on touch screens.'),
    ('swipe', 'Swipe sideways', "In Hairline, Left to right and Night circles a chart wider than its frame scrolls sideways inside it, so the page itself doesn't. On a phone every look is an indented list and nothing scrolls sideways."),
    ('none', 'Drag or pinch the chart', "Not built in: there is no canvas to pan. The browser's own zoom works, and the chart turns into the list as room runs out.")],
"mappins": [('tap', 'Tap', "Tap a pin to open its card and tap it again to close it; a tap on the empty map closes it too. Pins, clusters, the card's link, Close, names and Show on map are 44px targets on touch screens, however small the pin is drawn."),
    ('tap', 'Tap a cluster', 'Fires ug:cluster so your own map can zoom in. If nothing answers it, the card lists the places it stands for.'),
    ('none', 'Pinch, pan or zoom', "Not built in: the ground is a drawing that stands in for your map. Your map library moves; then set each pin's --_x and --_y and call UGMappins.place(section)."),
    ('none', 'Drag a pin', "Not built in: a pin shows where a place is. Change a place's position in a form.")],
"chart": [("tap", "Tap", "Tap anywhere in a column to see its values. The whole height counts, not only the bar."),
    ("drag", "Drag along the plot", "The tip follows from month to month. Dragging up or down still scrolls the page."),
    ("none", "Pinch to zoom in", "Not built in: a zoomed axis hides where it starts. Offer shorter periods as buttons.")],
"datagrid": [("tap", "Tap, then tap again", "The first tap picks a cell, the second opens it to type. A tick turns on the first."),
    ("drag", "Drag the edge of a header", "Changes the width of its column. Double-click it to fit; Shift with ← → from the keyboard."),
    ("swipe", "Swipe sideways", "Scrolls the columns under the frozen one."),
    ("none", "Drag to select, on a touch screen", "Not built in: the same drag scrolls the grid. Hold Shift with the arrows, or use a mouse.")],
"savebar": [("tap", "Tap", "Tap Save or Discard. In a narrow form they share a row of their own and are 44px tall."),
    ("none", "Swipe the bar away", "Not built in: a swipe that threw changes away would be easy to do by accident. Use Discard, which offers Undo."),
    ("none", "Pull to refresh with something unsaved", "The browser reloads the page. With data-leave=\"ask\" it asks first.")],
"approval": [("tap", "Tap", "Tap Approve or Send back. In a narrow card they share the row and are 44px tall."),
    ("tap", "Tap Undo", "Stands in the same place for ten seconds after a decision, so a slip costs nothing."),
    ("none", "Swipe to approve", "Not built in: a decision about money should not happen while scrolling. Use the button.")],
"rules": [("tap", "Tap", "Tap a field to choose with the phone's own list. On a phone every control is 44px tall and a condition takes two lines."),
    ("none", "Drag to reorder", "Not built in: the order of conditions changes nothing. Where order counts, as in First match wins, add Move up and Move down."),
    ("none", "Swipe a condition away", "Not built in: use the cross beside it, which offers Undo.")],
"mapper": [("tap", "Tap", "Tap a field to choose with the phone's own list. On a phone each column is above its field and everything is 44px tall."),
    ("none", "Drag a column to a field", "Not built in: a list does the same without a drag. In Wires the line is a picture of the choice."),
    ("none", "Drop the file here", "That is the step before: use File upload, then hand the text to UGMapper.load().")],
"cropper": [("drag", "Drag the box", "Drag inside the box to move it; it stops at the picture's edges, and a zoomed picture slides under it there. The box holds still under your finger (touch-action: none), so the page doesn't scroll."),
                ("drag", "Drag a handle", "Drag a corner (or a side, in Side panel and Document scan) to resize. Handles are 12px dots with a 44px hit area on touch screens, and a locked ratio keeps its shape."),
                ("tap", "Tap", "Tap the picture outside the box to centre the box there, so nothing needs a drag. Ratios, Rotate, Reset and Apply are 44px targets, and zoom is a slider with a 44px row."),
                ("none", "Pinch to zoom", "Not built in: use the Zoom slider.")],
"cart": [("tap", "Tap", "Tap minus or plus to change a quantity by one, or tap the number to type it on the numeric keyboard. The step buttons, the field, Remove and Undo are 44px tall on touch screens, and the step buttons 44px wide."),
             ("none", "Swipe a line away", "Not built in: use Remove, which leaves an Undo row in the line's place. A swipe is easy to trigger by accident while scrolling a long cart."),
             ("none", "Touch and hold to repeat", "Not built in: holding plus adds one. Tap the number and type a large quantity.")],
"consent": [("tap", "Tap", "Tap Reject all or Accept all to answer, or Choose cookies to open the categories. Tap anywhere on a category's row to flip its switch, then Save choices. Buttons, the Choose cookies row and every switch row are 44px tall on touch screens."),
                ("none", "Swipe the banner away, or tap outside it", "Not built in, on purpose: dismissing is not an answer, so the banner stays until one of its buttons is pressed. In the preferences dialog a tap outside closes it without saving.")],
    "audio": [("tap", "Tap", "Tap Play to start and Pause to stop. Back, Forward, Mute and Retry are 44px targets on touch screens, and speed opens the system picker. Tap the track to jump to a point."),
              ("drag", "Drag the scrubber", "Drag along the track or the waveform and both times follow your finger; the hit area is the full 44px row, not the thin line. Volume drags the same way where the page can set it."),
              ("none", "Swipe to skip", "Not built in: use Back 15 seconds and Forward 30 seconds.")],
    "video": [("tap", "Tap", "Tap Play, or the picture itself, to play and pause. When the bar has faded during playback the first tap only brings it back. Buttons, the speed list and the scrubber are 44px on touch screens."),
              ("drag", "Drag", "Drag the scrubber to move through the video; the time follows as you drag. The volume slider is left out on touch screens, where the device's own buttons set the volume; Mute stays.")],
    "onboarding": [("tap", "Tap", "Tap a step to open it and close the one that was open; tap its action to go and do the task. Step rows, actions, Skip step, Hide steps and Dismiss are all 44px tall on touch screens."),
                   ("none", "Tap a step to tick it off, or swipe it away", "Not built in, on purpose: a step is finished by doing the task in the product. Use Skip step on an optional step, and Dismiss to put the checklist away.")],
    "testimonial": [("tap", "Tap", "Tap Read more to open the rest of a long quote in place and Show less to close it; tap the source link to follow it. Both are at least 24px tall, 44px on touch screens. The card itself does nothing when tapped, so the quote can be selected and copied."),
                    ("none", "Swipe between quotes", "Not built in: one card is one quote. For a row that swipes, put the cards in a carousel.")],
    "password": [("tap", "Tap", "Tap the field to type or paste; tap Show to reveal the password and Hide to mask it again. Show is at least 36px tall, 46px in the Rule chips look."),
                 ("hold", "Touch and hold", "Brings up the system's paste menu in the field. Nothing in the styles or the script blocks paste or a password manager's suggestion.")],
    "countdown": [("tap", "Tap", "Tap Pause to hold the digits and Resume to show the real time left. The button is 44px tall on touch screens; the units themselves do nothing when tapped.")],
    "colorpicker": [("tap", "Tap", "Tap the swatch to open the panel, a swatch to choose it, or HEX, RGB or HSL to rewrite the value. Under 480px the panel opens as a bottom sheet with 44px targets."),
                    ("drag", "Drag", "Drag in the colour area, or along the hue and opacity tracks. The area holds still under your finger (touch-action: none), so the page doesn't scroll."),
                    ("none", "Swipe the sheet down to close", "Not built in: tap outside the sheet, or the swatch button again.")],
    "datepicker": [("tap", "Tap", "Opens the calendar and picks a day. Tap outside to close it.")],
    "time": [("tap", "Tap", "Opens the list of times. Tap outside to close it.")],
    "input": [("hold", "Touch and hold", "Brings up the system's select, copy and paste menu. Nothing in the styles blocks it.")],
    "upload": [("tap", "Tap", "Opens the system's file picker.")],
    "drawer": [("none", "Swipe to close", "Not built in. The close button and Esc close it; add a swipe only next to them, never instead.")],
    "modal": [("none", "Swipe to close", "Not built in. The close and cancel buttons and Esc close it.")],
    "toast": [("none", "Swipe away", "Not built in. The Dismiss button closes it.")],
}


def touch_map(slug, B):
    rows = GESTURES.get(slug)
    if not rows:
        return ""
    def row(kind, name, desc):
        tag = '<span class="tag">Not built in</span>' if kind == "none" else ""
        return (f'<li class="gst__row gst__row--{kind}"><span class="gst__stage" aria-hidden="true"><span class="gst__track"></span>'
                f'<span class="gst__dot"></span></span><span class="gst__name">{B.esc(name)}{tag}</span>'
                f'<span class="gst__desc">{B.esc(desc)}</span></li>')
    return f'''    <div class="gl" id="touch">
      <h3 class="sub">Touch</h3>
      <ul class="gst" data-gst>{"".join(row(*r) for r in rows)}</ul>
    </div>
'''


def own_radios(html, tag):
    """A drawn copy's radio groups get their own names, so another copy on the page can't take their choice."""
    return re.sub(r"<input\b[^>]*>", lambda m: re.sub(r'(\sname=")([^"]+)(")', rf"\g<1>\g<2>--{tag}\g<3>", m.group(0), count=1)
                  if re.search(r'\stype="radio"', m.group(0)) else m.group(0), html)


def keyboard_map(spec, html, B, uid):
    """Keycaps for every key the table names, over a live demo: press a key in the demo and its cap and rows light up."""
    names = list(dict.fromkeys(k for label, _ in spec["keys"] for k in key_names(label)))
    if not names or not INTERACTIVE_TAG.search(html):
        return ""
    caps = []
    for word, code, cap in KEYCAPS:
        tok = "Space" if code == " " else code
        if tok in names:
            caps.append(f'<kbd class="kmap__key" data-k="{tok}" title="{B.esc(word)}">{B.esc(cap)}</kbd>')
    if "letter" in names:
        caps.append('<kbd class="kmap__key" data-k="letter" title="A letter">A–Z</kbd>')
    return f'''      <div class="kmap" data-kmap>
        <div class="kmap__demo canvas canvas--cell"><div class="specimen">{B.demo(own_radios(html, "kmap"), "kmap-" + uid())}</div></div>
        <div class="kmap__side"><p class="kmap__hint">Click into the demo and press a key: its cap and its row light up.</p><div class="kmap__keys" aria-hidden="true">{"".join(caps)}</div></div>
      </div>
'''


def creative_dd(creative, B, ico):
    """One more Do and don't on pages with a Creative set: one moment that moves, against the same motion everywhere."""
    if not creative:
        return ""
    s, esc = creative[0], B.esc
    def copy(i):  # each copy gets its own radio group names, so the pictures don't steal each other's choice
        return re.sub(r'\bname="([^"]+)"', lambda m: f'name="{m.group(1)}-dd{i}"', s["html"])
    one = B.picture(B.demo(copy(0), "dd-" + s["id"]))
    many = "".join(f'<div class="dd__rep">{B.picture(B.demo(copy(i), f"dd{i}-" + s["id"]))}</div>' for i in (1, 2, 3))
    return f'''<li class="dd">
  <figure class="dd__item dd__item--dont"><div class="canvas canvas--cell dd__many" role="img" aria-label="{esc(s["name"])} used three times in a row">{many}</div><figcaption>{ico("x")}<span>Put creative motion on every control. Repeated across a form or table, it stops meaning anything and slows people down.</span></figcaption></figure>
  <figure class="dd__item dd__item--do"><div class="canvas canvas--cell" role="img" aria-label="{esc(s["name"])} used once">{one}</div><figcaption>{ico("check")}<span>Save it for one moment that matters: something finished, won or done for the first time.</span></figcaption></figure>
</li>'''


def creative_row(comp, row):
    """The Creative set is all motion, so its row says how much of it calms down and keeps focus."""
    cs = [s for s in comp["styles"] if s.get("family") == "Creative"]
    moving = [s for s in cs if ANIMATES.search(s["css"])]
    rm = sum(1 for s in moving if "prefers-reduced-motion" in s["css"])
    inter = [s for s in cs if INTERACTIVE_TAG.search(s["html"])]
    fv = sum(1 for s in inter if ":focus-visible" in s["css"] or ":focus-within" in s["css"])
    ok = rm == len(moving) and fv == len(inter)
    focus = f" {fv} of {len(inter)} that take input keep a visible focus ring." if inter else ""
    return row("ok" if ok else "part", "Creative set",
               f'{len(cs)} <a href="#creative">creative styles</a>: {rm} of {len(moving)} that move have a reduced-motion rule (checked at build, not watched).{focus}')


def a11y_card(comp, B, tokens_ok):
    """Accessibility at a glance: only what the build can see in every look, with its limits said plainly."""
    esc = B.esc
    looks = [s for s in comp["styles"] if s.get("look")]
    n = len(looks)
    html = " ".join(s["html"] for s in looks)
    every = lambda f: sum(1 for s in looks if f(s))
    interactive = bool(INTERACTIVE_TAG.search(html))
    animated = [s for s in looks if ANIMATES.search(s["css"])]
    rm = sum(1 for s in animated if "prefers-reduced-motion" in s["css"])
    fv = every(lambda s: ":focus-visible" in s["css"])
    fc = every(lambda s: "forced-colors" in s["css"])
    themed = every(lambda s: not re.search(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"var\(--[\w-]+, *#[0-9a-fA-F]+\)", "", s["css"])))
    tags = [t for t in ELEMENTS if re.search(rf"<{t}\b", html)]
    roles = sorted(set(re.findall(r'role="([\w-]+)"', html)) - {"presentation", "none", "list"})
    b = B.behaviour.BEHAVIOUR.get(comp["slug"], {})
    all_ = lambda k: "all" if k == n else f"{k} of"

    def row(state, term, text):
        return f'<div class="ax ax--{state}"><dt>{term}</dt><dd>{text}</dd></div>'

    code = lambda xs, f: ", ".join(f(x) for x in xs)
    sem = []
    if tags:
        sem.append("Built on " + code(tags, lambda t: f"<code>&lt;{t}&gt;</code>"))
    if roles:
        sem.append("ARIA roles " + code(roles, lambda r: f"<code>{esc(r)}</code>"))
    rows = [
        row("ok", "Keyboard", esc(b.get("keys", "")) + (f' Needs <code>{esc(b["js"])}</code>.' if b.get("js") else " Works without JavaScript.")),
        row("ok" if sem else "na", "Semantics", ("; ".join(sem) + ".") if sem else "Plain text and images; nothing to operate."),
        (row("ok" if fv == n else "part", "Focus", f"A visible focus ring in {all_(fv)} {n} core looks.") if interactive
         else row("na", "Focus", "Not interactive, so nothing takes focus.")),
        (row("ok" if rm == len(animated) else "part", "Motion", f"{'Every core look that moves' if rm == len(animated) else f'{rm} of {len(animated)} moving core looks'} stops or shortens with reduced motion.") if animated
         else row("na", "Motion", "Nothing animates.")),
        *([creative_row(comp, row)] if any(s.get("family") == "Creative" for s in comp["styles"]) else []),
        row("ok" if fc == n else "part", "High contrast", f"Windows high contrast (forced colours) rules in {all_(fc)} {n} core looks."),
        row("ok" if tokens_ok and themed == n else "part", "Colour",
            "The theme colours reach 4.5:1 for text in light and dark (checked at build)."
            + (f" {n - themed} of {n} core looks also use fixed colours, such as status reds and greens or a palette of their own; the build doesn't check those." if themed < n else " Every core look uses only them.")),
    ]
    # FG-36: the rows count the core looks. Say which other styles they leave out (the Creative set has its own row)
    fams = [s.get("family") for s in comp["styles"] if not s.get("look") and s.get("family") != "Creative"]
    names = {"Pattern": "patterns", "Spotlight": "Spotlight styles"}
    left = " and ".join(f"{fams.count(k)} {names[k] if fams.count(k) != 1 else names[k][:-1]}" for k in ("Pattern", "Spotlight") if k in fams)
    others = (f'      <p class="ax__note">Counts are over the {n} core looks{"; the Creative set has its own row" if any(s.get("family") == "Creative" for s in comp["styles"]) else ""}.'
              + (f" The {left} on this page aren\'t included." if left else "") + "</p>\n")
    return f'''    <div class="gl" id="a11y">
      <h3 class="sub">Accessibility at a glance <span class="sub__note">What the build checks in every core look.</span></h3>
      <dl class="rules rules--ax">{"".join(rows)}</dl>
{others}      <p class="ax__note">Not yet tested with a screen reader. <a href="#keyboard">Each key and what a screen reader says</a>.</p>
    </div>
'''

def page(comp, comps, B):
    M = comp["model"]
    rel, esc, ico = "../", B.esc, B.ico
    uid = Ids()
    looks, states, content, edges, spec = M.LOOKS, M.STATES, M.CONTENT, M.EDGES, M.SPEC
    outline = looks[0]
    prefix = comp["prefix"]

    def spec_html(L, m, force=""):
        f = f' data-force="{force}"' if force else ""
        return f'<div class="specimen"{f}>{B.demo(M.render(L, m, uid()))}</div>'

    def force_attr(x):
        return f' data-force="{x["force"]}"' if x.get("force") else ""

    # --- styles: the Inspector. One field on a canvas, a properties panel beside it; every switch
    # re-renders the field in the browser (render-input.js, checked against render() by check.py)
    keep = getattr(M, "INSPECT_CONTENT", None)
    inspect_content = [x for x in content if keep is None or x["id"] in keep]
    controls = getattr(M, "CONTROLS", [])
    js = getattr(M, "JS", None)
    locked_name, locked_note = getattr(M, "LOCKED", ("Label", "always on"))

    def radios(name, items, checked, label=lambda x: esc(x["name"])):
        return "".join(
            f'<label class="pick"><input type="radio" name="{name}" value="{x["id"]}"{" checked" if x["id"] == checked else ""}><span>{label(x)}</span></label>'
            for x in items)


    def switch(p):
        note = f' <small>{esc(js["file"])}</small>' if p.get("js") and js else ""
        return (f'<label class="sw"><input type="checkbox" name="insp-part" value="{p["id"]}"{" checked" if p.get("on") else ""}>'
                f'<span class="sw__track" aria-hidden="true"></span><span>{esc(p["name"])}{note}</span></label>')

    def seg(attr, items, on):
        return "".join(f'<button type="button" {attr}="{v}" aria-pressed="{"true" if v == on else "false"}">{esc(t)}</button>' for v, t in items)

    def control(k):
        opts = "".join(f'<label class="pick"><input type="radio" name="insp-ctl-{k["id"]}" value="{o["id"]}"{" checked" if o["id"] == k["default"] else ""}><span>{esc(o["name"])}</span></label>'
                       for o in k["options"])
        return f'<fieldset class="insp__sec" data-insp-model><legend>{esc(k["name"])}</legend><div class="insp__picks">{opts}</div></fieldset>'

    def ctl_default():
        m = {}
        for k in controls:
            m.update(next(o["m"] for o in k["options"] if o["id"] == k["default"]))
        return m

    first = M.render(outline, M.compose(None, None, [p["id"] for p in M.PARTS if p.get("on")], ctl_default()))
    js_note = (f'<p class="insp__note" data-insp-note hidden>{esc(js["note"])} <a href="{rel}assets/js/patterns/{js["file"]}" download="{js["file"]}">{esc(js["file"])}</a>.</p>'
               if js else "")
    # the open style's row: the way back to the grid and its name. It sits above the tabs, which are then about that style.
    back_row = (f'<div class="insp-back" data-sel-row hidden><a class="insp-back__link" href="#looks" data-insp-back>{ico("arrow", "ico ico--back")}<span>All styles</span></a>'
                f'<span class="insp-back__hint">Esc</span><span class="insp-back__sel"><b data-sel-name></b><span data-sel-fam></span></span>'
                f'<button class="insp-back__side" type="button" data-side-toggle aria-expanded="true" aria-controls="ug-side">{ico("rows")}<span data-side-label>Hide component list</span></button></div>')
    CODE_MORE = [("tsx", "React TS"), ("vue", "Vue"), ("svelte", "Svelte"), ("angular", "Angular"), ("wc", "Web component"), ("prompt", "AI prompt"), ("embed", "Embed"), ("changes", "Changes")]
    ptab = lambda k, n, on=False: (f'<button type="button" role="tab" id="insp-pt-{k}" aria-controls="insp-pp-{k}" aria-selected="{"true" if on else "false"}" data-ptab="{k}"{"" if on else ' tabindex="-1"'}>{n}</button>')
    pane = lambda k: f'<div class="insp__pp" role="tabpanel" id="insp-pp-{k}" aria-labelledby="insp-pt-{k}" data-pp="{k}">'
    inspector = f'''<div class="insp{" insp--inline" if getattr(M, "INLINE", False) else ""}" data-insp>
      <div class="insp__work">
        <div class="insp__bar">
          <h3 class="insp__name" tabindex="-1" data-insp-title><b data-insp-name>{esc(outline["name"])}</b><span class="insp__sr" data-insp-kind> look</span><span data-insp-fam hidden>{esc(outline["family"])}</span></h3>
          <button class="act act--save" type="button" data-save="{esc(comp["slug"])}:{outline["id"]}" data-name="{esc(outline["name"])}" aria-pressed="false" data-label="Save %s to your collection" aria-label="Save {esc(outline["name"])} to your collection" title="Save to your collection">{ico("star")}</button>
          <div class="insp__view">
            <button class="act act--replay" type="button" data-insp-replay aria-label="Replay the motion" title="Play the motion again" hidden>{ico("replay")}<span>Replay</span></button>
            <div class="seg seg--ico" role="group" aria-label="Canvas theme"><button type="button" data-canvas-theme="light" aria-pressed="false" aria-label="Light canvas" title="Light canvas">{ico("sun")}</button><button type="button" data-canvas-theme="dark" aria-pressed="false" aria-label="Dark canvas" title="Dark canvas">{ico("moon")}</button></div>
            <div class="seg seg--dev" role="group" aria-label="Device preview">{"".join(f'<button type="button" data-device="{k}" data-w="{w}" aria-pressed="false" aria-label="{n} preview, {w} pixels wide" title="{n} · {w}">{ico("dev-" + k)}<span class="seg__w">{w}</span></button>' for k, n, w in [("phone", "Phone", 390), ("tablet", "Tablet", 768), ("desktop", "Desktop", 1280)])}</div>
            <details class="imenu imenu--view" data-menu><summary class="act" title="View">{ico("sliders")}<span>View</span>{ico("down", "ico imenu__chev")}</summary>
              <div class="imenu__pop">
                <label class="sw sw--notes imenu__sw" title="Plays every preview at a quarter of its speed"><input type="checkbox" data-slow><span class="sw__track" aria-hidden="true"></span><span>Slow-mo</span></label>
                <p class="imenu__h">{esc(getattr(M, "WIDTH_LABEL", "Field width"))}</p>
                <div class="seg seg--fill" role="group" aria-label="{esc(getattr(M, "WIDTH_LABEL", "Field width"))}">{seg("data-canvas-width", [("narrow", "Narrow"), ("default", "Default"), ("wide", "Wide")], "default")}</div>
                <label class="insp__pair"><span>Compare with</span><select class="insp__select" data-pair><option value="">Nothing</option></select></label>
                <div class="seg" data-compare-wrap hidden><button type="button" data-compare aria-pressed="false" title="Drag to compare the gallery's own theme with yours">Before and after</button></div>
                <p class="imenu__hint">Close the device preview to use these.</p>
              </div></details>
            <details class="imenu" data-menu><summary class="act" title="Export">{ico("export")}<span>Export</span>{ico("down", "ico imenu__chev")}</summary>
              <div class="imenu__pop">
                <button class="imenu__it" data-menu-pick type="button" data-figma="insp-{outline["id"]}" data-label="Copy %s as Figma layers" aria-label="Copy {esc(outline["name"])} as Figma layers" title="Copy as layers, then paste in Figma">{ico("figma")}<span>Figma layers</span></button>
                <button class="imenu__it" data-menu-pick type="button" data-figma-set data-label="Copy %s as a Figma component with every state" aria-label="Copy {esc(outline["name"])} as a Figma component with every state" title="Every state as a variant, for the Kalai Kit plugin">{ico("figma")}<span>Figma component, every state</span></button>
                <button class="imenu__it" data-menu-pick type="button" data-insp-link data-label="Copy a link to %s as set up" aria-label="Copy a link to {esc(outline["name"])} as set up" title="A link that reopens this style with its state, words and canvas">{ico("link")}<span>Link to this setup</span></button>
              </div></details>
          </div>
        </div>
        <div class="insp__canvas canvas" data-width="default">
          <div class="specimen insp__spec" aria-live="off">{first}</div>
          <fieldset class="insp__dock" data-insp-model><legend class="sr">State</legend>{radios("insp-state", states, "default")}</fieldset>
          <fieldset class="insp__dock" data-insp-free hidden><legend class="sr">State</legend>{radios("insp-fstate", FREE_STATES, "default")}</fieldset>
        </div>
        <div class="insp__code">
          <div class="insp__codebar">
            <div class="insp__tabs" role="tablist" aria-label="Code">
              <button type="button" role="tab" id="insp-tab-html" aria-selected="true" aria-controls="insp-code" data-lang="html">HTML</button>
              <button type="button" role="tab" id="insp-tab-css" aria-selected="false" aria-controls="insp-code" data-lang="css" tabindex="-1">CSS</button>
              <button type="button" role="tab" id="insp-tab-tailwind" aria-selected="false" aria-controls="insp-code" data-lang="tailwind" tabindex="-1">Tailwind</button>
              <button type="button" role="tab" id="insp-tab-react" aria-selected="false" aria-controls="insp-code" data-lang="react" tabindex="-1">React</button>
              <button type="button" role="tab" id="insp-tab-tsx" aria-selected="false" aria-controls="insp-code" data-lang="tsx" tabindex="-1" hidden>React TS</button>
              <button type="button" role="tab" id="insp-tab-vue" aria-selected="false" aria-controls="insp-code" data-lang="vue" tabindex="-1" hidden>Vue</button>
              <button type="button" role="tab" id="insp-tab-svelte" aria-selected="false" aria-controls="insp-code" data-lang="svelte" tabindex="-1" hidden>Svelte</button>
              <button type="button" role="tab" id="insp-tab-angular" aria-selected="false" aria-controls="insp-code" data-lang="angular" tabindex="-1" hidden>Angular</button>
              <button type="button" role="tab" id="insp-tab-wc" aria-selected="false" aria-controls="insp-code" data-lang="wc" tabindex="-1" hidden>Web component</button>
              <button type="button" role="tab" id="insp-tab-prompt" aria-selected="false" aria-controls="insp-code" data-lang="prompt" tabindex="-1" hidden>Prompt</button>
              <button type="button" role="tab" id="insp-tab-embed" aria-selected="false" aria-controls="insp-code" data-lang="embed" tabindex="-1" hidden>Embed</button>
              <button type="button" role="tab" id="insp-tab-changes" aria-selected="false" aria-controls="insp-code" data-lang="changes" tabindex="-1" hidden>Changes</button>
            </div>
            <details class="imenu imenu--left" data-menu><summary class="act act--bare"><span>More<span class="sr"> formats</span></span>{ico("down", "ico imenu__chev")}</summary>
              <div class="imenu__pop imenu__pop--two">{"".join(f'<button class="imenu__it" type="button" data-menu-pick data-lang-pick="{k}">{n}</button>' for k, n in CODE_MORE)}</div></details>
            {js_note}
            <button class="act" type="button" data-insp-copy aria-label="Copy the code shown">{ico("copy")}<span>Copy</span></button>
          </div>
          <p class="insp__ids" data-insp-ids hidden></p>
          <pre class="insp__pre" id="insp-code" role="tabpanel" aria-labelledby="insp-tab-html" tabindex="0"><code data-insp-code>{esc(first)}</code></pre>
        </div>
      </div>
      <div class="insp__panel">
        <input type="hidden" name="insp-look" value="{outline["id"]}">  <!-- the look comes from the card opened in the grid -->
        <div class="insp__ptabs" role="tablist" aria-label="Settings" data-ptabs>{ptab("setup", "Setup", True)}{ptab("text", "Text")}{ptab("tweak", "Tweak")}{ptab("checks", 'Checks<span class="insp__flag" data-pt-flag hidden><span class="sr"> (fails AA)</span></span>')}</div>
        <span class="sr" role="status" data-pt-say></span>
        {pane("setup")}
        <div class="insp__sec insp__about" data-insp-free hidden><p class="insp__h">About</p>
          <p class="insp__what" data-insp-about></p>
          <p class="insp__tags"><span class="tag" data-insp-set></span><span class="tag" data-insp-js></span></p></div>
        {"".join(control(k) for k in controls)}
        <div class="insp__sec" data-insp-model><label class="insp__h" for="insp-content">Content</label>
          <select id="insp-content" class="insp__select"><option value="">Plain</option>{"".join(f'<option value="{x["id"]}">{esc(x["name"])}</option>' for x in inspect_content)}</select></div>
        <fieldset class="insp__sec" data-insp-model><legend>Parts</legend>
          <label class="sw sw--locked"><input type="checkbox" checked disabled><span class="sw__track" aria-hidden="true"></span><span>{esc(locked_name)} <small>{esc(locked_note)}</small></span></label>
          {"".join(switch(p) for p in M.PARTS)}
        </fieldset>
        <div class="insp__sec" data-insp-free data-insp-varsec hidden><p class="insp__h">Theme variables</p>
          <p class="insp__vars" data-insp-vars></p>
          <p class="insp__hint">Optional. Each one has a fallback in the CSS.</p></div>
        </div>
        {pane("text")}
        <fieldset class="insp__sec insp__play" data-insp-text><legend class="sr">Text</legend>
          <div class="insp__fields" data-insp-fields></div>
          <div class="insp__fld" data-insp-iconrow hidden><label for="insp-icon">Main icon</label>
            <select id="insp-icon" class="insp__select" data-insp-icon><option value="">As designed</option><option value="none">None</option><option value="plus">Plus</option><option value="check">Check</option><option value="arrow">Arrow</option><option value="download">Download</option><option value="trash">Trash</option><option value="star">Star</option></select></div>
          <p class="insp__hint">Every code tab and Figma copy what you type.</p>
          <button class="act" type="button" data-insp-reset hidden>Reset text and icon</button>
        </fieldset>
        </div>
        {pane("tweak")}
        <fieldset class="insp__sec twk" data-tweak><legend class="sr">Tweak</legend>
          <p class="insp__h">Accent</p>
          <div class="twk__sws" role="group" aria-label="Accent"><button type="button" class="twk__sw twk__sw--none" data-twk-accent="" aria-pressed="true" aria-label="As themed" title="As themed"></button><button type="button" class="twk__sw" data-twk-accent="#2f62e8" aria-pressed="false" aria-label="Blue" title="Blue" style="--sw:#2f62e8"></button><button type="button" class="twk__sw" data-twk-accent="#111318" aria-pressed="false" aria-label="Ink" title="Ink" style="--sw:#111318"></button><button type="button" class="twk__sw" data-twk-accent="#0f766e" aria-pressed="false" aria-label="Teal" title="Teal" style="--sw:#0f766e"></button><button type="button" class="twk__sw" data-twk-accent="#0a7a36" aria-pressed="false" aria-label="Green" title="Green" style="--sw:#0a7a36"></button><button type="button" class="twk__sw" data-twk-accent="#a8431d" aria-pressed="false" aria-label="Rust" title="Rust" style="--sw:#a8431d"></button><button type="button" class="twk__sw" data-twk-accent="#be123c" aria-pressed="false" aria-label="Rose" title="Rose" style="--sw:#be123c"></button><label class="twk__sw twk__sw--pick" title="Pick a colour"><input type="color" data-twk-custom value="#2f62e8" aria-label="Custom accent"></label></div>
          <div class="twk__row"><label class="twk__lab" for="twk-round">Corners</label><input id="twk-round" class="twk__range" type="range" min="0" max="2" step="0.25" value="1" data-twk-round><output class="twk__out" for="twk-round" data-twk-round-out>1×</output></div>
          <div class="twk__row"><label class="twk__lab" for="twk-scale">Scale</label><input id="twk-scale" class="twk__range" type="range" min="0.8" max="1.3" step="0.05" value="1" data-twk-scale><output class="twk__out" for="twk-scale" data-twk-scale-out>100%</output></div>
          <div class="twk__row"><label class="twk__lab" for="twk-motion">Motion</label><select id="twk-motion" class="insp__select" data-twk-motion><option value="">As designed</option><option value="lift">Lift on hover</option><option value="press">Press down</option><option value="pop">Pop on hover</option><option value="glow">Glow on hover</option><option value="rise">Rise in</option></select></div>
          <button class="act" type="button" data-twk-reset hidden>Reset tweaks</button>
        </fieldset>
        </div>
        {pane("checks")}
        <div class="insp__sec axl" data-ax-live data-ax-state="ok"><p class="insp__h">Accessibility<span class="axl__sum" data-ax-sum></span></p>
          <dl class="axl__rows" data-ax-rows></dl>
          <p class="insp__hint">Measured on the style as drawn now: this theme, state and your tweaks. WCAG 2.2 AA. <a href="#a11y">What the build checks</a>.</p></div>
        </div>
      </div>
    </div>'''

    # --- states matrix (FG-24B): one look's row, the first; the picker draws any other look's row in the browser
    # (complete.js, with the renderer check.py holds to render()). The sweep sets window.__ugAllStates and gets every row.
    head_row = "".join(f'<th scope="col">{esc(x["name"])}</th>' for x in states)
    rows = "".join(
        f'<tr><th scope="row">{esc(L["name"])}</th>' + "".join(
            f'<td><div class="canvas canvas--cell">{spec_html(L, x["m"], x.get("force", ""))}</div></td>' for x in states) + "</tr>"
        for L in looks[:1])
    look_opts = "".join(f'<option value="{L["id"]}">{esc(L["name"])}</option>' for L in looks)

    # --- edge cases: the demo and the rule; the reason folds away. FG-24B: the demo ships empty (data-pending) and
    # complete.js draws it with the renderer as it comes near the screen, in the look the picker shows.
    edge_items = []
    for e in edges:
        narrow = " edge__demo--narrow" if any(m.get("width") for m in e["ms"]) else ""
        span = " edge--wide" if e.get("wide") else ""  # demos that need the full row, like an open submenu
        edge_items.append(f'''<li class="edge{span}" id="edge-{e["id"]}">
  <div class="canvas edge__demo{narrow}" data-pending><div class="specimen specimen--stack"></div></div>
  <div class="edge__body">
    <h3 class="edge__title">{esc(e["title"])}</h3>
    <p class="edge__rule">{esc(e["rule"])}</p>
    <details class="edge__why"><summary>Why it matters</summary><p>{esc(e["why"])}</p></details>
  </div>
</li>''')

    # --- guidelines
    use = "".join(f"<li>{esc(x)}</li>" for x in spec["use"])
    avoid = "".join(f'<li>{esc(a)} <span class="ov__alt">→ {esc(b)}</span></li>' for a, b in spec["avoid"])
    full = M.ANATOMY_DEMO
    anat_attrs = (f'data-box="{esc(getattr(M, "ANATOMY_BOX", "__control"))}" data-sides="{esc(json.dumps(getattr(M, "ANATOMY_SIDES", {})))}"'
                  f' data-pick="{esc(json.dumps(getattr(M, "ANATOMY_PICK", {})))}"')
    def opt_tag(req):
        return "" if req == "Required" else '<span class="tag">Optional</span>'
    anat = "".join(
        f'<li data-part="{esc(part)}"><span class="anat__n" aria-hidden="true">{i}</span><span class="anat__name">{esc(n)}{opt_tag(req)}</span>'
        f'<code>{esc(part)}</code><span class="anat__desc">{esc(d)}</span></li>'
        for i, (n, part, req, d) in enumerate(spec["anatomy"], 1))
    keys = "".join(f'<tr data-keys="{" ".join(key_names(k))}"><th scope="row"><kbd>{esc(k)}</kbd></th><td>{esc(v)}</td></tr>' for k, v in spec["keys"])
    kmap = keyboard_map(spec, M.render(outline, {}), B, uid)
    sr = "".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in spec["sr"])
    resp = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in spec["responsive"])
    dos = "".join(f'''<li class="dd">
  <figure class="dd__item dd__item--dont"><div class="canvas canvas--cell">{spec_html(outline, a)}</div><figcaption>{ico("x")}<span>{esc(at)}</span></figcaption></figure>
  <figure class="dd__item dd__item--do"><div class="canvas canvas--cell">{spec_html(outline, b)}</div><figcaption>{ico("check")}<span>{esc(bt)}</span></figcaption></figure>
</li>''' for a, at, b, bt in spec["dos"])

    patterns = [s for s in comp["styles"] if not s.get("look") and s.get("family") not in ("Creative", "Spotlight")]
    creative = [s for s in comp["styles"] if not s.get("look") and s.get("family") == "Creative"]
    spotlight = [s for s in comp["styles"] if not s.get("look") and s.get("family") == "Spotlight"]
    free = patterns + creative + spotlight  # fixed HTML and CSS: the same view as a look, without the model's switches
    def free_tile(s):
        return B.tile(comp, s, view_href=f"#style-{s['id']}")
    look_styles = [s for s in comp["styles"] if s.get("look")]
    # one grid: the looks first, then the patterns, the Creative set and the Spotlight set, with no headings between
    all_styles = look_styles + free
    all_cards = "\n".join([B.tile(comp, s, f"#look-{s['id']}") for s in look_styles] + [free_tile(s) for s in free])

    def grid_cls(items):  # mostly wide items: two equal columns, as on the classic pages
        cls = "grid grid--wide" if items and sum(1 for x in items if x.get("wide")) >= 0.5 * len(items) else "grid"
        return cls + (" grid--xl" if comp.get("xl") else "") + (" grid--roomy" if comp.get("roomy") else "")  # month calendars: room for event titles

    data = {L["id"]: dict(name=L["name"], html=M.render(L, {}), css=rounding.apply(M.look_css(L)), note=L["note"]) for L in looks}
    data.update({f"insp-{L['id']}": dict(name=L["name"], html=first if L is outline else M.render(L, {}), css=rounding.apply(M.look_css(L)), note=L["note"]) for L in looks})
    data.update({s["id"]: dict(name=s["name"], html=s["html"].strip(), css=s["css"].strip(), note=s.get("note", "")) for s in patterns + creative + spotlight})
    inspect = dict(model=M.render_data(), looks={L["id"]: dict(name=L["name"], family=L["family"]) for L in looks},
                   states={x["id"]: dict(m=x["m"], force=x.get("force", "")) for x in states},
                   content={x["id"]: x["m"] for x in inspect_content},
                   controls={k["id"]: {o["id"]: o["m"] for o in k["options"]} for k in controls},
                   jsParts=js["parts"] if js else [],
                   # FG-24A: edge cases and the anatomy in another look are drawn on demand by the renderer (held to
                   # render() by check.py), not shipped as a template of every case in every look
                   edges={e["id"]: e["ms"] for e in edges}, anatomy=M.ANATOMY_DEMO,
                   free={s["id"]: free_meta(comp, s, B) for s in free})
    payload = json.dumps(dict(styles=data, inspect=inspect), ensure_ascii=False).replace("</", "<\\/")

    # --- header: the title and its files, what it is, then the three counts that matter
    def kb(n):
        return (f"{n / 1024:.1f}".rstrip("0").rstrip(".") + " KB") if n >= 1024 else f"{n} B"
    slug = esc(comp["slug"])
    gz = "Gzipped. Copy one style and you carry only its part."
    files = [("styles.css", f'href="styles.css" download="{slug}-styles.css"', kb(len(gzip.compress(B.component_css(comp).encode(), mtime=0))),
              f'All {len(comp["styles"])} styles in one file')]
    if js:
        facts = js["facts"][:1].upper() + js["facts"][1:]
        files.append((js["file"], f'href="{rel}assets/js/patterns/{js["file"]}" download="{js["file"]}"',
                      kb(len(gzip.compress((B.SRC / "assets" / "js" / "patterns" / js["file"]).read_bytes(), mtime=0))), facts))
    if len(files) == 1:
        name, attrs, size, _ = files[0]
        download = f'<a class="act head__dl" {attrs}>{ico("download")}<span><span class="head__dlw">Download </span>{esc(name)}</span><small title="{gz}">{size}</small></a>'
    else:
        items = "".join(f'<a class="head__file" {attrs}><span><b>{esc(name)}</b><small>{esc(what)}</small></span><span class="head__kb" title="{gz}">{size}</span></a>'
                        for name, attrs, size, what in files)
        download = (f'<details class="head__dl" data-menu><summary class="act">{ico("download")}<span>Download</span>{ico("chev", "ico head__chev")}</summary>'
                    f'<div class="head__menu">{items}</div></details>')
    def stat(href, n, label):
        return f'<li><a href="#{href}"><b>{n}</b><span>{label}</span></a></li>'
    stats = stat("looks", len(all_styles), "Styles") + stat("states", len(states), "States") + stat("edges", len(edges), "Edge cases")
    meta = []
    if js:
        link = f'<a {files[1][1]}>{esc(js["file"])}</a>'
        meta += [f"<span>Needs {link}</span>"] if js.get("required") else ["<span>CSS only</span>", f"<span>{link} optional</span>"]
    else:
        meta.append("<span>CSS only</span>")
    upd = B.updated_in(comp["slug"])
    if upd:
        meta.append(f'<span><a href="{rel}changelog/#{B.vid(upd["version"])}">Updated in {upd["version"]}</a></span>')

    def fold(fid, name, n, body):
        """One tab's panel. Without JavaScript the panels stack, each under its heading."""
        count = f' <span class="pane__n">{n}</span>' if n else ""
        return f'''  <section class="pane" id="{fid}" data-pane>
    <h2 class="pane__title">{name}{count}</h2>
    <div class="pane__body">
{body}    </div>
  </section>
'''
    states_body = f'''    <div class="panel__bar"><p class="panel__lead" data-states-lead>Every state of one look. Switch the look to compare.</p>
      <label class="state"><span>Show in</span><select data-state-look>{look_opts}</select></label></div>
    <ul class="edges scards" data-state-cards aria-label="States" hidden></ul>
    <div class="matrix" role="region" aria-label="Looks by state" tabindex="0"><table><thead><tr><th scope="col">Look</th>{head_row}</tr></thead><tbody>{rows}</tbody></table></div>
'''
    edges_body = f'''    <div class="panel__bar"><p class="panel__lead" data-edges-lead>Real content, data and environments, and the rule each one follows.</p>
      <label class="state"><span>Show in</span><select data-edge-look>{look_opts}</select></label></div>
    <ul class="edges">{"".join(edge_items)}</ul>
'''
    guide_body = f'''    <div class="gl gl--style" data-style-note hidden><h3 class="sub"><span data-style-note-name></span><span class="sub__note">About this style</span></h3><p class="gl__about" data-style-note-text></p></div>
{a11y_card(comp, B, not B.tokens.contrast_problems(B.TOKENS))}    <div class="gl" id="overview">
      <h3 class="sub">When to use</h3>
      <div class="ov">
        <ul class="ov__list">{use}</ul>
        <ul class="ov__list ov__list--no">{avoid}</ul>
      </div>
    </div>
    <div class="gl" id="anatomy">
      <h3 class="sub">Anatomy <span class="sub__note">Point at a part to find it.</span></h3>
      <div class="anat">
        <div class="canvas anat__demo" data-prefix="{prefix}-{outline["id"]}" data-base="{prefix}-" data-look="{outline["id"]}" {anat_attrs}>{spec_html(outline, full)}<div class="anat__mark" aria-hidden="true" hidden></div><div class="anat__pins" aria-hidden="true"></div></div>
        <ol class="anat__list">{anat}</ol>
      </div>
    </div>
    <div class="gl" id="dos">
      <h3 class="sub">Do and don't</h3>
      <ul class="dds">{dos}{creative_dd(creative, B, ico)}</ul>
    </div>
    <div class="gl" id="keyboard">
      <h3 class="sub">Keyboard and screen readers</h3>
{kmap}      <div class="kv2">
        <table class="kv"><caption class="sr">Keyboard</caption><tbody>{keys}</tbody></table>
        <table class="kv"><caption class="sr">What a screen reader says</caption><tbody>{sr}</tbody></table>
      </div>
    </div>
{touch_map(comp["slug"], B)}    <div class="gl" id="responsive">
      <h3 class="sub">Responsive and environment</h3>
      <dl class="rules">{resp}</dl>
    </div>
'''
    # a vibe chip shows only when it narrows the grid to at least three styles; with none of those, the row goes
    # (the Theme panel in the top bar sets how the styles are drawn)
    vc = {k: n for k, n in B.vibes.counts(comp["slug"], all_styles).items() if n >= 3}
    if len(vc) == 1 and next(iter(vc.values())) == len(all_styles):
        vc = {}   # one chip that holds every style is the same as All
    chips = "" if not vc else (
        '<div class="vibes__chips" role="group" aria-label="Vibe">'
        f'<button class="chip" type="button" data-vibe="" aria-pressed="true">All<span class="chip__n">{len(all_styles)}</span></button>'
        + "".join(f'<button class="chip" type="button" data-vibe="{k}" aria-pressed="false" title="{esc(t)}">{esc(n)}<span class="chip__n">{vc[k]}</span></button>'
                  for k, n, t in B.vibes.VIBES if k in vc)
        + "</div>")
    vibe_bar = (f'<div class="vibes" data-vibes>{chips}<div class="vibes__end">'
                f'<p class="vibes__n" aria-live="polite"><span data-shown>{len(all_styles)}</span> of {len(all_styles)}</p></div></div>') if chips else ""
    grp = B.group_of(comp["slug"])
    crumbs = f'<a href="{rel}">Components</a>' + (f'<span aria-hidden="true">/</span><a href="{rel}#{esc(grp.lower())}">{esc(grp)}</a>' if grp else "")
    jump = "".join(f'<a href="#{h}" data-tab="{h}">{n}</a>' for h, n, on in [("looks", "Styles", True), ("states", "States", True), ("edges", "Edge cases", True), ("guidelines", "Guidelines", True)] if on)
    title = f'{comp["name"]} · {len(all_styles)} styles, {len(states)} states, {len(edges)} edge cases · {B.SITE["name"]}'
    desc = f'{comp["blurb"]} Plain HTML and CSS, light and dark.'
    css_links = f'<link rel="stylesheet" href="styles.css?v={B.VER}">\n<link rel="stylesheet" href="forced.css?v={B.VER}">\n'
    return B.head(title, desc, rel, css_links, B.SITE["url"] + comp["slug"] + "/") + B.sidebar(rel, comps, comp["slug"]) + f'''<main id="main" class="page page--complete" data-component="{esc(comp["slug"])}">
  <header class="head head--complete cph">
    <nav class="cph__crumbs" aria-label="Breadcrumb">{crumbs}</nav>
    <div class="head__top"><h1 class="head__title cp__title">{esc(comp["name"])}</h1>{download}</div>
    <p class="head__blurb">{esc(comp["blurb"])}</p>
    <div class="head__base">
      <ul class="head__stats" aria-label="Coverage">{stats}</ul>
      <div class="cph__end"><p class="head__meta">{"".join(meta)}</p><label class="sw sw--notes"><input type="checkbox" data-notes><span class="sw__track" aria-hidden="true"></span><span>Notes</span></label></div>
    </div>
  </header>
  <div class="tabsbar" data-tabsbar>
    {back_row}
    <nav class="jump" aria-label="Sections" data-jump>{jump}</nav>
  </div>

  <div class="styles-grid" id="looks" data-styles-grid>
    <h2 class="pane__title">Styles <span class="pane__n">{len(all_styles)}</span></h2>
    {vibe_bar}
    <ul class="{grid_cls(all_styles)}" aria-label="{esc(comp["name"])} styles">
{all_cards}
    </ul>
  </div>
  <div class="insp-view" id="inspect" data-insp-view>
    {inspector}
  </div>

  <div class="panes">
{fold("states", "States", len(states), states_body)}{fold("edges", "Edge cases", len(edges), edges_body)}{fold("guidelines", "Guidelines", None, guide_body)}  </div>
</main>
<script>(function(){{var h="";try{{h=decodeURIComponent(location.hash.slice(1))}}catch(e){{}}var s=h.split("/"),k=/^(states|edges|guidelines)$/,t="looks",e;if(/^(look|style)-/.test(s[0])){{if(k.test(s[1]||""))t=s[1]}}else if(h&&(e=document.getElementById(h))&&(e=e.closest(".pane"))&&k.test(e.id)){{t=e.id}}document.getElementById("main").dataset.tab=t}})()</script>
{B.footer(rel)}
</div></div>
{B.code_dialog()}
<script>window.UG = Object.assign({{ component: "{esc(comp["slug"])}", componentName: {json.dumps(comp["name"])}, componentBlurb: {json.dumps(comp["blurb"])}, script: {json.dumps(js["file"] if js else None)} }}, {payload});</script>
<script src="{rel}assets/js/figma.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/formats.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/demos.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/playground.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/render-{esc(comp["slug"])}.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/tweak.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/a11y-live.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/complete.js?v={B.VER}" defer></script>
{f'<script src="{rel}assets/js/patterns/{js["file"]}?v={B.VER}" defer></script>' if js else ""}
</body>
</html>
'''
