# Demodefelek · Önder için yayın provası

[Oyunu aç](https://ismailkorkmaz1905.github.io/demodefelek/test/) · [Kurulumu aç](https://ismailkorkmaz1905.github.io/demodefelek/test/#setup) · [Puan penceresi](https://ismailkorkmaz1905.github.io/demodefelek/test/?skor=1)

Bu kılavuz [test sürümünü](https://github.com/ismailkorkmaz1905/demodefelek/pull/14) ve [klavye düzeltmesini](https://github.com/ismailkorkmaz1905/demodefelek/pull/15) anlatır. Canlı ana sayfa önceki oyunu çalıştırıyor. Prova için normal bir Chrome ya da Edge penceresi kullan. Uygulama hesap istemiyor. Özel sorular, isimler ve puanlar aynı cihazın aynı tarayıcı profilinde kalıyor.

## Dört kişilik hızlı kurulum

1. **⚙ → Yeni Oyun** ile kurulumu aç. İsimleri kontrol et. Cevaplar gizli başlar. Düzenlemek için önce yayın sahnesini değiştir, ardından **Göster** düğmesine basıp onayla. Listeyi kapatmak için **Gizle** seç. Hazır cevaplar sitenin kaynak kodunda görülebilir.
2. **4 yarışmacı**, **8 tur**, **Yalnız futbol** seç. Farklı temalar için istediğin kategorilerin kutularını da işaretle. **Kolaydan zora** seçeneği açılışta kolay, sonra orta, son turda zor sorulara öncelik verir. Havuz yetmezse önce kullanılmamış sorulardan seçer.
3. **Başlat** düğmesine bas. Kayıtlı bir oyunun yerine yenisini açmak için son onayı ver. Vazgeçersen **Kaldığın oyuna devam et** ile puanlarını koruyarak geri dön. Yarışmacı adını değiştirmek için puan kartındaki ada tıkla. Ayarlar menüsünde sesi ve tam ekranı kontrol et. İlk kez kullanırken her iki kaydı da **Sesleri dene → Dinle** ile kontrol et.
4. **Çarkı Çevir** ile başla. Sonuç kapandıktan sonra harf hakkı varsa 30 saniye başlar. Konuşma uzayacaksa **⚙ → Sohbet molası** seç. Devam ettiğinde kalan saniyeler kullanılır. **⚙ → İpucu göster** ipucunu herkes için açar. Harf açmaz, puanı değiştirmez, süreyi durdurmaz. İpucu her yeni soruda kapanır. Harf seçimi sırasında ekrana dokunabilir veya klavyeyi kullanabilirsin. Tahmin kutusuna yazarken kısayollar çalışmaz.
5. Çözülen turda kazananın birikmiş tur puanı ve 500 bonus toplamına eklenir. **Yeni Bulmaca** ile başlama sırası devreder. Bitmemiş bir soruyu değiştirirsen geçici puanlar silinir ve tur sayacı ilerlemez.
6. Herkes sonuna kadar oynar. En yüksek toplam kazanır. Eşit puanlılar aynı sırayı alır. **⚙ → Oyunu Bitir** onaydan sonra yalnız tamamlanmış turların puanlarını sayar. Finalden yeni oyun açmak da onay ister.

## OBS'de kamera üstü puanlar

**Tek oyun penceresi kullan.** Oyunu tarayıcıda açıp OBS'de Pencere Yakalama ile al. **⚙ → Kompakt görünüm** küçük alanda panoyu genişletir. Aşağıdaki görüntü 1000 × 650 pikselde, 150 puanlık çark sonucu ve üç doğru harfle alındı.

![Kompakt prova ekranı](prova/kompakt.jpg)

**⚙ → Puan penceresi** ile dört sabit kartı aç. OBS'de bu pencereyi bir kez yakala ve aynı kaynağı dört defa sahneye ekle. Her kopyada Alt tuşuyla kenarları kırparak tek bir kart bırak. Her kartı ilgili kameranın üzerine taşı. Alt boşluğu ve tarayıcı çerçevesini de kırp. Pencereyi küçültme. Sohbet ve kameralar OBS'de kalır.

![Puan kartları](prova/puan.jpg)

Örnekte tarayıcı içerik alanı 1200 × 165 piksel. Kartlar yaklaşık 291 × 109 piksel ve soldan 0, 303, 606, 909 pikselde başlıyor. Pencere boyutu veya yakınlaştırma değişirse kırpmayı yeniden kontrol et. Altın kenarlık sıradaki oyuncuyu gösterir. Toplam sütunu tur sırasında geçici puanı da içerir. Sıralama koltukları değiştirmez.

Ayrı puan penceresi sadece aynı site ve tarayıcı profilindeki oyun kaydını okur. OBS Tarayıcı Kaynağı kendi profilini kullanabilir. Chrome'da yönetilen oyunla otomatik eşleşeceğini varsayma. Ayrı puan penceresi kullanmayacaksan oyunun kendi dört kartı da ekranda kalır.

## Süre ve denge

Chromium'da altı kontrollü dönüşte düğmeye basılmasından sonucun kapanmasına kadar geçen süreler 7,98 / 8,86 / 9,26 / 10,29 / 11,25 / 11,64 saniyeydi. Ortalama 9,88 saniye. Tahmin her tur için 7–10 dönüş, dönüş başına 11–16 saniye karar süresi ve 40–65 saniye sunucu konuşması varsayar. Pas ve iflas karar süresini kısaltabilir. Molalar ve uzun bulmacalar süreyi uzatabilir.

| Tur | Yaklaşık süre | Dört kişide ilk sıra dağılımı |
|---|---|---|
| 5 | 16–27 dk | 2, 1, 1, 1 |
| **8** | **25–43 dk** | **2, 2, 2, 2** |
| 12 | 37–65 dk | 3, 3, 3, 3 |
| 20 | 62–108 dk | 5, 5, 5, 5 |

Bu dağılım, tur ortasında soru değiştirilmediğinde geçerli. İlk prova için sekiz turu öneriyoruz. Ekiple iki turu kronometreyle oyna, gerçek süreyi dörtle çarp. **Özel** seçeneğinde 1–50 arasında bir tam sayı girilebilir. Süre tahmini oyunu otomatik olarak bitirmez.

### Çark ve puan dengesi

24 eşit dilimin 16’sı 100 ile 1.000 arasında normal puan verir. İki İFLAS ve iki PAS ayrı ayrı %8,33 olasılıkla gelir. 600 PUAN, SERBEST HARF, RAKİPTEN 250 ve TEKRAR ÇEVİR birer dilimdir. Eski 2X diliminde doğru sessiz harf başına hesap hâlâ 300 × 2. Artık çarkta doğrudan 600 PUAN yazıyor. SERBEST HARF ile 200 tur puanın olmasa bile sesli harf seçebilirsin. Bu dilim doğru harf için puan vermez. Puan veren 17 dilimde, bir kez geçen doğru sessiz harfin ortalaması yaklaşık 406 puandır. Diğer yedi dilimde harf getirisi sıfır sayılırsa dönüş başına 287,5 puana iner. Bu hesap iflas, yanlış seçim, transfer ve kazanma ihtimalini içermez.

Biriken tur puanları yalnız kazanana geçtiğinden 500 puanlık bonus, henüz az sayıda harf açılmışken çözmeyi de değerli kılıyor. Sıfır puandaki yanlış çözümün bedeli yalnızca sıra kaybı. Sesli harf için önce çarkta seçim hakkı kazanmak gerekiyor. Özel SERBEST HARF dışında bedel 200 tur puanı. Prova sırasında uzun beklemeleri, süre aşımını ve sıfır puanda art arda tahminleri sayın. Bunlar akışı keserse çark öncesi sesli harf seçimi veya daha kısa bir sayaç ayrı bir provada değerlendirilebilir. Bu sürümde puan ve sıra kuralları korundu.

## Kayıt ve kurtarma

- F5 aynı sekmedeki turu geri getirir. Tarayıcıyı kapatıp açtıysan aynı profilde oyun bağlantısına girip **Kaldığın oyuna devam et** veya **Sonuçları göster** seç. Saklanan son saniyeden devam edilir. Dönüş yarıda kalmışsa seçilmiş dilim bir kez uygulanır. Efekt tekrar çalmaz.
- Oyunu tek sekmeden yönet. İkinci oyun sekmesi, gizli pencere, verilerin silinmesi veya tarayıcı depolamasının engellenmesi kayıt kaybına yol açabilir. Uyarı görürsen sekmeyi açık tut ve puanları ayrıca not et. Puan penceresi salt okunurdur.
- **Turu Yeniden Başlat** yalnız açık turu aynı soruyla sıfırlar. **Yeni Oyun** kurulumu açar. Yalnız **Başlat** sonrasındaki onay skorları ve geçmişi sıfırlar. Özel havuz korunur. Kurulumdan **⚙ → Oyun** ile geri dönebilirsin.
- **⚙ → Sürümü güncelle** aynı sekmede kayıt kontrolü yapıp onayla yeni bir adres parametresiyle yükler. Önce yazdıklarını kaydet ve açık sayaç varsa sohbet molası ver. Çark dönerken güncelleme yapılamaz. GitHub Pages dağıtımı bitmediyse aynı sürüm açılabilir. Sürüm bilgisi menüde ve kurulumda **Test · 28.12.2026 · 3** olarak görünür.
- Mevcut bir hazır listeyi önceden düzenlediysen yeni kategoriler kendiliğinden eklenmez. **Yeni kategorileri listeme ekle** mevcut cevapları koruyarak eksik soruları ekler. **Varsayılan Cevaplara Dön** hazır listede yaptığın düzenlemeleri siler.

## Havuz ve format

Her çekilişte önce uygun kategorilerden biri, sonra o kategorinin oynanmamış cevaplarından biri eşit olasılıkla seçilir. Böylece 100 soruluk futbol, 30 soruluk yemek kategorisinden daha sık gelmez. Tek tek bütün cevapların ilk çekilişteki şansları kategori büyüklüğüne göre farklıdır. Kota yoktur. Başka seçenek varsa aynı kategori arka arkaya gelmez. Bütün farklı cevaplar bitmeden soru tekrar edilmez. Kolaydan zora modunda öncelik o aşamanın sorularındadır.

490 etkin cevap var. Boşluklar, noktalama ve Türkçe büyük/küçük harf farkları ayıklandığında 490 farklı cevap kalıyor. Bu provada 17 cevap ve 38 ipucu yenilendi. Önceki 75 atasözü ve 75 deyim korundu. 100 futbol sorusu ve kalan sekiz kategorinin her birinde 30 cevap var. Yeni 340 soru için ayrı birer ipucu yazıldı. Eski sorularda ek ipucu yok. Zorluk dağılımı 163 kolay, 229 orta, 98 zor. Özel havuz ayrı.

| Konu | Örnekler |
|---|---|
| Futbol | Sergen Yalçın, Ricardo Quaresma, Metin Ali Feyyaz, Mauro Icardi, Şenol Güneş, Panenka penaltısı, Altın Ayakkabı |
| Meslek / Yer | Psikolog, Harita mühendisi, Ihlara Vadisi, Likya Yolu |
| Yemek / Hayvan ve doğa | Hünkâr Beğendi, Kayseri yağlaması, Kar leoparı, Kuzey ışıkları |
| Eşya / Ünlü isim | Gazoz açacağı, Su terazisi, Adile Naşit, Barış Manço |
| Film ve dizi / Günlük ifade | Şahsiyet, Neşeli Günler, Darısı başına, Çaylar benden |

Takım isimleri tek başına cevap olarak kullanılmadı. Kişilere atfedilen doğrulanmamış sözler eklenmedi. İpucu zorluğunu ekipçe ölçmek için beş futbol sorusunda ilk harf açılmadan ipucunu göster. Herkes hemen aynı cevaba gidiyorsa o ipucunu yumuşat. Gerçek dört oyuncuyla prova yapmadan zorluk tahminini kesin kabul etme.

## Başvurulan yayın kaynakları

- [Kanal D Arşiv – Hangi meslek?](https://www.youtube.com/watch?v=aJPfdUEjjk8) videosunun dizine alınmış başlık ve açıklamasında meslek tahmin edilen bir final var. [Show TV’nin format yazısı](https://www.showtv.com.tr/program/haber/1248549-efsane-geri-donuyor) üç yarışmacılı kelime bulmacasından söz ediyor. Burada dört katılımcının da finale kadar oynaması korunuyor.
- [Kanal D 49. bölüm özeti](https://www.kanald.com.tr/carkifelek/ozetler/carkifelek-49-bolum-ozeti) farklı etapları ve bayrama özel karaokeyi anıyor. [Show TV sahne açıklaması](https://www.showtv.com.tr/programlar/sahne/carkifelek-carkifelekten-muhtesem-hediye/24028) telefon katılımını anlatıyor. Bu oyuna telefon, sohbet bağlantısı, izleyici puanı veya ek yarışma etabı eklenmedi. Sonraki provada yalnızca kısa bir final turunun tempoya etkisi değerlendirilebilir.
- [Kanal D 20 Haziran bölümü](https://www.kanald.com.tr/carkifelek/bolumler/carkifelek-20-06-2018), [Show TV 15. bölüm](https://www.showtv.com.tr/programlar/videolar/carkifelek-sezon-1-bolum-15-izle/24200) ve [50. bölüm](https://www.showtv.com.tr/programlar/videolar/carkifelek-sezon-1-bolum-50-izle/27307) sayfalarında erişilebilir transkript bulunamadı. TV toplam süreleri oyun hesabına katılmadı.
- [2010 bölümü](https://www.youtube.com/watch?v=3FRdSRY9fww) için yalnızca yayın başlığına erişilebildi. Diğer [birinci](https://www.youtube.com/watch?v=fGDFUHa-iLA) ve [ikinci](https://www.youtube.com/watch?v=Oh1kGmeQGIk) bölümde görüntü veya altyazı doğrulanamadı. [DemodeTV örnek yayınının](https://www.youtube.com/watch?v=et3EZqxMBoY) görüntüsüne erişilemediği için örnek yerleşim, sunucunun tarif ettiği OBS ihtiyacına göre hazırlandı.

[1920 × 1080 oyun](prova/oyun.jpg) · [1280 × 720](prova/720p.jpg) · [Yatay tablet](prova/yatay.jpg) · [Dikey tablet](prova/tablet.jpg) · [Telefon](prova/mobil.jpg) · [Çark](prova/cark.jpg) · [Final](prova/final.jpg)

## Son kontrol

| Durum | Sonuç |
|---|---|
| Tamamlandı | Dört kişilik oyun ve eşitlik, kurulum ve son onay, tek menü, Türkçe klavye, gizli cevap listesi, ipucu ve mola, 600 PUAN ve SERBEST HARF açıklamaları. |
| Tamamlandı | Tekrarsız çekiliş, eski kayıtla güncelleme, ayrı puan penceresi, büyük çark ve 16:9 yerleşim, Önder’in İFLAS ve PAS kayıtları. |
| Bilinçli olarak kapsam dışında | Kategori kotaları, yeni etaplar, seyirci katılımı, doğrulanmamış futbolcu sözleri ve ana sayfaya dağıtım. |
| Yerinde denenmeli | Yayın bilgisayarının OBS kırpması ve ses dengesi, fiziksel tablet ve gerçek ekiple ipuçlarının zorluğu. |

## Prova kaydı

GitHub Pages [d6f859c](https://github.com/ismailkorkmaz1905/demodefelek/commit/d6f859cba47221db988a9473447ea8fb21c9531c) sürümünde ana oyuna göre yalnızca test sayfası farklı. Ana oyunun dosyaları [4ff748d](https://github.com/ismailkorkmaz1905/demodefelek/commit/4ff748dc6b696b92af2dd03451ec05c711594dfe) ile aynı. Testi geri almak gerekirse yalnızca `docs/test/index.html` dosyasının [397c9ec sürümünü](https://github.com/ismailkorkmaz1905/demodefelek/blob/397c9ec54fdc88fc4c123588edfd4901aa829e95/docs/test/index.html) geri getir. Tarayıcıdaki özel kayıtları silme.

- İlk toplu provada ad alanının geç odaklanması hızlı Escape komutunun kaybolmasına yol açabildi. Tıklamadan hemen sonra Escape gönderen otomatik kontrolle bu hatayı tekrarladık. Ad alanı artık aynı anda odaklanıyor.
- Yerelde 83 farklı tarayıcı kontrolü düzeltme sonrası tekrarlar dahil geçti.
- Çarkın sol panele oranı 1920 × 1080 ekranda %83,8 ve 1280 × 720 ekranda %84,8 ölçüldü. Tur Bilgisi ve dört kart açık kaldı. Küçük telefonlarda aşağı kaydırma gerekir.
- Sabit tohumla 240 bin çekilişte dilim başına 9.859–10.222 sonuç, 22 bin ilk soruda kategori başına 1.933–2.058 sonuç geldi. Ardışık dilimler ve dilim ile kategori arasındaki ilişki de sınandı. Bu örneklemde belirgin sapma görülmedi.
- GitHub test sayfasındaki [cbe979f](https://github.com/ismailkorkmaz1905/demodefelek/commit/cbe979fdd264c6a8cc091b05835ea224fb3f1d57) provası dört hızlı ve 16 normal turu iki saatlik sanal zamana yaydı. Tarayıcıda yaklaşık 153 saniyede tamamlandı. Bu senaryoda ses kapalıydı ve animasyon beklemeleri hızlandırıldı. Sesler ve çark animasyonu ayrıca test edildi. Dört kişi beşer kez başladı. 248 dönüşte 24 dilimin hepsi geldi. 20 ayrı soru, dört süre aşımı, iki sohbet molası ve altı yenileme denendi. Her tur sonunda hesaplanan puanlar oyun ve ayrı pencereyle karşılaştırıldı. Final toplamları koltuk sırasıyla 3.450, 4.400, 6.200 ve 2.300 oldu. Tur sonu ölçümlerinde sayfa en fazla 451 öğe, tarayıcı kaydı en fazla 8.527 karakter içerdi. Bu değerler tarayıcının toplam bellek tüketimini ölçmez.
- Eski test sürümünde 12 turluk futbol oyununun ikinci turunda çark dönerken sayfa yenilendi. Yeni sürüm ilk 500 puanı, sırayı ve ipucunu korudu. 600 PUAN sonucu tek kez işlendi.
- Son sürümün girişsiz test bağlantısında iki grup halinde çalıştırılan 27 Chromium kontrolünün tamamı geçti. Aralarında dört kişilik sekiz tur, ortak birincilik, soru ekleme, eski havuzu koruma, tam ekran, iki ses kaydı ve ayrı puan penceresi var.
- Aynı profilde beş ayrı tarayıcı kapanışı ve açılışı sınandı. Dönüş, harf seçimi, sohbet molası, tur ödülü ve final geri geldi.
- 48 otomatik oyunda 768 tur boyunca puanlar ayrıca hesaplandı ve oyunla eşleşti. Simülasyon sıra ve puan kurallarını sınar. Gerçek oyuncu düşünme sürelerini ölçmez.
- Masaüstü Chromium ve dokunmatik ekran emülasyonu kullanıldı. Fiziksel Samsung tablet, Windows Chrome/Edge, gerçek OBS sahnesi, elektrik kesintisi ve canlı yayın yükü sınanmadı.
