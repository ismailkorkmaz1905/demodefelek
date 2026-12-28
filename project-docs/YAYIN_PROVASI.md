# Demodefelek · Önder için yayın provası

[Oyunu aç](https://ismailkorkmaz1905.github.io/demodefelek/test/) · [Kurulumu aç](https://ismailkorkmaz1905.github.io/demodefelek/test/#setup) · [Puan penceresi](https://ismailkorkmaz1905.github.io/demodefelek/test/?skor=1)

Bu kılavuz [test sürümünü](https://github.com/ismailkorkmaz1905/demodefelek/pull/13) anlatır. Canlı ana sayfa önceki oyunu çalıştırıyor. Prova için normal bir Chrome ya da Edge penceresi kullan. Uygulama hesap istemiyor. Özel sorular, isimler ve puanlar aynı cihazın aynı tarayıcı profilinde kalıyor.

## Dört kişilik hızlı kurulum

1. Kamera sahnesi açıkken **Kurulum** ekranına gir. Aşağıdaki soru listesi cevapları içerir. Bu ekranı yayına vermemek için sahneyi oyun başladıktan sonra değiştir.
2. **4 yarışmacı**, **8 tur**, **Yalnız futbol** seç. Farklı temalar için istediğin kategorilerin kutularını da işaretle. **Kolaydan zora** seçeneği açılışta kolay, sonra orta, son turda zor sorulara öncelik verir. Havuz yetmezse önce kullanılmamış sorulardan seçer.
3. **Oyunu Aç** düğmesine bas. Yarışmacı adını değiştirmek için puan kartındaki ada tıkla. Ayarlar menüsünde sesi ve tam ekranı kontrol et. İlk kez kullanırken her iki kaydı da **Sesleri dene → Dinle** ile kontrol et.
4. **Çarkı Çevir** ile başla. Sonuç kapandıktan sonra harf hakkı varsa 30 saniye başlar. Konuşma uzayacaksa **⚙ → Sohbet molası** seç. Devam ettiğinde kalan saniyeler kullanılır. **⚙ → İpucu göster** ipucunu herkes için açar. Harf açmaz, puanı değiştirmez, süreyi durdurmaz.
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

24 eşit dilimin 16’sı 100 ile 1.000 arasında normal puan verir. İki İFLAS ve iki PAS ayrı ayrı %8,33 olasılıkla gelir. 2X, SERBEST HARF, RAKİPTEN 250 ve TEKRAR ÇEVİR birer dilimdir. 2X doğru sessiz harfin her tekrarı için 600 puan verir. Puan veren 17 dilimde, bir kez geçen doğru sessiz harfin ortalaması yaklaşık 406 puandır. Diğer yedi dilimde harf getirisi sıfır sayılırsa dönüş başına 287,5 puana iner. Bu hesap iflas, yanlış seçim, transfer ve kazanma ihtimalini içermez.

Biriken tur puanları yalnız kazanana geçtiğinden 500 puanlık bonus, henüz az sayıda harf açılmışken çözmeyi de değerli kılıyor. Sıfır puandaki yanlış çözümün bedeli yalnızca sıra kaybı. Sesli harf için önce çarkta seçim hakkı kazanmak gerekiyor. Özel SERBEST HARF dışında bedel 200 tur puanı. Prova sırasında uzun beklemeleri, süre aşımını ve sıfır puanda art arda tahminleri sayın. Bunlar akışı keserse çark öncesi sesli harf seçimi veya daha kısa bir sayaç ayrı bir provada değerlendirilebilir. Bu sürümde puan ve sıra kuralları korundu.

## Kayıt ve kurtarma

- F5 aynı sekmedeki turu geri getirir. Tarayıcıyı kapatıp açtıysan aynı profilde oyun bağlantısına girip **Kaldığın oyuna devam et** veya **Sonuçları göster** seç. Saklanan son saniyeden devam edilir. Dönüş yarıda kalmışsa seçilmiş dilim bir kez uygulanır. Efekt tekrar çalmaz.
- Oyunu tek sekmeden yönet. İkinci oyun sekmesi, gizli pencere, verilerin silinmesi veya tarayıcı depolamasının engellenmesi kayıt kaybına yol açabilir. Uyarı görürsen sekmeyi açık tut ve puanları ayrıca not et. Puan penceresi salt okunurdur.
- **Turu Yeniden Başlat** yalnız açık turu aynı soruyla sıfırlar. **Yeni Oyun** onayla tüm skorları ve geçmişi sıfırlar. Özel havuz ve oyuncu adları korunur. Kurulumdan geri dönmek için üstteki **Oyun** bağlantısını kullan.
- Mevcut bir hazır listeyi önceden düzenlediysen yeni kategoriler kendiliğinden eklenmez. **Yeni kategorileri listeme ekle** mevcut cevapları koruyarak eksik soruları ekler. **Varsayılan Cevaplara Dön** hazır listede yaptığın düzenlemeleri siler.

## Havuz ve format

490 etkin cevap var. Önceki 75 atasözü ve 75 deyim korundu. 100 futbol sorusu ve kalan sekiz kategorinin her birinde 30 cevap var. Yeni 340 soru için ayrı birer ipucu yazıldı. Eski sorularda ek ipucu yok. Zorluk dağılımı 163 kolay, 229 orta, 98 zor. Özel havuz ayrı.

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

[1920 × 1080 oyun](prova/oyun.jpg) · [Çark](prova/cark.jpg) · [Final](prova/final.jpg)

## Prova kaydı

GitHub Pages [397c9ec](https://github.com/ismailkorkmaz1905/demodefelek/commit/397c9ec54fdc88fc4c123588edfd4901aa829e95) sürümünde yalnız test sayfası yenilendi. Ana oyunun dosyaları [4ff748d](https://github.com/ismailkorkmaz1905/demodefelek/commit/4ff748dc6b696b92af2dd03451ec05c711594dfe) ile aynı. Testi geri almak gerekirse yalnızca `docs/test/index.html` dosyasının önceki sürümünü geri getir. Tarayıcıdaki özel kayıtları silme.

- Girişsiz test bağlantısında 20 Chromium kontrolü geçti. Aralarında dört kişilik sekiz tur, ortak birincilik, soru ekleme, eski havuzu koruma, tam ekran, iki ses kaydı ve ayrı puan penceresi var.
- Aynı profilde beş ayrı tarayıcı kapanışı ve açılışı sınandı. Dönüş, harf seçimi, sohbet molası, tur ödülü ve final geri geldi.
- 48 otomatik oyunda 768 tur boyunca puanlar ayrıca hesaplandı ve oyunla eşleşti. Simülasyon sıra ve puan kurallarını sınar. Gerçek oyuncu düşünme sürelerini ölçmez.
- Masaüstü Chromium ve dokunmatik ekran emülasyonu kullanıldı. Fiziksel Samsung tablet, Windows Chrome/Edge, gerçek OBS sahnesi, elektrik kesintisi ve canlı yayın yükü sınanmadı.
