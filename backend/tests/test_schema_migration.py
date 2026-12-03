from datetime import datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from app.services import BoDichVu
from app.core.clock import DongHo
from app.repositories import CoSoDuLieu, DiChuyenLuocDo, SCHEMA


class DongHoDiChuyen(DongHo):
    def bay_gio(self):
        return datetime(2030, 2, 1, 10, 30)


class TestDiChuyenDonHang(unittest.TestCase):
    def test_nang_v7_giu_lien_ket_so_lieu_va_cai_dat(self):
        with TemporaryDirectory() as tmp:
            db = CoSoDuLieu(Path(tmp) / "v7.db")
            cu = SCHEMA.replace("'cho_thanh_toan', 'dang_giao'",
                                "'cho_xac_nhan', 'dang_chuan_bi', 'dang_giao'").replace(
                ",\n    tu_huy_qua_han INTEGER NOT NULL DEFAULT 0 CHECK (tu_huy_qua_han IN (0, 1))", ""
            )
            ngay_cu = "2030-01-31T10:00:00"
            with db.doc() as conn:
                conn.executescript(cu)
            with db.giao_dich() as conn:
                for phien_ban, sql in DiChuyenLuocDo.BUOC:
                    for cau in sql:
                        conn.execute(cau)
                    conn.execute(f"PRAGMA user_version = {phien_ban}")
                conn.execute("INSERT INTO danh_muc VALUES (1, 'Danh mục', 'danh-muc', 0)")
                conn.execute("""INSERT INTO sach(ma,tieu_de,tac_gia,gia,gia_bia,ton_kho,ma_danh_muc,mau_bia,ngay_them)
                                VALUES (1,'Sách','An',100,100,12,1,'#123456','2030-01-31')""")
                conn.execute("INSERT INTO khach_hang VALUES (1,'An','an@example.test','0900000000','Huế','x',?)",
                             (ngay_cu,))
                thu = [(tt, pt, da_tra)
                       for tt in ("cho_xac_nhan", "dang_chuan_bi")
                       for pt, da_tra in (("cod", 0), ("chuyen_khoan", 0), ("chuyen_khoan", 1))]
                thu.append(("hoan_thanh", "cod", 1))
                conn.executemany("""
                    INSERT INTO don_hang (ma,ma_tra_cuu,ma_khach,ho_ten,dien_thoai,dia_chi,ghi_chu,
                        phuong_thuc,da_thanh_toan,trang_thai,tam_tinh,giam_gia,phi_giao,tong,tao_luc,cap_nhat_luc)
                    VALUES (?,'MA'||?,1,'An','0900000000','Huế','Ghi chú',?,?,?,100,0,0,100,?,?)
                    """, [(i, i, pt, da_tra, tt, ngay_cu, ngay_cu)
                          for i, (tt, pt, da_tra) in enumerate(thu, 1)])
                conn.executemany("INSERT INTO muc_don VALUES (?,1,'Sách',100,1)",
                                 [(i,) for i in range(1, 8)])
                conn.execute("INSERT INTO thao_tac_dat_hang VALUES ('kiem-di-chuyen-don-cu-001',1)")
                conn.execute("INSERT INTO danh_gia VALUES (1,1,1,5,'Hay',?,0)", (ngay_cu,))
                conn.execute("UPDATE cai_dat_tu_dong SET bat=0, phut_chuan_bi=8, phut_giao=9, "
                             "phut_huy_chuyen_khoan=12, lan_chay_cuoi=?", (ngay_cu,))
                conn.execute("CREATE INDEX don_kiem_thu ON don_hang(cap_nhat_luc)")
            dong_ho = DongHoDiChuyen()
            shop, ql = BoDichVu.tao(db.duong_dan, dong_ho)
            trang_thai = ("dang_giao", "cho_thanh_toan", "dang_giao") * 2 + ("hoan_thanh",)
            for i, tt in enumerate(trang_thai, 1):
                don = ql.lay_don(i)
                self.assertEqual(don.trang_thai, tt)
                self.assertEqual(don.da_thanh_toan, bool(thu[i - 1][2]))
                self.assertEqual(don.cap_nhat_luc, dong_ho.bay_gio() if i < 7 else datetime.fromisoformat(ngay_cu))
                self.assertEqual((don.ma_khach, don.tao_luc.isoformat(), don.ghi_chu, don.muc[0].ma_sach),
                                 (1, ngay_cu, "Ghi chú", 1))
            self.assertEqual(shop.dat_hang({}, {}, "kiem-di-chuyen-don-cu-001", ma_khach=1).ma, 1)
            self.assertEqual(ql.tong_quan()["don_cho_thanh_toan"], 2)
            self.assertEqual(sum(shop.loc_don_cua_khach(1, t)["dem"][t] for t in ("cho_thanh_toan", "dang_giao")), 6)
            self.assertEqual(ql.doanh_thu(), {datetime.fromisoformat(ngay_cu).date(): 100})
            self.assertEqual({d.trang_thai for d in ql.xuat_don()}, set(trang_thai))
            trang = ql.trang_tu_dong()
            self.assertEqual(trang["cai_dat"], dict(bat=False, phut_giao=9, phut_huy_chuyen_khoan=12, phut_khach_huy=2))
            self.assertEqual(trang["lan_chay_cuoi"].isoformat(), ngay_cu)
            db.tao_bang()
            with db.giao_dich() as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 8)
                self.assertFalse(conn.execute("PRAGMA foreign_key_check").fetchall())
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM danh_gia_con_hieu_luc").fetchone()[0], 1)
                chi_muc = {r["name"] for r in conn.execute("PRAGMA index_list(don_hang)")}
                self.assertTrue({"don_kiem_thu", "don_theo_trang_thai", "don_theo_luc", "don_theo_khach"} <= chi_muc)
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute("UPDATE don_hang SET trang_thai='dang_chuan_bi' WHERE ma=1")
