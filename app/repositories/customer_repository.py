"""Truy vấn khách hàng."""
from datetime import datetime

from ..models import KhachHang, KhachTongHop, TrangThaiDon
from .base import KhoCoBan


class KhoKhachHang(KhoCoBan):
    @staticmethod
    def _khach(row):
        if row is None:
            return None
        du_lieu = dict(row)
        du_lieu["ngay_tao"] = datetime.fromisoformat(du_lieu["ngay_tao"])
        return KhachHang(**du_lieu)

    def lay(self, ma):
        return self._khach(self.conn.execute("SELECT * FROM khach_hang WHERE ma = ?", (ma,)).fetchone())

    def danh_sach(self):
        rows = self.conn.execute(
            """SELECT k.*, COUNT(d.ma) AS so_don,
                      COALESCE(SUM(CASE WHEN d.trang_thai = ? THEN d.tong ELSE 0 END), 0) AS tong_chi
               FROM khach_hang k LEFT JOIN don_hang d ON d.ma_khach = k.ma
               GROUP BY k.ma ORDER BY k.ngay_tao DESC, k.ma DESC""",
            (TrangThaiDon.HOAN_THANH,),
        )
        ket_qua = []
        for row in rows:
            khach = dict(row)
            so_don, tong_chi = khach.pop("so_don"), khach.pop("tong_chi")
            ket_qua.append(KhachTongHop(self._khach(khach), so_don, tong_chi))
        return ket_qua

    def dem(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM khach_hang").fetchone()[0]

    def cap_nhat_dia_chi(self, ma, dia_chi):
        self.conn.execute("UPDATE khach_hang SET dia_chi = ? WHERE ma = ?", (dia_chi, ma))

    def cap_nhat_ho_so(self, ma, ho_ten, dien_thoai, dia_chi):
        self.conn.execute(
            "UPDATE khach_hang SET ho_ten = ?, dien_thoai = ?, dia_chi = ? WHERE ma = ?",
            (ho_ten, dien_thoai, dia_chi, ma),
        )

    def theo_email(self, email):
        return self._khach(self.conn.execute(
            "SELECT * FROM khach_hang WHERE email = ?", (email,),
        ).fetchone())

    def them(self, ho_ten, email, dien_thoai, mat_khau_bam, luc, *, dia_chi=""):
        ma = self.conn.execute(
            """INSERT INTO khach_hang (ho_ten, email, dien_thoai, dia_chi, mat_khau_bam, ngay_tao)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (ho_ten, email, dien_thoai, dia_chi, mat_khau_bam, luc.isoformat()),
        ).lastrowid
        return self.lay(ma)
