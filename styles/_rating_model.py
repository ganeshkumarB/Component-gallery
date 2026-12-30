"""Ratings, covered end to end: one anatomy in two kinds (a five-point input and a read-only score), six looks,
three sizes, words for each point, a No rating option, every state and the edge cases of asking for and showing
a score. Rendered by render() here and, in the browser, by src/assets/js/render-rating.js (a line-for-line port;
tools/check.py compares the two).

Input:    <fieldset class="rate-{look}[ --size]">
            <legend __legend>
            <div __row>
              <div __stars> <label __option> <input __input type="radio" name value="1…5"> <svg __star> <span __text> </label> ×5 </div>
              [<span __words aria-hidden> <span __word> ×5 </span>]   the chosen point's word, shown by CSS
              [<label __none> <input __input type="radio" value="0"> <span __nonetext> </label>]
            </div>
            [<p __hint[ __hint--error]>]
          </fieldset>
Display:  <div class="rate-{look} rate-{look}--display">
            <span __meter role="img" aria-label="Rated 4.6 out of 5"> <span __track> svg ×5 </span> <span __fill style="--_v: 4.6"> svg ×5 </span> </span>
            [<span __value aria-hidden>] [<span __count>]
          </div>
A rating input is a radio group: one tab stop, arrow keys, forms send the value, no script. Hovering fills the
points up to the pointer with CSS :has(), and the chosen point's word shows the same way.
"""
import html as _h

SHAPES = {"star": '<path d="M12 3.2l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.6l-5.3 2.9 1.1-5.9-4.4-4.1 6-.8z"/>',
          "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
          "dot": '<circle cx="12" cy="12" r="7"/>'}
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# shape: the point's outline. on: a filled point. off: an empty point's outline. sw: outline width. extra: rules with {c}.
LOOKS = [
    dict(id="classic", name="Classic", family="Stars", shape="star", on="light-dark(#d97706, #fbbf24)", off="var(--muted, #666e7b)", sw="1.5",
         note="Amber stars, the rating everyone reads at a glance. The amber is dark enough for 3:1 on white; empty stars keep a --muted outline, so filled and empty differ in shape as well as colour."),
    dict(id="ink", name="Ink", family="Stars", shape="star", on="var(--fg, #111318)", off="var(--muted, #666e7b)", sw="1.5",
         note="Monochrome stars in the text colour, for products that keep colour for status and actions."),
    dict(id="accent", name="Accent", family="Stars", shape="star", on="var(--accent, #2f62e8)", off="var(--muted, #666e7b)", sw="1.5",
         note="Stars in the brand accent: one less colour on the page, and it follows the theme."),
    dict(id="hearts", name="Hearts", family="Shapes", shape="heart", on="light-dark(#e11d48, #fb7185)", off="var(--muted, #666e7b)", sw="1.5",
         note="Hearts for how much people liked something rather than how good it was: recipes, playlists, places."),
    dict(id="dots", name="Dots", family="Shapes", shape="dot", on="var(--accent, #2f62e8)", off="var(--muted, #666e7b)", sw="1.5",
         note="Plain dots: a neutral scale for skills, difficulty or effort, where stars would read as praise."),
    dict(id="brutalist", name="Brutalist", family="Playful", shape="star", on="#111111", off="#111111", sw="1.75",
         extra=[".{c}__stars, .{c}__meter { padding: 4px; border: 2px solid var(--fg, #111318); background: #ffd60a; box-shadow: 3px 3px 0 var(--fg, #111318); color: #111111; }"],
         note="Black stars in a yellow box with a hard shadow. Loud on purpose: playful products, one per screen."),
]
FAMILIES = ["Stars", "Shapes", "Playful"]


def look_css(L):
    c = f"rate-{L['id']}"
    O = f".{c}__option"
    HOV = f".{c}__stars:hover:not(:has(.{c}__input:disabled))"
    ON = [f"{O}:has(.{c}__input:checked) .{c}__star", f"{O}:has(~ {O} .{c}__input:checked) .{c}__star", f".{c}__fill .{c}__star"]
    PREVIEW = [f"{HOV} {O}:hover .{c}__star", f"{HOV} {O}:has(~ {O}:hover) .{c}__star"]
    on, off = L["on"], L["off"]
    lines = [
        f".{c} {{ --_star: 24px; --_pad: 2px; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__legend {{ float: inline-start; width: 100%; margin: 0 0 8px; padding: 0; font-size: 14px; font-weight: 600; line-height: 20px; letter-spacing: -.01em; }}",
        f".{c}__legend + * {{ clear: both; }}",
        f".{c}__row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; }}",
        f".{c}__stars {{ display: inline-flex; }}",
        f"{O} {{ position: relative; display: grid; place-items: center; padding: var(--_pad); border-radius: 6px; cursor: pointer; }}",
        f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}",
        f".{c}__text {{ {_HIDE} }}",
        f".{c}__star {{ display: block; flex: none; box-sizing: content-box; width: var(--_star); height: var(--_star); fill: transparent; stroke: {off}; stroke-width: {L['sw']}; stroke-linejoin: round; transition: fill .15s, stroke .15s, scale .15s; }}",
        f"{', '.join(ON)} {{ fill: {on}; stroke: {on}; }}",
        f"{HOV} {O} .{c}__star {{ fill: transparent; stroke: {off}; }}",
        f"{', '.join(PREVIEW)} {{ fill: {on}; stroke: {on}; }}",
        f"{O}:active:not(:has(.{c}__input:disabled)) .{c}__star {{ scale: .85; }}",
        f"{O}:has(.{c}__input:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}",
        f"{O}:has(.{c}__input:disabled), .{c}__none:has(.{c}__input:disabled) {{ cursor: not-allowed; opacity: .5; }}",
        # words: the chosen point's word, by CSS
        f".{c}__words {{ color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__word {{ display: none; }}",
    ]
    lines += [f".{c}__row:has({O}:nth-child({n}) .{c}__input:checked) .{c}__word:nth-child({n}) {{ display: inline; color: var(--fg, #111318); font-weight: 600; }}" for n in range(1, 6)]
    lines += [
        # No rating: a sixth radio in the same group, drawn as a small text option
        f".{c}__none {{ position: relative; display: inline-flex; align-items: center; min-height: 24px; color: var(--muted, #666e7b); font-size: 13px; text-decoration: underline; text-underline-offset: 2px; cursor: pointer; }}",
        f".{c}__none:hover {{ color: var(--fg, #111318); }}",
        f".{c}__none:has(.{c}__input:checked) {{ color: var(--fg, #111318); text-decoration: none; }}",
        f".{c}__input:focus-visible + .{c}__nonetext {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 2px; }}",
        f".{c}__hint {{ margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__hint--error {{ color: var(--danger, #b42318); font-weight: 500; }}",
        f".{c}:has(.{c}__hint--error) .{c}__star {{ stroke: var(--danger, #b42318); }}",
        # display: a read-only score, filled to the exact fraction
        f".{c}--display {{ display: inline-flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; }}",
        f".{c}__meter {{ position: relative; display: inline-flex; flex: none; }}",
        f".{c}__track, .{c}__fill {{ display: flex; }}",
        f".{c}__meter .{c}__star {{ padding: var(--_pad); }}",
        f".{c}__fill {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: calc(var(--_v) / 5 * 100%); overflow: hidden; }}",
        f".{c}__value {{ font-size: 1.15em; font-weight: 650; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}",
        f".{c}__count {{ color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; }}",
        # sizes: S keeps a 24px target, L a 44px one
        f".{c}--s {{ --_star: 18px; --_pad: 3px; font-size: 13px; }}",
        f".{c}--l {{ --_star: 32px; --_pad: 6px; font-size: 16px; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__star {{ transition: none; }} {O}:active:not(:has(.{c}__input:disabled)) .{c}__star {{ scale: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__star {{ forced-color-adjust: none; fill: Canvas; stroke: CanvasText; }} {', '.join(ON + PREVIEW)} {{ fill: Highlight; stroke: Highlight; }} {O} {{ forced-color-adjust: none; border-block-end: 2px solid transparent; }} {O}:has(.{c}__input:checked) {{ border-block-end-color: Highlight; }} {O}:has(.{c}__input:focus-visible) {{ outline-color: CanvasText; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    legend="Rate this course", checked="4", of="{n} out of 5", words=["Poor", "Fair", "Good", "Very good", "Excellent"],
    none_label="No rating", error_text="Choose a rating to post your review.", hint_text="Shown with your name on the course page.",
    value=4.6, rated="Rated {v} out of 5", count_text="1,284 reviews",
)


def _star(c, look):
    return f'<svg class="{c}__star" aria-hidden="true" width="24" height="24" viewBox="0 0 24 24">{SHAPES[look["shape"]]}</svg>'


def render(look, m, uid="rating"):
    """HTML for one look in one state. m is BASE updated with the kind, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"rate-{look['id']}"
    star = _star(c, look)
    mods = ""
    if m.get("display"):
        mods += f" {c}--display"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("display"):
        v = str(m["value"])
        out = [f'<div {" ".join(attrs)}>',
               f'  <span class="{c}__meter" role="img" aria-label="{_h.escape(m["rated"].replace("{v}", v))}">',
               f'    <span class="{c}__track">{star * 5}</span>',
               f'    <span class="{c}__fill" style="--_v: {v}">{star * 5}</span>',
               "  </span>"]
        if m.get("value_on"):
            out.append(f'  <span class="{c}__value" aria-hidden="true">{_h.escape(v)}</span>')
        if m.get("count_on"):
            out.append(f'  <span class="{c}__count">{_h.escape(m["count_text"])}</span>')
        out.append("</div>")
        return "\n".join(out)
    hint = m.get("error") or m.get("hint_on")
    if m.get("disabled"):
        attrs.append("disabled")
    if hint:
        attrs.append(f'aria-describedby="{uid}-hint"')
    checked = str(m.get("checked") or "")
    out = [f'<fieldset {" ".join(attrs)}>', f'  <legend class="{c}__legend">{_h.escape(m["legend"])}</legend>',
           f'  <div class="{c}__row">', f'    <div class="{c}__stars">']
    for n in range(1, 6):
        a = [f'class="{c}__input"', 'type="radio"', f'name="{uid}"', f'value="{n}"']
        if str(n) == checked:
            a.append("checked")
        if m.get("error"):
            a.append("required")
        out.append(f'      <label class="{c}__option"><input {" ".join(a)}>{star}<span class="{c}__text">{_h.escape(m["of"].replace("{n}", str(n)))}</span></label>')
    out.append("    </div>")
    if m.get("words_on"):
        out.append(f'    <span class="{c}__words" aria-hidden="true">' + "".join(f'<span class="{c}__word">{_h.escape(w)}</span>' for w in m["words"]) + "</span>")
    if m.get("none_on"):
        a = [f'class="{c}__input"', 'type="radio"', f'name="{uid}"', 'value="0"']
        if checked == "0":
            a.append("checked")
        out.append(f'    <label class="{c}__none"><input {" ".join(a)}><span class="{c}__nonetext">{_h.escape(m["none_label"])}</span></label>')
    out.append("  </div>")
    if hint:
        cls = f"{c}__hint" + (f" {c}__hint--error" if m.get("error") else "")
        out.append(f'  <p class="{cls}" id="{uid}-hint">{_h.escape(m["error_text"] if m.get("error") else m["hint_text"])}</p>')
    out.append("</fieldset>")
    return "\n".join(out)


def named(html):
    """A score is a named image; an input has a legend and a name for every point."""
    if 'role="img" aria-label="' in html:
        return True
    return "<legend" in html and html.count('__text">') == html.count('__option">')


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":hover", ":active", "focus-visible", ":disabled", "__word", "__none", "__hint--error", "--display",
                "__fill", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="none", name="Not rated", m=dict(checked="")),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="error", name="Error", m=dict(checked="", error=True)),
]
PARITY_STATES = ("default", "none", "error")

CONTENT = [
    dict(id="long", name="Long label", m=dict(legend="How would you rate the onboarding call with your account manager?")),
    dict(id="translated", name="Translated (+30%)", m=dict(legend="Diesen Kurs bewerten", of="{n} von 5", none_label="Keine Bewertung",
         words=["Schlecht", "Mäßig", "Gut", "Sehr gut", "Ausgezeichnet"], error_text="Wählen Sie eine Bewertung, um Ihre Rezension zu veröffentlichen.",
         hint_text="Wird mit Ihrem Namen auf der Kursseite angezeigt.", rated="Bewertet mit {v} von 5", count_text="1.284 Bewertungen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", legend="قيّم هذه الدورة", of="{n} من 5", none_label="بلا تقييم",
         words=["ضعيف", "مقبول", "جيد", "جيد جدًا", "ممتاز"], error_text="اختر تقييمًا لنشر مراجعتك.", hint_text="يظهر مع اسمك في صفحة الدورة.",
         rated="التقييم {v} من 5", count_text="1٬284 مراجعة")),
]

CONTROLS = [
    dict(id="kind", name="Kind", default="input", options=[
        dict(id="input", name="Input", m={}),
        dict(id="display", name="Score", m=dict(display=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="words", name="Words", m=dict(words_on=True)),
    dict(id="none", name="No rating option", m=dict(none_on=True)),
    dict(id="hint", name="Hint", m=dict(hint_on=True)),
    dict(id="value", name="Score number", on=True, m=dict(value_on=True)),
    dict(id="count", name="Review count", m=dict(count_on=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Label", "a legend, or a named score")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__option", "__input", {"hover": "", "focus": ":nth-child(4)", "active": ":nth-child(4)"})   # hover previews every point; focus and press the chosen one
ANATOMY_DEMO = dict(words_on=True, none_on=True, hint_on=True)
ANATOMY_BOX = "__row"
ANATOMY_SIDES = {"__legend": "top", "__option": "bottom", "__star": "top", "__words": "top", "__none": "bottom", "__hint": "bottom"}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-rating.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-rating.js needs to render exactly as render() does."""
    return dict(base=BASE, shapes=SHAPES,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], shape=L["shape"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_D = dict(display=True, value_on=True)
EDGES = [
    dict(id="long-label", title="Long question", why="A rating asks a question; a long one wraps, and the stars must stay with it, not drift off to one side.",
         rule="Put the question in the legend above the points. Keep it to one thing being rated.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="Words such as Ausgezeichnet run much longer than Excellent and push the row.",
         rule="Let the word wrap under the points on narrow screens; never shrink the points to make room.",
         ms=[dict(CONTENT[1]["m"], words_on=True, checked="5")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the scale runs from the right: the first point is on the right, and a score fills from the right.",
         rule="Lay the points out with flex and anchor the score's fill with inset-inline-start, so dir=\"rtl\" mirrors both.",
         ms=[dict(CONTENT[2]["m"], words_on=True), dict(CONTENT[2]["m"], **_D)]),
    dict(id="arrow-keys", title="One tab stop, arrow keys inside", why="Five separate buttons mean five Tab presses, and a screen reader can't say “4 of 5”.",
         rule="Build it on radios with one name: one tab stop, ← → move and choose, and screen readers count the points.",
         ms=[{}]),
    dict(id="no-default", title="No rating chosen at first", why="Pre-filling a rating puts words in people's mouths and skews every average you collect.",
         rule="Start with nothing chosen. If a rating is required, say so in the legend and check it on submit.",
         ms=[dict(checked="")]),
    dict(id="required", title="Required rating", why="An unanswered rating found only on submit, with no message, leaves people guessing what's wrong.",
         rule="Say what to do under the points, link it to the group with aria-describedby, and outline the points in the error colour.",
         ms=[dict(checked="", error=True)]),
    dict(id="clear", title="Taking a rating back", why="Radios can't be unticked: once someone taps a star they can't return to no rating.",
         rule="Add a No rating option to the same group: no script, and the keyboard reaches it with the arrow keys.",
         ms=[dict(none_on=True), dict(none_on=True, checked="0")]),
    dict(id="words", title="What each point means", why="Three stars means “fine” to one person and “bad” to another, so the data is noisy.",
         rule="Show the chosen point's word (Poor to Excellent) beside the points, so people see what they're saying.",
         ms=[dict(words_on=True), dict(words_on=True, checked="2")]),
    dict(id="half-points", title="Half points", why="Half-star input doubles the targets and halves their size, and few people can say 3.5 and mean it.",
         rule="Ask in whole points. Show averages with fractions: the score fills to the exact value.",
         ms=[dict(_D, value=3.5), dict(_D, value=4.2)]),
    dict(id="read-only", title="A score, not an input", why="Stars that look tappable but aren't confuse people, and five unnamed pictures say nothing to a screen reader.",
         rule="Draw a score as one role=\"img\" named “Rated 4.6 out of 5”, with no radios and no hover, and show the number beside it.",
         ms=[_D]),
    dict(id="count", title="How many ratings", why="A 5.0 from two people means less than a 4.6 from twelve hundred.",
         rule="Show the number of ratings next to the score, and link it to the reviews when there are any.",
         ms=[dict(_D, count_on=True), dict(_D, count_on=True, value=5, count_text="2 reviews")]),
    dict(id="touch", title="Touch targets", why="Five 16px stars in a row are hard to hit with a thumb, and a miss gives the wrong rating.",
         rule="Each point is at least 24px with its padding (size S) and 44px at size L, used on phones.",
         ms=[dict(size="l")]),
    dict(id="not-colour", title="Not colour alone", why="Filled and empty points that differ only in hue vanish for many colour-blind people and in grey-scale.",
         rule="Filled points are solid and empty points are outlines, so the shape changes too; both keep 3:1 against the page.",
         ms=[dict(checked="3")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours can drop SVG fills, leaving every point looking the same.",
         rule="Under forced-colors: active, draw points with forced-color-adjust: none: empty in Canvas and CanvasText, filled in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Points that scale or bounce as they fill can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the points fill at once, with no press scale.",
         ms=[{}]),
]

SPEC = dict(
    use=["Asking how good something was on a five-point scale: a course, a call, a product.",
         "Showing an average score with the number of ratings behind it.",
         "Quick feedback where a single tap is enough."],
    avoid=[("A survey question that needs labelled points", "radios (an agreement scale)"),
           ("Likely to recommend, 0 to 10", "an NPS scale"),
           ("Was this helpful? Yes or No", "two buttons"),
           ("A measured value, such as progress or a quota", "a meter")],
    anatomy=[("Group", "", "Required", "A <fieldset> for input; a <div> holding a named image for a score."),
             ("Legend", "__legend", "Required", "The question being rated."),
             ("Point", "__option", "Required", "A <label> around a hidden radio and its shape; the whole point is the target."),
             ("Radio", "__input", "Required", "A real radio, visually hidden. All five share one name."),
             ("Shape", "__star", "Required", "A star, heart or dot: solid when filled, an outline when empty."),
             ("Name", "__text", "Required", "“4 out of 5”, visually hidden."),
             ("Words", "__words", "Optional", "The chosen point's meaning, shown by CSS."),
             ("No rating", "__none", "Optional", "A sixth radio that takes the rating back."),
             ("Score", "__meter", "Required", "Display only: role=\"img\" named “Rated 4.6 out of 5”, filled to the fraction.")],
    keys=[("Tab / Shift+Tab", "Moves into and out of the rating. It's one stop: the chosen point."),
          ("← →", "Moves to the next or previous point and chooses it. Swapped in right-to-left."),
          ("↑ ↓", "The same as ← and →, as in any radio group."),
          ("Space", "Chooses the focused point when nothing is chosen yet.")],
    sr=[("Group", "“Rate this course, group.”"),
        ("Point", "“4 out of 5, radio button, not checked, 4 of 6.”"),
        ("Chosen", "“4 out of 5, radio button, checked.”"),
        ("Score", "“Rated 4.6 out of 5, image.” Then the number of reviews."),
        ("Error", "“Rate this course, group. Choose a rating to post your review.”")],
    responsive=[("Touch", "Size L gives 44px points; use it on phones."),
                ("Under 480px", "The words wrap under the points; the points never shrink below 24px."),
                ("Hover", "The fill preview needs a pointer; on touch, the tap chooses at once."),
                ("Zoom 200%", "Points and words grow with the text."),
                ("High contrast", "Empty points draw in CanvasText, filled in Highlight, under forced colours.")],
    dos=[(dict(checked="4"), "Don't start with a rating already chosen.",
          dict(checked=""), "Do start empty."),
         (dict(display=True), "Don't show a score with no number and no count.",
          dict(display=True, value_on=True, count_on=True), "Do show the number and how many ratings."),
         (dict(checked="2"), "Don't leave people guessing what two stars means.",
          dict(checked="2", words_on=True), "Do say it in words.")],
)
