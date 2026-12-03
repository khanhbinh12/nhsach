import { useId } from "react";
import { Link } from "react-router-dom";

export function DuongDan({ muc = [], hienTai }) {
  return (
    <nav className="duong-dan" aria-label="Đường dẫn">
      {[["/", "Trang chủ"], ...muc].map(([url, ten]) => (
        <span key={url}>
          <Link to={url}>{ten}</Link>{" "}
          <span className="duong-dan__ngan" aria-hidden="true">/</span>
        </span>
      ))}
      <span className="duong-dan__hien-tai">{hienTai}</span>
    </nav>
  );
}

export function Truong({ nhan, loi, goiY, nhieuDong, ...props }) {
  const id = useId();
  const O = nhieuDong ? "textarea" : "input";
  return (
    <div className="truong">
      <label className="truong__nhan" htmlFor={id}>
        {nhan}{props.required && <> <span className="truong__bat-buoc" aria-hidden="true">*</span></>}
      </label>
      <O {...props} id={id} className={`${nhieuDong ? "o-van-ban" : "o-nhap"}${loi ? " o-nhap--loi" : ""}`}
        aria-invalid={loi ? true : undefined} aria-describedby={loi || goiY ? `${id}-goi-y` : undefined} />
      {loi ? <p id={`${id}-goi-y`} className="truong__loi" role="alert">{loi}</p>
        : goiY && <span id={`${id}-goi-y`} className="truong__goi-y">{goiY}</span>}
    </div>
  );
}

export function TheXacThuc({ tieuDe, moTa, rong, bieuTuong, children, chan }) {
  const id = useId();
  return (
    <div className={`khung-giua${rong ? " khung-giua--rong" : ""}`}>
      <section className="the-xac-thuc" aria-labelledby={id}>
        <div className="the-xac-thuc__dau">
          <div className="the-xac-thuc__icon" aria-hidden="true">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              {bieuTuong || <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3" />}
            </svg>
          </div>
          <h1 id={id} className="tieu-de-trang tieu-de-xac-thuc">{tieuDe}</h1>
          <p className="phu-de-trang">{moTa}</p>
        </div>
        {children}
        {chan && <div className="the-xac-thuc__chan">{chan}</div>}
      </section>
    </div>
  );
}

const NHAN_TRANG_THAI = {
  cho_thanh_toan: "canh-bao",
  dang_giao: "thong-tin",
  hoan_thanh: "tot",
  da_huy: "loi",
};

export function NhanDon({ don, thanhToan = false }) {
  return (
    <div className="cum-nhan-don">
      <span className={`nhan nhan--${NHAN_TRANG_THAI[don.trang_thai] || "trung-tinh"}`}>{don.nhan_trang_thai}</span>
      {thanhToan && (
        <span className={`nhan nhan--${don.da_thanh_toan ? "tot" : "trung-tinh"}`}>
          {don.da_thanh_toan ? "Đã thanh toán" : "Chưa thanh toán"}
        </span>
      )}
    </div>
  );
}
