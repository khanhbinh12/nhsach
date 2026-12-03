import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { TheXacThuc, Truong } from "../components/Storefront";
import { useKho } from "../store";

const duongTiep = (tiep) =>
  (tiep?.startsWith("/") && !tiep.startsWith("//") && !tiep.includes("\\") && !/[\u0000-\u001f]/.test(tiep)
    ? tiep : "/tai-khoan");

function useGuiForm(hamApi) {
  const { dangNhap } = useKho();
  const dieuHuong = useNavigate();
  const [thamSo] = useSearchParams();
  const [loi, setLoi] = useState(null);
  const [loiTruong, setLoiTruong] = useState({});
  const [dangGui, setDangGui] = useState(false);
  const tiep = thamSo.get("tiep") || "";
  const gui = async (e) => {
    e.preventDefault();
    if (dangGui) return;
    const duLieu = Object.fromEntries(new FormData(e.currentTarget));
    setDangGui(true);
    try {
      dangNhap(await hamApi(duLieu));
      dieuHuong(duongTiep(tiep));
    } catch (err) {
      setLoi(err.message);
      setLoiTruong(err.loiTruong || {});
    } finally {
      setDangGui(false);
    }
  };
  return { gui, loi, loiTruong, dangGui, tiep, truyVanTiep: tiep ? `?tiep=${encodeURIComponent(tiep)}` : "" };
}

export function Login() {
  const { gui, loi, dangGui, tiep, truyVanTiep } = useGuiForm((f) => api.dangNhap(f.email, f.mat_khau));
  return (
    <TheXacThuc tieuDe="Đăng nhập" moTa="Chào mừng bạn quay lại Nhà Sách Tri Thức."
      chan={<>Chưa có tài khoản? <Link to={`/dang-ky${truyVanTiep}`}>Đăng ký miễn phí</Link></>}>
      <form onSubmit={gui}>
        <Truong nhan="Email" name="email" type="email" autoComplete="email" placeholder="ban@email.com" required />
        <Truong nhan="Mật khẩu" name="mat_khau" type="password" autoComplete="current-password" placeholder="Nhập mật khẩu của bạn" required />
        {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
        <button type="submit" className="nut nut--chinh nut--lon nut--rong" disabled={dangGui}>{dangGui ? "Đang xử lý…" : "Đăng nhập"}</button>
      </form>
      {tiep === "/dat-hang" && <Link className="nut nut--phu nut--rong" to="/dat-hang?vang_lai=1">Mua không cần đăng nhập</Link>}
    </TheXacThuc>
  );
}

export function Register() {
  const { gui, loi, loiTruong, dangGui, truyVanTiep } = useGuiForm(api.dangKy);
  return (
    <TheXacThuc tieuDe="Tạo tài khoản mới" moTa="Lưu sẵn địa chỉ giao hàng, theo dõi đơn mua và gửi đánh giá sách." rong
      bieuTuong={<><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M19 8v6M22 11h-6" /><circle cx="9" cy="7" r="4" /></>}
      chan={<>Đã có tài khoản? <Link to={`/dang-nhap${truyVanTiep}`}>Đăng nhập ngay</Link></>}>
      <form onSubmit={gui}>
        <Truong nhan="Họ và tên" name="ho_ten" autoComplete="name" placeholder="Nguyễn Văn An" loi={loiTruong.ho_ten} required />
        <div className="luoi-form-2">
          <Truong nhan="Email" name="email" type="email" autoComplete="email" placeholder="ban@email.com" loi={loiTruong.email} required />
          <Truong nhan="Số điện thoại" name="dien_thoai" type="tel" autoComplete="tel" placeholder="0901 234 567" loi={loiTruong.dien_thoai} required />
        </div>
        <Truong nhan="Địa chỉ giao hàng" name="dia_chi" autoComplete="street-address" placeholder="Số nhà, tên đường, phường/xã, quận/huyện, tỉnh/thành phố"
          loi={loiTruong.dia_chi} goiY="Dùng sẵn khi đặt hàng để bạn chỉ cần xác nhận thanh toán." required />
        <div className="luoi-form-2">
          <Truong nhan="Mật khẩu" name="mat_khau" type="password" autoComplete="new-password" placeholder="Ít nhất 8 ký tự" loi={loiTruong.mat_khau} required />
          <Truong nhan="Nhập lại mật khẩu" name="mat_khau_lai" type="password" autoComplete="new-password" placeholder="Gõ lại mật khẩu" loi={loiTruong.mat_khau_lai} required />
        </div>
        {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
        <button type="submit" className="nut nut--chinh nut--lon nut--rong" disabled={dangGui}>{dangGui ? "Đang xử lý…" : "Đăng ký tài khoản"}</button>
      </form>
    </TheXacThuc>
  );
}
