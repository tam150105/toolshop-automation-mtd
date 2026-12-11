# CD2 Automation Testing

[![CI](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tam150105/toolshop-automation-mtd/actions/workflows/ci.yml)

## Phân công thành viên

| Thành viên | Phần việc phụ trách |
| --- | --- |
| TV1 – Tâm (`tam150105`) | Viết test smoke và các ca UI về danh mục, bộ lọc giá, chi tiết sản phẩm và giỏ hàng. Viết luồng BDD tìm sản phẩm rồi thêm vào giỏ, bổ sung Page Object, đối chiếu PROD/BUGGY và báo cáo BUG-001 đến BUG-003. Soạn hướng dẫn cài đặt, chạy test và bảng ca kiểm thử UI/BDD. Điều phối minh chứng AI và review PR của Duy. |
| TV2 – Minh (`CMTran2005`) | Viết test API, test route, test đọc dữ liệu JSON và ca UI trang tài khoản. Phụ trách fixture, token và phiên đăng nhập đã lưu. Đối chiếu API/route trên PROD và BUGGY, báo cáo BUG-004 đến BUG-007, bổ sung bảng ca kiểm thử API/route và review PR của Tâm. |
| TV3 – Duy (`DNOPRO120`) | Viết test tải tệp lên và mở tab mới. Thiết lập GitHub Actions trên Chromium, Firefox và WebKit, thêm job BUGGY và quản lý artifact. Tổng hợp ảnh và trace, cập nhật badge CI, ảnh CI xanh, ảnh Trace Viewer và liên kết báo cáo lỗi. Phụ trách review PR của Minh theo phân công. |

## Cài đặt và chạy kiểm thử

### Cài đặt trên Windows PowerShell

Cần Git và Python 3.12. Chạy các lệnh sau để tải repo, tạo môi trường riêng, cài thư viện và tải Chromium.

```powershell
git clone https://github.com/tam150105/toolshop-automation-mtd.git
Set-Location toolshop-automation-mtd
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.example .env
```

Chỉ chép `.env.example` khi chưa có `.env`. Các lệnh bên dưới chạy từ thư mục gốc repo và dùng Python trong `.venv`. Giữ `.env` trên máy.

### PROD

Dùng một cửa sổ PowerShell riêng cho PROD. Lệnh đầu chạy các ca smoke, lệnh sau chạy toàn bộ test API, UI và BDD.

```powershell
$env:BASE_URL = 'https://practicesoftwaretesting.com'
$env:API_URL = 'https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX = ''

& .\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium
& .\.venv\Scripts\python.exe -m pytest --browser chromium
```

### BUGGY

Mở cửa sổ PowerShell khác tại thư mục gốc repo. Dùng cùng bộ test và đổi cấu hình sang bản BUGGY. Tùy chọn `--output` đặt ảnh và trace của hai lần chạy vào hai thư mục riêng để dễ đối chiếu.

```powershell
$env:BASE_URL = 'https://with-bugs.practicesoftwaretesting.com'
$env:API_URL = 'https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX = '/#'

& .\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium --tracing retain-on-failure --screenshot only-on-failure --output test-results/buggy-smoke
& .\.venv\Scripts\python.exe -m pytest --browser chromium --tracing retain-on-failure --screenshot only-on-failure --output test-results/buggy-full
```

Trên BUGGY, đối chiếu các ca đỏ với lần chạy PROD và xem ảnh hoặc mở `trace.zip` trong Playwright Trace Viewer. Phân biệt lỗi nghiệp vụ với khác biệt dữ liệu, môi trường và lỗi thiết lập test.

## Bảng test case UI và BDD

Các ca dùng giỏ hàng hoặc gửi form liên hệ đăng nhập bằng tài khoản kiểm thử riêng. Mỗi dòng `Examples` của BDD tương ứng một lượt chạy.

### UI

| ID | Chức năng | Mô tả | Các bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| UI-01 | Tìm kiếm | Tìm theo từ khóa ([smoke](tests/ui/test_smoke.py)) | Mở trang chủ và tìm sản phẩm. | `pliers` | Có kết quả và mọi tên sản phẩm đều chứa `pliers`. |
| UI-02 | Chi tiết sản phẩm | Thêm số lượng đã chọn vào giỏ ([smoke](tests/ui/test_smoke.py)) | Mở sản phẩm, chọn số lượng rồi thêm vào giỏ. | Claw Hammer, 3 chiếc | Số trên biểu tượng giỏ là 3. |
| UI-03 | Xác thực | Đăng nhập sai ([smoke](tests/ui/test_smoke.py)) | Nhập thông tin đăng nhập rồi gửi form. | Email không tồn tại và mật khẩu sai | Hiện “Invalid email or password” và giữ trang đăng nhập. |
| UI-04 | Liên hệ | Gửi form trống ([smoke](tests/ui/test_smoke.py)) | Mở Contact và bấm Send với form trống. | Form trống | Hiện thông báo bắt buộc nhập chủ đề và nội dung. |
| UI-05 | Danh mục | Sắp xếp theo giá ([catalog](tests/ui/test_catalog.py)) | Lần lượt chọn sắp xếp tăng và giảm. Đọc giá theo thứ tự hiển thị. | Tăng dần và giảm dần | Mỗi lượt hiển thị giá theo chiều đã chọn và có ít nhất hai mức giá khác nhau. |
| UI-06 | Bộ lọc | Lọc theo khoảng giá ([catalog](tests/ui/test_catalog.py)) | Đọc giá ban đầu, kéo đầu trên của thanh trượt xuống rồi đọc danh sách mới. | Giới hạn nằm giữa giá thấp nhất và cao nhất đang hiển thị | Sản phẩm được chọn ở trên giới hạn biến mất. Danh sách còn kết quả và mọi giá hiển thị đều trong giới hạn. |
| UI-07 | Chi tiết sản phẩm | Đối chiếu với thẻ danh mục ([catalog](tests/ui/test_catalog.py)) | Đọc tên và giá trên thẻ đầu tiên rồi mở chi tiết. | Sản phẩm đầu tiên trong danh mục | Tên và giá trên trang chi tiết khớp với thẻ đã chọn. |
| UI-08 | Giỏ hàng | Tính thành tiền khi thêm nhiều chiếc ([cart](tests/ui/test_cart.py)) | Chọn sản phẩm có thể mua, thêm hai chiếc và mở giỏ. | 2 chiếc | Giỏ hiển thị đúng sản phẩm, số lượng 2 và thành tiền bằng đơn giá nhân 2. |
| UI-09 | Giỏ hàng | Tiếp tục mua sắm ([cart](tests/ui/test_cart.py)) | Thêm một sản phẩm, mở giỏ và bấm Continue Shopping. | 1 chiếc | Danh mục sản phẩm xuất hiện lại. |
| UI-10 | Giỏ hàng | Tính lại thành tiền sau khi sửa số lượng ([cart](tests/ui/test_cart.py)) | Thêm một chiếc, mở giỏ và kiểm tra thành tiền. Đổi số lượng ngay trong giỏ rồi rời ô nhập. | Từ 1 lên 2 chiếc | Số lượng hiển thị là 2 và thành tiền đổi từ đơn giá thành đơn giá nhân 2. |
| UI-11 | Tài khoản | Mở trang tài khoản với phiên đã lưu ([account](tests/ui/test_account.py)) | Dùng `logged_in_page` để mở trang tài khoản. | Phiên đăng nhập của tài khoản QA Bot | Hiện “My account” và menu người dùng có tên QA Bot. |
| UI-12 | Liên hệ | Gửi form với tệp đính kèm rỗng ([contact và tab mới](tests/ui/test_duy_sprint2.py)) | Mở Contact khi đã đăng nhập, điền chủ đề và nội dung, đính kèm tệp rồi gửi. | Tệp rỗng 0 byte | Hiện thông báo xác nhận gửi thành công. |
| UI-13 | Điều hướng | Mở GitHub ở tab mới ([contact và tab mới](tests/ui/test_duy_sprint2.py)) | Bấm liên kết GitHub ở chân trang và bắt tab vừa mở. | Liên kết GitHub ở chân trang | Một tab mới mở với URL bắt đầu bằng `https://github.com/`. |
| UI-14 | Mạng | Hiển thị danh mục khi ảnh bị chặn ([network](tests/ui/test_network.py)) | Chặn request ảnh rồi mở trang chủ. | Request hình ảnh | Có ít nhất một request ảnh bị chặn và tên sản phẩm vẫn hiển thị. |
| UI-15 | Danh mục | Hiển thị trạng thái danh sách rỗng ([network](tests/ui/test_network.py)) | Giả lập phản hồi danh mục rỗng rồi mở trang chủ. | Danh sách sản phẩm rỗng | Không có thẻ sản phẩm và hiện “There are no products found.” |
| UI-16 | Danh mục | Giữ ô tìm kiếm hoạt động khi API lỗi ([network](tests/ui/test_network.py)) | Giả lập API danh mục trả lỗi rồi mở trang chủ. | HTTP 500 | Ô tìm kiếm vẫn nhập được và không có thẻ sản phẩm. |
| UI-17 | Danh mục | Hiển thị giá từ phản hồi API ([network](tests/ui/test_network.py)) | Chặn phản hồi danh mục, thay giá món đầu tiên rồi xem giá trên giao diện. | Giá giả lập $999.99 | Giá đầu tiên hiển thị là $999.99. |

### BDD

| ID | Chức năng | Mô tả | Các bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| BDD-01 | Tìm kiếm và giỏ hàng | Mua một chiếc từ kết quả tìm kiếm ([feature](tests/bdd/features/cart.feature)) | Đăng nhập với giỏ trống, tìm sản phẩm, mở chi tiết, thêm một chiếc rồi xem giỏ. | `hammer`, Claw Hammer, 1 chiếc | Đúng sản phẩm, số lượng 1, thành tiền bằng đơn giá. |
| BDD-02 | Tìm kiếm và giỏ hàng | Mua hai chiếc từ kết quả tìm kiếm ([feature](tests/bdd/features/cart.feature)) | Đăng nhập với giỏ trống, tìm sản phẩm, mở chi tiết, thêm hai chiếc rồi xem giỏ. | `hammer`, Claw Hammer, 2 chiếc | Đúng sản phẩm, số lượng 2, thành tiền bằng đơn giá nhân 2. |

### API

| ID | Chức năng | Mô tả | Các bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| API-01 | Sản phẩm | Kiểm tra cấu trúc phân trang `GET /products` ([products_api](tests/api/test_products_api.py)) | Gửi `GET /products?page=1` và kiểm tra các khóa JSON. | `page=1` | Trả về `200`, đủ khóa phân trang, `0 < len(data) <= per_page`, mỗi sản phẩm có `id`, `name`, `price > 0`. |
| API-02 | Tìm kiếm | Tìm kiếm theo từ khóa từ JSON ([products_api](tests/api/test_products_api.py)) | Đọc từ khóa từ `data/search_keywords.json` và gửi `GET /products/search`. | `pliers`, `hammer`, `saw`, `wrench` | Trả về `200`, có kết quả và mọi tên sản phẩm đều chứa từ khóa. |
| API-03 | Bảo mật & lỗi | Kiểm tra lỗi `4xx` khi thiếu quyền hoặc sai đường dẫn ([products_api](tests/api/test_products_api.py)) | Gửi `GET` không kèm token tới `/users/me` và `/products/does-not-exist`. | Không token | Trả về `401` cho `/users/me` và `404` cho `/products/does-not-exist`. |
| API-04 | Đăng ký | Đăng ký với body rỗng ([users_api](tests/api/test_users_api.py)) | Gửi `POST /users/register` với `{}`. | `{}` | Trả về `422` kèm lỗi cho `email` và `password`. |
| API-05 | Đăng ký | Từ chối mật khẩu rò rỉ ([users_api](tests/api/test_users_api.py)) | Gửi `POST /users/register` với mật khẩu yếu đã lộ. | `Welcome01!` | Trả về `422` kèm lỗi ở trường `password`. |
| API-06 | Tài khoản | Lấy thông tin cá nhân bằng token ([users_api](tests/api/test_users_api.py)) | Gửi `GET /users/me` kèm `auth_headers`. | Token của `test_user` | Trả về `200` và `email` khớp với `test_user`. |
| API-07 | Đăng ký | Không lộ mật khẩu trong phản hồi ([users_api](tests/api/test_users_api.py)) | Gửi `POST /users/register` với thông tin hợp lệ. | Email mới, mật khẩu mạnh | Trả về `201` và không có khóa `password` trong JSON. |
| API-08 | Giỏ hàng | Tạo giỏ và thêm sản phẩm ([carts_api](tests/api/test_carts_api.py)) | Dùng fixture `new_cart` tạo giỏ, thêm sản phẩm số lượng 2 rồi `GET /carts/{id}`. | Sản phẩm đầu tiên, số lượng 2 | Giỏ lưu đúng 1 mặt hàng với số lượng 2 và `product_id` khớp. |

*(Các ca `page.route()` trong `tests/ui/test_network.py` gồm chặn tài nguyên ảnh và giả lập phản hồi được liệt kê ở `UI-14` đến `UI-17` trong bảng UI phía trên.)*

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

| Sprint | Nội dung có AI hỗ trợ | Minh chứng |
| --- | --- | --- |
| Sprint 1 | AI hỗ trợ rà soát 4 quy tắc code, kiểm tra 4 ca `smoke` và chạy thử trên môi trường Python 3.12 trước khi Approve PR #1. | [PR #1](https://github.com/tam150105/toolshop-automation-mtd/pull/1) |
| Sprint 2, nửa đầu | AI hỗ trợ chuyển đổi và chuẩn hóa 12 test API (`APIRequestContext`, `parametrize` đọc từ `data/search_keywords.json`, fixture `new_cart` dùng `auth_headers`), 4 test `page.route` và 1 test tài khoản dùng `logged_in_page`. | [PR #3](https://github.com/tam150105/toolshop-automation-mtd/pull/3) |
| Sprint 3 | AI hỗ trợ chạy đối chiếu 17 test phần API và route trên môi trường BUGGY, phân loại 4 lỗi nghiệp vụ thật (`BUG-004` đến `BUG-007`) và bổ sung bảng test case API vào README. | Nhánh `docs/tv2-sprint3` |

### Thành viên 3 – Duy

| Sprint | Nội dung có AI hỗ trợ | Đã kiểm tra và chỉnh sửa |
| --- | --- | --- |
| Sprint 2 | AI hỗ trợ phác thảo test UI cho luồng Contact gửi tệp đính kèm rỗng và mở liên kết GitHub ở tab mới (`tests/ui/test_duy_sprint2.py`). | Đã rà lại selector, cách bắt tab mới và assertion trên PROD/BUGGY; tinh chỉnh các bước chờ/kiểm tra để chạy ổn định và đúng quy ước của nhóm. |
| Sprint 3 | AI hỗ trợ rà soát đối chiếu báo cáo lỗi `BUG-001`–`BUG-003` với ảnh chụp/trace và soạn ghi chú bổ sung, cấu trúc mục tài liệu. | Đã đối chiếu trực tiếp với ảnh bằng chứng, trace và kết quả CI/artifact trên `main`; bỏ các bản ảnh trùng khác chữ hoa/thường, chuẩn hóa đường dẫn tương đối (`/`), gắn đúng link artifact |

## CI/CD & Minh chứng
[Báo cáo lỗi Toolshop BUGGY](docs/BUG_REPORT.md)

### Debug lỗi trên CI bằng Playwright Trace Viewer
![Trace Viewer](docs/screenshots/trace-viewer.png)

### Lượt chạy CI xanh cả 3 trình duyệt trên `main`
![CI Green](docs/screenshots/ci-green.png)
