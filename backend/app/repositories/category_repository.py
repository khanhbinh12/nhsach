"""Truy vấn danh mục."""
from ..models import DanhMuc, DanhMucDemSach
from .base import KhoCoBan


class KhoDanhMuc(KhoCoBan):
    def them(self, ten, duong_dan, thu_tu):
        return self.conn.execute(
            "INSERT OR IGNORE INTO danh_muc (ten, duong_dan, thu_tu) VALUES (?, ?, ?)",
            (ten, duong_dan, thu_tu),
        ).rowcount == 1

    def sua(self, ma, ten, duong_dan, thu_tu):
        return self.conn.execute(
            "UPDATE OR IGNORE danh_muc SET ten = ?, duong_dan = ?, thu_tu = ? WHERE ma = ?",
            (ten, duong_dan, thu_tu, ma),
        ).rowcount == 1

    def xoa(self, ma):
        return self.conn.execute(
            """DELETE FROM danh_muc WHERE ma = ?
               AND NOT EXISTS (SELECT 1 FROM sach WHERE ma_danh_muc = ?)""",
            (ma, ma),
        ).rowcount == 1

    def lay(self, ma) -> DanhMuc | None:
        row = self.conn.execute("SELECT * FROM danh_muc WHERE ma = ?", (ma,)).fetchone()
        return DanhMuc(**dict(row)) if row else None

    def danh_sach(self) -> list[DanhMuc]:
        rows = self.conn.execute("SELECT * FROM danh_muc ORDER BY thu_tu, ten")
        return [DanhMuc(**dict(row)) for row in rows]

    def danh_sach_kem_dem_sach(self) -> list[DanhMucDemSach]:
        rows = self.conn.execute(
            """SELECT d.*, COUNT(s.ma) AS so_sach,
                      SUM(CASE WHEN s.dang_ban = 1 THEN 1 ELSE 0 END) AS so_sach_dang_ban
               FROM danh_muc d LEFT JOIN sach s ON s.ma_danh_muc = d.ma
               GROUP BY d.ma ORDER BY d.thu_tu, d.ten"""
        )
        ket_qua = []
        for row in rows:
            du_lieu = dict(row)
            so_sach = du_lieu.pop("so_sach")
            so_sach_dang_ban = du_lieu.pop("so_sach_dang_ban")
            ket_qua.append(DanhMucDemSach(DanhMuc(**du_lieu), so_sach, so_sach_dang_ban))
        return ket_qua
