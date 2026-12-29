# Demodefelek

Demodefelek, host kontrollü Türkçe kelime-çark oyunudur.

Canlı yayında host tek ekranı kontrol eder. Yarışmacılar uygulamaya bağlanmaz. Yayıncı, OBS üzerinden static sayfayı ve gerekiyorsa harici kamera kaynaklarını yayına alır.

## Proje Yapısı

Demodefelek static-only production yapısı kullanır.

Aktif kaynak:

```text
static-demo/
```

GitHub Pages çıktısı:

```text
docs/
```

Production deploy için build gerekmez. GitHub Pages `/docs` klasörünü servis eder.

## Local Çalıştırma

Static demo:

```bat
cd static-demo
python -m http.server 5173
```

Local URL:

```text
http://localhost:5173
```

Production preview:

```bat
cd docs
python -m http.server 5174
```

Preview URL:

```text
http://localhost:5174
```

## GitHub Pages

GitHub Pages ayarı:

```text
Repository > Settings > Pages
Source: Deploy from a branch
Branch: main
Folder: /docs
```

Production URL:

```text
https://ismailkorkmaz1905.github.io/demodefelek/
```

Test URL:

```text
https://ismailkorkmaz1905.github.io/demodefelek/test/
```

Test ekranında üstte **Demodefelek · Test** yazar. Bu sayfa kayıtları `demodefelek.test.` önekiyle ayırır. Canlı oyundaki soruları ve oyuncu adlarını değiştirmez.

Test sürümünü güncellemek için kök dizinde `python scripts/build_test_page.py` çalıştır. Bu komut `docs/test/index.html` dosyasını üretir ve `docs/` altındaki özgün İFLAS ve PAS kayıtlarını ve `sesler/` içeriğini `docs/test/` klasörüne kopyalar. Kayıt yüklenemezse mevcut stüdyo efekti çalar. Test yayını için ayrı bir dalda yalnızca `docs/test/` içeriğini kapsayan PR kullan. Ana oyundaki değişiklikler için ayrıca üretim onayı gerekir.

## Tarayıcı testleri

Proje kökünde Python 3 ile bir kez kurun.

```bash
python -m pip install "playwright>=1.38"
python -m playwright install chromium
```

**Yayın öncesi hızlı prova** için `python tests/smoke.py` çalıştırın. Paket `docs/test/` kopyasını geçici yerel sunucuda açar. Her senaryo temiz bir Chromium oturumunda başlar. Kurulu başka bir Chromium için `CHROMIUM` ortam değişkenine çalıştırılabilir dosyanın yolunu verin.

- Oyunlar sabit tohumla oynanır. Kritik hamlelerde başlangıç puanı, soru veya sıradaki çekiliş sabitlenir. Puanı oyun hesaplar. Hata çıktısı senaryoyu ve varsa turu ya da dilimi gösterir.
- `python tests/smoke.py --stats` yalnızca rastgelelik kontrolünü çalıştırır. Gerçek çekiliş işleviyle 120.000 sonuç ve aynı diziden 60.000 örtüşmeyen çift alınır. Ki-kare eşikleri 24 dilim için 72, 576 çift için 780’dir. Bu tarama büyük sapmaları yakalar. Tek bir koşu adaleti kanıtlamaz.
- `python tests/smoke.py --published d0488e5` için örnekteki SHA yerine yayındaki test sürümünü yazın. Yerel HTML ile yayımdaki HTML eşleşmelidir. Etkileşimler yalnızca `/test/` üzerinde gerçekleşir. Canlıda ayrı oturumda sadece açılış kontrol edilir. `--stats` ile birlikte kullanılırsa yalnız test sayfası açılır.

Ses kontrolü tarayıcıdaki sinyali, puan penceresi kontrolü ikinci pencereyi sınar. Yayından önce gerçek cihazda ses çıkışını ve OBS yakalamasını da kontrol edin. Önceki geniş paket `python tests/test_broadcast.py` ile ayrı çalışır.

## Deploy Akışı

1. Değişiklikleri `static-demo/` içinde yap.
2. `docs/` çıktısını `static-demo/` ile senkron tut.
3. Local `docs` preview ile kontrol et.
4. Önce test sayfasını güncelle ve doğrudan test adresinde kontrol et.
5. Kullanıcı açıkça "Production'a pushla" demeden production remote'a push yapma.

Test için ayrı bir uzak depo gerekmez.

Production deploy:

```bash
git push origin main
```

## Aktif Dosyalar

```text
static-demo/index.html
static-demo/styles.css
static-demo/iflas-1.mp3
static-demo/pas_vUpGBiB.mp3
docs/index.html
docs/styles.css
docs/iflas-1.mp3
docs/pas_vUpGBiB.mp3
docs/test/
scripts/build_test_page.py
tests/test_broadcast.py
README.md
.gitignore
```

## Proje Dokümantasyonu

Yayın ve proje içi dokümantasyon dosyaları `project-docs/` altında tutulur.

```text
project-docs/BROADCAST_CHECKLIST.md
```

`docs/` klasörü yalnızca GitHub Pages public site çıktısı için kullanılır.

## Hazır sorular

Standart havuzda 75 atasözü ve 75 deyim bulunur. Zorluk dağılımı 50 kolay, 70 orta ve 30 zor sorudur. Oyun her cevabı bir kez seçtikten sonra yeni bir döngüye geçer. Birden fazla seçenek varsa son cevap art arda gelmez.

Daha önce düzenlenip kaydedilmiş hazır listeler güncellemeyle değişmez. **Varsayılan Cevaplara Dön** seçeneği hazır liste üzerindeki değişiklikleri siler ve 150 soruyu getirir. Özel havuza eklediğin ayrı sorular korunur.

## Özel Soru Havuzu

Host, Kurulum ekranından kendi sorularını ekleyebilir, listedeki özel soruları düzenleyebilir veya CSV dosyasıyla toplu soru yükleyebilir.

Desteklenen CSV kolonları:

```text
answer,category,title,speaker,difficulty
cevap,kategori,başlık,ipucu,konuşmacı,zorluk
```

Özel sorular ve havuz ayarları cihaz bazlı olarak tarayıcı localStorage içinde saklanır:

```text
demodefelek.customPuzzles.v1
demodefelek.customPuzzleSettings.v1
demodefelek.puzzleList.v1
```

Kurulum ekranındaki Bulmaca Cevapları bölümünde hazır cevaplar ve host tarafından eklenen cevaplar düzenlenebilir. Kaydetme localStorage içinde `version`, `updatedAt` ve `puzzles` alanlarıyla saklanır.

Yeni cevaplarda 2–70 harf ve en fazla 180 karakter kullan. Çözümde boşluklar ve noktalama göz ardı edilir. I/ı ve İ/i ayrı harflerdir. Hazır listeyi kaydetmek için **Cevapları Kaydet** düğmesine bas. Özel havuzdaki soruların her biri kendi **Kaydet** düğmesiyle güncellenir.

CSV dosyasını UTF-8 ve virgülle ayrılmış olarak hazırla. İçinde virgül bulunan alanları çift tırnağa al. Geçerli satır varsa onaydan sonra özel havuz bu satırlarla değiştirilir. Boş veya tüm satırları geçersiz dosya eski havuzu korur. **Son kaydı geri al** yalnızca son soru değişikliğini aynı sayfa oturumunda geri alır. JSON dışa aktarımı arşiv içindir. Uygulama içeri aktarımda CSV kabul eder.

Oyuncu adları, soru listeleri ve havuz tercihleri yenilemeden sonra korunur. Aynı sekmeyi yenilediğinde geçerli tur, puanlar, sıra, açılan harfler, kalan saniye ve son 100 olay oturum kaydından geri alınır. Dönüş sırasında yenileme, seçilmiş dilimi bir kez uygular. Sekme veya OBS kaynağı kapatılırsa oturum kaybolabilir. Depolama engelliyse uyarı gösterilir. Yayında otomatik yenilemeyi kapalı tut. Kurulumdayken sayaç durur. Üstteki **Oyun** bağlantısıyla tura dön veya **Oyunu Aç** ile yeni oyun başlat.

İlk soru rastgele belirlenir. Oynanabilir farklı cevapların tamamı tüketilene kadar hiçbiri tekrarlanmaz. Havuz yenilendiğinde veya yeni oyun açıldığında, seçenek varsa son sorudan farklı bir soruyla başlanır. Tek soru varsa aynı soru tekrar kullanılabilir.

- **Yeni Bulmaca** sonraki soruya geçer. Yalnızca geçici tur puanları silinir. İlk oyuncu değişir.
- **⚙ Ayarlar → Turu Yeniden Başlat** aynı soruyu aynı başlangıç oyuncusuyla açar. Açılan harfler, yanlışlar, geçici puanlar, süre ve çark sıfırlanır. Geçmiş ve kalıcı puanlar korunur. Biten tura uygulanamaz.
- **⚙ Ayarlar → Yeni Oyun** tüm puanları ve geçmişi temizler. Oyuncu adları, sorular, ses ve kurulum ayarları korunur. **Kurulum → Oyunu Aç** yeni oyuna seçili kurulum ayarlarını da uygular. Oyun başladıysa onay gerekir.

## Notlar

- Oyun host kontrollüdür.
- Yarışmacı sayısı 1-4 arasındadır.
- Yarışmacılar uygulamaya bağlanmaz.
- Backend gerekmez.
- Supabase gerekmez.
- Auth gerekmez.
- Oda kodu gerekmez.
- Build gerekmez.
- Static hosting ile çalışır.
- OBS Browser Source içinde URL olarak açılabilir.

## Çark ve ses

Çark dönüşte büyür, son dilimde kısa süre bekler ve küçük görünümüne döner. Sonuç **Son çark** satırında yeni dönüş veya yeni bulmacaya kadar kalır. Harf seçimi için süre, büyük çark kapandıktan sonra başlar.

**Ayarlar → Sesler** altında ana ses düzeyini ve tek tek efektleri ayarlayabilirsin. Başlangıç düzeyi %45’tir. Çark, PAS, İFLAS ve dört harf/cevap efekti başlangıçta açıktır. Diğerleri isteğe bağlıdır. **Dinle** ile bir sesi oyunda kapalı olsa bile deneyebilirsin. Ana ses kapalıysa önizleme de sessiz kalır. Menü açıkken süre işlemeye devam eder. Tercihler tarayıcıda saklanır.

Doğru harfte Tahta tokmak, yanlış harfte Kilit sesi, doğru cevapta Dijital çan, yanlış cevapta Çift ikaz çalar. Puan kazanma sesini ayrıca açarsan puanlı harfte doğru harf sesinin yerini alır. Son harfle tur kazanılırsa yalnızca kazanma sesi çalar. [Ses kaynakları ve lisanslar](docs/sesler/kaynaklar.json) dosyasında iki CC0 kaydın ve iki özgün efektin bilgileri bulunur.

Tablette bağlantıyı Chrome'da doğrudan aç. Sağ üstte **⚙ Ayarlar** menüsünü açıp **⛶ Tam ekran** düğmesine dokun. Çıkmak için **Tam ekrandan çık** düğmesini veya Android'in geri hareketini kullan. Fullscreen API izni tarayıcıya bağlıdır. OBS tarayıcı kaynağı zaten kendi alanını doldurduğu için ayrıca tam ekranı açmak gerekmez.

## OBS Browser Source

Local yayın testi:

```text
http://localhost:5173
```

GitHub Pages yayın:

```text
https://ismailkorkmaz1905.github.io/demodefelek/
```

Önerilen OBS ayarları:

- Width: 1920
- Height: 1080
- FPS: 60 veya 30
- Shutdown source when not visible: kapalı
- Refresh browser when scene becomes active: kapalı

Yarışmacı kamera görüntüleri uygulamanın parçası değildir. Yayıncı Discord veya başka kamera kaynaklarını OBS içinde ayrı source olarak ekler.
