import pytest


@pytest.fixture
def new_cart(api, auth_headers):
    response = api.post("/carts", headers=auth_headers)
    assert response.status == 201, response.text()
    return response.json()["id"]


@pytest.mark.api
def test_cart_add_product_quantity_two_is_stored(api, new_cart, auth_headers):
    """Goal: verify cart API stores added product and quantity when requests carry the test user's token.
    Precondition: a new cart created with auth_headers and the first product from GET /products.
    Expected: GET /carts/{id} returns 1 item with quantity 2 and matching product_id."""
    product = api.get("/products", params={"page": 1}).json()["data"][0]
    added = api.post(
        f"/carts/{new_cart}",
        headers=auth_headers,
        data={"product_id": product["id"], "quantity": 2},
    )
    assert added.ok, added.text()
    cart = api.get(f"/carts/{new_cart}", headers=auth_headers).json()
    items = cart["cart_items"]
    assert len(items) == 1
    assert items[0]["quantity"] == 2
    assert str(items[0]["product_id"]) == str(product["id"])
