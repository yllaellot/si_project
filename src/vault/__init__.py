"""Encrypt a single file with a random key protected by a password."""

from os import urandom
from struct import Struct

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

_MAGIC = b"VLT1"
# Version, salt, wrapping nonce, wrapped key with tag, data nonce.
_HEADER = Struct(">4s16s12s48s12s")


def _wrapping_cipher(password: str, salt: bytes) -> AESGCM:
    if not password:
        raise ValueError("Пароль не может быть пустым")
    kdf = Argon2id(
        salt=salt, length=32, iterations=3, lanes=4, memory_cost=65536
    )
    return AESGCM(kdf.derive(password.encode()))


def _header(key: bytes, password: str, nonce: bytes) -> bytes:
    salt = urandom(16)
    wrap_nonce = urandom(12)
    cipher = _wrapping_cipher(password, salt)
    wrapped = cipher.encrypt(wrap_nonce, key, _MAGIC + nonce)
    return _HEADER.pack(_MAGIC, salt, wrap_nonce, wrapped, nonce)


def encrypt(data: bytes, password: str) -> bytes:
    key = AESGCM.generate_key(bit_length=256)
    nonce = urandom(12)
    header = _header(key, password, nonce)
    return header + AESGCM(key).encrypt(nonce, data, _MAGIC)


def _unlock(blob: bytes, password: str) -> tuple[bytes, bytes]:
    if len(blob) < _HEADER.size + 16 or not blob.startswith(_MAGIC):
        raise ValueError("Некорректный формат файла")
    magic, salt, wrap_nonce, wrapped, nonce = _HEADER.unpack_from(blob)
    cipher = _wrapping_cipher(password, salt)
    key = cipher.decrypt(wrap_nonce, wrapped, magic + nonce)
    return key, nonce


def decrypt(blob: bytes, password: str) -> bytes:
    key, nonce = _unlock(blob, password)
    return AESGCM(key).decrypt(nonce, blob[_HEADER.size :], _MAGIC)


def change_password(blob: bytes, old: str, new: str) -> bytes:
    key, nonce = _unlock(blob, old)
    ciphertext = blob[_HEADER.size :]
    # Authenticate the entire file before issuing a replacement header.
    AESGCM(key).decrypt(nonce, ciphertext, _MAGIC)
    return _header(key, new, nonce) + ciphertext
