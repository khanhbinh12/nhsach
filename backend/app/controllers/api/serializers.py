"""Đổi đối tượng nghiệp vụ sang dữ liệu JSON (chỉ trường được phép, không lộ mật khẩu băm)."""
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from enum import Enum


class ChuyenJson:
    AN = frozenset({"mat_khau_bam"})

    @classmethod
    def gia_tri(cls, x):
        """Chuyển đệ quy dataclass / list / dict / ngày giờ sang kiểu JSON."""
        if is_dataclass(x) and not isinstance(x, type):
            return {f.name: cls.gia_tri(getattr(x, f.name)) for f in fields(x) if f.name not in cls.AN}
        if isinstance(x, dict):
            return {str(k): cls.gia_tri(v) for k, v in x.items() if k not in cls.AN}
        if isinstance(x, (list, tuple, set, frozenset)):
            return [cls.gia_tri(v) for v in x]
        if isinstance(x, (datetime, date)):
            return x.isoformat()
        if isinstance(x, Enum):
            return x.value
        return x

    @classmethod
    def sach(cls, s):
        return cls.gia_tri(s) | {"bia": cls.gia_tri(s.bia)}

    @classmethod
    def danh_sach_sach(cls, ds):
        return [cls.sach(s) for s in ds]

    @staticmethod
    def khach(k):
        return dict(ma=k.ma, ho_ten=k.ho_ten, email=k.email, dien_thoai=k.dien_thoai,
                    dia_chi=k.dia_chi, ngay_tao=k.ngay_tao.isoformat())

    @classmethod
    def trang(cls, t, muc=None):
        return dict(muc=muc if muc is not None else cls.gia_tri(t.muc), trang=t.trang,
                    so_trang=t.so_trang, tong=t.tong)

    @classmethod
    def gio(cls, xem):
        ma = xem.ma_giam_gia
        return dict(
            muc=[dict(sach=cls.sach(m.sach), so_luong=m.so_luong, thanh_tien=m.thanh_tien) for m in xem.muc],
            tam_tinh=xem.tam_tinh, giam_gia=xem.giam_gia, phi_giao=xem.phi_giao, tong=xem.tong,
            ma_giam_gia=cls.gia_tri(ma) if ma else None, loi_ma_giam_gia=xem.loi_ma_giam_gia,
            canh_bao=list(xem.canh_bao), con_thieu_mien_phi=xem.con_thieu_mien_phi,
        )

    @classmethod
    def don(cls, d, **them):
        du_lieu = cls.gia_tri(d)
        du_lieu["muc"] = [cls.gia_tri(m) | {"thanh_tien": m.thanh_tien, "bia": cls.gia_tri(m.bia)} for m in d.muc]
        du_lieu |= {"nhan_trang_thai": d.trang_thai.nhan, "nhan_phuong_thuc": d.phuong_thuc.nhan}
        return du_lieu | them
