"""Đổi trạng thái đơn, xác nhận tiền và tự động xử lý đơn."""

from datetime import datetime, timedelta
import logging
from math import ceil
from threading import Lock

from ..repositories import KhoDonHang, KhoMaGiamGia, KhoSach, KhoTuDong
from ..core.errors import KhongTimThay, LoiNghiepVu, LoiTruong
from ..models import SoDienThoai, TrangThaiDon
from .base import DichVu


class DichVuDonHang(DichVu):
    def __init__(self, csdl, dong_ho=None):
        super().__init__(csdl, dong_ho)
        self._khoa_kiem_tu_dong = Lock()
        self._lan_kiem_tu_dong = None

    def doi_trang_thai(self, ma, trang_thai, *, da_hoan_tien=False, khach_huy=False):
        with self.csdl.giao_dich() as conn:
            kho_don = KhoDonHang(conn)
            don = kho_don.lay(ma)
            if don is None:
                raise KhongTimThay("Không tìm thấy đơn hàng.")
            luc = self.dong_ho.bay_gio()
            if khach_huy:
                cai_dat, _ = KhoTuDong(conn).cai_dat()
                if trang_thai != TrangThaiDon.DA_HUY or not don.khach_co_the_huy(
                    luc=luc, phut_khach_huy=cai_dat["phut_khach_huy"],
                ):
                    raise LoiNghiepVu("Đơn hàng này không thể tự hủy.")
            return self._doi_trang_thai(conn, don, trang_thai, luc, da_hoan_tien=da_hoan_tien)

    def quyen_huy_cua_khach(self, don):
        luc = self.dong_ho.bay_gio()
        with self.csdl.doc() as conn:
            cai_dat, _ = KhoTuDong(conn).cai_dat()
        phut = cai_dat["phut_khach_huy"]
        con_lai = don.huy_con_lai(luc, phut)
        return dict(
            co_the_huy=don.khach_co_the_huy(luc=luc, phut_khach_huy=phut),
            huy_con_lai_giay=ceil(con_lai.total_seconds()) if con_lai else None,
        )

    @staticmethod
    def _doi_trang_thai(conn, don, trang_thai, luc, *, da_hoan_tien=False, tu_huy_qua_han=False):
        moi = don.chuyen_sang(trang_thai, da_hoan_tien=da_hoan_tien)
        if moi.trang_thai == TrangThaiDon.DA_HUY:
            kho_sach = KhoSach(conn)
            for item in don.muc:
                if not kho_sach.doi_ton(item.ma_sach, item.so_luong):
                    raise LoiNghiepVu("Không trả lại được tồn kho.")
            if don.ma_giam_gia and not KhoMaGiamGia(conn).doi_luot(don.ma_giam_gia, -1):
                raise LoiNghiepVu("Không trả lại được lượt mã giảm giá.")
        return KhoDonHang(conn).doi_trang_thai(
            don.ma, moi.trang_thai, moi.da_hoan_tien, moi.da_thanh_toan, luc, tu_huy_qua_han=tu_huy_qua_han,
        )

    @staticmethod
    def _buoc_tu_dong(row, cai_dat, luc):
        tt = TrangThaiDon(row["trang_thai"])
        if tt == TrangThaiDon.CHO_THANH_TOAN and not row["da_thanh_toan"]:
            if luc - datetime.fromisoformat(row["tao_luc"]) >= timedelta(minutes=cai_dat["phut_huy_chuyen_khoan"]):
                return TrangThaiDon.DA_HUY
        if tt == TrangThaiDon.DANG_GIAO:
            phut_giao = max(cai_dat["phut_giao"], cai_dat["phut_khach_huy"])
            if luc - datetime.fromisoformat(row["cap_nhat_luc"]) >= timedelta(minutes=phut_giao):
                return TrangThaiDon.HOAN_THANH
        return None

    def trang_tu_dong(self):
        with self.csdl.doc() as conn:
            kho = KhoTuDong(conn)
            cai_dat, lan_cuoi = kho.cai_dat()
            return dict(cai_dat=cai_dat, lan_chay_cuoi=lan_cuoi, ket_qua_gan_day=kho.gan_day())

    def luu_cai_dat_tu_dong(self, nhap):
        cai_dat = {"bat": nhap["bat"]}
        loi = {}
        for ten in ("phut_khach_huy", "phut_giao", "phut_huy_chuyen_khoan"):
            try:
                phut = int(nhap[ten])
                if not 1 <= phut <= 10080:
                    raise ValueError
                cai_dat[ten] = phut
            except ValueError:
                loi[ten] = "Nhập số nguyên từ 1 đến 10080 phút."
        if loi:
            raise LoiTruong(**loi)
        with self.csdl.giao_dich() as conn:
            kho = KhoTuDong(conn)
            cu, _ = kho.cai_dat()
            kho.luu(cai_dat)
            with self._khoa_kiem_tu_dong:
                self._lan_kiem_tu_dong = None
            if cai_dat["bat"] and any(cai_dat[k] < cu[k] for k in cai_dat if k != "bat"):
                luc = self.dong_ho.bay_gio()
                return sum(self._buoc_tu_dong(row, cai_dat, luc) is not None for row in kho.don_dang_xu_ly())
            return None

    def chay(self, bay_gio=None, *, gioi_han=False):
        luc = self.dong_ho.bay_gio() if bay_gio is None else bay_gio

        def den_luot(kho):
            """Trả về (cai_dat, lan_cuoi) nếu đến lượt chạy, ngược lại None."""
            cai_dat, lan_cuoi = kho.cai_dat()
            if cai_dat["bat"] and (
                not gioi_han or lan_cuoi is None or luc - lan_cuoi >= timedelta(seconds=10)
            ):
                return cai_dat, lan_cuoi
            return None

        with self._khoa_kiem_tu_dong:
            lan_kiem = self._lan_kiem_tu_dong
            if gioi_han and lan_kiem is not None and timedelta(0) <= luc - lan_kiem < timedelta(seconds=10):
                return
            self._lan_kiem_tu_dong = luc

        if gioi_han:
            with self.csdl.doc() as conn:
                if not den_luot(KhoTuDong(conn)):
                    return
        with self.csdl.giao_dich() as conn:
            kho = KhoTuDong(conn)
            luot = den_luot(kho)
            if luot is None:
                return
            cai_dat, lan_cuoi = luot
            kho_don = KhoDonHang(conn)
            for row in kho.don_dang_xu_ly():
                try:
                    den = self._buoc_tu_dong(row, cai_dat, luc)
                    if den is None:
                        continue
                    with kho.xu_ly_mot_don():
                        # So và đổi dưới cùng khóa ghi với xác nhận tiền và đổi tay.
                        don = kho_don.lay(row["ma"])
                        if don and (don.trang_thai, don.da_thanh_toan) == (row["trang_thai"], row["da_thanh_toan"]):
                            self._doi_trang_thai(
                                conn, don, den, luc, tu_huy_qua_han=den == TrangThaiDon.DA_HUY,
                            )
                            kho.ghi_chuyen(don, den, luc)
                except (LoiNghiepVu, kho.loi_co_so_du_lieu, ValueError):
                    logging.getLogger(__name__).exception("Tự động xử lý đơn %s thất bại", row["ma_tra_cuu"])
            kho.ket_thuc(max(luc, lan_cuoi) if lan_cuoi else luc)

    def xac_nhan_thanh_toan(self, ma):
        with self.csdl.giao_dich() as conn:
            kho_don = KhoDonHang(conn)
            don = kho_don.lay(ma)
            if don is None:
                raise KhongTimThay("Không tìm thấy đơn hàng.")
            if don.tu_huy_qua_han:
                raise LoiNghiepVu("Đơn đã tự hủy do quá hạn thanh toán — hãy liên hệ khách để hoàn tiền.")
            if don.trang_thai == TrangThaiDon.DA_HUY or not don.phuong_thuc.chinh_sach.can_qr():
                raise LoiNghiepVu("Đơn này không thể xác nhận chuyển khoản.")
            if don.da_thanh_toan:
                return don
            if don.trang_thai != TrangThaiDon.CHO_THANH_TOAN:
                raise LoiNghiepVu("Đơn này không thể xác nhận chuyển khoản.")
            return kho_don.xac_nhan_thanh_toan(ma, self.dong_ho.bay_gio(), TrangThaiDon.DANG_GIAO)

    def lay_don(self, ma):
        with self.csdl.doc() as conn:
            don = KhoDonHang(conn).lay(ma)
        if don is None:
            raise KhongTimThay("Không tìm thấy đơn hàng.")
        return don

    def danh_sach_don(self, trang_thai, trang, q=""):
        try:
            loc = TrangThaiDon(trang_thai) if trang_thai else None
        except ValueError as exc:
            raise LoiNghiepVu("Trạng thái đơn không hợp lệ.") from exc
        with self.csdl.doc() as conn:
            ket_qua = KhoDonHang(conn).danh_sach(loc, trang, q=q, dien_thoai=SoDienThoai.chuan_hoa(q))
        return dict(ket_qua=ket_qua, loc=loc, cac_trang_thai=list(TrangThaiDon), q=q)
