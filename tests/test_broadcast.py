"""Isolated browser regression tests for the static GitHub Pages output."""
import json
import os
import shutil
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CUSTOM = "demodefelek.customPuzzles.v1"
MANAGED = "demodefelek.puzzleList.v1"
POOL = "demodefelek.customPuzzleSettings.v1"


class StaticFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Broadcast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(StaticFiles, directory=str(ROOT / "docs"))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(
            executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium")
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 1920, "height": 1080})
        self.addCleanup(self.page.context.close)
        self.page.set_default_timeout(3500)
        self.errors, self.dialogs = [], []
        self.accept = True
        self.page.on("dialog", self.dialog)
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append(m.text)
                     if m.type in ("warning", "error") else None)
        self.page.on("response", lambda r: self.errors.append(r.url) if r.status >= 400 else None)
        self.page.on("requestfailed", lambda r: self.errors.append(r.url))
        # No third-party traffic, including font downloads, during the test suite.
        self.page.route("https://**/*", lambda r: r.fulfill(content_type="text/css", body=""))
        self.page.goto(self.base)
        self.loc = self.page.locator

    def tearDown(self):
        self.assertFalse(self.errors)

    def dialog(self, dialog):
        self.dialogs.append(dialog.message)
        dialog.accept() if self.accept else dialog.dismiss()

    def click(self, name):
        self.page.get_by_role("button", name=name, exact=True).first.click()

    def setup_view(self):
        self.loc('nav [data-view="setup"]').click()
        expect(self.loc("#custom-answer")).to_be_visible()

    def saved(self, key=CUSTOM):
        return self.page.evaluate("key => JSON.parse(localStorage.getItem(key))", key)

    def add(self, answer):
        self.loc("#custom-answer").fill(answer)
        self.click("Soru Ekle")

    def custom_game(self, answer, count=2):
        self.setup_view()
        self.loc("#player-count-select").select_option(str(count))
        self.add(answer)
        self.loc("#include-built-in").uncheck()
        self.click("Havuz Ayarlarını Kaydet")
        self.click("Oyunu Aç")
        expect(self.loc(".player")).to_have_count(count)

    def upload(self, text):
        self.loc("#custom-csv-file").set_input_files({
            "name": "sorular.csv", "mimeType": "text/csv", "buffer": text.encode()
        })
        self.click("CSV Yükle")

    def solve(self, answer, enter=True):
        self.loc("#solve-input").fill(answer)
        if enter:
            self.loc("#solve-input").press("Enter")
        else:
            self.click("Tahmin Et")

    def spin(self, index, actual=False):
        # Control the selected sector only. Use the real button, CSS event and scoring.
        self.page.evaluate("""index => {
            const random = Math.random
            Math.random = () => { Math.random = random; return (index + 0.5) / 24 }
        }""", index)
        self.click("Çarkı Çevir")
        expect(self.loc("#solve-input")).to_be_disabled()
        expect(self.loc(".wheel-spin-action")).to_be_disabled()
        if not actual:
            self.loc(".wheel-face").evaluate("face => face.getAnimations()[0].finish()")
        expect(self.loc(".wheel.is-spinning")).to_have_count(0, timeout=13000)

    def test_host_double_clicks_and_next_puzzle_to_spin(self):
        def double(name):
            self.page.get_by_role("button", name=name, exact=True).dblclick(delay=50)

        double("Pas")
        self.assertEqual(self.page.evaluate("activePlayer"), 1)
        self.page.wait_for_timeout(350)
        double("Yeni Bulmaca")
        self.assertEqual(self.page.evaluate("[puzzleHistory.length, activePlayer]"), [1, 1])
        self.page.wait_for_timeout(350)
        double("Harf Aç")
        self.assertEqual(self.page.evaluate("guessed.length"), 1)
        self.solve(self.page.evaluate("currentPuzzle().answer"))
        self.page.wait_for_timeout(350)
        double("Yeni Bulmaca")
        self.assertEqual(self.page.evaluate("[roundNumber, activePlayer, activeSpinId]"), [2, 2, 0])
        self.assertEqual(self.page.evaluate("scores[1].total"), 500)
        self.page.reload()
        self.assertEqual(self.page.evaluate("[roundNumber, activePlayer, scores[1].total]"), [2, 2, 500])

    def test_turn_click_guard_is_shared_and_keyboard_remains_available(self):
        self.page.evaluate("""() => {
            for (const action of ['passTurn', 'revealLetter', 'nextPuzzle', 'spin']) {
                const button = document.querySelector('button[onclick="' + action + '()"]')
                button.dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true, detail:1}))
            }
        }""")
        self.assertEqual(self.page.evaluate(
            "[activePlayer, guessed.length, puzzleHistory.length, activeSpinId]"), [1, 0, 0, 0])
        self.page.get_by_role("button", name="Pas", exact=True).press("Enter")
        self.assertEqual(self.page.evaluate("activePlayer"), 2)
        self.page.wait_for_timeout(350)
        self.click("Pas")
        self.assertEqual(self.page.evaluate("activePlayer"), 3)

    def test_published_files_match(self):
        for name in ("index.html", "styles.css", "iflas-1.mp3", "pas_vUpGBiB.mp3"):
            self.assertEqual((ROOT / "static-demo" / name).read_bytes(), (ROOT / "docs" / name).read_bytes())
        expect(self.loc(".player")).to_have_count(4)
        expect(self.loc(".tile.revealed")).to_have_count(0)

    def test_managed_drafts_add_invalid_save_edit_delete_and_reset(self):
        self.setup_view()
        fields = self.loc("[data-puzzle-answer]")
        count = fields.count()
        fields.first.fill("İş  çok,\nyol kısa!")
        self.click("Yeni Cevap Ekle")
        expect(fields.last).to_be_focused()
        self.click("Cevapları Kaydet")
        self.assertIsNone(self.saved(MANAGED))
        expect(fields.first).to_have_value("İş çok, yol kısa!")
        fields.last.fill("İŞ ÇOK YOL KISA")
        self.click("Cevapları Kaydet")
        self.assertIsNone(self.saved(MANAGED))
        fields.last.fill("ş" * 71)
        self.click("Cevapları Kaydet")
        expect(fields.last).to_have_value("ş" * 71)
        fields.last.fill("Deneme sözü")
        self.loc("[data-puzzle-verified]").nth(2).uncheck()
        self.click("Cevapları Kaydet")
        self.assertFalse(self.saved(MANAGED)["puzzles"][2]["verified"])
        self.page.reload()
        expect(fields.last).to_have_value("Deneme sözü")
        fields.first.fill("Başka taslak")
        self.loc(".delete-button").last.click()
        expect(fields).to_have_count(count)
        expect(fields.first).to_have_value("Başka taslak")
        self.assertEqual(self.saved(MANAGED)["puzzles"][0]["answer"], "İş çok, yol kısa!")
        self.click("Son kaydı geri al")
        expect(fields).to_have_count(count + 1)
        self.loc(".delete-button").first.click()
        self.page.reload()
        expect(self.loc("[data-puzzle-enabled]").first).not_to_be_checked()
        self.click("Varsayılan Cevaplara Dön")
        self.assertIsNone(self.saved(MANAGED))
        expect(fields).to_have_count(count)

    def test_manual_validation_edit_toggle_reload_delete_and_undo(self):
        self.setup_view()
        for text in ["  ", "??!", "ı", "ç" * 71]:
            self.add(text)
            self.assertIsNone(self.saved())
            expect(self.loc("#custom-answer")).to_have_value(text)
        self.add("  ışık  için, gölge! ")
        self.add("IŞIK İÇİN GÖLGE")
        self.assertEqual(len(self.saved()), 1)
        self.page.reload()
        field = self.loc("[id^=edit-answer]")
        expect(field).to_have_value("ışık için, gölge!")
        field.fill("Ü" * 71)
        self.click("Kaydet")
        expect(field).to_have_value("Ü" * 71)
        self.assertEqual(self.saved()[0]["answer"], "ışık için, gölge!")
        field.fill("Söz gümüş, sükût altın!")
        self.loc("[id^=edit-enabled]").uncheck()
        self.click("Kaydet")
        self.page.reload()
        expect(field).to_have_value("Söz gümüş, sükût altın!")
        self.assertFalse(self.saved()[0]["enabled"])
        self.accept = False
        self.loc(".round-log-item").get_by_text("Sil").click()
        expect(field).to_have_count(1)
        self.accept = True
        self.loc(".round-log-item").get_by_text("Sil").click()
        self.assertEqual(self.saved(), [])
        self.click("Son kaydı geri al")
        self.page.reload()
        expect(field).to_have_count(1)

    def test_csv_turkish_headers_quotes_duplicates_limits_and_export(self):
        self.setup_view()
        self.add("Eski soru")
        self.upload('\ufeffCevap,Kategori,Başlık,Konuşmacı,Zorluk\r\n'
                    '"İş, güç!",Atasözü,"Çift ""tırnak""",Özgür,hard\r\n'
                    'iş güç\n!\n' + 'ş' * 71)
        expect(self.loc("body")).to_contain_text("1 soru yüklendi. 1 tekrar atlandı. 1 geçersiz satır")
        self.assertIn("mevcut özel soru havuzunu", self.dialogs[0])
        self.page.reload()
        data = self.saved()
        self.assertEqual(len(data), 1)
        self.assertEqual([data[0][k] for k in ["answer", "speaker", "sourceTitle", "difficulty"]],
                         ["İş, güç!", "Özgür", 'Çift "tırnak"', "hard"])
        with self.page.expect_download() as download:
            self.click("Özel Soruları Dışa Aktar")
        self.assertEqual(json.loads(download.value.path().read_text()), data)

    def test_csv_bad_or_cancelled_does_not_wipe_previous_pool(self):
        self.setup_view()
        self.add("Önceki soru")
        before = self.saved()
        for data, expected in [("cevap\n!!!", "Geçerli soru bulunamadı"),
                               ("title\nörnek", "cevap kolonu bulunamadı"),
                               ('answer\n"eksik', "eklenecek satır bulunamadı")]:
            self.upload(data)
            expect(self.loc("body")).to_contain_text(expected)
            self.assertEqual(self.saved(), before)
        self.assertFalse(self.dialogs)
        self.accept = False
        self.upload("answer\nNew question")
        expect(self.loc("body")).to_contain_text("iptal edildi")
        self.assertEqual(self.saved(), before)
        self.accept = True
        self.upload("answer,category\nNew question,Test")
        expect(self.loc("body")).to_contain_text("1 soru yüklendi")
        self.click("Son kaydı geri al")
        self.assertEqual(self.saved(), before)

    def test_quota_error_keeps_draft_and_memory(self):
        self.setup_view()
        self.add("İlk kayıt")
        self.page.evaluate("""() => { Storage.prototype.setItem = () => {
            throw new DOMException("full", "QuotaExceededError")
        }}""")
        self.add("İkinci kayıt")
        self.assertIn("Kaydedilemedi", self.dialogs[-1])
        expect(self.loc("#custom-answer")).to_have_value("İkinci kayıt")
        self.assertEqual(self.page.evaluate("customPuzzles.length"), 1)
        self.assertEqual(len(self.saved()), 1)

    def test_corrupt_record_is_not_overwritten(self):
        self.page.evaluate("key => localStorage.setItem(key, '{')", CUSTOM)
        self.page.reload()
        self.setup_view()
        expect(self.loc('[role=alert]')).to_be_visible()
        self.add("Yeni kayıt")
        self.assertIn("okunamadı", self.dialogs[-1])
        self.assertEqual(self.page.evaluate("k => localStorage.getItem(k)", CUSTOM), "{")

    def test_concurrent_tab_conflict_keeps_newer_data(self):
        self.setup_view()
        latest = [{"answer": "Farklı sekme"}]
        self.page.evaluate("([key,val]) => localStorage.setItem(key, JSON.stringify(val))", [CUSTOM, latest])
        self.add("Taslak söz")
        self.assertIn("başka bir sekmede", self.dialogs[-1])
        self.assertEqual(self.saved(), latest)

    def test_empty_pool_and_recovery(self):
        self.setup_view()
        self.loc("#include-custom").uncheck()
        self.loc("#include-built-in").uncheck()
        self.click("Havuz Ayarlarını Kaydet")
        self.assertIsNone(self.saved(POOL))
        self.loc("#include-custom").check()
        self.click("Havuz Ayarlarını Kaydet")
        self.click("Oyunu Aç")
        expect(self.loc("body")).to_contain_text("Oynanabilir soru bulunamadı")
        self.click("Kurulum")
        self.add("Yeni soru")
        self.click("Oyunu Aç")
        expect(self.loc(".tile")).to_have_count(8)

    def test_answer_enter_nfc_turkish_case_punctuation_and_round_lock(self):
        self.custom_game("Işık, I\u0307ğde! ÇÖŞÜ âîû")
        for value in ["   ", " !?... "]:
            self.solve(value)
            self.solve(value, enter=False)
        expect(self.loc(".turn-box strong")).to_have_text("BERKE")
        self.solve("ışık  iğde  çöşü  aiu")
        expect(self.loc(".score-value").first).to_have_text("500")
        expect(self.loc(".tile.hidden")).to_have_count(0)
        expect(self.loc("#solve-input")).to_be_disabled()
        expect(self.page.get_by_role("button", name="Harf Aç")).to_be_disabled()
        self.loc(".wheel-spin-action").click()
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".score-value").first).to_have_text("500")
        expect(self.loc(".tile.revealed")).to_have_count(0)

    def test_host_reveal_all_letters_and_no_double_bonus(self):
        self.custom_game("İi, Iı!")
        self.click("Harf Aç")
        expect(self.loc(".tile.revealed")).to_have_count(2)
        self.click("Harf Aç")
        expect(self.loc(".tile.revealed")).to_have_count(4)
        expect(self.loc(".punctuation")).to_have_count(2)
        expect(self.loc(".score-value").first).to_have_text("500")
        expect(self.loc(".round-flow-item.is-win")).to_have_count(1)

    def test_wrong_solve_pass_log_and_clear_cancel(self):
        self.custom_game("Işık")
        self.solve("işik", enter=False)
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".round-score").first).to_have_text("0")
        self.click("Pas")
        expect(self.loc(".round-flow-list")).to_contain_text("pas geçti. Sıra BERKE")
        self.accept = False
        self.click("Temizle")
        expect(self.loc(".round-flow-item.is-bad")).to_have_count(1)
        self.accept = True
        self.click("Temizle")
        expect(self.loc(".round-flow-list")).to_contain_text("Tur henüz başlamadı")

    def test_real_wheel_animation_and_audio_then_solve(self):
        self.custom_game("Kek, kek!")
        self.spin(0, actual=True)
        self.assertEqual(self.page.evaluate("audioContext?.state"), "running")
        expect(self.loc(".wheel b")).to_have_text("100")
        self.click("K")
        expect(self.loc(".round-score").first).to_have_text("400")
        expect(self.loc(".tile.revealed")).to_have_count(4)
        self.solve("KEKKEK", enter=False)
        expect(self.loc(".score-value").first).to_have_text("900")
        expect(self.loc(".round-score").first).to_have_text("0")

    def test_double_vowel_and_penalty(self):
        self.custom_game("Kırık dal")
        self.spin(8)
        self.click("I")
        expect(self.loc(".event")).to_contain_text("Yetersiz")
        self.click("K")
        expect(self.loc(".round-score").first).to_have_text("1.200")
        expect(self.loc(".round-flow-list")).to_contain_text("300 x 2 x 2")
        self.spin(0)
        self.click("I")
        expect(self.loc(".round-score").first).to_have_text("1.000")
        self.solve("Yanlış")
        expect(self.loc(".round-score").first).to_have_text("750")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")

    def test_pass_transfer_bankrupt_free_and_respin(self):
        self.custom_game("Kırık dal")
        self.spin(2)
        self.click("K")
        self.spin(6)
        self.spin(10)
        expect(self.loc(".round-score").first).to_have_text("150")
        expect(self.loc(".round-score").nth(1)).to_have_text("250")
        self.spin(4)
        expect(self.loc(".round-score").nth(1)).to_have_text("0")
        self.spin(14)
        expect(self.loc(".turn-box strong")).to_have_text("BERKE")
        self.spin(12)
        self.click("Ü")
        expect(self.loc(".round-flow-list")).to_contain_text('ücretsiz "Ü"')
        expect(self.loc(".round-score").first).to_have_text("150")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")

    def test_pause_timer_in_setup_and_fallback_when_animation_missing(self):
        self.page.clock.install()
        self.page.add_style_tag(content=".wheel-face { animation: none !important }")
        self.click("Çarkı Çevir")
        # The modal now intercepts pointer clicks. Test browser hash navigation as well.
        self.page.evaluate("location.hash = '#setup'")
        self.page.wait_for_function("location.hash === '#game'")
        expect(self.loc(".wheel.is-spinning")).to_have_count(1)
        self.page.clock.run_for(13000)
        expect(self.loc(".wheel.is-spinning")).to_have_count(0)
        # Start a fresh game for the deterministic timer test.
        self.page.reload()
        self.setup_view()
        self.click("Oyunu Aç")
        self.spin(1)
        self.page.clock.run_for(3000)
        before = self.loc(".timer").first.inner_text()
        self.setup_view()
        self.loc("#custom-answer").fill("Taslağım")
        self.page.clock.run_for(35000)
        expect(self.loc("#custom-answer")).to_have_value("Taslağım")
        self.page.get_by_role("link", name="Oyun").click()
        expect(self.loc(".timer").first).to_have_text(before)
        self.page.clock.run_for(31000)
        expect(self.loc(".round-flow-list")).to_contain_text("süre doldu")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")

    def test_name_edit_refresh_and_score_reset_boundary(self):
        self.custom_game("Tek oyuncu", count=1)
        self.loc(".player-name").click()
        field = self.loc("#player-name-input-0")
        field.fill(" ")
        field.press("Enter")
        expect(self.loc(".name-error")).to_be_visible()
        field.fill("Şule <TV>")
        field.press("Enter")
        expect(self.loc(".turn-box strong")).to_have_text("Şule <TV>")
        self.solve("tek oyuncu")
        self.setup_view()
        self.accept = False
        self.click("Oyunu Aç")
        self.page.get_by_role("link", name="Oyun").click()
        expect(self.loc(".score-value").first).to_have_text("500")
        self.page.reload()
        expect(self.loc(".turn-box strong")).to_have_text("Şule <TV>")
        expect(self.loc(".score-value").first).to_have_text("500")
        expect(self.loc(".player")).to_have_count(1)
        expect(self.loc(".tile")).to_have_count(9)
        self.assertFalse(self.saved(POOL)["includeBuiltInPuzzles"])

    def test_mobile_setup_board_long_word_and_obs_with_log(self):
        for width in (320, 390, 768):
            self.page.set_viewport_size({"width": width, "height": 840})
            self.setup_view()
            self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), width)
            self.page.get_by_role("link", name="Oyun").click()
        self.custom_game("Ğ" * 70, count=4)
        self.click("Harf Aç")
        expect(self.loc(".tile.revealed")).to_have_count(70)
        for width, height in [(320, 700), (390, 844), (768, 1024), (1366, 768), (1920, 1080)]:
            self.page.set_viewport_size({"width": width, "height": height})
            self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), width)
            self.assertTrue(self.loc(".board").evaluate("e => e.scrollWidth <= e.clientWidth"))
            if width == 1920:
                self.assertLessEqual(self.loc(".score-dock").evaluate("e => e.getBoundingClientRect().bottom"), height)

    def test_mobile_edit_real_typing_and_reload(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.setup_view()
        self.click("Yeni Cevap Ekle")
        answer = self.loc("[data-puzzle-answer]").last
        expect(answer).to_be_focused()
        self.assertTrue(answer.evaluate("e => e.getBoundingClientRect().right <= innerWidth"))
        answer.press_sequentially("İğne,  ışık ve çığ!")
        self.click("Cevapları Kaydet")
        self.page.reload()
        expect(answer).to_have_value("İğne, ışık ve çığ!")
        self.assertEqual(self.saved(MANAGED)["version"], 1)

    def test_editing_pool_does_not_change_answer_mid_round(self):
        self.custom_game("Yaş ağaç", count=3)
        self.click("Harf Aç")
        self.setup_view()
        self.loc('[id^="edit-answer"]').fill("Başka bir söz")
        self.click("Kaydet")
        self.page.get_by_role("link", name="Oyun").click()
        self.solve("YAŞ AĞAÇ")
        expect(self.loc(".score-value").first).to_have_text("500")
        self.loc(".wheel-spin-action").click()
        self.solve("başka bir söz")
        expect(self.loc(".score-value").nth(1)).to_have_text("500")

    def test_bank_survives_bankrupt_and_single_player_steal(self):
        self.custom_game("Sağlık", count=1)
        self.solve("sağlık")
        self.loc(".wheel-spin-action").click()
        self.spin(10)
        expect(self.loc(".status-line")).to_have_text("Tekrar çevir.")
        self.spin(0)
        self.click("Ğ")
        expect(self.loc(".score-value")).to_have_text("600")
        self.spin(4)
        expect(self.loc(".round-score")).to_have_text("0")
        expect(self.loc(".score-value")).to_have_text("500")

    def test_fullscreen_button_preserves_timer_score_sound_and_spin(self):
        self.custom_game("Kek ve çay")
        self.spin(2)
        self.click("K")
        self.spin(0)
        self.page.wait_for_function("timerRemaining < 30")
        self.page.evaluate("() => { window.previousClock = turnTimer; window.previousAudio = audioContext }")
        self.click("Ayarlar")
        self.click("Tam ekran")
        leave = self.page.get_by_role("button", name="Tam ekrandan çık", exact=True)
        expect(self.loc("#host-controls")).to_be_hidden()
        self.assertTrue(self.page.evaluate("""!!document.fullscreenElement && awaitingLetter &&
            previousClock===turnTimer && previousAudio===audioContext && audioContext.state==='running'"""))
        expect(self.loc(".score-value").first).to_have_text("400")
        self.page.keyboard.press("Escape")
        self.page.wait_for_function("!document.fullscreenElement")
        expect(self.loc("nav [data-fullscreen]")).to_have_attribute('aria-label','Tam ekran')
        self.assertTrue(self.page.evaluate("previousClock===turnTimer"))
        self.click("E")
        expect(self.loc(".score-value").first).to_have_text("200")
        self.click("Ayarlar")
        self.click("Tam ekran")
        expect(self.loc("#host-controls")).to_be_hidden()
        self.click("Çarkı Çevir")
        expect(self.loc(".spin-overlay")).to_be_visible()
        expect(self.loc(".spin-overlay [data-fullscreen]")).to_have_count(0)
        self.assertTrue(self.page.evaluate("!!document.fullscreenElement"))
        self.loc(".wheel-face").evaluate("face => face.getAnimations()[0].finish()")
        expect(self.loc(".spin-overlay")).to_have_count(0)
        self.click("Ayarlar")
        leave.click()
        self.page.wait_for_function("!document.fullscreenElement")
        self.assertEqual(self.page.evaluate("activeSpinId"),3)

    def test_touch_tablet_fullscreen_both_orientations(self):
        tablet = self.browser.new_page(viewport={"width":1280,"height":800},has_touch=True,is_mobile=True)
        self.addCleanup(tablet.context.close)
        tablet.on("pageerror",lambda e:self.errors.append(str(e)))
        if self.base.startswith("http://127.0.0.1"):
            tablet.route("https://**/*",lambda r:r.fulfill(content_type="text/css",body=""))
        tablet.goto(self.base)
        enter = tablet.get_by_role("button",name="Tam ekran",exact=True)
        leave = tablet.get_by_role("button",name="Tam ekrandan çık",exact=True)
        gear = tablet.locator("nav [data-settings]")
        expect(enter).to_be_hidden()
        gear.tap()
        expect(enter).to_be_visible()
        enter.tap()
        expect(tablet.locator("#host-controls")).to_be_hidden()
        gear.tap()
        expect(leave).to_be_visible()
        for width,height in [(1280,800), (800,1280), (1024,768), (768,1024), (360,780), (390,844)]:
            tablet.set_viewport_size({"width":width,"height":height})
            self.assertTrue(tablet.evaluate("""() => {
                const btn=document.querySelector('[data-fullscreen]').getBoundingClientRect()
                return !!document.fullscreenElement && btn.x>=0 && btn.right<=innerWidth &&
                    btn.height>=40 && document.documentElement.scrollWidth===innerWidth &&
                    document.querySelector('nav').scrollWidth<=innerWidth
            }"""),width)
            if width >= 768:
                self.assertLessEqual(tablet.locator(".score-dock").evaluate(
                    "el => el.getBoundingClientRect().bottom"), height)
        leave.tap()
        expect(tablet.locator("#host-controls")).to_be_hidden()
        gear.tap()
        expect(enter).to_be_visible()
        tablet.locator(".board").tap()
        expect(enter).to_be_hidden()
        self.assertFalse(tablet.evaluate("!!document.fullscreenElement"))

    def test_fullscreen_unavailable_and_denied_do_not_reset(self):
        self.click("Harf Aç")
        self.page.evaluate("""() => {
            Object.defineProperty(document,'fullscreenEnabled',{value:false,configurable:true})
        }""")
        self.click("Ayarlar")
        self.click("Tam ekran")
        expect(self.loc("#fullscreen-status")).to_contain_text("desteklenmiyor")
        self.page.evaluate("""() => {
            delete document.fullscreenEnabled
            document.documentElement.requestFullscreen = () => Promise.reject(new Error("blocked"))
        }""")
        self.click("Tam ekran")
        expect(self.loc("#fullscreen-status")).to_contain_text("Tam ekran açılamadı")
        self.assertTrue(self.page.evaluate("guessed.length===1 && !document.fullscreenElement"))

    def test_fullscreen_and_all_default_puzzles_fit_obs(self):
        self.page.evaluate("() => document.documentElement.requestFullscreen()")
        self.assertTrue(self.page.evaluate("!!document.fullscreenElement"))
        self.assertEqual(self.page.evaluate("""() => {
            const pool = currentPuzzlePool()
            const bad = []
            pool.forEach((puzzle, index) => {
                activeRoundPuzzle = puzzle
                puzzleIndex = index
                renderGame()
                const board = document.querySelector('.board')
                if (board.scrollWidth > board.clientWidth ||
                    document.querySelector('.score-dock').getBoundingClientRect().bottom > innerHeight)
                    bad.push(puzzle.answer)
            })
            return [pool.length, bad]
        }"""), [150, []])
        self.page.evaluate("() => document.exitFullscreen()")

    def test_overlay_decelerates_lands_once_and_keeps_result(self):
        self.page.evaluate("""() => {
            const rand = Math.random
            Math.random = () => { Math.random = rand; return 9.1 / 24 }
        }""")
        self.loc(".wheel-spin-action").press("Enter")
        overlay = self.loc(".spin-overlay")
        expect(overlay).to_be_visible()
        wheel = self.loc(".spin-overlay .wheel")
        wheel.evaluate("e => Promise.all(e.getAnimations().map(a => a.finished))")
        self.assertGreaterEqual(wheel.bounding_box()["width"], 960)
        self.page.evaluate("() => { spin(); spin() }")
        self.assertEqual(self.page.evaluate("activeSpinId"), 1)
        angles = self.loc(".wheel-face").evaluate("""face => {
            const spin = face.getAnimations()[0]
            spin.pause()
            const ms = spin.effect.getTiming().duration
            return Array.from({length: 101}, (_, i) => {
                spin.currentTime = i * ms / 100
                const m = new DOMMatrix(getComputedStyle(face).transform)
                return Math.atan2(m.b, m.a) * 180 / Math.PI
            })
        }""")
        steps = [(b - a + 180) % 360 - 180 for a, b in zip(angles, angles[1:])]
        self.assertTrue(all(-0.01 <= b <= a + 0.02 for a, b in zip(steps, steps[1:])))
        self.assertLess(steps[-1], 0.05)
        self.assertAlmostEqual(angles[-1] % 360, 217.5, places=2)
        self.loc(".wheel-face").evaluate("e => e.getAnimations()[0].finish()")
        expect(overlay).to_contain_text("400 puan")
        expect(self.loc("#solve-input")).to_be_disabled()
        self.page.evaluate("() => { completeSpin(activeSpinId); spin() }")
        expect(overlay).to_have_count(0)
        expect(self.loc(".wheel-status-note")).to_have_text("Son çark: 400 puan")
        self.assertEqual(self.page.evaluate("roundLogEvents.filter(e => e.type === 'spin').length"), 1)
        self.click("Pas")
        expect(self.loc(".wheel-status-note")).to_have_text("Son çark: 400 puan")
        self.spin(6)
        expect(self.loc(".wheel-status-note")).to_have_text("Son çark: PAS")
        self.click("Yeni Bulmaca")
        expect(self.loc(".wheel-status-note")).not_to_contain_text("PAS")

    def test_touch_overlay_mobile_bounds_and_keyboard_lock(self):
        phone = self.browser.new_page(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True)
        self.addCleanup(phone.context.close)
        phone.on("pageerror", lambda e: self.errors.append(str(e)))
        phone.route("https://**/*", lambda r: r.fulfill(content_type="text/css", body=""))
        phone.goto(self.base)
        phone.locator(".wheel-spin-action").tap()
        overlay = phone.locator(".spin-overlay")
        expect(overlay).to_be_visible()
        phone.keyboard.press("Escape")
        phone.keyboard.press("Space")
        expect(overlay).to_be_visible()
        phone.locator(".spin-overlay .wheel").evaluate("e => Promise.all(e.getAnimations().map(a => a.finished))")
        rect = phone.locator(".spin-overlay .wheel").bounding_box()
        self.assertTrue(300 <= rect["width"] <= 360)
        self.assertTrue(0 <= rect["x"] <= 360 - rect["width"])
        self.assertEqual(phone.evaluate("document.documentElement.scrollWidth"), 360)
        phone.locator(".wheel-face").evaluate("face => face.getAnimations()[0].finish()")
        expect(overlay).to_have_count(0)
        self.assertEqual(phone.evaluate("activeSpinId"), 1)
        expect(phone.locator(".wheel-status-note")).to_contain_text("Son çark:")

    def test_sfx_volume_unlock_mute_during_spin_and_persistence(self):
        self.assertTrue(self.page.evaluate("audioContext === null"))
        slider = self.loc("nav [data-sfx-volume]")
        self.click("Ayarlar")
        slider.fill("35")
        slider.dispatch_event("change")
        self.page.get_by_role("button", name="Sesi kapat").click()
        self.page.reload()
        expect(slider).to_have_value("35")
        self.click("Çarkı Çevir")
        self.assertTrue(self.page.evaluate("audioContext === null"))
        self.loc(".spin-overlay [data-settings]").click()
        self.loc(".spin-overlay [data-sfx-toggle]").click()
        self.page.wait_for_function("audioContext?.state === 'running' && masterGain.gain.value > 0.07")
        self.loc(".spin-overlay [data-sfx-toggle]").click()
        self.page.wait_for_function("masterGain.gain.value < 0.0001")
        self.loc(".wheel-face").evaluate("face => face.getAnimations()[0].finish()")
        expect(self.loc(".spin-overlay")).to_have_count(0)
        self.assertLess(self.page.evaluate("masterGain.gain.value"), 0.0001)
        self.click("Ayarlar")
        self.click("Sesi aç")
        self.page.wait_for_function("masterGain.gain.value > 0.07")
        self.page.reload()
        expect(slider).to_have_value("35")
        self.click("Ayarlar")
        expect(self.page.get_by_role("button", name="Sesi kapat")).to_be_visible()

    def test_sfx_spam_and_master_headroom(self):
        self.click("Harf Aç")
        self.page.wait_for_function("audioContext?.state === 'running'")
        self.page.wait_for_timeout(300)
        result = self.page.evaluate("""() => {
            let voices = 0
            const create = audioContext.createBufferSource.bind(audioContext)
            audioContext.createBufferSource = () => { voices++; return create() }
            for (let i = 0; i < 20; i++) playCorrectLetter('rapid-' + i)
            return [voices, masterGain.gain.value]
        }""")
        self.assertEqual(result[0], 1)
        self.assertGreater(result[1], 0)
        self.assertLess(result[1], 0.13)
        self.click("Ayarlar")
        self.loc("nav [data-sfx-volume]").fill("100")
        self.page.wait_for_timeout(150)
        self.assertLessEqual(self.page.evaluate("masterGain.gain.value"), 0.25)

    def test_sfx_unavailable_does_not_block_gameplay(self):
        self.page.evaluate("() => { window.AudioContext = window.webkitAudioContext = undefined }")
        self.click("Harf Aç")
        self.spin(0)
        self.solve(self.page.evaluate("currentPuzzle().answer"))
        expect(self.loc(".score-value").first).to_have_text("500")

    def test_effect_preview_uses_all_game_samples_without_changing_turn(self):
        self.custom_game("Kek ve çay")
        self.spin(0)
        self.click("K")
        self.setup_view()
        self.loc("#custom-answer").fill("Taslak korunsun")
        self.page.evaluate("scrollTo(0,0)")
        self.click("Ayarlar")
        selector = self.loc("#preview-effect")
        self.assertEqual(selector.locator("option").count(), 15)
        self.assertEqual(selector.input_value(),"bankrupt")
        self.click("Sesi kapat")
        self.click("Dinle")
        expect(self.loc("#preview-message")).to_contain_text("kapalı")
        self.click("Sesi aç")
        self.page.evaluate("""() => {
            window.plays = []
            const create = audioContext.createBufferSource.bind(audioContext)
            audioContext.createBufferSource = () => {
                const sound = create()
                const start = sound.start.bind(sound)
                sound.start = (...args) => { plays.push(sound.buffer); start(...args) }
                return sound
            }
        }""")
        for option in selector.locator("option").all():
            selector.select_option(option.get_attribute("value"))
            self.click("Dinle")
        self.assertEqual(self.page.evaluate("new Set(plays).size"), 15)
        self.assertTrue(self.page.evaluate("plays.every(b=>b.duration<=.44 || Object.values(recordedEffects).some(r=>r.buffer===b))"))
        expect(self.loc("#custom-answer")).to_have_value("Taslak korunsun")
        self.page.get_by_role("link", name="Oyun").click()
        expect(self.loc(".score-value").first).to_have_text("200")
        expect(self.loc(".tile.revealed")).to_have_count(2)
        self.assertEqual(self.page.evaluate("activeSpinId"), 1)

    def watch_recordings(self):
        self.page.evaluate("""() => {
            window.played = []
            const start = AudioBufferSourceNode.prototype.start
            AudioBufferSourceNode.prototype.start = function(...args) {
                const key = Object.keys(recordedEffects).find(k => recordedEffects[k].buffer === this.buffer)
                played.push([key || 'fallback', activeCue.key, masterGain.gain.value])
                return start.apply(this, args)
            }
        }""")

    def test_recording_preview_pass_and_wheel_event_routing(self):
        # Silent, in-memory fixtures for this isolated test only. Exercise the real
        # decoder and player, regardless of whether the two MP3s ship with this build.
        import io, runpy, wave
        builder = runpy.run_path(str(ROOT / 'scripts/build_test_page.py'))
        files = {'bankrupt': './iflas-1.mp3', 'pass': './pas_vUpGBiB.mp3'}
        self.assertIn(f'const recordedEffects = loadRecordings({json.dumps(files)})', builder['build']())
        for name, frames in [('iflas-1.mp3', 16000), ('pas_vUpGBiB.mp3', 8000)]:
            fixture = io.BytesIO()
            with wave.open(fixture, 'wb') as f:
                f.setparams((1,2,8000,0,'NONE',''))
                f.writeframes(bytes(frames * 2))
            self.page.route("**/" + name, lambda r, request, data=fixture.getvalue():
                            r.fulfill(content_type="audio/mpeg", body=data))
        lengths = self.page.evaluate("""async files => {
            Object.assign(recordedEffects, loadRecordings(files))
            return Promise.all(['bankrupt','pass'].map(async key => {
                const item = recordedEffects[key]
                await item.ready
                return item.buffer.duration
            }))
        }""", files)
        self.assertEqual(lengths,[2,1])
        self.verify_recordings()

    def verify_recordings(self):
        self.assertTrue(self.page.evaluate('audioContext === null'))
        self.watch_recordings()
        self.click("Ayarlar")
        self.click("Dinle")
        self.page.wait_for_function("audioContext?.state === 'running'")
        self.click("Sesi kapat")
        self.click("Dinle")
        self.assertTrue(self.page.evaluate("played.length === 1 && !activeCue"))
        self.click("Sesi aç")
        self.loc("nav [data-sfx-volume]").fill("25")
        self.loc("#preview-effect").select_option("pass")
        self.click("Dinle")
        self.page.keyboard.press("Escape")
        for index in (4,6,16,20):
            self.spin(index)
            self.page.evaluate("playSegmentResultSound(displayedSpinResult.segment, activeSpinId)")
        self.click("Pas")
        self.assertEqual(self.page.evaluate("played.filter(p => p[1] !== 'ratchet').map(p => p.slice(0,2))"),
                         [[k,k] for k in ['bankrupt','pass','bankrupt','pass','bankrupt','pass','pass']])
        self.assertAlmostEqual(self.page.evaluate("played[0][2]"), .108, places=4)
        self.assertAlmostEqual(self.page.evaluate("played.at(-1)[2]"), .06, places=4)

    def test_missing_invalid_and_slow_recording_fallback(self):
        self.watch_recordings()
        self.click("Ayarlar")
        self.page.evaluate("""async () => {
            const orig = window.fetch
            window.fetch = async url => new Response('invalid', {
                status: url === 'missing' ? 404 : 200,
                headers: {'Content-Type': url === 'html' ? 'text/html' : 'audio/mpeg'}
            })
            Object.assign(recordedEffects, loadRecordings({bankrupt:'missing',pass:'html',broken:'invalid'}))
            await Promise.all(Object.values(recordedEffects).map(r=>r.ready))
            window.fetch = orig
        }""")
        self.assertTrue(self.page.evaluate("Object.values(recordedEffects).every(r=>!r.buffer)"))
        self.click("Dinle")
        self.loc('#preview-effect').select_option('pass')
        self.click("Dinle")
        self.assertEqual(self.page.evaluate("played.map(p=>p.slice(0,2))"),
                         [['fallback','bankrupt'],['fallback','pass']])
        self.page.evaluate("""() => {
            recordedEffects.bankrupt = {ready:new Promise(done => window.finishLoad = done)}
            playBankrupt('pending')
            playBankrupt('pending')
        }""")
        self.page.wait_for_timeout(850)
        self.page.evaluate("""() => {
            finishLoad()
            recordedEffects.pass = {ready:new Promise(done => window.finishLoad = done)}
            playPassSound('cancelled')
        }""")
        self.click('Sesi kapat')
        self.click('Sesi aç')
        self.page.evaluate("finishLoad()")
        self.page.wait_for_timeout(100)
        self.assertEqual(self.page.evaluate("played.map(p=>p[1])"), ['bankrupt','pass','bankrupt'])

    def test_gear_keyboard_outside_close_and_no_layout_shift(self):
        popup = self.loc("#host-controls")
        gear = self.loc("nav [data-settings]")
        self.page.evaluate("document.fonts.ready")
        before = self.loc(".board").bounding_box()
        expect(popup).to_be_hidden()
        gear.press("Enter")
        expect(popup).to_be_visible()
        expect(gear).to_have_attribute("aria-expanded","true")
        expect(self.loc("[data-fullscreen]")).to_be_focused()
        self.page.keyboard.press("Escape")
        expect(popup).to_be_hidden()
        expect(gear).to_be_focused()
        gear.press("Space")
        expect(popup).to_be_visible()
        self.loc(".board").click()
        expect(popup).to_be_hidden()
        self.assertEqual(self.loc(".board").bounding_box(),before)
        self.assertEqual(self.page.evaluate("[activeSpinId, activePlayer, guessed.length]"), [0,0,0])

    def test_round_restart_confirmation_preserves_bank_history_and_rotation(self):
        self.custom_game("Kek ve çay")
        self.solve("Kek ve çay")
        self.click("Ayarlar")
        expect(self.loc("#restart-round")).to_be_disabled()
        self.page.evaluate("restartRound()")
        self.assertFalse(self.dialogs)
        self.page.keyboard.press("Escape")
        self.loc(".wheel-spin-action").click()
        self.spin(2)
        self.click("K")
        self.spin(0)
        self.click("Z")
        self.spin(1)
        self.click("Ç")
        self.spin(0)
        expect(self.loc(".round-score")).to_have_text(["150","400"])
        before = self.page.evaluate("[currentPuzzle().answer, puzzleIndex, startingPlayer, JSON.stringify(puzzleHistory)]")
        events = self.page.evaluate("roundLogEvents.length")
        self.click("Ayarlar")
        self.accept = False
        self.click("Turu Yeniden Başlat")
        self.assertIn("geçici",self.dialogs[-1])
        expect(self.loc(".round-score")).to_have_text(["150","400"])
        self.assertTrue(self.page.evaluate("awaitingLetter && !!turnTimer && wrongLetters.includes('Z')"))
        self.accept = True
        self.click("Turu Yeniden Başlat")
        expect(self.loc("#host-controls")).to_be_hidden()
        self.page.reload()
        expect(self.loc(".round-score")).to_have_text(["0","0"])
        expect(self.loc(".score-value")).to_have_text(["500","0"])
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".wheel-status-note")).to_have_text("Çark hazır")
        self.assertEqual(before,self.page.evaluate("[currentPuzzle().answer, puzzleIndex, startingPlayer, JSON.stringify(puzzleHistory)]"))
        self.assertEqual(self.page.evaluate("roundLogEvents.length"),events+1)
        self.assertTrue(self.page.evaluate("""!awaitingLetter && !window.turnTimer && timerRemaining===30 &&
            !wrongLetters.length && !guessed.length && !currentSegment && !rotation && !puzzleSolved"""))
        self.solve("Kek ve çay")
        self.page.reload()
        self.page.evaluate("restartRound(); solve(); revealLetter()")
        expect(self.loc(".score-value")).to_have_text(["500","500"])
        self.assertEqual(len(self.dialogs),2)

    def test_confirmed_new_game_clears_scores_but_not_settings_names_or_questions(self):
        self.custom_game("Işık saç",count=3)
        self.loc(".player-name").first.click()
        self.loc("#player-name-input-0").fill("Önder")
        self.page.keyboard.press("Enter")
        self.solve("Işık saç")
        self.loc(".wheel-spin-action").click()
        self.spin(0)
        self.click("Ş")
        self.click("Ayarlar")
        self.click("Sesi kapat")
        before = self.page.evaluate("JSON.stringify(localStorage)")
        self.accept = False
        self.click("Yeni Oyun")
        self.assertIn("tüm puanlar",self.dialogs[-1])
        expect(self.loc(".score-value")).to_have_text(["500","100","0"])
        self.accept = True
        self.click("Yeni Oyun")
        self.page.reload()
        expect(self.loc(".score-value")).to_have_text(["0","0","0"])
        expect(self.loc(".turn-box strong")).to_have_text("Önder")
        self.assertEqual(self.page.evaluate("JSON.stringify(localStorage)"),before)
        self.assertTrue(self.page.evaluate("""!puzzleHistory.length && roundLogEvents.length===1 &&
            !guessed.length && !wrongLetters.length && !puzzleSolved && activePlayer===0 &&
            soundSettings.muted && currentPuzzle().answer==='Işık saç'"""))

    def test_reset_while_spinning_and_zero_score_setup_cancel(self):
        self.custom_game("Yeni soru")
        self.click("Çarkı Çevir")
        self.page.evaluate("() => { restartRound(); newGame(); applyConfig() }")
        self.assertFalse(self.dialogs)
        expect(self.loc(".spin-overlay")).to_be_visible()
        expect(self.loc(".spin-overlay #restart-round")).to_have_count(0)
        self.loc(".wheel-face").evaluate("e=>e.getAnimations()[0].finish()")
        expect(self.loc(".spin-overlay")).to_have_count(0)
        self.click("Harf Aç")
        self.setup_view()
        self.accept = False
        self.click("Oyunu Aç")
        self.assertIn("tüm puanlar",self.dialogs[-1])
        self.page.get_by_role("link", name="Oyun").click()
        self.assertEqual(self.page.evaluate("guessed.length"),1)

    def test_preserve_curated_legacy_pool_and_custom_entries(self):
        existing = self.page.evaluate("""() => {
            const items = [puzzles[1], {...puzzles[2], enabled:false}, {...puzzles[3],answer:'Karlı bir kış günü'}]
            const saved = JSON.stringify({version:1,puzzles:items})
            localStorage.setItem(puzzleListStorageKey,saved)
            return saved
        }""")
        self.page.reload()
        self.assertEqual(self.page.evaluate("currentPuzzlePool().map(p=>p.answer)"),
                         ['Damlaya damlaya göl olur','Karlı bir kış günü'])
        self.setup_view()
        self.add('İnce bir iplik')
        self.page.reload()
        self.assertEqual(self.page.evaluate('localStorage.getItem(puzzleListStorageKey)'),existing)
        self.assertEqual(self.page.evaluate('currentPuzzlePool().length'),3)
        self.click('Varsayılan Cevaplara Dön')
        self.assertEqual(self.page.evaluate('currentPuzzlePool().length'),151)
        self.assertEqual(self.page.evaluate('customPuzzles[0].answer'),'İnce bir iplik')

    def test_originals_decode_and_play(self):
        from hashlib import sha256
        for name, digest in [
            ('iflas-1.mp3','f0ea7ea36b6350b0c31b817a0cf4e4fa3ac638bed02cd5dec8ee64429f186e45'),
            ('pas_vUpGBiB.mp3','d87676ac009d6b3566752a9ce0e22ce5794962b292ccf5468cc376e1c802dec7'),
        ]:
            self.assertEqual(sha256((ROOT/'docs'/name).read_bytes()).hexdigest(), digest)
        self.assertTrue(self.page.evaluate("""async () => {
            const {bankrupt,pass}=recordedEffects
            await Promise.all([bankrupt.ready,pass.ready])
            return bankrupt.buffer?.duration > 2.7 && pass.buffer?.duration > 2 && pass.buffer.duration < 2.6
        }"""))
        self.verify_recordings()

    def test_curated_broadcast_pool(self):
        rows = self.page.evaluate("""() => currentPuzzlePool().map(p => [
          p.id, p.category, p.difficulty, p.answer, normalizeTurkishText(p.answer),
          answerError(p.answer), isPuzzleFullyRevealed(p.answer, guessableLetters(p.answer))
        ])""")
        from collections import Counter
        self.assertEqual(Counter(r[1] for r in rows), {'Atasözü':75,'Deyim':75})
        self.assertEqual(Counter(r[2] for r in rows), {'easy':50,'medium':70,'hard':30})
        self.assertEqual(len({r[0] for r in rows}), len(rows))
        self.assertEqual(len({r[4] for r in rows}), len(rows))
        for _, _, _, answer, normalized, error, solvable in rows:
            self.assertFalse(error, answer)
            self.assertTrue(solvable and 10 <= len(normalized) <= 42, answer)
            self.assertRegex(normalized, '^[ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ]+$')

    def test_announced_transfer_matches_balance_and_reload(self):
        for count, balance in [(1,500),(2,0),(2,140),(3,250),(4,375)]:
            expected = 0 if count == 1 else min(balance,250)
            self.page.evaluate("""([count,balance])=>{
                settings.playerCount=count
                activePlayer=0
                scores=createScoreState()
                scores[0].round=100
                scores[1].round=balance
                scores[0].total=800
                const random=Math.random
                Math.random=()=>{ Math.random=random; return 10.5/24 }
                route()
            }""",[count,balance])
            self.click("Çarkı Çevir")
            self.loc('.wheel-face').evaluate('f=>f.getAnimations()[0].finish()')
            caption = 'En fazla 250 puan • ' + (f'Rakipten {expected} puan alındı'
                if expected else 'Alınacak puan yok, yeniden çevir')
            expect(self.loc('.spin-rule')).to_have_text(caption)
            expect(self.loc('.spin-overlay')).to_have_count(0)
            expect(self.loc('.event')).to_have_text(caption)
            note = 'Son çark: ' + (f'Rakipten {expected} puan' if expected else 'Puan alınamadı')
            expect(self.loc('.wheel-status-note')).to_have_text(note)
            self.page.reload()
            expect(self.loc('.wheel-status-note')).to_have_text(note)
            expect(self.loc('.event')).to_have_text(caption)
            self.assertEqual(self.page.evaluate('[scores[0].round,scores[1].round,scores[0].total,activePlayer]'),
                [100+expected,balance-expected,800,0])
        self.spin(16)
        expect(self.loc('.event')).to_contain_text('350 puan silindi')
        self.assertEqual(self.page.evaluate('[scores[0].round,scores[0].total]'), [0,800])

    def test_special_result_explanations_and_no_timer_delay(self):
        cases = [(4, 'Tur puanı sıfırlanır'), (6, 'Sıra değişir, puan korunur'),
                 (8, 'Doğru sessiz harf başına 600 puan'), (10, 'Alınacak puan yok'),
                 (12, 'Ücretsiz harf'), (14, 'Aynı oyuncu yeniden çevirir')]
        for i, (index, text) in enumerate(cases):
            self.page.set_viewport_size([{'width':1920,'height':1080}, {'width':360,'height':800},
                                         {'width':1280,'height':800}][i%3])
            self.page.evaluate("""n=>{const original=Math.random
                Math.random=()=>{ Math.random=original;return (n+.5)/24 }
            }""",index)
            self.click("Çarkı Çevir")
            expect(self.loc(".spin-rule")).to_be_hidden()
            self.loc(".wheel-face").evaluate("e=>e.getAnimations()[0].finish()")
            expect(self.loc(".spin-rule")).to_contain_text(text)
            self.assertTrue(self.page.evaluate("""() => {
                const box=document.querySelector('.spin-rule').getBoundingClientRect()
                return box.width && box.left>=0 && box.right<=innerWidth && box.bottom<=innerHeight &&
                    !awaitingLetter && RESULT_HOLD_MS===1200 && OVERLAY_FADE_MS===320
            }"""))
            expect(self.loc(".spin-overlay")).to_have_count(0)
            expect(self.loc(".event")).to_contain_text(text)
            if index in (8,12):
                self.assertTrue(self.page.evaluate("awaitingLetter && timerRemaining===30"))
                self.click('Pas')
        self.assertTrue(self.page.evaluate("""() => {
            scores[activePlayer].round=900
            const rival=(activePlayer+1)%4
            scores[rival].round=125
            const before=segmentExplanation(wheelSegments[10])
            scores[rival].round=370
            const after=segmentExplanation(wheelSegments[10])
            settings.playerCount=1
            activePlayer=0
            return before.includes('125') && after.includes('250') &&
              segmentExplanation(wheelSegments[10]).includes('Alınacak puan yok') &&
              !segmentExplanation(wheelSegments[6]).includes('Sıra değişir') &&
              segmentExplanation(wheelSegments[0])===''
        }"""))

    def test_first_question_is_random_and_f5_preserves_it(self):
        last = self.page.evaluate("currentPuzzlePool().length-1")
        self.page.add_init_script("Math.random = () => .99999")
        self.page.goto(self.base + "?draw=last")
        self.assertEqual(self.page.evaluate("puzzleIndex"),last)
        self.page.add_init_script("Math.random = () => 0")
        self.page.reload()
        self.assertEqual(self.page.evaluate("puzzleIndex"),last)
        self.click("Ayarlar")
        self.click("Yeni Oyun")
        self.assertNotEqual(self.page.evaluate("puzzleIndex"),last)
        self.assertTrue(self.page.evaluate("puzzleHistory.length===0"))

    def test_random_draws_exhaust_unique_pool_before_repeating(self):
        counts=self.page.evaluate("""() => {
            let seed = 29122026
            Math.random = () => (seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296
            const pool=currentPuzzlePool()
            const firsts = new Set()
            for(let i=0;i<100;i++) {
                const old = currentPuzzle().answer
                beginGame()
                if(currentPuzzle().answer===old || puzzleHistory.length) throw Error('new game')
                firsts.add(puzzleIndex)
            }
            let last, draws=0
            for(let c=0;c<5;c++) {
                const seen = new Set()
                for(let i=0;i<pool.length;i++) {
                    const key = normalizeTurkishText(currentPuzzle().answer)
                    if (key===last || seen.has(key)) throw Error('repeat '+key)
                    seen.add(key)
                    last=key
                    draws++
                    puzzleHistory.push(currentPuzzle())
                    puzzleIndex=selectNextPuzzleIndex()
                }
            }
            return [firsts.size,draws]
        }""")
        self.assertGreater(counts[0],20)
        self.assertEqual(counts[1], 5 * 150)

    def test_custom_cycle_persists_through_reload_and_pool_resave(self):
        self.setup_view()
        for text in ["Şaşırma", "İkinci soru", "Üçüncü"]:
            self.add(text)
        self.loc("#include-built-in").uncheck()
        self.click("Havuz Ayarlarını Kaydet")
        self.click("Oyunu Aç")
        seen=[]
        for _ in range(3):
            seen.append(self.page.evaluate("currentPuzzle().answer"))
            self.page.reload()
            self.assertEqual(self.page.evaluate("currentPuzzle().answer"),seen[-1])
            self.setup_view()
            self.click("Havuz Ayarlarını Kaydet")
            self.page.get_by_role("link",name="Oyun").click()
            self.assertEqual(self.page.evaluate("puzzleHistory.length"),len(seen)-1)
            self.click("Yeni Bulmaca")
        self.assertEqual(len(set(seen)),3)
        self.assertNotEqual(self.page.evaluate("currentPuzzle().answer"),seen[-1])
        self.assertEqual(self.page.evaluate("puzzleHistory.length"),0)

    def test_turkish_board_copy_and_legacy_clues_preserve_data(self):
        self.assertTrue(self.page.evaluate("""() => {
            const pool = currentPuzzlePool()
            const before = JSON.stringify(pool)
            for (const item of pool) {
                activeRoundPuzzle = {...item,clue:item.contentType==='idiom'?'Saf Türk deyimi':'Saf Türk atasözü'}
                renderGame()
                const text = document.querySelector('.puzzle-panel').innerText
                if (text.includes('Saf Türk') || !text.includes(item.category)) return false
            }
            activeRoundPuzzle=null
            return before === JSON.stringify(currentPuzzlePool())
        }"""))
        self.click("Yeni Bulmaca")
        expect(self.loc(".event")).to_have_text("Yeni bulmaca. Sıra RONVISLY.")
        self.setup_view()
        self.assertEqual(self.loc("#custom-difficulty option").all_text_contents(),["Kolay","Orta","Zor"])
        self.assertEqual(self.loc("#custom-difficulty").input_value(),"medium")
        self.assertNotRegex(self.loc("main").text_content(), r"\b(Host|Timer|spin|puzzle|easy|medium|hard|verified|reviewed)\b")

    def test_one_primary_action_with_turn_and_solve(self):
        self.custom_game("Kek ve çay")
        expect(self.loc("[data-next-action]")).to_have_text("Çarkı Çevir")
        self.page.evaluate("""() => {
            const rand = Math.random
            Math.random = () => { Math.random=rand; return 0 }
        }""")
        self.click("Çarkı Çevir")
        expect(self.loc("[data-next-action]")).to_have_count(0)
        self.loc(".wheel-face").evaluate("e => e.getAnimations()[0].finish()")
        expect(self.loc(".spin-overlay")).to_have_count(0)
        expect(self.loc(".keyboard[data-next-action]")).to_be_visible()
        expect(self.loc(".letter-prompt")).to_have_text("Harf seç")
        self.click("K")
        expect(self.loc("[data-next-action]")).to_have_text("Çarkı Çevir")
        expect(self.loc(".status-line")).to_contain_text("cevabı")
        self.solve("Kek ve çay")
        expect(self.loc("[data-next-action]")).to_have_text("Yeni Bulmaca")
        expect(self.page.get_by_role("button",name="Yeni Bulmaca",exact=True)).to_have_count(1)
        self.click("Yeni Bulmaca")
        expect(self.loc("[data-next-action]")).to_have_text("Çarkı Çevir")
        expect(self.loc(".score-value").first).to_have_text("700")

    def test_no_hidden_scroll_under_obs_controls(self):
        self.page.add_style_tag(content="nav [data-fullscreen] { min-height:39px }")
        self.assertEqual(self.page.evaluate("document.documentElement.scrollHeight"),1080)

    def test_recorded_effects_are_distinct_short_and_quiet(self):
        # Render the actual buffers, including envelope and master gain.
        stats = self.page.evaluate("""async () => {
            // Benchmark the original studio effects, including both fallbacks.
            for (const key of Object.keys(recordedEffects)) delete recordedEffects[key]
            const results = []
            for (const play of [playBankrupt, playPassSound, playDouble, playSpinAgain,
              playFreeLetter, playStealPoints, playSpinStop, playCorrectLetter, playScoreWin,
              playWrongLetter, playWrongAnswer, playRoundWin, playTimerTick, playTimerExpired,
              playMechanicalWheelClick]) {
                const ctx = new OfflineAudioContext(1, 24000, 48000)
                getAudioContext = () => ctx
                audioContext = ctx
                masterGain = ctx.createGain()
                masterGain.gain.value = masterVolume()
                masterGain.connect(ctx.destination)
                activeCue = null
                play(play === playMechanicalWheelClick ? 0 : play.name)
                const pcm = (await ctx.startRendering()).getChannelData(0)
                let peak = 0, end = 0, changes = 0
                for (let i=1; i<pcm.length; i++) {
                    peak = Math.max(peak, Math.abs(pcm[i]))
                    if (Math.abs(pcm[i]) > .0001) end = i
                    if (pcm[i] > 0 && pcm[i-1] <= 0) changes++
                }
                results.push([play.name, peak, Math.round(end/48), changes])
            }
            return results
        }""")
        self.assertEqual(len({(ms,changes) for _,_,ms,changes in stats}), len(stats))
        for name,peak,ms,_ in stats:
            self.assertTrue(0.012 < peak < 0.105 and 25 <= ms <= 400, (name,peak,ms))
        # A deep fall for bankruptcy with an audible tail, not another short warning.
        self.assertGreater(stats[0][2], 300)
        self.assertGreater(stats[0][2], 2 * stats[1][2])
        self.assertLess(stats[0][3] * 1000 / stats[0][2], 175)
        self.assertLess(stats[-1][1], .025)
        self.assertLess(stats[-3][1], .045)

    def test_game_events_play_only_the_intended_effect(self):
        self.custom_game("Kek")
        self.page.evaluate("""() => {
            window.heard = []
            const original = playCue
            playCue = (id, ...args) => {
                if (id) heard.push(id.split('-')[0])
                original(id,...args)
            }
        }""")
        self.click("Pas")
        self.spin(2)
        self.click("K")
        self.spin(0)
        self.click("E")
        self.page.keyboard.press("Enter")
        self.assertEqual(self.page.evaluate("heard"), ["pass","wheel","letter","wheel","win"])
        expect(self.loc(".score-value")).to_have_text(["0","700"])

    def test_tied_four_players_keep_seats_and_bank(self):
        self.custom_game("İki el", count=4)
        names = self.loc(".player-name").all_inner_texts()
        for seat in range(4):
            expect(self.loc(".active-player .player-name")).to_have_text(names[seat])
            self.solve("İki el")
            expect(self.loc(".score-value")).to_have_text(["500"]*(seat+1) + ["0"]*(3-seat))
            self.loc(".wheel-spin-action").click()
        self.page.reload()
        expect(self.loc(".score-value")).to_have_text(["500"]*4)
        expect(self.loc(".round-score")).to_have_text(["0"]*4)
        expect(self.loc(".player-name")).to_have_text(names)
        expect(self.loc(".active-player .player-name")).to_have_text(names[0])

    def test_fresh_visit_then_reload_does_not_resurrect_old_scores(self):
        self.custom_game("Çam sakızı")
        self.solve("Çam sakızı")
        self.page.reload()
        expect(self.loc(".score-value").first).to_have_text("500")
        self.page.goto(self.base + "?fresh=1")
        expect(self.loc(".score-value").first).to_have_text("0")
        self.page.reload()
        expect(self.loc(".score-value").first).to_have_text("0")

    def test_only_last_five_seconds_warn_then_one_timeout(self):
        self.custom_game("İki el")
        self.page.evaluate("""() => {
            const real = window.setInterval
            window.setInterval = (cb,ms) => { window.timerStep = cb; return real(cb,ms) }
            window.warnings = []
            const original = playCue
            playCue = (id,...args) => {
                if (id?.startsWith('timer-')) warnings.push([id.split('-')[1],timerRemaining])
                original(id,...args)
            }
        }""")
        self.spin(0)
        self.page.evaluate("() => {for (let i=0; i<33; i++) timerStep()}")
        self.assertEqual(self.page.evaluate("warnings"),
                         [["warning", i] for i in range(5,0,-1)] + [["expired",0]])
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")

    def rule_fixture(self, body):
        # Isolate scoring from DOM churn, using the actual functions from the game.
        # Every call runs in a fresh browser profile, like the click-through tests.
        return self.page.evaluate("""() => {
            soundSettings.muted = true
            route = () => {}
            let n = 0
            function check(valid, label) {
                if (!valid) throw Error(label + ' ' + JSON.stringify(scores))
                if (!scores.every(s => [s.round, s.total].every(x => Number.isSafeInteger(x) && x >= 0)))
                    throw Error('Invalid score')
                n++
            }
            function fixture(count, index, points, answer = 'Kırık, iki!') {
                clearTimer()
                settings.playerCount = normalizePlayerCount(count)
                activePlayer = startingPlayer = 0
                scores = createScoreState()
                scores.forEach((s,i) => { s.round = points[i] || 0; s.total = (i+1)*1000 })
                activeRoundPuzzle = {id:'case',answer}
                currentSegment = wheelSegments[index]
                displayedSpinResult = {spinId: ++activeSpinId, segment:currentSegment, segmentIndex:index}
                awaitingLetter = false
                puzzleSolved = false
                wheelState = 'settled'
                roundLogEvents = []
                guessed = []
                wrongLetters = []
            }
        """ + body + """
            clearTimer()
            return n
        }""")

    def test_all_sectors_consonant_occurrences_and_duplicates(self):
        checks = self.rule_fixture("""
            const expected = [100,150,200,250,null,300,null,350,600,400,null,450,0,500,
                null,600,null,750,100,250,null,1000,400,500]
            for (let i=0; i<24; i++) {
                if (expected[i] === null) continue
                for (const count of [1, 2, 3, 4]) {
                    fixture(count,i,[100])
                    applySettledSpinResult(currentSegment)
                    guess('K')
                    check(scores[0].round === 100 + 3 * expected[i] && activePlayer === 0, 'sector '+i)
                    check(displayedTotalScore(scores[0]) === 1100 + 3 * expected[i], 'display')
                    awaitingLetter = true
                    guess('K')
                    check(scores[0].round === 100 + 3 * expected[i] && awaitingLetter, 'repeated')
                }
            }
        """)
        self.assertEqual(checks, 216)

    def test_paid_free_correct_wrong_vowels_and_turkish_i(self):
        self.assertEqual(self.rule_fixture("""
            for (const amount of [0, 100, 199, 200, 201, 700]) {
                for (const i of [0, 8, 12]) {
                    for (const letter of ['I','İ','Ü']) {
                        fixture(4,i,[amount])
                        applySettledSpinResult(currentSegment)
                        guess(letter)
                        const allowed = i === 12 || amount >= 200
                        check(scores[0].round === amount - (allowed && i !== 12 ? 200 : 0), 'vowel balance')
                        check(activePlayer === (allowed && letter === 'Ü' ? 1 : 0), 'vowel turn')
                        check(awaitingLetter === !allowed, 'letter right')
                        check(guessed.join('') === (allowed && letter !== 'Ü' ? letter : ''), 'dotted letter')
                    }
                }
            }
        """), 216)

    def test_steal_conservation_tie_break_and_single_application(self):
        self.assertEqual(self.rule_fixture("""
            for (const c of [1, 2, 3, 4]) {
                for (const v of [0, 1, 100, 249, 250, 251, 999]) {
                    for (let active=0; active<c; active++) {
                        fixture(c,10,[v,v,v,v])
                        activePlayer = active
                        const target = active === 0 ? 1 : 0
                        const transfer = c > 1 ? Math.min(250,v) : 0
                        applySettledSpinResult(currentSegment)
                        applySettledSpinResult(currentSegment)
                        check(scores[active].round === v+transfer && activePlayer === active, 'recipient')
                        check(scores[target].round === v-transfer, 'tie order')
                        check(scores.reduce((n,s)=>n+s.round,0)===v*4, 'conservation')
                        check(scores.every((s,i)=>s.total===(i+1)*1000), 'banked score')
                        check(Boolean(displayedSpinResult.needsRespin) === !transfer, 'no points')
                    }
                }
            }
            fixture(4,10,[3000,199,450,400])
            applySettledSpinResult(currentSegment)
            check(scores.map(s=>s.round).join() === '3250,199,200,400', 'highest rival')
        """), 351)

    def test_wrong_answer_caps_bankruptcy_pass_respin_and_rotation(self):
        self.assertEqual(self.rule_fixture("""
            for (const c of [0,1,2,3,4,5]) {
                for (const v of [0,100,249,250,251,1000]) {
                    const count = Math.max(1,Math.min(4,c))
                    fixture(c,0,[v])
                    check(activePlayerCount()===count, 'player count')
                    document.querySelector('#solve-input').value='Yanlış'
                    solve()
                    check(scores[0].round === Math.max(0,v-250) && scores[0].total===1000, 'penalty')
                    check(activePlayer===1%count, 'wrong answer turn')
                    for (const i of [4,6,14,16,20]) {
                        fixture(c,i,[v])
                        applySettledSpinResult(currentSegment)
                        check(scores[0].round === ([4,16].includes(i)?0:v) && scores[0].total===1000,'bankruptcy')
                        check(activePlayer === (i===14?0:1%count),'turn')
                    }
                    for(let j=1;j<=count+1;j++){
                        prepareNextPuzzle()
                        check(activePlayer===j%count && startingPlayer===j%count && scores[0].total===1000,'rotation')
                    }
                }
            }
        """), 594)

    def test_last_letter_full_answer_and_host_win_bank_exactly_once(self):
        self.assertEqual(self.rule_fixture("""
            for (const c of [1,2,3,4]) {
                for (let active=0;active<c;active++){
                    for (const method of ['letter','solve','host']) {
                        fixture(c,8,[300,300,300,300],'Şş!')
                        activePlayer = active
                        applySettledSpinResult(currentSegment)
                        document.querySelector('#solve-input').value='şş'
                        if (method==='letter') guess('Ş')
                        if (method==='solve') solve()
                        if (method==='host') revealLetter()
                        solve(); guess('Ş'); revealLetter(); finalizePuzzleIfSolved(contestants[active])
                        check(puzzleSolved && !awaitingLetter && activePlayer===active,'lock')
                        check(roundLogEvents.filter(e=>e.type==='solve_correct').length===1,'double bank')
                        check(scores.slice(0,c).every(s=>s.round===0),'reset')
                        const gain = method==='letter' ? 2000 : 800
                        check(scores.every((s,i)=>s.total===(i+1)*1000+(i===active?gain:0)),'winner')
                    }
                }
            }
        """), 120)

    def test_stale_timer_callback_and_expired_input_do_not_move_turn_twice(self):
        self.custom_game("İki kalem")
        self.page.evaluate("""() => {
            const real = window.setInterval
            window.setInterval = (cb,ms) => { window.testTick = cb; return real(cb,ms) }
        }""")
        self.spin(1)
        self.page.evaluate("() => {timerRemaining=1; window.testTick(); window.testTick()}")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".timer").first).to_have_text("30")
        self.click("K")
        expect(self.loc(".round-score").first).to_have_text("0")
        self.spin(0)
        self.page.evaluate("() => {timerRemaining=1; guess('K'); window.testTick()}")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".round-score").nth(1)).to_have_text("200")

    def test_reload_mid_spin_and_unfinished_turn_keep_same_wheel_and_scores(self):
        self.custom_game("Kek ve çay")
        self.page.evaluate("""() => {
            const rand=Math.random
            Math.random=()=>{ Math.random=rand; return 2.1/24 }
        }""")
        self.click("Çarkı Çevir")
        self.page.reload()
        expect(self.loc(".wheel-status-note")).to_have_text("Son çark: 200 puan")
        expect(self.loc(".wheel-spin-action")).to_be_disabled()
        self.page.reload()
        self.click("K")
        expect(self.loc(".score-value").first).to_have_text("400")
        self.page.reload()
        expect(self.loc(".tile.revealed")).to_have_count(2)
        expect(self.loc(".round-score").first).to_have_text("400")
        self.solve("Kek ve çay")
        self.page.reload()
        expect(self.loc(".score-value").first).to_have_text("900")
        expect(self.loc(".round-flow-item.is-win")).to_have_count(1)
        self.loc(".wheel-spin-action").click()
        self.page.reload()
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        expect(self.loc(".score-value").first).to_have_text("900")
        self.setup_view()
        self.click("Oyunu Aç")
        self.page.reload()
        expect(self.loc(".score-value").first).to_have_text("0")

    def test_corrupt_session_is_ignored_without_erasing_questions(self):
        self.custom_game("Kayıt korunsun")
        self.page.evaluate("sessionStorage.setItem('demodefelek.round.v1', '{')")
        self.page.reload()
        expect(self.loc(".score-value").first).to_have_text("0")
        expect(self.loc(".tile")).to_have_count(13)
        self.assertEqual(self.saved()[0]['answer'], "Kayıt korunsun")

    def test_reload_on_steal_conserves_bank_and_does_not_repeat_transfer(self):
        self.custom_game("Kek ve çay")
        self.spin(2)
        self.click("K")
        self.click("Pas")
        self.page.evaluate("""() => {
            const rand=Math.random
            Math.random=()=>{ Math.random=rand; return 10.1/24 }
        }""")
        self.click("Çarkı Çevir")
        for _ in range(3):
            self.page.reload()
            expect(self.loc(".round-score")).to_have_text(["150","250"])
            expect(self.loc(".round-flow-item.is-transfer")).to_have_count(1)
            expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        self.solve("Kek ve çay")
        self.page.reload()
        expect(self.loc(".score-value")).to_have_text(["0","750"])

    def test_duplicate_enter_and_disabled_inputs_during_spin(self):
        self.custom_game("Tek cevap")
        self.loc(".wheel-spin-action").dblclick()
        self.assertEqual(self.page.evaluate("activeSpinId"), 1)
        self.page.evaluate("""() => {
            guess('T'); passTurn(); nextPuzzle(); solve(); revealLetter(); spin()
        }""")
        expect(self.loc(".spin-overlay")).to_be_visible()
        self.assertEqual(self.page.evaluate("[activePlayer,guessed.length,activeSpinId]"), [0,0,1])
        self.loc(".wheel-face").evaluate("face => face.getAnimations()[0].finish()")
        expect(self.loc(".spin-overlay")).to_have_count(0)
        self.solve("Tek cevap")
        self.page.keyboard.press("Enter")
        self.assertEqual(self.page.evaluate("scores.reduce((n,s)=>n+s.total,0)"),500)
        expect(self.loc(".round-flow-item.is-win")).to_have_count(1)

    def test_timer_reload_setup_pause_and_real_wrong_consonant(self):
        self.custom_game("Kek")
        self.spin(0)
        self.page.wait_for_function("timerRemaining < 30")
        self.setup_view()
        seconds = self.page.evaluate("timerRemaining")
        self.page.reload()
        self.page.get_by_role("link", name="Oyun").click()
        expect(self.loc(".timer").first).to_have_text(str(seconds))
        self.click("Z")
        expect(self.loc(".turn-box strong")).to_have_text("RONVISLY")
        self.page.reload()
        expect(self.loc(".keyboard .used-wrong")).to_have_text("Z")
        expect(self.loc(".keyboard .used-wrong")).to_be_disabled()

    def test_invalid_snapshot_cannot_introduce_negative_or_unbounded_scores(self):
        self.custom_game("Taze soru")
        key = "demodefelek.round.v1"
        snapshot = self.saved_round(key)
        for value in [-50, "NaN", 1e25]:
            snapshot["scores"][0]["round"] = value
            self.page.evaluate("([k,s])=>sessionStorage.setItem(k,JSON.stringify(s))", [key,snapshot])
            self.page.reload()
            expect(self.loc(".score-value").first).to_have_text("0")
            expect(self.loc("[role=alert]")).to_contain_text("Tur kaydı okunamadı")

    def saved_round(self, key):
        return self.page.evaluate("k => JSON.parse(sessionStorage.getItem(k))",key)

    def test_all_24_wheel_positions_match_the_pointer(self):
        self.assertTrue(self.page.evaluate("""() => {
            const n = wheelSegments.length
            let rotation = 0
            for (let i = 0; i < n; i++) {
                rotation = calculateFinalRotationDegrees(rotation, i, n)
                if (getSegmentIndexAtPointer(rotation, n) !== i) return false
            }
            return n === 24
        }"""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
