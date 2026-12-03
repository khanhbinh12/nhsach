from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from flask import template_rendered
from jinja2 import ChoiceLoader, DictLoader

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
        self.app.jinja_loader = ChoiceLoader([
            self.app.jinja_loader, DictLoader({"admin/automation.html": "{{ cai_dat }}"}),
        ])
        self.c = self.app.test_client()
        self.ctx = {}
        signal = template_rendered.connected_to(self._ghi, self.app)
        signal.__enter__()
        self.addCleanup(signal.__exit__, None, None, None)

    def _ghi(self, sender, template, context):
        self.ctx = context

    def post(self, url, **du_lieu):
        with self.c.session_transaction() as ss:
            csrf = ss.setdefault("csrf", "kiem-viec-16")
        return self.c.post(url, data=dict(du_lieu, csrf=csrf))

    def dang_ky_service(self):
        return self.shop.dang_ky(
            "An", "an@example.test", "0901234567", "mat-khau", "mat-khau", dia_chi=self.DIA_CHI,
        )

    def test_dang_ky_va_checkout_lay_ho_so(self):
        self.c.get("/dang-ky?tiep=/dat-hang")
        self.assertEqual(self.ctx["form"]["tiep"], "/dat-hang")
        form = dict(ho_ten="An", email="an@example.test", dien_thoai="0901234567",
                    mat_khau="mat-khau", mat_khau_lai="mat-khau", tiep="/dat-hang")
        for dia_chi in ("", "   Số 12   "):
            self.post("/dang-ky", **form, dia_chi=dia_chi)
            self.assertIn("dia_chi", self.ctx["loi_truong"])
        self.post("/gio/them", ma=1)
        self.assertEqual(self.post("/dang-ky", **form, dia_chi=f"  {self.DIA_CHI}  ").location, "/dat-hang")
        self.c.get("/dat-hang")
        self.assertEqual(self.ctx["giao_toi"], dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI))
        self.assertFalse(self.ctx["mo_form_giao"])
        ma_thao_tac = self.ctx["ma_thao_tac"]
        loi = self.post("/dat-hang", phuong_thuc="cod", ma_thao_tac=ma_thao_tac, dien_thoai="sai")
        self.assertEqual(loi.status_code, 400)
        self.assertTrue(self.ctx["mo_form_giao"])
        self.assertEqual(self.ctx["giao_toi"]["dien_thoai"], "sai")
        r = self.post("/dat-hang", phuong_thuc="cod", ma_thao_tac=ma_thao_tac)
        self.assertEqual(r.status_code, 302)
        don = self.shop.lay_don(r.location.rsplit("/", 1)[-1])
        self.assertEqual((don.ho_ten, don.dien_thoai, don.dia_chi), ("An", "0901234567", self.DIA_CHI))
        self.assertEqual(self.shop.lay_khach(don.ma_khach).dia_chi, self.DIA_CHI)

    def test_dang_ky_tu_choi_dich_ngoai_va_mo_form_cho_ho_so_cu(self):
        form = dict(ho_ten="An", email="an@example.test", dien_thoai="0901234567",
                    mat_khau="mat-khau", mat_khau_lai="mat-khau", tiep="//example.test/dat-hang",
                    dia_chi=self.DIA_CHI)
        self.assertEqual(self.post("/dang-ky", **form).location, "/tai-khoan")
        khach = self.shop.dang_nhap(form["email"], form["mat_khau"])
        self.shop.cap_nhat_ho_so(khach.ma, khach.ho_ten, khach.dien_thoai, "")
        self.c.get("/dat-hang")
        self.assertTrue(self.ctx["mo_form_giao"])
        self.assertEqual(self.ctx["giao_toi"]["dia_chi"], "")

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

        self.post("/quan-ly/dang-nhap", mat_khau="admin")
        self.dong_ho.tien(minutes=1)
        self.post(f'/quan-ly/don/{don["tra"].ma}/da-thanh-toan')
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

    def test_cai_dat_quyen_csrf_tat_bat_va_canh_bao(self):
        url = "/quan-ly/tu-dong"
        self.assertEqual(self.c.get(url).location, "/quan-ly/dang-nhap")
        self.post("/quan-ly/dang-nhap", mat_khau="admin")
        self.c.get(url)
        self.assertEqual(self.c.post(url, data={}).status_code, 400)
        self.assertEqual(self.post(url, bat="on", phut_khach_huy="0", phut_giao="abc",
                                   phut_huy_chuyen_khoan="10081").status_code, 400)
        self.assertEqual(set(self.ctx["loi_truong"]), {"phut_khach_huy", "phut_giao", "phut_huy_chuyen_khoan"})
        form = dict(phut_khach_huy="20", phut_giao="5", phut_huy_chuyen_khoan="45")
        self.assertEqual(self.post(url, **form).location, url)
        khach = self.dang_ky_service()
        don = self.shop.dat_hang({1: 1}, dict(ho_ten="An", dien_thoai="0901234567",
                                 dia_chi=self.DIA_CHI, phuong_thuc="cod"),
                                 "kiem-tu-dong-viec-16-tat", ma_khach=khach.ma)
        self.dong_ho.tien(minutes=10)
        luc_cu = self.ql.trang_tu_dong()["lan_chay_cuoi"]
        self.ql.chay()
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, TrangThaiDon.DANG_GIAO)
        self.assertEqual(self.ql.trang_tu_dong()["lan_chay_cuoi"], luc_cu)
        self.assertEqual(self.post(url, **dict(form, phut_khach_huy="1", bat="on")).location, url)
        with self.c.session_transaction() as ss:
            self.assertIn(("loi", "1 đơn sẽ được tự chuyển/hủy ở lần chạy tới."), ss["_flashes"])
        self.c.get("/quan-ly/don")
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, TrangThaiDon.HOAN_THANH)

    def test_ha_nguong_khi_khong_co_don_den_han_khong_canh_bao(self):
        self.post("/quan-ly/dang-nhap", mat_khau="admin")
        url = "/quan-ly/tu-dong"
        r = self.post(url, bat="on", phut_khach_huy="1", phut_giao="5", phut_huy_chuyen_khoan="30")
        self.assertEqual(r.location, url)
        self.assertEqual(self.ql.trang_tu_dong()["cai_dat"]["phut_khach_huy"], 1)
        with self.c.session_transaction() as ss:
            self.assertEqual(ss["_flashes"], [("tot", "Đã lưu cài đặt tự động.")])

    def test_goi_luoi_va_cap_nhat_moc_khi_doi_tay(self):
        khach = self.dang_ky_service()
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi=self.DIA_CHI, phuong_thuc="chuyen_khoan")
        don = self.shop.dat_hang({1: 1}, form, "kiem-tu-dong-viec-16-web", ma_khach=khach.ma)
        self.post("/quan-ly/dang-nhap", mat_khau="admin")
        self.dong_ho.tien(minutes=1)
        don = self.ql.xac_nhan_thanh_toan(don.ma)
        self.assertEqual(don.cap_nhat_luc, self.dong_ho.bay_gio())
        self.dong_ho.tien(minutes=4, seconds=59)
        self.c.get("/")
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, "dang_giao")
        self.dong_ho.tien(seconds=1)
        self.c.get("/")
        self.assertEqual(self.ql.lay_don(don.ma).trang_thai, "dang_giao")
        self.c.get("/quan-ly/")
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
        with self.c.session_transaction() as ss:
            ss["ma_khach"] = khach.ma
        url = f"/don/{cod_1.ma_tra_cuu}"
        self.c.get(url)
        self.assertEqual(self.ctx["huy_con_lai_giay"], 120)
        self.dong_ho.tien(seconds=119, microseconds=900000)
        self.c.get(url)
        self.assertTrue(self.ctx["co_the_huy"])
        self.assertEqual(self.ctx["huy_con_lai_giay"], 1)
        self.assertEqual(self.ql.lay_don(cod_1.ma).trang_thai, "dang_giao")
        self.post(url + "/huy", xac_nhan="1")
        self.assertEqual(self.ql.lay_don(cod_1.ma).trang_thai, "da_huy")

        self.dong_ho.tien(microseconds=100000)
        self.c.get(f"/don/{cod_2.ma_tra_cuu}")
        self.assertFalse(self.ctx["co_the_huy"])
        self.assertIsNone(self.ctx["huy_con_lai_giay"])
        self.post(f"/don/{cod_2.ma_tra_cuu}/huy", xac_nhan="1")
        self.assertEqual(self.ql.lay_don(cod_2.ma).trang_thai, "dang_giao")
        self.ql.doi_trang_thai(cod_2.ma, "da_huy")
        self.ql.chay()
        self.assertEqual(self.ql.lay_don(cod_3.ma).trang_thai, "hoan_thanh")
        self.assertTrue(self.ql.lay_don(cod_3.ma).da_thanh_toan)

        self.c.get(f"/don/{ck.ma_tra_cuu}")
        self.assertTrue(self.ctx["co_the_huy"])
        self.assertIsNone(self.ctx["huy_con_lai_giay"])
        self.post(f"/don/{ck.ma_tra_cuu}/huy", xac_nhan="1")
        self.assertEqual(self.ql.lay_don(ck.ma).trang_thai, "da_huy")
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton - 1)
