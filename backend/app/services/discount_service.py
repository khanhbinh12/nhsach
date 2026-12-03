"""Quản lý mã giảm giá."""

from datetime import date
import re

from ..repositories import KhoMaGiamGia
from ..core.errors import KhongTimThay, LoiNghiepVu
from ..models import QuyTacGiamGia
from .base import DichVu, KiemTra


class DichVuMaGiamGia(DichVu):
    def danh_sach_ma_giam_gia(self):
        with self.csdl.doc() as conn:
            return KhoMaGiamGia(conn).danh_sach()

    def them_ma_giam_gia(self, form):
        ma, kieu = form.get("ma", "").strip().upper(), form.get("kieu")
        if not re.fullmatch(r"[A-Z0-9_-]{1,32}", ma):
            raise LoiNghiepVu("Mã hoặc kiểu giảm giá không hợp lệ.")
        try:
            quy_tac = QuyTacGiamGia.theo_kieu(kieu)
        except ValueError as exc:
            raise LoiNghiepVu("Mã hoặc kiểu giảm giá không hợp lệ.") from exc
        gia_tri = KiemTra.so_nguyen(form.get("gia_tri"), "giá trị giảm")
        if not quy_tac.gia_tri_hop_le(gia_tri):
            raise LoiNghiepVu("Giá trị giảm không hợp lệ.")
        het_han = form.get("het_han", "").strip()
        try:
            het_han = date.fromisoformat(het_han) if het_han else None
        except ValueError as exc:
            raise LoiNghiepVu("Ngày hết hạn không hợp lệ.") from exc
        luot = form.get("so_luot_toi_da", "").strip()
        du_lieu = dict(
            ma=ma, kieu=kieu, gia_tri=gia_tri, het_han=het_han.isoformat() if het_han else None,
            don_toi_thieu=KiemTra.so_nguyen(form.get("don_toi_thieu", "0"), "đơn tối thiểu"),
            so_luot_toi_da=KiemTra.so_nguyen(luot, "số lượt") if luot else None,
        )
        with self.csdl.giao_dich() as conn:
            if not KhoMaGiamGia(conn).them(du_lieu):
                raise LoiNghiepVu("Mã giảm giá đã tồn tại.")

    def bat_tat_ma(self, ma):
        with self.csdl.giao_dich() as conn:
            if not KhoMaGiamGia(conn).bat_tat(ma):
                raise KhongTimThay("Không tìm thấy mã giảm giá.")
