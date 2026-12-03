"""Đường dẫn gốc của dự án, gom về một chỗ."""
from pathlib import Path


class DuongDan:
    GOC = Path(__file__).resolve().parents[2]  # thư mục backend/
    UNG_DUNG = GOC / "app"
    DU_LIEU = GOC / "data"
    BIA_EBOOK = DU_LIEU / "covers"
    SACH_MAU = DU_LIEU / "sample_books.json"
    STATIC = UNG_DUNG / "static"
    REACT_DIST = GOC.parent / "frontend" / "dist"
    ANH_TAI_LEN = STATIC / "uploads"
    INSTANCE = GOC / "instance"
    CSDL_MAC_DINH = GOC / "nha_sach.db"
