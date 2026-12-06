"""Шифрование резервных копий: PBKDF2-HMAC-SHA256 + Fernet (AES-128-CBC + HMAC-SHA256)."""
import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT_SIZE = 16
ITERATIONS = 200_000


def derive_key(password: str, salt: bytes) -> bytes:
    """Выводит 32-байтовый ключ Fernet из пароля и соли."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def encrypt_file(src_path: str, dst_path: str, password: str) -> None:
    """Шифрует файл. Формат: [16 байт соли][Fernet-токен]."""
    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    f = Fernet(key)
    data = open(src_path, "rb").read()
    token = f.encrypt(data)
    with open(dst_path, "wb") as out:
        out.write(salt + token)


def decrypt_file(src_path: str, dst_path: str, password: str) -> bool:
    """Расшифровывает файл. Возвращает True при успехе, False при неверном пароле/повреждении."""
    raw = open(src_path, "rb").read()
    if len(raw) < SALT_SIZE + 1:
        return False
    salt, token = raw[:SALT_SIZE], raw[SALT_SIZE:]
    key = derive_key(password, salt)
    f = Fernet(key)
    try:
        data = f.decrypt(token)
    except InvalidToken:
        return False
    with open(dst_path, "wb") as out:
        out.write(data)
    return True