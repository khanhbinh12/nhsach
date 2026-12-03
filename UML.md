# Sơ đồ và phạm vi đồ án Nhà Sách Tri Thức

## Môi trường và bố cục

Dự án dùng Python 3.12, Flask và SQLite cho backend. ReactJS kết xuất giao diện, gửi JSON đến các tuyến `/api` và truyền JWT trong header `Authorization: Bearer <token>` khi thao tác yêu cầu đăng nhập. Cách cài đặt, chạy trên máy hoặc bằng Docker có trong [README.md](README.md).

Trang cửa hàng gồm thanh tìm kiếm, menu thể loại, kệ sách và trang chi tiết. Luồng mua đi qua giỏ hàng, thanh toán, xác nhận và theo dõi đơn. Khu quản lý React có tổng quan, sách, danh mục, đơn hàng, khách hàng, mã giảm giá, đánh giá, review và cấu hình xử lý đơn tự động.

## Sơ đồ ca sử dụng

```mermaid
flowchart LR
    V[Khách xem sách]
    U[Khách có tài khoản]
    A[Quản lý]
    subgraph S[Nhà Sách Tri Thức]
        UC1([Tìm sách và xem chi tiết])
        UC2([Đăng ký và đăng nhập])
        UC3([Cập nhật giỏ và tính giá])
        UC4([Đặt hàng])
        UC5([Theo dõi hoặc hủy đơn])
        UC6([Cập nhật hồ sơ])
        UC7([Đánh giá sách đã mua])
        UC8([Đăng nhập quản lý])
        UC9([Lọc và xử lý đơn hàng])
        UC10([Xác nhận chuyển khoản])
        UC11([Đặt và xem đơn vãng lai])
        UC12([Quản lý sách và danh mục])
        UC13([Quản lý mã giảm giá và nội dung])
        UC14([Xem báo cáo và cấu hình tự động])
    end
    V --- UC1
    V --- UC2
    V --- UC3
    V --- UC11
    U --- UC1
    U --- UC3
    U --- UC4
    U --- UC5
    U --- UC6
    U --- UC7
    A --- UC8
    A --- UC9
    A --- UC10
    A --- UC12
    A --- UC13
    A --- UC14
    UC4 -. Kiểm tra giỏ và giá .-> UC3
```

## Sơ đồ lớp

```mermaid
classDiagram
    class DonHangApiController
    class SachApiController
    class DichVuCuaHang
    class DichVuDatHang
    class DichVuDanhMuc
    class DichVuQuanLy
    class KhoDonHang
    class KhoSach
    class CoSoDuLieu
    class Sach
    class DanhMuc
    class DonHang
    class MucDon
    class KhachHang
    class MaGiamGia
    class PhuongThucThanhToan
    class ThanhToanCOD
    class ThanhToanChuyenKhoan

    DonHangApiController --> DichVuCuaHang
    DonHangApiController --> DichVuQuanLy
    SachApiController --> DichVuCuaHang
    DichVuDatHang <|-- DichVuCuaHang
    DichVuDanhMuc <|-- DichVuCuaHang
    DichVuDatHang ..> KhoDonHang
    DichVuDanhMuc ..> KhoSach
    KhoDonHang ..> CoSoDuLieu
    KhoSach ..> CoSoDuLieu
    KhoSach ..> Sach
    KhoDonHang ..> DonHang
    DanhMuc "1" -- "*" Sach
    DonHang "1" *-- "*" MucDon
    MucDon "*" --> "1" Sach : ma_sach
    DonHang "*" --> "0..1" KhachHang : ma_khach
    DonHang "*" --> "0..1" MaGiamGia
    PhuongThucThanhToan <|-- ThanhToanCOD
    PhuongThucThanhToan <|-- ThanhToanChuyenKhoan
```

Sơ đồ tập trung vào danh mục và đặt hàng. Quan hệ nghiệp vụ như `ma_khach` và `ma_sach` được lưu bằng mã. Mục đơn lưu thông tin sản phẩm tại thời điểm mua.

## Sơ đồ tuần tự đặt hàng

```mermaid
sequenceDiagram
    actor K as Khách hàng
    participant R as React
    participant A as Flask API
    participant S as Dịch vụ cửa hàng
    participant D as SQLite qua repository

    K->>R: Gửi thông tin đăng nhập
    R->>A: POST /api/auth/dang-nhap
    A->>S: Kiểm tra thông tin đăng nhập
    S-->>A: Tài khoản hợp lệ
    A-->>R: JWT và hồ sơ
    K->>R: Kiểm tra giỏ hàng
    R->>A: POST /api/gio/tinh
    A->>S: Tính giá, phí giao và giảm giá
    S->>D: Đọc sách và mã giảm giá
    A-->>R: Tổng tiền và cảnh báo
    K->>R: Xác nhận đặt hàng
    R->>A: POST /api/don cùng JWT và mã thao tác
    A->>A: Kiểm tra JWT
    A->>S: Tạo đơn cho khách
    S->>D: Kiểm tra và ghi đơn trong giao dịch
    alt Đơn được tạo
        D-->>S: Đơn hàng
        A-->>R: 201 và chi tiết đơn
        R-->>K: Hiển thị đơn và QR nếu cần
    else Dữ liệu hoặc tồn kho không hợp lệ
        A-->>R: Lỗi JSON
        R-->>K: Hiển thị lỗi tại trang thanh toán
    end
```

## Sơ đồ hoạt động đặt hàng

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Chọn sách và cập nhật giỏ]
    B --> C[Tính giá và kiểm tra giỏ qua API]
    C --> D{Có thể đặt?}
    D -->|Không| B
    D -->|Có| E{Có phiên đăng nhập?}
    E -->|Chưa| F{Chọn cách mua}
    F -->|Tài khoản| O[Đăng nhập hoặc đăng ký]
    O --> E
    F -->|Vãng lai| G
    E -->|Có| G[Nhập thông tin nhận hàng và chọn thanh toán]
    G --> H[Gửi đơn qua API]
    H --> I{Đặt thành công?}
    I -->|Không| G
    I -->|Có| J{Chuyển khoản?}
    J -->|Có| K[Hiển thị mã QR và thông tin chuyển khoản]
    J -->|COD| L[Hiển thị đơn đã đặt]
    K --> M[Theo dõi trong tài khoản hoặc qua liên kết ký số]
    L --> M
    M --> N([Kết thúc])
```

## Sản phẩm và hướng triển khai

Sản phẩm gồm bản build React, máy chủ Flask, cơ sở dữ liệu SQLite và dữ liệu sách mẫu để demo. Có hai cách chạy, dùng chung một mã nguồn:

- **Phát triển:** `backend/run.py` chạy Flask trên cổng 5000; `npm --prefix frontend run dev` chạy Vite (cổng 5173) để sửa giao diện có tải lại nóng.
- **Triển khai:** `docker compose up -d --build` đóng gói React và Flask vào một image. Bước 1 dùng Node build React, bước 2 dùng Python 3.12 chạy gunicorn. Dữ liệu nằm trong volume nên còn sau khi tạo lại container.

```mermaid
flowchart LR
    TD[Trình duyệt<br/>React SPA] -->|HTTP :5000<br/>JSON + JWT| G
    subgraph C[Container nha-sach-tri-thuc]
        G[gunicorn<br/>1 tiến trình, 8 luồng] --> F[Flask<br/>controller → service → repository]
        F --> R[Bản build React<br/>frontend/dist]
    end
    F --> V1[(Volume nha_sach_csdl<br/>SQLite)]
    F --> V2[(Volume nha_sach_khoa<br/>khóa ký JWT)]
    F --> V3[(Volume nha_sach_anh<br/>ảnh bìa tải lên)]
```

Container chạy bằng user thường, có healthcheck gọi `/api/danh-muc`. Chạy một tiến trình vì bộ đếm đăng nhập sai và khóa xử lý đơn tự động nằm trong bộ nhớ tiến trình.

Luồng demo gồm duyệt sách, tìm kiếm, đăng ký, đăng nhập, tính giỏ, đặt hàng có tài khoản hoặc vãng lai, theo dõi và quản lý đơn. Người quản lý đăng nhập bằng JWT để cập nhật sách, danh mục, mã giảm giá, đánh giá và review, cấu hình tự động hoặc xuất dữ liệu CSV. Có thể chạy các kiểm thử API bằng `python -m unittest tests.test_api` trong thư mục `backend/`.
