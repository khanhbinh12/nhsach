"""Truy vấn đánh giá sao."""
from dataclasses import fields
from datetime import datetime

from ..models import DanhGia, DanhGiaCongKhai, DanhGiaQuanLy, KhachHang, Sach, TrangThaiDon
from .base import KhoCoBan
from .book_repository import KhoSach
from .customer_repository import KhoKhachHang


class KhoDanhGia(KhoCoBan):
    def doi_an(self, ma):
        return self.conn.execute(
            "UPDATE danh_gia SET an = 1 - an WHERE ma = ?", (ma,),
        ).rowcount == 1

    def danh_sach(self) -> list[DanhGiaQuanLy]:
        sach = [truong.name for truong in fields(Sach) if truong.name != "so_ban_that"]
        khach = [truong.name for truong in fields(KhachHang)]
        cot = ", ".join(
            f"{bang}.{ten} AS {bang}_{ten}" for bang, ds in (("s", sach), ("k", khach)) for ten in ds
        )
        sql_sach = KhoSach._cot_sach + KhoSach._nguon_sach
        rows = self.conn.execute(
            f"""SELECT g.*, {cot} FROM danh_gia g
                JOIN ({sql_sach}) s ON s.ma = g.ma_sach
                JOIN khach_hang k ON k.ma = g.ma_khach
                ORDER BY g.tao_luc DESC, g.ma DESC"""
        )
        return [
            DanhGiaQuanLy(
                self._danh_gia({truong.name: row[truong.name] for truong in fields(DanhGia)}),
                KhoSach._sach({ten: row[f"s_{ten}"] for ten in sach}),
                KhoKhachHang._khach({ten: row[f"k_{ten}"] for ten in khach}),
            )
            for row in rows
        ]

    @staticmethod
    def _danh_gia(du_lieu):
        du_lieu["tao_luc"] = datetime.fromisoformat(du_lieu["tao_luc"])
        du_lieu["an"] = bool(du_lieu["an"])
        return DanhGia(**du_lieu)

    def cua_sach(self, ma):
        rows = self.conn.execute(
            """SELECT d.*, k.ho_ten AS ten_khach FROM danh_gia_con_hieu_luc d
               JOIN khach_hang k ON k.ma = d.ma_khach
               WHERE d.ma_sach = ? ORDER BY d.tao_luc DESC, d.ma DESC""",
            (ma,),
        )
        ket_qua = []
        for row in rows:
            du_lieu = dict(row)
            ten_khach = du_lieu.pop("ten_khach")
            ket_qua.append(DanhGiaCongKhai(self._danh_gia(du_lieu), ten_khach))
        return ket_qua

    def cua_khach(self, ma_sach, ma_khach):
        row = self.conn.execute(
            "SELECT * FROM danh_gia WHERE ma_sach = ? AND ma_khach = ?",
            (ma_sach, ma_khach),
        ).fetchone()
        return self._danh_gia(dict(row)) if row is not None else None

    def da_mua(self, ma_sach, ma_khach):
        return self.conn.execute(
            """SELECT 1 FROM muc_don m JOIN don_hang h ON h.ma = m.ma_don
               WHERE m.ma_sach = ? AND h.ma_khach = ? AND h.trang_thai <> ? LIMIT 1""",
            (ma_sach, ma_khach, TrangThaiDon.DA_HUY),
        ).fetchone() is not None

    def luu(self, ma_sach, ma_khach, so_sao, noi_dung, luc):
        self.conn.execute(
            """INSERT INTO danh_gia (ma_sach, ma_khach, so_sao, noi_dung, tao_luc)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(ma_sach, ma_khach) DO UPDATE
               SET so_sao = excluded.so_sao, noi_dung = excluded.noi_dung,
                   tao_luc = excluded.tao_luc""",
            (ma_sach, ma_khach, so_sao, noi_dung, luc.isoformat()),
        )
