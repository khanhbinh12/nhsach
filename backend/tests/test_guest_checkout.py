from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
import unittest

from app import create_app
from app.core.guest_order import LienKetDonVangLai
from app.core.tokens import MaJWT


class TestDatHangVangLai(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({"NHA_SACH_DB": Path(tmp.name) / "db", "NAP_DU_LIEU_MAU": True})
        self.web = self.app.test_client()
        self.data = dict(gio=[{"ma": 1, "so_luong": 1}], ho_ten="An", dien_thoai="0901234567",
                         dia_chi="12 Lê Lợi, TP Huế", phuong_thuc="cod", ma_thao_tac=uuid4().hex)

    def test_cod_lien_ket_mo_o_trinh_duyet_khac_va_huy(self):
        r = self.web.post("/api/don-vang-lai", json=self.data)
        self.assertEqual(r.status_code, 201)
        url = f"/api/don-vang-lai/{r.json['khoa_vang_lai']}"
        khac = self.app.test_client()
        d = khac.get(url)
        self.assertEqual(d.json["ma_tra_cuu"], r.json["ma_tra_cuu"])
        self.assertIn("no-store", d.headers["Cache-Control"])
        self.assertEqual(d.headers["Referrer-Policy"], "no-referrer")
        self.assertEqual(khac.post(url + "/huy").json["trang_thai"], "da_huy")

    def test_link_vang_lai_khong_mo_duoc_don_tai_khoan(self):
        h = {"Authorization": "Bearer " + MaJWT(self.app.secret_key).tao(1, "khach")}
        r = self.web.post("/api/don", json=self.data, headers=h)
        self.assertEqual(r.status_code, 201)
        with self.app.app_context():
            khoa = LienKetDonVangLai.tao(r.json["ma_tra_cuu"])
        self.assertEqual(self.web.get(f"/api/don-vang-lai/{khoa}").status_code, 404)
