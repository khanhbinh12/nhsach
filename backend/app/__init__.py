"""Ứng dụng nhà sách Flask phục vụ REST API và bản build React."""
from pathlib import Path

from flask import Flask, abort, send_from_directory
from werkzeug.routing import IntegerConverter

from .controllers.api import BoApi
from .core.paths import DuongDan
from .hooks import HookUngDung
from .services import BoDichVu, NapDuLieuMau


class SoNguyenSQLite(IntegerConverter):
    """`<int:...>` trên URL không vượt số nguyên 64-bit của SQLite; vượt thì 404 thay vì lỗi 500."""

    def __init__(self, map, *args, **kwargs):
        kwargs.setdefault("max", 2**63 - 1)
        super().__init__(map, *args, **kwargs)


class UngDungNhaSach:
    def __init__(self, cau_hinh=None, dich_vu=None):
        from config import CauHinh

        cau_hinh = dict(cau_hinh or {})
        self.flask = Flask(__name__, template_folder=None, static_folder=str(DuongDan.STATIC))
        self.flask.url_map.converters["int"] = SoNguyenSQLite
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
        app.extensions["nha_sach_cua_hang"] = cua_hang
        app.extensions["nha_sach_quan_ly"] = quan_ly
        HookUngDung.gan_vao(app)
        app.register_blueprint(BoApi(cua_hang, quan_ly, config["SECRET_KEY"], config["NHA_SACH_MAT_KHAU"]).tao())
        app.add_url_rule("/assets/<path:ten>", view_func=self.tai_nguyen_react)
        app.add_url_rule("/bia-ebook/<ten>", view_func=self.bia_ebook)
        app.add_url_rule("/", defaults={"duong_dan": ""}, view_func=self.trang_react)
        app.add_url_rule("/<path:duong_dan>", view_func=self.trang_react)
        return app

    @staticmethod
    def trang_react(duong_dan):
        if duong_dan.split("/")[0] in {"api", "assets", "static", "bia-ebook"}:
            abort(404)
        if not (DuongDan.REACT_DIST / "index.html").is_file():
            return "Chưa có bản React. Chạy npm --prefix ../frontend run build rồi tải lại trang.", 503
        phan_hoi = send_from_directory(DuongDan.REACT_DIST, "index.html")
        phan_hoi.headers["Cache-Control"] = "no-cache"
        return phan_hoi

    @staticmethod
    def tai_nguyen_react(ten):
        return send_from_directory(DuongDan.REACT_DIST / "assets", ten)

    @staticmethod
    def bia_ebook(ten):
        if Path(ten).suffix.lower() not in {".jpg", ".png", ".webp"}:
            abort(404)
        return send_from_directory(DuongDan.BIA_EBOOK, ten)


def create_app(cau_hinh=None, *, dich_vu=None):
    return UngDungNhaSach(cau_hinh, dich_vu).tao()


__all__ = ["UngDungNhaSach", "create_app"]
