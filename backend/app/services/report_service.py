"""Doanh thu, tổng quan và xuất đơn."""

from collections import Counter
from datetime import date, timedelta

from ..repositories import KhoBaoCaoDon, KhoKhachHang, KhoSach
from .base import DichVu


class DichVuBaoCao(DichVu):
    def xuat_don(self):
        with self.csdl.doc() as conn:
            return KhoBaoCaoDon(conn).xuat_don()

    def tong_quan(self):
        hom_nay = self.dong_ho.hom_nay()
        nam, thang = divmod(hom_nay.year * 12 + hom_nay.month - 12, 12)
        doanh_thu = self.doanh_thu(date(nam, thang + 1, 1))
        theo_ngay = [hom_nay - timedelta(days=i) for i in reversed(range(30))]
        thang_hien_tai = hom_nay.year * 12 + hom_nay.month - 1
        theo_thang = [divmod(thang_hien_tai - i, 12) for i in reversed(range(12))]
        thang = self.gop_doanh_thu_thang(doanh_thu)
        with self.csdl.doc() as conn:
            kho = KhoSach(conn)
            sap_het = kho.sap_het()
            ban_chay = kho.tim(sap_xep="ban_chay", moi_trang=10, dang_ban=False).muc
            kho_bao_cao = KhoBaoCaoDon(conn)
            cho_thanh_toan = kho_bao_cao.dem_cho_thanh_toan()
            so_khach = KhoKhachHang(conn).dem()
        return dict(
            don_cho_thanh_toan=cho_thanh_toan,
            the=dict(
                doanh_thu_thang=thang[hom_nay.isoformat()[:7]],
                sach_sap_het=len(sap_het), so_khach=so_khach,
            ),
            doanh_thu_ngay=[dict(ngay=ngay.isoformat(), tien=doanh_thu.get(ngay, 0)) for ngay in theo_ngay],
            doanh_thu_thang=[dict(thang=f"{nam:04d}-{t + 1:02d}", tien=thang[f"{nam:04d}-{t + 1:02d}"]) for nam, t in theo_thang],
            ban_chay=[dict(sach=sach, so_ban=sach.da_ban) for sach in ban_chay if sach.da_ban],
            sap_het=sap_het,
        )

    @staticmethod
    def gop_doanh_thu_thang(doanh_thu):
        thang = Counter()
        for ngay, tien in doanh_thu.items():
            thang[ngay.isoformat()[:7]] += tien
        return thang

    def doanh_thu(self, tu_ngay=None):
        with self.csdl.doc() as conn:
            return {item.ngay: item.tien for item in KhoBaoCaoDon(conn).doanh_thu(tu_ngay)}
