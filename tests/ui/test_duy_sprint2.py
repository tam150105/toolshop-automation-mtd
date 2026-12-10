import re
from playwright.sync_api import expect
import pytest

from pages.contact_page import ContactPage
from pages.home_page import HomePage


@pytest.mark.ui
def test_contact_upload_empty_file_shows_confirmation(page, tmp_path):
    """Kiểm tra gửi form liên hệ có đính kèm tệp rỗng 0 byte thành công.

    Tiền điều kiện: Người dùng ở trang Contact và có tệp hợp lệ dung lượng 0 byte.
    Kết quả mong đợi: Form gửi thành công và hiển thị thông báo xác nhận.
    """
    empty_file = tmp_path / "empty.txt"
    empty_file.write_bytes(b"")

    contact_page = ContactPage(page)
    contact_page.open()
    contact_page.fill_form(
        first="Duy",
        last="Nguyen",
        email="duy.test@example.com",
        subject="webmaster",
        message="Testing empty file attachment in contact form submission on Toolshop.",
    )
    contact_page.attach(empty_file)
    contact_page.submit()

    expect(contact_page.success).to_be_visible()
    expect(contact_page.success).to_contain_text("Thanks for your message! We will contact you shortly.")


@pytest.mark.ui
def test_footer_github_link_opens_new_tab(page):
    """Kiểm tra bấm liên kết GitHub ở chân trang chủ mở ra tab mới.

    Tiền điều kiện: Người dùng đang ở trang chủ Toolshop và liên kết GitHub hiển thị.
    Kết quả mong đợi: Một tab mới được mở và trỏ tới địa chỉ GitHub.
    """
    home_page = HomePage(page)
    home_page.open()

    with page.context.expect_page() as new_page_info:
        home_page.footer_github_link.click()

    new_tab = new_page_info.value
    expect(new_tab).to_have_url(re.compile(r"^https://github\.com/"))