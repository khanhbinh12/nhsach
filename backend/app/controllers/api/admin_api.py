"""API quản lý đơn hàng (cần JWT vai trò quan_ly)."""
from flask import current_app, jsonify, request

from ..base import route
from .base import ApiController
from .serializers import ChuyenJson


class QuanLyApiController(ApiController):
    def __init__(self, quan_ly):
        self.quan_ly = quan_ly

    def _don(self, ma):
        don = self.quan_ly.lay_don(ma)
        return ChuyenJson.don(don, buoc_tiep=[b.value for b in don.buoc_hop_le()],
                              cua_hang=current_app.config["CUA_HANG"])

    @route("/quan-ly/don")
    def don_quan_ly_api(self):
        self._quan_ly()
        d = self.quan_ly.danh_sach_don(
            request.args.get("trang_thai") or None, max(request.args.get("trang", 1, type=int), 1),
            q=request.args.get("q", "").strip(),
        )
        ket_qua = d["ket_qua"]
        return jsonify(ChuyenJson.trang(ket_qua, [ChuyenJson.don(x) for x in ket_qua.muc]))

    @route("/quan-ly/don/<int:ma>")
    def chi_tiet_don_quan_ly_api(self, ma):
        self._quan_ly()
        return jsonify(self._don(ma))

    @route("/quan-ly/don/<int:ma>/trang-thai", methods=["POST"])
    def doi_trang_thai_api(self, ma):
        self._quan_ly()
        du_lieu = self._du_lieu()
        self.quan_ly.doi_trang_thai(ma, self._chuoi(du_lieu, "trang_thai"),
                                    da_hoan_tien=du_lieu.get("da_hoan_tien") is True)
        return jsonify(self._don(ma))

    @route("/quan-ly/don/<int:ma>/da-thanh-toan", methods=["POST"])
    def xac_nhan_thanh_toan_api(self, ma):
        self._quan_ly()
        self.quan_ly.xac_nhan_thanh_toan(ma)
        self.quan_ly.chay(gioi_han=True)
        return jsonify(self._don(ma))
