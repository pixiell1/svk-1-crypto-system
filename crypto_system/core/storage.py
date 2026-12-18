from datetime import datetime

from core.db import get_connection, init_db

KEYS_FILE = "app.db"   # для совместимости


class KeyStorage:
    def __init__(self, db_path: str = None):
        self._db = db_path or KEYS_FILE
        init_db(self._db)

    def add_key(self, key_hex: str, size_bits: int, algo: str, owner: str = ""):
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO keys (datetime, algo, size, key_hex, status, owner)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                algo,
                f"{size_bits} бит",
                key_hex,          # <-- ПОЛНЫЙ КЛЮЧ, без обрезки
                "Активен",
                owner,
            ),
        )
        conn.commit()
        conn.close()

    def get_all(self) -> list:
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute(
            "SELECT id, datetime, algo, size, key_hex, status, owner "
            "FROM keys ORDER BY id"
        )
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def delete_key(self, key_id: int):
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("DELETE FROM keys WHERE id = ?", (key_id,))
        conn.commit()
        conn.close()

    def clear_all(self):
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("DELETE FROM keys")
        conn.commit()
        conn.close()