
import os
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


# Encryption configuration
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
ITERATIONS = 600_000

MAGIC_HEADER = b"FET1"


def derive_key(password: str, salt: bytes) -> bytes:
    """Generate a 256-bit encryption key from a password."""

    if not password:
        raise ValueError("Password cannot be empty.")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=ITERATIONS,
    )

    return kdf.derive(password.encode("utf-8"))


def encrypt_file(input_path, output_path, password):
    """Encrypt a file using AES-256-GCM."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Input file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Output must not overwrite the original file.")

    if destination.exists():
        raise FileExistsError("Output file already exists.")

    plaintext = source.read_bytes()

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    key = derive_key(password, salt)

    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext,
        MAGIC_HEADER
    )

    encrypted_data = (
        MAGIC_HEADER + salt + nonce + ciphertext
    )

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(encrypted_data)

    return destination
