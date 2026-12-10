import re

import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage
from pages.home_page import HomePage
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_search_keyword_shows_only_matching_products(page):
    """Goal: verify that search filters the product grid.
    Precondition: the catalog includes products matching pliers.
    Expected: at least one product is shown and every name contains pliers."""
    home = HomePage(page).open().search("pliers")
    expect(home.search_completed).to_be_visible()
    expect(home.product_names.first).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names, "Search returned no products"
    assert all("pliers" in name.lower() for name in names), names


@pytest.mark.smoke
def test_product_add_quantity_three_updates_cart_badge(logged_in_page):
    """Goal: verify that adding a product uses the selected quantity.
    Precondition: Claw Hammer is available and the API-created test account has an empty cart.
    Expected: the cart badge shows 3 after adding three hammers."""
    product = HomePage(logged_in_page).open().open_product("Claw Hammer")
    product.add_to_cart(quantity=3)
    expect(product.cart_quantity).to_have_text("3")


@pytest.mark.smoke
def test_login_invalid_credentials_shows_error_and_stays_on_login(page):
    """Goal: verify that invalid credentials are rejected.
    Precondition: the email address does not belong to an account.
    Expected: an invalid credentials message appears and the URL stays on /auth/login."""
    login = LoginPage(page).open().login("nobody-here@example.com", "Wrong-Password-123")
    expect(login.error).to_contain_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login$"))


@pytest.mark.smoke
def test_contact_empty_form_shows_required_errors(page):
    """Goal: verify that the contact form requires a subject and a message.
    Precondition: the contact form is blank.
    Expected: required-field messages appear for the subject and the message."""
    contact = ContactPage(page).open().submit()
    expect(contact.errors).to_contain_text(["Subject is required", "Message is required"])
