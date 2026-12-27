# Author: Muhammed Sait Alçın
"""Database operations for the navaids table."""

import psycopg2

from backend.db_connection import get_connection


def get_navaid_by_id(navaid_id):
    """Return a navaid row by its primary key, or None if it is unavailable."""
    conn = get_connection()
    if conn is None:
        return None

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, ident, name, type, frequency_khz,
                   iso_country, power, associated_airport
            FROM navaids
            WHERE id = %s;
            """,
            (navaid_id,),
        )
        return cursor.fetchone()
    except Exception as error:
        print(f"Navaid lookup failed: {error}")
        return None
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()


def insert_basic_navaid(
    navaid_id,
    ident,
    name,
    navaid_type,
    frequency_khz=None,
    iso_country=None,
    power=None,
    associated_airport=None,
):
    """Insert a basic navaid record; return True on success and False on error."""
    conn = get_connection()
    if conn is None:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO navaids
                (id, ident, name, type, frequency_khz,
                 iso_country, power, associated_airport)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
            """,
            (
                navaid_id,
                ident,
                name,
                navaid_type,
                frequency_khz,
                _empty_to_none(iso_country),
                _empty_to_none(power),
                _empty_to_none(associated_airport),
            ),
        )
        conn.commit()
        return True
    except Exception as error:
        print(f"Navaid insert failed: {error}")
        try:
            conn.rollback()
        except Exception as rollback_error:
            print(f"Navaid insert rollback failed: {rollback_error}")
        return False
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()


def update_navaid(
    navaid_id,
    new_ident,
    new_name,
    new_type,
    new_frequency_khz=None,
    new_iso_country=None,
    new_power=None,
    new_associated_airport=None,
):
    """Update a navaid by ID; return False if it is missing or invalid."""
    conn = get_connection()
    if conn is None:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE navaids
            SET ident = %s,
                name = %s,
                type = %s,
                frequency_khz = %s,
                iso_country = %s,
                power = %s,
                associated_airport = %s
            WHERE id = %s;
            """,
            (
                new_ident,
                new_name,
                new_type,
                new_frequency_khz,
                _empty_to_none(new_iso_country),
                _empty_to_none(new_power),
                _empty_to_none(new_associated_airport),
                navaid_id,
            ),
        )

        if cursor.rowcount == 0:
            conn.rollback()
            print(f"ℹ️  {navaid_id} ID'li navaid kaydı bulunamadı; güncelleme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ {navaid_id} ID'li navaid kaydı güncellendi.")
        return True
    except psycopg2.errors.ForeignKeyViolation as error:
        conn.rollback()
        print(f"❌ Güncelleme başarısız: ülke veya havalimanı referansı geçersiz. {error}")
        return False
    except psycopg2.Error as error:
        conn.rollback()
        print(f"❌ Navaid güncellenirken veritabanı hatası oluştu: {error}")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def delete_navaid(navaid_id):
    """Delete a navaid by ID; return False if it is missing or referenced."""
    conn = get_connection()
    if conn is None:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM navaids WHERE id = %s;", (navaid_id,))

        if cursor.rowcount == 0:
            conn.rollback()
            print(f"ℹ️  {navaid_id} ID'li navaid kaydı bulunamadı; silme yapılmadı.")
            return False

        conn.commit()
        print(f"✅ {navaid_id} ID'li navaid kaydı silindi.")
        return True
    except psycopg2.errors.ForeignKeyViolation as error:
        conn.rollback()
        print(f"❌ {navaid_id} ID'li navaid kaydı başka bir tablo tarafından kullanılıyor: {error}")
        return False
    except psycopg2.Error as error:
        conn.rollback()
        print(f"❌ Navaid silinirken veritabanı hatası oluştu: {error}")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _empty_to_none(value):
    """Map blank optional text fields to SQL NULL."""
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


if __name__ == "__main__":
    # Use a dedicated ID and never overwrite a record that already exists.
    test_id = 9999999
    print("--- Navaid manager UPDATE / DELETE test ---")

    if get_navaid_by_id(test_id) is not None:
        print(f"Test durduruldu: {test_id} ID'si zaten kullanımda; kayıt korunuyor.")
    else:
        inserted = insert_basic_navaid(
            test_id,
            "TEST-CRUD",
            "Navaid CRUD test",
            "VOR",
            frequency_khz=110000,
            iso_country="TR",
        )
        if inserted:
            try:
                print("Geçerli UPDATE (beklenen True):", update_navaid(
                    test_id,
                    "TEST-CRUD",
                    "Updated navaid CRUD test",
                    "NDB",
                    new_frequency_khz=350,
                    new_iso_country="TR",
                ))
                print("Güncellenen kayıt:", get_navaid_by_id(test_id))
                print("Olmayan ID UPDATE (beklenen False):", update_navaid(
                    test_id + 1,
                    "MISSING",
                    "Missing navaid",
                    "VOR",
                ))
                print("Geçersiz ülke UPDATE (FK varsa beklenen False):", update_navaid(
                    test_id,
                    "TEST-CRUD",
                    "Navaid CRUD test",
                    "VOR",
                    new_iso_country="XX",
                ))
                print("Geçerli DELETE (beklenen True):", delete_navaid(test_id))
                print("Olmayan ID DELETE (beklenen False):", delete_navaid(test_id))
            finally:
                # Clean up the isolated test row if any earlier step failed.
                if get_navaid_by_id(test_id) is not None:
                    delete_navaid(test_id)
        else:
            print("Test kaydı eklenemedi; var olan veriler değiştirilmedi.")
