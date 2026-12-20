# Author: Muhammed Abacı
# backend/airports_manager.py

import psycopg2

from backend.db_connection import get_connection

def get_airport_by_ident(ident_code):
    """
    Belirtilen ICAO/IATA koduna (ident) sahip havalimanının temel bilgilerini getirir.
    """
    conn = get_connection()
    if not conn:
        return None
        
    try:
        cursor = conn.cursor()
        
        # DİKKAT: %s kullanarak SQL Injection'a karşı parametrik sorgu yazıyoruz.
        query = """
            SELECT id, ident, name, type, iso_country 
            FROM airports 
            WHERE ident = %s;
        """
        
        # Parametreler her zaman tuple (demet) olarak verilmelidir: (ident_code,)
        cursor.execute(query, (ident_code,))
        record = cursor.fetchone() # Sadece tek bir satır beklediğimiz için fetchone()
        
        return record
        
    except Exception as e:
        print(f"❌ Havalimanı bilgisi çekilirken hata oluştu: {e}")
        return None
        
    finally:
        # Hafıza sızıntısını ve veritabanı kilitlenmelerini önlemek için temizlik
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def insert_basic_airport(airport_id, ident, name, airport_type, iso_country):
    """
    Sisteme yeni bir havalimanı ekler (Temel CRUD - INSERT operasyonu).
    """
    conn = get_connection()
    if not conn:
        return False
        
    try:
        cursor = conn.cursor()
        
        query = """
            INSERT INTO airports (id, ident, name, type, iso_country) 
            VALUES (%s, %s, %s, %s, %s);
        """
        
        cursor.execute(query, (airport_id, ident, name, airport_type, iso_country))
        
        # INSERT işlemlerinde değişikliği fiziksel olarak diske yazmak için commit ŞARTTIR
        conn.commit() 
        print(f"✅ {name} ({ident}) başarıyla veritabanına eklendi.")
        return True
        
    except Exception as e:
        print(f"❌ Havalimanı eklenirken hata: {e}")
        # Bir hata olursa (örneğin aynı ID'den varsa), veritabanı çökmesin diye işlemi geri al
        conn.rollback() 
        return False
        
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def update_airport(ident, new_name, new_type, new_iso_country):
    """
    Belirtilen ICAO/IATA koduna (ident) sahip havalimanının ad, tip ve ülke bilgisini günceller (UPDATE).
    """
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()

        query = """
            UPDATE airports
            SET name = %s, type = %s, iso_country = %s
            WHERE ident = %s;
        """

        cursor.execute(query, (new_name, new_type, new_iso_country, ident))

        if cursor.rowcount == 0:
            print(f"ℹ️  '{ident}' koduna sahip havalimanı bulunamadı; güncelleme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{ident}' kodlu havalimanı başarıyla güncellendi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(f"❌ Güncelleme başarısız: '{new_iso_country}' ülke kodu countries tablosunda bulunmuyor.")
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Havalimanı güncellenirken hata oluştu: {e}")
        return False

    finally:
        if "cursor" in locals() and cursor:
            cursor.close()
        if "conn" in locals() and conn:
            conn.close()

def delete_airport(ident):
    """
    Belirtilen ICAO/IATA koduna (ident) sahip havalimanını siler (DELETE).
    Bağlı pist, frekans, yorum veya navigasyon cihazı varsa Foreign Key nedeniyle silme engellenir.
    """
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()

        query = """
            DELETE FROM airports
            WHERE ident = %s;
        """

        cursor.execute(query, (ident,))

        if cursor.rowcount == 0:
            print(f"ℹ️  '{ident}' koduna sahip havalimanı bulunamadı; silme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ '{ident}' kodlu havalimanı başarıyla silindi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(
            f"❌ '{ident}' silinemedi: Bu havalimanına bağlı pist, frekans, yorum "
            "veya navigasyon cihazı kayıtları bulunuyor (Referans Bütünlüğü)."
        )
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Havalimanı silinirken hata oluştu: {e}")
        return False

    finally:
        if "cursor" in locals() and cursor:
            cursor.close()
        if "conn" in locals() and conn:
            conn.close()

# Dosya doğrudan terminalden çalıştırıldığında test işlemleri yapar
if __name__ == "__main__":
    print("--- ✈️ Havalimanı Yöneticisi Tam CRUD Testi Başlıyor ---")

    # 1. SELECT Testi
    print("\n[TEST 1] Havalimanı Aranıyor: LTFM")
    ltfm = get_airport_by_ident("LTFM")
    if ltfm:
        print(f"Bulunan Kayıt: ID={ltfm[0]}, Kod={ltfm[1]}, İsim={ltfm[2]}, Ülke={ltfm[4]}")

    # 2. INSERT Testi
    print("\n[TEST 2] Yeni Havalimanı Ekleniyor (TEST-01)...")
    insert_basic_airport(
        airport_id=999999,
        ident="TEST-01",
        name="İTÜ KKTC Test Havalimanı",
        airport_type="small_airport",
        iso_country="TR",
    )

    # 3. UPDATE Testi (Geçerli + Geçersiz Ülke)
    print("\n[TEST 3a] TEST-01 Güncelleniyor...")
    update_airport("TEST-01", "İTÜ Güncel Test Havalimanı", "medium_airport", "TR")
    print("Güncel Kayıt:", get_airport_by_ident("TEST-01"))

    print("\n[TEST 3b] Geçersiz Ülke Koduyla UPDATE Denemesi (FK hatası bekleniyor)...")
    update_airport("TEST-01", "Hatalı Kayıt", "medium_airport", "XX")

    # 4. DELETE Testi (FK Koruması + Temiz Silme)
    print("\n[TEST 4a] Bağlı Kayıtları Olan LTFM Siliniyor (FK engeli bekleniyor)...")
    delete_airport("LTFM")

    print("\n[TEST 4b] Bağımsız TEST-01 Siliniyor (Başarılı bekleniyor)...")
    delete_airport("TEST-01")