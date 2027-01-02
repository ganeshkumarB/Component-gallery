# Sign in with Google, and component requests

Optional sign in for Kalai Kit. Nothing on the site needs an account; signing in keeps the saved styles and favourite
components the same on every device. Until the settings below are filled in, the site has no sign-in button at all.

The code is `src/assets/js/account.js`. The data is one Firestore document per person, protected by `firestore.rules`.

## Set it up (about ten minutes, free plan)

1. Go to <https://console.firebase.google.com>, sign in with the Google account that should own the project, and
   press **Create a project**. Name it `kalai-kit`. Google Analytics: off.
2. **Build → Authentication → Get started → Sign-in method → Google → Enable.** Set the public name to `Kalai Kit`,
   pick a support email, **Save**.
3. **Authentication → Settings → Authorized domains → Add domain:** `gallery.ganeshuxcraft.in`.
   (`localhost` is already there, for testing.)
4. **Build → Firestore Database → Create database.** Pick a location near your visitors (for India,
   `asia-south1`), start in **production mode**.
5. **Firestore → Rules:** replace what is there with the contents of `account/firestore.rules`, **Publish**.
6. **Project settings (the gear) → General → Your apps → Web (`</>`).** Nickname `Kalai Kit`, no hosting.
   Firebase shows a `firebaseConfig` block.
7. Copy four values from that block into `SITE["signin"]` in `tools/build.py`:

   ```python
   signin=dict(apiKey="...", authDomain="<project>.firebaseapp.com", projectId="<project>", appId="..."),
   ```

   These values are public by design (every Firebase web app ships them). What protects the data is the rules file.
8. Build (`python3 tools/build.py`) and publish as usual.

## Component requests

`docs/requests/` (`src/assets/js/requests.js`) keeps what people ask for in the same database. Two steps, once:

1. **Publish the rules again.** Firestore → **Rules** → replace everything with `account/firestore.rules` → **Publish**.
   Do this before the version with the requests page goes live: until then the list can't load, and Delete account
   can't clear a person's requests.
2. **Say who may mark requests.** Authentication → **Users** → copy your own **User UID**. Then Firestore → **Data** →
   **Start collection** → `admins` → for the document ID paste the UID → **Save**. No fields are needed. Nobody can add themselves
   from the site. Your id stays in the database and out of this repository.

Then sign in on the requests page. New requests are under **New**. Open one, set its status, **Save**:

| Status | Who sees it |
|---|---|
| New, Not planned | its sender and you |
| Planned, In progress | everyone, under Coming up |
| Added | everyone, under Added, with a link to the component you choose |

What a person wrote and their picture are never public. The site sends no email about a new request; the New tab is
where they appear. An account can hold 20 requests. Pictures are made smaller in the browser (under 700 KB each) and
kept in the database, whose free plan holds 1 GB.

## Recommended, before many people use it

- **Google Cloud console → APIs & Services → Credentials → the Browser key → Website restrictions:** allow
  `https://gallery.ganeshuxcraft.in/*` and `https://<project>.firebaseapp.com/*`, so the key works nowhere else.
- **OAuth consent screen:** add the privacy page, `https://gallery.ganeshuxcraft.in/privacy/`, and the home page.

## What it costs

Firebase's free plan covers 50,000 document reads and 20,000 writes a day, and sign in with Google is free. A signed-in
visit reads one document; a star pressed writes one.
