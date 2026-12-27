# Author: Osman Nuri Akdeniz

# backend/regions_manager.py

import psycopg2

from backend.db_connection import get_connection


def get_regions_by_country(country_code):
    """
    Verilen ülke koduna (ör. 'TR') bağlı tüm bölgeleri bölge koduna göre sıralı getirir.
    Her satır: (id, code, local_code, name, continent, iso_country)
    Bölge yoksa boş liste, hata olursa None döner.
    """
    conn = get_connection()
    if not conn:
        return None

    cursor = None
    try:
        cursor = conn.cursor()

        # DİKKAT: %s ile parametrik sorgu yazıyoruz (SQL Injection koruması).
        query = """
            SELECT id, code, local_code, name, continent, iso_country
            FROM regions
            WHERE iso_country = %s
            ORDER BY code;
        """

        cursor.execute(query, (country_code,))
        return cursor.fetchall()  # Bir ülkenin birden fazla bölgesi olabilir

    except Exception as e:
        print(f"❌ Bölgeler çekilirken hata oluştu: {e}")
        return None

    finally:
        # Veritabanı kaynaklarını her durumda serbest bırak
        if cursor:
            cursor.close()
        conn.close()


def insert_region(region_id, code, local_code, name, continent, iso_country,
                  wikipedia_link=None, keywords=None):
    """
    regions tablosuna yeni bir bölge ekler (Temel CRUD - INSERT).
    iso_country, countries tablosunda var olan bir ülke kodu olmalıdır (fk_regions_country).
    wikipedia_link ve keywords verilmezse NULL olarak kaydedilir.
    Başarılıysa True, hata olursa False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO regions (id, code, local_code, name, continent, iso_country,
                                 wikipedia_link, keywords)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """

        cursor.execute(query, (region_id, code, local_code, name, continent, iso_country,
                               wikipedia_link, keywords))

        # INSERT'in veritabanına kalıcı olarak yazılması için commit şart
        conn.commit()
        print(f"✅ {name} ({code}) başarıyla veritabanına eklendi.")
        return True

    except Exception as e:
        print(f"❌ Bölge eklenirken hata: {e}")
        # Hata durumunda (ör. ülke kodu countries tablosunda yoksa) işlemi geri al
        conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


def update_region(code, new_name, new_continent, new_iso_country):
    """
    Belirtilen bölge koduna (code) sahip bölgenin adını, kıta kodunu ve bağlı olduğu
    ülkeyi günceller (UPDATE). Kimlik sütunu olan code güncellenmez.
    new_iso_country, countries tablosunda var olan bir ülke kodu olmalıdır (fk_regions_country).
    Başarılıysa True; kayıt yoksa veya hata olursa False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            UPDATE regions
            SET name = %s, continent = %s, iso_country = %s
            WHERE code = %s;
        """

        cursor.execute(query, (new_name, new_continent, new_iso_country, code))

        # Olmayan bir kayıt için UPDATE hata vermez, 0 satır etkiler
        if cursor.rowcount == 0:
            print(f"ℹ️  '{code}' koduna sahip bölge bulunamadı; güncelleme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{code}' kodlu bölge başarıyla güncellendi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(f"❌ Güncelleme başarısız: '{new_iso_country}' ülke kodu countries tablosunda bulunmuyor.")
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Bölge güncellenirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


def delete_region(code):
    """
    Belirtilen bölge koduna (code) sahip bölgeyi siler (DELETE).
    Bu bölgeye bağlı havalimanı varsa Foreign Key nedeniyle silme engellenir.
    Başarılıysa True; kayıt yoksa veya silme engellenirse False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            DELETE FROM regions
            WHERE code = %s;
        """

        cursor.execute(query, (code,))

        if cursor.rowcount == 0:
            print(f"ℹ️  '{code}' koduna sahip bölge bulunamadı; silme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{code}' kodlu bölge başarıyla silindi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(
            f"❌ '{code}' silinemedi: Bu bölgeye bağlı havalimanı kayıtları bulunuyor "
            "(Referans Bütünlüğü)."
        )
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Bölge silinirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


# Dosya doğrudan çalıştırıldığında test işlemleri yapar:
#   python -m backend.regions_manager
if __name__ == "__main__":
    print("--- 🗺️ Bölge Yöneticisi Tam CRUD Testi Başlıyor ---")

    # 1. SELECT Testi: Türkiye'ye bağlı bölgeleri getirelim
    print("\n[TEST 1] TR ülkesine bağlı bölgeler aranıyor")
    tr_regions = get_regions_by_country("TR")
    if tr_regions:
        print(f"Bulunan bölge sayısı: {len(tr_regions)}")
        for region in tr_regions[:3]:
            print(f"  ID={region[0]}, Kod={region[1]}, İsim={region[3]}")
    else:
        print("TR'ye bağlı bölge bulunamadı (veriler yüklenmemiş olabilir).")

    # 2. INSERT Testi: Türkiye'ye bağlı hayali bir test bölgesi ekleyelim
    # (Test ikinci kez çalıştırılırsa bu id/code zaten var olacağı için
    #  hata verip rollback yapar; bu beklenen davranıştır.)
    print("\n[TEST 2] Yeni bölge ekleniyor: TR-TEST")
    insert_region(
        region_id=999999,
        code="TR-TEST",
        local_code="TEST",
        name="Test Bölgesi",
        continent="AS",
        iso_country="TR",
    )

    # 3. Negatif Test: Var olmayan bir ülkeye (QQ) bağlı bölge
    # fk_regions_country kısıtı bunu reddetmeli; fonksiyon rollback yapıp False dönmeli.
    print("\n[TEST 3] Var olmayan ülkeye (QQ) bölge eklenmeye çalışılıyor")
    insert_region(
        region_id=999998,
        code="QQ-TEST",
        local_code="TEST",
        name="Geçersiz Test Bölgesi",
        continent="EU",
        iso_country="QQ",
    )

    # 4. UPDATE Testleri (Geçerli + Geçersiz Ülke + Olmayan Kayıt)
    print("\n[TEST 4a] TR-TEST güncelleniyor...")
    update_region("TR-TEST", "Güncel Test Bölgesi", "AS", "TR")
    updated = [r for r in (get_regions_by_country("TR") or []) if r[1] == "TR-TEST"]
    print("Güncel Kayıt:", updated[0] if updated else None)

    print("\n[TEST 4b] Geçersiz ülke koduyla (QQ) UPDATE denemesi (FK hatası bekleniyor)...")
    update_region("TR-TEST", "Hatalı Kayıt", "EU", "QQ")

    print("\n[TEST 4c] Olmayan bölge (QQ-NONE) güncelleniyor (bilgi mesajı bekleniyor)...")
    update_region("QQ-NONE", "Olmayan Bölge", "EU", "TR")

    # 5. DELETE Testleri (FK Koruması + Temiz Silme + Olmayan Kayıt)
    print("\n[TEST 5a] Havalimanları bağlı olan TR-34 (İstanbul) siliniyor (FK engeli bekleniyor)...")
    delete_region("TR-34")

    print("\n[TEST 5b] Bağımsız test bölgesi TR-TEST siliniyor (başarılı bekleniyor)...")
    delete_region("TR-TEST")

    print("\n[TEST 5c] TR-TEST tekrar siliniyor (artık yok, bilgi mesajı bekleniyor)...")
    delete_region("TR-TEST")
