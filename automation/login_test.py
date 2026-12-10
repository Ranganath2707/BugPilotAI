
from playwright.sync_api import sync_playwright, expect
from pathlib import Path

# Create screenshots folder
Path("screenshots").mkdir(exist_ok=True)

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    try:

        # Step 1: Open website
        page.goto("https://www.saucedemo.com/")

        # Step 2: Enter username
        page.locator("#user-name").fill("standard_user")

        # Step 3: Enter password
        page.locator("#password").fill("secret_sauce")

        # Step 4: Click login button
        page.locator("#login-button").click()

        # Step 5: Validate successful login
        expect(page).to_have_url(
            "https://www.saucedemo.com/inventory.html"
        )

        # Step 6: Capture screenshot
        page.screenshot(
            path="screenshots/login_success.png"
        )

        # Step 7: Display test result
        print("Test Case ID: TC_LOGIN_001")
        print("Scenario: Valid Login")
        print("Expected Result: Inventory Page")
        print("Actual Result: Inventory Page Displayed")
        print("Test Status: PASS")

    except Exception as error:

        print("Test Status: FAIL")
        print("Error:", error)

        page.screenshot(
            path="screenshots/login_failure.png"
        )

        raise

    finally:

        browser.close()
