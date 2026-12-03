import { Link, useSearchParams } from "react-router-dom";
import { api, tien } from "../api";
import { LuoiSach } from "../components/BookCard";
import { TrangThaiTai } from "../components/Layout";
import { PhanTrang, useTieuDe } from "../components/Storefront";
import useTai from "../useTai";

const SAP_XEP = [
  ["moi", "Mới nhất"], ["ban_chay", "Bán chạy"], ["danh_gia", "Đánh giá cao"],
  ["giam_sau", "Giảm giá sâu"], ["gia_tang", "Giá tăng"], ["gia_giam", "Giá giảm"], ["ten", "Tên A–Z"],
];
const LOC_NHANH = [["giam_gia", "Đang giảm giá"], ["con_hang", "Còn hàng"], ["co_review", "Có review"]];
const GIA_NHANH = [["", "80000", "Dưới 80.000 đ"], ["80000", "150000", "80.000 – 150.000 đ"], ["150000", "", "Trên 150.000 đ"]];

export default function BookList() {
  const [thamSo, setThamSo] = useSearchParams();
  const boLoc = Object.fromEntries(thamSo);
  const { duLieu, dangTai, loi } = useTai(() => api.timSach(boLoc), [thamSo.toString()]);
  const danhMuc = duLieu?.danh_muc || [];
  const dmChon = danhMuc.find((dm) => dm.duong_dan === boLoc.danh_muc);
  const q = boLoc.q || "";
  const tieuDe = boLoc.tac_gia ? `Sách của ${boLoc.tac_gia}` : dmChon?.ten || (q ? `Kết quả tìm kiếm cho "${q}"` : "Tất cả đầu sách");
  useTieuDe(`${boLoc.tac_gia ? `Sách của ${boLoc.tac_gia}` : dmChon?.ten || (q ? `Tìm kiếm "${q}"` : "Kho sách")} — Nhà Sách Tri Thức`);
  const kieuSapXep = q ? [["lien_quan", "Liên quan"], ...SAP_XEP] : SAP_XEP;
  const sapXep = boLoc.sap_xep || kieuSapXep[0][0];
  const coGia = !!(boLoc.gia_tu || boLoc.gia_den);
  const soLocBat = [boLoc.danh_muc, boLoc.tac_gia, coGia, ...LOC_NHANH.map(([ten]) => boLoc[ten] === "1")].filter(Boolean).length;

  function capNhat(thayDoi) {
    const moi = new URLSearchParams(thamSo);
    moi.delete("trang");
    Object.entries(thayDoi).forEach(([ten, giaTri]) => (giaTri ? moi.set(ten, giaTri) : moi.delete(ten)));
    setThamSo(moi);
  }

  const chip = (nhan, bo) => (
    <button type="button" className="chip-loc-bat" onClick={() => capNhat(bo)}>
      <span>{nhan}</span><span className="chip-loc-bat__x" aria-hidden="true">×</span>
    </button>
  );

  return (
    <>
      <nav className="duong-dan" aria-label="Đường dẫn">
        <Link to="/">Trang chủ</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
        {dmChon || boLoc.tac_gia ? (
          <>
            <Link to="/sach">Kho sách</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
            <span className="duong-dan__hien-tai">{dmChon?.ten || boLoc.tac_gia}</span>
          </>
        ) : <span className="duong-dan__hien-tai">Kho sách</span>}
      </nav>
      <div className="dau-muc dau-muc--danh-sach">
        <div>
          <h1 className="tieu-de-trang">{tieuDe}</h1>
          {duLieu && (
            <p className="phu-de-trang">
              Tìm thấy <strong>{duLieu.tong}</strong> đầu sách phù hợp{q && (dmChon || boLoc.tac_gia) && ` với từ khóa "${q}"`}
            </p>
          )}
        </div>
      </div>

      {(q || soLocBat > 0) && (
        <div className="thanh-chip-loc" aria-label="Bộ lọc đang áp dụng">
          {q && chip(`Từ khóa: ${q}`, { q: "", sap_xep: boLoc.sap_xep === "lien_quan" ? "" : boLoc.sap_xep })}
          {dmChon && chip(`Thể loại: ${dmChon.ten}`, { danh_muc: "" })}
          {boLoc.tac_gia && chip(`Tác giả: ${boLoc.tac_gia}`, { tac_gia: "" })}
          {coGia && chip(`Giá: ${boLoc.gia_tu ? tien(boLoc.gia_tu) : "0 đ"} – ${boLoc.gia_den ? tien(boLoc.gia_den) : "trở lên"}`, { gia_tu: "", gia_den: "" })}
          {LOC_NHANH.filter(([ten]) => boLoc[ten] === "1").map(([ten, nhan]) => <span key={ten}>{chip(nhan, { [ten]: "" })}</span>)}
          <Link to="/sach" className="chip-loc-xoa-het">Xóa tất cả</Link>
        </div>
      )}

      <div className="bo-cuc-danh-sach">
        <aside className="cot-loc" aria-label="Bộ lọc sách">
          <input id="mo-bo-loc" className="bo-loc-kiem sr-only" type="checkbox" />
          <div className="thanh-cong-cu-mobile">
            <label htmlFor="mo-bo-loc" className="nut nut--phu bo-loc-nut-mo">
              <span>Bộ lọc{soLocBat > 0 && ` (${soLocBat})`}</span>
              <span className="bo-loc-nut-mo__mui" aria-hidden="true">▾</span>
            </label>
            <div className="thanh-cong-cu-mobile__sap-xep">
              <label className="sr-only" htmlFor="sap-xep-mobile">Sắp xếp sách</label>
              <select id="sap-xep-mobile" className="o-chon thanh-cong-cu-mobile__chon" value={sapXep} onChange={(e) => capNhat({ sap_xep: e.target.value })}>
                {kieuSapXep.map(([ma, nhan]) => <option key={ma} value={ma}>Sắp xếp: {nhan}</option>)}
              </select>
            </div>
          </div>
          <div className="bo-loc-noi-dung">
            <div className="hop-loc">
              <div className="hop-loc__dau">
                <h2 className="hop-loc__tieu-de">Lọc nhanh</h2>
                {(q || soLocBat > 0) && <Link to="/sach" className="hop-loc__xoa">Xóa lọc</Link>}
              </div>
              <div className="loc-nhanh-cum">
                {LOC_NHANH.map(([ten, nhan]) => {
                  const chon = boLoc[ten] === "1";
                  return <button key={ten} type="button" className={`chip-gia${chon ? " chip-gia--chon" : ""}`} aria-pressed={chon} onClick={() => capNhat({ [ten]: chon ? "" : "1" })}>{nhan}</button>;
                })}
              </div>
            </div>
            <div className="hop-loc">
              <div className="hop-loc__dau"><h2 className="hop-loc__tieu-de">Thể loại</h2></div>
              <ul className="ds-loc-dm">
                <li>
                  <button type="button" className={`ds-loc-dm__link${dmChon ? "" : " ds-loc-dm__link--chon"}`} aria-current={dmChon ? undefined : "page"} onClick={() => capNhat({ danh_muc: "" })}>
                    <span>Tất cả thể loại</span>
                  </button>
                </li>
                {danhMuc.map((dm) => {
                  const chon = dm.duong_dan === boLoc.danh_muc;
                  return (
                    <li key={dm.ma}>
                      <button type="button" className={`ds-loc-dm__link${chon ? " ds-loc-dm__link--chon" : ""}`} aria-current={chon ? "page" : undefined}
                        onClick={() => capNhat({ danh_muc: dm.duong_dan })}>
                        <span>{dm.ten}</span><span className="ds-loc-dm__so">{dm.so_sach}</span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            </div>
            <div className="hop-loc">
              <div className="hop-loc__dau"><h2 className="hop-loc__tieu-de">Khoảng giá (đồng)</h2></div>
              <form key={`${boLoc.gia_tu}:${boLoc.gia_den}`} onSubmit={(e) => { e.preventDefault(); capNhat(Object.fromEntries(new FormData(e.currentTarget))); }}>
                <div className="loc-gia-hang">
                  <div><label className="sr-only" htmlFor="gia-tu">Giá từ</label><input id="gia-tu" className="o-nhap" type="number" min="0" step="1000" name="gia_tu" placeholder="Từ" defaultValue={boLoc.gia_tu} /></div>
                  <div><label className="sr-only" htmlFor="gia-den">Giá đến</label><input id="gia-den" className="o-nhap" type="number" min="0" step="1000" name="gia_den" placeholder="Đến" defaultValue={boLoc.gia_den} /></div>
                </div>
                <button type="submit" className="nut nut--phu nut--nho nut--rong">Áp dụng mức giá</button>
              </form>
              <div className="loc-gia-nhanh">
                {GIA_NHANH.map(([tu, den, nhan]) => {
                  const chon = (boLoc.gia_tu || "") === tu && (boLoc.gia_den || "") === den;
                  return <button key={nhan} type="button" className={`chip-gia${chon ? " chip-gia--chon" : ""}`} aria-pressed={chon} onClick={() => capNhat({ gia_tu: tu, gia_den: den })}>{nhan}</button>;
                })}
              </div>
            </div>
          </div>
        </aside>

        <section className="cot-ket-qua" aria-label="Danh sách sách">
          <h2 className="sr-only">Danh sách sách</h2>
          <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>
            {duLieu && (duLieu.muc.length > 0 ? (
              <>
                <div className="thanh-sap-xep">
                  <div className="thanh-sap-xep__dem">Trang <strong>{duLieu.trang}</strong> / {Math.max(duLieu.so_trang, 1)} • Tổng <strong>{duLieu.tong}</strong> đầu sách</div>
                  <div className="cum-sap-xep" role="group" aria-label="Sắp xếp sách">
                    {kieuSapXep.map(([ma, ten]) => (
                      <button key={ma} type="button" className={`nut-sap-xep${sapXep === ma ? " nut-sap-xep--chon" : ""}`}
                        aria-pressed={sapXep === ma} onClick={() => capNhat({ sap_xep: ma })}>{ten}</button>
                    ))}
                  </div>
                </div>
                <LuoiSach ds={duLieu.muc} danhSach />
                <PhanTrang trang={duLieu.trang} soTrang={duLieu.so_trang} chon={(so) => capNhat({ trang: so > 1 ? String(so) : "" })} />
              </>
            ) : (
              <div className="trang-thai-trong">
                <div className="trang-thai-trong__hinh" aria-hidden="true">
                  <svg width="56" height="56" viewBox="0 0 64 64" fill="none">
                    <rect x="10" y="12" width="32" height="40" rx="5" stroke="currentColor" strokeWidth="2.4" />
                    <path d="M18 22h16M18 30h12M18 38h8" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
                    <circle cx="43" cy="41" r="10" fill="#ffffff" stroke="currentColor" strokeWidth="2.4" />
                    <path d="m50.5 48.5 5.5 5.5" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" />
                  </svg>
                </div>
                <h2 className="trang-thai-trong__tieu-de">Không tìm thấy cuốn sách phù hợp</h2>
                <p className="trang-thai-trong__mo-ta tieu-de-co-khoang">Hãy thử đổi từ khóa tìm kiếm, nới rộng bộ lọc hoặc xem toàn bộ kho sách của nhà sách.</p>
                <Link to="/sach" className="nut nut--chinh">Xem tất cả sách</Link>
              </div>
            ))}
          </TrangThaiTai>
        </section>
      </div>
    </>
  );
}
