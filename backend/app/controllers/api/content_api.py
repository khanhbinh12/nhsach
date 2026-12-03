"""REST API cho danh mục, nội dung, báo cáo và cấu hình quản lý."""
from flask import Response, current_app, jsonify, request

from ...core.errors import LoiTruong
from ...utils.csv_export import XuatCSV
from ...utils.upload import LuuAnhBia
from ..base import route
from .base import ApiController
from .serializers import ChuyenJson


class KhoSachApiController(ApiController):
    def __init__(self, quan_ly):
        self.quan_ly = quan_ly

    @route("/quan-ly/sach")
    def sach(self):
        self._quan_ly()
        d = self.quan_ly.danh_sach_sach(q=request.args.get("q", ""),
            danh_muc=request.args.get("danh_muc", ""), loc=request.args.get("loc", ""),
            trang=max(1, request.args.get("trang", 1, type=int)))
        t = d["ket_qua"]
        return jsonify(**ChuyenJson.trang(t, ChuyenJson.danh_sach_sach(t.muc)),
                       danh_muc=ChuyenJson.gia_tri(d["danh_muc"]))

    @route("/quan-ly/sach/<int:ma>")
    def chi_tiet_sach(self, ma):
        self._quan_ly()
        return jsonify(ChuyenJson.sach(self.quan_ly.lay_sach(ma)))

    @route("/quan-ly/sach", methods=["POST"])
    @route("/quan-ly/sach/<int:ma>", methods=["PUT"])
    def luu_sach(self, ma=None):
        self._quan_ly()
        anh = LuuAnhBia(current_app.config["THU_MUC_ANH"]).luu(request.files.get("anh_bia"))
        da_luu = False
        try:
            sach, da_luu = self.quan_ly.luu_sach(
                request.form, ma, f"/static/uploads/{anh.name}" if anh else None,
            )
        finally:
            if anh and not da_luu:
                anh.unlink(missing_ok=True)
        return jsonify(ChuyenJson.sach(sach)), 201 if ma is None and da_luu else 200

    @route("/quan-ly/sach/<int:ma>/ban", methods=["PATCH"])
    def doi_ban(self, ma):
        self._quan_ly()
        dang_ban = self._du_lieu().get("dang_ban")
        if not isinstance(dang_ban, bool):
            raise LoiTruong(dang_ban="Hãy chọn trạng thái bán.")
        self.quan_ly.doi_trang_thai_ban(ma, dang_ban)
        return jsonify(ok=True)

    @route("/quan-ly/danh-muc", methods=["GET", "POST"])
    @route("/quan-ly/danh-muc/<int:ma>", methods=["PUT", "DELETE"])
    def danh_muc(self, ma=None):
        self._quan_ly()
        if request.method in {"GET", "HEAD"}:
            return jsonify(ChuyenJson.gia_tri(self.quan_ly.danh_muc()))
        if request.method == "DELETE":
            self.quan_ly.xoa_danh_muc(ma)
        else:
            d = self._du_lieu()
            self.quan_ly.luu_danh_muc(self._chuoi(d, "ten"), self._chuoi(d, "duong_dan"),
                                      self._chuoi(d, "thu_tu") or "0", str(ma) if ma else None)
        return jsonify(ok=True), 201 if request.method == "POST" else 200

class NoiDungApiController(ApiController):
    def __init__(self, quan_ly):
        self.quan_ly = quan_ly

    @route("/quan-ly/ma-giam-gia", methods=["GET", "POST"])
    def ma_giam_gia(self):
        self._quan_ly()
        if request.method in {"GET", "HEAD"}:
            return jsonify(ChuyenJson.gia_tri(self.quan_ly.danh_sach_ma_giam_gia()))
        d = self._du_lieu()
        self.quan_ly.them_ma_giam_gia({k: self._chuoi(d, k) for k in (
            "ma", "kieu", "gia_tri", "het_han", "don_toi_thieu", "so_luot_toi_da",
        )})
        return jsonify(ok=True), 201

    @route("/quan-ly/ma-giam-gia/<ma>", methods=["PATCH"])
    def bat_tat_ma(self, ma):
        self._quan_ly()
        self.quan_ly.bat_tat_ma(ma)
        return jsonify(ok=True)

    @route("/quan-ly/danh-gia")
    def danh_gia(self):
        self._quan_ly()
        return jsonify(ChuyenJson.gia_tri(self.quan_ly.danh_sach_danh_gia()))

    @route("/quan-ly/danh-gia/<int:ma>", methods=["PATCH"])
    def an_danh_gia(self, ma):
        self._quan_ly()
        self.quan_ly.doi_an_danh_gia(ma)
        return jsonify(ok=True)

    @route("/quan-ly/review", methods=["GET", "POST"])
    def review(self):
        self._quan_ly()
        if request.method in {"GET", "HEAD"}:
            return jsonify(bai_review=ChuyenJson.gia_tri(self.quan_ly.danh_sach_review(
                request.args.get("trang_thai", ""))),
                sach_chua_co_review=ChuyenJson.gia_tri(self.quan_ly.sach_chua_co_review()))
        d = self._du_lieu()
        ma_sach = d.get("ma_sach")
        if type(ma_sach) is not int or not 0 < ma_sach < 2**63:
            raise LoiTruong(ma_sach="Hãy chọn sách.")
        bai = self.quan_ly.tao_nhap_review(ma_sach=ma_sach, **self._noi_dung_review(d))
        return jsonify(ChuyenJson.gia_tri(bai)), 201

    def _noi_dung_review(self, d):
        return {k: self._chuoi(d, k) for k in ("tieu_de", "noi_dung", "tac_gia_review")}

    @route("/quan-ly/review/<int:ma>", methods=["GET", "PUT", "PATCH"])
    def sua_review(self, ma):
        self._quan_ly()
        if request.method == "PUT":
            self.quan_ly.sua_review(ma, **self._noi_dung_review(self._du_lieu()))
        elif request.method == "PATCH":
            duyet = self._du_lieu().get("duyet")
            if not isinstance(duyet, bool):
                raise LoiTruong(duyet="Hãy chọn trạng thái duyệt.")
            self.quan_ly.doi_duyet_review(ma, duyet)
        return jsonify(ChuyenJson.gia_tri(self.quan_ly.xem_review(ma)))

class BaoCaoApiController(ApiController):
    def __init__(self, quan_ly):
        self.quan_ly = quan_ly

    @route("/quan-ly/tong-quan")
    def tong_quan(self):
        self._quan_ly()
        return jsonify(ChuyenJson.gia_tri(self.quan_ly.tong_quan()))

    @route("/quan-ly/khach-hang")
    def khach_hang(self):
        self._quan_ly()
        return jsonify(ChuyenJson.gia_tri(self.quan_ly.danh_sach_khach()))

    @route("/quan-ly/tu-dong", methods=["GET", "PUT"])
    def tu_dong(self):
        self._quan_ly()
        so_don = None
        if request.method == "PUT":
            d = self._du_lieu()
            nhap = {k: self._chuoi(d, k) for k in self.quan_ly.trang_tu_dong()["cai_dat"]}
            nhap["bat"] = d.get("bat") is True
            so_don = self.quan_ly.luu_cai_dat_tu_dong(nhap)
        return jsonify(ChuyenJson.gia_tri(self.quan_ly.trang_tu_dong()) | {"so_don_den_han": so_don})

    @staticmethod
    def _csv(ten, cot, dong):
        return Response(XuatCSV.tao(cot, dong), mimetype="text/csv",
                        headers={"Content-Disposition": f"attachment; filename={ten}"})

    @route("/quan-ly/xuat/don.csv")
    def xuat_don(self):
        self._quan_ly()
        return self._csv("don.csv", XuatCSV.COT_DON, (XuatCSV.dong_don(d) for d in self.quan_ly.xuat_don()))

    @route("/quan-ly/xuat/doanh-thu.csv")
    def xuat_doanh_thu(self):
        self._quan_ly()
        ngay = self.quan_ly.doanh_thu()
        thang = self.quan_ly.gop_doanh_thu_thang(ngay)
        return self._csv("doanh-thu.csv", ("Ngày", "Doanh thu"),
                         [*ngay.items(), (), ("Tháng", "Doanh thu"), *thang.items()])
