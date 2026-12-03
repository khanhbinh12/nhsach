"""Lớp gốc cho controller REST API: đọc JSON, đòi đăng nhập bằng JWT."""
from flask import abort, g, request

from ..base import Controller


class ApiController(Controller):
    @staticmethod
    def _du_lieu():
        """Thân request dạng JSON object; sai định dạng thì 400."""
        du_lieu = request.get_json(silent=True)
        if not isinstance(du_lieu, dict):
            abort(400, "Thân yêu cầu phải là JSON object.")
        return du_lieu

    @staticmethod
    def _chuoi(du_lieu, ten):
        gia_tri = du_lieu.get(ten, "")
        return gia_tri if isinstance(gia_tri, str) else ""

    @staticmethod
    def _khach():
        if g.khach is None:
            abort(401, "Hãy đăng nhập.")
        return g.khach

    @staticmethod
    def _quan_ly():
        if not g.la_quan_ly:
            abort(401, "Hãy đăng nhập quản lý.")
