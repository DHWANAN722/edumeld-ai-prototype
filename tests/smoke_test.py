"""Headless-browser smoke test for the EduMeld AI Gold Edition pilot.

Run the app first (no secrets → LocalStore, so nothing touches the live data branch):
    streamlit run app.py --server.port 8611
Then:
    python tests/smoke_test.py http://localhost:8611 [CODES_FILE]
CODES_FILE is the private plain-code list written by admin_tools/generate_codes.py
(lines like "G12A student = G12A-STU-XXXXXX"). Default: admin_tools/class_codes.local.txt.
"""
import os, re, sys, tempfile
from playwright.sync_api import sync_playwright, expect

URL = sys.argv[1]
CODES_FILE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "admin_tools", "class_codes.local.txt")
CODES = dict(re.findall(r"^(\w+ \w+) = (\S+)$", open(CODES_FILE).read(), re.M))
STU, TCH, PAR, ADM = CODES["G12A student"], CODES["G12A teacher"], CODES["G12A parent"], CODES["ADMIN admin"]
results = []
expect.set_options(timeout=15000)
SHOTS = os.environ.get("SMOKE_SHOTS", tempfile.gettempdir())


def ok(name):
    results.append(name); print("PASS", name, flush=True)


def wait_idle(page):
    page.wait_for_timeout(600)
    page.wait_for_function("() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=30000)
    page.wait_for_timeout(400)


def no_exception(page):
    assert page.locator("[data-testid='stException']").count() == 0, page.locator("[data-testid='stException']").first.inner_text()


def enter_code(page, code):
    page.get_by_role("textbox", name="Class code", exact=True).fill(code)
    page.get_by_role("button", name="Continue").click()
    wait_idle(page)


def pick_name(page, name_substr):
    page.locator("[data-testid='stSelectbox']").first.click()
    page.get_by_role("option").filter(has_text=name_substr).first.click()
    page.get_by_role("button", name="Enter EduMeld").click()
    wait_idle(page)


def nav(page, label):
    page.locator(".st-key-navbox [data-testid='stRadioOption']").filter(has_text=re.compile(r"^\s*" + re.escape(label) + r"\s*$")).first.click()
    wait_idle(page); no_exception(page)


def logout(page):
    page.locator(".st-key-acct [data-testid='stPopover'] button").first.click()
    page.get_by_role("button", name="Log out").last.click()
    wait_idle(page)
    expect(page.get_by_role("textbox", name="Class code", exact=True)).to_be_visible(timeout=15000)


def set_view(page, label):
    page.locator(".st-key-viewbar").get_by_text(label).click(); wait_idle(page)


def main_width(page):
    return page.evaluate("() => document.querySelector('[data-testid=stMainBlockContainer]').getBoundingClientRect().width")


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1366, "height": 900})
    page.goto(URL); page.wait_for_selector("text=Sign in with your class code", timeout=60000); wait_idle(page)
    # gold phone view is the default on a laptop: phone frame + corner labels
    assert main_width(page) < 500, main_width(page)
    expect(page.locator(".corner.br")).to_be_visible(); ok("phone view by default with corner labels")

    # wrong code is rejected cleanly
    enter_code(page, "G12A-STU-WRONG9")
    expect(page.get_by_text("That code isn't valid")).to_be_visible(); ok("wrong code rejected")

    # lockout after 5 wrong codes (separate browser context = separate session)
    ctx2 = b.new_context(viewport={"width": 1366, "height": 900}); p2 = ctx2.new_page()
    p2.goto(URL); p2.wait_for_selector("text=Sign in with your class code", timeout=60000); wait_idle(p2)
    for _ in range(5):
        enter_code(p2, "G12A-STU-WRONG9")
    expect(p2.get_by_text("sign-in is paused")).to_be_visible()
    enter_code(p2, STU)
    expect(p2.get_by_text("Too many wrong codes")).to_be_visible(); ok("lockout after 5 wrong codes")
    ctx2.close()

    # teacher login (lower case + spaces still work)
    enter_code(page, TCH.lower().replace("-", " "))
    expect(page.get_by_text("Code accepted")).to_be_visible()
    expect(page.get_by_text("Teacher sign-in")).to_be_visible()
    pick_name(page, "Kavita Iyer")
    expect(page.get_by_text("Welcome, Mrs. Kavita Iyer")).to_be_visible(); no_exception(page); ok("teacher login with code + roster")

    # upload: consent box is required
    nav(page, "Upload materials")
    tmp = os.path.join(tempfile.gettempdir(), "smoke_shm.pdf")
    open(tmp, "wb").write(b"%PDF-1.4\n% smoke test\n" + b"x" * 5000 + b"\n%%EOF\n")
    tmp0 = os.path.join(tempfile.gettempdir(), "smoke_noconsent.pdf"); open(tmp0, "wb").write(b"%PDF-1.4\n%%EOF\n")
    page.get_by_role("textbox", name="Title", exact=True).fill("Smoke Test: SHM Practice Sheet")
    page.locator("input[type=file]").set_input_files(tmp0); page.wait_for_timeout(1500)
    page.locator("[data-testid=stFormSubmitButton]").get_by_role("button", name="Upload", exact=True).click(); wait_idle(page)
    expect(page.get_by_text("Please tick the consent box before uploading.")).to_be_visible(); ok("upload blocked without consent")
    page.get_by_role("textbox", name="Title", exact=True).fill("Smoke Test: SHM Practice Sheet")
    page.locator("input[type=file]").set_input_files(tmp); page.wait_for_timeout(1500)
    page.locator(".st-key-consent_box label").first.click()
    page.locator("[data-testid=stFormSubmitButton]").get_by_role("button", name="Upload", exact=True).click(); wait_idle(page)
    expect(page.get_by_text("Uploaded “Smoke Test: SHM Practice Sheet”")).to_be_visible(); ok("teacher upload with consent")

    # add a session
    nav(page, "Add session")
    page.get_by_role("textbox", name="Session title", exact=True).fill("Smoke Test: Damped Oscillations")
    page.get_by_role("textbox", name="Transcript", exact=True).fill(
        "00:10 Today we study damped oscillations in physics.\n"
        "02:00 Damping is a force that removes energy from an oscillating system, so the amplitude decreases.\n"
        "05:30 Light damping means the system still oscillates while the amplitude decays exponentially.\n"
        "09:00 Critical damping returns the system to equilibrium in the shortest time without oscillating.\n"
        "12:00 Car suspension uses critical damping so the ride is smooth.\n"
        "15:00 Homework is questions 4 to 9 on damping, due Monday.")
    page.get_by_role("button", name="Save session").click(); wait_idle(page)
    expect(page.get_by_text("Saved “Smoke Test: Damped Oscillations”")).to_be_visible()
    expect(page.get_by_text("Auto summary:")).to_be_visible(); ok("teacher add session + auto summary")

    # set an assignment
    nav(page, "Assignments")
    page.get_by_role("textbox", name="Assignment title", exact=True).fill("Smoke Test: Damping Questions")
    page.get_by_role("button", name="Set assignment").click(); wait_idle(page)
    expect(page.get_by_text("Assignment set: “Smoke Test: Damping Questions”")).to_be_visible(); ok("teacher sets assignment")
    nav(page, "Dashboard")
    expect(page.get_by_text("Welcome, Mrs. Kavita Iyer")).to_be_visible(); ok("login persists across navigation")
    logout(page); ok("teacher logout (account menu)")

    # student login
    enter_code(page, STU)
    expect(page.get_by_text("Student sign-in")).to_be_visible()
    pick_name(page, "Aanya")
    expect(page.get_by_text("Hi Aanya")).to_be_visible(); no_exception(page); ok("student login with code + roster")

    # view toggle: phone frame <-> full-screen desktop layout
    set_view(page, "Full screen")
    assert main_width(page) > 700, main_width(page)
    expect(page.locator("section[data-testid='stSidebar'] .st-key-navbox")).to_be_visible()
    page.screenshot(path=os.path.join(SHOTS, "smoke_full.png"))
    set_view(page, "Phone view")
    assert main_width(page) < 500, main_width(page); ok("view toggle phone ⇄ full screen")

    # global search (Ctrl+K focuses it)
    page.evaluate("() => document.activeElement && document.activeElement.blur()")
    page.keyboard.press("Control+k"); page.wait_for_timeout(300)
    focused = page.evaluate("() => document.activeElement && document.activeElement.getAttribute('aria-label')")
    assert focused == "Search EduMeld", focused
    page.keyboard.type("chain rule"); page.keyboard.press("Enter"); wait_idle(page)
    expect(page.get_by_text("Search: “chain rule”")).to_be_visible()
    expect(page.get_by_text(re.compile(r"[1-9]\d* result"))).to_be_visible(); ok("Ctrl+K global search")
    page.get_by_role("button", name="✕ Close search").click(); wait_idle(page)

    # notification bell
    page.locator(".st-key-bell [data-testid='stPopover'] button").first.click()
    expect(page.get_by_text("Notifications").first).to_be_visible()
    page.get_by_role("button", name="Mark all as read").click(); wait_idle(page); ok("notification bell + mark read")

    # timetable
    nav(page, "Timetable")
    expect(page.get_by_text("Room 204").first).to_be_visible(); ok("timetable")

    # assignments: teacher's new one is visible; mark done persists
    nav(page, "Assignments")
    card = page.locator("[class*='st-key-card_as_']").filter(has_text="Smoke Test: Damping Questions")
    expect(card).to_be_visible()
    card.get_by_role("button", name="✅ Mark as done").click(); wait_idle(page)
    expect(page.locator("[class*='st-key-card_as_']").filter(has_text="Smoke Test: Damping Questions").get_by_role("button", name="↩️ Mark as not done")).to_be_visible()
    ok("assignment visible to student + mark done")

    # library shows teacher upload, download full file
    nav(page, "Notes & worksheets")
    page.get_by_role("textbox", name="Search", exact=True).fill("Smoke Test"); page.keyboard.press("Enter"); wait_idle(page)
    expect(page.get_by_text("Smoke Test: SHM Practice Sheet")).to_be_visible()
    page.get_by_role("button", name="Open file").first.click(); wait_idle(page)
    with page.expect_download() as dl:
        page.get_by_role("button", name="Download").first.click()
    size = os.path.getsize(dl.value.path())
    assert size == os.path.getsize(tmp), (size, os.path.getsize(tmp))
    ok(f"student sees upload and downloads full file ({size} bytes)")

    # Smart Absence Recovery
    nav(page, "What did I miss?")
    expect(page.get_by_text("Day you missed (from)")).to_be_visible()
    expect(page.get_by_text("AI catch-up pack")).to_be_visible(); ok("what did I miss: catch-up pack")

    # sessions: player mock-up + AI summary + ask this lesson
    nav(page, "Sessions")
    page.locator("[data-testid='stSelectbox']").nth(1).click()
    page.get_by_role("option").filter(has_text="Damped Oscillations").first.click(); wait_idle(page)
    expect(page.locator("iframe").first).to_be_visible()
    expect(page.get_by_text("AI summary").first).to_be_visible()
    page.get_by_role("textbox", name="Your question", exact=True).fill("what is critical damping")
    page.get_by_role("button", name="Ask", exact=True).click(); wait_idle(page)
    expect(page.get_by_text("From the lesson:")).to_be_visible(); ok("session player + AI summary + ask-this-lesson")

    # assistant (form)
    nav(page, "Ask EduMeld AI")
    page.get_by_placeholder("Ask EduMeld AI…").fill("what is critical damping?")
    page.get_by_role("button", name="Send").click(); wait_idle(page)
    expect(page.get_by_text("Critical damping returns the system").first).to_be_visible()
    page.get_by_placeholder("Ask EduMeld AI…").fill("What homework is due?")
    page.get_by_role("button", name="Send").click(); wait_idle(page)
    expect(page.get_by_text("open assignment(s)").first).to_be_visible()
    expect(page.get_by_text("Critical damping returns the system").first).to_be_visible()  # history kept
    ok("assistant answers lesson + homework questions, keeps history")
    assert page.locator(".st-key-navbox").get_by_text("Upload materials", exact=True).count() == 0
    ok("student has no teacher pages")

    # profile customisation
    nav(page, "Profile")
    page.get_by_role("textbox", name="Display name", exact=True).fill("Aanya Smoke")
    page.get_by_role("button", name="Save profile").click(); wait_idle(page)
    expect(page.get_by_text("Profile saved.")).to_be_visible()
    nav(page, "Dashboard")
    expect(page.get_by_text("Hi Aanya")).to_be_visible()
    nav(page, "Profile")
    page.get_by_role("textbox", name="Display name", exact=True).fill("Nia")
    page.get_by_role("button", name="Save profile").click(); wait_idle(page)
    nav(page, "Dashboard")
    expect(page.get_by_text("Hi Nia")).to_be_visible(); ok("profile nickname shows in greeting")
    logout(page); ok("student logout")

    # parent
    enter_code(page, PAR)
    pick_name(page, "Aanya")
    expect(page.get_by_text("Welcome, Parent of Aanya").first).to_be_visible(); no_exception(page)
    nav(page, "Assignments")
    expect(page.get_by_text("(read-only)")).to_be_visible()
    assert page.get_by_role("button", name="✅ Mark as done").count() == 0
    ok("parent login sees child's homework read-only")
    logout(page)

    # admin
    enter_code(page, ADM)
    pick_name(page, "Nisha")
    expect(page.get_by_text("School overview").first).to_be_visible(); no_exception(page)
    nav(page, "Consent log")
    expect(page.get_by_text("Smoke Test: SHM Practice Sheet")).to_be_visible()
    nav(page, "Sections & codes")
    expect(page.get_by_text("School admin code")).to_be_visible(); ok("admin overview + consent log + sections")
    logout(page)

    # real phone browser: full-width mobile layout, no sideways overflow
    m = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
    m.goto(URL); m.wait_for_selector("text=Sign in with your class code", timeout=60000); wait_idle(m)
    enter_code(m, STU)
    m.locator("[data-testid='stSelectbox']").first.click(); m.keyboard.press("ArrowDown"); m.keyboard.press("Enter")
    m.get_by_role("button", name="Enter EduMeld").click(); wait_idle(m)
    expect(m.get_by_text(re.compile(r"Hi \w+"))).to_be_visible()
    w = main_width(m); sw = m.evaluate("() => document.documentElement.scrollWidth")
    assert w >= 380 and sw <= 391, (w, sw)
    assert not m.locator(".corner.br").is_visible()
    m.screenshot(path=os.path.join(SHOTS, "smoke_mobile.png")); ok("mobile layout full width, no overflow")
    b.close()
print(f"\nALL {len(results)} CHECKS PASSED")
