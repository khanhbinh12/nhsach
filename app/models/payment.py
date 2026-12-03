"""Chính sách thanh toán: mỗi phương thức là một lớp con (đa hình thay cho if/else)."""
from abc import ABC, abstractmethod


class PhuongThucThanhToan(ABC):
    @abstractmethod
    def duoc_giao(self, da_thanh_toan):
        """Xác định đơn có thể giao ở trạng thái thanh toán hiện tại."""

    @abstractmethod
    def can_qr(self):
        """Xác định phương thức dùng QR để nhận tiền."""

    @abstractmethod
    def thanh_toan_khi_hoan_thanh(self, da_thanh_toan):
        """Trả trạng thái thanh toán sau khi giao xong."""

    def can_hoan_tien_khi_huy(self, da_thanh_toan):
        # Cả hai phương thức đều phải hoàn khoản đã thu nếu hủy.
        return da_thanh_toan


class ThanhToanCOD(PhuongThucThanhToan):
    def duoc_giao(self, da_thanh_toan):
        return True

    def can_qr(self):
        return False

    def thanh_toan_khi_hoan_thanh(self, da_thanh_toan):
        return True


class ThanhToanChuyenKhoan(PhuongThucThanhToan):
    def duoc_giao(self, da_thanh_toan):
        return da_thanh_toan

    def can_qr(self):
        return True

    def thanh_toan_khi_hoan_thanh(self, da_thanh_toan):
        return da_thanh_toan


# Khóa là giá trị của PhuongThuc ("cod", "chuyen_khoan"); tra bằng PhuongThuc.chinh_sach.
CHINH_SACH_THANH_TOAN = {
    "cod": ThanhToanCOD(),
    "chuyen_khoan": ThanhToanChuyenKhoan(),
}
