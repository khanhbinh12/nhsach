// Khu quản lý React dùng REST API với JWT vai trò quan_ly.
import { useEffect, useState } from "react";
import { Link, NavLink, Navigate, Route, Routes, useLocation, useParams, useSearchParams } from "react-router-dom";
import { api, ngay, taiCsvQuanLy, tien, token } from "../api";
import Cover from "../components/Cover";
import { Logo, TrangThaiTai } from "../components/Layout";
import { NhanThanhToan, NhanTrangThai, NutSaoChep, PhanTrang, TheXacThuc, Truong, useTieuDe } from "../components/Storefront";
import useTai from "../useTai";
import { Bang, DauTrang, Review, ReviewMoi, SachQuanLy, SuaReview, SuaSach, TrangQuanLy, useLuu } from "./AdminContent";
import { TongTien } from "./Cart";

const NHAN = { cho_thanh_toan: "Chờ thanh toán", dang_giao: "Đang giao", hoan_thanh: "Hoàn thành", da_huy: "Đã hủy" };

function DangNhapQuanLy({ xong }) {
  useTieuDe("Đăng nhập quản lý — Nhà Sách Tri Thức");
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

const NhanKhach = ({ don }) => (don.ma_khach == null
  ? <span className="nhan nhan--canh-bao">Khách vãng lai</span>
  : <span className="nhan nhan--trung-tinh">Khách có tài khoản</span>);

function DanhSachDon() {
  const [thamSo, setThamSo] = useSearchParams();
  const boLoc = { trang_thai: thamSo.get("trang_thai") || "", q: thamSo.get("q") || "", trang: Number(thamSo.get("trang")) || 1 };
  const { duLieu, dangTai, loi } = useTai(() => api.donQuanLy(boLoc), [thamSo.toString()]);
  const { luu, baoLoi } = useLuu();
  const datLoc = (moi) => setThamSo(Object.fromEntries(Object.entries({ ...boLoc, ...moi }).filter(([k, v]) => v && !(k === "trang" && v === 1))));
  return (
    <>
      <DauTrang tieuDe="Quản lý đơn hàng" moTa={duLieu && <>Tổng <strong>{duLieu.tong}</strong> đơn hàng trong bộ lọc hiện tại.</>}>
        <button type="button" className="nut nut--phu" onClick={() => luu(() => taiCsvQuanLy("don.csv"))}>Xuất danh sách đơn CSV</button>
      </DauTrang>
      {baoLoi}
      <form key={boLoc.q} className="ql-thanh-loc" onSubmit={(e) => { e.preventDefault(); datLoc({ q: new FormData(e.currentTarget).get("q").trim(), trang: 1 }); }}>
        <div className="ql-thanh-loc__o-tim">
          <label className="sr-only" htmlFor="ql-don-q">Tìm đơn hàng</label>
          <input id="ql-don-q" className="o-nhap" type="search" name="q" placeholder="Tìm theo mã tra cứu, tên khách hoặc SĐT..." defaultValue={boLoc.q} />
        </div>
        <div className="ql-thanh-loc__nut">
          <button type="submit" className="nut nut--chinh">Tìm đơn</button>
          {(boLoc.q || boLoc.trang_thai) && <Link to="/quan-ly/don" className="nut nut--phu">Xóa lọc</Link>}
        </div>
      </form>
      <div className="cum-sap-xep tieu-de-co-khoang" role="group" aria-label="Lọc trạng thái đơn hàng">
        {[["", "Tất cả"], ...Object.entries(NHAN)].map(([g, n]) => (
          <button type="button" key={g} className={`nut-sap-xep${boLoc.trang_thai === g ? " nut-sap-xep--chon" : ""}`}
            aria-current={boLoc.trang_thai === g ? "page" : undefined} onClick={() => datLoc({ trang_thai: g, trang: 1 })}>{n}</button>
        ))}
      </div>
      <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>
        {duLieu && (duLieu.muc.length ? (
          <>
            <Bang cot={["Mã đơn", "Khách hàng", "Ngày đặt", "Thanh toán", "Trạng thái", ["Tổng tiền", "cot-phai"], ["Thao tác", "cot-phai"]]}>
              {duLieu.muc.map((d) => (
                <tr key={d.ma}>
                  <td className="khong-xuong-dong">
                    <Link to={`/quan-ly/don/${d.ma}`} className="chu-dam link-chu">#{d.ma}</Link>
                    <div className="chu-ma chu-nho chu-phu">{d.ma_tra_cuu}</div>
                  </td>
                  <td><div className="chu-dam">{d.ho_ten}</div><div className="chu-nho chu-phu">{d.dien_thoai}</div><NhanKhach don={d} /></td>
                  <td className="khong-xuong-dong chu-phu chu-nho">{ngay(d.tao_luc)}</td>
                  <td><div className="chu-nho">{d.nhan_phuong_thuc}</div><div className="cum-nhan-don"><NhanThanhToan don={d} choHoan="Chờ hoàn tiền" /></div></td>
                  <td><NhanTrangThai don={d} /></td>
                  <td className="cot-phai khong-xuong-dong chu-dam chu-nhan">{tien(d.tong)}</td>
                  <td className="cot-phai khong-xuong-dong"><div className="cum-thao-tac-bang">
                    <Link to={`/quan-ly/don/${d.ma}`} className="nut nut--phu nut--nho">Chi tiết</Link>
                    <Link to={`/quan-ly/don/${d.ma}/hoa-don`} target="_blank" className="nut nut--nhe nut--nho">Hóa đơn</Link>
                  </div></td>
                </tr>
              ))}
            </Bang>
            <PhanTrang trang={duLieu.trang} soTrang={duLieu.so_trang} nhan="Phân trang đơn hàng" chon={(so) => datLoc({ trang: so })} />
          </>
        ) : <div className="trang-thai-trong"><h2 className="trang-thai-trong__tieu-de">Không tìm thấy đơn hàng nào</h2></div>)}
      </TrangThaiTai>
    </>
  );
}

function ChiTietDon({ don, daDoi }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  const [dongYHuy, setDongYHuy] = useState(false);
  const [daHoanTien, setDaHoanTien] = useState(false);
  const choCK = don.phuong_thuc === "chuyen_khoan" && !don.da_thanh_toan && don.trang_thai !== "da_huy";
  const buocTiep = don.buoc_tiep.filter((b) => b !== "da_huy");
  const coHuy = don.buoc_tiep.includes("da_huy");
  const lam = (ham) => luu(async () => { await ham(); daDoi(); });
  return (
    <>
      <div className="ql-dau-trang">
        <div>
          <nav className="duong-dan duong-dan--ql" aria-label="Đường dẫn">
            <Link to="/quan-ly/don">Đơn hàng</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
            <span className="duong-dan__hien-tai">#{don.ma}</span>
          </nav>
          <div className="dong-tieu-de-don">
            <h1 className="tieu-de-trang">Đơn hàng #{don.ma}</h1>
            <span className="ma-tra-cuu-chip">{don.ma_tra_cuu}</span>
            <NutSaoChep noiDung={don.ma_tra_cuu} aria-label={`Sao chép mã tra cứu ${don.ma_tra_cuu}`} />
          </div>
          <p className="phu-de-trang">Đặt lúc {ngay(don.tao_luc)} • Cập nhật {ngay(don.cap_nhat_luc)}</p>
        </div>
        <div className="ql-dau-trang__nut">
          <Link to={`/quan-ly/don/${don.ma}/hoa-don`} target="_blank" className="nut nut--phu">In hóa đơn</Link>
          <Link to="/quan-ly/don" className="nut nut--phu">← Danh sách đơn</Link>
        </div>
      </div>
      <div className="cum-nhan-don tieu-de-co-khoang">
        <NhanTrangThai don={don} />
        <span className="nhan nhan--trung-tinh">{don.nhan_phuong_thuc}</span>
        <NhanThanhToan don={don} />
      </div>
      {baoLoi}
      <div className="bo-cuc-2-cot">
        <div className="cot-xep-doc">
          <section className="hop-trang" aria-label="Sách trong đơn">
            <h2 className="hop-trang__tieu-de">Sách trong đơn ({don.muc.length})</h2>
            <div className="ds-muc-don">
              {don.muc.map((m) => (
                <div className="muc-don-hang" key={m.ma_sach}>
                  <Link to={`/quan-ly/sach/${m.ma_sach}/sua`} className="muc-don-hang__bia" aria-label={m.tieu_de}><Cover sach={m} nho /></Link>
                  <div className="muc-don-hang__thong-tin">
                    <Link to={`/quan-ly/sach/${m.ma_sach}/sua`} className="muc-don-hang__ten">{m.tieu_de}</Link>
                    <div className="muc-don-hang__chi-tiet">{tien(m.don_gia)} × {m.so_luong} cuốn</div>
                  </div>
                  <div className="muc-don-hang__tien">{tien(m.thanh_tien)}</div>
                </div>
              ))}
            </div>
            <TongTien xem={don} nhanTong="Tổng thanh toán" maGiam={don.ma_giam_gia} />
          </section>
          <section className="hop-trang" aria-label="Thông tin khách hàng và giao nhận">
            <h2 className="hop-trang__tieu-de">Thông tin người nhận</h2>
            <div className="bang-ngan-hang bang-ngan-hang--sat">
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Họ và tên</span><span className="bang-ngan-hang__gia-tri">{don.ho_ten} <NhanKhach don={don} /></span></div>
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Số điện thoại</span><span className="bang-ngan-hang__gia-tri">{don.dien_thoai}</span></div>
              <div className="bang-ngan-hang__dong bang-ngan-hang__dong--cot"><span className="bang-ngan-hang__nhan">Địa chỉ giao hàng</span><span className="bang-ngan-hang__gia-tri">{don.dia_chi}</span></div>
              {don.ghi_chu && <div className="bang-ngan-hang__dong bang-ngan-hang__dong--cot"><span className="bang-ngan-hang__nhan">Ghi chú của khách</span><span className="bang-ngan-hang__gia-tri">{don.ghi_chu}</span></div>}
            </div>
          </section>
        </div>
        <aside className="cot-xep-doc">
          {choCK && (
            <section className="hop-trang hop-xac-nhan-tien" aria-label="Xác nhận chuyển khoản">
              <span className="nhan nhan--canh-bao">Chuyển khoản chưa đối soát</span>
              <h2 className="hop-trang__tieu-de">Xác nhận thanh toán</h2>
              <p className="phu-de-trang phu-de-trang--nho">
                Kiểm tra tài khoản đã nhận đủ <strong>{tien(don.tong)}</strong> với mã <strong>{don.ma_tra_cuu}</strong>.
                Xác nhận đã nhận tiền sẽ tự động chuyển đơn sang trạng thái Đang giao.
              </p>
              <button type="button" className="nut nut--chinh nut--rong" disabled={dangLuu} onClick={() => lam(() => api.xacNhanThanhToan(don.ma))}>Xác nhận đã nhận tiền</button>
            </section>
          )}
          <section className="hop-trang" aria-label="Cập nhật trạng thái đơn">
            <h2 className="hop-trang__tieu-de">Cập nhật trạng thái</h2>
            {buocTiep.length ? (
              <div className="cum-nut-doc">
                {buocTiep.map((b) => (
                  <button key={b} type="button" className={`nut ${choCK ? "nut--phu" : "nut--chinh"} nut--rong`} disabled={dangLuu}
                    onClick={() => lam(() => api.doiTrangThai(don.ma, b))}>Chuyển sang: {NHAN[b]} →</button>
                ))}
              </div>
            ) : (
              <p className="phu-de-trang phu-de-trang--nho">
                {don.trang_thai === "hoan_thanh" ? "Đơn hàng đã hoàn thành — không còn bước chuyển tiếp."
                  : don.trang_thai === "da_huy" ? "Đơn hàng đã hủy — không thể chuyển trạng thái nữa."
                    : "Chưa có bước chuyển tiếp khả dụng (nếu là đơn chuyển khoản, hãy xác nhận đã nhận tiền trước)."}
              </p>
            )}
            {coHuy && (
              <div className="hop-huy-don-ql">
                <h3 className="hop-huy-don-ql__tieu-de">Hủy đơn hàng</h3>
                <p className="phu-de-trang phu-de-trang--nho">Hủy đơn sẽ tự động hoàn lại tồn kho sách và lượt dùng mã giảm giá (nếu có).</p>
                <form onSubmit={(e) => { e.preventDefault(); lam(() => api.doiTrangThai(don.ma, "da_huy", daHoanTien)); }}>
                  <label className="hop-kiem-ql hop-kiem-ql--trang">
                    <input type="checkbox" required checked={dongYHuy} onChange={(e) => setDongYHuy(e.target.checked)} />
                    <span>Tôi muốn hủy đơn này</span>
                  </label>
                  {don.da_thanh_toan && (
                    <label className="hop-kiem-ql hop-kiem-ql--trang">
                      <input type="checkbox" required checked={daHoanTien} onChange={(e) => setDaHoanTien(e.target.checked)} />
                      <span>Xác nhận <strong>đã hoàn tiền {tien(don.tong)}</strong> cho khách hàng (bắt buộc)</span>
                    </label>
                  )}
                  <button type="submit" className="nut nut--phu nut--rong nut-huy-don" disabled={dangLuu}>Hủy đơn hàng #{don.ma}</button>
                </form>
              </div>
            )}
          </section>
        </aside>
      </div>
    </>
  );
}

function DonQuanLy() {
  const { ma } = useParams();
  const { duLieu, dangTai, loi, taiLai } = useTai(() => api.quanLy(`don/${ma}`), [ma]);
  useTieuDe(duLieu && `Đơn hàng #${duLieu.ma} (${duLieu.ma_tra_cuu}) — Quản lý`);
  return <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>{duLieu && <ChiTietDon key={duLieu.cap_nhat_luc} don={duLieu} daDoi={taiLai} />}</TrangThaiTai>;
}

// Hóa đơn in: trang riêng không có khung quản lý, giống invoice.html cũ.
function HoaDon() {
  const { ma } = useParams();
  const { duLieu: don, loi } = useTai(() => api.quanLy(`don/${ma}`), [ma]);
  useTieuDe(don && `Hóa đơn #${don.ma} — ${don.cua_hang.ten}`);
  if (loi) return <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>;
  if (!don) return <p className="dang-tai">Đang tải…</p>;
  const ch = don.cua_hang;
  return (
    <div className="trang-hoa-don">
      <div className="thanh-in">
        <Link to={`/quan-ly/don/${don.ma}`} className="nut-in nut-in--phu">← Quay lại đơn #{don.ma}</Link>
        <button type="button" className="nut-in" onClick={() => window.print()}>In hóa đơn (A5 / A4)</button>
      </div>
      <article className="to-hoa-don">
        <header className="hd-dau">
          <div>
            <h1 className="hd-cua-hang">{ch.ten}</h1>
            <p className="hd-thong-tin-ch">{ch.dia_chi}</p>
            <p className="hd-thong-tin-ch">Điện thoại: {ch.dien_thoai}</p>
          </div>
          <div className="hd-tieu-de-khung">
            <div className="hd-tieu-de">HÓA ĐƠN BÁN HÀNG</div>
            <div className="hd-ma">Đơn #{don.ma} • Mã: {don.ma_tra_cuu}</div>
            <div className="hd-thong-tin-ch">Ngày đặt: {ngay(don.tao_luc)}</div>
          </div>
        </header>
        <section className="hd-meta">
          <div>
            <div className="hd-meta__nhan">Khách hàng nhận sách</div>
            <p><strong>{don.ho_ten}</strong></p>
            <p>ĐT: {don.dien_thoai}</p>
            <p>{don.dia_chi}</p>
            {don.ghi_chu && <p className="hd-ghi-chu">Ghi chú: {don.ghi_chu}</p>}
          </div>
          <div>
            <div className="hd-meta__nhan">Thông tin thanh toán</div>
            <p>Phương thức: <strong>{don.nhan_phuong_thuc}</strong></p>
            <p>Thanh toán: <strong>{don.da_thanh_toan ? "Đã thanh toán" : "Chưa thanh toán"}</strong>
              {don.da_thanh_toan && don.trang_thai === "da_huy" && ` (${don.da_hoan_tien ? "Đã hoàn tiền" : "Đang chờ hoàn tiền"})`}</p>
            <p>Trạng thái: <strong>{don.nhan_trang_thai}</strong></p>
          </div>
        </section>
        <div className="hd-bang-boc">
          <table className="hd-bang">
            <thead><tr><th className="hd-cot-stt">#</th><th>Tên sách</th><th className="so">Đơn giá</th><th className="so hd-cot-sl">SL</th><th className="so">Thành tiền</th></tr></thead>
            <tbody>
              {don.muc.map((m, i) => (
                <tr key={m.ma_sach}><td>{i + 1}</td><td>{m.tieu_de}</td><td className="so">{tien(m.don_gia)}</td><td className="so">{m.so_luong}</td><td className="so"><strong>{tien(m.thanh_tien)}</strong></td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="hd-tong-hop">
          <div className="hd-tong-hop__dong"><span>Tạm tính</span><span className="so">{tien(don.tam_tinh)}</span></div>
          {don.giam_gia > 0 && <div className="hd-tong-hop__dong"><span>Giảm giá{don.ma_giam_gia && ` (${don.ma_giam_gia})`}</span><span className="so">-{tien(don.giam_gia)}</span></div>}
          <div className="hd-tong-hop__dong"><span>Phí giao hàng</span><span className="so">{don.phi_giao ? tien(don.phi_giao) : "Miễn phí"}</span></div>
          <div className="hd-tong-hop__cuoi"><span>TỔNG CỘNG</span><span className="so tien-cuoi">{tien(don.tong)}</span></div>
        </div>
        <footer className="hd-chan">
          <span>Cảm ơn quý khách đã mua sách tại {ch.ten}!</span>
          <span>Mã tra cứu: <strong>{don.ma_tra_cuu}</strong></span>
        </footer>
      </article>
    </div>
  );
}

const ICON = {
  "tong-quan": <><rect x="3" y="3" width="7" height="9" rx="1.5" /><rect x="14" y="3" width="7" height="5" rx="1.5" /><rect x="14" y="12" width="7" height="9" rx="1.5" /><rect x="3" y="16" width="7" height="5" rx="1.5" /></>,
  sach: <><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z" /></>,
  "danh-muc": <path d="M4 6h16M4 12h16M4 18h10" />,
  don: <><path d="M6 8h12l-1 12H7L6 8Z" /><path d="M9 8V6a3 3 0 0 1 6 0v2" /></>,
  "tu-dong": <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>,
  "khach-hang": <><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" /></>,
  "ma-giam-gia": <><path d="M20.59 13.41 13.42 20.58a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82Z" /><circle cx="7" cy="7" r="1.2" /></>,
  "danh-gia": <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />,
  review: <><path d="M12 20h9" /><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" /></>,
};
const MENU = [
  ["tong-quan", "Tổng quan"], ["sach", "Sách"], ["danh-muc", "Thể loại"], ["don", "Đơn hàng"],
  ["tu-dong", "Tự động xử lý"], ["khach-hang", "Khách hàng"], ["ma-giam-gia", "Mã giảm giá"],
  ["danh-gia", "Đánh giá"], ["review", "Review"],
];

export default function Admin() {
  const [daDangNhap, setDaDangNhap] = useState(() => !!token.quanLy());
  const { pathname } = useLocation();
  useEffect(() => {
    const hetHan = () => setDaDangNhap(false);
    window.addEventListener("quan-ly-het-phien", hetHan);
    return () => window.removeEventListener("quan-ly-het-phien", hetHan);
  }, []);
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  if (!daDangNhap) return <DangNhapQuanLy xong={() => setDaDangNhap(true)} />;
  if (/\/don\/\d+\/hoa-don$/.test(pathname)) return <Routes><Route path="don/:ma/hoa-don" element={<HoaDon />} /></Routes>;
  return (
    <div className="than-ql bo-cuc-ql">
      <a className="bo-qua-noi-dung" href="#noi-dung-chinh">Bỏ qua đến nội dung chính</a>
      <aside className="thanh-ben-ql" aria-label="Điều hướng quản lý">
        <div className="thanh-ben-ql__dau">
          <Logo phu="Khu quản lý" />
          <Link to="/" className="ql-xem-cua-hang" title="Mở trang cửa hàng phía khách">
            <span>Cửa hàng</span>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" aria-hidden="true"><path d="M14 4h6v6M10 14 20 4M20 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h5" /></svg>
          </Link>
        </div>
        <nav className="menu-ql" aria-label="Các mục quản lý">
          {MENU.map(([muc, ten]) => (
            <NavLink key={muc} to={`/quan-ly/${muc}`} className={({ isActive }) => `menu-ql__muc${isActive ? " menu-ql__muc--chon" : ""}`}>
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{ICON[muc]}</svg>
              <span>{ten}</span>
            </NavLink>
          ))}
          <div className="menu-ql__form-thoat">
            <button type="button" className="menu-ql__muc menu-ql__muc--thoat" onClick={() => { token.luuQuanLy(null); setDaDangNhap(false); }}>
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" /></svg>
              <span>Đăng xuất</span>
            </button>
          </div>
        </nav>
      </aside>
      <main id="noi-dung-chinh" className="vung-chinh-ql" tabIndex={-1}>
        <Routes>
          <Route index element={<Navigate to="tong-quan" replace />} />
          <Route path="dang-nhap" element={<Navigate to="/quan-ly/tong-quan" replace />} />
          <Route path="don" element={<DanhSachDon />} />
          <Route path="don/:ma" element={<DonQuanLy />} />
          <Route path="sach" element={<SachQuanLy />} />
          <Route path="sach/moi" element={<SuaSach />} />
          <Route path="sach/:ma/sua" element={<SuaSach />} />
          <Route path="review" element={<Review />} />
          <Route path="review/moi" element={<ReviewMoi />} />
          <Route path="review/:ma/sua" element={<SuaReview />} />
          {["tong-quan", "danh-muc", "tu-dong", "khach-hang", "ma-giam-gia", "danh-gia"].map((muc) =>
            <Route key={muc} path={muc} element={<TrangQuanLy key={muc} muc={muc} />} />)}
          <Route path="*" element={<Navigate to="/quan-ly/tong-quan" replace />} />
        </Routes>
      </main>
    </div>
  );
}
