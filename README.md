# CD2 Automation Testing

[![CI](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml)

## Sử dụng AI

### Thành viên 1 – Tâm

| Sprint | Nội dung có AI hỗ trợ | Minh chứng |
| --- | --- | --- |
| Sprint 1 | AI hỗ trợ soạn nháp bốn smoke test và chỉnh ca thêm vào giỏ dùng fixture `logged_in_page` với tài khoản kiểm thử tạo qua API. | [PR #1](https://github.com/tam150105/toolshop-automation-mtd/pull/1) |
| Sprint 2, nửa đầu | AI hỗ trợ triển khai năm kịch bản UI: sắp xếp giá, kéo thanh trượt giá, mở chi tiết sản phẩm, kiểm tra thành tiền và tiếp tục mua sắm. Phần xử lý chính gồm chọn giới hạn giá theo dữ liệu đang hiển thị, cô lập giỏ hàng qua fixture `isolated_cart_page` và chọn sản phẩm còn mua được cho hai test giỏ hàng. | [PR #2](https://github.com/tam150105/toolshop-automation-mtd/pull/2) và [PR #7](https://github.com/tam150105/toolshop-automation-mtd/pull/7) |
| Sprint 2, nửa sau | AI hỗ trợ viết feature Gherkin, step definition và docstring ba phần cho luồng tìm sản phẩm, thêm vào giỏ, kiểm tra số lượng và thành tiền. Hai dòng `Examples` chạy với số lượng 1 và 2, dùng lại Page Object và tài khoản kiểm thử riêng. | [PR #8](https://github.com/tam150105/toolshop-automation-mtd/pull/8) |
| Sprint 3 | AI hỗ trợ chạy nhóm test UI, h giỏ hàng và BDD trên PROD và BUGGY, đối chiếu log với ảnh và trace, rồi soạn báo cáo ba lỗi. Ba lượt test thành tiền được gộp vào cùng mục BUG-002. | [PR #11](https://github.com/tam150105/toolshop-automation-mtd/pull/11) |

TV1 có thể bắt đầu đọc các ca sắp xếp giá và mở chi tiết sản phẩm trong `tests/ui/test_catalog.py`, sau đó đọc ca tiếp tục mua sắm trong `tests/ui/test_cart.py`. Đây là các ca ngắn để luyện giải thích Page Object và kết quả mong đợi.

**Minh chứng soát bản AI trong Sprint 3**

| Test | Công cụ | AI viết gì | Điểm cần chỉnh khi soát | Đã chỉnh thế nào | Commit |
| --- | --- | --- | --- | --- | --- |
| `test_cart_change_quantity_recalculates_line_total` | AI | Viết ca đổi số lượng từ 1 lên 2 trong giỏ và kiểm tra thành tiền trước và sau khi đổi. | Bản nháp gọi `fill()` và `press("Tab")` trực tiếp trong test. Cả ca chạy xanh trên PROD, nhưng thao tác với trang giỏ hàng nên nằm trong Page Object. | Theo yêu cầu sau khi soát của Tâm, AI hỗ trợ chuyển hai thao tác vào `CartPage.change_first_item_quantity()`. Test giữ các assertion về số lượng và thành tiền. | Bản `AI draft` `040747c` · Bản đã soát và sửa `5504cf6` |

Chạy riêng test trên PROD bằng Chromium. Bản nháp đạt `1 passed in 12.88s`, bản đã sửa đạt `1 passed in 10.68s`.

### Thành viên 2 – Minh

_Minh tự bổ sung phần sử dụng AI của mình theo từng sprint._

### Thành viên 3 – Duy

_Duy tự bổ sung phần sử dụng AI của mình theo từng sprint._

## CI/CD & Minh chứng

### Debug lỗi trên CI bằng Playwright Trace Viewer
![Trace Viewer](docs/screenshots/trace-viewer.png)

### Lượt chạy CI xanh cả 3 trình duyệt trên `main`
![CI Green](docs/screenshots/ci-green.png)
