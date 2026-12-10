import json
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

PRODUCT_LIST = re.compile(r"/products(\?.*)?$")
EMPTY_PAGE = {
    "current_page": 1,
    "data": [],
    "from": None,
    "last_page": 1,
    "per_page": 9,
    "to": None,
    "total": 0,
}


@pytest.mark.ui
def test_home_without_images_still_lists_products(page):
    """Goal: verify the home page works when image requests are blocked.
    Precondition: image requests aborted via page.route.
    Expected: product names are visible and at least one image request was blocked."""
    blocked = []

    def block(route):
        blocked.append(route.request.url)
        route.abort()

    page.route(re.compile(r"\.(png|jpe?g|webp|avif|svg)(\?.*)?$"), block)
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    assert blocked, "no image request was blocked"


@pytest.mark.ui
def test_home_with_empty_product_list_shows_no_results(page):
    """Goal: verify empty state of the product grid.
    Precondition: product list API mocked with EMPTY_PAGE.
    Expected: 'There are no products found.' is shown and 0 product cards."""
    page.route(
        PRODUCT_LIST,
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(EMPTY_PAGE),
        ),
    )
    home = HomePage(page).open()
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.ui
def test_home_when_product_api_fails_page_stays_usable(page):
    """Goal: verify UI resilience when product list API returns 500.
    Precondition: product list API mocked with HTTP 500.
    Expected: 0 product cards and search box remains editable."""
    page.route(PRODUCT_LIST, lambda route: route.fulfill(status=500, body="{}"))
    home = HomePage(page).open()
    expect(home.search_box).to_be_editable()
    expect(home.product_names).to_have_count(0)


@pytest.mark.ui
def test_home_renders_price_from_api_response(page):
    """Goal: verify UI renders the price returned by the API.
    Precondition: real API response intercepted and first product price patched to 999.99.
    Expected: the first product price on the page is '$999.99'."""
    def patch(route):
        response = route.fetch()
        body = response.json()
        body["data"][0]["price"] = 999.99
        route.fulfill(response=response, json=body)

    page.route(PRODUCT_LIST, patch)
    home = HomePage(page).open()
    expect(home.product_prices.first).to_have_text("$999.99")
