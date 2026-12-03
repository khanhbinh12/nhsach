"""API sách: trang chủ, danh mục, tìm kiếm, chi tiết và đánh giá."""
from flask import g, jsonify, request

from ..base import route
from .base import ApiController
from .serializers import ChuyenJson


class SachApiController(ApiController):
    def __init__(self, cua_hang):
        self.cua_hang = cua_hang

    @staticmethod
    def _vua_xem():
        # Client gửi danh sách mã sách vừa xem: ?vua_xem=3,8,1
        return [int(x) for x in request.args.get("vua_xem", "").split(",") if x.isdigit()][:8]

    @route("/trang-chu")
    def trang_chu_api(self):
        d = self.cua_hang.trang_chu(self._vua_xem())
        ds = ChuyenJson.danh_sach_sach
        return jsonify(
            noi_bat=ChuyenJson.sach(d["noi_bat"]) if d["noi_bat"] else None,
            ten_khoi=d["ten_khoi"], ban_chay=ds(d["ban_chay"]), sach_moi=ds(d["sach_moi"]),
            uu_dai=ds(d["uu_dai"]), tieu_diem=ds(d["tieu_diem"]), vua_xem=ds(d["vua_xem"]),
            goc_review=[dict(sach=ChuyenJson.sach(m["sach"]), trich=m["trich"]) for m in d["goc_review"]],
            danh_muc=[dict(ChuyenJson.gia_tri(m["danh_muc"]), so_sach=m["so_sach"]) for m in d["danh_muc"]],
        )

    @route("/danh-muc")
    def danh_muc_api(self):
        return jsonify(ChuyenJson.gia_tri(self.cua_hang.danh_muc()))

    @route("/goi-y")
    def goi_y_api(self):
        q = request.args.get("q", "").strip()
        return jsonify(ChuyenJson.danh_sach_sach(self.cua_hang.goi_y_sach(q)) if len(q) >= 2 else [])

    @route("/sach")
    def danh_sach_sach_api(self):
        a = request.args
        bo_loc = dict(
            q=a.get("q", "").strip(), danh_muc=a.get("danh_muc", "").strip(),
            gia_tu=a.get("gia_tu", type=int), gia_den=a.get("gia_den", type=int),
            sap_xep=a.get("sap_xep") or None, tac_gia=a.get("tac_gia", "").strip(),
            giam_gia=a.get("giam_gia") == "1", con_hang=a.get("con_hang") == "1",
            co_review=a.get("co_review") == "1", trang=max(a.get("trang", 1, type=int), 1),
        )
        d = self.cua_hang.tim_sach(**bo_loc)
        ket_qua = d["ket_qua"]
        return jsonify(
            **ChuyenJson.trang(ket_qua, ChuyenJson.danh_sach_sach(ket_qua.muc)),
            danh_muc=[dict(ChuyenJson.gia_tri(m.danh_muc), so_sach=m.so_sach_dang_ban) for m in d["danh_muc_kem_dem"]],
        )

    @route("/sach/<int:ma>")
    def chi_tiet_sach_api(self, ma):
        d = self.cua_hang.chi_tiet_sach(ma, self._vua_xem())
        co_the, cua_toi = self.cua_hang.thong_tin_danh_gia(ma, g.khach.ma if g.khach else None)
        ds = ChuyenJson.danh_sach_sach
        return jsonify(
            sach=ChuyenJson.sach(d["sach"]), danh_muc=ChuyenJson.gia_tri(d["danh_muc_sach"]),
            danh_gia=ChuyenJson.gia_tri(d["danh_gia"]), bai_review=ChuyenJson.gia_tri(d["bai_review"]),
            cung_tac_gia=ds(d["cung_tac_gia"]), lien_quan=ds(d["lien_quan"]),
            vua_xem=ds(d["vua_xem"]),
            co_the_danh_gia=co_the, danh_gia_cua_toi=ChuyenJson.gia_tri(cua_toi),
        )

    @route("/sach/<int:ma>/danh-gia", methods=["POST"])
    def danh_gia_sach_api(self, ma):
        khach = self._khach()
        du_lieu = self._du_lieu()
        so_sao = du_lieu.get("so_sao")
        self.cua_hang.luu_danh_gia(
            ma, khach.ma, so_sao if isinstance(so_sao, int) else None, self._chuoi(du_lieu, "noi_dung"),
        )
        return jsonify(ok=True), 201
