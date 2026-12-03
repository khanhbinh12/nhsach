"""Truy vấn bài review của nhà sách."""
from datetime import datetime

from ..models import BaiReview, SachCuaReview, TrangThaiReview
from .base import KhoCoBan


class KhoReview(KhoCoBan):
    _SQL_KEM_SACH = """SELECT r.*, s.tieu_de AS sach_tieu_de,
                               s.tac_gia AS sach_tac_gia, s.anh_bia AS sach_anh_bia
                        FROM bai_review r JOIN sach s ON s.ma = r.ma_sach"""

    @staticmethod
    def _bai(row):
        if row is None:
            return None
        du_lieu = dict(row)
        du_lieu["trang_thai"] = TrangThaiReview(du_lieu["trang_thai"])
        du_lieu["tao_luc"] = datetime.fromisoformat(du_lieu["tao_luc"])
        if du_lieu["duyet_luc"]:
            du_lieu["duyet_luc"] = datetime.fromisoformat(du_lieu["duyet_luc"])
        if "sach_tieu_de" in du_lieu:
            du_lieu["sach"] = SachCuaReview(
                du_lieu.pop("sach_tieu_de"),
                du_lieu.pop("sach_tac_gia"),
                du_lieu.pop("sach_anh_bia"),
            )
        return BaiReview(**du_lieu)

    def lay(self, ma):
        return self._bai(self.conn.execute(
            self._SQL_KEM_SACH + " WHERE r.ma = ?", (ma,),
        ).fetchone())

    def da_duyet_cua_sach(self, ma_sach):
        return self._bai(self.conn.execute(
            "SELECT * FROM bai_review WHERE ma_sach = ? AND trang_thai = ?",
            (ma_sach, TrangThaiReview.DA_DUYET),
        ).fetchone())

    def sach_chua_co_review(self):
        rows = self.conn.execute(
            """SELECT s.ma, s.tieu_de, s.tac_gia FROM sach s
               WHERE NOT EXISTS (SELECT 1 FROM bai_review r WHERE r.ma_sach = s.ma)
               ORDER BY khoa_tim(s.tieu_de), s.ma"""
        )
        return [dict(row) for row in rows]

    def danh_sach(self, trang_thai=None):
        rows = self.conn.execute(
            self._SQL_KEM_SACH + """ WHERE (? IS NULL OR r.trang_thai = ?)
               ORDER BY r.tao_luc DESC, r.ma DESC""",
            (trang_thai, trang_thai),
        )
        return [self._bai(row) for row in rows]

    def tao_nhap(self, ma_sach, tieu_de, noi_dung, tac_gia, luc):
        cur = self.conn.execute(
            """INSERT INTO bai_review (ma_sach, tieu_de, noi_dung, tac_gia_review, trang_thai, tao_luc)
               VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(ma_sach) DO NOTHING""",
            (ma_sach, tieu_de, noi_dung, tac_gia, TrangThaiReview.NHAP, luc.isoformat()),
        )
        return self.lay(cur.lastrowid) if cur.rowcount else None

    def sua(self, ma, tieu_de, noi_dung, tac_gia):
        self.conn.execute(
            """UPDATE bai_review SET tieu_de = ?, noi_dung = ?, tac_gia_review = ?,
               trang_thai = ?, duyet_luc = NULL WHERE ma = ?""",
            (tieu_de, noi_dung, tac_gia, TrangThaiReview.NHAP, ma),
        )
        return self.lay(ma)

    def doi_trang_thai(self, ma, trang_thai, luc):
        self.conn.execute(
            "UPDATE bai_review SET trang_thai = ?, duyet_luc = ? WHERE ma = ?",
            (trang_thai, luc.isoformat() if luc else None, ma),
        )
        return self.lay(ma)
