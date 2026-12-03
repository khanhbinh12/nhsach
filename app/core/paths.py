"""Đường dẫn gốc của dự án, gom về một chỗ."""
from pathlib import Path


class DuongDan:
    GOC = Path(__file__).resolve().parents[2]
    UNG_DUNG = GOC / "app"
    DU_LIEU = GOC / "data"
    BIA_EBOOK = DU_LIEU / "covers"
    SACH_MAU = DU_LIEU / "sample_books.json"
    TEMPLATES = UNG_DUNG / "templates"
    STATIC = UNG_DUNG / "static"
    ANH_TAI_LEN = STATIC / "uploads"
    INSTANCE = GOC / "instance"
    CSDL_MAC_DINH = GOC / "nha_sach.db"
