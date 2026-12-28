# Demodefelek

Demodefelek, host kontrollü Türkçe kelime-çark oyunudur.

Canlı yayında host tek ekranı kontrol eder. Yarışmacılar uygulamaya bağlanmaz. Yayıncı, OBS üzerinden static sayfayı ve gerekiyorsa harici kamera kaynaklarını yayına alır.

[Dört yarışmacıyla yayın provası, OBS yerleşimi ve süre tablosu](project-docs/YAYIN_PROVASI.md)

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

Test sürümü tarayıcı sekmesinde, ⚙ menüsünde ve kurulumda belirtilir. Oyun alanında sürüm yazısı bulunmaz. Bu sayfa kayıtları `demodefelek.test.` önekiyle ayırır. Canlı oyundaki soruları ve oyuncu adlarını değiştirmez.

Test sürümünü güncellemek için kök dizinde `python scripts/build_test_page.py` çalıştır. Bu komut `docs/test/index.html` dosyasını üretir ve `docs/` altındaki özgün İFLAS ve PAS kayıtlarını `docs/test/` klasörüne kopyalar. Kayıt yüklenemezse mevcut stüdyo efekti çalar. Test yayını için ayrı bir dalda yalnızca `docs/test/` içeriğini kapsayan PR kullan. Ana oyundaki değişiklikler için ayrıca üretim onayı gerekir.

## Tarayıcı testleri

Proje kökünde Python 3 ve Chromium ile çalıştırılır. Bu araçlar yalnızca test için gereklidir.

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/test_broadcast.py
```

Dağıtımdan sonra giriş gerektirmeyen test bağlantısını geçici ve ayrı tarayıcı profillerinde doğrulamak için aşağıdaki kontrolleri çalıştır.

```bash
python tests/check_pages.py
python tests/check_relaunch.py https://ismailkorkmaz1905.github.io/demodefelek/test/
python tests/check_upgrade.py https://ismailkorkmaz1905.github.io/demodefelek/test/
python tests/check_long_show.py https://ismailkorkmaz1905.github.io/demodefelek/test/
```

Geçiş testi Git geçmişindeki `397c9ec` sayfasını yalnız ilk yüklemede kullanır. Ardından tarayıcının yenileme komutuyla yayımlanmış sürümü yükler. Uzun prova, iki saatlik sanal zamanı tarayıcıda hızlandırır. Gerçek zamanlı donanım veya ses dayanıklılığını ölçmez.

Yerel testler bir HTTP sunucusu başlatır ve her senaryo için yeni bir tarayıcı profili kullanır. Kurulu Chromium bulunursa onu seçer. Başka bir çalıştırılabilir dosya için `CHROMIUM` ortam değişkenini kullanabilirsin.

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

Standart havuzda 75 atasözü, 75 deyim, 100 futbol sorusu ve sekiz farklı kategoride otuzar soru bulunur. 490 etkin sorunun 163’ü kolay, 229’u orta ve 98’i zor. Kurulumdan en az bir kategori ve 1–50 tur seç. Yalnızca futbol için **Yalnız futbol** düğmesini kullan. Oyun her cevabı bir kez seçtikten sonra yeni bir döngüye geçer. Birden fazla seçenek varsa son cevap art arda gelmez.

Daha önce düzenlenip kaydedilmiş hazır listeler güncellemeyle değişmez. **Yeni kategorileri listeme ekle** ile önceki listene yeni temaları ekleyebilirsin. **Varsayılan Cevaplara Dön** seçeneği hazır liste üzerindeki değişiklikleri siler ve 490 soruyu getirir. Özel havuza eklediğin ayrı sorular korunur.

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

Kurulumda **Sorular ve cevaplar → Göster** seçilip onaylandıktan sonra hazır ve özel sorular düzenlenebilir. Liste her açılışta ve sayfa yenilenince gizlenir. Bu yalnızca yayın sırasında yanlışlıkla göstermeyi önler. Hazır cevaplara sayfa kaynağından erişilebilir. Kaydetme localStorage içinde `version`, `updatedAt` ve `puzzles` alanlarıyla saklanır.

Yeni cevaplarda 2–70 harf ve en fazla 180 karakter kullan. Çözümde boşluklar ve noktalama göz ardı edilir. I/ı ve İ/i ayrı harflerdir. Hazır listeyi kaydetmek için **Cevapları Kaydet** düğmesine bas. Özel havuzdaki soruların her biri kendi **Kaydet** düğmesiyle güncellenir.

CSV dosyasını UTF-8 ve virgülle ayrılmış olarak hazırla. İçinde virgül bulunan alanları çift tırnağa al. Geçerli satır varsa onaydan sonra özel havuz bu satırlarla değiştirilir. Boş veya tüm satırları geçersiz dosya eski havuzu korur. **Son kaydı geri al** yalnızca son soru değişikliğini aynı sayfa oturumunda geri alır. JSON dışa aktarımı arşiv içindir. Uygulama içeri aktarımda CSV kabul eder.

Oyuncu adları, soru listeleri ve havuz tercihleri yenilemeden sonra korunur. Aynı sekmeyi yenilediğinde geçerli tur, puanlar, sıra, açılan harfler, kalan saniye ve son 100 olay oturum kaydından geri alınır. Dönüş sırasında yenileme, seçilmiş dilimi bir kez uygular. Tarayıcıyı kapattıktan sonra aynı profilde oyun sayfasını açıp kayıtlı oyuna dönebilir veya final sıralamasını görebilirsin. Gizli pencere, tarayıcı verilerini temizleme veya profil değiştirme durumunda bu kayıt kullanılamayabilir. Depolama engelliyse uyarı gösterilir. Yayında otomatik yenilemeyi kapalı tut. Kurulumdayken sayaç durur. **⚙ → Oyun** veya **Kaldığın oyuna devam et** ile tura dön.

Çark 24 eşit dilimden seçer. Soru seçiminde önce uygun kategoriler, sonra o kategoride kalan cevaplar eşit şans alır. Alternatif varsa bir önceki kategori bekler. **Kolaydan zora** açıkken önce o aşamadaki kullanılmamış sorulara bakılır. Kategori başına kota yoktur. Oynanabilir farklı cevapların tamamı tüketilene kadar hiçbiri tekrarlanmaz. Havuz yenilendiğinde veya yeni oyun açıldığında, seçenek varsa son sorudan farklı bir soruyla başlanır. Tek soru varsa aynı soru tekrar kullanılabilir.

- **Yeni Bulmaca** sonraki soruya geçer. Yalnızca geçici tur puanları silinir. İlk oyuncu değişir. Yalnız çözülmüş sorular tur sayılır.
- **⚙ Ayarlar → Turu Yeniden Başlat** aynı soruyu aynı başlangıç oyuncusuyla açar. Açılan harfler, yanlışlar, geçici puanlar, süre ve çark sıfırlanır. Geçmiş ve kalıcı puanlar korunur. Biten tura uygulanamaz.
- **⚙ → Yeni Oyun** kurulum ekranını açar. Oyuncu adlarını, kategorileri ve tur sayısını ayarla. **Başlat** ile mevcut oyunun değiştirilmesini onaylayınca puanlar ve geçmiş temizlenir. Özel havuz ve ses tercihleri korunur.
- **⚙ → Sürümü güncelle** onaydan sonra aynı sekmede kayıtları kontrol eder ve adresi yeni bir sürüm parametresiyle açar. GitHub Pages dağıtımı bitmediyse önceki sürüm gelebilir. Kaydedilmemiş düzenlemeler ve henüz gönderilmemiş tahmin kaybolur. Önce sohbet molası ver ve düzenlemeleri kaydet.
- Fiziksel klavye harf hakkı açıkken Türkçe harfleri seçer. Metin kutusu, ayarlar veya ad düzenleme açıkken ve tuş basılı tutulduğunda ek harf seçilmez.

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

Sağ üstte **⚙ Ayarlar** simgesinden efekt düzeyini ayarla veya sesi kapat. **Sesleri dene** listesinden bir efekt seçip **Dinle** düğmesine bas. Önizleme puanları değiştirmez. Menüyü dışarı dokunarak veya Esc ile kapat. Aktif tur sırasında ayarlar menüsü süreyi durdurmaz. Başlangıç değeri %45. Dönüş sırasında da sesi kapatıp açabilirsin. Tarayıcı ilk etkileşime kadar ses çalmayabilir. OBS'de **Etkileşim** üzerinden prova yap. Tarayıcı ses desteği olmadığında oyun sessiz çalışır. Ses tercihi tarayıcıda saklanır. İFLAS, PAS, 600 PUAN, SERBEST HARF, TEKRAR ÇEVİR ve RAKİPTEN 250 ayrı sesler kullanır. Puanlı harfte yalnız puan efekti, turu kapatan harfte yalnız kazanma efekti duyulur. Son beş saniyedeki kısa uyarılardan sonra süre bitişi ayrı bir sesle bildirilir.

Tablette bağlantıyı Chrome'da doğrudan aç. Sağ üstte **⚙ Ayarlar** menüsünü açıp **⛶ Tam ekran** düğmesine dokun. Çıkmak için **Tam ekrandan çık** düğmesini veya Android'in geri hareketini kullan. Fullscreen API izni tarayıcıya bağlıdır. OBS tarayıcı kaynağı zaten kendi alanını doldurduğu için ayrıca tam ekranı açmak gerekmez.

## OBS ile puanları ayırma

Ana oyunda **⚙ → Puan penceresi** ile salt okunur kartları aç. İki pencereyi aynı tarayıcı profilinde tut. OBS Pencere Yakalama ile her kartı ilgili kameraya göre kırp. OBS Tarayıcı Kaynağı, başka bir tarayıcının kayıtlarını paylaşmayabilir.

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
