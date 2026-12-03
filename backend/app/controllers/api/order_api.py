"""API giỏ hàng và đơn hàng của khách. Giỏ lưu ở client, gửi lên dạng [{ma, so_luong}]."""
from flask import abort, current_app, jsonify, request
from itsdangerous import BadData

from ...core.errors import KhongTimThay, LoiNghiepVu
from ...core.guest_order import LienKetDonVangLai
from ...utils.qr import MaQRThanhToan
from ..base import route
from .base import ApiController
from .serializers import ChuyenJson


class DonHangApiController(ApiController):
    TRUONG_GIAO = ("ho_ten", "dien_thoai", "dia_chi", "phuong_thuc", "ghi_chu")

    def __init__(self, cua_hang, quan_ly):
        self.cua_hang = cua_hang
        self.quan_ly = quan_ly

    @staticmethod
    def _doc_gio(du_lieu):
        gio = {}
        muc = du_lieu.get("gio", [])
        if not isinstance(muc, list) or len(muc) > 100:
            raise LoiNghiepVu("Giỏ hàng không hợp lệ.")
        for m in muc:
            ma, so_luong = (m.get("ma"), m.get("so_luong")) if isinstance(m, dict) else (None, None)
            # type() thay cho isinstance để loại true/false (bool là lớp con của int).
            if type(ma) is not int or type(so_luong) is not int or not 1 <= so_luong <= 999:
                raise LoiNghiepVu("Giỏ hàng không hợp lệ.")
            gio[ma] = gio.get(ma, 0) + so_luong
        return gio

    def _ma_giam_gia(self, du_lieu):
        return self._chuoi(du_lieu, "ma_giam_gia").strip().upper() or None

    def _don_cua_toi(self, ma_tra_cuu):
        khach = self._khach()
        try:
            don = self.cua_hang.lay_don(ma_tra_cuu)
        except KhongTimThay:
            don = None
        if don is None or don.ma_khach != khach.ma:
            abort(404, "Không tìm thấy đơn hàng.")
        return don

    def _chi_tiet(self, don):
        qr_svg, ngan_hang = MaQRThanhToan(current_app.config["NGAN_HANG"]).cho_don(don)
        return ChuyenJson.don(don, **self.quan_ly.quyen_huy_cua_khach(don), qr_svg=qr_svg,
                              ngan_hang=ngan_hang or None)

    @route("/gio/tinh", methods=["POST"])
    def tinh_gio_api(self):
        du_lieu = self._du_lieu()
        return jsonify(ChuyenJson.gio(self.cua_hang.xem_gio(self._doc_gio(du_lieu), self._ma_giam_gia(du_lieu))))

    @route("/don", methods=["POST"])
    def dat_hang_api(self):
        khach = self._khach()
        return self._dat_hang(khach.ma)

    @route("/don-vang-lai", methods=["POST"])
    def dat_hang_vang_lai_api(self):
        return self._dat_hang(None)

    def _dat_hang(self, ma_khach):
        du_lieu = self._du_lieu()
        thong_tin = {ten: self._chuoi(du_lieu, ten) for ten in self.TRUONG_GIAO}
        don = self.cua_hang.dat_hang(
            self._doc_gio(du_lieu), thong_tin, self._chuoi(du_lieu, "ma_thao_tac"),
            self._ma_giam_gia(du_lieu), ma_khach, vang_lai=ma_khach is None,
        )
        ket_qua = self._chi_tiet(don)
        if ma_khach is None:
            ket_qua["khoa_vang_lai"] = LienKetDonVangLai.tao(don.ma_tra_cuu)
        return jsonify(ket_qua), 201

    @route("/don-vang-lai/<khoa>")
    @route("/don-vang-lai/<khoa>/huy", methods=["POST"])
    def xem_don_vang_lai_api(self, khoa):
        try:
            don = self.cua_hang.lay_don(LienKetDonVangLai.doc(khoa))
        except (BadData, KhongTimThay):
            abort(404, "Không tìm thấy đơn hàng.")
        if don.ma_khach is not None:
            abort(404, "Không tìm thấy đơn hàng.")
        if request.method == "POST":
            self.quan_ly.doi_trang_thai(don.ma, "da_huy", khach_huy=True)
            don = self.cua_hang.lay_don(don.ma_tra_cuu)
        return jsonify(self._chi_tiet(don))

    @route("/don")
    def don_cua_toi_api(self):
        khach = self._khach()
        d = self.cua_hang.loc_don_cua_khach(khach.ma, request.args.get("loc", ""))
        return jsonify(don=[ChuyenJson.don(x) for x in d["don"]], loc=d["loc"], dem=d["dem"])

    @route("/don/<ma_tra_cuu>")
    def chi_tiet_don_api(self, ma_tra_cuu):
        return jsonify(self._chi_tiet(self._don_cua_toi(ma_tra_cuu)))

    @route("/don/<ma_tra_cuu>/huy", methods=["POST"])
    def huy_don_api(self, ma_tra_cuu):
        don = self._don_cua_toi(ma_tra_cuu)
        self.quan_ly.doi_trang_thai(don.ma, "da_huy", khach_huy=True)
        return jsonify(self._chi_tiet(self.cua_hang.lay_don(ma_tra_cuu)))
