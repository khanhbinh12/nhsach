"""Tính giỏ hàng và đặt hàng."""

from hmac import compare_digest
import re

from ..repositories import KhoDonHang, KhoKhachHang, KhoKhamPha, KhoMaGiamGia, KhoSach
from ..core.errors import HetHang, KhongTimThay, LoiNghiepVu, LoiTruong
from ..models import ChinhSachGiaoHang, MucDon, MucGio, PhuongThuc, SoDienThoai, TrangThaiDon, XemGio
from .base import DichVu, KiemTra


class DichVuDatHang(DichVu):
    def _tinh_gio(self, conn, gio, ma_giam_gia, *, dat_hang=False):
        sach_theo_ma = {sach.ma: sach for sach in KhoKhamPha(conn).theo_ma(gio, dang_ban=False)}
        muc, canh_bao = [], []
        for ma, so_luong in gio.items():
            if type(so_luong) is not int or so_luong < 1:
                raise LoiNghiepVu("Số lượng phải là số nguyên dương.")
            sach = sach_theo_ma.get(ma)
            if sach is None or not sach.dang_ban or so_luong > sach.ton_kho:
                loi = f"{sach.tieu_de if sach else 'Một sách trong giỏ'} không còn đủ hàng."
                if dat_hang:
                    raise HetHang(loi)
                canh_bao.append(loi)
            if sach is not None and sach.dang_ban:
                muc.append(MucGio(sach, so_luong))

        tam_tinh = sum(item.thanh_tien for item in muc)
        ma_giam_gia = (ma_giam_gia or "").strip().upper()
        giam_gia = 0
        ma = loi_ma = None
        if ma_giam_gia:
            ma = KhoMaGiamGia(conn).lay(ma_giam_gia)
            hom_nay = self.dong_ho.hom_nay()
            loi_ma = ma.ly_do(tam_tinh, hom_nay) if ma else f"Mã {ma_giam_gia} không tồn tại."
            if loi_ma:
                if dat_hang:
                    raise LoiTruong(ma_giam_gia=loi_ma)
                canh_bao.append(loi_ma)
                ma = None
            else:
                giam_gia = ma.tinh_giam(tam_tinh, hom_nay)
        sau_giam = tam_tinh - giam_gia
        phi_giao = ChinhSachGiaoHang().tinh_phi(sau_giam, bool(muc))
        return XemGio(muc, tam_tinh, ma, giam_gia, phi_giao, sau_giam + phi_giao, canh_bao, loi_ma)

    def xem_gio(self, gio, ma_giam_gia=None):
        with self.csdl.doc() as conn:
            return self._tinh_gio(conn, gio, ma_giam_gia)

    def dat_hang(self, gio, thong_tin, ma_thao_tac, ma_giam_gia=None, ma_khach=None, *, vang_lai=False):
        if ma_khach is None and not vang_lai:
            raise LoiNghiepVu("Hãy đăng nhập để đặt hàng.")
        if not re.fullmatch(r"[\w-]{22,128}", ma_thao_tac or "", flags=re.ASCII):
            raise LoiNghiepVu("Hãy mở lại trang đặt hàng.")
        with self.csdl.giao_dich() as conn:
            kho_don = KhoDonHang(conn)
            don_cu = kho_don.lay_theo_thao_tac(ma_thao_tac)
            if don_cu:
                if don_cu.ma_khach != ma_khach:
                    raise LoiNghiepVu('Hãy mở lại trang đặt hàng.')
                return don_cu
            if not gio:
                raise LoiNghiepVu("Giỏ hàng đang trống.")
            ho_ten = thong_tin.get("ho_ten", "").strip()
            dia_chi = thong_tin.get("dia_chi", "").strip()
            if not ho_ten:
                raise LoiTruong(ho_ten="Hãy nhập họ tên người nhận.")
            dien_thoai = KiemTra.dien_thoai(thong_tin.get("dien_thoai", ""))
            if not dia_chi:
                raise LoiTruong(dia_chi="Hãy nhập địa chỉ giao hàng.")
            try:
                phuong_thuc = PhuongThuc(thong_tin.get("phuong_thuc"))
            except ValueError as exc:
                raise LoiTruong(phuong_thuc="Hãy chọn phương thức thanh toán.") from exc
            xem = self._tinh_gio(conn, gio, ma_giam_gia, dat_hang=True)
            kho_sach = KhoSach(conn)
            for item in xem.muc:
                if not kho_sach.tru_ton(item.sach.ma, item.so_luong):
                    raise HetHang(f"{item.sach.tieu_de} không còn đủ hàng.")
            ma = xem.ma_giam_gia.ma if xem.ma_giam_gia else None
            if ma and not KhoMaGiamGia(conn).doi_luot(ma, 1):
                raise LoiNghiepVu("Mã giảm giá đã hết lượt.")
            ma_tra_cuu = kho_don.tao_ma_tra_cuu()
            luc = self.dong_ho.bay_gio()
            du_lieu = dict(
                ma_tra_cuu=ma_tra_cuu, ma_khach=ma_khach, ho_ten=ho_ten,
                dien_thoai=dien_thoai, dia_chi=dia_chi,
                ghi_chu=thong_tin.get("ghi_chu", "").strip(), phuong_thuc=phuong_thuc,
                trang_thai=(TrangThaiDon.DANG_GIAO if phuong_thuc.chinh_sach.duoc_giao(False)
                            else TrangThaiDon.CHO_THANH_TOAN),
                tam_tinh=xem.tam_tinh,
                giam_gia=xem.giam_gia, phi_giao=xem.phi_giao, tong=xem.tong,
                ma_giam_gia=ma, tao_luc=luc.isoformat(), cap_nhat_luc=luc.isoformat(),
            )
            muc = [MucDon(m.sach.ma, m.sach.tieu_de, m.sach.gia, m.so_luong) for m in xem.muc]
            don = kho_don.them(du_lieu, muc, ma_thao_tac)
            if ma_khach is not None:
                KhoKhachHang(conn).cap_nhat_dia_chi(ma_khach, dia_chi)
            return don

    def lay_don(self, ma_tra_cuu):
        with self.csdl.doc() as conn:
            don = KhoDonHang(conn).lay_theo_ma_tra_cuu(ma_tra_cuu.strip().upper())
        if don is None:
            raise KhongTimThay("Không tìm thấy đơn hàng.")
        return don

    def tra_cuu(self, ma_tra_cuu, dien_thoai):
        try:
            don = self.lay_don(ma_tra_cuu)
        except KhongTimThay:
            return None
        dien_thoai = SoDienThoai.chuan_hoa(dien_thoai)
        dien_thoai_don = SoDienThoai.chuan_hoa(don.dien_thoai)
        if dien_thoai and dien_thoai_don and compare_digest(dien_thoai, dien_thoai_don):
            return don
        return None
