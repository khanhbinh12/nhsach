"""Danh mục, trang chủ, tìm và xem sách."""

from datetime import timedelta
import re

from ..repositories import KhoDanhGia, KhoDanhMuc, KhoKhamPha, KhoReview, KhoSach
from ..core.errors import KhongTimThay
from .base import DichVu


class DichVuDanhMuc(DichVu):
    def danh_muc(self):
        with self.csdl.doc() as conn:
            return KhoDanhMuc(conn).danh_sach()

    def _ky_doanh_so(self):
        luc = self.dong_ho.bay_gio()
        return (luc - timedelta(days=30)).isoformat(), luc.isoformat()

    def trang_chu(self, ma_vua_xem=()):
        with self.csdl.doc() as conn:
            kho = KhoKhamPha(conn)
            ung_vien = kho.ung_vien_trang_chu(*self._ky_doanh_so())
            danh_muc = KhoDanhMuc(conn).danh_sach_kem_dem_sach()
            vua_xem = kho.theo_ma(ma_vua_xem)
        return dict(
            **self._chia_khoi_trang_chu(ung_vien, {sach.ma for sach in vua_xem}),
            danh_muc=[dict(danh_muc=muc.danh_muc, so_sach=muc.so_sach_dang_ban)
                      for muc in danh_muc if muc.so_sach_dang_ban > 0],
            vua_xem=vua_xem,
        )

    @staticmethod
    def _chia_khoi_trang_chu(ung_vien, da_chon):

        def lay(hang, gioi_han, dieu_kien=None):
            ket_qua = []
            for muc in sorted(ung_vien, key=lambda item: item[hang]):
                ma = muc["sach"].ma
                if ma not in da_chon and (dieu_kien is None or muc[dieu_kien]):
                    da_chon.add(ma)
                    ket_qua.append(muc)
                    if len(ket_qua) == gioi_han:
                        break
            return ket_qua

        def sach(muc):
            return [item["sach"] for item in muc]

        noi_bat = sach(lay("hang_noi_bat", 1))
        ban_chay = lay("hang_ban", 8, "so_ban_that")
        goc_review = [
            dict(sach=muc["sach"], trich=" ".join(re.split(
                r"(?<=[.!?…])\s+", " ".join(muc["noi_dung_review"].split()), maxsplit=2,
            )[:2]))
            for muc in lay("hang_review", 8, "noi_dung_review")
        ]
        sach_moi = sach(lay("hang_moi", 8))
        uu_dai = sach(lay("hang_giam", 8, "ty_le_giam"))
        tieu_diem = sach(lay("hang_noi_bat", 3))
        if len(ban_chay) < 8:
            ten_khoi = "Gợi ý cho bạn"
            ban_chay += lay("hang_noi_bat", 8 - len(ban_chay))
        else:
            ten_khoi = "Bán chạy"
        return dict(noi_bat=noi_bat[0] if noi_bat else None, sach_moi=sach_moi,
                    ban_chay=sach(ban_chay), ten_khoi=ten_khoi, tieu_diem=tieu_diem,
                    uu_dai=uu_dai, goc_review=goc_review)

    def tim_sach(self, **bo_loc):
        with self.csdl.doc() as conn:
            thong_ke = KhoDanhMuc(conn).danh_sach_kem_dem_sach()
            danh_muc = [muc.danh_muc for muc in thong_ke]
            ky = self._ky_doanh_so()
            return dict(
                ket_qua=KhoSach(conn).tim(**bo_loc, ky_doanh_so=ky), bo_loc=bo_loc, danh_muc=danh_muc,
                danh_muc_kem_dem=thong_ke,
                danh_muc_dang_chon=next(
                    (muc for muc in danh_muc if muc.duong_dan == bo_loc.get("danh_muc")), None,
                ),
            )

    def goi_y_sach(self, q):
        with self.csdl.doc() as conn:
            return KhoSach(conn).tim(q=q, moi_trang=6, chi_goi_y=True).muc

    def sach_dang_ban(self, ma):
        with self.csdl.doc() as conn:
            sach = KhoSach(conn).lay(ma)
        if sach is None or not sach.dang_ban:
            raise KhongTimThay("Không tìm thấy sách.")
        return sach

    def chi_tiet_sach(self, ma, ma_vua_xem=()):
        with self.csdl.doc() as conn:
            kho_sach = KhoKhamPha(conn)
            sach = kho_sach.lay(ma, self._ky_doanh_so())
            if sach is None or not sach.dang_ban:
                raise KhongTimThay("Không tìm thấy sách.")
            danh_muc = KhoDanhMuc(conn).lay(sach.ma_danh_muc)
            cung_tac_gia, lien_quan = kho_sach.cung_tac_gia_va_the_loai(sach)
            return dict(
                sach=sach, danh_muc_sach=danh_muc, danh_gia=[vars(item) for item in KhoDanhGia(conn).cua_sach(ma)],
                bai_review=KhoReview(conn).da_duyet_cua_sach(ma),
                cung_tac_gia=cung_tac_gia, lien_quan=lien_quan,
                vua_xem=kho_sach.theo_ma([muc for muc in ma_vua_xem if muc != ma]),
            )
