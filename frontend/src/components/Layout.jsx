import { useEffect, useRef, useState } from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useKho } from "../store";
import { BieuTuongGio } from "./BookCard";

export function Logo({ phu = "Nhà sách trực tuyến" }) {
  return (
    <Link to="/" className="logo" aria-label="Trang chủ Nhà Sách Tri Thức">
      <span className="logo__bieu-tuong" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
          <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H12v17H6.5A2.5 2.5 0 0 0 4 22V5.5Z" />
          <path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H12v17h5.5A2.5 2.5 0 0 1 20 22V5.5Z" />
        </svg>
      </span>
      <span className="logo__chu">
        <span className="logo__ten">Tri Thức</span>
        <span className="logo__phu">{phu}</span>
      </span>
    </Link>
  );
}

function TaiKhoan({ khach, thoat }) {
  return (
    <div className="tai-khoan-cum">
      {khach ? (
        <details className="menu-tk">
          <summary className="tai-khoan-the menu-tk__nut">
            <span className="menu-tk__avt-boc" aria-hidden="true"><span className="tai-khoan-the__avt">{khach.ho_ten.slice(0, 1).toUpperCase()}</span></span>
            <span className="tai-khoan-the__ten">{khach.ho_ten}</span>
            <span aria-hidden="true">⌄</span>
          </summary>
          <div className="menu-tk__bang">
            <Link to="/tai-khoan" className="menu-tk__muc" onClick={(e) => { e.currentTarget.closest("details").open = false; }}>Tài khoản của tôi</Link>
            <Link to="/don-hang" className="menu-tk__muc" onClick={(e) => { e.currentTarget.closest("details").open = false; }}>Đơn hàng của tôi</Link>
            <button type="button" className="menu-tk__muc menu-tk__muc--thoat" onClick={thoat}>Đăng xuất</button>
          </div>
        </details>
      ) : (
        <>
          <Link to="/dang-nhap" className="nut nut--phu nut--nho tai-khoan-cum__desktop">Đăng nhập</Link>
          <Link to="/dang-ky" className="nut nut--chinh nut--nho tai-khoan-cum__desktop">Đăng ký</Link>
          <Link to="/dang-nhap" className="nut nut--phu nut--nho tai-khoan-cum__mobile" aria-label="Tài khoản">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <circle cx="12" cy="8" r="3" /><path d="M5 21v-2a7 7 0 0 1 14 0v2" />
            </svg>
          </Link>
        </>
      )}
    </div>
  );
}

function MenuDanhMuc({ danhMuc, dangXemSach, danhMucHienTai }) {
  const cuon = useRef(null);
  return (
    <nav className="thanh-danh-muc" aria-label="Thể loại sách">
      <div className="khung thanh-danh-muc__cuon">
        <ul className="menu-danh-muc" ref={cuon}>
          {[{ ma: "tat-ca", ten: "Tất cả", duong_dan: "" }, ...danhMuc].map((dm) => {
            const chon = dangXemSach && danhMucHienTai === dm.duong_dan;
            return (
              <li key={dm.ma} className="menu-danh-muc__muc">
                <Link to={dm.duong_dan ? `/sach?danh_muc=${dm.duong_dan}` : "/sach"}
                  className={`menu-danh-muc__link${dm.duong_dan ? "" : " menu-danh-muc__link--tat-ca"}${chon ? " menu-danh-muc__link--chon" : ""}`}
                  aria-current={chon ? "page" : undefined}>{dm.ten}</Link>
              </li>
            );
          })}
        </ul>
        <button type="button" className="menu-danh-muc__tien" aria-label="Xem thêm thể loại"
          onClick={() => cuon.current.scrollBy({ left: 260, behavior: "smooth" })}>›</button>
      </div>
    </nav>
  );
}

function ChanTrang({ danhMuc, khach }) {
  return (
    <footer className="chan-trang">
      <div className="khung chan-trang__luoi">
        <div>
          <Logo />
          <p className="chan-trang__gioi-thieu">Tuyển chọn sách bản quyền đa dạng thể loại từ văn học, kinh tế, kỹ năng đến thiếu nhi. Đặt sách dễ dàng, theo dõi đơn trong tài khoản và giao tận tay toàn quốc.</p>
        </div>
        <div>
          <p className="chan-trang__tieu-de">Thể loại nổi bật</p>
          <ul className="chan-trang__ds">
            {danhMuc.slice(0, 6).map((dm) => <li key={dm.ma}><Link to={`/sach?danh_muc=${dm.duong_dan}`}>{dm.ten}</Link></li>)}
          </ul>
        </div>
        <div>
          <p className="chan-trang__tieu-de">Hỗ trợ khách hàng</p>
          <ul className="chan-trang__ds">
            <li><Link to="/sach?sap_xep=moi">Sách mới phát hành</Link></li>
            <li><Link to="/sach?sap_xep=ban_chay">Sách bán chạy nhất</Link></li>
            <li><Link to="/sach?giam_gia=1&sap_xep=giam_sau">Sách đang ưu đãi</Link></li>
            <li><Link to="/gio-hang">Giỏ hàng của bạn</Link></li>
            <li><Link to="/don-hang">Đơn hàng của tôi</Link></li>
            <li>{khach ? <Link to="/tai-khoan">Tài khoản của tôi</Link> : <Link to="/dang-nhap">Đăng nhập / Đăng ký</Link>}</li>
            <li><Link to="/quan-ly">Quản lý nhà sách</Link></li>
          </ul>
        </div>
        <div>
          <p className="chan-trang__tieu-de">Liên hệ nhà sách</p>
          <ul className="chan-trang__ds">
            <li>Số 128 Nguyễn Huệ, Quận 1, TP. Hồ Chí Minh</li>
            <li>Hotline: 1900 6868 (8:00 – 21:00 hằng ngày)</li>
            <li>Email: hotro@nhasachtrithuc.vn</li>
            <li>Phí giao 25.000 đ • Miễn phí đơn từ 300.000 đ</li>
          </ul>
        </div>
      </div>
      <div className="chan-trang__day">
        <div className="khung chan-trang__day-noi">
          <span>© 2026 Nhà Sách Tri Thức. Sách bản quyền &amp; trải nghiệm đọc trọn vẹn.</span>
          <span>Thanh toán COD &amp; chuyển khoản mã QR</span>
        </div>
      </div>
    </footer>
  );
}

export default function Layout() {
  const { khach, dangXuat, soTrongGio } = useKho();
  const [danhMuc, setDanhMuc] = useState([]);
  const dieuHuong = useNavigate();
  const { pathname, search, hash } = useLocation();
  const thamSo = new URLSearchParams(search);
  const [q, setQ] = useState(thamSo.get("q") || "");
  const [moGoiY, setMoGoiY] = useState(false);
  const [goiY, setGoiY] = useState([]);

  useEffect(() => {
    api.danhMuc().then(setDanhMuc).catch(() => setDanhMuc([]));
  }, []);

  useEffect(() => {
    setQ(new URLSearchParams(search).get("q") || "");
  }, [pathname, search]);

  useEffect(() => {
    setGoiY([]);
    if (!moGoiY || q.trim().length < 2) return;
    const huy = new AbortController();
    const hen = setTimeout(() => api.goiY(q.trim(), huy.signal).then(setGoiY).catch(() => {}), 200);
    return () => { clearTimeout(hen); huy.abort(); };
  }, [moGoiY, q]);

  useEffect(() => {
    if (!hash) window.scrollTo(0, 0);
  }, [pathname, search, hash]);

  return (
    <>
      <a className="bo-qua-noi-dung" href="#noi-dung-chinh">Bỏ qua đến nội dung chính</a>
      <div className="dau-trang">
        <div className="khung dau-trang__chinh">
          <header className="dau-trang__hang-chinh">
            <Logo />
            <div className="hanh-dong-dau">
              <Link to="/gio-hang" className="nut-gio" aria-label={`Giỏ hàng hiện có ${soTrongGio} sản phẩm`}>
                <BieuTuongGio />
                <span className="nut-gio__chu">Giỏ hàng</span>
                <span className={`nut-gio__dem${soTrongGio ? "" : " nut-gio__dem--rong"}`}>{soTrongGio}</span>
              </Link>
              <TaiKhoan khach={khach} thoat={() => { dangXuat(); dieuHuong("/"); }} />
            </div>
          </header>
          <div className="dau-trang__tim-boc">
            <div className="tim-kiem-khung" onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setMoGoiY(false); }}
              onKeyDown={(e) => { if (e.key === "Escape") setMoGoiY(false); }}>
              <form className="tim-kiem" role="search" onSubmit={(e) => { e.preventDefault(); setMoGoiY(false); dieuHuong(`/sach?q=${encodeURIComponent(q.trim())}`); }}>
                <svg className="tim-kiem__icon" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
                  <circle cx="11" cy="11" r="6.5" /><path d="m16 16 4 4" />
                </svg>
                <label className="sr-only" htmlFor="o-tim-sach">Tìm kiếm sách</label>
                <input id="o-tim-sach" className="tim-kiem__o" type="search" value={q} onFocus={() => setMoGoiY(true)}
                  onChange={(e) => { setQ(e.target.value); setMoGoiY(true); }} placeholder="Tìm tên sách, tác giả, thể loại…" />
                <button type="submit" className="tim-kiem__nut">Tìm kiếm</button>
              </form>
              {moGoiY && goiY.length > 0 && (
                <div className="goi-y-tim" aria-label="Gợi ý sách">
                  {goiY.map((s) => <Link className="goi-y-tim__muc" key={s.ma} to={`/sach/${s.ma}`} onClick={() => setMoGoiY(false)}>
                    <span><strong>{s.tieu_de}</strong><br /><small>{s.tac_gia}</small></span>
                  </Link>)}
                </div>
              )}
            </div>
          </div>
        </div>
        <MenuDanhMuc danhMuc={danhMuc} dangXemSach={pathname === "/sach"} danhMucHienTai={thamSo.get("danh_muc") || ""} />
      </div>
      <main id="noi-dung-chinh" className="noi-dung-chinh" tabIndex={-1}>
        {pathname === "/" ? <Outlet /> : <div className="khung trang-con noi-dung"><Outlet /></div>}
      </main>
      <ChanTrang danhMuc={danhMuc} khach={khach} />
    </>
  );
}

export function TrangThaiTai({ dangTai, loi, children }) {
  if (loi) return <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>;
  if (dangTai) return <p className="khung dang-tai" role="status">Đang tải…</p>;
  return children;
}
