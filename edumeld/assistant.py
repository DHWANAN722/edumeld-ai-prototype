"""Ask Ketchup AI: a scripted assistant that matches intents and keywords over the REAL stored data.

No paid API is used. See `gemini_hook` below for the optional, off-by-default LLM plug-in point.
"""
import datetime as dt
import re
from .textutil import retrieve, match_score, terms

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}

NAV = {
    "dashboard": ["dashboard", "home"],
    "library": ["library", "notes page", "worksheets page", "materials"],
    "sessions": ["sessions page", "recordings", "lessons page"],
    "missed": ["what did i miss page", "catch up page", "catch-up"],
    "upload": ["upload page", "upload"],
    "add_session": ["add session", "add a session", "new session"],
    "timetable": ["timetable", "schedule"],
    "assignments": ["assignments", "homework page"],
    "profile": ["profile", "settings"],
}


def parse_date(text, today):
    t = text.lower()
    if "day before yesterday" in t:
        return today - dt.timedelta(days=2)
    if "yesterday" in t:
        return today - dt.timedelta(days=1)
    if re.search(r"\btoday\b", t):
        return today
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)
    if m:
        try:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            pass
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([a-z]{3})[a-z]*\b", t) or None
    if m and m[2] in MONTHS:
        d, mo = int(m[1]), MONTHS[m[2]]
    else:
        m = re.search(r"\b([a-z]{3})[a-z]*\s+(\d{1,2})(?:st|nd|rd|th)?\b", t)
        if m and m[1] in MONTHS:
            d, mo = int(m[2]), MONTHS[m[1]]
        else:
            m = re.search(r"\b(\d{1,2})[/.](\d{1,2})\b", t)
            d, mo = (int(m[1]), int(m[2])) if m else (None, None)
    if d:
        year = today.year if (mo, d) <= (today.month, today.day) else today.year - 1
        try:
            return dt.date(year, mo, d)
        except ValueError:
            return None
    for i, w in enumerate(WEEKDAYS):
        if re.search(rf"\b{w}\b|\b{w[:3]}\b", t):
            back = (today.weekday() - i) % 7
            if "last" in t and back == 0:
                back = 7
            return today - dt.timedelta(days=back)
    return None


def fmt_date(d):
    return d.strftime("%A, %d %B %Y").replace(" 0", " ")


def short_summary(s, n=2):
    """First meaningful sentences of the stored summary (never a Q&A line)."""
    from .textutil import sentences
    sents = [x for x in sentences(s.get("summary", "")) if not x.endswith("?")]
    return " ".join(sents[:n]) if sents else "; ".join(s.get("key_points", [])[:2])


def on_date(items, d):
    return [x for x in items if x.get("date") == d.isoformat()]


def gemini_hook(question, context_text, secrets):
    """=== OPTIONAL GEMINI HOOK (off by default) ===
    To switch on: add GEMINI_API_KEY and ENABLE_GEMINI = true to the app's Streamlit secrets.
    It only rephrases an answer from the context found in Ketchup's own data. Returns None when off or on error,
    and the scripted answer is used instead."""
    try:
        key = secrets.get("GEMINI_API_KEY") if secrets else None
        if not key or str(secrets.get("ENABLE_GEMINI", "false")).lower() not in ("1", "true", "yes"):
            return None
        import requests
        model = secrets.get("GEMINI_MODEL", "gemini-2.5-flash-lite")
        prompt = ("You are Ketchup AI, a school catch-up assistant. Answer the student's question in under 120 words "
                  "using ONLY this class data. If the data does not answer it, say so.\n\nCLASS DATA:\n"
                  f"{context_text[:6000]}\n\nQUESTION: {question}")
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                          params={"key": key}, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=20)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None


def _list_uploads(ups, limit=6):
    return "\n".join(f"- **{u['title']}** ({u['kind']}, {u['subject']}, {u['date']})" for u in ups[:limit])


def _list_sessions(ss, limit=6):
    return "\n".join(f"- **{s['title']}** ({s['subject']}, {s['date']}, {s.get('teacher','')})" for s in ss[:limit])


def answer(msg, sessions, uploads, user, today, secrets=None):
    """Return (markdown_reply, nav_target_or_None)."""
    t = msg.lower().strip()
    role = user["role"]
    if not t:
        return "Ask me something, for example *What did I miss on Monday?*", None

    if re.fullmatch(r"(hi|hello|hey|namaste|help|what can you do\??)[!. ]*", t):
        return ("Hi! I search your class's real sessions, notes and worksheets. Try:\n"
                "- *What did I miss on Monday?*\n- *Find notes on friction*\n- *Worksheets for maths*\n"
                "- *What is static friction?* (I'll find the moment in the lesson)\n- *Open the sessions page*"), None

    # Navigation
    if re.search(r"\b(go to|open|take me to|show me the|navigate)\b", t):
        for target, keys in NAV.items():
            if any(k in t for k in keys):
                if target in ("upload", "add_session") and role != "teacher":
                    return "Only teachers can upload or add sessions. I can help you find material instead.", None
                return f"Opening **{target.replace('_', ' ').title()}**.", target
        for k, target in (("notes", "library"), ("worksheet", "library"), ("session", "sessions"), ("miss", "missed")):
            if k in t:
                return f"Opening **{target.title()}**.", target

    # What did I miss?
    if re.search(r"\bmiss(ed)?\b|\babsent\b|catch ?up|was away|happened on|\bon (monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|wed|thu|fri|sat|sun)\b", t):
        d = parse_date(t, today)
        if not d:
            return "Which day? Try *What did I miss on Monday?* or *What did I miss on 30 Nov?*", None
        ss, us = on_date(sessions, d), on_date(uploads, d)
        if not ss and not us:
            return f"Nothing was recorded or uploaded for **{fmt_date(d)}**. You're all caught up for that day.", None
        out = [f"Here's what happened on **{fmt_date(d)}**:"]
        if ss:
            out.append(f"\n**{len(ss)} session(s)**")
            for s in ss:
                out.append(f"- **{s['subject']}: {s['title']}**. {short_summary(s)}")
        if us:
            out.append(f"\n**{len(us)} note(s) / worksheet(s)**\n" + _list_uploads(us, 10))
        hw = [r for s in ss for r in [x for x in s.get("transcript", []) if "homework" in x[1].lower()]]
        if hw:
            out.append("\n**Homework mentioned in class**\n" + "\n".join(f"- {r[1]}" for r in hw[:4]))
        out.append("\nOpen **What did I miss?** for the full catch-up list.")
        return "\n".join(out), None

    # Find notes / worksheets
    m = re.search(r"\b(notes?|worksheets?|slides?|materials?|handouts?|resources?)\b", t)
    if m:
        kind = None
        if "worksheet" in t:
            kind = "Worksheet"
        elif re.search(r"\bnotes?\b", t):
            kind = "Notes"
        q = re.sub(r"\b(find|show|get|me|any|the|for|on|about|of|notes?|worksheets?|slides?|materials?|please|give|do|we|have|i|need|there)\b", " ", t)
        pool = [u for u in uploads if not kind or u.get("kind") == kind]
        if q.strip():
            scored = sorted(((match_score(q, u["title"], u["subject"], " ".join(u.get("tags", []))), u) for u in pool),
                            key=lambda x: (-x[0], x[1]["date"]), reverse=False)
            hits = [u for s, u in scored if s > 0]
        else:
            hits = sorted(pool, key=lambda u: u["date"], reverse=True)
        if not hits:
            return f"I couldn't find {kind.lower() if kind else 'material'} matching that. Try the **Library** search.", None
        return f"I found {len(hits)} item(s):\n" + _list_uploads(hits) + "\n\nOpen the **Library** to download them.", None

    # Find sessions
    if re.search(r"\b(sessions?|lessons?|recordings?|lectures?|classes)\b", t) and not t.endswith("?") or re.search(r"\b(list|show|find) .*\b(sessions?|lessons?|recordings?)", t):
        q = re.sub(r"\b(find|show|list|get|me|all|the|for|on|about|of|sessions?|lessons?|recordings?|lectures?|classes|please)\b", " ", t)
        d = parse_date(t, today)
        pool = on_date(sessions, d) if d else sessions
        hits = [s for s in pool if not q.strip() or match_score(q, s["title"], s["subject"], s.get("summary", "")) > 0]
        if not hits:
            return "No sessions match that yet. Open **Sessions** to browse them all.", None
        hits = sorted(hits, key=lambda s: s["date"], reverse=True)
        return f"{len(hits)} session(s):\n" + _list_sessions(hits) + "\n\nOpen **Sessions** to read the summary and transcript.", None

    # Lesson question: retrieve over every transcript in the class
    rows, owner = [], []
    for s in sessions:
        for ts, text in s.get("transcript", []):
            rows.append((ts, text))
            owner.append(s)
    hits = retrieve(t, rows, k=8)
    if hits:
        top = hits[0][2]
        hits = [h for h in hits if h[2] >= top * 0.6]
    if not hits:
        return ("I'm not connected to my AI yet, so I can only help with your lessons, homework and timetable for now. "
                "Try *What did I miss on Monday?* or *What homework is due?*"), None
    best = {}
    for ts, text, score in hits:
        s = owner[rows.index((ts, text))]
        best.setdefault(s["id"], (s, []))[1].append((ts, text, score))
    ranked = sorted(best.values(), key=lambda v: -sum(x[2] for x in v[1]))[:2]
    out = []
    ctx = []
    for s, lines in ranked:
        out.append(f"From **{s['subject']}: {s['title']}** ({s['date']}):")
        for ts, text, _ in lines[:3]:
            out.append(f"- {('`' + ts + '` ') if ts else ''}{text}")
            ctx.append(f"[{s['title']} {ts}] {text}")
    llm = gemini_hook(msg, "\n".join(ctx), secrets)
    if llm:
        return llm + "\n\n" + "\n".join(out), None
    return "\n".join(out), None
