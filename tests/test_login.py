
from playwright.sync_api import Page, expect


# TC_LOGIN_001: Valid Login
def test_valid_login(page: Page):

    page.goto("https://www.saucedemo.com/")

    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()

    expect(page).to_have_url(
        "https://www.saucedemo.com/inventory.html"
    )


# TC_LOGIN_002: Invalid Password
def test_invalid_password(page: Page):

    page.goto("https://www.saucedemo.com/")

    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("wrong_password")
    page.locator("#login-button").click()

    expect(
        page.locator("[data-test='error']")
    ).to_contain_text("Username and password do not match")


# TC_LOGIN_003: Empty Username
def test_empty_username(page: Page):

    page.goto("https://www.saucedemo.com/")

    page.locator("#user-name").fill("")
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()

    expect(
        page.locator("[data-test='error']")
    ).to_contain_text("Username is required")


# TC_LOGIN_004: Empty Password
def test_empty_password(page: Page):

    page.goto("https://www.saucedemo.com/")

    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("")
    page.locator("#login-button").click()

    expect(
        page.locator("[data-test='error']")
    ).to_contain_text("Password is required")
