"""Settings panels, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_settings_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are built from the same anatomy (so
settings.js finds the same parts) with their own content, and copied as they are.

The markup alone is a form with native controls and a Save changes button. settings.js hides that button and saves
each change as it is made: the row says Saving, then Saved, a failed save puts the old value back and offers Retry,
and a row that depends on another follows it. The script sends nothing itself: it fires a ug:setting event for the
page to answer. On this gallery's own pages, where there is no server, a timer answers instead."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_settings_model", _P(__file__).with_name("_settings_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="settings",
    name="Settings panels",
    short="Settings",
    prefix="set",
    blurb="Rows of settings that take effect as they change: a label, one line of explanation and one control, with Saving and Saved on the row, Retry when a save fails, locked and dependent rows, and a danger zone.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "settings", "preferences", "switch"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_SKIN = {L["id"]: L for L in MODEL.LOOKS}
_CONFIRM = " The destructive buttons only open a confirmation (a modal that names the workspace); nothing is deleted on one press."
_EVENT = " settings.js fires ug:setting for each change: answer it with resolve() or reject()."


def _pattern(pid, name, tags, skin, m, note, rules=()):
    """One pattern: the model's anatomy in one of its skins, under the pattern's own class, with its own content."""
    look = dict(_SKIN[skin], id=pid, rules=_SKIN[skin]["rules"] + list(rules))
    return dict(id=pid, name=name, family="Pattern", tags=tags, html=MODEL.render(look, m, pid), css=MODEL.look_css(look), note=note, wide=True)


def _sw(name, label, desc, on, **more):
    return dict(name=name, kind="switch", label=label, desc=desc, on=on, **more)


def _pick(name, label, desc, value, options, **more):
    return dict(name=name, kind="select", label=label, desc=desc, value=value, options=options, **more)


def _act(name, label, desc, act, **more):
    return dict(name=name, kind="button", label=label, desc=desc, act=act, **more)


# ---------------------------------------------------------------- Notification preferences: channels by topic, as rows
_NOTIFY = dict(title="Notifications", lead="Choose what reaches you, and where.", sections=[
    dict(id="email", title="Email", rows=[
        _sw("email-mentions", "Mentions", "An email when someone mentions you.", True),
        _sw("email-replies", "Replies", "An email when someone replies in a thread you follow.", False),
        _sw("email-digest", "Weekly digest", "A summary of your projects, once a week.", True),
        _pick("email-day", "Send on", "The day the digest arrives.", "mon", [["mon", "Monday"], ["fri", "Friday"]],
              parent="email-digest", why="Turn on Weekly digest to choose a day.")]),
    dict(id="push", title="Push", rows=[
        _sw("push-mentions", "Mentions", "On your phone, as soon as you are mentioned.", True),
        _sw("push-replies", "Replies", "On your phone, as each reply arrives.", True)]),
])

# ---------------------------------------------------------------- Account security: two-step sign in, and sessions to sign out
_SECURITY = dict(title="Security", lead="How you sign in, and where you are signed in.", sections=[
    dict(id="signin", title="Sign in", rows=[
        _sw("twostep", "Two-step sign in", "Ask for a code from your authenticator app at every sign in.", True),
        _sw("alerts", "Sign-in alerts", "An email when your account is used on a new device.", True),
        _act("password", "Password", "Last changed 3 months ago.", "Change")]),
    dict(id="sessions", title="Other sessions", rows=[
        _act("phone", "Phone, mobile app", "Leeds, UK · active 2 hours ago", "Sign out"),
        _act("laptop", "Laptop, web browser", "Leeds, UK · active on 12 May", "Sign out")]),
])

# ---------------------------------------------------------------- Workspace settings: a row locked by policy, and a danger zone
_WORKSPACE = dict(title="Workspace", lead="Settings for everyone in Field Team.", danger_on=True, sections=[
    dict(id="general", title="General", rows=[
        _act("name", "Workspace name", "Field Team", "Rename"),
        _pick("role", "Default role", "What new members can do when they join.", "viewer", [["viewer", "Viewer"], ["editor", "Editor"]])]),
    dict(id="access", title="Access", rows=[
        _sw("twostep", "Require two-step sign in", "Members set it up before they can open a project.", True, locked=True, lock="Set by your organisation's admin"),
        _sw("guests", "Guest access", "Let members invite people from outside the organisation.", False)]),
], danger=dict(id="danger", title="Danger zone", danger=True, rows=[
    _act("transfer", "Transfer ownership", "Make another admin the owner. You stay an admin.", "Transfer ownership…", full=True),
    _act("delete", "Delete workspace", "Deletes Field Team, its 18 projects and every file. This can't be undone.", "Delete workspace…", full=True, danger=True)]))

# ---------------------------------------------------------------- Appearance: theme and density as selects, two switches
_APPEARANCE = dict(title="Appearance", lead="How the app looks on this device.", sections=[
    dict(id="colour", title="Colour", rows=[
        _pick("theme", "Theme", "System follows your device's light or dark setting.", "system", [["system", "System"], ["light", "Light"], ["dark", "Dark"]]),
        _sw("contrast", "Higher contrast", "Stronger borders and darker secondary text.", False)]),
    dict(id="layout", title="Layout", rows=[
        _pick("density", "Density", "How much fits on one screen.", "comfortable", [["comfortable", "Comfortable"], ["compact", "Compact"]]),
        _sw("motion", "Reduce motion", "Turn off animations and sliding panels.", False)]),
])

PATTERNS = [
    _pattern("notify", "Notification preferences", ["notifications", "email", "push", "channels"], "compact", _NOTIFY,
             "Channels by topic without a grid: one group per channel, one switch per topic, so every control has a full label and the list still works at 320px. "
             "Send on belongs to Weekly digest: it sits indented under it and can't be changed while the digest is off, with the reason in words." + _EVENT),
    _pattern("security", "Account security", ["security", "two-step", "sessions", "sign out"], "hairline", _SECURITY,
             "Sign-in options as switches and things that open a dialog as buttons: Change for the password, Sign out for each other session. "
             "Each button is named with its row (“Sign out Phone, mobile app”), so two buttons with the same word can be told apart. Turning two-step sign in off should ask for the password first: do that in your ug:setting listener."),
    _pattern("workspace", "Workspace settings", ["workspace", "admin", "locked", "danger zone"], "aside", _WORKSPACE,
             "A full settings page for a workspace admin: group names at the side, a setting locked by the organisation that says who decides, and a danger zone last, apart from everything else." + _CONFIRM),
    _pattern("appearance", "Appearance", ["appearance", "theme", "density", "display"], "grouped", _APPEARANCE,
             "Theme and density are choices of a few, so they are selects; the two extras are switches. Apply the change in your ug:setting listener and resolve() once it is stored, so Saved means it will still be there next time."),
]

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
