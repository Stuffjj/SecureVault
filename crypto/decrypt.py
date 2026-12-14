
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from crypto.encrypt import (
    derive_key,
    MAGIC_HEADER,
    SALT_SIZE,
    NONCE_SIZE,
)


def decrypt_file(input_path, output_path, password):
    """Decrypt and authenticate an AES-256-GCM encrypted file."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Encrypted file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Output must not overwrite the encrypted file.")

    if destination.exists():
        raise FileExistsError("Output file already exists.")

    encrypted_data = source.read_bytes()

    minimum_size = len(MAGIC_HEADER) + SALT_SIZE + NONCE_SIZE + 16

    if len(encrypted_data) < minimum_size:
        raise ValueError("Invalid or incomplete encrypted file.")

    header = encrypted_data[:4]

    if header != MAGIC_HEADER:
        raise ValueError("Unsupported encrypted file format.")

    offset = len(MAGIC_HEADER)

    salt = encrypted_data[offset:offset + SALT_SIZE]
    offset += SALT_SIZE

    nonce = encrypted_data[offset:offset + NONCE_SIZE]
    offset += NONCE_SIZE

    ciphertext = encrypted_data[offset:]

    key = derive_key(password, salt)

    aesgcm = AESGCM(key)

    try:
        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext,
            MAGIC_HEADER
        )
    except InvalidTag:
        raise ValueError(
            "Decryption failed: incorrect password or modified file."
        ) from None

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(plaintext)

    return destination
