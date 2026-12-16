# Yapay Zeka Kullanim Kaydi (AI_NOTLARI.md)

## Kullanilan Araclar
- GitHub Copilot / Yapay Zeka Asistani (VS Code / Codespaces)

## Prompt Kayitlari

### 1. Plan ve Endpoint Tasarimi
- **Tarih:** 2026-12-16
- **Kullanilan Arac:** Yapay Zeka Asistani
- **Amac:** Arslan Turizm icin REST API mimarisini, dosya yapisini, endpoint'leri ve is kurallarini planlamak.
- **Promptun Tam Metni:** Python 3.11+ ve Flask kullanarak "Arslan Turizm" firmasi icin bir REST API projesi gelistirecegim. Proje tamamen JSON tabanli olacak, arayuz (HTML/CSS) olmayacak. Kaynak adi "turlar", rotalar 10 sehir (Bartin - Ankara, Istanbul, Canakkale, Izmir, Mugla, Antalya, Gaziantep, Mardin, Samsun, Trabzon), kontenjan 15-50, normal ucret 1300-5000 TL, ogrenci indirimi %35, yas siniri 18-55 olmali. GET /, GET/POST/PUT/DELETE /api/turlar ve arama (?q=) endpoint'lerini ve requirements.txt yapisini olustur.
- **Alinan Yanitin Ozeti:** Dosya yapisi, HTTP durum kodlari ve is kurallarina uygun endpoint plani olusturuldu.
- **Karar ve Gerekce:** Kabul edildi ve degistirildi; proje adi, 10 rota listesi, %35 ogrenci indirimi ve 18-55 yas kurali sartnameye uyarlandi.

### 2. Veritabani Semasi ve Baglantisi
- **Tarih:** 2026-12-16
- **Kullanilan Arac:** Yapay Zeka Asistani
- **Amac:** SQLite semasini (`schema.sql`) ve ayri test veritabani destekli baglanti katmanini (`db.py`) kurmak.
- **Promptun Tam Metni:** Arslan Turizm REST API projesi icin schema.sql ve db.py dosyalarini yaz. turlar tablosunda id, rota, kontenjan, normal_ucret, ogrenci_ucret, min_yas, max_yas, kalkis_tarihi ve olusturma alanlari bulunsun. db.py disaridan veritabani yolu alabilsin, baglantilari duzgun kapatsin ve sqlite3.Row kullansin.
- **Alinan Yanitin Ozeti:** SQLite semasi ve veritabani yolu yapilandirilabilir baglanti yardimcilari uretildi.
- **Karar ve Gerekce:** Kabul edildi; testlerin gercek veritabanindan izole calismasi icin ortam/yapilandirma destegi korundu.

### 3. Dogrulama ve Hata Yonetimi (`app.py`)
- **Tarih:** 2026-12-16
- **Kullanilan Arac:** Yapay Zeka Asistani
- **Amac:** CRUD rotalarini, 10 rota/kontenjan/fiyat/yas dogrulamalarini, %35 ogrenci indirimini ve JSON hata yanitlarini eklemek.
- **Promptun Tam Metni:** app.py dosyasini yaz. Sadece tanimli 10 rotayi kabul et, kontenjani 15-50, normal ucreti 1300-5000 TL ve yasi 18-55 arasinda dogrula, ogrenci_ucret alanini normal_ucret * 0.65 ile otomatik hesapla, ?q= ile rota aramasi yap ve tum hatalari JSON (400/404) dondur.
- **Alinan Yanitin Ozeti:** Tum CRUD uclari, dogrulama fonksiyonlari, otomatik %35 ogrenci indirimi ve JSON hata yakalayicilari eklendi.
- **Karar ve Gerekce:** Degistirilerek kabul edildi; sunucu portu 8000 olarak ayarlandi ve ornek veri yukleme adimi eklendi.

### 4. Rota Fiyatlandirma ve Ornek Veriler
- **Tarih:** 2026-12-16
- **Kullanilan Arac:** Yapay Zeka Asistani
- **Amac:** 10 rota icin mesafeye gore farkli, 1300-5000 TL araliginda rekabetci fiyatlar ve kontenjanlar belirlemek.
- **Promptun Tam Metni:** Arslan Turizm'in 10 rotasi icin piyasa fiyatlarinin biraz altinda, 1300-5000 TL arasinda her il icin farkli normal ucretler, 15-50 arasi kontenjanlar ve %35 indirimli ogrenci ucretleri olustur.
- **Alinan Yanitin Ozeti:** Yakin, orta ve uzak mesafe gruplarina gore farklilastirilmis fiyat ve kontenjan listesi hazirlandi.
- **Karar ve Gerekce:** Kabul edildi; tum degerlerin 1300-5000 TL ve 15-50 kontenjan sinirlari icinde kaldigi dogrulandi.

### 5. Otomatik Testler (`tests/test_api.py`)
- **Tarih:** 2026-12-16
- **Kullanilan Arac:** Yapay Zeka Asistani
- **Amac:** T1-T10 testlerini ve is kurallarini izole test veritabaniyla calistiran pytest testlerini yazmak.
- **Promptun Tam Metni:** tests/test_api.py icin pytest testleri yaz. tmp_path ile ayri test veritabani kullan; T1-T10 senaryolarini ve kontenjan, ucret, yas siniri ile gecersiz rota 400 testlerini kapsa.
- **Alinan Yanitin Ozeti:** Izole veritabani kullanan ve T1-T10 dahil tum kurallari dogrulayan pytest testleri olusturuldu.
- **Karar ve Gerekce:** Kabul edildi; pytest -v calistirildiginda 21 testin tamami gecti.

## Kod Aciklamalari (Kendi Sozlerimle)

### 1. Route Fonksiyonu (`app.py` - `POST /api/turlar` rotasi)
Istemciden gelen JSON verisini okur, eksik veya hatali alanlari kontrol eder ve kurallar uygunsa ogrenci ucretini hesaplayip kaydi SQLite veritabanina ekleyerek 201 durum kodu ile JSON dondurur.

### 2. Dogrulama ve Fiyat Kurali (`app.py` - rota, kontenjan, ucret, yas ve %35 indirim kontrolu)
Rotanin tanimli 10 sehir listesinde oldugunu, kontenjanin 15-50, normal ucretin 1300-5000 TL ve yas sinirinin 18-55 araliginda bulundugunu denetler; uygunsuzlukta 400 dondurur, gecerliyse ogrenci ucretini normal ucretin %35 eksigi olarak hesaplar.
