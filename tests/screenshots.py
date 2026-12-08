#!/usr/bin/env python3
"""
Take demo screenshots of every VidyaVoice screen (phone + desktop) with Playwright.

  pip install playwright && python3 -m playwright install chromium   (one time, needs internet)
  python3 app.py &                      # server running
  python3 tests/seed_demo.py            # optional demo students
  python3 tests/screenshots.py [http://localhost:5000] [out_dir]
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                          "docs", "screenshots")
os.makedirs(OUT, exist_ok=True)
EXE = os.environ.get("VV_CHROMIUM")  # optional custom chromium path


def shot(page, name, full=False, wait=350):
    page.mouse.move(2, 2)          # no mouse "hover" on phones
    page.wait_for_timeout(wait)
    path = os.path.join(OUT, name + ".png")
    page.screenshot(path=path, full_page=full)
    print("📸", name)


def answer_index(page):
    return page.evaluate("VVApp.S.quiz.questions[VVApp.S.qi].answer")


def login(page, name="Priya", grade=4, avatar="🦊"):
    page.goto(BASE + "/")
    page.wait_for_selector("#view-login.active, #app.active")
    if page.is_visible("#view-login.active"):
        page.fill("#lname", name)
        page.click(f'.grade-btn[data-g="{grade}"]')
        page.click(f'.av-btn[data-av="{avatar}"]')
        return True
    return False


def run():
    with sync_playwright() as p:
        kw = {"executable_path": EXE} if EXE else {}
        browser = p.chromium.launch(**kw)
        # ───────────── phone
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                                  has_touch=True, locale="hi-IN")
        page = ctx.new_page()
        page.add_init_script("try{localStorage.setItem('vv_prefs',JSON.stringify({autoRead:false,sound:false,rate:1}))}catch(e){}")
        login(page)
        shot(page, "01_login")
        page.click("#loginBtn")
        page.wait_for_selector("#subjGrid .subj")
        shot(page, "02_home", wait=1200)
        shot(page, "02b_home_full", full=True, wait=100)

        page.click('.subj[data-s="ganit"]')
        page.wait_for_selector("#lessonList .lesson")
        shot(page, "03_subject_lessons")
        page.click("#lessonList .lesson >> nth=2")
        page.wait_for_selector("#view-lesson.active")
        shot(page, "04_lesson")

        page.click("#startQuizBtn")
        page.wait_for_selector("#opts .opt")
        shot(page, "05_quiz_question", wait=600)
        page.evaluate("VVApp.setVoice('listening')")
        page.evaluate("VVApp.setVoice('heard','बारह')")
        shot(page, "06_quiz_voice_listening")
        page.evaluate("VVApp.setVoice('idle')")

        page.click(f"#opts .opt >> nth={answer_index(page)}")
        shot(page, "07_quiz_correct", wait=450)
        page.click("#fbNext")
        page.wait_for_selector("#opts .opt:not([disabled])")
        wrong = (answer_index(page) + 1) % 4
        page.click(f"#opts .opt >> nth={wrong}")
        shot(page, "08_quiz_wrong_hint", wait=700)

        n = page.evaluate("VVApp.S.quiz.questions.length")
        for k in range(2, n):
            page.click("#fbNext")
            page.wait_for_selector("#opts .opt:not([disabled])")
            idx = answer_index(page) if k % 4 else (answer_index(page) + 2) % 4
            page.click(f"#opts .opt >> nth={idx}")
            page.wait_for_timeout(120)
        page.click("#fbNext")
        page.wait_for_selector("#view-result.active")
        shot(page, "09_result", wait=1800)
        page.click("#resReviewBtn")
        shot(page, "10_result_review", wait=900)

        page.click("#resHome")
        page.wait_for_selector("#view-home.active")
        page.click('.bnav button[data-nav="tests"]')
        page.wait_for_selector("#testGrid .tcard")
        shot(page, "11_tests")
        page.click("#megaBtn")
        page.wait_for_selector("#opts .opt")
        for _ in range(3):
            page.click("#opts .opt >> nth=0")
            page.wait_for_timeout(700)
        shot(page, "12_timed_test", wait=300)
        page.click("#quitQuiz")
        shot(page, "13_quit_confirm", wait=400)
        page.click("#quitYes")

        page.click('.bnav button[data-nav="board"]')
        page.wait_for_selector("#podium .pod")
        shot(page, "14_leaderboard", wait=500)

        page.click("#settingsBtn")
        shot(page, "15_settings", wait=500)
        page.keyboard.press("Escape")
        page.click('.bnav button[data-nav="home"]')
        page.wait_for_selector("#subjGrid .subj")
        page.click('.subj[data-s="english"]')
        page.wait_for_selector("#lessonList .lesson")
        page.click("#lessonList .lesson >> nth=1")
        page.click("#startQuizBtn")
        page.wait_for_selector("#opts .opt")
        page.evaluate("VVApp.showMicHelp('insecure')")
        shot(page, "16_mic_help", wait=500)
        page.keyboard.press("Escape")
        shot(page, "17_quiz_english", wait=300)
        page.click("#quitQuiz")
        page.click("#quitYes")

        page.click('.bnav button[data-nav="teacher"]')
        page.wait_for_selector("#keypad button")
        for k in "12":
            page.click(f'#keypad button[data-k="{k}"]')
        shot(page, "18_teacher_pin")
        for k in "34":
            page.click(f'#keypad button[data-k="{k}"]')
        page.click('#keypad button[data-k="✓"]')
        page.wait_for_selector("#kpis .kpi")
        shot(page, "19_teacher_overview", wait=700)
        page.click('.t-tab[data-tab="qb"]')
        page.wait_for_selector("#qbTable tr")
        page.select_option("#qbGrade", "4")
        page.select_option("#qbSubject", "ganit")
        page.click("#qbGo")
        page.wait_for_selector("#qbList .qb")
        shot(page, "20_teacher_question_bank", wait=500)
        page.click('.t-tab[data-tab="add"]')
        page.wait_for_selector("#aChapter option", state="attached")
        page.fill("#aQ", "एक दर्जन में कितने केले होते हैं? 🍌")
        for i, v in enumerate(["10", "12", "6", "20"]):
            page.fill(f"#aO{i}", v)
        page.select_option("#aAns", "B")
        page.fill("#aHint", "दर्जन = 12")
        shot(page, "21_teacher_add_question", wait=400)
        page.click('.t-tab[data-tab="csv"]')
        shot(page, "22_teacher_csv_import", wait=300)
        ctx.close()

        # ───────────── desktop / tablet
        ctx = browser.new_context(viewport={"width": 1280, "height": 860}, device_scale_factor=1.5, locale="hi-IN")
        page = ctx.new_page()
        page.add_init_script("try{localStorage.setItem('vv_prefs',JSON.stringify({autoRead:false,sound:false,rate:1}))}catch(e){}")
        login(page)
        shot(page, "23_desktop_login")
        page.click("#loginBtn")
        page.wait_for_selector("#subjGrid .subj")
        shot(page, "24_desktop_home", wait=1200)
        page.click('.subj[data-s="tark"]')
        page.wait_for_selector("#lessonList .lesson")
        page.click("#lessonList .lesson >> nth=0")
        page.click("#startQuizBtn")
        page.wait_for_selector("#opts .opt")
        page.click(f"#opts .opt >> nth={answer_index(page)}")
        shot(page, "25_desktop_quiz", wait=500)
        ctx.close()
        browser.close()


if __name__ == "__main__":
    t = time.time()
    run()
    print(f"✅ screenshots saved in {OUT}  ({time.time() - t:.0f}s)")
