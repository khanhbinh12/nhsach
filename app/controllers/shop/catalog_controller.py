"""Trang chủ, danh sách, gợi ý tìm kiếm, chi tiết sách và gửi đánh giá."""
from dataclasses import asdict

from flask import abort, flash, g, jsonify, redirect, render_template, request, session, url_for

from ...core.errors import KhongTimThay, LoiNghiepVu
from ..base import Controller, route


class SachController(Controller):
    def __init__(self, cua_hang):
        self.cua_hang = cua_hang

    @staticmethod
    def _ma_vua_xem():
        return session.get("vua_xem", [])

    @route("/")
    def trang_chu(self):
        return render_template("home.html", **self.cua_hang.trang_chu(self._ma_vua_xem()))

    @route("/sach")
    def danh_sach(self):
        bo_loc = dict(
            q=request.args.get("q", "").strip(),
            danh_muc=request.args.get("danh_muc", "").strip(),
            gia_tu=request.args.get("gia_tu", type=int),
            gia_den=request.args.get("gia_den", type=int),
            sap_xep=request.args.get("sap_xep") or None,
            tac_gia=request.args.get("tac_gia", "").strip(),
            giam_gia=request.args.get("giam_gia") == "1",
            con_hang=request.args.get("con_hang") == "1",
            co_review=request.args.get("co_review") == "1",
            trang=request.args.get("trang", 1, type=int),
        )
        return render_template("book_list.html", **self.cua_hang.tim_sach(**bo_loc))

    @route("/api/goi-y")
    def goi_y(self):
        q = request.args.get("q", "").strip()
        if len(q) < 2:
            return jsonify([])
        return jsonify([
            dict(ma=sach.ma, tieu_de=sach.tieu_de, tac_gia=sach.tac_gia, gia=sach.gia,
                 anh_bia=sach.anh_bia, bia=None if sach.anh_bia else asdict(sach.bia),
                 mau_bia=sach.mau_bia, con_hang=sach.ton_kho > 0)
            for sach in self.cua_hang.goi_y_sach(q)
        ])

    @route("/sach/<int:ma>")
    def chi_tiet(self, ma):
        try:
            du_lieu = self.cua_hang.chi_tiet_sach(ma, self._ma_vua_xem())
        except KhongTimThay:
            abort(404)
        if request.method == "GET":  # Không ghi "vừa xem" cho request HEAD.
            session["vua_xem"] = [ma, *(muc for muc in self._ma_vua_xem() if muc != ma)][:8]
        co_the, cua_toi = self.cua_hang.thong_tin_danh_gia(ma, g.khach.ma if g.khach else None)
        return render_template(
            "book_detail.html", **du_lieu, co_the_danh_gia=co_the, danh_gia_cua_toi=cua_toi,
        )

    @route("/sach/<int:ma>/danh-gia", methods=["POST"])
    def danh_gia_sach(self, ma):
        chi_tiet_url = url_for("chi_tiet", ma=ma)
        if g.khach is None:
            return redirect(url_for("dang_nhap", tiep=chi_tiet_url))
        try:
            self.cua_hang.luu_danh_gia(
                ma, g.khach.ma, request.form.get("so_sao", type=int),
                request.form.get("noi_dung", ""),
            )
            flash("Đã lưu đánh giá.", "tot")
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
        return redirect(chi_tiet_url)
