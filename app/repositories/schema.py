"""Lược đồ SQLite và các bước di chuyển lược đồ theo PRAGMA user_version."""
import json
import sqlite3

from ..core.paths import DuongDan


SCHEMA_DON_HANG = """CREATE TABLE IF NOT EXISTS don_hang (
    ma INTEGER PRIMARY KEY,
    ma_tra_cuu TEXT NOT NULL UNIQUE,
    ma_khach INTEGER REFERENCES khach_hang(ma),
    ho_ten TEXT NOT NULL,
    dien_thoai TEXT NOT NULL,
    dia_chi TEXT NOT NULL,
    ghi_chu TEXT NOT NULL DEFAULT '',
    phuong_thuc TEXT NOT NULL CHECK (phuong_thuc IN ('cod', 'chuyen_khoan')),
    da_thanh_toan INTEGER NOT NULL DEFAULT 0 CHECK (da_thanh_toan IN (0, 1)),
    da_hoan_tien INTEGER NOT NULL DEFAULT 0 CHECK (da_hoan_tien IN (0, 1)),
    trang_thai TEXT NOT NULL CHECK (trang_thai IN
        ('cho_thanh_toan', 'dang_giao', 'hoan_thanh', 'da_huy')),
    tam_tinh INTEGER NOT NULL CHECK (tam_tinh >= 0),
    giam_gia INTEGER NOT NULL CHECK (giam_gia BETWEEN 0 AND tam_tinh),
    phi_giao INTEGER NOT NULL CHECK (phi_giao >= 0),
    tong INTEGER NOT NULL CHECK (tong = tam_tinh - giam_gia + phi_giao),
    ma_giam_gia TEXT REFERENCES ma_giam_gia(ma),
    tao_luc TEXT NOT NULL,
    cap_nhat_luc TEXT NOT NULL,
    tu_huy_qua_han INTEGER NOT NULL DEFAULT 0 CHECK (tu_huy_qua_han IN (0, 1))
);
"""


SCHEMA = """
CREATE TABLE IF NOT EXISTS danh_muc (
    ma INTEGER PRIMARY KEY,
    ten TEXT NOT NULL,
    duong_dan TEXT NOT NULL UNIQUE,
    thu_tu INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS sach (
    ma INTEGER PRIMARY KEY AUTOINCREMENT,
    tieu_de TEXT NOT NULL,
    tac_gia TEXT NOT NULL,
    nha_xuat_ban TEXT,
    nam_xuat_ban INTEGER,
    so_trang INTEGER,
    gia INTEGER NOT NULL CHECK (gia >= 0),
    gia_bia INTEGER NOT NULL CHECK (gia_bia >= gia),
    ton_kho INTEGER NOT NULL CHECK (typeof(ton_kho) = 'integer' AND ton_kho >= 0),
    mo_ta TEXT NOT NULL DEFAULT '',
    ma_danh_muc INTEGER NOT NULL REFERENCES danh_muc(ma),
    anh_bia TEXT,
    mau_bia TEXT NOT NULL,
    dang_ban INTEGER NOT NULL DEFAULT 1 CHECK (dang_ban IN (0, 1)),
    ngay_them TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS khach_hang (
    ma INTEGER PRIMARY KEY,
    ho_ten TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    dien_thoai TEXT NOT NULL,
    dia_chi TEXT NOT NULL DEFAULT '',
    mat_khau_bam TEXT NOT NULL,
    ngay_tao TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ma_giam_gia (
    ma TEXT PRIMARY KEY,
    kieu TEXT NOT NULL CHECK (kieu IN ('phan_tram', 'tien')),
    gia_tri INTEGER NOT NULL CHECK (gia_tri >= 0),
    don_toi_thieu INTEGER NOT NULL CHECK (don_toi_thieu >= 0),
    het_han TEXT,
    so_luot_toi_da INTEGER CHECK (so_luot_toi_da >= 0),
    da_dung INTEGER NOT NULL DEFAULT 0 CHECK (da_dung >= 0),
    dang_bat INTEGER NOT NULL DEFAULT 1 CHECK (dang_bat IN (0, 1))
);
""" + SCHEMA_DON_HANG + """
CREATE TABLE IF NOT EXISTS muc_don (
    ma_don INTEGER NOT NULL REFERENCES don_hang(ma),
    ma_sach INTEGER NOT NULL REFERENCES sach(ma),
    tieu_de TEXT NOT NULL,
    don_gia INTEGER NOT NULL CHECK (don_gia >= 0),
    so_luong INTEGER NOT NULL CHECK (so_luong > 0),
    PRIMARY KEY (ma_don, ma_sach)
);
CREATE TABLE IF NOT EXISTS danh_gia (
    ma INTEGER PRIMARY KEY,
    ma_sach INTEGER NOT NULL REFERENCES sach(ma),
    ma_khach INTEGER NOT NULL REFERENCES khach_hang(ma),
    so_sao INTEGER NOT NULL CHECK (so_sao BETWEEN 1 AND 5),
    noi_dung TEXT NOT NULL,
    tao_luc TEXT NOT NULL,
    an INTEGER NOT NULL DEFAULT 0 CHECK (an IN (0, 1)),
    UNIQUE (ma_sach, ma_khach)
);
CREATE TABLE IF NOT EXISTS thao_tac_dat_hang (
    ma TEXT PRIMARY KEY,
    ma_don INTEGER NOT NULL REFERENCES don_hang(ma)
);
CREATE TABLE IF NOT EXISTS thao_tac_sua_sach (
    ma_sach INTEGER NOT NULL REFERENCES sach(ma) ON DELETE CASCADE,
    ma TEXT NOT NULL,
    PRIMARY KEY (ma_sach, ma)
);
CREATE TABLE IF NOT EXISTS du_lieu_da_nap (ma TEXT PRIMARY KEY);
CREATE INDEX IF NOT EXISTS don_theo_khach ON don_hang(ma_khach, tao_luc);
CREATE INDEX IF NOT EXISTS don_theo_trang_thai ON don_hang(trang_thai, tao_luc);
"""


class DiChuyenLuocDo:
    BUOC = (
        (1, ("CREATE INDEX IF NOT EXISTS muc_theo_sach ON muc_don(ma_sach, ma_don, so_luong)",)),
        (2, (
            """CREATE TABLE IF NOT EXISTS thao_tac_them_sach (
                ma TEXT PRIMARY KEY,
                ma_sach INTEGER NOT NULL REFERENCES sach(ma)
            )""",
            """CREATE VIEW IF NOT EXISTS danh_gia_con_hieu_luc AS
               SELECT g.* FROM danh_gia g WHERE g.an = 0 AND EXISTS (
                   SELECT 1 FROM muc_don m JOIN don_hang h ON h.ma = m.ma_don
                   WHERE m.ma_sach = g.ma_sach AND h.ma_khach = g.ma_khach
                   AND h.trang_thai <> 'da_huy'
               )""",
        )),
        (3, (
            "CREATE INDEX IF NOT EXISTS don_theo_luc ON don_hang(tao_luc, ma)",
            "CREATE INDEX IF NOT EXISTS sach_theo_danh_muc ON sach(ma_danh_muc, dang_ban)",
        )),
        (4, (
            """CREATE TABLE IF NOT EXISTS bai_review (
                ma INTEGER PRIMARY KEY, ma_sach INTEGER NOT NULL UNIQUE REFERENCES sach(ma),
                tieu_de TEXT NOT NULL, noi_dung TEXT NOT NULL, tac_gia_review TEXT NOT NULL,
                trang_thai TEXT NOT NULL CHECK (trang_thai IN ('nhap', 'da_duyet')),
                tao_luc TEXT NOT NULL, duyet_luc TEXT
            )""",
        )),
        (5, (
            "UPDATE sach SET anh_bia = '/bia-ebook/mui-vang.jpg' WHERE anh_bia = '/bia-ebook/mui-vang.png'",
        )),
        (6, ()),
        (7, (
            """CREATE TABLE IF NOT EXISTS cai_dat_tu_dong (
                ma INTEGER PRIMARY KEY CHECK (ma = 1),
                bat INTEGER NOT NULL DEFAULT 1 CHECK (bat IN (0, 1)),
                phut_chuan_bi INTEGER NOT NULL DEFAULT 2 CHECK (phut_chuan_bi BETWEEN 1 AND 10080),
                phut_giao INTEGER NOT NULL DEFAULT 5 CHECK (phut_giao BETWEEN 1 AND 10080),
                phut_huy_chuyen_khoan INTEGER NOT NULL DEFAULT 30
                    CHECK (phut_huy_chuyen_khoan BETWEEN 1 AND 10080),
                lan_chay_cuoi TEXT
            )""",
            "INSERT OR IGNORE INTO cai_dat_tu_dong(ma) VALUES (1)",
            """CREATE TABLE IF NOT EXISTS log_tu_dong (
                ma INTEGER PRIMARY KEY, ma_tra_cuu TEXT NOT NULL,
                tu TEXT NOT NULL, den TEXT NOT NULL, luc TEXT NOT NULL
            )""",
            "CREATE INDEX IF NOT EXISTS don_theo_trang_thai ON don_hang(trang_thai)",
        )),
    )

    def chay(self, csdl, luc):
        for phien_ban, cau_lenh in self.BUOC:
            with csdl.giao_dich() as conn:
                hien_tai = conn.execute("PRAGMA user_version").fetchone()[0]
                if hien_tai >= phien_ban:
                    continue
                for sql in cau_lenh:
                    conn.execute(sql)
                if phien_ban == 6:
                    self.nap_noi_dung_demo(conn)
                conn.execute(f"PRAGMA user_version = {phien_ban}")
        self._di_chuyen_don_hang(csdl, luc)

    @staticmethod
    def _di_chuyen_don_hang(csdl, luc):
        with csdl.giao_dich(kiem_khoa_ngoai=False) as conn:
            if conn.execute("PRAGMA user_version").fetchone()[0] >= 8:
                return
            chi_muc = conn.execute(
                "SELECT sql FROM sqlite_master WHERE tbl_name = 'don_hang' AND type = 'index' AND sql IS NOT NULL"
            ).fetchall()
            conn.execute(SCHEMA_DON_HANG.replace("IF NOT EXISTS don_hang", "don_hang_moi", 1))
            conn.execute(
                """INSERT INTO don_hang_moi (
                    ma, ma_tra_cuu, ma_khach, ho_ten, dien_thoai, dia_chi, ghi_chu, phuong_thuc,
                    da_thanh_toan, da_hoan_tien, trang_thai, tam_tinh, giam_gia, phi_giao, tong,
                    ma_giam_gia, tao_luc, cap_nhat_luc
                   )
                   SELECT ma, ma_tra_cuu, ma_khach, ho_ten, dien_thoai, dia_chi, ghi_chu, phuong_thuc,
                          da_thanh_toan, da_hoan_tien,
                          CASE WHEN trang_thai NOT IN ('cho_xac_nhan', 'dang_chuan_bi') THEN trang_thai
                               WHEN phuong_thuc = 'chuyen_khoan' AND da_thanh_toan = 0 THEN 'cho_thanh_toan'
                               ELSE 'dang_giao' END,
                          tam_tinh, giam_gia, phi_giao, tong, ma_giam_gia, tao_luc,
                          CASE WHEN trang_thai IN ('cho_xac_nhan', 'dang_chuan_bi') THEN ?
                               ELSE cap_nhat_luc END
                   FROM don_hang""", (luc.isoformat(),)
            )
            # Giữ nguyên tham chiếu tới don_hang từ view và các bảng con khi đổi tên.
            conn.execute("PRAGMA legacy_alter_table = ON")
            conn.execute("DROP TABLE don_hang")
            conn.execute("ALTER TABLE don_hang_moi RENAME TO don_hang")
            for row in chi_muc:
                conn.execute(row["sql"])
            cot = {row["name"] for row in conn.execute("PRAGMA table_info(cai_dat_tu_dong)")}
            if "phut_chuan_bi" in cot:
                conn.execute("ALTER TABLE cai_dat_tu_dong DROP COLUMN phut_chuan_bi")
                conn.execute("""ALTER TABLE cai_dat_tu_dong ADD COLUMN phut_khach_huy INTEGER
                                NOT NULL DEFAULT 2 CHECK (phut_khach_huy BETWEEN 1 AND 10080)""")
            if conn.execute("PRAGMA foreign_key_check").fetchone():
                raise sqlite3.IntegrityError("Khóa ngoại không hợp lệ sau khi di chuyển đơn hàng.")
            conn.execute("PRAGMA user_version = 8")

    @staticmethod
    def nap_noi_dung_demo(conn):
        if not conn.execute("SELECT 1 FROM du_lieu_da_nap WHERE ma = 'ebook_viec04'").fetchone():
            return
        thu_muc = DuongDan.DU_LIEU
        catalog = json.loads((thu_muc / "sample_books.json").read_text(encoding="utf8"))
        conn.executemany(
            """UPDATE sach SET nam_xuat_ban = COALESCE(nam_xuat_ban, :nam_xuat_ban),
                       so_trang = COALESCE(so_trang, :so_trang),
                       mo_ta = CASE WHEN trim(mo_ta) = '' OR (tieu_de = 'Mùi Vàng'
                           AND instr(mo_ta, 'Đặc vụ Mark Girland được giao nhiệm vụ tìm và thu hồi ba bộ phim') = 1)
                           THEN :mo_ta ELSE mo_ta END
               WHERE tieu_de = :tieu_de""",
            [item for item in catalog["sach"] if item.get("ebook_mau")],
        )
        conn.execute("""UPDATE sach SET tac_gia = 'Hans Christian Andersen'
                        WHERE tieu_de = 'Công Chúa Cá' AND tac_gia = 'HansChristian Andersen'""")
        reviews = json.loads((thu_muc / "sample_reviews.json").read_text(encoding="utf8"))
        conn.executemany(
            """INSERT INTO bai_review (ma_sach, tieu_de, noi_dung, tac_gia_review, trang_thai, tao_luc, duyet_luc)
               SELECT min(ma), :tieu_de, :noi_dung, :tac_gia_review, :trang_thai, min(ngay_them),
                      CASE WHEN :trang_thai = 'da_duyet' THEN min(ngay_them) END
               FROM sach WHERE tieu_de = :tieu_de_sach HAVING COUNT(*) = 1
               ON CONFLICT(ma_sach) DO UPDATE SET trang_thai = excluded.trang_thai, duyet_luc = excluded.duyet_luc
               WHERE bai_review.trang_thai = 'nhap' AND excluded.trang_thai = 'da_duyet'
                 AND bai_review.tieu_de = excluded.tieu_de AND bai_review.noi_dung = excluded.noi_dung
                 AND bai_review.tac_gia_review = excluded.tac_gia_review""",
            reviews,
        )
