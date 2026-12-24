"""File managers, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_files_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own
skin and their own content, so files.js drives them without a line of extra script: a file picker in a dialog, a
shared-with-me list with owners, a trash with Restore and the attachments of a record.

Without files.js every one of them is a working page: names are links, checkboxes post with the form and each action
is a submit button. The script shows Select all, the sort buttons and the view switch, counts what is ticked, sorts
the rows it has with folders first and rebuilds the items as tiles and back. It fires events and leaves the work to
your code: nothing is stored, deleted or sent. Every folder, file and person is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_files_model", _P(__file__).with_name("_files_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="files",
    name="File managers",
    short="Files",
    prefix="fm",
    blurb="File browsers that are real tables and real forms: a path, folders first, a named checkbox on every row, Select all with a mixed state, sortable headers, a count that speaks and the same items as a grid.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "files", "file manager", "folders", "browser"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []


def _pattern(pid, m, root, rules, narrow=420):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, root=root, rules=rules, narrow=narrow)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, pid), MODEL.look_css(L)


# ------------------------------------------------------------------ a file picker: a native <dialog> with the list scrolling between the path and Cancel / Choose
c = "fm-picker"
_html, _css = _pattern(
    "picker", dict(lead="Choose files", path=[["Files", "/files"]], scroll=True, views_on=False, when_on=False, cancel="Cancel",
                   items=[MODEL.BRAND, MODEL.CONTRACTS, MODEL.BUDGET, MODEL.HERO, MODEL.BRIEF, MODEL.NOTES],
                   actions=[dict(id="choose", label="Choose", primary=True)]),
    "--_w: 440px; --_tile: transparent; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg);",
    [".{c}:not([open]) { display: none; }",
     ".{c}::backdrop { background: rgba(15, 17, 21, .45); }",
     # opened with showModal(): centred, never taller or wider than the screen
     ".{c}:modal { position: fixed; inset: 0; max-width: calc(100vw - 32px); max-height: calc(100dvh - 32px); margin: auto; overflow: auto; }",
     ".{c}__lead { margin: 0; font-size: 16px; font-weight: 600; line-height: 24px; } .{c}__icon { width: 20px; margin-inline-end: 12px; } .{c}--scroll .{c}__list { max-height: 204px; }",
     ".{c}__bar { padding-block-start: calc(8px * var(--_k)); } .{c}__act--primary { border-color: transparent; background: var(--_fg); color: var(--_bg); }",
     ".{c}__act--primary:hover { border-color: transparent; background: var(--fg-hover, #2a2d36); }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } .{c}__act--primary { border-color: ButtonText; } }"])
_html = _html.replace("<section ", "<dialog ", 1).replace("</section>", "</dialog>")
PATTERNS.append(dict(
    id="picker", name="File picker", family="Pattern", tags=["picker", "dialog", "choose file", "attach", "modal"],
    html=_html, css=_css,
    note="Choosing files inside a native <dialog>: open it with showModal() from your Attach button. The list scrolls between the path and the bar, Cancel closes the dialog by itself (formmethod=\"dialog\") and Choose appears once something is ticked and fires ug:files-action with the names. Escape closes it; focus returns to the button that opened it.",
))

# ------------------------------------------------------------------ shared with me: who shared each item, as a column that sorts and folds like the others
c = "fm-shared"
_html, _css = _pattern(
    "shared", dict(title="Shared with me", path=[["Files", "/files"]], base="/files/shared/", owner_on=True, size_on=False, views_on=False,
                   error="We couldn't load what is shared with you.", empty_title="Nothing is shared with you yet", empty_link="Back to files", upload_href="/files",
                   items=[MODEL.RESEARCH, MODEL.BUDGET, MODEL.BRIEF, MODEL.DEMO],
                   actions=[dict(id="download", label="Download"), dict(id="copy", label="Make a copy"), dict(id="remove", label="Remove…")]),
    "--_w: 560px; --_tile: transparent;",
    [".{c}__title { font-size: 16px; } .{c}__icon { width: 20px; margin-inline-end: 12px; } .{c}__owner { color: var(--_fg); }"])
PATTERNS.append(dict(
    id="shared", name="Shared with me", family="Pattern", tags=["shared", "owner", "collaboration", "drive"],
    html=_html, css=_css,
    note="Items other people shared, with a Shared by column in place of Size: it sorts like any other and folds under the name when the list is narrow. The actions fit what you can do with someone else's file: Download, Make a copy, and Remove… which takes it off your list without deleting it.",
))

# ------------------------------------------------------------------ trash: nothing opens, the date is when it was deleted, and the first action puts things back
c = "fm-trash"
_html, _css = _pattern(
    "trash", dict(title="Trash", path=[["Files", "/files"]], open=False, when="Deleted", views_on=False,
                  fine="Files stay here for 30 days after they are deleted, then they are removed for good.",
                  items=[dict(MODEL.EXPORT, modified="2026-05-10", date="10 May 2026"), dict(MODEL.NOTES, modified="2026-05-08", date="8 May 2026"),
                         dict(MODEL.SNIPPET, modified="2026-05-05", date="5 May 2026")],
                  sort=dict(key="modified", dir="descending"), error="We couldn't load the trash.", empty_title="Trash is empty", empty_link="Back to files", upload_href="/files",
                  actions=[dict(id="restore", label="Restore"), dict(id="purge", label="Delete forever…", danger=True)]),
    "--_w: 520px; --_tile: var(--bg, #ffffff); --_hov: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #ffffff)); padding: calc(16px * var(--_k)); border: 1px solid transparent; border-radius: 14px; background: var(--bg-2, #f4f5f7);",
    [".{c}__title { font-size: 16px; } .{c}__name { color: var(--_firm); }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="trash", name="Trash", family="Pattern", tags=["trash", "bin", "restore", "deleted", "recover"],
    html=_html, css=_css,
    note="Deleted files on a quiet panel: names are text, not links, because nothing opens from here; the date column says when each was deleted, newest first; a line under the title says how long things are kept. Restore comes first and Delete forever… ends with an ellipsis, because your product asks before it happens.",
))

# ------------------------------------------------------------------ attachments: a record's files in a narrow side panel, date and size folded under each name
c = "fm-attachments"
_html, _css = _pattern(
    "attachments", dict(title="Attachments", path=[], base="/tickets/2041/files/", views_on=False, caption="Files attached to this ticket",
                        items=[MODEL.HERO, MODEL.BRIEF, MODEL.NOTES],
                        actions=[dict(id="download", label="Download"), dict(id="remove", label="Remove…")],
                        error="We couldn't load the attachments.", empty_title="No attachments yet", empty_link="Attach files"),
    "--_w: 320px; padding: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg);",
    [".{c}__title { padding: 0; font-size: 15px; line-height: 36px; }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="attachments", name="Attachments panel", family="Pattern", tags=["attachments", "side panel", "record", "ticket", "compact"],
    html=_html, css=_css,
    note="The files on a record, in a 320px side panel: no path, because there is one level; at this width the date and size sit under each name and nothing scrolls sideways. Tick files to download them together or take them off the record with Remove…. Give the caption your record's name.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
