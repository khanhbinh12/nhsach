"""Tạo SVG mã QR nhận chuyển khoản (VietQR) hoặc mã mô phỏng khi chưa cấu hình ngân hàng."""
from binascii import crc_hqx
from io import BytesIO
import re

from ..models import TrangThaiDon


class MaQRThanhToan:
    def __init__(self, ngan_hang):
        self.ngan_hang = ngan_hang

    @staticmethod
    def _truong(ma, gia_tri):
        return f"{ma}{len(gia_tri.encode('ascii')):02d}{gia_tri}"

    @classmethod
    def noi_dung_vietqr(cls, bin_ngan_hang, so_tk, so_tien, noi_dung_ck):
        if not re.fullmatch(r"[0-9]{6}", bin_ngan_hang) or not re.fullmatch(r"[0-9]{1,19}", so_tk):
            raise ValueError("BIN ngân hàng hoặc số tài khoản không hợp lệ.")
        truong = cls._truong
        tai_khoan = truong("00", bin_ngan_hang) + truong("01", so_tk)
        nguoi_nhan = truong("00", "A000000727") + truong("01", tai_khoan) + truong("02", "QRIBFTTA")
        payload = (
            truong("00", "01") + truong("01", "12") + truong("38", nguoi_nhan)
            + truong("53", "704") + truong("54", str(so_tien)) + truong("58", "VN")
            + truong("62", truong("08", noi_dung_ck)) + "6304"
        )
        return payload + f"{crc_hqx(payload.encode('ascii'), 0xffff):04X}"

    def cho_don(self, don):
        """Trả (svg, thông tin tài khoản) hoặc (None, None) khi đơn không cần QR."""
        if (not don.phuong_thuc.chinh_sach.can_qr() or don.da_thanh_toan
                or don.trang_thai == TrangThaiDon.DA_HUY or not don.tong):
            return None, None
        import segno

        noi_dung_ck = f"NHASACH {don.ma_tra_cuu}"
        if all(self.ngan_hang.get(ten) for ten in ("bin", "ten", "so_tk", "chu_tk")):
            payload = self.noi_dung_vietqr(self.ngan_hang["bin"], self.ngan_hang["so_tk"], don.tong, noi_dung_ck)
            thong_tin = {ten: self.ngan_hang[ten] for ten in ("ten", "so_tk", "chu_tk")}
        else:
            payload = f"DEMO - KHONG CHUYEN TIEN - {noi_dung_ck} - {don.tong} VND"
            thong_tin = {
                "ten": "Mô phỏng — không chuyển tiền", "so_tk": "Không có tài khoản thật",
                "chu_tk": "Nhà sách trình diễn",
            }
        tep = BytesIO()
        segno.make_qr(payload, error="m").save(tep, kind="svg", xmldecl=False, svgns=True, scale=4)
        return tep.getvalue().decode("utf-8"), dict(thong_tin, noi_dung_ck=noi_dung_ck)
