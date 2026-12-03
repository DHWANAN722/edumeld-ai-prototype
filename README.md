# EduMeld AI: pilot web app

EduMeld AI is one connected classroom: recorded lessons with AI summaries, notes and worksheets, and a
"What did I miss?" catch-up view. This repo holds two things:

| File | What it is |
|---|---|
| `index.html` | The original clickable prototype (fictional data), served on GitHub Pages: https://dhwanan722.github.io/edumeld-ai-prototype/ |
| `app.py` + `edumeld/` | The **real pilot app** (Streamlit), *Gold Edition*: students, teachers, parents and the school office |

## Pilot scope
* **Gold Edition design.** Gold, onyx and white, Playfair Display + Manrope. Two views, switched top-right:
  * **📱 Phone view** (default on a laptop): the app runs inside a phone frame with pitch-style corner labels and
    "on this screen" annotations.
  * **🖥️ Full screen**: a responsive desktop layout with a sidebar (`?view=full` opens it directly).
  * A real phone browser always gets a full-width mobile layout.
* **Roles.** Students, teachers, parents (one code per section; pick "Parent of …") and the school office (one admin code).
* **Class-code login.** Users type the code, then pick their name from the roster. No email and no password.
* **Teachers** upload notes and worksheets (PDF, DOCX, PNG/JPG/WEBP, max 10 MB, with a required consent tick-box that is
  logged), add sessions (pasted transcript or .txt/.srt/.vtt, optional YouTube or Drive link) and set assignments.
  Summaries come from a pure-Python extractive summariser, with no paid API.
* **Students** get a dashboard, timetable, assignments (mark as done), the notes library with downloads, sessions
  (video-player mock-up with captions from the real transcript, AI summary, key points, transcript and "Ask this
  lesson"), **Smart Absence Recovery** ("What did I miss?" date range → catch-up pack), profile customisation
  (display name, avatar, colours, notification choices), a notification bell and **Ctrl+K global search**.
* **Parents** see their child's dashboard, timetable, homework status (read-only), catch-up pack and sessions.
* **Admin** sees a school overview, sections and code status, and the upload consent log.
* **Ask EduMeld AI**: a scripted assistant (intent and keyword matching) over the class's real stored data, plus
  timetable and homework questions. An optional Gemini hook (`gemini_hook` in `edumeld/assistant.py`) is **off by default**.
* **Demo data** (`data/seed.json`, `data/demo.json`, fictional and labelled in the app): sample lessons and notes,
  the timetable, attendance for the catch-up alert, some assignments and announcements.

## Class codes and rosters (admin)
Sections, rosters and codes live in `data/config.json`, created by `admin_tools/generate_codes.py`.

* Code format: `SECTION-ROLE-SUFFIX` with role `STU`, `TCH` or `PAR`, for example `G12A-STU-7K3QXM`. The school-office code uses `ADMN-ADM-SUFFIX`.
* `python admin_tools/generate_codes.py --add-roles` adds parent codes per section and the admin code without changing existing codes.
* The 6-character suffix comes from Python's `secrets` module (cryptographically random) and uses an unambiguous
  alphabet with **no 0, O, 1 or I**. Codes are never sequential and never derived from dates or names. Uniqueness is
  checked across the whole config.
* Because this repo is public, `config.json` stores **only a salted PBKDF2 hash** of each code. The plain codes are
  written to `admin_tools/class_codes.local.txt`, which is git-ignored. Keep that file private and hand codes out in person.
* Typing is forgiving: lower case or spaces instead of dashes still work. Wrong codes are rejected, and after 5 wrong
  tries sign-in pauses for 30 seconds.
* Login lasts for the browser session, across page changes, until **Log out**. Reloading the page asks for the code again.

```bash
python admin_tools/generate_codes.py --init            # fresh config: 2 seed sections (G12A, G12B), 22 students + 3 teachers each
python admin_tools/generate_codes.py --regen G12A      # new codes for ONE section (old codes stop working)
python admin_tools/generate_codes.py --add G11C --name "Grade 11 C" --students roster.txt --teachers teachers.txt
#   roster.txt: one student name per line;  teachers.txt: "Name | Subject" per line
```
After any change, commit and push `data/config.json`. Streamlit Cloud redeploys automatically.
**Replace the placeholder names with the real class lists before the pilot starts** (use `--add`, or edit the
names in `config.json` and keep the ids).

## Storage
Streamlit Community Cloud's disk is wiped on restart, so when the secrets below are set the app stores uploaded files
(`store/files/...`) and metadata (`store/meta.json`) on this repo's **`data` branch**, using the GitHub contents API.
Without secrets it falls back to `./local_store/` so it runs locally.
⚠️ The repo is public, so files on the `data` branch are publicly readable. Don't upload anything private. Make the repo
private (Streamlit Cloud supports private repos) if real student material goes in.

## Deploy on Streamlit Community Cloud (free)
1. Open https://share.streamlit.io/deploy?repository=DHWANAN722/edumeld-ai-prototype&branch=main&mainModule=app.py
   and sign in with GitHub (DHWANAN722).
2. Under **Advanced settings → Secrets**, paste:
   ```toml
   GITHUB_TOKEN = "<a GitHub token with write access to this repo's contents>"
   DATA_REPO = "DHWANAN722/edumeld-ai-prototype"
   DATA_BRANCH = "data"
   # Optional, off by default:
   # GEMINI_API_KEY = "..."
   # ENABLE_GEMINI = true
   ```
   A fine-grained personal access token limited to this repo with **Contents: Read and write** is the safest choice.
   **Never commit tokens.** `.streamlit/secrets.toml` is git-ignored.
3. Click **Deploy**. The app sleeps after a few days without visitors. Opening the URL wakes it in about 30 seconds.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
# smoke test (needs: pip install playwright && playwright install chromium)
python tests/smoke_test.py http://localhost:8501 [admin_tools/class_codes.local.txt]   # reads the plain codes file
```

## Look and feel
The Streamlit pilot reuses the clickable prototype's design: the `#5B4BDB` / `#7C5CFF` / `#22B8CF` palette, Inter type, a white sidebar with a gradient logo mark and pill navigation, soft cards on a `#F5F6FB` canvas, a dark-gradient hero, and a dark glassy sign-in screen. The theme is set in `.streamlit/config.toml` and the extra CSS lives in `edumeld/theme.py`. It is presentation only; no behaviour changed.
