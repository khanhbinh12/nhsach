"""Lớp controller gốc: mỗi route là một phương thức, đăng ký vào Blueprint khi khởi tạo ứng dụng."""
from flask import flash, redirect, url_for

from ..core.errors import LoiNghiepVu


def route(duong_dan, **tuy_chon):
    """Gắn một URL cho phương thức; một phương thức có thể có nhiều URL."""
    def gan(ham):
        ham.__dict__.setdefault("_cac_route", []).append((duong_dan, tuy_chon))
        return ham
    return gan


class Controller:
    def dang_ky_vao(self, blueprint):
        # Tên endpoint = tên phương thức, nên url_for trong template giữ nguyên như cũ.
        for ten in dir(type(self)):
            cac_route = getattr(getattr(type(self), ten), "_cac_route", ())
            ham = getattr(self, ten)
            for duong_dan, tuy_chon in cac_route:
                blueprint.add_url_rule(duong_dan, endpoint=ten, view_func=ham, **tuy_chon)
        return blueprint

    @staticmethod
    def _thuc_hien(dich, ham, *doi_so, thong_bao="Đã cập nhật."):
        """Chạy một thao tác dịch vụ, báo kết quả bằng flash rồi chuyển về trang `dich`."""
        try:
            ham(*doi_so)
            flash(thong_bao, "tot")
        except LoiNghiepVu as exc:
            flash(str(exc), "loi")
        return redirect(url_for(dich))
