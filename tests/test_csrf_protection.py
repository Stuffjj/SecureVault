
import re

from app import app


def get_csrf_token(client):
    response = client.get("/")
    assert response.status_code == 200

    html = response.get_data(as_text=True)

    match = re.search(
        r'<meta name="csrf-token" content="([^"]+)"',
        html
    )

    assert match is not None
    return match.group(1)


def test_post_without_csrf_token_rejected():
    with app.test_client() as client:
        response = client.post("/encrypt")

        assert response.status_code == 400


def test_post_with_invalid_csrf_token_rejected():
    with app.test_client() as client:
        response = client.post(
            "/encrypt",
            headers={"X-CSRFToken": "invalid-token"}
        )

        assert response.status_code == 400


def test_post_with_valid_csrf_token_passes_csrf_check():
    with app.test_client() as client:
        token = get_csrf_token(client)

        response = client.post(
            "/encrypt",
            headers={"X-CSRFToken": token}
        )

        # CSRF validation succeeds.
        # The route then rejects the request because no file was supplied.
        assert response.status_code == 400
        assert response.get_json()["error"] == (
            "Please select a file."
        )
