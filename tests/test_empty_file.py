from io import BytesIO

from app import app
from routes import encryption


def test_empty_file_rejected(tmp_path, monkeypatch):

    upload_folder = tmp_path / "uploads"
    encrypted_folder = tmp_path / "encrypted_files"

    upload_folder.mkdir()
    encrypted_folder.mkdir()

    monkeypatch.setattr(
        encryption, "UPLOAD_FOLDER", upload_folder
    )

    monkeypatch.setattr(
        encryption, "ENCRYPTED_FOLDER", encrypted_folder
    )

    with app.test_client() as client:

        response = client.post(
            "/encrypt",
            data={
                "file": (
                    BytesIO(b""),
                    "empty_test.txt"
                ),
                "password": "EmptyTest@123"
            },
            content_type="multipart/form-data"
        )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "Empty files are not allowed."
    )

    # Confirm no encrypted file was created
    assert list(encrypted_folder.iterdir()) == []