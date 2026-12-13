"""Ketchup school app pilot. Streamlit app for students, teachers, parents and school admin (class-code login)."""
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
import streamlit.components.v1 as components
from pathlib import Path

from edumeld import llm
from edumeld.assistant import answer, short_summary, fmt_date
from edumeld.storage import GitHubStore, LocalStore, StoreError
from edumeld.textutil import parse_transcript, summarise, retrieve, match_score
from edumeld.theme import (book_css, BASE_CSS, PHONE_CSS, FULL_CSS, FX_CSS, AVATARS, AVATAR_COLOURS, KIND_ICON, CREST, COMIC_CSS,
                           logo, subject_style)
from edumeld.mascot import MASCOT, MASCOT_URI
from edumeld import ibcp
from edumeld.palettes import THEMES, DEFAULT_THEME, theme_css, swatch_html, resolve as resolve_theme
from edumeld.player import player_html

ROOT = os.path.dirname(os.path.abspath(__file__))
IST = ZoneInfo("Asia/Kolkata")
MAX_MB = 10
FILE_TYPES = ["pdf", "docx", "png", "jpg", "jpeg", "webp"]
SUBJECTS = ibcp.CRS + ibcp.DP + ibcp.CORE + ["Other"]
KINDS = ["Notes", "Worksheet", "Slides", "Other"]
MAX_FAILS, LOCK_SECONDS = 5, 30
ROLE_NAME = {"student": "Student", "teacher": "Teacher", "parent": "Parent", "admin": "Admin"}
CODE_ROLES = {"STU": "student", "TCH": "teacher", "PAR": "parent", "ADM": "admin"}
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
DEFAULT_AVATAR = {"student": "🎓", "teacher": "📚", "parent": "🌿", "admin": "🦉"}

from edumeld.mascot import FAVICON_PATH as _FAV
st.set_page_config(page_title="Ketchup", page_icon=_FAV, layout="wide", initial_sidebar_state="expanded")
ss = st.session_state


# ---------------------------------------------------------------- helpers
def H(html):
    st.markdown(html, unsafe_allow_html=True)


def esc(s):
    return (str(s if s is not None else "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def secret(name, default=None):
    """Read a Streamlit secret. Also finds it inside a [section] or under a lower-case name, so a key pasted
    slightly differently in the Secrets box still works."""
    try:
        val = st.secrets.get(name)
        if val:
            return val
        for k, v in st.secrets.items():
            if k.lower() == name.lower() and v:
                return v
            if hasattr(v, "items"):
                for k2, v2 in v.items():
                    if k2.lower() == name.lower() and v2:
                        return v2
    except Exception:
        pass
    # Hosts other than Streamlit Cloud (Render) pass secrets as environment variables.
    env = os.environ.get(name) or os.environ.get(name.upper())
    return env if env else default


def secrets_dict():
    try:
        return dict(st.secrets)
    except Exception:
        return {}


def now():
    return dt.datetime.now(IST)


def today():
    return now().date()


def d(s):
    return dt.date.fromisoformat(s)


def short_date(s):
    x = d(s) if isinstance(s, str) else s
    return f"{x.strftime('%a')} {x.day} {x.strftime('%b')}"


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


def _data(name):
    p = os.path.join(ROOT, "data", name)
    return load_json(p, os.path.getmtime(p))


def config():
    return _data("config.json")


def seed():
    return _data("seed.json")


def demo():
    return _data("demo.json")


@st.cache_data(ttl=20, show_spinner=False)
def read_meta_cached():
    return get_store().read_meta()


@st.cache_data(max_entries=64, show_spinner=False)
def read_file_cached(path):
    return get_store().get_file(path)


def meta():
    try:
        return read_meta_cached()
    except StoreError as e:
        st.warning(f"Couldn't reach the class storage right now ({e}). Showing sample content only.")
        return {"uploads": [], "sessions": []}


def save_meta(mutate, message):
    get_store().update_meta(mutate, message)
    read_meta_cached.clear()


def in_section(x, section):
    return section is None or x.get("section") in ("*", section)


def class_data(section):
    """Sessions, uploads and assignments for a section (None = whole school, for admin)."""
    m, sd, dm = meta(), seed(), demo()
    sessions = [s for s in sd["sessions"] + m.get("sessions", []) if in_section(s, section)]
    uploads = [u for u in sd["uploads"] + m.get("uploads", []) if in_section(u, section)]
    assigns = [a for a in dm["assignments"] + m.get("assignments", []) if in_section(a, section)]
    sessions.sort(key=lambda s: (s["date"], s.get("created", "")), reverse=True)
    uploads.sort(key=lambda u: (u["date"], u.get("created", "")), reverse=True)
    assigns.sort(key=lambda a: a["due"])
    return sessions, uploads, assigns


def profile(uid):
    return meta().get("profiles", {}).get(uid, {})


def done_ids(uid):
    return set(meta().get("done", {}).get(uid, []))


def learner_id(user):
    return user["child"]["id"] if user["role"] == "parent" else user["id"]


def display_name(user):
    return profile(user["id"]).get("nickname") or user["name"]


def avatar(user, size=38):
    p = profile(user["id"])
    emo = p.get("avatar") or DEFAULT_AVATAR[user["role"]]
    col = AVATAR_COLOURS.get(p.get("colour", "Gold"), "#C9A227")
    return f'<span class="av" style="background:{col}22;width:{size}px;height:{size}px">{emo}</span>'


def page_head(title, sub="", eyebrow=""):
    e = f'<div class="eyebrow">{esc(eyebrow)}</div>' if eyebrow else ""
    p = f"<p>{esc(sub)}</p>" if sub else ""
    H(f'<div class="ph">{e}<h1>{esc(title)}</h1>{p}</div>')


def sic(subject, emoji=None):
    e, c, s = subject_style(subject)
    return f'<div class="sic" style="background:{s};color:{c}">{emoji or e}</div>'


def icon_box(emoji, bg="var(--gold-soft)"):
    return f'<div class="sic" style="background:{bg}">{emoji}</div>'


def row(icon_html, title, small, right=""):
    return f'<div class="row">{icon_html}<div class="t"><b>{esc(title)}</b><small>{small}</small></div>{right}</div>'


def card(title, body, sub="", fx=""):
    f = f'<span class="fx">{esc(fx)}</span>' if fx else ""
    H(f'<div class="card">{f}<div class="card-h"><h3>{esc(title)}</h3><span class="sub">{esc(sub)}</span></div>{body}</div>')


def grid(n, wide):
    return st.columns(n, gap="medium") if wide else [st.container() for _ in range(n)]


def go(page):
    ss["page"] = page
    ss["search_open"] = False
    st.rerun()


def footer():
    where = "GitHub data branch" if get_store().kind == "github" else "local disk (development mode)"
    H(f'<div class="em-footer">Ketchup · Pilot for {esc(config().get("school", ""))}<br>'
      f'Timetable, attendance and some assignments are demo data · AI features are scripted · Storage: {where}</div>')


# ---------------------------------------------------------------- login (class code + roster)
def normalise_code(raw):
    c = re.sub(r"[\s_–—]+", "-", (raw or "").strip().upper())
    return re.sub(r"-+", "-", c).strip("-")


def match_code(raw):
    """Return (section_id or None, role) or None. Codes are stored only as salted PBKDF2 hashes."""
    cfg = config()
    code = normalise_code(raw)
    m = re.fullmatch(r"([A-Z0-9]{2,8})-(STU|TCH|PAR|ADM)-([A-Z0-9]{4,8})", code)
    if not m:
        return None
    h = hashlib.pbkdf2_hmac("sha256", code.encode(), bytes.fromhex(cfg["salt"]), cfg.get("iterations", 120000)).hex()
    if m.group(2) == "ADM":
        return (None, "admin") if hmac.compare_digest(h, cfg.get("admin", {}).get("code_hash", "")) else None
    role = CODE_ROLES[m.group(2)]
    for sid, sec in cfg["sections"].items():
        if hmac.compare_digest(h, sec.get(f"{role}_code_hash", "")):
            return sid, role
    return None


def logout():
    view = ss.get("view")
    for k in list(ss.keys()):
        del ss[k]
    if view:
        ss["view"] = view


def roster(section, role):
    cfg = config()
    if role == "admin":
        return [{"id": p["id"], "name": p["name"], "label": f'{p["name"]} ({p["title"]})'} for p in cfg["admin"]["staff"]]
    sec = cfg["sections"][section]
    if role == "teacher":
        return [{**p, "label": f'{p["name"]} ({p["subject"]})'} for p in sec["teachers"]]
    if role == "parent":
        return [{"id": p["id"].replace("-S", "-P"), "name": f"Parent of {p['name']}", "child": p, "label": f"Parent of {p['name']}"}
                for p in sec["students"]]
    return [{**p, "label": p["name"]} for p in sec["students"]]


def login_screen(wide):
    cfg = config()
    splash = (logo("School pilot") +
              f'<div class="splash"><div class="mascot">{MASCOT}</div><h1>One connected school.<em>No lesson left behind.</em></h1>'
              '<p class="lead">Recorded lessons, notes, homework, timetable and catch-up in one place, with an AI assistant '
              f'that finds anything in seconds. Pilot for {esc(cfg.get("school", ""))}, Ahmedabad.</p>'
              '<div class="pills"><span class="pill">🎥 Recorded sessions</span><span class="pill">✨ AI summaries</span>'
              '<span class="pill">🕑 Smart Absence Recovery</span><span class="pill">👪 Parent view</span></div></div>')
    how = ('<div class="how"><h4>How it works</h4><ol><li>Type the class code your school gave you.</li>'
           '<li>Pick your name from the list.</li><li>You\'re in. Log out from your avatar on a shared device.</li></ol>'
           '<div class="note">Codes exist for students, teachers, parents and school admin. No email or password needed.</div></div>')
    if wide:
        a, b = st.columns([11, 9], gap="large")
    else:
        a = b = st.container()
    with a:
        H(splash)
    with b:
        pending = ss.get("pending")
        if not pending:
            st.subheader("Sign in with your class code")
            locked_for = int(ss.get("lock_until", 0) - time.time())
            with st.form("code_form", clear_on_submit=False):
                code = st.text_input("Class code", placeholder="e.g. G12A-STU-7K3QXM", key="code_input")
                go_ = st.form_submit_button("Continue", type="primary", use_container_width=True)
            if go_:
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
            H(how)
        else:
            role, sid = pending["role"], pending["section"]
            where = "School office" if role == "admin" else cfg["sections"][sid]["name"]
            st.subheader(f"{where}: {ROLE_NAME[role]} sign-in")
            st.success("Code accepted. Now pick your name from the list.")
            people = roster(sid, role)
            with st.form("name_form"):
                idx = st.selectbox("Who are you?", range(len(people)), format_func=lambda i: people[i]["label"], index=None,
                                   placeholder="Choose your name")
                go_ = st.form_submit_button("Enter Ketchup", type="primary", use_container_width=True)
            if go_:
                if idx is None:
                    st.warning("Please choose your name first.")
                else:
                    p = people[idx]
                    ss["user"] = {"id": p["id"], "name": p["name"], "role": role, "section": sid,
                                  "section_name": where, "subject": p.get("subject"), "child": p.get("child")}
                    ss.pop("pending", None)
                    ss["page"] = "Dashboard"
                    st.rerun()
            if st.button("Use a different code"):
                ss.pop("pending", None)
                st.rerun()


# ---------------------------------------------------------------- shared data views
def ibcp_choice(user):
    """The student's CRS and DP subjects (a parent sees their child's)."""
    c = profile(learner_id(user)).get("ibcp") or {}
    if c.get("crs") and c.get("dp") and not ibcp.check(c["crs"], c["dp"]):
        return c["crs"], c["dp"]
    return ibcp.default_choice(learner_id(user))


def my_subjects(user):
    crs, dp = ibcp_choice(user)
    return set([crs] + dp + ibcp.CORE)


def for_me(items, user):
    """Keep what belongs to the student's own subjects, plus anything outside the IBCP list."""
    mine = my_subjects(user)
    return [x for x in items if ibcp.norm(x.get("subject", "")) in mine or ibcp.norm(x.get("subject", "")) not in ibcp.ALL]


def timetable_for(user, day, date=None):
    if user["role"] in ("student", "parent"):
        crs, dp = ibcp_choice(user)
        return ibcp.student_day(crs, dp, day, date)
    if user["role"] == "teacher" and ibcp.norm(user.get("subject") or "") in ibcp.ALL:
        return ibcp.teacher_day(user["subject"], day, date)
    tt = demo()["timetable"]
    if user["role"] == "teacher":
        out = []
        for sid, week in tt.items():
            for p in week.get(day, []):
                if p["teacher"] == user["name"]:
                    out.append({**p, "section": config()["sections"][sid]["name"]})
        return sorted(out, key=lambda p: p["start"])
    return tt.get(user["section"] or "G12A", {}).get(day, [])


SIDE_JOKES = [
    "Why did the tomato blush? It saw the timetable for Monday.",
    "Teacher: who was absent yesterday? The baby tomato: 👀",
    "Homework? What's that?",
    "Catch up today, or get squashed tomorrow.",
    "Notes > excuses. Every single time.",
    "Missed a class? Ketchup has the replay, bro.",
    "Be the father tomato. Never the baby one.",
]


def sidebar_extras(user, ctx):
    """Fills the side menu: the next class, a few counts and a joke of the day."""
    try:
        day = school_day()
        periods = timetable_for(user, DAYS[day.weekday()], day)
    except Exception:
        periods, day = [], today()
    t = now().strftime("%H:%M")
    if day == today():
        nxt = next((q for q in periods if q["start"] > t), None)
        live = next((q for q in periods if q["start"] <= t < q["end"]), None)
        head = "On now" if live else "Up next"
        p = live or nxt
    else:
        p = periods[0] if periods else None
        head = f"First class {short_date(day)}"
    if p:
        H(f'<div class="sb-next"><span class="k">{esc(head)}</span><b>{esc(p["subject"])}</b>'
          f'<small>{esc(p["start"])}–{esc(p["end"])} · {esc(p.get("room", ""))}</small></div>')
    elif day == today() and periods:
        H('<div class="sb-next done"><span class="k">Today</span><b>Classes are over 🎉</b><small>Time to catch up on anything you missed.</small></div>')
    done = done_ids(learner_id(user)) if user["role"] != "admin" else set()
    todo = len([a for a in ctx["assigns"] if a["id"] not in done])
    stats = [(todo, "To do"), (len(ctx["sessions"]), "Sessions"), (len(ctx["uploads"]), "Notes")]
    H('<div class="sb-stats">' + "".join(f'<div><b>{v}</b><small>{k}</small></div>' for v, k in stats) + '</div>')
    joke = SIDE_JOKES[today().toordinal() % len(SIDE_JOKES)]
    H(f'<div class="sb-joke"><span class="m">{MASCOT}</span><div><span class="k">Joke of the day</span><p>{esc(joke)}</p></div></div>')


def school_day(x=None):
    x = x or today()
    while x.weekday() > 4:
        x += dt.timedelta(days=1)
    return x


def period_rows(periods, day_date):
    t = now().strftime("%H:%M")
    is_today = day_date == today()
    nxt = next((q for q in periods if q["start"] > t), None) if is_today else None
    live = any(q["start"] <= t < q["end"] for q in periods) if is_today else False
    out = []
    for p in periods:
        right, cls = "", "row"
        if is_today and p["start"] <= t < p["end"]:
            right, cls = '<span class="badge ok">● Now</span>', "row now"
        elif is_today and t >= p["end"]:
            right = '<span class="badge grey">Done</span>'
        elif p is nxt and not live:
            right = '<span class="badge">Next</span>'
        extra = f' · {esc(p["section"])}' if p.get("section") else ""
        out.append(f'<div class="{cls}"><div class="time">{p["start"]}<br>{p["end"]}</div>{sic(p["subject"])}'
                   f'<div class="t"><b>{esc(p["subject"])}</b><small>{esc(p["room"])} · {esc(p["teacher"])}{extra}</small></div>{right}</div>')
    return "".join(out) or '<div class="empty">No classes.</div>'


def assignment_status(a, done):
    if a["id"] in done:
        return "Done", "ok"
    left = (d(a["due"]) - today()).days
    if left < 0:
        return "Overdue", "bad"
    if left <= 2:
        return ("Due today" if left == 0 else f"Due in {left} day{'s' if left > 1 else ''}"), "warn"
    return f"Due {short_date(a['due'])}", ""


def absent_day(user):
    """Demo attendance: each student has one absence on a recent recorded day."""
    if user["role"] not in ("student", "parent"):
        return None
    try:
        n = int(learner_id(user).split("-S")[-1])
    except ValueError:
        n = 1
    days = demo()["absence_days"]
    return days[(n - 1) % len(days)]


def notifications(user, sessions, uploads, assigns):
    items = []
    week = (today() - dt.timedelta(days=7)).isoformat()
    for a in demo()["announcements"]:
        items.append({"id": a["id"], "icon": "📣", "title": a["title"], "meta": f'{a["from"]} · {short_date(a["date"])}', "date": a["date"]})
    for s in sessions:
        if s["date"] >= week:
            items.append({"id": "s-" + s["id"], "icon": "🎥", "title": f"New session: {s['title']}", "meta": f"{s['subject']} · {short_date(s['date'])}", "date": s["date"]})
    for u in uploads:
        if u["date"] >= week:
            items.append({"id": "u-" + u["id"], "icon": KIND_ICON.get(u["kind"], "📄"), "title": f"{u['kind']} added: {u['title']}",
                          "meta": f"{u['subject']} · {short_date(u['date'])}", "date": u["date"]})
    if user["role"] in ("student", "parent"):
        done = done_ids(learner_id(user))
        for a in assigns:
            left = (d(a["due"]) - today()).days
            if a["id"] not in done and -3 <= left <= 3:
                items.append({"id": "a-" + a["id"], "icon": "⏰", "title": f"{'Overdue' if left < 0 else 'Due soon'}: {a['title']}",
                              "meta": f"{a['subject']} · due {short_date(a['due'])}", "date": a["due"]})
    items.sort(key=lambda x: x["date"], reverse=True)
    return items[:14]


# ---------------------------------------------------------------- dashboards
def next_test(user):
    """The next test that touches this person's subjects, from the school's G12 sheet."""
    if user["role"] in ("student", "parent"):
        blocks = {ibcp.block_of(x) for x in ibcp_choice(user)[1]}
    elif user["role"] == "teacher":
        blocks = {ibcp.block_of(ibcp.norm(user.get("subject") or ""))}
    else:
        blocks = set(ibcp.BLOCKS)
    for day, _s, _e, kind, block, mine in ibcp.dates_for(blocks):
        if kind == "Test" and mine and d(day) >= today():
            return d(day), block
    return None


def dash_panels(user, ctx, day, periods, pending, stats, bubble, hello):
    """Home as a comic page: what's next, what's due, what follows, and the next test or the week's numbers."""
    t = now().strftime("%H:%M")
    real = [p for p in periods if p["subject"] not in ("Study period",)]
    if day == today():
        live = next((q for q in periods if q["start"] <= t < q["end"]), None)
        nxt = live or next((q for q in periods if q["start"] > t), None)
        cap = (f"ON NOW · {nxt['start']}" if live else f"UP NEXT · {nxt['start']}") if nxt else "DONE FOR TODAY"
    else:
        nxt = periods[0] if periods else None
        cap = f"FIRST CLASS · {day.strftime('%a').upper()} {nxt['start']}" if nxt else "NO CLASSES"
    if nxt:
        big = (f'<div class="pt">{esc(nxt["subject"])}</div><small>{esc(nxt.get("room", ""))}'
               f'{" · " + esc(nxt["teacher"]) if nxt.get("teacher") else ""}</small>')
    else:
        big = '<div class="pt">Classes are over</div><small>catch up on anything you missed</small>'
    after = [q for q in periods if nxt and q["start"] > nxt["start"]][:4]
    then = "<br>".join(f'{esc(q["start"])} {esc(q["subject"])}' for q in after) or "nothing after this. freedom."
    if user["role"] == "teacher":
        due = f'<span class="cap">THIS WEEK</span><div class="pt">{stats[2][0]} homework set</div><small>{stats[1][0]} uploads · {stats[0][0]} videos</small>'
    elif pending:
        a = sorted(pending, key=lambda x: x.get("due", ""))[0]
        late = a.get("due", "") < today().isoformat()
        due = (f'<span class="cap">{"LATE · WAS DUE" if late else "DUE"} {esc(short_date(a["due"])).upper()}</span><div class="pt">{esc(a["title"])}</div>'
               f'<small>{esc(a["subject"])}{" + " + str(len(pending) - 1) + " more" if len(pending) > 1 else ""}</small>'
               + ('<span class="sfx" style="right:6px;bottom:2px;font-size:22px;rotate:-6deg">UH OH</span>' if len(pending) >= 3 else ""))
    else:
        due = '<span class="cap">DUE</span><div class="pt">Nothing!</div><small>go touch grass</small>'
    test = next_test(user)
    if test:
        when = "TODAY" if test[0] == today() else test[0].strftime("%a %d %b").upper()
        wide = (f'<span class="cap">TEST · {when}</span><span class="sfx" style="left:12px;top:34px;font-size:32px;rotate:-5deg">DUN DUN DUN</span>'
                f'<div class="pt" style="margin-top:46px">the {esc(test[1])} test.</div>'
                f'<img class="pm" style="width:62px;rotate:-14deg" src="{MASCOT_URI}" alt="">')
    else:
        notes = notifications(user, ctx["sessions"], ctx["uploads"], ctx["assigns"])
        wide = ('<span class="cap">YOUR WEEK</span><div class="stats">'
                + "".join(f"<div><b>{v}</b><span>{esc(k).upper()}</span></div>" for v, k in stats) + "</div>"
                + (f'<span class="sfx" style="right:10px;top:8px;font-size:24px;rotate:8deg">POW! {len(notes)} NEW</span>' if notes else ""))
    head = f'{day.strftime("%a %d %b").upper()}' if day == today() else f'NEXT UP: {day.strftime("%a %d %b").upper()}'
    sub = f"{hello}. {len(real)} class{'es' if len(real) != 1 else ''}" + (f", {len(pending)} thing{'s' if len(pending) != 1 else ''} due" if user["role"] != "teacher" else "")
    page_head(head, sub, "TODAY")
    return ('<div class="dpanels">'
            f'<div class="pn big"><span class="cap">{esc(cap)}</span>{big}<img class="pm" src="{MASCOT_URI}" alt=""><div class="bub">{esc(bubble)}</div></div>'
            f'<div class="pn tilt">{due}</div>'
            f'<div class="pn"><span class="cap">THEN</span><div class="pl">{then}</div></div>'
            f'<div class="pn wide">{wide}</div></div>')


def page_dashboard(user, ctx):
    if user["role"] == "admin":
        return page_admin_home(user, ctx)
    sessions, uploads, assigns, wide = ctx["sessions"], ctx["uploads"], ctx["assigns"], ctx["wide"]
    role = user["role"]
    name = display_name(user)
    hello = f"yo {name.split()[0]}" if role == "student" else (f"hey {name.split()[0]}" if role == "parent" else f"Welcome, {name}")
    done = done_ids(learner_id(user))
    pending = [a for a in assigns if a["id"] not in done]
    if role == "teacher":
        stats = [(len([s for s in sessions if s.get("teacher") == user["name"]]), "My sessions"),
                 (len([u for u in uploads if u.get("teacher") == user["name"]]), "My uploads"),
                 (len([a for a in assigns if a.get("teacher") == user["name"]]), "Homework set")]
    else:
        stats = [(len(sessions), "Sessions"), (len(uploads), "Notes & sheets"), (len(pending), "To do")]
    st_html = "".join(f"<div><b>{v}</b><small>{esc(k)}</small></div>" for v, k in stats)
    day = school_day()
    periods = timetable_for(user, DAYS[day.weekday()], day)
    test = next((p for p in periods if p["subject"] == "Test"), None)
    classes = len([p for p in periods if p["subject"] not in ("Study period", "Test")])
    if test and day == today():
        bubble = "test today!!"
    elif day == today():
        bubble = f"{classes} classes today" if classes else "free day?!"
    else:
        bubble = "rest up. school's out"
    H(dash_panels(user, ctx, day, periods, pending, stats, bubble, hello))
    ab = absent_day(user)
    if ab and ab >= (today() - dt.timedelta(days=7)).isoformat():
        missed = [s for s in sessions if s["date"] == ab]
        who = "You" if role == "student" else user["child"]["name"].split()[0]
        H(f'<div class="callout"><b>{who} missed {len(missed)} recorded class{"es" if len(missed) != 1 else ""} on {fmt_date(d(ab))}.</b>'
          f'<p>The catch-up pack is ready: AI summaries, notes and the homework announced that day.</p></div>')
        if st.button("✨ Start catching up", type="primary", use_container_width=True, key="dash_catchup"):
            ss["miss_from"], ss["miss_to"] = d(ab), d(ab)
            go("What did I miss?")
    a, b = grid(2, wide)
    with a:
        card("Today's classes" if day == today() else f"Classes on {short_date(day)}",
             period_rows(periods, day), "G12 timetable", fx="DUN DUN DUN" if test else "")
        if role != "teacher":
            rows_ = "".join(row(sic(x["subject"]), x["title"], f'{esc(x["subject"])} · {esc(x["teacher"])}',
                                '<span class="badge {1}">{0}</span>'.format(*assignment_status(x, done))) for x in pending[:4])
            card("Due soon", rows_ or '<div class="empty">All done. Go touch grass.</div>', f"{len(pending)} open",
                 fx="UH OH" if len(pending) >= 3 else "")
    with b:
        rows_ = "".join(row(sic(s["subject"]), s["title"], f'{esc(s["subject"])} · {short_date(s["date"])}', '<span class="badge dark">AI summary</span>')
                        for s in sessions[:3])
        card("Latest sessions", rows_ or '<div class="empty">No sessions yet.</div>', f"{len(sessions)} total")
        rows_ = "".join(row(sic(u["subject"], KIND_ICON.get(u["kind"])), u["title"], f'{esc(u["subject"])} · {short_date(u["date"])}',
                            f'<span class="badge">{esc(u["kind"])}</span>') for u in uploads[:3])
        card("Latest notes & worksheets", rows_ or '<div class="empty">Nothing yet.</div>', f"{len(uploads)} total")
    ann = "".join(row(icon_box("📣"), x["title"], f'{esc(x["from"])} · {short_date(x["date"])}') for x in demo()["announcements"])
    card("Announcements", ann)


def page_admin_home(user, ctx):
    cfg = config()
    sessions, uploads, assigns, wide = ctx["sessions"], ctx["uploads"], ctx["assigns"], ctx["wide"]
    secs = cfg["sections"]
    n_st = sum(len(s["students"]) for s in secs.values())
    n_t = len({t["name"] for s in secs.values() for t in s["teachers"]})
    real_up = [u for u in uploads if not u.get("seed")]
    consent = sum(1 for u in real_up if u.get("consent"))
    pct = round(100 * consent / len(real_up)) if real_up else 100
    H(f'<div class="hero"><div class="eyebrow">Admin · School office</div><h2>School <em>overview</em></h2>'
      f'<p>{fmt_date(today())} · {esc(cfg.get("school", ""))}</p><div class="hero-stats">'
      f'<div><b>{len(secs)}</b><small>Pilot sections</small></div><div><b>{n_st}</b><small>Students</small></div><div><b>{n_t}</b><small>Teachers</small></div></div></div>')
    H(f'<div class="kpis"><div class="kpi"><small>Sessions</small><b>{len(sessions)}</b></div><div class="kpi"><small>Notes &amp; sheets</small><b>{len(uploads)}</b></div>'
      f'<div class="kpi"><small>Assignments</small><b>{len(assigns)}</b></div><div class="kpi"><small>Upload consent</small><b>{(str(pct) + "%") if real_up else "—"}</b><i>{f"{consent}/{len(real_up)} uploads" if real_up else "no uploads yet"}</i></div></div>')
    a, b = grid(2, wide)
    by = {}
    for u in uploads:
        by[u["subject"]] = by.get(u["subject"], 0) + 1
    mx = max(by.values()) if by else 1
    bars = "".join(f'<div class="b"><span>{esc(k)}</span><em><i style="width:{100 * v / mx:.0f}%"></i></em><b>{v}</b></div>'
                   for k, v in sorted(by.items(), key=lambda x: -x[1]))
    with a:
        card("Materials by subject", f'<div class="bars">{bars}</div>', "All sections")
        card("Sections", "".join(row(icon_box("🏫"), s["name"], f'{len(s["students"])} students · {len(s["teachers"])} teachers',
                                     '<span class="badge ok">Codes active</span>') for s in secs.values()))
    with b:
        m = meta()
        acts = sorted([("⬆️", u["title"], u.get("teacher", ""), u.get("created", u["date"])) for u in m.get("uploads", [])] +
                      [("🎙️", s["title"], s.get("teacher", ""), s.get("created", s["date"])) for s in m.get("sessions", [])] +
                      [("📝", x["title"], x.get("teacher", ""), x.get("created", x["due"])) for x in m.get("assignments", [])],
                      key=lambda x: x[3], reverse=True)[:6]
        card("Recent activity", "".join(row(icon_box(i), t, f'{esc(w)} · {esc(c[:10])}') for i, t, w, c in acts)
             or '<div class="empty">No teacher activity yet. Seed content is shown to classes.</div>', "Live from storage")
        card("Pilot health", row(icon_box("✅", "var(--ok-soft)"), "Sign-in", "Class codes, salted hashes, 5-try lockout") +
             row(icon_box("🔒", "var(--ok-soft)"), "Storage", "Data branch through a repo-scoped key") +
             row(icon_box("🧪"), "Demo data", "Timetable, attendance and some assignments"))


def page_sections(user, ctx):
    page_head("Sections & codes", "Rosters and sign-in codes for each pilot section. Codes are stored only as salted hashes.", "Admin")
    cfg = config()
    for sid, s in cfg["sections"].items():
        with st.container(key=f"card_sec_{sid}"):
            H(f'<div class="card-h"><h3>{esc(s["name"])}</h3><span class="sub">{sid}</span></div>'
              + "".join(f'<span class="badge {"ok" if s.get(k + "_code_hash") else "bad"}">{ROLE_NAME[k]} code {"✓" if s.get(k + "_code_hash") else "missing"}</span>'
                        for k in ("student", "teacher", "parent")))
            with st.expander(f"Roster: {len(s['students'])} students, {len(s['teachers'])} teachers"):
                H("".join(row(sic(t["subject"]), t["name"], esc(t["subject"])) for t in s["teachers"]) +
                  "".join(row(icon_box("🎓"), p["name"], p["id"]) for p in s["students"]))
    ok = bool(cfg.get("admin", {}).get("code_hash"))
    badge = '<span class="badge ok">Active ✓</span>' if ok else '<span class="badge bad">Missing</span>'
    H(f'<div class="card">{row(icon_box("🦉"), "School admin code", "One code for the school office", badge)}</div>')
    st.caption("Plain codes are kept offline by the pilot coordinator and are never committed. Regenerate with admin_tools/generate_codes.py.")


def page_consent(user, ctx):
    page_head("Consent log", "Every teacher upload records who confirmed the sharing consent and when.", "Admin")
    real = [u for u in ctx["uploads"] if not u.get("seed")]
    if not real:
        st.info("No teacher uploads yet. Sample materials don't need consent.")
    for u in real:
        when = (u.get("consent_at") or u["date"])[:16].replace("T", " ")
        badge = '<span class="badge ok">Consent ✓</span>' if u.get("consent") else '<span class="badge bad">No consent recorded</span>'
        H(f'<div class="card">{row(sic(u["subject"], KIND_ICON.get(u["kind"])), u["title"], esc(u.get("teacher", "")) + " · " + esc(when), badge)}</div>')


# ---------------------------------------------------------------- timetable, homework, library, sessions, catch-up
def page_timetable(user, ctx):
    who = {"student": "your", "teacher": "your", "parent": "your child's"}.get(user["role"], "the")
    page_head("Timetable", f"This week's periods for {who} classes. The live period is highlighted.", "Schedule · G12")
    day0 = school_day()
    monday = day0 - dt.timedelta(days=day0.weekday())
    if ss.get("tt_day") not in DAYS:
        ss["tt_day"] = DAYS[day0.weekday()]
    st.segmented_control("Day", DAYS, key="tt_day", label_visibility="collapsed")
    day = ss.get("tt_day") or DAYS[day0.weekday()]
    dd = monday + dt.timedelta(days=DAYS.index(day))
    card(fmt_date(dd), period_rows(timetable_for(user, day, dd), dd), ibcp.BREAKS)
    key_dates_card(user)


def key_dates_card(user):
    """December tests and IA check-ins from the school's sheet, marked for this person's subjects."""
    if user["role"] in ("student", "parent"):
        crs, dp = ibcp_choice(user)
        blocks = {ibcp.block_of(s) for s in dp}
    elif user["role"] == "teacher":
        blocks = {ibcp.block_of(ibcp.norm(user.get("subject") or ""))}
    else:
        blocks = set(ibcp.BLOCKS)
    rows = []
    for day, start, end, kind, block, mine in ibcp.dates_for(blocks):
        if d(day) < today():
            continue
        when = short_date(d(day)) + (f" · {start} to {end}" if start else " · test slot")
        badge = '<span class="badge">Yours</span>' if mine else '<span class="badge grey">Not yours</span>'
        rows.append(row(sic("Test" if kind == "Test" else "Reflective Project"), f"{kind}: {block}", esc(when), badge))
    if rows:
        card("Tests and IA check-ins", "".join(rows), "From the G12 sheet")


def page_assignments(user, ctx):
    role, assigns = user["role"], ctx["assigns"]
    if role == "teacher":
        page_head("Assignments", "Set homework for your class and see who has finished it.", "Teacher tools")
        with st.form("assign_form", clear_on_submit=True):
            title = st.text_input("Assignment title", placeholder="e.g. Exercise 6A, questions 1 to 10")
            c1, c2 = st.columns(2)
            subj_default = SUBJECTS.index(user["subject"]) if user.get("subject") in SUBJECTS else 0
            subject = c1.selectbox("Subject", SUBJECTS, index=subj_default, key="as_subj")
            due = c2.date_input("Due date", value=today() + dt.timedelta(days=3), format="DD/MM/YYYY")
            details = st.text_area("Instructions", height=80)
            ok = st.form_submit_button("Set assignment", type="primary")
        if ok:
            if not title.strip():
                st.error("Please add a title.")
            else:
                rec = {"id": "as-" + uuid.uuid4().hex[:8], "section": user["section"], "subject": subject, "title": title.strip(),
                       "due": due.isoformat(), "teacher": user["name"], "teacher_id": user["id"], "points": 10,
                       "details": details.strip(), "session": "", "upload": "", "created": now().isoformat()}
                try:
                    with st.spinner("Saving…"):
                        save_meta(lambda m: m.setdefault("assignments", []).append(rec), f"Add assignment {rec['id']}")
                    st.success(f"Assignment set: “{rec['title']}”.")
                    assigns = class_data(user["section"])[2]
                except StoreError as e:
                    st.error(f"Saving failed: {e}")
        done_all = meta().get("done", {})
        n_students = len(config()["sections"][user["section"]]["students"])
        for a in sorted(assigns, key=lambda x: x["due"], reverse=True):
            n = sum(1 for uid, ids in done_all.items() if a["id"] in ids and uid.startswith(user["section"] + "-S"))
            badge = f'<span class="badge">{n}/{n_students} done</span>'
            H(f'<div class="card">{row(sic(a["subject"]), a["title"], esc(a["subject"]) + " · due " + short_date(a["due"]), badge)}'
              f'<div class="prog"><i style="width:{100 * n / max(n_students, 1):.0f}%"></i></div></div>')
        return
    uid = learner_id(user)
    done = done_ids(uid)
    sub = "Mark homework as done when you finish it." if role == "student" else f"Homework status for {user['child']['name']} (read-only)."
    page_head("Assignments", sub, "Homework")
    n_done = sum(1 for a in assigns if a["id"] in done)
    H(f'<div class="card"><div class="card-h"><h3>Progress</h3><span class="sub">{n_done} of {len(assigns)} done</span></div>'
      f'<div class="prog"><i style="width:{100 * n_done / max(len(assigns), 1):.0f}%"></i></div></div>')
    for a in sorted(assigns, key=lambda x: (x["id"] in done, x["due"])):
        label, cls = assignment_status(a, done)
        with st.container(key=f"card_as_{a['id']}"):
            H(row(sic(a["subject"]), a["title"], f'{esc(a["subject"])} · {esc(a.get("teacher", ""))} · {a.get("points", 10)} pts',
                  f'<span class="badge {cls}">{label}</span>'))
            if a.get("details"):
                st.caption(a["details"])
            if role == "student":
                is_done = a["id"] in done
                if st.button("↩️ Mark as not done" if is_done else "✅ Mark as done", key=f"done_{a['id']}"):
                    def mut(m, aid=a["id"], undo=is_done):
                        lst = m.setdefault("done", {}).setdefault(uid, [])
                        if undo and aid in lst:
                            lst.remove(aid)
                        elif not undo and aid not in lst:
                            lst.append(aid)
                    try:
                        save_meta(mut, f"{'Undo' if is_done else 'Done'} {a['id']} by {uid}")
                        st.rerun()
                    except StoreError as e:
                        st.error(f"Couldn't save: {e}")


def file_actions(item, key):
    if not item.get("path"):
        st.caption("Sample item: no file attached.")
        return
    if st.button("Open file", key=f"open_{key}"):
        ss[f"opened_{key}"] = True
    if ss.get(f"opened_{key}"):
        try:
            data = read_file_cached(item["path"])
        except StoreError as e:
            st.error(f"Couldn't load the file: {e}")
            return
        st.download_button(f"⬇️ Download {item['filename']} ({len(data) / 1024:.0f} KB)", data, file_name=item["filename"],
                           key=f"dl_{key}", mime=item.get("mime") or "application/octet-stream")
        if item["filename"].lower().endswith(("png", "jpg", "jpeg", "webp")):
            st.image(data, use_container_width=True)


def page_library(user, ctx):
    uploads = ctx["uploads"]
    page_head("Notes & worksheets", "Everything your teachers have shared, searchable.", "Library")
    q = st.text_input("Search", placeholder="title, topic or tag", key="lib_q")
    c2, c3 = st.columns(2)
    subj = c2.selectbox("Subject", ["All"] + sorted({u["subject"] for u in uploads}), key="lib_subj")
    kind = c3.selectbox("Type", ["All"] + KINDS, key="lib_kind")
    items = [u for u in uploads if (subj == "All" or u["subject"] == subj) and (kind == "All" or u["kind"] == kind)]
    if q.strip():
        ql = q.lower()
        items = [u for u in items if ql in (u["title"] + " " + u["subject"] + " " + " ".join(u.get("tags", []))).lower()]
    st.caption(f"{len(items)} item(s)")
    for u in items:
        with st.container(key=f"card_lib_{u['id']}"):
            tags = " · ".join(map(esc, u.get("tags", [])))
            H(row(sic(u["subject"], KIND_ICON.get(u["kind"])), u["title"],
                  f'{esc(u["subject"])} · {short_date(u["date"])} · {esc(u.get("teacher", ""))}' + (f" · {tags}" if tags else ""),
                  f'<span class="badge">{esc(u["kind"])}</span>'))
            file_actions(u, u["id"])
            if user["role"] == "teacher" and not u.get("seed") and u.get("teacher_id") == user["id"]:
                if st.button("Delete", key=f"del_{u['id']}"):
                    delete_item("uploads", u)


def ai_summary_html(s, title="AI lesson summary"):
    pts = "".join(f"<li>{esc(k)}</li>" for k in s.get("key_points", []))
    return (f'<div class="ai"><div class="eyebrow">✨ {esc(title)}</div><p>{esc(s.get("summary") or "No summary yet.")}</p>'
            f'{"<ol>" + pts + "</ol>" if pts else ""}<div class="foot">Scripted summary built from the transcript. Check it against your class notes.</div></div>')


def page_sessions(user, ctx):
    sessions, wide = ctx["sessions"], ctx["wide"]
    page_head("Sessions", "Recorded lessons with a player, transcript and lesson Q&A.", "Recorded sessions")
    if not sessions:
        st.info("No sessions yet.")
        return
    subj = st.selectbox("Subject", ["All"] + sorted({s["subject"] for s in sessions}), key="ses_subj")
    pool = [s for s in sessions if subj == "All" or s["subject"] == subj]
    if not pool:
        st.info("No sessions for that subject yet.")
        return
    ids = [s["id"] for s in pool]
    if ss.get("ses_pick") not in ids:
        ss["ses_pick"] = ids[0]
    sid = st.selectbox("Session", ids, key="ses_pick",
                       format_func=lambda i: next(f"{short_date(s['date'])} · {s['subject']} · {s['title']}" for s in pool if s["id"] == i))
    s = next(x for x in pool if x["id"] == sid)
    H(f'<div class="card-h" style="margin-top:6px"><h3>{esc(s["title"])}</h3></div>')
    st.caption(f"{s['subject']} · {fmt_date(d(s['date']))} · {s.get('teacher', '')}")
    url = s.get("video_url") or ""
    if re.search(r"(youtube\.com|youtu\.be)", url):
        st.video(url)
    else:
        components.html(player_html(s), height=420 if wide else 290)
    if url:
        st.link_button("▶️ Open the session link", url)
    a, b = grid(2, wide)
    with a:
        H(ai_summary_html(s))
    with b:
        H('<div class="card-h"><h3>Ask this lesson</h3></div>')
        with st.form(f"ask_{sid}"):
            q = st.text_input("Your question", placeholder="e.g. what is the formula?", key=f"askq_{sid}")
            asked = st.form_submit_button("Ask", type="primary")
        if asked and q.strip():
            hits = retrieve(q, s.get("transcript", []), k=3)
            if hits:
                H('<div class="ai"><div class="eyebrow">From the lesson:</div>' +
                  "".join(f'<p><span class="badge dark">{esc(ts)}</span> {esc(text)}</p>' for ts, text, _ in hits) + "</div>")
            else:
                st.info("I couldn't find that in this lesson's transcript. Try different keywords.")
    with st.expander("Full transcript"):
        H("".join(f'<div class="row"><div class="time">{esc(ts)}</div><div class="t" style="white-space:normal">{esc(text)}</div></div>'
                  for ts, text in s.get("transcript", [])))
    if user["role"] == "teacher" and not s.get("seed") and s.get("teacher_id") == user["id"]:
        if st.button("Delete this session"):
            delete_item("sessions", s)


def page_missed(user, ctx):
    sessions, uploads, assigns = ctx["sessions"], ctx["uploads"], ctx["assigns"]
    child = user["role"] == "parent"
    page_head("What did my child miss?" if child else "What did I miss?",
              "Smart Absence Recovery: pick the days away and get a ready-made catch-up pack.", "Catch-up")
    ab = absent_day(user)
    default = d(ab) if ab else today() - dt.timedelta(days=1)
    if "miss_from" not in ss:
        ss["miss_from"], ss["miss_to"] = default, default
    if ab:
        H(f'<div class="callout"><b>Attendance (demo): absent on {fmt_date(d(ab))}</b><p>The pack starts from that day. Change the dates to cover any absence.</p></div>')
    c1, c2 = st.columns(2)
    f = c1.date_input("Day you missed (from)", key="miss_from", max_value=today(), format="DD/MM/YYYY")
    t = c2.date_input("To", key="miss_to", max_value=today(), format="DD/MM/YYYY")
    if t < f:
        f, t = t, f
    inr = lambda x: bool(x) and f.isoformat() <= x[:10] <= t.isoformat()
    s_ = [s for s in sessions if inr(s["date"])]
    u_ = [u for u in uploads if inr(u["date"])]
    sids = {s["id"] for s in s_}
    a_ = [a for a in assigns if a.get("session") in sids or inr(a.get("created", ""))]
    if not s_ and not u_:
        st.success("Nothing was recorded or uploaded in those days. You're all caught up.")
        return
    mins = 20 * len(s_) + 10 * len(u_) + 15 * len(a_)
    keys = [f"cu_{x['id']}" for x in s_ + u_ + a_]
    got = sum(1 for k in keys if ss.get(k))
    H(f'<div class="hero"><div class="eyebrow">✨ AI catch-up pack</div><h2>{len(s_)} lesson{"s" if len(s_) != 1 else ""}, <em>one plan</em></h2>'
      f'<p>{fmt_date(f)}{" to " + fmt_date(t) if t != f else ""} · about {mins // 60} h {mins % 60} min</p>'
      f'<div class="hero-stats"><div><b>{len(s_)}</b><small>Lessons</small></div><div><b>{len(u_)}</b><small>Materials</small></div><div><b>{len(a_)}</b><small>Homework</small></div></div>'
      f'<div class="prog" style="background:rgba(255,255,255,.12)"><i style="width:{100 * got / max(len(keys), 1):.0f}%"></i></div>'
      f'<p style="font-size:12px">{got} of {len(keys)} steps done</p></div>')
    H('<div class="card-h"><h3>1 · Watch or read the lessons</h3></div>')
    for s in s_:
        with st.container(key=f"card_miss_s_{s['id']}"):
            H(row(sic(s["subject"]), f"{s['subject']}: {s['title']}", f'{short_date(s["date"])} · {esc(s.get("teacher", ""))} · ~20 min'))
            H(ai_summary_html(s, "AI summary"))
            c1, c2 = st.columns(2)
            c1.checkbox("Caught up", key=f"cu_{s['id']}")
            if c2.button("Open session", key=f"m_open_{s['id']}"):
                ss["ses_pick"], ss["ses_subj"] = s["id"], "All"
                go("Sessions")
    if u_:
        H('<div class="card-h"><h3>2 · Notes and worksheets</h3></div>')
        for u in u_:
            with st.container(key=f"card_miss_u_{u['id']}"):
                H(row(sic(u["subject"], KIND_ICON.get(u["kind"])), u["title"], f'{esc(u["kind"])} · {esc(u["subject"])}'))
                st.checkbox("Read it", key=f"cu_{u['id']}")
                file_actions(u, "m_" + u["id"])
    if a_:
        H('<div class="card-h"><h3>3 · Homework set while away</h3></div>')
        for a in a_:
            with st.container(key=f"card_miss_a_{a['id']}"):
                H(row(sic(a["subject"]), a["title"], f'due {short_date(a["due"])} · {esc(a.get("teacher", ""))}'))
                st.checkbox("Noted", key=f"cu_{a['id']}")


# ---------------------------------------------------------------- assistant, search, profile
def extra_answer(msg, user, assigns):
    t = msg.lower()
    nav_words = re.search(r"\b(go to|open|take me to)\b", t)
    if re.search(r"\b(timetable|schedule|classes today|today'?s classes|next class|periods?)\b", t) and not nav_words:
        day = school_day()
        ps = timetable_for(user, DAYS[day.weekday()], day)
        lines = "\n".join(f"- **{p['start']} to {p['end']}** {p['subject']} · {p['room']} · {p['teacher']}" for p in ps)
        return f"Classes for **{fmt_date(day)}** :\n{lines}", None
    if re.search(r"\b(homework|assignments?|due)\b", t) and not nav_words and "miss" not in t:
        done = done_ids(learner_id(user))
        pend = [a for a in assigns if a["id"] not in done]
        if not pend:
            return "Nothing pending. Everything is marked done. 🎉", None
        lines = "\n".join(f"- **{a['title']}** ({a['subject']}): {assignment_status(a, done)[0]}" for a in pend[:6])
        return f"There are **{len(pend)}** open assignment(s):\n{lines}", None
    return None


def gemini_key():
    return secret("GEMINI_API_KEY") or secret("GOOGLE_API_KEY") or secret("GEMINI_KEY")


def user_theme(uid):
    t = profile(uid).get("theme")
    return t if t in THEMES else DEFAULT_THEME


def set_theme(uid, name):
    """Save a colour scheme on the user's profile, keeping the rest of the profile as it is."""
    def upd(m):
        rec = dict(m.setdefault("profiles", {}).get(uid) or {})
        rec.update(theme=name, updated=now().isoformat())
        m["profiles"][uid] = rec
    save_meta(upd, f"Theme {uid}")


THEME_STRONG = re.compile(r"\b(themes?|colou?r ?schemes?|dark mode|light mode)\b|\bcolou?rs?\b.*\b(app|screen|edumeld)\b|"
                          r"\b(app|screen|edumeld)\b.*\bcolou?rs?\b", re.I)
THEME_DO = re.compile(r"\b(change|switch|set|make|use|turn|apply|try|give|put)\b", re.I)
THEME_SKIP = {"colour", "color", "colours", "colors", "theme", "themes", "scheme", "schemes", "mode", "change", "make", "the",
              "app", "to", "it", "switch", "set", "use", "turn", "apply", "try", "give", "put", "me", "please", "a", "my"}


def theme_answer(prompt, user):
    """Scripted reply for colour requests when the AI is off. Returns (reply, scheme or None), or None if not about colours."""
    words = re.sub(r"[^a-z ]", " ", prompt.lower())
    pick = next((t for t in THEMES if t.lower() in words), None)
    if not pick:
        for w in words.split():
            if w not in THEME_SKIP and (pick := resolve_theme(w)):
                break
    strong = bool(THEME_STRONG.search(prompt))
    weak = bool(re.search(r"\bcolou?rs?\b", prompt, re.I) and THEME_DO.search(prompt) and pick)
    if not (strong or weak):
        return None
    names = ", ".join(THEMES)
    if not THEME_DO.search(prompt) and not pick:
        return f"You can pick any of these colour schemes: {names}. Tell me which one, or choose it under **Profile → Colours**.", None
    if not pick and "light" in words:
        pick = DEFAULT_THEME
    if not pick:
        return f"Which colours would you like? The schemes are: {names}.", None
    return f"Done, I've switched the app to **{pick}**. You can change it any time under **Profile → Colours**.", pick


def ai_reply(prompt, user, ctx, chat):
    """Answer with Gemini when GEMINI_API_KEY is set in the app's secrets; None means use the scripted assistant."""
    key = gemini_key()
    if not key:
        return None
    os.environ["GEMINI_API_KEY"] = str(key).strip().strip('"').strip("'")
    for name in ("GEMINI_MODEL", "GEMINI_FALLBACK"):
        if secret(name):
            os.environ[name] = str(secret(name))
    done = done_ids(learner_id(user)) if user["role"] in ("student", "parent") else set()
    assigns = [dict(a, status=assignment_status(a, done)[0]) for a in ctx["assigns"]]
    sday = school_day()
    monday = sday - dt.timedelta(days=sday.weekday())
    week = [{"day": day, "date": (monday + dt.timedelta(days=i)).isoformat(), "periods": timetable_for(user, day, monday + dt.timedelta(days=i))}
            for i, day in enumerate(DAYS)]
    history = llm.clean_history([{"role": m["role"], "text": m["content"]} for m in chat[:-1]])
    context = llm.build_context(user, today(), now().strftime("%H:%M"), week, ctx["sessions"], ctx["uploads"], assigns,
                                demo()["announcements"], absent_day(user), prompt, history)
    return llm.ask(prompt, history, user, config().get("school", ""), context, theme=user_theme(user["id"]))


def page_assistant(user, ctx):
    sessions, uploads, assigns = ctx["sessions"], ctx["uploads"], ctx["assigns"]
    live = bool(gemini_key())
    page_head("Ask Ketchup AI", "Ask anything: your lessons, homework, timetable, or any topic you want explained or quizzed on."
              if live else "Scripted pilot assistant over your class's real sessions, notes, homework and timetable.", "Assistant")
    H(f'<div class="ai-head"><div class="ico">{MASCOT}</div><div><b>Ketchup AI</b><small><span class="live"></span>Your school assistant · '
      + ("powered by Gemini" if live else "scripted") + '</small></div></div>')
    if not live:
        st.warning("Ketchup AI isn't connected to Gemini yet, so it can only answer simple questions about lessons. "
                   "Add GEMINI_API_KEY in the app's Secrets on Streamlit, then reboot the app.")
    chat = ss.setdefault("chat", [])
    if not chat:
        chat.append({"role": "assistant", "content": f"Hi {display_name(user).split()[0]}! Ask me *What did I miss on Monday?*, "
                                                     "*Explain the chain rule simply*, *Quiz me on redox* or anything else."})
    picked = None
    with st.container(key="chips"):
        cols = st.columns(2)
        for i, s in enumerate(["What did I miss on Monday?", "Find notes on chain rule", "What homework is due?", "Today's timetable"]):
            if cols[i % 2].button(s, use_container_width=True, key=f"sugg_{i}"):
                picked = s
    with st.form("ask_form", clear_on_submit=True):
        c1, c2 = st.columns([4, 1.4], vertical_alignment="bottom")
        typed = c1.text_input("Message", placeholder="Ask Ketchup AI…", key="ask_text", label_visibility="collapsed")
        sent = c2.form_submit_button("Send", type="primary", use_container_width=True)
    prompt = (typed.strip() if sent and typed.strip() else None) or picked
    if prompt:
        chat.append({"role": "user", "content": prompt})
        with st.spinner("Thinking…"):
            reply, nav = ai_reply(prompt, user, ctx, chat), None
        new_theme = None
        if reply:
            reply, new_theme = llm.extract_theme(reply)
        elif live:
            # The AI is set up but didn't answer: say so plainly rather than give a canned keyword reply.
            reply = ("Sorry, I couldn't reach my AI brain just now, so I can't answer properly. Please try again in a moment."
                     + (f"\n\n`Details for the school: {llm.last_error.replace('`', '')}`" if llm.last_error else ""))
        else:
            th = theme_answer(prompt, user)
            if th:
                reply, new_theme = th
            else:
                ex = extra_answer(prompt, user, assigns)
                reply, nav = ex if ex else answer(prompt, sessions, uploads, user, today(), {})
        chat.append({"role": "assistant", "content": reply or "Sorry, I didn't catch that. Could you ask again?"})
        if new_theme and new_theme != user_theme(user["id"]):
            try:
                set_theme(user["id"], new_theme)
                st.rerun()
            except StoreError as e:
                chat.append({"role": "assistant", "content": f"I couldn't save the new colours just now ({e})."})
        target = {"dashboard": "Dashboard", "library": "Notes & worksheets", "sessions": "Sessions", "missed": "What did I miss?",
                  "upload": "Upload materials", "add_session": "Add session", "timetable": "Timetable", "assignments": "Assignments",
                  "profile": "Profile"}.get(nav)
        if target in pages_for(user):
            go(target)
    for i, m in reversed(list(enumerate(chat))):
        if m["role"] == "user":
            H(f'<div class="bubble me">{esc(m["content"])}</div>')
        else:
            with st.container(key=f"card_bot_{i}"):
                H('<span class="bubble-who">🍅 Ketchup AI</span>')
                st.markdown(m["content"])
    if len(chat) > 1 and st.button("Clear chat"):
        ss["chat"] = []
        st.rerun()


def page_search(user, ctx):
    if ss.pop("clear_search", False):
        ss["gsearch"] = ""
    page_head("Find anything", "Sessions, transcripts, notes, homework, your timetable and pages.", "Search · Ctrl K")
    with st.container(key="gsearch_box"):
        st.text_input("Search Ketchup", placeholder="Try a subject, topic or teacher", key="gsearch", label_visibility="collapsed")
    q = (ss.get("gsearch") or "").strip()
    if not q:
        H('<div class="empty" style="margin-top:8px">Type something above. Ctrl K brings you here from anywhere.</div>')
        return
    res = []
    for p in pages_for(user):
        if q.lower() in p.lower() or match_score(q, p):
            res.append((9, "Page", "🧭", p, "Open this page", ("page", p)))
    for s in ctx["sessions"]:
        sc = match_score(q, s["title"], s["subject"], s.get("summary", "")) * 2 + min(2, len(retrieve(q, s.get("transcript", []), k=2)))
        if sc:
            res.append((sc, "Session", subject_style(s["subject"])[0], s["title"], f'{s["subject"]} · {short_date(s["date"])}', ("session", s["id"])))
    for u in ctx["uploads"]:
        sc = match_score(q, u["title"], u["subject"], " ".join(u.get("tags", [])), u["kind"]) * 2
        if sc:
            res.append((sc, u["kind"], KIND_ICON.get(u["kind"], "📄"), u["title"], f'{u["subject"]} · {short_date(u["date"])}', ("page", "Notes & worksheets")))
    for a in ctx["assigns"]:
        sc = match_score(q, a["title"], a["subject"], a.get("details", ""), "homework assignment") * 2
        if sc:
            res.append((sc, "Assignment", "📝", a["title"], f'{a["subject"]} · due {short_date(a["due"])}', ("page", "Assignments")))
    if user["role"] != "admin":
        seen = set()
        for day in DAYS:
            for p in timetable_for(user, day):
                if match_score(q, p["subject"], p["teacher"], p["room"]) and p["subject"] not in seen:
                    seen.add(p["subject"])
                    res.append((1, "Timetable", "🗓️", f'{p["subject"]} · {day} {p["start"]}', f'{p["room"]} · {p["teacher"]}', ("page", "Timetable")))
    res.sort(key=lambda r: -r[0])
    st.caption(f"{len(res)} result(s)")
    if not res:
        st.info("No matches. Try a subject, topic or teacher name, or ask Ketchup AI.")
    for i, (_, kind, icon, title, sub, target) in enumerate(res[:25]):
        with st.container(key=f"card_sr_{i}"):
            H(row(icon_box(icon), title, esc(sub), f'<span class="badge">{esc(kind)}</span>'))
            if st.button("Open", key=f"sr_open_{i}"):
                ss["clear_search"] = True
                if target[0] == "session":
                    ss["ses_pick"], ss["ses_subj"] = target[1], "All"
                    go("Sessions")
                elif target[1] in pages_for(user):
                    go(target[1])


def page_news(user, ctx):
    notes = notifications(user, ctx["sessions"], ctx["uploads"], ctx["assigns"])
    read = ss.setdefault("read_notifs", set())
    unread = [n for n in notes if n["id"] not in read]
    page_head("News", f"{len(unread)} new" if unread else "You're all caught up.", "Notifications")
    rows_ = "".join(f'<div class="row{" read" if n["id"] in read else ""}">{icon_box(n["icon"])}<div class="t"><b>{esc(n["title"])}</b>'
                    f'<small>{esc(n["meta"])}</small></div>{"" if n["id"] in read else "<span class=badge>New</span>"}</div>' for n in notes)
    card("What's new", rows_ or '<div class="empty">Nothing new yet.</div>', f"{len(notes)} total", fx="POW!" if unread else "")
    if unread and st.button("Mark all as read", key="notif_read"):
        ss["read_notifs"] = {n["id"] for n in notes}
        st.rerun()


def subject_settings(user):
    """Lets a student set their IBCP choice; the timetable and class feed follow it."""
    crs, dp = ibcp_choice(user)
    H('<div class="card-h" style="margin-top:8px"><h3>My IBCP subjects</h3></div>')
    st.caption("Your timetable, sessions, notes and homework follow these. PPS, RP, LCS, CE, SAC and PE are for everyone.")
    with st.form("ibcp_form"):
        c = st.selectbox("Career-related study", ibcp.CRS, index=ibcp.CRS.index(crs))
        picks = st.multiselect("DP subjects (two or three)", ibcp.DP, default=dp,
                               format_func=lambda x: f"{x}  ·  block {ibcp.block_of(x)}")
        st.caption("Subjects in the same block are taught at the same time, so pick one per block. Blocks: " +
                   "; ".join(f"{b} ({', '.join(v)})" for b, v in ibcp.BLOCKS.items()) + ".")
        ok = st.form_submit_button("Save my subjects", type="primary", use_container_width=True)
    if ok:
        problem = ibcp.check(c, picks)
        if problem:
            st.error(problem)
        else:
            def fn(m):
                m.setdefault("profiles", {}).setdefault(user["id"], {})["ibcp"] = {"crs": c, "dp": picks}
            try:
                save_meta(fn, f"Subjects for {user['id']}")
                ss["flash"] = "Saved. Your timetable now follows your subjects."
                st.rerun()
            except StoreError as e:
                st.error(f"Couldn't save just now: {e}")


def colour_settings(user):
    """Settings section where the user picks the app's colour scheme. Applies straight away."""
    cur = user_theme(user["id"])
    H('<h3 style="margin:18px 0 2px">Colours</h3><p style="color:var(--muted);margin:0 0 10px">'
      'Pick a colour scheme for the whole app. You can also ask Ketchup AI, for example <i>“make it dark”</i>.</p>')
    names = list(THEMES)
    for i in range(0, len(names), 2):
        cols = st.columns(2)
        for col, name in zip(cols, names[i:i + 2]):
            with col:
                H(swatch_html(name, current=(name == cur)))
                if st.button("In use" if name == cur else "Use these colours", key=f"theme_pick_{i}_{name}",
                             disabled=(name == cur), use_container_width=True):
                    try:
                        set_theme(user["id"], name)
                        ss["flash"] = f"Colours changed to {name}."
                        st.rerun()
                    except StoreError as e:
                        st.error(f"Couldn't save: {e}")


def page_profile(user, ctx):
    page_head("Profile", "Make Ketchup yours: name, avatar, colours and notifications.", "Settings")
    p = profile(user["id"])
    H(f'<div class="card"><div class="row" style="border:0">{avatar(user, 52)}<div class="t"><b>{esc(display_name(user))}</b>'
      f'<small>{ROLE_NAME[user["role"]]} · {esc(user["section_name"])}</small></div></div></div>')
    if ss.get("flash"):
        st.success(ss.pop("flash"))
    if user["role"] == "student":
        subject_settings(user)
    colour_settings(user)
    H('<h3 style="margin:22px 0 6px">Profile</h3>')
    with st.form("profile_form"):
        nick = st.text_input("Display name", value=p.get("nickname", ""), placeholder=user["name"], max_chars=40)
        av = st.selectbox("Avatar", AVATARS, index=AVATARS.index(cur_av) if (cur_av := p.get("avatar") or DEFAULT_AVATAR[user["role"]]) in AVATARS else 0)
        c1, c2 = st.columns(2)
        cols = list(AVATAR_COLOURS)
        col = c1.selectbox("Avatar colour", cols, index=cols.index(p["colour"]) if p.get("colour") in cols else 0)
        n1 = st.checkbox("Homework reminders", value=p.get("notify_homework", True))
        n2 = st.checkbox("New notes and sessions", value=p.get("notify_materials", True))
        n3 = st.checkbox("School announcements", value=p.get("notify_announcements", True))
        ok = st.form_submit_button("Save profile", type="primary")
    if ok:
        rec = {**p, "nickname": re.sub(r"[<>]", "", nick.strip())[:40], "avatar": av, "colour": col,
               "notify_homework": n1, "notify_materials": n2, "notify_announcements": n3, "updated": now().isoformat()}
        try:
            save_meta(lambda m: m.setdefault("profiles", {}).__setitem__(user["id"], rec), f"Profile {user['id']}")
            ss["flash"] = "Profile saved."
            st.rerun()
        except StoreError as e:
            st.error(f"Couldn't save: {e}")
    if st.button("Log out", key="logout_profile"):
        logout()
        st.rerun()


# ---------------------------------------------------------------- teacher pages
def safe_name(name):
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._") or "file"
    return base[-80:]


def page_upload(user, ctx):
    page_head("Upload notes and worksheets", f"PDF, DOCX or images, up to {MAX_MB} MB. Students in {user['section_name']} see them straight away.", "Teacher tools")
    with st.form("upload_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        subj_default = SUBJECTS.index(user["subject"]) if user.get("subject") in SUBJECTS else 0
        subject = c1.selectbox("Subject", SUBJECTS, index=subj_default)
        kind = c2.selectbox("Type", KINDS)
        title = st.text_input("Title", placeholder="e.g. Chain Rule: Class Notes")
        c3, c4 = st.columns(2)
        date = c3.date_input("Date", value=today(), format="DD/MM/YYYY")
        tags = c4.text_input("Tags (optional)", placeholder="calculus, revision")
        f = st.file_uploader("File", type=FILE_TYPES)
        consent = st.checkbox("I confirm I have the right to share this material with my class and it contains no student "
                              "personal data (names, photos or marks).", key="consent_box")
        ok = st.form_submit_button("Upload", type="primary")
    if ok:
        if not title.strip() or f is None:
            st.error("Please add a title and choose a file.")
            return
        if not consent:
            st.error("Please tick the consent box before uploading.")
            return
        data = f.getvalue()
        if len(data) > MAX_MB * 1024 * 1024:
            st.error(f"That file is {len(data) / 1048576:.1f} MB. The limit is {MAX_MB} MB.")
            return
        iid = uuid.uuid4().hex[:10]
        path = f"store/files/{user['section']}/{iid}_{safe_name(f.name)}"
        stamp = now().isoformat()
        rec = {"id": iid, "section": user["section"], "kind": kind, "subject": subject, "title": title.strip(),
               "date": date.isoformat(), "teacher": user["name"], "teacher_id": user["id"],
               "tags": [t.strip() for t in tags.split(",") if t.strip()], "filename": f.name, "path": path,
               "size": len(data), "mime": f.type, "created": stamp, "consent": True, "consent_by": user["id"], "consent_at": stamp}
        try:
            with st.spinner("Saving…"):
                get_store().put_file(path, data, f"Upload {f.name} ({user['section']})")
                save_meta(lambda m: m.setdefault("uploads", []).append(rec), f"Add upload {iid}")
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


def page_add_session(user, ctx):
    page_head("Add a session", "Paste the transcript or upload a .txt/.srt/.vtt file. Ketchup writes the AI summary and key points.", "Teacher tools")
    with st.form("session_form", clear_on_submit=True):
        title = st.text_input("Session title", placeholder="e.g. Simple Harmonic Motion")
        c1, c2 = st.columns(2)
        subj_default = SUBJECTS.index(user["subject"]) if user.get("subject") in SUBJECTS else 0
        subject = c1.selectbox("Subject", SUBJECTS, index=subj_default)
        date = c2.date_input("Date", value=today(), format="DD/MM/YYYY")
        video = st.text_input("Session link (optional: YouTube or Google Drive)")
        text = st.text_area("Transcript", height=200, placeholder="00:15 Good morning, today we cover...\n02:40 A composite function is...")
        tf = st.file_uploader("…or upload a transcript file", type=["txt", "srt", "vtt"])
        ok = st.form_submit_button("Save session", type="primary")
    if ok:
        raw = read_transcript_file(tf) if tf is not None else text
        if not title.strip() or not raw.strip():
            st.error("Please add a title and a transcript.")
            return
        if video.strip() and not re.match(r"https?://", video.strip()):
            st.error("The session link should start with http:// or https://")
            return
        rows = parse_transcript(raw)
        summary, points = summarise(rows)
        iid = uuid.uuid4().hex[:10]
        rec = {"id": iid, "section": user["section"], "subject": subject, "title": title.strip(), "date": date.isoformat(),
               "teacher": user["name"], "teacher_id": user["id"], "video_url": video.strip(), "summary": summary,
               "key_points": points, "transcript": rows, "created": now().isoformat()}
        try:
            with st.spinner("Summarising and saving…"):
                save_meta(lambda m: m.setdefault("sessions", []).append(rec), f"Add session {iid}")
            st.success(f"Saved “{title.strip()}”.")
            H(ai_summary_html(rec, "Auto summary:"))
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
PAGES = {
    "student": ["Dashboard", "Timetable", "Assignments", "What did I miss?", "Notes & worksheets", "Sessions", "Search", "Notifications", "Ask Ketchup AI", "Profile"],
    "teacher": ["Dashboard", "Upload materials", "Add session", "Assignments", "Timetable", "Notes & worksheets", "Sessions", "Search", "Notifications", "Ask Ketchup AI", "Profile"],
    "parent": ["Dashboard", "Timetable", "Assignments", "What did I miss?", "Sessions", "Search", "Notifications", "Ask Ketchup AI", "Profile"],
    "admin": ["Dashboard", "Sections & codes", "Consent log", "Notes & worksheets", "Sessions", "Search", "Profile"],
}
PAGE_FN = {"Dashboard": page_dashboard, "Timetable": page_timetable, "Assignments": page_assignments, "What did I miss?": page_missed,
           "Notes & worksheets": page_library, "Sessions": page_sessions, "Ask Ketchup AI": page_assistant, "Profile": page_profile,
           "Search": lambda u, c: page_search(u, c), "Notifications": lambda u, c: page_news(u, c),
           "Upload materials": page_upload, "Add session": page_add_session, "Sections & codes": page_sections, "Consent log": page_consent}
PAGE_NOTES = {  # corner annotations: what each screen shows
    "Dashboard": ("Home", ["Greeting, date and live counts", "Today's classes with the live period", "Catch-up alert after an absence", "Latest sessions, notes and notices"]),
    "Timetable": ("Timetable", ["Week view by day", "Live period highlighted", "Rooms and teachers"]),
    "Assignments": ("Homework", ["Due, overdue and done states", "One-tap mark as done", "Parents see the same status"]),
    "What did I miss?": ("Smart Absence Recovery", ["Pick the days away", "AI summary per lesson", "Notes and homework in one plan", "Progress ticks"]),
    "Notes & worksheets": ("Library", ["Search by title, topic or tag", "Subject and type filters", "Open and download files"]),
    "Sessions": ("Recorded sessions", ["Video player mock-up with captions", "Scripted AI summary", "Ask-this-lesson Q&A", "Full transcript"]),
    "Ask Ketchup AI": ("AI assistant", ["Finds notes and lessons", "Answers from transcripts", "Homework and timetable answers", "Navigates the app"]),
    "Profile": ("Profile", ["Display name and avatar", "Accent colour", "Notification choices"]),
    "Upload materials": ("Teacher upload", ["PDF, DOCX and images", "Consent tick-box required", "Visible to the class at once"]),
    "Add session": ("Add a session", ["Paste or upload a transcript", "Auto AI summary and key points", "Optional session link"]),
    "Sections & codes": ("Admin", ["Rosters per section", "Code status per role", "Codes stored as salted hashes"]),
    "Consent log": ("Admin", ["Who consented to each upload", "When it was confirmed"]),
    "Search": ("Global search", ["Ctrl K from anywhere", "Sessions, transcripts, notes, homework, timetable"]),
    "Notifications": ("Notifications", ["New sessions, notes and homework", "Mark all as read"]),
}


TAB_NAME = {"Search": "FIND", "Notifications": "NEWS", "Dashboard": "TODAY", "Timetable": "WEEK", "Assignments": "HOMEWORK", "What did I miss?": "MISSED",
            "Notes & worksheets": "NOTES", "Sessions": "VIDEOS", "Profile": "ME", "Upload materials": "UPLOAD",
            "Add session": "NEW VIDEO", "Sections & codes": "CODES", "Consent log": "CONSENT"}


def tab_label(page, user, ctx):
    if page == "Notifications":
        read = ss.get("read_notifs", set())
        n = len([x for x in notifications(user, ctx["sessions"], ctx["uploads"], ctx["assigns"]) if x["id"] not in read])
        return f"NEWS {n}" if n else "NEWS"
    return TAB_NAME.get(page, page)


def tabs_for(user):
    return [p for p in pages_for(user) if p in TAB_NAME]


def pages_for(user):
    return PAGES[user["role"]]


def set_page():
    if ss.get("nav"):
        ss["page"] = ss["nav"]
    ss["search_open"] = False


def open_search():
    ss["search_open"] = bool((ss.get("gsearch") or "").strip())


def set_view():
    ss["view"] = "full" if (ss.get("view_pick") or "").startswith("🖥") else "phone"


def view_bar():
    with st.container(key="viewbar"):
        st.segmented_control("View", ["📱 Phone view", "🖥️ Full screen"], key="view_pick", label_visibility="collapsed", on_change=set_view)


def status_bar():
    with st.container(key="statusbar"):
        H(f'<div class="sbar"><span>{now().strftime("%H:%M")}</span><span class="isl"></span><span class="ic">▂▄▆ ◔ ▮</span></div>')


def corners(user, page):
    where = f"{ROLE_NAME[user['role']]} · {esc(user['section_name'])}" if user else "Signed out"
    title, feats = PAGE_NOTES.get(page, ("Sign in", ["Class code, then pick your name", "Students, teachers, parents and admin", "5 wrong tries pause sign-in for 30 s"]))
    if page == "Dashboard" and user and user["role"] == "admin":
        title, feats = "School overview", ["Sections, students and teachers", "Content and homework totals", "Upload-consent rate", "Materials by subject"]
    elif page == "Dashboard" and user and user["role"] == "teacher":
        title, feats = "Teacher home", ["Today's classes you teach", "Your sessions, uploads and homework", "Latest class content"]
    idx = (list(PAGE_NOTES).index(page) + 1) if page in PAGE_NOTES else 0
    H(f'<div class="corner tl">{logo("Gold Edition · Pilot build")}<span class="rule"></span>Udgam School for Children · Ahmedabad</div>'
      f'<div class="corner bl"><b>Pitch prototype</b><span class="rule"></span>Live pilot · real class-code sign-in<br>Demo data where marked</div>'
      f'<div class="corner br"><span class="num">{idx:02d}</span>Screen<b>{esc(title)}</b><span class="rule"></span>{where}</div>'
      f'<div class="annot l"><div class="ln">On this screen</div><div class="box"><b>{esc(title)}</b><ul>'
      + "".join(f"<li>{esc(x)}</li>" for x in feats) + '</ul></div></div>'
      '<div class="annot r"><div class="ln">Pilot facts</div><div class="box"><b>Real, not a mock-up</b><ul><li>Class-code login with salted hashes</li>'
      '<li>Teacher uploads saved to a data branch</li><li>Scripted AI over real class data</li><li>Tap 🖥️ Full screen for the laptop layout</li></ul></div></div>')


PARENT_JS = r"""
(function () {
  if (window.__emBoot) return; window.__emBoot = true;
  // Fixed corner labels/toggle widen the phone's scroll area; keep it from scrolling sideways.
  setInterval(function () {
    var c = document.querySelector('[data-testid="stMainBlockContainer"]');
    if (!c) return;
    if (!c.__emBound) { c.__emBound = true; c.addEventListener('scroll', function () { if (c.scrollLeft) c.scrollLeft = 0; }); }
    if (c.scrollLeft) c.scrollLeft = 0;
  }, 250);
  // Ctrl+K / Cmd+K focuses the global search bar.
  document.addEventListener('keydown', function (e) {
    if (!((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K'))) return;
    e.preventDefault();
    var box = function () { return document.querySelector('input[aria-label="Search Ketchup"]'); };
    var i = box();
    if (i) { i.focus(); i.select(); return; }
    var tab = Array.prototype.find.call(document.querySelectorAll('.st-key-tabs [data-testid="stRadioOption"]'),
      function (t) { return (t.textContent || '').trim() === 'FIND'; });
    if (!tab) return;
    tab.click();
    var tries = 0, t = setInterval(function () { var j = box(); if (j || ++tries > 40) { clearInterval(t); if (j) j.focus(); } }, 100);
  });
})();
"""


def ctrl_k():
    # Inject once into the parent page so the code lives in the app's own window
    # (an iframe's timers/listeners die when Streamlit remounts the component).
    components.html("<script>\nconst D = window.parent.document;\n"
                    "if (!D.getElementById('em-boot')) { const s = D.createElement('script'); s.id = 'em-boot';\n"
                    "  s.textContent = " + json.dumps(PARENT_JS) + "; D.head.appendChild(s); }\n</script>", height=0)


def top_bar(user, ctx):
    if ss.pop("clear_search", False):
        ss["gsearch"] = ""
    with st.container(key="topbar"):
        c0, c1, c2, c3 = st.columns([0.95, 4.6, 1.25, 1.15], vertical_alignment="center", gap="small")
        c0.markdown(f'<span class="em-mark">{CREST}</span>', unsafe_allow_html=True)
        with c1.container(key="gsearch_box"):
            st.text_input("Search Ketchup", placeholder="Search or jump to…   Ctrl K", key="gsearch", label_visibility="collapsed", on_change=open_search)
        notes = notifications(user, ctx["sessions"], ctx["uploads"], ctx["assigns"])
        read = ss.setdefault("read_notifs", set())
        unread = [n for n in notes if n["id"] not in read]
        with c2.container(key="bell"):
            with st.popover(f"🔔 {len(unread)}" if unread else "🔔", use_container_width=True):
                H(f'<div class="card-h"><h3>Notifications</h3><span class="sub">{len(unread)} new</span></div>' +
                  "".join(f'<div class="notif{" read" if n["id"] in read else ""}"><span class="dot"></span><div><b>{n["icon"]} {esc(n["title"])}</b>'
                          f'<small>{esc(n["meta"])}</small></div></div>' for n in notes))
                if st.button("Mark all as read", key="notif_read"):
                    ss["read_notifs"] = {n["id"] for n in notes}
                    st.rerun()
        emo = profile(user["id"]).get("avatar") or DEFAULT_AVATAR[user["role"]]
        with c3.container(key="acct"):
            with st.popover(emo, use_container_width=True):
                H(f'<div class="row" style="border:0">{avatar(user)}<div class="t"><b>{esc(display_name(user))}</b>'
                  f'<small>{ROLE_NAME[user["role"]]} · {esc(user["section_name"])}</small></div></div>')
                if st.button("👤 Profile", key="acct_profile", use_container_width=True):
                    go("Profile")
                if st.button("Log out", key="acct_logout", use_container_width=True):
                    logout()
                    st.rerun()


INTRO_HTML = (Path(__file__).parent / "edumeld" / "static" / "intro.html").read_text(encoding="utf-8")


def intro_screen(user, wide):
    """The tomato story, shown once per person: the first time they sign in, on any device."""
    H('<style>.st-key-intro_done{display:flex;justify-content:center}</style>')
    components.html(INTRO_HTML, height=760 if wide else 640)
    if st.button("Skip intro", key="intro_done", on_click=finish_intro, args=(user["id"],)):
        st.rerun()


def finish_intro(uid):
    ss["intro_done"] = True

    def upd(m):
        rec = dict(m.setdefault("profiles", {}).get(uid) or {})
        rec.update(intro_seen=True)
        m["profiles"][uid] = rec
    try:
        save_meta(upd, f"Intro seen {uid}")
    except StoreError:
        pass  # they still skip it for this visit; it shows once more next time


def main():
    if "view" not in ss:
        ss["view"] = "full" if st.query_params.get("view") == "full" else "phone"
    ss["view_pick"] = "🖥️ Full screen" if ss["view"] == "full" else "📱 Phone view"
    wide = ss["view"] == "full"
    H(BASE_CSS)
    H(FULL_CSS if wide else PHONE_CSS)
    # Keep the bottom-right label and the view toggle clear of the Streamlit Cloud badges/toolbar.
    H('<style>@media (min-width:700px){.corner.br{bottom:64px!important}} '
      '.st-key-viewbar{right:' + ('120px' if wide else '22px') + '!important}</style>')
    user = ss.get("user")
    H(theme_css(user_theme(user["id"]) if user else DEFAULT_THEME))
    H(FX_CSS)
    H(COMIC_CSS)
    if not wide:
        status_bar()
    view_bar()
    if not user:
        corners(None, "Sign in")
        login_screen(wide)
        footer()
        ctrl_k()
        return
    if not ss.get("intro_done") and not profile(user["id"]).get("intro_seen"):
        intro_screen(user, wide)
        return
    pages = pages_for(user)
    if ss.get("page") not in pages:
        ss["page"] = "Dashboard"
    ss["nav"] = ss["page"]
    sessions, uploads, assigns = class_data(user["section"])
    if user["role"] in ("student", "parent"):
        sessions, uploads, assigns = for_me(sessions, user), for_me(uploads, user), for_me(assigns, user)
    ctx = {"sessions": sessions, "uploads": uploads, "assigns": assigns, "wide": wide}
    H(book_css(MASCOT_URI, wide))
    page = ss["page"]
    tabs = tabs_for(user)
    ss["nav"] = page if page in tabs else None
    with st.container(key="book"):
        pg, tb = st.columns([20, 1], gap="small")
        with tb:
            with st.container(key="tabs"):
                st.radio("Go to", tabs, key="nav", on_change=set_page, format_func=lambda p: tab_label(p, user, ctx))
        with pg:
            with st.container(key="page"):
                PAGE_FN[page](user, ctx)
                if page != "Ask Ketchup AI":
                    with st.container(key="asktom"):
                        if st.button("ask me", key="asktom_btn"):
                            go("Ask Ketchup AI")
    corners(user, page)
    footer()
    ctrl_k()


main()
