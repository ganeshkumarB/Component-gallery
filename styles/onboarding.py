"""Onboarding checklists, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_onboarding_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
onboarding.js turns each step into a disclosure button, shows one step at a time, takes finished steps from the
product (data-state="done" on a step, or UGOnboarding.done), keeps the count and the bar in step and says each change
once. Without it the markup is an ordered list of steps with their status in words and each action as a link.

The copied code of a look carries no demo attribute. What the gallery draws (show) adds data-onb-demo, which lets a
demo finish a step when its action is pressed and which onboarding.js honours on the gallery's own pages only; the
patterns carry it in their code for the same reason, and it is ignored anywhere else."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_onboarding_model", _P(__file__).with_name("_onboarding_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="onboarding",
    name="Onboarding checklists",
    short="Onboarding",
    prefix="onb",
    blurb="Getting-started checklists: progress in words and as a bar, one step open at a time, steps finished by doing the task, with Skip, Hide and Dismiss.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "onboarding", "checklist", "setup"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), "demo": True}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_WORDS = 'data-done="Done" data-todo="To do" data-locked="Locked" data-skipped="Skipped"'
_SAY = ('data-done="{step}: done. {count}." data-skipped="{step}: skipped. {count}." data-complete="{step}: done. All steps are done." '
        'data-locked="{step} is locked. {why}"')
_STATUS = dict(done="Done", todo="To do", locked="Locked", skipped="Skipped")


def _step(c, uid, i, key, name, text, label, href, state="todo", optional=False, why="", requires=""):
    """One step of a pattern, in the model's anatomy: a plain row (onboarding.js makes it a button), then its panel."""
    attrs = f'data-step="{key}" data-state="{state}"' + (" data-optional" if optional else "") + (f' data-requires="{requires}"' if requires else "")
    tag = f' <span class="{c}__tag">Optional</span>' if optional else ""
    reason = f' <span class="{c}__why">{why}</span>' if why else ""
    skip = f'<button class="{c}__skip" type="button" hidden>Skip step</button>' if optional else ""
    return f"""      <li class="{c}__step" {attrs}>
        <p class="{c}__toggle"><span class="{c}__mark" aria-hidden="true">{MODEL.LOCK if why else ""}</span> <span class="{c}__label"><span class="{c}__name">{name}</span>{tag}{reason}</span> <span class="{c}__status">{_STATUS[state]}</span></p>
        <div class="{c}__panel" id="{uid}-p{i}">
          <p class="{c}__text">{text}</p>
          <div class="{c}__acts"><a class="{c}__action" href="{href}">{label}</a>{skip}</div>
        </div>
      </li>"""


def _steps(c, uid, items):
    return f'    <ol class="{c}__steps" {_WORDS}>\n' + "\n".join(_step(c, uid, i + 1, *x[:5], **(x[5] if len(x) > 5 else {})) for i, x in enumerate(items)) + "\n    </ol>"


def _progress(c, n, total, pad="  "):
    pct = (200 * n + total) // (2 * total)
    return (f'{pad}<div class="{c}__progress">\n{pad}  <p class="{c}__count" data-text="{{n}} of {{total}} done" data-skipped-text="{{n}} of {{total}} done, {{k}} skipped">{n} of {total} done</p>\n'
            f'{pad}  <div class="{c}__bar" aria-hidden="true" style="--_p: {pct}"><span class="{c}__fill"></span></div>\n{pad}</div>')


def _complete(c, text, label, href):
    return (f'    <p class="{c}__complete" hidden><span class="{c}__mark" aria-hidden="true"></span><span class="{c}__complete-text">{text}</span> '
            f'<a class="{c}__next" href="{href}">{label}</a></p>')


def _foot(c, uid, where):
    return (f'    <div class="{c}__foot" hidden><button class="{c}__dismiss" type="button" aria-describedby="{uid}-where">Dismiss</button>'
            f'<p class="{c}__where" id="{uid}-where">{where}</p></div>')


def _gone(c, text):
    return f'  <p class="{c}__gone" hidden><span class="{c}__gone-text">{text}</span> <button class="{c}__restore" type="button">Show checklist</button></p>'


def _live(c):
    return f'  <p class="{c}__live" role="status" {_SAY}></p>'


def _core(c, row=44, pad=11, ms=20, hover="var(--bg-2, #f4f5f7)"):
    """What every pattern shares with the looks: the step rows and their marks, the open panel, the action, the quiet
    buttons, the hidden parts and the status line. The pattern's own rules come before it."""
    quiet = f".{c}__skip, .{c}__fold, .{c}__dismiss, .{c}__restore"
    done = f'.{c}__step[data-state="done"]'
    return [
        f".{c}__count {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; font-variant-numeric: tabular-nums; }}",
        f".{c}__bar {{ box-sizing: border-box; height: 6px; overflow: hidden; border-radius: 999px; background: var(--bg, #ffffff); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }}",
        f".{c}__fill {{ display: block; width: calc(var(--_p, 0) * 1%); height: 100%; background: var(--success, #067647); transition: width .25s; }}",
        f".{c}__steps {{ position: relative; display: grid; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__toggle {{ display: flex; align-items: flex-start; gap: 10px; box-sizing: border-box; width: calc(100% + 16px); min-height: calc({row}px * var(--_k)); margin: 0 -8px; padding: calc({pad}px * var(--_k)) 8px; border: 0; border-radius: 6px; background: transparent; color: inherit; font: inherit; text-align: start; }}",
        f".{c}[data-ug-ready] .{c}__toggle {{ cursor: pointer; }}",
        f".{c}[data-ug-ready] .{c}__toggle:hover {{ background: {hover}; }}",
        f".{c}[data-ug-ready] .{c}__toggle:active {{ box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }}",
        f".{c}__toggle:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f'.{c}__toggle[aria-disabled="true"] {{ cursor: not-allowed; }} .{c}__toggle[aria-disabled="true"] .{c}__name {{ color: var(--muted, #666e7b); }}',
        f'.{c}[data-ug-ready] .{c}__toggle::after {{ content: ""; flex: none; box-sizing: border-box; width: 8px; height: 8px; margin: 4px 3px 0; border: solid currentColor; border-width: 0 1.5px 1.5px 0; rotate: 45deg; transition: rotate .15s; }}',
        f'.{c}[data-ug-ready] .{c}__toggle[aria-expanded="true"]::after {{ margin-top: 8px; rotate: -135deg; }} .{c}[data-ug-ready] .{c}__toggle[aria-disabled="true"]::after {{ visibility: hidden; }}',
        f".{c}__mark {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: {ms}px; height: {ms}px; margin-top: {(20 - ms) // 2}px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; color: var(--muted, #666e7b); }}",
        f"{done} .{c}__mark, .{c}__complete .{c}__mark {{ border-color: var(--success, #067647); background: var(--success, #067647); }}",
        f'{done} .{c}__mark::after, .{c}__complete .{c}__mark::after {{ content: ""; box-sizing: border-box; width: 9px; height: 5px; margin-top: -2px; border: solid var(--bg, #ffffff); border-width: 0 0 2px 2px; rotate: -45deg; }}',
        f'.{c}__step[data-state="skipped"] .{c}__mark::after {{ content: ""; width: 8px; height: 2px; background: currentColor; }}',
        f'.{c}__mark svg {{ display: none; }} .{c}__step[data-state="locked"] .{c}__mark {{ border-color: transparent; }} .{c}__step[data-state="locked"] .{c}__mark svg {{ display: block; }}',
        f".{c}__label {{ flex: 1; min-width: 0; overflow-wrap: anywhere; }} .{c}__name {{ font-weight: 500; }}",
        f'.{c}__toggle[aria-expanded="true"] .{c}__name {{ font-weight: 600; }} {done} .{c}__name {{ color: var(--muted, #666e7b); }}',
        f".{c}__tag {{ display: inline-block; margin-inline-start: 4px; padding: 0 6px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; color: var(--muted, #666e7b); font-size: 11px; font-weight: 500; line-height: 16px; vertical-align: 1px; }}",
        f".{c}__why {{ display: block; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__status {{ flex: none; color: var(--muted, #666e7b); font-size: 12px; white-space: nowrap; }} {done} .{c}__status {{ color: var(--success, #067647); font-weight: 600; }}",
        f".{c}__panel {{ display: grid; gap: calc(10px * var(--_k)); padding: 0 0 calc(14px * var(--_k)); padding-inline-start: {ms + 10}px; }}",
        f".{c}__panel[hidden], .{c}__body[hidden], .{c}__steps[hidden], .{c}__head[hidden], .{c}__progress[hidden], .{c}__fold[hidden], .{c}__skip[hidden], .{c}__foot[hidden], .{c}__complete[hidden], .{c}__gone[hidden], .{c}__why[hidden] {{ display: none; }}",
        f'.{c}__step[data-state="locked"] .{c}__panel, {done} .{c}__acts {{ display: none; }}',
        f".{c}__text {{ margin: 0; font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__acts, .{c}__complete, .{c}__gone, .{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin: 0; }}",
        f".{c}__action {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 6px 14px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 13px; font-weight: 600; line-height: 18px; text-decoration: none; }}",
        f".{c}__action:hover {{ background: var(--fg-hover, #2a2d36); }}",
        f".{c}__action:active, .{c}__skip:active, .{c}__fold:active, .{c}__dismiss:active, .{c}__restore:active {{ translate: 0 1px; }}",
        f".{c}__action:focus-visible, .{c}__next:focus-visible, .{c}__skip:focus-visible, .{c}__fold:focus-visible, .{c}__dismiss:focus-visible, .{c}__restore:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f"{quiet} {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: calc(32px * var(--_k)); margin: 0; padding: 4px 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 18px; cursor: pointer; }}",
        f".{c}__skip:hover, .{c}__fold:hover, .{c}__dismiss:hover, .{c}__restore:hover {{ border-color: var(--fg, #111318); background: {hover}; }}",
        f".{c}__where {{ flex: 1 1 12em; min-width: 0; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__complete-text {{ font-weight: 600; }} .{c}__next {{ display: inline-flex; align-items: center; min-height: 24px; color: var(--fg, #111318); font-weight: 600; text-underline-offset: 3px; }}",
        f".{c}__live {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f"@media (pointer: coarse) {{ .{c}__toggle, .{c}__action, .{c}__next, {quiet} {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__fill, .{c}[data-ug-ready] .{c}__toggle::after {{ transition: none; }} .{c}__action:active, .{c}__skip:active, .{c}__fold:active, .{c}__dismiss:active, .{c}__restore:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__bar {{ border: 1px solid CanvasText; background: Canvas; box-shadow: none; }} .{c}__fill {{ forced-color-adjust: none; background: Highlight; }} "
        f"{done} .{c}__mark, .{c}__complete .{c}__mark {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; }} {done} .{c}__mark::after, .{c}__complete .{c}__mark::after {{ border-color: HighlightText; }} "
        f'.{c}__toggle[aria-disabled="true"] .{c}__name {{ color: GrayText; }} .{c}__action {{ border: 1px solid LinkText; }} .{c}__tag {{ border: 1px solid CanvasText; }} '
        f".{c}__toggle:focus-visible, .{c}__action:focus-visible, .{c}__next:focus-visible, .{c}__skip:focus-visible, .{c}__fold:focus-visible, .{c}__dismiss:focus-visible, .{c}__restore:focus-visible {{ outline-color: Highlight; }} }}",
    ]


PATTERNS = []

# ------------------------------------------------------------------ a dashboard card: what setup is for on one side, the steps on the other
c = "onb-dashboard"
PATTERNS.append(dict(
    id="dashboard",
    name="Dashboard card",
    family="Pattern",
    tags=["dashboard", "card", "getting-started", "home"],
    wide=True,
    html=f"""<section class="{c}" aria-labelledby="dash-title" data-ug="onboarding" data-onb-demo>
  <div class="{c}__head">
    <p class="{c}__kicker">Getting started</p>
    <h3 class="{c}__title" id="dash-title">Set up Northwind for your team</h3>
    <p class="{c}__lead">Four things make the workspace useful. Do them in any order, now or later.</p>
{_progress(c, 1, 4, "    ")}
  </div>
  <div class="{c}__body" id="dash-body">
{_steps(c, "dash", [
    ("workspace", "Name your workspace", "Give it the name your team will recognise.", "Open workspace settings", "/settings/workspace", dict(state="done")),
    ("team", "Invite your team", "Add the people you work with, so you can assign and share work.", "Invite teammates", "/settings/team"),
    ("tool", "Connect a tool", "Link your calendar or chat, so updates arrive where you already work.", "Choose a tool", "/settings/integrations", dict(optional=True)),
    ("project", "Create your first project", "Start with one piece of work your team is doing this week.", "New project", "/projects/new"),
])}
{_complete(c, "Setup is complete.", "Go to your projects", "/projects")}
{_foot(c, "dash", "You can reopen this checklist from Help, under Setup guide.")}
  </div>
{_gone(c, "Checklist hidden. Reopen it any time from Help, under Setup guide.")}
{_live(c)}
</section>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(16px * var(--_k)) 32px; width: 640px; max-width: 100%; padding: calc(20px * var(--_k)) 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__head {{ flex: 1 1 200px; display: grid; gap: calc(8px * var(--_k)); min-width: 0; }}",
        f".{c}__kicker {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .06em; text-transform: uppercase; }}",
        f".{c}__title {{ margin: 0; font-size: 20px; font-weight: 600; line-height: 26px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__lead {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__progress {{ display: grid; gap: 6px; margin-block-start: calc(8px * var(--_k)); }}",
        f".{c}__body {{ flex: 1.5 1 280px; display: grid; gap: calc(12px * var(--_k)); min-width: 0; }}",
        f".{c}__step + .{c}__step {{ border-top: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__gone {{ flex: 1 1 100%; }}",
        *_core(c),
    ]),
    note="For the home screen of a new workspace: what setup is for and how far along it is on one side, the steps on the other. Under about 560px the two halves stack. Nothing is finished for you: this one starts at 1 of 4 because naming the workspace happened at sign-up.",
))

# ------------------------------------------------------------------ a sidebar widget: starts collapsed, as a title, a count and a bar
c = "onb-sidebar"
PATTERNS.append(dict(
    id="sidebar",
    name="Sidebar widget",
    family="Pattern",
    tags=["sidebar", "compact", "collapsed", "navigation"],
    html=f"""<section class="{c}" aria-labelledby="side-title" data-ug="onboarding" data-onb-demo data-state="collapsed">
  <div class="{c}__head">
    <h3 class="{c}__title" id="side-title">Finish setup</h3>
    <button class="{c}__fold" type="button" aria-controls="side-body" data-hide="Hide steps" data-show="Show steps" hidden>Show steps</button>
  </div>
{_progress(c, 2, 4)}
  <div class="{c}__body" id="side-body">
{_steps(c, "side", [
    ("email", "Verify your email", "Open the link we sent to confirm it's you.", "Resend the email", "/account/verify", dict(state="done")),
    ("profile", "Add your name", "So teammates know who is who.", "Open your profile", "/account/profile", dict(state="done")),
    ("team", "Invite your team", "Add the people you work with.", "Invite teammates", "/settings/team"),
    ("alerts", "Choose notifications", "Pick what reaches you by email.", "Choose notifications", "/settings/notifications", dict(optional=True)),
])}
{_complete(c, "Setup is complete.", "Open your inbox", "/inbox")}
{_foot(c, "side", "Find it again in Help.")}
  </div>
{_gone(c, "Hidden. Find it again in Help.")}
{_live(c)}
</section>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(8px * var(--_k)); width: 240px; max-width: 100%; padding: calc(12px * var(--_k)) 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; line-height: 20px; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 8px; }}",
        f".{c}__title {{ flex: 1 1 5em; min-width: 0; margin: 0; font-size: 13px; font-weight: 600; line-height: 20px; overflow-wrap: anywhere; }}",
        f".{c}__progress {{ display: grid; gap: 4px; }}",
        f".{c}__body {{ display: grid; gap: calc(8px * var(--_k)); }}",
        *_core(c, row=36, pad=8, ms=16, hover="var(--bg, #ffffff)"),
        f".{c}__fold {{ min-height: calc(28px * var(--_k)); padding-block: 2px; border-radius: 6px; font-size: 12px; }} .{c}__status {{ font-size: 11px; }}",
        f"@media (pointer: coarse) {{ .{c}__fold {{ min-height: 44px; }} }}",
    ]),
    note="For the foot of a side navigation, 240px wide. It starts collapsed (data-state=\"collapsed\"): a title, the count and a bar that stay out of the way, with Show steps to open the list in place. Rows are 36px, 44px on touch screens.",
))

# ------------------------------------------------------------------ an empty page whose way forward is three steps, none of them done
c = "onb-empty"
PATTERNS.append(dict(
    id="empty",
    name="Empty-state setup guide",
    family="Pattern",
    tags=["empty-state", "first-run", "guide", "zero"],
    html=f"""<section class="{c}" aria-labelledby="empty-title" data-ug="onboarding" data-onb-demo>
  <div class="{c}__head">
    <svg class="{c}__art" aria-hidden="true" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M3.5 9.5h17M8 14h4"/></svg>
    <h3 class="{c}__title" id="empty-title">No projects yet</h3>
    <p class="{c}__lead">Three steps put your first project on the board.</p>
  </div>
{_progress(c, 0, 3)}
  <div class="{c}__body" id="empty-body">
{_steps(c, "empty", [
    ("project", "Create a project", "Give it a name and a due date. You can change both later.", "New project", "/projects/new"),
    ("task", "Add a first task", "One thing someone can start on today.", "Add a task", "/projects/new/task", dict(state="locked", why="Create a project first.", requires="project")),
    ("share", "Share it with a teammate", "Work shows up for them as soon as they join.", "Invite a teammate", "/settings/team", dict(optional=True)),
])}
{_complete(c, "Your first project is ready.", "Open the board", "/projects")}
  </div>
{_live(c)}
</section>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(14px * var(--_k)); width: 380px; max-width: 100%; padding: calc(24px * var(--_k)) 20px calc(16px * var(--_k)); border: 1px dashed var(--muted, #666e7b); border-radius: 14px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__head {{ display: grid; justify-items: center; gap: 4px; text-align: center; }}",
        f".{c}__art {{ margin-block-end: 6px; color: var(--muted, #666e7b); }}",
        f".{c}__title {{ margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; overflow-wrap: anywhere; }}",
        f".{c}__lead {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__progress {{ display: grid; gap: 6px; }}",
        f".{c}__body {{ display: grid; gap: calc(12px * var(--_k)); }}",
        f".{c}__step {{ border-top: 1px solid var(--line, #e5e7eb); }}",
        *_core(c),
    ]),
    note="An empty page that says what is missing and how to get there: three steps, none done, so the count starts at 0 of 3 over an empty bar. The second step is locked until the first is done and says so; it unlocks by itself (data-requires). No Dismiss: it goes when the page has content.",
))

# ------------------------------------------------------------------ profile completeness: what a profile still lacks, counted, never as a made-up percentage
c = "onb-profile"
PATTERNS.append(dict(
    id="profile",
    name="Profile completeness",
    family="Pattern",
    tags=["profile", "account", "completeness", "settings"],
    html=f"""<section class="{c}" aria-labelledby="prof-title" data-ug="onboarding" data-onb-demo>
  <div class="{c}__head">
    <span class="{c}__avatar" aria-hidden="true">DR</span>
    <div class="{c}__who">
      <h3 class="{c}__title" id="prof-title">Complete your profile</h3>
      <p class="{c}__count" data-text="{{n}} of {{total}} done" data-skipped-text="{{n}} of {{total}} done, {{k}} skipped">3 of 5 done</p>
    </div>
  </div>
  <div class="{c}__progress"><div class="{c}__bar" aria-hidden="true" style="--_p: 60"><span class="{c}__fill"></span></div></div>
  <div class="{c}__body" id="prof-body">
{_steps(c, "prof", [
    ("name", "Add your name", "Shown on everything you create.", "Edit your name", "/account/profile", dict(state="done")),
    ("email", "Verify your email", "Open the link we sent to confirm it's you.", "Resend the email", "/account/verify", dict(state="done")),
    ("zone", "Set your time zone", "Due dates and reminders follow it.", "Choose a time zone", "/account/region", dict(state="done")),
    ("role", "Add your role", "Helps teammates know who to ask.", "Add a role", "/account/profile#role"),
    ("photo", "Add a photo", "Your initials are shown until you do.", "Upload a photo", "/account/photo", dict(optional=True)),
])}
{_complete(c, "Your profile is complete.", "View your profile", "/account/profile")}
{_foot(c, "prof", "You can finish later from Account, under Profile.")}
  </div>
{_gone(c, "Hidden. You can finish later from Account, under Profile.")}
{_live(c)}
</section>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(12px * var(--_k)); width: 320px; max-width: 100%; padding: calc(16px * var(--_k)) 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__head {{ display: flex; align-items: center; gap: 12px; }}",
        f".{c}__avatar {{ flex: none; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 50%; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); font-size: 15px; font-weight: 600; }}",
        f".{c}__who {{ flex: 1; display: grid; gap: 2px; min-width: 0; }}",
        f".{c}__title {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; overflow-wrap: anywhere; }}",
        f".{c}__body {{ display: grid; gap: calc(10px * var(--_k)); }}",
        f".{c}__step + .{c}__step {{ border-top: 1px solid var(--line, #e5e7eb); }}",
        *_core(c, row=40, pad=10),
    ]),
    note="What a profile still lacks, as a count (3 of 5 done) and never as a made-up percentage. The photo is optional and can be skipped, so the list can be finished without it. Dismiss says where the rest can be done later.",
))

STYLES = LOOK_STYLES + PATTERNS
