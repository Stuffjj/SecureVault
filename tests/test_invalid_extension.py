from io import BytesIO

from app import app


def test_invalid_file_extension_rejected():

    with app.test_client() as client:

        response = client.post(
            "/encrypt",
            data={
                "file": (
                    BytesIO(b"Unsupported file test"),
                    "malicious.exe"
                ),
                "password": "TestPassword@123"
            },
            content_type="multipart/form-data"
        )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "File type not allowed."
    )