"""Truy vấn sách."""
from datetime import datetime

from ..models import Sach, Trang, TuKhoaTim
from .base import KhoCoBan


class KhoThaoTacSach(KhoCoBan):
    def ma_sach_theo_thao_tac_them(self, ma):
        row = self.conn.execute("SELECT ma_sach FROM thao_tac_them_sach WHERE ma = ?", (ma,)).fetchone()
        return row["ma_sach"] if row else None

    def ghi_nhan_them(self, ma, ma_sach):
        self.conn.execute("INSERT INTO thao_tac_them_sach VALUES (?, ?)", (ma, ma_sach))

    def ghi_nhan_sua(self, ma_sach, ma):
        return self.conn.execute(
            "INSERT OR IGNORE INTO thao_tac_sua_sach VALUES (?, ?)", (ma_sach, ma),
        ).rowcount == 1


class KhoSach(KhoCoBan):
    def tru_ton(self, ma, so_luong):
        if so_luong < 1:
            raise ValueError("Số lượng phải từ 1 trở lên.")
        return self.conn.execute(
            """UPDATE sach SET ton_kho = ton_kho - ?
               WHERE ma = ? AND dang_ban = 1 AND ton_kho >= ?""",
            (so_luong, ma, so_luong),
        ).rowcount == 1

    def doi_ton(self, ma, chenh_lech):
        return self.conn.execute(
            """UPDATE sach SET ton_kho = ton_kho + ?
               WHERE ma = ? AND ton_kho + ? >= 0""",
            (chenh_lech, ma, chenh_lech),
        ).rowcount == 1


    def tim(self, *, q="", danh_muc="", gia_tu=None, gia_den=None,
            sap_xep=None, trang=1, moi_trang=12, dang_ban=True, loai_tru=None, loc="",
            tac_gia="", giam_gia=False, con_hang=False, co_review=False, chi_goi_y=False,
            ky_doanh_so=None):
        where = [
            "(? = 0 OR s.dang_ban = 1)",
            "(? = '' OR d.duong_dan = ?)",
            "(? IS NULL OR s.gia >= ?)",
            "(? IS NULL OR s.gia <= ?)",
            "(? IS NULL OR s.ma <> ?)",
            "(? <> 'sap_het' OR (s.dang_ban = 1 AND s.ton_kho <= 5))",
            "(? <> 'ngung_ban' OR s.dang_ban = 0)",
            "(? = '' OR khoa_tim(trim(s.tac_gia)) = ?)",
            "(? = 0 OR s.gia < s.gia_bia)",
            "(? = 0 OR s.ton_kho > 0)",
            "(? = 0 OR " + self._CO_REVIEW + ")",
            """(? = '' OR instr(khoa_tim(s.tieu_de), ?) > 0
                       OR instr(khoa_tim(s.tac_gia), ?) > 0
                       OR instr(khoa_tim(COALESCE(s.nha_xuat_ban, '')), ?) > 0)""",
        ]
        q = TuKhoaTim.chuan_hoa(q.strip())
        tac_gia = TuKhoaTim.chuan_hoa(tac_gia.strip())
        tham_so = (
            dang_ban, danh_muc, danh_muc, gia_tu, gia_tu, gia_den, gia_den,
            loai_tru, loai_tru, loc, loc, tac_gia, tac_gia, giam_gia, con_hang, co_review, q, q, q, q,
        )
        cte, cot, nguon = "", self._cot_sach, self._nguon_sach
        if ky_doanh_so is not None:
            cte = self._CTE_DOANH_SO + " "
            cot += ", COALESCE(ds.so_ban, 0) AS so_ban_that "
            nguon += "LEFT JOIN doanh_so ds ON ds.ma_sach = s.ma "
            if sap_xep == "ban_chay":
                where.append("s.ton_kho > 0 AND ds.so_ban > 0")
            tham_so = (*ky_doanh_so, *tham_so)
        nguon += "WHERE " + " AND ".join(where)
        tong = 0 if chi_goi_y else self.conn.execute(
            cte + "SELECT COUNT(*) " + nguon, tham_so,
        ).fetchone()[0]
        so_trang = max(1, (tong + moi_trang - 1) // moi_trang)
        trang = min(max(1, trang), so_trang)
        sep, tham_so_xep = self._thu_tu_tim(sap_xep, q, ky_doanh_so)
        tham_so += tham_so_xep
        rows = self.conn.execute(
            cte + cot + nguon + f" ORDER BY {sep} LIMIT ? OFFSET ?",
            (*tham_so, moi_trang, (trang - 1) * moi_trang),
        )
        muc = [self._sach(row) for row in rows]
        return Trang(muc, trang, so_trang, len(muc) if chi_goi_y else tong)

    _nguon_sach = "FROM sach s JOIN danh_muc d ON d.ma = s.ma_danh_muc "
    def _thu_tu_tim(self, sap_xep, q, ky_doanh_so):
        sep = {
            "ban_chay": ("so_ban_that DESC, s.ngay_them DESC, s.ma DESC"
                         if ky_doanh_so is not None else "da_ban DESC, s.ma DESC"),
            "gia_tang": "s.gia, s.ma",
            "gia_giam": "s.gia DESC, s.ma",
            "ten": "khoa_tim(s.tieu_de), s.ma",
            "danh_gia": "diem_tb DESC, so_danh_gia DESC, s.ma DESC",
            "giam_sau": self._TY_LE_GIAM + " DESC, s.ma DESC",
            "moi": "s.ngay_them DESC, s.ma DESC",
        }.get(sap_xep, "s.ngay_them DESC, s.ma DESC")
        if q and sap_xep in (None, "", "lien_quan"):
            sep = """CASE WHEN khoa_tim(s.tieu_de) = ? THEN 0
                          WHEN instr(khoa_tim(s.tieu_de), ?) = 1 THEN 1
                          WHEN instr(khoa_tim(s.tieu_de), ?) > 0 THEN 2
                          WHEN instr(khoa_tim(s.tac_gia), ?) > 0 THEN 3
                          ELSE 4 END, """ + sep
            return sep, (q, q, q, q)
        return sep, ()

    _CTE_DOANH_SO = """WITH doanh_so AS (
        SELECT m.ma_sach, SUM(m.so_luong) AS so_ban
        FROM don_hang h JOIN muc_don m ON m.ma_don = h.ma
        WHERE h.trang_thai = 'hoan_thanh' AND NOT h.da_hoan_tien
          AND h.ghi_chu <> 'Đơn mẫu' AND h.cap_nhat_luc BETWEEN ? AND ?
          AND NOT EXISTS (SELECT 1 FROM thao_tac_dat_hang t
                          WHERE t.ma_don = h.ma AND t.ma LIKE 'du-lieu-mau-%')
        GROUP BY m.ma_sach
    )"""
    _CO_REVIEW = "EXISTS (SELECT 1 FROM bai_review r WHERE r.ma_sach = s.ma AND r.trang_thai = 'da_duyet')"
    _TY_LE_GIAM = "CASE WHEN s.gia_bia > s.gia THEN 1.0 - 1.0 * s.gia / s.gia_bia ELSE 0 END"
    _cot_sach = """SELECT s.*, d.duong_dan AS duong_dan_danh_muc,
        COALESCE((SELECT SUM(m.so_luong) FROM muc_don m JOIN don_hang h ON h.ma = m.ma_don
                  WHERE m.ma_sach = s.ma AND h.trang_thai = 'hoan_thanh'), 0) AS da_ban,
        COALESCE((SELECT AVG(g.so_sao) FROM danh_gia_con_hieu_luc g
                  WHERE g.ma_sach = s.ma), 0) AS diem_tb,
        (SELECT COUNT(*) FROM danh_gia_con_hieu_luc g WHERE g.ma_sach = s.ma) AS so_danh_gia,
        """ + _CO_REVIEW + " AS co_review "

    def luu(self, du_lieu, ma=None):
        if ma is None:
            return self.conn.execute(
                """INSERT INTO sach (tieu_de, tac_gia, nha_xuat_ban, nam_xuat_ban, so_trang,
                   gia, gia_bia, ton_kho, mo_ta, ma_danh_muc, anh_bia, mau_bia, dang_ban, ngay_them)
                   VALUES (:tieu_de, :tac_gia, :nha_xuat_ban, :nam_xuat_ban, :so_trang, :gia,
                   :gia_bia, :ton_kho, :mo_ta, :ma_danh_muc, :anh_bia, :mau_bia, :dang_ban, :ngay_them)""",
                du_lieu,
            ).lastrowid
        self.conn.execute(
            """UPDATE sach SET tieu_de=:tieu_de, tac_gia=:tac_gia, nha_xuat_ban=:nha_xuat_ban,
               nam_xuat_ban=:nam_xuat_ban, so_trang=:so_trang, gia=:gia, gia_bia=:gia_bia, mo_ta=:mo_ta,
               ma_danh_muc=:ma_danh_muc, anh_bia=:anh_bia, mau_bia=:mau_bia, dang_ban=:dang_ban
               WHERE ma=:ma""",
            dict(du_lieu, ma=ma),
        )
        return ma

    def ma_theo_tieu_de(self, tieu_de):
        rows = self.conn.execute("SELECT ma FROM sach WHERE tieu_de = ? ORDER BY ma LIMIT 2", (tieu_de,))
        return [row["ma"] for row in rows]

    def doi_trang_thai_ban(self, ma, dang_ban):
        return self.conn.execute(
            "UPDATE sach SET dang_ban = ? WHERE ma = ?", (dang_ban, ma),
        ).rowcount == 1

    def sap_het(self):
        rows = self.conn.execute(
            self._cot_sach + self._nguon_sach + """WHERE s.dang_ban = 1 AND s.ton_kho <= 5
                ORDER BY s.ton_kho, s.ma"""
        )
        return [self._sach(row) for row in rows]

    def noi_bat(self):
        row = self.conn.execute(
            self._cot_sach + self._nguon_sach + """WHERE s.dang_ban = 1 AND s.ton_kho > 0
                ORDER BY (s.gia < s.gia_bia) DESC, da_ban DESC, s.ma DESC LIMIT 1"""
        ).fetchone()
        return self._sach(row)

    def lay(self, ma, ky_doanh_so=None):
        if ky_doanh_so is None:
            sql = self._cot_sach + self._nguon_sach + "WHERE s.ma = ?"
            tham_so = (ma,)
        else:
            sql = (self._CTE_DOANH_SO + " " + self._cot_sach + ", COALESCE(ds.so_ban, 0) AS so_ban_that "
                   + self._nguon_sach + "LEFT JOIN doanh_so ds ON ds.ma_sach = s.ma WHERE s.ma = ?")
            tham_so = (*ky_doanh_so, ma)
        return self._sach(self.conn.execute(sql, tham_so).fetchone())

    @staticmethod
    def _sach(row):
        if row is None:
            return None
        du_lieu = dict(row)
        du_lieu["ngay_them"] = datetime.fromisoformat(du_lieu["ngay_them"])
        du_lieu["dang_ban"] = bool(du_lieu["dang_ban"])
        du_lieu["co_review"] = bool(du_lieu.get("co_review"))
        return Sach(**du_lieu)


class KhoKhamPha(KhoSach):
    def theo_ma(self, cac_ma, *, dang_ban=True):
        dieu_kien = "s.dang_ban = 1 AND " if dang_ban else ""
        rows = self._theo_cac_ma(
            cac_ma, self._cot_sach + self._nguon_sach + "WHERE " + dieu_kien + "s.ma",
        )
        sach = {row["ma"]: self._sach(row) for row in rows}
        return [sach[ma] for ma in cac_ma if ma in sach]

    def cung_tac_gia_va_the_loai(self, sach):
        rows = self.conn.execute(
            """WITH ung_vien AS (""" + self._cot_sach
            + """, (khoa_tim(trim(s.tac_gia)) = khoa_tim(trim(?)) AND trim(?) <> '') AS cung_tac_gia """
            + self._nguon_sach + """WHERE s.dang_ban = 1 AND s.ma <> ?
                AND (s.ma_danh_muc = ? OR khoa_tim(trim(s.tac_gia)) = khoa_tim(trim(?)))),
            thu_tu AS (
                SELECT *, ROW_NUMBER() OVER (
                    PARTITION BY cung_tac_gia ORDER BY (ton_kho > 0) DESC, ngay_them DESC, ma DESC
                ) AS vi_tri
                FROM ung_vien
            )
            SELECT * FROM thu_tu
            WHERE (cung_tac_gia AND (vi_tri <= 6 OR ma_danh_muc = ?))
               OR (NOT cung_tac_gia AND ma_danh_muc = ? AND vi_tri <= 4)
            ORDER BY cung_tac_gia DESC, vi_tri""",
            (sach.tac_gia, sach.tac_gia, sach.ma, sach.ma_danh_muc, sach.tac_gia,
             sach.ma_danh_muc, sach.ma_danh_muc),
        )
        tac_gia, the_loai = [], []
        for row in rows:
            data = dict(row)
            cung = data.pop("cung_tac_gia")
            data.pop("vi_tri")
            muc = self._sach(data)
            if cung and len(tac_gia) < 6:
                tac_gia.append(muc)
            elif muc.ma_danh_muc == sach.ma_danh_muc:
                the_loai.append(muc)
        the_loai.sort(key=lambda muc: (muc.ton_kho > 0, muc.ngay_them, muc.ma), reverse=True)
        return tac_gia, the_loai[:4]

    def ung_vien_trang_chu(self, tu_luc, den_luc):
        rows = self.conn.execute(
            self._CTE_DOANH_SO + ", ung_vien AS (" + self._cot_sach + """,
                COALESCE(ds.so_ban, 0) AS so_ban_that, r.noi_dung AS noi_dung_review,
                r.duyet_luc AS luc_duyet, """ + self._TY_LE_GIAM + " AS ty_le_giam, "
            + """ROW_NUMBER() OVER (
                    PARTITION BY s.ngay_them, s.ma_danh_muc ORDER BY s.ma DESC
                ) AS luot_the_loai """
            + self._nguon_sach + """
                LEFT JOIN doanh_so ds ON ds.ma_sach = s.ma
                LEFT JOIN bai_review r ON r.ma_sach = s.ma AND r.trang_thai = 'da_duyet'
                WHERE s.dang_ban = 1 AND s.ton_kho > 0
            ), hang AS (
                SELECT *,
                    ROW_NUMBER() OVER (ORDER BY ngay_them DESC, luot_the_loai, ma DESC) AS hang_moi,
                    ROW_NUMBER() OVER (ORDER BY so_ban_that DESC, ngay_them DESC, ma DESC) AS hang_ban,
                    ROW_NUMBER() OVER (ORDER BY ty_le_giam DESC, ma DESC) AS hang_giam,
                    ROW_NUMBER() OVER (ORDER BY luc_duyet DESC, ma DESC) AS hang_review,
                    ROW_NUMBER() OVER (
                        ORDER BY (duong_dan_danh_muc <> 'trinh-tham-kinh-di') DESC,
                                 co_review DESC, (anh_bia IS NOT NULL) DESC, so_ban_that DESC, ngay_them DESC, ma DESC
                    ) AS hang_noi_bat
                FROM ung_vien
            ) SELECT * FROM hang
              WHERE min(hang_moi, hang_ban, hang_giam, hang_review, hang_noi_bat) <= 44""",
            (tu_luc, den_luc),
        )
        ket_qua = []
        for row in rows:
            data = dict(row)
            hang = {ten: data.pop(ten) for ten in (
                "hang_moi", "hang_ban", "hang_giam", "hang_review", "hang_noi_bat",
                "so_ban_that", "noi_dung_review", "ty_le_giam",
            )}
            data.pop("luc_duyet")
            data.pop("luot_the_loai")
            data["so_ban_that"] = hang["so_ban_that"]
            ket_qua.append(dict(hang, sach=self._sach(data)))
        return ket_qua
