"""Đơn hàng, mục đơn và các dòng báo cáo đơn."""
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta

from ..core.errors import LoiNghiepVu
from .book import BiaSach
from .enums import PhuongThuc, TrangThaiDon


@dataclass
class MucDon:
    ma_sach: int
    tieu_de: str
    don_gia: int
    so_luong: int
    mau_bia: str | None = None
    duong_dan_danh_muc: str | None = None
    anh_bia: str | None = None
    tac_gia: str | None = None

    @property
    def bia(self):
        if self.mau_bia:
            return BiaSach.tao(self.tieu_de, self.mau_bia, self.duong_dan_danh_muc)
        # Giữ bảng màu dự phòng của template cho mục đơn không còn sách liên kết.
        bang_mau = ("#2e7d32", "#1565c0", "#00695c", "#9a3412",
                    "#4527a0", "#37474f", "#6a1b9a", "#1e3a5f")
        return BiaSach.tao(self.tieu_de, bang_mau[self.ma_sach % len(bang_mau)], None)

    @property
    def thanh_tien(self):
        return self.don_gia * self.so_luong


@dataclass
class DonHang:
    ma: int
    ma_tra_cuu: str
    ma_khach: int | None
    ho_ten: str
    dien_thoai: str
    dia_chi: str
    ghi_chu: str
    phuong_thuc: PhuongThuc
    da_thanh_toan: bool
    da_hoan_tien: bool
    trang_thai: TrangThaiDon
    tam_tinh: int
    giam_gia: int
    phi_giao: int
    tong: int
    ma_giam_gia: str | None
    tao_luc: datetime
    cap_nhat_luc: datetime
    muc: list[MucDon] = field(default_factory=list)
    tu_huy_qua_han: bool = False

    def buoc_hop_le(self):
        return tuple(
            buoc for buoc in self.trang_thai.buoc_tiep()
            if buoc != TrangThaiDon.DANG_GIAO
            or self.phuong_thuc.chinh_sach.duoc_giao(self.da_thanh_toan)
        )

    def huy_con_lai(self, luc, phut_khach_huy):
        if self.da_thanh_toan or not self.phuong_thuc.chinh_sach.duoc_giao(False) or self.trang_thai != TrangThaiDon.DANG_GIAO:
            return None
        return max(timedelta(0), self.tao_luc + timedelta(minutes=phut_khach_huy) - luc)

    def khach_co_the_huy(self, *, luc, phut_khach_huy):
        if self.da_thanh_toan:
            return False
        return self.trang_thai == TrangThaiDon.CHO_THANH_TOAN or bool(self.huy_con_lai(luc, phut_khach_huy))

    def chuyen_sang(self, trang_thai, *, da_hoan_tien=False):
        try:
            trang_thai = TrangThaiDon(trang_thai)
        except ValueError as exc:
            raise LoiNghiepVu("Trạng thái đơn không hợp lệ.") from exc
        if trang_thai not in self.buoc_hop_le():
            if trang_thai == TrangThaiDon.DANG_GIAO and trang_thai in self.trang_thai.buoc_tiep():
                raise LoiNghiepVu("Hãy xác nhận đã nhận chuyển khoản trước khi giao.")
            raise LoiNghiepVu("Không thể chuyển sang trạng thái đã chọn.")
        chinh_sach = self.phuong_thuc.chinh_sach
        hoan_tien = (
            trang_thai == TrangThaiDon.DA_HUY and chinh_sach.can_hoan_tien_khi_huy(self.da_thanh_toan)
        )
        if hoan_tien and not da_hoan_tien:
            raise LoiNghiepVu("Hãy xác nhận đã hoàn tiền trước khi hủy.")
        thanh_toan = self.da_thanh_toan
        if trang_thai == TrangThaiDon.HOAN_THANH:
            thanh_toan = chinh_sach.thanh_toan_khi_hoan_thanh(thanh_toan)
        return replace(
            self, trang_thai=trang_thai, da_thanh_toan=thanh_toan, da_hoan_tien=hoan_tien,
        )


@dataclass(frozen=True)
class DongXuatDon:
    ma_tra_cuu: str
    ho_ten: str
    dien_thoai: str
    dia_chi: str
    trang_thai: TrangThaiDon
    phuong_thuc: PhuongThuc
    tam_tinh: int
    giam_gia: int
    phi_giao: int
    tong: int
    tao_luc: datetime


@dataclass(frozen=True)
class DoanhThuNgay:
    ngay: date
    tien: int
