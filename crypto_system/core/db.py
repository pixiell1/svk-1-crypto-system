import os
import sqlite3
import json
import time
from datetime import datetime

DB_FILE = "app.db"


def get_connection(db_path: str = None):
    path = db_path or DB_FILE
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = None):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS security (
            username TEXT PRIMARY KEY,
            attempts INTEGER NOT NULL DEFAULT 0,
            blocked_until REAL NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            datetime TEXT NOT NULL,
            algo TEXT NOT NULL,
            size TEXT NOT NULL,
            key_hex TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Активен',
            owner TEXT DEFAULT ''
        )
    """)

    conn.commit()
    conn.close()

    # Миграция из старых JSON (только для основной БД)
    if db_path is None:
        migrate_from_json()


def migrate_from_json():
    """Переносит данные из users.json и keys.json в SQLite (если они есть)."""
    if os.path.exists("users.json"):
        try:
            with open("users.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            conn = get_connection()
            cur = conn.cursor()

            if "users" in data:
                users = data.get("users", {})
                security = data.get("security", {})
            else:
                users = data
                security = {}

            for username, info in users.items():
                if not isinstance(info, dict):
                    continue
                pw_hash = info.get("password_hash", "")
                role = info.get("role", "user")
                if not pw_hash:
                    continue
                cur.execute("SELECT id FROM users WHERE username = ?", (username,))
                if not cur.fetchone():
                    cur.execute(
                        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                        (username, pw_hash, role),
                    )

            for username, info in security.items():
                if not isinstance(info, dict):
                    continue
                attempts = info.get("attempts", 0)
                blocked_until = info.get("blocked_until", 0)
                cur.execute("SELECT username FROM security WHERE username = ?", (username,))
                if not cur.fetchone():
                    cur.execute(
                        "INSERT INTO security (username, attempts, blocked_until) VALUES (?, ?, ?)",
                        (username, attempts, blocked_until),
                    )

            conn.commit()
            conn.close()
            os.rename("users.json", "users.json.migrated")
            print("[DB] users.json перенесён в app.db")
        except Exception as e:
            print(f"[DB] Ошибка миграции users.json: {e}")

    if os.path.exists("keys.json"):
        try:
            with open("keys.json", "r", encoding="utf-8") as f:
                keys = json.load(f)

            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) as cnt FROM keys")
            cnt = cur.fetchone()["cnt"]

            if cnt == 0 and isinstance(keys, list):
                for k in keys:
                    if not isinstance(k, dict):
                        continue
                    cur.execute(
                        """INSERT INTO keys (datetime, algo, size, key_hex, status, owner)
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (
                            k.get("datetime", ""),
                            k.get("algo", ""),
                            k.get("size", ""),
                            k.get("key_hex", ""),
                            k.get("status", "Активен"),
                            k.get("owner", ""),
                        ),
                    )

            conn.commit()
            conn.close()
            os.rename("keys.json", "keys.json.migrated")
            print("[DB] keys.json перенесён в app.db")
        except Exception as e:
            print(f"[DB] Ошибка миграции keys.json: {e}")