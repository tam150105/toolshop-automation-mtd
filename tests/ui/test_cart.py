import pytest
from playwright.sync_api import expect

from pages.product_page import ProductPage


pytestmark = pytest.mark.ui


def find_purchasable_product(api, quantity):
    page_number = 1
    while True:
        response = api.get("/products", params={"page": page_number})
        assert response.ok, f"Cannot read catalog page {page_number}: HTTP {response.status}"
        catalog = response.json()
        for item in catalog["data"]:
            if item["is_rental"] or (quantity > 1 and item["name"] == "Thor Hammer"):
                continue  # Toolshop limits Thor Hammer to one per cart.
            # Some catalogs expose an exact stock count; others expose only availability.
            if "stock" in item and item["stock"] < quantity:
                continue
            if item.get("in_stock", "stock" in item):
                return item
        if page_number >= catalog["last_page"]:
            pytest.fail(f"No purchasable product found for {quantity} unit(s)")
        page_number += 1


def test_cart_two_items_line_total_matches_unit_price_times_quantity(isolated_cart_page, api):
    """Goal: verify the line total for two units of one product.
    Precondition: an API-created account has an empty cart and a product is available for two units.
    Expected: the cart line total equals the product's unit price multiplied by two."""
    quantity = 2
    item = find_purchasable_product(api, quantity)
    product = ProductPage(isolated_cart_page).open_by_id(item["id"])
    unit_price = product.price()

    product.add_to_cart(quantity=quantity)
    expect(product.cart_quantity).to_have_text(str(quantity))
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([item["name"]])
    expect(cart.quantities.first).to_have_value(str(quantity))
    expect(cart.line_prices.first).to_be_visible()
    assert cart.line_totals() == [pytest.approx(unit_price * quantity)]


def test_cart_continue_shopping_returns_to_product_grid(isolated_cart_page, api):
    """Goal: verify that a shopper can return to the catalog from the cart.
    Precondition: an API-created account has an empty cart and a product is available to buy.
    Expected: Continue Shopping displays the product grid again."""
    item = find_purchasable_product(api, quantity=1)
    product = ProductPage(isolated_cart_page).open_by_id(item["id"]).add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([item["name"]])

    catalog = cart.return_to_shopping()
    expect(catalog.product_names.first).to_be_visible()

def test_cart_change_quantity_recalculates_line_total(isolated_cart_page, api):
    """Goal: verify the line total is recalculated after editing the cart quantity.
    Precondition: an API-created account has an empty cart and a product supports two units.
    Expected: changing the quantity from one to two updates the line total to twice the unit price.
    """
    initial_quantity = 1
    updated_quantity = 2
    item = find_purchasable_product(api, updated_quantity)
    product = ProductPage(isolated_cart_page).open_by_id(item["id"])
    unit_price = product.price()

    product.add_to_cart(quantity=initial_quantity)
    expect(product.cart_quantity).to_have_text(str(initial_quantity))
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([item["name"]])
    expect(cart.quantities.first).to_have_value(str(initial_quantity))
    expect(cart.line_prices).to_have_text([f"${unit_price:,.2f}"])

    quantity_input = cart.quantities.first
    quantity_input.fill(str(updated_quantity))
    quantity_input.press("Tab")

    expect(quantity_input).to_have_value(str(updated_quantity))
    expected_total = unit_price * updated_quantity
    expect(cart.line_prices).to_have_text([f"${expected_total:,.2f}"])
