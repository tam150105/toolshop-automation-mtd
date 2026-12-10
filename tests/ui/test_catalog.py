import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage


pytestmark = pytest.mark.ui


@pytest.mark.parametrize("order", ["price,asc", "price,desc"])
def test_product_list_price_sort_matches_selected_order(page, order):
    """Goal: verify sorting in both price directions.
    Precondition: the catalog contains products at different prices.
    Expected: the displayed prices follow the selected order."""
    home = HomePage(page).open()
    expect(home.product_prices.first).to_be_visible()
    home.sort_by(order)
    expect(home.sorting_completed).to_be_visible()

    prices = home.prices()
    assert len(set(prices)) >= 2, "The price order needs at least two distinct prices to verify it"
    assert prices == sorted(prices, reverse=order == "price,desc"), prices


def test_product_list_price_slider_excludes_products_over_limit(page):
    """Goal: verify that the price slider filters the product grid.
    Precondition: the first page contains products at different prices.
    Expected: an initially visible product above the new limit disappears and all shown prices fit."""
    home = HomePage(page).open()
    expect(home.product_prices.first).to_be_visible()
    original_prices = home.prices()
    cheapest, most_expensive = min(original_prices), max(original_prices)
    assert cheapest < most_expensive, "The filter needs products at different prices"
    excluded_name, _ = home.listed_product(original_prices.index(most_expensive))

    home.lower_price_limit((cheapest + most_expensive) / 2)
    new_limit = home.price_limit()
    assert cheapest <= new_limit < most_expensive, new_limit
    expect(home.product_card(excluded_name)).to_have_count(0)
    expect(home.product_prices.first).to_be_visible()
    filtered_prices = home.prices()
    assert filtered_prices and all(price <= new_limit for price in filtered_prices), filtered_prices


def test_product_detail_open_from_catalog_shows_matching_name_and_price(page):
    """Goal: verify that product details match the catalog card.
    Precondition: the catalog contains at least one product.
    Expected: the detail page shows the selected product name and price."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    name, listed_price = home.listed_product(0)

    product = home.open_product(name)
    expect(product.name).to_contain_text(name)
    assert product.price() == pytest.approx(listed_price)
