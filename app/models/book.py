"""Sách, danh mục và bìa tự vẽ."""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DanhMuc:
    ma: int
    ten: str
    duong_dan: str
    thu_tu: int


@dataclass(frozen=True)
class DanhMucDemSach:
    danh_muc: DanhMuc
    so_sach: int
    so_sach_dang_ban: int


@dataclass(frozen=True)
class BiaSach:
    dong_tieu_de: tuple[str, ...]
    co_chu: int
    mau_chu: str
    mau_phu: str
    khuon: str

    @staticmethod
    def do_sang(mau):
        rgb = [int(mau[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        tuyen_tinh = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
        return sum(a * b for a, b in zip(tuyen_tinh, (0.2126, 0.7152, 0.0722), strict=True))

    @classmethod
    def tao(cls, tieu_de, mau_bia, duong_dan_danh_muc: str | None):
        if duong_dan_danh_muc is not None and not isinstance(duong_dan_danh_muc, str):
            raise TypeError("Danh mục bìa phải là slug dạng chuỗi hoặc None.")
        dong = []
        hien_tai = ""
        for tu in (tieu_de or "Sách chưa đặt tên").split():
            if hien_tai and len(hien_tai) + len(tu) + 1 > 15:
                dong.append(hien_tai)
                hien_tai = ""
            hien_tai = f"{hien_tai} {tu}".strip()
        if hien_tai:
            dong.append(hien_tai)
        if len(dong) > 4:
            dong = dong[:3] + [dong[3][:13] + "…"]

        mau_bia = mau_bia or "#2b4c7e"
        nen = cls.do_sang(mau_bia)
        mau = "#ffffff" if 1.05 / (nen + 0.05) >= 4.5 else "#1a1a1a"
        # Một số tông trung gian cần chữ đen để đạt tương phản trên màu nền đã lưu.
        if mau == "#1a1a1a" and (nen + 0.05) / (cls.do_sang(mau) + 0.05) < 4.5:
            mau = "#000000"
        khuon = {
            "van-hoc": "co_dien", "kinh-te": "hien_dai", "ky-nang-song": "ky_nang",
            "thieu-nhi": "thieu_nhi", "khoa-hoc": "hien_dai", "lich-su": "co_dien",
            "nuoi-day-con": "ky_nang", "tieu-thuyet": "co_dien",
        }.get(duong_dan_danh_muc, "hien_dai")
        co_chu = {3: 20, 4: 18}.get(len(dong), 23)
        return cls(tuple(dong), co_chu, mau, mau, khuon)


@dataclass
class Sach:
    ma: int
    tieu_de: str
    tac_gia: str
    nha_xuat_ban: str | None
    nam_xuat_ban: int | None
    so_trang: int | None
    gia: int
    gia_bia: int
    ton_kho: int
    mo_ta: str
    ma_danh_muc: int
    anh_bia: str | None
    mau_bia: str
    dang_ban: bool
    ngay_them: datetime
    da_ban: int = 0
    diem_tb: float = 0
    so_danh_gia: int = 0
    duong_dan_danh_muc: str | None = None
    co_review: bool = False
    so_ban_that: int = 0

    @property
    def bia(self):
        return BiaSach.tao(self.tieu_de, self.mau_bia, self.duong_dan_danh_muc)
