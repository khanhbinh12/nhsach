"""Quản lý đơn: danh sách, chi tiết, đổi trạng thái, xác nhận tiền, hóa đơn."""
from flask import abort, flash, redirect, render_template, request, url_for

from ...core.errors import KhongTimThay, LoiNghiepVu
from ..base import Controller, route


class DonQuanLyController(Controller):
    def __init__(self, quan_ly, thong_tin_cua_hang):
        self.quan_ly = quan_ly
        self.thong_tin_cua_hang = thong_tin_cua_hang

    def _lay_don(self, ma):
        try:
            return self.quan_ly.lay_don(ma)
        except KhongTimThay as exc:
            abort(404, str(exc))

    @route("/don")
    def danh_sach_don(self):
        try:
            du_lieu = self.quan_ly.danh_sach_don(
                request.args.get("trang_thai"), request.args.get("trang", 1, type=int),
                q=request.args.get("q", "").strip(),
            )
        except LoiNghiepVu as exc:
            abort(400, str(exc))
        return render_template("admin/orders.html", **du_lieu)

    @route("/don/<int:ma>")
    def chi_tiet_don(self, ma):
        don = self._lay_don(ma)
        return render_template("admin/order_detail.html", don=don, buoc_tiep=don.buoc_hop_le())

    @route("/don/<int:ma>/trang-thai", methods=["POST"])
    @route("/don/<int:ma>/huy", methods=["POST"])
    def doi_trang_thai(self, ma):
        trang_thai = "da_huy" if request.path.endswith("/huy") else request.form.get("trang_thai")
        if trang_thai == "da_huy" and request.form.get("xac_nhan") != "1":
            abort(400, "Hãy xác nhận bạn muốn hủy đơn hàng.")
        try:
            self.quan_ly.doi_trang_thai(
                ma, trang_thai,
                da_hoan_tien=request.form.get("da_hoan_tien") in ("1", "on", "true"),
            )
            flash("Đã cập nhật trạng thái đơn hàng.", "tot")
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
        return redirect(url_for("quan_ly.chi_tiet_don", ma=ma))

    @route("/don/<int:ma>/da-thanh-toan", methods=["POST"])
    def da_thanh_toan(self, ma):
        try:
            self.quan_ly.xac_nhan_thanh_toan(ma)
            flash("Đã xác nhận thanh toán.", "tot")
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
        self.quan_ly.chay(gioi_han=True)
        return redirect(url_for("quan_ly.chi_tiet_don", ma=ma))

    @route("/don/<int:ma>/hoa-don")
    def hoa_don(self, ma):
        return render_template("admin/invoice.html", don=self._lay_don(ma), cua_hang=self.thong_tin_cua_hang)
