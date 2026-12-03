"""REST API (/api) cho frontend React: xác thực bằng JWT trong header Authorization."""
from flask import Blueprint, abort, g, jsonify, request

from ...core.errors import KhongTimThay, LoiNghiepVu
from ...core.tokens import MaJWT
from .admin_api import QuanLyApiController
from .auth_api import XacThucApiController
from .catalog_api import SachApiController
from .content_api import BaoCaoApiController, KhoSachApiController, NoiDungApiController
from .order_api import DonHangApiController


class BoApi:
    """Tạo Blueprint `api`: đăng ký controller, đọc JWT mỗi request, trả lỗi dạng JSON."""

    def __init__(self, cua_hang, quan_ly, khoa_bi_mat, mat_khau_quan_ly):
        self.cua_hang = cua_hang
        self.quan_ly = quan_ly
        self.ma_jwt = MaJWT(khoa_bi_mat)
        self.controller = (
            XacThucApiController(cua_hang, self.ma_jwt, mat_khau_quan_ly), SachApiController(cua_hang),
            DonHangApiController(cua_hang, quan_ly), QuanLyApiController(quan_ly),
            KhoSachApiController(quan_ly), NoiDungApiController(quan_ly), BaoCaoApiController(quan_ly),
        )

    def tao(self):
        bp = Blueprint("api", __name__, url_prefix="/api")
        bp.before_request(self.xac_thuc)
        bp.before_request(self.chay_tu_dong)
        bp.register_error_handler(LoiNghiepVu, self.loi_nghiep_vu)
        bp.register_error_handler(OverflowError, self.so_qua_lon)
        for controller in self.controller:
            controller.dang_ky_vao(bp)
        return bp

    def chay_tu_dong(self):
        chay = getattr(self.quan_ly, "chay", None)
        if chay is None or request.endpoint == "api.xac_nhan_thanh_toan_api":
            return
        xem_don = g.la_quan_ly and request.endpoint in {
            "api.tong_quan", "api.don_quan_ly_api", "api.chi_tiet_don_quan_ly_api",
        }
        chay(gioi_han=not xem_don)

    def xac_thuc(self):
        # Chỉ tin header Bearer, không tin cookie phiên, nên API không cần CSRF.
        g.khach, g.la_quan_ly = None, False
        tieu_de = request.headers.get("Authorization", "")
        if not tieu_de:
            return
        loai, _, ma = tieu_de.partition(" ")
        thong_tin = self.ma_jwt.doc(ma.strip()) if loai.lower() == "bearer" else None
        if thong_tin is None:
            abort(401, "Mã đăng nhập không hợp lệ hoặc đã hết hạn.")
        chu_the, vai_tro = thong_tin
        if vai_tro == "quan_ly":
            g.la_quan_ly = True
            return
        g.khach = self.cua_hang.lay_khach(int(chu_the)) if chu_the.isdigit() else None
        if g.khach is None:
            abort(401, "Tài khoản không còn tồn tại.")

    @staticmethod
    def loi_nghiep_vu(exc):
        ma_trang = 404 if isinstance(exc, KhongTimThay) else 400
        return jsonify(loi=str(exc), loi_truong=getattr(exc, "loi_truong", {})), ma_trang

    @staticmethod
    def so_qua_lon(_exc):
        # SQLite chỉ nhận số nguyên 64-bit; số lớn hơn từ query hoặc JSON là dữ liệu sai của client.
        return jsonify(loi="Giá trị số quá lớn.", loi_truong={}), 400


__all__ = ["BoApi"]
