import json
from pathlib import Path

import pytest

KEYWORDS = json.loads((Path(__file__).parents[2] / "data" / "search_keywords.json").read_text())


@pytest.mark.api
def test_products_first_page_has_pagination_and_product_shape(api):
    """Goal: verify contract of GET /products.
    Precondition: none.
    Expected: pagination keys exist, 0 < len(data) <= per_page, and each product has id, non-empty name, and price > 0."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, response.text()
    body = response.json()
    for key in ("current_page", "data", "per_page", "total", "last_page"):
        assert key in body, f"missing key {key}"
    assert 0 < len(body["data"]) <= body["per_page"]
    for product in body["data"]:
        assert isinstance(product["id"], (str, int))
        assert isinstance(product["name"], str) and product["name"].strip()
        assert isinstance(product["price"], (int, float)) and product["price"] > 0


@pytest.mark.api
@pytest.mark.parametrize("case", KEYWORDS, ids=[c["keyword"] for c in KEYWORDS])
def test_products_search_returns_only_matching_names(api, case):
    """Goal: verify GET /products/search?q=... filters by product name.
    Precondition: keywords loaded from data/search_keywords.json.
    Expected: at least one result is returned and every name contains the expected keyword."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, response.text()
    names = [p["name"] for p in response.json()["data"]]
    assert names, f"no results for {case['keyword']}"
    assert all(case["must_contain"] in n.lower() for n in names), names


@pytest.mark.api
@pytest.mark.parametrize("path, expected", [("/users/me", 401), ("/products/does-not-exist", 404)])
def test_products_or_protected_resource_returns_4xx(api, path, expected):
    """Goal: verify 4xx error handling for protected or missing resources.
    Precondition: no auth token provided.
    Expected: 401 for /users/me and 404 for /products/does-not-exist."""
    response = api.get(path)
    assert response.status == expected, response.text()
