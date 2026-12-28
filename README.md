<!-- Author: Muhammed Abacı -->
# ✈️ Havacılık Veritabanı Projesi (Aviation Database)

Bu proje, İstanbul Teknik Üniversitesi (İTÜ) Veritabanı Sistemleri dersi kapsamında geliştirilen; havacılık verilerinin (havalimanları, pistler, frekanslar, navigasyon cihazları, ülkeler, bölgeler ve yorumlar) ilişkisel bir veritabanı (PostgreSQL) üzerinde tutulmasını, yönetilmesini ve analiz edilmesini sağlayan tam kapsamlı bir veritabanı yönetim sistemidir.

## 👥 Proje Ekibi

| Öğrenci No | İsim Soyisim |
| :--- | :--- |
| 820240705 | Muhammed Abacı |
| 820230307 | Said Sezer |
| 820220712 | Muhammed Sait Alçın |
| 820230315 | Osman Nuri Akdeniz |
| 820220317 | Umut Şener |

## 📂 Proje Mimarisi ve Dizin Yapısı

Proje, **Katman Ayrımı (Separation of Concerns)** prensibiyle tasarlanmıştır: `backend/` katmanı arayüzden tamamen bağımsız olarak yalnızca veritabanı sorgularını, referans bütünlüğünü ve işlem yönetimini yürütür; Flask web arayüzü (`web/`, `templates/`) ve alternatif terminal arayüzü (`cli/`) bu modülleri doğrudan çağırır. Web ve CLI katmanlarında ham SQL veya `psycopg2` kodu yer almaz.

```text
.
├── .github/
│   └── ISSUE_TEMPLATE/     # GitHub görev ve hata şablonları (bug.md, task.md)
├── backend/                # Veritabanı bağlantısı, CRUD yöneticileri (*_manager.py) ve analitik modüller (analytics_*.py)
├── web/                    # Modüler Flask Blueprint'leri (*_bp.py)
├── templates/              # Bootstrap 5 tabanlı Jinja2 şablonları (base.html, index.html ve modül sayfaları)
├── cli/                    # Alternatif terminal arayüzü alt menüleri ve girdi doğrulama araçları
├── data/                   # Veritabanına aktarılacak ham CSV dosyaları
├── sql_scripts/            # İskelet (01), kısıtlamalar (02) ve otomatik veri ekleme (03)
├── report/                 # Final raporu (LaTeX kaynağı, görseller ve main.pdf)
├── tests/                  # Birim ve geçici tablo (TEMP TABLE) entegrasyon testleri
├── .gitignore              # Git takibi dışında bırakılan dosyalar (.env, venv/ vb.)
├── README.md               # Proje dokümantasyonu
├── app.py                  # Flask Web Uygulaması giriş noktası
├── docker-compose.yml      # PostgreSQL 15 Docker yapılandırması (Port: 54321:5432)
├── main.py                 # Terminal arayüzü (CLI) giriş noktası
├── presentation.pptx       # Proje sunumu
└── requirements.txt        # Python kütüphaneleri (Flask, psycopg2-binary, python-dotenv)
```

## 🚀 Kurulum ve Çalıştırma (Docker & Python)

Projeyi bilgisayarınızda ayağa kaldırmak için **Docker** ve **Python 3.10+** kurulu olmalıdır. Kök dizinde veritabanı şifrenizi barındıran bir `.env` dosyası (örneğin: `DB_PASSWORD=gizlisifre`) bulunması zorunludur.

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

### 3. Web Uygulamasının Çalıştırılması
Sanal ortam aktifken Flask sunucusunu başlatın:
```bash
python app.py
```
Tarayıcınızdan **`[http://127.0.0.1:5000](http://127.0.0.1:5000)`** adresine giderek ana kontrol paneli üzerinden tüm 7 veritabanı modülüne erişebilirsiniz.

## 🌐 Web Uygulaması Arayüzü (Flask & Blueprint Mimarisi)

Uygulama, 7 veritabanı tablosunun tamamını modüler **Flask Blueprint** yapısıyla sunar. Tüm arayüz sayfaları ortak `templates/base.html` şablonundan (Bootstrap 5) miras alır; tüm yazma işlemlerinde **PRG (Post-Redirect-Get)** deseni, yalnızca **`POST` metoduyla silme** güvenliği ve kullanıcıya anlık geri bildirim veren `flash()` bildirimleri kullanılır.

| Modül | URL Ön Eki | Blueprint Dosyası | Web Özellikleri |
| :--- | :--- | :--- | :--- |
| **Havalimanları** | `/airports` | `web/airports_bp.py` | Kodla arama, ekleme, güncelleme, silme, analitik raporlar |
| **Pistler** | `/runways` | `web/runways_bp.py` | ID ve `airport_ref` filtreleme, listeleme, CRUD, analitik raporlar |
| **Navigasyon Cihazları** | `/navaids` | `web/navaids_bp.py` | ID ile arama, CRUD, ülke ve tür yoğunluğu analitikleri |
| **Ülkeler** | `/countries` | `web/countries_bp.py` | ISO koduyla arama, CRUD, FK engeli uyarısı, bölgelere hızlı geçiş |
| **Bölgeler** | `/regions` | `web/regions_bp.py` | Ülkeye göre listeleme, CRUD, kıta ve havalimanı yoğunluğu analitikleri |
| **Frekanslar** | `/frequencies` | `web/frequencies_bp.py` | Havalimanı ID ile listeleme, CRUD, frekans tipi analitikleri |
| **Yorumlar** | `/comments` | `web/comments_bp.py` | Havalimanı ID ile tarih sıralı listeleme, ekleme, güncelleme, silme |

## 🧪 Tablo Yöneticileri (CRUD)

Takımımız, `backend/` klasörü altındaki tüm 7 yöneticiyi (manager) `%s` parametrik yapısıyla (SQL Injection koruması) kodlamış olup, tüm yazma işlemlerinde `COMMIT`/`ROLLBACK` işlem güvenliği, `rowcount == 0` kontrolü ve `ForeignKeyViolation` koruması sağlanmıştır. Modülleri lokalde test etmek için modül bayrağını (`-m`) kullanabilirsiniz (örn: `python -m backend.airports_manager`).

| Veritabanı Tablosu | Python Yöneticisi | İşlemler (CRUD) | Kapsam ve Notlar |
| :--- | :--- | :--- | :--- |
| `airports` | `airports_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; `ForeignKeyViolation` koruması ve `rowcount` kontrolü eklendi. |
| `airport_comments` | `airport_comments_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; eklemede `NOW()`, güncellemede tarih koruma ve `airport_ref` FK koruması eklendi. |
| `airport_frequencies` | `airport_frequencies_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; tipe göre filtreleme, `airport_ref` FK koruması ve `rowcount` kontrolü eklendi. |
| `countries` | `countries_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; `CheckViolation` (`chk_countries_continent`) ve `ForeignKeyViolation` koruması eklendi. |
| `navaids` | `navaids_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; `_empty_to_none` dönüşümü, `ForeignKeyViolation` ve `rowcount` kontrolü eklendi. |
| `regions` | `regions_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; `fk_regions_country` ve bağlı havalimanı `ForeignKeyViolation` koruması eklendi. |
| `runways` | `runways_manager.py` | SELECT, INSERT, UPDATE, DELETE | Tam CRUD; `get_runway_by_id`, Type Hinting ve `airport_ref` FK koruması eklendi. |

## 📊 Analitik Sorgular ve Raporlama Modülleri

Her ekip üyesi, sorumlu olduğu tablo grubu için çoklu tablo birleştirme (`JOIN`) ve kümeleme/filtreleme (`GROUP BY`, `HAVING`) raporları geliştirmiştir. Tüm analitik fonksiyonlarda SQL Injection'a karşı `%s` parametre bağlama ve kaynak sızıntısını (Connection Leak) önlemek için `try-except-finally` içerisinde `cursor.close()` / `conn.close()` standardı uygulanmıştır.

| Modül (`backend/`) | Derin JOIN Raporu | GROUP BY & HAVING Raporu | Öne Çıkan Teknik Detaylar |
| :--- | :--- | :--- | :--- |
| `analytics_airports.py` | Havalimanı koduna göre ülke ve bölge lokasyon haritası | 50'den fazla havalimanına sahip ülkeler | 3 tablolu `INNER JOIN` (`airports`, `countries`, `regions`). |
| `analytics_runways.py` | Eşik uzunluğun üzerindeki aydınlatmalı (`lighted=1`) pistler | 1000'den fazla pisti olan yüzey tipleri | `unittest` & `TEMP TABLE` tabanlı entegrasyon testleri eklendi. |
| `analytics_navaids.py` | Ülkeye göre navigasyon cihazları ve bağlı havalimanı | 100'den fazla kaydı olan cihaz tipleri (`DESC`) | Havalimanına bağlı olmayan cihazlar için `LEFT JOIN` ve `IS NOT NULL` filtresi. |
| `analytics_regions.py` | Kıta koduna göre bölgeler ve bağlı ülkeler | 100'den fazla havalimanı olan büyük bölgeler | Tekrar eden bölge adlarının çakışmaması için `r.code` ile gruplama ve SQLi testi. |
| `analytics_frequencies.py` | Frekans tipine göre havalimanı, MHz ve ülke listesi | 500'den fazla kaydı olan frekans tipleri | `LIMIT %s` desteği ve büyük/küçük harf duyarsız (`upper()`) filtreleme. |

### Otomatik Testleri Çalıştırma
Tüm birim ve mock testlerini çalıştırmak için:
```bash
python -m unittest discover -s tests -v
```
*(Veritabanı entegrasyon testlerini de dahil etmek için PowerShell'de `$env:RUN_DB_TESTS="1"; python -m unittest discover -s tests -v` komutunu kullanabilirsiniz.)*

## 💻 Alternatif Kullanım: Terminal Arayüzü (CLI)

Projenin arayüzden bağımsız `backend/` mimarisini doğrulamak amacıyla geliştirilen modüler terminal arayüzü (`main.py` ve `cli/`), sıfır SQL kuralı, ortak girdi doğrulama (`cli/utils.py`) ve `Ctrl+C` güvenli çıkış desteğiyle doğrudan çalıştırılabilir:

```bash
python main.py
```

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

Projemizin 5. ile 12. haftalar arasındaki çevik (agile) geliştirme süreci aşağıdaki takvime göre yürütülmektedir:

- [x] **Hafta 5: Veritabanı İskeleti ve Veri Aktarımı** (`CREATE TABLE`).
- [x] **Hafta 6: İlişkisel Mimari ve Kısıtlamalar** (`ALTER TABLE`, Foreign Keys, UNIQUE).
- [x] **Hafta 7: Backend Entegrasyonu ve Temel CRUD** (Python `psycopg2`, Manager dosyaları).
- [x] **Hafta 8: Kompleks SQL Sorguları ve Analitik** (`JOIN`, `GROUP BY`, `HAVING`).
- [x] **Hafta 9: Modüler CLI Arayüzü, Hata Yönetimi ve Güvenlik** (`main.py`, `cli/` alt menüleri, `cli/utils.py`).
- [x] **Hafta 10: Tam CRUD (`UPDATE`, `DELETE`) ve Referans Bütünlüğü Yönetimi** (`ForeignKeyViolation` koruması).
- [x] **Hafta 11: Web Uygulaması Arayüzü Geliştirme** (Flask Blueprint mimarisi ile 7 modülün `backend/` entegrasyonu).
- [x] **Hafta 12: Final Raporu, Dokümantasyon, Son Testler ve Teslim.**
