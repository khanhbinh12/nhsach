from types import SimpleNamespace
import unittest

from flask import url_for

from app import create_app


class TestWebTiemPhuThuoc(unittest.TestCase):
    def test_dich_vu_gia_va_endpoint_api(self):
        cua_hang = SimpleNamespace(danh_muc=lambda: [{"ten": "D? li?u t? d?ch v? gi?"}])
        app = create_app({"NHA_SACH_DB": "khong-duoc-mo.db"}, dich_vu=(cua_hang, object()))
        self.assertEqual(app.test_client().get("/api/danh-muc").json, [{"ten": "D? li?u t? d?ch v? gi?"}])
        with app.test_request_context():
            self.assertEqual(url_for("api.trang_chu_api"), "/api/trang-chu")
        self.assertFalse(any(rule.build_only for rule in app.url_map.iter_rules()))

    def test_dich_vu_dung_dong_ho_gia(self):
        from datetime import datetime
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from app.services import BoDichVu

        luc = datetime(2030, 1, 2, 3, 4)
        dong_ho = SimpleNamespace(bay_gio=lambda: luc, hom_nay=luc.date)
        with TemporaryDirectory() as tmp:
            cua_hang, quan_ly = BoDichVu.tao(Path(tmp) / "test.db", dong_ho)
            khach = cua_hang.dang_ky("An", "an@example.invalid", "0901234567", "kiem-thu", "kiem-thu", dia_chi="123 Duong Le Loi")
            self.assertEqual(khach.ngay_tao, luc)
            self.assertEqual(quan_ly.tong_quan()["doanh_thu_ngay"][-1]["ngay"], "2030-01-02")
