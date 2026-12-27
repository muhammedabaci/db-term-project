# Author: Umut Şener
import psycopg2
from backend.db_connection import get_connection


def get_frequencies_by_airport(airport_ref):
    """Returns all frequencies of one airport."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, airport_ref, airport_ident, type, description, frequency_mhz
            FROM airport_frequencies
            WHERE airport_ref = %s
            ORDER BY type
            """,
            (airport_ref,),
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"Hata (get_frequencies_by_airport): {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def insert_frequency(freq_id, airport_ref, airport_ident, freq_type,
                     description, frequency_mhz):
    """Inserts one frequency row. Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO airport_frequencies
                (id, airport_ref, airport_ident, type, description, frequency_mhz)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (freq_id, airport_ref, airport_ident, freq_type,
             description, frequency_mhz),
        )
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Hata (insert_frequency): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def update_frequency(freq_id, airport_ref, airport_ident, freq_type,
                     description, frequency_mhz):
    """Updates one frequency row by id. Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE airport_frequencies
            SET airport_ref = %s,
                airport_ident = %s,
                type = %s,
                description = %s,
                frequency_mhz = %s
            WHERE id = %s
            """,
            (airport_ref, airport_ident, freq_type,
             description, frequency_mhz, freq_id),
        )
        if cursor.rowcount == 0:
            conn.rollback()
            print(f"Bilgi: {freq_id} ID'li frekans kaydı bulunamadı.")
            return False
        conn.commit()
        return True
    except psycopg2.errors.ForeignKeyViolation as e:
        if conn:
            conn.rollback()
        print(f"Hata (update_frequency): geçersiz havalimanı referansı. {e}")
        return False
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"Hata (update_frequency): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_frequency(freq_id):
    """Deletes one frequency row by id. Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM airport_frequencies WHERE id = %s",
            (freq_id,),
        )
        if cursor.rowcount == 0:
            conn.rollback()
            print(f"Bilgi: {freq_id} ID'li frekans kaydı bulunamadı.")
            return False
        conn.commit()
        return True
    except psycopg2.errors.ForeignKeyViolation as e:
        if conn:
            conn.rollback()
        print(f"Hata (delete_frequency): kayıt başka bir tabloya bağlı. {e}")
        return False
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"Hata (delete_frequency): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    TEST_ID = 9999999
    print("1) insert (beklenen True):",
          insert_frequency(TEST_ID, 6528, "00CA", "TEST", "manager test", 123.456))
    print("2) gecerli update (beklenen True):",
          update_frequency(TEST_ID, 6528, "00CA", "TWR", "guncellendi", 118.5))
    print("   kayit:",
          [r for r in get_frequencies_by_airport(6528) if r[0] == TEST_ID])
    print("3) olmayan kayit update (beklenen False):",
          update_frequency(8888888, 6528, "00CA", "TWR", "yok", 118.5))
    print("4) gecersiz airport_ref update (beklenen False, FK):",
          update_frequency(TEST_ID, 999999999, "XXXX", "TWR", "fk", 118.5))
    print("5) delete (beklenen True):", delete_frequency(TEST_ID))
    print("6) olmayan kayit delete (beklenen False):", delete_frequency(TEST_ID))
