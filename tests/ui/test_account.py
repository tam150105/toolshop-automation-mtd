import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage


@pytest.mark.ui
def test_account_logged_in_page_shows_user_menu(logged_in_page):
    """Goal: verify saved login session opens the account page.
    Precondition: logged_in_page fixture provides authenticated storage_state.
    Expected: AccountPage shows 'My account' title and user menu contains 'QA Bot'."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")
