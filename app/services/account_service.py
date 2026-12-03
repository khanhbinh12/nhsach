"""Đăng ký, đăng nhập, hồ sơ và đơn của khách."""

import re

from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories import KhoDonHang, KhoKhachHang
from ..core.errors import LoiTruong
from ..models import SoDienThoai, TrangThaiDon
from .base import DichVu, KiemTra


class DichVuTaiKhoan(DichVu):
    def __init__(self, csdl, dong_ho=None):
        super().__init__(csdl, dong_ho)
        self._mat_khau_gia = generate_password_hash("tai-khoan-khong-ton-tai")

    def lay_khach(self, ma):
        if ma is None:
            return None
        with self.csdl.doc() as conn:
            return KhoKhachHang(conn).lay(ma)

    def dang_ky(self, ho_ten, email, dien_thoai, mat_khau, mat_khau_lai, *, dia_chi):
        ho_ten, email = ho_ten.strip(), email.strip().lower()
        if not ho_ten:
            raise LoiTruong(ho_ten="Hãy nhập họ tên.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise LoiTruong(email="Hãy nhập địa chỉ email hợp lệ.")
        dien_thoai = KiemTra.dien_thoai(dien_thoai)
        dia_chi = dia_chi.strip()
        if len(dia_chi) < 10:
            raise LoiTruong(dia_chi="Địa chỉ giao hàng phải có ít nhất 10 ký tự.")
        if not 8 <= len(mat_khau) <= 256:
            raise LoiTruong(mat_khau="Mật khẩu phải dài từ 8 đến 256 ký tự.")
        if mat_khau != mat_khau_lai:
            raise LoiTruong(mat_khau_lai="Mật khẩu nhập lại không khớp.")
        mat_khau_bam = generate_password_hash(mat_khau)
        with self.csdl.giao_dich() as conn:
            kho = KhoKhachHang(conn)
            if kho.theo_email(email):
                raise LoiTruong(email="Email đã được đăng ký.")
            return kho.them(ho_ten, email, dien_thoai, mat_khau_bam, self.dong_ho.bay_gio(), dia_chi=dia_chi)

    def dang_nhap(self, email, mat_khau):
        if len(mat_khau) > 256:
            return None
        with self.csdl.doc() as conn:
            khach = KhoKhachHang(conn).theo_email(email.strip().lower())
        mat_khau_bam = khach.mat_khau_bam if khach else self._mat_khau_gia
        if check_password_hash(mat_khau_bam, mat_khau):
            return khach
        return None

    def cap_nhat_ho_so(self, ma, ho_ten, dien_thoai, dia_chi):
        ho_ten, dia_chi = ho_ten.strip(), dia_chi.strip()
        loi = {}
        if not ho_ten:
            loi["ho_ten"] = "Hãy nhập họ tên."
        dien_thoai = SoDienThoai.chuan_hoa(dien_thoai)
        if not dien_thoai:
            loi["dien_thoai"] = "Số điện thoại phải là số Việt Nam hợp lệ."
        if loi:
            raise LoiTruong(**loi)
        with self.csdl.giao_dich() as conn:
            KhoKhachHang(conn).cap_nhat_ho_so(ma, ho_ten, dien_thoai, dia_chi)

    def don_cua_khach(self, ma, trang_thai=None):
        with self.csdl.doc() as conn:
            return KhoDonHang(conn).cua_khach(ma, trang_thai)

    CAC_TAB_DON = {
        "cho_thanh_toan": (TrangThaiDon.CHO_THANH_TOAN,),
        "dang_giao": (TrangThaiDon.DANG_GIAO,),
        "hoan_thanh": (TrangThaiDon.HOAN_THANH,),
        "da_huy": (TrangThaiDon.DA_HUY,),
    }

    def dem_don_cua_khach(self, ma):
        with self.csdl.doc() as conn:
            return KhoDonHang(conn).dem_cua_khach(ma)

    def so_don_dang_xu_ly(self, ma):
        dem = self.dem_don_cua_khach(ma)
        return sum(dem.get(tt, 0) for tt in (*self.CAC_TAB_DON["cho_thanh_toan"], *self.CAC_TAB_DON["dang_giao"]))

    def loc_don_cua_khach(self, ma, loc):
        if loc not in self.CAC_TAB_DON:
            loc = ""
        dem_trang_thai = self.dem_don_cua_khach(ma)
        dem = {"": sum(dem_trang_thai.values()), **{
            tab: sum(dem_trang_thai.get(tt, 0) for tt in cac_trang_thai)
            for tab, cac_trang_thai in self.CAC_TAB_DON.items()
        }}
        don = self.don_cua_khach(ma, self.CAC_TAB_DON.get(loc))
        return dict(don=don, loc=loc, dem=dem)
