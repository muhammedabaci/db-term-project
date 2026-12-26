# Author: Umut Şener
import psycopg2
from backend.db_connection import get_connection


def get_comments_by_airport(airport_ref, limit=20):
    """Returns the latest comments of one airport."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, thread_ref, airport_ref, airport_ident,
                   comment_date, member_nickname, subject, body
            FROM airport_comments
            WHERE airport_ref = %s
            ORDER BY comment_date DESC
            LIMIT %s
            """,
            (airport_ref, limit),
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"Hata (get_comments_by_airport): {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def insert_comment(comment_id, thread_ref, airport_ref, airport_ident,
                   member_nickname, subject, body):
    """Inserts one comment (date = now). Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO airport_comments
                (id, thread_ref, airport_ref, airport_ident,
                 comment_date, member_nickname, subject, body)
            VALUES (%s, %s, %s, %s, NOW(), %s, %s, %s)
            """,
            (comment_id, thread_ref, airport_ref, airport_ident,
             member_nickname, subject, body),
        )
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Hata (insert_comment): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def update_comment(comment_id, thread_ref, airport_ref, airport_ident,
                   member_nickname, subject, body):
    """Updates one comment by id (comment_date is kept). Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE airport_comments
            SET thread_ref = %s,
                airport_ref = %s,
                airport_ident = %s,
                member_nickname = %s,
                subject = %s,
                body = %s
            WHERE id = %s
            """,
            (thread_ref, airport_ref, airport_ident,
             member_nickname, subject, body, comment_id),
        )
        if cursor.rowcount == 0:
            conn.rollback()
            print(f"Bilgi: {comment_id} ID'li yorum bulunamadı.")
            return False
        conn.commit()
        return True
    except psycopg2.errors.ForeignKeyViolation as e:
        if conn:
            conn.rollback()
        print(f"Hata (update_comment): geçersiz havalimanı referansı. {e}")
        return False
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"Hata (update_comment): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_comment(comment_id):
    """Deletes one comment by id. Returns True on success."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM airport_comments WHERE id = %s",
            (comment_id,),
        )
        if cursor.rowcount == 0:
            conn.rollback()
            print(f"Bilgi: {comment_id} ID'li yorum bulunamadı.")
            return False
        conn.commit()
        return True
    except psycopg2.errors.ForeignKeyViolation as e:
        if conn:
            conn.rollback()
        print(f"Hata (delete_comment): kayıt başka bir tabloya bağlı. {e}")
        return False
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"Hata (delete_comment): {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    TEST_ID = 9999999
    print("1) insert (beklenen True):",
          insert_comment(TEST_ID, None, 6528, "00CA", "tester", "test", "deneme"))
    print("2) gecerli update (beklenen True):",
          update_comment(TEST_ID, None, 6528, "00CA", "tester", "yeni konu", "yeni metin"))
    print("   kayit:",
          [r for r in get_comments_by_airport(6528, 10) if r[0] == TEST_ID])
    print("3) olmayan kayit update (beklenen False):",
          update_comment(8888888, None, 6528, "00CA", "tester", "yok", "yok"))
    print("4) gecersiz airport_ref update (beklenen False, FK):",
          update_comment(TEST_ID, None, 999999999, "XXXX", "tester", "fk", "fk"))
    print("5) delete (beklenen True):", delete_comment(TEST_ID))
    print("6) olmayan kayit delete (beklenen False):", delete_comment(TEST_ID))
