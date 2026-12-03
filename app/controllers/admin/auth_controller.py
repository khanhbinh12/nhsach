"""Đăng nhập quản lý và chặn mọi trang /quan-ly khi chưa đăng nhập."""
from flask import abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ...core.security import GioiHanThu
from ..base import Controller, route


class XacThucQuanLyController(Controller):
    MAT_KHAU_MAC_DINH = "admin"

    def __init__(self, mat_khau, phien):
        self.phien = phien
        self.gioi_han_thu = GioiHanThu()
        self.dung_mat_khau_mac_dinh = mat_khau == self.MAT_KHAU_MAC_DINH
        self._mat_khau_bam = generate_password_hash(mat_khau)

    def dang_ky_vao(self, blueprint):
        blueprint.before_request(self.kiem_quyen)
        return super().dang_ky_vao(blueprint)

    def kiem_quyen(self):
        if request.endpoint != "quan_ly.dang_nhap" and not self.phien.hop_le(session.get("quan_ly")):
            return redirect(url_for("quan_ly.dang_nhap"))
        return None

    @route("/dang-nhap", methods=["GET", "POST"])
    def dang_nhap(self):
        if request.method == "POST":
            ip = request.remote_addr
            if not self.gioi_han_thu.ghi_nhan(ip):
                abort(429, "Bạn đã thử đăng nhập quá nhiều lần. Hãy thử lại sau 15 phút.")
            nhap = request.form.get("mat_khau", "")
            if len(nhap) <= 256 and check_password_hash(self._mat_khau_bam, nhap):
                self.gioi_han_thu.xoa(ip)
                self.phien.xoa(session.get("quan_ly"))
                session["quan_ly"] = self.phien.tao()
                session.pop("csrf", None)
                return redirect(url_for("quan_ly.tong_quan"))
            flash("Mật khẩu quản lý không đúng.", "loi")
        return render_template("admin/login.html")

    @route("/dang-xuat", methods=["POST"])
    def dang_xuat(self):
        self.phien.xoa(session.pop("quan_ly", None))
        session.pop("csrf", None)
        return redirect(url_for("quan_ly.dang_nhap"))
