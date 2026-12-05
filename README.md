# ✈️ Havacılık Veritabanı Projesi (Aviation Database)

Bu proje, İstanbul Teknik Üniversitesi (İTÜ) Veritabanı Sistemleri dersi kapsamında geliştirilen; havacılık verilerinin (havalimanları, pistler, frekanslar, navigasyon araçları, bölgeler vb.) ilişkisel bir veritabanı (PostgreSQL) üzerinde tutulmasını, yönetilmesini, analiz edilmesini ve modüler bir terminal arayüzü (CLI) üzerinden kullanılmasını sağlayan tam kapsamlı bir veritabanı yönetim sistemidir.

## 👥 Proje Ekibi

| Öğrenci No | İsim Soyisim |
| :--- | :--- |
| 820240705 | Muhammed Abacı |
| 820230307 | Said Sezer |
| 820220712 | Muhammed Sait Alçın |
| 820230315 | Osman Nuri Akdeniz |
| 820220317 | Umut Şener |

## 📂 Proje Mimarisi ve Dizin Yapısı

Proje, **Katman Ayrımı (Separation of Concerns)** prensibiyle tasarlanmıştır: `cli/` katmanı yalnızca kullanıcı etkileşimi ve girdi doğrulamasından sorumludur (sıfır SQL); `backend/` katmanı ise yalnızca veritabanı sorgularını ve işlem yönetimini yürütür (sıfır `input()`).

```text
.
├── .github/
│   └── ISSUE_TEMPLATE/     # GitHub görev ve hata şablonları (bug.md, task.md)
├── backend/                # Veritabanı bağlantısı, CRUD yöneticileri (*_manager.py) ve analitik modüller (analytics_*.py)
├── cli/                    # Modüler terminal arayüzü alt menüleri (*_menu.py) ve ortak doğrulama araçları (utils.py)
├── data/                   # Veritabanına aktarılacak ham CSV dosyaları
├── sql_scripts/            # İskelet (01), kısıtlamalar (02) ve otomatik veri ekleme (03)
├── tests/                  # Birim, mock tabanlı CLI ve geçici tablo (TEMP TABLE) entegrasyon testleri
├── .gitignore              # Git takibi dışında bırakılan dosyalar (.env, venv/ vb.)
├── README.md               # Proje dokümantasyonu
├── docker-compose.yml      # PostgreSQL 15 Docker yapılandırması (Port: 54321:5432)
├── main.py                 # Ana CLI giriş noktası ve güvenli çıkış yönetimi
└── requirements.txt        # Python kütüphaneleri (psycopg2-binary, python-dotenv)
```

## 🚀 Kurulum ve Çalıştırma (Docker & Python)

Projeyi bilgisayarınızda ayağa kaldırmak için **Docker** ve **Python 3.9+** kurulu olmalıdır. Kök dizinde veritabanı şifrenizi barındıran bir `.env` dosyası (örneğin: `DB_PASSWORD=gizlisifre`) bulunması zorunludur.

### 1. Veritabanının Ayağa Kaldırılması
Terminali projenin ana dizininde açarak aşağıdaki komutu çalıştırın:
```bash
docker-compose up -d
```
*⚠️ Temiz Kurulum (Clean Install): Docker'ın güncel SQL dosyalarımızı otomatik okuyabilmesi için, projeyi GitHub'dan güncellediğinizde `docker-compose down -v` komutuyla eski hafızayı silip sistemi sıfırdan ayağa kaldırmalısınız.*

### 2. Python Sanal Ortam (venv) Kurulumu
Windows terminalinde sırasıyla şu komutları çalıştırarak izole ortamı kurun ve kütüphaneleri yükleyin:
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. CLI Uygulamasını Başlatma
Veritabanı ayakta ve sanal ortam aktifken kök dizinde uygulamayı başlatın:
```bash
python main.py
```

```text
=======================================================
  ✈️  HAVACILIK VERİTABANI YÖNETİM SİSTEMİ
=======================================================
1. Havalimanı İşlemleri (Airports)
2. Pist İşlemleri (Runways)
3. Navigasyon Cihazları (Navaids)
4. Bölge İşlemleri (Regions)
5. Frekans İşlemleri (Frequencies)
0. Çıkış
-------------------------------------------------------
Seçiminiz (0-5):
```

*(İstenirse herhangi bir alt menü `python -m cli.airports_menu` şeklinde bağımsız olarak da çalıştırılabilir.)*

## 💻 Modüler CLI Arayüzü, Hata Yönetimi ve Güvenlik

9. hafta kapsamında 7. hafta (CRUD) ve 8. hafta (Analitik) modüllerinin tamamı tek bir terminal uygulamasında birleştirilmiştir:

* **Sıfır SQL Politikası:** `cli/` klasöründe hiçbir SQL sorgusu veya `psycopg2` import'u yer almaz.
* **Savunmacı Girdi Doğrulama (`cli/utils.py`):** Ham `input()` yerine ortak `get_int_input()` ve `get_non_empty_input()` araçları kullanılır; harf/negatif sayı/boş girdi durumlarında uygulama çökmeden kullanıcıyı uyarır.
* **Güvenli Çıkış (Graceful Shutdown):** `main.py` en dış katmanda `KeyboardInterrupt` (`Ctrl+C`) ve `EOFError` sinyallerini yakalayarak yığın dökümü (traceback) göstermeden, veritabanı bağlantıları `finally` bloklarıyla kapanmış şekilde temiz çıkış yapar.

| CLI Modülü (`cli/`) | Ana Fonksiyon | Bağlanan Backend Modülleri | Öne Çıkan Özellikler |
| :--- | :--- | :--- | :--- |
| `airports_menu.py` | `airports_menu()` | `airports_manager`, `analytics_airports` | Referans şablon; varsayılan eşik (`default=50`) ve FK rollback testi. |
| `runways_menu.py` | `runways_menu()` | `runways_manager`, `analytics_runways` | 32-bit INT taşma koruması (`2147483647`), dinamik tablo hizalama ve mock'lu CLI testleri (`tests/test_runways_menu.py`). |
| `navaids_menu.py` | `navaids_menu()` | `navaids_manager`, `analytics_navaids` | Opsiyonel alanlar için `"-"` → SQL `NULL` dönüşümü ve kalan kayıt bildirimi. |
| `regions_menu.py` | `regions_menu()` | `regions_manager`, `analytics_regions` | Uzun adlar için `…` kırpma (`_fit`) ve dinamik kayıt sayacı. |
| `frequencies_menu.py` | `frequencies_menu()` | `airport_frequencies_manager`, `analytics_frequencies` | `math.isfinite()` ile `nan`/`inf` korumalı ondalık MHz doğrulayıcı ve virgül/nokta desteği. |

## 🧪 Tablo Yöneticileri (CRUD)

Takımımız, `backend` klasörü altındaki yöneticileri (manager) `%s` parametrik yapısıyla (SQL Injection koruması) kodlamış olup, tüm veri ekleme işlemlerinde `COMMIT`/`ROLLBACK` işlem güvenliği sağlanmıştır. Modülleri lokalde test etmek için modül bayrağını (`-m`) kullanabilirsiniz (örn: `python -m backend.airports_manager`).

| Veritabanı Tablosu | Python Yöneticisi | İşlemler (CRUD) | Kapsam ve Notlar |
| :--- | :--- | :--- | :--- |
| `airports` | `airports_manager.py` | SELECT, INSERT | Transaction güvenliği (`commit/rollback`) sağlandı. |
| `airport_comments` | `airport_comments_manager.py` | SELECT, INSERT | Tarih ekleme işleminde SQL `NOW()` fonksiyonu kullanıldı. |
| `airport_frequencies` | `airport_frequencies_manager.py` | SELECT, INSERT | Frekanslar tipe göre filtrelenip sıralandı. |
| `countries` | `countries_manager.py` | SELECT, INSERT | `chk_countries_continent` kısıtlaması için negatif testler yazıldı. |
| `navaids` | `navaids_manager.py` | SELECT, INSERT | Boş stringleri SQL `NULL` değerine çeviren `_empty_to_none` eklendi. |
| `regions` | `regions_manager.py` | SELECT, INSERT | `fk_regions_country` referans bütünlüğü rollback ile test edildi. |
| `runways` | `runways_manager.py` | SELECT, INSERT | Type Hinting ve spesifik `psycopg2.Error` hata yakalaması eklendi. |

## 📊 Analitik Sorgular ve Raporlama Modülleri

8. hafta kapsamında her ekip üyesi, sorumlu olduğu tablo grubu için çoklu tablo birleştirme (`JOIN`) ve kümeleme/filtreleme (`GROUP BY`, `HAVING`) raporları geliştirmiştir. Tüm analitik fonksiyonlarda SQL Injection'a karşı `%s` parametre bağlama ve kaynak sızıntısını (Connection Leak) önlemek için `try-except-finally` içerisinde `cursor.close()` / `conn.close()` standardı uygulanmıştır.

| Modül (`backend/`) | Derin JOIN Raporu | GROUP BY & HAVING Raporu | Öne Çıkan Teknik Detaylar |
| :--- | :--- | :--- | :--- |
| `analytics_airports.py` | Havalimanı koduna göre ülke ve bölge lokasyon haritası | 50'den fazla havalimanına sahip ülkeler | 3 tablolu `INNER JOIN` (`airports`, `countries`, `regions`). |
| `analytics_runways.py` | Eşik uzunluğun üzerindeki aydınlatmalı (`lighted=1`) pistler | 1000'den fazla pisti olan yüzey tipleri | `unittest` & `TEMP TABLE` tabanlı entegrasyon testleri eklendi. |
| `analytics_navaids.py` | Ülkeye göre navigasyon cihazları ve bağlı havalimanı | 100'den fazla kaydı olan cihaz tipleri (`DESC`) | Havalimanına bağlı olmayan cihazlar için `LEFT JOIN` ve `IS NOT NULL` filtresi. |
| `analytics_regions.py` | Kıta koduna göre bölgeler ve bağlı ülkeler | 100'den fazla havalimanı olan büyük bölgeler | Tekrar eden bölge adlarının çakışmaması için `r.code` ile gruplama ve SQLi testi. |
| `analytics_frequencies.py` | Frekans tipine göre havalimanı, MHz ve ülke listesi | 500'den fazla kaydı olan frekans tipleri | `LIMIT %s` desteği ve büyük/küçük harf duyarsız (`upper()`) filtreleme. |

### Otomatik Testleri Çalıştırma
Tüm birim ve CLI mock testlerini çalıştırmak için:
```bash
python -m unittest discover -s tests -v
```
*(Veritabanı entegrasyon testlerini de dahil etmek için PowerShell'de `$env:RUN_DB_TESTS="1"; python -m unittest discover -s tests -v` komutunu kullanabilirsiniz.)*

## 🔄 Takım İş Akışı (Git Flow & Pull Requests)

Projemizin bütünlüğünü korumak ve çakışmaları (Merge Conflict) önlemek amacıyla doğrudan `main` dalına kod göndermek (Push) **yasaklanmıştır.** Ekip üyelerinin şu adımları izlemesi gerekmektedir:

1. **Güncel Kodu Alma:** Çalışmaya başlamadan önce ana kodu güncelleyin.
   ```bash
   git checkout main
   git pull
   ```
2. **Görev Dalı (Branch) Açma:** Üzerinde çalışacağınız özellik için yeni bir dal açın.
   ```bash
   git checkout -b feat/add-tablo-adi
   ```
3. **Kodlama ve Test:** Değişikliklerinizi yapın ve Docker üzerinde lokal olarak test edin.
4. **Push ve PR:** Kodlarınızı kendi dalınıza pushlayın ve GitHub üzerinden bir **Pull Request (PR)** açın.
5. **Code Review:** Açılan PR, en az 1 yetkili (Reviewer) tarafından onaylandıktan (Approve) sonra `main` dalına birleştirilecektir (Merge).

## 📅 Proje Yol Haritası (Roadmap)

Projemizin 5. ile 10. haftalar arasındaki çevik (agile) geliştirme süreci aşağıdaki takvime göre yürütülmektedir:

- [x] **Hafta 5: Veritabanı İskeleti ve Veri Aktarımı** (`CREATE TABLE`).
- [x] **Hafta 6: İlişkisel Mimari ve Kısıtlamalar** (`ALTER TABLE`, Foreign Keys, UNIQUE).
- [x] **Hafta 7: Backend Entegrasyonu ve Temel CRUD** (Python `psycopg2`, Manager dosyaları).
- [x] **Hafta 8: Kompleks SQL Sorguları ve Analitik** (`JOIN`, `GROUP BY`, `HAVING`).
- [x] **Hafta 9: CLI Arayüzü, Hata Yönetimi ve Güvenlik** (`main.py`, `cli/` alt menüleri, `cli/utils.py`).
- [ ] **Hafta 10: Optimizasyon, Dokümantasyon ve Teslim.**