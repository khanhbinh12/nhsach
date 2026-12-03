"""Khách hàng và số điện thoại."""
from dataclasses import dataclass, field
from datetime import datetime
import re


class SoDienThoai:
    @staticmethod
    def chuan_hoa(gia_tri):
        so = re.sub(r"[\s.()\-]", "", gia_tri)
        if so.startswith("+84"):
            so = "0" + so[3:]
        elif so.startswith("84"):
            so = "0" + so[2:]
        return so if re.fullmatch(r"0[0-9]{9}", so) else None


@dataclass
class KhachHang:
    ma: int
    ho_ten: str
    email: str
    dien_thoai: str
    dia_chi: str
    mat_khau_bam: str = field(repr=False)
    ngay_tao: datetime


@dataclass(frozen=True)
class KhachTongHop:
    khach: KhachHang
    so_don: int
    tong_chi: int
