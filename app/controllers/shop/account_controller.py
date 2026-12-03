"""Đăng ký, đăng nhập, hồ sơ và danh sách đơn của khách."""
from flask import abort, flash, g, redirect, render_template, request, session, url_for

from ...core.errors import LoiNghiepVu
from ...core.security import DuongNoiBo, GioiHanThu
from ..base import Controller, route


class TaiKhoanController(Controller):
    TRUONG_HO_SO = ("ho_ten", "dien_thoai", "dia_chi")

    def __init__(self, cua_hang):
        self.cua_hang = cua_hang
        self.gioi_han_thu = GioiHanThu()

    @staticmethod
    def _can_dang_nhap(tiep):
        return redirect(url_for("dang_nhap", tiep=tiep))

    @staticmethod
    def _vao_tai_khoan(ma_khach, tiep):
        session["ma_khach"] = ma_khach
        session.pop("csrf", None)
        return redirect(DuongNoiBo.hoac(tiep, url_for("tai_khoan")))

    @route("/dang-ky", methods=["GET", "POST"])
    def dang_ky(self):
        form, loi_truong = {"tiep": request.args.get("tiep", "")}, {}
        if request.method == "POST":
            du_lieu = {ten: request.form.get(ten, "") for ten in ("ho_ten", "email", "dien_thoai", "dia_chi")}
            form.update(du_lieu, tiep=request.form.get("tiep", form["tiep"]))
            try:
                khach = self.cua_hang.dang_ky(
                    **du_lieu, mat_khau=request.form.get("mat_khau", ""),
                    mat_khau_lai=request.form.get("mat_khau_lai", ""),
                )
            except LoiNghiepVu as exc:
                loi_truong = getattr(exc, "loi_truong", {})
                flash(str(exc), "loi")
            else:
                return self._vao_tai_khoan(khach.ma, form["tiep"])
        return render_template("account/register.html", form=form, loi_truong=loi_truong)

    @route("/dang-nhap", methods=["GET", "POST"])
    def dang_nhap(self):
        form = {"email": "", "tiep": request.args.get("tiep", "")}
        if request.method == "POST":
            form.update({ten: request.form.get(ten, "") for ten in form})
            ip = request.remote_addr
            if not self.gioi_han_thu.ghi_nhan(ip):
                abort(429, "Bạn đã thử đăng nhập quá nhiều lần. Hãy thử lại sau 15 phút.")
            khach = self.cua_hang.dang_nhap(form["email"], request.form.get("mat_khau", ""))
            if khach:
                self.gioi_han_thu.xoa(ip)
                return self._vao_tai_khoan(khach.ma, form["tiep"])
            flash("Email hoặc mật khẩu không đúng.", "loi")
        return render_template("account/login.html", form=form)

    @route("/dang-xuat", methods=["POST"])
    def dang_xuat(self):
        for khoa in ("ma_khach", "ma_thao_tac_dat_hang", "ma_thao_tac_dat_hang_truoc", "csrf"):
            session.pop(khoa, None)
        return redirect(url_for("trang_chu"))

    def _trang_tai_khoan(self, ho_so, loi_truong):
        return render_template(
            "account/profile.html", so_don=sum(self.cua_hang.dem_don_cua_khach(g.khach.ma).values()),
            ho_so=ho_so, loi_truong=loi_truong,
        )

    @route("/tai-khoan")
    def tai_khoan(self):
        if g.khach is None:
            return self._can_dang_nhap(request.path)
        return self._trang_tai_khoan({ten: getattr(g.khach, ten) for ten in self.TRUONG_HO_SO}, {})

    @route("/tai-khoan/ho-so", methods=["POST"])
    def sua_ho_so(self):
        if g.khach is None:
            return self._can_dang_nhap(url_for("tai_khoan"))
        ho_so = {ten: request.form.get(ten, "") for ten in self.TRUONG_HO_SO}
        try:
            self.cua_hang.cap_nhat_ho_so(g.khach.ma, **ho_so)
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
            return self._trang_tai_khoan(ho_so, getattr(exc, "loi_truong", {})), 400
        flash("Đã cập nhật hồ sơ.", "tot")
        return redirect(url_for("tai_khoan"))

    @route("/tai-khoan/don-hang")
    def don_hang_cua_toi(self):
        if g.khach is None:
            return self._can_dang_nhap(request.path)
        loc = request.args.get("loc", "")
        return render_template("account/orders.html", **self.cua_hang.loc_don_cua_khach(g.khach.ma, loc))
