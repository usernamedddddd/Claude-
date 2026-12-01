"""Encryption at rest for OAuth tokens (Fernet / AES-128-CBC + HMAC)."""
from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken


class SecretBox:
    def __init__(self, key: str):
        if not key:
            raise RuntimeError(
                "STUDIO_SECRET_KEY is not set. Generate one with:\n"
                "  python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
            )
        self._f = Fernet(key.encode() if isinstance(key, str) else key)

    def encrypt(self, value: str | None) -> str | None:
        return None if value is None else self._f.encrypt(value.encode()).decode()

    def decrypt(self, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            return self._f.decrypt(value.encode()).decode()
        except InvalidToken as e:
            raise RuntimeError("Stored token cannot be decrypted; STUDIO_SECRET_KEY changed? Reconnect the account.") from e
