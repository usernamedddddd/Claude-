"""Passwords, sessions, roles, the encrypted credential vault and rate limiting."""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
import threading
import time
from collections import defaultdict, deque

from cryptography.fernet import Fernet, InvalidToken

from . import config, db

ROLES = {"viewer": 0, "operator": 1, "owner": 2}

# --- passwords (scrypt, stdlib) -------------------------------------------------

_N, _R, _P = 2**14, 8, 1


def hash_password(password: str) -> str:
    if len(password) < 10:
        raise ValueError("password must be at least 10 characters")
    salt = os.urandom(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P, dklen=32)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt, dk = stored.split("$")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(got.hex(), dk)


# --- users and sessions ----------------------------------------------------------


def create_user(conn: sqlite3.Connection, email: str, password: str, role: str) -> int:
    if role not in ROLES:
        raise ValueError(f"unknown role {role}")
    cur = conn.execute(
        "INSERT INTO users(email, password_hash, role, created_at) VALUES (?,?,?,?)",
        (email.strip().lower(), hash_password(password), role, time.time()),
    )
    db.audit(conn, "system", "user.create", email, {"role": role})
    return cur.lastrowid


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def login(conn: sqlite3.Connection, email: str, password: str) -> str | None:
    user = db.row(conn, "SELECT * FROM users WHERE email=?", email.strip().lower())
    if not user or not verify_password(password, user["password_hash"]):
        db.audit(conn, email, "auth.login_failed")
        return None
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO sessions(token_hash, user_id, expires_at) VALUES (?,?,?)",
        (_token_hash(token), user["id"], time.time() + config.settings.session_hours * 3600),
    )
    conn.execute("DELETE FROM sessions WHERE expires_at < ?", (time.time(),))
    db.audit(conn, user["email"], "auth.login")
    return token


def session_user(conn: sqlite3.Connection, token: str | None) -> dict | None:
    if not token:
        return None
    return db.row(
        conn,
        "SELECT u.id, u.email, u.role FROM sessions s JOIN users u ON u.id = s.user_id "
        "WHERE s.token_hash=? AND s.expires_at > ?",
        _token_hash(token),
        time.time(),
    )


def logout(conn: sqlite3.Connection, token: str) -> None:
    conn.execute("DELETE FROM sessions WHERE token_hash=?", (_token_hash(token),))


def has_role(user: dict | None, minimum: str) -> bool:
    return bool(user) and ROLES[user["role"]] >= ROLES[minimum]


# --- credential vault ---------------------------------------------------------------


class VaultError(RuntimeError):
    pass


def _fernet() -> Fernet:
    key = config.settings.secret_key
    if not key:
        raise VaultError("DROPSHIP_SECRET_KEY is not set; run `dropship gen-key` and export it")
    try:
        return Fernet(key.encode())
    except ValueError as e:
        raise VaultError("DROPSHIP_SECRET_KEY is not a valid Fernet key") from e


def set_credential(conn: sqlite3.Connection, name: str, value: str, actor: str) -> None:
    token = _fernet().encrypt(value.encode())
    conn.execute(
        "INSERT INTO credentials(name, ciphertext, updated_at) VALUES (?,?,?) "
        "ON CONFLICT(name) DO UPDATE SET ciphertext=excluded.ciphertext, updated_at=excluded.updated_at",
        (name, token, time.time()),
    )
    db.audit(conn, actor, "credential.set", name)  # never log the value


def get_credential(conn: sqlite3.Connection, name: str) -> str | None:
    """Vault first, then the environment variable of the same name."""
    r = conn.execute("SELECT ciphertext FROM credentials WHERE name=?", (name,)).fetchone()
    if r:
        try:
            return _fernet().decrypt(r["ciphertext"]).decode()
        except InvalidToken as e:
            raise VaultError(f"credential {name} cannot be decrypted with the current key") from e
    return os.environ.get(name) or None


def credential_status(conn: sqlite3.Connection, names: list[str]) -> dict[str, str]:
    stored = {r["name"] for r in conn.execute("SELECT name FROM credentials")}
    return {n: "vault" if n in stored else ("env" if os.environ.get(n) else "missing") for n in names}


# --- rate limiting --------------------------------------------------------------------


class RateLimiter:
    """Sliding-window limiter, per key, in process memory.

    shortcut: in-memory, so limits are per process. Move to Redis when running
    several app workers.
    """

    def __init__(self, limit: int, window_s: float):
        self.limit, self.window = limit, window_s
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            q = self._hits[key]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.limit:
                return False
            q.append(now)
            return True
