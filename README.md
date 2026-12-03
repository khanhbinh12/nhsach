# Nhà Sách Tri Thức

Web bán và quản lý sách. Backend viết bằng Python 3.12, Flask 3 và SQLite, hướng đối tượng theo các tầng model → repository → service → controller, có REST API xác thực bằng JWT. Frontend ReactJS (Vite) gọi backend qua API.

## Cấu trúc thư mục

```
backend/                Python (Flask) — toàn bộ phía máy chủ
  run.py                  Chạy ứng dụng khi phát triển (python run.py)
  wsgi.py                 Điểm vào cho gunicorn khi chạy bằng Docker
  config.py               Lớp CauHinh: giá trị mặc định, đọc biến môi trường, khóa bí mật
  requirements.txt
  app/
    __init__.py           create_app() và lớp UngDungNhaSach dựng ứng dụng Flask
    hooks.py              Header phản hồi, bảo vệ liên kết đơn vãng lai và lỗi JSON
    core/                 Dùng chung: errors (lỗi nghiệp vụ), clock (DongHo), security, paths, tokens (MaJWT)
    models/               Đối tượng nghiệp vụ: Sach, DonHang, KhachHang, MaGiamGia, chính sách thanh toán...
    repositories/         Lớp Kho*: nơi DUY NHẤT có SQL; schema.py giữ lược đồ và di chuyển lược đồ
    services/             Lớp DichVu*: quy tắc nghiệp vụ và giao dịch; gom thành DichVuCuaHang / DichVuQuanLy
    controllers/
      base.py             Lớp Controller gốc và decorator @route
      api/                REST API cho cửa hàng và khu quản lý, xác thực JWT
    utils/                MaQRThanhToan (VietQR), XuatCSV, LuuAnhBia
    static/               CSS, font; ảnh tải lên ở static/uploads/
  data/                   sample_books.json, covers/ (ảnh bìa)
  scripts/                import_reviews.py (nhập review), extract_ebook.py (trích dữ liệu ebook)
  tests/                  unittest
  instance/               Khóa bí mật sinh lần đầu (không đưa vào git)
frontend/               ReactJS + Vite: src/api.js (gọi API kèm JWT), store.jsx (đăng nhập, giỏ), pages/, components/
Dockerfile, compose.yaml, .dockerignore   Đóng gói và chạy bằng Docker
README.md, UML.md       Tài liệu, sơ đồ
```

Luồng một request: `controllers` nhận request → gọi `services` → `services` mở giao dịch và gọi `repositories` → `repositories` đọc/ghi SQLite và trả về đối tượng trong `models`. `backend/tests/test_architecture.py` kiểm các ranh giới này bằng cây cú pháp: không có SQL ngoài `repositories/`, controller không gọi thẳng repository, `models/` và `services/` không dùng Flask.

## Hai cách chạy

Xem [sơ đồ và phạm vi đồ án](UML.md) để đối chiếu các luồng sử dụng, lớp nghiệp vụ, tuần tự, hoạt động và triển khai.

| | Phát triển (Python trên máy) | Triển khai (Docker) |
|---|---|---|
| Lệnh | `cd backend; ..\.venv\Scripts\python.exe run.py` | `docker compose up -d --build` |
| Máy chủ | Máy chủ thử của Flask | gunicorn trong container |
| Dữ liệu | `backend/nha_sach.db`, `backend/instance/` | 3 volume Docker |
| Sau khi sửa code | Khởi động lại `run.py` (sửa React thì build lại) | Chạy lại lệnh trên để build lại image |

Hai cách dùng chung mã nguồn và cùng cổng 5000, nên chỉ bật một cách mỗi lần (tắt Docker bằng `docker compose down`). Dữ liệu của hai cách tách riêng: tài khoản tạo khi chạy `run.py` không có trong Docker và ngược lại.

## Cài đặt và chạy trên Windows

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
cd backend
..\.venv\Scripts\python.exe run.py
```

Mở `http://127.0.0.1:5000`. Flask phục vụ giao diện React, API, CSS và ảnh qua cùng cổng. Lần đầu chạy, ứng dụng nạp sách mẫu và đơn mẫu. Bài review do quản lý tự viết và duyệt trong `/quan-ly`. Khu quản lý React ở `/quan-ly`, mật khẩu thử `admin`. Khách vãng lai có thể mua sách và xem lại đơn bằng đường dẫn riêng hiện sau khi đặt hàng.

| Biến môi trường | Tác dụng |
|---|---|
| `PORT` | Cổng, mặc định 5000 |
| `NHA_SACH_DB` | Đường dẫn file SQLite, mặc định `backend/nha_sach.db` |
| `NHA_SACH_KHOA` | Khóa ký JWT và liên kết đơn vãng lai. Mặc định dùng khóa tạo lần đầu trong `backend/instance/khoa_bi_mat` |
| `NHA_SACH_MAT_KHAU` | Mật khẩu quản lý |
| `NHA_SACH_TEN`, `NHA_SACH_DIA_CHI`, `NHA_SACH_DIEN_THOAI` | Thông tin cửa hàng trên hóa đơn |
| `NHA_SACH_NGAN_HANG_BIN`, `NHA_SACH_NGAN_HANG_TEN`, `NHA_SACH_NGAN_HANG_SO_TK`, `NHA_SACH_NGAN_HANG_CHU_TK` | Thông tin QR chuyển khoản. Thiếu thì hiện mã mô phỏng |

Mật khẩu mặc định dành cho bản demo cục bộ. Bộ đếm đăng nhập sai lưu trong tiến trình. JWT có hạn 24 giờ và được ký bằng khóa cấu hình của ứng dụng.

## Chạy bằng Docker

Cần Docker Desktop. Từ thư mục gốc dự án:

```powershell
docker compose up --build
```

Mở `http://localhost:5000`. Image build theo 2 bước: Node build React, rồi Python 3.12 chạy Flask bằng gunicorn (1 tiến trình, 8 luồng) và phục vụ cả API lẫn giao diện trên cổng 5000. Lần đầu chạy, ứng dụng tự nạp sách mẫu.

Dữ liệu nằm trong 3 volume nên vẫn còn khi tắt hoặc build lại container:

| Volume | Chứa |
|---|---|
| `nha_sach_csdl` | File SQLite |
| `nha_sach_khoa` | Khóa ký JWT tự tạo lần đầu |
| `nha_sach_anh` | Ảnh bìa quản lý tải lên |

Container nhận đủ các biến môi trường trong bảng trên (trừ `PORT` và `NHA_SACH_DB`, do image tự đặt). Cách tiện nhất là tạo file `.env` ở thư mục gốc, ví dụ `NHA_SACH_MAT_KHAU=mat-khau-moi`, rồi chạy lại `docker compose up -d --build`. File `.env` đã nằm trong `.gitignore` nên không bị đưa lên git.

| Việc | Lệnh |
|---|---|
| Xem log | `docker compose logs -f web` |
| Tắt (giữ dữ liệu) | `docker compose down` |
| Xóa sạch dữ liệu để bắt đầu lại | `docker compose down -v` |

## REST API và JWT

Mọi API nằm dưới `/api`, nhận và trả JSON. Đăng nhập trả về `token` (JWT ký HS256 bằng khóa bí mật của ứng dụng, hạn 24 giờ). Các API cần đăng nhập đọc token từ header `Authorization: Bearer <token>`; API không dùng cookie phiên nên không cần CSRF. Lỗi trả dạng `{"loi": "...", "loi_truong": {...}}` với mã 400/401/404/429.

| Phương thức | Đường dẫn | Cần token | Việc |
|---|---|---|---|
| POST | `/api/auth/dang-ky` | | Đăng ký, trả token |
| POST | `/api/auth/dang-nhap` | | Đăng nhập khách, trả token |
| POST | `/api/auth/quan-ly` | | Đăng nhập quản lý, trả token vai trò `quan_ly` |
| GET / PUT | `/api/toi` | khách | Xem / sửa hồ sơ |
| GET | `/api/trang-chu`, `/api/danh-muc` | | Dữ liệu trang chủ, danh mục |
| GET | `/api/sach?q=&danh_muc=&sap_xep=&trang=` | | Tìm sách, phân trang |
| GET | `/api/sach/<ma>` | | Chi tiết sách, đánh giá |
| POST | `/api/sach/<ma>/danh-gia` | khách | Gửi đánh giá (đã mua) |
| POST | `/api/gio/tinh` | | Tính giỏ `{gio: [{ma, so_luong}], ma_giam_gia}` |
| POST / GET | `/api/don` | khách | Đặt hàng / danh sách đơn của tôi (`?loc=`) |
| GET | `/api/don/<ma_tra_cuu>` | khách | Chi tiết đơn |
| POST | `/api/don/<ma_tra_cuu>/huy` | khách | Hủy đơn |
| GET | `/api/quan-ly/don`, `/api/quan-ly/don/<ma>` | quản lý | Danh sách / chi tiết đơn |
| POST | `/api/quan-ly/don/<ma>/trang-thai`, `/da-thanh-toan` | quản lý | Đổi trạng thái, xác nhận chuyển khoản |
| POST / GET | `/api/don-vang-lai`, `/api/don-vang-lai/<khoa>` | Liên kết ký số khi xem đơn | Đặt và xem đơn khách vãng lai |
| POST | `/api/don-vang-lai/<khoa>/huy` | Liên kết ký số | Hủy đơn khách vãng lai |
| GET | `/api/goi-y` | | Gợi ý tìm sách theo `q` |
| GET / POST / PUT / PATCH | `/api/quan-ly/sach`, `/sach/<ma>`, `/sach/<ma>/ban` | quản lý | Tìm, tạo, sửa sách và đổi trạng thái bán |
| GET / POST / PUT / DELETE | `/api/quan-ly/danh-muc`, `/danh-muc/<ma>` | quản lý | Danh sách, tạo, sửa và xóa danh mục |
| GET / POST / PATCH | `/api/quan-ly/ma-giam-gia`, `/ma-giam-gia/<ma>` | quản lý | Danh sách, tạo và bật/tắt mã |
| GET / PATCH | `/api/quan-ly/danh-gia`, `/danh-gia/<ma>` | quản lý | Danh sách và ẩn/hiện đánh giá |
| GET / POST / PUT / PATCH | `/api/quan-ly/review`, `/review/<ma>` | quản lý | Danh sách, tạo, sửa, duyệt/bỏ duyệt |
| GET | `/api/quan-ly/tong-quan`, `/khach-hang`, `/xuat/don.csv`, `/xuat/doanh-thu.csv` | quản lý | Tổng quan, khách hàng và báo cáo |
| GET / PUT | `/api/quan-ly/tu-dong` | quản lý | Cấu hình và lịch sử xử lý tự động |

API thêm và sửa sách nhận `multipart/form-data` để hỗ trợ ảnh bìa. Mã khách vãng lai chỉ dùng cho một đơn, kể cả khi mở trên trình duyệt khác.

## Cập nhật frontend React

Sau khi sửa React, chạy `npm --prefix frontend run build` rồi tải lại trang. Flask đọc bản build từ `frontend/dist`. Để phát triển với HMR, chạy backend (cổng 5000, bằng `run.py` hoặc Docker đều được) rồi chạy thêm `npm --prefix frontend run dev` và mở cổng Vite 5173 trong lúc sửa mã. Vite chuyển `/api` và ảnh sang cổng 5000.

## Công cụ

```powershell
cd backend
..\.venv\Scripts\python.exe -m scripts.import_reviews .\review-moi.json --db .\nha_sach.db
```

Khi chạy bằng Docker, chép file vào container rồi nhập vào CSDL trong volume:

```powershell
docker compose cp .\review-moi.json web:/tmp/review-moi.json
docker compose exec web python -m scripts.import_reviews /tmp/review-moi.json --db /app/backend/var/nha_sach.db
```

## Kiểm thử

```powershell
cd backend
..\.venv\Scripts\python.exe -m unittest
```
