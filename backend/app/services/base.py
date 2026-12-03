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
    def van_ban(gia_tri, truong, nhan, toi_da, toi_thieu=1):
        """Cắt khoảng trắng và giới hạn độ dài; toi_thieu=0 cho trường không bắt buộc."""
        chu = (gia_tri or "").strip()
        if len(chu) < toi_thieu:
            thong_bao = f"Hãy nhập {nhan}." if toi_thieu == 1 else f"{nhan.capitalize()} phải có ít nhất {toi_thieu} ký tự."
            raise LoiTruong(**{truong: thong_bao})
        if len(chu) > toi_da:
            raise LoiTruong(**{truong: f"{nhan.capitalize()} tối đa {toi_da} ký tự."})
        return chu

    @staticmethod
    def dien_thoai(gia_tri):
        so = SoDienThoai.chuan_hoa(gia_tri)
        if so is None:
            raise LoiTruong(dien_thoai="Nhập số điện thoại Việt Nam gồm 10 chữ số.")
        return so
