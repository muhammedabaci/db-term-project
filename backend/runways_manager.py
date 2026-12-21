# Author: Said Sezer

import psycopg2
from backend.db_connection import get_connection


def get_runways(limit: int = 10):
    """Belirtilen sayıda pist (runway) kaydını getirir."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()
        query = """
            SELECT id, airport_ref, airport_ident, length_ft, width_ft,
                   surface, lighted, closed, le_ident, he_ident
            FROM runways
            ORDER BY id
            LIMIT %s;
        """
        cursor.execute(query, (limit,))
        return cursor.fetchall()
    except psycopg2.Error as e:
        print(f"❌ Pistler getirilirken hata oluştu: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_runways_by_airport(airport_ref: int):
    """Belirli bir havalimanına (airport_ref) ait tüm pistleri getirir."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()
        query = """
            SELECT id, airport_ref, airport_ident, length_ft, width_ft,
                   surface, lighted, closed, le_ident, he_ident
            FROM runways
            WHERE airport_ref = %s
            ORDER BY id;
        """
        cursor.execute(query, (airport_ref,))
        return cursor.fetchall()
    except psycopg2.Error as e:
        print(f"❌ Havalimanı pistleri getirilirken hata oluştu: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def add_runway(
    runway_id: int,
    airport_ref: int,
    airport_ident: str,
    length_ft: int,
    width_ft: int,
    surface: str,
    lighted: int = 0,
    closed: int = 0,
    le_ident: str = None,
    he_ident: str = None,
) -> bool:
    """runways tablosuna yeni bir pist kaydı ekler."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        query = """
            INSERT INTO runways (
                id, airport_ref, airport_ident, length_ft, width_ft,
                surface, lighted, closed, le_ident, he_ident
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """
        cursor.execute(
            query,
            (
                runway_id,
                airport_ref,
                airport_ident,
                length_ft,
                width_ft,
                surface,
                lighted,
                closed,
                le_ident,
                he_ident,
            ),
        )
        conn.commit()
        print(f"✅ Pist başarıyla eklendi (id={runway_id}, airport_ident={airport_ident}).")
        return True
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"❌ Pist eklenemedi (rollback yapıldı): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_runway_by_id(runway_id: int):
    """Belirtilen id'ye sahip tek bir pist kaydını getirir."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        query = """
            SELECT id, airport_ref, airport_ident, length_ft, width_ft,
                   surface, lighted, closed, le_ident, he_ident
            FROM runways
            WHERE id = %s;
        """
        cursor.execute(query, (runway_id,))
        return cursor.fetchone()
    except psycopg2.Error as e:
        print(f"❌ Pist getirilirken hata oluştu: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def update_runway(
    runway_id: int,
    airport_ref: int,
    airport_ident: str,
    length_ft: int,
    width_ft: int,
    surface: str,
    lighted: int = 0,
    closed: int = 0,
    le_ident: str = None,
    he_ident: str = None,
) -> bool:
    """
    Belirtilen id'ye sahip pistin bilgilerini günceller (UPDATE).
    Kimlik sütunu (id) güncellenmez. airport_ref airports tablosunda yoksa
    Foreign Key nedeniyle güncelleme engellenir.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        query = """
            UPDATE runways
            SET airport_ref = %s, airport_ident = %s, length_ft = %s,
                width_ft = %s, surface = %s, lighted = %s, closed = %s,
                le_ident = %s, he_ident = %s
            WHERE id = %s;
        """
        cursor.execute(
            query,
            (
                airport_ref,
                airport_ident,
                length_ft,
                width_ft,
                surface,
                lighted,
                closed,
                le_ident,
                he_ident,
                runway_id,
            ),
        )

        if cursor.rowcount == 0:
            print(f"ℹ️  id={runway_id} olan pist bulunamadı; güncelleme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ id={runway_id} olan pist başarıyla güncellendi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(
            f"❌ Güncelleme başarısız: airport_ref={airport_ref} "
            "airports tablosunda bulunmuyor."
        )
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Pist güncellenirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_runway(runway_id: int) -> bool:
    """
    Belirtilen id'ye sahip pisti siler (DELETE).
    runways bir çocuk tablo olduğu için kayıtlar doğrudan silinebilir.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        query = """
            DELETE FROM runways
            WHERE id = %s;
        """
        cursor.execute(query, (runway_id,))

        if cursor.rowcount == 0:
            print(f"ℹ️  id={runway_id} olan pist bulunamadı; silme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ id={runway_id} olan pist başarıyla silindi.")
        return True

    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        print(f"❌ id={runway_id} olan pist silinemedi: bağlı kayıtlar bulunuyor (Referans Bütünlüğü).")
        return False

    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Pist silinirken hata oluştu: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    print("--- 🛬 Pist Yöneticisi Tam CRUD Testi Başlıyor ---")

    # 1. SELECT Testleri
    print("\n[TEST 1a] İlk 5 Pist")
    for row in get_runways(limit=5):
        print(row)

    print("\n[TEST 1b] 6523 ID'li Havalimanının Pistleri")
    for row in get_runways_by_airport(6523):
        print(row)

    # 2. INSERT Testi
    TEST_RUNWAY_ID = 999999
    print(f"\n[TEST 2] Yeni Test Pisti Ekleniyor (id={TEST_RUNWAY_ID})...")
    add_runway(
        runway_id=TEST_RUNWAY_ID,
        airport_ref=6523,
        airport_ident="00A",
        length_ft=3000,
        width_ft=75,
        surface="ASP",
        lighted=0,
        closed=0,
        le_ident="09",
        he_ident="27",
    )

    # 3. UPDATE Testleri (Geçerli + Geçersiz Üst Referans + Olmayan Kayıt)
    print(f"\n[TEST 3a] id={TEST_RUNWAY_ID} Güncelleniyor...")
    update_runway(TEST_RUNWAY_ID, 6523, "00A", 3500, 100, "CON", 1, 0, "09", "27")
    print("Güncel Kayıt:", get_runway_by_id(TEST_RUNWAY_ID))

    print("\n[TEST 3b] Geçersiz airport_ref ile UPDATE Denemesi (FK hatası bekleniyor)...")
    update_runway(TEST_RUNWAY_ID, -1, "XXXX", 3500, 100, "CON", 1, 0, "09", "27")

    print("\n[TEST 3c] Olmayan Pist Güncelleniyor (rowcount == 0 bekleniyor)...")
    update_runway(-1, 6523, "00A", 1000, 50, "GRS")

    # 4. DELETE Testleri (Temiz Silme + Olmayan Kayıt)
    print(f"\n[TEST 4a] Test Pisti Siliniyor (id={TEST_RUNWAY_ID}, başarılı bekleniyor)...")
    delete_runway(TEST_RUNWAY_ID)
    print("Silme Sonrası Kayıt:", get_runway_by_id(TEST_RUNWAY_ID))

    print("\n[TEST 4b] Aynı Pist Tekrar Siliniyor (rowcount == 0 bekleniyor)...")
    delete_runway(TEST_RUNWAY_ID)
