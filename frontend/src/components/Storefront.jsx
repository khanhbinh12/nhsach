import { useEffect, useId, useState } from "react";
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

export function Truong({ nhan, loi, goiY, nhieuDong, className, ...props }) {
  const id = useId();
  const O = nhieuDong ? "textarea" : "input";
  const lop = `${className || (nhieuDong ? "o-van-ban" : "o-nhap")}${loi ? (nhieuDong ? " o-van-ban--loi" : " o-nhap--loi") : ""}`;
  return (
    <div className="truong">
      <label className="truong__nhan" htmlFor={id}>
        {nhan}{props.required && <> <span className="truong__bat-buoc" aria-hidden="true">*</span></>}
      </label>
      <O {...props} id={id} className={lop}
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

export const NhanTrangThai = ({ don }) => (
  <span className={`nhan nhan--${NHAN_TRANG_THAI[don.trang_thai] || "trung-tinh"}`}>{don.nhan_trang_thai}</span>
);

// Nhãn thanh toán; đơn đã trả tiền mà bị hủy thì kèm trạng thái hoàn tiền.
export function NhanThanhToan({ don, choHoan = "Đang chờ hoàn tiền" }) {
  if (!don.da_thanh_toan) return <span className="nhan nhan--trung-tinh">Chưa thanh toán</span>;
  return (
    <>
      <span className="nhan nhan--tot">Đã thanh toán</span>
      {don.trang_thai === "da_huy" && (don.da_hoan_tien
        ? <span className="nhan nhan--thong-tin">Đã hoàn tiền</span>
        : <span className="nhan nhan--canh-bao">{choHoan}</span>)}
    </>
  );
}

export function NhanDon({ don, thanhToan = false, className = "cum-nhan-don" }) {
  return (
    <div className={className}>
      <NhanTrangThai don={don} />
      {thanhToan && <NhanThanhToan don={don} />}
    </div>
  );
}

const DUONG_SAO = "M9.05 2.93c.3-.92 1.6-.92 1.9 0l1.28 3.94a1 1 0 0 0 .95.69h4.14c.97 0 1.37 1.24.59 1.81l-3.35 2.43a1 1 0 0 0-.36 1.12l1.28 3.94c.3.92-.75 1.69-1.54 1.12l-3.35-2.43a1 1 0 0 0-1.18 0l-3.35 2.43c-.79.57-1.84-.2-1.54-1.12l1.28-3.94a1 1 0 0 0-.36-1.12L2.09 9.37c-.78-.57-.38-1.81.59-1.81h4.14a1 1 0 0 0 .95-.69l1.28-3.94Z";

// Hàng 5 sao; điểm lẻ từ .65 trở lên tính là sao đầy như template cũ.
export function Sao({ diem, children }) {
  return (
    <span className="sao-hang" aria-label={`${Number(diem).toFixed(1)} trên 5 sao`}>
      {[1, 2, 3, 4, 5].map((i) => (
        <svg key={i} className={`sao-svg ${diem >= i - 0.35 ? "sao-svg--day" : "sao-svg--rong"}`} viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
          <path d={DUONG_SAO} />
        </svg>
      ))}
      {children}
    </span>
  );
}

export function NutSaoChep({ noiDung, nhan = "Sao chép", lop = "nut-sao-chep", ...props }) {
  const [daChep, setDaChep] = useState(false);
  useEffect(() => {
    if (!daChep) return undefined;
    const hen = setTimeout(() => setDaChep(false), 2000);
    return () => clearTimeout(hen);
  }, [daChep]);
  const chep = async () => {
    try {
      await navigator.clipboard.writeText(noiDung);
    } catch {
      // Trình duyệt chặn clipboard (HTTP qua IP LAN): chép bằng vùng chọn tạm.
      const o = Object.assign(document.createElement("textarea"), { value: noiDung });
      o.style.position = "fixed";
      o.style.top = "-9999px";
      document.body.appendChild(o);
      o.select();
      const ok = document.execCommand("copy");
      o.remove();
      if (!ok) return;
    }
    setDaChep(true);
  };
  return (
    <button type="button" className={`${lop}${daChep ? " nut-sao-chep--da-chep" : ""}`} onClick={chep} {...props}>
      {daChep ? "Đã chép" : nhan}
    </button>
  );
}

export function PhanTrang({ trang, soTrang, chon, nhan = "Phân trang" }) {
  if (soTrang <= 1) return null;
  const nut = (so, chu, aria) => (so < 1 || so > soTrang
    ? <span className="phan-trang__nut phan-trang__nut--tat" aria-disabled="true" aria-label={aria}>{chu}</span>
    : <button type="button" className="phan-trang__nut" aria-label={aria} onClick={() => chon(so)}>{chu}</button>);
  return (
    <nav className="phan-trang" aria-label={nhan}>
      {nut(trang - 1, "← Trước", "Trang trước")}
      {Array.from({ length: soTrang }, (_, i) => i + 1).map((so) => (
        <button key={so} type="button" className={`phan-trang__nut${so === trang ? " phan-trang__nut--chon" : ""}`}
          aria-current={so === trang ? "page" : undefined} onClick={() => chon(so)}>{so}</button>
      ))}
      {nut(trang + 1, "Sau →", "Trang sau")}
    </nav>
  );
}

export function useTieuDe(tieuDe) {
  useEffect(() => {
    if (tieuDe) document.title = tieuDe;
  }, [tieuDe]);
}

// Thông báo nổi sau khi thêm giỏ (tự tắt sau 6,5 giây, dừng đếm khi rê chuột vào).
export function ToastGio({ toast, dong }) {
  const [dung, setDung] = useState(false);
  useEffect(() => {
    if (!toast || dung) return undefined;
    const hen = setTimeout(dong, 6500);
    return () => clearTimeout(hen);
  }, [toast, dung, dong]);
  return (
    <div className="thong-bao-noi" role="status" aria-live="polite" aria-atomic="true">
      {toast && (
        <div key={toast.id} className={`toast-gio toast-gio--${toast.loai === "loi" ? "loi" : "tot"}`}
          onMouseEnter={() => setDung(true)} onMouseLeave={() => setDung(false)}>
          <div className="toast-gio__chu">{toast.chu}</div>
          <div className="toast-gio__hanh-dong">
            {toast.coNutDat && <>
              <Link to="/dat-hang" className="nut nut--chinh nut--nho" onClick={dong}>Đặt hàng ngay</Link>
              <Link to="/gio-hang" className="nut nut--phu nut--nho" onClick={dong}>Xem giỏ</Link>
            </>}
            <button type="button" className="toast-gio__dong" aria-label="Đóng thông báo" onClick={dong}>×</button>
          </div>
        </div>
      )}
    </div>
  );
}
