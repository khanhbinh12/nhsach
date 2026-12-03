import { Fragment, useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { api, ngay, tien } from "../api";
import { BieuTuongGio, LuoiSach, phanTramGiam } from "../components/BookCard";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { Sao, useTieuDe } from "../components/Storefront";
import { useKho, vuaXem } from "../store";
import useTai from "../useTai";

function FormDanhGia({ ma, cuaToi, daLuu }) {
  const [soSao, setSoSao] = useState(cuaToi?.so_sao || 5);
  const [noiDung, setNoiDung] = useState(cuaToi?.noi_dung || "");
  const [loi, setLoi] = useState(null);
  const [dangGui, setDangGui] = useState(false);
  const gui = async (e) => {
    e.preventDefault();
    setDangGui(true);
    try {
      await api.danhGia(ma, soSao, noiDung);
      setLoi(null);
      daLuu();
    } catch (err) {
      setLoi(err.message);
    } finally {
      setDangGui(false);
    }
  };
  return (
    <form className="form-danh-gia" onSubmit={gui}>
      <fieldset className="truong truong-chon-sao">
        <legend className="truong__nhan">{cuaToi ? "Sửa đánh giá của bạn" : "Viết đánh giá của bạn"}</legend>
        <div className="chon-sao">
          {[5, 4, 3, 2, 1].map((s) => (
            <Fragment key={s}>
              <input id={`sao-${s}`} type="radio" name="so_sao" value={s} checked={soSao === s} onChange={() => setSoSao(s)} />
              <label htmlFor={`sao-${s}`} title={`${s} sao`}><span aria-hidden="true">★</span><span className="sr-only">{s} sao</span></label>
            </Fragment>
          ))}
        </div>
      </fieldset>
      <div className="truong">
        <label className="truong__nhan" htmlFor="noi-dung-dg">Cảm nhận về cuốn sách</label>
        <textarea id="noi-dung-dg" className="o-van-ban" required maxLength={2000} value={noiDung} onChange={(e) => setNoiDung(e.target.value)}
          placeholder="Chia sẻ điều bạn thích về nội dung, bản in hoặc dịch vụ giao hàng..." />
      </div>
      {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
      <button type="submit" className="nut nut--chinh" disabled={dangGui}>{cuaToi ? "Cập nhật đánh giá" : "Gửi đánh giá"}</button>
    </form>
  );
}

function KeLienQuan({ id, tieuDe, moTa, link, ds }) {
  if (!ds?.length) return null;
  return (
    <section className="muc-trang muc-trang--sat-day" aria-labelledby={id}>
      <div className="dau-muc">
        <div>
          <h2 id={id} className="dau-muc__tieu-de">{tieuDe}</h2>
          <p className="dau-muc__phu">{moTa}</p>
        </div>
        {link && <Link to={link[0]} className="xem-them">{link[1]} →</Link>}
      </div>
      <LuoiSach ds={ds} />
    </section>
  );
}

function ReviewNhaSach({ bai }) {
  const doan = bai.noi_dung.replace(/\r\n/g, "\n").trim().split("\n\n").map((d) => d.trim()).filter(Boolean);
  const butDanh = (bai.tac_gia_review || "").trim();
  return (
    <section className="review-nha-sach" aria-labelledby="tieu-de-review-nha-sach">
      <div className="review-nha-sach__dau">
        <span className="review-nha-sach__nhan">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H12v17H6.5A2.5 2.5 0 0 0 4 22V5.5Z" /><path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H12v17h5.5A2.5 2.5 0 0 1 20 22V5.5Z" />
          </svg>
          <span>Review của nhà sách</span>
        </span>
        {bai.duyet_luc && <span className="review-nha-sach__ngay">Đăng ngày {ngay(bai.duyet_luc)}</span>}
      </div>
      <h2 id="tieu-de-review-nha-sach" className="review-nha-sach__tieu-de">{bai.tieu_de}</h2>
      <div className="review-nha-sach__noi-dung">{doan.map((d, i) => <p key={i}>{d}</p>)}</div>
      <footer className="review-nha-sach__chan">
        <span className="review-nha-sach__nguon">Nhà Sách Tri Thức</span>
        {butDanh && !butDanh.toLowerCase().includes("nhà sách tri thức") && <>
          <span className="review-nha-sach__cham" aria-hidden="true">•</span>
          <span className="review-nha-sach__but-danh">Biên tập: {butDanh}</span>
        </>}
      </footer>
    </section>
  );
}

export default function BookDetail() {
  const ma = Number(useParams().ma);
  const { hash } = useLocation();
  const dieuHuong = useNavigate();
  const { khach, themVaoGio } = useKho();
  const [soLuong, setSoLuong] = useState(1);
  const { duLieu: d, dangTai, loi, taiLai } = useTai(() => api.chiTietSach(ma, vuaXem.lay()), [ma, khach?.ma]);
  useTieuDe(d && `${d.sach.tieu_de} — Nhà Sách Tri Thức`);

  useEffect(() => {
    if (d) vuaXem.ghi(ma);
    setSoLuong(1);
  }, [d, ma]);

  useEffect(() => {
    if (!dangTai && d && hash) document.getElementById(hash.slice(1))?.scrollIntoView();
  }, [d, dangTai, hash]);

  return (
    <TrangThaiTai dangTai={dangTai && !d} loi={loi}>
      {d && (() => {
        const s = d.sach;
        const giam = phanTramGiam(s);
        const diem = s.diem_tb || 0;
        const linkTacGia = `/sach?tac_gia=${encodeURIComponent(s.tac_gia)}`;
        const linkDm = d.danh_muc && `/sach?danh_muc=${d.danh_muc.duong_dan}`;
        return (
          <>
            <nav className="duong-dan" aria-label="Đường dẫn">
              <Link to="/">Trang chủ</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
              <Link to="/sach">Kho sách</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
              {d.danh_muc && <><Link to={linkDm}>{d.danh_muc.ten}</Link><span className="duong-dan__ngan" aria-hidden="true">/</span></>}
              <span className="duong-dan__hien-tai">{s.tieu_de}</span>
            </nav>

            <section className="chi-tiet-khung" aria-label="Thông tin sách">
              <div className="chi-tiet__cot-bia"><Cover sach={s} co="lon" /></div>
              <div className="chi-tiet__cot-thong-tin">
                <div className="chi-tiet__dau-sach">
                  {d.danh_muc && <Link className="chi-tiet__dm" to={linkDm}>{d.danh_muc.ten}</Link>}
                  <h1 className="chi-tiet__tieu-de">{s.tieu_de}</h1>
                  <p className="chi-tiet__tac-gia">Tác giả: <Link className="link-tac-gia" to={linkTacGia}><strong>{s.tac_gia}</strong></Link></p>
                  <div className="chi-tiet__danh-gia">
                    <a href="#tieu-de-danh-gia" className="chi-tiet__neo-sao" aria-label="Xem phần đánh giá từ độc giả">
                      <Sao diem={diem}>{s.so_danh_gia > 0 && <span className="sao-diem">{diem.toFixed(1)}</span>}</Sao>
                      <span>{s.so_danh_gia > 0 ? `${s.so_danh_gia} đánh giá` : "Chưa có đánh giá"}</span>
                    </a>
                    {s.so_ban_that > 0 && <><span aria-hidden="true">•</span><span>Đã bán <strong>{s.so_ban_that}</strong></span></>}
                    {d.bai_review && <a href="#tieu-de-review-nha-sach" className="chi-tiet__chip-review">Đọc review của nhà sách ↓</a>}
                  </div>
                </div>

                <div className="chi-tiet__mua">
                  <div className="chi-tiet__hop-gia">
                    <span className="chi-tiet__gia">{tien(s.gia)}</span>
                    {s.gia_bia > s.gia && <>
                      <span className="chi-tiet__gia-bia">{tien(s.gia_bia)}</span>
                      {giam > 0 && <span className="the-giam-gia">-{giam}%</span>}
                      <span className="chi-tiet__tiet-kiem">Tiết kiệm {tien(s.gia_bia - s.gia)}</span>
                    </>}
                  </div>
                  <div className="chi-tiet__ton-kho">
                    {s.ton_kho <= 0 ? <span className="nhan nhan--loi">Tạm hết hàng</span>
                      : s.ton_kho <= 5 ? <span className="nhan nhan--canh-bao">Sắp hết • Chỉ còn {s.ton_kho} cuốn</span>
                        : <span className="nhan nhan--tot">Còn hàng • {s.ton_kho} cuốn sẵn kho</span>}
                  </div>
                  <div className="form-them-chi-tiet">
                    {s.ton_kho > 0 ? (
                      <>
                        <div className="nhap-so-luong">
                          <label htmlFor="sl-chi-tiet" className="nhap-so-luong__nhan">Số lượng</label>
                          <div className="stepper">
                            <button type="button" className="stepper__nut" disabled={soLuong <= 1} aria-label="Giảm số lượng" onClick={() => setSoLuong(soLuong - 1)}>−</button>
                            <input id="sl-chi-tiet" className="stepper__o" type="number" inputMode="numeric" min={1} max={s.ton_kho} value={soLuong}
                              onChange={(e) => setSoLuong(Math.max(1, Math.min(s.ton_kho, Math.trunc(Number(e.target.value)) || 1)))} />
                            <button type="button" className="stepper__nut" disabled={soLuong >= s.ton_kho} aria-label="Tăng số lượng" onClick={() => setSoLuong(soLuong + 1)}>+</button>
                          </div>
                        </div>
                        <div className="form-them-chi-tiet__nut">
                          <button type="button" className="nut nut--chinh nut--lon" onClick={() => themVaoGio(s, soLuong, { imLang: true }) && dieuHuong("/dat-hang")}>
                            <span>Mua ngay</span>
                          </button>
                          <button type="button" className="nut nut--vien-nhan nut--lon" onClick={() => themVaoGio(s, soLuong)}>
                            <BieuTuongGio /><span>Thêm vào giỏ</span>
                          </button>
                        </div>
                      </>
                    ) : <button type="button" className="nut nut--phu nut--lon" disabled>Tạm hết hàng</button>}
                  </div>
                  <div className="bang-thong-so">
                    {[
                      ["Tác giả", <Link key="tg" to={linkTacGia} className="link-tac-gia">{s.tac_gia}</Link>],
                      d.danh_muc && ["Thể loại", <Link key="dm" to={linkDm} className="link-tac-gia">{d.danh_muc.ten}</Link>],
                      s.nha_xuat_ban && ["Nhà xuất bản", s.nha_xuat_ban],
                      s.nam_xuat_ban && ["Năm xuất bản", s.nam_xuat_ban],
                      s.so_trang && ["Số trang", `${s.so_trang} trang`],
                      ["Giao hàng", "Miễn phí đơn từ 300.000 đ"],
                    ].filter(Boolean).map(([nhan, giaTri]) => (
                      <div className="thong-so__muc" key={nhan}>
                        <span className="thong-so__nhan">{nhan}</span><span className="thong-so__gia-tri">{giaTri}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </section>

            {s.mo_ta && (
              <section className="hop-trang" aria-labelledby="tieu-de-mo-ta">
                <h2 id="tieu-de-mo-ta" className="hop-trang__tieu-de">Giới thiệu nội dung</h2>
                <p className="mo-ta-sach">{s.mo_ta}</p>
              </section>
            )}

            {d.bai_review && <ReviewNhaSach bai={d.bai_review} />}

            <section className="luoi-danh-gia-khung" aria-labelledby="tieu-de-danh-gia">
              <div className="hop-trang">
                <div className="dau-muc dau-muc--sat">
                  <div>
                    <h2 id="tieu-de-danh-gia" className="hop-trang__tieu-de">Đánh giá từ độc giả ({d.danh_gia.length})</h2>
                    <p className="phu-de-trang">
                      {s.so_danh_gia > 0
                        ? <>Điểm trung bình <strong>{diem.toFixed(1)}/5</strong> từ {s.so_danh_gia} lượt nhận xét của người đã mua sách.</>
                        : "Chưa có nhận xét nào cho cuốn sách này."}
                    </p>
                  </div>
                </div>
                {khach && d.co_the_danh_gia && <FormDanhGia key={`${ma}-${d.danh_gia_cua_toi?.so_sao}`} ma={ma} cuaToi={d.danh_gia_cua_toi} daLuu={taiLai} />}
                {!khach && (
                  <p className="phu-de-trang loi-moi-danh-gia">
                    Bạn đã mua cuốn sách này? <Link to={`/dang-nhap?tiep=/sach/${ma}`}>Đăng nhập</Link> để viết đánh giá.
                  </p>
                )}
                {khach && !d.co_the_danh_gia && <p className="phu-de-trang loi-moi-danh-gia">Chỉ khách hàng đã đặt mua cuốn sách này (đơn không bị hủy) mới có thể gửi đánh giá.</p>}
                {d.danh_gia.length > 0 ? (
                  <div className="ds-danh-gia">
                    {d.danh_gia.map((x) => (
                      <article key={x.danh_gia.ma} className="muc-danh-gia">
                        <div className="muc-danh-gia__dau">
                          <div className="muc-danh-gia__nguoi">
                            <span className="muc-danh-gia__avt" aria-hidden="true">{(x.ten_khach || "K").slice(0, 1).toUpperCase()}</span>
                            <div>
                              <div className="muc-danh-gia__ten">{x.ten_khach}</div>
                              <Sao diem={x.danh_gia.so_sao} />
                            </div>
                          </div>
                          <span className="muc-danh-gia__ngay">{ngay(x.danh_gia.tao_luc)}</span>
                        </div>
                        <p className="muc-danh-gia__noi-dung">{x.danh_gia.noi_dung}</p>
                      </article>
                    ))}
                  </div>
                ) : (
                  <div className="trang-thai-trong">
                    <p className="trang-thai-trong__tieu-de">Chưa có đánh giá nào</p>
                    <p className="trang-thai-trong__mo-ta">Hãy là người đầu tiên chia sẻ cảm nhận sau khi đọc cuốn sách này.</p>
                  </div>
                )}
              </div>
            </section>

            <KeLienQuan id="tieu-de-cung-tac-gia" tieuDe={`Cùng tác giả ${s.tac_gia}`} moTa="Các tác phẩm khác của cùng tác giả đang có tại nhà sách"
              link={[linkTacGia, "Xem tất cả"]} ds={d.cung_tac_gia} />
            <KeLienQuan id="tieu-de-lien-quan" tieuDe="Sách cùng thể loại" moTa="Gợi ý thêm những tựa sách tương đồng dành cho bạn"
              link={linkDm && [linkDm, "Xem thêm"]} ds={d.lien_quan} />
            <KeLienQuan id="tieu-de-vua-xem-ct" tieuDe="Bạn vừa xem gần đây" moTa="Những cuốn sách bạn đã mở xem gần đây" ds={d.vua_xem?.slice(0, 4)} />
          </>
        );
      })()}
    </TrangThaiTai>
  );
}
