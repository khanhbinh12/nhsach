from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

from flask import template_rendered
from jinja2 import DictLoader, StrictUndefined

from nha_sach import create_app


class TestWebKhach(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({
            "TESTING": True, "NHA_SACH_DB": Path(tmp.name) / "test.db", "NAP_DU_LIEU_MAU": True,
        })
        self.app.jinja_env.undefined = StrictUndefined
        self.app.jinja_loader = DictLoader({
            "trang_chu.html": "{{ sach_moi|length }}|{{ danh_muc|length }}|{{ noi_bat.tieu_de }}|{{ csrf }}",
            "danh_sach.html": "{{ ket_qua.tong }}|{{ ket_qua.muc[0].tieu_de }}",
            "chi_tiet.html": "{{ sach.tieu_de }}|{{ danh_muc_sach.ten }}",
            "dat_hang.html": '<input name="ma_thao_tac" value="{{ ma_thao_tac }}">',
            "gio_hang.html": "{{ gio.ma_giam_gia.ma if gio.ma_giam_gia else 'khong-co-ma' }}",
            "tai_khoan/dang_nhap.html": "{{ form.tiep }}",
            "tai_khoan/don_hang.html": "{{ don|length }}",
            "don_hang.html": "{{ don.muc[0].tieu_de }}|{{ co_the_huy }}",
        })
        self.khach = self.app.test_client()

    def test_trang_chu_va_tim_khong_dau(self):
        trang = self.khach.get("/").get_data(as_text=True)
        self.assertTrue(trang.startswith("8|14|"))
        ket_qua = self.khach.get("/sach?q=to+hoai").get_data(as_text=True)
        self.assertIn("Dế Mèn phiêu lưu ký", ket_qua)
        chi_tiet = self.khach.get("/sach/1").get_data(as_text=True)
        self.assertIn("Dế Mèn phiêu lưu ký", chi_tiet)

    def test_hai_post_cung_form_va_quyen_xem_huy_don(self):
        self.assertEqual(self.khach.post("/gio/them", data={"ma": 1}).status_code, 400)
        with self.khach.session_transaction() as ss:
            csrf = ss["csrf"]
        ton_truoc = self.app.extensions["nha_sach_cua_hang"].chi_tiet_sach(1)["sach"].ton_kho
        self.khach.post("/gio/them", data={"ma": 1, "so_luong": 2, "csrf": csrf})
        with self.khach.session_transaction() as ss:
            ss["ma_khach"] = 1
        html = self.khach.get("/dat-hang").get_data(as_text=True)
        ma = re.search(r'name="ma_thao_tac" value="([^"]+)"', html).group(1)
        form = dict(
            csrf=csrf, ma_thao_tac=ma, ho_ten="An", dien_thoai="0901234567",
            dia_chi="Hue", phuong_thuc="cod", ghi_chu="",
        )
        lan_1, lan_2 = [self.khach.post("/dat-hang", data=form) for _ in range(2)]
        self.assertEqual(lan_1.status_code, 302)
        self.assertEqual(lan_1.location, lan_2.location)
        self.assertEqual(self.khach.get(lan_1.location).status_code, 200)
        cua_hang = self.app.extensions["nha_sach_cua_hang"]
        self.assertEqual(cua_hang.chi_tiet_sach(1)["sach"].ton_kho, ton_truoc - 2)
        ma_don = lan_1.location.rsplit("/", 1)[-1]
        don = cua_hang.lay_don(ma_don)
        self.assertEqual(don.ma_khach, 1)
        self.assertEqual(don.trang_thai, "dang_giao")
        self.assertFalse(don.da_thanh_toan)

        khach_khac = self.app.test_client()
        self.assertEqual(khach_khac.get(lan_1.location).location, "/dang-nhap?tiep=" + lan_1.location)
        huy = lan_1.location + "/huy"
        self.assertEqual(khach_khac.post(huy).location, "/dang-nhap?tiep=" + lan_1.location)
        with khach_khac.session_transaction() as ss:
            ss["ma_khach"] = 2
            csrf_khac = ss["csrf"]
        self.assertEqual(khach_khac.get(lan_1.location).status_code, 404)
        self.assertEqual(khach_khac.post(huy, data={"csrf": csrf_khac, "xac_nhan": "1"}).status_code, 404)
        self.assertEqual(self.khach.post(huy, data={"xac_nhan": "1"}).status_code, 400)
        self.assertEqual(self.khach.post(huy, data={"csrf": csrf, "xac_nhan": "1"}).status_code, 302)
        self.assertEqual(cua_hang.lay_don(ma_don).trang_thai, "da_huy")
        self.assertEqual(cua_hang.chi_tiet_sach(1)["sach"].ton_kho, ton_truoc)

    def test_dat_hang_sau_khi_giam_gio_duoi_muc_ap_ma(self):
        self.khach.get("/")
        with self.khach.session_transaction() as ss:
            csrf = ss["csrf"]
        self.khach.post("/gio/them", data=dict(csrf=csrf, ma=1, so_luong=2))
        self.khach.post("/gio/ma-giam-gia", data=dict(csrf=csrf, ma_giam_gia="CHAOHE"))
        with self.khach.session_transaction() as ss:
            self.assertEqual(ss["ma_giam_gia"], "CHAOHE")
        self.khach.post("/gio/sua", data=dict(csrf=csrf, ma=1, so_luong=1))
        self.assertEqual(self.khach.get("/gio").get_data(as_text=True), "khong-co-ma")
        with self.khach.session_transaction() as ss:
            ss["ma_khach"] = 1
        html = self.khach.get("/dat-hang").get_data(as_text=True)
        ma = re.search(r'name="ma_thao_tac" value="([^"]+)"', html).group(1)
        resp = self.khach.post("/dat-hang", data=dict(
            csrf=csrf, ma_thao_tac=ma, ho_ten="An", dien_thoai="0901234567",
            dia_chi="Hue", phuong_thuc="cod",
        ))
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp.location.startswith("/don/"))
        don = self.app.extensions["nha_sach_cua_hang"].lay_don(resp.location.rsplit("/", 1)[-1])
        self.assertIsNone(don.ma_giam_gia)
        self.assertEqual((don.tam_tinh, don.giam_gia, don.tong), (55000, 0, 80000))
        with self.khach.session_transaction() as ss:
            self.assertNotIn("ma_giam_gia", ss)

    def test_tra_cuu_da_bo(self):
        self.assertEqual(self.khach.get("/tra-cuu?ma=ABCD1234").status_code, 404)
        self.assertEqual(self.khach.post("/tra-cuu", data={"ma": "ABCD1234"}).status_code, 404)

    def test_can_dang_nhap_de_dat_hang_va_giu_gio(self):
        shop = self.app.extensions["nha_sach_cua_hang"]
        shop.dang_ky("An", "an@example.test", "0901234567", "mat-khau", "mat-khau", dia_chi="123 Duong Le Loi")
        login = "/dang-nhap?tiep=/dat-hang"
        self.assertEqual(self.khach.get("/dat-hang").location, login)
        self.assertEqual(self.khach.post("/dat-hang").location, login)
        self.assertEqual(self.khach.get(login).get_data(as_text=True), "/dat-hang")
        with self.khach.session_transaction() as ss:
            csrf = ss["csrf"]
        self.khach.post("/gio/them", data=dict(csrf=csrf, ma=1, so_luong=2))
        r = self.khach.post(login, data=dict(
            csrf=csrf, email="an@example.test", mat_khau="mat-khau", tiep="/dat-hang",
        ))
        self.assertEqual(r.location, "/dat-hang")
        self.assertEqual(self.khach.get(r.location).status_code, 200)
        with self.khach.session_transaction() as ss:
            self.assertEqual(ss["gio"], {"1": 2})
            self.assertNotEqual(ss["csrf"], csrf)

    def test_tab_don_hang_va_dem_don_dang_xu_ly(self):
        shop = self.app.extensions["nha_sach_cua_hang"]
        khach = shop.dang_ky("An", "an@example.test", "0901234567", "mat-khau", "mat-khau", dia_chi="123 Duong Le Loi")
        form = dict(ho_ten="An", dien_thoai="0901234567", dia_chi="Hue", phuong_thuc="cod")
        id_theo_tab = {}
        cac_trang_thai = ("cho_thanh_toan", "dang_giao", "hoan_thanh", "da_huy")
        for i, trang_thai in enumerate(cac_trang_thai, 1):
            pt = "chuyen_khoan" if trang_thai == "cho_thanh_toan" else "cod"
            don = shop.dat_hang({1: 1}, dict(form, phuong_thuc=pt), f"kiem-tab-don-hang-thu-{i:02d}",
                                ma_khach=khach.ma)
            id_theo_tab.setdefault(trang_thai, []).insert(0, don.ma)
            with shop.csdl.giao_dich() as conn:
                conn.execute("UPDATE don_hang SET trang_thai = ? WHERE ma = ?", (trang_thai, don.ma))
        ids = sorted((ma for muc in id_theo_tab.values() for ma in muc), reverse=True)
        id_theo_tab[""] = ids
        dem = {tab: len(muc) for tab, muc in id_theo_tab.items()}
        ctx = {}

        def ghi(sender, template, context):
            ctx.update(context)

        url = "/tai-khoan/don-hang"
        with template_rendered.connected_to(ghi, self.app):
            self.khach.get("/")
            self.assertIsNone(ctx["so_don_dang_xu_ly"])
            self.assertEqual(self.khach.get(url).location, "/dang-nhap?tiep=" + url)
            with self.khach.session_transaction() as ss:
                ss["ma_khach"] = khach.ma
            for loc in (*id_theo_tab, "sai"):
                with self.subTest(loc=loc):
                    self.assertEqual(self.khach.get(url, query_string={"loc": loc}).status_code, 200)
                    tab = loc if loc in id_theo_tab else ""
                    self.assertEqual(ctx["loc"], tab)
                    self.assertEqual([don.ma for don in ctx["don"]], id_theo_tab[tab])
                    self.assertEqual(ctx["dem"], dem)
                    self.assertEqual(ctx["so_don_dang_xu_ly"], 2)


class TestMaTraCuu(unittest.TestCase):
    def test_ma_moi_khong_co_ky_tu_de_nham(self):
        from nha_sach.kho import CoSoDuLieu, KhoDonHang
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = CoSoDuLieu(Path(tmp.name) / "test.db")
        db.tao_bang()
        with db.doc() as conn:
            ma = [KhoDonHang(conn).tao_ma_tra_cuu() for _ in range(300)]
        self.assertTrue(all(re.fullmatch(r"[A-Z0-9]{8}", m) for m in ma))
        self.assertFalse(set("".join(ma)) & set("OI01"))
