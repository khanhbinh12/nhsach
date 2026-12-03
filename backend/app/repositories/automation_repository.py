"""Cài đặt và nhật ký tự động chuyển trạng thái đơn."""
from contextlib import contextmanager
from datetime import datetime
import sqlite3

from .base import KhoCoBan


class KhoTuDong(KhoCoBan):
    loi_co_so_du_lieu = sqlite3.DatabaseError

    @contextmanager
    def xu_ly_mot_don(self):
        self.conn.execute("SAVEPOINT tu_dong_don")
        try:
            yield
        except BaseException:
            self.conn.execute("ROLLBACK TO tu_dong_don")
            raise
        finally:
            self.conn.execute("RELEASE tu_dong_don")

    def cai_dat(self):
        row = dict(self.conn.execute("SELECT * FROM cai_dat_tu_dong WHERE ma = 1").fetchone())
        row.pop("ma")
        luc = row.pop("lan_chay_cuoi")
        row["bat"] = bool(row["bat"])
        return row, datetime.fromisoformat(luc) if luc else None

    def luu(self, cai_dat):
        self.conn.execute(
            """UPDATE cai_dat_tu_dong SET bat = :bat, phut_khach_huy = :phut_khach_huy,
               phut_giao = :phut_giao, phut_huy_chuyen_khoan = :phut_huy_chuyen_khoan WHERE ma = 1""",
            cai_dat,
        )

    def don_dang_xu_ly(self):
        return self.conn.execute(
            """SELECT ma, ma_tra_cuu, trang_thai, phuong_thuc, da_thanh_toan, tao_luc, cap_nhat_luc
               FROM don_hang WHERE trang_thai IN ('cho_thanh_toan', 'dang_giao')
               ORDER BY ma"""
        ).fetchall()

    def ghi_chuyen(self, don, den, luc):
        self.conn.execute(
            "INSERT INTO log_tu_dong (ma_tra_cuu, tu, den, luc) VALUES (?, ?, ?, ?)",
            (don.ma_tra_cuu, don.trang_thai, den, luc.isoformat()),
        )

    def ket_thuc(self, luc):
        self.conn.execute("UPDATE cai_dat_tu_dong SET lan_chay_cuoi = ? WHERE ma = 1", (luc.isoformat(),))
        self.conn.execute("DELETE FROM log_tu_dong WHERE ma < (SELECT min(ma) FROM "
                          "(SELECT ma FROM log_tu_dong ORDER BY ma DESC LIMIT 10))")

    def gan_day(self):
        return [dict(row) | {"luc": datetime.fromisoformat(row["luc"])} for row in self.conn.execute(
            "SELECT ma_tra_cuu, tu, den, luc FROM log_tu_dong ORDER BY ma DESC LIMIT 10"
        )]
