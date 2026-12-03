"""Mã JWT cho REST API: ký bằng SECRET_KEY của ứng dụng, có hạn dùng và vai trò."""
from datetime import datetime, timedelta, timezone

import jwt


class MaJWT:
    THUAT_TOAN = "HS256"
    VAI_TRO = ("khach", "quan_ly")

    def __init__(self, khoa_bi_mat, so_gio=24):
        self.khoa = khoa_bi_mat
        self.han = timedelta(hours=so_gio)

    def tao(self, chu_the, vai_tro):
        if vai_tro not in self.VAI_TRO:
            raise ValueError("Vai trò không hợp lệ.")
        luc = datetime.now(timezone.utc)
        # PyJWT 2.10+ bắt buộc "sub" là chuỗi.
        noi_dung = {"sub": str(chu_the), "vai_tro": vai_tro, "iat": luc, "exp": luc + self.han}
        return jwt.encode(noi_dung, self.khoa, algorithm=self.THUAT_TOAN)

    def doc(self, ma):
        """Trả (chủ thể, vai trò) hoặc None nếu mã sai chữ ký, hết hạn hay thiếu trường."""
        try:
            noi_dung = jwt.decode(ma, self.khoa, algorithms=[self.THUAT_TOAN], options={"require": ["sub", "exp"]})
        except jwt.PyJWTError:
            return None
        if noi_dung.get("vai_tro") not in self.VAI_TRO:
            return None
        return noi_dung["sub"], noi_dung["vai_tro"]
