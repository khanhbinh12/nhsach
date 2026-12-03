import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, tien } from "../api";
import Cover from "../components/Cover";
import { DuongDan } from "../components/Storefront";
import { useKho } from "../store";

// Tính lại giỏ trên server mỗi khi giỏ hoặc mã giảm giá đổi (giá, tồn kho, phí giao lấy từ CSDL).
export function useTinhGio() {
  const { gio, maGiamGia } = useKho();
  const [xem, setXem] = useState(null);
  const [loi, setLoi] = useState(null);
  const khoa = JSON.stringify(gio) + maGiamGia;
  useEffect(() => {
    let huy = false;
    api.tinhGio(gio, maGiamGia || undefined)
      .then((d) => { if (!huy) { setXem(d); setLoi(null); } })
      .catch((e) => !huy && setLoi(e.message));
    return () => { huy = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [khoa]);
  return { xem, loi };
}

export function TongTien({ xem }) {
  return (
    <div className="bang-tien">
      <div className="bang-tien__dong"><span>Tạm tính</span><span className="bang-tien__so">{tien(xem.tam_tinh)}</span></div>
      {xem.giam_gia > 0 && <div className="bang-tien__dong"><span>Giảm giá</span><span className="bang-tien__so bang-tien__so--giam">-{tien(xem.giam_gia)}</span></div>}
      <div className="bang-tien__dong"><span>Phí giao hàng</span><span className="bang-tien__so">{xem.phi_giao ? tien(xem.phi_giao) : "Miễn phí"}</span></div>
      <div className="bang-tien__tong"><span>Tổng cộng</span><strong className="bang-tien__tong-so">{tien(xem.tong)}</strong></div>
    </div>
  );
}

export default function Cart() {
  const { gio, datSoLuong, maGiamGia, setMaGiamGia } = useKho();
  const { xem, loi } = useTinhGio();
  const [nhapMa, setNhapMa] = useState(maGiamGia);
  const canhBao = xem ? [...new Set([...xem.canh_bao, maGiamGia && xem.loi_ma_giam_gia].filter(Boolean))] : [];
  return (
    <>
      <DuongDan hienTai="Giỏ hàng" />
      <h1 className="tieu-de-trang tieu-de-co-khoang">Giỏ hàng của bạn</h1>
      {!gio.length && (
        <div className="trang-thai-trong gio-trong">
          <div className="trang-thai-trong__hinh" aria-hidden="true">
            <svg width="56" height="56" viewBox="0 0 64 64" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 18h40l-4 32a4 4 0 0 1-4 3.5H20a4 4 0 0 1-4-3.5L12 18ZM23 18v-3a9 9 0 0 1 18 0v3M25 34h14" />
            </svg>
          </div>
          <h2 className="trang-thai-trong__tieu-de">Giỏ hàng của bạn đang trống</h2>
          <p className="trang-thai-trong__mo-ta">Khám phá kho sách và thêm những cuốn bạn yêu thích vào giỏ.</p>
          <Link to="/sach" className="nut nut--chinh nut--lon">Khám phá kho sách</Link>
        </div>
      )}
      {gio.length > 0 && loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
      {gio.length > 0 && !loi && !xem && <p role="status">Đang tính giỏ hàng…</p>}
      {gio.length > 0 && xem && (
        <>
          <div className={`thanh-mien-ship ${xem.con_thieu_mien_phi ? "thanh-mien-ship--chua" : "thanh-mien-ship--dat"}`}>
            {xem.con_thieu_mien_phi > 0 ? <>Mua thêm <strong>{tien(xem.con_thieu_mien_phi)}</strong> để được miễn phí giao hàng.</> : "Đơn hàng của bạn được miễn phí giao hàng."}
          </div>
          <div className="bo-cuc-2-cot">
          <section className="ds-gio" aria-label="Sách trong giỏ hàng">
            {xem.muc.map((m) => (
              <article className={`dong-gio${m.so_luong > m.sach.ton_kho ? " dong-gio--loi" : ""}`} key={m.sach.ma}>
                <Link to={`/sach/${m.sach.ma}`} aria-label={m.sach.tieu_de}><Cover sach={m.sach} nho /></Link>
                <div className="dong-gio__thong-tin">
                  <h2 className="dong-gio__ten"><Link to={`/sach/${m.sach.ma}`}>{m.sach.tieu_de}</Link></h2>
                  <p className="dong-gio__tac-gia">{m.sach.tac_gia}</p>
                  <div className="dong-gio__gia-le">{tien(m.sach.gia)} / cuốn</div>
                </div>
                <div className="dong-gio__dieu-khien">
                  <div className="dong-gio__thanh-tien">{tien(m.thanh_tien)}</div>
                  <div className="dong-gio__hanh-dong">
                    <div className="stepper stepper--gio">
                      <button type="button" className="stepper__nut" aria-label={`Giảm số lượng ${m.sach.tieu_de}`}
                        disabled={m.so_luong <= 1} onClick={() => datSoLuong(m.sach.ma, m.so_luong - 1)}>−</button>
                      <input className="stepper__o" type="number" min={1} max={m.sach.ton_kho} value={m.so_luong}
                        disabled={m.sach.ton_kho <= 0} aria-label={`Số lượng ${m.sach.tieu_de}`}
                        onChange={(e) => e.target.value !== "" && datSoLuong(m.sach.ma, Math.min(m.sach.ton_kho, Math.max(1, Math.trunc(Number(e.target.value)) || 1)))} />
                      <button type="button" className="stepper__nut" aria-label={`Tăng số lượng ${m.sach.tieu_de}`}
                        disabled={m.so_luong >= m.sach.ton_kho} onClick={() => datSoLuong(m.sach.ma, m.so_luong + 1)}>+</button>
                    </div>
                    <button type="button" className="nut nut--nhe nut--nho" onClick={() => datSoLuong(m.sach.ma, 0)}>Xóa</button>
                  </div>
                </div>
              </article>
            ))}
          </section>
          <aside className="cot-tom-tat hop-trang" aria-label="Tóm tắt thanh toán">
            <h2 className="hop-trang__tieu-de">Tóm tắt đơn hàng</h2>
            {canhBao.map((c) => <p key={c} className="thong-bao thong-bao--loi" role="alert">{c}</p>)}
            {xem.ma_giam_gia && xem.giam_gia > 0 ? (
              <div className="ma-dang-dung">
                <div className="ma-dang-dung__thong-tin">
                  <strong>{xem.ma_giam_gia}</strong>
                  <div className="ma-dang-dung__giam">Đang giảm {tien(xem.giam_gia)}</div>
                </div>
                <button type="button" className="nut nut--phu nut--nho" onClick={() => { setNhapMa(""); setMaGiamGia(""); }}>Gỡ mã</button>
              </div>
            ) : (
              <form className="form-ma-giam" onSubmit={(e) => { e.preventDefault(); setMaGiamGia(nhapMa.trim().toUpperCase()); }}>
                <input className="o-nhap" value={nhapMa} onChange={(e) => setNhapMa(e.target.value)} placeholder="Nhập mã giảm giá..." aria-label="Mã giảm giá" />
                <button type="submit" className="nut nut--phu">Áp dụng</button>
              </form>
            )}
            <TongTien xem={xem} />
            <div className="cum-nut-gio">
              {xem.muc.length ? <Link to="/dat-hang" className="nut nut--chinh nut--lon nut--rong">Tiến hành đặt hàng</Link>
                : <button type="button" className="nut nut--chinh nut--lon nut--rong" disabled>Tiến hành đặt hàng</button>}
              <Link to="/sach" className="nut nut--phu nut--rong">Tiếp tục chọn sách</Link>
            </div>
          </aside>
          </div>
        </>
      )}
    </>
  );
}
