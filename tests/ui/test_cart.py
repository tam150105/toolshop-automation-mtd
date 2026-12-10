import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage


pytestmark = pytest.mark.ui


def test_cart_two_items_line_total_matches_unit_price_times_quantity(isolated_cart_page):
    """Goal: verify the line total for two units of one product.
    Precondition: an API-created account has an empty cart and the catalog has a product.
    Expected: the cart line total equals the product's unit price multiplied by two."""
    home = HomePage(isolated_cart_page).open()
    expect(home.product_names.first).to_be_visible()
    name, _ = home.listed_product(0)
    product = home.open_product(name)
    unit_price = product.price()
    quantity = 2

    product.add_to_cart(quantity=quantity)
    expect(product.cart_quantity).to_have_text(str(quantity))
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([name])
    expect(cart.line_prices.first).to_be_visible()
    assert cart.line_totals() == [pytest.approx(unit_price * quantity)]


def test_cart_continue_shopping_returns_to_product_grid(isolated_cart_page):
    """Goal: verify that a shopper can return to the catalog from the cart.
    Precondition: an API-created account has an empty cart and the catalog has a product.
    Expected: Continue Shopping displays the product grid again."""
    home = HomePage(isolated_cart_page).open()
    expect(home.product_names.first).to_be_visible()
    name, _ = home.listed_product(0)
    product = home.open_product(name).add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([name])

    catalog = cart.return_to_shopping()
    expect(catalog.product_names.first).to_be_visible()
