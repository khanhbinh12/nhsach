from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app.services import NapDuLieuMau
from app.services import DichVuQuanLy
from app.repositories import CoSoDuLieu


SACH_MAU = Path(__file__).resolve().parents[1] / "data" / "sample_books.json"


class TestDuLieu(unittest.TestCase):
    def test_tep_mau_hop_le(self):
        du_lieu = NapDuLieuMau.doc(SACH_MAU)
        self.assertEqual(len(du_lieu["sach"]), 82)
        self.assertTrue(du_lieu["danh_gia"])

    def test_nap_mau_mot_lan(self):
        with TemporaryDirectory() as tmp:
            csdl = CoSoDuLieu(Path(tmp) / "test.db")
            csdl.tao_bang()
            self.assertTrue(NapDuLieuMau(csdl).nap(SACH_MAU))
            self.assertFalse(NapDuLieuMau(csdl).nap(SACH_MAU))
            self.assertEqual(len(DichVuQuanLy(csdl).doanh_thu()), 15)
            with csdl.doc() as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM sach").fetchone()[0], 82)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM danh_gia").fetchone()[0], 15)
