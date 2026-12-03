import { useEffect, useRef, useState } from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { api, tien, token } from "../api";
import { useKho } from "../store";
import Cover from "./Cover";
import { ToastGio, useTieuDe } from "./Storefront";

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

function TaiKhoan({ khach, soDonXuLy, thoat }) {
  const menu = useRef(null);
  const { pathname } = useLocation();
  // Đóng menu khi bấm ra ngoài hoặc nhấn Esc (trả focus về nút mở).
  useEffect(() => {
    const ngoai = (e) => { if (menu.current?.open && !menu.current.contains(e.target)) menu.current.open = false; };
    const esc = (e) => {
      if (e.key === "Escape" && menu.current?.open) { menu.current.open = false; menu.current.querySelector("summary")?.focus(); }
    };
    document.addEventListener("click", ngoai);
    document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("click", ngoai); document.removeEventListener("keydown", esc); };
  }, []);
  if (!khach) {
    return (
      <div className="tai-khoan-cum">
        <Link to="/dang-nhap" className="nut nut--phu nut--nho tai-khoan-cum__desktop">Đăng nhập</Link>
        <Link to="/dang-ky" className="nut nut--chinh nut--nho tai-khoan-cum__desktop">Đăng ký</Link>
        <Link to="/dang-nhap" className="nut nut--phu nut--nho tai-khoan-cum__mobile" aria-label="Tài khoản">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <circle cx="12" cy="8" r="4" /><path d="M4.5 20a7.5 7.5 0 0 1 15 0" />
          </svg>
          <span>Tài khoản</span>
        </Link>
      </div>
    );
  }
  const dong = () => { menu.current.open = false; };
  const muc = (duong, chu, dem) => {
    const chon = pathname === duong;
    return (
      <Link to={duong} className={`menu-tk__muc${chon ? " menu-tk__muc--chon" : ""}`} aria-current={chon ? "page" : undefined} onClick={dong}>
        <span>{chu}</span>{dem > 0 && <span className="menu-tk__dem">{dem}</span>}
      </Link>
    );
  };
  return (
    <div className="tai-khoan-cum">
      <details className="menu-tk" ref={menu}>
        <summary className={`tai-khoan-the menu-tk__nut${["/tai-khoan", "/don-hang"].includes(pathname) ? " tai-khoan-the--chon" : ""}`}
          aria-label={`Tài khoản ${khach.ho_ten}${soDonXuLy > 0 ? `, ${soDonXuLy} đơn đang xử lý` : ""}`}>
          <span className="menu-tk__avt-boc" aria-hidden="true">
            <span className="tai-khoan-the__avt">{khach.ho_ten.slice(0, 1).toUpperCase()}</span>
            {soDonXuLy > 0 && <span className="menu-tk__cham" />}
          </span>
          <span className="tai-khoan-the__ten">{khach.ho_ten}</span>
          <svg className="menu-tk__mui-ten" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="m6 9 6 6 6-6" />
          </svg>
        </summary>
        <div className="menu-tk__bang">
          {muc("/tai-khoan", "Tài khoản của tôi")}
          {muc("/don-hang", "Đơn mua", soDonXuLy)}
          <div className="menu-tk__form">
            <button type="button" className="menu-tk__muc menu-tk__muc--thoat" onClick={() => { dong(); thoat(); }}>Đăng xuất</button>
          </div>
        </div>
      </details>
    </div>
  );
}

function MenuDanhMuc({ danhMuc, dangXemSach, danhMucHienTai }) {
  const cuon = useRef(null);
  const boc = useRef(null);
  const [conPhai, setConPhai] = useState(false);
  // Chỉ hiện nút cuộn và vệt mờ khi thể loại còn khuất bên phải (giống forms.js cũ).
  useEffect(() => {
    const ul = cuon.current;
    const capNhat = () => {
      const phai = ul.scrollWidth - ul.clientWidth - ul.scrollLeft > 4;
      setConPhai(phai);
      boc.current.classList.toggle("co-cuon-phai", phai);
      boc.current.classList.toggle("co-cuon-trai", ul.scrollLeft > 4);
    };
    capNhat();
    ul.addEventListener("scroll", capNhat, { passive: true });
    window.addEventListener("resize", capNhat);
    return () => { ul.removeEventListener("scroll", capNhat); window.removeEventListener("resize", capNhat); };
  }, [danhMuc]);
  const tatCa = dangXemSach && !danhMucHienTai;
  return (
    <nav className="thanh-danh-muc" aria-label="Thể loại sách">
      <div className="khung thanh-danh-muc__cuon" ref={boc}>
        <ul className="menu-danh-muc" ref={cuon}>
          <li className="menu-danh-muc__muc">
            <Link to="/sach" className={`menu-danh-muc__link menu-danh-muc__link--tat-ca${tatCa ? " menu-danh-muc__link--chon" : ""}`} aria-current={tatCa ? "page" : undefined}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" /></svg>
              <span>Tất cả sách</span>
            </Link>
          </li>
          {danhMuc.map((dm) => {
            const chon = dangXemSach && danhMucHienTai === dm.duong_dan;
            return (
              <li key={dm.ma} className="menu-danh-muc__muc">
                <Link to={`/sach?danh_muc=${dm.duong_dan}`} className={`menu-danh-muc__link${chon ? " menu-danh-muc__link--chon" : ""}`}
                  aria-current={chon ? "page" : undefined}>{dm.ten}</Link>
              </li>
            );
          })}
        </ul>
        <button type="button" className="menu-danh-muc__tien" aria-label="Xem thêm thể loại" hidden={!conPhai}
          onClick={() => cuon.current.scrollBy({ left: 260, behavior: "smooth" })}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6" /></svg>
        </button>
      </div>
    </nav>
  );
}

// Ô tìm kiếm dạng combobox: gợi ý kèm bìa, giá, nút thêm giỏ; ↑/↓ chọn, Enter mở, Esc đóng.
function TimKiem() {
  const { themVaoGio } = useKho();
  const dieuHuong = useNavigate();
  const { pathname, search } = useLocation();
  const [q, setQ] = useState(() => new URLSearchParams(search).get("q") || "");
  const [goiY, setGoiY] = useState(null);
  const [chon, setChon] = useState(-1);
  const khung = useRef(null);
  const hen = useRef(null);
  const huy = useRef(null);
  const tu = q.trim();

  useEffect(() => { setQ(new URLSearchParams(search).get("q") || ""); setGoiY(null); }, [pathname, search]);
  useEffect(() => {
    const ngoai = (e) => { if (!khung.current?.contains(e.target)) setGoiY(null); };
    document.addEventListener("click", ngoai);
    return () => document.removeEventListener("click", ngoai);
  }, []);

  const go = (gia) => {
    setQ(gia);
    setChon(-1);
    if (gia.trim().length < 2) { clearTimeout(hen.current); huy.current?.abort(); setGoiY(null); return; }
    clearTimeout(hen.current);
    huy.current?.abort();
    huy.current = new AbortController();
    const tin = huy.current.signal;
    hen.current = setTimeout(() => api.goiY(gia.trim(), tin).then((ds) => setGoiY(ds.slice(0, 6))).catch(() => {}), 200);
  };
  const phim = (e) => {
    if (!goiY) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const n = goiY.length;
      setChon((cu) => { const moi = cu + (e.key === "ArrowDown" ? 1 : -1); return moi < -1 ? n - 1 : moi >= n ? -1 : moi; });
    } else if (e.key === "Escape") {
      e.preventDefault();
      setGoiY(null);
    } else if (e.key === "Enter" && chon >= 0) {
      e.preventDefault();
      setGoiY(null);
      dieuHuong(`/sach/${goiY[chon].ma}`);
    }
  };
  useEffect(() => { if (chon >= 0) document.getElementById(`goi-y-muc-${chon}`)?.scrollIntoView({ block: "nearest" }); }, [chon]);

  return (
    <div className="tim-kiem-khung" ref={khung}>
      <form className="tim-kiem" role="search" onSubmit={(e) => { e.preventDefault(); setGoiY(null); dieuHuong(tu ? `/sach?q=${encodeURIComponent(tu)}` : "/sach"); }}>
        <svg className="tim-kiem__icon" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <circle cx="11" cy="11" r="7.5" /><path d="m20 20-3.8-3.8" />
        </svg>
        <label className="sr-only" htmlFor="o-tim-sach">Tìm kiếm sách</label>
        <input id="o-tim-sach" className="tim-kiem__o" type="search" value={q} autoComplete="off"
          placeholder="Tìm tên sách, tác giả, nhà xuất bản..." onChange={(e) => go(e.target.value)} onKeyDown={phim}
          role="combobox" aria-autocomplete="list" aria-expanded={!!goiY} aria-controls="goi-y-tim-sach"
          aria-activedescendant={chon >= 0 ? `goi-y-muc-${chon}` : undefined} />
        <button type="submit" className="tim-kiem__nut">Tìm kiếm</button>
      </form>
      <div id="goi-y-tim-sach" className="goi-y-tim" role="listbox" aria-label="Gợi ý sách" hidden={!goiY}>
        {goiY?.length === 0 && <div className="goi-y-tim__trong">Không tìm thấy sách khớp «{tu}»</div>}
        {goiY?.map((s, i) => (
          <div key={s.ma} id={`goi-y-muc-${i}`} role="option" aria-selected={i === chon}
            className={`goi-y-muc${i === chon ? " goi-y-muc--chon" : ""}`} onMouseEnter={() => setChon(i)}>
            <Link to={`/sach/${s.ma}`} className="goi-y-muc__link" tabIndex={-1} onClick={() => setGoiY(null)}>
              <span className="goi-y-muc__bia"><Cover sach={s} nho /></span>
              <span className="goi-y-muc__thong-tin">
                <span className="goi-y-muc__ten">{s.tieu_de}</span>
                <span className="goi-y-muc__phu">{s.tac_gia} • {tien(s.gia)}</span>
              </span>
            </Link>
            {s.ton_kho > 0
              ? <button type="button" className="nut nut--vien-nhan nut--nho goi-y-muc__gio" aria-label={`Thêm ${s.tieu_de} vào giỏ`}
                  onClick={() => themVaoGio(s)}>+ Giỏ</button>
              : <span className="nhan nhan--trung-tinh">Hết hàng</span>}
          </div>
        ))}
        {goiY?.length > 0 && <Link className="goi-y-tim__tat-ca" to={`/sach?q=${encodeURIComponent(tu)}`} onClick={() => setGoiY(null)}>Xem tất cả kết quả cho «{tu}» →</Link>}
      </div>
    </div>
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
            <li><Link to="/quan-ly">{token.quanLy() ? "Trang quản lý" : "Quản lý nhà sách"}</Link></li>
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
  const { khach, dangXuat, soTrongGio, soDonXuLy, toast, dongToast } = useKho();
  const [danhMuc, setDanhMuc] = useState([]);
  const dieuHuong = useNavigate();
  const { pathname, search, hash } = useLocation();
  const thamSo = new URLSearchParams(search);

  useEffect(() => { api.danhMuc().then(setDanhMuc).catch(() => setDanhMuc([])); }, []);
  useEffect(() => { if (!hash) window.scrollTo(0, 0); }, [pathname, search, hash]);

  return (
    <>
      <a className="bo-qua-noi-dung" href="#noi-dung-chinh">Bỏ qua đến nội dung chính</a>
      <div className="dau-trang">
        <div className="khung dau-trang__chinh">
          <header className="dau-trang__hang-chinh">
            <Logo />
            <div className="hanh-dong-dau">
              <Link to="/gio-hang" className="nut-gio" aria-label={`Giỏ hàng hiện có ${soTrongGio} sản phẩm`}>
                <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <path d="M6 8h12l-1.1 11.2a1.8 1.8 0 0 1-1.8 1.6H8.9a1.8 1.8 0 0 1-1.8-1.6L6 8Z" /><path d="M9 8V6a3 3 0 0 1 6 0v2" />
                </svg>
                <span className="nut-gio__chu">Giỏ hàng</span>
                <span className={`nut-gio__dem${soTrongGio ? "" : " nut-gio__dem--rong"}`}>{soTrongGio}</span>
              </Link>
              <TaiKhoan khach={khach} soDonXuLy={soDonXuLy} thoat={() => { dangXuat(); dieuHuong("/"); }} />
            </div>
          </header>
          <div className="dau-trang__tim-boc"><TimKiem /></div>
        </div>
        <MenuDanhMuc danhMuc={danhMuc} dangXemSach={pathname === "/sach"} danhMucHienTai={thamSo.get("danh_muc") || ""} />
      </div>
      <main id="noi-dung-chinh" className="noi-dung-chinh" tabIndex={-1}>
        {pathname === "/" ? <Outlet /> : <div className="khung trang-con noi-dung"><Outlet /></div>}
      </main>
      <ToastGio toast={toast} dong={dongToast} />
      <ChanTrang danhMuc={danhMuc} khach={khach} />
    </>
  );
}

// Trang lỗi 404 / không tìm thấy, giống error.html cũ.
export function TrangLoi({ ma = 404, tieuDe = "Không tìm thấy trang", moTa = "Đường dẫn không tồn tại hoặc nội dung đã được gỡ." }) {
  useTieuDe(`${tieuDe} — Nhà Sách Tri Thức`);
  return (
    <section className="hop-loi" aria-labelledby="tieu-de-loi">
      <span className="hop-loi__ma">LỖI {ma}</span>
      <h1 id="tieu-de-loi" className="hop-loi__tieu-de">{tieuDe}</h1>
      <p className="hop-loi__mo-ta">{moTa}</p>
      <div className="hop-loi__nut">
        <Link to="/" className="nut nut--chinh">Về trang chủ</Link>
        <Link to="/sach" className="nut nut--phu">Xem kho sách</Link>
      </div>
    </section>
  );
}

export function TrangThaiTai({ dangTai, loi, children }) {
  if (loi === "Không tìm thấy sách." || loi === "Không tìm thấy đơn hàng.") return <TrangLoi tieuDe={loi.slice(0, -1)} />;
  if (loi) return <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>;
  if (dangTai) return <p className="khung dang-tai" role="status">Đang tải…</p>;
  return children;
}
