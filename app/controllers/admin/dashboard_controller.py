"""Tổng quan, cài đặt tự động, danh sách khách và xuất CSV."""
from flask import Response, flash, redirect, render_template, request, url_for

from ...core.errors import LoiTruong
from ...utils.csv_export import XuatCSV
from ..base import Controller, route


class TongQuanController(Controller):
    def __init__(self, quan_ly, dung_mat_khau_mac_dinh):
        self.quan_ly = quan_ly
        self.dung_mat_khau_mac_dinh = dung_mat_khau_mac_dinh

    @route("/")
    def tong_quan(self):
        if self.dung_mat_khau_mac_dinh:
            flash("Đang dùng mật khẩu mặc định.", "loi")
        return render_template("admin/dashboard.html", **self.quan_ly.tong_quan())

    @route("/tu-dong", methods=["GET", "POST"])
    def tu_dong(self):
        trang = self.quan_ly.trang_tu_dong()
        loi_truong = {}
        if request.method == "POST":
            nhap = {ten: request.form.get(ten, "") for ten in trang["cai_dat"]}
            nhap["bat"] = nhap["bat"] in ("1", "on", "true")
            try:
                so_don = self.quan_ly.luu_cai_dat_tu_dong(nhap)
            except LoiTruong as exc:
                loi_truong = exc.loi_truong
                trang["cai_dat"] = nhap
            else:
                flash("Đã lưu cài đặt tự động.", "tot")
                if so_don is not None and so_don > 0:
                    flash(f"{so_don} đơn sẽ được tự chuyển/hủy ở lần chạy tới.", "loi")
                return redirect(url_for("quan_ly.tu_dong"))
        return render_template("admin/automation.html", loi_truong=loi_truong, **trang), 400 if loi_truong else 200

    @route("/khach-hang")
    def khach_hang(self):
        return render_template("admin/customers.html", khach_hang=self.quan_ly.danh_sach_khach())

    @staticmethod
    def _tep_csv(ten, cot, dong):
        return Response(
            XuatCSV.tao(cot, dong), mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={ten}"},
        )

    @route("/xuat/don.csv")
    def xuat_don(self):
        return self._tep_csv("don.csv", XuatCSV.COT_DON, (XuatCSV.dong_don(d) for d in self.quan_ly.xuat_don()))

    @route("/xuat/doanh-thu.csv")
    def xuat_doanh_thu(self):
        theo_ngay = self.quan_ly.doanh_thu()
        theo_thang = self.quan_ly.gop_doanh_thu_thang(theo_ngay)
        dong = [*theo_ngay.items(), (), ("Tháng", "Doanh thu"), *theo_thang.items()]
        return self._tep_csv("doanh-thu.csv", ("Ngày", "Doanh thu"), dong)
