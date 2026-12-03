from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app import create_app
from app.core.paths import DuongDan


class TestGiaoDienReact(unittest.TestCase):
    def test_tuyen_react_va_api_cung_may_chu(self):
        with TemporaryDirectory() as tmp:
            goc = Path(tmp)
            dist = goc / "dist"
            dist.mkdir()
            (dist / "index.html").write_text('<div id="root"></div>', encoding="utf-8")
            with patch.object(DuongDan, "REACT_DIST", dist):
                app = create_app({"NHA_SACH_DB": goc / "test.db"})
                with app.test_client() as web:
                    for url in ("/", "/sach/1", "/dang-ky", "/gio-hang", "/dat-hang",
                                "/don-vang-lai/demo", "/quan-ly/sach/1/sua", "/quan-ly/don/1/hoa-don"):
                        with self.subTest(url=url), web.get(url) as r:
                            self.assertEqual(r.status_code, 200)
                            self.assertIn(b'id="root"', r.data)
                    self.assertEqual(web.get("/api/danh-muc").json, [])
                    self.assertEqual(web.get("/api/khong-co").status_code, 404)
                    self.assertEqual(web.get("/assets/khong-co.js").status_code, 404)
                    self.assertEqual(web.post("/gio/them").status_code, 405)
