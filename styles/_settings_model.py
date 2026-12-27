"""Settings panels, covered end to end: one anatomy (a titled form of sections; each section a heading and rows; each
row a label, one line of explanation and one control at the inline end: a switch, a select or a button that opens
something), six looks, every state and the edge cases of settings that take effect as soon as they change.
Rendered by render() here and, in the browser, by src/assets/js/render-settings.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <form class="set-{look}" [lang] [dir] data-ug="settings" action method="post" aria-labelledby>
            <div __head> <h2 __title id> [<p __lead>] </div>
            <section __section[ --danger] aria-labelledby> <h3 __heading id>
              <div __rows>
                <div __row[ --child] data-name [data-parent] [data-state="saving|saved|error"] [data-demo="fail"]>
                  <div __text>
                    <div __name> <label __label for> | <p __label id>
                      [<span __mark aria-hidden> <span __busy><span __spin></span>Saving</span> <span __done><svg>Saved</span> </span>] </div>   not on a locked row
                    <p __desc id>                                     the control's description
                    [<p __lock id> <svg __key> Set by your workspace admin </p>]
                    [<p __why id [hidden]> Turn on Weekly digest to choose a day. </p>]
                  </div>
                  <div __end> <input __input type="checkbox" role="switch" id name aria-describedby [checked] [disabled]>
                            | <span __pick> <select __select id name aria-describedby [disabled]> <svg __chev> </span>
                            | <button __btn[ --danger] type="button" id [aria-labelledby] aria-describedby [disabled]> </div>
                  [<div __fail hidden> <svg __warn> <p __error id> <button __retry type="button" aria-describedby>Retry</button> </div>]    switches and selects that can change
                </div> × n
              </div>
            </section> × n
            <div __foot> <button __save type="submit">Save changes</button> </div>    settings.js hides it
            <p __status role="status" data-on data-off data-set>                      settings.js speaks here, once per save
          </form>
The markup alone works: a form with native controls and a Save changes button. settings.js hides that button and
saves each change as it is made: the row says Saving, then Saved, and a failed save puts the old value back and
offers Retry. The script sends nothing itself; it fires a ug:setting event for the page to answer.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "check": '<path d="m5 12 4 4L19 7"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "chev": '<path d="m6 9 6 6 6-6"/>'}


def icon(name, cls="", size=14):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_w width, --_bg the fill behind a select or a
# button, --_px / --_py a row's inline and block padding, --_ch a control's height, --_tw / --_th / --_td the switch's
# track width, track height and thumb, --_tr / --_dr their corners). rules: its own CSS, {c} = the look.
LINE = "1px solid var(--line, #e5e7eb)"
INK = "2px solid var(--fg, #111318)"
LOOKS = [
    dict(id="hairline", name="Hairline rows", family="Rows", root="--_w: 480px;",
         rules=[
             ".{c}__heading { padding-block-end: calc(8px * var(--_k)); }",
             ".{c}__rows { border-block: " + LINE + "; }"],
         note="The reference panel: no surface at all, only hairlines between rows and small capital headings over each group. It sits on any page or inside a dialog without adding a box."),
    dict(id="grouped", name="Grouped cards", family="Grouped", root="--_w: 480px; --_px: calc(20px * var(--_k));",
         rules=[
             ".{c}__head, .{c}__heading { padding-inline: 4px; }",
             ".{c}__heading { padding-block-end: 4px; font-size: 13px; line-height: 18px; letter-spacing: 0; text-transform: none; }",
             ".{c}__rows { border: " + LINE + "; border-radius: 14px; background-color: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }"],
         note="Each group of settings in its own rounded card with the heading above it, the way a phone's settings read. The cards carry the theme's edge and lift, so the panel can sit on a tinted page."),
    dict(id="aside", name="Side labels", family="Layout", root="--_w: 640px; --_py: 12px; gap: 0;",
         rules=[
             ".{c}__head { padding-block-end: calc(20px * var(--_k)); } .{c}__title { font-size: 20px; line-height: 28px; }",
             ".{c}__section { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 0 calc(24px * var(--_k)); padding-block: calc(8px * var(--_k)); border-block-start: " + LINE + "; }",
             ".{c}__heading { flex: 1 1 132px; padding-block-start: calc(var(--_py) * var(--_k)); color: var(--fg, #111318); font-size: 14px; line-height: 20px; letter-spacing: 0; text-transform: none; }",
             ".{c}__rows { flex: 4 1 300px; }",
             ".{c}__row + .{c}__row { border-block-start: 0; }",
             ".{c}__section--danger { margin-block-start: 0; } .{c}__section--danger .{c}__rows { margin-block: calc(8px * var(--_k)); }",
             ".{c}__foot { padding-block-start: calc(16px * var(--_k)); border-block-start: " + LINE + "; }"],
         note="Two columns: the name of each group stands at the side in the main ink and its rows run beside it, with one line between groups and none between rows. For a full settings page; under about 460px the group name moves above its rows."),
    dict(id="compact", name="Compact list", family="Dense",
         root=("--_w: 420px; --_px: calc(12px * var(--_k)); --_py: 6px; --_tw: 36px; --_th: 20px; --_td: 12px; gap: 0; overflow: hidden; "
               "border: " + LINE + "; border-radius: 12px; background-color: var(--_bg); font-size: 13px; line-height: 18px;"),
         rules=[
             ".{c}__head { padding: calc(10px * var(--_k)) var(--_px); } .{c}__title { font-size: 15px; line-height: 22px; letter-spacing: 0; } .{c}__lead, .{c}__desc, .{c}__lock, .{c}__why { font-size: 12px; line-height: 16px; }",
             ".{c}__section { gap: 0; }",
             ".{c}__heading { padding: calc(5px * var(--_k)) var(--_px); border-block: " + LINE + "; background-color: var(--bg-2, #f4f5f7); font-size: 11px; }",
             ".{c}__mark { font-size: 11px; line-height: 18px; }",
             ".{c}__section--danger { margin-block-start: 0; } .{c}__section--danger .{c}__rows { --_px: calc(12px * var(--_k)); border: 0; border-radius: 0; }",
             ".{c}__foot { padding: calc(8px * var(--_k)) var(--_px); border-block-start: " + LINE + "; }"],
         note="One framed list for admin screens and side panels: tinted heading strips, 13px text, tight rows and a smaller switch. Controls keep a 36px target (44px on touch screens) even though the rows are short."),
    dict(id="tiles", name="Large tiles", family="Filled",
         root="--_w: 440px; --_px: calc(16px * var(--_k)); --_ch: 44px; --_tw: 52px; --_th: 32px; --_td: 24px;",
         rules=[
             ".{c}__title { font-size: 22px; line-height: 28px; } .{c}__heading { padding-inline: 4px; padding-block-end: 4px; }",
             ".{c}__rows { gap: calc(8px * var(--_k)); }",
             ".{c}__row { min-height: calc(72px * var(--_k)); border-radius: 14px; background-color: var(--bg-2, #f4f5f7); }",
             ".{c}__row + .{c}__row { border-block-start: 0; }",
             ".{c}__row + .{c}__row--child { margin-inline-start: calc(20px * var(--_k)); padding-block-start: calc(var(--_py) * var(--_k)); padding-inline-start: var(--_px); }",
             ".{c}__label { font-size: 16px; font-weight: 600; line-height: 22px; } .{c}__mark { line-height: 22px; }",
             ".{c}__section--danger .{c}__rows { padding: calc(8px * var(--_k)); }"],
         note="Every row is its own filled tile, 72px tall, with a 16px label and a large switch: built for thumbs, kiosks and tablets. Controls are 44px everywhere, not only where the pointer is coarse."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root=("--_w: 460px; --_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_px: calc(16px * var(--_k)); --_tr: 0px; --_dr: 0px; gap: 0; "
               "border: " + INK + "; background-color: var(--_bg); box-shadow: 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"),
         rules=[
             ".{c}__head { padding: calc(14px * var(--_k)) var(--_px); } .{c}__title { letter-spacing: .02em; text-transform: uppercase; } .{c}__section { gap: 0; }",
             ".{c}__heading { padding: calc(6px * var(--_k)) var(--_px); background-color: var(--fg, #111318); color: var(--bg, #ffffff); letter-spacing: .08em; }",
             ".{c}__row + .{c}__row:not(.{c}__row--child) { border-block-start: " + INK + "; }",
             ".{c}__input::before { border: " + INK + "; } .{c}__input::after { background-color: var(--fg, #111318); }",
             ".{c}__input:checked::before { border-color: var(--fg, #111318); background-color: var(--fg, #111318); } .{c}__input:checked::after { background-color: var(--_bg); }",
             ".{c}__input:enabled:hover::before { background-color: color-mix(in srgb, var(--fg, #111318) 14%, var(--_bg)); }",
             ".{c}__input:enabled:checked:hover::before { border-color: var(--fg-hover, #2a2d36); background-color: var(--fg-hover, #2a2d36); }",
             ".{c}__select, .{c}__btn, .{c}__retry, .{c}__save { border: " + INK + "; border-radius: 0; } .{c}__btn--danger { border-color: var(--danger, #b42318); }",
             ".{c}__section--danger { margin-block-start: 0; } .{c}__section--danger .{c}__rows { --_px: calc(16px * var(--_k)); border: 0; border-radius: 0; }",
             ".{c}__section--danger .{c}__heading { background-color: var(--danger, #b42318); color: var(--on-danger, #ffffff); }",
             ".{c}__foot { padding: calc(12px * var(--_k)) var(--_px); border-block-start: " + INK + "; }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: inverted heading bars, square switches that fill with ink when on, and thick rules between rows. For internal tools and products with a personality."),
]
FAMILIES = ["Rows", "Grouped", "Layout", "Dense", "Filled", "Playful"]

FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
MUTED = "var(--muted, #666e7b)"


def look_css(L):
    c = f"set-{L['id']}"
    btn = f".{c}__btn, .{c}__retry, .{c}__save"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_px: 0px; --_py: 14px; --_ch: 36px; --_tw: 44px; --_th: 24px; --_td: 16px; --_dir: 1; "
        f"position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(20px * var(--_k)); width: var(--_w, 480px); max-width: 100%; margin: 0; "
        f"color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; {L['root']} }}",
        f".{c}:dir(rtl) {{ --_dir: -1; }}",
        f".{c}__head {{ display: grid; gap: 4px; min-width: 0; }} .{c}__title {{ margin: 0; font-size: 18px; font-weight: 650; line-height: 26px; letter-spacing: -.01em; overflow-wrap: anywhere; }} "
        f".{c}__lead {{ margin: 0; color: {MUTED}; overflow-wrap: anywhere; }}",
        # groups: a <section> named by its heading, then its rows
        f".{c}__section {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(4px * var(--_k)); min-width: 0; }}",
        f".{c}__heading {{ min-width: 0; margin: 0; color: {MUTED}; font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .05em; text-transform: uppercase; overflow-wrap: anywhere; }}",
        f".{c}__rows {{ display: grid; grid-template-columns: minmax(0, 1fr); min-width: 0; }}",
        # a row: the text takes the room, the control keeps its size at the inline end and wraps under the text when there is none
        f".{c}__row {{ box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: calc(8px * var(--_k)) calc(16px * var(--_k)); min-width: 0; padding: calc(var(--_py) * var(--_k)) var(--_px); }}",
        f".{c}__row + .{c}__row {{ border-block-start: 1px solid var(--line, #e5e7eb); }}",
        # a setting that depends on the one above: indented under it, with no line between the two
        f".{c}__row + .{c}__row--child {{ padding-block-start: 0; padding-inline-start: calc(var(--_px) + 20px * var(--_k)); border-block-start: 0; }}",
        f".{c}__text {{ flex: 1 1 168px; display: grid; grid-template-columns: minmax(0, 1fr); gap: 2px; min-width: 0; }}",
        f".{c}__name {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; min-width: 0; }}",
        f".{c}__label {{ min-width: 0; margin: 0; font-weight: 500; overflow-wrap: anywhere; }} .{c}__label[for] {{ cursor: pointer; }}",
        f".{c}__desc, .{c}__lock, .{c}__why {{ margin: 0; color: {MUTED}; font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        # who decides, or why not: in the main ink, so a locked row reads as clearly as any other
        f".{c}__lock, .{c}__why {{ color: var(--fg, #111318); }} .{c}__lock {{ display: flex; align-items: flex-start; gap: 6px; }} .{c}__key {{ flex: none; margin-block-start: 2px; }}",
        # Saving and Saved share one cell at the end of the label's line, always there and as wide as the longer word, so nothing moves
        f".{c}__mark {{ flex: none; display: inline-grid; color: {MUTED}; font-size: 12px; font-weight: 500; line-height: 20px; white-space: nowrap; }}",
        f".{c}__busy, .{c}__done {{ grid-area: 1 / 1; display: inline-flex; align-items: center; justify-content: flex-end; gap: 4px; opacity: 0; visibility: hidden; transition: opacity .2s, visibility 0s .2s; }} "
        f".{c}__done {{ color: var(--success, #067647); }}",
        f'.{c}__row[data-state="saving"] .{c}__busy, .{c}__row[data-state="saved"] .{c}__done {{ opacity: 1; visibility: visible; transition-delay: 0s; }}',
        f".{c}__spin {{ box-sizing: border-box; width: 12px; height: 12px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; }}",
        f'.{c}__row[data-state="saving"] .{c}__spin {{ animation: {c}-spin .8s linear infinite; }}',
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        f".{c}__end {{ flex: none; display: flex; align-items: center; min-width: 0; max-width: 100%; }}",
        # the switch: a native checkbox with role="switch". The input is the whole target (--_ch tall); ::before draws the track, ::after the thumb
        f".{c}__input {{ -webkit-appearance: none; appearance: none; position: relative; flex: none; box-sizing: border-box; width: var(--_tw); height: var(--_ch); margin: 0; border: 0; border-radius: var(--_tr, 999px); background: none; outline: none; cursor: pointer; }}",
        f'.{c}__input::before {{ content: ""; position: absolute; inset: calc(50% - var(--_th) / 2) 0; box-sizing: border-box; border: 1.5px solid var(--muted, #666e7b); border-radius: var(--_tr, 999px); background-color: transparent; transition: background-color .15s, border-color .15s; }}',
        f'.{c}__input::after {{ content: ""; position: absolute; inset-block-start: calc(50% - var(--_td) / 2); inset-inline-start: 4px; width: var(--_td); height: var(--_td); border-radius: var(--_dr, 50%); background-color: {MUTED}; transition: translate .15s, background-color .15s; }}',
        f".{c}__input:checked::before {{ border-color: var(--accent, #2f62e8); background-color: var(--accent, #2f62e8); }}",
        f".{c}__input:checked::after {{ background-color: var(--on-accent, #ffffff); translate: calc((var(--_tw) - var(--_td) - 8px) * var(--_dir)) 0; }}",
        f".{c}__input:enabled:hover::before {{ border-color: var(--fg, #111318); }}",
        f".{c}__input:enabled:checked:hover::before {{ border-color: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); background-color: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); }}",
        f".{c}__input:enabled:active::after {{ scale: .86; }}",
        f".{c}__input:focus-visible::before {{ {FOCUS} }}",
        # the choice: a native <select> with its own chevron
        f".{c}__pick {{ position: relative; display: inline-flex; min-width: 0; max-width: 100%; }} .{c}__chev {{ position: absolute; inset-block-start: calc(50% - 8px); inset-inline-end: 10px; color: {MUTED}; pointer-events: none; }}",
        f".{c}__select {{ -webkit-appearance: none; appearance: none; box-sizing: border-box; min-width: 0; max-width: 100%; height: var(--_ch); margin: 0; padding-block: 0; padding-inline: 12px 34px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; "
        f"background-color: var(--_bg); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; text-overflow: ellipsis; cursor: pointer; transition: border-color .15s; }}",
        f"{btn} {{ box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; max-width: 100%; min-height: var(--_ch); margin: 0; padding: 4px 14px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; "
        f"background-color: var(--_bg); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; line-height: 18px; text-align: center; cursor: pointer; transition: background-color .15s, border-color .15s, color .15s; }}",
        f".{c}__select:enabled:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__btn:enabled:hover, .{c}__retry:hover {{ border-color: var(--fg, #111318); background-color: color-mix(in srgb, var(--fg, #111318) 8%, var(--_bg)); }}",
        # destructive actions: buttons that say what they do, in the danger ink; Save changes (the no-script path) in solid ink
        f".{c}__btn--danger {{ border-color: var(--danger, #b42318); color: var(--danger, #b42318); }}",
        f".{c}__btn--danger:enabled:hover {{ border-color: var(--danger, #b42318); background-color: var(--danger, #b42318); color: var(--on-danger, #ffffff); }}",
        f".{c}__save {{ border-color: var(--fg, #111318); background-color: var(--fg, #111318); color: var(--bg, #ffffff); }}",
        f".{c}__save:hover {{ border-color: var(--fg-hover, #2a2d36); background-color: var(--fg-hover, #2a2d36); }}",
        f".{c}__btn:enabled:active, .{c}__retry:active, .{c}__save:active {{ translate: 0 1px; }}",
        f".{c}__select:focus-visible, .{c}__btn:focus-visible, .{c}__retry:focus-visible, .{c}__save:focus-visible {{ {FOCUS} }}",
        # unavailable (locked, or off for a stated reason): dashed edges and a grey fill, never a fade, so the value can still be read
        f".{c}__input:disabled, .{c}__select:disabled, .{c}__btn:disabled {{ cursor: not-allowed; }} .{c}__input:disabled::before {{ border-style: dashed; }} "
        f".{c}__select:disabled, .{c}__btn:disabled {{ border-style: dashed; color: {MUTED}; opacity: 1; }}",
        f".{c}__input:disabled:checked::before {{ border-style: solid; border-color: {MUTED}; background-color: {MUTED}; }} .{c}__input:disabled:checked::after {{ background-color: var(--bg, #ffffff); }}",
        # a failed save: the reason in words with Retry, under the row
        f".{c}__fail {{ flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; min-width: 0; }} .{c}__warn {{ flex: none; color: var(--danger, #b42318); }} "
        f".{c}__error {{ flex: 1 1 12em; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__fail[hidden], .{c}__why[hidden], .{c}__foot[hidden] {{ display: none; }}",
        # the danger zone: last, apart from the rest, in its own frame
        f".{c}__section--danger {{ margin-block-start: calc(8px * var(--_k)); }} .{c}__section--danger .{c}__heading {{ color: var(--danger, #b42318); }}",
        f".{c}__section--danger .{c}__rows {{ --_px: calc(20px * var(--_k)); border: 1px solid color-mix(in srgb, var(--danger, #b42318) 70%, var(--_bg)); border-radius: 14px; }}",
        f".{c}__foot {{ display: flex; justify-content: flex-end; }} .{c}__status {{ {_HIDE} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ .{c} {{ --_ch: 44px; }} }}",
        f'@media (prefers-reduced-motion: reduce) {{ .{c}__input::before, .{c}__input::after, .{c}__select, {btn}, .{c}__busy, .{c}__done {{ transition: none; }} .{c}__row[data-state="saving"] .{c}__spin {{ animation: none; }} '
        f".{c}__input:enabled:active::after {{ scale: none; }} .{c}__btn:enabled:active, .{c}__retry:active, .{c}__save:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__input::before {{ border-color: ButtonText; background-color: Canvas; }} .{c}__input::after {{ background-color: ButtonText; }} "
        f".{c}__input:checked::before {{ border-color: Highlight; background-color: Highlight; }} .{c}__input:checked::after {{ background-color: HighlightText; }} "
        f".{c}__input:disabled::before {{ border-color: GrayText; background-color: Canvas; }} .{c}__input:disabled::after {{ background-color: GrayText; }} "
        f".{c}__input:disabled:checked::before {{ background-color: GrayText; }} .{c}__input:disabled:checked::after {{ background-color: Canvas; }} "
        f".{c}__select, {btn} {{ border-color: ButtonText; }} .{c}__select:disabled, .{c}__btn:disabled {{ border-color: GrayText; color: GrayText; }} .{c}__section--danger .{c}__rows {{ border-color: CanvasText; }} "
        f".{c}__input:focus-visible::before, .{c}__select:focus-visible, .{c}__btn:focus-visible, .{c}__retry:focus-visible, .{c}__save:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every workspace, team and person here is invented.
SECTIONS = [
    dict(id="notify", title="Notifications", rows=[
        dict(name="digest", kind="switch", label="Weekly digest", desc="A summary of your projects, every Monday morning.", on=False),
        dict(name="mentions", kind="switch", label="Mentions", desc="An email when someone mentions you in a comment.", on=True)]),
    dict(id="workspace", title="Workspace", rows=[
        dict(name="view", kind="select", label="Default view", desc="What opens when you pick a project.", value="board",
             options=[["board", "Board"], ["list", "List"], ["calendar", "Calendar"]]),
        dict(name="apps", kind="button", label="Connected apps", desc="2 apps can read your projects.", act="Manage")]),
]
DANGER = dict(id="danger", title="Danger zone", danger=True, rows=[
    dict(name="delete", kind="button", label="Delete workspace", desc="Deletes the Field Team workspace, its 18 projects and every file. This can't be undone.",
         act="Delete workspace…", full=True, danger=True)])
BASE = dict(
    title="Preferences", lead="These apply to your account only.", action="/settings",
    sections=SECTIONS, danger=DANGER,
    save="Save changes", saving="Saving", saved="Saved", retry="Retry",
    lock="Set by your workspace admin", why="Add a verified email address to turn this on.",
    said_on="{label} turned on. Saved.", said_off="{label} turned off. Saved.", said_set="{label} set to {value}. Saved.",
    error="{label} wasn't saved. Check your connection and try again.",
    pose="", pose_row="", lead_on=True, danger_on=False, nojs=False,
)
ON_POSES = ("on", "saving", "saved")
ROW_STATES = ("saving", "saved", "error")


def esc(s):
    return _h.escape(str(s))


def _row(c, uid, r, m, st, parent_off, on):
    """One row. st is the state posed on it ("" for none), parent_off says the setting it depends on is off."""
    rid = f"{uid}-{r['name']}"
    kind = r.get("kind") or "switch"
    saves = kind != "button"
    label = str(r["label"])
    locked = bool(r.get("locked")) or st == "locked"
    off = bool(r.get("off")) or st == "disabled" or parent_off
    why = r.get("why") or (m["why"] if st == "disabled" else "")
    live = saves and not locked   # a row that can change: only these carry the Saved mark and the failure panel
    state = st if (st in ROW_STATES and live) else ""
    attrs = [f'class="{c}__row{" " + c + "__row--child" if r.get("parent") else ""}"', f'data-name="{esc(r["name"])}"']
    if r.get("parent"):
        attrs.append(f'data-parent="{esc(r["parent"])}"')
    if state:
        attrs.append(f'data-state="{state}"')
    if r.get("fail") and not m.get("nojs"):
        attrs.append('data-demo="fail"')
    said = [f"{rid}-desc"]
    if locked:
        said.append(f"{rid}-lock")
    if why and off:
        said.append(f"{rid}-why")
    by = f' aria-describedby="{" ".join(said)}"'
    dis = " disabled" if (locked or off) else ""
    out = [f'      <div {" ".join(attrs)}>', f'        <div class="{c}__text">']
    if saves:
        mark = (f'<span class="{c}__mark" aria-hidden="true"><span class="{c}__busy"><span class="{c}__spin"></span>{esc(m["saving"])}</span>'
                f'<span class="{c}__done">{icon("check", "", 12)}{esc(m["saved"])}</span></span>') if live else ""
        out.append(f'          <div class="{c}__name"><label class="{c}__label" for="{rid}">{esc(label)}</label>{mark}</div>')
    else:
        out.append(f'          <div class="{c}__name"><p class="{c}__label" id="{rid}-label">{esc(label)}</p></div>')
    out.append(f'          <p class="{c}__desc" id="{rid}-desc">{esc(r["desc"])}</p>')
    if locked:
        out.append(f'          <p class="{c}__lock" id="{rid}-lock">{icon("lock", c + "__key")}<span>{esc(r.get("lock") or m["lock"])}</span></p>')
    if why:
        out.append(f'          <p class="{c}__why" id="{rid}-why"{"" if off else " hidden"}>{esc(why)}</p>')
    out.append("        </div>")
    if kind == "switch":
        ctl = f'<input class="{c}__input" type="checkbox" role="switch" id="{rid}" name="{esc(r["name"])}"{by}{" checked" if on else ""}{dis}>'
    elif kind == "select":
        opts = "".join(f'<option value="{esc(v)}"{" selected" if v == r.get("value") else ""}>{esc(t)}</option>' for v, t in r["options"])
        ctl = (f'<span class="{c}__pick"><select class="{c}__select" id="{rid}" name="{esc(r["name"])}"{by}{dis}>{opts}</select>'
               f'{icon("chev", c + "__chev", 16)}</span>')
    else:
        named_by = "" if r.get("full") else f' aria-labelledby="{rid} {rid}-label"'
        ctl = (f'<button class="{c}__btn{" " + c + "__btn--danger" if r.get("danger") else ""}" type="button" id="{rid}"{named_by}{by}{dis}>'
               f'{esc(r["act"])}</button>')
    out.append(f'        <div class="{c}__end">{ctl}</div>')
    if live:
        err = str(r.get("error") or m["error"]).replace("{label}", label)
        out.append(f'        <div class="{c}__fail"{"" if state == "error" else " hidden"}>{icon("alert", c + "__warn", 16)}<p class="{c}__error" id="{rid}-error">{esc(err)}</p>'
                   f'<button class="{c}__retry" type="button" aria-describedby="{rid}-error">{esc(m["retry"])}</button></div>')
    out.append("      </div>")
    return out


def render(look, m, uid="set"):
    """HTML for one look in one state. m is BASE updated with the content, the state and the parts. uid starts every
    id in the markup (the title, each heading, each control and the lines that describe it): two panels on one page
    need two uids."""
    m = {**BASE, **m}
    c = f"set-{look['id']}"
    secs = list(m["sections"])
    if m.get("danger_on") and m.get("danger"):
        secs.append(m["danger"])
    rows = [r for s in secs for r in s["rows"]]
    pose = m.get("pose") or ""
    target = m.get("pose_row") or (rows[0]["name"] if rows else "")
    on = {}
    for r in rows:
        on[r["name"]] = True if (pose in ON_POSES and r["name"] == target) else bool(r.get("on"))
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="settings"')
    attrs.append(f'action="{esc(m["action"])}" method="post" aria-labelledby="{uid}-title"')
    out = [f'<form {" ".join(attrs)}>', f'  <div class="{c}__head">', f'    <h2 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h2>']
    if m.get("lead_on") and m["lead"]:
        out.append(f'    <p class="{c}__lead">{esc(m["lead"])}</p>')
    out.append("  </div>")
    for s in secs:
        out.append(f'  <section class="{c}__section{" " + c + "__section--danger" if s.get("danger") else ""}" aria-labelledby="{uid}-{s["id"]}">')
        out.append(f'    <h3 class="{c}__heading" id="{uid}-{s["id"]}">{esc(s["title"])}</h3>')
        out.append(f'    <div class="{c}__rows">')
        for r in s["rows"]:
            st = pose if (pose and r["name"] == target) else ""
            parent_off = bool(r.get("parent")) and not on.get(r["parent"])
            out += _row(c, uid, r, m, st, parent_off, on[r["name"]])
        out.append("    </div>")
        out.append("  </section>")
    out.append(f'  <div class="{c}__foot"><button class="{c}__save" type="submit">{esc(m["save"])}</button></div>')
    out.append(f'  <p class="{c}__status" role="status" data-on="{esc(m["said_on"])}" data-off="{esc(m["said_off"])}" data-set="{esc(m["said_set"])}"></p>')
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The form is named by its title; every section by its heading; every switch and select has a <label for> with
    text and a description; every button has text; a button named with its row says its own words first; and there
    is one status line."""
    form = _re.match(r'<form\b[^>]*aria-labelledby="([^"]+)"', html)
    if not form or not _re.search(rf'id="{_re.escape(form.group(1))}">[^<\s]', html):
        return False
    for sec in _re.findall(r'<section\b[^>]*aria-labelledby="([^"]+)"', html):
        if not _re.search(rf'<h3 [^>]*id="{_re.escape(sec)}">[^<\s]', html):
            return False
    for ctl in _re.findall(r"<(?:input|select)\b[^>]*>", html):
        cid = _re.search(r'\sid="([^"]+)"', ctl)
        if not cid or not _re.search(rf'<label [^>]*for="{_re.escape(cid.group(1))}">[^<\s]', html) or "aria-describedby=" not in ctl or "aria-label=" in ctl:
            return False
    for tag, inner in _re.findall(r"(<button\b[^>]*>)(.*?)</button>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", inner).strip() or "aria-label=" in tag:
            return False
        by = _re.search(r'aria-labelledby="([^"]+)"', tag)
        own = _re.search(r'\sid="([^"]+)"', tag)
        if by and (not own or by.group(1).split()[0] != own.group(1)):
            return False
    return html.count('role="status"') == 1 and html.count('role="switch"') == html.count('type="checkbox"')


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", '[data-state="saving"]', '[data-state="saved"]', ":checked", ":disabled", ":dir(rtl)", "__row--child", "__section--danger", "__btn--danger",
                "border-style: dashed", ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
# pose puts one row (pose_row, or the first) in a state. A posed row is a still frame: settings.js leaves it as it is
# until someone changes that row.
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="on", name="On", m=dict(pose="on")),
    dict(id="saving", name="Saving", m=dict(pose="saving")),
    dict(id="saved", name="Saved", m=dict(pose="saved")),
    dict(id="error", name="Error", m=dict(pose="error")),
    dict(id="disabled", name="Disabled", m=dict(pose="disabled")),
    dict(id="locked", name="Locked", m=dict(pose="locked")),
]
PARITY_STATES = ("default", "saving", "error", "locked")
# Hover and Focus are drawn on the first row's switch alone, not on every control at once
FORCE_FIRST = ("__row", "__input", ":first-child:not([data-force] section ~ section *)")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Notification and workspace preferences for everyone in the field operations team",
        lead="These apply to your account only, on every device you are signed in on, and take effect as soon as you change them.",
        sections=[
            dict(id="notify", title="Notifications about projects, comments and deadlines", rows=[
                dict(name="digest", kind="switch", label="Weekly digest of activity across every project, team and shared folder you follow",
                     desc="A summary of what changed in your projects, who commented and what is due in the next seven days, sent every Monday morning at 9:00 in your own time zone.", on=False),
                dict(name="mentions", kind="switch", label="Mentions", desc="An email when someone mentions you in a comment.", on=True)]),
            dict(id="workspace", title="Workspace", rows=[
                dict(name="view", kind="select", label="Default view when a project opens for the first time", desc="What opens when you pick a project from the list or follow a link to it.",
                     value="calendar", options=[["board", "Board"], ["list", "List"], ["calendar", "Calendar, grouped by week and by person"]]),
                dict(name="apps", kind="button", label="Connected apps", desc="2 apps can read your projects and 1 can also change them.", act="Manage connected apps")])])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Einstellungen", lead="Diese gelten nur für Ihr Konto.",
        sections=[
            dict(id="notify", title="Benachrichtigungen", rows=[
                dict(name="digest", kind="switch", label="Wöchentliche Zusammenfassung", desc="Eine Übersicht Ihrer Projekte, jeden Montagmorgen.", on=False),
                dict(name="mentions", kind="switch", label="Erwähnungen", desc="Eine E-Mail, wenn Sie jemand in einem Kommentar erwähnt.", on=True)]),
            dict(id="workspace", title="Arbeitsbereich", rows=[
                dict(name="view", kind="select", label="Standardansicht", desc="Was beim Öffnen eines Projekts angezeigt wird.", value="board",
                     options=[["board", "Board"], ["list", "Liste"], ["calendar", "Kalender"]]),
                dict(name="apps", kind="button", label="Verbundene Apps", desc="2 Apps können Ihre Projekte lesen.", act="Verwalten")])],
        danger=dict(id="danger", title="Gefahrenzone", danger=True, rows=[
            dict(name="delete", kind="button", label="Arbeitsbereich löschen", desc="Löscht den Arbeitsbereich Außendienst, seine 18 Projekte und alle Dateien. Das lässt sich nicht rückgängig machen.",
                 act="Arbeitsbereich löschen…", full=True, danger=True)]),
        save="Änderungen speichern", saving="Wird gespeichert", saved="Gespeichert", retry="Erneut versuchen",
        lock="Von der Verwaltung Ihres Arbeitsbereichs festgelegt", why="Fügen Sie eine bestätigte E-Mail-Adresse hinzu, um dies einzuschalten.",
        said_on="{label} eingeschaltet. Gespeichert.", said_off="{label} ausgeschaltet. Gespeichert.", said_set="{label} auf {value} gesetzt. Gespeichert.",
        error="{label} wurde nicht gespeichert. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="التفضيلات", lead="تنطبق هذه الإعدادات على حسابك فقط.",
        sections=[
            dict(id="notify", title="الإشعارات", rows=[
                dict(name="digest", kind="switch", label="الملخص الأسبوعي", desc="ملخص لمشاريعك كل صباح يوم اثنين.", on=False),
                dict(name="mentions", kind="switch", label="الإشارات", desc="بريد إلكتروني عندما يشير إليك أحد في تعليق.", on=True)]),
            dict(id="workspace", title="مساحة العمل", rows=[
                dict(name="view", kind="select", label="العرض الافتراضي", desc="ما يظهر عند فتح مشروع.", value="board",
                     options=[["board", "لوحة"], ["list", "قائمة"], ["calendar", "تقويم"]]),
                dict(name="apps", kind="button", label="التطبيقات المتصلة", desc="يستطيع تطبيقان قراءة مشاريعك.", act="إدارة")])],
        danger=dict(id="danger", title="منطقة الخطر", danger=True, rows=[
            dict(name="delete", kind="button", label="حذف مساحة العمل", desc="يحذف مساحة عمل الفريق الميداني ومشاريعها الثمانية عشر وكل الملفات. لا يمكن التراجع عن ذلك.",
                 act="حذف مساحة العمل…", full=True, danger=True)]),
        save="حفظ التغييرات", saving="جارٍ الحفظ", saved="تم الحفظ", retry="إعادة المحاولة",
        lock="يحدده مشرف مساحة العمل", why="أضف عنوان بريد إلكتروني مؤكدًا لتشغيل هذا الإعداد.",
        said_on="تم تشغيل {label}. تم الحفظ.", said_off="تم إيقاف {label}. تم الحفظ.", said_set="تم ضبط {label} على {value}. تم الحفظ.",
        error="لم يُحفظ {label}. تحقق من اتصالك وحاول مرة أخرى.")),
]

CONTROLS = []

PARTS = [
    dict(id="lead", name="Intro line", on=True, m=dict(lead_on=True), off=dict(lead_on=False)),
    dict(id="danger", name="Danger zone", m=dict(danger_on=True), off=dict(danger_on=False)),
]

# ------------------------------------------------------------------ shorter panels for the edge cases and the anatomy
_NOTIFY = SECTIONS[0]
_ONE = dict(sections=[_NOTIFY], lead_on=False)
_SIGN_IN = dict(id="signin", title="Sign in", rows=[
    dict(name="twostep", kind="switch", label="Two-step sign in", desc="Ask for a code from your authenticator app at every sign in.", on=True, locked=True),
    dict(name="idle", kind="select", label="Sign out when idle", desc="How long before an idle session ends.", value="30", locked=True,
         lock="Set by your organisation's security policy", options=[["15", "After 15 minutes"], ["30", "After 30 minutes"], ["60", "After 1 hour"]])])
_LOCKED = dict(title="Security", sections=[_SIGN_IN], lead_on=False)
_DAY = dict(name="day", kind="select", parent="digest", label="Send on", desc="The day the digest arrives.", why="Turn on Weekly digest to choose a day.",
            value="mon", options=[["mon", "Monday"], ["fri", "Friday"]])
_DEPENDENT = dict(title="Email", lead_on=False, sections=[dict(id="email", title="Digest", rows=[_NOTIFY["rows"][0], _DAY])])
_FAILS = dict(lead_on=False, pose="error", sections=[dict(id="notify", title="Notifications", rows=[_NOTIFY["rows"][0], dict(_NOTIFY["rows"][1], fail=True)])])
_ANATOMY = dict(pose="saved", sections=[
    dict(id="notify", title="Notifications", rows=[_NOTIFY["rows"][0]]),
    dict(id="workspace", title="Workspace", rows=[SECTIONS[1]["rows"][0], SECTIONS[1]["rows"][1], _SIGN_IN["rows"][0]])])

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label, explanation and control", "every row has all three")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = _ANATOMY
ANATOMY_BOX = "__row"
ANATOMY_SIDES = {"__title": "left", "__lead": "right", "__heading": "left", "__label": "left", "__desc": "left", "__mark": "top", "__input": "right",
                 "__select": "right", "__btn": "right", "__lock": "left"}
ANATOMY_PICK = {"__heading": 0, "__label": 0, "__desc": 1, "__mark": 0, "__input": 0, "__select": 0, "__btn": 0, "__lock": 0}   # one of each, on different rows
JS = dict(file="settings.js", parts=["*"], required=True,
          note="Without the script this is a form with a Save changes button. Nothing is sent from this page: the demo answers each change after a moment, and your code answers the ug:setting event instead. Saving each change as it is made, Saved, Retry and dependent rows need",
          facts="hides Save changes and saves each change as it is made: it fires a ug:setting event for your code to answer, shows Saving and Saved on the row, says the result once, puts the old value back with Retry when a save fails, and turns dependent rows on and off")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls (none here), then state, then the parts
    switched on. The page's render-settings.js composes the same way; tools/check.py compares the two."""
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
    """What render-settings.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, on_poses=list(ON_POSES), row_states=list(ROW_STATES),
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
EDGES = [
    dict(id="row-semantics", title="One row, one named control", why="A switch drawn from a div, or a label that isn't tied to its control, leaves a screen reader saying “switch, off” with no word about what it turns off.",
         rule="Each row holds one control. A switch is a native checkbox with role=\"switch\" and a choice is a native <select>, both named by the row's <label for>; a button that opens something is named with its own words and then the row's label (“Manage Connected apps”). The explanation is the control's description through aria-describedby, so it is read after the name and the state.",
         ms=[{}]),
    dict(id="save-status", title="Saving, then Saved", why="A setting that takes effect at once gives no Save button to trust: without a sign, people toggle it twice to be sure, or leave not knowing whether it held.",
         rule="The row says Saving with a ring, then Saved with a tick, at the end of the label's line: a cell that is always there and as wide as the longer word, so nothing in the row moves. Saved fades after about two seconds. A role=\"status\" line says the result once, in words: “Weekly digest turned on. Saved.”",
         ms=[dict(_ONE, pose="saving"), dict(_ONE, pose="saved")]),
    dict(id="failed-save", title="When a save fails", why="A switch left showing a value the server never accepted is a lie that surfaces days later as “I turned that off”.",
         rule="The control goes back to the value that is really saved, and the row says what happened in words with an icon and a Retry button, which is described by that sentence. The status line reads it out. Retry applies the same change again and returns focus to the control. Here the second switch fails once: turn it off to see it.",
         ms=[_FAILS]),
    dict(id="locked-by-admin", title="Locked by an admin", why="In a company workspace some settings are decided by policy. A switch that is simply greyed out reads as broken, and people file a ticket to ask why.",
         rule="The control is disabled and keeps showing its value; a lock icon and a line say who decides (“Set by your workspace admin”), and that line is part of the control's description. Nothing is faded: the label, the explanation and the lock line keep their full contrast, and the control's edge turns dashed.",
         ms=[_LOCKED]),
    dict(id="dependent-setting", title="A setting that depends on another", why="Choosing the day for a digest that is switched off does nothing, and a row that appears and disappears makes the page jump.",
         rule="The dependent row stays in place, indented under the setting it needs, and is disabled while that one is off, with the reason in words (“Turn on Weekly digest to choose a day.”) added to its description. Turn the digest on and the row becomes available at once; the reason goes.",
         ms=[_DEPENDENT]),
    dict(id="danger-zone", title="The danger zone", why="A destructive action in the same list as the day-to-day switches is one slip away, and a switch that deletes a workspace can't be confirmed or explained.",
         rule="Destructive actions sit last, in their own named section and frame. Each is a button that says what it does (“Delete workspace…”), never a switch, with what is lost spelled out beside it. The button only opens a confirmation dialog that names the workspace; it never acts on one press.",
         ms=[dict(_ONE, danger_on=True)]),
    dict(id="sections", title="Groups with headings", why="Twenty rows in one list can't be scanned, and a screen reader user has no way to jump to “Notifications”.",
         rule="Rows are grouped in <section> elements, each named by its heading (aria-labelledby), inside a form named by the panel's title. Screen reader users can move by heading or by region; a group of options that belong to one question can be a <fieldset> with a <legend> instead.",
         ms=[{}]),
    dict(id="long-label", title="Long labels and explanations", why="Real setting names run long, and a label cut with an ellipsis hides exactly the words that tell two settings apart.",
         rule="Labels, explanations and headings wrap; nothing is truncated. The control keeps its size at the inline end and stays level with the middle of the text. A long option in a select is shortened only inside the closed select, and reads in full in the list.",
         ms=[CONTENT[0]["m"]]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, switches that look as if they save themselves and don't are worse than a plain form.",
         rule="The markup is a <form> with native controls and a Save changes button: it posts the whole panel the ordinary way. settings.js hides that button once it is running and saves each change as it is made. If no code answers a change, the script steps back and shows Save changes again, so a setting is never marked Saved on a guess.",
         ms=[dict(nojs=True)]),
    dict(id="keyboard", title="Native keys, nothing to learn", why="Custom switches and menus need every key rebuilt by hand, and settings pages are long: one missing key strands a keyboard user half-way.",
         rule="Tab moves through the controls in reading order, one stop per row, then Retry where a save has failed. Space flips a switch, the arrow keys or typing choose in a select, Enter or Space presses a button. Focus stays on the control while it saves and afterwards; Enter never submits the panel by accident. A locked or unavailable control is skipped, as any disabled control is: its reason is text in the row, not a tooltip.",
         ms=[_ONE]),
    dict(id="touch-size", title="Touch targets", why="A 24px switch at the edge of a phone is easy to miss, and the row next to it is easy to hit instead.",
         rule="The switch's target is taller than the track it draws: 36px, and 44px where the pointer is coarse, as are selects and buttons. The label is tied to its control, so tapping the label works too. Rows are at least 8px apart at their closest.",
         ms=[_ONE]),
    dict(id="translation", title="30% longer when translated", why="German labels and button names run long, and a script that writes English words into the page breaks the translation.",
         rule="Labels and explanations wrap and the control wraps under the text when the row runs out of room. Every word the script uses is in the markup: Saving and Saved in each row, the failure sentence, and the spoken sentences as data-on, data-off and data-set on the status line, with {label} and {value} filled in.",
         ms=[dict(_DE, pose="saved")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the control belongs at the left end of the row, and a switch whose thumb still slides right for “on” reads backwards.",
         rule="The row mirrors with the page's direction: text at the right, control at the left, the indent of a dependent row on the right. The thumb rests at the inline start and moves to the inline end when on. Everything is placed with logical properties, so no rule is written twice.",
         ms=[dict(_AR, pose="on")]),
    dict(id="narrow", title="Narrow columns", why="A label, an explanation and a select with a long option don't fit side by side in a 240px side panel.",
         rule="The panel fills the width it gets and never scrolls sideways. When a row has no room for both, the control drops under its text at the inline start; a select never grows wider than the row. In the Side labels look the group name moves above its rows.",
         ms=[dict(width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop fills, so a switch told apart only by an accent track looks the same on and off, and a danger frame disappears.",
         rule="The track is drawn in system colours: Canvas with a ButtonText edge when off, Highlight when on, GrayText when it can't be changed. On and off also differ by where the thumb sits. Selects and buttons get ButtonText edges, the danger frame CanvasText and focus rings Highlight.",
         ms=[dict(_LOCKED, sections=[dict(_SIGN_IN, rows=[_SIGN_IN["rows"][0], _NOTIFY["rows"][0], _NOTIFY["rows"][1]])])]),
    dict(id="reduced-motion", title="Reduced motion", why="A thumb that slides, a ring that spins and a mark that fades are three movements for one change.",
         rule="Under prefers-reduced-motion the thumb and the track change at once, the Saving ring stands still beside its word, Saved appears and goes without a fade, and buttons don't move when pressed. The words carry the state, so nothing is lost.",
         ms=[dict(_ONE, pose="saving")]),
]

SPEC = dict(
    use=["Preferences that take effect as soon as they change: notifications, appearance, security options, workspace defaults.",
         "A list where each setting is one decision with one control, and people come to change one or two things, not to fill in a form."],
    avoid=[("Fields that are typed into, or changes that should be reviewed together before they apply", "a form section with a Save button"),
           ("Who can do what, by role", "a permission matrix"),
           ("One switch standing alone in a toolbar or a card", "a toggle"),
           ("A destructive action that takes effect on one press", "a button that opens a confirmation dialog (a modal)")],
    anatomy=[("Title", "__title", "Required", "The panel's heading. It names the form, so the panel is a landmark."),
             ("Intro line", "__lead", "Optional", "One sentence on what these settings apply to."),
             ("Group heading", "__heading", "Required", "Names its <section>; people can move from group to group."),
             ("Label", "__label", "Required", "The setting's name: a <label for> on a switch or a select, a paragraph beside a button."),
             ("Explanation", "__desc", "Required", "One line on what the setting does, linked as the control's description."),
             ("Saved mark", "__mark", "Required", "On every switch and select that can change: Saving, then Saved, in a cell that never changes size. Hidden from screen readers: the status line says it."),
             ("Switch", "__input", "Optional", "A native checkbox with role=\"switch\", 36px tall as a target with the track drawn inside it."),
             ("Select", "__select", "Optional", "A native <select> for one choice of a few."),
             ("Button", "__btn", "Optional", "Opens something (a dialog, another page). In the danger zone it says exactly what it does."),
             ("Lock line", "__lock", "Optional", "A lock icon and who decides, on a setting the person can't change. Part of the control's description.")],
    keys=[("Tab / Shift+Tab", "Moves through the controls in reading order: one stop per row, then Retry on a row whose save failed."),
          ("Space", "Flips the focused switch. The change is saved at once and focus stays on the switch."),
          ("↑ ↓", "On a select: the previous or next option. The choice is saved when it changes."),
          ("Enter or Space", "Presses the focused button: Manage, Retry, Delete workspace. Enter on a switch or a select does not submit the panel while the script is running.")],
    sr=[("A switch", "“Weekly digest, switch, off. A summary of your projects, every Monday morning.”"),
        ("A select", "“Default view, Board, pop-up button. What opens when you pick a project.”"),
        ("A button", "“Manage Connected apps, button. 2 apps can read your projects.”"),
        ("After a change", "Politely, once: “Weekly digest turned on. Saved.” or “Default view set to List. Saved.”"),
        ("A failed save", "“Weekly digest wasn't saved. Check your connection and try again.” Retry is described by the same sentence."),
        ("A locked setting", "“Two-step sign in, switch, on, dimmed. Ask for a code… Set by your workspace admin.”"),
        ("Moving around", "The panel is a form landmark named by its title; each group is a region named by its heading.")],
    responsive=[("Width", "Each look has its own width, from 420 to 640px, and never exceeds its container."),
                ("Wrapping", "Text wraps; when a row has no room for both, the control drops under its text. Nothing scrolls sideways at 320px."),
                ("Touch", "Controls are 36px tall, 44px where the pointer is coarse; the Large tiles look is 44px everywhere."),
                ("Zoom 200%", "Rows grow with their text; the Saved cell keeps its place at the end of the label's line."),
                ("Slow connections", "Saving stays until your code answers. If nothing answers in 10 seconds the row shows the failure and Retry."),
                ("High contrast", "System colours for the track, edges and focus; on and off also differ by the thumb's position.")],
    dos=[(dict(_ONE, sections=[dict(_NOTIFY, rows=[dict(_NOTIFY["rows"][0], label="Disable weekly digest", desc="Stops the summary email.", on=True), _NOTIFY["rows"][1]])]),
          "Don't name a switch with a negative: “Disable weekly digest, on” has to be read twice.",
          _ONE, "Do name the thing itself, so on means it happens."),
         (dict(_ONE, sections=[dict(_NOTIFY, rows=[_NOTIFY["rows"][0], dict(name="delete", kind="switch", label="Delete workspace", desc="Removes every project and file.", on=False)])]),
          "Don't make a destructive action a switch in the list.",
          dict(_ONE, danger_on=True), "Do put it last, as a button that opens a confirmation."),
         (dict(_ONE, pose="disabled", why=""), "Don't disable a setting without saying why.",
          dict(_ONE, pose="locked"), "Do say who decides, or what to do first.")],
)
