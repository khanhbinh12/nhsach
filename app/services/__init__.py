"""Tầng dịch vụ: quy tắc nghiệp vụ và giao dịch. Web chỉ gọi tới đây."""
from ..core.clock import DongHo
from ..repositories import CoSoDuLieu
from .account_service import DichVuTaiKhoan
from .base import DichVu, KiemTra
from .book_service import DichVuSach
from .catalog_service import DichVuDanhMuc
from .checkout_service import DichVuDatHang
from .customer_service import DichVuKhachVaDanhGia
from .discount_service import DichVuMaGiamGia
from .order_service import DichVuDonHang
from .rating_service import DichVuDanhGia
from .report_service import DichVuBaoCao
from .review_service import DichVuReview
from .seed_service import NapDuLieuMau


class DichVuCuaHang(DichVuDanhMuc, DichVuTaiKhoan, DichVuDanhGia, DichVuDatHang):
    """Mọi thao tác phía khách."""


class DichVuQuanLy(DichVuDonHang, DichVuSach, DichVuMaGiamGia, DichVuKhachVaDanhGia, DichVuBaoCao, DichVuReview):
    """Mọi thao tác phía quản lý."""


class BoDichVu:
    """Tạo CSDL (kèm di chuyển lược đồ) và cặp dịch vụ khách / quản lý dùng chung CSDL đó."""

    @staticmethod
    def tao(duong_dan, dong_ho=None):
        csdl = CoSoDuLieu(duong_dan)
        csdl.tao_bang((dong_ho or DongHo()).bay_gio())
        return DichVuCuaHang(csdl, dong_ho), DichVuQuanLy(csdl, dong_ho)


__all__ = [
    "BoDichVu", "DichVu", "DichVuCuaHang", "DichVuQuanLy", "KiemTra", "NapDuLieuMau",
]
