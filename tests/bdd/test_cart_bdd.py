import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenario, then, when

from pages.home_page import HomePage


pytestmark = [pytest.mark.bdd, pytest.mark.ui]

def test_cart_add_searched_product_shows_quantity_and_line_total():
    """Goal: verify the cart quantity and line total for a product found by search.
    Precondition: a signed-in test shopper has an empty cart and the product is available.
    Expected: the cart shows the selected product and quantity, with line total equal to unit price times quantity.
    """


_cart_scenario = scenario(
    "cart.feature", "The cart shows the selected quantity and correct line total"
)(test_cart_add_searched_product_shows_quantity_and_line_total)
# pytest-bdd replaces the test's docstring with the scenario title.
_cart_scenario.__doc__ = test_cart_add_searched_product_shows_quantity_and_line_total.__doc__
test_cart_add_searched_product_shows_quantity_and_line_total = _cart_scenario


@given("I am a signed-in shopper with an empty cart", target_fixture="home")
def open_catalog(isolated_cart_page):
    return HomePage(isolated_cart_page).open()


@when(parsers.parse('I search for "{keyword}" and open "{product}"'), target_fixture="product_page")
def open_searched_product(home, keyword, product):
    home.search(keyword)
    expect(home.search_completed).to_be_visible()
    expect(home.product_card(product)).to_be_visible()
    product_page = home.open_product(product)
    expect(product_page.name).to_have_text(product)
    return product_page


@when(parsers.parse("I add {quantity:d} units to my cart"), target_fixture="unit_price")
def add_quantity(product_page, quantity):
    expect(product_page.add_to_cart_button).to_be_enabled()
    unit_price = product_page.price()
    product_page.add_to_cart(quantity=quantity)
    expect(product_page.cart_quantity).to_have_text(str(quantity))
    return unit_price


@then(parsers.parse('my cart contains {quantity:d} units of "{product}"'), target_fixture="cart")
def check_cart_quantity(product_page, quantity, product):
    cart = product_page.go_to_cart()
    expect(cart.product_titles).to_have_text([product])
    expect(cart.quantities.first).to_have_value(str(quantity))
    return cart


@then(parsers.parse("the line total equals the unit price times {quantity:d}"))
def check_line_total(cart, quantity, unit_price):
    expect(cart.line_prices).to_have_count(1)
    assert cart.line_totals() == [pytest.approx(unit_price * quantity)]
