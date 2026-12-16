# Test Notları

## Zorunlu senaryolar

Testler `pytest` ve Flask test istemcisiyle, her senaryoda `tmp_path` altında oluşturulan izole SQLite veritabanında çalıştırılmıştır. Her test yeni bir geçici dosya kullandığından test öncesi tur tablosu boştur. Son çalıştırma: `pytest -v` — **21 test geçti**.

| Test | Girdi / işlem | Beklenen sonuç | Gerçekleşen sonuç | Durum |
|---|---|---|---|---|
| T1 | Boş veritabanında `GET /api/turlar` | `200`, JSON boş dizi `[]` | `200`, yanıt `[]` | Geçti |
| T2 | `Bartın – Ankara`, kontenjan `30`, normal ücret `1500`, kalkış `2027-01-15` ile `POST /api/turlar` | `201`; `id`, tüm tur alanları ve `ogrenci_ucret: 975.0` döner | `201`; alanlar eksiksiz, öğrenci ücreti `975.0` | Geçti |
| T3 | POST gövdesinden zorunlu `rota` alanını çıkar | `400`, `{"hata": "..."}` JSON yanıtı | `400`, yalnızca `hata` alanı içeren JSON yanıtı | Geçti |
| T4 | `GET /api/turlar/9999` | `404`, JSON hata mesajı | `404`, JSON hata mesajı | Geçti |
| T5 | Var olan turun kontenjanını `35`, ücretini `2000` yaparak PUT; ardından GET | `200`; yeni değerler ve `ogrenci_ucret: 1300.0` görünür | GET yanıtında kontenjan `35`, ücret `2000.0`, öğrenci ücreti `1300.0` | Geçti |
| T6 | Var olan turu DELETE et; ardından aynı ID için GET yap | DELETE `204`, sonraki GET `404` | DELETE `204`, sonraki GET `404` JSON hata yanıtı | Geçti |
| T7 | Ankara, İstanbul ve Samsun kayıtları ekle; `GET /api/turlar?q=aNkArA` ve `GET /api/turlar?q=` çağır | Karışık harfli arama yalnız Ankara'yı, boş arama tüm kayıtları döndürür | Arama yalnız Ankara'yı, boş arama üç kaydı döndürdü | Geçti |
| T8 | Birinci uygulama örneğinde tur oluştur; aynı SQLite dosyasıyla yeni uygulama örneği başlatıp GET yap | Uygulama yeniden başlatılınca kayıt korunur | Yeni uygulama örneğinde kayıt ve ayrıntısı bulundu | Geçti |
| T9 | Bozuk JSON (`{"rota":`) ile POST yap | `400` | `400`, JSON hata yanıtı | Geçti |
| T10 | `GET /` çağır | `200`; API adı ve tüm endpoint'ler döner | `200`; API adı ve altı method/path çifti doğrulandı | Geçti |

## Ek iş kuralı ve hata testleri

| Girdi / işlem | Beklenen sonuç | Gerçekleşen sonuç | Durum |
|---|---|---|---|
| Kontenjan `14` veya `51` ile POST | Her iki istek için `400` JSON hata | Her iki sınır dışı değer reddedildi | Geçti |
| Normal ücret `1299` veya `5001` ile POST | Her iki istek için `400` JSON hata | Her iki sınır dışı değer reddedildi | Geçti |
| `min_yas` için `17`/`19`, `max_yas` için `54`/`56` gönder | Her istek için `400` JSON hata | Yaş sınırından farklı değerlerin tümü reddedildi | Geçti |
| `Bartın – Bursa` rotasıyla POST | `400` JSON hata | İzin verilmeyen rota reddedildi | Geçti |
| `Content-Type: text/plain` ile POST | `400` JSON hata | JSON olmayan içerik türü reddedildi | Geçti |
| Örnek veri yüklemesini iki kez çağır; ardından tur listesini kontrol et | İlk yükleme 10 kayıt ekler, ikinci çağrı kayıt eklemez; fiyatlar, kontenjanlar ve yaş sınırları kurallara uyar | 10 farklı fiyat ve kontenjan; yaşlar 18–55; ikinci çağrıda 0 ek kayıt | Geçti |

## API işleyişi ve doğrulama açıklaması

### `POST /api/turlar` isteğinin adımları

1. Flask, istek işleyicisine girmeden önce veritabanı şemasının mevcut olmasını sağlar.
2. `create_tour()` fonksiyonu `_request_data()` çağrısıyla istek başlığını ve gövdesini doğrulatır.
3. Doğrulama başarılı olduğunda elde edilen temizlenmiş alanlar SQL parametreleriyle `turlar` tablosuna eklenir. İstemciden gelen `ogrenci_ucret` kullanılmaz; alan sunucu tarafında hesaplanır.
4. SQLite'ın oluşturduğu `id` (`lastrowid`) ile eklenen kayıt yeniden sorgulanır.
5. Tur nesnesi JSON yanıtına çevrilir ve `201 Created` durum koduyla istemciye gönderilir.
6. Veritabanı bağlam yöneticisi işlem başarılıysa commit eder; hata olursa rollback yapar ve bağlantıyı kapatır.

### Veri doğrulama ve öğrenci indirimi

`_request_data()` önce `Content-Type` değerinin `application/json` olduğunu kontrol eder. JSON bozuksa, JSON kökü nesne değilse veya zorunlu `rota`, `kontenjan`, `normal_ucret`, `kalkis_tarihi` alanlarından biri eksik/boşsa doğrulama hatası üretir. Bu hata merkezi Flask hata işleyicisi tarafından `400` ve `{"hata": "..."}` biçiminde yanıtlanır.

Rota, izin verilen 10 sabit rota listesiyle tam eşleşmelidir. Kontenjan bir boolean değil tam sayı olmalı ve 15–50 arasında kalmalıdır. Normal ücret sayısal olmalı ve 1.300–5.000 TL aralığında bulunmalıdır. İstek `min_yas` veya `max_yas` içerirse değerleri sırasıyla 18 ve 55 olmalıdır; başarılı kayıtta bu alanlar her durumda 18 ve 55 olarak atanır.

Başarılı doğrulamanın sonunda öğrenci ücreti `round(normal_ucret * 0.65, 2)` ifadesiyle hesaplanır. `0.65`, normal ücretin yüzde 65'ini (yani yüzde 35 indirim sonrasındaki tutarı) temsil eder. Fonksiyon veritabanına yazılabilecek doğrulanmış alanlardan yeni bir sözlük üretir; böylece istemci kaynaklı öğrenci ücreti veya yaş sınırı değerleri kayda taşınmaz.
