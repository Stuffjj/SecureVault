from app import app
from crypto.encrypt import encrypt_file
from routes import decryption


def test_unique_decrypted_filenames(tmp_path, monkeypatch):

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

    # Create an encrypted test file
    original = tmp_path / "api_test.txt"
    encrypted = tmp_path / "api_test.txt.enc"

    original_content = b"Testing unique decrypted filenames."

    original.write_bytes(original_content)

    encrypt_file(
        original,
        encrypted,
        "ApiTestPassword@123"
    )

    results = []

    with app.test_client() as client:

        for attempt in range(2):

            with open(encrypted, "rb") as file:
                response = client.post(
                    "/decrypt",
                    data={
                        "file": (file, "api_test.txt.enc"),
                        "password": "ApiTestPassword@123"
                    },
                    content_type="multipart/form-data"
                )

            assert response.status_code == 200

            results.append(
                response.get_json()["decrypted_file"]
            )

    # Confirm decrypted filenames are unique
    assert results[0] != results[1]

    # Confirm both decrypted files exist and match
    for filename in results:
        decrypted_file = decrypted_folder / filename

        assert decrypted_file.exists()
        assert decrypted_file.read_bytes() == original_content

    # Confirm temporary encrypted uploads were removed
    assert list(upload_folder.iterdir()) == []