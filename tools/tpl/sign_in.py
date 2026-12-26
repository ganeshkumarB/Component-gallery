"""Sign in: making an account, coming back, and getting in again without the password."""
from .kit import btn, field, note, toasts


def body(look, layout, app):
    go = lambda label, act="": btn(look, label, act, "solid", ("block",), tone="accent").replace('type="button"', 'type="submit"')
    link = lambda text, to: f'<a class="tpl-link" href="#to/{to}">{text}</a>'
    keep = look("checkbox", "classic", (), single=True, checked=[], options=[{"value": "keep", "label": "Keep me signed in"}])
    secret = lambda fid, label="Password", auto="current-password": field(look, fid, label, "password", action="reveal", autocomplete=auto)
    fresh = lambda fid, label: f'<div data-field>{look("password", "outline", ("toggle", "meter"), uid=fid, label=label, show_hint=False)}</div>'
    code = look("code", "outline", ("hint", "resend"), uid="code", hint="…")
    page = lambda name, title, sub, inside, foot="", hidden=True: f"""<section data-view="{name}"{" hidden" if hidden else ""} aria-labelledby="h-{name}">
    <form class="tpl-form" data-form="{name}" method="post" novalidate>
      <div><h1 class="tpl-title" id="h-{name}">{title}</h1><p class="tpl-sub">{sub}</p></div>
      {inside}
    </form>{f'<p class="tpl-foot">{foot}</p>' if foot else ""}
  </section>"""
    views = "\n  ".join([
        page("signin", "Sign in", "Good to see you again.", note(look, "signin", "danger") + note(look, "changed", "success", "Password changed. Sign in with the new one.")
             + field(look, "in-email", "Work email", "email", autocomplete="username", placeholder="you@company.com") + secret("in-pass")
             + f'<div class="tpl-row">{keep}{link("Forgot password?", "forgot")}</div>' + go("Sign in"), f'New here? {link("Create an account", "signup")}', False),
        page("signup", "Create your account", "Free for up to 3 people.", note(look, "signup", "danger")
             + field(look, "up-name", "Your name", autocomplete="name") + field(look, "up-email", "Work email", "email", autocomplete="username", placeholder="you@company.com")
             + fresh("up-pass", "Password") + go("Create account"), f'Already have one? {link("Sign in", "signin")}'),
        page("forgot", "Forgot your password?", "We'll email you a code to set a new one.", note(look, "forgot", "danger")
             + field(look, "fo-email", "Work email", "email", autocomplete="username", placeholder="you@company.com") + go("Email me a code"), link("Back to sign in", "signin")),
        page("code", "Check your email", "", f'<div data-field>{code}</div>' + go("Continue"), link("Use a different email", "forgot")),
        page("reset", "Choose a new password", "You'll be signed out everywhere else.", note(look, "reset", "danger") + fresh("re-pass", "New password") + go("Save password")),
        f"""<section data-view="locked" hidden aria-labelledby="h-locked"><div class="tpl-form">
      <div><h1 class="tpl-title" id="h-locked">Try again in <span data-wait>15:00</span></h1><p class="tpl-sub">Five wrong passwords in a row. We paused sign-in to keep your account safe.</p></div>
      {btn(look, "Set a new password", "forgot", "solid", ("block",), tone="accent")}
    </div><p class="tpl-foot">Not you? <a class="tpl-link" href="mailto:help@fieldops.example">Tell us</a></p></section>""",
        f"""<section data-view="done" hidden aria-labelledby="h-done"><div class="tpl-form tpl-form--done">
      <span class="tpl-tick" aria-hidden="true"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg></span>
      <div><h1 class="tpl-title" id="h-done">You're in</h1><p class="tpl-sub" data-hello></p></div>
      {btn(look, "Go to your dashboard", "enter", "solid", ("block",), tone="accent")}
    </div><p class="tpl-foot"><button class="tpl-link tpl-link--btn" type="button" data-act="out">Sign out</button></p></section>""",
    ])
    brand = '<div class="tpl-brand"><span class="tpl-mark" aria-hidden="true">FO</span>Field Operations</div>'
    if layout == "side":
        page_ = f"""<main class="tpl-gate" id="main" data-layout="side">
  <aside class="tpl-gate__side">{brand}<p class="tpl-gate__say">Every crew, every visit, one place.</p></aside>
  <div class="tpl-gate__main"><div class="tpl-gate__box">{views}</div></div>
</main>"""
    else:
        page_ = f"""<main class="tpl-auth" id="main" data-layout="card">
  <div class="tpl-card">{brand}
  {views}</div>
</main>"""
    return page_ + "\n" + toasts(look)


MODULE = dict(
    id="sign-in", name="Sign in", group="Account", blurb="Create an account, come back, and get in without the password.",
    layouts=[("card", "Card"), ("side", "Side panel")],
    steps=[("signup", "Create an account"), ("signin", "Sign in"), ("forgot", "Forgot password"), ("code", "Enter the code"), ("reset", "New password"), ("done", "Signed in")],
    states=[("busy", "Signing in"), ("wrong", "Wrong password"), ("locked", "Account locked"), ("taken", "Email already used"), ("badcode", "Wrong code"), ("expired", "Code expired"), ("offline", "No connection")],
    home="signin", body=body)
