// Khu quản lý React dùng REST API với JWT vai trò quan_ly.
import { useEffect, useState } from "react";
import { Link, NavLink, Navigate, Route, Routes } from "react-router-dom";
import { api, ngay, taiCsvQuanLy, tien, token } from "../api";
import { Logo, TrangThaiTai } from "../components/Layout";
import { NhanDon, TheXacThuc, Truong } from "../components/Storefront";
import useTai from "../useTai";
import { DonQuanLy, SachQuanLy, SuaSach, TrangQuanLy } from "./AdminContent";

const NHAN = { cho_thanh_toan: "Chờ thanh toán", dang_giao: "Đang giao", hoan_thanh: "Hoàn thành", da_huy: "Đã hủy" };

function DangNhapQuanLy({ xong }) {
  const [matKhau, setMatKhau] = useState("");
  const [loi, setLoi] = useState(null);
  const gui = async (e) => {
    e.preventDefault();
    try {
      token.luuQuanLy((await api.dangNhapQuanLy(matKhau)).token);
      xong();
    } catch (err) {
      setLoi(err.message);
    }
  };
  return (
    <main className="than-ql-dang-nhap ql-dang-nhap-react">
      <div className="khung">
        <div className="ql-logo-dang-nhap"><Logo phu="Khu quản lý nhà sách" /></div>
        <TheXacThuc tieuDe="Đăng nhập quản lý" moTa="Nhập mật khẩu quản trị để truy cập bảng điều khiển nhà sách."
          bieuTuong={<><rect x="5" y="10" width="14" height="11" rx="2" /><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 4v3" /></>}
          chan={<Link to="/">← Về cửa hàng</Link>}>
          <form onSubmit={gui}>
            <Truong nhan="Mật khẩu quản lý" type="password" autoComplete="current-password" required value={matKhau} onChange={(e) => setMatKhau(e.target.value)} />
            {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
            <button type="submit" className="nut nut--chinh nut--lon nut--rong">Vào trang quản lý</button>
          </form>
        </TheXacThuc>
      </div>
    </main>
  );
}

function DongDon({ don, daDoi }) {
  const [loi, setLoi] = useState(null);
  const lam = async (ham) => {
    try {
      await ham();
      setLoi(null);
      daDoi();
    } catch (err) {
      setLoi(err.message);
    }
  };
  const doi = (tt) => {
    const hoanTien = tt === "da_huy" && don.da_thanh_toan && window.confirm("Đơn đã thanh toán. Xác nhận đã hoàn tiền cho khách?");
    if (tt === "da_huy" && !window.confirm(`Hủy đơn ${don.ma_tra_cuu}?`)) return;
    lam(() => api.doiTrangThai(don.ma, tt, hoanTien));
  };
  const coTheDoi = { cho_thanh_toan: ["dang_giao", "da_huy"], dang_giao: ["hoan_thanh", "da_huy"] }[don.trang_thai] || [];
  return (
    <tr>
      <td><Link to={`/quan-ly/don/${don.ma}`}><strong>{don.ma_tra_cuu}</strong></Link><br /><small>{ngay(don.tao_luc)}</small></td>
      <td>{don.ho_ten}<br /><small>{don.dien_thoai}</small></td>
      <td>{tien(don.tong)}<br /><small>{don.nhan_phuong_thuc}{don.da_thanh_toan ? " · đã trả" : ""}</small></td>
      <td><NhanDon don={don} /></td>
      <td>
        <div className="cum-thao-tac-bang">
          {don.phuong_thuc === "chuyen_khoan" && !don.da_thanh_toan && don.trang_thai === "cho_thanh_toan" && (
            <button type="button" className="nut nut--phu nut--nho" onClick={() => lam(() => api.xacNhanThanhToan(don.ma))}>Đã nhận tiền</button>
          )}
          {coTheDoi.map((tt) => <button key={tt} className="nut nut--nhe nut--nho" type="button" onClick={() => doi(tt)}>→ {NHAN[tt]}</button>)}
        </div>
        {loi && <p className="truong__loi" role="alert">{loi}</p>}
      </td>
    </tr>
  );
}

function DanhSachDon() {
  const [boLoc, setBoLoc] = useState({ trang_thai: "", q: "", trang: 1 });
  const { duLieu, dangTai, loi, taiLai } = useTai(() => api.donQuanLy(boLoc), [JSON.stringify(boLoc)]);
  const [loiCsv, setLoiCsv] = useState(null);
  return (
    <>
      <div className="ql-dau-trang">
        <div>
          <h1 className="tieu-de-trang">Quản lý đơn hàng</h1>
          {duLieu && <p className="phu-de-trang">Tổng <strong>{duLieu.tong}</strong> đơn hàng trong bộ lọc hiện tại.</p>}
        </div>
        <button className="nut nut--phu" onClick={async () => {
          try { await taiCsvQuanLy("don.csv"); setLoiCsv(null); }
          catch (e) { setLoiCsv(e.message); }
        }}>Xuất danh sách đơn CSV</button>
      </div>
      {loiCsv && <p className="thong-bao thong-bao--loi" role="alert">{loiCsv}</p>}
      <form className="ql-thanh-loc" onSubmit={(e) => {
        e.preventDefault();
        setBoLoc({ ...boLoc, q: new FormData(e.currentTarget).get("q").trim(), trang: 1 });
      }}>
        <div className="ql-thanh-loc__o-tim">
          <input className="o-nhap" type="search" name="q" placeholder="Tìm theo mã tra cứu, tên khách hoặc SĐT..." defaultValue={boLoc.q} aria-label="Tìm đơn hàng" />
        </div>
        <div className="ql-thanh-loc__nut"><button type="submit" className="nut nut--chinh">Tìm đơn</button></div>
      </form>
      <div className="cum-sap-xep tieu-de-co-khoang" role="group" aria-label="Lọc trạng thái đơn hàng">
        {[["", "Tất cả"], ...Object.entries(NHAN)].map(([g, n]) => (
          <button type="button" key={g} className={`nut-sap-xep${boLoc.trang_thai === g ? " nut-sap-xep--chon" : ""}`}
            aria-pressed={boLoc.trang_thai === g} onClick={() => setBoLoc({ ...boLoc, trang_thai: g, trang: 1 })}>{n}</button>
        ))}
      </div>
      <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>
        {duLieu && (
          <>
            {duLieu.muc.length > 0 ? (
              <div className="hop-trang hop-bang"><div className="bang-cuon">
                <table className="bang-ql">
                  <thead><tr><th>Đơn</th><th>Khách</th><th>Tổng</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
                  <tbody>{duLieu.muc.map((d) => <DongDon key={d.ma} don={d} daDoi={taiLai} />)}</tbody>
                </table>
              </div></div>
            ) : <div className="trang-thai-trong"><h2 className="trang-thai-trong__tieu-de">Không tìm thấy đơn hàng nào</h2></div>}
            {duLieu.so_trang > 1 && <nav className="phan-trang" aria-label="Phân trang đơn hàng">
              <button type="button" className="phan-trang__nut" disabled={boLoc.trang <= 1} onClick={() => setBoLoc({ ...boLoc, trang: boLoc.trang - 1 })}>‹ Trước</button>
              <span>Trang {duLieu.trang}/{Math.max(duLieu.so_trang, 1)} · {duLieu.tong} đơn</span>
              <button type="button" className="phan-trang__nut" disabled={boLoc.trang >= duLieu.so_trang} onClick={() => setBoLoc({ ...boLoc, trang: boLoc.trang + 1 })}>Sau ›</button>
            </nav>}
          </>
        )}
      </TrangThaiTai>
    </>
  );
}

const MENU = [
  ["tong-quan", "Tổng quan"], ["sach", "Sách"], ["danh-muc", "Danh mục"], ["don", "Đơn hàng"],
  ["tu-dong", "Tự động"], ["khach-hang", "Khách hàng"], ["ma-giam-gia", "Mã giảm giá"],
  ["danh-gia", "Đánh giá"], ["review", "Review"],
];

export default function Admin() {
  const [daDangNhap, setDaDangNhap] = useState(() => !!token.quanLy());
  useEffect(() => {
    const hetHan = () => setDaDangNhap(false);
    window.addEventListener("quan-ly-het-phien", hetHan);
    return () => window.removeEventListener("quan-ly-het-phien", hetHan);
  }, []);
  if (!daDangNhap) return <DangNhapQuanLy xong={() => setDaDangNhap(true)} />;
  return (
    <div className="than-ql bo-cuc-ql">
      <aside className="thanh-ben-ql" aria-label="Điều hướng quản lý">
        <div className="thanh-ben-ql__dau">
          <Logo phu="Khu quản lý" />
          <Link to="/" className="ql-xem-cua-hang">Xem cửa hàng →</Link>
        </div>
        <nav className="menu-ql" aria-label="Các mục quản lý">
          {MENU.map(([muc, ten]) => <NavLink key={muc} to={`/quan-ly/${muc}`}
            className={({ isActive }) => `menu-ql__muc${isActive ? " menu-ql__muc--chon" : ""}`}>{ten}</NavLink>)}
          <button type="button" className="menu-ql__muc menu-ql__muc--thoat" onClick={() => { token.luuQuanLy(null); setDaDangNhap(false); }}>Đăng xuất</button>
        </nav>
      </aside>
      <main className="vung-chinh-ql">
        <Routes>
          <Route index element={<Navigate to="tong-quan" replace />} />
          <Route path="dang-nhap" element={<Navigate to="/quan-ly/tong-quan" replace />} />
          <Route path="don" element={<DanhSachDon />} />
          <Route path="don/:ma" element={<DonQuanLy />} />
          <Route path="don/:ma/hoa-don" element={<DonQuanLy hoaDon />} />
          <Route path="sach" element={<SachQuanLy />} />
          <Route path="sach/moi" element={<SuaSach />} />
          <Route path="sach/:ma/sua" element={<SuaSach />} />
          {MENU.filter(([muc]) => muc !== "sach" && muc !== "don").map(([muc]) =>
            <Route key={muc} path={muc} element={<TrangQuanLy key={muc} muc={muc} />} />)}
          <Route path="*" element={<Navigate to="/quan-ly/tong-quan" replace />} />
        </Routes>
      </main>
    </div>
  );
}
