from uuid import uuid4
import pytest
import requests


@pytest.fixture
def base_url(fastapi_server: str) -> str:
    return fastapi_server.rstrip("/")


@pytest.fixture
def auth_headers(base_url: str) -> dict:
    user = {
        "first_name": "New",
        "last_name": "Ops",
        "email": f"new.ops{uuid4()}@example.com",
        "username": f"new_ops_{uuid4()}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!",
    }
    reg = requests.post(f"{base_url}/auth/register", json=user)
    assert reg.status_code == 201, reg.text
    login = requests.post(
        f"{base_url}/auth/login",
        json={"username": user["username"], "password": user["password"]},
    )
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _create(base_url, headers, calc_type, inputs):
    return requests.post(
        f"{base_url}/calculations",
        json={"type": calc_type, "inputs": inputs},
        headers=headers,
    )


def test_create_exponentiation(base_url, auth_headers):
    response = _create(base_url, auth_headers, "exponentiation", [2, 3])
    assert response.status_code == 201, response.text
    assert response.json()["result"] == 8


def test_create_exponentiation_chained(base_url, auth_headers):
    # Left to right: (2 ** 3) ** 2 = 64
    response = _create(base_url, auth_headers, "exponentiation", [2, 3, 2])
    assert response.status_code == 201, response.text
    assert response.json()["result"] == 64


def test_exponentiation_not_real_number(base_url, auth_headers):
    response = _create(base_url, auth_headers, "exponentiation", [-8, 0.5])
    assert response.status_code == 400


def test_exponentiation_zero_to_negative_power(base_url, auth_headers):
    response = _create(base_url, auth_headers, "exponentiation", [0, -1])
    assert response.status_code == 400


def test_create_modulus(base_url, auth_headers):
    response = _create(base_url, auth_headers, "modulus", [10, 3])
    assert response.status_code == 201, response.text
    assert response.json()["result"] == 1


def test_modulus_by_zero_rejected(base_url, auth_headers):
    response = _create(base_url, auth_headers, "modulus", [10, 0])
    assert response.status_code == 422


def test_unsupported_type_rejected(base_url, auth_headers):
    response = _create(base_url, auth_headers, "square_root", [25, 2])
    assert response.status_code == 422


def test_new_types_appear_in_history_and_update(base_url, auth_headers):
    created = _create(base_url, auth_headers, "modulus", [10, 3]).json()

    listing = requests.get(f"{base_url}/calculations", headers=auth_headers)
    assert listing.status_code == 200
    assert any(c["id"] == created["id"] and c["type"] == "modulus" for c in listing.json())

    updated = requests.put(
        f"{base_url}/calculations/{created['id']}",
        json={"inputs": [20, 6]},
        headers=auth_headers,
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["result"] == 2