"""Xử lý chung cho mọi request: khách đang đăng nhập, CSRF, chạy tự động, header, bộ lọc và trang lỗi."""
import hmac
from secrets import token_urlsafe

from flask import abort, current_app, g, render_template, request, session


class HookUngDung:
    TIEU_DE_LOI = {
        404: "Không tìm thấy trang", 413: "Dữ liệu tải lên quá lớn",
        429: "Quá nhiều lần thử", 500: "Có lỗi khi xử lý yêu cầu",
    }
    # Trang đơn vãng lai chứa link bí mật: không gửi Referer, không lưu cache.
    TRANG_DON_VANG_LAI = ("cua_hang.xem_don_vang_lai", "cua_hang.huy_don_vang_lai")
    TRANG_DON_QUAN_LY = ("quan_ly.tong_quan", "quan_ly.danh_sach_don", "quan_ly.chi_tiet_don")

    def __init__(self, cua_hang, quan_ly, phien_quan_ly):
        self.cua_hang = cua_hang
        self.quan_ly = quan_ly
        self.phien_quan_ly = phien_quan_ly

    def gan_vao(self, app):
        app.before_request(self.truoc_request)
        app.context_processor(self.bien_chung)
        app.after_request(self.them_header)
        app.add_template_filter(self.tien, "tien")
        app.add_template_filter(self.ngay, "ngay")
        for ma in (400, 404, 413, 429, 500):
            app.register_error_handler(ma, self.trang_loi)

    def truoc_request(self):
        g.khach = self.cua_hang.lay_khach(session.get("ma_khach"))
        if "csrf" not in session:
            session["csrf"] = token_urlsafe(32)
        self._kiem_csrf()
        self._chay_tu_dong()

    def _kiem_csrf(self):
        # Hai route này tự chuyển khách chưa đăng nhập sang trang đăng nhập, nên bỏ qua CSRF cho họ.
        can_dang_nhap = g.khach is None and (
            request.endpoint == "cua_hang.huy_don"
            or (request.endpoint == "cua_hang.dat_hang" and request.args.get("vang_lai") != "1")
        )
        if request.method == "POST" and request.endpoint is not None and not can_dang_nhap:
            gui = request.form.get("csrf", "").encode()
            if not hmac.compare_digest(session["csrf"].encode(), gui):
                abort(400, "Hãy tải lại trang và thử lại.")

    def _chay_tu_dong(self):
        chay = getattr(self.quan_ly, "chay", None)
        mo_trang_don = (request.endpoint in self.TRANG_DON_QUAN_LY
                        and self.phien_quan_ly.hop_le(session.get("quan_ly")))
        # Nếu quản lý đang xác nhận tiền, xử lý yêu cầu trước khi chạy kiểm tra đến hạn.
        if chay is not None and request.endpoint != "quan_ly.da_thanh_toan":
            chay(gioi_han=not mo_trang_don)

    def bien_chung(self):
        so_don = self.cua_hang.so_don_dang_xu_ly(g.khach.ma) if g.khach is not None else None
        return dict(
            so_don_dang_xu_ly=so_don,
            csrf=session["csrf"], khach=g.khach,
            la_quan_ly=self.phien_quan_ly.hop_le(session.get("quan_ly")),
            so_trong_gio=sum(session.get("gio", {}).values()),
            danh_muc_menu=self.cua_hang.danh_muc(),
        )

    def them_header(self, phan_hoi):
        phan_hoi.headers["X-Content-Type-Options"] = "nosniff"
        phan_hoi.headers["X-Frame-Options"] = "DENY"
        if request.endpoint in self.TRANG_DON_VANG_LAI:
            phan_hoi.headers["Referrer-Policy"] = "no-referrer"
            phan_hoi.headers["Cache-Control"] = "private, no-store"
        else:
            phan_hoi.headers["Referrer-Policy"] = "same-origin"
        return phan_hoi

    @staticmethod
    def tien(so):
        return f"{so:,}".replace(",", ".") + " đ"

    @staticmethod
    def ngay(luc):
        return luc.strftime("%d/%m/%Y %H:%M")

    def trang_loi(self, exc):
        tieu_de = self.TIEU_DE_LOI.get(exc.code, "Yêu cầu không hợp lệ")
        if not current_app.jinja_env.list_templates(filter_func=lambda ten: ten == "error.html"):
            return exc
        return render_template(
            "error.html", ma_loi=exc.code, tieu_de=tieu_de, thong_bao=exc.description,
        ), exc.code
