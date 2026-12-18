import hashlib
import time

from core.db import get_connection, init_db

USERS_FILE = "app.db"   # для совместимости с тестами
MAX_ATTEMPTS = 3
BLOCK_TIME_SECONDS = 300


class UserManager:
    def __init__(self, db_path: str = None):
        self._db = db_path or USERS_FILE
        init_db(self._db)
        self._ensure_default_admin()

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _ensure_default_admin(self):
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                ("admin", self._hash_password("admin123"), "admin"),
            )
            conn.commit()
        conn.close()

    # ---------------- Блокировка ----------------
    def check_block(self, username: str):
        if not username:
            return False, 0
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute(
            "SELECT attempts, blocked_until FROM security WHERE username = ?",
            (username,),
        )
        row = cur.fetchone()
        if not row:
            conn.close()
            return False, 0

        blocked_until = row["blocked_until"] or 0
        now = time.time()
        if now < blocked_until:
            conn.close()
            return True, int(blocked_until - now)

        if blocked_until > 0:
            cur.execute(
                "UPDATE security SET blocked_until = 0, attempts = 0 WHERE username = ?",
                (username,),
            )
            conn.commit()
        conn.close()
        return False, 0

    def _register_fail(self, username: str):
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT attempts FROM security WHERE username = ?", (username,))
        row = cur.fetchone()
        if row:
            attempts = (row["attempts"] or 0) + 1
            cur.execute(
                "UPDATE security SET attempts = ? WHERE username = ?",
                (attempts, username),
            )
        else:
            attempts = 1
            cur.execute(
                "INSERT INTO security (username, attempts, blocked_until) VALUES (?, ?, ?)",
                (username, attempts, 0),
            )

        if attempts >= MAX_ATTEMPTS:
            blocked_until = time.time() + BLOCK_TIME_SECONDS
            cur.execute(
                "UPDATE security SET blocked_until = ? WHERE username = ?",
                (blocked_until, username),
            )
        conn.commit()
        conn.close()

    # ---------------- Аутентификация ----------------
    def authenticate(self, username: str, password: str) -> bool:
        if not username or not password:
            return False

        is_blocked, _ = self.check_block(username)
        if is_blocked:
            return False

        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()

        if not row:
            conn.close()
            self._register_fail(username)
            return False

        if row["password_hash"] == self._hash_password(password):
            cur.execute("DELETE FROM security WHERE username = ?", (username,))
            conn.commit()
            conn.close()
            return True

        conn.close()
        self._register_fail(username)
        return False

    # ---------------- Регистрация ----------------
    def register(self, username: str, password: str, role: str = "user"):
        username = username.strip()
        if not username or not password:
            return False, "Логин и пароль не могут быть пустыми"
        if len(username) < 3:
            return False, "Логин должен быть не короче 3 символов"
        if len(username) > 32:
            return False, "Логин должен быть не длиннее 32 символов"
        if len(password) < 6:
            return False, "Пароль должен быть не короче 6 символов"
        if role not in ("admin", "user"):
            role = "user"

        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cur.fetchone():
            conn.close()
            return False, "Пользователь с таким логином уже существует"

        cur.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, self._hash_password(password), role),
        )
        conn.commit()
        conn.close()
        return True, "Пользователь успешно зарегистрирован"

    # ---------------- Утилиты ----------------
    def get_role(self, username: str) -> str:
        if not username:
            return "user"
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT role FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        return row["role"] if row else "user"

    def get_attempts_left(self, username: str) -> int:
        if not username:
            return MAX_ATTEMPTS
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT attempts FROM security WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return MAX_ATTEMPTS
        return max(0, MAX_ATTEMPTS - (row["attempts"] or 0))

    def get_all_users(self) -> list:
        conn = get_connection(self._db)
        cur = conn.cursor()
        cur.execute("SELECT username FROM users ORDER BY username")
        rows = cur.fetchall()
        conn.close()
        return [r["username"] for r in rows]