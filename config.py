"""Cấu hình ứng dụng: giá trị mặc định và đọc từ biến môi trường."""
import os
from pathlib import Path
from secrets import token_urlsafe
from tempfile import NamedTemporaryFile

from app.core.paths import DuongDan


class CauHinh:
    """Giá trị mặc định; `tu_moi_truong()` ghi đè bằng biến môi trường khi chạy thật."""

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 6 * 1024 * 1024
    NHA_SACH_DB = DuongDan.CSDL_MAC_DINH
    NHA_SACH_MAT_KHAU = "admin"
    NAP_DU_LIEU_MAU = False
    THU_MUC_ANH = DuongDan.ANH_TAI_LEN
    NGAN_HANG = {}
    CUA_HANG = {
        "ten": "Nhà Sách Tri Thức", "dia_chi": "128 Nguyễn Huệ, Quận 1, TP. Hồ Chí Minh",
        "dien_thoai": "19006868",
    }

    @classmethod
    def mac_dinh(cls):
        # SECRET_KEY ngẫu nhiên cho mỗi ứng dụng khi không được cấu hình (dùng trong test).
        gia_tri = {ten: getattr(cls, ten) for ten in dir(cls) if ten.isupper()}
        return gia_tri | {"SECRET_KEY": token_urlsafe(32), "CUA_HANG": dict(cls.CUA_HANG)}

    @classmethod
    def tu_moi_truong(cls):
        cau_hinh = {"NAP_DU_LIEU_MAU": True}
        for ten, bien in (
            ("NHA_SACH_DB", "NHA_SACH_DB"),
            ("NHA_SACH_MAT_KHAU", "NHA_SACH_MAT_KHAU"),
            ("SECRET_KEY", "NHA_SACH_KHOA"),
        ):
            if gia_tri := os.environ.get(bien):
                cau_hinh[ten] = gia_tri
        if "SECRET_KEY" not in cau_hinh:
            cau_hinh["SECRET_KEY"] = cls.khoa_bi_mat(DuongDan.INSTANCE / "khoa_bi_mat")
        thong_tin = {
            ten: gia_tri for ten in ("ten", "dia_chi", "dien_thoai")
            if (gia_tri := os.environ.get(f"NHA_SACH_{ten.upper()}"))
        }
        if thong_tin:
            cau_hinh["CUA_HANG"] = thong_tin
        cau_hinh["NGAN_HANG"] = {
            ten: os.environ.get(f"NHA_SACH_NGAN_HANG_{ten.upper()}", "")
            for ten in ("bin", "ten", "so_tk", "chu_tk")
        }
        return cau_hinh

    @staticmethod
    def khoa_bi_mat(duong_dan):
        """Đọc khóa ký phiên từ tệp; tạo một lần nếu chưa có (an toàn khi nhiều tiến trình cùng chạy)."""
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        khoa_ghi = duong_dan.with_name(duong_dan.name + ".lock")
        with khoa_ghi.open("a+b") as tep_khoa:
            if os.name == "nt":
                import msvcrt
                tep_khoa.seek(0)
                msvcrt.locking(tep_khoa.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(tep_khoa, fcntl.LOCK_EX)
            if not duong_dan.exists():
                with NamedTemporaryFile(dir=duong_dan.parent, delete=False, mode="w", encoding="ascii") as tep:
                    tam = Path(tep.name)
                    tep.write(token_urlsafe(48))
                try:
                    os.replace(tam, duong_dan)
                finally:
                    tam.unlink(missing_ok=True)
            khoa = duong_dan.read_text(encoding="ascii").strip()
            if not khoa:
                raise RuntimeError("Tệp khóa bí mật đang trống.")
            return khoa
