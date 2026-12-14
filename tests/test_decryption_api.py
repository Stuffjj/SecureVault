from crypto.encrypt import encrypt_file
from app import app
from routes import decryption


def test_decryption_api(tmp_path, monkeypatch):
    # Create temporary folders for this test
    upload_folder = tmp_path / "uploads"
    decrypted_folder = tmp_path / "decrypted_files"

    upload_folder.mkdir()
    decrypted_folder.mkdir()

    # Redirect the route to temporary folders
    monkeypatch.setattr(
        decryption, "UPLOAD_FOLDER", upload_folder
    )
    monkeypatch.setattr(
        decryption, "DECRYPTED_FOLDER", decrypted_folder
    )

    # Prepare a test file and encrypt it
    original = tmp_path / "api_test.txt"
    encrypted = tmp_path / "api_test.txt.enc"

    original_content = b"File Encryption API test content."
    original.write_bytes(original_content)

    password = "ApiTestPassword@123"
    encrypt_file(original, encrypted, password)

    # Submit encrypted file to the API
    with app.test_client() as client:
        with open(encrypted, "rb") as file:
            response = client.post(
                "/decrypt",
                data={
                    "file": (file, "api_test.txt.enc"),
                    "password": password
                },
                content_type="multipart/form-data"
            )

    assert response.status_code == 200, response.get_json()

    result = response.get_json()
    assert "decrypted_file" in result

    # Verify the decrypted file
    decrypted_file = decrypted_folder / result["decrypted_file"]

    assert decrypted_file.exists()
    assert decrypted_file.read_bytes() == original_content

    print("Decryption API successful!")
    print("File integrity verified!")