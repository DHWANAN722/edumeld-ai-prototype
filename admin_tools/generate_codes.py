#!/usr/bin/env python3
"""EduMeld AI pilot: admin tool that creates sections, class codes and rosters.

Codes look like  G12A-STU-7K3QXM  (section prefix + role + random suffix).
Roles: STU student, TCH teacher, PAR parent (per section), ADM school admin (prefix ADMN).
* The suffix comes from Python's `secrets` module (cryptographically random),
  using an unambiguous alphabet with no 0/O/1/I. It is never sequential and is
  never derived from a date or a name.
* Every code is unique across the whole config.
* data/config.json stores ONLY a salted PBKDF2 hash of each code, because the
  repo is public. The plain codes are written to admin_tools/class_codes.local.txt
  (git-ignored) so the admin can hand them out.

Usage
  python admin_tools/generate_codes.py --init            # fresh config with the 2 seed sections
  python admin_tools/generate_codes.py --regen G12A      # new codes for one section only
  python admin_tools/generate_codes.py --add-roles       # add parent + admin codes, keep the rest
  python admin_tools/generate_codes.py --add G11C --name "Grade 11 C" \
         --students roster.txt --teachers teachers.txt  # add a section from text files
  (roster.txt: one student name per line; teachers.txt: "Name | Subject" per line)
"""
import argparse, hashlib, json, os, secrets, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "data", "config.json")
PLAIN = os.path.join(ROOT, "admin_tools", "class_codes.local.txt")
ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # no 0, O, 1, I
SUFFIX_LEN = 6
ITER = 120_000

def hash_code(code, salt):
    return hashlib.pbkdf2_hmac("sha256", code.strip().upper().encode(), bytes.fromhex(salt), ITER).hex()

def new_code(prefix, role, taken):
    while True:
        c = f"{prefix}-{role}-" + "".join(secrets.choice(ALPHABET) for _ in range(SUFFIX_LEN))
        if c not in taken:
            taken.add(c)
            return c

FIRST = ["Aanya","Aarav","Aditi","Arjun","Dhruv","Diya","Hiya","Ira","Ishaan","Kabir","Kavya","Krish","Meera","Mihir",
         "Naina","Neel","Om","Pari","Pranav","Riya","Rudra","Saanvi","Shaurya","Siya","Tanay","Tara","Vihaan","Yash",
         "Zara","Kiaan","Anika","Dev","Jiya","Reyansh","Myra","Advait","Ahana","Vivaan","Nysa","Atharv","Kiara","Ved","Sara","Ayaan"]
LAST = ["Kapadia","Mehta","Rao","Pandya","Thakkar","Patel","Dalal","Kulkarni","Shah","Sheth","Desai","Vyas","Nair","Dave",
        "Chauhan","Goswami","Prajapati","Jain","Iyer","Solanki","Raval","Amin","Rathod","Mistry","Bhavsar","Menon","Joshi",
        "Panchal","Khan","Bhatia","Trivedi","Parikh","Modi","Gandhi"]

SEED = {
    "G12A": {"name": "Grade 12 A (IBCP)", "teachers": [("Mr. Rohan Shah", "Mathematics"), ("Mrs. Kavita Iyer", "Physics"), ("Ms. Ananya Rao", "English")]},
    "G12B": {"name": "Grade 12 B (IBCP)", "teachers": [("Mr. Arjun Nair", "Computer Science"), ("Mr. Imran Qureshi", "Social Science"), ("Mrs. Sunita Joshi", "Hindi")]},
}

def placeholder_students(offset, n=22):
    # Fictional placeholder names (deterministic so the roster is stable); replace with the real class list.
    out, i = [], 0
    while len(out) < n:
        name = f"{FIRST[(offset + i) % len(FIRST)]} {LAST[(offset * 3 + i * 7) % len(LAST)]}"
        if name not in out:
            out.append(name)
        i += 1
    return sorted(out)

def load():
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)

def all_plain():
    d = {}
    if os.path.exists(PLAIN):
        for line in open(PLAIN, encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                d[k.strip()] = v.strip()
    return d

def save(cfg, plain):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    with open(PLAIN, "w", encoding="utf-8") as f:
        f.write("# EduMeld pilot class codes. KEEP PRIVATE. Hand each section its codes in person.\n")
        for k in sorted(plain):
            f.write(f"{k} = {plain[k]}\n")
    os.chmod(PLAIN, 0o600)

ADMIN_STAFF = [{"id": "ADM-01", "name": "Ms. Nisha Kothari", "title": "Academic Coordinator"},
               {"id": "ADM-02", "name": "Mr. Vikram Desai", "title": "Principal"}]


def set_codes(cfg, sid, plain, roles=(("STU", "student"), ("TCH", "teacher"), ("PAR", "parent"))):
    taken = set(plain.values())
    for role, key in roles:
        old = plain.pop(f"{sid} {key}", None)
        taken.discard(old)
        code = new_code(sid, role, taken)
        plain[f"{sid} {key}"] = code
        cfg["sections"][sid][f"{key}_code_hash"] = hash_code(code, cfg["salt"])

def set_admin_code(cfg, plain):
    """School-wide admin code (prefix ADMN). Admin staff list lives in config["admin"]["staff"]."""
    taken = set(plain.values())
    taken.discard(plain.pop("ADMIN admin", None))
    code = new_code("ADMN", "ADM", taken)
    plain["ADMIN admin"] = code
    cfg.setdefault("admin", {"staff": ADMIN_STAFF})["code_hash"] = hash_code(code, cfg["salt"])


def make_section(sid, name, students, teachers):
    return {"name": name,
            "students": [{"id": f"{sid}-S{i+1:02d}", "name": n} for i, n in enumerate(students)],
            "teachers": [{"id": f"{sid}-T{i+1:02d}", "name": n, "subject": s} for i, (n, s) in enumerate(teachers)]}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--init", action="store_true")
    g.add_argument("--regen", metavar="SECTION")
    g.add_argument("--add", metavar="SECTION")
    g.add_argument("--add-roles", action="store_true", help="add parent codes for every section and a school admin code, keeping existing student/teacher codes")
    ap.add_argument("--name"); ap.add_argument("--students"); ap.add_argument("--teachers")
    a = ap.parse_args()
    if a.init:
        cfg = {"school": "Udgam School for Children", "pilot": "EduMeld AI Pilot 2026-27",
               "salt": secrets.token_hex(16), "iterations": ITER, "sections": {}}
        plain = {}
        for k, (sid, s) in enumerate(SEED.items()):
            cfg["sections"][sid] = make_section(sid, s["name"], placeholder_students(k * 11), s["teachers"])
            set_codes(cfg, sid, plain)
        set_admin_code(cfg, plain)
    elif a.add_roles:
        cfg, plain = load(), all_plain()
        for sid in cfg["sections"]:
            set_codes(cfg, sid, plain, roles=(("PAR", "parent"),))
        set_admin_code(cfg, plain)
    else:
        cfg, plain = load(), all_plain()
        sid = (a.regen or a.add).upper()
        if a.regen:
            if sid not in cfg["sections"]:
                sys.exit(f"Unknown section {sid}. Known: {', '.join(cfg['sections'])}")
            set_codes(cfg, sid, plain)
        else:
            if sid in cfg["sections"]:
                sys.exit(f"Section {sid} already exists; use --regen to change its codes.")
            if not (a.students and a.teachers):
                sys.exit("--add needs --students and --teachers files")
            studs = [l.strip() for l in open(a.students, encoding="utf-8") if l.strip()]
            tch = [tuple(p.strip() for p in (l.split("|") + ["General"])[:2]) for l in open(a.teachers, encoding="utf-8") if l.strip()]
            cfg["sections"][sid] = make_section(sid, a.name or sid, studs, tch)
            set_codes(cfg, sid, plain)
    save(cfg, plain)
    print(f"Wrote {CONFIG}\nPlain codes in {PLAIN}:")
    for k in sorted(plain):
        print(f"  {k:14s} {plain[k]}")

if __name__ == "__main__":
    main()
