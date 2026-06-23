from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.db import models


_fernet = None


def get_fernet():
    global _fernet
    if _fernet is None:
        key = settings.PHI_ENCRYPTION_KEY
        if not key:
            raise ValueError("PHI_ENCRYPTION_KEY is not configured")
        _fernet = Fernet(key.encode() if isinstance(key, str) else key)
    return _fernet


def encrypt_value(value: str) -> str:
    if value is None:
        return None
    return get_fernet().encrypt(value.encode()).decode()


def decrypt_value(value: str) -> str:
    if value is None:
        return None
    try:
        return get_fernet().decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt PHI field") from exc


class EncryptedTextField(models.TextField):
    """Stores Fernet-encrypted plaintext at rest."""

    def get_prep_value(self, value):
        if value is None or value == "":
            return value
        return encrypt_value(value)

    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        return decrypt_value(value)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        return name, path, args, kwargs
