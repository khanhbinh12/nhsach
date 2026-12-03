import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, tien } from "../api";
import Cover from "../components/Cover";
import { DuongDan, useTieuDe } from "../components/Storefront";
import { useKho } from "../store";

// Tính lại giỏ trên server mỗi khi giỏ hoặc mã giảm giá đổi (giá, tồn kho, phí giao lấy từ CSDL).
export function useTinhGio() {
  const { gio, maGiamGia, giuSachConBan, thongBao } = useKho();
  const [xem, setXem] = useState(null);
  const [loi, setLoi] = useState(null);
  const khoa = JSON.stringify(gio) + maGiamGia;
  useEffect(() => {
    let huy = false;
    api.tinhGio(gio, maGiamGia || undefined)
      .then((d) => {
        if (huy) return;
        setXem(d);
        setLoi(null);
        // Sách server không còn bán thì không có trong d.muc: bỏ khỏi giỏ để khách không bị kẹt ở bước đặt hàng.
        const conBan = d.muc.map((m) => m.sach.ma);
        if (gio.some((m) => !conBan.includes(m.ma))) {
          thongBao("loi", `Đã bỏ khỏi giỏ sách không còn bán. ${d.canh_bao.join(" ")}`);
          giuSachConBan(conBan);
        }
      })
      .catch((e) => !huy && setLoi(e.message));
    return () => { huy = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [khoa]);
  return { xem, loi };
}

export function TongTien({ xem, nhanTong = "Tổng cộng", maGiam }) {
  return (
    <>
      <div className="bang-tien">
        <div className="bang-tien__dong"><span>Tạm tính</span><span className="bang-tien__so">{tien(xem.tam_tinh)}</span></div>
        {xem.giam_gia > 0 && (
          <div className="bang-tien__dong">
            <span>Giảm giá{maGiam && ` (${maGiam})`}</span><span className="bang-tien__so bang-tien__so--giam">-{tien(xem.giam_gia)}</span>
          </div>
        )}
        <div className="bang-tien__dong">
          <span>Phí giao hàng</span>
          <span className="bang-tien__so">{xem.phi_giao ? tien(xem.phi_giao) : <span className="bang-tien__so--giam">Miễn phí</span>}</span>
        </div>
      </div>
      <div className="bang-tien__tong"><span>{nhanTong}</span><span className="bang-tien__tong-so">{tien(xem.tong)}</span></div>
    </>
  );
}

const ngayVN = (iso) => (iso ? iso.split("-").reverse().join("/") : "");

// Ô mã giảm giá đang áp dụng (kiểu giảm, đơn tối thiểu, hạn dùng) kèm nút gỡ.
export function MaDangDung({ xem, go }) {
  const m = xem.ma_giam_gia;
  return (
    <div className="ma-dang-dung">
      <div className="ma-dang-dung__thong-tin">
        <strong>Mã {m.ma}</strong>
        <div className="ma-dang-dung__giam">Đang giảm {tien(xem.giam_gia)}</div>
        <div className="ma-dang-dung__dieu-kien">
          {m.kieu === "phan_tram" ? `Giảm ${m.gia_tri}%` : `Giảm ${tien(m.gia_tri)}`}
          {m.don_toi_thieu > 0 && ` • Đơn từ ${tien(m.don_toi_thieu)}`}
          {m.het_han && <> • <span className="ma-dang-dung__hsd">HSD {ngayVN(m.het_han)}</span></>}
        </div>
      </div>
      <button type="button" className="nut nut--phu nut--nho ma-dang-dung__go" onClick={go}>Gỡ mã</button>
    </div>
  );
}

export function CanhBaoGio({ ds, nhan = "Lưu ý về giỏ hàng:" }) {
  if (!ds.length) return null;
  return (
    <div className="canh-bao-hop" role="alert">
      <strong>{nhan}</strong>
      <ul>{ds.map((c) => <li key={c}>{c}</li>)}</ul>
    </div>
  );
}

export default function Cart() {
  useTieuDe("Giỏ hàng — Nhà Sách Tri Thức");
  const { khach, gio, datSoLuong, maGiamGia, setMaGiamGia } = useKho();
  const { xem, loi } = useTinhGio();
  const [nhapMa, setNhapMa] = useState(maGiamGia);
  const coVuotTon = xem?.muc.some((m) => m.sach.ton_kho <= 0 || m.so_luong > m.sach.ton_kho);
  return (
    <>
      <DuongDan hienTai="Giỏ hàng" />
      <h1 className="tieu-de-trang tieu-de-co-khoang">Giỏ hàng của bạn</h1>
      {xem && <CanhBaoGio ds={[...new Set(xem.canh_bao)]} />}
      {!gio.length && (
        <div className="trang-thai-trong gio-trong">
          <div className="trang-thai-trong__hinh" aria-hidden="true">
            <svg width="56" height="56" viewBox="0 0 64 64" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 18h40l-4 32a4 4 0 0 1-4 3.5H20a4 4 0 0 1-4-3.5L12 18ZM23 18v-3a9 9 0 0 1 18 0v3M25 34h14" />
            </svg>
          </div>
          <h2 className="trang-thai-trong__tieu-de">Giỏ hàng của bạn đang trống</h2>
          <p className="trang-thai-trong__mo-ta">Hãy khám phá kho sách với hàng chục tựa sách hay đang chờ bạn.</p>
          <Link to="/sach" className="nut nut--chinh nut--lon">Khám phá kho sách</Link>
        </div>
      )}
      {gio.length > 0 && loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
      {gio.length > 0 && !loi && !xem && <p className="dang-tai" role="status">Đang tính giỏ hàng…</p>}
      {gio.length > 0 && xem && (
        <>
          {xem.phi_giao === 0 && xem.muc.length > 0
            ? <div className="thanh-mien-ship thanh-mien-ship--dat"><span>✓</span><span>Chúc mừng! Đơn hàng của bạn được <strong>miễn phí giao hàng</strong>.</span></div>
            : xem.con_thieu_mien_phi > 0 && <div className="thanh-mien-ship thanh-mien-ship--chua"><span>ℹ</span><span>Mua thêm <strong>{tien(xem.con_thieu_mien_phi)}</strong> để được <strong>miễn phí giao hàng</strong>.</span></div>}
          <div className="bo-cuc-2-cot">
            <section className="ds-gio" aria-label="Sách trong giỏ hàng">
              {xem.muc.map((m) => {
                const ton = m.sach.ton_kho;
                const het = ton <= 0;
                const vuot = het || m.so_luong > ton;
                return (
                  <article className={`dong-gio${vuot ? " dong-gio--loi" : ""}`} key={m.sach.ma}>
                    <Link to={`/sach/${m.sach.ma}`} aria-label={m.sach.tieu_de}><Cover sach={m.sach} nho /></Link>
                    <div className="dong-gio__thong-tin">
                      <h2 className="dong-gio__ten"><Link to={`/sach/${m.sach.ma}`}>{m.sach.tieu_de}</Link></h2>
                      <p className="dong-gio__tac-gia">{m.sach.tac_gia}</p>
                      <div className="dong-gio__gia-le">{tien(m.sach.gia)} / cuốn</div>
                      {het ? <p className="dong-gio__canh-bao" role="alert">Sách đã tạm hết hàng — hãy xóa khỏi giỏ để tiếp tục đặt hàng.</p>
                        : vuot && <p className="dong-gio__canh-bao" role="alert">Số lượng vượt tồn kho (chỉ còn {ton} cuốn) — hãy giảm số lượng.</p>}
                    </div>
                    <div className="dong-gio__dieu-khien">
                      <div className="dong-gio__thanh-tien">{tien(m.thanh_tien)}</div>
                      <div className="dong-gio__hanh-dong">
                        <div className="stepper stepper--gio">
                          <button type="button" className="stepper__nut" aria-label={`Giảm số lượng ${m.sach.tieu_de}`}
                            disabled={het || m.so_luong <= 1} onClick={() => datSoLuong(m.sach.ma, Math.min(m.so_luong - 1, Math.max(ton, 1)))}>−</button>
                          <input className="stepper__o dong-gio__sl-input" type="number" inputMode="numeric" min={1} max={Math.max(ton, 1)} value={m.so_luong}
                            disabled={het} aria-label={`Số lượng ${m.sach.tieu_de}`}
                            onChange={(e) => e.target.value !== "" && datSoLuong(m.sach.ma, Math.min(ton, Math.max(1, Math.trunc(Number(e.target.value)) || 1)))} />
                          <button type="button" className="stepper__nut" aria-label={`Tăng số lượng ${m.sach.tieu_de}`}
                            disabled={het || m.so_luong >= ton} onClick={() => datSoLuong(m.sach.ma, m.so_luong + 1)}>+</button>
                        </div>
                        <button type="button" className="nut nut--nhe nut--nho nut-xoa-dong" onClick={() => datSoLuong(m.sach.ma, 0)}>Xóa</button>
                      </div>
                    </div>
                  </article>
                );
              })}
            </section>
            <aside className="cot-tom-tat hop-trang" aria-label="Tóm tắt thanh toán">
              <h2 className="hop-trang__tieu-de">Tóm tắt đơn hàng</h2>
              {xem.ma_giam_gia ? <MaDangDung xem={xem} go={() => { setNhapMa(""); setMaGiamGia(""); }} /> : (
                <form className="form-ma-giam" onSubmit={(e) => { e.preventDefault(); setMaGiamGia(nhapMa.trim().toUpperCase()); }}>
                  <label className="sr-only" htmlFor="o-ma-giam">Mã giảm giá</label>
                  <input id="o-ma-giam" className="o-nhap" value={nhapMa} onChange={(e) => setNhapMa(e.target.value)} placeholder="Nhập mã giảm giá..." />
                  <button type="submit" className="nut nut--phu">Áp dụng</button>
                </form>
              )}
              <TongTien xem={xem} />
              <div className="cum-nut-gio">
                {coVuotTon || !xem.muc.length ? (
                  <>
                    {coVuotTon && <div className="thong-bao thong-bao--loi" role="alert"><span>Giỏ hàng có sách hết hàng hoặc vượt tồn kho. Hãy điều chỉnh số lượng hoặc xóa sách trước khi đặt hàng.</span></div>}
                    <button type="button" className="nut nut--chinh nut--lon nut--rong" disabled>Tiến hành đặt hàng →</button>
                  </>
                ) : (
                  <>
                    <Link to="/dat-hang" className="nut nut--chinh nut--lon nut--rong">Tiến hành đặt hàng →</Link>
                    {!khach && <Link to="/dat-hang?vang_lai=1" className="nut nut--phu nut--rong">Mua không cần đăng nhập</Link>}
                  </>
                )}
                <Link to="/sach" className="nut nut--phu nut--rong">Tiếp tục chọn sách</Link>
              </div>
            </aside>
          </div>
        </>
      )}
    </>
  );
}
