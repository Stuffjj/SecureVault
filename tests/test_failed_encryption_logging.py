from io import BytesIO
from unittest.mock import patch

from app import app
from database.db import FileOperation, db
from routes import encryption


def test_failed_encryption_is_logged(tmp_path, monkeypatch):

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

    # Simulate an encryption failure
    with app.test_client() as client:

        with patch(
            "routes.encryption.encrypt_file",
            side_effect=OSError("Simulated encryption failure")
        ):
            response = client.post(
                "/encrypt",
                data={
                    "file": (
                        BytesIO(b"Failed encryption logging test"),
                        "pytest_failed_test.txt"
                    ),
                    "password": "TestPassword@123"
                },
                content_type="multipart/form-data"
            )

    assert response.status_code == 500

    # Verify the failed operation was recorded in SQLite
    with app.app_context():

        record = FileOperation.query.filter_by(
            original_filename="pytest_failed_test.txt",
            operation="ENCRYPT",
            status="FAILED"
        ).order_by(FileOperation.id.desc()).first()

        assert record is not None, (
            "Failed encryption was not logged!"
        )

        assert record.status == "FAILED"

        # Remove the test record
        db.session.delete(record)
        db.session.commit()

    # Verify temporary plaintext was removed
    assert list(upload_folder.iterdir()) == []