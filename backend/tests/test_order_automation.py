from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


from app import create_app
from app.services import BoDichVu
from app.core.clock import DongHo
from app.services import NapDuLieuMau
from app.repositories import KhoMaGiamGia
from app.models import TrangThaiDon
from app.core.errors import LoiNghiepVu


class DongHoThu(DongHo):
    luc = datetime(2030, 1, 1, 9)

    def bay_gio(self):
        return self.luc

    def tien(self, **thoi_gian):
        self.luc += timedelta(**thoi_gian)


class TestTuDongXuLyDon(unittest.TestCase):
    DIA_CHI = "123 đường Lê Lợi, Huế"

    def setUp(self):
        thu_muc = TemporaryDirectory()
        self.addCleanup(thu_muc.cleanup)
        self.db = Path(thu_muc.name) / "test.db"
        self.dong_ho = DongHoThu()
        self.shop, self.ql = BoDichVu.tao(self.db, self.dong_ho)
        NapDuLieuMau(self.shop.csdl).nap(Path(__file__).resolve().parents[1] / "data" / "sample_books.json")
        with self.shop.csdl.giao_dich() as conn:
            conn.execute("UPDATE don_hang SET trang_thai = 'hoan_thanh' WHERE ma_khach IS NULL")
        self.app = create_app({"TESTING": True}, dich_vu=(self.shop, self.ql))
        self.c = self.app.test_client()

    def quan_ly_headers(self):
        token = self.c.post("/api/auth/quan-ly", json={"mat_khau": "admin"}).json["token"]
        return {"Authorization": f"Bearer {token}"}

    def dang_ky_service(self):
        return self.shop.dang_ky(
            "An", "an@example.test", "0901234567", "mat-khau", "mat-khau", dia_chi=self.DIA_CHI,
        )

    def test_dang_ky_va_checkout_lay_ho_so(self):
        form = dict(ho_ten="An", email="an@example.test", dien_thoai="0901234567",
                    mat_khau="mat-khau", mat_khau_lai="mat-khau")
        for dia_chi in ("", "   Số 12   "):
            r = self.c.post("/api/auth/dang-ky", json=form | {"dia_chi": dia_chi})
            self.assertIn("dia_chi", r.json["loi_truong"])
        r = self.c.post("/api/auth/dang-ky", json=form | {"dia_chi": f"  {self.DIA_CHI}  "})
        self.assertEqual(r.status_code, 201)
        h = {"Authorization": "Bearer " + r.json["token"]}
        k = self.c.get("/api/toi", headers=h).json["khach"]
        self.assertEqual(k["dia_chi"], self.DIA_CHI)
        d = dict(gio=[{"ma": 1, "so_luong": 1}], ho_ten=k["ho_ten"], dien_thoai=k["dien_thoai"],
                 dia_chi=k["dia_chi"], ma_thao_tac="kiem-tu-dong-ho-so-1234", phuong_thuc="cod")
        self.assertEqual(self.c.post("/api/don", json=d | {"dien_thoai":"sai"}, headers=h).status_code, 400)
        r = self.c.post("/api/don", json=d, headers=h)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json["dia_chi"], self.DIA_CHI)


    def test_cac_buoc_tu_dong_va_xac_nhan_tien_sat_han(self):
        khach = self.dang_ky_service()
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI)
        ton = self.shop.chi_tiet_sach(1)["sach"].ton_kho
        don = {}
        for ten, pt in (("cod", "cod"), ("tra", "chuyen_khoan"), ("huy", "chuyen_khoan")):
            don[ten] = self.shop.dat_hang(
                {1: 2}, dict(form, phuong_thuc=pt), f"kiem-tu-dong-viec-16-{ten}",
                "CHAOHE" if ten == "huy" else None, ma_khach=khach.ma,
            )
        with self.shop.csdl.doc() as conn:
            luot = KhoMaGiamGia(conn).lay("CHAOHE").da_dung
        self.assertEqual(self.ql.tong_quan()["don_cho_thanh_toan"], 2)
        self.dong_ho.tien(minutes=29)
        self.ql.chay()
        self.kiem_trang_thai(don, cod="hoan_thanh", tra="cho_thanh_toan", huy="cho_thanh_toan")
        self.ql.chay()
        self.assertEqual(len(self.ql.trang_tu_dong()["ket_qua_gan_day"]), 1)

        h = self.quan_ly_headers()
        self.dong_ho.tien(minutes=1)
        self.c.post(f'/api/quan-ly/don/{don["tra"].ma}/da-thanh-toan', headers=h)
        _, ql_khac = BoDichVu.tao(self.db, self.dong_ho)
        with ThreadPoolExecutor(max_workers=2) as pool:
            for call in (pool.submit(self.ql.chay), pool.submit(ql_khac.chay)):
                call.result()
        self.kiem_trang_thai(don, tra="dang_giao", huy="da_huy")
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton - 4)
        with self.shop.csdl.doc() as conn:
            self.assertEqual(KhoMaGiamGia(conn).lay("CHAOHE").da_dung, luot - 1)
        self.assertEqual(self.ql.tong_quan()["don_cho_thanh_toan"], 0)

        with self.assertRaisesRegex(LoiNghiepVu, "tự hủy do quá hạn"):
            self.ql.xac_nhan_thanh_toan(don["huy"].ma)
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton - 4)
        self.dong_ho.tien(minutes=5)
        self.ql.chay()
        self.kiem_trang_thai(don, cod="hoan_thanh", tra="hoan_thanh")
        self.assertTrue(self.ql.lay_don(don["cod"].ma).da_thanh_toan)
        ket_qua = self.ql.trang_tu_dong()
        log = ket_qua["ket_qua_gan_day"]
        self.assertLessEqual(len(log), 10)
        self.assertEqual(sum(m["ma_tra_cuu"] == don["huy"].ma_tra_cuu for m in log), 1)
        self.assertEqual(log[0]["luc"], self.dong_ho.bay_gio())
        self.assertEqual(ket_qua["lan_chay_cuoi"], self.dong_ho.bay_gio())

    def kiem_trang_thai(self, don, **trang_thai):
        for ten, tt in trang_thai.items():
            self.assertEqual(self.ql.lay_don(don[ten].ma).trang_thai, tt, ten)

    def test_cai_dat_quyen_tat_bat_va_canh_bao(self):
        url = "/api/quan-ly/tu-dong"
        self.assertEqual(self.c.get(url).status_code, 401)
        h = self.quan_ly_headers()
        r = self.c.put(url, json=dict(bat=True, phut_khach_huy="0", phut_giao="abc",
                                    phut_huy_chuyen_khoan="10081"), headers=h)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.json["loi_truong"]), {"phut_khach_huy", "phut_giao", "phut_huy_chuyen_khoan"})
        form = dict(phut_khach_huy="20", phut_giao="5", phut_huy_chuyen_khoan="45")
        self.assertEqual(self.c.put(url, json=form | {"bat": False}, headers=h).status_code, 200)
        khach = self.dang_ky_service()
        don = self.shop.dat_hang({1: 1}, dict(ho_ten="An", dien_thoai="0901234567",
                                 dia_chi=self.DIA_CHI, phuong_thuc="cod"),
                                 "kiem-tu-dong-viec-16-tat", ma_khach=khach.ma)
        self.dong_ho.tien(minutes=10)
        luc_cu = self.ql.trang_tu_dong()["lan_chay_cuoi"]
        self.ql.chay()
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, TrangThaiDon.DANG_GIAO)
        self.assertEqual(self.ql.trang_tu_dong()["lan_chay_cuoi"], luc_cu)
        r = self.c.put(url, json=form | {"phut_khach_huy":"1", "bat":True}, headers=h)
        self.assertEqual(r.json["so_don_den_han"], 1)
        self.c.get("/api/quan-ly/don", headers=h)
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, TrangThaiDon.HOAN_THANH)

    def test_ha_nguong_khi_khong_co_don_den_han_khong_canh_bao(self):
        h = self.quan_ly_headers()
        r = self.c.put("/api/quan-ly/tu-dong", headers=h, json=dict(
            bat=True, phut_khach_huy="1", phut_giao="5", phut_huy_chuyen_khoan="30",
        ))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json["cai_dat"]["phut_khach_huy"], 1)
        self.assertFalse(r.json["so_don_den_han"])

    def test_goi_luoi_va_cap_nhat_moc_khi_doi_tay(self):
        khach = self.dang_ky_service()
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI, phuong_thuc="chuyen_khoan")
        don = self.shop.dat_hang({1: 1}, form, "kiem-tu-dong-viec-16-web", ma_khach=khach.ma)
        h = self.quan_ly_headers()
        self.dong_ho.tien(minutes=1)
        don = self.ql.xac_nhan_thanh_toan(don.ma)
        self.assertEqual(don.cap_nhat_luc, self.dong_ho.bay_gio())
        self.dong_ho.tien(minutes=4, seconds=59)
        self.c.get("/api/trang-chu")
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, "dang_giao")
        self.dong_ho.tien(seconds=1)
        self.c.get("/api/trang-chu")
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, "dang_giao")
        self.c.get("/api/quan-ly/tong-quan", headers=h)
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, "hoan_thanh")

    def test_loi_mot_don_rollback_va_tiep_tuc_don_khac(self):
        khach = self.dang_ky_service()
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI, phuong_thuc="chuyen_khoan")
        don_loi, don_tot = [
            self.shop.dat_hang({1: 2}, form, f"kiem-tu-dong-viec-16-loi-{i}", "CHAOHE", ma_khach=khach.ma)
            for i in range(2)
        ]
        with self.shop.csdl.giao_dich() as conn:
            conn.execute(f"""CREATE TRIGGER loi_huy_don BEFORE UPDATE ON don_hang
                WHEN OLD.ma = {don_loi.ma} AND NEW.trang_thai = 'da_huy'
                BEGIN SELECT RAISE(ABORT, 'loi thu nghiem'); END""")
            luot = KhoMaGiamGia(conn).lay("CHAOHE").da_dung
        ton = self.shop.chi_tiet_sach(1)["sach"].ton_kho
        self.dong_ho.tien(minutes=30)
        with self.assertLogs("app.services.order_service", "ERROR") as log:
            self.ql.chay()
        self.assertIn(don_loi.ma_tra_cuu, log.output[0])
        self.assertEqual(self.ql.lay_don(don_loi.ma).trang_thai, "cho_thanh_toan")
        self.assertEqual(self.ql.lay_don(don_tot.ma).trang_thai, "da_huy")
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton + 2)
        with self.shop.csdl.doc() as conn:
            self.assertEqual(KhoMaGiamGia(conn).lay("CHAOHE").da_dung, luot - 1)


    def test_huy_cod_sat_han_khong_hoan_thanh_som_va_quyen_admin(self):
        khach = self.dang_ky_service()
        cai_dat = self.ql.trang_tu_dong()["cai_dat"]
        self.ql.luu_cai_dat_tu_dong(dict(cai_dat, phut_giao=1, phut_khach_huy=2))
        ton = self.shop.chi_tiet_sach(1)["sach"].ton_kho
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI)
        cod_1, cod_2, cod_3, ck = [
            self.shop.dat_hang({1: 1}, dict(form, phuong_thuc=pt), f"kiem-huy-sat-han-viec-17-{i}",
                               ma_khach=khach.ma)
            for i, pt in enumerate(("cod", "cod", "cod", "chuyen_khoan"))
        ]
        self.assertEqual(cod_1.trang_thai, "dang_giao")
        self.assertEqual(ck.trang_thai, "cho_thanh_toan")
        token = self.c.post("/api/auth/dang-nhap", json={"email": khach.email, "mat_khau": "mat-khau"}).json["token"]
        h = {"Authorization": f"Bearer {token}"}
        url = f"/api/don/{cod_1.ma_tra_cuu}"
        ctx = self.c.get(url, headers=h).json
        self.assertEqual(ctx["huy_con_lai_giay"], 120)
        self.dong_ho.tien(seconds=119, microseconds=900000)
        ctx = self.c.get(url, headers=h).json
        self.assertTrue(ctx["co_the_huy"])
        self.assertEqual(ctx["huy_con_lai_giay"], 1)
        self.assertEqual(self.ql.lay_don(cod_1.ma).trang_thai, "dang_giao")
        self.c.post(url + "/huy", headers=h)
        self.assertEqual(self.ql.lay_don(cod_1.ma).trang_thai, "da_huy")

        self.dong_ho.tien(microseconds=100000)
        ctx = self.c.get(f"/api/don/{cod_2.ma_tra_cuu}", headers=h).json
        self.assertFalse(ctx["co_the_huy"])
        self.assertIsNone(ctx["huy_con_lai_giay"])
        self.c.post(f"/api/don/{cod_2.ma_tra_cuu}/huy", headers=h)
        self.assertEqual(self.ql.lay_don(cod_2.ma).trang_thai, "dang_giao")
        self.ql.doi_trang_thai(cod_2.ma, "da_huy")
        self.ql.chay()
        self.assertEqual(self.ql.lay_don(cod_3.ma).trang_thai, "hoan_thanh")
        self.assertTrue(self.ql.lay_don(cod_3.ma).da_thanh_toan)

        ctx = self.c.get(f"/api/don/{ck.ma_tra_cuu}", headers=h).json
        self.assertTrue(ctx["co_the_huy"])
        self.assertIsNone(ctx["huy_con_lai_giay"])
        self.c.post(f"/api/don/{ck.ma_tra_cuu}/huy", headers=h)
        self.assertEqual(self.ql.lay_don(ck.ma).trang_thai, "da_huy")
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton - 1)
