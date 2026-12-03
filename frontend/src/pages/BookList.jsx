import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { LuoiSach } from "../components/BookCard";
import { TrangThaiTai } from "../components/Layout";
import useTai from "../useTai";

const SAP_XEP = [
  ["moi", "Mới nhất"], ["ban_chay", "Bán chạy"], ["danh_gia", "Đánh giá cao"],
  ["giam_sau", "Giảm giá sâu"], ["gia_tang", "Giá tăng"], ["gia_giam", "Giá giảm"], ["ten", "Tên A–Z"],
];

const LOC_NHANH = [["giam_gia", "Đang giảm giá"], ["con_hang", "Còn hàng"], ["co_review", "Có review"]];

export default function BookList() {
  const [thamSo, setThamSo] = useSearchParams();
  const boLoc = Object.fromEntries(thamSo);
  const { duLieu, dangTai, loi } = useTai(() => api.timSach(boLoc), [thamSo.toString()]);
  const { duLieu: danhMuc } = useTai(api.danhMuc, []);
  const dmChon = danhMuc?.find((dm) => dm.duong_dan === boLoc.danh_muc);
  const tieuDe = boLoc.tac_gia ? `Sách của ${boLoc.tac_gia}`
    : dmChon?.ten || (boLoc.q ? `Kết quả tìm kiếm cho “${boLoc.q}”` : "Tất cả đầu sách");
  const kieuSapXep = boLoc.q ? [["lien_quan", "Liên quan"], ...SAP_XEP] : SAP_XEP;

  function capNhat(thayDoi) {
    const moi = new URLSearchParams(thamSo);
    moi.delete("trang");
    Object.entries(thayDoi).forEach(([ten, giaTri]) => {
      if (giaTri) moi.set(ten, giaTri);
      else moi.delete(ten);
    });
    setThamSo(moi);
  }

  function oSapXep(mobile = false) {
    return (
      <select aria-label="Sắp xếp sách" className={`o-chon${mobile ? " thanh-cong-cu-mobile__chon" : ""}`}
        value={boLoc.sap_xep || kieuSapXep[0][0]} onChange={(e) => capNhat({ sap_xep: e.target.value })}>
        {kieuSapXep.map(([ma, nhan]) => <option key={ma} value={ma}>{mobile ? "Sắp xếp: " : ""}{nhan}</option>)}
      </select>
    );
  }

  return (
    <>
      <nav className="duong-dan" aria-label="Đường dẫn">
        <Link to="/">Trang chủ</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
        <span className="duong-dan__hien-tai">Kho sách</span>
      </nav>
      <div className="dau-muc dau-muc--danh-sach">
        <div>
          <h1 className="tieu-de-trang">{tieuDe}</h1>
          {duLieu && <p className="phu-de-trang">Tìm thấy <strong>{duLieu.tong}</strong> đầu sách phù hợp</p>}
        </div>
      </div>
      <div className="bo-cuc-danh-sach">
        <aside className="cot-loc" aria-label="Bộ lọc sách">
          <input id="mo-bo-loc" className="bo-loc-kiem sr-only" type="checkbox" />
          <div className="thanh-cong-cu-mobile">
            <label htmlFor="mo-bo-loc" className="nut nut--phu bo-loc-nut-mo">
              Bộ lọc <span className="bo-loc-nut-mo__mui" aria-hidden="true">▾</span>
            </label>
            <div className="thanh-cong-cu-mobile__sap-xep">{oSapXep(true)}</div>
          </div>
          <div className="bo-loc-noi-dung">
            <div className="hop-loc">
              <div className="hop-loc__dau">
                <h2 className="hop-loc__tieu-de">Lọc nhanh</h2>
                {thamSo.size > 0 && <Link to="/sach" className="hop-loc__xoa">Xóa lọc</Link>}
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
                {[{ ma: "", ten: "Tất cả thể loại", duong_dan: "" }, ...(danhMuc || [])].map((dm) => {
                  const chon = dm.duong_dan === (boLoc.danh_muc || "");
                  return (
                    <li key={dm.ma}>
                      <button type="button" className={`ds-loc-dm__link${chon ? " ds-loc-dm__link--chon" : ""}`}
                        aria-pressed={chon} onClick={() => capNhat({ danh_muc: dm.duong_dan })}>{dm.ten}</button>
                    </li>
                  );
                })}
              </ul>
            </div>
            <div className="hop-loc">
              <div className="hop-loc__dau"><h2 className="hop-loc__tieu-de">Khoảng giá (đồng)</h2></div>
              <form key={`${boLoc.gia_tu}:${boLoc.gia_den}`} onSubmit={(e) => {
                e.preventDefault();
                capNhat(Object.fromEntries(new FormData(e.currentTarget)));
              }}>
                <div className="loc-gia-hang">
                  <input className="o-nhap" type="number" min="0" name="gia_tu" aria-label="Giá từ" placeholder="Từ" defaultValue={boLoc.gia_tu} />
                  <input className="o-nhap" type="number" min="0" name="gia_den" aria-label="Giá đến" placeholder="Đến" defaultValue={boLoc.gia_den} />
                </div>
                <button type="submit" className="nut nut--phu nut--nho nut--rong">Áp dụng mức giá</button>
              </form>
            </div>
          </div>
        </aside>
        <section className="cot-ket-qua" aria-label="Kết quả tìm sách">
          <TrangThaiTai dangTai={dangTai} loi={loi}>
            {duLieu && (
              <>
                {duLieu.muc.length > 0 && (
                  <div className="thanh-sap-xep">
                    <div className="thanh-sap-xep__dem">Trang <strong>{duLieu.trang}</strong> / {duLieu.so_trang} • Tổng <strong>{duLieu.tong}</strong> đầu sách</div>
                    <div className="cum-sap-xep" role="group" aria-label="Sắp xếp sách">
                      {kieuSapXep.map(([ma, ten]) => {
                        const chon = (boLoc.sap_xep || kieuSapXep[0][0]) === ma;
                        return <button key={ma} type="button" className={`nut-sap-xep${chon ? " nut-sap-xep--chon" : ""}`}
                          aria-pressed={chon} onClick={() => capNhat({ sap_xep: ma })}>{ten}</button>;
                      })}
                    </div>
                  </div>
                )}
                <LuoiSach ds={duLieu.muc} danhSach />
                {duLieu.so_trang > 1 && (
                  <nav className="phan-trang" aria-label="Phân trang">
                    <button type="button" className="nut nut--phu" disabled={duLieu.trang <= 1} onClick={() => capNhat({ trang: duLieu.trang - 1 })}>‹ Trước</button>
                    <span>Trang {duLieu.trang}/{duLieu.so_trang}</span>
                    <button type="button" className="nut nut--phu" disabled={duLieu.trang >= duLieu.so_trang} onClick={() => capNhat({ trang: duLieu.trang + 1 })}>Sau ›</button>
                  </nav>
                )}
              </>
            )}
          </TrangThaiTai>
        </section>
      </div>
    </>
  );
}
