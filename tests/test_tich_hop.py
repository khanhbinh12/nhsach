import os
from pathlib import Path
import unittest

from tests.hop_dong import KHACH, QUAN_LY
from tests.test_hop_dong import kiem_hop_dong


class TestTichHop(unittest.TestCase):
    def test_template_that(self):
        thu_muc = Path(os.environ.get(
            "NHA_SACH_TEMPLATE_TEST", Path(__file__).resolve().parents[1] / "templates",
        ))
        thieu = {ca.tep for ca in (*KHACH, *QUAN_LY) if not (thu_muc / ca.tep).is_file()}
        if thieu and os.environ.get("NHA_SACH_TICH_HOP") != "1" and "NHA_SACH_TEMPLATE_TEST" not in os.environ:
            self.skipTest("Chưa có templates của agy trong worktree này.")
        self.assertFalse(thieu, f"Thiếu templates tích hợp: {sorted(thieu)}")
        self.assertTrue(thu_muc.is_dir(), f"Thiếu templates tích hợp: {thu_muc}")
        kiem_hop_dong(self, thu_muc)
