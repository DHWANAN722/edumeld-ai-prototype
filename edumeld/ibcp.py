"""IBCP subject choices at Udgam and the weekly timetable built from them.

Choices follow the school's IBCP page: one career-related study (CRS), two or three
DP subjects, and the core that every student takes. The option blocks and weekly
slots are a working layout for the pilot, not the school's official timetable.
"""
import hashlib
from itertools import combinations, product

CRS = ["Artificial Intelligence", "Business Administration", "Design"]
BLOCKS = {
    "A": ["Mathematics", "English Language & Literature", "Psychology"],
    "B": ["Business Management", "Physics", "Biology"],
    "C": ["Economics", "Chemistry"],
}
DP = [s for b in BLOCKS.values() for s in b]
CORE = ["Personal and Professional Skills", "Reflective Project", "Language & Cultural Studies", "Community Engagement",
        "Student Activity Club", "Library"]
CORE_SHORT = {"Personal and Professional Skills": "PPS", "Reflective Project": "RP", "Language & Cultural Studies": "LCS",
              "Student Activity Club": "SAC"}
STUDY = "Study period"
ALL = CRS + DP + CORE

# Older subject names in saved data and demo rosters.
ALIASES = {"English": "English Language & Literature", "Computer Science": "Artificial Intelligence",
           "Social Science": "Economics", "Hindi": "Language & Cultural Studies"}

TEACHERS = {
    "Mathematics": ("Mr. Rohan Shah", "Room 204"), "English Language & Literature": ("Ms. Ananya Rao", "Room 201"),
    "Psychology": ("Mr. Karan Mehta", "Room 208"), "Business Management": ("Ms. Neha Desai", "Room 207"),
    "Physics": ("Mrs. Kavita Iyer", "Physics Lab"), "Biology": ("Ms. Riya Patel", "Biology Lab"),
    "Economics": ("Mr. Imran Qureshi", "Room 206"), "Chemistry": ("Dr. Priya Menon", "Chemistry Lab"),
    "Artificial Intelligence": ("Mr. Arjun Nair", "Computer Lab"), "Business Administration": ("Ms. Farah Sheikh", "Room 209"),
    "Design": ("Mr. Dev Trivedi", "Design Studio"), "Personal and Professional Skills": ("Mr. Rohan Shah", "Room 204"),
    "Reflective Project": ("Ms. Meera Pillai", "Library"), "Language & Cultural Studies": ("Mrs. Sunita Joshi", "Room 205"),
    "Community Engagement": ("Ms. Meera Pillai", "Activity Hall"), "Student Activity Club": ("Activity coordinators", "Activity Hall"),
    "Library": ("Ms. Meera Pillai", "Library"), STUDY: ("Self study", "Library"),
}

TIMES = [("08:30", "09:10"), ("09:10", "09:50"), ("10:10", "10:50"), ("10:50", "11:30"), ("12:00", "12:40"), ("12:40", "13:20")]
# Each slot is an option block (A, B, C), the student's CRS, or a core period everyone shares.
WEEK = {
    "Mon": ["A", "B", "CRS", "Personal and Professional Skills", "C", "Library"],
    "Tue": ["B", "C", "A", "CRS", "Language & Cultural Studies", "Reflective Project"],
    "Wed": ["C", "A", "CRS", "B", "Personal and Professional Skills", "Student Activity Club"],
    "Thu": ["A", "CRS", "B", "C", "Reflective Project", "Community Engagement"],
    "Fri": ["CRS", "A", "B", "C", "Language & Cultural Studies", "Study period"],
}


def norm(subject):
    return ALIASES.get(subject, subject)


def block_of(subject):
    return next((b for b, subs in BLOCKS.items() if subject in subs), None)


def check(crs, dp):
    """Return a problem with a choice of subjects, or None when it works."""
    if crs not in CRS:
        return "Pick one career-related study."
    if not 2 <= len(dp) <= 3:
        return "Pick two or three DP subjects."
    blocks = [block_of(s) for s in dp]
    if None in blocks:
        return "One of those isn't a DP subject offered here."
    if len(set(blocks)) < len(blocks):
        clash = [s for s in dp if blocks.count(block_of(s)) > 1]
        return f"{' and '.join(clash)} are taught at the same time, so pick only one of them."
    return None


def all_combinations():
    """Every valid choice: one CRS and two or three DP subjects from different blocks."""
    out = []
    keys = list(BLOCKS)
    for n in (2, 3):
        for bs in combinations(keys, n):
            for dp in product(*(BLOCKS[b] for b in bs)):
                for crs in CRS:
                    out.append((crs, list(dp)))
    return out


def default_choice(student_id):
    """A steady demo choice for students who haven't picked yet."""
    combos = [c for c in all_combinations() if len(c[1]) == 3]
    h = int(hashlib.sha256(student_id.encode()).hexdigest(), 16)
    return combos[h % len(combos)]


def _period(i, subject, extra=None):
    start, end = TIMES[i]
    teacher, room = TEACHERS.get(subject, ("", ""))
    p = {"start": start, "end": end, "subject": subject, "teacher": teacher, "room": room}
    if subject in CORE_SHORT:
        p["short"] = CORE_SHORT[subject]
    if extra:
        p.update(extra)
    return p


def student_day(crs, dp, day):
    by_block = {block_of(s): s for s in dp}
    out = []
    for i, slot in enumerate(WEEK.get(day, [])):
        if slot in BLOCKS:
            out.append(_period(i, by_block.get(slot, STUDY)))
        elif slot == "CRS":
            out.append(_period(i, crs))
        else:
            out.append(_period(i, slot))
    return out


def teacher_day(subject, day):
    subject = norm(subject)
    b = block_of(subject)
    out = []
    for i, slot in enumerate(WEEK.get(day, [])):
        if slot == b or slot == subject or (slot == "CRS" and subject in CRS):
            out.append(_period(i, subject, {"section": "IBCP"}))
    return out
