
from pathlib import Path

import pytest

from crypto.encrypt import encrypt_file
from crypto.decrypt import decrypt_file


def create_encrypted_file(tmp_path):
    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"

    original.write_text(
        "SecureVault integrity verification test.",
        encoding="utf-8"
    )

    encrypt_file(
        original,
        encrypted,
        "CorrectPassword@123"
    )

    return original, encrypted


def test_modified_ciphertext_rejected(tmp_path):
    original, encrypted = create_encrypted_file(tmp_path)

    data = bytearray(encrypted.read_bytes())
    data[-1] ^= 0x01
    encrypted.write_bytes(data)

    output = tmp_path / "recovered.txt"

    with pytest.raises(ValueError):
        decrypt_file(
            encrypted,
            output,
            "CorrectPassword@123"
        )

    assert not output.exists()


def test_modified_authentication_tag_rejected(tmp_path):
    original, encrypted = create_encrypted_file(tmp_path)

    data = bytearray(encrypted.read_bytes())
    data[-1] ^= 0x80
    encrypted.write_bytes(data)

    output = tmp_path / "recovered.txt"

    with pytest.raises(ValueError):
        decrypt_file(
            encrypted,
            output,
            "CorrectPassword@123"
        )

    assert not output.exists()


def test_invalid_header_rejected(tmp_path):
    original, encrypted = create_encrypted_file(tmp_path)

    data = bytearray(encrypted.read_bytes())
    data[0:4] = b"BAD!"
    encrypted.write_bytes(data)

    output = tmp_path / "recovered.txt"

    with pytest.raises(ValueError):
        decrypt_file(
            encrypted,
            output,
            "CorrectPassword@123"
        )

    assert not output.exists()
