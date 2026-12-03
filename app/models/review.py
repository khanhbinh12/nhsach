"""Đánh giá sao của khách và bài review của nhà sách."""
from dataclasses import dataclass
from datetime import datetime

from .book import Sach
from .customer import KhachHang
from .enums import TrangThaiReview


@dataclass
class DanhGia:
    ma: int
    ma_sach: int
    ma_khach: int
    so_sao: int
    noi_dung: str
    tao_luc: datetime
    an: bool


@dataclass(frozen=True)
class DanhGiaCongKhai:
    danh_gia: DanhGia
    ten_khach: str


@dataclass(frozen=True)
class DanhGiaQuanLy:
    danh_gia: DanhGia
    sach: Sach
    khach: KhachHang


@dataclass(frozen=True)
class SachCuaReview:
    tieu_de: str
    tac_gia: str
    anh_bia: str | None


@dataclass
class BaiReview:
    ma: int
    ma_sach: int
    tieu_de: str
    noi_dung: str
    tac_gia_review: str
    trang_thai: TrangThaiReview
    tao_luc: datetime
    duyet_luc: datetime | None
    sach: SachCuaReview | None = None
