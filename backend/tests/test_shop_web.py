from pathlib import Path
import re
from tempfile import TemporaryDirectory
from uuid import uuid4
import unittest

from app import create_app


class TestDatHangApi(unittest.TestCase):
    def test_dat_lai_cung_thao_tac_va_loc_don(self):
        with TemporaryDirectory() as tmp:
            app = create_app({"TESTING": True, "NHA_SACH_DB": Path(tmp) / "db", "NAP_DU_LIEU_MAU": True})
            web = app.test_client()
            r = web.post("/api/auth/dang-ky", json=dict(
                email="a@example.test", ho_ten="An", dien_thoai="0901234567", dia_chi="12 Lê Lợi, TP Huế",
                mat_khau="matkhau123", mat_khau_lai="matkhau123",
            ))
            h = {"Authorization": "Bearer " + r.json["token"]}
            data = dict(gio=[{"ma": 1, "so_luong": 2}], ho_ten="An", dien_thoai="0901234567",
                        dia_chi="12 Lê Lợi, TP Huế", phuong_thuc="cod", ma_thao_tac=uuid4().hex)
            self.assertEqual(web.post("/api/don", json=data).status_code, 401)
            d = web.post("/api/don", json=data, headers=h).json
            self.assertEqual(web.post("/api/don", json=data, headers=h).json["ma"], d["ma"])
            ck = web.post("/api/don", json=data | {"phuong_thuc": "chuyen_khoan", "ma_thao_tac": uuid4().hex}, headers=h).json
            tab = web.get("/api/don?loc=cho_thanh_toan", headers=h).json
            self.assertEqual(tab["dem"][""], 2)
            self.assertEqual([x["ma"] for x in tab["don"]], [ck["ma"]])


class TestMaTraCuu(unittest.TestCase):
    def test_ma_moi_khong_co_ky_tu_de_nham(self):
        from app.repositories import CoSoDuLieu, KhoDonHang
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = CoSoDuLieu(Path(tmp.name) / "test.db")
        db.tao_bang()
        with db.doc() as conn:
            ma = [KhoDonHang(conn).tao_ma_tra_cuu() for _ in range(300)]
        self.assertTrue(all(re.fullmatch(r"[A-Z0-9]{8}", m) for m in ma))
        self.assertFalse(set("".join(ma)) & set("OI01"))
