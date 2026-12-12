"""IBCP subject choices at Udgam and the weekly timetable built from them.

Choices follow the school's IBCP page: one career-related study (CRS), two or three
DP subjects, and the core that every student takes. The option blocks and weekly
slots are a working layout for the pilot, not the school's official timetable.
"""
import hashlib
from itertools import combinations, product

CRS = ["Artificial Intelligence", "Business Administration"]
# Option blocks as on the school's G12 timetable: one subject per block, taught at the same time.
BLOCKS = {
    "Phy/ELL": ["Physics", "English Language & Literature"],
    "Math": ["Mathematics"],
    "Eco/Bio": ["Economics", "Biology"],
    "CH/BM/PSY": ["Chemistry", "Business Management", "Psychology"],
}
DP = [s for b in BLOCKS.values() for s in b]
SCIENCES = {"Physics", "Chemistry", "Biology"}
CORE = ["Personal and Professional Skills", "Reflective Project", "Language & Cultural Studies", "Community Engagement",
        "Student Activity Club", "Physical Education", "Library", "Science practical", "Independent learning", "Test"]
CORE_SHORT = {"Personal and Professional Skills": "PPS", "Reflective Project": "RP", "Language & Cultural Studies": "LCS",
              "Student Activity Club": "SAC", "Community Engagement": "CE", "Physical Education": "PE"}
STUDY = "Study period"
ALL = CRS + DP + CORE + ["Design"]

# Older subject names in saved data and demo rosters.
ALIASES = {"English": "English Language & Literature", "Computer Science": "Artificial Intelligence",
           "Social Science": "Economics", "Hindi": "Language & Cultural Studies"}

TEACHERS = {
    "Mathematics": ("Mr. Rohan Shah", "Room 204"), "English Language & Literature": ("Ms. Ananya Rao", "Room 201"),
    "Psychology": ("Mr. Karan Mehta", "Room 208"), "Business Management": ("Ms. Neha Desai", "Room 207"),
    "Physics": ("Mrs. Kavita Iyer", "Physics Lab"), "Biology": ("Ms. Riya Patel", "Biology Lab"),
    "Economics": ("Mr. Imran Qureshi", "Room 206"), "Chemistry": ("Dr. Priya Menon", "Chemistry Lab"),
    "Artificial Intelligence": ("Mr. Arjun Nair", "Computer Lab"), "Business Administration": ("Ms. Farah Sheikh", "Room 209"),
    "Personal and Professional Skills": ("Mr. Rohan Shah", "Room 204"), "Reflective Project": ("Ms. Meera Pillai", "Library"),
    "Language & Cultural Studies": ("Mrs. Sunita Joshi", "Room 205"), "Community Engagement": ("Ms. Meera Pillai", "Activity Hall"),
    "Student Activity Club": ("Activity coordinators", "Activity Hall"), "Physical Education": ("PE coach", "Sports ground"),
    "Science practical": ("Science teachers", "Science labs"), "Independent learning": ("Self study", "Library"),
    "Test": ("Exam hall", "Exam hall"), STUDY: ("Self study", "Library"),
}

# The school's G12 timetable (shared 12 Dec 2026). Breaks 09:40-10:05 and 12:05-12:30.
TIMES = [("07:00", "07:40"), ("07:40", "08:20"), ("08:20", "09:00"), ("09:00", "09:40"), ("10:05", "10:45"),
         ("10:45", "11:25"), ("11:25", "12:05"), ("12:30", "13:10"), ("13:10", "13:50")]
BREAKS = "Break 9:40 to 10:05 · Break 12:05 to 12:30"
WEEK = {
    "Mon": ["Phy/ELL", "Phy/ELL", "CRS", "CRS", "CH/BM/PSY", "Math", "Physical Education", "Eco/Bio", "Eco/Bio"],
    "Tue": ["CRS", "Math", "Math", "Eco/Bio", "Personal and Professional Skills", "CH/BM/PSY", "CH/BM/PSY", "Phy/ELL",
            "Community Engagement"],
    "Wed": ["Phy/ELL", "SCI/IL", "CH/BM/PSY", "CRS", "Reflective Project", "Eco/Bio", "Eco/Bio", "Test", "Test"],
    "Thu": ["Math", "CRS", "CRS", "Eco/Bio", "Phy/ELL", "CH/BM/PSY", "CH/BM/PSY", "Language & Cultural Studies",
            "Language & Cultural Studies"],
    "Fri": ["CRS", "Phy/ELL", "Test", "Test", "CRS", "Student Activity Club", "Student Activity Club", "Math", "Math"],
}
# December tests (Wednesday and Friday test slots) and IA check-ins, from the same sheet.
TESTS = {"2026-12-09": "Phy/ELL", "2026-12-11": "Eco/Bio", "2026-12-16": "Math", "2026-12-18": "CH/BM/PSY"}
IA_CHECKINS = [("2026-12-12", "07:00", "09:00", "Math"), ("2026-12-12", "10:00", "12:00", "Phy/ELL"),
               ("2026-12-19", "07:00", "09:00", "Eco/Bio"), ("2026-12-19", "10:00", "12:00", "CH/BM/PSY")]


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
    for n in (2, 3):
        for bs in combinations(list(BLOCKS), n):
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
    if extra:
        p.update(extra)
    return p


def student_day(crs, dp, day, date=None):
    by_block = {block_of(s): s for s in dp}
    test_block = TESTS.get(date.isoformat()) if date else None
    out = []
    for i, slot in enumerate(WEEK.get(day, [])):
        if slot in BLOCKS:
            out.append(_period(i, by_block.get(slot, STUDY)))
        elif slot == "CRS":
            out.append(_period(i, crs))
        elif slot == "SCI/IL":
            out.append(_period(i, "Science practical" if SCIENCES & set(dp) else "Independent learning"))
        elif slot == "Test":
            if test_block and test_block in by_block:
                out.append(_period(i, "Test", {"teacher": f"{by_block[test_block]} test"}))
            elif test_block:
                out.append(_period(i, STUDY, {"teacher": f"No test for you ({test_block} test day)"}))
            else:
                out.append(_period(i, "Test"))
        else:
            out.append(_period(i, slot))
    return out


def teacher_day(subject, day, date=None):
    subject = norm(subject)
    b = block_of(subject)
    test_block = TESTS.get(date.isoformat()) if date else None
    out = []
    for i, slot in enumerate(WEEK.get(day, [])):
        hit = (slot == b or slot == subject or (slot == "CRS" and subject in CRS)
               or (slot == "SCI/IL" and subject in SCIENCES) or (slot == "Test" and b and test_block == b))
        if hit:
            label = "Test" if slot == "Test" else ("Science practical" if slot == "SCI/IL" else subject)
            out.append(_period(i, label, {"section": "G12"}))
    return out


def dates_for(blocks):
    """December tests and IA check-ins, marked by whether they touch the given blocks."""
    rows = [(d, "", "", "Test", b, b in blocks) for d, b in TESTS.items()]
    rows += [(d, s, e, "IA check-in", b, b in blocks) for d, s, e, b in IA_CHECKINS]
    return sorted(rows)
