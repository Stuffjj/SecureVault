from io import BytesIO

from app import app


def test_invalid_decryption_extension_rejected():

    with app.test_client() as client:

        response = client.post(
            "/decrypt",
            data={
                "file": (
                    BytesIO(b"Invalid encrypted file"),
                    "malicious.exe"
                ),
                "password": "TestPassword@123"
            },
            content_type="multipart/form-data"
        )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "Please upload a valid .enc file."
    )