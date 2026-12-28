# Demodefelek yayın kontrol listesi

## Yayından önce

- [ ] [Test sayfasında](https://ismailkorkmaz1905.github.io/demodefelek/test/) veya ayrı bir yerel profilde prova yap. Test sayfası canlı oyundan ayrı kayıtlar kullanır.
- [ ] Kullanılacak ekranda **⚙ → Yeni Oyun** ile kurulumu aç. Cevapları yalnız yayın dışındayken **Göster** ile açıp işin bitince **Gizle** ile kapat. OBS Browser Source kullanıyorsan **Etkileşim** üzerinden ayarla. Oyunu tek sekmeden yönet. Kamera üstü puanlar için [ayrı puan penceresini](YAYIN_PROVASI.md) aynı profilde aç.
- [ ] **Özel Soruları Dışa Aktar** ile JSON yedeğini al. Bu yedek yalnızca özel havuzu içerir. CSV kaynağını ve hazır listede yaptığın değişiklikleri ayrıca sakla.
- [ ] Cevapları kaydet. Özel soruların görünmesi için havuzu etkinleştir. Sadece kendi sorularınla oynamak için hazır havuzu kapatıp **Havuz Ayarlarını Kaydet** seçeneğini kullan.
- [ ] Yayın başlamadan önce yenile ve soru sayısını kontrol et. Ardından yarışmacı sayısını (1–4) seçip **Başlat** düğmesine bas. Oyuncu adına tıklayarak adı düzenle.
- [ ] 1920×1080, 30 veya 60 FPS kullan. OBS'de görünmezken kaynağı kapatma ve sahne etkinleştiğinde yenileme seçeneklerini kapalı tut.
- [ ] OBS önizlemesinde puanları, çarkı ve tahtayı kontrol et. Deneme kaydında çarkı, sayaç sesini ve konuşmayı birlikte dinle. **⚙ Ayarlar** menüsünde efekt seviyesini ayarla. **Sesleri dene** listesinden İFLAS ve yanlış cevap efektlerini sırayla dinle. Dönüş sırasında sessize alıp geri açmayı dene. Kamera ve mikrofon kaynaklarını ayrı kontrol et.
- [ ] Deneme turunda çark, harf tahmini, Harf Aç, Pas, Enter ile çözüm ve yeni bulmacayı dene. Prova bittiğinde **⚙ → Yeni Oyun** ile ayarları gözden geçir. **Başlat** düğmesinden sonra sıfırlamayı onayla. Yalnızca açık soruyu baştan almak için **Turu Yeniden Başlat** seçeneğini kullan.

## Yayın sırasında

- [ ] Kurulum ve doğru cevapları gizlemek için sahneyi değiştir. Tahmin alanına yazdıkların oyun ekranında görünür.
- [ ] **⚙ → Oyun** bağlantısı mevcut tura döner. **Başlat** son onayla kayıtlı oyunun yerine yeni oyunu başlatır. Aynı sekmede yenileme son oturum kaydını açar. Sekmeyi kapatırsan aynı profilde **Kaldığın oyuna devam et** seçeneğini kullan. Profil değişirse veya site verileri silinirse kayıt kaybolabilir. Tur sonlarında toplamları ayrıca not et.
- [ ] Hatalı silme, kayıt veya CSV değişiminden hemen sonra ilgili soru bölümünde **Son kaydı geri al** seçeneğini kullan. Yeni soru kaydı veya yenileme önceki geri alma fırsatını kaldırır.
- [ ] Depolama uyarısında açık sekmedeki taslakları kopyala. Eski kayıtları silme. Yayında kullanılan kaynağı yenileme.

## Sürüm geri alma

- [ ] Son çalışan sürümü ve soru yedeklerini yayından önce hazır tut. Sorun halinde yedek sahneye geç.
- [ ] Yayın bittikten sonra hatalı değişikliği ayrı bir dalda Git revert ile geri al. Hem kaynak hem Pages çıktısını doğrula, test ortamında prova yap ve üretim onayı al. Kod geri alma tarayıcıdaki kayıtları değiştirmez.
