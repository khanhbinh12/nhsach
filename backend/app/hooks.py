"""Header phản hồi và lỗi JSON dùng chung."""
from flask import jsonify, request
from werkzeug.exceptions import HTTPException


class HookUngDung:
    @classmethod
    def gan_vao(cls, app):
        app.after_request(cls.them_header)
        app.register_error_handler(HTTPException, cls.trang_loi)

    @staticmethod
    def them_header(phan_hoi):
        phan_hoi.headers["X-Content-Type-Options"] = "nosniff"
        phan_hoi.headers["X-Frame-Options"] = "DENY"
        if request.path.startswith(("/don-vang-lai/", "/api/don-vang-lai")):
            phan_hoi.headers["Referrer-Policy"] = "no-referrer"
            phan_hoi.headers["Cache-Control"] = "private, no-store"
        else:
            phan_hoi.headers["Referrer-Policy"] = "same-origin"
        return phan_hoi

    @staticmethod
    def trang_loi(exc):
        return jsonify(loi=exc.description, loi_truong={}), exc.code
