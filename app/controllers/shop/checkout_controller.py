"""Trang đặt hàng: nhập thông tin giao hàng, áp mã và tạo đơn."""
from secrets import token_urlsafe

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from ...core.errors import LoiNghiepVu
from ..base import Controller, route
from .cart_session import GioHangPhien
from .order_controller import LienKetDonVangLai


class DatHangController(Controller):
    TRUONG_GIAO = ("ho_ten", "dien_thoai", "dia_chi")

    def __init__(self, cua_hang):
        self.cua_hang = cua_hang
        self.gio = GioHangPhien(cua_hang)

    @staticmethod
    def _ma_thao_tac():
        """Mã chống gửi đặt hàng hai lần, sống tới khi đơn được tạo."""
        ma = session.get("ma_thao_tac_dat_hang")
        if ma is None:
            ma = session["ma_thao_tac_dat_hang"] = token_urlsafe(24)
        return ma

    def _doi_ma(self, gio, hanh_dong, ma):
        if hanh_dong == "bo_ma":
            session.pop("ma_giam_gia", None)
            return self.cua_hang.xem_gio(gio), "", {}
        xem = self.cua_hang.xem_gio(gio, ma)
        if xem.ma_giam_gia is None or not xem.muc:
            loi = xem.loi_ma_giam_gia or "Hãy nhập mã giảm giá và thêm sách vào giỏ."
            return self.cua_hang.xem_gio(gio, session.get("ma_giam_gia")), ma, {"ma_giam_gia": loi}
        session["ma_giam_gia"] = xem.ma_giam_gia.ma
        return xem, ma, {}

    def _tao_don(self, gio, mac_dinh, ma_thao_tac, ma_giam_gia, vang_lai):
        ma_gui = request.form.get("ma_thao_tac", "")
        if ma_gui not in (ma_thao_tac, session.get("ma_thao_tac_dat_hang_truoc")):
            raise LoiNghiepVu("Hãy tải lại trang đặt hàng.")
        don = self.cua_hang.dat_hang(
            gio, mac_dinh, ma_gui, ma_giam_gia, getattr(g.khach, "ma", None), vang_lai=vang_lai,
        )
        if ma_gui == ma_thao_tac:
            session["ma_thao_tac_dat_hang_truoc"] = ma_gui
            session.pop("ma_thao_tac_dat_hang", None)
            self.gio.luu({})
            session.pop("ma_giam_gia", None)
        if vang_lai:
            flash("Đặt hàng thành công.", "tot")
            return redirect(url_for("xem_don_vang_lai", khoa=LienKetDonVangLai.tao(don.ma_tra_cuu)))
        flash("Đặt hàng thành công. Bạn có thể theo dõi trong mục Đơn hàng.", "tot")
        return redirect(url_for("xem_don", ma_tra_cuu=don.ma_tra_cuu))

    @route("/dat-hang", methods=["GET", "POST"])
    def dat_hang(self):
        vang_lai = g.khach is None and request.args.get("vang_lai") == "1"
        if g.khach is None and not vang_lai:
            return redirect(url_for("dang_nhap", tiep=url_for("dat_hang")))
        gio = self.gio.doc()
        xem = self.gio.tinh(gio) if request.method == "GET" else None
        ma_giam_gia = session.get("ma_giam_gia")
        if request.method == "POST" and "ma_giam_gia" in request.form:
            ma_giam_gia = request.form["ma_giam_gia"].strip().upper() or None
        ma_thao_tac = self._ma_thao_tac()
        giao_toi = {ten: getattr(g.khach, ten, "") or "" for ten in self.TRUONG_GIAO}
        mo_form_giao = not giao_toi["dia_chi"].strip()
        mac_dinh = dict(giao_toi, phuong_thuc="cod", ghi_chu="")
        loi, loi_truong, ma_trang = None, {}, 200
        if request.method == "POST":
            giao_toi = {ten: request.form.get(ten, "").strip() or gia_tri for ten, gia_tri in giao_toi.items()}
            mac_dinh = dict(giao_toi, phuong_thuc=request.form.get("phuong_thuc", ""),
                            ghi_chu=request.form.get("ghi_chu", ""))
            hanh_dong = request.form.get("hanh_dong", "dat")
            if hanh_dong in ("ap_ma", "bo_ma"):
                xem, ma_giam_gia, loi_truong = self._doi_ma(gio, hanh_dong, ma_giam_gia or "")
                ma_trang = 400 if loi_truong else 200
            elif hanh_dong != "dat":
                abort(400)
            else:
                try:
                    return self._tao_don(gio, mac_dinh, ma_thao_tac, ma_giam_gia, vang_lai)
                except LoiNghiepVu as exc:
                    loi, loi_truong, ma_trang = str(exc), getattr(exc, "loi_truong", {}), 400
                    xem = self.cua_hang.xem_gio(gio, ma_giam_gia)
                    mo_form_giao = mo_form_giao or any(ten in loi_truong for ten in giao_toi)
        return render_template(
            "checkout.html", gio=xem, ma_giam_gia=ma_giam_gia or "",
            giao_toi=giao_toi, mo_form_giao=mo_form_giao,
            mac_dinh=mac_dinh, ma_thao_tac=ma_thao_tac, loi=loi, loi_truong=loi_truong,
        ), ma_trang
