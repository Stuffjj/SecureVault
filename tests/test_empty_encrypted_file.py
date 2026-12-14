from io import BytesIO

from app import app
from routes import decryption


def test_empty_encrypted_file_rejected(tmp_path, monkeypatch):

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

    with app.test_client() as client:

        response = client.post(
            "/decrypt",
            data={
                "file": (
                    BytesIO(b""),
                    "empty_test.enc"
                ),
                "password": "TestPassword@123"
            },
            content_type="multipart/form-data"
        )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "Empty encrypted files are not allowed."
    )

    # Confirm no decrypted file was created
    assert list(decrypted_folder.iterdir()) == []