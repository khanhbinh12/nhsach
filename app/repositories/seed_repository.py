"""Đánh dấu bộ dữ liệu mẫu đã nạp."""
from .base import KhoCoBan


class KhoDuLieuMau(KhoCoBan):
    def ghi_nhan(self, ma="sach_mau") -> bool:
        return self.conn.execute(
            "INSERT OR IGNORE INTO du_lieu_da_nap (ma) VALUES (?)", (ma,),
        ).rowcount == 1
