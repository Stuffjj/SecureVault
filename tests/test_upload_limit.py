from io import BytesIO

from app import app


def test_oversized_upload_rejected():

    with app.test_client() as client:

        response = client.post(
            "/encrypt",
            data={
                "file": (
                    BytesIO(b"A" * (17 * 1024 * 1024)),
                    "large_test.txt"
                ),
                "password": "UploadTest@123"
            },
            content_type="multipart/form-data"
        )

    assert response.status_code == 413