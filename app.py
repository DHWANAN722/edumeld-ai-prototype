"""EduMeld AI pilot: Streamlit app for students and teachers (class-code login)."""
import datetime as dt
import hashlib
import hmac
import json
import os
import re
import time
import uuid
from zoneinfo import ZoneInfo

import streamlit as st

from edumeld.assistant import answer, short_summary, fmt_date
from edumeld.storage import GitHubStore, LocalStore, StoreError
from edumeld.textutil import parse_transcript, summarise, retrieve

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_MB = 10
FILE_TYPES = ["pdf", "docx", "png", "jpg", "jpeg", "webp"]
SUBJECTS = ["Mathematics", "Physics", "Chemistry", "Biology", "English", "Computer Science",
            "Personal and Professional Skills", "Business Management", "Social Science", "Hindi", "Other"]
KINDS = ["Notes", "Worksheet", "Slides", "Other"]
MAX_FAILS, LOCK_SECONDS = 5, 30

st.set_page_config(page_title="EduMeld AI Pilot", page_icon="🎓", layout="wide")

st.markdown("""
<style>
:root { --em:#5B4BDB; --em-soft:#EEEBFF; --ink:#1E1B3A; }
.block-container { padding-top: 1.6rem; max-width: 1150px; }
h1, h2, h3 { color: var(--ink); letter-spacing: -0.01em; }
.em-hero { background: linear-gradient(135deg,#5B4BDB 0%,#7C5CFF 100%); color:#fff; border-radius:18px;
           padding:22px 26px; margin-bottom:18px; }
.em-hero h1, .em-hero h2, .em-hero p { color:#fff !important; margin:0; }
.em-hero p { opacity:.9; margin-top:6px; }
.em-card { background:#fff; border:1px solid #E6E3F7; border-radius:14px; padding:14px 16px; margin-bottom:10px;
           box-shadow:0 1px 2px rgba(30,27,58,.04); }
.em-card .t { font-weight:650; color:var(--ink); }
.em-card .m { color:#6B6889; font-size:.86rem; margin-top:2px; }
.em-pill { display:inline-block; background:var(--em-soft); color:var(--em); border-radius:999px; padding:2px 10px;
           font-size:.78rem; font-weight:600; margin-right:6px; }
.em-logo { font-weight:800; font-size:1.25rem; color:var(--em); }
.em-footer { margin-top:40px; padding:12px 0; border-top:1px solid #E6E3F7; color:#8A87A6; font-size:.82rem; text-align:center; }
section[data-testid="stSidebar"] { background:#F7F6FE; }
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] { background:#5B4BDB; border-color:#5B4BDB; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- helpers
def secret(name, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:  # no secrets.toml at all
        return default


def secrets_dict():
    try:
        return dict(st.secrets)
    except Exception:
        return {}


def today():
    return dt.datetime.now(ZoneInfo("Asia/Kolkata")).date()


@st.cache_resource
def get_store():
    token, repo = secret("GITHUB_TOKEN"), secret("DATA_REPO")
    if token and repo:
        return GitHubStore(token, repo, secret("DATA_BRANCH", "data"))
    return LocalStore(os.path.join(ROOT, "local_store"))


@st.cache_data
def load_json(path, mtime):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def config():
    p = os.path.join(ROOT, "data", "config.json")
    return load_json(p, os.path.getmtime(p))


def seed():
    p = os.path.join(ROOT, "data", "seed.json")
    return load_json(p, os.path.getmtime(p))


@st.cache_data(ttl=20, show_spinner=False)
def read_meta_cached():
    return get_store().read_meta()


@st.cache_data(max_entries=64, show_spinner=False)
def read_file_cached(path):
    return get_store().get_file(path)


def class_data(section):
    try:
        meta = read_meta_cached()
    except StoreError as e:
        st.warning(f"Couldn't reach the class storage right now ({e}). Showing sample content only.")
        meta = {"uploads": [], "sessions": []}
    sd = seed()
    ok = lambda x: x.get("section") in ("*", section)
    sessions = [s for s in sd["sessions"] + meta.get("sessions", []) if ok(s)]
    uploads = [u for u in sd["uploads"] + meta.get("uploads", []) if ok(u)]
    sessions.sort(key=lambda s: (s["date"], s.get("created", "")), reverse=True)
    uploads.sort(key=lambda u: (u["date"], u.get("created", "")), reverse=True)
    return sessions, uploads


def card(title, meta_line, pills=()):
    p = "".join(f'<span class="em-pill">{x}</span>' for x in pills)
    st.markdown(f'<div class="em-card"><div>{p}</div><div class="t">{title}</div><div class="m">{meta_line}</div></div>',
                unsafe_allow_html=True)


def esc(s):
    return (str(s or "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def footer():
    store = get_store()
    where = "GitHub data branch" if store.kind == "github" else "local disk (development mode)"
    st.markdown(f'<div class="em-footer">EduMeld AI · <b>Pilot</b> for {esc(config().get("school", ""))} · '
                f'Students and teachers only · The assistant is scripted and searches your class data · Storage: {where}</div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- login (class code + roster)
def normalise_code(raw):
    c = re.sub(r"[\s_–—]+", "-", (raw or "").strip().upper())
    return re.sub(r"-+", "-", c).strip("-")


def match_code(raw):
    """Return (section_id, role) or None. Codes are stored only as salted PBKDF2 hashes."""
    cfg = config()
    code = normalise_code(raw)
    if not re.fullmatch(r"[A-Z0-9]{2,8}-(STU|TCH)-[A-Z0-9]{4,8}", code):
        return None
    h = hashlib.pbkdf2_hmac("sha256", code.encode(), bytes.fromhex(cfg["salt"]), cfg.get("iterations", 120000)).hex()
    for sid, sec in cfg["sections"].items():
        if hmac.compare_digest(h, sec.get("student_code_hash", "")):
            return sid, "student"
        if hmac.compare_digest(h, sec.get("teacher_code_hash", "")):
            return sid, "teacher"
    return None


def logout():
    for k in list(st.session_state.keys()):
        del st.session_state[k]


def login_screen():
    cfg = config()
    st.markdown('<div class="em-hero"><h1>🎓 EduMeld AI</h1><p>One connected classroom: lessons, notes and catch-up in one place. '
                'Pilot for ' + esc(cfg.get("school", "")) + '.</p></div>', unsafe_allow_html=True)
    ss = st.session_state
    left, right = st.columns([3, 2])
    with left:
        pending = ss.get("pending")
        if not pending:
            st.subheader("Sign in with your class code")
            st.caption("Your teacher or pilot coordinator gives your section a code, like G12A-STU-XXXXXX. "
                       "No email or password needed.")
            locked_for = int(ss.get("lock_until", 0) - time.time())
            with st.form("code_form", clear_on_submit=False):
                code = st.text_input("Class code", placeholder="e.g. G12A-STU-7K3QXM", key="code_input")
                go = st.form_submit_button("Continue", type="primary", use_container_width=True)
            if go:
                if locked_for > 0:
                    st.error(f"Too many wrong codes. Please wait {locked_for} seconds and try again.")
                elif not code.strip():
                    st.warning("Please type your class code.")
                else:
                    m = match_code(code)
                    if not m:
                        ss["fails"] = ss.get("fails", 0) + 1
                        if ss["fails"] >= MAX_FAILS:
                            ss["lock_until"], ss["fails"] = time.time() + LOCK_SECONDS, 0
                            st.error(f"That code isn't valid. Too many tries, so sign-in is paused for {LOCK_SECONDS} seconds.")
                        else:
                            st.error("That code isn't valid. Check it with your teacher and try again "
                                     f"({MAX_FAILS - ss['fails']} tries left).")
                    else:
                        ss["fails"] = 0
                        ss["pending"] = {"section": m[0], "role": m[1]}
                        st.rerun()
        else:
            sec = cfg["sections"][pending["section"]]
            role = pending["role"]
            st.subheader(f"{sec['name']}: {'Teacher' if role == 'teacher' else 'Student'} sign-in")
            st.success("Code accepted. Now pick your name from the class list.")
            people = sec["teachers"] if role == "teacher" else sec["students"]
            labels = [p["name"] + (f" ({p['subject']})" if role == "teacher" else "") for p in people]
            with st.form("name_form"):
                idx = st.selectbox("Who are you?", range(len(people)), format_func=lambda i: labels[i], index=None,
                                   placeholder="Choose your name")
                go = st.form_submit_button("Enter EduMeld", type="primary", use_container_width=True)
            if go:
                if idx is None:
                    st.warning("Please choose your name first.")
                else:
                    p = people[idx]
                    ss["user"] = {"id": p["id"], "name": p["name"], "role": role, "section": pending["section"],
                                  "section_name": sec["name"], "subject": p.get("subject")}
                    ss.pop("pending", None)
                    ss["nav"] = "Dashboard"
                    st.rerun()
            if st.button("Use a different code"):
                ss.pop("pending", None)
                st.rerun()
    with right:
        st.markdown("#### How it works")
        st.markdown("1. Type your section's class code.\n2. Pick your name from the list.\n3. You're in. "
                    "Use **Log out** in the sidebar on a shared device.")
        st.info("Pilot: students and teachers only. Ask your pilot coordinator if you don't have a code.")


# ---------------------------------------------------------------- shared pages
def page_dashboard(user, sessions, uploads):
    first = user["name"].split()[-1] if user["role"] == "teacher" else user["name"].split()[0]
    hello = f"Welcome, {user['name']}" if user["role"] == "teacher" else f"Hi {first} 👋"
    st.markdown(f'<div class="em-hero"><h2>{esc(hello)}</h2><p>{esc(user["section_name"])} · {fmt_date(today())}</p></div>',
                unsafe_allow_html=True)
    week_ago = (today() - dt.timedelta(days=7)).isoformat()
    c1, c2, c3 = st.columns(3)
    c1.metric("Sessions recorded", len(sessions))
    c2.metric("Notes and worksheets", len(uploads))
    c3.metric("New in the last 7 days", sum(1 for x in sessions + uploads if x["date"] >= week_ago))
    a, b = st.columns(2)
    with a:
        st.subheader("Latest sessions")
        for s in sessions[:4]:
            card(esc(s["title"]), f"{esc(s['subject'])} · {s['date']} · {esc(s.get('teacher', ''))}", [esc(s["subject"])])
    with b:
        st.subheader("Latest notes and worksheets")
        for u in uploads[:4]:
            card(esc(u["title"]), f"{esc(u['subject'])} · {u['date']} · {esc(u.get('teacher', ''))}", [esc(u["kind"])])
    st.subheader("Quick actions")
    q1, q2, q3 = st.columns(3)
    if user["role"] == "teacher":
        if q1.button("⬆️ Upload notes", use_container_width=True):
            go("Upload materials")
        if q2.button("🎙️ Add a session", use_container_width=True):
            go("Add session")
    else:
        if q1.button("🕑 What did I miss?", use_container_width=True):
            go("What did I miss?")
        if q2.button("📚 Notes library", use_container_width=True):
            go("Notes & worksheets")
    if q3.button("✨ Ask EduMeld AI", use_container_width=True):
        go("Ask EduMeld AI")


def file_actions(item, key):
    if not item.get("path"):
        st.caption("Sample item: no file attached.")
        return
    if st.button("Open file", key=f"open_{key}"):
        st.session_state[f"opened_{key}"] = True
    if st.session_state.get(f"opened_{key}"):
        try:
            data = read_file_cached(item["path"])
        except StoreError as e:
            st.error(f"Couldn't load the file: {e}")
            return
        st.download_button(f"⬇️ Download {item['filename']} ({len(data) / 1024:.0f} KB)", data, file_name=item["filename"],
                           key=f"dl_{key}", mime=item.get("mime") or "application/octet-stream")
        if item["filename"].lower().endswith(("png", "jpg", "jpeg", "webp")):
            st.image(data, use_container_width=True)


def page_library(user, uploads):
    st.header("📚 Notes & worksheets")
    c1, c2, c3 = st.columns([3, 2, 2])
    q = c1.text_input("Search", placeholder="title, topic or tag", key="lib_q")
    subj = c2.selectbox("Subject", ["All"] + sorted({u["subject"] for u in uploads}), key="lib_subj")
    kind = c3.selectbox("Type", ["All"] + KINDS, key="lib_kind")
    items = [u for u in uploads if (subj == "All" or u["subject"] == subj) and (kind == "All" or u["kind"] == kind)]
    if q.strip():
        ql = q.lower()
        items = [u for u in items if ql in (u["title"] + " " + u["subject"] + " " + " ".join(u.get("tags", []))).lower()]
    st.caption(f"{len(items)} item(s)")
    for u in items:
        with st.container(border=True):
            st.markdown(f"**{esc(u['title'])}**  \n<span class='em-pill'>{u['kind']}</span><span class='em-pill'>{esc(u['subject'])}</span> "
                        f"{u['date']} · {esc(u.get('teacher', ''))}" + (f" · {', '.join(map(esc, u.get('tags', [])))}" if u.get("tags") else ""),
                        unsafe_allow_html=True)
            file_actions(u, u["id"])
            if user["role"] == "teacher" and not u.get("seed") and u.get("teacher_id") == user["id"]:
                if st.button("Delete", key=f"del_{u['id']}"):
                    delete_item("uploads", u)


def video_block(url):
    if not url:
        return
    if re.search(r"(youtube\.com|youtu\.be)", url):
        st.video(url)
    else:
        st.link_button("▶️ Open the recording", url)


def page_sessions(user, sessions):
    st.header("🎙️ Sessions")
    if not sessions:
        st.info("No sessions yet.")
        return
    subj = st.selectbox("Subject", ["All"] + sorted({s["subject"] for s in sessions}), key="ses_subj")
    pool = [s for s in sessions if subj == "All" or s["subject"] == subj]
    if not pool:
        st.info("No sessions for that subject yet.")
        return
    ids = [s["id"] for s in pool]
    if st.session_state.get("ses_pick") not in ids:
        st.session_state["ses_pick"] = ids[0]
    sid = st.selectbox("Session", ids, format_func=lambda i: next(f"{s['date']} · {s['subject']} · {s['title']}" for s in pool if s["id"] == i),
                       key="ses_pick")
    s = next(x for x in pool if x["id"] == sid)
    st.subheader(s["title"])
    st.caption(f"{s['subject']} · {fmt_date(dt.date.fromisoformat(s['date']))} · {s.get('teacher', '')}")
    video_block(s.get("video_url"))
    a, b = st.columns([3, 2])
    with a:
        st.markdown("##### ✨ AI summary")
        st.write(s.get("summary") or "_No summary_")
        st.markdown("##### Key points")
        for k in s.get("key_points", []):
            st.markdown(f"- {k}")
    with b:
        st.markdown("##### Ask this lesson")
        with st.form(f"ask_{sid}"):
            q = st.text_input("Your question", placeholder="e.g. what is the formula?", key=f"askq_{sid}")
            asked = st.form_submit_button("Ask", type="primary")
        if asked and q.strip():
            hits = retrieve(q, s.get("transcript", []), k=3)
            if hits:
                st.markdown("**From the lesson:**")
                for ts, text, _ in hits:
                    st.markdown(f"- {('`' + ts + '` ') if ts else ''}{text}")
            else:
                st.info("I couldn't find that in this lesson's transcript. Try different keywords.")
    with st.expander("Full transcript"):
        for ts, text in s.get("transcript", []):
            st.markdown(f"{('`' + ts + '` ') if ts else ''}{text}")
    if user["role"] == "teacher" and not s.get("seed") and s.get("teacher_id") == user["id"]:
        if st.button("Delete this session"):
            delete_item("sessions", s)


def page_missed(user, sessions, uploads):
    st.header("🕑 What did I miss?")
    st.caption("Pick the day you were away to see every session and upload from that day.")
    default = today() - dt.timedelta(days=1)
    d = st.date_input("Day you missed", value=default, max_value=today(), key="missed_date", format="DD/MM/YYYY")
    ss = [s for s in sessions if s["date"] == d.isoformat()]
    us = [u for u in uploads if u["date"] == d.isoformat()]
    st.subheader(fmt_date(d))
    if not ss and not us:
        st.success("Nothing was recorded or uploaded that day. You're all caught up.")
        return
    st.markdown(f"**{len(ss)} session(s) · {len(us)} note(s)/worksheet(s)**")
    for s in ss:
        with st.container(border=True):
            st.markdown(f"**{esc(s['subject'])}: {esc(s['title'])}**")
            st.write(short_summary(s))
            for k in s.get("key_points", [])[:3]:
                st.markdown(f"- {k}")
            if st.button("Open session", key=f"m_open_{s['id']}"):
                st.session_state["ses_pick"] = s["id"]
                st.session_state["ses_subj"] = "All"
                go("Sessions")
    for u in us:
        with st.container(border=True):
            st.markdown(f"**{esc(u['title'])}** · {u['kind']} · {esc(u['subject'])}")
            file_actions(u, "m_" + u["id"])


def page_assistant(user, sessions, uploads):
    st.header("✨ Ask EduMeld AI")
    st.caption("Scripted pilot assistant: it searches your class's real sessions, notes and worksheets.")
    chat = st.session_state.setdefault("chat", [])
    if not chat:
        chat.append({"role": "assistant", "content": f"Hi {user['name'].split()[0]}! Ask me *What did I miss on Monday?*, "
                                                     "*Find notes on chain rule*, or a question about a lesson."})
    sugg = st.columns(3)
    picked = None
    for col, s in zip(sugg, ["What did I miss on Monday?", "Find notes on chain rule", "What is the time period of a pendulum?"]):
        if col.button(s, use_container_width=True, key=f"sugg_{s}"):
            picked = s
    for m in chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    prompt = st.chat_input("Ask EduMeld AI…") or picked
    if prompt:
        chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        reply, nav = answer(prompt, sessions, uploads, user, today(), secrets_dict())
        chat.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
        if nav:
            target = {"dashboard": "Dashboard", "library": "Notes & worksheets", "sessions": "Sessions",
                      "missed": "What did I miss?", "upload": "Upload materials", "add_session": "Add session"}[nav]
            if target in pages_for(user):
                go(target)
    if len(chat) > 1 and st.button("Clear chat"):
        st.session_state["chat"] = []
        st.rerun()


# ---------------------------------------------------------------- teacher pages
def safe_name(name):
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._") or "file"
    return base[-80:]


def page_upload(user):
    st.header("⬆️ Upload notes and worksheets")
    st.caption(f"PDF, DOCX or images, up to {MAX_MB} MB. Students in {user['section_name']} see them straight away.")
    with st.form("upload_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        subj_default = SUBJECTS.index(user["subject"]) if user.get("subject") in SUBJECTS else 0
        subject = c1.selectbox("Subject", SUBJECTS, index=subj_default)
        kind = c2.selectbox("Type", KINDS)
        title = st.text_input("Title", placeholder="e.g. Chain Rule: Class Notes")
        c3, c4 = st.columns(2)
        date = c3.date_input("Date", value=today(), format="DD/MM/YYYY")
        tags = c4.text_input("Tags (optional, comma separated)", placeholder="calculus, revision")
        f = st.file_uploader("File", type=FILE_TYPES)
        ok = st.form_submit_button("Upload", type="primary")
    if ok:
        if not title.strip() or f is None:
            st.error("Please add a title and choose a file.")
            return
        data = f.getvalue()
        if len(data) > MAX_MB * 1024 * 1024:
            st.error(f"That file is {len(data) / 1048576:.1f} MB. The limit is {MAX_MB} MB.")
            return
        iid = uuid.uuid4().hex[:10]
        path = f"store/files/{user['section']}/{iid}_{safe_name(f.name)}"
        rec = {"id": iid, "section": user["section"], "kind": kind, "subject": subject, "title": title.strip(),
               "date": date.isoformat(), "teacher": user["name"], "teacher_id": user["id"],
               "tags": [t.strip() for t in tags.split(",") if t.strip()], "filename": f.name, "path": path,
               "size": len(data), "mime": f.type, "created": dt.datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()}
        try:
            with st.spinner("Saving…"):
                store = get_store()
                store.put_file(path, data, f"Upload {f.name} ({user['section']})")
                store.update_meta(lambda m: m.setdefault("uploads", []).append(rec), f"Add upload {iid}")
            read_meta_cached.clear()
            st.success(f"Uploaded “{title.strip()}”. Students can find it in Notes & worksheets.")
        except StoreError as e:
            st.error(f"Upload failed: {e}")


def read_transcript_file(f):
    raw = f.getvalue().decode("utf-8", errors="replace")
    if f.name.lower().endswith((".srt", ".vtt")):  # turn subtitle cues into "mm:ss text" lines
        out, ts = [], ""
        for line in raw.replace("\r", "").split("\n"):
            m = re.match(r"(\d{2}):(\d{2}):(\d{2})[.,]\d{3}\s+-->", line)
            if m:
                h, mi, se = map(int, m.groups())
                ts = f"{h * 60 + mi:02d}:{se:02d}"
            elif line.strip() and not line.strip().isdigit() and line.strip() != "WEBVTT":
                out.append(f"{ts} {line.strip()}" if ts else line.strip())
                ts = ""
        return "\n".join(out)
    return raw


def page_add_session(user):
    st.header("🎙️ Add a session")
    st.caption("Paste the transcript or upload a .txt/.srt/.vtt file. EduMeld writes the summary and key points automatically.")
    with st.form("session_form", clear_on_submit=True):
        title = st.text_input("Session title", placeholder="e.g. Simple Harmonic Motion")
        c1, c2 = st.columns(2)
        subj_default = SUBJECTS.index(user["subject"]) if user.get("subject") in SUBJECTS else 0
        subject = c1.selectbox("Subject", SUBJECTS, index=subj_default)
        date = c2.date_input("Date", value=today(), format="DD/MM/YYYY")
        video = st.text_input("Video link (optional: YouTube or Google Drive)")
        text = st.text_area("Transcript", height=220,
                            placeholder="00:15 Good morning, today we cover...\n02:40 A composite function is...")
        tf = st.file_uploader("…or upload a transcript file", type=["txt", "srt", "vtt"])
        ok = st.form_submit_button("Save session", type="primary")
    if ok:
        raw = read_transcript_file(tf) if tf is not None else text
        if not title.strip() or not raw.strip():
            st.error("Please add a title and a transcript.")
            return
        if video.strip() and not re.match(r"https?://", video.strip()):
            st.error("The video link should start with http:// or https://")
            return
        rows = parse_transcript(raw)
        summary, points = summarise(rows)
        iid = uuid.uuid4().hex[:10]
        rec = {"id": iid, "section": user["section"], "subject": subject, "title": title.strip(), "date": date.isoformat(),
               "teacher": user["name"], "teacher_id": user["id"], "video_url": video.strip(), "summary": summary,
               "key_points": points, "transcript": rows, "created": dt.datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()}
        try:
            with st.spinner("Summarising and saving…"):
                get_store().update_meta(lambda m: m.setdefault("sessions", []).append(rec), f"Add session {iid}")
            read_meta_cached.clear()
            st.success(f"Saved “{title.strip()}”.")
            st.markdown("**Auto summary:** " + (summary or "_(transcript too short)_"))
            for p in points:
                st.markdown(f"- {p}")
        except StoreError as e:
            st.error(f"Saving failed: {e}")


def delete_item(kind, item):
    try:
        store = get_store()
        store.update_meta(lambda m: m.__setitem__(kind, [x for x in m.get(kind, []) if x["id"] != item["id"]]),
                          f"Delete {kind[:-1]} {item['id']}")
        if item.get("path"):
            store.delete_file(item["path"], f"Delete {item['path']}")
        read_meta_cached.clear()
        st.rerun()
    except StoreError as e:
        st.error(f"Delete failed: {e}")


# ---------------------------------------------------------------- shell
def pages_for(user):
    if user["role"] == "teacher":
        return ["Dashboard", "Upload materials", "Add session", "Notes & worksheets", "Sessions", "Ask EduMeld AI"]
    return ["Dashboard", "What did I miss?", "Notes & worksheets", "Sessions", "Ask EduMeld AI"]


def go(page):
    st.session_state["_goto"] = page
    st.rerun()


def main():
    ss = st.session_state
    user = ss.get("user")
    if not user:
        login_screen()
        footer()
        return
    pages = pages_for(user)
    if ss.get("_goto") in pages:
        ss["nav"] = ss.pop("_goto")
    if ss.get("nav") not in pages:
        ss["nav"] = "Dashboard"
    with st.sidebar:
        st.markdown('<div class="em-logo">🎓 EduMeld AI</div>', unsafe_allow_html=True)
        st.caption("Pilot")
        st.markdown(f"**{user['name']}**  \n{'Teacher' if user['role'] == 'teacher' else 'Student'} · {user['section_name']}")
        st.radio("Go to", pages, key="nav", label_visibility="collapsed")
        st.divider()
        if st.button("Log out", use_container_width=True):
            logout()
            st.rerun()
    sessions, uploads = class_data(user["section"])
    page = ss["nav"]
    if page == "Dashboard":
        page_dashboard(user, sessions, uploads)
    elif page == "What did I miss?":
        page_missed(user, sessions, uploads)
    elif page == "Notes & worksheets":
        page_library(user, uploads)
    elif page == "Sessions":
        page_sessions(user, sessions)
    elif page == "Ask EduMeld AI":
        page_assistant(user, sessions, uploads)
    elif page == "Upload materials":
        page_upload(user)
    elif page == "Add session":
        page_add_session(user)
    footer()


main()
