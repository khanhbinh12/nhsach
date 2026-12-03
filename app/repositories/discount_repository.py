"""Truy vấn mã giảm giá."""
from datetime import date

from ..models import MaGiamGia
from .base import KhoCoBan


class KhoMaGiamGia(KhoCoBan):
    def lay(self, ma):
        return self._ma(self.conn.execute("SELECT * FROM ma_giam_gia WHERE ma = ?", (ma,)).fetchone())

    @staticmethod
    def _ma(row):
        if row is None:
            return None
        du_lieu = dict(row)
        du_lieu["het_han"] = date.fromisoformat(du_lieu["het_han"]) if du_lieu["het_han"] else None
        du_lieu["dang_bat"] = bool(du_lieu["dang_bat"])
        return MaGiamGia(**du_lieu)

    def them(self, du_lieu):
        return self.conn.execute(
            """INSERT OR IGNORE INTO ma_giam_gia
               (ma, kieu, gia_tri, don_toi_thieu, het_han, so_luot_toi_da)
               VALUES (:ma, :kieu, :gia_tri, :don_toi_thieu, :het_han, :so_luot_toi_da)""",
            du_lieu,
        ).rowcount == 1

    def bat_tat(self, ma):
        return self.conn.execute(
            "UPDATE ma_giam_gia SET dang_bat = 1 - dang_bat WHERE ma = ?", (ma,),
        ).rowcount == 1

    def danh_sach(self):
        return [self._ma(row) for row in self.conn.execute("SELECT * FROM ma_giam_gia ORDER BY ma")]

    def doi_luot(self, ma, chenh_lech):
        return self.conn.execute(
            """UPDATE ma_giam_gia SET da_dung = da_dung + ?
               WHERE ma = ? AND da_dung + ? >= 0
               AND (so_luot_toi_da IS NULL OR da_dung + ? <= so_luot_toi_da)""",
            (chenh_lech, ma, chenh_lech, chenh_lech),
        ).rowcount == 1
