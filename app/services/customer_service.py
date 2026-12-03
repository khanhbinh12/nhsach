"""Danh sách khách và kiểm duyệt đánh giá."""

from ..repositories import KhoDanhGia, KhoKhachHang
from ..core.errors import KhongTimThay
from .base import DichVu


class DichVuKhachVaDanhGia(DichVu):
    def danh_sach_khach(self):
        with self.csdl.doc() as conn:
            return [vars(item) for item in KhoKhachHang(conn).danh_sach()]

    def danh_sach_danh_gia(self):
        with self.csdl.doc() as conn:
            return [vars(item) for item in KhoDanhGia(conn).danh_sach()]

    def doi_an_danh_gia(self, ma):
        with self.csdl.giao_dich() as conn:
            if not KhoDanhGia(conn).doi_an(ma):
                raise KhongTimThay("Không tìm thấy đánh giá.")
