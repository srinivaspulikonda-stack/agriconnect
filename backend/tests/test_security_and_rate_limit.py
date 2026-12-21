import os

from fastapi.testclient import TestClient

from app.main import app
from app.utils.rate_limit import rate_limiter


def test_rate_limit_and_no_sensitive_leaks(client: TestClient):
    # Verify login response never leaks password_hash or token_version
    reg = client.post(
        "/api/v1/auth/register/customer",
        json={
            "full_name": "Rate Limit Tester",
            "email": "ratelimit@example.com",
            "mobile_number": "9000011122",
            "password": "SafeUser@123",
            "confirm_password": "SafeUser@123",
            "state": "Telangana",
            "district": "Hyderabad",
            "address": "Plot 9, Banjara Hills",
        },
    )
    assert reg.status_code == 201
    user_json = reg.json()["user"]
    assert "password_hash" not in user_json
    assert "token_version" not in user_json

    # Temporarily enable rate limiter to test 429 protection on login endpoint
    prev = os.environ.get("DISABLE_RATE_LIMIT_FOR_TESTS")
    os.environ["DISABLE_RATE_LIMIT_FOR_TESTS"] = "0"
    rate_limiter.reset()
    try:
        hit_429 = False
        for _ in range(25):
            resp = client.post(
                "/api/v1/auth/login",
                json={"email": "ratelimit@example.com", "password": "WrongPassword1"},
            )
            if resp.status_code == 429:
                hit_429 = True
                break
        assert hit_429 is True
    finally:
        rate_limiter.reset()
        if prev is None:
            os.environ.pop("DISABLE_RATE_LIMIT_FOR_TESTS", None)
        else:
            os.environ["DISABLE_RATE_LIMIT_FOR_TESTS"] = prev
