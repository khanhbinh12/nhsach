"""Một trang kết quả."""
from dataclasses import dataclass


@dataclass
class Trang:
    muc: list
    trang: int
    so_trang: int
    tong: int
