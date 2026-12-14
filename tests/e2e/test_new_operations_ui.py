from uuid import uuid4

import pytest
import requests
from playwright.sync_api import Page, expect


@pytest.fixture
def logged_in_page(page: Page, fastapi_server: str) -> Page:
    base = fastapi_server.rstrip("/")
    username = f"e2e_{uuid4().hex[:10]}"
    password = "SecurePass123!"

    reg = requests.post(f"{base}/auth/register", json={
        "first_name": "E2E",
        "last_name": "Tester",
        "email": f"{username}@example.com",
        "username": username,
        "password": password,
        "confirm_password": password,
    })
    assert reg.status_code == 201, reg.text

    page.goto(f"{base}/login")
    page.fill("#username", username)
    page.fill("#password", password)
    page.click('button[type="submit"]')
    page.wait_for_url("**/dashboard")
    return page


def _calculate(page: Page, calc_type: str, numbers: str):
    page.select_option("#calcType", calc_type)
    page.fill("#calcInputs", numbers)
    page.click('#calculationForm button[type="submit"]')


@pytest.mark.e2e
def test_exponentiation_shows_in_history(logged_in_page: Page):
    page = logged_in_page
    _calculate(page, "exponentiation", "2, 3")

    expect(page.locator("#successMessage")).to_contain_text("Calculation complete: 8")
    row = page.locator("#calculationsTable tr", has_text="exponentiation")
    expect(row).to_have_count(1)
    expect(row).to_contain_text("2, 3")
    expect(row.locator("td").nth(2)).to_have_text("8")


@pytest.mark.e2e
def test_modulus_shows_in_history(logged_in_page: Page):
    page = logged_in_page
    _calculate(page, "modulus", "10, 3")

    expect(page.locator("#successMessage")).to_contain_text("Calculation complete: 1")
    row = page.locator("#calculationsTable tr", has_text="modulus")
    expect(row).to_have_count(1)
    expect(row.locator("td").nth(2)).to_have_text("1")


@pytest.mark.e2e
def test_modulus_by_zero_shows_error(logged_in_page: Page):
    page = logged_in_page
    _calculate(page, "modulus", "10, 0")

    expect(page.locator("#errorAlert")).to_be_visible()
    expect(page.locator("#errorMessage")).to_contain_text("modulus by zero")
    expect(page.locator("#calculationsTable tr", has_text="modulus")).to_have_count(0)


@pytest.mark.e2e
def test_exponentiation_not_real_number_shows_error(logged_in_page: Page):
    page = logged_in_page
    _calculate(page, "exponentiation", "-8, 0.5")

    expect(page.locator("#errorAlert")).to_be_visible()
    expect(page.locator("#errorMessage")).to_contain_text("not a real number")


@pytest.mark.e2e
def test_single_number_blocked_by_client_validation(logged_in_page: Page):
    page = logged_in_page
    _calculate(page, "exponentiation", "5")

    expect(page.locator("#errorMessage")).to_contain_text("at least two valid numbers")