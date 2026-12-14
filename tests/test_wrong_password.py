from app import app
from crypto.encrypt import encrypt_file
from routes import decryption


def test_wrong_password_rejected(tmp_path, monkeypatch):

    upload_folder = tmp_path / "uploads"
    decrypted_folder = tmp_path / "decrypted_files"

    upload_folder.mkdir()
    decrypted_folder.mkdir()

    monkeypatch.setattr(
        decryption, "UPLOAD_FOLDER", upload_folder
    )

    monkeypatch.setattr(
        decryption, "DECRYPTED_FOLDER", decrypted_folder
    )

    # Create and encrypt a test file
    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"

    original.write_text(
        "Testing wrong password protection.",
        encoding="utf-8"
    )

    encrypt_file(
        original,
        encrypted,
        "CorrectPassword@123"
    )

    # Attempt decryption with an incorrect password
    with app.test_client() as client:

        with open(encrypted, "rb") as file:
            response = client.post(
                "/decrypt",
                data={
                    "file": (file, "original.txt.enc"),
                    "password": "WrongPassword@999"
                },
                content_type="multipart/form-data"
            )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "Decryption failed. Check the password and encrypted file."
    )

    # No decrypted file should be created
    assert list(decrypted_folder.iterdir()) == []