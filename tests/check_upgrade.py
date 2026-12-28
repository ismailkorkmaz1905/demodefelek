"""Replay the previous public test build once, then load the current test page natively."""
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright, expect


def run(browser, url):
    old = subprocess.check_output(['git', 'show', '397c9ec54fdc88fc4c123588edfd4901aa829e95:docs/test/index.html'])
    page = browser.new_page(viewport={'width':1280, 'height':800},has_touch=True)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('dialog', lambda d: d.accept())
    if url.startswith('http://127.0.0.1'):
        page.route('https://**/*', lambda r: r.fulfill(content_type='text/css',body=''))
    page.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=old), times=1)
    page.goto(url)
    page.locator('nav [data-view=setup]').tap()
    page.get_by_text("Yalnız futbol",exact=True).tap()
    page.locator("#round-count").select_option('12')
    page.get_by_text("Oyunu Aç",exact=True).tap()
    page.locator('#solve-input').fill(page.evaluate('currentPuzzle().answer'))
    page.locator('#solve-input').press('Enter')

    def click(label):
        page.get_by_role('button',name=label,exact=True).first.tap()

    click('Yeni Bulmaca')
    click('Ayarlar')
    click('İpucu göster')
    page.evaluate("""() => {
        const original=Math.random
        Math.random=()=> {Math.random=original;return 8.5/24}
    }""")
    click('Çarkı Çevir')
    snapshot = '[settings,scores,currentPuzzle().answer,roundNumber,activePlayer,hintVisible,contestants,guessed]'
    previous=page.evaluate(snapshot)
    assert page.evaluate("isSpinning() && pendingSpinResult.segmentIndex===8 && scores[0].total===500")
    response=page.reload()
    assert response.status==200 and not response.from_service_worker
    assert page.evaluate(snapshot)==previous
    expect(page.locator('.wheel-status-note')).to_contain_text("600 PUAN")
    assert page.evaluate("!isSpinning() && awaitingLetter && currentSegment.kind==='double' && !roundWarning")
    key=page.evaluate("guessableLetters(currentPuzzle().answer).find(l=>!isVowel(l))")
    count=page.evaluate("l=>countOccurrences(currentPuzzle().answer,l)",key)
    if key.isascii():
        page.keyboard.press(key)
    else:
        page.dispatch_event('body','keydown',{'key':key})
    assert page.evaluate("scores[1].round")==600*count
    after=page.evaluate(snapshot)
    page.reload()
    assert page.evaluate(snapshot)==after and not errors, errors
    print("OK 397c9ec to latest: 12-round plan, football, active seat, names, hint, banked score, pending double, keyboard and F5")
    page.context.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        run(browser,sys.argv[1])
        browser.close()
