"""Demodefelek: python tests/smoke.py [--published COMMIT] [--stats]."""
import argparse
import os
import re
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://ismailkorkmaz1905.github.io/demodefelek/"
INPUT = "#solve-input"
SPIN = ".wheel-spin-action"
SECTORS = ("100 150 200 250 İFLAS 300 PAS 350 600 400 RAKİPTEN300 450 "
           "SERBESTHARF 500 TEKRARÇEVİR 600 PAS 750 100 250 750 1000 400 500").split()


class StaticFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Game(unittest.TestCase):
    live = False
    legacy_pool = False

    def setUp(self):
        ctx = browser.new_context(locale="tr-TR", viewport={"width": 1366, "height": 768},
                                  service_workers="block")
        self.addCleanup(ctx.close)
        self.errors = []
        ctx.on("weberror", lambda e: self.errors.append(str(e.error)))
        ctx.on("response", lambda r: self.errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        def allow_read(route):
            req = route.request
            if req.method != "GET":
                self.errors.append(f"Engellendi: {req.method} {req.url}")
                return route.abort()
            if req.url.startswith(base):
                return route.continue_()
            return route.abort()  # Harici fontlar dahil üçüncü taraf trafiği yok.

        ctx.route("**/*", allow_read)
        ctx.set_default_timeout(5000)
        ctx.set_default_navigation_timeout(65000)
        self.p = p = ctx.new_page()
        self.loc, self.js = p.locator, p.evaluate
        if self.legacy_pool:
            # Existing hosts who explicitly emptied their list retain the original 497-question pool.
            p.add_init_script("""if (localStorage.getItem('demodefelek.test.customPuzzles.v1') === null)
                localStorage.setItem('demodefelek.test.customPuzzles.v1', '[]')""")
        if not args.stats and not self.live:
            p.add_init_script("""let smokeSeed = 1789;
                Math.random = () => ((smokeSeed = (Math.imul(smokeSeed, 1664525) + 1013904223) >>> 0) / 2**32)""")
        p.on("dialog", self.confirm)
        url = base if self.live else base + "test/" + query
        response = p.goto(url, wait_until="domcontentloaded")
        self.assertEqual(response.status, 200, url)
        self.assertEqual(p.url.split("#")[0], url, "Beklenmeyen yönlendirme")
        if args.published:
            path = DOCS / ("index.html" if self.live else "test/index.html")
            self.assertTrue(response.text().replace("\r\n", "\n") == path.read_text(encoding="utf-8"),
                            f"{url} ile {path} farklı. Önce sürümü kontrol edin.")
        expect(self.loc(INPUT)).to_be_visible()

    def tearDown(self):
        self.assertEqual(self.errors, [], "Sayfa veya ağ hatası")

    def confirm(self, dialog):
        if dialog.type == "confirm" and any(s in dialog.message for s in
                ("geri alınsın mı?", "puan düzeltmesini", "Yeni oyun başlatılsın", "Son harf cevabı", "Turu yeniden başlatmak")):
            return dialog.accept()
        self.errors.append(dialog.message)
        dialog.dismiss()


class LiveReadOnly(Game):
    live = True

    def test_canli_sadece_acilis(self):
        expect(self.loc(SPIN)).to_be_visible()
        expect(self.loc(".keyboard button")).to_have_count(32)
        expect(self.loc(".wheel-label")).to_have_count(24)
        expect(self.loc(".round-count")).to_have_text("Tur 1/10")


class HostSelection(Game):
    themes = ["Şarkı sözü", "Ünlü çiftler", "Atasözü", "Film ve yönetmeni", "Ünlü ve mesleği"]

    def test_default_order_and_visible_themes(self):
        p = self.p
        answers = self.js("openingPuzzles.map(p=>p.answer)")
        self.assertEqual(len(set(answers)), 10)
        self.assertEqual(answers[-1], "İbrahim Hacıosmanoğlu TFF Başkanı")
        self.assertEqual(self.js("[settings.playerCount,settings.roundCount,settings.categories]"),
                         [5, 10, ["Sunucu Seçkisi"]])
        self.assertEqual(self.js("currentPuzzle().answer"), answers[0])
        p.click("nav [data-settings]")
        p.click('[data-view="setup"]')
        expect(self.loc("#round-count")).to_have_value("10")
        expect(self.loc("#player-count-select")).to_have_value("5")
        expect(self.loc("[name=category]:checked")).to_have_count(1)
        expect(self.loc("[name=category]:checked")).to_have_value("Sunucu Seçkisi")
        expect(self.loc("#answer-editors")).to_be_hidden()
        expect(self.loc("#pick-content")).to_be_hidden()
        p.click('[onclick="applyConfig()"]')
        for i, answer in enumerate(answers):
            if i in (1, 9):
                p.reload()
                p.wait_for_selector(INPUT)
            self.assertEqual(self.js("currentPuzzle().answer"), answer)
            expect(self.loc(".category-strip span:first-child")).to_have_text(self.themes[i//2])
            self.assertEqual(self.loc(".tile.revealed").count(), 0)
            self.assertNotIn(answer, p.inner_text("body"))
            p.fill(INPUT, answer.replace(",", ""))
            p.press(INPUT, "Enter")
            if i != 9:
                p.press(SPIN, "Enter")
        expect(self.loc("#extend-game")).to_be_disabled()
        self.assertEqual(self.js("scores.map(s=>s.total)"), [4000]*5)

    def test_only_solver_banks_temporary_points(self):
        self.js("""()=>{
            scores = [300,500,100,0,750].map(round=>({round,total:2000}))
            activePlayer=2; roundStarted=true; route()
        }""")
        self.p.fill(INPUT, self.js("currentPuzzle().answer"))
        self.p.press(INPUT, "Enter")
        self.js("solve(); revealLetter(); finalizePuzzleIfSolved(contestants[2],true)")
        expected = [2000,2000,4100,2000,2000]
        self.assertEqual(self.js("scores.map(s=>s.total)"), expected)
        self.assertEqual(self.js("scores.map(s=>s.round)"), [0]*5)
        self.p.reload()
        self.p.wait_for_selector(INPUT)
        self.assertEqual(self.js("scores.map(s=>s.total)"), expected)
        self.assertEqual(self.js("roundLogEvents.filter(e=>e.type==='solve_correct').length"), 1)


class Smoke(Game):
    legacy_pool = True

    def settings(self, selector):
        self.p.click("nav [data-settings]")
        self.p.click(selector)

    def new_game(self, players=4, rounds=12, mode="mixed"):
        self.settings('[data-view="setup"]')
        expect(self.loc("#round-count")).to_have_value("12")
        self.p.select_option("#player-count-select", str(players))
        self.p.select_option("#round-count", str(rounds))
        self.p.select_option("#round-mode", mode)
        self.p.click('[onclick="applyConfig()"]')
        expect(self.loc(".round-count")).to_have_text(f"Tur 1/{rounds}")
        expect(self.loc(".score-dock .player")).to_have_count(players)

    def fixture(self, amounts=(600, 275, 800, 0), answer="Laf aramızda", letters="", number=1):
        # Sadece başlangıç koşullarını kur. Hamleler gerçek oyun ekranından yapılır.
        self.js("""([amounts, answer, letters, n]) => {
            startingPlayer=0; resetTurnState(); roundStarted=true; roundLogEvents=[]; roundNumber=n;
            hintedAnswer=''; hintUsers=[]; guessed=[...letters];
            activeRoundPuzzle=currentPuzzlePool().find(q=>q.answer===answer);
            if(!activeRoundPuzzle) throw Error('Havuzda bulunamadı: '+answer);
            scores=amounts.map(round=>({round,total:2000})); route();
        }""", [amounts, answer, letters, number])

    def check_scores(self, seat, amounts, bank=(2000,)*4):
        actual = self.js("[activePlayer,scores.map(s=>s.round),scores.map(s=>s.total)]")
        self.assertEqual(actual, [seat, list(amounts), list(bank)], "Sıra, tur puanları, kalıcı puanlar")

    def answer(self, text):
        self.p.fill(INPUT, text)
        self.p.press(INPUT, "Enter")

    def reload(self):
        self.p.reload(wait_until="domcontentloaded")
        expect(self.loc(INPUT)).to_be_visible()

    def spin(self, index, reload=False):
        # Sadece bir sonraki çekilişi sabitle. Gerçek animasyon veya animasyon ortasında F5.
        self.js("""i=>{document.activeElement.blur(); const r=Math.random;
            Math.random=()=>{Math.random=r; return (i+.5)/24}}""", index)
        self.p.keyboard.press("Space")
        self.p.wait_for_selector(".spin-overlay[open]")
        self.assertEqual(self.js("pendingSpinResult.segmentIndex"), index)
        if reload:
            self.reload()
        else:
            self.p.wait_for_selector(".spin-overlay.has-result", timeout=16000)
            self.assertEqual(self.js("""[...document.querySelectorAll('.spin-overlay .wheel-segment')]
                .findIndex(s=>s.classList.contains('selected-segment'))"""), index)
            self.p.wait_for_selector(".spin-overlay", state="detached")
        self.assertEqual(self.js("displayedSpinResult?.segmentIndex"), index)

    def test_yeni_oyun(self):
        keys = self.js("currentPuzzlePool().map(q=>answerKey(q.answer))")
        self.assertEqual(len(keys), 497)
        self.assertEqual(len(set(keys)), len(keys))
        for _ in range(3):
            old = self.js("answerKey(currentPuzzle().answer)")
            self.js("smokeSeed=1789")  # Aynı çekilişi zorla. Önceki cevap havuzdan çıkmalı.
            self.new_game()
            self.assertNotEqual(self.js("answerKey(currentPuzzle().answer)"), old)

    def complete(self, players, rounds, mode="mixed"):
        self.new_game(players, rounds, mode)
        slots = max(4, players)
        seen, totals = set(), [0]*slots
        for n in range(rounds):
            with self.subTest(tur=n+1):
                seat = n % players
                self.check_scores(seat, [0]*slots, totals)
                answer, key = self.js("[currentPuzzle().answer,answerKey(currentPuzzle().answer)]")
                self.assertEqual(self.js("roundNumber"), n+1)
                self.assertNotIn(key, seen, f"Tekrarlanan soru: {answer}")
                seen.add(key)
                if players == 2 and n == 0:
                    self.answer("Bambaşka bir tahmin")
                    seat = 1
                    self.check_scores(seat, [0]*slots, totals)
                self.answer(answer)
                totals[seat] += 2000
                self.check_scores(seat, [0]*slots, totals)
                if n+1 < rounds:
                    self.p.press(SPIN, "Enter")
        if players == 5:
            expect(self.loc("#round-decision")).to_be_visible()
            expect(self.loc(".standings")).to_have_count(0)
            self.p.press("#end-game-now", "Enter")
        expect(self.loc(".score-caption")).to_contain_text(f"{rounds}/{rounds}")
        expect(self.loc(".standings li.gold")).to_have_count(totals.count(max(totals)))

    def test_dort_kisi_on_iki_tur(self):
        self.complete(4, 12)
        expect(self.loc(".champion")).to_contain_text("Ortak birincilik")

    def test_bes_kisi_on_bes_tur(self):
        self.complete(5, 15, "progressive")
        expect(self.loc(".standings li.gold")).to_have_count(5)

    def test_karar_ve_uzatma(self):
        self.new_game(5, 10)
        totals, seen = [0]*5, set()
        for n in range(15):
            seat = n % 5
            self.check_scores(seat, [0]*5, totals)
            answer = self.js("currentPuzzle().answer")
            self.assertNotIn(answer, seen)
            seen.add(answer)
            if n in (0, 2):
                self.p.press('[onclick="passTurn()"]', 'Enter')
                seat += 1
            if n == 9:
                self.spin(20, reload=True)
                consonant = self.js("guessableLetters(currentPuzzle().answer).find(x=>!isVowel(x))")
                self.loc(".keyboard").get_by_role("button", name=consonant, exact=True).click()
                self.assertGreater(self.js("scores[4].round"), 0)
            totals[seat] += self.js("scores[activePlayer].round + solutionBonus(currentPuzzle().answer,guessed)")
            self.answer(answer)
            self.check_scores(seat, [0]*5, totals)
            if n in (9, 14):
                expect(self.loc(".standings,.champion")).to_have_count(0)
                self.p.reload(wait_until="domcontentloaded")
                expect(self.loc("#round-decision")).to_be_visible()
                if n == 9:
                    self.p.dblclick("#extend-game")
                    self.reload()
                    self.assertEqual(self.js("[roundNumber,settings.roundCount,hintUsers]"), [11,15,[]])
                    self.check_scores(0, [0]*5, totals)
                else:
                    self.p.press("#end-game-now", "Enter")
                    expect(self.loc(".standings li")).to_have_count(5)
            else:
                self.p.press(SPIN, "Enter")

    def test_besinci_koltuk_ve_dort_esit_rakip(self):
        self.settings('[data-view="setup"]')
        self.p.select_option("#player-count-select", "5")
        expect(self.loc("#round-count")).to_have_value("15")
        self.p.fill("#setup-name-4", "DENİZ")
        self.p.click('[onclick="applyConfig()"]')
        self.fixture([100, 100, 100, 100, 0])
        self.js("activePlayer = 4; route()")
        self.spin(10, reload=True)
        self.check_scores(4, [25, 25, 25, 25, 300], [2000]*5)
        expect(self.loc(".active-player .player-name")).to_have_text("DENİZ")
        self.reload()
        self.p.dblclick('[onclick="passTurn()"]')
        self.check_scores(0, [25, 25, 25, 25, 300], [2000]*5)

    def test_tek_kisi(self):
        self.complete(1, 4)

    def test_iki_kisi(self):
        self.complete(2, 4)

    def test_uc_kisi_kolaydan_zora(self):
        self.complete(3, 8, "progressive")

    def test_dilimler(self):
        labels = [re.sub(r"\s", "", s) for s in self.loc(".wheel-label").all_text_contents()]
        self.assertEqual(labels, SECTORS, "SVG üzerindeki dilim sırası")
        self.assertEqual(self.js("wheelSegments.map(s=>s.value)"),
                         [int(s) if s.isdigit() else 300 if s == 'RAKİPTEN300' else 0 for s in SECTORS])
        for i, label in enumerate(SECTORS):
            with self.subTest(dilim=i, ad=label):
                probes = self.js("""i=>{
                    const r=Math.random, out=[];
                    try {
                        for(const x of [.001,.5,.999]) {Math.random=()=>(i+x)/24; out.push(drawSector())}
                    } finally {Math.random=r}
                    const angle=calculateFinalRotationDegrees(373.5,i,24);
                    return [...out,getSegmentIndexAtPointer(angle,24),(-angle%360+360)%360]
                }""", i)
                self.assertEqual(probes, [i,i,i,i,15*i+7.5])

    def test_harf_bonus_ipucu(self):
        self.fixture([0, 200, 300, 400], "Kapadokya")
        self.spin(20)
        self.p.keyboard.press("k")
        self.check_scores(0, [1500, 200, 300, 400])
        expect(self.loc(".compact-event")).to_contain_text("2 × 750 = +1.500")
        expect(self.loc(".compact-event .solve-bonus")).to_contain_text("1.650")
        expect(self.loc("#show-hint")).to_be_disabled()
        self.spin(3, reload=True)
        self.loc(".keyboard").get_by_role("button", name="A", exact=True).click()
        self.check_scores(0, [1300, 200, 300, 400])
        for visible in (True, False, True):
            self.p.press("#show-hint", "Enter")
            self.assertEqual(self.loc(".puzzle-hint").is_visible(), visible)
            self.assertEqual(self.js("hintUsers"), [0])
        self.reload()
        expect(self.loc(".puzzle-hint")).to_be_visible()
        expect(self.loc(".hint-balance b")).to_have_text(["0", "1", "1", "1"])
        self.answer("Kapadokya")
        expect(self.loc(".round-award")).to_contain_text("1.150 bonus (4/9 harf kapalı)")
        self.check_scores(0, [0]*4, [4450, 2000, 2000, 2000])
        self.reload()
        expect(self.loc(".round-award")).to_contain_text("2.450 puan")

    def test_ipucu_blok_ve_sunucu(self):
        self.fixture(answer="Kapadokya", letters="A", number=5)
        self.p.press("#show-hint", "Enter")
        self.settings("#restart-round")
        self.assertEqual(self.js("hintUsers"), [0])
        self.answer("Kapadokya")
        self.p.press(SPIN, "Enter")
        self.assertEqual(self.js("[roundNumber,hintUsers,hintVisible]"), [6, [], False])
        self.fixture(answer="Kapadokya", letters="KAPOD")
        self.p.click('[onclick="revealLetter()"]')
        expect(self.loc(".round-award")).to_contain_text("kazanan olmadan")
        self.check_scores(0, [0]*4)

    def test_ozel_dilimler_ve_f5(self):
        self.fixture()
        for index, seat in ((6,1), (4,2), (14,2), (12,2)):
            with self.subTest(dilim=SECTORS[index]):
                self.spin(index, reload=True)
                self.check_scores(seat, [600, 275 if index == 6 else 0, 800, 0])
        self.p.keyboard.press("a")
        self.assertEqual(self.js("guessed"), ["A"])
        self.check_scores(2, [600,0,800,0])

    def test_pas_ve_eski_iflas_kaydi(self):
        self.fixture()
        self.spin(16, reload=True)
        self.reload()
        self.check_scores(1, [600, 275, 800, 0])
        self.assertEqual(self.js("displayedSpinResult.segment.kind"), "pass")
        for pending in (True, False):
            with self.subTest(bekliyor=pending):
                self.fixture([600 if pending else 0, 275, 800, 0])
                self.js("""pending => {
                    const data = JSON.parse(sessionStorage.getItem(roundStorageKey))
                    Object.assign(data, {wheelVersion: 2, segmentIndex: 16, pending,
                        rotation: normalizeDegrees(calculateFinalRotationDegrees(0,16,24)),
                        activePlayer: pending ? 0 : 1, lastWheelLabel: 'İFLAS'})
                    sessionStorage.setItem(roundStorageKey, JSON.stringify(data))
                    localStorage.setItem(backupKey, JSON.stringify(data))
                }""", pending)
                for _ in range(2):
                    self.reload()
                    self.check_scores(1, [0, 275, 800, 0])
                    self.assertEqual(self.js("[displayedSpinResult.segment.kind, getSegmentIndexAtPointer(rotation,24)]"),
                                     ["bankrupt", 4])

    def test_rakipten_300(self):
        for before, after in [
            ([40,900,50,10], [340,600,50,10]), ([0,500,500,25], [300,350,350,25]),
            ([5,300,300,300], [305,200,200,200]), ([5,20,20,20], [65,0,0,0]), ([0]*4, [0]*4)
        ]:
            with self.subTest(once=before):
                self.fixture(before)
                self.spin(10, reload=True)
                self.check_scores(0, after)
                self.assertEqual(self.js("scores.reduce((n,s)=>n+s.round,0)"), sum(before))
                self.assertEqual(self.js("!!displayedSpinResult.needsRespin"), not any(before[1:]))
                self.reload()
                self.check_scores(0, after)

    def test_yanlis_tahmin(self):
        for points in (0, 100, 250, 600):
            with self.subTest(puan=points):
                self.fixture([points, 275, 800, 0])
                self.answer("Bambaşka bir cevap")
                self.check_scores(1, [max(0, points-250), 275, 800, 0])
                self.assertEqual(self.js("roundLogEvents.map(e=>e.type)"), ["solve_wrong"])

    def test_yazim_uyarisi(self):
        self.fixture()
        self.answer("laf artamizda")
        review = self.loc("#guess-review")
        expect(review).to_be_visible()
        expect(review).not_to_contain_text("Laf aramızda")
        self.p.keyboard.press("Escape")
        expect(self.loc(INPUT)).to_have_value("laf artamizda")
        self.check_scores(0, [600,275,800,0])
        self.answer(" LAF.. ARA-MIZDA! ")
        self.check_scores(0, [0]*4, [4600,2000,2000,2000])
        self.fixture()
        self.answer("laf aramizda")
        expect(review).to_be_visible()
        review.get_by_role("button", name="Yanlış say").dblclick()
        self.check_scores(1, [350,275,800,0])
        self.reload()
        self.check_scores(1, [350,275,800,0])
        self.fixture(answer="Jürgen Klopp")
        self.answer("JURGEN KLOPP")
        self.check_scores(0, [0]*4, [4600,2000,2000,2000])

    def test_tek_duzeltme_ve_gec_ipucu(self):
        self.fixture()
        self.answer("laf artamizda")
        self.p.click("#guess-review .primary")
        self.reload()
        self.answer("laf aramizda")
        self.check_scores(1, [350,275,800,0])
        self.fixture(answer="Kapadokya", letters="A")
        self.spin(3, reload=True)
        expect(self.loc("#show-hint")).to_be_enabled()
        # Zamanlayıcı görevi çalışamadan, sınırı aşmış olayı aynı işlemde gönder.
        self.js("""()=>{turnDeadline=performance.now()-1; document.querySelector('#show-hint').click()}""")
        self.assertEqual(self.js("[activePlayer,hintUsers,hintVisible,roundLogEvents.at(-1).type]"),
                         [1, [], False, "timeout"])

    def test_duzeltme_cift_tiklama_ve_skor_penceresi(self):
        p = self.p
        with p.expect_popup() as popup:
            self.settings("#score-window")
        obs = popup.value
        expect(obs.locator(".mini-score")).to_have_count(4, timeout=30000)
        expect(obs.locator(INPUT)).to_have_count(0)
        self.settings("#score-edit-open")
        p.select_option("#score-seat", "0")
        p.fill("#edit-round", "600")
        p.fill("#edit-total", "2000")
        p.click("#score-save")
        self.check_scores(0, [600,0,0,0], [2000,0,0,0])
        expect(obs.locator(".mini-score.on-turn strong")).to_have_text(["2.000", "600", "2.600"])
        p.dblclick('[onclick="passTurn()"]')
        self.check_scores(1, [600,0,0,0], [2000,0,0,0])
        self.reload()
        self.check_scores(1, [600,0,0,0], [2000,0,0,0])
        expect(obs.locator(".mini-score").nth(1)).to_have_class(re.compile("on-turn"))
        expect(obs.locator(".mini-score").first.locator("strong")).to_have_text(["2.000", "600", "2.600"])

    def test_geri_harf_sure_ve_pencere(self):
        self.fixture(answer="Kapadokya", letters="A")
        with self.p.expect_popup() as win:
            self.settings("#score-window")
        obs = win.value
        expect(obs.locator(".mini-score")).to_have_count(4)
        self.spin(20, reload=True)
        before = self.js("[activeSpinId,rotation,JSON.stringify(roundLogEvents),guessed,wrongLetters]")
        remaining = self.js("timeLeftMs()")
        self.p.keyboard.press("e")
        self.check_scores(1, [400,275,800,0])
        expect(obs.locator(".mini-score").first.locator("strong")).to_have_text(["2.000","400","2.400"])
        self.reload()
        self.p.click("nav [data-settings]")
        self.loc("#undo-move").dblclick()
        self.check_scores(0, [600,275,800,0])
        expect(obs.locator(".mini-score.on-turn strong")).to_have_text(["2.000","600","2.600"])
        self.assertEqual(self.js("[activeSpinId,rotation,JSON.stringify(roundLogEvents),guessed,wrongLetters]"), before)
        self.assertTrue(0 < self.js("timeLeftMs()") < remaining)
        expect(self.loc(SPIN)).to_be_disabled()
        self.reload()
        self.assertEqual(self.js("[awaitingLetter,currentSegment.value,activeSpinId]"), [True,750,before[0]])
        self.p.keyboard.press("k")
        self.check_scores(0, [2100,275,800,0])
        self.p.click("nav [data-settings]")
        expect(self.loc("#undo-move")).to_be_disabled()

    def test_geri_tahmin_tek_hak(self):
        for points in (0,100,250,600):
            with self.subTest(puan=points):
                self.fixture([points,275,800,0])
                self.answer("Bambaşka bir cevap")
                self.settings("#undo-move")
                self.check_scores(0, [points,275,800,0])
                self.reload()
                self.answer("İkinci yanlış")
                self.check_scores(1, [max(0,points-250),275,800,0])
                self.p.click("nav [data-settings]")
                expect(self.loc("#undo-move")).to_be_disabled()
                self.p.keyboard.press("Escape")

    def test_geri_pas_ve_puan_duzeltme(self):
        self.fixture()
        self.spin(12, reload=True)
        self.p.click('[onclick="passTurn()"]')
        self.settings("#undo-move")
        self.assertEqual(self.js("[activePlayer,awaitingLetter,currentSegment.kind]"), [0,True,"free"])
        self.p.keyboard.press("a")
        self.check_scores(0,[600,275,800,0])
        self.answer("Yanlış cevap")
        self.settings("#score-edit-open")
        self.p.select_option("#score-seat","0")
        self.p.fill("#edit-round","440")
        self.p.click("#score-save")
        self.check_scores(1,[440,275,800,0])
        self.p.click("nav [data-settings]")
        expect(self.loc("#undo-move")).to_be_disabled()

    def test_geri_sure_asimi_ve_dilimler(self):
        for action in ("guess('Z')","solve()","passTurn()"):
            with self.subTest(hamle=action):
                self.fixture()
                self.spin(20, reload=True)
                self.p.fill(INPUT,"Yanlış cevap")
                self.js("()=>{turnDeadline=performance.now()-1; "+action+"}")
                self.assertEqual(self.js("roundLogEvents.at(-1).type"), "timeout")
                self.check_scores(1,[600,275,800,0])
                self.p.click("nav [data-settings]")
                expect(self.loc("#undo-move")).to_be_disabled()
                self.p.keyboard.press("Escape")
        for index in (4,6,10,14):
            self.fixture()
            self.answer("Yanlış cevap")
            self.spin(index, reload=True)
            self.p.click("nav [data-settings]")
            expect(self.loc("#undo-move")).to_be_disabled()
            self.p.keyboard.press("Escape")

    def test_sekme_ve_kayit_kurtarma(self):
        self.fixture()
        self.answer("Yanlış cevap")
        other = self.p.context.new_page()
        other.goto(base+"test/"+query, wait_until="domcontentloaded")
        expect(other.locator("#controller-conflict")).to_be_visible()
        self.p.close()
        other.reload(wait_until="domcontentloaded")
        expect(other.locator(INPUT)).to_be_visible()
        self.assertEqual(other.evaluate("[activePlayer,scores[0].round,scores[0].total]"), [1,350,2000])

    def test_kurallar_kompakt_tam_ekran(self):
        p = self.p
        p.click("#rules-open")
        for text in ["30 saniyen", "200 tur puanı", "en fazla 250 tur puanı", "%30", "24 eşit",
                     "1 İflas", "2 Pas", "Rakipten 300", "150’şer", "100’er", "75’er", "1.500", "500"]:
            expect(self.loc("#rules")).to_contain_text(text)
        p.keyboard.press("Escape")
        p.press(INPUT, "Space")
        expect(self.loc(INPUT)).to_have_value(" ")
        self.assertFalse(self.js("isSpinning()"))
        self.settings("#layout-toggle")
        self.assertTrue(self.js("document.body.classList.contains('compact-stage')"))
        p.set_viewport_size({"width":1280, "height":720})
        p.click("nav [data-fullscreen]")
        p.wait_for_function("!!document.fullscreenElement")
        expect(self.loc(".keyboard button")).to_have_count(32)
        for selector in [SPIN, ".keyboard button", ".score-dock .player"]:
            self.assertTrue(self.loc(selector).evaluate_all("""nodes=>nodes.length>0 && nodes.every(n=>{
                const b=n.getBoundingClientRect();
                return b.width>0 && b.height>0 && b.left>=0 && b.top>=0 && b.right<=innerWidth+1 && b.bottom<=innerHeight+1
            })"""), f"Ekran dışında: {selector}")
        p.keyboard.press("Escape")
        p.wait_for_function("!document.fullscreenElement")
        self.reload()
        self.assertTrue(self.js("document.body.classList.contains('compact-stage')"))

    def test_ses_ve_sessiz_mod(self):
        p = self.p
        self.fixture()
        # Gerçek Web Audio çıkışından örnek al. Kaynakları taklit etme.
        self.js("""()=>{
            window.cues=[];
            const start=AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start=function(...args) {
                const result=start.apply(this,args);
                const c={key:activeCue.key, start:args[0], length:this.buffer.duration,
                         rate:this.buffer.sampleRate, frames:this.buffer.length, gain:activeCue.envelope.gain.value};
                cues.push(c);
                if(c.key==='miss'){
                    const a=this.context.createAnalyser(); a.fftSize=32768; masterGain.connect(a);
                    // Yoğun bir sekmede ended gecikebilir. İlk darbeyi de ölç.
                    const data=new Float32Array(a.fftSize);
                    c.peak=0;
                    const measure=()=>{
                        a.getFloatTimeDomainData(data);
                        for(const v of data) c.peak=Math.max(c.peak,Math.abs(v));
                    };
                    const scan=setInterval(measure,100);
                    this.addEventListener('ended',()=>{
                        clearInterval(scan);
                        measure();
                        c.end=this.context.currentTime;
                        masterGain.disconnect(a);
                    }, {once:true});
                }
                return result
            };
        }""")
        p.wait_for_function("Object.values(recordedEffects).every(c=>c.settled)", timeout=30000)
        self.assertEqual(self.js("Object.values(recordedEffects).filter(c=>c.buffer?.duration>2).length"), 2)
        grouped = self.loc("#sound-panel").count() == 1
        menu = "#sound-panel summary" if grouped else "#preview-effect"
        self.settings(menu)
        if grouped:
            defaults = {"ratchet", "stop", "thousand", "pass", "bankrupt", "hit", "miss", "win", "wrong",
                        "free", "steal", "again", "score", "reveal", "warning", "timeout"}
            self.assertEqual(set(self.js("Object.keys(soundSettings.enabled).filter(k=>soundSettings.enabled[k])")),
                             defaults, "Varsayılan oyun sesleri")
            expect(self.loc("[data-effect]")).to_have_count(16)
            # Seçilen on dört efekt. Kayıt gelmediğinde devreye giren eski sesi de yakala.
            for key, frames, db in (("hit",8160,8.133), ("miss",11520,-8.202),
                                    ("ratchet",240000,2.868), ("stop",8256,0), ("thousand",9792,5.06),
                                    ("win",31200,-5.693), ("wrong",37228,-3.793),
                                    ("free",9360,4.363), ("steal",14304,-1.211), ("again",10656,4.883),
                                    ("score",12096,.925), ("reveal",9792,-1.84),
                                    ("warning",4080,13.394), ("timeout",13440,-5.19)):
                p.click(f'[data-preview="{key}"]')
                cue = self.js("()=>{const c=cues.at(-1); return [c.key,c.rate,c.frames,c.gain]}")
                self.assertEqual(cue[:3], [key,48000,frames], f"{key} sesi veya süresi değişti")
                self.assertAlmostEqual(cue[3], 10**(db/20), places=5, msg=f"{key} ses düzeyi")
            p.uncheck('[data-effect="stop"]')
            p.click('[data-preview="stop"]')
            self.assertEqual(self.js("cues.at(-1).key"), "stop")
            expect(self.loc('[data-effect="stop"]')).not_to_be_checked()
            p.check('[data-effect="stop"]')
        for key in ("pass", "bankrupt"):
            if grouped:
                p.click(f'[data-preview="{key}"]')
            else:
                p.select_option("#preview-effect", key)
                p.click('[onclick="previewSound()"]')
            self.assertTrue(self.js("k=>activeCue?.source.buffer===recordedEffects[k].buffer", key), key)
        p.keyboard.press("Escape")
        self.js("cues.length=0")
        self.spin(8, reload=False)  # 600 de diğer sayılar gibi duruş sesini kullanır.
        p.keyboard.press("x")
        p.keyboard.press("Space")
        p.wait_for_selector(".spin-overlay[open]")
        p.wait_for_function("cues.some(c=>c.key==='miss' && c.end)")
        self.assertEqual(self.js("cues.filter(c=>c.key==='miss').length"), 1)
        cue = self.js("cues.find(c=>c.key==='miss')")
        if grouped:
            # Kısa vızıltı: .96 tepe, panel kazancı ve varsayılan ana ses.
            expected = .96 * 10**(-8.202/20) * .24 * .45
            self.assertAlmostEqual(cue["peak"], expected, delta=.004, msg="Kısa vızıltı çıkış seviyesi")
        else:
            self.assertGreater(cue["peak"], .001, "Yanlış harf sinyali zayıf")
        self.assertGreaterEqual(cue["end"]-cue["start"], cue["length"]-.01, "Yanlış harf sesi kesildi")
        self.assertTrue(self.js("cues.some(c=>c.key==='ratchet') && cues.some(c=>c.key==='stop')"))
        p.click(".spin-overlay [data-sfx-toggle]")
        self.reload()
        expect(self.loc("nav [data-sfx-toggle]")).to_have_attribute("aria-pressed", "true")
        if grouped:
            self.settings(menu)
            expect(self.loc('[data-effect="stop"]')).to_be_checked()
            p.click('[data-preview="miss"]')
        else:
            self.settings('[onclick="previewSound()"]')
        expect(self.loc("#preview-message")).to_contain_text("Ses kapalı")
        self.assertEqual(self.js("masterVolume()"), 0)


class Stats(Game):
    def test_cekilis_ve_ardisik_ciftler(self):
        # Bağımsız çiftler: (1,2), (3,4)... Tarayıcının gerçek Math.random işleviyle.
        counts, pairs = self.js("""()=>{
            const bins=Array(24).fill(0), pairs=Array(576).fill(0);
            for(let i=0;i<60000;i++) {
                const a=drawSector(), b=drawSector();
                bins[a]++; bins[b]++; pairs[a*24+b]++;
            }
            return [bins,pairs]
        }""")
        kinds = self.js("wheelSegments.map(s=>s.kind)")
        for kind, slots in (("pass", 2), ("bankrupt", 1)):
            self.assertEqual(kinds.count(kind), slots)
            hits = sum(n for n, k in zip(counts, kinds) if k == kind)
            print(f"{kind} {hits}/120000 (%{hits/1200:.3f}), beklenen {slots}/24")
        for data, n, limit in [(counts,120000,72), (pairs,60000,780)]:
            self.assertEqual(sum(data), n)
            expected = n/len(data)
            chi = sum((v-expected)**2/expected for v in data)
            print(f"{n} örnek, {len(data)} grup, min–maks {min(data)}–{max(data)}, χ²={chi:.2f}")
            self.assertLess(chi, limit, "Dağılım olağandışı. Bağımsız bir koşuyla tekrar ölçün.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published", metavar="COMMIT", help="Yayımdaki test sürümünün kısa SHA değeri")
    parser.add_argument("--stats", action="store_true", help="Yalnız istatistik taraması")
    args = parser.parse_args()
    if args.published and not re.fullmatch("[a-f0-9]{7,40}", args.published):
        parser.error("Örnek: --published 0fc5687")
    base, query = SITE, "?v=" + (args.published or "")
    if not args.published:
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticFiles, directory=str(DOCS)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base, query = f"http://127.0.0.1:{server.server_port}/", ""
    proxy = os.getenv("HTTPS_PROXY") if args.published else None
    try:
        with sync_playwright() as pw, pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM"), ignore_default_args=["--mute-audio"],
            proxy={"server": proxy} if proxy else None,
        ) as browser:
            print("Chromium", browser.version, base + "test/" + query, flush=True)
            suites = [Stats] if args.stats else [HostSelection, Smoke] + ([LiveReadOnly] if args.published else [])
            suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in suites)
            result = unittest.TextTestRunner(verbosity=2).run(suite)
            raise SystemExit(0 if result.wasSuccessful() else 1)
    finally:
        if not args.published:
            server.shutdown()
            server.server_close()
