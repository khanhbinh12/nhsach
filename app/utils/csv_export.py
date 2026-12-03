"""Xuất CSV UTF-8 có BOM để Excel đọc đúng tiếng Việt."""
import csv
from io import StringIO
import re


class DienThoaiExcel(str):
    """Số điện thoại cần giữ số 0 đầu khi mở bằng Excel."""


class XuatCSV:
    COT_DON = ("Mã tra cứu", "Họ tên", "Điện thoại", "Địa chỉ", "Trạng thái", "Phương thức",
               "Tạm tính", "Giảm giá", "Phí giao", "Tổng", "Tạo lúc")

    @classmethod
    def tao(cls, cot, dong):
        tep = StringIO(newline="")
        ghi = csv.writer(tep)
        ghi.writerow(cot)
        ghi.writerows([cls._o(o) for o in hang] for hang in dong)
        return tep.getvalue().encode("utf-8-sig")

    @staticmethod
    def dong_don(dong):
        return (
            dong.ma_tra_cuu, dong.ho_ten, DienThoaiExcel(dong.dien_thoai), dong.dia_chi,
            dong.trang_thai.nhan, dong.phuong_thuc.nhan, dong.tam_tinh, dong.giam_gia,
            dong.phi_giao, dong.tong, dong.tao_luc.strftime("%d/%m/%Y %H:%M"),
        )

    @staticmethod
    def _o(gia_tri):
        if isinstance(gia_tri, DienThoaiExcel) and re.fullmatch(r"[0-9]{8,15}", gia_tri):
            return f'="{gia_tri}"'
        # Chặn chèn công thức Excel từ dữ liệu khách nhập.
        if isinstance(gia_tri, str) and gia_tri.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")):
            return "'" + gia_tri
        if isinstance(gia_tri, str) and gia_tri.startswith(("\t", "\r", "\n")):
            return "'" + gia_tri
        return gia_tri
