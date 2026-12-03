"""Headless-browser smoke test. Run the app first:  streamlit run app.py --server.port 8611
Then:  python tests/smoke_test.py http://localhost:8611 <STUDENT_CODE> <TEACHER_CODE>"""
import os, sys, tempfile
from playwright.sync_api import sync_playwright, expect

URL, STU, TCH = sys.argv[1], sys.argv[2], sys.argv[3]
results = []

def ok(name):
    results.append(name); print("PASS", name, flush=True)

def wait_idle(page):
    page.wait_for_timeout(600)
    page.wait_for_function("() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=20000)
    page.wait_for_timeout(300)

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
    page.locator("section[data-testid='stSidebar']").get_by_text(label, exact=True).click()
    wait_idle(page)

def logout(page):
    page.locator("section[data-testid='stSidebar']").get_by_role("button", name="Log out").click()
    wait_idle(page)
    expect(page.get_by_role("textbox", name="Class code", exact=True)).to_be_visible(timeout=15000)

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1300, "height": 900})
    page.goto(URL); page.wait_for_selector("text=Sign in with your class code", timeout=30000)
    # wrong code is rejected cleanly
    enter_code(page, "G12A-STU-WRONG9")
    expect(page.get_by_text("That code isn't valid")).to_be_visible(); ok("wrong code rejected")
    # teacher login
    enter_code(page, TCH.lower().replace("-", " "))  # lower case + spaces should still work
    expect(page.get_by_text("Code accepted")).to_be_visible()
    expect(page.get_by_text("Teacher sign-in")).to_be_visible()
    pick_name(page, "Kavita Iyer")
    expect(page.get_by_text("Welcome, Mrs. Kavita Iyer")).to_be_visible(); ok("teacher login with code + roster")
    # upload a file
    nav(page, "Upload materials")
    page.get_by_role("textbox", name="Title", exact=True).fill("Smoke Test: SHM Practice Sheet")
    tmp = os.path.join(tempfile.gettempdir(), "smoke_shm.pdf")
    open(tmp, "wb").write(b"%PDF-1.4\n% smoke test\n" + b"x" * 5000 + b"\n%%EOF\n")
    page.locator("input[type=file]").set_input_files(tmp)
    page.wait_for_timeout(1500)
    page.get_by_role("button", name="Upload", exact=True).click(); wait_idle(page)
    expect(page.get_by_text("Uploaded “Smoke Test: SHM Practice Sheet”")).to_be_visible(); ok("teacher upload file")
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
    # session persists across navigation
    nav(page, "Sessions"); nav(page, "Dashboard")
    expect(page.get_by_text("Welcome, Mrs. Kavita Iyer")).to_be_visible(); ok("login persists across navigation")
    logout(page); ok("teacher logout")
    # student login
    enter_code(page, STU)
    expect(page.get_by_text("Student sign-in")).to_be_visible()
    pick_name(page, "Aanya")
    expect(page.get_by_text("Hi Aanya")).to_be_visible(); ok("student login with code + roster")
    # library shows teacher upload, download full file
    nav(page, "Notes & worksheets")
    page.get_by_role("textbox", name="Search", exact=True).fill("Smoke Test"); page.keyboard.press("Enter"); wait_idle(page)
    expect(page.get_by_text("Smoke Test: SHM Practice Sheet")).to_be_visible()
    page.get_by_role("button", name="Open file").first.click(); wait_idle(page)
    with page.expect_download() as dl:
        page.get_by_role("button", name="Download").first.click()
    path = dl.value.path(); size = os.path.getsize(path)
    assert size == os.path.getsize(tmp), (size, os.path.getsize(tmp))
    ok(f"student sees upload and downloads full file ({size} bytes)")
    # what did I miss (yesterday default) and sessions page
    nav(page, "What did I miss?")
    expect(page.get_by_text("Day you missed").first).to_be_visible(); ok("what did I miss page renders")
    nav(page, "Sessions")
    expect(page.get_by_text("AI summary")).to_be_visible()
    page.get_by_role("textbox", name="Your question", exact=True).fill("what is critical damping")
    page.get_by_role("button", name="Ask", exact=True).click(); wait_idle(page)
    expect(page.get_by_text("From the lesson:")).to_be_visible(); ok("ask-this-lesson retrieval")
    # assistant
    nav(page, "Ask EduMeld AI")
    page.get_by_placeholder("Ask EduMeld AI…").fill("What did I miss on Monday?"); page.keyboard.press("Enter"); wait_idle(page)
    expect(page.get_by_text("Here's what happened on").first).to_be_visible()
    page.get_by_placeholder("Ask EduMeld AI…").fill("what is critical damping?"); page.keyboard.press("Enter"); wait_idle(page)
    expect(page.get_by_text("Critical damping returns the system").first).to_be_visible()
    expect(page.get_by_text("Here's what happened on").first).to_be_visible()  # history kept
    ok("assistant answers + keeps history")
    page.screenshot(path="/workspace/edumeld_work/smoke_assistant.png", full_page=True)
    # student cannot see teacher pages
    assert page.locator("section[data-testid='stSidebar']").get_by_text("Upload materials", exact=True).count() == 0
    ok("student has no teacher pages")
    logout(page); ok("student logout")
    b.close()
print(f"\nALL {len(results)} CHECKS PASSED")
