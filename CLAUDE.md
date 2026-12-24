# CLAUDE.md - "for you.txt" project context

A small personal Flask website (single-page "terminal/pixel" style) with a Christmas
gift page. Owner: Bins. Runs locally on Windows (PowerShell).

## Run it
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py        # http://127.0.0.1:5000
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Restart the server after editing templates, then hard refresh (Ctrl+Shift+R).

## Layout
- `app.py`                Routes: `/`, `/gift`, `POST /responses` (emails the ANSWER form via SMTP; does not save responses or log their contents). SMTP settings come from env vars, see `README.md`.
- `templates/index.html`  Main site. Tabs: HELLO, WHY, ANSWER, XMAS, MEMORIES.
- `templates/gift.html`   Separate gift page.
- `public/`               Flask static root, served at `/`. Any subfolder works: `public/photos/x.jpg` is `/photos/x.jpg`, `public/videos/x.mp4` is `/videos/x.mp4`.
- `static/`               Older copy of the images. Flask does not serve it.
- `vercel-safe/`          Separate copy deployed to Vercel, without personal contact links. `app.py` and `gift.html` are kept identical to the root copies; `index.html` differs on purpose. Mirror changes and media here, but never copy the root `index.html` over it.

## Main site (index.html)
- Style: black ink on cream, pixel font, canvas art. Theme helpers `ink()` and `paper()`.
- ANSWER tab: four optional questions, then "Will you be my mockingjay?" with Yes / Maybe / Not now. Buttons lock after one choice.
- XMAS tab: countdown, pixel-art canvas tree with lights, snow, a note, and one present (`presents` array, `{day:25, ...}`).
- The present is locked until Dec 25 (device clock), then goes to `/gift`. Opened state is in localStorage (try/catch).

## Gift page (templates/gift.html)
Full-screen vertical scroll-snap flow, navy/lavender, script fonts from Google Fonts.
Sections, in order:
1. Lock screen (`#lock`).
2. `#s-flowers`: canvas flowers that bloom from the center until they cover the whole screen, with the "for avi" caption on top.
3. `#s-photos`: "My favorite moments", one large YouTube embed set by `CONFIG.youtubeUrl`. Empty shows "Video coming soon". Pauses when scrolled away.
4. `#s-letter`: letter. The heading (Homemade Apple font) writes itself in, then the lines fade in one by one.
5. `#s-songs`: six song cards from `CONFIG.songs` (title, artist, spotify link, cover URL). The play button opens a plain Spotify embed iframe under the card and starts it by sending Spotify's `play` message; the song marked `playFirst` opens by itself when the section is reached; only one is open at a time and closing it stops the music. No API key or script. A missing cover shows the music note tile.
6. `#s-present`: "Gifts" heading at the top and a present that opens to reveal `CONFIG.presentText` ("you'll learn on the 27th"), plus the "Back to the site" link.

Editable text, paths and the passcode live in the `CONFIG` object at the top of the script.

Test URLs:
- `/gift?preview=1`        bypass the Dec 25 date check, still shows the lock screen
- `/gift?preview=1&skip=1` also skips the lock screen

Before Dec 25 without `preview`, the page redirects to `/`.

## Gotchas
- The passcode and date checks run in browser JS, so neither is real security.
- Animations are intentionally off when the OS has "reduce motion" on (`prefers-reduced-motion`). This once looked like a bug.
- Pushing an old copy of `gift.html` overwrites the newer one; check for `id="s-present"` after a pull.

## Rules for edits
- Keep the main site's black/cream pixel look and the gift page's navy/lavender romantic look. They are intentionally different.
- Keep the gift page self-contained: no localStorage, no external scripts, nothing external besides Google Fonts, the YouTube and Spotify embeds, and Spotify cover images.
- Do not write the passcode in docs or commit messages.
- The letter is Bins' own words. Do not reword it or fix its spelling without asking.
