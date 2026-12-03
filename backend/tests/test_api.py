from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
import unittest

from app import create_app
from app.core.tokens import MaJWT


class TestRestApi(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({
            "TESTING": True, "NHA_SACH_DB": Path(tmp.name) / "test.db", "NAP_DU_LIEU_MAU": True,
        })
        self.web = self.app.test_client()

    def _dang_ky(self, email="an@example.com"):
        tra = self.web.post("/api/auth/dang-ky", json=dict(
            ho_ten="Nguyễn An", email=email, dien_thoai="0901234567", dia_chi="12 Lê Lợi, TP Huế",
            mat_khau="matkhau123", mat_khau_lai="matkhau123",
        ))
        self.assertEqual(tra.status_code, 201, tra.get_json())
        return {"Authorization": "Bearer " + tra.get_json()["token"]}

    def _dat_don(self, tieu_de, phuong_thuc="cod"):
        tra = self.web.post("/api/don", headers=tieu_de, json=dict(
            gio=[{"ma": 1, "so_luong": 2}], ho_ten="An", dien_thoai="0901234567", dia_chi="12 Lê Lợi, TP Huế",
            phuong_thuc=phuong_thuc, ghi_chu="", ma_thao_tac=uuid4().hex,
        ))
        self.assertEqual(tra.status_code, 201, tra.get_json())
        return tra.get_json()

    def test_sach_cong_khai(self):
        trang_chu = self.web.get("/api/trang-chu").get_json()
        self.assertEqual(len(trang_chu["sach_moi"]), 8)
        self.assertIn("bia", trang_chu["sach_moi"][0])
        tim = self.web.get("/api/sach?q=to+hoai").get_json()
        self.assertIn("Dế Mèn phiêu lưu ký", [s["tieu_de"] for s in tim["muc"]])
        self.assertEqual(self.web.get("/api/sach/1").get_json()["sach"]["ma"], 1)
        self.assertEqual(self.web.get("/api/sach/999999").status_code, 404)
        self.assertEqual(self.web.get("/api/khong-co").get_json()["loi"] is not None, True)

    def test_dang_nhap_cap_jwt_va_khong_lo_mat_khau(self):
        self._dang_ky()
        sai = self.web.post("/api/auth/dang-nhap", json={"email": "an@example.com", "mat_khau": "sai"})
        self.assertEqual(sai.status_code, 401)
        dung = self.web.post("/api/auth/dang-nhap", json={"email": "an@example.com", "mat_khau": "matkhau123"})
        self.assertEqual(dung.status_code, 200)
        tieu_de = {"Authorization": "Bearer " + dung.get_json()["token"]}
        toi = self.web.get("/api/toi", headers=tieu_de)
        self.assertEqual(toi.get_json()["khach"]["email"], "an@example.com")
        self.assertNotIn(b"mat_khau_bam", toi.data + dung.data)

    def test_token_thieu_sai_hoac_het_han_bi_401(self):
        self.assertEqual(self.web.get("/api/toi").status_code, 401)
        tieu_de = self._dang_ky()
        sua = {"Authorization": tieu_de["Authorization"][:-2] + "xx"}
        self.assertEqual(self.web.get("/api/toi", headers=sua).status_code, 401)
        khoa_khac = MaJWT("mot-khoa-bi-mat-khac-dai-hon-32-byte").tao(1, "khach")
        self.assertEqual(self.web.get("/api/toi", headers={"Authorization": f"Bearer {khoa_khac}"}).status_code, 401)
        het_han = MaJWT(self.app.secret_key, so_gio=-1).tao(1, "khach")
        self.assertEqual(self.web.get("/api/toi", headers={"Authorization": f"Bearer {het_han}"}).status_code, 401)

    def test_cookie_phien_khong_xac_thuc_api(self):
        self._dang_ky()
        with self.web.session_transaction() as ss:
            ss["ma_khach"] = 1
        self.assertEqual(self.web.get("/api/toi").status_code, 401)

    def test_gio_dat_hang_xem_va_huy_don(self):
        tieu_de = self._dang_ky()
        gio = self.web.post("/api/gio/tinh", json={"gio": [{"ma": 1, "so_luong": 2}]}).get_json()
        self.assertEqual(gio["tam_tinh"], gio["muc"][0]["sach"]["gia"] * 2)
        self.assertEqual(self.web.post("/api/gio/tinh", json={"gio": [{"ma": 1, "so_luong": 0}]}).status_code, 400)
        don = self._dat_don(tieu_de)
        self.assertEqual(don["tong"], gio["tong"])
        ds = self.web.get("/api/don", headers=tieu_de).get_json()
        self.assertEqual([d["ma_tra_cuu"] for d in ds["don"]], [don["ma_tra_cuu"]])
        huy = self.web.post(f"/api/don/{don['ma_tra_cuu']}/huy", headers=tieu_de)
        self.assertEqual(huy.get_json()["trang_thai"], "da_huy")

    def test_dat_hang_thieu_thong_tin_tra_loi_truong(self):
        tieu_de = self._dang_ky()
        tra = self.web.post("/api/don", headers=tieu_de, json=dict(
            gio=[{"ma": 1, "so_luong": 1}], ho_ten="", dien_thoai="0901234567", dia_chi="12 Lê Lợi, TP Huế",
            phuong_thuc="cod", ma_thao_tac=uuid4().hex,
        ))
        self.assertEqual(tra.status_code, 400)
        self.assertIn("ho_ten", tra.get_json()["loi_truong"])

    def test_khach_khac_khong_xem_duoc_don(self):
        don = self._dat_don(self._dang_ky())
        nguoi_khac = self._dang_ky("binh@example.com")
        self.assertEqual(self.web.get(f"/api/don/{don['ma_tra_cuu']}", headers=nguoi_khac).status_code, 404)

    def test_quan_ly_doi_trang_thai(self):
        don = self._dat_don(self._dang_ky())
        tieu_de_khach = self._dang_ky("binh@example.com")
        self.assertEqual(self.web.get("/api/quan-ly/don", headers=tieu_de_khach).status_code, 401)
        ma = self.web.post("/api/auth/quan-ly", json={"mat_khau": "admin"}).get_json()["token"]
        tieu_de = {"Authorization": f"Bearer {ma}"}
        ds = self.web.get(f"/api/quan-ly/don?q={don['ma_tra_cuu']}", headers=tieu_de).get_json()
        self.assertEqual(ds["tong"], 1)
        tra = self.web.post(f"/api/quan-ly/don/{don['ma']}/trang-thai", headers=tieu_de,
                            json={"trang_thai": "hoan_thanh"})
        self.assertEqual(tra.get_json()["trang_thai"], "hoan_thanh")
        sai = self.web.post(f"/api/quan-ly/don/{don['ma']}/trang-thai", headers=tieu_de,
                            json={"trang_thai": "dang_giao"})
        self.assertEqual(sai.status_code, 400)

    def test_chuyen_khoan_co_qr_va_quan_ly_xac_nhan_tien(self):
        don = self._dat_don(self._dang_ky(), "chuyen_khoan")
        self.assertEqual(don["trang_thai"], "cho_thanh_toan")
        self.assertIn("<svg", don["qr_svg"])
        ma = self.web.post("/api/auth/quan-ly", json={"mat_khau": "admin"}).get_json()["token"]
        tra = self.web.post(f"/api/quan-ly/don/{don['ma']}/da-thanh-toan", headers={"Authorization": f"Bearer {ma}"})
        self.assertEqual(tra.status_code, 200, tra.get_json())
        self.assertEqual(tra.get_json()["trang_thai"], "dang_giao")
        self.assertTrue(tra.get_json()["da_thanh_toan"])


    def _quan_ly(self):
        ma = self.web.post("/api/auth/quan-ly", json={"mat_khau": "admin"}).get_json()["token"]
        return {"Authorization": f"Bearer {ma}"}

    def test_api_don_vang_lai(self):
        tra = self.web.post("/api/don-vang-lai", json=dict(
            gio=[{"ma": 1, "so_luong": 1}], ho_ten="An", dien_thoai="0901234567",
            dia_chi="12 Lê Lợi, TP Huế", phuong_thuc="chuyen_khoan", ma_thao_tac=uuid4().hex,
        ))
        self.assertEqual(tra.status_code, 201, tra.get_json())
        d = tra.get_json()
        url = f"/api/don-vang-lai/{d['khoa_vang_lai']}"
        khach_moi = self.app.test_client()
        self.assertEqual(khach_moi.get(url).get_json()["ma_tra_cuu"], d["ma_tra_cuu"])
        self.assertIn("<svg", d["qr_svg"])
        self.assertEqual(khach_moi.get(url + "sai").status_code, 404)
        self.assertEqual(khach_moi.post(url + "/huy").get_json()["trang_thai"], "da_huy")

    def test_quan_ly_danh_muc_sach_va_review(self):
        h = self._quan_ly()
        base = "/api/quan-ly"
        self.assertEqual(self.web.get(base + "/sach", headers=self._dang_ky()).status_code, 401)
        dm = dict(ten="Thử API", duong_dan="thu-api", thu_tu="2")
        self.assertEqual(self.web.post(base + "/danh-muc", json=dm, headers=h).status_code, 201)
        ds = self.web.get(base + "/danh-muc", headers=h).get_json()
        ma_dm = next(x["danh_muc"]["ma"] for x in ds if x["danh_muc"]["duong_dan"] == "thu-api")
        sach = dict(tieu_de="Sách kiểm thử", tac_gia="An", gia="50000", gia_bia="60000",
                    ton_kho="2", ma_danh_muc=str(ma_dm), ma_thao_tac=uuid4().hex, dang_ban="1")
        tra = self.web.post(base + "/sach", data=sach, headers=h)
        self.assertEqual(tra.status_code, 201, tra.get_json())
        ma = tra.get_json()["ma"]
        sach.update(ton_kho="3", ton_kho_goc="2", ma_thao_tac=uuid4().hex)
        self.assertEqual(self.web.put(f"{base}/sach/{ma}", data=sach, headers=h).get_json()["ton_kho"], 3)
        self.assertEqual(self.web.patch(f"{base}/sach/{ma}/ban", json={"dang_ban": False}, headers=h).status_code, 200)
        self.assertEqual(self.web.get(f"/api/sach/{ma}").status_code, 404)
        review = dict(ma_sach=ma, tieu_de="Bài kiểm thử", noi_dung="Nội dung bài nhận xét.", tac_gia_review="Tri Thức")
        tra = self.web.post(base + "/review", json=review, headers=h)
        self.assertEqual(tra.status_code, 201, tra.get_json())
        r = f"{base}/review/{tra.get_json()['ma']}"
        self.assertEqual(self.web.put(r, json=review | {"tieu_de": "Đã sửa"}, headers=h).get_json()["tieu_de"], "Đã sửa")
        self.assertEqual(self.web.patch(r, json={"duyet": True}, headers=h).get_json()["trang_thai"], "da_duyet")
        self.assertEqual(self.web.patch(r, json={"duyet": False}, headers=h).get_json()["trang_thai"], "nhap")
        self.assertEqual(self.web.delete(f"{base}/danh-muc/{ma_dm}", headers=h).status_code, 400)

    def test_quan_ly_ma_bao_cao_va_tu_dong(self):
        h = self._quan_ly()
        base = "/api/quan-ly"
        form = dict(ma="THUAPI", kieu="phan_tram", gia_tri="10", don_toi_thieu="0")
        self.assertEqual(self.web.post(base + "/ma-giam-gia", json=form, headers=h).status_code, 201)
        self.assertEqual(self.web.patch(base + "/ma-giam-gia/THUAPI", headers=h).status_code, 200)
        for url in ("tong-quan", "khach-hang", "danh-gia", "xuat/don.csv", "xuat/doanh-thu.csv"):
            self.assertEqual(self.web.get(f"{base}/{url}", headers=h).status_code, 200, url)
        cai_dat = dict(bat=False, phut_giao="3", phut_huy_chuyen_khoan="5", phut_khach_huy="2")
        tra = self.web.put(base + "/tu-dong", headers=h, json=cai_dat)
        self.assertEqual(tra.status_code, 200, tra.get_json())
        self.assertFalse(tra.get_json()["cai_dat"]["bat"])

    def test_so_qua_lon_va_bool_khong_gay_loi_500(self):
        lon = 10**25
        self.assertEqual(self.web.get(f"/api/sach/{lon}").status_code, 404)
        self.assertEqual(self.web.get(f"/api/sach?gia_tu={lon}").status_code, 400)
        self.assertEqual(self.web.get(f"/api/trang-chu?vua_xem={lon}").status_code, 400)
        for gio in ([{"ma": lon, "so_luong": 1}], [{"ma": True, "so_luong": 1}], [{"ma": 1, "so_luong": True}]):
            self.assertEqual(self.web.post("/api/gio/tinh", json={"gio": gio}).status_code, 400, gio)

    def test_gioi_han_do_dai_du_lieu_khach_nhap(self):
        tieu_de = self._dang_ky()
        don = dict(gio=[{"ma": 1, "so_luong": 1}], ho_ten="An", dien_thoai="0901234567",
                   dia_chi="12 Lê Lợi, TP Huế", phuong_thuc="cod", ma_thao_tac=uuid4().hex)
        for truong, gia_tri in (("ho_ten", "A" * 101), ("dia_chi", "x" * 256), ("ghi_chu", "y" * 501)):
            tra = self.web.post("/api/don", headers=tieu_de, json=don | {truong: gia_tri})
            self.assertEqual(tra.status_code, 400)
            self.assertIn(truong, tra.get_json()["loi_truong"])
        ho_so = dict(ho_ten="An", dien_thoai="0901234567", dia_chi="")
        tra = self.web.put("/api/toi", headers=tieu_de, json=ho_so)
        self.assertIn("dia_chi", tra.get_json()["loi_truong"])
        tra = self.web.put("/api/toi", headers=tieu_de, json=ho_so | {"ho_ten": "", "dien_thoai": "1"})
        self.assertEqual(set(tra.get_json()["loi_truong"]), {"ho_ten", "dien_thoai", "dia_chi"})


if __name__ == "__main__":
    unittest.main()
