"""Close and reopen Chromium on the same temporary profile, using the user-facing URL."""
import os
import shutil
import sys
import tempfile
from playwright.sync_api import expect, sync_playwright


def check(pw, profile, url):
    def open_game():
        context = pw.chromium.launch_persistent_context(
            profile, executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),
            viewport={"width": 1280, "height": 720})
        page = context.pages[0]
        if url.startswith("http://127.0.0.1"):
            page.route("https://**/*", lambda route: route.fulfill(content_type="text/css",body=""))
        page.on("dialog", lambda d: d.dismiss())
        page.on("pageerror", lambda e: errors.append(str(e)))
        assert page.goto(url).status == 200
        return page

    def click(label):
        page.get_by_role("button", name=label, exact=True).first.click()

    def reopen(final=False):
        page.context.close()
        restored = open_game()
        expect(restored.locator(".welcome")).to_be_visible()
        restored.evaluate("() => { window.eventsPlayed = []; playCue = (...args)=>eventsPlayed.push(args) }")
        restored.get_by_role("button", name="Sonuçları göster" if final else "Kaldığın oyuna devam et").click()
        assert restored.evaluate("eventsPlayed.length === 0 && !roundWarning")
        return restored

    def solve():
        page.locator("#solve-input").fill(page.evaluate("currentPuzzle().answer"))
        page.locator("#solve-input").press("Enter")

    errors = []
    page = open_game()
    click("Ayarlar")
    page.locator('nav [data-view=setup]').click()
    page.get_by_text("Yalnız futbol", exact=True).click()
    page.locator("#round-count").select_option("5")
    page.get_by_text("Başlat",exact=True).click()
    click("Ayarlar")
    click("Kompakt görünüm")
    click("Ayarlar")
    click("İpucu göster")
    answer = page.evaluate("currentPuzzle().answer")
    page.evaluate("""() => {
        const original = Math.random
        Math.random = () => {Math.random = original; return 0.5/24}
    }""")
    click("Çarkı Çevir")
    assert page.evaluate("isSpinning() && JSON.parse(localStorage.getItem(backupKey)).pending")
    page = reopen()
    assert page.evaluate("awaitingLetter && activePlayer===0 && hintVisible && compactStage")
    assert page.evaluate("currentPuzzle().answer") == answer
    page.wait_for_timeout(1050)
    left = page.evaluate("timerRemaining")
    page = reopen()
    assert 0 < page.evaluate("timerRemaining") <= left < 30
    click("Ayarlar")
    click("Sohbet molası")
    remaining = page.evaluate("timerRemaining")
    page = reopen()
    page.wait_for_timeout(1250)
    assert page.evaluate("paused && !window.turnTimer")
    assert page.evaluate("timerRemaining") == remaining
    click("Sohbet molası · Devam et")
    click(page.evaluate("guessableLetters(currentPuzzle().answer).find(l=>!'AEIİOÖUÜ'.includes(l))"))
    points = page.evaluate("scores[0].round")
    assert points > 0
    solve()
    page = reopen()
    assert page.evaluate("puzzleSolved && roundNumber===1 && settings.roundCount===5")
    assert page.evaluate("scores[0].total") == points + 500
    for seat in (1,2,3,0):
        click("Yeni Bulmaca")
        assert page.evaluate("activePlayer") == seat
        solve()
    page = reopen(final=True)
    expect(page.locator(".standings li")).to_have_count(4)
    assert page.evaluate("gameEnded === 'complete' && settings.categories.join()==='Futbol'")
    assert page.evaluate("scores.map(s=>s.total)") == [points+1000,500,500,500]
    assert not errors, errors
    page.context.close()
    print("OK: 5 Chromium restarts, 5 rounds, 4 seats, pending wheel, timer, pause, award, final", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as browser:
        check(browser, directory, sys.argv[1])
