"""Xem và hủy đơn: khách đã đăng nhập theo mã tra cứu, khách vãng lai theo link có ký số."""
from flask import abort, current_app, flash, g, redirect, render_template, request, url_for
from itsdangerous import BadData, URLSafeSerializer

from ...core.errors import KhongTimThay, LoiNghiepVu
from ...utils.qr import MaQRThanhToan
from ..base import Controller, route


class LienKetDonVangLai:
    """Ký mã tra cứu thành link riêng cho khách không có tài khoản."""

    @staticmethod
    def _ky():
        return URLSafeSerializer(current_app.secret_key, salt="don-vang-lai-v1")

    @classmethod
    def tao(cls, ma_tra_cuu):
        return cls._ky().dumps(ma_tra_cuu)

    @classmethod
    def doc(cls, khoa):
        return cls._ky().loads(khoa)


class DonHangController(Controller):
    def __init__(self, cua_hang, quan_ly):
        self.cua_hang = cua_hang
        self.quan_ly = quan_ly

    def _don_cua_khach(self, ma_tra_cuu):
        try:
            don = self.cua_hang.lay_don(ma_tra_cuu)
        except KhongTimThay:
            abort(404)
        if don.ma_khach != g.khach.ma:
            abort(404)
        return don

    def _don_vang_lai(self, khoa):
        try:
            don = self.cua_hang.lay_don(LienKetDonVangLai.doc(khoa))
        except (BadData, KhongTimThay):
            abort(404)
        if don.ma_khach is not None:
            abort(404)
        return don

    def _trang_chi_tiet(self, don, **lien_ket):
        qr_svg, ngan_hang = MaQRThanhToan(current_app.config["NGAN_HANG"]).cho_don(don)
        return render_template(
            "order.html", don=don, qr_svg=qr_svg, ngan_hang=ngan_hang,
            **self.quan_ly.quyen_huy_cua_khach(don), **lien_ket,
        )

    def _huy(self, don, duong_tro_ve):
        if request.form.get("xac_nhan") != "1":
            abort(400, "Hãy xác nhận bạn muốn hủy đơn hàng.")
        try:
            self.quan_ly.doi_trang_thai(don.ma, "da_huy", khach_huy=True)
            flash("Đã hủy đơn hàng.", "tot")
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
        return redirect(duong_tro_ve)

    @route("/don/<ma_tra_cuu>")
    def xem_don(self, ma_tra_cuu):
        if g.khach is None:
            return redirect(url_for("dang_nhap", tiep=url_for("xem_don", ma_tra_cuu=ma_tra_cuu)))
        return self._trang_chi_tiet(self._don_cua_khach(ma_tra_cuu))

    @route("/don/<ma_tra_cuu>/huy", methods=["POST"])
    def huy_don(self, ma_tra_cuu):
        if g.khach is None:
            return redirect(url_for("dang_nhap", tiep=url_for("xem_don", ma_tra_cuu=ma_tra_cuu)))
        don = self._don_cua_khach(ma_tra_cuu)
        return self._huy(don, url_for("xem_don", ma_tra_cuu=ma_tra_cuu))

    @route("/don-vang-lai/<khoa>")
    def xem_don_vang_lai(self, khoa):
        return self._trang_chi_tiet(
            self._don_vang_lai(khoa),
            lien_ket_vang_lai=url_for("xem_don_vang_lai", khoa=khoa, _external=True),
            duong_huy=url_for("huy_don_vang_lai", khoa=khoa),
        )

    @route("/don-vang-lai/<khoa>/huy", methods=["POST"])
    def huy_don_vang_lai(self, khoa):
        return self._huy(self._don_vang_lai(khoa), url_for("xem_don_vang_lai", khoa=khoa))
