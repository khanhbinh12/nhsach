"""Mã giảm giá và các quy tắc tính giảm."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


class QuyTacGiamGia(ABC):
    @abstractmethod
    def tinh_giam(self, tam_tinh, gia_tri):
        """Tính mức giảm trước khi áp giới hạn theo giá trị đơn."""

    def gia_tri_hop_le(self, gia_tri):
        return gia_tri >= 1

    @staticmethod
    def theo_kieu(kieu):
        try:
            return _QUY_TAC_GIAM_GIA[kieu]
        except KeyError as exc:
            raise ValueError("Kiểu giảm giá không hợp lệ.") from exc


class GiamPhanTram(QuyTacGiamGia):
    def tinh_giam(self, tam_tinh, gia_tri):
        return tam_tinh * gia_tri // 100

    def gia_tri_hop_le(self, gia_tri):
        return super().gia_tri_hop_le(gia_tri) and gia_tri <= 100


class GiamSoTien(QuyTacGiamGia):
    def tinh_giam(self, tam_tinh, gia_tri):
        return gia_tri


_QUY_TAC_GIAM_GIA = {"phan_tram": GiamPhanTram(), "tien": GiamSoTien()}


@dataclass
class MaGiamGia:
    ma: str
    kieu: str
    gia_tri: int
    don_toi_thieu: int
    het_han: date | None
    so_luot_toi_da: int | None
    da_dung: int
    dang_bat: bool

    def tinh_giam(self, tam_tinh, hom_nay):
        if self.ly_do(tam_tinh, hom_nay):
            return None
        muc_giam = QuyTacGiamGia.theo_kieu(self.kieu).tinh_giam(tam_tinh, self.gia_tri)
        return min(tam_tinh, muc_giam)

    def ly_do(self, tam_tinh, hom_nay):
        if not self.dang_bat:
            return f"Mã {self.ma} hiện không hoạt động."
        if self.het_han is not None and self.het_han < hom_nay:
            return f"Mã {self.ma} đã hết hạn."
        if self.so_luot_toi_da is not None and self.da_dung >= self.so_luot_toi_da:
            return f"Mã {self.ma} đã hết lượt."
        if tam_tinh < self.don_toi_thieu:
            them = f"{self.don_toi_thieu - tam_tinh:,}".replace(",", ".")
            return f"Cần mua thêm {them} đ để dùng mã {self.ma}."
        return None
