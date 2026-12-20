# Author: Osman Nuri Akdeniz

# backend/countries_manager.py

import psycopg2

from backend.db_connection import get_connection


def get_country_by_code(country_code):
    """
    İki harfli ülke koduna (ör. 'TR') sahip ülkenin bilgilerini getirir.
    Dönen satır: (id, code, name, continent, wikipedia_link, keywords)
    Kayıt yoksa veya hata olursa None döner.
    """
    conn = get_connection()
    if not conn:
        return None

    cursor = None
    try:
        cursor = conn.cursor()

        # DİKKAT: %s ile parametrik sorgu yazıyoruz (SQL Injection koruması).
        query = """
            SELECT id, code, name, continent, wikipedia_link, keywords
            FROM countries
            WHERE code = %s;
        """

        # Parametreler her zaman tuple olarak verilir: (country_code,)
        cursor.execute(query, (country_code,))
        return cursor.fetchone()  # Kod benzersiz olduğu için tek satır beklenir

    except Exception as e:
        print(f"❌ Ülke bilgisi çekilirken hata oluştu: {e}")
        return None

    finally:
        # Veritabanı kaynaklarını her durumda serbest bırak
        if cursor:
            cursor.close()
        conn.close()


def insert_country(country_id, code, name, continent, wikipedia_link=None, keywords=None):
    """
    countries tablosuna yeni bir ülke ekler (Temel CRUD - INSERT).
    wikipedia_link ve keywords verilmezse NULL olarak kaydedilir.
    Başarılıysa True; aynı id/code zaten varsa, kıta kodu geçersizse
    veya başka bir hata olursa False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO countries (id, code, name, continent, wikipedia_link, keywords)
            VALUES (%s, %s, %s, %s, %s, %s);
        """

        cursor.execute(query, (country_id, code, name, continent, wikipedia_link, keywords))

        # INSERT'in veritabanına kalıcı olarak yazılması için commit şart
        conn.commit()
        print(f"✅ {name} ({code}) başarıyla veritabanına eklendi.")
        return True

    except Exception as e:
        print(f"❌ Ülke eklenirken hata: {e}")
        # Hata durumunda yarım kalan işlemi geri al
        conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


def update_country(code, new_name, new_continent):
    """
    Belirtilen ülke koduna (code) sahip ülkenin adını ve kıta kodunu günceller (UPDATE).
    Kimlik sütunu olan code güncellenmez.
    Başarılıysa True; kayıt yoksa veya hata olursa False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            UPDATE countries
            SET name = %s, continent = %s
            WHERE code = %s;
        """

        cursor.execute(query, (new_name, new_continent, code))

        # Olmayan bir kayıt için UPDATE hata vermez, 0 satır etkiler
        if cursor.rowcount == 0:
            print(f"ℹ️  '{code}' koduna sahip ülke bulunamadı; güncelleme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{code}' kodlu ülke başarıyla güncellendi.")
        return True

    except psycopg2.errors.CheckViolation:
        # Kıta kodu chk_countries_continent kısıtındaki değerlerden biri değilse
        conn.rollback()
        print(f"❌ Güncelleme başarısız: '{new_continent}' geçerli bir kıta kodu değil "
              "(AF, AN, AS, EU, NA, OC, SA).")
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Ülke güncellenirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


def delete_country(code):
    """
    Belirtilen ülke koduna (code) sahip ülkeyi siler (DELETE).
    Bu ülkeye bağlı bölge, havalimanı veya navigasyon cihazı varsa
    Foreign Key nedeniyle silme engellenir.
    Başarılıysa True; kayıt yoksa veya silme engellenirse False döner.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()

        query = """
            DELETE FROM countries
            WHERE code = %s;
        """

        cursor.execute(query, (code,))

        if cursor.rowcount == 0:
            print(f"ℹ️  '{code}' koduna sahip ülke bulunamadı; silme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{code}' kodlu ülke başarıyla silindi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(
            f"❌ '{code}' silinemedi: Bu ülkeye bağlı bölge, havalimanı "
            "veya navigasyon cihazı kayıtları bulunuyor (Referans Bütünlüğü)."
        )
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Ülke silinirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


# Dosya doğrudan çalıştırıldığında test işlemleri yapar:
#   python -m backend.countries_manager
if __name__ == "__main__":
    print("--- 🌍 Ülke Yöneticisi Tam CRUD Testi Başlıyor ---")

    # 1. SELECT Testi: Türkiye'yi arayalım
    print("\n[TEST 1] Ülke aranıyor: TR")
    turkey = get_country_by_code("TR")
    if turkey:
        print(f"Bulunan Kayıt: ID={turkey[0]}, Kod={turkey[1]}, İsim={turkey[2]}, Kıta={turkey[3]}")
    else:
        print("TR bulunamadı (veriler yüklenmemiş olabilir).")

    # 2. INSERT Testi: Hayali bir test ülkesi ekleyelim
    # (Test ikinci kez çalıştırılırsa bu id/code zaten var olacağı için
    #  hata verip rollback yapar; bu beklenen davranıştır.)
    print("\n[TEST 2] Yeni ülke ekleniyor: QZ")
    insert_country(
        country_id=999999,
        code="QZ",
        name="Test Ülkesi",
        continent="EU",
    )

    # 3. Negatif Test: Geçersiz kıta kodu (XX)
    # chk_countries_continent kısıtı bunu reddetmeli; fonksiyon rollback yapıp False dönmeli.
    print("\n[TEST 3] Geçersiz kıta koduyla (XX) ülke eklenmeye çalışılıyor")
    insert_country(
        country_id=999998,
        code="QY",
        name="Geçersiz Test Ülkesi",
        continent="XX",
    )

    # 4. UPDATE Testleri (Geçerli + Geçersiz Kıta + Olmayan Kayıt)
    print("\n[TEST 4a] QZ güncelleniyor...")
    update_country("QZ", "Güncel Test Ülkesi", "AS")
    print("Güncel Kayıt:", get_country_by_code("QZ"))

    print("\n[TEST 4b] Geçersiz kıta koduyla (XX) UPDATE denemesi (CHECK hatası bekleniyor)...")
    update_country("QZ", "Hatalı Kayıt", "XX")

    print("\n[TEST 4c] Olmayan ülke (QX) güncelleniyor (bilgi mesajı bekleniyor)...")
    update_country("QX", "Olmayan Ülke", "EU")

    # 5. DELETE Testleri (FK Koruması + Temiz Silme + Olmayan Kayıt)
    print("\n[TEST 5a] Bağlı kayıtları olan TR siliniyor (FK engeli bekleniyor)...")
    delete_country("TR")

    print("\n[TEST 5b] Bağımsız test ülkesi QZ siliniyor (başarılı bekleniyor)...")
    delete_country("QZ")

    print("\n[TEST 5c] QZ tekrar siliniyor (artık yok, bilgi mesajı bekleniyor)...")
    delete_country("QZ")
