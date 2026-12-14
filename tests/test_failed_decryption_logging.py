from app import app
from crypto.encrypt import encrypt_file
from database.db import FileOperation, db
from routes import decryption


def test_failed_decryption_is_logged(tmp_path, monkeypatch):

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

    # Prepare an encrypted test file
    original = tmp_path / "pytest_failed_decrypt.txt"
    encrypted = tmp_path / "pytest_failed_decrypt.txt.enc"

    original.write_text(
        "Testing failed decryption logging.",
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
                    "file": (file, encrypted.name),
                    "password": "IncorrectPassword@999"
                },
                content_type="multipart/form-data"
            )

    assert response.status_code == 400

    # Verify the failed attempt was recorded in SQLite
    with app.app_context():

        record = FileOperation.query.filter_by(
            original_filename="pytest_failed_decrypt.txt",
            operation="DECRYPT",
            status="FAILED"
        ).order_by(FileOperation.id.desc()).first()

        assert record is not None, (
            "Failed decryption was not logged!"
        )

        assert record.status == "FAILED"

        # Clean up this test record
        db.session.delete(record)
        db.session.commit()

    # No decrypted file should exist
    assert list(decrypted_folder.iterdir()) == []