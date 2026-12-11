
import pytest
from playwright.sync_api import Page
from core.actions import BrowserActions


@pytest.mark.parametrize(
    "username,password,expected_type,expected_result",
    [
        pytest.param(
            "standard_user",
            "secret_sauce",
            "success",
            "https://www.saucedemo.com/inventory.html",
            id="TC_001_Valid_Login"
        ),

        pytest.param(
            "standard_user",
            "wrong_password",
            "error",
            "Username and password do not match",
            id="TC_002_Invalid_Password"
        ),

        pytest.param(
            "",
            "secret_sauce",
            "error",
            "Username is required",
            id="TC_003_Empty_Username"
        ),

        pytest.param(
            "standard_user",
            "",
            "error",
            "Password is required",
            id="TC_004_Empty_Password"
        ),

        pytest.param(
            "locked_out_user",
            "secret_sauce",
            "error",
            "Sorry, this user has been locked out",
            id="TC_005_Locked_User"
        ),

        pytest.param(
            "invalid_user",
            "secret_sauce",
            "error",
            "Username and password do not match",
            id="TC_006_Invalid_Username"
        )
    ]
)


def test_login(
    page: Page,
    username,
    password,
    expected_type,
    expected_result
):

    actions = BrowserActions(page)

    # Open website
    actions.navigate("https://www.saucedemo.com/")

    # Enter credentials
    actions.fill("#user-name", username)
    actions.fill("#password", password)

    # Click login
    actions.click("#login-button")

    # Validate result
    if expected_type == "success":

        actions.assert_url(expected_result)

    else:

        actions.assert_text(
            "[data-test='error']",
            expected_result
        )
