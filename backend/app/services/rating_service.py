"""Đánh giá sao của khách."""

from ..repositories import KhoDanhGia
from ..core.errors import LoiNghiepVu
from .base import DichVu


class DichVuDanhGia(DichVu):
    def thong_tin_danh_gia(self, ma_sach, ma_khach):
        if ma_khach is None:
            return False, None
        with self.csdl.doc() as conn:
            kho = KhoDanhGia(conn)
            return kho.da_mua(ma_sach, ma_khach), kho.cua_khach(ma_sach, ma_khach)

    def luu_danh_gia(self, ma_sach, ma_khach, so_sao, noi_dung):
        noi_dung = noi_dung.strip()
        if so_sao not in range(1, 6) or not 1 <= len(noi_dung) <= 2000:
            raise LoiNghiepVu("Hãy chọn từ 1 đến 5 sao và nhập nội dung đánh giá.")
        with self.csdl.giao_dich() as conn:
            kho = KhoDanhGia(conn)
            if not kho.da_mua(ma_sach, ma_khach):
                raise LoiNghiepVu("Bạn cần mua sách trước khi đánh giá.")
            kho.luu(ma_sach, ma_khach, so_sao, noi_dung, self.dong_ho.bay_gio())
