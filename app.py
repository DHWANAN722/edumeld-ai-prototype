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
from edumeld.theme import BASE_CSS, LOGIN_CSS, KIND_ICON, logo, subject_style

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_MB = 10
FILE_TYPES = ["pdf", "docx", "png", "jpg", "jpeg", "webp"]
SUBJECTS = ["Mathematics", "Physics", "Chemistry", "Biology", "English", "Computer Science",
            "Personal and Professional Skills", "Business Management", "Social Science", "Hindi", "Other"]
KINDS = ["Notes", "Worksheet", "Slides", "Other"]
MAX_FAILS, LOCK_SECONDS = 5, 30

st.set_page_config(page_title="EduMeld AI Pilot", page_icon="🎓", layout="wide")

st.markdown(BASE_CSS, unsafe_allow_html=True)
if not st.session_state.get("user"):  # signed-out screen uses the prototype's dark splash look
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)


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


def page_head(title, sub="", crumb=""):
    c = f'<div class="crumb">{esc(crumb)}</div>' if crumb else ""
    p = f"<p>{esc(sub)}</p>" if sub else ""
    st.markdown(f'<div class="ph">{c}<h1>{esc(title)}</h1>{p}</div>', unsafe_allow_html=True)


def row_html(item, kind):
    """One list row in the prototype's style: tinted subject icon, title, meta line, badge."""
    emoji, colour, soft = subject_style(item["subject"])
    badge = esc(item["kind"]) if kind == "upload" else "Session"
    if kind == "upload":
        emoji = KIND_ICON.get(item["kind"], emoji)
    meta = f"{esc(item['subject'])} · {esc(item['date'])} · {esc(item.get('teacher', ''))}"
    return (f'<div class="row"><div class="sic" style="background:{soft};color:{colour}">{emoji}</div>'
            f'<div class="t"><b>{esc(item["title"])}</b><small>{meta}</small></div>'
            f'<span class="badge{" ai" if kind == "session" else ""}">{badge}</span></div>')


def list_card(title, sub, items, kind):
    rows = "".join(row_html(i, kind) for i in items) or '<div class="empty">Nothing here yet.</div>'
    st.markdown(f'<div class="card"><div class="card-h"><h3>{esc(title)}</h3><span class="sub">{esc(sub)}</span></div>{rows}</div>',
                unsafe_allow_html=True)


def subject_badge(subject):
    emoji, colour, soft = subject_style(subject)
    return f'<span class="badge" style="background:{soft};color:{colour}">{emoji} {esc(subject)}</span>'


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
    ss = st.session_state
    brand, right = st.columns([11, 10], gap="large")
    with brand:
        st.markdown(
            logo(dark=True) + '<div class="em-splash"><h1>One connected school.<br><span>No lesson left behind.</span></h1>'
            '<p class="lead">EduMeld brings recorded lessons, notes, worksheets and catch-up into one place, with an AI '
            'assistant that finds anything in seconds. Pilot for ' + esc(cfg.get("school", "")) + '.</p>'
            '<div class="pill-row"><span class="pill">🎥 Recorded sessions</span><span class="pill">✨ AI summaries &amp; lesson Q&amp;A</span>'
            '<span class="pill">🕑 What did I miss?</span><span class="pill">📚 Notes &amp; worksheets</span></div>'
            '<div class="splash-foot">Pilot · Ahmedabad · Students and teachers only</div></div>', unsafe_allow_html=True)
    with right:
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
        st.markdown('<div class="how"><h4>How it works</h4><ol><li>Type your section\'s class code.</li>'
                    '<li>Pick your name from the list.</li><li>You\'re in. Use <b>Log out</b> in the sidebar on a shared device.</li></ol>'
                    '<div class="note">Pilot: students and teachers only. Ask your pilot coordinator if you don\'t have a code.</div></div>',
                    unsafe_allow_html=True)


# ---------------------------------------------------------------- shared pages
def page_dashboard(user, sessions, uploads):
    first = user["name"].split()[-1] if user["role"] == "teacher" else user["name"].split()[0]
    hello = f"Welcome, {user['name']}" if user["role"] == "teacher" else f"Hi {first} 👋"
    week_ago = (today() - dt.timedelta(days=7)).isoformat()
    new_week = sum(1 for x in sessions + uploads if x["date"] >= week_ago)
    badge = "👩‍🏫 Teacher portal" if user["role"] == "teacher" else "🎓 Student portal"
    st.markdown(
        f'<div class="hero"><span class="badge">{badge} · {esc(user["section_name"])}</span><h2>{esc(hello)}</h2>'
        f'<p>{fmt_date(today())} · {esc(config().get("school", ""))}</p>'
        f'<div class="hero-stats"><div><b>{len(sessions)}</b><small>Sessions recorded</small></div>'
        f'<div><b>{len(uploads)}</b><small>Notes and worksheets</small></div>'
        f'<div><b>{new_week}</b><small>New in the last 7 days</small></div></div></div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        list_card("Latest sessions", f"{len(sessions)} in total", sessions[:4], "session")
    with b:
        list_card("Latest notes and worksheets", f"{len(uploads)} in total", uploads[:4], "upload")
    st.markdown('<div class="card-h" style="margin-top:6px"><h3>Quick actions</h3></div>', unsafe_allow_html=True)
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
    if q3.button("✨ Ask EduMeld AI", use_container_width=True, type="primary"):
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
    page_head("Notes & worksheets", "Everything your teachers have shared with your class.", "Library")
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
        with st.container(border=True, key=f"card_lib_{u['id']}"):
            st.markdown(f"**{esc(u['title'])}**  \n<span class='em-pill'>{u['kind']}</span>{subject_badge(u['subject'])} "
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
    page_head("Sessions", "Recorded lessons with key points and a transcript you can question.", "Recorded sessions")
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
    page_head("What did I miss?", "Pick the day you were away to see every session and upload from that day.", "Catch-up")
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
        with st.container(border=True, key=f"card_miss_s_{s['id']}"):
            st.markdown(f"**{esc(s['subject'])}: {esc(s['title'])}**")
            st.write(short_summary(s))
            for k in s.get("key_points", [])[:3]:
                st.markdown(f"- {k}")
            if st.button("Open session", key=f"m_open_{s['id']}"):
                st.session_state["ses_pick"] = s["id"]
                st.session_state["ses_subj"] = "All"
                go("Sessions")
    for u in us:
        with st.container(border=True, key=f"card_miss_u_{u['id']}"):
            st.markdown(f"**{esc(u['title'])}** · {u['kind']} · {esc(u['subject'])}")
            file_actions(u, "m_" + u["id"])


def page_assistant(user, sessions, uploads):
    page_head("Ask EduMeld AI", "Scripted pilot assistant: it searches your class's real sessions, notes and worksheets.", "Assistant")
    st.markdown('<div class="ai-head"><div class="ico">✨</div><div><b>EduMeld AI</b><small><span class="dot"></span>Your school assistant</small></div></div>', unsafe_allow_html=True)
    chat = st.session_state.setdefault("chat", [])
    if not chat:
        chat.append({"role": "assistant", "content": f"Hi {user['name'].split()[0]}! Ask me *What did I miss on Monday?*, "
                                                     "*Find notes on chain rule*, or a question about a lesson."})
    picked = None
    with st.container(key="chips"):
        sugg = st.columns(3)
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
    page_head("Upload notes and worksheets", f"PDF, DOCX or images, up to {MAX_MB} MB. Students in {user['section_name']} see them straight away.", "Teacher tools")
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
    page_head("Add a session", "Paste the transcript or upload a .txt/.srt/.vtt file. EduMeld writes the summary and key points automatically.", "Teacher tools")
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
        initials = "".join(w[0] for w in re.sub(r"^(Mr|Mrs|Ms|Dr)\.?\s+", "", user["name"]).split()[:2]).upper()
        portal = "Teacher" if user["role"] == "teacher" else "Student"
        st.markdown(
            logo() + f'<div class="sb-school"><span class="ico">🏫</span><div><b>{esc(config().get("school", ""))}</b>Ahmedabad · Pilot</div></div>'
            f'<div class="sb-label">{portal} portal</div>'
            f'<div class="sb-user"><span class="av{" teal" if portal == "Teacher" else ""}">{esc(initials)}</span>'
            f'<div><b>{esc(user["name"])}</b><small>{portal} · {esc(user["section_name"])}</small></div></div>', unsafe_allow_html=True)
        st.radio("Go to", pages, key="nav", label_visibility="collapsed")
        with st.container(key="sb_ai"):
            st.markdown('<span class="sb-ai-t">✨ EduMeld Assistant</span><p class="sb-ai-p">Find notes, open a recording or catch up on a missed class.</p>',
                        unsafe_allow_html=True)
            if st.button("Open assistant", key="sb_ai_btn", use_container_width=True):
                go("Ask EduMeld AI")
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
