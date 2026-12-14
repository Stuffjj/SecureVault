from io import BytesIO

from app import app
from routes import encryption


def test_unique_encrypted_filenames(tmp_path, monkeypatch):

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

    results = []

    with app.test_client() as client:

        for attempt in range(2):

            response = client.post(
                "/encrypt",
                data={
                    "file": (
                        BytesIO(
                            f"Unique filename test {attempt}".encode()
                        ),
                        "duplicate_test.txt"
                    ),
                    "password": "UniqueTest@123"
                },
                content_type="multipart/form-data"
            )

            assert response.status_code == 200

            results.append(
                response.get_json()["encrypted_file"]
            )

    # Confirm both encrypted filenames are different
    assert results[0] != results[1]

    assert (encrypted_folder / results[0]).exists()
    assert (encrypted_folder / results[1]).exists()

    # Confirm temporary plaintext uploads were removed
    assert list(upload_folder.iterdir()) == []