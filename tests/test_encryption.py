from crypto.encrypt import encrypt_file
from crypto.decrypt import decrypt_file


def test_encryption_and_decryption(tmp_path):
    # Create a temporary original file
    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"
    decrypted = tmp_path / "restored.txt"

    password = "TestPassword@123"
    original_content = b"Hello Sujan! This is my encryption test."

    original.write_bytes(original_content)

    # Encrypt the file
    encrypt_file(original, encrypted, password)

    assert encrypted.exists(), "Encrypted file was not created!"

    # Decrypt the file
    decrypt_file(encrypted, decrypted, password)

    assert decrypted.exists(), "Decrypted file was not created!"

    # Verify file integrity
    assert original.read_bytes() == decrypted.read_bytes()

    print("Encryption successful!")
    print("Decryption successful!")
    print("File integrity verified!")