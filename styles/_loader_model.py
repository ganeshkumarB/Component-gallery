"""Loaders, covered end to end: one anatomy for bars and spinners, seven looks, determinate or not, three sizes,
a visible or hidden label, the states a long task goes through, and the edge cases real waits hit. Rendered by
render() here and, in the browser, by src/assets/js/render-loader.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <div class="loader-{look} --bar|--spinner[ --indeterminate][ --s|--l][ --quiet][ --slow|--done|--error]" [dir]>
            <span __text><span __label id>Uploading report.pdf</span>[<span __value aria-hidden="true">42%</span>]</span>
            <span __track role="progressbar" aria-labelledby [aria-valuenow aria-valuemin aria-valuemax] style="--_v: 42">[<span __fill>]</span>
            [<button __cancel type="button">Cancel</button>]
            <span __status role="status">[Still working… | Upload complete | Upload failed…]</span>
          </div>
The progress bar is named by its label and gives its value only when the total is known. The status line is a
polite live region that is always there, so slow, done and failed are announced once, not every percent.
No JavaScript: set --_v and aria-valuenow together.
"""
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="accent", name="Accent", family="Colour", rules=[
        ".{c} { --_fill: var(--accent, #2f62e8); --_track: var(--line, #e5e7eb); }"],
     note="The reference loader: the accent on a hairline-grey track; the fill holds 3:1 against the track and the page."),
    dict(id="ink", name="Ink", family="Neutral", rules=[
        ".{c} { --_fill: var(--fg, #111318); --_track: var(--line, #e5e7eb); }"],
     note="The page's ink as the fill: for products where the accent is kept for actions."),
    dict(id="soft", name="Soft", family="Colour", rules=[
        ".{c} { --_fill: var(--accent, #2f62e8); --_track: color-mix(in srgb, var(--accent, #2f62e8) 16%, var(--bg, #fff)); --_h: 8px; --_w: 4px; }"],
     note="A tinted track and a thicker bar: friendlier for uploads and onboarding steps."),
    dict(id="hairline", name="Hairline", family="Neutral", rules=[
        ".{c} { --_fill: var(--accent, #2f62e8); --_track: var(--line, #e5e7eb); --_h: 2px; --_w: 2px; }",
        ".{c}__label { font-size: 12px; color: var(--muted, #666e7b); }"],
     note="Two pixels and a small muted label: for page-top loaders and dense panels."),
    dict(id="chunky", name="Chunky", family="Colour", rules=[
        ".{c} { --_fill: var(--accent, #2f62e8); --_track: var(--bg-2, #f4f5f7); --_h: 14px; --_w: 5px; }",
        ".{c}__track { box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }"],
     note="A tall rounded bar on the second surface: for the one long task a screen is about."),
    dict(id="subtle", name="Subtle", family="Neutral", rules=[
        ".{c} { --_fill: var(--muted, #666e7b); --_track: var(--bg-2, #f4f5f7); }"],
     note="Grey on grey: for inline waits next to text, where an accent loader would shout."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        ".{c} { --_fill: #111318; --_track: #ffe14d; --_h: 14px; --_w: 6px; --_r: 0px; }",
        '.{c}--bar .{c}__track { box-shadow: inset 0 0 0 2px var(--fg, #111318), 3px 3px 0 var(--fg, #111318); }',
        '.{c}__text, .{c}__status { font-family: ui-monospace, "SF Mono", Menlo, monospace; }'],
     note="A black fill on a yellow track with a frame and a hard shadow, in mono; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Colour", "Neutral", "Playful"]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"


def look_css(L):
    c = f"loader-{L['id']}"
    lines = [
        f".{c} {{ --_fill: #2f62e8; --_track: #e5e7eb; --_h: 6px; --_w: 3px; --_d: 24px; --_r: 999px; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }}",
        # the bar: label and value above, the track (and Cancel) in the middle, the status line under it
        f'.{c}--bar {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: "text text" "track cancel" "status status"; align-items: center; gap: 8px 12px; box-sizing: border-box; width: 100%; max-width: 420px; }}',
        f".{c}--bar .{c}__text {{ grid-area: text; display: flex; gap: 12px; justify-content: space-between; align-items: baseline; min-width: 0; }}",
        f".{c}--bar .{c}__track {{ grid-area: track; position: relative; display: block; height: calc(var(--_h) * var(--_k, 1)); overflow: hidden; border-radius: var(--_r); background: var(--_track); }}",
        f".{c}__fill {{ position: absolute; inset-block: 0; inset-inline-start: 0; width: calc(var(--_v, 0) * 1%); border-radius: inherit; background: var(--_fill); transition: width .3s ease; }}",
        f".{c}--bar .{c}__cancel {{ grid-area: cancel; }}",
        f".{c}--bar .{c}__status {{ grid-area: status; }}",
        # the spinner: a conic arc masked to a ring, then the label beside it
        f".{c}--spinner {{ display: inline-flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; max-width: 100%; }}",
        f".{c}--spinner .{c}__track {{ order: -1; flex: none; width: calc(var(--_d) * var(--_k, 1)); height: calc(var(--_d) * var(--_k, 1)); border-radius: 50%; background: conic-gradient(var(--_fill) calc(var(--_v, 0) * 1%), var(--_track) 0); -webkit-mask: radial-gradient(farthest-side, #0000 calc(100% - var(--_w) - .5px), #000 calc(100% - var(--_w))); mask: radial-gradient(farthest-side, #0000 calc(100% - var(--_w) - .5px), #000 calc(100% - var(--_w))); }}",
        f".{c}--spinner .{c}__text {{ display: inline-flex; gap: 8px; min-width: 0; }}",
        f".{c}--spinner .{c}__status {{ flex-basis: 100%; }}",
        f".{c}--spinner .{c}__status:empty {{ display: contents; }}",
        f".{c}__label {{ min-width: 0; font-weight: 500; overflow-wrap: anywhere; }}",
        f".{c}__value {{ flex: none; color: var(--muted, #666e7b); font-weight: 600; letter-spacing: -.01em; font-variant-numeric: tabular-nums; }}",
        f".{c}__status {{ color: var(--muted, #666e7b); font-size: 12px; }}",
        f".{c}__cancel {{ height: 28px; padding: 0 10px; border: 0; border-radius: 8px; background: transparent; color: var(--fg, #111318); font: inherit; font-weight: 600; font-size: 13px; line-height: 1; cursor: pointer; }}",
        f".{c}__cancel:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__cancel:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}",
        # indeterminate: a sliding segment on the bar, a turning arc on the spinner
        f".{c}--bar.{c}--indeterminate .{c}__fill {{ width: 35%; animation: {c}-slide 1.3s ease-in-out infinite; }}",
        f"@keyframes {c}-slide {{ from {{ margin-inline-start: -35%; }} to {{ margin-inline-start: 100%; }} }}",
        f".{c}--spinner.{c}--indeterminate .{c}__track {{ --_v: 28; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}--quiet .{c}__label, .{c}--quiet .{c}__value {{ {SR} }}",
        f".{c}--quiet.{c}--bar {{ row-gap: 0; }}",
        f".{c}--slow .{c}__status {{ color: var(--fg, #111318); }}",
        f".{c}--done {{ --_fill: #067647; }}",
        f".{c}--done .{c}__status {{ color: color-mix(in srgb, #067647 70%, var(--fg, #111318)); font-weight: 500; }}",
        f".{c}--error {{ --_fill: #b42318; }}",
        f".{c}--error .{c}__status {{ color: color-mix(in srgb, #b42318 65%, var(--fg, #111318)); font-weight: 500; }}",
        f".{c}--s {{ --_k: calc(.67 * var(--density, 1)); font-size: 12px; }}",
        f".{c}--l {{ --_k: calc(1.5 * var(--density, 1)); font-size: 14px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__fill {{ transition: none; }} .{c}--bar.{c}--indeterminate .{c}__fill {{ width: 100%; margin: 0; opacity: .45; animation: none; }} .{c}--spinner.{c}--indeterminate .{c}__track {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__track {{ forced-color-adjust: none; background: Canvas; box-shadow: inset 0 0 0 1px CanvasText; }} .{c}__fill {{ background: Highlight; }} .{c}--spinner .{c}__track {{ background: conic-gradient(Highlight calc(var(--_v, 0) * 1%), CanvasText 0); }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(label="Uploading report.pdf", value=42, slow="Still working. This can take a minute.", done="Upload complete",
            error="Upload failed. Check your connection, then try again.", cancel="Cancel")


def render(look, m, uid="upload"):
    """HTML for one loader in one state. m is BASE updated with the kind, progress, size, label, state, content and parts."""
    m = {**BASE, **m}
    c = f"loader-{look['id']}"
    kind = m.get("kind") or "bar"
    known = not m.get("indeterminate")
    state = m.get("state") or ""
    running = state not in ("done", "error")
    v = 100 if state == "done" or (not known and not running) else m["value"]
    mods = f" {c}--{kind}"
    if not known and running:
        mods += f" {c}--indeterminate"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("quiet"):
        mods += f" {c}--quiet"
    if state:
        mods += f" {c}--{state}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    show_v = known or state == "done"
    text = f'<span class="{c}__label" id="{uid}-label">{_h.escape(m["label"])}</span>'
    if m.get("value_on") and show_v:
        text += f'<span class="{c}__value" aria-hidden="true">{v}%</span>'
    t = [f'class="{c}__track"', 'role="progressbar"', f'aria-labelledby="{uid}-label"']
    if show_v:
        t += [f'aria-valuenow="{v}"', 'aria-valuemin="0"', 'aria-valuemax="100"', f'style="--_v: {v}"']
    fill = f'<span class="{c}__fill"></span>' if kind == "bar" else ""
    out = [f'  <span class="{c}__text">{text}</span>', f'  <span {" ".join(t)}>{fill}</span>']
    if m.get("cancel_on") and running:
        out.append(f'  <button class="{c}__cancel" type="button">{_h.escape(m["cancel"])}</button>')
    msg = m["slow"] if state == "slow" else (m[state] if state in ("done", "error") else "")
    out.append(f'  <span class="{c}__status" role="status">{_h.escape(msg)}</span>')
    return f'<div {" ".join(attrs)}>\n' + "\n".join(out) + "\n</div>"


def named(html):
    """The progress bar is named by a label that has words."""
    m = _re.search(r'role="progressbar" aria-labelledby="([^"]+)"', html)
    return m is not None and _re.search(r'id="' + _re.escape(m.group(1)) + r'">[^<]+', html) is not None


REQUIRED_CSS = ("--bar ", "--spinner ", "--indeterminate", "__fill", "__value", "__status", "__cancel", "--quiet", "--slow", "--done",
                "--error", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Working", m={}),
    dict(id="slow", name="Slow", m=dict(state="slow")),
    dict(id="done", name="Done", m=dict(state="done")),
    dict(id="error", name="Failed", m=dict(state="error")),
]
PARITY_STATES = ("default", "slow", "done", "error")

CONTENT = [
    dict(id="long", name="Long label", m=dict(label="Uploading Q3 2026 customer churn analysis, final version approved by finance (2).pdf")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="report.pdf wird hochgeladen", slow="Wird noch bearbeitet. Das kann eine Minute dauern.",
         done="Hochladen abgeschlossen", error="Hochladen fehlgeschlagen. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.", cancel="Abbrechen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="جارٍ رفع report.pdf", slow="ما زال العمل جاريًا. قد يستغرق ذلك دقيقة.",
         done="اكتمل الرفع", error="فشل الرفع. تحقّق من اتصالك ثم أعد المحاولة.", cancel="إلغاء")),
]

CONTROLS = [
    dict(id="kind", name="Kind", default="bar", options=[
        dict(id="bar", name="Bar", m={}),
        dict(id="spinner", name="Spinner", m=dict(kind="spinner"))]),
    dict(id="progress", name="Progress", default="known", options=[
        dict(id="known", name="Determinate", m={}),
        dict(id="unknown", name="Indeterminate", m=dict(indeterminate=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="label", name="Label", default="shown", options=[
        dict(id="shown", name="Visible", m={}),
        dict(id="quiet", name="Hidden", m=dict(quiet=True))]),
]

PARTS = [
    dict(id="value", name="Percentage", m=dict(value_on=True), on=True),
    dict(id="cancel", name="Cancel", m=dict(cancel_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the progress bar")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(value_on=True, cancel_on=True, state="slow", size="l")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__label": "left", "__value": "right", "__track": "left", "__cancel": "right", "__status": "left"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-loader.js composes the same way; tools/check.py compares the two."""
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
    """What render-loader.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def pair(L):
    """A bar and a spinner in the same look: what the look cards show."""
    return render(L, dict(value_on=True), f"upload-{L['id']}") + "\n" + render(L, dict(kind="spinner", indeterminate=True, label="Syncing"), f"sync-{L['id']}")


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="determinate", title="Known or unknown", why="A spinner on a ten-minute export gives no idea whether to wait or come back later.",
         rule="Show the percentage whenever the total is known; switch from indeterminate to determinate as soon as it is.",
         ms=[dict(value_on=True), dict(indeterminate=True)]),
    dict(id="long-label", title="Long file names", why="File names run to whole sentences and push the percentage off the line.",
         rule="Let the label wrap; keep the percentage on the first line and the bar full width.",
         ms=[dict(CONTENT[0]["m"], value_on=True)]),
    dict(id="translation", title="30% longer when translated", why="German labels and errors run 30–40% longer and wrap where the English didn't.",
         rule="Give the status line room to wrap to two lines.",
         ms=[dict(CONTENT[1]["m"], value_on=True, state="error")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew a bar fills from the right.",
         rule="Anchor the fill with inset-inline-start and slide it with margin-inline-start so it mirrors.",
         ms=[dict(CONTENT[2]["m"], value_on=True, cancel_on=True), dict(CONTENT[2]["m"], indeterminate=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Spinning and sliding loaders are motion people have asked not to see.",
         rule="Under prefers-reduced-motion stop the animation: a spinner keeps its still arc, an indeterminate bar fills at half strength.",
         ms=[dict(kind="spinner", indeterminate=True), dict(indeterminate=True)]),
    dict(id="delay", title="Don't flash", why="A loader that appears for 150ms and vanishes reads as a glitch.",
         rule="Show it only after about 400ms, and keep it for at least 500ms once shown.",
         ms=[dict(kind="spinner", indeterminate=True, quiet=True)]),
    dict(id="announce", title="Announce once", why="A live region that reads every percent talks over everything else on the page.",
         rule="Let the progress bar carry the value; announce only slow, done and failed in the status line.",
         ms=[dict(value_on=True)]),
    dict(id="slow", title="When it's slow", why="After ten seconds with no change people assume it has frozen.",
         rule="Say it's still working and, if you can, how long is left.",
         ms=[dict(value_on=True, state="slow")]),
    dict(id="done", title="When it's done", why="A loader that just disappears leaves people unsure whether it worked.",
         rule="Show done in words and colour, announce it, then replace the loader with the result.",
         ms=[dict(value_on=True, state="done")]),
    dict(id="error", title="When it fails", why="A red bar with no words says something broke but not what to do.",
         rule="Say what failed and how to retry; the colour only supports the words.",
         ms=[dict(value_on=True, state="error")]),
    dict(id="busy", title="The region being loaded", why="Screen readers read half-loaded content as if it were final.",
         rule="Set aria-busy=\"true\" on the region while it loads and remove it when it's done.",
         ms=[dict(kind="spinner", indeterminate=True, label="Loading invoices")]),
    dict(id="skeleton", title="Spinners or skeletons", why="A spinner where a list will appear makes the page jump when it lands.",
         rule="For content with a known shape use a skeleton (see the patterns); keep spinners for actions.",
         ms=[dict(kind="spinner", indeterminate=True, label="Loading")]),
    dict(id="cancel", title="Long tasks can be cancelled", why="A minute-long upload of the wrong file can't be stopped.",
         rule="Offer Cancel next to anything that takes more than a few seconds.",
         ms=[dict(value_on=True, cancel_on=True)]),
    dict(id="contrast", title="Contrast", why="A light fill on a light track can't be read as progress (WCAG 1.4.11 asks for 3:1).",
         rule="Check the fill against the track and the page, in both themes.",
         ms=[dict(value=70, value_on=True), dict(value=70, value_on=True, size="s")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the fill, so the bar looks empty at any value.",
         rule="Under forced-colors: active draw the fill in Highlight and the track's edge in CanvasText.",
         ms=[dict(value_on=True)]),
]

SPEC = dict(
    use=["Uploads, exports and imports: a bar with the percentage.",
         "Waits for an action to finish: a spinner with a label.",
         "Any wait over about a second."],
    avoid=[("Content with a known shape", "a skeleton"),
           ("Waits under 400ms", "nothing"),
           ("A step in a longer process", "a stepper"),
           ("A busy button", "the button's own loading state")],
    anatomy=[("Label", "__label", "Required", "Names the progress bar; can be visually hidden."),
             ("Track", "__track", "Required", "role=\"progressbar\"; with aria-valuenow when the total is known."),
             ("Percentage", "__value", "Optional", "The value in numbers; hidden from screen readers, who hear aria-valuenow."),
             ("Cancel", "__cancel", "Optional", "A real button for long tasks."),
             ("Status", "__status", "Required", "A polite live region for slow, done and failed.")],
    keys=[("Tab", "Skips the loader; reaches Cancel when there is one.")],
    sr=[("Determinate", "“Uploading report.pdf, progress bar, 42%”."),
        ("Indeterminate", "“Syncing, progress bar, busy”."),
        ("Done", "“Upload complete”, announced once."),
        ("Failed", "“Upload failed. Check your connection, then try again.”, announced once.")],
    responsive=[("Width", "A bar fills its container up to 420px; a spinner sizes to its label."),
                ("Sizes", "S in rows and buttons, M by default, L for the main task of a screen."),
                ("Reduced motion", "No spinning or sliding: a still arc and a half-strength bar."),
                ("High contrast", "Highlight fill, CanvasText track edge.")],
    dos=[(dict(kind="spinner", indeterminate=True), "Don't spin on a task whose total is known.",
          dict(value_on=True), "Do show how far along it is."),
         (dict(value_on=True, state="error", error="Error"), "Don't just say “Error”.",
          dict(value_on=True, state="error"), "Do say what failed and what to do."),
         (dict(value_on=True, state="slow", slow="Please wait..."), "Don't ask people to wait without a reason.",
          dict(value_on=True, state="slow"), "Do say it's still working and how long is left."),
         (dict(value_on=True, label="Loading..."), "Don't label every loader “Loading”.",
          dict(value_on=True), "Do say what is loading.")],
)
