import re

from pages.base_page import BasePage
from pages.cart_page import money

# PROD loads the grid with "QUERY /products", BUGGY with "GET /products?...". Not /products/search.
PRODUCT_LIST = re.compile(r"/products(\?.*)?$")


class HomePage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.search_box = page.get_by_test_id("search-query")
        self.search_result_count = page.get_by_test_id("search-result-count")
        # B1.1
        self.search_button = page.get_by_test_id("search-submit")
        self.search_caption = page.get_by_test_id("search-caption")
        self.search_completed = page.get_by_test_id("search_completed")
        self.product_names = page.get_by_test_id("product-name")
        # B1.2
        self.no_results = page.get_by_test_id("no-results")
        # B1.7
        self.sort_select = page.get_by_test_id("sort")
        self.sorting_completed = page.get_by_test_id("sorting_completed")
        self.product_prices = page.get_by_test_id("product-price")
        # B4
        self.price_slider_min = page.get_by_role("slider").first
        self.price_slider_max = page.get_by_role("slider").nth(1)
        # Next-page control. PROD: <button data-test="pagination-next">. BUGGY: <li class="pagination-next"><a>
        # without data-test. Test id first, CSS as fallback: same page object on both environments.
        self.pagination_next = page.get_by_test_id("pagination-next").or_(page.locator(".pagination-next a"))
        self.footer_github_link = page.get_by_test_id("footer-learn-github").or_(page.get_by_role("link", name="https://github.com/tam150105/toolshop-automation-mtd"))

    def open(self):
        """Return only after the first product list has arrived.

        Race in Toolshop: if you search before the initial list arrives, the late initial list
        overwrites the search results. Waiting for that response is synchronisation, not an assertion.
        """
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            super().open()
        return self

    def search(self, keyword: str):
        self.search_box.fill(keyword)
        self.search_button.click()
        return self

    def sort_by(self, value: str):
        """value: name,asc | name,desc | price,asc | price,desc"""
        self.sort_select.select_option(value)
        return self

    def price_limit(self) -> float:
        return float(self.price_slider_max.get_attribute("aria-valuenow"))

    def lower_price_limit(self, target: float):
        self.price_slider_max.scroll_into_view_if_needed()
        lower_thumb = self.price_slider_min.bounding_box()
        upper_thumb = self.price_slider_max.bounding_box()
        if lower_thumb is None or upper_thumb is None:
            raise RuntimeError("Both price slider thumbs must be visible")

        lower_value = float(self.price_slider_min.get_attribute("aria-valuenow"))
        upper_value = self.price_limit()
        lower_x = lower_thumb["x"] + lower_thumb["width"] / 2
        upper_x = upper_thumb["x"] + upper_thumb["width"] / 2
        y = upper_thumb["y"] + upper_thumb["height"] / 2
        target_x = lower_x + (upper_x - lower_x) * (target - lower_value) / (upper_value - lower_value)

        with self.page.expect_response(lambda response: PRODUCT_LIST.search(response.url) is not None):
            self.page.mouse.move(upper_x, y)
            self.page.mouse.down()
            self.page.mouse.move(target_x, y)
            self.page.mouse.up()
        return self

    def listed_product(self, index: int) -> tuple[str, float]:
        name = self.product_names.nth(index).inner_text()
        price = money(self.product_prices.nth(index).inner_text())
        return name, price

    def product_card(self, name: str):
        # Exact name match: "Pliers" must not match "Combination Pliers".
        return self.product_names.filter(has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"))

    def open_product(self, name: str):
        from pages.product_page import ProductPage

        self.product_card(name).first.click()
        return ProductPage(self.page)

    def go_to_next_page(self):
        """Click the next-page control and wait for the new product list."""
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            self.pagination_next.click()
        return self

    def prices(self) -> list[float]:
        return [money(price) for price in self.product_prices.all_inner_texts()]

    def click_footer_github_link(self):
        self.footer_github_link.scroll_into_view_if_needed()
        self.footer_github_link.click()
