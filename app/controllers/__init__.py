"""Tầng web: mỗi controller gom các route của một nhóm chức năng."""
from flask import Blueprint

from .admin.auth_controller import XacThucQuanLyController
from .admin.book_controller import SachQuanLyController
from .admin.content_controller import NoiDungQuanLyController
from .admin.dashboard_controller import TongQuanController
from .admin.order_controller import DonQuanLyController
from .base import Controller, route
from .shop.account_controller import TaiKhoanController
from .shop.cart_controller import GioHangController
from .shop.catalog_controller import SachController
from .shop.checkout_controller import DatHangController
from .shop.order_controller import DonHangController, LienKetDonVangLai


class BoController:
    """Tạo hai Blueprint `cua_hang` (khách) và `quan_ly` (/quan-ly) từ các controller."""

    @staticmethod
    def cua_hang(cua_hang, quan_ly):
        bp = Blueprint("cua_hang", __name__)
        for controller in (
            SachController(cua_hang), GioHangController(cua_hang), DatHangController(cua_hang),
            DonHangController(cua_hang, quan_ly), TaiKhoanController(cua_hang),
        ):
            controller.dang_ky_vao(bp)
        return bp

    @staticmethod
    def quan_ly(quan_ly, mat_khau, thong_tin_cua_hang, thu_muc_anh, phien):
        bp = Blueprint("quan_ly", __name__, url_prefix="/quan-ly")
        xac_thuc = XacThucQuanLyController(mat_khau, phien)
        for controller in (
            xac_thuc, TongQuanController(quan_ly, xac_thuc.dung_mat_khau_mac_dinh),
            DonQuanLyController(quan_ly, thong_tin_cua_hang), SachQuanLyController(quan_ly, thu_muc_anh),
            NoiDungQuanLyController(quan_ly),
        ):
            controller.dang_ky_vao(bp)
        return bp


__all__ = ["BoController", "Controller", "LienKetDonVangLai", "route"]
