from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from flask import template_rendered
from itsdangerous import URLSafeSerializer

from nha_sach import create_app


class TestDatHangVangLai(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({"TESTING": True, "NHA_SACH_DB": Path(tmp.name) / "test.db",
                               "NAP_DU_LIEU_MAU": True})
        self.c = self.app.test_client()
        self.shop = self.app.extensions["nha_sach_cua_hang"]
        self.guest_url = "/dat-hang?vang_lai=1"

    def chuan_bi_gio(self):
        self.c.get("/")
        with self.c.session_transaction() as ss:
            csrf = ss["csrf"]
        self.c.post("/gio/them", data={"csrf": csrf, "ma": 1})
        self.assertIn(self.guest_url, self.c.get("/gio").get_data(as_text=True))
        trang = self.c.get(self.guest_url)
        self.assertEqual(trang.status_code, 200)
        self.assertIn('action="/dat-hang?vang_lai=1"', trang.get_data(as_text=True))
        with self.c.session_transaction() as ss:
            return dict(csrf=csrf, ma_thao_tac=ss["ma_thao_tac_dat_hang"])

    def dat_don(self, pt):
        form = self.chuan_bi_gio()
        form.update(ho_ten="Khách thử", dien_thoai="0901234567", dia_chi="123 Lê Lợi, Huế", phuong_thuc=pt)
        self.assertEqual(self.c.post(self.guest_url, data=dict(form, csrf="sai")).status_code, 400)
        self.assertEqual(self.c.post(self.guest_url, data=dict(form, dien_thoai="sai")).status_code, 400)
        ton = self.shop.chi_tiet_sach(1)["sach"].ton_kho
        r = self.c.post(self.guest_url, data=form)
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.location.startswith("/don-vang-lai/"))
        self.assertEqual(self.c.post(self.guest_url, data=form).location, r.location)
        self.assertEqual(self.shop.chi_tiet_sach(1)["sach"].ton_kho, ton - 1)
        return r.location

    def xem_don(self, url, client):
        ctx = {}

        def ghi(sender, template, context):
            ctx.update(context)

        with template_rendered.connected_to(ghi, self.app):
            r = client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["Referrer-Policy"], "no-referrer")
        self.assertIn("no-store", r.headers["Cache-Control"])
        self.assertIn("Sao chép liên kết", r.get_data(as_text=True))
        return ctx["don"]

    def test_cod_lien_ket_mo_o_trinh_duyet_khac_va_huy(self):
        url = self.dat_don("cod")
        khac = self.app.test_client()
        don = self.xem_don(url, khac)
        self.assertIsNone(don.ma_khach)
        self.assertEqual(don.trang_thai, "dang_giao")
        self.assertEqual(khac.get("/don-vang-lai/" + don.ma_tra_cuu).status_code, 404)
        self.assertEqual(khac.get(url + "x").status_code, 404)
        self.assertEqual(khac.post(url + "/huy", data={"xac_nhan": "1"}).status_code, 400)
        with khac.session_transaction() as ss:
            csrf = ss["csrf"]
            ss["ma_khach"] = 1
        self.assertEqual(khac.get("/don/" + don.ma_tra_cuu).status_code, 404)
        self.assertEqual(khac.post(url + "/huy", data={"csrf": csrf, "xac_nhan": "1"}).location, url)
        self.assertEqual(self.xem_don(url, khac).trang_thai, "da_huy")

    def test_chuyen_khoan_va_lien_ket_khong_mo_duoc_don_tai_khoan(self):
        url = self.dat_don("chuyen_khoan")
        don = self.xem_don(url, self.app.test_client())
        self.assertEqual(don.trang_thai, "cho_thanh_toan")
        self.assertFalse(don.da_thanh_toan)
        don_tai_khoan = self.shop.don_cua_khach(1)[0]
        ky = URLSafeSerializer(self.app.secret_key, salt="don-vang-lai-v1")
        self.assertEqual(self.c.get("/don-vang-lai/" + ky.dumps(don_tai_khoan.ma_tra_cuu)).status_code, 404)
        self.assertFalse(any(d.ma == don.ma for d in self.shop.don_cua_khach(1)))

        admin = self.app.test_client()
        with admin.session_transaction() as ss:
            ss["csrf"] = "kiem-nhan-khach"
        admin.post("/quan-ly/dang-nhap", data={"csrf": "kiem-nhan-khach", "mat_khau": "admin"})
        for d, nhan, nhan_khac in (
            (don, "Khách vãng lai", "Khách có tài khoản"),
            (don_tai_khoan, "Khách có tài khoản", "Khách vãng lai"),
        ):
            for duong_dan in (f"/quan-ly/don?q={d.ma_tra_cuu}", f"/quan-ly/don/{d.ma}"):
                r = admin.get(duong_dan)
                self.assertEqual(r.status_code, 200)
                self.assertIn(nhan, r.get_data(as_text=True))
                self.assertNotIn(nhan_khac, r.get_data(as_text=True))
