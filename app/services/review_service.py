"""Bài review của nhà sách: nháp, sửa, duyệt."""

from ..repositories import KhoReview, KhoSach
from ..core.errors import KhongTimThay, LoiNghiepVu, LoiTruong
from ..models import TrangThaiReview
from .base import DichVu


class DichVuReview(DichVu):
    @staticmethod
    def _du_lieu(tieu_de, noi_dung, tac_gia_review):
        gia_tri = tuple(chu.strip() for chu in (tieu_de, noi_dung, tac_gia_review))
        loi = {}
        quy_tac = (
            ("tieu_de", "Tiêu đề", 200),
            ("noi_dung", "Nội dung", 20000),
            ("tac_gia_review", "Tên tác giả bài review", 120),
        )
        for (truong, ten, toi_da), chu in zip(quy_tac, gia_tri):
            if not chu:
                loi[truong] = f"{ten} không được để trống."
            elif len(chu) > toi_da:
                loi[truong] = f"{ten} tối đa {toi_da} ký tự."
        if loi:
            raise LoiTruong(**loi)
        return gia_tri

    def sach_chua_co_review(self):
        with self.csdl.doc() as conn:
            return KhoReview(conn).sach_chua_co_review()

    def tao_nhap_review(self, ma_sach, tieu_de, noi_dung, tac_gia_review):
        du_lieu = self._du_lieu(tieu_de, noi_dung, tac_gia_review)
        with self.csdl.giao_dich() as conn:
            if KhoSach(conn).lay(ma_sach) is None:
                raise KhongTimThay("Không tìm thấy sách.")
            bai = KhoReview(conn).tao_nhap(ma_sach, *du_lieu, self.dong_ho.bay_gio())
            if bai is None:
                raise LoiNghiepVu("Sách này đã có bài review. Hãy sửa bài đã có.")
            return bai

    def nhap_review(self, danh_sach):
        ket_qua = []
        luc = self.dong_ho.bay_gio()
        with self.csdl.giao_dich() as conn:
            kho_sach, kho_review = KhoSach(conn), KhoReview(conn)
            for item in danh_sach:
                du_lieu = self._du_lieu(item["tieu_de"], item["noi_dung"], item["tac_gia_review"])
                ma = item.get("ma_sach")
                if ma is None:
                    cac_ma = kho_sach.ma_theo_tieu_de(item.get("tieu_de_sach", ""))
                    if len(cac_ma) != 1:
                        raise LoiNghiepVu("Tên sách không khớp duy nhất. Hãy dùng mã sách.")
                    ma = cac_ma[0]
                elif kho_sach.lay(ma) is None:
                    raise KhongTimThay("Không tìm thấy sách.")
                bai = kho_review.tao_nhap(ma, *du_lieu, luc)
                if bai is None:
                    raise LoiNghiepVu(f"Sách mã {ma} đã có review; không ghi đè.")
                ket_qua.append(bai)
        return ket_qua

    def xem_review(self, ma):
        with self.csdl.doc() as conn:
            bai = KhoReview(conn).lay(ma)
        if bai is None:
            raise KhongTimThay("Không tìm thấy bài review.")
        return bai

    def danh_sach_review(self, trang_thai=""):
        try:
            loc = TrangThaiReview(trang_thai) if trang_thai else None
        except ValueError as exc:
            raise LoiNghiepVu("Trạng thái review không hợp lệ.") from exc
        with self.csdl.doc() as conn:
            return KhoReview(conn).danh_sach(loc)

    def sua_review(self, ma, tieu_de, noi_dung, tac_gia_review):
        du_lieu = self._du_lieu(tieu_de, noi_dung, tac_gia_review)
        with self.csdl.giao_dich() as conn:
            bai = KhoReview(conn).sua(ma, *du_lieu)
            if bai is None:
                raise KhongTimThay("Không tìm thấy bài review.")
            return bai

    def doi_duyet_review(self, ma, duyet):
        trang_thai = TrangThaiReview.DA_DUYET if duyet else TrangThaiReview.NHAP
        luc = self.dong_ho.bay_gio() if duyet else None
        with self.csdl.giao_dich() as conn:
            kho = KhoReview(conn)
            bai = kho.lay(ma)
            if bai is None:
                raise KhongTimThay("Không tìm thấy bài review.")
            if bai.trang_thai == trang_thai:
                return bai
            return kho.doi_trang_thai(ma, trang_thai, luc)
