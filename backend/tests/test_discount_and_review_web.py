from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


from config import CauHinh
from app import create_app
from app.repositories import KhoMaGiamGia


class TestApMaVaReviewWeb(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.app = create_app({"TESTING": True, "NHA_SACH_DB": self.path / "db",
                               "NAP_DU_LIEU_MAU": True})
        self.c = self.app.test_client()
        self.shop = self.app.extensions["nha_sach_cua_hang"]


    def test_sales_detail_and_ranking_agree(self):
        luc = self.shop.dong_ho.bay_gio().isoformat()
        with self.shop.csdl.giao_dich() as conn:
            conn.execute("UPDATE don_hang SET ghi_chu='', cap_nhat_luc=? WHERE ma=1", (luc,))
            conn.execute("DELETE FROM thao_tac_dat_hang WHERE ma_don=1")
            ma, qty = conn.execute("SELECT ma_sach,so_luong FROM muc_don WHERE ma_don=1").fetchone()
        self.assertEqual(self.shop.tim_sach(sap_xep="ban_chay")["ket_qua"].muc[0].so_ban_that, qty)
        self.assertEqual(self.shop.chi_tiet_sach(ma)["sach"].so_ban_that, qty)

    def test_danh_sach_ma_chi_mot_select(self):
        sql = []
        with self.shop.csdl.doc() as conn:
            conn.set_trace_callback(sql.append)
            self.assertGreater(len(KhoMaGiamGia(conn).danh_sach()), 1)
        self.assertEqual(len(sql), 1)

    def test_khoa_bi_mat_dong_thoi_khong_can_hard_link(self):
        path = self.path / "instance" / "key"
        with patch("os.link", side_effect=PermissionError), ThreadPoolExecutor(max_workers=8) as pool:
            keys = list(pool.map(CauHinh.khoa_bi_mat, [path] * 16))
        self.assertEqual(set(keys), {path.read_text(encoding="ascii")})
        self.assertGreaterEqual(len(keys[0]), 48)

    def test_du_lieu_mau_va_hero_demo(self):
        with self.shop.csdl.doc() as conn:
            # Không nạp sẵn bài review; quản lý tự viết và duyệt.
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM bai_review").fetchone()[0], 0)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM sach WHERE trim(mo_ta)=''").fetchone()[0], 0)
            self.assertIsNotNone(conn.execute("SELECT 1 FROM sach WHERE tac_gia='Hans Christian Andersen'").fetchone())
        home = self.shop.trang_chu()
        self.assertTrue(home["noi_bat"].anh_bia)
        self.assertNotEqual(home["noi_bat"].duong_dan_danh_muc, "trinh-tham-kinh-di")
        self.assertEqual(home["goc_review"], [])

    def test_csdl_cu_di_chuyen_va_giu_bai_da_chinh(self):
        bai = self.app.extensions["nha_sach_quan_ly"].tao_nhap_review(31, "Review", "Ban da bien tap", "Nhà sách")
        with self.shop.csdl.giao_dich() as conn:
            conn.execute("UPDATE sach SET mo_ta='' WHERE tieu_de='Chất Michelle'")
            conn.execute("PRAGMA user_version = 5")
        for _ in range(2):
            self.shop.csdl.tao_bang()
        with self.shop.csdl.doc() as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 8)
            # Di chuyển lược đồ không nạp lại review mẫu và giữ nguyên bài đã có.
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM bai_review").fetchone()[0], 1)
            self.assertEqual(conn.execute("SELECT noi_dung FROM bai_review WHERE ma_sach=31").fetchone()[0],
                             bai.noi_dung)
            self.assertTrue(conn.execute("SELECT mo_ta FROM sach WHERE tieu_de='Chất Michelle'").fetchone()[0])
