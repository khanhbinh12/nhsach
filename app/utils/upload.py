"""Lưu ảnh bìa tải lên với tên do ứng dụng tạo."""
from pathlib import Path
from secrets import token_hex

from ..core.errors import LoiNghiepVu


class LuuAnhBia:
    GIOI_HAN = 5 * 1024 * 1024
    DUOI_THEO_DAU_TEP = (
        (lambda d: d.startswith(b"\x89PNG\r\n\x1a\n"), ".png"),
        (lambda d: d.startswith(b"\xff\xd8\xff"), ".jpg"),
        (lambda d: d.startswith(b"RIFF") and d[8:12] == b"WEBP", ".webp"),
    )

    def __init__(self, thu_muc):
        self.thu_muc = Path(thu_muc)

    def luu(self, tep):
        if tep is None or not tep.filename:
            return None
        noi_dung = tep.stream.read(self.GIOI_HAN + 1)
        if len(noi_dung) > self.GIOI_HAN:
            raise LoiNghiepVu("Ảnh bìa tối đa 5 MB.")
        duoi = next((duoi for khop, duoi in self.DUOI_THEO_DAU_TEP if khop(noi_dung)), None)
        if duoi is None:
            raise LoiNghiepVu("Hãy tải ảnh PNG, JPEG hoặc WebP.")
        self.thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = self.thu_muc / (token_hex(16) + duoi)
        try:
            with duong_dan.open("xb") as file:
                file.write(noi_dung)
        except FileExistsError:
            raise
        except OSError:
            duong_dan.unlink(missing_ok=True)
            raise
        return duong_dan
