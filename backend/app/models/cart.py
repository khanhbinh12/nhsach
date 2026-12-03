"""Giỏ hàng đã tính tiền."""
from dataclasses import dataclass

from .shipping import ChinhSachGiaoHang


@dataclass
class MucGio:
    sach: object
    so_luong: int

    @property
    def thanh_tien(self):
        return self.sach.gia * self.so_luong


@dataclass
class XemGio:
    muc: list[MucGio]
    tam_tinh: int
    ma_giam_gia: object
    giam_gia: int
    phi_giao: int
    tong: int
    canh_bao: list[str]
    loi_ma_giam_gia: str | None = None

    @property
    def con_thieu_mien_phi(self):
        return ChinhSachGiaoHang().con_thieu(self.tam_tinh - self.giam_gia)
