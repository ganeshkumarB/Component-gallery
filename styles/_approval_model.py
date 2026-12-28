"""Approval chains, covered end to end: one anatomy, six looks, three sizes, seen by the person who decides or the one
who asked, every state a request goes through and the edge cases real sign-offs hit. Rendered by render() here and, in
the browser, by src/assets/js/render-approval.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="approval-{look}[ --s|--l]" aria-label="Approval for Team offsite" data-ug="approval" data-state="open" [dir]>
            <div __head><h3 __title>Team offsite</h3> <p __status role="status">Waiting for Mateo Ruiz</p></div>
            <ol __steps>
              <li __step data-is="approved">
                <span __face aria-hidden>PN<span __mark></span></span>
                <div __who><b __name>Priya Nair</b> <span __role>Team lead</span></div>
                <div __said><span __is>Approved</span> <span __when>Mon 09:12</span></div>
                [<p __note>Within the budget.</p>]
              </li>
              <li __step data-is="waiting" aria-current="step">…</li>
            </ol>
            <form __form>
              [<div __ask><label __field>What needs to change? <textarea __input name="reason"></textarea></label>
                          <label __field>Goes back to <span __pick><select __input name="to">…</select></span></label></div>]
              [<p __bad>…</p>]
              <div __acts><button __btn __back name="decision" value="back">Send back</button>
                          <button __btn __approve name="decision" value="approve">Approve</button></div>
            </form>
          </section>
The first step is the person who asked. data-is says where each step stands: sent, approved, waiting, next, returned,
declined or skipped; the mark, the line and the colours are drawn from it alone. Without approval.js the form posts
decision, reason and to; the script asks for the reason, moves the chain on and offers Undo.
"""
import importlib.util as _fu
from pathlib import Path as _FP

_fs = _fu.spec_from_file_location("_flat", _FP(__file__).with_name("_flat.py"))
_flat = _fu.module_from_spec(_fs)
_fs.loader.exec_module(_flat)
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
_ROW = [  # Path and Blocks: steps side by side
    ".{c}__steps { grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); }",
]
LOOKS = [
    dict(id="rail", name="Rail", family="Classic", rules=[
        ".{c} { padding: calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 18px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }"],
     note="The reference chain: people down one line, the line filled as far as it has got. Room for notes; the one for a request's own page."),
    dict(id="path", name="Path", family="Minimal", row=True, rules=_ROW + [
        ".{c}__step { grid-template-columns: minmax(0, 1fr); align-content: start; justify-items: center; gap: calc(8px * var(--_k)); padding: 0 4px; text-align: center; }",
        ".{c}__step:not(:last-child)::before { inset: calc(var(--_f) / 2 - 1px) calc(-50% + var(--_f) / 2 + 6px) auto calc(50% + var(--_f) / 2 + 6px); width: auto; height: 2px; }",
        ".{c}__said { grid-column: 1; justify-items: center; text-align: center; }  .{c}__note { grid-column: 1; }",
        ".{c}__form { display: grid; justify-items: center; }  .{c}__acts { justify-content: center; }  .{c}__head { justify-content: center; text-align: center; }  .{c}__status { text-align: center; }"],
     note="No box: the people stand side by side and the line runs between them. For the top of a page. On a phone it turns into a column."),
    dict(id="stack", name="Stack", family="Soft", rules=[
        ".{c} { padding: calc(18px * var(--_k)); border-radius: 24px; background: var(--bg-2, #f4f5f7); }  .{c}__head { padding-inline: calc(6px * var(--_k)); }",
        ".{c}__steps { gap: 8px; }",
        ".{c}__step { padding: calc(14px * var(--_k)) calc(16px * var(--_k)); border-radius: 16px; }  .{c}__step::before { display: none; }",
        ".{c}__step:not([data-is=\"next\"]) { background: var(--bg, #ffffff); }  .{c}__step[aria-current] { box-shadow: 0 0 0 1.5px var(--_run), 0 12px 24px -16px rgba(16, 24, 40, .4); }",
        ".{c}__btn { border-radius: 999px; }  .{c}__input { border-radius: 12px; }"],
     note="Each person on a card of their own, the current one lifted. Friendly, and easy to hit on a phone."),
    dict(id="night", name="Night", family="Dark", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a9abb4; --_line: #3a3d47; --_paper: #17181c; --_run: #8fb0ff; --_good: #47cd89; --_bad: #fda29b; --_wash: #262830; --_press: #8fb0ff; --_onpress: #10131a; --_edge: #7d8190; padding: calc(24px * var(--_k)); border-radius: 20px; background: #17181c; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08); }",
        ".{c}__step[aria-current] .{c}__face { box-shadow: 0 0 0 5px rgba(143, 176, 255, .18); }"],
     note="Always dark, with a glow round the person it waits on. For consoles, or to stand out on a light page."),
    dict(id="ledger", plain=True, name="Ledger", family="Editorial", rules=[
        ".{c} { border-block: 2px solid var(--fg, #111318); padding-block: calc(16px * var(--_k)) calc(14px * var(--_k)); }",
        ".{c}__title { font-size: calc(22px * var(--_fk)); line-height: 28px; letter-spacing: -.02em; }",
        ".{c}__steps { counter-reset: n; border-block-start: 1px solid var(--fg, #111318); }",
        ".{c}__steps .{c}__step { counter-increment: n; grid-template-columns: 24px minmax(0, 1fr) auto; padding-block: calc(14px * var(--_k)); border-block-end: 1px solid var(--_line); }  .{c}__step::before { display: none; }",
        ".{c}__step .{c}__face, .{c}__step[data-is=\"next\"] .{c}__face { width: auto; height: auto; background: none; color: var(--_muted); font-size: 0; }  .{c}__face::before { content: counter(n); font-size: calc(14px * var(--_fk)); font-weight: 500; }  .{c}__mark { display: none; }",
        ".{c}__is { font-weight: 600; }  .{c}__btn { border-radius: 2px; }  .{c}__input { border-radius: 2px; }"],
     note="A numbered signature sheet: rules and words, no pictures. For contracts, policies and anything that gets printed."),
    dict(id="blocks", plain=True, name="Blocks", family="Bold", row=True, rules=_ROW + [
        ".{c}__steps { gap: 0; }  .{c}__step::before { display: none; }",
        ".{c}__step { --_n: calc(14px * var(--_k)); --_ink: var(--_fg); grid-template-columns: minmax(0, 1fr); align-content: start; gap: 6px; margin-inline-end: -8px; padding: calc(14px * var(--_k)) calc(16px * var(--_k)) calc(14px * var(--_k)) calc(28px * var(--_k)); background: var(--bg-2, #f4f5f7); color: var(--_ink); clip-path: polygon(0 0, calc(100% - var(--_n)) 0, 100% 50%, calc(100% - var(--_n)) 100%, 0 100%, var(--_n) 50%); }",
        ".{c}__step:first-child { padding-inline-start: calc(18px * var(--_k)); clip-path: polygon(0 0, calc(100% - var(--_n)) 0, 100% 50%, calc(100% - var(--_n)) 100%, 0 100%); }  .{c}__step:last-child { margin-inline-end: 0; clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%, var(--_n) 50%); }",
        ".{c}:dir(rtl) .{c}__step { clip-path: polygon(100% 0, var(--_n) 0, 0 50%, var(--_n) 100%, 100% 100%, calc(100% - var(--_n)) 50%); }  .{c}:dir(rtl) .{c}__step:first-child { clip-path: polygon(100% 0, var(--_n) 0, 0 50%, var(--_n) 100%, 100% 100%); }  .{c}:dir(rtl) .{c}__step:last-child { clip-path: polygon(100% 0, 0 0, 0 100%, 100% 100%, calc(100% - var(--_n)) 50%); }",
        ".{c}__face { display: none; }  .{c}__said { grid-column: 1; justify-items: start; text-align: start; }  .{c}__note { grid-column: 1; }",
        ".{c}__step:is([data-is=\"approved\"], [data-is=\"sent\"]) { --_muted: color-mix(in srgb, var(--muted, #666e7b) 60%, var(--_fg)); background: color-mix(in srgb, var(--_good) 14%, var(--bg, #ffffff)); }  .{c}__step[aria-current] { --_ink: var(--on-accent, #ffffff); --_muted: var(--on-accent, #ffffff); --_run: var(--on-accent, #ffffff); background: var(--accent, #2f62e8); }  .{c}__step:is([data-is=\"returned\"], [data-is=\"declined\"]) { --_muted: color-mix(in srgb, var(--muted, #666e7b) 60%, var(--_fg)); background: color-mix(in srgb, var(--_bad) 14%, var(--bg, #ffffff)); }"],
     note="Wide arrows, filled as the request moves on. Seen from across a room; best with three to five steps. They stack on a phone."),
]
FAMILIES = ["Classic", "Minimal", "Soft", "Dark", "Editorial", "Bold"]


def look_css(L):
    c = f"approval-{L['id']}"
    done = f'.{c}__step:is([data-is="approved"], [data-is="sent"])'
    bad = f'.{c}__step:is([data-is="returned"], [data-is="declined"])'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); --_paper: var(--bg, #ffffff); --_run: color-mix(in srgb, var(--accent, #2f62e8) 90%, var(--fg, #111318)); --_good: var(--success, #067647); --_bad: var(--danger, #b42318); --_wash: var(--bg-2, #f4f5f7); --_press: var(--accent, #2f62e8); --_onpress: var(--on-accent, #ffffff); --_edge: var(--muted, #666e7b); --_f: calc(36px * var(--_k)); "
        f"container-type: inline-size; box-sizing: border-box; width: 100%; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; text-align: start; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 16px; margin-block-end: calc(22px * var(--_k)); }}",
        f".{c}__title {{ margin: 0; font-size: calc(17px * var(--_fk)); font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        f".{c}__status {{ margin: 0; color: var(--_muted); }}",
        f".{c}__steps {{ display: grid; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__step {{ position: relative; display: grid; grid-template-columns: var(--_f) minmax(0, 1fr) auto; align-items: start; gap: 0 calc(12px * var(--_k)); padding-block-end: calc(24px * var(--_k)); }}  .{c}__step:last-child {{ padding-block-end: 0; }}",
        # the line to the next person: filled once this one has let it through
        f".{c}__step:not(:last-child)::before {{ content: \"\"; position: absolute; inset-block: calc(var(--_f) + 4px) 4px; inset-inline-start: calc(var(--_f) / 2 - 1px); width: 2px; border-radius: 2px; background: var(--_line); transition: background-color .25s; }}  {done}:not(:last-child)::before {{ background: var(--_good); }}",
        f".{c}__face {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: var(--_f); height: var(--_f); border-radius: 50%; background: color-mix(in srgb, var(--_fg) 9%, var(--_paper)); color: var(--_fg); font-size: calc(12.5px * var(--_fk)); font-weight: 600; }}  .{c}__step[data-is=\"next\"] .{c}__face {{ background: var(--_wash); color: var(--_muted); }}",
        # the mark: a tick, a dot, an exclamation mark or a dash, from data-is alone; the words say the same
        f".{c}__mark {{ position: absolute; inset-block-end: -3px; inset-inline-end: -3px; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--_paper); border-radius: 50%; background: var(--_run); color: var(--_paper); font-size: 11px; font-weight: 700; line-height: 1; }}  .{c}__step[data-is=\"next\"] .{c}__mark {{ display: none; }}",
        f"{done} .{c}__mark {{ background: var(--_good); }}  {done} .{c}__mark::before {{ content: \"\"; width: 3px; height: 6px; margin-block-start: -2px; border: solid currentColor; border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); }}",
        f"{bad} .{c}__mark {{ background: var(--_bad); }}  {bad} .{c}__mark::before {{ content: \"!\"; }}  .{c}__step[aria-current] .{c}__mark::before {{ content: \"\"; width: 5px; height: 5px; border-radius: 50%; background: currentColor; }}  .{c}__step[data-is=\"skipped\"] .{c}__mark {{ background: var(--_muted); }}  .{c}__step[data-is=\"skipped\"] .{c}__mark::before {{ content: \"\"; width: 7px; height: 1.5px; background: currentColor; }}",
        f".{c}__who {{ min-width: 0; }}  .{c}__name {{ display: block; font-weight: 600; overflow-wrap: anywhere; }}  .{c}__step[data-is=\"next\"] .{c}__name {{ font-weight: 500; }}  .{c}__role, .{c}__when {{ display: block; color: var(--_muted); font-size: calc(13px * var(--_fk)); }}",
        f".{c}__said {{ display: grid; justify-items: end; text-align: end; }}  .{c}__is {{ color: var(--_muted); }}  {done} .{c}__is {{ color: var(--_good); }}  .{c}__step[aria-current] .{c}__is {{ color: var(--_run); font-weight: 600; }}  {bad} .{c}__is {{ color: var(--_bad); font-weight: 600; }}",
        # what each person did reads as a soft pill; the Ledger's plain words and the Blocks' own colours keep theirs
        *([] if L.get("plain") else [f".{c}__said {{ row-gap: 3px; }}  :is({done}, {bad}, .{c}__step[aria-current]) .{c}__is {{ padding: 2px 10px; border-radius: 999px; background: color-mix(in srgb, var(--_st) 12%, var(--_paper)); color: color-mix(in srgb, var(--_st) 80%, var(--_fg)); font-size: calc(12.5px * var(--_fk)); font-weight: 600; line-height: 18px; white-space: nowrap; }}  {done} {{ --_st: var(--_good); }}  {bad} {{ --_st: var(--_bad); }}  .{c}__step[aria-current] {{ --_st: var(--_run); }}"]),
        f".{c}__note {{ grid-column: 2 / -1; margin: 8px 0 0; padding-inline-start: 12px; border-inline-start: 2px solid var(--_line); overflow-wrap: anywhere; text-align: start; }}",
        f".{c}__form {{ margin-block-start: calc(22px * var(--_k)); }}  .{c}__ask {{ display: grid; gap: 12px; box-sizing: border-box; width: 100%; margin-block-end: 14px; text-align: start; }}  .{c}__ask[hidden] {{ display: none; }}",
        f".{c}__field {{ display: grid; gap: 6px; font-weight: 500; }}  .{c}__input {{ box-sizing: border-box; width: 100%; min-height: 40px; padding: 9px 12px; border: 1px solid var(--_edge); border-radius: 10px; background: var(--_paper); color: var(--_fg); font: inherit; font-weight: 400; resize: vertical; }}",
        f".{c}__input:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 1px; }}",
        f".{c}__input[aria-invalid=\"true\"] {{ border-color: var(--_bad); }}",
        f".{c}__pick {{ position: relative; display: block; }}  .{c}__pick .{c}__input {{ padding-inline-end: 34px; appearance: none; cursor: pointer; }}  .{c}__pick::after {{ content: \"\"; position: absolute; inset-block-start: 14px; inset-inline-end: 15px; width: 7px; height: 7px; border: solid var(--_muted); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); pointer-events: none; }}",
        f".{c}__bad {{ margin: 0 0 12px; color: var(--_bad); font-weight: 500; text-align: start; }}  .{c}__bad[hidden] {{ display: none; }}",
        f".{c}__acts {{ display: flex; flex-wrap: wrap; justify-content: end; gap: 8px; min-height: calc(40px * var(--_k)); }}",
        f".{c}__btn {{ box-sizing: border-box; white-space: nowrap; min-height: calc(40px * var(--_k)); padding: 0 calc(16px * var(--_k)); border: 1px solid var(--_edge); border-radius: 10px; background: none; color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s, transform .15s; }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--_fg) 8%, transparent); }}",
        f".{c}__btn:active {{ transform: translateY(1px); }}",
        f".{c}__btn:focus-visible {{ outline: 2px solid var(--_run); outline-offset: 2px; }}",
        f".{c}__approve {{ border-color: transparent; background: var(--_press); color: var(--_onpress); }}",
        f".{c}__approve:hover {{ background: color-mix(in srgb, var(--_press) 88%, var(--_fg)); }}",
        f".{c}__btn[aria-disabled=\"true\"] {{ opacity: .55; cursor: default; transform: none; }}  .{c}__btn[hidden] {{ display: none; }}",
        f".{c}--s {{ --_k: calc(.86 * var(--density, 1)); --_fk: .93; }}  .{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.07; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    small = f".{c}__acts {{ justify-content: stretch; }} .{c}__btn {{ flex: 1 1 0; min-height: 44px; }}"
    if L["id"] == "path":
        small += (f" .{c}__steps {{ grid-auto-flow: row; }} .{c}__step {{ grid-template-columns: var(--_f) minmax(0, 1fr) auto; justify-items: start; gap: 0 12px; padding: 0 0 20px; text-align: start; }} .{c}__step:not(:last-child)::before {{ inset: calc(var(--_f) + 4px) auto 4px calc(var(--_f) / 2 - 1px); width: 2px; height: auto; }}"
                  f" .{c}:dir(rtl) .{c}__step:not(:last-child)::before {{ inset: calc(var(--_f) + 4px) calc(var(--_f) / 2 - 1px) 4px auto; }} .{c}__said {{ grid-column: auto; justify-self: end; justify-items: end; text-align: end; }} .{c}__note {{ grid-column: 2 / -1; }} .{c}__form {{ display: block; justify-items: normal; }} .{c}__head {{ justify-content: space-between; text-align: start; }} .{c}__status {{ text-align: start; }}")
    if L["id"] == "blocks":
        small += (f" .{c}__steps {{ grid-auto-flow: row; gap: 4px; }} .{c} .{c}__step {{ grid-template-columns: minmax(0, 1fr) auto; margin: 0; padding: 12px 14px; border-radius: 8px; clip-path: none; }} .{c}__said {{ grid-column: auto; justify-items: end; text-align: end; }} .{c}__note {{ grid-column: 1 / -1; }}")
    lines += [
        f"@container (max-width: {'519' if L.get('row') else '379'}px) {{ {small} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__step::before, .{c}__btn {{ transition: none; transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__face, .{c}__mark, .{c}__is, .{c}__btn {{ border: 1px solid CanvasText; }} .{c}__step[aria-current] {{ outline: 2px solid Highlight; outline-offset: 2px; }} .{c}__step::before {{ background: CanvasText; }} .{c}__btn:focus-visible, .{c}__input:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
def _st(name, role, ini, is_, word, when="", note=""):
    return dict(name=name, role=role, ini=ini, note=note, when=when, word=word, **{"is": is_})


_ASK = _st("Aiko Tanaka", "Asked for it", "AT", "sent", "Sent", "Mon 08:40")
_LEAD = _st("Priya Nair", "Team lead", "PN", "approved", "Approved", "Mon 09:12")
_MAN = _st("Mateo Ruiz", "Manager", "MR", "waiting", "Waiting", "Since Mon")
_FIN = _st("Jonas Weber", "Finance", "JW", "next", "Next")

BASE = dict(
    title="Team offsite, £4,800", state="open", status="Waiting for Mateo Ruiz", steps=[_ASK, _LEAD, _MAN, _FIN], me="approver",
    approve="Approve", back="Send back", remind="Send a reminder", withdraw="Withdraw", undo="Undo", cancel="Cancel",
    q_why="What needs to change?", q_to="Goes back to", why="", bad="", asking=False, busy="", undo_on=False, note_on=True,
)


def render(look, m, uid="approval"):
    """HTML for one chain in one state. m is BASE updated with the size, who is looking, the steps, state and parts."""
    m = {**BASE, **m}
    e = _h.escape
    c = f"approval-{look['id']}"
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', f'aria-label="{e(m["title"])}"', 'data-ug="approval"', f'data-state="{m["state"]}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<section {" ".join(attrs)}>', f'  <div class="{c}__head">', f'    <h3 class="{c}__title">{e(m["title"])}</h3>', f'    <p class="{c}__status" role="status">{e(m["status"])}</p>', "  </div>",
           f'  <ol class="{c}__steps">']
    for s in m["steps"]:
        now = ' aria-current="step"' if s["is"] == "waiting" else ""
        when = f' <span class="{c}__when">{e(s["when"])}</span>' if s["when"] else ""
        out.append(f'    <li class="{c}__step" data-is="{s["is"]}"{now}>')
        out.append(f'      <span class="{c}__face" aria-hidden="true">{e(s["ini"])}<span class="{c}__mark"></span></span>')
        out.append(f'      <div class="{c}__who"><b class="{c}__name">{e(s["name"])}</b> <span class="{c}__role">{e(s["role"])}</span></div>')
        out.append(f'      <div class="{c}__said"><span class="{c}__is">{e(s["word"])}</span>{when}</div>')
        if s["note"] and m.get("note_on"):
            out.append(f'      <p class="{c}__note">{e(s["note"])}</p>')
        out.append("    </li>")
    out.append("  </ol>")
    btn = lambda part, value, text, off="": f'      <button class="{c}__btn {c}__{part}" type="submit" name="decision" value="{value}"{off}>{e(text)}</button>'
    acts = []
    dis = lambda k: ' aria-disabled="true"' if m["busy"] in (k, "all") else ""
    if m["undo_on"]:
        acts.append(btn("undo", "undo", m["undo"]))
    elif m["state"] == "open" and m["me"] == "approver":
        acts += [btn("cancel", "cancel", m["cancel"]), btn("back", "back", m["back"])] if m["asking"] else [btn("back", "back", m["back"], dis("back")), btn("approve", "approve", m["approve"], dis("approve"))]
    elif m["state"] == "open" and m["me"] == "asker":
        acts += [btn("withdraw", "withdraw", m["withdraw"], dis("withdraw")), btn("remind", "remind", m["remind"], dis("remind"))]
    if acts:
        out.append(f'  <form class="{c}__form">')
        if m["asking"]:
            wrong = ' aria-invalid="true"' if m["bad"] else ""
            opts = "".join(f'<option>{e(s["name"])}</option>' for s in m["steps"] if s["is"] in ("sent", "approved"))
            out += [f'    <div class="{c}__ask">',
                    f'      <label class="{c}__field">{e(m["q_why"])} <textarea class="{c}__input" name="reason" rows="2"{wrong}>{e(m["why"])}</textarea></label>',
                    f'      <label class="{c}__field">{e(m["q_to"])} <span class="{c}__pick"><select class="{c}__input" name="to">{opts}</select></span></label>',
                    "    </div>"]
        if m["bad"]:
            out.append(f'    <p class="{c}__bad" role="alert">{e(m["bad"])}</p>')
        out += [f'    <div class="{c}__acts">'] + acts + ["    </div>", "  </form>"]
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The chain has a name, says in words where it stands, and so does every step and every button."""
    steps = _re.findall(r"<li .*?</li>", html, _re.S)
    return (_re.search(r'<section [^>]*aria-label="[^"]+"', html) is not None and _re.search(r'__status" role="status">[^<]+', html) is not None
            and all(_re.search(r'__is">[^<]+<', s) and _re.search(r'__name">[^<]+<', s) for s in steps)
            and html.count('aria-current="step"') <= 1 and all(b.strip() for b in _re.findall(r"<button [^>]*>(.*?)</button>", html)))


REQUIRED_CSS = ("__face", "__mark", "__name", "__is", "__note", "__btn", "__approve", "__input", ":hover", "focus-visible", ":active", 'aria-disabled="true"', 'aria-invalid="true"',
                'data-is="next"', '[aria-current]', 'data-is="returned"', 'data-is="skipped"', "--s ", "--l ", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
_OK = lambda s, when="Just now", note="": {**s, "is": "approved", "word": "Approved", "when": when, "note": note}
_ALL = [_ASK, _LEAD, _OK(_MAN, "Tue 10:05"), _OK(_FIN, "Tue 14:30")]
_BACK = [{**_ASK, "is": "waiting", "word": "To change", "when": "Since just now"}, {**_LEAD, "is": "next", "word": "Next", "when": ""}, {**_MAN, "is": "returned", "word": "Sent back", "when": "Just now", "note": "Please split travel and rooms."}, _FIN]
STATES = [
    dict(id="default", name="Waiting", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="saving", name="Saving", m=dict(busy="all", status="Approving…")),
    dict(id="passed", name="Passed on", m=dict(steps=[_ASK, _LEAD, _OK(_MAN), {**_FIN, "is": "waiting", "word": "Waiting", "when": "Since just now"}], status="Waiting for Jonas Weber", undo_on=True)),
    dict(id="asking", name="Sending back", m=dict(asking=True, why="Please split travel and rooms.")),
    dict(id="reason", name="Reason missing", m=dict(asking=True, bad="Say what needs to change.")),
    dict(id="returned", name="Sent back", m=dict(steps=_BACK, status="Sent back to Aiko Tanaka", undo_on=True)),
    dict(id="approved", name="Approved", m=dict(state="approved", steps=_ALL, status="Approved by everyone")),
    dict(id="declined", name="Declined", m=dict(state="declined", steps=[_ASK, _LEAD, {**_MAN, "is": "declined", "word": "Declined", "when": "Tue 10:05", "note": "No offsites this quarter."}, {**_FIN, "is": "skipped", "word": "Not needed"}], status="Declined by Mateo Ruiz")),
    dict(id="failed", name="Failed", m=dict(bad="Not approved: you’re offline. Try again.")),
]
PARITY_STATES = ("default", "passed", "reason", "returned", "declined")

CONTENT = [
    dict(id="long", name="Long names and notes", m=dict(title="Offsite for the whole product team in Lisbon, travel and rooms, £14,800", status="Waiting for Maximiliane von Hohenstein-Ruiz", steps=[
        _ASK, {**_LEAD, "note": "Within the budget. Rooms are held until Friday, so an answer before then keeps the price."},
        {**_MAN, "name": "Maximiliane von Hohenstein-Ruiz", "role": "Head of regional operations and planning", "ini": "MH"}, _FIN])),
    dict(id="translated", name="Translated (+30%)", m=dict(title="Teamausflug, 4.800 £", status="Wartet auf Mateo Ruiz", approve="Genehmigen", back="Zurücksenden", remind="Erinnerung senden", withdraw="Zurückziehen", undo="Rückgängig", cancel="Abbrechen", q_why="Was muss geändert werden?", q_to="Geht zurück an", steps=[
        {**_ASK, "role": "Antragstellerin", "word": "Eingereicht", "when": "Mo 08:40"}, {**_LEAD, "role": "Teamleitung", "word": "Genehmigt", "when": "Mo 09:12"},
        {**_MAN, "role": "Abteilungsleitung", "word": "Ausstehend", "when": "Seit Mo"}, {**_FIN, "role": "Finanzabteilung", "word": "Danach"}])),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", title="رحلة الفريق", status="بانتظار ماتيو رويز", approve="موافقة", back="إعادة", remind="إرسال تذكير", withdraw="سحب", undo="تراجع", cancel="إلغاء", q_why="ما الذي يجب تغييره؟", q_to="يعود إلى", steps=[
        _st("أيكو تاناكا", "مقدمة الطلب", "أت", "sent", "أُرسل", "الاثنين"), _st("بريا ناير", "قائدة الفريق", "بن", "approved", "تمت الموافقة", "الاثنين"),
        _st("ماتيو رويز", "المدير", "مر", "waiting", "قيد الانتظار", "منذ الاثنين"), _st("يوناس فيبر", "المالية", "يف", "next", "التالي")])),
]

CONTROLS = [
    dict(id="me", name="Seen by", default="approver", options=[
        dict(id="approver", name="Who decides", m={}),
        dict(id="asker", name="Who asked", m=dict(me="asker")),
        dict(id="viewer", name="Anyone else", m=dict(me="viewer"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]
PARTS = [dict(id="note", name="Notes", m=dict(note_on=True), off=dict(note_on=False), on=True)]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="approval.js", parts=["*"], required=True,
          note="Without the script the chain reads the same and its buttons send the form with decision=approve or decision=back. Nothing is sent from this page. Asking for the reason, moving the chain on, Undo and reminders need",
          facts="asks for a reason before sending back, moves the chain on, offers Undo, and fires a ug:approval event for your code to answer")
LOCKED = ("People and status", "say who has it now")
WIDTH_LABEL = "Available width"
ANATOMY_DEMO = dict(steps=[_ASK, {**_LEAD, "note": "Within the budget."}, _MAN, _FIN])
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__status": "top", "__face": "left", "__name": "top", "__is": "right", "__note": "right", "__approve": "right"}
ANATOMY_PICK = {"__face": 0, "__name": 0, "__is": 2}
FORCE_FIRST = ("__approve", "__approve", "")   # hover and focus are shown on Approve


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-approval.js composes the same way; tools/check.py compares the two."""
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
    """What render-approval.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ST = {s["id"]: s["m"] for s in STATES}
_E = lambda id, title, why, rule, *ms, **kw: dict(id=id, title=title, why=why, rule=rule, ms=list(ms), **{"wide": True, **kw})
EDGES = [
    _E("who-now", "Who has it now?", "“Pending” sends people asking around the office.", "Name the person, and say since when.", {}),
    _E("reason", "Sent back without a reason", "The request returns and nobody knows what to fix.", "Ask for the reason first. Keep it on the step for everyone to read.", _ST["reason"]),
    _E("where-back", "Where does it go back to?", "Sent back to the start, every approval so far is thrown away.", "Let the person choose: whoever asked, or an earlier approver. Steps after that are asked again.", dict(_ST["asking"])),
    _E("returned", "After it is sent back", "The chain looks finished, though someone has to act.", "Show who sent it back and why, and move “waiting” to the person who changes it.", dict(steps=_BACK, status="Sent back to Aiko Tanaka", me="viewer")),
    _E("undo", "Approved by mistake", "Approve is one click, and the next person is told at once.", "Offer Undo for ten seconds, and tell the next person only after that.", _ST["passed"]),
    _E("any-of", "Any one of several", "Three people in Finance can sign. A list of three looks like three signatures.", "One step for the group, with how many are needed. Name who signed once it is done.",
       dict(steps=[_ASK, _LEAD, {**_MAN, "name": "Finance", "role": "Any 1 of 3 people", "ini": "3"}, {**_FIN, "role": "Director"}], status="Waiting for Finance")),
    _E("both", "Two at the same time", "Legal and Security don’t wait for each other, but a chain says they do.", "One step for both, with how many have signed.",
       dict(steps=[_ASK, _LEAD, {**_MAN, "name": "Legal and Security", "role": "Legal signed, Security to go", "ini": "2", "word": "1 of 2", "when": "Since Mon"}, _FIN], status="Waiting for Security")),
    _E("away", "The approver is away", "The request sits for two weeks and nobody notices.", "Hand it to the stand-in and name both.",
       dict(steps=[_ASK, _LEAD, {**_MAN, "name": "Amara Okafor", "ini": "AO", "role": "For Mateo Ruiz, away until 12 June"}, _FIN], status="Waiting for Amara Okafor", me="viewer")),
    _E("same-person", "The same person twice", "Someone asks and also approves, or approves at two steps.", "Skip the step and say why. Never let people approve their own request silently.",
       dict(steps=[_ASK, {**_LEAD, "name": "Aiko Tanaka", "ini": "AT", "is": "skipped", "word": "Skipped", "when": "", "note": "Aiko can’t approve their own request."}, _MAN, _FIN])),
    _E("late", "Waiting too long", "Day nine looks the same as day one.", "Say how long, and let whoever asked send a reminder.",
       dict(steps=[_ASK, _LEAD, {**_MAN, "when": "For 9 days"}, _FIN], me="asker", status="Waiting for Mateo Ruiz, 9 days")),
    _E("reminded", "Reminding again and again", "Five reminders in an hour help nobody.", "One a day. After it is sent, the button says when it can be sent again.", dict(me="asker", remind="Reminded today", busy="remind")),
    _E("changed", "Changed after it was approved", "£4,800 was approved. Then someone makes it £9,800.", "A change to the amount or the terms asks everyone again. Say so on the steps.",
       dict(title="Team offsite, £9,800", steps=[{**_ASK, "when": "Changed Tue 11:20"}, {**_LEAD, "is": "waiting", "word": "Asked again", "when": "Since Tue"}, {**_MAN, "is": "next", "word": "Next", "when": ""}, _FIN], status="Waiting for Priya Nair")),
    _E("someone-first", "Someone was faster", "Two managers open the same request. The second press does nothing, or approves twice.", "Say who decided, and show the chain as it is now.",
       dict(steps=[_ASK, _LEAD, _OK(_MAN, "1 minute ago"), {**_FIN, "is": "waiting", "word": "Waiting", "when": "Since just now"}], status="Mateo Ruiz approved this a minute ago", me="viewer")),
    _E("no-right", "Not your turn", "A grey Approve doesn’t say why it is grey.", "Leave the buttons out. The status already says who it waits on.", dict(me="viewer")),
    _E("failed", "It didn’t go through", "The button springs back and the person thinks it is approved.", "Keep the step as it was and say it is not approved.", _ST["failed"]),
    _E("many", "Nine steps", "A long chain pushes the decision off the screen.", "Fold what is done into one step. Six is the most a row can hold; use a column.",
       dict(steps=[_ASK, {**_LEAD, "name": "6 approvals", "role": "Priya Nair to Hana Mori", "ini": "6", "when": "Mon to Wed"}, _MAN, _FIN])),
    _E("long-text", "Long names and notes", "Titles are long, and people explain themselves.", "Names and notes wrap. Nothing is cut.", dict(CONTENT[0]["m"])),
    _E("translation", "30% longer when translated", "“Send back” is “Zurücksenden”.", "Buttons are as wide as their words and share the row on a phone.", dict(CONTENT[1]["m"])),
    _E("rtl", "Right to left", "The first person stands on the right.", "Set dir. The line, the arrows and the buttons follow.", dict(CONTENT[2]["m"])),
    _E("narrow", "On a phone", "Four people don’t fit side by side at 320px.", "The row turns into a column, and the buttons are 44px tall.", dict(width="narrow"), wide=False),
    _E("forced-colors", "High contrast", "Green, blue and red all turn into one colour.", "Every step says its state in words, and the current one gets an outline.", {}),
]

SPEC = dict(
    use=["A request that people sign one after another.",
         "Showing who has it now, and who had it before.",
         "Approving or sending back in the same place."],
    avoid=[("Steps one person fills in", "a stepper"),
           ("Everything that ever happened", "a timeline"),
           ("Many requests at once", "a table with a bulk action bar"),
           ("Work that moves freely", "a board")],
    anatomy=[("Status", "__status", "Required", "Who has it now. Read out when it changes."),
             ("Face", "__face", "Required", "Initials or a photo, with a mark for the state. Decoration: the words say the same."),
             ("Person", "__name", "Required", "A name and why they are in the chain."),
             ("State", "__is", "Required", "Sent, Approved, Waiting, Next, Sent back, Declined or Skipped, with the time."),
             ("Note", "__note", "Optional", "What the person wrote when they decided."),
             ("Decision", "__approve", "Optional", "Only for the person it waits on.")],
    keys=[("Tab", "To Send back, then Approve."),
          ("Enter / Space", "Presses the focused button. Approve moves the focus to Undo."),
          ("Esc", "Closes the reason and goes back to Send back. The text is kept.")],
    sr=[("The chain", "“List, 4 items. Priya Nair, Team lead, Approved, Mon 09:12.”"),
        ("The current step", "“Current step. Mateo Ruiz, Manager, Waiting, Since Mon.”"),
        ("After Approve", "“Waiting for Jonas Weber.”"),
        ("Reason missing", "“Say what needs to change”, and the focus is in the field.")],
    responsive=[("Path and Blocks", "Side by side from 520px, a column below that."),
                ("Rail, Stack, Night, Ledger", "A column at every width."),
                ("Phones", "The buttons share the row, 44px tall."),
                ("Zoom 200%", "The row turns into a column. Nothing is cut."),
                ("Print", "Ledger prints as a signature sheet.")],
    dos=[(dict(status="Pending", steps=[_ASK, _LEAD, {**_MAN, "word": "Pending", "when": ""}, _FIN]), "Don’t only say it is pending.",
          {}, "Do say who has it, and since when."),
         (dict(steps=[{**_ASK}, {**_LEAD}, {**_MAN, "is": "returned", "word": "Rejected", "when": ""}, _FIN], status="Rejected", me="viewer"), "Don’t reject without a reason.",
          dict(steps=_BACK, status="Sent back to Aiko Tanaka", me="viewer"), "Do say what to change, and whose turn it is."),
         (dict(busy="all", me="approver"), "Don’t show grey buttons to people who can’t decide.",
          dict(me="viewer"), "Do leave them out.")],
)
