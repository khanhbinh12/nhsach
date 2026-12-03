from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import create_app
from app.models import MucDon


class TestBiaDonHang(unittest.TestCase):
    def test_bia_giong_nhau_o_chi_tiet_gio_va_hai_trang_don(self):
        with TemporaryDirectory() as tmp:
            app = create_app({"TESTING": True, "NHA_SACH_DB": Path(tmp) / "test.db", "NAP_DU_LIEU_MAU": True})
            khach, quan_ly = app.test_client(), app.test_client()
            r = khach.post("/api/auth/dang-ky", json=dict(
                ho_ten="An", email="bia@example.test", dien_thoai="0901234567", dia_chi="12 Lê Lợi, TP Huế",
                mat_khau="matkhau123", mat_khau_lai="matkhau123",
            ))
            h = {"Authorization": "Bearer " + r.json["token"]}
            sach = khach.get("/api/sach/1").json["sach"]
            gio = [{"ma": 1, "so_luong": 1}]
            xem = khach.post("/api/gio/tinh", json={"gio": gio}).json
            self.assertEqual(xem["muc"][0]["sach"]["bia"], sach["bia"])
            don = khach.post("/api/don", headers=h, json=dict(
                gio=gio, ma_thao_tac="kiem-bia-don-hang-12345", ho_ten="An",
                dien_thoai="0901234567", dia_chi="Huế", phuong_thuc="cod",
            )).json
            token = quan_ly.post("/api/auth/quan-ly", json={"mat_khau": "admin"}).json["token"]
            admin = quan_ly.get(f"/api/quan-ly/don/{don['ma']}", headers={"Authorization": f"Bearer {token}"})
            for d in (don, admin.json, khach.get(f"/api/don/{don['ma_tra_cuu']}", headers=h).json):
                self.assertEqual(d["muc"][0]["bia"], sach["bia"])

    def test_muc_don_khong_con_sach_van_co_bia_du_phong(self):
        muc = MucDon(1, "Dế Mèn phiêu lưu ký", 55000, 1)
        self.assertEqual(muc.bia.khuon, "hien_dai")
        self.assertIsNone(muc.anh_bia)
