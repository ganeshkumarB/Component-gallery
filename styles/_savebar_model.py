"""Save bars, covered end to end: one anatomy, six looks, three sizes, stuck to the screen or at the end of the page,
every state a save goes through and the edge cases real settings pages hit. Rendered by render() here and, in the
browser, by src/assets/js/render-savebar.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="savebar-{look}[ --s|--l][ --end]" role="region" aria-label="Unsaved changes" data-ug="savebar" data-state="dirty" [dir]>
            <div __bar>
              <span __mark aria-hidden></span>
              <div __text>
                <p __status role="status">3 unsaved changes</p>
                [<p __detail>Name, Time zone, Language</p>]
              </div>
              <div __actions>
                <button __btn __discard type="reset">Discard</button>
                <button __btn __save type="submit">Save changes</button>
              </div>
            </div>
          </div>
Put it inside the form, last. Without savebar.js it is always on screen and both buttons work: they are the form's own
reset and submit. The script hides it until something changes, counts and names the changes, and walks it through
saving, saved and failed. The mark and every state are drawn from data-state alone.
"""
import importlib.util as _fu
from pathlib import Path as _FP

_fs = _fu.spec_from_file_location("_flat", _FP(__file__).with_name("_flat.py"))
_flat = _fu.module_from_spec(_fs)
_fs.loader.exec_module(_flat)
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="hairline", name="Hairline", family="Docked", rules=[
        ".{c} { bottom: 0; }",
        ".{c}__bar { border-radius: 0; border-top: 1px solid var(--line, #e5e7eb); background: var(--bg, #ffffff); }"],
     note="The reference bar: the width of the page, docked to the bottom edge under one hairline. The quiet default for settings."),
    dict(id="island", name="Island", family="Floating", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a9abb4; --_wait: #fdb022; --_good: #47cd89; --_bad: #fda29b; --_hover: rgba(255, 255, 255, .12); --_ring: #ffffff; }",
        ".{c}__bar { width: fit-content; max-width: 100%; margin-inline: auto; padding-inline-start: calc(20px * var(--_k)); border-radius: 28px; background: #17181c; box-shadow: 0 0 0 1px rgba(255, 255, 255, .1), 0 20px 40px -16px rgba(0, 0, 0, .5); }",
        ".{c}__btn { border-radius: 999px; }",
        ".{c}__save { background: #ffffff; color: #111318; }",
        ".{c}__save:hover { background: #dfe1e6; }"],
     note="A dark pill that floats over the page and is only as wide as its words. Always dark, so it stands out in either theme."),
    dict(id="raised", name="Raised", family="Floating", rules=[
        ".{c}__bar { padding: calc(16px * var(--_k)) calc(18px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 24px 48px -20px rgba(16, 24, 40, .28); }",
        ".{c}__mark { --_m: calc(40px * var(--_k)); border-radius: 12px; background: color-mix(in srgb, var(--_dot) 14%, transparent); }",
        ".{c}__btn { border-radius: 10px; }"],
     note="A card with a soft shadow and a tile that carries the state. The one to pick when the bar also names what changed."),
    dict(id="tint", name="Tint", family="Tinted", rules=[
        ".{c} { --_muted: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--fg, #111318)); }",
        ".{c}__bar { border-radius: 16px; background: color-mix(in srgb, var(--_dot) 12%, var(--bg, #ffffff)); }",
        ".{c}__discard { background: color-mix(in srgb, var(--bg, #ffffff) 70%, transparent); }"],
     note="The whole bar takes the colour of its state: amber while unsaved, blue while saving, green once saved, red when it fails."),
    dict(id="flush", name="Flush", family="Docked", rules=[
        ".{c}__bar { gap: 0; padding: 0; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__mark { margin-inline-start: calc(18px * var(--_k)); }",
        ".{c}__text { padding: calc(12px * var(--_k)) calc(14px * var(--_k)); }",
        ".{c}__actions { align-self: stretch; align-items: stretch; gap: 0; }",
        ".{c}__btn { height: auto; min-height: calc(52px * var(--_k)); padding-inline: calc(22px * var(--_k)); border-radius: 0; border-inline-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__btn:focus-visible { outline-offset: -4px; }",
        ".{c}__save:focus-visible { outline-color: var(--on-accent, #ffffff); }"],
     note="The buttons fill the bar from edge to edge, so both are large targets and there is nothing to miss."),
    dict(id="trace", name="Trace", family="Minimal", rules=[
        ".{c}__bar { position: relative; padding-inline: 0; border-radius: 0; background: var(--bg, #ffffff); }",
        ".{c}__bar::before { content: \"\"; position: absolute; inset: 0 0 auto; height: 2px; background: var(--_dot); transform-origin: 0 50%; }",
        ".{c}__bar:dir(rtl)::before { transform-origin: 100% 50%; }",
        ".{c}[data-state=\"saving\"] .{c}__bar::before { animation: {c}-run 1.1s cubic-bezier(.4, 0, .2, 1) infinite; }",
        "@keyframes {c}-run { from { transform: scaleX(0); } to { transform: scaleX(1); } }",
        ".{c}__mark { display: none; }",
        ".{c}__status { color: var(--_tone); }"],
     note="No box and no icon: one coloured line that runs across while it saves, and the words in the same colour."),
]
FAMILIES = ["Docked", "Floating", "Tinted", "Minimal"]


def look_css(L):
    c = f"savebar-{L['id']}"
    ring = "outline: 2px solid var(--_ring); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_wait: var(--warning, #b54708); --_run: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); --_good: var(--success, #067647); --_bad: var(--danger, #b42318); --_hover: color-mix(in srgb, var(--fg, #111318) 7%, transparent); --_ring: var(--accent, #2f62e8); --_tone: var(--_wait); --_dot: #f79009; "
        f"position: sticky; bottom: 16px; z-index: 3; container-type: inline-size; box-sizing: border-box; width: 100%; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; transition: opacity .2s, transform .25s cubic-bezier(.2, 0, 0, 1), visibility 0s; }}",
        f".{c}[data-state=\"saving\"] {{ --_tone: var(--_run); --_dot: var(--_run); }}  .{c}[data-state=\"saved\"] {{ --_tone: var(--_good); --_dot: var(--_good); }}  .{c}:is([data-state=\"failed\"], [data-state=\"invalid\"], [data-state=\"conflict\"]) {{ --_tone: var(--_bad); --_dot: var(--_bad); }}",
        # nothing to save: gone from sight and from the Tab order, but its place is kept, so the page never jumps
        f".{c}[data-state=\"clean\"] {{ visibility: hidden; opacity: 0; transform: translateY(12px); transition: opacity .2s, transform .2s, visibility 0s .2s; }}",
        f".{c}__bar {{ display: flex; align-items: center; gap: calc(12px * var(--_k)); box-sizing: border-box; min-height: calc(66px * var(--_k)); padding: calc(12px * var(--_k)) calc(14px * var(--_k)) calc(12px * var(--_k)) calc(20px * var(--_k)); }}",
        # the mark: a dot, a ring that turns, a tick or an exclamation mark, from the state alone
        f".{c}__mark {{ --_m: calc(20px * var(--_k)); position: relative; display: grid; flex: none; place-items: center; box-sizing: border-box; width: var(--_m); height: var(--_m); color: var(--_dot); font-size: 15px; font-weight: 700; line-height: 1; }}",
        f".{c}__mark::before {{ content: \"\"; box-sizing: border-box; width: 8px; height: 8px; border-radius: 50%; background: currentColor; }}",
        f".{c}[data-state=\"saving\"] .{c}__mark::before {{ width: 16px; height: 16px; border: 2px solid currentColor; border-inline-end-color: transparent; background: none; animation: {c}-turn .8s linear infinite; }}",
        f".{c}[data-state=\"saved\"] .{c}__mark::before {{ width: 7px; height: 13px; margin-top: -4px; border: solid currentColor; border-width: 0 2px 2px 0; border-radius: 0; background: none; transform: rotate(45deg); }}",
        f".{c}:is([data-state=\"failed\"], [data-state=\"invalid\"], [data-state=\"conflict\"]) .{c}__mark::before {{ content: \"!\"; display: grid; place-items: center; width: 18px; height: 18px; border: 2px solid currentColor; background: none; font-size: 12px; }}",
        f"@keyframes {c}-turn {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__text {{ flex: 1 1 auto; min-width: 0; }}",
        f".{c}__status {{ margin: 0; font-weight: 650; letter-spacing: -.005em; font-variant-numeric: tabular-nums; }}",
        f".{c}__detail {{ margin: 0; overflow: hidden; color: var(--_muted); font-size: calc(13px * var(--_fk)); text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__actions {{ display: flex; flex: none; align-items: center; gap: 6px; }}",
        f".{c}__btn {{ box-sizing: border-box; height: calc(38px * var(--_k)); padding: 0 calc(16px * var(--_k)); border: 0; border-radius: 10px; background: none; color: var(--_fg); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }}",
        f".{c}__btn:hover {{ background: var(--_hover); }}",
        f".{c}__btn:active {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ {ring} }}",
        f".{c}__save {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        f".{c}__save:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}",
        f".{c}__btn[aria-disabled=\"true\"] {{ opacity: .55; cursor: progress; transform: none; }}",
        f".{c}__btn[hidden] {{ display: none; }}  .{c}[data-state=\"saved\"] .{c}__btn[hidden] {{ display: block; visibility: hidden; }}",
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.23 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--end {{ position: relative; bottom: auto; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    flush = L["id"] == "flush"
    lines += [
        # a phone: words first, then two buttons that share the row
        f"@container (max-width: 419px) {{ .{c}__bar {{ flex-wrap: wrap; width: auto; }} .{c}__text {{ flex-basis: 60%; }} .{c}__detail {{ white-space: normal; }} .{c}__actions {{ flex: 1 0 100%; }} .{c}__btn {{ flex: 1 1 0; min-height: 44px; "
        + ("border-block-start: 1px solid var(--line, #e5e7eb); } " + f".{c}__discard {{ border-inline-start: 0; }}" if flush else "}")
        + " }",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}, .{c}[data-state=\"clean\"], .{c}__btn {{ transition: none; transform: none; }} .{c}[data-state=\"saving\"] .{c}__mark::before {{ animation-duration: 2.4s; }}"
        + (f" .{c}[data-state=\"saving\"] .{c}__bar::before {{ animation: none; }}" if L["id"] == "trace" else "") + " }",
        f"@media (forced-colors: active) {{ .{c}__bar {{ border: 1px solid CanvasText; }} .{c}__btn {{ border: 1px solid ButtonText; }} .{c}__btn:focus-visible {{ outline-color: Highlight; }} .{c}__mark::before {{ forced-color-adjust: none; color: CanvasText; }} .{c}[data-state=\"dirty\"] .{c}__mark::before {{ background: CanvasText; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Unsaved changes", state="dirty", msg="3 unsaved changes", detail="Name, Time zone, Language",
    discard="Discard", save="Save changes", detail_on=True, discard_on=True,
)


def render(look, m, uid="savebar"):
    """HTML for one bar in one state. m is BASE updated with the size, placement, state, content and parts."""
    m = {**BASE, **m}
    c = f"savebar-{look['id']}"
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("end"):
        mods += f" {c}--end"
    attrs = [f'class="{c}{mods}"', 'role="region"', f'aria-label="{_h.escape(m["label"])}"', 'data-ug="savebar"', f'data-state="{m["state"]}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    busy = ' aria-disabled="true"' if m["state"] == "saving" else ""
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__bar">', f'    <span class="{c}__mark" aria-hidden="true"></span>', f'    <div class="{c}__text">',
           f'      <p class="{c}__status" role="status">{_h.escape(m["msg"])}</p>']
    if m.get("detail_on") and m.get("detail"):
        out.append(f'      <p class="{c}__detail">{_h.escape(m["detail"])}</p>')
    out.append("    </div>")
    if m["state"] != "saved":
        out.append(f'    <div class="{c}__actions">')
        if m.get("discard_on"):
            out.append(f'      <button class="{c}__btn {c}__discard" type="reset"{busy}>{_h.escape(m["discard"])}</button>')
        out.append(f'      <button class="{c}__btn {c}__save" type="submit"{busy}>{_h.escape(m["save"])}</button>')
        out.append("    </div>")
    out += ["  </div>", "</div>"]
    return "\n".join(out)


def named(html):
    """The bar is a named region, it says in words what is going on, and every button says what it does."""
    buttons = _re.findall(r"<button [^>]*>(.*?)</button>", html)
    return ('role="region" aria-label="' in html and _re.search(r'__status" role="status">[^<]+', html) is not None
            and all(b.strip() for b in buttons))


REQUIRED_CSS = ("__mark", "__status", "__detail", "__btn", "__save", ":hover", "focus-visible", ":active", 'aria-disabled="true"', 'data-state="clean"',
                'data-state="saving"', 'data-state="saved"', 'data-state="failed"', "--s ", "--l ", "--end", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Unsaved", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="saving", name="Saving", m=dict(state="saving", msg="Saving…")),
    dict(id="saved", name="Saved", m=dict(state="saved", msg="Changes saved", detail="")),
    dict(id="invalid", name="Needs a fix", m=dict(state="invalid", msg="1 field needs a fix", detail="Billing email")),
    dict(id="failed", name="Failed", m=dict(state="failed", msg="Couldn’t save", detail="You’re offline. Your changes are still here.", save="Try again")),
    dict(id="conflict", name="Changed elsewhere", m=dict(state="conflict", msg="Priya changed this too", detail="Saved 2 minutes ago", discard="See their version", save="Keep mine")),
]
PARITY_STATES = ("default", "saving", "saved", "conflict")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(msg="14 unsaved changes in 3 sections", detail="Default reviewer for new expense reports, Approval limit for team leads, Time zone and 11 more",
         discard="Discard all changes", save="Save and notify reviewers")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Nicht gespeicherte Änderungen", msg="3 nicht gespeicherte Änderungen", detail="Name, Zeitzone, Sprache",
         discard="Verwerfen", save="Änderungen speichern")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="تغييرات غير محفوظة", msg="3 تغييرات غير محفوظة", detail="الاسم، المنطقة الزمنية، اللغة", discard="تجاهل", save="حفظ التغييرات")),
]

CONTROLS = [
    dict(id="placement", name="Placement", default="stick", options=[
        dict(id="stick", name="Sticks to the screen", m={}),
        dict(id="end", name="End of the form", m=dict(end=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="detail", name="What changed", m=dict(detail_on=True), off=dict(detail_on=False), on=True),
    dict(id="discard", name="Discard", m=dict(discard_on=True), off=dict(discard_on=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="savebar.js", parts=["*"], required=True,
          note="Without the script the bar is always on screen, and Discard and Save are the form’s own buttons. Nothing is sent from this page: the demo saves after a second, and your code answers the ug:save event instead. Appearing only when something changed, the count, Undo and every saving state need",
          facts="shows the bar only when a field differs from the page’s values, counts and names the changes, checks the form, fires a ug:save event for your code to answer, and offers Undo after Discard")
LOCKED = ("Message and Save", "say what is unsaved and save it")
WIDTH_LABEL = "Form width"
ANATOMY_DEMO = dict(detail_on=True, discard_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__mark": "left", "__status": "top", "__detail": "bottom", "__discard": "top", "__save": "bottom"}
ANATOMY_PICK = {}
FORCE_FIRST = ("__save", "__save", "")   # hover, focus and pressed are shown on Save


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-savebar.js composes the same way; tools/check.py compares the two."""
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
    """What render-savebar.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ON = dict(detail_on=True, discard_on=True)
_ST = {s["id"]: s["m"] for s in STATES}
EDGES = [
    dict(id="count", title="How many, and which", why="“You have unsaved changes” sends people back up a long page to work out what they touched.",
         rule="Count the fields that differ and name the first few. One change reads “1 unsaved change”.",
         ms=[dict(_ON), dict(_ON, msg="1 unsaved change", detail="Time zone")], wide=True),
    dict(id="changed-back", title="Typed back to how it was", why="Someone changes a name and changes it back. A bar that stays asks them to save nothing.",
         rule="Compare with the values the page loaded, not with “was touched”. When nothing differs, the bar goes.",
         ms=[dict(_ON, msg="1 unsaved change", detail="Name")], wide=True),
    dict(id="discard", title="Discard by mistake", why="Discard sits beside Save. One wrong click and ten minutes of settings are gone.",
         rule="Discard at once, then offer Undo in the same place. No “Are you sure?”.",
         ms=[dict(_ON, msg="Changes discarded", detail="", discard="Undo", save="Done")], wide=True),
    dict(id="validation", title="A field needs a fix", why="Save is pressed and nothing seems to happen: the field with the problem is off screen.",
         rule="Say how many fields need a fix, name them, and put focus in the first one.",
         ms=[dict(_ON, **_ST["invalid"])], wide=True),
    dict(id="never-disabled", title="Save is never greyed out", why="A grey Save doesn’t say what is missing, and Tab skips straight past it.",
         rule="Keep Save working. When it can’t save yet, let the press explain why.",
         ms=[dict(_ON)], wide=True),
    dict(id="double-save", title="Pressed twice", why="A slow save gets a second click, and the same change is sent twice.",
         rule="While it saves, both buttons ignore presses with aria-disabled, so focus stays where it was.",
         ms=[dict(_ON, **_ST["saving"])], wide=True),
    dict(id="saved", title="After it saves", why="A bar that simply disappears leaves people wondering if it worked.",
         rule="Say “Changes saved” for two seconds, then leave. Focus goes back to the last field that was edited.",
         ms=[dict(_ON, **_ST["saved"])], wide=True),
    dict(id="failed", title="The save fails", why="An error that clears the form, or hides the bar, loses the work as well.",
         rule="Keep every value and the bar. Say what happened, and turn Save into Try again.",
         ms=[dict(_ON, **_ST["failed"])], wide=True),
    dict(id="conflict", title="Someone else saved first", why="Two admins edit the same page. The last to save silently wipes out the first.",
         rule="Send the version you loaded. If it’s old, say who changed it and let the person choose.",
         ms=[dict(_ON, **_ST["conflict"])], wide=True),
    dict(id="leaving", title="Leaving the page", why="A click on the menu throws the changes away without a word.",
         rule="Add data-leave=\"ask\" and the browser asks first. Only while something is unsaved.",
         ms=[dict(_ON)], wide=True),
    dict(id="covers", title="Never over the last field", why="A bar stuck to the bottom hides the field being typed in, and the last one can’t be scrolled clear.",
         rule="Keep the bar inside the form, last. Its place is reserved, so the end of the form always clears it.",
         ms=[dict(_ON)], wide=True),
    dict(id="keyboard", title="Keyboard", why="A bar that appears far from the field is many Tab stops away.",
         rule="It never takes focus when it appears. Ctrl+S or ⌘S saves from any field in the form.",
         ms=[dict(_ON)], wide=True),
    dict(id="announce", title="Said out loud, once", why="A count that is read after every key makes typing impossible with a screen reader.",
         rule="The message is a status line. It speaks when the number changes, not on every letter.",
         ms=[dict(_ON)], wide=True),
    dict(id="long-text", title="Long names", why="Field names are written by admins, and some are sentences.",
         rule="The names stay on one line and end in an ellipsis. The message and the buttons are never cut.",
         ms=[dict(CONTENT[0]["m"], **_ON)], wide=True),
    dict(id="translation", title="30% longer when translated", why="“Save changes” is “Änderungen speichern” in German.",
         rule="Buttons are as wide as their words. In a narrow form they move under the message.",
         ms=[dict(CONTENT[1]["m"], **_ON)], wide=True),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew the message starts on the right and Save ends on the left.",
         rule="Flex and logical properties mirror it. The line in Trace runs from the right.",
         ms=[dict(CONTENT[2]["m"], **_ON)], wide=True),
    dict(id="narrow", title="On a phone", why="A message and two buttons don’t fit on one line at 320px.",
         rule="The buttons share a row of their own, 44px tall. Above a tab bar, raise bottom by its height.",
         ms=[dict(_ON, width="narrow")]),
    dict(id="reduced-motion", title="Reduced motion", why="Sliding bars and running lines are motion some people have asked not to see.",
         rule="The bar appears in place, the line stands still and the ring turns slowly.",
         ms=[dict(_ON, **_ST["saving"])], wide=True),
    dict(id="forced-colors", title="High contrast", why="Windows high contrast removes the tint and the shadow, and the bar melts into the page.",
         rule="The bar and both buttons get a real border, and the state is always written in words.",
         ms=[dict(_ON)], wide=True),
]

SPEC = dict(
    use=["Settings and long forms where Save would be off screen.",
         "Editing several fields, then saving them together.",
         "Pages where losing work would hurt."],
    avoid=[("One field at a time", "inline edit"),
           ("A single switch", "save it at once and say so"),
           ("A short form with Save in view", "the form’s own buttons"),
           ("Actions on ticked rows", "a bulk action bar")],
    anatomy=[("Mark", "__mark", "Required", "A dot, a ring, a tick or an exclamation mark. Decoration: the message says the same."),
             ("Message", "__status", "Required", "How many changes, or what is happening. A status line."),
             ("What changed", "__detail", "Optional", "The names of the changed fields, on one line."),
             ("Discard", "__discard", "Optional", "The form’s reset button. savebar.js offers Undo after it."),
             ("Save", "__save", "Required", "The form’s submit button. Never disabled.")],
    keys=[("Tab", "From the last field to Discard, then Save."),
          ("Enter / Space", "Presses the focused button. Enter in a field saves, as in any form."),
          ("Ctrl+S / ⌘S", "Saves from any field in the form.")],
    sr=[("The first change", "“1 unsaved change.”"),
        ("Saving", "“Saving…”, then “Changes saved.”"),
        ("A field needs a fix", "“1 field needs a fix”, then the field itself, which has focus."),
        ("Failed", "“Couldn’t save. You’re offline. Your changes are still here.”")],
    responsive=[("Wide forms", "It spans the form; Island is only as wide as its words."),
                ("Under 420px", "The buttons move under the message and share the row, 44px tall."),
                ("Phones", "Add env(safe-area-inset-bottom) to bottom when the bar meets the screen’s edge."),
                ("Zoom 200%", "The form gets narrower in CSS pixels, so the bar stacks. Nothing is cut off."),
                ("High contrast", "The bar and both buttons keep a border.")],
    dos=[(dict(msg="You have unsaved changes", detail_on=False), "Don’t make people guess what they changed.",
          dict(_ON), "Do say how many, and name them."),
         (dict(msg="Error 503", detail_on=False), "Don’t show a code.",
          dict(_ON, **_ST["failed"]), "Do say what happened and that nothing is lost."),
         (dict(detail_on=False, save="OK", discard="Cancel"), "Don’t use OK and Cancel.",
          dict(detail_on=False), "Do name what each button does.")],
)
