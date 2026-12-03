"""Giỏ hàng và mã giảm giá lưu trong session của trình duyệt."""
from flask import flash, session


class GioHangPhien:
    def __init__(self, cua_hang):
        self.cua_hang = cua_hang

    @staticmethod
    def doc():
        return {int(ma): so_luong for ma, so_luong in session.get("gio", {}).items()}

    @staticmethod
    def luu(gio):
        session["gio"] = {str(ma): so_luong for ma, so_luong in gio.items()}

    def tinh(self, gio):
        """Tính giỏ với mã đang áp; bỏ mã khỏi session nếu nó không còn dùng được."""
        ma = session.get("ma_giam_gia")
        xem = self.cua_hang.xem_gio(gio, ma)
        if ma and (xem.ma_giam_gia is None or not xem.muc):
            session.pop("ma_giam_gia", None)
            flash(xem.loi_ma_giam_gia or f"Đã bỏ mã {ma} vì giỏ hàng đang trống.", "loi")
            return self.cua_hang.xem_gio(gio)
        return xem
