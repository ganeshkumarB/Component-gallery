"""File uploads, covered end to end: one anatomy, six looks, one file or many, the states an upload goes through
(drag over, uploading, done, failed) and the edge cases real uploads hit. Rendered by render() here and, in the
browser, by src/assets/js/render-upload.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="upload-{look}[ --dragover]" [dir]>
            <span __label id>Attachments</span>
            <label __zone>
              <input __input type="file" [multiple] accept aria-labelledby aria-describedby [aria-invalid] [disabled]>
              [<svg __icon>]<span __cta id><span __link>Choose files</span><span __or> or drag them here</span></span>
              <span __hint id>PDF, PNG or JPG, up to 10 MB each</span>
            </label>
            [<p __error id>notes.docx isn't a PDF, PNG or JPG.</p>]
            [<ul __list aria-label="Uploaded files">
               <li __file --done|--uploading|--failed>
                 <svg __ficon><span __name title><span __base>invoice-march-2026</span><span __ext>.pdf</span></span>
                 <span __meta>[<svg __state>]2.4 MB</span>[<span __bar role="progressbar" aria-label aria-value*><span __fill></span></span>]
                 <span __acts>[<button __btn --text>Retry</button>]<button __btn aria-label="Remove invoice-march-2026.pdf">×</button></span>
               </li>
             </ul>]
            <p __sr role="status">All files uploaded.</p>
          </div>
The native file input covers the whole zone, transparent: a click or a tap anywhere opens the picker, Tab lands on
it, and files dropped on the zone land in it, with no JavaScript. The zone draws the input's focus ring. Your code
adds --dragover while files are dragged over the page, renders the list and keeps the status line current.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"upload": '<path d="M12 15V4"/><path d="m7 9 5-5 5 5"/><path d="M5 15v4h14v-4"/>',
         "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
         "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "x": '<path d="M17 7 7 17M7 7l10 10"/>'}
ERR, OK = "#d92d20", "#067647"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
HOV = ".{c}__zone:not(:has(:disabled)):hover"
LOOKS = [
    dict(id="dashed", name="Dashed", family="Drop zone", rules=[
        ".{c}__zone { border-style: dashed; border-color: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); }",
        HOV + " { border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 4%, var(--bg, #fff)); }",
        ".{c}--dragover .{c}__zone { border-style: solid; border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 9%, var(--bg, #fff)); }"],
     note="The reference upload: a dashed zone that says “you can drop here” before anyone drags. The dash holds 3:1 on light and dark."),
    dict(id="soft", name="Soft", family="Drop zone", rules=[
        ".{c}__zone { background: var(--bg-2, #f4f5f7); }",
        HOV + " { background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff)); }",
        ".{c}--dragover .{c}__zone { border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 12%, var(--bg, #fff)); }"],
     note="A filled zone with no border: calmer inside forms that already have many outlines. The link and the icon still say what to do."),
    dict(id="accent", name="Accent", family="Drop zone", rules=[
        ".{c}__zone { border-style: dashed; border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 5%, var(--bg, #fff)); }",
        ".{c}__icon { background: color-mix(in srgb, var(--_acc) 12%, transparent); color: var(--_acc); }",
        HOV + " { background: color-mix(in srgb, var(--_acc) 8%, var(--bg, #fff)); }",
        ".{c}--dragover .{c}__zone { border-style: solid; background: color-mix(in srgb, var(--_acc) 15%, var(--bg, #fff)); }"],
     note="The accent on the border and a light tint: for the page whose whole job is the upload, such as an import step."),
    dict(id="panel", name="Panel", family="Panel", rules=[
        ".{c} { padding: 20px; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__zone { padding-block: 24px; border-style: dashed; border-color: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); }",
        HOV + " { border-color: var(--_acc); }",
        ".{c}--dragover .{c}__zone { border-style: solid; border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 9%, var(--bg, #fff)); }",
        ".{c}__list { gap: 0; padding-top: 4px; border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__file { padding-inline: 0 0; border: 0; border-bottom: 1px solid var(--line, #e5e7eb); border-radius: 0; background: none; }",
        ".{c}__file:last-child { border-bottom: 0; }"],
     note="The field, the zone and the list in one framed panel, the list as plain rows: for settings pages and side panels."),
    dict(id="compact", name="Compact", family="Inline", rules=[
        ".{c}__zone { display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-start; gap: 6px 12px; padding: 6px 12px 6px 6px; border-color: var(--line, #e5e7eb); border-radius: 10px; text-align: start; }",
        ".{c}__icon { display: none; }",
        ".{c}__link { display: inline-flex; align-items: center; height: 30px; padding: 0 12px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #fff); text-decoration: none; }",
        ".{c}__or { display: none; }",
        HOV + " { border-color: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--bg, #fff)); }",
        HOV + " .{c}__link { background: var(--fg-hover, #2a2d36); }",
        ".{c}--dragover .{c}__zone { border-color: var(--_acc); background: color-mix(in srgb, var(--_acc) 9%, var(--bg, #fff)); }"],
     note="One row, a button and the limits: for dense forms and table rows. Dropping still works; the zone just doesn't advertise it."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        ".{c}__zone, .{c}__list { --_acc: color-mix(in srgb, var(--fg, #111318) 12%, #1f56f2); --_err: var(--danger, #b42318); --_ok: var(--success, #067647); color: var(--fg, #111318); }",
        '.{c}__zone { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 81%, #ffd027); box-shadow: 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; transition: transform .15s, box-shadow .15s; }',
        ".{c}__icon, .{c}__hint, .{c}__ficon, .{c}__meta, .{c}__btn { color: color-mix(in srgb, var(--fg, #111318) 62%, #807c74); }",
        ".{c}__link { color: var(--fg, #111318); text-decoration-thickness: 2px; }",
        HOV + " { transform: translate(-1px, -1px); box-shadow: 5px 5px 0 var(--fg, #111318); }",
        ".{c}--dragover .{c}__zone { background: #ffe58a; color: #111111; }",
        ".{c}--dragover :is(.{c}__icon, .{c}__hint) { color: #3b3b3b; } .{c}--dragover .{c}__link { color: #111318; }",
        ".{c}__file { border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--bg, #ffffff); }",
        ".{c}__icon, .{c}__ficon { padding: 0; border-radius: 0; background: none; } .{c}__file { grid-template-columns: 20px minmax(0, 1fr) auto; }",
        ".{c}__bar { background: #e7e2d0; color: #111111; }"],
     note="A framed yellow zone with a hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Drop zone", "Panel", "Inline", "Playful"]


def look_css(L):
    c = f"upload-{L['id']}"
    lines = [
        f".{c} {{ --_acc: var(--accent, #2f62e8); --_err: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); --_ok: color-mix(in srgb, {OK} 80%, var(--fg, #111318)); display: grid; gap: 8px; box-sizing: border-box; width: min(100%, 440px); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}",
        f".{c}__label {{ font-weight: 600; }}",
        f".{c}__zone {{ position: relative; display: grid; justify-items: center; gap: 4px; padding: 32px 24px; border: 1.5px solid transparent; border-radius: 14px; text-align: center; cursor: pointer; transition: border-color .15s, background-color .15s; }}",
        f".{c}__input {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}",
        f".{c}__zone:has(.{c}__input:focus-visible) {{ outline: 2px solid var(--_acc); outline-offset: 2px; }}",
        f".{c}__zone:has(.{c}__input[aria-invalid=\"true\"]) {{ border-color: var(--_err); }}",
        f".{c}__zone:has(.{c}__input:disabled), .{c}__input:disabled {{ cursor: not-allowed; }}",
        f".{c}__zone:has(.{c}__input:disabled) {{ opacity: .55; }}",
        f".{c}__icon {{ box-sizing: content-box; width: 20px; height: 20px; margin-bottom: 8px; padding: 10px; border-radius: 12px; background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); color: var(--muted, #666e7b); }}",
        f".{c}__cta {{ font-weight: 500; }}",
        f".{c}__link {{ color: color-mix(in srgb, var(--_acc) 85%, var(--fg, #111318)); text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__hint {{ color: color-mix(in srgb, var(--muted, #666e7b) 85%, var(--fg, #111318)); font-size: 13px; }}",
        f".{c}__error {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; color: var(--_err); font-size: 13px; }}",
        f".{c}__error svg {{ flex: none; width: 16px; height: 16px; margin-top: 1px; }}",
        f".{c}__list {{ display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__file {{ display: grid; grid-template-columns: 32px minmax(0, 1fr) auto; column-gap: 12px; row-gap: 2px; align-items: center; padding: 12px 8px 12px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}",
        f".{c}__file--failed {{ border-color: color-mix(in srgb, var(--_err) 50%, var(--bg, #fff)); }}",
        f".{c}__ficon {{ grid-row: 1 / span 3; align-self: start; box-sizing: content-box; width: 20px; height: 20px; padding: 6px; border-radius: 8px; background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); color: var(--muted, #666e7b); }}",
        f".{c}__name {{ grid-column: 2; grid-row: 1; display: flex; min-width: 0; font-weight: 500; }}",
        f".{c}__base {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}",
        f".{c}__ext {{ flex: none; white-space: nowrap; direction: ltr; unicode-bidi: isolate; }}",
        f".{c}__meta {{ grid-column: 2; grid-row: 2; display: flex; align-items: center; gap: 4px; min-width: 0; color: var(--muted, #666e7b); font-size: 12.5px; font-variant-numeric: tabular-nums; }}",
        f".{c}__state {{ flex: none; width: 14px; height: 14px; }}",
        f".{c}__file--done .{c}__state {{ color: var(--_ok); }}",
        f".{c}__file--failed .{c}__meta {{ justify-self: start; max-width: 100%; box-sizing: border-box; padding: 1px 8px 1px 6px; border: 1px solid transparent; border-radius: 999px; background: color-mix(in srgb, var(--_err) 12%, var(--bg, #fff)); color: var(--_err); font-weight: 600; }}",
        f".{c}__bar {{ grid-column: 2; grid-row: 3; height: 4px; margin-top: 4px; border-radius: 2px; background: var(--line, #e5e7eb); overflow: hidden; }}",
        f".{c}__fill {{ display: block; width: calc(var(--_v, 0) * 1%); height: 100%; border-radius: inherit; background: var(--_acc); transition: width .3s ease; }}",
        f".{c}__acts {{ grid-column: 3; grid-row: 1 / span 3; display: flex; align-items: center; gap: 2px; }}",
        f".{c}__btn {{ display: inline-grid; place-items: center; min-width: 28px; height: 28px; padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); font: inherit; cursor: pointer; }}",
        f".{c}__btn svg {{ width: 16px; height: 16px; }}",
        f".{c}__btn--text {{ padding: 0 8px; color: var(--_acc); font-size: 13px; font-weight: 600; }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_acc); outline-offset: 2px; }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (hover: none) and (pointer: coarse) {{ .{c}__or {{ display: none; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__zone, .{c}__fill {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__zone {{ border: 1px dashed CanvasText; }} .{c}--dragover .{c}__zone {{ border-style: solid; border-color: Highlight; }} .{c}__file {{ border: 1px solid CanvasText; }} .{c}__bar {{ border: 1px solid CanvasText; }} .{c}__fill {{ background: Highlight; forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _files(a, b, c):
    return [dict(name=a[0], size=a[1]), dict(name=b[0], size=b[1]), dict(name=c[0], size=c[1])]


BASE = dict(label="Attachments", choose="Choose files", choose_one="Choose a file", drop="Drop files to upload",
            hint="PDF, PNG or JPG, up to 10 MB each", disabled_hint="Uploads are off while this invoice is locked.",
            accept=".pdf,.png,.jpg,.jpeg", list_label="Uploaded files", failed="Upload failed", progress="{size} · {pct}%",
            uploading="Uploading {name}", retry="Retry", retry_sr="Retry {name}", remove="Remove {name}", cancel="Cancel upload of {name}",
            st_busy="Uploading files…", st_done="All files uploaded.", st_failed="Some files didn't upload. Retry or remove them.",
            rej_type="notes.docx isn't a PDF, PNG or JPG.",
            files=_files(("invoice-march-2026.pdf", "2.4 MB"), ("receipt-0412.png", "1.1 MB"), ("contract-signed.pdf", "8.7 MB")))
BASE["or"] = " or drag them here"
BASE["or_one"] = " or drag it here"


def rows_for(m):
    """The file rows: given outright (edge cases), or picked from the three sample files by the phase."""
    if m.get("rows"):
        return m["rows"]
    fs, ph = m["files"], m.get("phase")
    if ph == "uploading":
        return [dict(fs[0], status="done"), dict(fs[1], status="uploading", pct=64)]
    if ph == "done":
        return [dict(fs[0], status="done"), dict(fs[1], status="done")]
    if ph == "error":
        return [dict(fs[0], status="done"), dict(fs[2], status="failed")]
    return [dict(fs[0], status="done")]


def status_text(rows, m):
    """One line for the polite live region: said when the phase changes, never per percent."""
    if not rows:
        return ""
    sts = [r.get("status", "done") for r in rows]
    if "failed" in sts:
        return m["st_failed"]
    if "uploading" in sts:
        return m["st_busy"]
    return m["st_done"]


def file_row(c, f, m):
    st = f.get("status", "done")
    name = f["name"]
    dot = name.rfind(".")
    base, ext = (name[:dot], name[dot:]) if dot > 0 else (name, "")
    row = f'<li class="{c}__file {c}__file--{st}">' + SVG.format(cls=f"{c}__ficon", s=20, p=ICONS["file"])
    row += f'<span class="{c}__name" title="{_h.escape(name)}"><span class="{c}__base">{_h.escape(base)}</span><span class="{c}__ext">{_h.escape(ext)}</span></span>'
    if st == "failed":
        meta = SVG.format(cls=f"{c}__state", s=14, p=ICONS["alert"]) + f'<span>{_h.escape(f.get("error") or m["failed"])}</span>'
    elif st == "uploading":
        meta = f'<span>{_h.escape(m["progress"].replace("{size}", f["size"]).replace("{pct}", str(f["pct"])))}</span>'
    else:
        meta = SVG.format(cls=f"{c}__state", s=14, p=ICONS["check"]) + f'<span>{_h.escape(f["size"])}</span>'
    row += f'<span class="{c}__meta">{meta}</span>'
    if st == "uploading":
        row += (f'<span class="{c}__bar" role="progressbar" aria-label="{_h.escape(m["uploading"].replace("{name}", name))}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{f["pct"]}">'
                f'<span class="{c}__fill" style="--_v: {f["pct"]}"></span></span>')
    acts = ""
    if st == "failed":
        acts += f'<button class="{c}__btn {c}__btn--text" type="button" aria-label="{_h.escape(m["retry_sr"].replace("{name}", name))}">{_h.escape(m["retry"])}</button>'
    key = "cancel" if st == "uploading" else "remove"
    acts += f'<button class="{c}__btn" type="button" aria-label="{_h.escape(m[key].replace("{name}", name))}">{SVG.format(cls=f"{c}__x", s=16, p=ICONS["x"])}</button>'
    return row + f'<span class="{c}__acts">{acts}</span></li>'


def render(look, m, uid="files"):
    """HTML for one upload field in one state. m is BASE updated with the mode, state, content and parts."""
    m = {**BASE, **m}
    c = f"upload-{look['id']}"
    single, off = m.get("mode") == "single", bool(m.get("disabled"))
    drag = bool(m.get("dragover")) and not off
    attrs = [f'class="{c}{f" {c}--dragover" if drag else ""}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    rej = m.get("rejected") or (m["rej_type"] if m.get("phase") == "error" else "")
    inp = [f'class="{c}__input"', 'type="file"']
    if not single:
        inp.append("multiple")
    inp.append(f'accept="{m["accept"]}"')
    inp.append(f'aria-labelledby="{uid}-label"')
    inp.append(f'aria-describedby="{uid}-cta {uid}-hint{f" {uid}-err" if rej else ""}"')
    if rej:
        inp.append('aria-invalid="true"')
    if off:
        inp.append("disabled")
    zone = f'<input {" ".join(inp)}>'
    if m.get("icon_on"):
        zone += SVG.format(cls=f"{c}__icon", s=20, p=ICONS["upload"])
    if drag:
        zone += f'<span class="{c}__cta" id="{uid}-cta">{_h.escape(m["drop"])}</span>'
    else:
        orr = "" if m.get("touch") else f'<span class="{c}__or">{_h.escape(m["or_one"] if single else m["or"])}</span>'
        zone += f'<span class="{c}__cta" id="{uid}-cta"><span class="{c}__link">{_h.escape(m["choose_one"] if single else m["choose"])}</span>{orr}</span>'
    zone += f'<span class="{c}__hint" id="{uid}-hint">{_h.escape(m["disabled_hint"] if off else m["hint"])}</span>'
    out = f'<span class="{c}__label" id="{uid}-label">{_h.escape(m["label"])}</span><label class="{c}__zone">{zone}</label>'
    if rej:
        out += f'<p class="{c}__error" id="{uid}-err">{SVG.format(cls=f"{c}__erricon", s=16, p=ICONS["alert"])}<span>{_h.escape(rej)}</span></p>'
    rows = rows_for(m) if m.get("list_on") else []
    if rows:
        out += f'<ul class="{c}__list" aria-label="{_h.escape(m["list_label"])}">' + "".join(file_row(c, f, m) for f in rows) + "</ul>"
    out += f'<p class="{c}__sr" role="status">{_h.escape(status_text(rows, m))}</p>'
    return f'<div {" ".join(attrs)}>{out}</div>'


def named(html):
    """The input is named by the visible label, and every file button names its file."""
    if not _re.search(r'__label" id="([^"]+)">[^<]+', html) or 'aria-labelledby="' not in html:
        return False
    return all("aria-label=" in b for b in _re.findall(r"<button[^>]*>", html))


REQUIRED_CSS = ("--dragover", ":disabled", 'aria-invalid="true"', "focus-visible", ":hover", "__bar", "__fill", "__file--failed",
                "__file--done", "__btn", "__sr", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="dragover", name="Drag over", m=dict(dragover=True)),
    dict(id="uploading", name="Uploading", m=dict(phase="uploading")),
    dict(id="done", name="Done", m=dict(phase="done")),
    dict(id="error", name="Error", m=dict(phase="error")),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
]
PARITY_STATES = ("default", "uploading", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Supporting documents for the expense claim (receipts, invoices and manager approvals)",
         files=_files(("northwind-procurement-agreement-signed-by-both-parties-final-v7.pdf", "3.8 MB"),
                      ("scan-of-the-hotel-receipt-for-the-berlin-offsite-in-october.png", "1.1 MB"),
                      ("quarterly-vendor-contract-renewal-with-legal-comments.pdf", "8.7 MB")))),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Anhänge", choose="Dateien auswählen", choose_one="Datei auswählen", drop="Dateien zum Hochladen ablegen",
         hint="PDF, PNG oder JPG, jeweils bis 10 MB", disabled_hint="Uploads sind gesperrt, solange diese Rechnung gesperrt ist.",
         list_label="Hochgeladene Dateien", failed="Hochladen fehlgeschlagen", progress="{size} · {pct} %", uploading="{name} wird hochgeladen",
         retry="Erneut versuchen", retry_sr="Erneut versuchen: {name}", remove="{name} entfernen", cancel="Hochladen von {name} abbrechen",
         st_busy="Dateien werden hochgeladen…", st_done="Alle Dateien hochgeladen.", st_failed="Einige Dateien wurden nicht hochgeladen. Erneut versuchen oder entfernen.",
         rej_type="notizen.docx ist keine PDF-, PNG- oder JPG-Datei.",
         files=_files(("rechnung-maerz-2026.pdf", "2,4 MB"), ("beleg-0412.png", "1,1 MB"), ("vertrag-unterschrieben.pdf", "8,7 MB")),
         **{"or": " oder hierher ziehen", "or_one": " oder hierher ziehen"})),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="المرفقات", choose="اختر ملفات", choose_one="اختر ملفًا", drop="أفلت الملفات لرفعها",
         hint="PDF أو PNG أو JPG، حتى 10 ميغابايت لكل ملف", disabled_hint="الرفع متوقف أثناء قفل هذه الفاتورة.",
         list_label="الملفات المرفوعة", failed="تعذّر الرفع", progress="{size} · {pct}٪", uploading="جارٍ رفع {name}",
         retry="إعادة المحاولة", retry_sr="إعادة المحاولة: {name}", remove="إزالة {name}", cancel="إلغاء رفع {name}",
         st_busy="جارٍ رفع الملفات…", st_done="تم رفع كل الملفات.", st_failed="تعذّر رفع بعض الملفات. أعد المحاولة أو أزلها.",
         rej_type="الملف notes.docx ليس PDF أو PNG أو JPG.",
         files=_files(("فاتورة-مارس-2026.pdf", "2.4 ميغابايت"), ("إيصال-0412.png", "1.1 ميغابايت"), ("عقد-موقع.pdf", "8.7 ميغابايت")),
         **{"or": " أو اسحبها إلى هنا", "or_one": " أو اسحبه إلى هنا"})),
]

CONTROLS = [
    dict(id="mode", name="Files", default="many", options=[
        dict(id="many", name="Many", m={}),
        dict(id="one", name="One", m=dict(mode="single"))]),
]

PARTS = [
    dict(id="icon", name="Icon", m=dict(icon_on=True), on=True),
    dict(id="list", name="File list", m=dict(list_on=True), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label and limits", "name the field and say what fits")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__zone", "__input", "")  # hover and focus show on the zone, not on the file buttons
ANATOMY_DEMO = dict(icon_on=True, list_on=True, rows=[dict(name="invoice-march-2026.pdf", size="2.4 MB", status="done"),
                                                      dict(name="receipt-0412.png", size="1.1 MB", status="uploading", pct=64),
                                                      dict(name="contract-signed.pdf", size="8.7 MB", status="failed")])
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__label": "left", "__zone": "left", "__icon": "top", "__hint": "right", "__file": "left", "__bar": "left", "__btn": "right"}
ANATOMY_PICK = {}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-upload.js composes the same way; tools/check.py compares the two."""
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
    """What render-upload.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(icon_on=True, list_on=True)


def _row(name, size, st="done", **k):
    return dict(name=name, size=size, status=st, **k)


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-name", title="Long file names", why="Real file names run to sixty characters, and cutting the end hides the one part people check: the extension and the version.",
         rule="Truncate the middle: the start of the name ellipsizes and the extension stays. Put the full name in the row's title and the buttons' names.",
         ms=[dict(ON, rows=[_row("northwind-procurement-agreement-signed-by-both-parties-final-v7.pdf", "3.8 MB")]),
             dict(ON, width="narrow", rows=[_row("quarterly-vendor-contract-renewal-with-legal-comments.pdf", "8.7 MB")])]),
    dict(id="many-files", title="Many files", why="A twenty-file import becomes a wall of rows that pushes the form's Save button off the screen.",
         rule="One row per file, newest last. Say the count in the status line, and past about eight rows let the list scroll inside a max height.",
         ms=[dict(ON, rows=[_row(f"receipt-04{n:02d}.png", f"{n % 3 + 1}.{n} MB") for n in range(1, 6)])]),
    dict(id="wrong-type", title="Wrong file type", why="The picker's accept filter is only a hint: drag and drop and “All files” both get past it.",
         rule="Check the type again when files arrive. Name the file and the types that fit, next to the zone, and link it to the input with aria-describedby.",
         ms=[dict(icon_on=True, rejected="notes.docx isn't a PDF, PNG or JPG.")]),
    dict(id="too-large", title="Too large", why="A 24 MB file that fails after a two-minute upload wastes the time and the data plan.",
         rule="Check the size before uploading and say the file's size and the limit, so people know how much to shrink it.",
         ms=[dict(icon_on=True, rejected="board-deck-final.pdf is 24 MB. Files can be up to 10 MB.")]),
    dict(id="partial-failure", title="Some files fail", why="When one of five uploads fails, a single “Upload failed” makes people redo all five.",
         rule="Give each file its own status. Keep the ones that worked, and mark only the failed row, in words and with an icon.",
         ms=[dict(ON, rows=[_row("invoice-march-2026.pdf", "2.4 MB"), _row("contract-signed.pdf", "8.7 MB", "failed"), _row("receipt-0412.png", "1.1 MB")])]),
    dict(id="retry", title="Retry, not start over", why="A failed upload that only offers Remove makes people find the file again.",
         rule="Failed rows offer Retry next to Remove. Name both with the file (“Retry contract-signed.pdf”) so a list of buttons can be told apart.",
         ms=[dict(ON, rows=[_row("contract-signed.pdf", "8.7 MB", "failed", error="Connection lost")])]),
    dict(id="cancel", title="Cancel an upload", why="A wrong 300 MB file can't be stopped if the only button appears after it finishes.",
         rule="While a file uploads its button cancels it (“Cancel upload of …”); once done the same place removes it.",
         ms=[dict(ON, rows=[_row("site-survey-video.mp4", "312 MB", "uploading", pct=12)])]),
    dict(id="translation", title="30% longer when translated", why="“Dateien auswählen oder hierher ziehen” is twice as long as “Choose files”, and fixed-width zones clip it.",
         rule="Let the call to action and the limits wrap; size the zone to its content, not to the English copy.",
         ms=[dict(CONTENT[1]["m"], **ON, phase="uploading")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the file icon, the name and the buttons swap sides.",
         rule="Grid and logical properties mirror the rows with dir=\"rtl\"; the extension still ends the name.",
         ms=[dict(CONTENT[2]["m"], **ON, phase="error")]),
    dict(id="touch", title="Phones have no drag", why="“Drag them here” on a phone describes something people can't do.",
         rule="On coarse pointers hide “or drag them here” and keep the button wording; a tap anywhere on the zone opens the picker, camera included.",
         ms=[dict(ON, touch=True, width="narrow")]),
    dict(id="announce", title="Progress for screen readers", why="A live region that reads every percent talks over everything else for a minute.",
         rule="The progress bar gives its value when someone moves to it. The status line says only the changes: uploading, all done, some failed.",
         ms=[dict(ON, phase="uploading"), dict(ON, phase="done")]),
    dict(id="keyboard", title="Keyboard reach", why="Drop zones built from a div can be dragged onto but never reached with Tab.",
         rule="Keep the native input, transparent over the zone: Tab lands on it, Enter or Space opens the picker, and the zone draws its focus ring.",
         ms=[dict(icon_on=True)]),
    dict(id="single", title="One file only", why="A multiple-file zone for a single avatar or contract invites a second file that then replaces the first.",
         rule="Drop multiple and say “Choose a file”; a new file replaces the old one, and the row says which one is kept.",
         ms=[dict(ON, mode="single")]),
    dict(id="disabled", title="When uploads are off", why="A dimmed zone with no reason sends people to support.",
         rule="Say why in the hint (“Uploads are off while this invoice is locked”), and keep files already uploaded visible.",
         ms=[dict(ON, disabled=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop fills and tints, so a Soft zone and the progress bar disappear.",
         rule="Under forced-colors: active draw the zone, each row and the bar with CanvasText borders and fill the bar with Highlight.",
         ms=[dict(ON, phase="uploading")]),
    dict(id="reduced-motion", title="Reduced motion", why="A bar that animates its width on every update is motion people asked their system to stop.",
         rule="Under prefers-reduced-motion: reduce the bar jumps to its value and the zone changes colour without a transition.",
         ms=[dict(ON, rows=[_row("receipt-0412.png", "1.1 MB", "uploading", pct=64)])]),
]

SPEC = dict(
    use=["Attaching files to a record: receipts, contracts, screenshots.",
         "Importing a file that starts a job: a CSV of contacts, a price list.",
         "Replacing one file: a logo, a signed agreement."],
    avoid=[("Picking a file that's already in the product", "a picker of existing items"),
           ("Pasting a short text or a link", "a text input"),
           ("A whole folder sync", "a desktop or cloud sync flow"),
           ("Huge media (over a few GB)", "a resumable uploader with background progress")],
    anatomy=[("Label", "__label", "Required", "Names the field; the input takes its name from it."),
             ("Drop zone", "__zone", "Required", "A label wrapping the transparent native input: click, tap, Tab or drop."),
             ("Limits", "__hint", "Required", "Accepted types and size limit, linked to the input with aria-describedby."),
             ("File row", "__file", "Optional", "Name, size or progress, and status in words for every file."),
             ("Progress", "__bar", "Optional", "A progress bar named “Uploading …” with its value."),
             ("Actions", "__btn", "Optional", "Retry, Cancel and Remove, each named with the file.")],
    keys=[("Tab", "Reaches the zone (the native input), then each file's buttons in order."),
          ("Enter or Space", "On the zone, opens the system file picker."),
          ("Enter or Space", "On Retry, Cancel or Remove, does that to its file.")],
    sr=[("The zone", "“Attachments, choose files or drag them here, PDF, PNG or JPG, up to 10 MB each, button”."),
        ("A rejected file", "The message is part of the description, and the input reports invalid."),
        ("While uploading", "The status line says “Uploading files…” once; the bar says “Uploading receipt-0412.png, 64%” when reached."),
        ("A failed row", "“Upload failed”, then “Retry contract-signed.pdf, button”.")],
    responsive=[("Width", "Fills its column up to 440px; rows keep the extension and buttons and ellipsize the name."),
                ("Phones", "“Or drag them here” is hidden on coarse pointers; the whole zone stays a tap target."),
                ("Zoom 200%", "The call to action and the limits wrap; rows grow taller, never wider."),
                ("High contrast", "CanvasText borders on the zone and rows, and a Highlight fill on the bar.")],
    dos=[(dict(ON, hint=" "), "Don't hide the limits until a file fails.",
          dict(ON), "Do say the types and size up front."),
         (dict(ON, rows=[_row("contract-signed.pdf", "8.7 MB", "failed", error="Error")]), "Don't fail without saying what to do.",
          dict(ON, rows=[_row("contract-signed.pdf", "8.7 MB", "failed", error="Connection lost")]), "Do offer Retry on the row."),
         (dict(icon_on=True, choose="Upload", touch=True), "Don't label it “Upload” alone.",
          dict(ON), "Do say what happens: choose or drop."),
         (dict(ON, rejected="Invalid file."), "Don't say “Invalid file”.",
          dict(ON, rejected="notes.docx isn't a PDF, PNG or JPG."), "Do name the file and what fits.")],
)
