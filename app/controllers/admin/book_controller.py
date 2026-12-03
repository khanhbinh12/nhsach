"""Quản lý sách (thêm, sửa, ngừng/mở bán) và danh mục."""
from secrets import token_urlsafe

from flask import abort, flash, redirect, render_template, request, url_for

from ...core.errors import KhongTimThay, LoiNghiepVu
from ...utils.upload import LuuAnhBia
from ..base import Controller, route


class SachQuanLyController(Controller):
    def __init__(self, quan_ly, thu_muc_anh):
        self.quan_ly = quan_ly
        self.anh_bia = LuuAnhBia(thu_muc_anh)

    @route("/sach")
    def danh_sach_sach(self):
        return render_template("admin/books.html", **self.quan_ly.danh_sach_sach(
            q=request.args.get("q", ""), danh_muc=request.args.get("danh_muc", ""),
            trang=request.args.get("trang", 1, type=int), loc=request.args.get("loc", ""),
        ))

    def _luu_form_sach(self, ma):
        """Lưu sách từ form; trả về (đã xong, lỗi từng ô). Ảnh mới tải lên bị xóa nếu không được dùng."""
        tep_moi = None
        try:
            tep_moi = self.anh_bia.luu(request.files.get("anh_bia"))
            url = f"/static/uploads/{tep_moi.name}" if tep_moi else None
            _, da_luu = self.quan_ly.luu_sach(request.form, ma, url)
        except LoiNghiepVu as exc:
            if tep_moi:
                tep_moi.unlink(missing_ok=True)
            flash(str(exc), "loi")
            return False, getattr(exc, "loi_truong", {})
        except Exception:
            if tep_moi:
                tep_moi.unlink(missing_ok=True)
            raise
        if tep_moi and not da_luu:
            tep_moi.unlink(missing_ok=True)
        flash("Đã lưu sách." if da_luu else "Biểu mẫu này đã được lưu.", "tot")
        return True, {}

    @route("/sach/moi", methods=["GET", "POST"])
    @route("/sach/<int:ma>/sua", methods=["GET", "POST"])
    def sua_sach(self, ma=None):
        try:
            sach = self.quan_ly.lay_sach(ma) if ma is not None else None
        except KhongTimThay as exc:
            abort(404, str(exc))
        ma_thao_tac = request.form.get("ma_thao_tac") or token_urlsafe(24)
        loi_truong = {}
        if request.method == "POST":
            da_xong, loi_truong = self._luu_form_sach(ma)
            if da_xong:
                return redirect(url_for("quan_ly.danh_sach_sach"))
        danh_muc = [item["danh_muc"] for item in self.quan_ly.danh_muc()]
        return render_template(
            "admin/edit_book.html", sach=sach, danh_muc=danh_muc,
            form=request.form, ma_thao_tac=ma_thao_tac, loi_truong=loi_truong,
        )

    def _doi_ban(self, ma, dang_ban, thong_bao):
        return self._thuc_hien("quan_ly.danh_sach_sach", self.quan_ly.doi_trang_thai_ban, ma, dang_ban,
                               thong_bao=thong_bao)

    @route("/sach/<int:ma>/xoa", methods=["POST"])
    def xoa_sach(self, ma):
        return self.ngung_ban(ma)

    @route("/sach/<int:ma>/ngung-ban", methods=["POST"])
    def ngung_ban(self, ma):
        return self._doi_ban(ma, False, "Đã ngừng bán sách.")

    @route("/sach/<int:ma>/mo-ban", methods=["POST"])
    def mo_ban(self, ma):
        return self._doi_ban(ma, True, "Đã mở bán lại sách.")

    @route("/danh-muc", methods=["GET", "POST"])
    def danh_muc(self):
        if request.method == "POST":
            return self._thuc_hien(
                "quan_ly.danh_muc", self.quan_ly.luu_danh_muc, request.form.get("ten", ""),
                request.form.get("duong_dan", ""), request.form.get("thu_tu", "0"), request.form.get("ma"),
            )
        return render_template("admin/categories.html", danh_muc=self.quan_ly.danh_muc())

    @route("/danh-muc/<int:ma>/xoa", methods=["POST"])
    def xoa_danh_muc(self, ma):
        return self._thuc_hien("quan_ly.danh_muc", self.quan_ly.xoa_danh_muc, ma)
