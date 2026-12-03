"""Ứng dụng web Nhà Sách Tri Thức (Flask)."""
from pathlib import Path

from flask import Flask, abort, send_from_directory

from .controllers import BoController
from .core.paths import DuongDan
from .core.security import PhienQuanLy
from .hooks import HookUngDung
from .services import BoDichVu, NapDuLieuMau


class UngDungNhaSach:
    """Dựng ứng dụng Flask: cấu hình, dịch vụ, controller và xử lý chung."""

    def __init__(self, cau_hinh=None, dich_vu=None):
        from config import CauHinh

        cau_hinh = dict(cau_hinh or {})
        thu_muc_template = cau_hinh.pop("template_folder", str(DuongDan.TEMPLATES))
        self.flask = Flask(__name__, template_folder=thu_muc_template, static_folder=str(DuongDan.STATIC))
        mac_dinh = CauHinh.mac_dinh()
        self.flask.config.from_mapping(mac_dinh)
        self.flask.config.update(cau_hinh)
        self.flask.config["CUA_HANG"] = mac_dinh["CUA_HANG"] | cau_hinh.get("CUA_HANG", {})
        self.dich_vu = dich_vu

    def _tao_dich_vu(self):
        if self.dich_vu is not None:
            return self.dich_vu
        cua_hang, quan_ly = BoDichVu.tao(self.flask.config["NHA_SACH_DB"])
        if self.flask.config["NAP_DU_LIEU_MAU"]:
            NapDuLieuMau(cua_hang.csdl).nap(DuongDan.SACH_MAU)
        return cua_hang, quan_ly

    def tao(self):
        app, config = self.flask, self.flask.config
        cua_hang, quan_ly = self._tao_dich_vu()
        phien_quan_ly = PhienQuanLy()
        app.extensions["nha_sach_cua_hang"] = cua_hang
        app.extensions["nha_sach_quan_ly"] = quan_ly
        HookUngDung(cua_hang, quan_ly, phien_quan_ly).gan_vao(app)
        app.register_blueprint(BoController.cua_hang(cua_hang, quan_ly))
        app.register_blueprint(BoController.quan_ly(
            quan_ly, config["NHA_SACH_MAT_KHAU"], config["CUA_HANG"], config["THU_MUC_ANH"], phien_quan_ly,
        ))
        app.add_url_rule("/bia-ebook/<ten>", view_func=self.bia_ebook)
        app.url_build_error_handlers.append(self._url_khong_tien_to)
        return app

    @staticmethod
    def bia_ebook(ten):
        if Path(ten).suffix.lower() not in {".jpg", ".png", ".webp"}:
            abort(404)
        return send_from_directory(DuongDan.BIA_EBOOK, ten)

    def _url_khong_tien_to(self, loi, endpoint, gia_tri):
        # Cho phép url_for("xem_gio") thay vì url_for("cua_hang.xem_gio") trong template.
        ten_moi = f"cua_hang.{endpoint}"
        if ten_moi in self.flask.view_functions:
            return self.flask.url_for(ten_moi, **gia_tri)
        return None


def create_app(cau_hinh=None, *, dich_vu=None):
    """Điểm vào chuẩn của Flask (flask --app app run)."""
    return UngDungNhaSach(cau_hinh, dich_vu).tao()


__all__ = ["UngDungNhaSach", "create_app"]
