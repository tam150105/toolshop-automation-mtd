# CD2 Automation Testing

[![CI](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml)

## Sử dụng AI

Trong Sprint 1, AI hỗ trợ soạn bản nháp bốn smoke test và chỉnh test giỏ hàng để dùng fixture `logged_in_page` với tài khoản kiểm thử riêng tạo qua API. Sau thay đổi, `pytest -m smoke` chạy thành công cả bốn test trên Chromium.

Trong nửa đầu Sprint 2, AI hỗ trợ triển khai năm kịch bản UI của TV1. Hai phần cần xử lý kỹ là kéo thanh trượt đến giới hạn giá dựa trên dữ liệu đang hiển thị, và tạo tài khoản riêng qua API cho từng ca giỏ hàng để các ca chạy độc lập. Xem `HomePage.lower_price_limit()` trong `pages/home_page.py` và fixture `isolated_cart_page` trong `conftest.py`.

TV1 có thể bắt đầu đọc các ca sắp xếp giá và mở chi tiết sản phẩm trong `tests/ui/test_catalog.py`, sau đó đọc ca tiếp tục mua sắm trong `tests/ui/test_cart.py`. Đây là các ca ngắn để luyện giải thích Page Object và kết quả mong đợi.

## CI/CD & Minh chứng

### Debug lỗi trên CI bằng Playwright Trace Viewer
![Trace Viewer](docs/screenshots/trace-viewer.png)

Trong nửa sau Sprint 2, AI hỗ trợ viết kịch bản Gherkin trong `tests/bdd/features/cart.feature` và các step definition trong `tests/bdd/test_cart_bdd.py`. Kịch bản dùng lại Page Object và fixture `isolated_cart_page` của nhóm để tìm sản phẩm, thêm 1 hoặc 2 chiếc vào giỏ, rồi kiểm tra số lượng và thành tiền. AI cũng hỗ trợ bổ sung docstring cho test BDD.

### Lượt chạy CI xanh cả 3 trình duyệt trên `main`
![CI Green](docs/screenshots/ci-green.png)