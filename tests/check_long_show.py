"""Two hours of virtual programme time, driving the real page with four seats.

The wall clock, GPU and audio device are not endurance-tested. The separate
click-through suite uses real CSS animation and the supplied recordings.
"""
import datetime
import random
import shutil
import sys
import time
from playwright.sync_api import sync_playwright


def run(browser, url):
    rng = random.Random(29122026)
    page = browser.new_page(viewport={"width":1280,"height":720}, reduced_motion="reduce")
    errors = []
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.on("dialog",lambda dialog:dialog.accept())
    if url.startswith("http://127.0.0.1"):
        page.route("https://**/*",lambda route:route.fulfill(content_type="text/css",body=""))
    start = datetime.datetime(2026,12,29,17,59,tzinfo=datetime.timezone.utc)
    page.clock.install(time=start)
    page.clock.pause_at(start+datetime.timedelta(minutes=1))
    assert page.goto(url).status == 200
    js = page.evaluate
    js("""() => {
      document.querySelector('nav [data-settings]').click()
      document.querySelector('[data-view=setup]').click()
      document.querySelector('#round-count').value='20'
      document.querySelector('#player-count-select').value='4'
      document.querySelector('.plan-actions .primary').click()
      document.querySelector('nav [data-settings]').click()
      document.querySelector('[data-sfx-toggle]').click()
    }""")
    page.wait_for_function("settings.roundCount===20")
    with page.expect_popup() as popup:
        js("document.querySelector('#score-window').click()")
    scores = popup.value
    scores.wait_for_selector(".mini-score")
    def reopen():
        page.reload()
        # Playwright's virtual clock may not expose a NavigationTiming entry.
        # Use the normal cold-start prompt when reload cannot be identified.
        if js("!!recovery"):
            js("document.querySelector('.welcome .primary').click()")
    base = js("Date.now()")
    sectors, names, starts, ledger = set(), set(), [], [0]*4
    spins = timeout_count = pause_count = 0
    rows=[]
    wall_start=time.monotonic()
    for n in range(20):
        fast = n%5==0
        round_start=js("Date.now()")
        assert js("roundNumber") == n+1
        assert js("!window.turnTimer && !hintVisible && !awaitingLetter")
        answer=js("currentPuzzle().answer")
        assert answer not in names
        names.add(answer)
        starts.append(js("activePlayer"))
        assert starts[-1]==n%4
        for i in range(6 if fast else 14):
            if js("puzzleSolved"): break
            index=rng.randrange(24)
            if i in (0,1,2): index=[0,8,12][i]
            sectors.add(index)
            spins+=1
            js("""index=>{
              const orig=Math.random
              Math.random=()=>{Math.random=orig;return (index+.5)/24}
              document.querySelector('.wheel-spin-action').click()
            }""",index)
            assert js("[isSpinning(),!!window.turnTimer,pendingSpinResult?.segmentIndex]") == [True,False,index], (n,i,index)
            duration=js("pendingSpinResult.spinDurationMs")
            page.clock.fast_forward(duration)
            if n in (2,12) and i==0:
                reopen()
            else:
                js("completeSpin(activeSpinId)")
                page.clock.run_for(1540)
            assert js("[isSpinning(),displayedSpinResult?.segmentIndex]") == [False,index], (n,i,index,js("[roundNumber,gameEnded,roundWarning,!!recovery,activeSpinId,awaitingLetter,wheelState,eventMessage,performance.getEntriesByType('navigation')[0]?.type]"))
            if js("awaitingLetter"):
                if i==0 and n in (3,13):
                    js("togglePause()")
                    left=js("timerRemaining")
                    page.clock.fast_forward(18000)
                    reopen()
                    assert js("paused && !window.turnTimer && timerRemaining") == left
                    js("document.querySelector('.resume-play').click()")
                    pause_count+=1
                timeout=i==2 and n in (4,9,14,19)
                page.clock.run_for(30100 if timeout else rng.randrange(6,16)*1000)
                if timeout:
                    assert js("!awaitingLetter && !window.turnTimer")
                    timeout_count+=1
                else:
                    js("""i=>{
                      const keys=[...document.querySelectorAll('.keyboard button:enabled')]
                      const pick=keys.find(k=>!isVowel(k.textContent) &&
                        (countOccurrences(currentPuzzle().answer,k.textContent)>0)===(i%3!==2))
                      if (pick) pick.click()
                      else passTurn()
                    }""",i)
            assert js("scores.every(s=>[s.round,s.total].every(x=>Number.isSafeInteger(x)&&x>=0)) && !window.turnTimer")
        if not js("puzzleSolved"):
            seat,amount=js("[activePlayer,scores[activePlayer].round+500]")
            js("""()=>{
              document.querySelector('#solve-input').value=currentPuzzle().answer
              document.querySelector('#solve-input').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))
            }""")
        else:
            seat,amount=js("[activePlayer,roundGain]")
        ledger[seat]+=amount
        assert js("scores.map(s=>s.total)")==ledger
        if n in (7,19): reopen()
        assert js("scores.map(s=>s.total)")==ledger
        assert js("scores.every(s=>!s.round) && !window.turnTimer && puzzleSolved")
        expected=js("scores.map(s=>formatPoints(s.total))")
        scores.wait_for_function("""v=>[...document.querySelectorAll('.mini-score span:last-child strong')]
          .map(el=>el.textContent).join(',')===v.join(',')""",arg=expected,timeout=10000)
        rest=(180000 if fast else 405000)-(js("Date.now()")-round_start)
        assert rest>=0, rest
        if rest: page.clock.fast_forward(rest)
        rows.append(js("[document.querySelectorAll('*').length,JSON.stringify(localStorage).length]"))
        if n<19: js("document.querySelector('.wheel-spin-action').click()")
        if (n+1)%5==0: print(n+1,spins,ledger,rows[-1],flush=True)
    assert js("gameEnded==='complete' && document.querySelectorAll('.standings li').length===4")
    assert js("rankPlayers()[0].points")==max(ledger)
    assert len(sectors)==24 and len(names)==20 and not errors, (sectors, errors)
    assert max(x[0] for x in rows)<2000 and max(x[1] for x in rows)<150000
    assert js("Date.now()")-base==7200000
    print("OK",spins,"spins",timeout_count,"timeouts",pause_count,"pauses",len(names),"unique answers",
          "max DOM",max(x[0] for x in rows),"max storage chars",max(x[1] for x in rows),
          "7200s simulated",round(time.monotonic()-wall_start,1),"wall seconds",flush=True)


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
        run(browser,sys.argv[1])
        browser.close()
