import { useState } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router-dom";
import { api, maNgauNhien, tien } from "../api";
import Cover from "../components/Cover";
import { DuongDan, Truong, useTieuDe } from "../components/Storefront";
import { useKho } from "../store";
import { CanhBaoGio, MaDangDung, TongTien, useTinhGio } from "./Cart";

export default function Checkout() {
  useTieuDe("Đặt hàng — Nhà Sách Tri Thức");
  const { khach, sanSang, gio } = useKho();
  const [thamSo] = useSearchParams();
  const vangLai = !khach && thamSo.get("vang_lai") === "1";
  // Chỉ xét giỏ trống lúc mở trang: đặt xong giỏ bị xóa, không được chuyển hướng đè lên trang đơn.
  const [coHang] = useState(gio.length > 0);
  if (!sanSang) return <p className="dang-tai">Đang tải…</p>;
  if (!coHang) return <Navigate to="/gio-hang" replace />;
  if (!khach && !vangLai) return <Navigate to="/dang-nhap?tiep=/dat-hang" replace />;
  return <FormDatHang vangLai={vangLai} />;
}

function FormDatHang({ vangLai }) {
  const { khach, gio, maGiamGia, setMaGiamGia, xoaGio, taiLaiKhach } = useKho();
  const { xem, loi: loiGio } = useTinhGio();
  const dieuHuong = useNavigate();
  const [form, setForm] = useState({
    ho_ten: khach?.ho_ten || "", dien_thoai: khach?.dien_thoai || "", dia_chi: khach?.dia_chi || "",
    phuong_thuc: "cod", ghi_chu: "",
  });
  // Mã chống gửi trùng: giữ nguyên trong một lần mở trang, server trả lại đúng đơn cũ nếu gửi lại.
  const [maThaoTac] = useState(maNgauNhien);
  const [loi, setLoi] = useState(null);
  const [loiTruong, setLoiTruong] = useState({});
  const [dangGui, setDangGui] = useState(false);
  const [nhapMa, setNhapMa] = useState(maGiamGia);
  const [doiDiaChi, setDoiDiaChi] = useState(!khach?.dia_chi || !khach?.dien_thoai);

  const doi = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const gui = async (e) => {
    e.preventDefault();
    if (dangGui) return;
    setDangGui(true);
    try {
      const dat = vangLai ? api.datHangVangLai : api.datHang;
      const don = await dat({ ...form, gio, ma_giam_gia: nhapMa.trim().toUpperCase() || undefined, ma_thao_tac: maThaoTac });
      const duongDan = vangLai ? `/don-vang-lai/${don.khoa_vang_lai}` : `/don-hang/${don.ma_tra_cuu}`;
      dieuHuong(duongDan, { state: { moiDat: true } });
      xoaGio();
      taiLaiKhach();
    } catch (err) {
      setLoi(err.message);
      setLoiTruong(err.loiTruong || {});
      if (["ho_ten", "dien_thoai", "dia_chi"].some((ten) => err.loiTruong?.[ten])) setDoiDiaChi(true);
    } finally {
      setDangGui(false);
    }
  };

  return (
    <>
      <DuongDan muc={[["/gio-hang", "Giỏ hàng"]]} hienTai="Đặt hàng" />
      <h1 className="tieu-de-trang">Thông tin đặt hàng</h1>
      <p className="phu-de-trang tieu-de-co-khoang">
        {khach
          ? <>Đang đặt dưới tài khoản <strong>{khach.ho_ten}</strong> — đơn hàng sẽ tự lưu trong mục <Link to="/don-hang" className="link-nhan">Đơn hàng của tôi</Link>.</>
          : <>Bạn đang mua không cần đăng nhập. <Link to="/dang-nhap?tiep=/dat-hang" className="link-nhan">Đăng nhập để dùng thông tin giao hàng đã lưu</Link>.</>}
      </p>
      {loiGio && <p className="thong-bao thong-bao--loi" role="alert">{loiGio}</p>}
      {xem && <CanhBaoGio ds={[...new Set(xem.canh_bao)]} nhan="Lưu ý:" />}
      <div className="bo-cuc-2-cot">
        <form className="hop-trang" onSubmit={gui}>
          <h2 className="hop-trang__tieu-de">1. Giao tới</h2>
          <div className="the-giao-toi">
            <div className="the-giao-toi__dau">
              <div className="the-giao-toi__nguoi">
                <strong>{form.ho_ten || (khach ? khach.ho_ten : "Thông tin người nhận")}</strong>
                {form.dien_thoai && <><span className="the-giao-toi__cham" aria-hidden="true"> • </span>{form.dien_thoai}</>}
              </div>
              {form.dia_chi ? <p className="the-giao-toi__dia-chi">{form.dia_chi}</p>
                : <p className="the-giao-toi__dia-chi the-giao-toi__dia-chi--thieu">Chưa có địa chỉ giao hàng — hãy nhập thông tin nhận sách bên dưới.</p>}
            </div>
            <details className="doi-giao-toi" open={doiDiaChi} onToggle={(e) => setDoiDiaChi(e.currentTarget.open)}>
              <summary className="doi-giao-toi__nut"><span className="doi-giao-toi__nhan-mo">Đổi</span><span className="doi-giao-toi__nhan-dong">Thu gọn</span></summary>
              <div className="doi-giao-toi__form">
                <div className="luoi-form-2">
                  <Truong nhan="Họ và tên" name="ho_ten" autoComplete="name" value={form.ho_ten} onChange={doi} loi={loiTruong.ho_ten} required={doiDiaChi} />
                  <Truong nhan="Số điện thoại" name="dien_thoai" type="tel" autoComplete="tel" value={form.dien_thoai} onChange={doi} loi={loiTruong.dien_thoai} required={doiDiaChi} />
                </div>
                <Truong nhan="Địa chỉ giao hàng" name="dia_chi" autoComplete="street-address" value={form.dia_chi} onChange={doi} loi={loiTruong.dia_chi} required={doiDiaChi} />
              </div>
            </details>
          </div>
          <Truong nhan="Ghi chú giao hàng (không bắt buộc)" name="ghi_chu" nhieuDong value={form.ghi_chu} onChange={doi} rows={2}
            maxLength={500} loi={loiTruong.ghi_chu} placeholder="Ví dụ: giao giờ hành chính, gọi trước khi đến..." />
          <h2 id="chon-thanh-toan" className="hop-trang__tieu-de">2. Phương thức thanh toán</h2>
          <div className="luoi-phuong-thuc tieu-de-co-khoang" role="group" aria-labelledby="chon-thanh-toan">
            {[["cod", "Trả tiền khi nhận hàng (COD)", "Kiểm tra sách trước khi thanh toán tiền mặt cho nhân viên giao hàng."],
              ["chuyen_khoan", "Chuyển khoản ngân hàng (Mã QR)", "Hiện mã QR kèm số tài khoản và nội dung chuyển khoản ngay sau khi đặt đơn."]].map(([ma, ten, moTa]) => (
              <label className="the-phuong-thuc" key={ma}>
                <input type="radio" name="phuong_thuc" value={ma} checked={form.phuong_thuc === ma} onChange={doi} />
                <span><span className="the-phuong-thuc__tieu-de">{ten}</span><span className="the-phuong-thuc__mo-ta">{moTa}</span></span>
              </label>
            ))}
          </div>
          <h2 className="hop-trang__tieu-de">3. Mã giảm giá (không bắt buộc)</h2>
          <div className="truong">
            <div className="form-ma-giam form-ma-giam--sat">
              <input className="o-nhap" aria-label="Nhập mã giảm giá" placeholder="Ví dụ: CHAOHE" value={nhapMa} onChange={(e) => setNhapMa(e.target.value)} />
              <button type="button" className="nut nut--phu" onClick={() => setMaGiamGia(nhapMa.trim().toUpperCase())}>Áp dụng</button>
            </div>
            {loiTruong.ma_giam_gia || xem?.loi_ma_giam_gia
              ? <p className="truong__loi" role="alert">{loiTruong.ma_giam_gia || xem.loi_ma_giam_gia}</p>
              : <span className="truong__goi-y">Bấm “Áp dụng” để xem trước số tiền giảm, hoặc nhập rồi bấm đặt hàng ngay.</span>}
          </div>
          {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
          <button type="submit" className="nut nut--chinh nut--lon nut--rong" disabled={dangGui}>
            {dangGui ? "Đang xử lý…" : `Đặt hàng${xem ? ` — ${tien(xem.tong)}` : ""}`}
          </button>
        </form>
        <aside className="cot-tom-tat hop-trang">
          <div className="dau-muc">
            <h2 className="hop-trang__tieu-de">Sách đặt mua{xem && ` (${xem.muc.length})`}</h2>
            <Link to="/gio-hang" className="hop-loc__xoa">Sửa giỏ</Link>
          </div>
          {xem && (
            <>
              <ul className="ds-tom-tat-sach">
                {xem.muc.map((m) => (
                  <li className="ds-tom-tat-sach__muc" key={m.sach.ma}>
                    <div className="ds-tom-tat-sach__bia"><Cover sach={m.sach} nho /></div>
                    <div className="ds-tom-tat-sach__thong-tin">
                      <div className="ds-tom-tat-sach__ten">{m.sach.tieu_de}</div>
                      <div className="ds-tom-tat-sach__sl">Số lượng: {m.so_luong} × {tien(m.sach.gia)}</div>
                    </div>
                    <strong className="ds-tom-tat-sach__tien">{tien(m.thanh_tien)}</strong>
                  </li>
                ))}
              </ul>
              {xem.ma_giam_gia && <MaDangDung xem={xem} go={() => { setNhapMa(""); setMaGiamGia(""); }} />}
              <TongTien xem={xem} nhanTong="Tổng thanh toán" maGiam={xem.ma_giam_gia?.ma} />
            </>
          )}
        </aside>
      </div>
    </>
  );
}
