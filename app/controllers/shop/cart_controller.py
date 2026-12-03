"""Xem giỏ, thêm/sửa số lượng và áp mã giảm giá."""
from flask import flash, jsonify, redirect, render_template, request, session, url_for
from markupsafe import Markup

from ...core.errors import LoiNghiepVu
from ...core.security import DuongNoiBo
from ..base import Controller, route
from .cart_session import GioHangPhien


class GioHangController(Controller):
    def __init__(self, cua_hang):
        self.cua_hang = cua_hang
        self.gio = GioHangPhien(cua_hang)

    @route("/gio")
    def xem_gio(self):
        gio = self.gio.doc()
        xem = self.gio.tinh(gio)
        con_ban = {muc.sach.ma for muc in xem.muc}
        if gio.keys() - con_ban:
            self.gio.luu({ma: so_luong for ma, so_luong in gio.items() if ma in con_ban})
        return render_template("cart.html", gio=xem)

    @staticmethod
    def _muon_json():
        return request.accept_mimetypes["application/json"] > 0 and any(
            kieu == "application/json" for kieu, _ in request.accept_mimetypes
        )

    @route("/gio/them", methods=["POST"])
    @route("/gio/sua", methods=["POST"])
    def cap_nhat_gio(self):
        them = request.path == "/gio/them"
        tra_json = them and self._muon_json()
        ma = request.form.get("ma", type=int)
        so_luong = request.form.get("so_luong", type=int)
        if them and "so_luong" not in request.form:
            so_luong = 1
        gio = self.gio.doc()
        try:
            if not ma or so_luong is None or so_luong < (1 if them else 0):
                raise LoiNghiepVu("Số lượng không hợp lệ.")
            neu_luu = gio.get(ma, 0) + so_luong if them else so_luong
            if neu_luu:
                sach = self.cua_hang.sach_dang_ban(ma)
                if neu_luu > sach.ton_kho:
                    raise LoiNghiepVu("Số lượng vượt tồn kho.")
                gio[ma] = neu_luu
            else:
                gio.pop(ma, None)
            self.gio.luu(gio)
            if session.get("ma_giam_gia"):
                self.gio.tinh(gio)
            if tra_json:
                return jsonify(ok=True, so_trong_gio=sum(gio.values()), ten_sach=sach.tieu_de)
            if them:
                flash(Markup('Đã thêm «{}» vào giỏ. <a href="{}">Xem giỏ hàng</a>.').format(
                    sach.tieu_de, url_for("xem_gio"),
                ), "tot")
        except LoiNghiepVu as exc:
            if tra_json:
                return jsonify(ok=False, so_trong_gio=sum(gio.values()), ten_sach=None, loi=str(exc)), 400
            flash(str(exc), "loi")
        return redirect(DuongNoiBo.hoac(request.form.get("tiep", ""), url_for("xem_gio")))

    @route("/gio/ma-giam-gia", methods=["POST"])
    @route("/gio/bo-ma", methods=["POST"])
    def doi_ma_giam_gia(self):
        if request.path == "/gio/bo-ma":
            session.pop("ma_giam_gia", None)
        else:
            ma = request.form.get("ma_giam_gia", "").strip().upper()
            gio = self.cua_hang.xem_gio(self.gio.doc(), ma)
            if gio.ma_giam_gia is None or not gio.muc:
                flash(gio.loi_ma_giam_gia or "Hãy thêm sách vào giỏ trước khi áp mã.", "loi")
            else:
                session["ma_giam_gia"] = gio.ma_giam_gia.ma
                flash("Đã áp dụng mã giảm giá.", "tot")
        return redirect(DuongNoiBo.hoac(request.form.get("tiep", ""), url_for("xem_gio")))
