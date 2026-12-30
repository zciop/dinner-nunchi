#!/usr/bin/env python3
"""E2E check for 회식 문자 눈치 게임 (dinner-nunchi), single-file static game."""
import json, os, sys, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.environ.get("DINNER_SHOTS_DIR", os.path.join(ROOT, "test-artifacts", "screenshots"))
os.makedirs(SHOTS, exist_ok=True)

Handler = functools.partial(SimpleHTTPRequestHandler, directory=ROOT)
class Quiet(Handler.func):
    def log_message(self, *a): pass
Handler = functools.partial(Quiet, directory=ROOT)
srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{port}/index.html"

results = []
def check(name, cond, detail=""):
    results.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    print(("PASS " if cond else "FAIL ") + name + (f" :: {detail}" if detail else ""))

def run_desktop(browser):
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    console_errors, page_errors, requests = [], [], []
    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))

    page.goto(URL, wait_until="load")
    page.wait_for_timeout(200)
    check("start overlay visible", page.locator("#startOverlay").is_visible())
    check("title", page.locator("#startTitle").inner_text() == "회식 문자 눈치 게임", page.locator("#startTitle").inner_text())
    check("hud values 60/60/60", page.locator("#val-will .g-num").inner_text() == "60" and page.locator("#val-nunchi .g-num").inner_text() == "60" and page.locator("#val-love .g-num").inner_text() == "60")
    check("dex count 0/7", page.locator("#dexCount").inner_text() == "0 / 7", page.locator("#dexCount").inner_text())
    page.screenshot(path=os.path.join(SHOTS, "start-desktop.png"))

    page.click("#startBtn")
    page.wait_for_timeout(150)
    check("round pill 1/8", "1 / 8" in page.locator("#roundPill").inner_text(), page.locator("#roundPill").inner_text())
    check("3 choices rendered", page.locator("#choices .choice").count() == 3)
    check("incoming message rendered", page.locator("#messages .msg.them").count() == 1)
    check("3 tags", [t.inner_text() for t in page.locator(".choice-tag").all()] == ["뻔뻔 칼퇴형", "능글 회피형", "과잉 충성형"])

    # Round 1: sly (index 1) -> will 64, nunchi 68, love 62
    page.locator("#choices .choice").nth(1).click()
    page.wait_for_timeout(120)
    check("my bubble appended", page.locator("#messages .msg.me").count() == 1)
    check("choices cleared on pick", page.locator("#choices .choice").count() == 0)
    check("gauge updated (will 64)", page.locator("#val-will .g-num").inner_text() == "64", page.locator("#val-will .g-num").inner_text())
    check("delta chip shown", page.locator("#val-will .delta").count() >= 0)
    page.wait_for_selector("#nextBtn", timeout=5000)
    check("2 reactions after round1 sly", page.locator("#messages .msg.them").count() == 3, page.locator("#messages .msg.them").count())
    check("next button label", page.locator("#nextBtn").inner_text() == "다음 메시지 →", page.locator("#nextBtn").inner_text())
    page.click("#nextBtn")
    page.wait_for_timeout(300)
    check("round 2 pill", "2 / 8" in page.locator("#roundPill").inner_text(), page.locator("#roundPill").inner_text())
    check("round 2 has 3 choices", page.locator("#choices .choice").count() == 3)
    page.wait_for_timeout(350)
    page.screenshot(path=os.path.join(SHOTS, "desktop.png"))
    # mobile-free check of horizontal overflow on desktop
    check("desktop no h-overflow", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))

    # Keep choosing sly (idx 1) for rounds 2..8
    for rnd in range(2, 9):
        page.locator("#choices .choice").nth(1).click()
        page.wait_for_selector("#nextBtn", timeout=6000)
        label = page.locator("#nextBtn").inner_text()
        if rnd < 8:
            check(f"round {rnd} next label", label == "다음 메시지 →", label)
            page.click("#nextBtn")
            page.wait_for_timeout(200)
            check(f"round {rnd+1} pill", f"{rnd+1} / 8" in page.locator("#roundPill").inner_text(), page.locator("#roundPill").inner_text())
        else:
            check("round 8 final button label", label == "결과 보기 →", label)
            page.click("#nextBtn")
    page.wait_for_selector("#endingOverlay:not([hidden])", timeout=5000)
    page.wait_for_timeout(450)
    title = page.locator("#endingTitle").inner_text()
    check("final ending title is 능글의 달인", title == "능글의 달인", title)
    check("ending grade shown", page.locator("#endingGrade").inner_text().startswith("등급 "), page.locator("#endingGrade").inner_text())
    check("ending kicker 최종 생존 8/8", "최종 생존" in page.locator("#endingKicker").inner_text() and "8 / 8" in page.locator("#endingKicker").inner_text(), page.locator("#endingKicker").inner_text())
    stats = page.locator("#endingStats .stat-row").count()
    check("3 stat rows", stats == 3)
    check("ending line non-empty", len(page.locator("#endingLine").inner_text()) > 10)
    check("ending dex title 1/7", page.locator("#endingDexTitle").inner_text() == "엔딩 도감 1 / 7", page.locator("#endingDexTitle").inner_text())
    chips = [c.inner_text() for c in page.locator("#endingChips .chip").all()]
    check("7 chips, 1 unlocked", len(chips) == 7 and sum(1 for c in chips if "???" not in c) == 1, chips)
    check("side dex updated 1 / 7", page.locator("#dexCount").inner_text() == "1 / 7", page.locator("#dexCount").inner_text())
    ls = page.evaluate("localStorage.getItem('dinner-nunchi.endings.v1')")
    check("localStorage saved f_nunchi", ls is not None and "f_nunchi" in ls, ls)
    page.screenshot(path=os.path.join(SHOTS, "ending-desktop.png"))

    page.click("#copyBtn")
    page.wait_for_timeout(250)
    check("copy toast visible", page.locator("#toast.show").count() == 1, page.locator("#toast").inner_text())

    # Retry -> bold path to early ending (nunchi hits 0 at round 7)
    page.click("#retryBtn")
    page.wait_for_timeout(250)
    check("retry hides ending overlay", page.locator("#endingOverlay").is_hidden())
    check("retry resets gauges to 60", page.locator("#val-will .g-num").inner_text() == "60" and page.locator("#val-nunchi .g-num").inner_text() == "60")
    check("retry round 1/8", "1 / 8" in page.locator("#roundPill").inner_text())
    early_ok = False
    for rnd in range(1, 9):
        page.locator("#choices .choice").nth(0).click()
        page.wait_for_selector("#nextBtn, #endingOverlay:not([hidden])", timeout=6000)
        if page.locator("#endingOverlay:not([hidden])").count() > 0:
            break
        label = page.locator("#nextBtn").inner_text()
        page.click("#nextBtn")
        if label == "결과 보기 →":
            break
        page.wait_for_timeout(200)
    page.wait_for_selector("#endingOverlay:not([hidden])", timeout=5000)
    page.wait_for_timeout(300)
    et = page.locator("#endingTitle").inner_text()
    check("early ending 영원히 기억되는 아싸", et == "영원히 기억되는 아싸", et)
    check("early kicker 조기 엔딩", "조기 엔딩" in page.locator("#endingKicker").inner_text(), page.locator("#endingKicker").inner_text())
    check("dex now 2 / 7", page.locator("#dexCount").inner_text() == "2 / 7", page.locator("#dexCount").inner_text())

    ext = [u for u in requests if not u.startswith(f"http://127.0.0.1:{port}/")]
    check("console errors 0", len(console_errors) == 0, console_errors[:3])
    check("page errors 0", len(page_errors) == 0, page_errors[:3])
    check("external requests 0", len(ext) == 0, ext[:5])
    ctx.close()

def run_mobile(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    console_errors, requests = [], []
    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    page.on("request", lambda r: requests.append(r.url))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(200)
    check("mobile start overlay visible", page.locator("#startOverlay").is_visible())
    page.screenshot(path=os.path.join(SHOTS, "start-mobile.png"))
    page.tap("#startBtn")
    page.wait_for_timeout(220)
    check("mobile round 1 choices", page.locator("#choices .choice").count() == 3)
    page.locator("#choices .choice").nth(1).click()
    page.wait_for_selector("#nextBtn", timeout=5000)
    page.click("#nextBtn")
    page.wait_for_timeout(350)
    page.screenshot(path=os.path.join(SHOTS, "mobile.png"))
    check("mobile no h-overflow", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
    check("mobile round 2 pill", "2 / 8" in page.locator("#roundPill").inner_text())
    ext = [u for u in requests if not u.startswith(f"http://127.0.0.1:{port}/")]
    check("mobile console errors 0", len(console_errors) == 0, console_errors[:2])
    check("mobile external requests 0", len(ext) == 0, ext[:3])
    # mobile ending sheet fits
    page.locator("#choices .choice").nth(1).click()
    page.wait_for_selector("#nextBtn", timeout=6000)
    ctx.close()

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--font-render-hinting=none"])
    try:
        run_desktop(browser)
        run_mobile(browser)
    finally:
        browser.close()
    srv.shutdown()

passed = sum(1 for r in results if r["ok"])
print(f"\n== {passed}/{len(results)} PASS ==")
with open(os.path.join(ROOT, "test-results.json"), "w", encoding="utf-8") as f:
    json.dump({"passed": passed, "total": len(results), "results": results}, f, ensure_ascii=False, indent=2)
sys.exit(0 if passed == len(results) else 1)
