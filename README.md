# Nhà Sách Tri Thức

Web bán và quản lý sách, viết bằng Python 3.12, Flask 3 và SQLite, hướng đối tượng theo các tầng model → repository → service → controller.

## Cấu trúc thư mục

```
run.py                  Chạy ứng dụng (python run.py)
config.py               Lớp CauHinh: giá trị mặc định, đọc biến môi trường, khóa bí mật
requirements.txt
app/
  __init__.py           create_app() và lớp UngDungNhaSach dựng ứng dụng Flask
  hooks.py              HookUngDung: CSRF, khách đang đăng nhập, header, bộ lọc, trang lỗi
  core/                 Dùng chung: errors (lỗi nghiệp vụ), clock (DongHo), security, paths
  models/               Đối tượng nghiệp vụ: Sach, DonHang, KhachHang, MaGiamGia, chính sách thanh toán...
  repositories/         Lớp Kho*: nơi DUY NHẤT có SQL; schema.py giữ lược đồ và di chuyển lược đồ
  services/             Lớp DichVu*: quy tắc nghiệp vụ và giao dịch; gom thành DichVuCuaHang / DichVuQuanLy
  controllers/
    base.py             Lớp Controller gốc và decorator @route
    shop/               Controller phía khách: sách, giỏ hàng, đặt hàng, đơn hàng, tài khoản
    admin/              Controller /quan-ly: đăng nhập, tổng quan, đơn, sách, nội dung
  utils/                MaQRThanhToan (VietQR), XuatCSV, LuuAnhBia
  templates/            Giao diện Jinja: trang khách, account/ (tài khoản), admin/ (quản lý)
  static/               CSS, JS, font; ảnh tải lên ở static/uploads/
data/                   sample_books.json, sample_reviews.json, covers/ (ảnh bìa)
scripts/                import_reviews.py (nhập review), extract_ebook.py (trích dữ liệu ebook)
tests/                  unittest
instance/               Khóa bí mật sinh lần đầu (không đưa vào git)
```

Luồng một request: `controllers` nhận request → gọi `services` → `services` mở giao dịch và gọi `repositories` → `repositories` đọc/ghi SQLite và trả về đối tượng trong `models`. `tests/test_architecture.py` kiểm các ranh giới này bằng cây cú pháp: không có SQL ngoài `repositories/`, controller không gọi thẳng repository, `models/` và `services/` không dùng Flask.

## Cài đặt và chạy trên Windows

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Mở `http://127.0.0.1:5000`. Lần đầu chạy, ứng dụng nạp sách mẫu, đơn mẫu và review mẫu. Trang quản lý ở `/quan-ly/dang-nhap`, mật khẩu thử `admin`. Khách có thể tự đăng ký hoặc mua nhanh không cần tài khoản; khách vãng lai xem lại đơn bằng link riêng hiện sau khi đặt hàng.

| Biến môi trường | Tác dụng |
|---|---|
| `PORT` | Cổng, mặc định 5000 |
| `NHA_SACH_DB` | Đường dẫn file SQLite, mặc định `nha_sach.db` |
| `NHA_SACH_KHOA` | Khóa ký phiên. Mặc định dùng khóa tạo lần đầu trong `instance/khoa_bi_mat` |
| `NHA_SACH_MAT_KHAU` | Mật khẩu quản lý |
| `NHA_SACH_TEN`, `NHA_SACH_DIA_CHI`, `NHA_SACH_DIEN_THOAI` | Thông tin cửa hàng trên hóa đơn |
| `NHA_SACH_NGAN_HANG_BIN`, `NHA_SACH_NGAN_HANG_TEN`, `NHA_SACH_NGAN_HANG_SO_TK`, `NHA_SACH_NGAN_HANG_CHU_TK` | Thông tin QR chuyển khoản. Thiếu thì hiện mã mô phỏng |

Mật khẩu mặc định chỉ dùng trên máy mình. Phiên quản lý và bộ đếm đăng nhập sai lưu trong tiến trình, nên khởi động lại sẽ đăng xuất quản lý.

## Công cụ

```powershell
.\.venv\Scripts\python.exe -m scripts.import_reviews .\review-moi.json --db .\nha_sach.db
```

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest
```
