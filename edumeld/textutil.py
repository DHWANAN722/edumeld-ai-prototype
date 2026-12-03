"""Pure-Python text helpers: extractive summariser, transcript parser and keyword retrieval (no paid API)."""
import re
from collections import Counter

STOP = set("""a about above after again against all am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if
in into is it its itself just let lets me more most my myself no nor not now of off on once only or other our ours ourselves out over own
same she should so some such than that the their theirs them themselves then there these they this those through to too under until up
very was we were what when where which while who whom why will with would you your yours yourself yourselves okay ok right so um uh like
also get got going go gonna one two us today class please see look now well yes good morning everyone""".split())

TS_RE = re.compile(r"^\s*\[?\(?(\d{1,2}:\d{2}(?::\d{2})?)\)?\]?\s*[-–:]?\s*(.*)$")


def words(text):
    return re.findall(r"[a-zA-Z\u0900-\u0dff]+(?:'[a-z]+)?|\d+", text.lower())


def stem(w):
    for suf in ("ations", "ation", "ingly", "ings", "ing", "edly", "ed", "ies", "es", "s", "ly"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


ALIASES = {"maths": "mathematic", "math": "mathematic", "mathematics": "mathematic", "calc": "calculu", "cs": "computer",
           "coding": "python", "bio": "biology", "chem": "chemistry", "phy": "physic", "physics": "physic", "eng": "english",
           "lit": "english", "literature": "english"}


def terms(text):
    out = []
    for w in words(text):
        if w in STOP or len(w) < 2:
            continue
        out.append(ALIASES.get(w, stem(w)))
    return out


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\b(Mr|Mrs|Ms|Dr|Prof|St|vs|e\.g|i\.e)\.", lambda m: m.group(1).replace(".", "§") + "§", text)
    parts = [p.replace("§", ".") for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)]
    return [p.strip() for p in parts if len(p.strip()) > 3]


def parse_transcript(raw):
    """Return [[timestamp, text], ...]. Lines may start with 00:12 or [00:12]; untimed text is split into sentences."""
    lines = [l.strip() for l in (raw or "").replace("\r", "").split("\n") if l.strip()]
    out = []
    timed = sum(1 for l in lines if TS_RE.match(l) and TS_RE.match(l).group(2))
    if lines and timed >= max(1, len(lines) // 2):
        for l in lines:
            m = TS_RE.match(l)
            if m and m.group(2):
                out.append([m.group(1), m.group(2).strip()])
            elif out:
                out[-1][1] += " " + l
            else:
                out.append(["", l])
    else:
        for s in sentences(" ".join(lines)):
            out.append(["", s])
    return out


def summarise(transcript_rows, n_summary=3, n_points=5):
    """Frequency-based extractive summary. Returns (summary_text, key_points)."""
    sents = []
    for _, text in transcript_rows:
        sents.extend(sentences(text))
    if not sents:
        return "", []
    freq = Counter(t for s in sents for t in terms(s))
    if not freq:
        return " ".join(sents[:n_summary]), sents[:n_points]
    top = max(freq.values())
    scored = []
    for i, s in enumerate(sents):
        ts = terms(s)
        if len(ts) < 3:
            continue
        score = sum(freq[t] / top for t in ts) / (len(ts) ** 0.6)
        if re.search(r"\b(homework|important|remember|means|defin|key|exam|due|mistake)", s.lower()):
            score *= 1.35
        if i < 2:
            score *= 1.1
        scored.append((score, i, s))
    ranked = sorted(scored, reverse=True)
    pick = sorted(ranked[:n_summary], key=lambda x: x[1])
    summary = " ".join(s for _, _, s in pick)
    seen, points = set(), []
    for _, i, s in sorted(ranked[: n_points + n_summary], key=lambda x: x[1]):
        k = s.lower()
        if k not in seen and len(points) < n_points:
            seen.add(k)
            points.append(s)
    return summary, points


def retrieve(question, rows, k=3):
    """Score transcript rows (or any [label, text] list) by keyword overlap with the question."""
    q = set(terms(question))
    if not q:
        return []
    scored = []
    for i, (ts, text) in enumerate(rows):
        t = terms(text)
        if not t:
            continue
        overlap = q & set(t)
        if not overlap:
            continue
        score = len(overlap) + 0.1 * sum(t.count(w) for w in overlap) / len(t)
        scored.append((score, i, ts, text))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [(ts, text, score) for score, i, ts, text in scored[:k]]


def match_score(query, *fields):
    q = set(terms(query))
    if not q:
        return 0
    hay = set(terms(" ".join(str(f) for f in fields)))
    return len(q & hay)
