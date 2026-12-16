# Arslan Turizm REST API

## Projenin amacı

Arslan Turizm REST API, Bartın çıkışlı kültür ve gezi turlarını JSON üzerinden yönetmek için hazırlanmış bir Flask uygulamasıdır. HTML/CSS arayüzü içermez. API; tur oluşturma, listeleme, arama, ayrıntı görüntüleme, güncelleme ve silme işlemlerini destekler.

## Hedef kullanıcı

API, Bartın çıkışlı kültür ve gezi turlarına katılmak isteyen 18–55 yaş aralığındaki bireysel yolcular ve öğrenciler için tasarlanmıştır.

## Proje yapısı

```text
.
├── app.py              # Flask uygulaması, endpoint'ler ve doğrulama
├── db.py               # SQLite bağlantısı ve şema başlatma yardımcıları
├── schema.sql          # turlar tablosu ve veritabanı kısıtları
├── requirements.txt    # Flask ve pytest bağımlılıkları
├── pytest.ini          # pytest import yolu ve test dizini ayarları
├── tests/
│   └── test_api.py     # pytest API ve iş kuralı testleri
├── README.md
└── TEST_NOTLARI.md
```

Uygulama çalıştırıldığında `arslan_turizm.db` SQLite dosyası varsayılan olarak proje dizininde oluşturulur. `ARSLAN_TURIZM_DB_PATH` ortam değişkeni ile başka bir dosya yolu belirtilebilir. Testler gerçek veritabanından bağımsız, geçici veritabanları kullanır.

## Kurulum ve çalıştırma

Python 3.11 veya üzeri gereklidir. Proje dizininde sanal ortam oluşturup bağımlılıkları yükleyin:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell'de sanal ortamı etkinleştirmek için:

```powershell
.venv\Scripts\Activate.ps1
```

Flask API sunucusunu başlatın:

```bash
python app.py
```

Sunucu başlarken veritabanı şemasını oluşturur ve veritabanı boşsa 10 örnek tur ekler. API varsayılan Flask geliştirme sunucusunda `http://127.0.0.1:5000` adresinde çalışır.

Testleri çalıştırın:

```bash
pytest -v
```

## İş kuralları

- Yalnızca Bartın–Ankara, İstanbul, Çanakkale, İzmir, Muğla, Antalya, Gaziantep, Mardin, Samsun ve Trabzon rotaları kabul edilir.
- Kontenjan 15–50 kişi arasında olmalıdır.
- Normal tur ücreti 1.300–5.000 TL arasında olmalıdır.
- Öğrenci ücreti istemciden alınmaz; API `round(normal_ucret * 0.65, 2)` ile hesaplar.
- Yaş sınırları `min_yas: 18` ve `max_yas: 55` olarak kaydedilir.

## Endpoint'ler

Tur oluşturma ve güncelleme isteklerinde JSON gövdesiyle birlikte `Content-Type: application/json` gönderilmelidir. API'nin içerikli yanıtları JSON biçimindedir; başarılı DELETE yanıtı `204` durumuyla gövdesiz döner.

| Metot | Endpoint | Açıklama | Başarılı durum |
|---|---|---|---:|
| `GET` | `/` | API adı, açıklaması ve endpoint listesini döndürür. | `200` |
| `GET` | `/api/turlar` | Tüm turları dizi olarak döndürür. | `200` |
| `GET` | `/api/turlar?q=ankara` | Rota adına göre büyük/küçük harf duyarsız arama yapar. Boş `q` tüm turları döndürür. | `200` |
| `GET` | `/api/turlar/<id>` | Belirtilen turun ayrıntılarını döndürür. | `200`; kayıt yoksa `404` |
| `POST` | `/api/turlar` | `rota`, `kontenjan`, `normal_ucret` ve `kalkis_tarihi` alanlarıyla tur oluşturur. Öğrenci ücretini API hesaplar. | `201`; hatalı girdi için `400` |
| `PUT` | `/api/turlar/<id>` | Tur bilgilerini günceller ve öğrenci ücretini yeniden hesaplar. | `200`; hatalı girdi için `400`, kayıt yoksa `404` |
| `DELETE` | `/api/turlar/<id>` | Turu siler. | `204`; kayıt yoksa `404` |

Hata yanıtları `{"hata": "Açıklayıcı mesaj"}` JSON biçimindedir.

## GitHub

GitHub deposu: [nrfsnarslan/arslan_turizm_bpr281](https://github.com/nrfsnarslan/arslan_turizm_bpr281)
