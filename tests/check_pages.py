"""Opt-in smoke suite against the anonymous GitHub Pages rehearsal URL."""
import sys
import unittest

from test_broadcast import Broadcast, ROOT


URL = 'https://ismailkorkmaz1905.github.io/demodefelek/test/'


class Published(Broadcast):
    def setUp(self):
        self.page=self.browser.new_page(viewport={"width":1920,"height":1080})
        self.addCleanup(self.page.context.close)
        self.page.set_default_timeout(15000)
        self.errors, self.dialogs=[],[]
        self.accept=True
        self.page.on("dialog",self.dialog)
        self.page.on("pageerror",lambda e:self.errors.append(str(e)))
        self.page.on("console",lambda m:self.errors.append(m.text) if m.type in ("error","warning") else None)
        self.page.on("response",lambda r:self.errors.append(r.url) if r.status>=400 else None)
        self.page.on("requestfailed", lambda r:self.errors.append((r.url,r.failure)) if r.failure!='net::ERR_ABORTED' else None)
        self.base = URL
        self.mp3=[]
        self.page.on("response", lambda r:self.mp3.append(r) if r.url.endswith('.mp3') else None)
        r=self.page.goto(self.base, wait_until="domcontentloaded")
        self.assertEqual(r.status,200)
        self.loc=self.page.locator
        expected='demodefelek.test.round.v1'
        self.assertEqual(self.page.evaluate("roundStorageKey"),expected)
        self.assertEqual(self.page.evaluate("currentPuzzlePool().length"),490)
        self.assertEqual(self.page.evaluate("document.title"),'Demodefelek · Test')
        self.page.wait_for_function("recordedEffects.bankrupt.buffer && !!recordedEffects.pass.buffer")
        self.assertTrue(self.page.evaluate('effects.bankrupt[1]===396 && !!document.querySelector("#host-controls")'))

    def tearDown(self):
        self.assertTrue(self.page.evaluate('''[...Object.keys(localStorage),...Object.keys(sessionStorage)].every(k=>k.startsWith("demodefelek.test."))'''))
        super().tearDown()

    def spin(self, index, actual=False):
        return super().spin(index, actual=actual or (self._testMethodName == 'test_supplied_mp3' and index in (4,6)))

    def test_supplied_mp3(self):
        from hashlib import sha256
        self.page.evaluate('Promise.all(Object.values(recordedEffects).map(r => r.ready))')
        files = {"bankrupt":"iflas-1.mp3", "pass":"pas_vUpGBiB.mp3"}
        self.assertCountEqual([r.url for r in self.mp3],[self.base+name for name in files.values()])
        for response in self.mp3:
            name=response.url.split('/')[-1]
            self.assertEqual(response.status,200)
            self.assertIn(response.headers['content-type'].split(';')[0], ('audio/mpeg', 'audio/mp3'))
            data=response.body()
            self.assertEqual(data,(ROOT / 'docs' / 'test' / name).read_bytes())
            print(name, response.status, response.headers['content-type'],len(data),sha256(data).hexdigest(),flush=True)
        info=self.page.evaluate('''async files => {
          const signals = {}
          const decoder = new OfflineAudioContext(1,1,44100)
          for (const [key,name] of Object.entries(files)){
            const original = await decoder.decodeAudioData(await (await fetch(name)).arrayBuffer())
            const decoded = recordedEffects[key].buffer
            let peak = 0, same = decoded.length === original.length
            for (let c=0;c<decoded.numberOfChannels;c++){
                const pcm = decoded.getChannelData(c), reference=original.getChannelData(c)
                for(let i=0;i<pcm.length;i++){
                    peak=Math.max(peak,Math.abs(pcm[i]))
                    same &&= pcm[i] === reference[i]
                }
            }
            signals[key]=[same, decoded.duration, peak, peak*masterVolume()]
          }
          return signals
        }''',files)
        print(info, flush=True)
        for same,duration,peak,mixed in info.values():
            self.assertTrue(same and duration>0 and 0<mixed<0.5)
        self.verify_recordings()

    def test_public_mobile_game(self):
        mobile=self.browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        self.addCleanup(mobile.context.close)
        mobile.on('pageerror',lambda e:self.errors.append(str(e)))
        mobile.on('response',lambda r:self.errors.append((r.url,r.status)) if r.status>=400 else None)
        self.assertEqual(mobile.goto(self.base).status,200)
        self.assertTrue(mobile.evaluate('document.documentElement.scrollWidth===390 && currentPuzzlePool().length===490'))
        question=mobile.evaluate('currentPuzzle().answer')
        mobile.get_by_role("button",name="Harf Aç",exact=True).tap()
        self.assertTrue(mobile.evaluate("guessed.length===1"))
        mobile.reload()
        self.assertEqual(mobile.evaluate('[currentPuzzle().answer,guessed.length]'),[question,1])
        mobile.locator('#solve-input').fill(question)
        mobile.get_by_role("button",name="Tahmin Et",exact=True).tap()
        self.assertTrue(mobile.evaluate("puzzleSolved && scores[0].total===500"))
        mobile.locator('.wheel-spin-action').tap()
        self.assertNotEqual(mobile.evaluate('currentPuzzle().answer'),question)
        self.assertTrue(mobile.evaluate("activePlayer===1 && scores[0].total===500 && document.documentElement.scrollWidth===390"))

if __name__ == "__main__":
    cases = [
        'test_protected_editors_and_clean_air',
        'test_host_names_last_confirm_only',
        'test_physical_keyboard_and_hint_boundaries',
        'test_update_nonce_cancel_and_resume',
        'test_legacy_double_resume_and_menu_upgrade',
        'test_distribution_and_no_coupling',
        'test_air_dimensions_at_all_breakpoints',
        'test_four_player_show_and_shared_final',
        'test_live_scores_popup_and_manual_end',
        'test_compact_capture_and_popup_preference',
        'test_public_mobile_game',
        'test_touch_tablet_fullscreen_both_orientations',
        'test_reopen_unsettled_transfer',
        'test_pause_close_resume_and_f5_timer',
        'test_plan_and_football_draw',
        'test_new_hints_and_football_names',
        'test_single_player_final_and_reduced_motion',
        'test_curated_broadcast_pool',
        'test_supplied_mp3',
        'test_special_result_explanations_and_no_timer_delay',
        'test_fullscreen_button_preserves_timer_score_sound_and_spin',
        'test_sfx_volume_unlock_mute_during_spin_and_persistence',
        'test_answer_enter_nfc_turkish_case_punctuation_and_round_lock',
        'test_double_vowel_and_penalty',
        'test_random_draws_exhaust_unique_pool_before_repeating',
        'test_48_seeded_seasons',
        'test_upgrade_personal_pool_without_losing_edits',
    ]
    suite = unittest.TestSuite(Published(name) for name in (sys.argv[1:] or cases))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
