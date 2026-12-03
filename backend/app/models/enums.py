"""Các tập giá trị cố định: trạng thái đơn, phương thức thanh toán, trạng thái review."""
from enum import StrEnum

from .payment import CHINH_SACH_THANH_TOAN


class TrangThaiDon(StrEnum):
    CHO_THANH_TOAN = "cho_thanh_toan"
    DANG_GIAO = "dang_giao"
    HOAN_THANH = "hoan_thanh"
    DA_HUY = "da_huy"

    @property
    def nhan(self):
        return {
            self.CHO_THANH_TOAN: "Chờ thanh toán",
            self.DANG_GIAO: "Đang giao",
            self.HOAN_THANH: "Hoàn thành",
            self.DA_HUY: "Đã hủy",
        }[self]

    def buoc_tiep(self):
        return {
            self.CHO_THANH_TOAN: (self.DANG_GIAO, self.DA_HUY),
            self.DANG_GIAO: (self.HOAN_THANH, self.DA_HUY),
        }.get(self, ())


class PhuongThuc(StrEnum):
    COD = "cod"
    CHUYEN_KHOAN = "chuyen_khoan"

    @property
    def nhan(self):
        return {
            self.COD: "Trả tiền khi nhận hàng",
            self.CHUYEN_KHOAN: "Chuyển khoản",
        }[self]

    @property
    def chinh_sach(self):
        return CHINH_SACH_THANH_TOAN[self]


class TrangThaiReview(StrEnum):
    NHAP = "nhap"
    DA_DUYET = "da_duyet"
