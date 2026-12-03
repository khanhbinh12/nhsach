import { Link } from "react-router-dom";
import { tien } from "../api";
import { useKho } from "../store";
import Cover from "./Cover";
import { Sao } from "./Storefront";

export function phanTramGiam(sach) {
  return sach.gia_bia > sach.gia ? Math.floor((sach.gia_bia - sach.gia) * 100 / sach.gia_bia) : 0;
}

export function BieuTuongGio() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="9" cy="20" r="1.5" />
      <circle cx="18" cy="20" r="1.5" />
      <path d="M2.5 3.5h2.7l2.2 11.2a1.8 1.8 0 0 0 1.8 1.5h8.8a1.8 1.8 0 0 0 1.7-1.3l1.6-6.9H6.2" />
    </svg>
  );
}

export default function BookCard({ sach, hang }) {
  const { themVaoGio } = useKho();
  const giam = phanTramGiam(sach);
  const het = sach.ton_kho <= 0;
  const link = `/sach/${sach.ma}`;
  return (
    <article className={`the-sach${het ? " the-sach--het-hang" : ""}`}>
      <div className="the-sach__khung-bia">
        {(giam > 0 || sach.co_review) && (
          <div className="the-sach__huy-hieu">
            {giam > 0 && <span className="the-giam-gia">-{giam}%</span>}
            {sach.co_review && <span className="nhan-review">Có review</span>}
          </div>
        )}
        {hang && <span className={`the-sach__hang the-sach__hang--${hang}`} title={`Top ${hang} bán chạy`}>#{hang}</span>}
        <Link to={link} className="the-sach__bia-link" aria-label={`Xem chi tiết ${sach.tieu_de}`}>
          <Cover sach={sach} />
        </Link>
      </div>
      <div className="the-sach__than">
        <h3 className="the-sach__tieu-de"><Link to={link} title={sach.tieu_de}>{sach.tieu_de}</Link></h3>
        <p className="the-sach__tac-gia">{sach.tac_gia}</p>
        {(sach.so_danh_gia > 0 || sach.so_ban_that > 0) && (
          <div className="danh-gia-tom-tat">
            {sach.so_danh_gia > 0 && (
              <Sao diem={sach.diem_tb || 0}>
                <span className="sao-diem">{(sach.diem_tb || 0).toFixed(1)}</span>
                <span>({sach.so_danh_gia})</span>
              </Sao>
            )}
            {sach.so_ban_that > 0 && <span className="da-ban">Đã bán {sach.so_ban_that}</span>}
          </div>
        )}
        <div className="the-sach__chan">
          <div className="the-sach__gia-cum">
            <span className="the-sach__gia">{tien(sach.gia)}</span>
            {sach.gia_bia > sach.gia && <span className="the-sach__gia-bia">{tien(sach.gia_bia)}</span>}
            {het && <span className="nhan-het-hang">Tạm hết hàng</span>}
          </div>
          <div className="the-sach__form">
            <button type="button" className={`nut nut--nho nut--rong ${het ? "nut--phu" : "nut--vien-nhan"}`} disabled={het} onClick={() => themVaoGio(sach)}>
              {het ? "Tạm hết hàng" : <><BieuTuongGio /> Thêm vào giỏ</>}
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}

export function LuoiSach({ ds, xepHang = false, danhSach = false }) {
  if (!ds?.length) return <p className="trang-thai-trong">Chưa có sách.</p>;
  return (
    <div className={`luoi-sach${danhSach ? " luoi-sach--danh-sach" : ""}`}>
      {ds.map((sach, i) => <BookCard key={sach.ma} sach={sach} hang={xepHang && i < 3 ? i + 1 : undefined} />)}
    </div>
  );
}
