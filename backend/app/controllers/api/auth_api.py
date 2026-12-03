"""API tài khoản: đăng ký, đăng nhập (cấp JWT), hồ sơ, đăng nhập quản lý."""
from flask import abort, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from ...core.security import GioiHanThu
from ..base import route
from .base import ApiController
from .serializers import ChuyenJson


class XacThucApiController(ApiController):
    TRUONG_HO_SO = ("ho_ten", "dien_thoai", "dia_chi")

    def __init__(self, cua_hang, ma_jwt, mat_khau_quan_ly):
        self.cua_hang = cua_hang
        self.ma_jwt = ma_jwt
        self.gioi_han_thu = GioiHanThu()
        self._mat_khau_quan_ly = generate_password_hash(mat_khau_quan_ly)

    def _cap_ma(self, khach, ma_trang=200):
        return jsonify(token=self.ma_jwt.tao(khach.ma, "khach"), khach=ChuyenJson.khach(khach)), ma_trang

    def _qua_gioi_han(self):
        if not self.gioi_han_thu.ghi_nhan(request.remote_addr):
            abort(429, "Bạn đã thử đăng nhập quá nhiều lần. Hãy thử lại sau 15 phút.")

    @route("/auth/dang-ky", methods=["POST"])
    def dang_ky_api(self):
        du_lieu = self._du_lieu()
        khach = self.cua_hang.dang_ky(
            **{ten: self._chuoi(du_lieu, ten) for ten in ("ho_ten", "email", "dien_thoai", "dia_chi",
                                                           "mat_khau", "mat_khau_lai")},
        )
        return self._cap_ma(khach, 201)

    @route("/auth/dang-nhap", methods=["POST"])
    def dang_nhap_api(self):
        du_lieu = self._du_lieu()
        self._qua_gioi_han()
        khach = self.cua_hang.dang_nhap(self._chuoi(du_lieu, "email"), self._chuoi(du_lieu, "mat_khau"))
        if khach is None:
            abort(401, "Email hoặc mật khẩu không đúng.")
        self.gioi_han_thu.xoa(request.remote_addr)
        return self._cap_ma(khach)

    @route("/auth/quan-ly", methods=["POST"])
    def dang_nhap_quan_ly_api(self):
        nhap = self._chuoi(self._du_lieu(), "mat_khau")
        self._qua_gioi_han()
        if len(nhap) > 256 or not check_password_hash(self._mat_khau_quan_ly, nhap):
            abort(401, "Mật khẩu quản lý không đúng.")
        self.gioi_han_thu.xoa(request.remote_addr)
        return jsonify(token=self.ma_jwt.tao("quan_ly", "quan_ly"))

    @route("/toi")
    def toi_api(self):
        khach = self._khach()
        dem = self.cua_hang.dem_don_cua_khach(khach.ma)
        return jsonify(khach=ChuyenJson.khach(khach), so_don=sum(dem.values()),
                       so_don_dang_xu_ly=dem.get("cho_thanh_toan", 0) + dem.get("dang_giao", 0))

    @route("/toi", methods=["PUT"])
    def sua_toi_api(self):
        khach = self._khach()
        du_lieu = self._du_lieu()
        self.cua_hang.cap_nhat_ho_so(khach.ma, **{ten: self._chuoi(du_lieu, ten) for ten in self.TRUONG_HO_SO})
        return jsonify(khach=ChuyenJson.khach(self.cua_hang.lay_khach(khach.ma)))
