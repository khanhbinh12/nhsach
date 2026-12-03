"""Mã giảm giá, kiểm duyệt đánh giá của khách và bài review của nhà sách."""
from flask import abort, flash, redirect, render_template, request, url_for

from ...core.errors import KhongTimThay, LoiNghiepVu
from ..base import Controller, route


class NoiDungQuanLyController(Controller):
    TRUONG_REVIEW = ("tieu_de", "noi_dung", "tac_gia_review")

    def __init__(self, quan_ly):
        self.quan_ly = quan_ly

    @route("/ma-giam-gia", methods=["GET", "POST"])
    def ma_giam_gia(self):
        if request.method == "POST":
            return self._thuc_hien("quan_ly.ma_giam_gia", self.quan_ly.them_ma_giam_gia, request.form)
        return render_template("admin/discounts.html", ma_giam_gia=self.quan_ly.danh_sach_ma_giam_gia())

    @route("/ma-giam-gia/<ma>/bat-tat", methods=["POST"])
    def bat_tat_ma(self, ma):
        return self._thuc_hien("quan_ly.ma_giam_gia", self.quan_ly.bat_tat_ma, ma)

    @route("/danh-gia")
    def danh_gia(self):
        return render_template("admin/ratings.html", danh_gia=self.quan_ly.danh_sach_danh_gia())

    @route("/danh-gia/<int:ma>/an", methods=["POST"])
    def an_danh_gia(self, ma):
        return self._thuc_hien("quan_ly.danh_gia", self.quan_ly.doi_an_danh_gia, ma)

    @route("/review")
    def danh_sach_review(self):
        loc = request.args.get("trang_thai", "")
        try:
            bai_review = self.quan_ly.danh_sach_review(loc)
        except LoiNghiepVu as exc:
            abort(400, str(exc))
        return render_template("admin/reviews.html", bai_review=bai_review, loc=loc)

    @route("/review/moi", methods=["GET", "POST"])
    def tao_review(self):
        form = {"ma_sach": request.args.get("ma_sach", type=int), "tac_gia_review": "Nhà Sách Tri Thức"}
        loi_truong = {}
        if request.method == "POST":
            form = {ten: request.form.get(ten, "") for ten in self.TRUONG_REVIEW}
            form["ma_sach"] = request.form.get("ma_sach", type=int)
            if not form["ma_sach"] or not 0 < form["ma_sach"] < 2**63:
                loi_truong["ma_sach"] = "Hãy chọn sách."
            else:
                try:
                    bai = self.quan_ly.tao_nhap_review(**form)
                except LoiNghiepVu as exc:
                    loi_truong = getattr(exc, "loi_truong", {"ma_sach": str(exc)})
                else:
                    flash("Đã tạo review nháp.", "tot")
                    return redirect(url_for("quan_ly.sua_review", ma=bai.ma))
        return render_template(
            "admin/new_review.html", form=form, loi_truong=loi_truong,
            sach_chua_co_review=self.quan_ly.sach_chua_co_review(),
        ), 400 if loi_truong else 200

    @route("/review/<int:ma>/sua", methods=["GET", "POST"])
    def sua_review(self, ma):
        try:
            bai = self.quan_ly.xem_review(ma)
        except KhongTimThay as exc:
            abort(404, str(exc))
        if request.method == "POST":
            du_lieu = {ten: request.form.get(ten, "") for ten in self.TRUONG_REVIEW}
            try:
                self.quan_ly.sua_review(ma, **du_lieu)
            except LoiNghiepVu as exc:
                flash(str(exc), "loi")
                return render_template(
                    "admin/edit_review.html", bai_review=bai, form=du_lieu,
                    loi_truong=getattr(exc, "loi_truong", {}),
                ), 400
            flash("Đã lưu nháp review.", "tot")
            return redirect(url_for("quan_ly.danh_sach_review"))
        return render_template("admin/edit_review.html", bai_review=bai, form={})

    @route("/review/<int:ma>/duyet", methods=["POST"])
    def duyet_review(self, ma):
        return self._thuc_hien("quan_ly.danh_sach_review", self.quan_ly.doi_duyet_review, ma, True)

    @route("/review/<int:ma>/bo-duyet", methods=["POST"])
    def bo_duyet_review(self, ma):
        return self._thuc_hien("quan_ly.danh_sach_review", self.quan_ly.doi_duyet_review, ma, False)
