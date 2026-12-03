"""Liên kết riêng để khách vãng lai xem và hủy đơn trên cùng trình duyệt hoặc máy khác."""
from flask import current_app
from itsdangerous import URLSafeSerializer


class LienKetDonVangLai:
    @staticmethod
    def _ky():
        return URLSafeSerializer(current_app.secret_key, salt="don-vang-lai-v1")

    @classmethod
    def tao(cls, ma_tra_cuu):
        return cls._ky().dumps(ma_tra_cuu)

    @classmethod
    def doc(cls, khoa):
        return cls._ky().loads(khoa)
