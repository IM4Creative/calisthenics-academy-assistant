# Calisthenics Academy Coach — iPhone app

The full Calisthenics Academy Coach (skill tree, guided timer, training log, badges) as an app you install
from Safari. It works offline and saves your progress on the phone. No App Store, no account.

**Open:** https://im4creative.github.io/calisthenics-academy-assistant/

## Install on iPhone
1. Open the link above in **Safari**.
2. Tap **Share** → **Add to Home Screen** → **Add**.
3. Launch **CA Coach** from your home screen. It opens full screen, like any app.

## Bring your progress over from the Claude version
1. In the Claude artifact: **Settings → Backup → Export my data**.
2. In the iPhone app: **Settings → Backup → Import backup** and pick the file.

Export a backup now and then; it's also how you move to a new phone.

## Accounts (Google or email + password)
Signing in syncs your progress across devices and turns on Groups (create a crew, invite links, events,
each other's stats) and shared athlete cards. Without an account the app still works and saves progress
on the phone; Groups (inside the You tab) shows a Sign in button.

### One-time Firebase setup (free, about 5 minutes)
1. Go to https://console.firebase.google.com → **Create a project** (Analytics not needed).
2. **Build → Authentication → Get started → Sign-in method:**
   - **Email/Password → Enable → Save.**
   - **Add new provider → Google → Enable**, pick your support email → **Save.**
3. **Authentication → Settings → Authorized domains → Add domain:** `im4creative.github.io`
4. **Build → Firestore Database → Create database** → pick a location near you → **Start in production mode**.
5. **Firestore → Rules:** replace everything with the contents of `firestore.rules` in this repo → **Publish**.
6. **Project settings (gear) → Your apps → Web (</>)** → register an app named "CA Coach" (no hosting) →
   copy the `firebaseConfig` values into `firebase-config.js` in this repo, like:
   ```js
   window.CAC_FIREBASE_CONFIG = { apiKey: "…", authDomain: "…", projectId: "…", storageBucket: "…", messagingSenderId: "…", appId: "…" };
   ```
   Commit that file (edit it right on GitHub). These values are meant to be public; the rules protect the data.

The first time you sign in on a phone, anything you already saved on that phone moves into your account.
### Who can see what
- **Groups are invite only.** `invites/<code>` holds the preview an invite link shows (name, picture, description). Anyone with the exact code can read it, even before signing in; joining needs the code and an account. 50 people a group at most.
- **Stats cards** live inside each group (`groups/<id>/cards`), so only its members can read them. There is no app-wide board.
- **Nothing shared holds an email.** The old `people` and `athletes` lists are no longer written; each person's entry is removed when they next open the app.
- One open reads about 5 records, plus one for each workout that person has logged. The free plan allows 50,000 reads a day.
- Everything other people send goes through `cleanCard`, `cleanGroup` or `cleanEvent` before it is drawn. Keep it that way.
- `privacy.html` says all this to users. Change it when the data changes.

**Changing the rules and the app together:** publish the app first, open it once while signed in (that upgrades old groups),
then publish the rules, then open it once more.

Forgot your password? Tap **Forgot password?** on the sign-in screen for a reset email.

## The coach
The cartoon coach is a set of pictures in `coach/` (not video, so it plays in Low Power Mode and offline).
`coach/clips.json` lists them; `build.py` puts that list in the app and stops if a file is missing.
All 126 moves have a coach. A clip named after the move's id is used by itself; moves that share a clip have a line in
`COACH_MOVES` in `src/coach.html`. The clips are made in the Blender folder, outside this repo.

The icons are one picture, `coach/icons.<hash>.webp`, listed in `coach/icons.json`. A workout shows its key move
(`KEYMOVE` in `src/coach.html`).

## Updating
`src/coach.html` is the same file the Claude artifact runs. After changing it:
```
python3 build.py
git add -A && git commit -m "Update app" && git push
```
Installed phones pick up the new version the next time the app opens with a connection.
