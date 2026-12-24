"""Cookie consent, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_consent_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.

The component exists to show consent without dark patterns: Reject all and Accept all are the same button twice, every
optional category starts off, necessary cookies are a line of text, the banner is a region and never a wall, and a
status line says what was saved. consent.js opens the preferences as a dialog, says the result and fires "ug:consent"
with the categories. It sets no cookie and stores nothing: that is the site's job. Without it the buttons post a form
and the preferences open in a native <details>.

The patterns share the looks' CSS (MODEL.look_css) and keep only the rules for the parts they use (_trim)."""
import importlib.util as _u
import re as _re
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_consent_model", _P(__file__).with_name("_consent_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="consent",
    name="Cookie consent",
    short="Consent",
    prefix="consent",
    blurb="Consent without dark patterns: Reject and Accept as equal buttons, every switch off to start, a banner that never blocks the page, and a way to change your mind.",
    families=MODEL.FAMILIES + ["Pattern"],
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "cookies", "consent", "privacy", "banner"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_B = MODEL.BASE
_esc = MODEL.esc
_icon = MODEL.icon


def _trim(css, html, drop=(), wrapper=""):
    """A pattern uses some of the anatomy: keep the rules whose parts are in its markup, and drop the rest.
    drop: selectors holding one of these go too. wrapper: the root is a plain wrapper, not the consent surface, so the
    high-contrast border the looks give their root is left out."""
    have = {x.split("--")[0] for cls in _re.findall(r'class="([^"]*)"', html) for x in cls.split()}

    def ok(sel, at):
        if any(d in sel for d in drop) or (at and sel == wrapper):
            return False
        return all(t.split("--")[0] in have for t in _re.findall(r"\.([A-Za-z0-9_-]+)", sel) if "__" in t)

    def rules(text, at=False):
        out = []
        for sel, body in _re.findall(r"([^{}]+)\{([^{}]*)\}", text):
            sels = [s.strip() for s in sel.split(",") if ok(s.strip(), at)]
            if sels:
                out.append(f"{', '.join(sels)} {{{body}}}")
        return " ".join(out)

    lines = []
    for line in css.split("\n"):
        at = _re.match(r"^(@[^{]+)\{\s*(.*)\}\s*$", line)
        kept = rules(at.group(2), True) if at else rules(line)
        if kept:
            lines.append(f"{at.group(1)}{{ {kept} }}" if at else kept)
    return "\n".join(lines)


def _link(c, part, weight=600, more=""):
    """A text link that is tall enough to press: the footer's links and the way into the preferences."""
    s = f".{c}__{part}"
    return [f"{s} {{ display: inline-flex; align-items: center; min-height: max(36px, calc(40px * var(--_k))); border-radius: 4px; color: var(--_fg); font-weight: {weight}; "
            f"text-decoration: underline; text-underline-offset: 3px; {more}}}",
            f"{s}:hover {{ text-decoration-thickness: 2px; }}",
            f"{s}:active {{ color: var(--_mut); }}",
            f"{s}:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
            f"@media (pointer: coarse) {{ {s} {{ min-height: 44px; }} }}",
            f"@media (forced-colors: active) {{ {s}:focus-visible {{ outline-color: Highlight; }} }}"]


def _cats(c, uid, pad):
    """The categories as the looks write them: Necessary as text, every optional one a switch that starts off."""
    out = [f'{pad}<li class="{c}__cat">',
           f'{pad}  <p class="{c}__row {c}__row--fixed"><span class="{c}__name">{_esc(_B["necessary"])}</span><span class="{c}__always">{_esc(_B["always"])}</span></p>',
           f'{pad}  <p class="{c}__desc">{_esc(_B["necessary_text"])}</p>',
           f"{pad}</li>"]
    for key, name, text in _B["cats"]:
        out += [f'{pad}<li class="{c}__cat">',
                f'{pad}  <label class="{c}__row"><span class="{c}__name">{_esc(name)}</span><input class="{c}__input" type="checkbox" role="switch" name="cookies" value="{key}" '
                f'aria-describedby="{uid}-{key}"><span class="{c}__track" aria-hidden="true"><span class="{c}__thumb"></span></span></label>',
                f'{pad}  <p class="{c}__desc" id="{uid}-{key}">{_esc(text)}</p>',
                f"{pad}</li>"]
    return "\n".join(out)


def _dialog(c, uid, hidden=False):
    """The whole choice in one dialog. Two forms, so Enter on a switch can only ever mean Save choices."""
    return f"""  <dialog class="{c}__prefs" aria-labelledby="{uid}-prefs"{" hidden" if hidden else ""}>
    <h3 class="{c}__ptitle" id="{uid}-prefs">{_B["prefs_title"]}</h3>
    <p class="{c}__lede">Nothing optional is on until you switch it on. You can change this at any time.</p>
    <form class="{c}__form" method="post" action="/cookies">
      <div class="{c}__acts">
        <button class="{c}__btn" type="submit" name="consent" value="reject">{_B["reject"]}</button>
        <button class="{c}__btn" type="submit" name="consent" value="accept">{_B["accept"]}</button>
      </div>
    </form>
    <form class="{c}__pform" method="post" action="/cookies">
      <ul class="{c}__cats">
{_cats(c, uid, "        ")}
      </ul>
      <div class="{c}__pacts">
        <button class="{c}__save" type="submit" name="consent" value="custom">{_B["save"]}</button>
        <button class="{c}__cancel" type="button" hidden>{_B["cancel"]}</button>
      </div>
    </form>
  </dialog>"""


def _dialog_css(c):
    """The dialog as a surface: what it looks like in place, and under the modal rule once it is opened."""
    return [f".{c}__prefs {{ display: grid; gap: calc(12px * var(--_k)); padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; "
            f"background: var(--_bg); color: var(--_fg); }}",
            f".{c}__prefs:not([open]), .{c}__prefs[hidden] {{ display: none; }}",
            f".{c}__lede {{ margin: 0; color: var(--_mut); overflow-wrap: anywhere; }}",
            f".{c}__acts {{ flex: 1 1 100%; }}"]


PATTERNS = []
# The dialog and the footer row are not the banner: they don't dock, and a saved choice hides nothing in them
_NOT_A_BANNER = ("--docked", '[data-state="saved"]')

# ------------------------------------------------------------------ a first visit: the region first in the markup, drawn at the bottom of the page
c = "consent-first-visit"
_P1 = dict(id="first-visit", at="__bar",
           root=MODEL.LOOKS[0]["root"].replace("--_w: 760px;", "--_w: auto;"),
           rules=[MODEL.IN_PLACE,
                  # in the stand-in page the region is drawn last, at the bottom; docked to a real window it needs neither
                  f".{c}__bar:not(.{c}__bar--docked) {{ order: 2; margin: auto calc(12px * var(--_k)) calc(12px * var(--_k)); }}",
                  f".{c} {{ --_k: var(--density, 1); box-sizing: border-box; display: flex; flex-direction: column; width: 640px; max-width: 100%; min-height: 400px; overflow: hidden; "
                  f"border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); }}",
                  f".{c}__top {{ display: flex; align-items: center; gap: 16px; padding: 14px 20px; border-block-end: 1px solid var(--line, #e5e7eb); }}",
                  f".{c}__logo {{ width: 28px; height: 28px; margin-inline-end: auto; border-radius: 8px; background: var(--muted, #666e7b); }}",
                  f".{c}__nav {{ width: 48px; height: 8px; border-radius: 4px; background: var(--line, #e5e7eb); }}",
                  f".{c}__page {{ display: grid; gap: 12px; padding: 28px 20px; }}",
                  f".{c}__h {{ width: 56%; height: 18px; border-radius: 4px; background: var(--line, #e5e7eb); }}",
                  f".{c}__p {{ height: 8px; border-radius: 4px; background: var(--line, #e5e7eb); }} .{c}__p--short {{ width: 64%; }}"])
_bar = "\n".join("  " + x for x in MODEL.render(_P1, MODEL.compose(None, None, _ON), "first-visit").split("\n"))
_html = f"""<div class="{c}">
{_bar}
  <div class="{c}__top" aria-hidden="true"><span class="{c}__logo"></span><span class="{c}__nav"></span><span class="{c}__nav"></span><span class="{c}__nav"></span></div>
  <div class="{c}__page" aria-hidden="true"><span class="{c}__h"></span><span class="{c}__p"></span><span class="{c}__p"></span><span class="{c}__p {c}__p--short"></span></div>
</div>"""
PATTERNS.append(dict(
    id="first-visit",
    name="First visit on a page",
    family="Pattern",
    tags=["banner", "first-visit", "page", "focus-order", "bottom"],
    wide=True,
    html=_html,
    css=_trim(MODEL.look_css(_P1), _html),
    note="Where the banner goes. The region is first in the markup, before the header, so Tab reaches it first; CSS draws it at the bottom. The page behind stays usable and focus isn't moved. The frame and its grey lines stand in for your page: on a real one, add the --docked class to pin the region to the window.",
))

# ------------------------------------------------------------------ the preferences as a dialog of their own, opened from a link
c = "consent-dialog"
_P2 = dict(id="dialog",
           root="--_w: 440px; --_r: 10px; gap: calc(12px * var(--_k)); background: transparent;",
           rules=_dialog_css(c) + _link(c, "open"))
_html = f"""<div class="{c}" data-ug="consent">
  <a class="{c}__open" href="/cookies" data-consent-open>{_B["settings"]}</a>
  <p class="{c}__status" role="status" data-reject="{_B["s_reject"]}" data-accept="{_B["s_accept"]}" data-custom="{_B["s_custom"]}"></p>
{_dialog(c, "dialog")}
</div>"""
PATTERNS.append(dict(
    id="dialog",
    name="Preferences dialog",
    family="Pattern",
    tags=["dialog", "preferences", "categories", "switches", "modal"],
    wide=True,
    html=_html,
    css=_trim(MODEL.look_css(_P2), _html, drop=_NOT_A_BANNER, wrapper=f".{c}"),
    note="The whole choice in one dialog, for a settings page or an account menu: Reject all and Accept all as an equal pair, then each category with its switch off, then Save choices. Esc and Cancel close it without saving. The link goes to your cookies page when the script is missing. Shown open here; it opens over the page when you press the link.",
))

# ------------------------------------------------------------------ the way back: a Cookie settings link in the footer, beside the current choice
c = "consent-footer"
_P3 = dict(id="footer",
           root=("--_w: 640px; --_r: 10px; justify-content: space-between; gap: 0 calc(20px * var(--_k)); padding: calc(6px * var(--_k)) calc(20px * var(--_k)); "
                 "border-block-start: 1px solid var(--line, #e5e7eb); font-size: 13px;"),
           rules=_dialog_css(c) + [
               f".{c}__links {{ display: flex; flex-wrap: wrap; gap: 0 calc(20px * var(--_k)); margin: 0; padding: 0; list-style: none; }}",
               *_link(c, "link", 500),
               f".{c}__status {{ flex: 0 1 auto; color: var(--_mut); font-weight: 400; }}",
               f".{c}__prefs {{ font-size: 14px; }}"])
_html = f"""<div class="{c}" data-ug="consent">
  <ul class="{c}__links">
    <li><a class="{c}__link" href="/privacy">Privacy</a></li>
    <li><a class="{c}__link" href="/terms">Terms</a></li>
    <li><a class="{c}__link" href="/cookies" data-consent-open>{_B["settings"]}</a></li>
  </ul>
  <p class="{c}__status" role="status" data-reject="Cookies: only necessary" data-accept="Cookies: all allowed" data-custom="Cookies: {{list}}">Cookies: only necessary</p>
{_dialog(c, "footer", hidden=True)}
</div>"""
PATTERNS.append(dict(
    id="footer",
    name="Footer settings row",
    family="Pattern",
    tags=["footer", "settings", "reopen", "withdraw", "link"],
    wide=True,
    html=_html,
    css=_trim(MODEL.look_css(_P3), _html, drop=_NOT_A_BANNER, wrapper=f".{c}"),
    note="How people change their mind: a Cookie settings link in the footer of every page, beside the current choice in words. It opens the same dialog, and saving updates the line. Withdrawing takes the same two presses as agreeing did. Put the row in your footer and write the line from what your site stored.",
))

# ------------------------------------------------------------------ nothing to choose: a notice for a site that only uses necessary cookies
c = "consent-notice"
_P4 = dict(id="notice",
           root="--_w: 420px; --_r: 10px; padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px;",
           rules=[f".{c}__copy {{ justify-items: start; }}", *_link(c, "more", 600, "font-size: 13px; ")])
_html = f"""<section class="{c}" aria-labelledby="notice-title" data-ug="consent">
  <form class="{c}__form" method="post" action="/cookies">
    <div class="{c}__copy">
      <h2 class="{c}__title" id="notice-title">Only necessary cookies</h2>
      <p class="{c}__text">We use cookies to keep you signed in, and for nothing else. There is nothing to choose.</p>
      <a class="{c}__more" href="/cookies">How we use cookies</a>
    </div>
    <button class="{c}__save" type="submit" name="consent" value="notice">OK</button>
  </form>
  <div class="{c}__done">
    {_icon("tick", c + "__tick")}<p class="{c}__status" role="status" data-notice="Notice closed"></p>
    <button class="{c}__reopen" type="button" hidden>Show notice</button>
  </div>
</section>"""
PATTERNS.append(dict(
    id="notice",
    name="Necessary only notice",
    family="Pattern",
    tags=["notice", "necessary", "no-tracking", "information", "ok"],
    html=_html,
    css=_trim(MODEL.look_css(_P4), _html, drop=("--docked",)),
    note="For a site that only uses cookies it can't work without: there is nothing to consent to, so there are no Reject and Accept buttons to fake a choice. One sentence, a link to the detail and OK. Use it only when the sentence is true.",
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
