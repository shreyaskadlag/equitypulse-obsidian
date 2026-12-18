import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "users.db")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def _hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        120_000,
    ).hex()


def create_user(username: str, full_name: str, password: str) -> tuple[bool, str]:
    username = username.strip().lower()
    full_name = full_name.strip()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if not full_name:
        return False, "Please enter your full name."

    salt = secrets.token_hex(16)
    pw_hash = _hash_password(password, salt)
    try:
        with _get_conn() as conn:
            conn.execute(
                "INSERT INTO users (username, full_name, salt, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
                (username, full_name, salt, pw_hash, datetime.now(timezone.utc).isoformat()),
            )
        return True, "Account created! Switch to Log In to continue."
    except sqlite3.IntegrityError:
        return False, "That username is already registered."


def verify_user(username: str, password: str) -> tuple[bool, str]:
    username = username.strip().lower()
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT full_name, salt, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if not row:
        return False, ""
    full_name, salt, stored_hash = row
    if secrets.compare_digest(_hash_password(password, salt), stored_hash):
        return True, full_name
    return False, ""
