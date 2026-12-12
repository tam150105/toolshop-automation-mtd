# Báo cáo lỗi Toolshop BUGGY

Phạm vi của TV1 gồm danh mục sản phẩm, giỏ hàng và luồng BDD tìm sản phẩm rồi thêm vào giỏ.

Hai lượt chạy ngày 11/12/2026 dùng Chromium và cùng mã nguồn ở commit `015ecb7`. PROD đạt **8 passed**. BUGGY có **3 passed, 5 failed**. Ba lượt lỗi thành tiền được gộp vào BUG-002.

- [Toolshop PROD](https://practicesoftwaretesting.com/)
- [Toolshop BUGGY](https://with-bugs.practicesoftwaretesting.com/)
- Trên BUGGY, dùng URL giao diện và API của bản có lỗi cùng `ROUTE_PREFIX=/#`. Hai lượt chạy dùng cùng lệnh và cùng assertion.

```bash
pytest tests/ui/test_catalog.py tests/ui/test_cart.py tests/bdd -v --browser chromium --tracing retain-on-failure --screenshot only-on-failure
```

| Mã | Chức năng | Lỗi | Mức độ đề xuất |
| --- | --- | --- | --- |
| BUG-001 | Bộ lọc giá | Sản phẩm đắt hơn giới hạn vẫn xuất hiện | Trung bình |
| BUG-002 | Giỏ hàng | Thành tiền dòng sản phẩm hiển thị $0.00 | Trung bình |
| BUG-003 | Điều hướng từ giỏ hàng | Thiếu nút Continue Shopping | Thấp |
| BUG-004 | Tìm kiếm API | `GET /products/search?q=wrench` trả về sản phẩm không khớp từ khóa | Trung bình |
| BUG-005 | Đăng ký tài khoản API | Mật khẩu rò rỉ `Welcome01!` vẫn được chấp nhận (`201` thay vì `422`) | Cao |
| BUG-006 | Đăng ký tài khoản API | Phản hồi `POST /users/register` làm lộ trường `password` | Cao |
| BUG-007 | Trạng thái danh sách rỗng | Giao diện không hiển thị thông báo `There are no products found.` | Thấp |

## BUG-001 — Bộ lọc giá vẫn hiển thị sản phẩm vượt giới hạn

1. Mở trang chủ Toolshop BUGGY.
2. Tìm thẻ **Bolt Cutters** và ghi nhận giá **$48.41**.
3. Kéo đầu bên phải của thanh **Price Range** để đặt giá tối đa **$29**.
4. Chờ danh sách cập nhật và quan sát thẻ **Bolt Cutters**.

**Mong đợi.** Danh sách chỉ hiển thị sản phẩm có giá trong phạm vi đã chọn. Bolt Cutters biến mất vì $48.41 cao hơn $29.

**Thực tế trên BUGGY.** Thanh trượt hiển thị tối đa **$29**, nhưng danh sách vẫn có **một** thẻ Bolt Cutters. Trace ghi nhận giá thẻ là **$48.41** và truy vấn lọc gửi `between=price,1`, thiếu giá tối đa.

**Test phát hiện.** `tests/ui/test_catalog.py::test_product_list_price_slider_excludes_products_over_limit` xanh trên PROD và đỏ trên BUGGY tại phép kiểm tra số thẻ của sản phẩm vượt giá tối đa.

**Bằng chứng.** [Ảnh màn hình với giới hạn $29](screenshots/BUG-001.png). Giá sản phẩm và truy vấn lọc được đối chiếu trong `trace.zip` của ca thanh trượt ở lượt chạy BUGGY trên máy.

## BUG-002 — Thành tiền dòng sản phẩm hiển thị $0.00

1. Trên Toolshop BUGGY, đăng nhập bằng tài khoản kiểm thử riêng có giỏ trống.
2. Mở **Combination Pliers** với đơn giá **$14.15**.
3. Chọn số lượng **2**, bấm **Add to cart** rồi mở giỏ hàng.
4. So sánh thành tiền trên dòng sản phẩm với đơn giá nhân số lượng.

**Mong đợi.** Dòng Combination Pliers hiển thị thành tiền **$28.30**.

**Thực tế trên BUGGY.** Số lượng vẫn là **2**, đơn giá **$14.15** và tổng giỏ **$28.30**, nhưng thành tiền trên dòng sản phẩm hiển thị **$0.00**. Hai lượt BDD với Claw Hammer cũng hiển thị **$0.00** trên dòng sản phẩm, lần lượt thay cho **$11.48** và **$22.96**. Cả ba lượt phát hiện cùng một lỗi hiển thị.

**Test phát hiện.** Cả ba lượt dưới đây xanh trên PROD và đỏ trên BUGGY tại phép kiểm tra thành tiền dòng.

| Test | Dữ liệu | Mong đợi | BUGGY |
| --- | --- | --- | --- |
| `tests/ui/test_cart.py::test_cart_two_items_line_total_matches_unit_price_times_quantity` | 2 Combination Pliers | $28.30 | $0.00 |
| `tests/bdd/test_cart_bdd.py::test_cart_add_searched_product_shows_quantity_and_line_total` | 1 Claw Hammer | $11.48 | $0.00 |
| Cùng test BDD ở trên, dòng `Examples` thứ hai | 2 Claw Hammer | $22.96 | $0.00 |

**Bằng chứng.** [Ảnh giỏ hàng với 2 Combination Pliers](screenshots/BUG-002.png) cho thấy số lượng, đơn giá, thành tiền dòng và tổng giỏ trong cùng màn hình. Các trace giỏ hàng và BDD được lưu kèm lượt chạy BUGGY trên máy.

## BUG-003 — Giỏ hàng thiếu nút Continue Shopping

1. Trên Toolshop BUGGY, đăng nhập bằng tài khoản kiểm thử riêng có giỏ trống.
2. Thêm **1 Combination Pliers** vào giỏ.
3. Mở giỏ và quan sát khu vực thao tác bên dưới danh sách sản phẩm.
4. Đối chiếu với luồng tương ứng trên PROD, nơi người mua có thể bấm **Continue Shopping** từ giỏ.

**Mong đợi.** Giỏ hàng có nút **Continue Shopping** để quay lại danh sách sản phẩm.

**Thực tế trên BUGGY.** Giỏ hiển thị sản phẩm đã thêm. Khu vực thao tác chỉ có **Proceed to checkout**, còn **Continue Shopping** vắng mặt. Trace ghi nhận Playwright chờ nút này hết 30 giây sau khi đã xác nhận sản phẩm có trong giỏ.

**Test phát hiện.** `tests/ui/test_cart.py::test_cart_continue_shopping_returns_to_product_grid` bấm được nút và xác nhận danh sách sản phẩm xuất hiện trên PROD, nhưng không tìm thấy nút trên BUGGY.

**Bằng chứng.** [Ảnh màn hình giỏ thiếu Continue Shopping](screenshots/BUG-003.png). Trace của ca tiếp tục mua sắm được lưu kèm lượt chạy BUGGY trên máy.

---

## Phần bổ sung của TV2 (API và Route)

Lượt chạy đối chiếu ngày 11/12/2026 trên 17 test của TV2 (`tests/api`, `tests/ui/test_network.py`, `tests/ui/test_account.py`) từ nhánh `docs/tv2-sprint3` (dựa trên `main` ở commit `4a8f6ac`):

```powershell
# PROD
$env:BASE_URL="https://practicesoftwaretesting.com"; $env:API_URL="https://api.practicesoftwaretesting.com"
.\.venv\Scripts\pytest tests/api tests/ui/test_network.py tests/ui/test_account.py -v --tb=short

# BUGGY (chạy riêng trên máy, chưa đặt ROUTE_PREFIX=/#)
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"; $env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
.\.venv\Scripts\pytest tests/api tests/ui/test_network.py tests/ui/test_account.py -v --tb=short
```

- **PROD:** **17 passed** ([Log PROD](logs/tv2-prod-17.log)).
- **BUGGY (lượt chạy riêng trên máy):** **11 passed, 4 failed, 2 errors** ([Log BUGGY](logs/tv2-buggy-17.log)).
- **Phân loại 2 ca `ERROR` ở lượt chạy riêng:** `test_cart_add_product_quantity_two_is_stored` gặp `404 Not Found` tại `POST /carts` do khác biệt API giữa hai phiên bản; `test_account_logged_in_page_shows_user_menu` gặp timeout ở `auth_state` do lượt chạy riêng trên máy chưa truyền `ROUTE_PREFIX=/#` (trên CI với cấu hình đầy đủ, lỗi này thể hiện thành `FAILED` nếu route khác). Cả hai không tính là lỗi nghiệp vụ.

### BUG-004 — Tìm kiếm API với từ khóa `wrench` trả về sản phẩm không khớp

1. Gửi `GET /products/search?q=wrench` tới API Toolshop BUGGY.
2. Kiểm tra danh sách tên sản phẩm trong `data`.

**Mong đợi.** Mọi sản phẩm trả về đều có tên chứa từ khóa `wrench`.

**Thực tế trên BUGGY.** API trả về cả các sản phẩm không chứa `wrench` như `Angled Spanner`, `Phillips Screwdriver`, `Circular Saw`.

**Test phát hiện.** `tests/api/test_products_api.py::test_products_search_returns_only_matching_names[wrench]` xanh trên PROD và đỏ trên BUGGY.

**Bằng chứng.** [Log BUG-004](logs/tv2-buggy-17.log#L33-L34) ghi nhận `GET /products/search?q=wrench` trả về `['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']` (3 sản phẩm không chứa `wrench`).

- [Ảnh kết quả BUG-004](screenshots/BUG-004.png) từ `report-buggy.html`.
- [Artifact chứa trace BUG-004](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48813217206/artifacts/16535599378). Đường dẫn trong artifact là `test-results/tests-api-test-products-api-py-test-products-search-returns-only-matching-names-wrench/trace.zip`.

### BUG-005 — Đăng ký tài khoản với mật khẩu rò rỉ vẫn thành công

1. Gửi `POST /users/register` tới API Toolshop BUGGY với email hợp lệ và mật khẩu `Welcome01!`.
2. Kiểm tra mã trạng thái phản hồi.

**Mong đợi.** API từ chối với mã `422` và thông báo lỗi ở trường `password`.

**Thực tế trên BUGGY.** API trả về `201 Created` và tạo tài khoản thành công với mật khẩu rò rỉ.

**Test phát hiện.** `tests/api/test_users_api.py::test_users_register_leaked_password_is_rejected` xanh trên PROD và đỏ trên BUGGY.

**Bằng chứng.** [Log BUG-005](logs/tv2-buggy-17.log#L35-L36) ghi nhận `POST /users/register` với mật khẩu `Welcome01!` trả về `201 Created` thay vì `422` (đã ẩn thông tin email và id).

- [Ảnh kết quả BUG-005](screenshots/BUG-005.png) từ `report-buggy.html`.
- [Artifact chứa trace BUG-005](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48813217206/artifacts/16535599378). Đường dẫn trong artifact là `test-results/tests-api-test-users-api-py-test-users-register-leaked-password-is-rejected/trace.zip`.

### BUG-006 — Phản hồi đăng ký tài khoản làm lộ mật khẩu

1. Gửi `POST /users/register` hợp lệ tới API Toolshop BUGGY.
2. Kiểm tra các khóa trong JSON phản hồi.

**Mong đợi.** JSON phản hồi không chứa trường `password`.

**Thực tế trên BUGGY.** JSON phản hồi trả về cả trường `password` của người dùng vừa đăng ký.

**Test phát hiện.** `tests/api/test_users_api.py::test_users_register_response_does_not_expose_password` xanh trên PROD và đỏ trên BUGGY.

**Bằng chứng.** [Log BUG-006](logs/tv2-buggy-17.log#L37-L38) ghi nhận JSON phản hồi của `POST /users/register` chứa khóa `"password"` (email, id và password đã được che).

- [Ảnh kết quả BUG-006](screenshots/BUG-006.png) từ `report-buggy.html`.
- [Artifact chứa trace BUG-006](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48813217206/artifacts/16535599378). Đường dẫn trong artifact là `test-results/tests-api-test-users-api-py-test-users-register-response-does-not-expose-password/trace.zip`.

### BUG-007 — Giao diện không hiện thông báo khi danh sách sản phẩm rỗng

1. Dùng `page.route` giả lập API danh mục sản phẩm trả về danh sách rỗng (`EMPTY_PAGE`).
2. Mở trang chủ Toolshop BUGGY và kiểm tra thông báo không có kết quả.

**Mong đợi.** Hiển thị thông báo `There are no products found.` và 0 thẻ sản phẩm.

**Thực tế trên BUGGY.** Không tìm thấy phần tử `data-test="no-results"` trên giao diện.

**Test phát hiện.** `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` xanh trên PROD và đỏ trên BUGGY.

**Bằng chứng.** [Log BUG-007](logs/tv2-buggy-17.log#L39-L41) và [Ảnh màn hình BUG-007](screenshots/BUG-007.png) — cả PROD và BUGGY đều dùng cùng phản hồi giả lập `EMPTY_PAGE` qua `page.route()`. Trên PROD hiển thị `There are no products found.`, còn trên BUGGY log Playwright ghi nhận `get_by_test_id("no-results")` không xuất hiện sau `15000ms`; trace chi tiết nằm trong `trace.zip` của ca `test_home_with_empty_product_list_shows_no_results` thuộc artifact `report-buggy` (lượt CI trên `main` `aa09f9b`).

## Artifact CI & đối chiếu trace trên `main` (TV3)

- [Artifact `report-buggy` của lượt CI trên `main` (`aa09f9b`)](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48788582507/artifacts/16524103267) — tải báo cáo CI và `trace.zip` để đối chiếu chi tiết các ca lỗi (3 job PROD trên `aa09f9b` đều 32 passed).

## Không tính

Đối chiếu với [log job BUGGY trên main (`940a5d5`)](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48979605815/job/150649067815) và [artifact `report-buggy` của cùng lượt chạy](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48979605815/artifacts/16618837772).

- `test_cart_add_product_quantity_two_is_stored` gặp `404 Not Found` tại `POST /carts` do khác biệt endpoint giữa hai phiên bản. Ca này là `ERROR` trong cả lượt chạy riêng và CI BUGGY.
- `test_account_logged_in_page_shows_user_menu` là `FAILED` trên CI BUGGY vì không tìm thấy tiêu đề **My account**. Trace ghi nhận `GET /users/me` trả `401`. Phân loại theo dấu hiệu khác biệt phiên đăng nhập. Lượt chạy riêng thiếu `ROUTE_PREFIX=/#` gặp timeout ở `auth_state` và được ghi là `ERROR`.
- `test_contact_upload_empty_file_shows_confirmation` là `FAILED` trên CI BUGGY. Sau khi bấm gửi, test không thấy thông báo xác nhận. Trace của ca này cũng ghi nhận `GET /users/me` trả `401`, nhưng chưa đủ để kết luận thao tác tải tệp bị lỗi. Chưa tính ca này là lỗi riêng.
- `test_cart_change_quantity_recalculates_line_total` thất bại **trước khi đổi số lượng**. Thành tiền ban đầu hiển thị `$00.00` thay vì `$14.15`. Gộp cùng hiện tượng thành tiền dòng bằng 0 của BUG-002. Lượt chạy này chưa kiểm được bước tính lại sau khi đổi số lượng.
- Hai lượt BDD thấy cùng hiện tượng thành tiền dòng bằng 0 cũng được gộp vào BUG-002.