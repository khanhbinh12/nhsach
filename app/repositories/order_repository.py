"""Truy vấn đơn hàng và báo cáo đơn."""
from datetime import date, datetime
from secrets import choice
from string import ascii_uppercase, digits

from ..models import DoanhThuNgay, DonHang, DongXuatDon, MucDon, PhuongThuc, Trang, TrangThaiDon, TuKhoaTim
from .base import KhoCoBan

# Bỏ O/0 và I/1 để khách chép tay hoặc đọc qua điện thoại không bị nhầm.
KY_TU_MA_TRA_CUU = "".join(c for c in ascii_uppercase + digits if c not in "OI01")


class KhoBaoCaoDon(KhoCoBan):
    def xuat_don(self) -> list[DongXuatDon]:
        rows = self.conn.execute(
            """SELECT ma_tra_cuu, ho_ten, dien_thoai, dia_chi, trang_thai, phuong_thuc,
                      tam_tinh, giam_gia, phi_giao, tong, tao_luc
               FROM don_hang ORDER BY tao_luc DESC, ma DESC"""
        )
        ket_qua = []
        for row in rows:
            don = dict(row)
            don["trang_thai"] = TrangThaiDon(don["trang_thai"])
            don["phuong_thuc"] = PhuongThuc(don["phuong_thuc"])
            don["tao_luc"] = datetime.fromisoformat(don["tao_luc"])
            ket_qua.append(DongXuatDon(**don))
        return ket_qua

    def dem_cho_thanh_toan(self):
        return self.conn.execute(
            """SELECT COUNT(*) FROM don_hang
               WHERE trang_thai = 'cho_thanh_toan' AND da_thanh_toan = 0"""
        ).fetchone()[0]

    def doanh_thu(self, tu_ngay=None) -> list[DoanhThuNgay]:
        loc = " AND tao_luc >= ?" if tu_ngay is not None else ""
        tham_so = (TrangThaiDon.HOAN_THANH, tu_ngay.isoformat()) if loc else (TrangThaiDon.HOAN_THANH,)
        rows = self.conn.execute(
            """SELECT substr(tao_luc, 1, 10) AS ngay, SUM(tam_tinh - giam_gia) AS tien
               FROM don_hang WHERE trang_thai = ?""" + loc + " GROUP BY ngay ORDER BY ngay",
            tham_so,
        )
        return [DoanhThuNgay(date.fromisoformat(row["ngay"]), row["tien"]) for row in rows]


class KhoDonHang(KhoCoBan):
    def _don(self, row):
        return self._nhieu_don([row])[0] if row is not None else None

    def _nhieu_don(self, rows):
        rows = list(rows)
        cac_muc = {row["ma"]: [] for row in rows}
        sql = """SELECT m.ma_don, m.ma_sach, m.tieu_de, m.don_gia, m.so_luong,
                        s.mau_bia, d.duong_dan AS duong_dan_danh_muc, s.anh_bia, s.tac_gia
                 FROM muc_don m
                 LEFT JOIN sach s ON s.ma = m.ma_sach
                 LEFT JOIN danh_muc d ON d.ma = s.ma_danh_muc
                 WHERE m.ma_don"""
        for row in self._theo_cac_ma(cac_muc, sql):
            item = dict(row)
            cac_muc[item.pop("ma_don")].append(MucDon(**item))
        return [self._doc_don(row, sorted(cac_muc[row["ma"]], key=lambda item: item.ma_sach)) for row in rows]

    @staticmethod
    def _doc_don(row, muc):
        du_lieu = dict(row)
        du_lieu["trang_thai"] = TrangThaiDon(du_lieu["trang_thai"])
        du_lieu["phuong_thuc"] = PhuongThuc(du_lieu["phuong_thuc"])
        for truong in ("tao_luc", "cap_nhat_luc"):
            du_lieu[truong] = datetime.fromisoformat(du_lieu[truong])
        for truong in ("da_thanh_toan", "da_hoan_tien"):
            du_lieu[truong] = bool(du_lieu[truong])
        du_lieu["tu_huy_qua_han"] = bool(du_lieu["tu_huy_qua_han"])
        return DonHang(**du_lieu, muc=muc)

    def lay(self, ma):
        return self._don(self.conn.execute("SELECT * FROM don_hang WHERE ma = ?", (ma,)).fetchone())

    def danh_sach(self, trang_thai=None, trang=1, moi_trang=15, *, q="", dien_thoai=""):
        cac_dieu_kien, tham_so = [], []
        if trang_thai is not None:
            cac_dieu_kien.append("trang_thai = ?")
            tham_so.append(trang_thai)
        if q:
            cac_dieu_kien.append(
                "(instr(lower(ma_tra_cuu), ?) > 0 OR instr(khoa_tim(ho_ten), ?) > 0 "
                "OR instr(dien_thoai, ?) > 0)"
            )
            tham_so.extend((q.casefold(), TuKhoaTim.chuan_hoa(q), dien_thoai or q))
        dieu_kien = " WHERE " + " AND ".join(cac_dieu_kien) if cac_dieu_kien else ""
        tong = self.conn.execute("SELECT COUNT(*) FROM don_hang" + dieu_kien, tham_so).fetchone()[0]
        so_trang = max(1, (tong + moi_trang - 1) // moi_trang)
        trang = min(max(1, trang), so_trang)
        rows = self.conn.execute(
            "SELECT * FROM don_hang" + dieu_kien + " ORDER BY tao_luc DESC, ma DESC LIMIT ? OFFSET ?",
            (*tham_so, moi_trang, (trang - 1) * moi_trang),
        )
        return Trang(self._nhieu_don(rows), trang, so_trang, tong)

    def cua_khach(self, ma, trang_thai=None):
        loc = f" AND trang_thai IN ({', '.join('?' for _ in trang_thai)})" if trang_thai else ""
        rows = self.conn.execute(
            "SELECT * FROM don_hang WHERE ma_khach = ?" + loc + " ORDER BY tao_luc DESC, ma DESC",
            (ma, *(trang_thai or ())),
        )
        return self._nhieu_don(rows)

    def dem_cua_khach(self, ma):
        return dict(self.conn.execute(
            "SELECT trang_thai, COUNT(*) FROM don_hang WHERE ma_khach = ? GROUP BY trang_thai",
            (ma,),
        ).fetchall())

    def lay_theo_ma_tra_cuu(self, ma):
        return self._don(self.conn.execute(
            "SELECT * FROM don_hang WHERE ma_tra_cuu = ?", (ma,),
        ).fetchone())

    def lay_theo_thao_tac(self, ma_thao_tac):
        return self._don(self.conn.execute(
            """SELECT don_hang.* FROM don_hang JOIN thao_tac_dat_hang
               ON don_hang.ma = thao_tac_dat_hang.ma_don WHERE thao_tac_dat_hang.ma = ?""",
            (ma_thao_tac,),
        ).fetchone())

    def tao_ma_tra_cuu(self):
        for _ in range(10):
            ma = "".join(choice(KY_TU_MA_TRA_CUU) for _ in range(8))
            if self.lay_theo_ma_tra_cuu(ma) is None:
                return ma
        raise RuntimeError("Không tạo được mã tra cứu duy nhất.")

    def them(self, du_lieu, muc, ma_thao_tac):
        ma_don = self.conn.execute(
            """INSERT INTO don_hang
               (ma_tra_cuu, ma_khach, ho_ten, dien_thoai, dia_chi, ghi_chu, phuong_thuc,
                trang_thai, tam_tinh, giam_gia, phi_giao, tong, ma_giam_gia, tao_luc, cap_nhat_luc)
               VALUES (:ma_tra_cuu, :ma_khach, :ho_ten, :dien_thoai, :dia_chi, :ghi_chu,
                       :phuong_thuc, :trang_thai, :tam_tinh, :giam_gia, :phi_giao, :tong,
                       :ma_giam_gia, :tao_luc, :cap_nhat_luc)""",
            du_lieu,
        ).lastrowid
        self.conn.executemany(
            "INSERT INTO muc_don (ma_don, ma_sach, tieu_de, don_gia, so_luong) VALUES (?, ?, ?, ?, ?)",
            [(ma_don, m.ma_sach, m.tieu_de, m.don_gia, m.so_luong) for m in muc],
        )
        self.conn.execute(
            "INSERT INTO thao_tac_dat_hang (ma, ma_don) VALUES (?, ?)", (ma_thao_tac, ma_don),
        )
        return self.lay(ma_don)

    def doi_trang_thai(self, ma, trang_thai, da_hoan_tien, da_thanh_toan, luc, *, tu_huy_qua_han=False):
        self.conn.execute(
            """UPDATE don_hang SET trang_thai = ?, da_hoan_tien = ?, da_thanh_toan = ?,
               cap_nhat_luc = ?, tu_huy_qua_han = ? WHERE ma = ?""",
            (trang_thai, da_hoan_tien, da_thanh_toan, luc.isoformat(), tu_huy_qua_han, ma),
        )
        return self.lay(ma)

    def xac_nhan_thanh_toan(self, ma, luc, trang_thai):
        self.conn.execute(
            "UPDATE don_hang SET da_thanh_toan = 1, cap_nhat_luc = ?, trang_thai = ? WHERE ma = ?",
            (luc.isoformat(), trang_thai, ma),
        )
        return self.lay(ma)
