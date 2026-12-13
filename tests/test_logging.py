
import hashlib
from unittest.mock import patch

from app.services.logger import access_logger


def test_anonymous_request_logging(client):
    with patch.object(access_logger, "info") as logger:
        response = client.get("/cars")

        assert response.status_code == 401

        assert any(
            "anonymous" in call.args
            for call in logger.call_args_list
        )


def test_authenticated_request_logging(client, headers):
    api_key = headers["X-API-Key"]

    expected_id = hashlib.sha256(
        api_key.encode("utf-8")
    ).hexdigest()[:16]

    with patch.object(access_logger, "info") as logger:
        response = client.get("/cars", headers=headers)

        assert response.status_code == 200

        assert any(
            expected_id in call.args
            for call in logger.call_args_list
        )

        assert all(
            api_key not in str(call)
            for call in logger.call_args_list
        )


def test_invalid_key_logging(client):
    invalid_key = "wrong_key"

    expected_id = hashlib.sha256(
        invalid_key.encode("utf-8")
    ).hexdigest()[:16]

    with patch.object(access_logger, "info") as logger:
        response = client.get(
            "/cars",
            headers={"X-API-Key": invalid_key},
        )

        assert response.status_code == 401

        assert any(
            expected_id in call.args
            for call in logger.call_args_list
        )
