"""Đăng ký, đăng nhập, hồ sơ và đơn của khách."""

import re

from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories import KhoDonHang, KhoKhachHang
from ..core.errors import LoiTruong
from ..models import TrangThaiDon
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
        ho_ten, email = KiemTra.van_ban(ho_ten, "ho_ten", "họ tên", 100), email.strip().lower()
        if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise LoiTruong(email="Hãy nhập địa chỉ email hợp lệ.")
        dien_thoai = KiemTra.dien_thoai(dien_thoai)
        dia_chi = KiemTra.van_ban(dia_chi, "dia_chi", "địa chỉ giao hàng", 255, toi_thieu=10)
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
        # Địa chỉ theo luật của đơn hàng (không rỗng); gom đủ lỗi của mọi trường trong một lần trả.
        loi = {}
        kiem = (
            ("ho_ten", lambda: KiemTra.van_ban(ho_ten, "ho_ten", "họ tên", 100)),
            ("dien_thoai", lambda: KiemTra.dien_thoai(dien_thoai)),
            ("dia_chi", lambda: KiemTra.van_ban(dia_chi, "dia_chi", "địa chỉ giao hàng", 255)),
        )
        gia_tri = {}
        for truong, ham in kiem:
            try:
                gia_tri[truong] = ham()
            except LoiTruong as exc:
                loi |= exc.loi_truong
        if loi:
            raise LoiTruong(**loi)
        ho_ten, dien_thoai, dia_chi = gia_tri["ho_ten"], gia_tri["dien_thoai"], gia_tri["dia_chi"]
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
