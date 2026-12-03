"""Quản lý sách và danh mục."""

import re

from ..repositories import KhoDanhMuc, KhoSach, KhoThaoTacSach
from ..core.errors import KhongTimThay, LoiNghiepVu, LoiTruong
from .base import DichVu, KiemTra


class DichVuSach(DichVu):
    def danh_sach_sach(self, loc="", **bo_loc):
        loc = loc if loc in {"sap_het", "ngung_ban"} else ""
        with self.csdl.doc() as conn:
            return dict(ket_qua=KhoSach(conn).tim(**bo_loc, dang_ban=False, loc=loc),
                        danh_muc=KhoDanhMuc(conn).danh_sach(), bo_loc=dict(bo_loc, loc=loc), loc=loc)

    def lay_sach(self, ma):
        with self.csdl.doc() as conn:
            sach = KhoSach(conn).lay(ma)
        if sach is None:
            raise KhongTimThay("Không tìm thấy sách.")
        return sach

    def luu_sach(self, form, ma=None, anh_bia=None):
        def chu(ten):
            return form.get(ten, "").strip()

        du_lieu = {"mau_bia": chu("mau_bia")}
        loi = {}
        for ten, nhan, toi_da, toi_thieu in (("tieu_de", "tên sách", 255, 1), ("tac_gia", "tên tác giả", 255, 1),
                                             ("mo_ta", "mô tả", 20000, 0), ("nha_xuat_ban", "nhà xuất bản", 255, 0)):
            try:
                du_lieu[ten] = KiemTra.van_ban(chu(ten), ten, nhan, toi_da, toi_thieu)
            except LoiTruong as exc:
                loi |= exc.loi_truong
        if loi:
            raise LoiTruong(**loi)
        du_lieu["mau_bia"] = du_lieu["mau_bia"] or "#334455"
        if not re.fullmatch(r"#[a-fA-F0-9]{6}", du_lieu["mau_bia"]):
            raise LoiTruong(mau_bia="Màu bìa phải có dạng #rrggbb.")
        bat_buoc = {"gia": "Giá bán", "gia_bia": "Giá bìa", "ton_kho": "Tồn kho", "ma_danh_muc": "Danh mục"}
        tuy_chon = {"nam_xuat_ban": "Năm xuất bản", "so_trang": "Số trang"}
        loi = {}
        for ten, nhan in (bat_buoc | tuy_chon).items():
            try:
                du_lieu[ten] = None if ten in tuy_chon and not chu(ten) else KiemTra.so_nguyen(chu(ten), nhan)
            except LoiNghiepVu as exc:
                loi[ten] = str(exc)
        if loi:
            raise LoiTruong(**loi)
        if du_lieu["gia_bia"] < du_lieu["gia"]:
            raise LoiTruong(gia_bia="Giá bìa không được thấp hơn giá bán.")
        du_lieu["nha_xuat_ban"] = du_lieu["nha_xuat_ban"] or None
        du_lieu["dang_ban"] = any(v in ("1", "on", "true") for v in form.getlist("dang_ban"))
        du_lieu["ngay_them"] = self.dong_ho.bay_gio().isoformat()
        with self.csdl.giao_dich() as conn:
            kho = KhoSach(conn)
            if KhoDanhMuc(conn).lay(du_lieu["ma_danh_muc"]) is None:
                raise LoiTruong(ma_danh_muc="Danh mục không tồn tại.")
            cu = kho.lay(ma) if ma is not None else None
            if ma is not None and cu is None:
                raise KhongTimThay("Không tìm thấy sách.")
            du_lieu["anh_bia"] = anh_bia or (cu.anh_bia if cu else None)
            ma_thao_tac = chu("ma_thao_tac")
            if not re.fullmatch(r"[A-Za-z0-9_-]{16,128}", ma_thao_tac):
                raise LoiNghiepVu("Hãy mở lại biểu mẫu sách.")
            if not cu:
                ma_cu = KhoThaoTacSach(conn).ma_sach_theo_thao_tac_them(ma_thao_tac)
                if ma_cu is not None:
                    return kho.lay(ma_cu), False
            if cu:
                if not KhoThaoTacSach(conn).ghi_nhan_sua(ma, ma_thao_tac):
                    return cu, False
                chenh = du_lieu["ton_kho"] - KiemTra.so_nguyen(chu("ton_kho_goc"), "tồn kho gốc")
                if chenh and not kho.doi_ton(ma, chenh):
                    raise LoiTruong(ton_kho="Tồn kho hiện tại không đủ để giảm số lượng đã nhập.")
            ma_da_luu = kho.luu(du_lieu, ma)
            if ma is None:
                KhoThaoTacSach(conn).ghi_nhan_them(ma_thao_tac, ma_da_luu)
            return kho.lay(ma_da_luu), True

    def doi_trang_thai_ban(self, ma, dang_ban):
        with self.csdl.giao_dich() as conn:
            if not KhoSach(conn).doi_trang_thai_ban(ma, dang_ban):
                raise KhongTimThay("Không tìm thấy sách.")

    def danh_muc(self):
        with self.csdl.doc() as conn:
            return [vars(muc) for muc in KhoDanhMuc(conn).danh_sach_kem_dem_sach()]

    def luu_danh_muc(self, ten, duong_dan, thu_tu, ma=None):
        ten, duong_dan = ten.strip(), duong_dan.strip().lower()
        if not 1 <= len(ten) <= 100 or len(duong_dan) > 100 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", duong_dan):
            raise LoiNghiepVu("Hãy nhập tên và slug danh mục không dấu.")
        with self.csdl.giao_dich() as conn:
            kho = KhoDanhMuc(conn)
            thu_tu = KiemTra.so_nguyen(thu_tu, "thứ tự")
            if ma is None:
                if not kho.them(ten, duong_dan, thu_tu):
                    raise LoiNghiepVu("Slug danh mục đã tồn tại.")
            elif not kho.sua(KiemTra.so_nguyen(ma, "mã danh mục"), ten, duong_dan, thu_tu):
                raise LoiNghiepVu("Danh mục không tồn tại hoặc slug đã được dùng.")

    def xoa_danh_muc(self, ma):
        with self.csdl.giao_dich() as conn:
            if not KhoDanhMuc(conn).xoa(ma):
                raise LoiNghiepVu("Danh mục không tồn tại hoặc vẫn còn sách.")
