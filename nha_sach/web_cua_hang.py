"""Blueprint các trang và thao tác của khách."""
from dataclasses import asdict
from secrets import token_urlsafe
from types import SimpleNamespace

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, session, url_for
from itsdangerous import BadData, URLSafeSerializer
from markupsafe import Markup
from werkzeug.local import LocalProxy

from .loi import KhongTimThay, LoiNghiepVu
from .phien import GioiHanThu
from .qr import thong_tin_qr


bp = Blueprint("cua_hang", __name__)
_cau_hinh = LocalProxy(lambda: current_app.extensions["web_cua_hang"])
cua_hang = LocalProxy(lambda: _cau_hinh.dich_vu)
quan_ly = LocalProxy(lambda: _cau_hinh.quan_ly)
thu_khach = LocalProxy(lambda: _cau_hinh.thu_khach)


def tao_cua_hang(dich_vu, quan_ly):
    current_app.extensions["web_cua_hang"] = SimpleNamespace(
        dich_vu=dich_vu, quan_ly=quan_ly, thu_khach=GioiHanThu(),
    )
    return bp


def ma_vua_xem():
    return session.get("vua_xem", [])


@bp.get("/")
def trang_chu():
    return render_template("trang_chu.html", **cua_hang.trang_chu(ma_vua_xem()))

@bp.get("/sach")
def danh_sach():
    bo_loc = dict(
        q=request.args.get("q", "").strip(),
        danh_muc=request.args.get("danh_muc", "").strip(),
        gia_tu=request.args.get("gia_tu", type=int),
        gia_den=request.args.get("gia_den", type=int),
        sap_xep=request.args.get("sap_xep") or None,
        tac_gia=request.args.get("tac_gia", "").strip(),
        giam_gia=request.args.get("giam_gia") == "1",
        con_hang=request.args.get("con_hang") == "1",
        co_review=request.args.get("co_review") == "1",
        trang=request.args.get("trang", 1, type=int),
    )
    return render_template("danh_sach.html", **cua_hang.tim_sach(**bo_loc))

@bp.get("/api/goi-y")
def goi_y():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])
    return jsonify([
        dict(ma=sach.ma, tieu_de=sach.tieu_de, tac_gia=sach.tac_gia, gia=sach.gia,
             anh_bia=sach.anh_bia, bia=None if sach.anh_bia else asdict(sach.bia),
             mau_bia=sach.mau_bia, con_hang=sach.ton_kho > 0)
        for sach in cua_hang.goi_y_sach(q)
    ])


@bp.get("/sach/<int:ma>")
def chi_tiet(ma):
    try:
        du_lieu = cua_hang.chi_tiet_sach(ma, ma_vua_xem())
    except KhongTimThay:
        abort(404)
    if request.method == "GET":
        session["vua_xem"] = [ma, *(muc for muc in ma_vua_xem() if muc != ma)][:8]
    co_the, cua_toi = cua_hang.thong_tin_danh_gia(ma, g.khach.ma if g.khach else None)
    return render_template(
        "chi_tiet.html", **du_lieu, co_the_danh_gia=co_the, danh_gia_cua_toi=cua_toi,
    )

def gio_hang():
    return {int(ma): so_luong for ma, so_luong in session.get("gio", {}).items()}

def luu_gio(gio):
    session["gio"] = {str(ma): so_luong for ma, so_luong in gio.items()}

def duong_noi_bo(tiep, mac_dinh):
    if tiep.startswith("/") and not tiep.startswith("//") and "\\" not in tiep:
        if not any(ord(c) < 32 for c in tiep):
            return tiep
    return mac_dinh

def tinh_gio_phien(gio):
    ma = session.get("ma_giam_gia")
    xem = cua_hang.xem_gio(gio, ma)
    if ma and (xem.ma_giam_gia is None or not xem.muc):
        session.pop("ma_giam_gia", None)
        flash(xem.loi_ma_giam_gia or f"Đã bỏ mã {ma} vì giỏ hàng đang trống.", "loi")
        return cua_hang.xem_gio(gio)
    return xem

@bp.get("/gio")
def xem_gio():
    gio = gio_hang()
    xem = tinh_gio_phien(gio)
    con_ban = {muc.sach.ma for muc in xem.muc}
    if gio.keys() - con_ban:
        luu_gio({ma: so_luong for ma, so_luong in gio.items() if ma in con_ban})
    return render_template("gio_hang.html", gio=xem)

@bp.post("/gio/them")
@bp.post("/gio/sua")
def cap_nhat_gio():
    them = request.path == "/gio/them"
    tra_json = them and request.accept_mimetypes["application/json"] > 0 and any(
        kieu == "application/json" for kieu, _ in request.accept_mimetypes
    )
    ma = request.form.get("ma", type=int)
    so_luong = request.form.get("so_luong", type=int)
    if them and "so_luong" not in request.form:
        so_luong = 1
    gio = gio_hang()
    try:
        if not ma or so_luong is None or so_luong < (1 if them else 0):
            raise LoiNghiepVu("Số lượng không hợp lệ.")
        neu_luu = gio.get(ma, 0) + so_luong if them else so_luong
        if neu_luu:
            sach = cua_hang.sach_dang_ban(ma)
            if neu_luu > sach.ton_kho:
                raise LoiNghiepVu("Số lượng vượt tồn kho.")
            gio[ma] = neu_luu
        else:
            gio.pop(ma, None)
        luu_gio(gio)
        if session.get("ma_giam_gia"):
            tinh_gio_phien(gio)
        if tra_json:
            return jsonify(ok=True, so_trong_gio=sum(gio.values()), ten_sach=sach.tieu_de)
        if them:
            flash(Markup('Đã thêm «{}» vào giỏ. <a href="{}">Xem giỏ hàng</a>.').format(
                sach.tieu_de, url_for("xem_gio"),
            ), "tot")
    except LoiNghiepVu as exc:
        if tra_json:
            return jsonify(ok=False, so_trong_gio=sum(gio.values()), ten_sach=None, loi=str(exc)), 400
        flash(str(exc), "loi")
    return redirect(duong_noi_bo(request.form.get("tiep", ""), url_for("xem_gio")))

@bp.post("/gio/ma-giam-gia")
@bp.post("/gio/bo-ma")
def doi_ma_giam_gia():
    if request.path == "/gio/bo-ma":
        session.pop("ma_giam_gia", None)
    else:
        ma = request.form.get("ma_giam_gia", "").strip().upper()
        gio = cua_hang.xem_gio(gio_hang(), ma)
        if gio.ma_giam_gia is None or not gio.muc:
            flash(gio.loi_ma_giam_gia or "Hãy thêm sách vào giỏ trước khi áp mã.", "loi")
        else:
            session["ma_giam_gia"] = gio.ma_giam_gia.ma
            flash("Đã áp dụng mã giảm giá.", "tot")
    return redirect(duong_noi_bo(request.form.get("tiep", ""), url_for("xem_gio")))

def _doi_ma_o_dat_hang(gio, hanh_dong, ma):
    if hanh_dong == "bo_ma":
        session.pop("ma_giam_gia", None)
        return cua_hang.xem_gio(gio), "", {}
    xem = cua_hang.xem_gio(gio, ma)
    if xem.ma_giam_gia is None or not xem.muc:
        loi = xem.loi_ma_giam_gia or "Hãy nhập mã giảm giá và thêm sách vào giỏ."
        return cua_hang.xem_gio(gio, session.get("ma_giam_gia")), ma, {"ma_giam_gia": loi}
    session["ma_giam_gia"] = xem.ma_giam_gia.ma
    return xem, ma, {}


@bp.route("/dat-hang", methods=["GET", "POST"])
def dat_hang():
    vang_lai = g.khach is None and request.args.get("vang_lai") == "1"
    if g.khach is None and not vang_lai:
        return redirect(url_for("dang_nhap", tiep=url_for("dat_hang")))
    gio = gio_hang()
    xem = tinh_gio_phien(gio) if request.method == "GET" else None
    ma_giam_gia = session.get("ma_giam_gia")
    if request.method == "POST" and "ma_giam_gia" in request.form:
        ma_giam_gia = request.form["ma_giam_gia"].strip().upper() or None
    ma_thao_tac = session.get("ma_thao_tac_dat_hang")
    if ma_thao_tac is None:
        ma_thao_tac = session["ma_thao_tac_dat_hang"] = token_urlsafe(24)
    giao_toi = {ten: getattr(g.khach, ten, "") or "" for ten in ("ho_ten", "dien_thoai", "dia_chi")}
    mo_form_giao = not giao_toi["dia_chi"].strip()
    mac_dinh = dict(giao_toi, phuong_thuc="cod", ghi_chu="")
    loi, loi_truong = None, {}
    if request.method == "POST":
        giao_toi = {ten: request.form.get(ten, "").strip() or gia_tri for ten, gia_tri in giao_toi.items()}
        mac_dinh = dict(giao_toi, phuong_thuc=request.form.get("phuong_thuc", ""),
                        ghi_chu=request.form.get("ghi_chu", ""))
        hanh_dong = request.form.get("hanh_dong", "dat")
        if hanh_dong in ("ap_ma", "bo_ma"):
            xem, ma_giam_gia, loi_truong = _doi_ma_o_dat_hang(gio, hanh_dong, ma_giam_gia or "")
            return render_template(
                "dat_hang.html", gio=xem, ma_giam_gia=ma_giam_gia,
                giao_toi=giao_toi, mo_form_giao=mo_form_giao,
                mac_dinh=mac_dinh, ma_thao_tac=ma_thao_tac, loi=None, loi_truong=loi_truong,
            ), 400 if loi_truong else 200
        if hanh_dong != "dat":
            abort(400)
        ma_gui = request.form.get("ma_thao_tac", "")
        ma_truoc = session.get("ma_thao_tac_dat_hang_truoc")
        try:
            if ma_gui not in (ma_thao_tac, ma_truoc):
                raise LoiNghiepVu("Hãy tải lại trang đặt hàng.")
            don = cua_hang.dat_hang(
                gio, mac_dinh, ma_gui, ma_giam_gia, getattr(g.khach, "ma", None), vang_lai=vang_lai,
            )
            if ma_gui == ma_thao_tac:
                session["ma_thao_tac_dat_hang_truoc"] = ma_gui
                session.pop("ma_thao_tac_dat_hang", None)
                luu_gio({})
                session.pop("ma_giam_gia", None)
            if vang_lai:
                flash("Đặt hàng thành công.", "tot")
                khoa = _ky_lien_ket_don().dumps(don.ma_tra_cuu)
                return redirect(url_for("xem_don_vang_lai", khoa=khoa))
            flash("Đặt hàng thành công. Bạn có thể theo dõi trong mục Đơn hàng.", "tot")
            return redirect(url_for("xem_don", ma_tra_cuu=don.ma_tra_cuu))
        except LoiNghiepVu as exc:
            loi = str(exc)
            loi_truong = getattr(exc, "loi_truong", {})
            xem = cua_hang.xem_gio(gio, ma_giam_gia)
    return render_template(
        "dat_hang.html", gio=xem, ma_giam_gia=ma_giam_gia or "",
        giao_toi=giao_toi, mo_form_giao=mo_form_giao or any(ten in loi_truong for ten in giao_toi),
        mac_dinh=mac_dinh, ma_thao_tac=ma_thao_tac, loi=loi, loi_truong=loi_truong,
    ), 400 if loi else 200

def don_co_quyen_xem(ma_tra_cuu):
    try:
        don = cua_hang.lay_don(ma_tra_cuu)
    except KhongTimThay:
        abort(404)
    if don.ma_khach != g.khach.ma:
        abort(404)
    return don

@bp.get("/don/<ma_tra_cuu>")
def xem_don(ma_tra_cuu):
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=url_for("xem_don", ma_tra_cuu=ma_tra_cuu)))
    don = don_co_quyen_xem(ma_tra_cuu)
    return _trang_chi_tiet_don(don)


def _trang_chi_tiet_don(don, **lien_ket):
    qr_svg, ngan_hang = thong_tin_qr(don, current_app.config["NGAN_HANG"])
    return render_template(
        "don_hang.html", don=don, qr_svg=qr_svg, ngan_hang=ngan_hang,
        **quan_ly.quyen_huy_cua_khach(don), **lien_ket,
    )

@bp.post("/don/<ma_tra_cuu>/huy")
def huy_don(ma_tra_cuu):
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=url_for("xem_don", ma_tra_cuu=ma_tra_cuu)))
    don = don_co_quyen_xem(ma_tra_cuu)
    return _huy_don(don, url_for("xem_don", ma_tra_cuu=ma_tra_cuu))


def _huy_don(don, duong_tro_ve):
    if request.form.get("xac_nhan") != "1":
        abort(400, "Hãy xác nhận bạn muốn hủy đơn hàng.")
    try:
        quan_ly.doi_trang_thai(don.ma, "da_huy", khach_huy=True)
        flash("Đã hủy đơn hàng.", "tot")
    except LoiNghiepVu as exc:
        flash(str(exc), "loi")
    return redirect(duong_tro_ve)


def _ky_lien_ket_don():
    return URLSafeSerializer(current_app.secret_key, salt="don-vang-lai-v1")


def _don_vang_lai_tu_khoa(khoa):
    try:
        ma = _ky_lien_ket_don().loads(khoa)
        don = cua_hang.lay_don(ma)
    except (BadData, KhongTimThay):
        abort(404)
    if don.ma_khach is not None:
        abort(404)
    return don


@bp.get("/don-vang-lai/<khoa>")
def xem_don_vang_lai(khoa):
    don = _don_vang_lai_tu_khoa(khoa)
    return _trang_chi_tiet_don(
        don, lien_ket_vang_lai=url_for("xem_don_vang_lai", khoa=khoa, _external=True),
        duong_huy=url_for("huy_don_vang_lai", khoa=khoa),
    )


@bp.post("/don-vang-lai/<khoa>/huy")
def huy_don_vang_lai(khoa):
    return _huy_don(_don_vang_lai_tu_khoa(khoa), url_for("xem_don_vang_lai", khoa=khoa))


@bp.route("/dang-ky", methods=["GET", "POST"])
def dang_ky():
    form, loi_truong = {"tiep": request.args.get("tiep", "")}, {}
    if request.method == "POST":
        du_lieu = {ten: request.form.get(ten, "") for ten in ("ho_ten", "email", "dien_thoai", "dia_chi")}
        form.update(du_lieu, tiep=request.form.get("tiep", form["tiep"]))
        try:
            khach = cua_hang.dang_ky(
                **du_lieu, mat_khau=request.form.get("mat_khau", ""),
                mat_khau_lai=request.form.get("mat_khau_lai", ""),
            )
        except LoiNghiepVu as exc:
            loi_truong = getattr(exc, "loi_truong", {})
            flash(str(exc), "loi")
        else:
            session["ma_khach"] = khach.ma
            session.pop("csrf", None)
            return redirect(duong_noi_bo(form["tiep"], url_for("tai_khoan")))
    return render_template("tai_khoan/dang_ky.html", form=form, loi_truong=loi_truong)

@bp.route("/dang-nhap", methods=["GET", "POST"])
def dang_nhap():
    form = {"email": "", "tiep": request.args.get("tiep", "")}
    if request.method == "POST":
        form.update({ten: request.form.get(ten, "") for ten in form})
        ip = request.remote_addr
        if not thu_khach.ghi_nhan(ip):
            abort(429, "Bạn đã thử đăng nhập quá nhiều lần. Hãy thử lại sau 15 phút.")
        khach = cua_hang.dang_nhap(form["email"], request.form.get("mat_khau", ""))
        if khach:
            thu_khach.xoa(ip)
            session["ma_khach"] = khach.ma
            session.pop("csrf", None)
            return redirect(duong_noi_bo(form["tiep"], url_for("tai_khoan")))
        flash("Email hoặc mật khẩu không đúng.", "loi")
    return render_template("tai_khoan/dang_nhap.html", form=form)

@bp.post("/dang-xuat")
def dang_xuat():
    session.pop("ma_khach", None)
    session.pop("ma_thao_tac_dat_hang", None)
    session.pop("ma_thao_tac_dat_hang_truoc", None)
    session.pop("csrf", None)
    return redirect(url_for("trang_chu"))

@bp.get("/tai-khoan")
def tai_khoan():
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=request.path))
    ho_so = {ten: getattr(g.khach, ten) for ten in ("ho_ten", "dien_thoai", "dia_chi")}
    return _trang_tai_khoan(ho_so, {})


@bp.post("/tai-khoan/ho-so")
def sua_ho_so():
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=url_for("tai_khoan")))
    ho_so = {ten: request.form.get(ten, "") for ten in ("ho_ten", "dien_thoai", "dia_chi")}
    try:
        cua_hang.cap_nhat_ho_so(g.khach.ma, **ho_so)
    except LoiNghiepVu as exc:
        flash(str(exc), "loi")
        return _trang_tai_khoan(ho_so, getattr(exc, "loi_truong", {})), 400
    flash("Đã cập nhật hồ sơ.", "tot")
    return redirect(url_for("tai_khoan"))


def _trang_tai_khoan(ho_so, loi_truong):
    return render_template(
        "tai_khoan/thong_tin.html", so_don=sum(cua_hang.dem_don_cua_khach(g.khach.ma).values()),
        ho_so=ho_so, loi_truong=loi_truong,
    )

@bp.get("/tai-khoan/don-hang")
def don_hang_cua_toi():
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=request.path))
    loc = request.args.get("loc", "")
    return render_template("tai_khoan/don_hang.html", **cua_hang.loc_don_cua_khach(g.khach.ma, loc))


@bp.post("/sach/<int:ma>/danh-gia")
def danh_gia_sach(ma):
    chi_tiet_url = url_for("chi_tiet", ma=ma)
    if g.khach is None:
        return redirect(url_for("dang_nhap", tiep=chi_tiet_url))
    try:
        cua_hang.luu_danh_gia(
            ma, g.khach.ma, request.form.get("so_sao", type=int),
            request.form.get("noi_dung", ""),
        )
        flash("Đã lưu đánh giá.", "tot")
    except LoiNghiepVu as exc:
        flash(str(exc), "loi")
    return redirect(chi_tiet_url)
