"""Onboarding checklists, covered end to end: one anatomy (a title, progress in words and as a bar, a short ordered
list of setup steps with one open at a time, a calm complete line, Hide steps and Dismiss), six looks, every state
and the edge cases of a getting-started list. Rendered by render() here and, in the browser, by
src/assets/js/render-onboarding.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="onb-{look}" [dir] [lang] aria-labelledby data-ug="onboarding" [data-onb-demo] [data-state="collapsed|complete|loading|dismissed"]>
            <div __head> <h3 __title id>Set up your workspace</h3>
              [<button __fold type="button" aria-controls data-hide data-show hidden>Hide steps</button>] </div>
            <div __progress> <p __count data-text data-skipped-text>2 of 5 done</p>
              <div __bar aria-hidden="true" style="--_p: 40"><span __fill></span></div> </div>
            <div __body id>
              <ol __steps data-done data-todo data-locked data-skipped>
                <li __step data-step="team" data-state="done|todo|locked|skipped" [data-optional] [data-requires] [data-open]>
                  <p __toggle> <span __mark aria-hidden="true">[lock]</span>
                    <span __label> <span __name>Invite your team</span> [<span __tag>Optional</span>] [<span __why>Connect a tool first.</span>] </span>
                    <span __status>To do</span> </p>
                  <div __panel id> <p __text>One sentence.</p>
                    <div __acts> <a __action href>Invite teammates</a> [<button __skip type="button" hidden>Skip step</button>] </div> </div>
                </li> …
              </ol>
              <p __complete hidden> <span __mark aria-hidden="true"></span> <span __complete-text>Setup is complete.</span> <a __next href>Go to your dashboard</a> </p>
              [<div __foot hidden> <button __dismiss type="button" aria-describedby>Dismiss</button> <p __where id>where to find it again</p> </div>]
            </div>
            [<p __gone hidden> <span __gone-text>Checklist hidden. …</span> <button __restore type="button">Show checklist</button> </p>]
            <p __live role="status" data-done data-skipped data-complete data-locked>      onboarding.js speaks here, once per change
          </section>
The markup is complete without the script: an ordered list of steps, each with its status in words, a sentence and its
action as a link. onboarding.js turns each step's row into a disclosure button, shows one step at a time and shows the
buttons that need it (Hide steps, Skip step, Dismiss), which ship with hidden. A step is finished by doing the task in
the product, never by ticking it here: the product sets data-state="done" on the step (or calls
UGOnboarding.done(root, "team")), and the script updates the count and the bar, opens the next unfinished step and says
so once. data-onb-demo lets this gallery's demos finish a step when its action is pressed; onboarding.js ignores it on
any other site. Nothing is stored: the markup is the state, so a reload shows what the server knows.
"""
import html as _h
import re as _re

LOCK = ('<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>')

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes (corner, padding, mark and bar). rules: its own CSS, {c} = the look.
RING = "box-shadow: inset 0 0 0 1px var(--muted, #666e7b);"
LOOKS = [
    dict(id="card", name="Card", family="Card", vars="", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); border-radius: var(--_r); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__step + .{c}__step { border-top: 1px solid var(--line, #e5e7eb); }"],
     note="The reference: a bordered card with the count over a slim bar and rings that fill with a tick, the steps split by hairlines. For a dashboard's first screen or a Help panel."),
    dict(id="rail", name="Rail", family="Minimal", vars="--_pad: 0px; --_ms: 18px;", rules=[
        ".{c}__steps { margin-inline: 0; } .{c}__toggle { padding-inline: 0; } .{c}__panel { padding-inline: 28px 0; }",
        ".{c}[data-ug-ready] .{c}__toggle:hover { background: transparent; }",
        ".{c}[data-ug-ready] .{c}__toggle:hover .{c}__name { text-decoration: underline; text-underline-offset: 3px; }",
        ".{c}__step { position: relative; }",
        '.{c}__step:not(:last-child)::before { content: ""; position: absolute; inset-block: calc(11px * var(--_k) + var(--_ms) + 3px) calc(3px - 11px * var(--_k)); inset-inline-start: calc(var(--_ms) / 2 - 1px); width: 2px; background: var(--muted, #666e7b); }',
        '.{c}__step[data-state="done"]:not(:last-child)::before { background: var(--_ok); }',
        "@media (forced-colors: active) { .{c}__step:not(:last-child)::before { background: CanvasText; } }"],
     note="No frame at all: the marks sit on a thin rail that fills in as steps are finished. It lies straight on the page, for a welcome screen or a settings page with room."),
    dict(id="rows", name="Compact rows", family="Dense", vars="--_r: 8px; --_pad: 14px; --_ms: 16px; --_mr: 4px; --_bh: 4px; --_th: 36px; --_tp: 8px;", rules=[
        ".{c} { gap: calc(8px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: var(--_r); background: var(--bg, #fff); font-size: 13px; line-height: 20px; }",
        ".{c}__title { font-size: 14px; line-height: 20px; }",
        ".{c}__step { border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__status { font-size: 11px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }",
        ".{c}__panel { padding-inline-start: 34px; }",
        '.{c}__step[data-state="done"] .{c}__mark::after { width: 8px; height: 4px; }'],
     note="36px rows with square marks, a 4px bar and the status in small capitals: a tight list for sidebars, admin consoles and dense tools. Rows grow to 44px on touch screens."),
    dict(id="tiles", name="Step tiles", family="Boxed", vars="--_pad: 0px; --_gap: 6px; --_bh: 10px;", rules=[
        ".{c}__steps { margin-inline: 0; } .{c}__toggle { padding-inline: 14px; border-radius: 12px; } .{c}__panel { padding-inline: 44px 14px; }",
        ".{c}__step { border-radius: 12px; background: var(--bg-2, #f4f5f7); }",
        ".{c}[data-ug-ready] .{c}__toggle:hover { background: transparent; " + RING + " }",
        '.{c}__step:has(.{c}__toggle[aria-expanded="true"]) { background: var(--bg, #fff); ' + RING + " }",
        "@media (forced-colors: active) { .{c}__step { border: 1px solid CanvasText; } }"],
     note="Each step is its own soft tile and the open one lifts onto the page with an outline, under a thick bar. For onboarding pages and empty workspaces where the list is the main thing."),
    dict(id="banner", name="Accent header", family="Filled", vars="--_pad: 0px; --_ring: var(--on-accent, #fff);", rules=[
        ".{c} { gap: 0; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: var(--_r); background: var(--bg, #fff); }",
        ".{c}__head, .{c}__progress { padding: calc(16px * var(--_k)) 20px 0; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }",
        ".{c}__progress { padding-block: calc(8px * var(--_k)) calc(16px * var(--_k)); } .{c}__count { color: var(--on-accent, #fff); }",
        ".{c}__bar { background: color-mix(in srgb, var(--on-accent, #fff) 30%, var(--accent, #2f62e8)); box-shadow: inset 0 0 0 1px var(--on-accent, #fff); } .{c}__fill { background: var(--on-accent, #fff); }",
        ".{c}__fold { border-color: var(--on-accent, #fff); color: var(--on-accent, #fff); }",
        ".{c}__fold:hover { border-color: var(--on-accent, #fff); background: color-mix(in srgb, var(--on-accent, #fff) 18%, var(--accent, #2f62e8)); }",
        ".{c}__body, .{c}__gone { padding: calc(12px * var(--_k)) 20px calc(20px * var(--_k)); } .{c}__head:not(:has(+ .{c}__progress)) { padding-block-end: calc(16px * var(--_k)); }"],
     note="The title and the progress sit on a band in the accent colour, with the steps on the page colour below. It draws the eye once, so use it where setup is the first thing to do."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_r: 0px; --_mr: 0px; --_bh: 12px;", rules=[
        ".{c} { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__title, .{c}__status { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; text-transform: uppercase; }",
        ".{c}__bar { border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--bg, #fff); box-shadow: none; }",
        ".{c}__step { border-top: 2px solid var(--fg, #111318); } .{c}__mark { border: 2px solid var(--fg, #111318); }",
        ".{c}[data-ug-ready] .{c}__toggle:hover { background: transparent; box-shadow: inset 0 0 0 2px var(--fg, #111318); }",
        ".{c}__toggle, .{c}__action { border-radius: 0; }",
        ".{c}__skip, .{c}__fold, .{c}__dismiss, .{c}__restore { border: 2px solid var(--fg, #111318); border-radius: 0; }"],
     note="Hard frames, a hard shadow and a framed bar on a warm fill that follows the page's theme, with monospace capitals. For internal tools with a personality."),
]
FAMILIES = ["Card", "Minimal", "Dense", "Boxed", "Filled", "Playful"]


def look_css(L):
    c = f"onb-{L['id']}"
    quiet = f".{c}__skip, .{c}__fold, .{c}__dismiss, .{c}__restore"
    done = f'.{c}__step[data-state="done"]'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_r: 16px; --_pad: 20px; --_gap: 0px; --_ms: 20px; --_mr: 50%; --_bh: 6px; --_th: 44px; --_tp: 11px; --_ok: var(--success, #067647); --_ring: var(--accent, #2f62e8); {L['vars']} "
        f"position: relative; box-sizing: border-box; display: grid; gap: calc(16px * var(--_k)); width: 340px; max-width: 100%; padding: calc(var(--_pad) * var(--_k)) var(--_pad); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; }}",
        f".{c}__title {{ flex: 1 1 8em; min-width: 0; margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        # progress: the count in words first, the bar repeats it and is hidden from screen readers
        f".{c}__progress {{ display: grid; gap: 8px; }} .{c}__count {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; font-variant-numeric: tabular-nums; }}",
        f".{c}__bar {{ box-sizing: border-box; height: var(--_bh); overflow: hidden; border-radius: 999px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }}",
        f".{c}__fill {{ display: block; width: calc(var(--_p, 0) * 1%); height: 100%; background: var(--_ok); transition: width .25s; }}",
        f".{c}__body {{ display: grid; gap: calc(12px * var(--_k)); }}",
        # the steps: an ordered list; eight or more scroll inside the list, so the card keeps its height
        f".{c}__steps {{ position: relative; display: grid; gap: var(--_gap); margin: 0 -8px; padding: 0; list-style: none; }}",
        f".{c}__steps:has(> :nth-child(8)) {{ max-height: 336px; overflow-y: auto; }}",
        f".{c}__toggle {{ display: flex; align-items: flex-start; gap: 10px; box-sizing: border-box; width: 100%; min-height: calc(var(--_th) * var(--_k)); margin: 0; padding: calc(var(--_tp) * var(--_k)) 8px; border: 0; border-radius: 8px; background: transparent; color: inherit; font: inherit; text-align: start; }}",
        f".{c}[data-ug-ready] .{c}__toggle {{ cursor: pointer; }}",
        f".{c}[data-ug-ready] .{c}__toggle:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}[data-ug-ready] .{c}__toggle:active {{ background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }}",
        f".{c}__toggle:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f'.{c}__toggle[aria-disabled="true"] {{ cursor: not-allowed; }} .{c}__toggle[aria-disabled="true"] .{c}__name {{ color: var(--muted, #666e7b); }}',
        f'.{c}[data-ug-ready] .{c}__toggle::after {{ content: ""; flex: none; box-sizing: border-box; width: 8px; height: 8px; margin: 4px 3px 0; border: solid currentColor; border-width: 0 1.5px 1.5px 0; rotate: 45deg; transition: rotate .15s; }}',
        f'.{c}[data-ug-ready] .{c}__toggle[aria-expanded="true"]::after {{ margin-top: 8px; rotate: -135deg; }} .{c}[data-ug-ready] .{c}__toggle[aria-disabled="true"]::after {{ visibility: hidden; }}',
        # the mark: an empty ring to do, a filled tick when done, a dash when skipped, a padlock when locked; the status says it in words
        f".{c}__mark {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: var(--_ms); height: var(--_ms); margin-top: calc(10px - var(--_ms) / 2); border: 1.5px solid var(--muted, #666e7b); border-radius: var(--_mr); color: var(--muted, #666e7b); }}",
        f"{done} .{c}__mark, .{c}__complete .{c}__mark {{ border-color: var(--_ok); background: var(--_ok); }}",
        f'{done} .{c}__mark::after, .{c}__complete .{c}__mark::after {{ content: ""; box-sizing: border-box; width: 9px; height: 5px; margin-top: -2px; border: solid var(--bg, #fff); border-width: 0 0 2px 2px; rotate: -45deg; }}',
        f'.{c}__step[data-state="skipped"] .{c}__mark::after {{ content: ""; width: 8px; height: 2px; background: currentColor; }}',
        f'.{c}__mark svg {{ display: none; }} .{c}__step[data-state="locked"] .{c}__mark {{ border-color: transparent; }} .{c}__step[data-state="locked"] .{c}__mark svg {{ display: block; }}',
        f".{c}__label {{ flex: 1; min-width: 0; overflow-wrap: anywhere; }} .{c}__name {{ font-weight: 500; }}",
        f'.{c}__toggle[aria-expanded="true"] .{c}__name {{ font-weight: 600; }} {done} .{c}__name {{ color: var(--muted, #666e7b); }}',
        f".{c}__tag {{ display: inline-block; margin-inline-start: 4px; padding: 0 6px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; color: var(--muted, #666e7b); font-size: 11px; font-weight: 500; line-height: 16px; vertical-align: 1px; }}",
        f".{c}__why {{ display: block; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__status {{ flex: none; color: var(--muted, #666e7b); font-size: 12px; white-space: nowrap; }} {done} .{c}__status {{ padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--_ok) 12%, transparent); color: color-mix(in srgb, var(--_ok) 85%, var(--fg, #111318)); font-weight: 600; line-height: 20px; }}",
        # the open step: one sentence and its action; a finished step keeps the sentence and drops the action
        f".{c}__panel {{ display: grid; gap: calc(10px * var(--_k)); padding: 0 8px calc(14px * var(--_k)); padding-inline-start: 38px; }}",
        f".{c}__panel[hidden], .{c}__body[hidden], .{c}__steps[hidden], .{c}__head[hidden], .{c}__progress[hidden], .{c}__fold[hidden], .{c}__skip[hidden], .{c}__foot[hidden], .{c}__complete[hidden], .{c}__gone[hidden], .{c}__why[hidden] {{ display: none; }}",
        f'.{c}__step[data-state="locked"] .{c}__panel, {done} .{c}__acts {{ display: none; }}',
        f".{c}__text, .{c}__loading {{ margin: 0; font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__acts, .{c}__complete, .{c}__gone, .{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin: 0; }}",
        f".{c}__action {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 6px 14px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 13px; font-weight: 600; line-height: 18px; text-decoration: none; }}",
        f".{c}__action:hover {{ background: var(--fg-hover, #2a2d36); }}",
        f".{c}__action:active, .{c}__skip:active, .{c}__fold:active, .{c}__dismiss:active, .{c}__restore:active {{ translate: 0 1px; }}",
        f".{c}__action:focus-visible, .{c}__next:focus-visible, .{c}__skip:focus-visible, .{c}__dismiss:focus-visible, .{c}__restore:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__fold:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        # the quiet buttons: Skip step, Hide steps, Dismiss, Show checklist
        f"{quiet} {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(32px * var(--_k)); margin: 0; padding: 4px 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 18px; cursor: pointer; }}",
        f".{c}__skip:hover, .{c}__fold:hover, .{c}__dismiss:hover, .{c}__restore:hover {{ border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}",
        f".{c}__where {{ flex: 1 1 12em; min-width: 0; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__complete-text {{ font-weight: 600; }} .{c}__next {{ display: inline-flex; align-items: center; min-height: 24px; color: var(--fg, #111318); font-weight: 600; text-underline-offset: 3px; }}",
        # loading: a sentence and three still bars; no shimmer
        f".{c}__skel {{ display: grid; gap: 10px; }} .{c}__bone {{ height: 14px; border-radius: 4px; background: var(--line, #e5e7eb); }} .{c}__bone:nth-child(2) {{ width: 70%; }}",
        f".{c}__live {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ .{c}__toggle, .{c}__action, .{c}__next, {quiet} {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__fill, .{c}[data-ug-ready] .{c}__toggle::after {{ transition: none; }} .{c}__action:active, .{c}__skip:active, .{c}__fold:active, .{c}__dismiss:active, .{c}__restore:active {{ translate: none; }} }}",
        # forced colours: the bar and the done marks are solid system colours; a locked step is GrayText with its reason in CanvasText
        f"@media (forced-colors: active) {{ .{c}__bar {{ border: 1px solid CanvasText; background: Canvas; box-shadow: none; }} .{c}__fill {{ forced-color-adjust: none; background: Highlight; }} "
        f"{done} .{c}__mark, .{c}__complete .{c}__mark {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; }} {done} .{c}__mark::after, .{c}__complete .{c}__mark::after {{ border-color: HighlightText; }} "
        f'.{c}__toggle[aria-disabled="true"] .{c}__name {{ color: GrayText; }} .{c}__action {{ border: 1px solid LinkText; }} .{c}__tag, .{c}__bone {{ border: 1px solid CanvasText; }} '
        f".{c}__toggle:focus-visible, .{c}__action:focus-visible, .{c}__next:focus-visible, .{c}__skip:focus-visible, .{c}__fold:focus-visible, .{c}__dismiss:focus-visible, .{c}__restore:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# a step: its key, its name, one sentence, the label of its action and where the action goes
STEPS = [
    ["workspace", "Name your workspace", "Give it the name your team will recognise.", "Open workspace settings", "/settings/workspace"],
    ["email", "Verify your email", "We sent a link to your address. Open it to confirm it's you.", "Resend the email", "/account/verify"],
    ["team", "Invite your team", "Add the people you work with, so you can assign and share work.", "Invite teammates", "/settings/team"],
    ["tool", "Connect a tool", "Link your calendar or chat, so updates arrive where you already work.", "Choose a tool", "/settings/integrations"],
    ["data", "Import your data", "Bring in a spreadsheet or a CSV file to start with real records.", "Import a file", "/import"],
]
MORE = [
    ["hours", "Set your working hours", "Tell teammates when you can be reached.", "Set hours", "/settings/hours"],
    ["alerts", "Choose your notifications", "Pick what reaches you by email and what stays in the app.", "Choose notifications", "/settings/notifications"],
    ["project", "Create your first project", "Start with one piece of work your team is doing this week.", "New project", "/projects/new"],
]
BASE = dict(
    title="Set up your workspace", steps=STEPS,
    done_ids=["workspace", "email"], skipped_ids=[], optional_ids=["team"], locked_id="", requires="tool", why="Connect a tool first.", open_id="",
    count_text="{n} of {total} done", count_skipped="{n} of {total} done, {k} skipped",
    words=dict(done="Done", todo="To do", locked="Locked", skipped="Skipped"),
    tag="Optional", skip="Skip step", hide="Hide steps", show="Show steps", dismiss="Dismiss",
    where="You can reopen this checklist from Help, under Setup guide.",
    complete_text="Setup is complete.", next_label="Go to your dashboard", next_href="/dashboard",
    gone_text="Checklist hidden. Reopen it any time from Help, under Setup guide.", restore="Show checklist",
    loading_text="Loading your setup steps…",
    say_done="{step}: done. {count}.", say_skipped="{step}: skipped. {count}.", say_complete="{step}: done. All steps are done.",
    say_locked="{step} is locked. {why}",
    state="", demo=False, show_optional=True, show_fold=True, show_dismiss=True,
)


def esc(s):
    return _h.escape(str(s))


def tally(m):
    """(state of each step, done, total, skipped). A skipped step leaves the total; a step is locked only while the
    step it needs is unfinished."""
    states = []
    for s in m["steps"]:
        sid = s[0]
        states.append("done" if sid in m["done_ids"] else "skipped" if sid in m["skipped_ids"]
                      else "locked" if sid == m["locked_id"] and m["requires"] not in m["done_ids"] else "todo")
    k = states.count("skipped")
    return states, states.count("done"), len(states) - k, k


def render(look, m, uid="setup"):
    """HTML for one look in one state. m is BASE updated with the content, the progress control, the state and the parts."""
    m = {**BASE, **m}
    c = f"onb-{look['id']}"
    states, n, total, k = tally(m)
    loading = m.get("state") == "loading"
    complete = not loading and total > 0 and n == total
    state = "loading" if loading else "complete" if complete else (m.get("state") or "")
    optional = m["optional_ids"] if m.get("show_optional") else []
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append(f'aria-labelledby="{uid}-title"')
    if not m.get("nojs"):
        attrs.append('data-ug="onboarding"')
    if m.get("demo"):
        attrs.append("data-onb-demo")
    if state:
        attrs.append(f'data-state="{state}"')
    out = [f'<section {" ".join(attrs)}>',
           f'  <div class="{c}__head">',
           f'    <h3 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h3>']
    if m.get("show_fold") and not loading:
        out.append(f'    <button class="{c}__fold" type="button" aria-controls="{uid}-body" data-hide="{esc(m["hide"])}" data-show="{esc(m["show"])}" hidden>'
                   f'{esc(m["show"] if state == "collapsed" else m["hide"])}</button>')
    out.append("  </div>")
    if loading:
        out += [f'  <div class="{c}__body" id="{uid}-body" aria-busy="true">',
                f'    <p class="{c}__loading">{esc(m["loading_text"])}</p>',
                f'    <div class="{c}__skel" aria-hidden="true">' + f'<span class="{c}__bone"></span>' * 3 + "</div>",
                "  </div>"]
    else:
        count = (m["count_skipped"] if k else m["count_text"]).replace("{n}", str(n)).replace("{total}", str(total)).replace("{k}", str(k))
        pct = (200 * n + total) // (2 * total) if total else 0
        w = m["words"]
        out += [f'  <div class="{c}__progress">',
                f'    <p class="{c}__count" data-text="{esc(m["count_text"])}" data-skipped-text="{esc(m["count_skipped"])}">{esc(count)}</p>',
                f'    <div class="{c}__bar" aria-hidden="true" style="--_p: {pct}"><span class="{c}__fill"></span></div>',
                "  </div>",
                f'  <div class="{c}__body" id="{uid}-body">',
                f'    <ol class="{c}__steps" data-done="{esc(w["done"])}" data-todo="{esc(w["todo"])}" data-locked="{esc(w["locked"])}" data-skipped="{esc(w["skipped"])}"'
                + (" hidden" if complete else "") + ">"]
        for i, (s, st) in enumerate(zip(m["steps"], states)):
            sid, name, text, label, href = s
            opt = sid in optional
            a = [f'class="{c}__step"', f'data-step="{esc(sid)}"', f'data-state="{st}"']
            if opt:
                a.append("data-optional")
            if sid == m["locked_id"]:
                a.append(f'data-requires="{esc(m["requires"])}"')
            if sid == m["open_id"]:
                a.append("data-open")
            tag = f' <span class="{c}__tag">{esc(m["tag"])}</span>' if opt else ""
            why = f' <span class="{c}__why"{"" if st == "locked" else " hidden"}>{esc(m["why"])}</span>' if sid == m["locked_id"] and m["why"] else ""
            skip = f'<button class="{c}__skip" type="button" hidden>{esc(m["skip"])}</button>' if opt else ""
            out += [f'      <li {" ".join(a)}>',
                    f'        <p class="{c}__toggle"><span class="{c}__mark" aria-hidden="true">{LOCK if sid == m["locked_id"] else ""}</span>'
                    f' <span class="{c}__label"><span class="{c}__name">{esc(name)}</span>{tag}{why}</span> <span class="{c}__status">{esc(w[st])}</span></p>',
                    f'        <div class="{c}__panel" id="{uid}-p{i + 1}">',
                    f'          <p class="{c}__text">{esc(text)}</p>',
                    f'          <div class="{c}__acts"><a class="{c}__action" href="{esc(href)}">{esc(label)}</a>{skip}</div>',
                    "        </div>",
                    "      </li>"]
        out.append("    </ol>")
        out.append(f'    <p class="{c}__complete"{"" if complete else " hidden"}><span class="{c}__mark" aria-hidden="true"></span>'
                   f'<span class="{c}__complete-text">{esc(m["complete_text"])}</span> <a class="{c}__next" href="{esc(m["next_href"])}">{esc(m["next_label"])}</a></p>')
        if m.get("show_dismiss"):
            out.append(f'    <div class="{c}__foot" hidden><button class="{c}__dismiss" type="button" aria-describedby="{uid}-where">{esc(m["dismiss"])}</button>'
                       f'<p class="{c}__where" id="{uid}-where">{esc(m["where"])}</p></div>')
        out.append("  </div>")
        if m.get("show_dismiss"):
            out.append(f'  <p class="{c}__gone" hidden><span class="{c}__gone-text">{esc(m["gone_text"])}</span> '
                       f'<button class="{c}__restore" type="button">{esc(m["restore"])}</button></p>')
    out.append(f'  <p class="{c}__live" role="status" data-done="{esc(m["say_done"])}" data-skipped="{esc(m["say_skipped"])}" '
               f'data-complete="{esc(m["say_complete"])}" data-locked="{esc(m["say_locked"])}"></p>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The checklist is a region named by its title, every step has a name and a status in words, every action is a
    link with text and every button has text of its own."""
    m = _re.search(r'<section [^>]*aria-labelledby="([^"]+)"', html)
    if not m or not _re.search(r'id="' + _re.escape(m.group(1)) + r'">[^<\s]', html):
        return False
    steps = html.count('__step"')
    if steps != len(_re.findall(r'__name">[^<\s]', html)) or steps != len(_re.findall(r'__status">[^<\s]', html)):
        return False
    if not all(_re.search(r">[^<\s][^<]*</a>$", a) for a in _re.findall(r"<a [^>]*>.*?</a>", html, flags=_re.S)):
        return False
    return all(_re.search(r">[^<\s][^<]*</button>$", b) for b in _re.findall(r"<button [^>]*>.*?</button>", html, flags=_re.S))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", "[data-ug-ready]", 'data-state="done"', 'data-state="locked"', 'data-state="skipped"', 'aria-expanded="true"',
                'aria-disabled="true"', "__complete", "__gone", "__bone", ":hover", ":active", "focus-visible", "pointer: coarse",
                "prefers-reduced-motion", "forced-colors", "forced-color-adjust: none")

# ------------------------------------------------------------------ the Inspector
_D = dict(demo=True)
ALL = [s[0] for s in STEPS]
STATES = [
    dict(id="default", name="Default", m=_D),
    dict(id="hover", name="Hover", m=_D, force="hover"),
    dict(id="focus", name="Focus", m=_D, force="focus"),
    dict(id="pressed", name="Pressed", m=_D, force="active"),
    dict(id="done", name="Done step", m=dict(demo=True, done_ids=["workspace", "email"], open_id="email")),
    dict(id="locked", name="Locked", m=dict(demo=True, locked_id="data")),
    dict(id="collapsed", name="Collapsed", m=dict(demo=True, state="collapsed")),
    dict(id="complete", name="Complete", m=dict(demo=True, done_ids=ALL)),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "locked", "collapsed", "complete")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Get the Northwind workspace ready before your team's planning week starts",
        steps=[
            ["workspace", "Name your workspace and choose the web address your team will use to sign in", "Give it the name your team will recognise. You can change the name later, but not the address.", "Open workspace settings", "/settings/workspace"],
            ["email", "Verify the email address you signed up with", "We sent a link to your address. Open it on this device to confirm it's you.", "Resend the verification email", "/account/verify"],
            ["team", "Invite the people you work with every week", "Add teammates by email or share an invite link, so you can assign and share work from the first day.", "Invite teammates by email", "/settings/team"],
            ["tool", "Connect the calendar or chat tool your team already uses", "Link your calendar or chat, so updates arrive where you already work and nobody has to check another inbox.", "Choose a tool to connect", "/settings/integrations"],
            ["data", "Import your existing records from a spreadsheet", "Bring in a spreadsheet or a CSV file of up to 10,000 rows to start with real records.", "Import a spreadsheet or CSV file", "/import"],
        ],
        why="Connect a calendar or chat tool first: the import matches people by their accounts there.",
        where="You can reopen this checklist at any time from the Help menu, under Setup guide.",
        complete_text="Setup is complete: all five steps are done.", next_label="Go to your team's dashboard")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", title="Arbeitsbereich einrichten",
        steps=[
            ["workspace", "Arbeitsbereich benennen", "Geben Sie ihm den Namen, den Ihr Team wiedererkennt.", "Einstellungen öffnen", "/settings/workspace"],
            ["email", "E-Mail-Adresse bestätigen", "Wir haben Ihnen einen Link geschickt. Öffnen Sie ihn, um Ihre Adresse zu bestätigen.", "E-Mail erneut senden", "/account/verify"],
            ["team", "Team einladen", "Fügen Sie die Personen hinzu, mit denen Sie arbeiten, um Aufgaben zuzuweisen und zu teilen.", "Teammitglieder einladen", "/settings/team"],
            ["tool", "Ein Tool verbinden", "Verknüpfen Sie Kalender oder Chat, damit Neuigkeiten dort ankommen, wo Sie ohnehin arbeiten.", "Tool auswählen", "/settings/integrations"],
            ["data", "Daten importieren", "Laden Sie eine Tabelle oder eine CSV-Datei hoch, um mit echten Datensätzen zu starten.", "Datei importieren", "/import"],
        ],
        why="Verbinden Sie zuerst ein Tool.",
        count_text="{n} von {total} erledigt", count_skipped="{n} von {total} erledigt, {k} übersprungen",
        words=dict(done="Erledigt", todo="Offen", locked="Gesperrt", skipped="Übersprungen"),
        tag="Optional", skip="Schritt überspringen", hide="Schritte ausblenden", show="Schritte anzeigen", dismiss="Ausblenden",
        where="Sie finden diese Checkliste jederzeit in der Hilfe unter „Einrichtung“.",
        complete_text="Die Einrichtung ist abgeschlossen.", next_label="Zum Dashboard",
        gone_text="Checkliste ausgeblendet. Sie finden sie jederzeit in der Hilfe unter „Einrichtung“.", restore="Checkliste anzeigen",
        loading_text="Einrichtungsschritte werden geladen…",
        say_done="{step}: erledigt. {count}.", say_skipped="{step}: übersprungen. {count}.",
        say_complete="{step}: erledigt. Alle Schritte sind erledigt.", say_locked="{step} ist gesperrt. {why}")),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", title="إعداد مساحة العمل",
        steps=[
            ["workspace", "تسمية مساحة العمل", "اختر الاسم الذي يعرفه فريقك.", "فتح إعدادات المساحة", "/settings/workspace"],
            ["email", "تأكيد البريد الإلكتروني", "أرسلنا رابطًا إلى بريدك. افتحه لتأكيد عنوانك.", "إعادة إرسال البريد", "/account/verify"],
            ["team", "دعوة فريقك", "أضف من تعمل معهم لتتمكن من إسناد العمل ومشاركته.", "دعوة الزملاء", "/settings/team"],
            ["tool", "ربط أداة", "اربط التقويم أو المحادثة لتصلك التحديثات حيث تعمل.", "اختيار أداة", "/settings/integrations"],
            ["data", "استيراد بياناتك", "أحضر جدول بيانات أو ملف CSV لتبدأ بسجلات حقيقية.", "استيراد ملف", "/import"],
        ],
        why="اربط أداة أولًا.",
        count_text="{n} من {total} مكتملة", count_skipped="{n} من {total} مكتملة، {k} تم تخطيها",
        words=dict(done="مكتملة", todo="لم تبدأ", locked="مقفلة", skipped="تم تخطيها"),
        tag="اختيارية", skip="تخطي الخطوة", hide="إخفاء الخطوات", show="إظهار الخطوات", dismiss="إخفاء القائمة",
        where="يمكنك فتح هذه القائمة من جديد من المساعدة، ضمن دليل الإعداد.",
        complete_text="اكتمل الإعداد.", next_label="الانتقال إلى لوحة المعلومات",
        gone_text="أُخفيت القائمة. يمكنك فتحها في أي وقت من المساعدة، ضمن دليل الإعداد.", restore="إظهار القائمة",
        loading_text="جارٍ تحميل خطوات الإعداد…",
        say_done="{step}: مكتملة. {count}.", say_skipped="{step}: تم تخطيها. {count}.",
        say_complete="{step}: مكتملة. اكتملت كل الخطوات.", say_locked="{step} مقفلة. {why}")),
]

CONTROLS = [
    dict(id="progress", name="Progress", default="two", options=[
        dict(id="none", name="Not started (0 of 5)", m=dict(done_ids=[])),
        dict(id="two", name="2 of 5 done", m={}),
        dict(id="four", name="4 of 5 done", m=dict(done_ids=["workspace", "email", "team", "tool"]))]),
]

PARTS = [
    dict(id="optional", name="Optional step", on=True, m=dict(show_optional=True), off=dict(show_optional=False)),
    dict(id="fold", name="Hide steps button", on=True, js=True, m=dict(show_fold=True), off=dict(show_fold=False)),
    dict(id="dismiss", name="Dismiss", on=True, js=True, m=dict(show_dismiss=True), off=dict(show_dismiss=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title, progress and steps", "the list works without the script")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(demo=True)
ANATOMY_BOX = "__steps"
ANATOMY_SIDES = {"__title": "left", "__fold": "right", "__count": "left", "__bar": "right", "__toggle": "left", "__mark": "left", "__status": "right",
                 "__panel": "left", "__action": "left", "__skip": "right", "__foot": "left"}
ANATOMY_PICK = {"__toggle": 3, "__mark": 0, "__status": 0, "__panel": 2, "__action": 2, "__skip": 0}
INLINE = True  # the checklist sizes to its content: centre it on the canvas
FORCE_FIRST = ("__step", "__toggle", ":nth-child(4)")   # hover, focus and pressed show on a closed step's button
JS = dict(file="onboarding.js", parts=["*"], required=True,
          note="data-onb-demo lets this demo finish a step when its action is pressed and works on this gallery only: delete it and mark steps done from your product. The step buttons, Hide steps, Skip step, Dismiss and the announcements need",
          facts="turns each step into a disclosure button, shows one step at a time, takes finished steps from your product, keeps the count and the bar in step, opens the next unfinished step and says each change once")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the progress control, then state, then the parts switched on.
    The page's render-onboarding.js composes the same way; tools/check.py compares the two."""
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
    """What render-onboarding.js needs to render exactly as render() does."""
    return dict(base=BASE, lock=LOCK,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
_MIX = dict(demo=True, skipped_ids=["team"], locked_id="data")
EDGES = [
    dict(id="progress-text", title="Progress in words first", why="A bar on its own can't be read by a screen reader, can't be quoted, and says nothing exact: is that a third or two fifths?",
         rule="The count is a sentence in the page (“2 of 5 done”) and the bar repeats it, hidden from screen readers. It counts finished steps only: nothing starts filled in to look further along, and a new account that has done nothing reads “0 of 5 done” over an empty bar.",
         ms=[_D, dict(demo=True, done_ids=[])]),
    dict(id="announce", title="Announced once per step", why="When a step is finished somewhere else in the product the list changes silently, and a live region that re-reads the whole list is worse than none.",
         rule="One polite role=\"status\" line says what changed and where things stand, once: “Invite your team: done. 3 of 5 done.” The last step says “All steps are done.” The sentences are in the markup (data-done, data-skipped, data-complete, data-locked), so they follow the page's language.",
         ms=[_D]),
    dict(id="not-colour", title="Never colour alone", why="A green ring beside a grey one is the same ring to many people, and in some themes the two are nearly the same shade.",
         rule="Every step carries its status in words (Done, To do, Skipped, Locked) and a mark with its own shape: a filled tick, an empty ring, a dash, a padlock. Finished steps also step back to the secondary text colour, which still reaches 4.5:1.",
         ms=[_MIX]),
    dict(id="locked-step", title="A locked step says why", why="A greyed-out row with no reason reads as broken, and a disabled button is skipped by the keyboard, so people who tab never learn it exists.",
         rule="The reason is text in the row (“Connect a tool first.”). The step's button stays focusable with aria-disabled=\"true\"; pressing it opens nothing and says the reason in the status line. It names the step it needs in data-requires, and unlocks by itself when that step is done.",
         ms=[dict(demo=True, locked_id="data")]),
    dict(id="skip", title="Skip, without a penalty", why="A list that can't be finished without a step you don't need never goes away, and people stop trusting the count.",
         rule="An optional step has a Skip step button beside its action. A skipped step is marked Skipped with a dash, leaves the total (“2 of 4 done, 1 skipped”) and can still be opened and done later, which puts it back in the count. Nothing nags about it.",
         ms=[dict(demo=True, skipped_ids=["team"])]),
    dict(id="dismiss", title="Dismiss, and where it went", why="A checklist that can't be closed is a banner ad; one that vanishes with no way back punishes a stray click.",
         rule="Dismiss sits under the list with a line saying where to find the checklist again. Pressing it fires a cancelable onboardingdismiss event, leaves one line with a Show checklist button to undo it, moves focus there and says where the checklist lives. Remember the choice on your server.",
         ms=[_D, dict(demo=True, state="dismissed")]),
    dict(id="optional-step", title="Optional is said up front", why="People plan around what is required. Finding out that a step was optional only after doing it wastes their time; hiding that it is optional pushes them into it.",
         rule="An optional step carries an Optional tag next to its name before it is opened, in the button's own text, so it is read with the name. Required steps carry nothing: don't mark both.",
         ms=[_D, dict(demo=True, show_optional=False)]),
    dict(id="long-title", title="Long titles and step names", why="Real step names run long (“Connect the calendar or chat tool your team already uses”), and a truncated step can't be told from its neighbour.",
         rule="The title, step names, reasons and sentences wrap; nothing is cut off with an ellipsis. The mark and the status stay on the first line, the status keeps its width, and Hide steps moves under the title when there is no room beside it.",
         ms=[dict(CONTENT[0]["m"], demo=True)]),
    dict(id="many-steps", title="Eight steps or more", why="A long list pushes the rest of the page down, and twelve open-ended chores at once is the fastest way to have none of them done.",
         rule="Keep it to five or so. From eight steps the list scrolls inside the card (336px) instead of growing: the title, the count and Dismiss stay in view, the step buttons scroll with the keyboard, and a newly opened step is scrolled into the list's view, never the page's. Past ten, split setup into stages instead.",
         ms=[dict(demo=True, steps=STEPS + MORE, done_ids=["workspace", "email", "team"], optional_ids=["team", "hours"])]),
    dict(id="resume", title="Coming back later", why="Setup takes days, on more than one device. Progress kept only in this browser is lost on the next one, and progress the server doesn't know about is a guess.",
         rule="The markup is the state: render each step with the data-state your server knows, and the script reads it. Nothing is written to localStorage or cookies, so a reload never invents or loses progress. On return the first unfinished step opens; add data-open to a step to open that one instead.",
         ms=[dict(demo=True, done_ids=["workspace", "email", "team"])]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, rows that look like buttons and do nothing leave people with no way to the task.",
         rule="The markup is an ordered list: each step's name, its status in words, a sentence and its action as a plain link, all open. Hide steps, Skip step and Dismiss ship with the hidden attribute and only appear once onboarding.js is running; a locked step shows its reason and no link.",
         ms=[dict(nojs=True)]),
    dict(id="translation", title="30% longer when translated", why="German step names and buttons run longer, and a script that writes English statuses into the page breaks the translation.",
         rule="Names wrap, buttons grow with their words and the actions wrap under each other. Every word the script writes comes from the markup: the status words on the list, the count sentences on the count, the button labels in data-hide and data-show, the announcements on the status line.",
         ms=[dict(_DE, demo=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the marks belong on the right and the bar fills from the right; anything placed with left and right ends up backwards.",
         rule="Logical properties put the mark at the start of each row and the status and the arrow at its end, the bar fills from the start side, and the panel's indent follows. Digits in the count follow the page's own formatting.",
         ms=[dict(_AR, demo=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop the bar's fill and the tick's background, so every step and the whole bar would look empty.",
         rule="The bar keeps a CanvasText frame and a Highlight fill, a done mark is Highlight with a HighlightText tick, a locked step's name is GrayText with its reason in full contrast, and focus rings use Highlight. Status is always in words.",
         ms=[_MIX]),
    dict(id="reduced-motion", title="Reduced motion", why="A bar that sweeps and panels that slide every time a step is finished are motion nobody asked for.",
         rule="There is no confetti and nothing celebrates. The bar's fill and the arrow change over a quarter of a second; under prefers-reduced-motion they change at once and buttons don't shift when pressed.",
         ms=[_D]),
]

SPEC = dict(
    use=["The first days in a product: three to seven setup tasks that each make the product more useful, in any order.",
         "Completing something over several visits: a profile, a workspace, an integration that needs a few pieces."],
    avoid=[("Steps that must be done in order, one screen each", "a stepper or a wizard (Steppers)"),
           ("Pointing at controls on the page to explain them", "a guided tour (Coachmarks)"),
           ("Things the person ticks off for themselves", "a checkbox list (Checkboxes)"),
           ("Usage against a limit, or the progress of one running task", "a usage meter (Meters) or a progress bar (Loaders)"),
           ("One next thing to do on an empty page", "an empty state with one action (Empty states)")],
    anatomy=[("Title", "__title", "Required", "Names the checklist and labels its region. Say what gets set up, not “Welcome!”."),
             ("Hide steps", "__fold", "Optional", "Collapses the list to the title and the progress, and back. Shipped hidden; the script shows it."),
             ("Count", "__count", "Required", "Progress in words: “2 of 5 done”. Finished steps only."),
             ("Bar", "__bar", "Required", "The same progress as a bar, hidden from screen readers because the count says it."),
             ("Step", "__toggle", "Required", "A step's name and status. The script makes it a disclosure button; one is open at a time."),
             ("Mark", "__mark", "Required", "A ring, a tick, a dash or a padlock: the status as a shape, beside the status in words."),
             ("Status", "__status", "Required", "Done, To do, Skipped or Locked, in text."),
             ("Panel", "__panel", "Required", "One sentence on why the step is worth doing, and its action."),
             ("Action", "__action", "Required", "A link to where the task is done. Doing the task finishes the step; the link alone doesn't."),
             ("Skip step", "__skip", "Optional", "On optional steps only. A skipped step leaves the total and can be done later."),
             ("Dismiss", "__foot", "Optional", "Closes the checklist, beside a line saying where to find it again.")],
    keys=[("Tab", "Hide steps, each step's button in order, the open step's action and Skip step, then Dismiss. A locked step is still a stop."),
          ("Enter or Space", "On a step: opens it and closes the one that was open; again closes it. On a locked step: nothing opens and the reason is announced."),
          ("Enter", "On an action: follows the link to where the task is done."),
          ("Enter or Space on Skip step", "Marks the step skipped, opens the next unfinished step and moves focus to its button."),
          ("Enter or Space on Dismiss", "Hides the checklist and moves focus to Show checklist, which brings it back.")],
    sr=[("The region", "“Set up your workspace, region.” Then “2 of 5 done”."),
        ("A step", "“Invite your team, Optional, To do, button, collapsed.” Open: “expanded”."),
        ("A locked step", "“Import your data, Connect a tool first. Locked, button, dimmed.” Pressed: “Import your data is locked. Connect a tool first.”"),
        ("A step is finished", "Politely, once: “Invite your team: done. 3 of 5 done.”"),
        ("The last step", "Politely, once: “Import your data: done. All steps are done.” The list is replaced by “Setup is complete.” and one link."),
        ("Dismiss", "“Dismiss, button. You can reopen this checklist from Help, under Setup guide.”")],
    responsive=[("Width", "340px by default and never wider than its container; names, sentences and buttons wrap. It reads at 240px."),
                ("Touch", "Step rows are 44px tall (36px in Compact rows, 44px where the pointer is coarse); the action is 36px and the quiet buttons 32px, all 44px on touch screens."),
                ("Many steps", "From eight steps the list scrolls inside the card instead of growing."),
                ("Zoom 200%", "Everything is in the flow: the status drops under nothing, the name wraps beside it."),
                ("High contrast", "The bar and done marks use Highlight; state is always in words.")],
    dos=[(dict(title="You're almost there!", done_ids=["workspace", "email", "team", "tool"]), "Don't start part-filled or cheer people on to make the list feel nearly done.",
          dict(done_ids=["workspace"]), "Do count only what is truly finished, and name what gets set up."),
         (dict(locked_id="data", why=""), "Don't lock a step and leave people to guess what is missing.",
          dict(locked_id="data"), "Do say what unlocks it, in the row."),
         (dict(show_optional=False), "Don't make every step compulsory to finish the list.",
          dict(), "Do mark optional steps and let them be skipped."),
         (dict(show_fold=False, show_dismiss=False), "Don't pin a checklist to the page with no way to put it away.",
          dict(), "Do offer Hide steps and Dismiss, and say where the checklist goes.")],
)
