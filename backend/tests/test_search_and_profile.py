from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


from app import create_app
from app.core.errors import LoiNghiepVu
from tests.test_sample_data import SACH_MAU
from app.services import NapDuLieuMau


class TestTimKiemVaHoSo(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({"TESTING": True, "NHA_SACH_DB": Path(tmp.name) / "db", "NAP_DU_LIEU_MAU": True})
        self.shop = self.app.extensions["nha_sach_cua_hang"]
        self.ql = self.app.extensions["nha_sach_quan_ly"]
        self.c = self.app.test_client()

    def test_tim_ca_nha_xuat_ban(self):
        sach = self.c.get("/api/sach?q=Kim+Dong").json["muc"]
        self.assertGreaterEqual(len(sach), 3)
        self.assertTrue(all("Kim Đồng" in item["nha_xuat_ban"] for item in sach))

    def test_ho_so_va_dia_chi_dat_hang_gan_nhat(self):
        k = self.shop.dang_ky("An", "an@example.invalid", "0901234567", "kiem-thu", "kiem-thu", dia_chi="123 Duong Le Loi")
        token = self.c.post("/api/auth/dang-nhap", json={"email":k.email,"mat_khau":"kiem-thu"}).json["token"]
        h = {"Authorization":f"Bearer {token}"}
        don = self.shop.dat_hang(
            {1:1}, dict(ho_ten="An", dien_thoai="0901234567", dia_chi="99 Lê Lợi", phuong_thuc="cod"),
            "kiem-ho-so-dat-hang-001", ma_khach=k.ma,
        )
        self.assertEqual(self.c.get("/api/toi", headers=h).json["khach"]["dia_chi"], "99 Lê Lợi")
        data = dict(ho_ten="An mới", dien_thoai="090123456", dia_chi="Đà Nẵng")
        self.assertIn("dien_thoai", self.c.put("/api/toi", headers=h, json=data).json["loi_truong"])
        r = self.c.put("/api/toi", headers=h, json=data | {"dien_thoai":"+84 912 345 678"})
        self.assertEqual(r.json["khach"]["dien_thoai"], "0912345678")
        self.assertEqual(self.ql.lay_don(don.ma).dia_chi, "99 Lê Lợi")

    def test_dem_danh_muc_co_sach_ngung_ban(self):
        ma = self.ql.lay_sach(1).ma_danh_muc
        self.ql.doi_trang_thai_ban(1, False)
        muc = next(m for m in self.ql.danh_muc() if m["danh_muc"].ma == ma)
        self.assertEqual(muc["so_sach"], muc["so_sach_dang_ban"] + 1)
        with self.assertRaises(LoiNghiepVu):
            self.ql.xoa_danh_muc(ma)

    def test_loc_quan_ly_sach_va_tim_don(self):
        token = self.c.post("/api/auth/quan-ly", json={"mat_khau":"admin"}).json["token"]
        h = {"Authorization":f"Bearer {token}"}
        self.ql.doi_trang_thai_ban(1, False)
        r = self.c.get("/api/quan-ly/sach?loc=ngung_ban", headers=h)
        self.assertEqual([s["ma"] for s in r.json["muc"]], [1])
        ds = self.c.get("/api/quan-ly/sach?loc=sap_het", headers=h).json["muc"]
        self.assertTrue(ds)
        self.assertTrue(all(s["dang_ban"] and s["ton_kho"] <= 5 for s in ds))
        don = self.ql.lay_don(1)
        for q in (don.ma_tra_cuu.lower(), don.ho_ten, "090.000.0000"):
            self.assertTrue(self.c.get("/api/quan-ly/don", headers=h, query_string={"q":q}).json["muc"])

    def test_ngung_va_mo_ban_la_hai_hanh_dong(self):
        token = self.c.post("/api/auth/quan-ly", json={"mat_khau":"admin"}).json["token"]
        h = {"Authorization":f"Bearer {token}"}
        for dang_ban in (False, True):
            self.assertEqual(self.c.patch("/api/quan-ly/sach/1/ban", headers=h, json={"dang_ban":dang_ban}).status_code, 200)
            self.assertEqual(self.ql.lay_sach(1).dang_ban, dang_ban)

    def test_hero_khong_lap_trong_hai_nhom(self):
        trang = self.shop.trang_chu()
        for ten in ("sach_moi", "ban_chay"):
            self.assertNotIn(trang["noi_bat"].ma, [s.ma for s in trang[ten]])
            self.assertEqual(len(trang[ten]), 8)


    def test_du_lieu_mau_mat_biec(self):
        sach = next(s for s in NapDuLieuMau.doc(SACH_MAU)["sach"] if s["tieu_de"] == "Mắt biếc")
        self.assertIn("Hà Lan", sach["mo_ta"])
        self.assertIn("làng Đo Đo", sach["mo_ta"])
