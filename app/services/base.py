"""Lớp gốc của các dịch vụ và bộ kiểm dữ liệu nhập."""
from ..core.clock import DongHo
from ..core.errors import LoiNghiepVu, LoiTruong
from ..models import SoDienThoai


class DichVu:
    def __init__(self, csdl, dong_ho=None):
        self.csdl = csdl
        self.dong_ho = dong_ho if dong_ho is not None else DongHo()


class KiemTra:
    """Kiểm và chuẩn hóa dữ liệu người dùng nhập vào form."""

    @staticmethod
    def so_nguyen(gia_tri, ten):
        try:
            so = int(gia_tri)
        except (TypeError, ValueError) as exc:
            raise LoiNghiepVu(f"{ten} phải là số nguyên.") from exc
        if not 0 <= so <= 10**12:
            raise LoiNghiepVu(f"{ten} nằm ngoài khoảng cho phép.")
        return so

    @staticmethod
    def dien_thoai(gia_tri):
        so = SoDienThoai.chuan_hoa(gia_tri)
        if so is None:
            raise LoiTruong(dien_thoai="Nhập số điện thoại Việt Nam gồm 10 chữ số.")
        return so
