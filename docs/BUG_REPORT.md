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

## Artifact CI & đối chiếu trace trên `main` (TV3)

- [Artifact `report-buggy` của lượt CI trên `main` (`aa09f9b`)](https://github.com/tam150105/toolshop-automation-mtd/actions/runs/48788582507/artifacts/16524103267) — tải báo cáo CI và `trace.zip` để đối chiếu chi tiết các ca lỗi (3 job PROD trên `aa09f9b` đều 32 passed).