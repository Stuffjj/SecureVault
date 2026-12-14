
from pathlib import Path

from app import app
from database.db import db, FileOperation


def setup_test_database():
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite://",
    )

    with app.app_context():
        db.drop_all()
        db.create_all()


def test_unauthorized_encrypted_download():
    setup_test_database()

    with app.test_client() as client:
        response = client.get(
            "/download/encrypted/unknown_file.enc"
        )

        assert response.status_code == 404
        assert response.json["error"] == (
            "File not found or download not authorized."
        )


def test_unauthorized_decrypted_download():
    setup_test_database()

    with app.test_client() as client:
        response = client.get(
            "/download/decrypted/unknown_file.png"
        )

        assert response.status_code == 404
        assert response.json["error"] == (
            "File not found or download not authorized."
        )


def test_encrypted_download_path_traversal():
    setup_test_database()

    with app.test_client() as client:
        response = client.get(
            "/download/encrypted/../secret.enc"
        )

        assert response.status_code == 400


def test_decrypted_download_path_traversal():
    setup_test_database()

    with app.test_client() as client:
        response = client.get(
            "/download/decrypted/../secret.txt"
        )

        assert response.status_code == 400
